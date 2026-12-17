#!/usr/bin/env python3
"""Primary S1 / 5f.3d / 5f.4d campaign (archive lost): every table cell of the published report against the
data regenerated from GitHub.  Wall-clock columns are skipped.
usage: check_primary_tables.py GCG01_CHECKOUT REPLAY_PY OUT.json"""
import json, pathlib, statistics as st, sys
CK, RP, OUT = map(pathlib.Path, sys.argv[1:4]); L = lambda p: json.loads((RP / p).read_text())
text = (CK / "g34/G34C5F3D_4D_SPECTRAL_REPORT.md").read_text()
A, B, S = L("5f3d4d_primary_rework3/5f_rework3_A.json")["records"], L("5f3d4d_primary_rework3/5f_rework3_B.json"), L("S1_primary_spectral/spectral_transfer.json")["records"]
cells = []; mean = lambda R, f, **k: st.mean([r[f] for r in R if all(r[a] == b for a, b in k.items())])
def check(printed, value, where):
    p = printed.strip().rstrip("%"); d = len(p.split(".")[1]) if "." in p else 0
    cells.append(dict(where=where, printed=printed, regenerated=value, match=abs(float(p) - value) <= .5000001 * 10 ** -d))
rows = [[x.strip() for x in l.strip().strip("|").split("|")] for l in text.splitlines() if l.strip().startswith("|") and not set(l) <= set("|-: ")]
REG = {"matched": "matched", "goal shift": "goal_shift"}
for r in rows:
    if len(r) == 9 and r[0] in "45" and r[1] in REG:
        k = dict(h=int(r[0]), regime=REG[r[1]], cap=int(r[2]))
        for x, f, mo in ((r[3], "regret", "BOUND"), (r[4], "regret", "ML"), (r[5], "nodes", "BOUND"), (r[6], "nodes", "ML")): check(x, mean(A, f, mode=mo, **k), f"5f.3d H{r[0]} {r[1]} cap {r[2]} {mo} {f}")
    elif len(r) == 4 and r[0] in ("MPC1", "RAW", "Q", "JOINT", "JOINT_RANDOM", "JOINT_PAIR"):
        for x, g in zip(r[1:], ("matched", "goal_shift", "audit_shift")): check(x, mean(B["records"], "regret", mode=r[0], regime=g), f"5f.4d {r[0]} {g}")
    elif len(r) == 6 and r[0] in ("reliability", "goal", "history", "audit cost"):
        for x, g in zip(r[1:], ("JOINT", "JOINT_RANDOM", "JOINT_PAIR", "RAW", "Q")): check(x, 100 * mean(B["pairs"], "both_optimal", mode=g, kind=r[0].replace(" ", "_"), positive=1), f"5f.4d pairs {r[0]} {g}")
    elif len(r) == 7 and r[0] in "124" and r[2] in ("PCA", "TCCA") and r[1] in ("stable", "unpredictable"):
        k = dict(k=int(r[0]), stable=r[1] == "stable", method=r[2])
        for x, f, g in ((r[3], "regret", 0), (r[4], "regret", 1), (r[5], "recall", 1), (r[6], "prediction_mse", 0)): check(x, mean(S, f, goal=g, **k), f"S1 k{r[0]} {r[1]} {r[2]} {f}")
print("cells checked", len(cells), "matching", sum(c["match"] for c in cells)); [print("DIFF", c) for c in cells if not c["match"]]
OUT.write_text(json.dumps(cells, indent=1))
