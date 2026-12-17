#!/usr/bin/env python3
"""Root cause of the two 'strict' failures (pair distances) reported by the project.

Re-runs axis B of rework_parallel.py and rework2_parallel.py (unchanged sources) under
different CPU instruction-set dispatch settings and counts, for each setting, how many of
the ORIGINAL archived distances are reproduced bit for bit.  Verification only: same code,
same seeds, same data; only the floating-point kernels change.

usage: rootcause_distance.py G34_DIR EVIDENCE_ROOT OUT.json
"""
import json, os, pathlib, subprocess, sys, tempfile

G, EV, OUT = map(pathlib.Path, sys.argv[1:4])
CASES = {"rework_parallel": ("GCG01_5f_rework_parallel/5f_rework_B.json", ["parallel_pilots.py", "rework_parallel.py"]),
         "rework2_parallel": ("GCG01_5f_rework2_parallel/5f_rework2_B.json", ["parallel_pilots.py", "rework_parallel.py", "rework2_parallel.py"])}
SETTINGS = {
    "auto (this host)": {},
    "ATEN=avx512": {"ATEN_CPU_CAPABILITY": "avx512"},
    "ATEN=avx2": {"ATEN_CPU_CAPABILITY": "avx2"},
    "ATEN=default": {"ATEN_CPU_CAPABILITY": "default"},
    "MKL=AVX2": {"MKL_ENABLE_INSTRUCTIONS": "AVX2"},
    "MKL=AVX2 ATEN=avx2": {"MKL_ENABLE_INSTRUCTIONS": "AVX2", "ATEN_CPU_CAPABILITY": "avx2"},
    "MKL_CBWR=COMPATIBLE": {"MKL_CBWR": "COMPATIBLE"},
    "oneDNN=AVX2": {"ONEDNN_MAX_CPU_ISA": "AVX2"},
    "MKL=AVX2 ATEN=avx2 oneDNN=AVX2 OPENBLAS=Haswell": {"MKL_ENABLE_INSTRUCTIONS": "AVX2", "ATEN_CPU_CAPABILITY": "avx2",
                                                        "ONEDNN_MAX_CPU_ISA": "AVX2", "OPENBLAS_CORETYPE": "Haswell"},
}
base = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME", "LANG", "VIRTUAL_ENV")}
base |= {"OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PYTHONHASHSEED": "0"}
rep = {}
for mod, (orig, files) in CASES.items():
    ref = json.loads((EV / orig).read_text()); rep[mod] = {}
    for label, extra in SETTINGS.items():
        with tempfile.TemporaryDirectory() as td:
            td = pathlib.Path(td)
            for f in files:
                (td / f).write_bytes((G / f).read_bytes())
            code = f"import json,{mod} as m;json.dump(m.B(),open('b.json','w'))"
            p = subprocess.run([sys.executable, "-c", code], cwd=td, env=base | extra, capture_output=True, text=True)
            if p.returncode:
                rep[mod][label] = {"error": p.stderr[-400:]}; print(mod, label, "ERROR", p.stderr[-200:]); continue
            new = json.loads((td / "b.json").read_text())
        a, b = ref["pairs"], new["pairs"]
        dist = [(x["distance"], y["distance"]) for x, y in zip(a, b)]
        other = sum({k: v for k, v in x.items() if k != "distance"} != {k: v for k, v in y.items() if k != "distance"} for x, y in zip(a, b))
        rep[mod][label] = {"pairs": len(a), "distance_bit_identical_to_original": sum(x == y for x, y in dist),
                           "max_abs_difference": max(abs(x - y) for x, y in dist), "other_pair_fields_changed": other,
                           "rollout_records_identical": ref["records"] == new["records"]}
        print(mod, "|", label, "|", rep[mod][label], flush=True)
OUT.write_text(json.dumps(rep, indent=1))
