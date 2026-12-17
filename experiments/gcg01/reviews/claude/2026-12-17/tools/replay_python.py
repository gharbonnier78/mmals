#!/usr/bin/env python3
"""GCG-01 independent review, gates Q2/Q3: replay of every historical Python campaign.

usage: replay_python.py GCG01_CHECKOUT EVIDENCE_ROOT OUT_DIR [campaign ...]

* Sources are taken from the pinned Git checkout whenever the file exists there
  (blob identity with the archive is recorded); the two executed scripts that are
  absent from GitHub (rework_e.py, supplement rework3_parallel.py) come from the
  original archives.
* Each campaign runs in its own empty directory, one thread per process.
* The complete JSON output is compared with the original raw JSON by jsoncmp.compare.
* Original files are opened read-only. Regenerated files go to OUT_DIR only.
"""
import hashlib, json, os, pathlib, platform, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jsoncmp import compare, canonical_sha

CK, EV, OUT = (pathlib.Path(p).resolve() for p in sys.argv[1:4])
G = CK / "g34"
HELP = ["parallel_pilots.py", "rework_parallel.py", "rework2_parallel.py"]
# campaign: (archive dir, [(script, published name in GitHub or None)], helpers, {output: original or None})
C = {
    "5f2_parallel_pilots": ("GCG01_5f_parallel_pilots", ["parallel_pilots.py"], [],
                            ["5f_parallel_A.json", "5f_parallel_B.json"]),
    "5f3b4b_rework": ("GCG01_5f_rework_parallel", ["rework_parallel.py"], HELP[:1], ["5f_rework_A.json", "5f_rework_B.json"]),
    "5f3c4c_rework2": ("GCG01_5f_rework2_parallel", ["rework2_parallel.py"], HELP[:2],
                       ["5f_rework2_A.json", "5f_rework2_B.json"]),
    "S1_primary_spectral": (None, ["spectral_transfer.py"], [], ["spectral_transfer.json"]),
    "5f3d4d_primary_rework3": (None, ["rework3_parallel.py"], HELP, ["5f_rework3_A.json", "5f_rework3_B.json"]),
    "supplement_spectral": ("GCG01_2026-12-17_supplement", ["@spectral_transfer.py"], [], ["spectral_transfer_results.json"]),
    "supplement_rework3": ("GCG01_2026-12-17_supplement", ["@rework3_parallel.py"], HELP, ["5f_rework3_A.json", "5f_rework3_B.json"]),
    "E1_E2_factorial": ("GCG01_E1_parallel_2026-12-17", ["spectral_factorial.py", "@rework_e.py"], HELP,
                        ["A_results.json", "E_results.json", "E_rework_results.json"]),
    "AEF_next": ("GCG01_AEF_2026-12-17", ["aef_next.py", "f_projection_control.py"], HELP + ["spectral_factorial.py"],
                 ["A_next.json", "E_next.json", "F_next.json", "F_projection_control.json"]),
    "5f1c_milp": ("outer/evidence", ["milp_allocation.py"], [], ["milp_allocation_results.json"]),
}
# Hashes quoted in the reports for the archive that is missing from the kit.
PUBLISHED = {
    ("S1_primary_spectral", "spectral_transfer.json"): "817f90b12395c39a9189a9db37e83ecb874a58a0758e796fa662c15f3163f7ab",
    ("5f3d4d_primary_rework3", "5f_rework3_A.json"): "6cd515cb070ac0e3f1613a2aeae12473c22661d30f03ccfd2037df224d60ea1d",
    ("5f3d4d_primary_rework3", "5f_rework3_B.json"): "def37e64f0c6397522bc24a29a59b777b7cb6fbcf0e7b8ad9992c76b32aacb52",
}
TIMING = {"ms", "train_s", "teacher_s", "train_times", "median_ms", "max_ms"}
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
blob = lambda b: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()

env = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "VIRTUAL_ENV")}
env |= {"OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONHASHSEED": "0"}
# Optional instruction-set overrides, used only for the portability pass (documented in the report).
EXTRA = json.loads(os.environ.get("REPLAY_EXTRA_ENV", "{}"))
env |= EXTRA

names = sys.argv[4:] or list(C)
for name in names:
    arch, scripts, helpers, outputs = C[name]
    work = OUT / name
    assert not work.exists(), work
    work.mkdir(parents=True)
    rep = {"campaign": name, "python": sys.version, "platform": platform.platform(), "env": {k: env[k] for k in env if "THREADS" in k or "HASH" in k}, "extra_env": EXTRA,
           "sources": [], "runs": [], "outputs": {}}
    run_list = []
    for s in helpers + scripts:
        from_archive = s.startswith("@"); s = s.lstrip("@")
        b = (EV / arch / s).read_bytes() if from_archive else (G / s).read_bytes()
        arc = None if arch is None or not (EV / arch / s).exists() else (EV / arch / s).read_bytes()
        rep["sources"].append({"file": s, "origin": "original archive" if from_archive else "github checkout", "git_blob": blob(b),
                               "sha256": hashlib.sha256(b).hexdigest(), "identical_to_archive": None if arc is None else arc == b})
        (work / s).write_bytes(b)
        if s in [x.lstrip("@") for x in scripts]:
            run_list.append(s)
    for s in run_list:
        t = time.time()
        with open(work / f"{s}.stdout.log", "wb") as so, open(work / f"{s}.stderr.log", "wb") as se:
            p = subprocess.run([sys.executable, s], cwd=work, env=env, stdout=so, stderr=se)
        rep["runs"].append({"script": s, "exit": p.returncode, "seconds": round(time.time() - t, 2)})
        print(f"[{name}] {s} exit={p.returncode} {time.time()-t:.1f}s", flush=True)
        if s == "milp_allocation.py" and p.returncode == 0:
            shutil.copyfile(work / f"{s}.stdout.log", work / "milp_allocation_results.json")
    for o in outputs:
        f = work / o
        if not f.exists():
            rep["outputs"][o] = {"status": "NOT_PRODUCED"}; print("   ", o, "NOT PRODUCED"); continue
        new = json.loads(f.read_text()); r = {"sha256_regenerated": sha(f)}
        if isinstance(new.get("records"), list):
            r["rows"] = {k: len(v) for k, v in new.items() if isinstance(v, list)}
            r["canonical_records_sha256_excl_ms"] = canonical_sha(new["records"], {"ms"})
        pub = PUBLISHED.get((name, o))
        if pub:
            r["published_sha256_of_missing_original"] = pub
            r["status"] = "BYTE_IDENTICAL_TO_PUBLISHED_HASH" if pub == r["sha256_regenerated"] else "HASH_DIFFERS_NO_ORIGINAL_TO_COMPARE"
        elif arch:
            orig = EV / arch / o
            ref = json.loads(orig.read_text()); t = TIMING | ({"fits"} if name.startswith("5f3d4d") else set())
            r["sha256_original"] = sha(orig); r["byte_identical"] = r["sha256_original"] == r["sha256_regenerated"]
            r["whole_file"] = compare(ref, new, t)
            r["by_section"] = {k: {a: v for a, v in compare(ref[k], new.get(k), t).items() if a in ("status", "scalars", "exact", "strict", "outside_strict")}
                               for k in ref if isinstance(ref[k], (list, dict)) and k not in t}
            r["status"] = r["whole_file"]["status"]
        rep["outputs"][o] = r
        print("   ", o, r["status"], {k: v["status"] for k, v in r.get("by_section", {}).items()}, "byte_identical" if r.get("byte_identical") else "", flush=True)
    (work / "replay_report.json").write_text(json.dumps(rep, indent=1))
