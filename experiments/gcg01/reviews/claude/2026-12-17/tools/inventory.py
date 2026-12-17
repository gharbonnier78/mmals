#!/usr/bin/env python3
"""Counts quoted in the review that no other step produces: rows per campaign, documentation links, code metrics,
tests and CI, timeline, S0.3 compression counts, and the one figure label that is rounded twice.
usage: inventory.py GCG01_CHECKOUT EXTRACTED_EVIDENCE RAW_DEFAULT RAW_NODE OUT.json"""
import json, pathlib, re, subprocess, sys
CK, EV, RAW, NODE, OUT = map(pathlib.Path, sys.argv[1:6]); L = lambda p: json.loads(p.read_text()); res = {}

# 1. rows
camp = {"5f.1c MILP": ["5f1c_milp"], "5f.2 / 5f.3a / 5f.4a": ["5f2_parallel_pilots"], "5f.3b / 5f.4b": ["5f3b4b_rework"], "5f.3c / 5f.4c": ["5f3c4c_rework2"], "S-A/B/C primary": ["S1_primary_spectral"],
        "5f.3d / 5f.4d primary": ["5f3d4d_primary_rework3"], "Supplement, spectral": ["supplement_spectral"], "Supplement, A and B": ["supplement_rework3"], "E1, E2 and catalogue": ["E1_E2_factorial"], "A/E/F and projection": ["AEF_next"]}
rows = {c: {f.name: len(L(f)["records"]) for d in ds for f in sorted((RAW / d).glob("*.json")) if f.name != "replay_report.json"} for c, ds in camp.items()}
res["primary_rows_replayed"] = {c: sum(v.values()) for c, v in rows.items()}; res["primary_rows_replayed_total"] = sum(res["primary_rows_replayed"].values()); res["primary_rows_per_file"] = rows
zips = [d for d in sorted(EV.iterdir()) if d.is_dir() and d.name.startswith("GCG01")]; tot = {"records": 0, "pairs": 0, "spectra": 0}
for d in zips:
    for f in d.rglob("*.json"):
        j = L(f)
        for k in tot: tot[k] += len(j[k]) if isinstance(j.get(k), list) else 0
res["original_zip_files"] = dict(files=len(zips), **tot, records_and_pairs=tot["records"] + tot["pairs"])
cases = L(NODE / "node_replay_report.json")["cases"].values(); res["node"] = dict(scripts=len(cases), values=sum(c["scalars"] for c in cases), outside_strict=sum(c["outside_strict"] for c in cases), timing_values=sum(c["timing_scalars"] for c in cases))

# 2. relative links of the documentation
docs = sorted(CK.rglob("*.md")); n = 0; broken = []
for m in docs:
    for t in re.findall(r"\]\(([^)\s]+)\)", m.read_text()):
        if re.match(r"[a-z]+:|#", t): continue
        n += 1; target = t.split("#")[0]
        if not (m.parent / target).exists(): broken.append(f"{m.relative_to(CK)} -> {t}")
res["documentation"] = dict(markdown_files=len(docs), words=sum(len(m.read_text().split()) for m in docs), relative_links=n, broken=broken,
                            longest_one_line_paragraph_words=max(len(l.split()) for m in docs for l in m.read_text().splitlines() if "|" not in l))

# 3. code
for ext in ("py", "mjs"):
    fs = [f for f in CK.rglob(f"*.{ext}") if "node_modules" not in f.parts]; ls = [l for f in fs for l in f.read_text().splitlines()]
    res[f"code_{ext}"] = dict(files=len(fs), lines=len(ls), longest_line=max(map(len, ls)), share_over_120=round(sum(len(l) > 120 for l in ls) / len(ls), 3), comment_lines=sum(l.strip().startswith(("#", "//")) for l in ls))
root = CK.parent.parent; res["test_files"] = [str(p.relative_to(CK)) for p in CK.rglob("*") if re.search(r"(^test_|_test\.|\.test\.|\.spec\.)", p.name)]
wf = root / ".github/workflows"; res["ci_workflows_mentioning_gcg01"] = [p.name for p in wf.glob("*") if "gcg01" in p.read_text().lower()] if wf.exists() else []
git = lambda *a: subprocess.run(["git", "-C", str(CK), *a], capture_output=True, text=True).stdout.strip()
res["timeline"] = dict(charter=git("log", "-1", "--format=%h %ad", "--date=iso", "c765a7f"), reference=git("log", "-1", "--format=%h %ad", "--date=iso", "d5e1a5a"), commits_charter_to_reference=git("rev-list", "--count", "c765a7f^..d5e1a5a"))

# 4. figure of 5f.4c
p = L(EV / "GCG01_5f_rework2_parallel/5f_rework2_B.json")["pairs"]; v = [x["both_optimal"] for x in p if x["mode"] == "JOINT_PAIR" and x["kind"] == "goal" and x["cross_regret"] > 1e-9]
res["figure_5f4c_goal_label"] = dict(printed="62.8 %", recomputed_percent=100 * sum(v) / len(v), rows=len(v))
OUT.write_text(json.dumps(res, indent=1)); print(json.dumps({k: x for k, x in res.items() if k != "primary_rows_per_file"}, indent=1))
