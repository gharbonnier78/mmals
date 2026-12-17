#!/usr/bin/env python3
"""Which simple controls are missing from axis B and from S-E?  (check of the comparators, no training)

On the SAME test families as each archived campaign, evaluates two references that use no more
information than the learned policies:
   TERMINAL - take the cheaper admissible terminal action (GO or HOLD) at once.  It needs only inputs the
              networks receive (physical risk, bad loss, HOLD loss, cap) and the admissibility mask they are
              given.  It is the B0 control of G3.1/G3.2, absent from all later Python campaigns.
   MPC2     - two-step look-ahead; exact by construction because the AUDIT/MITIGATE budget is B<=2.
usage: audit_trivial_controls.py EVIDENCE REPLAY_PY OUT.json
"""
import json, pathlib, sys
from collections import defaultdict
import numpy as np
from scipy.stats import t as tdist
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gcg_model import data, family, shift, solve
EV, RP, OUT = map(pathlib.Path, sys.argv[1:4]); rep = {}
L = lambda p: json.loads(pathlib.Path(p).read_text())["records"]


def ci(d):
    d = np.asarray(d, float); h = tdist.ppf(.975, len(d) - 1) * d.std(ddof=1) / np.sqrt(len(d)); return [round(float(v), 6) for v in (d.mean(), d.mean() - h, d.mean() + h)]


def show(key, T, M1, M2, learned):
    """learned: mode -> per-unit regret, same unit order as T (unit = test family, neural seeds averaged)."""
    best = min(learned, key=lambda m: learned[m].mean())
    rep[key] = dict(units=len(T), TERMINAL=float(T.mean()), MPC1=float(M1), MPC2=float(np.mean(M2)), best_learned=best, best_learned_regret=float(learned[best].mean()),
                    learned={m: round(float(v.mean()), 6) for m, v in sorted(learned.items())}, TERMINAL_minus_best_learned_ci95=ci(T - learned[best]),
                    every_learned_mode_worse_than_TERMINAL=all(v.mean() > T.mean() for v in learned.values()))
    x = rep[key]; print(f"{key:30s} TERMINAL={x['TERMINAL']:.6f} MPC1={x['MPC1']:.6f} MPC2={x['MPC2']:.6f} best learned={best}:{x['best_learned_regret']:.6f} diff={x['TERMINAL_minus_best_learned_ci95']} all learned worse: {x['every_learned_mode_worse_than_TERMINAL']}")


# axis B: full roll-outs from the root (H3, B2)
CAMP = {"5f.4a": (202612195, 50, EV / "GCG01_5f_parallel_pilots/5f_parallel_B.json"), "5f.4b": (202612223, 60, EV / "GCG01_5f_rework_parallel/5f_rework_B.json"),
        "5f.4c": (202612234, 60, EV / "GCG01_5f_rework2_parallel/5f_rework2_B.json"), "5f.4d primary": (202612254, 60, RP / "5f3d4d_primary_rework3/5f_rework3_B.json"),
        "5f.4d supplement": (202612244, 60, EV / "GCG01_2026-12-17_supplement/5f_rework3_B.json")}
for name, (seed, n, path) in CAMP.items():
    R = L(path); r = np.random.default_rng(seed); fam = [family(r) for _ in range(n)]
    for reg in (("matched",) if name == "5f.4a" else ("matched", "goal_shift", "audit_shift")):
        rr = [x for x in R if x.get("regime", "matched") == reg]; g = defaultdict(lambda: defaultdict(list)); [g[x["mode"]][x["family"]].append(x["regret"]) for x in rr]
        T, M2 = [], []
        for b, c0 in fam:
            c = shift(c0, reg); q = solve(b, c, 3, 2); T.append(min(q[0], q[1]) - q.min()); M2.append(q[int(np.argmin(solve(b, c, 2, 2)))] - q.min())
        show(f"{name} | {reg}", np.array(T), np.mean([np.mean(v) for v in g["MPC1"].values()]), M2, {m: np.array([np.mean(g[m][i]) for i in range(n)]) for m in g if m not in ("EXACT", "MPC1", "MPC3")})

# S-E: first action after one audit, DIRECT planner, k=2 spectral modes and the RAW/BELIEF_RAW/CONTEXT ridges
for name, path, base, seeds, n, H, B, aef in (("E1", "GCG01_E1_parallel_2026-12-17/E_results.json", 202612320, 5, 60, 2, 1, False), ("E2", "GCG01_E1_parallel_2026-12-17/E_rework_results.json", 202612370, 5, 60, 3, 2, False), ("E_next", "GCG01_AEF_2026-12-17/E_next.json", 202612420, 3, 40, 3, 2, True)):
    R = L(EV / path)
    for reg in ("matched", "goal", "audit"):
        g = defaultdict(dict); [g[x["mode"]].__setitem__((x["seed"], x["family"]), x["regret"]) for x in R if x["regime"] == reg and (x["planner"] == "REFERENCE" or x["planner"] == "DIRECT" and x["k"] != 6)]
        T, M2, keys = [], [], []
        for s in range(seeds):
            for i, w in enumerate(data(base + s, n, reg, H, B, temporal=aef, aef=aef)):
                q = w["q"]; T.append(min(q[0], q[1]) - q.min()); M2.append(q[int(np.argmin(solve(w["b"], w["c"], 2, B)))] - q.min()); keys.append((s, i))
        show(f"{name} DIRECT | {reg}", np.array(T), np.mean([g["MPC1"][k] for k in keys]), M2, {m: np.array([g[m][k] for k in keys]) for m in g if m not in ("EXACT", "MPC1")})

ax = {k: v for k, v in rep.items() if k.startswith("5f")}; se = {k: v for k, v in rep.items() if not k.startswith("5f")}
S = lambda d: dict(cells=len(d), all_learned_worse_than_TERMINAL=sum(v["every_learned_mode_worse_than_TERMINAL"] for v in d.values()),
                   TERMINAL_better_with_CI_excluding_0=sum(v["TERMINAL_minus_best_learned_ci95"][2] < 0 for v in d.values()), best_learned_better_with_CI_excluding_0=sum(v["TERMINAL_minus_best_learned_ci95"][1] > 0 for v in d.values()),
                   cells_where_a_learned_mode_beats_MPC1=sum(v["best_learned_regret"] < v["MPC1"] for v in d.values()), max_MPC2_regret=max(v["MPC2"] for v in d.values()))
rep["SUMMARY"] = {"axis B (roll-outs)": S(ax), "S-E (first action, DIRECT)": S(se)}; print(json.dumps(rep["SUMMARY"], indent=1)); OUT.write_text(json.dumps(rep, indent=1))
