#!/usr/bin/env python3
"""One line per campaign: best learned component against the strongest NON-LEARNED control that receives
the same information.  Every number is read from the archived JSON (or the verified regeneration of the
primary 5f.3d/4d campaign).  No statistics are added here.
usage: synthesis_learned_vs_control.py GCG01_CHECKOUT EVIDENCE REPLAY_PY TRIVIAL_CONTROLS.json OUT.json
"""
import json, pathlib, sys
import numpy as np
CK, EV, RP, TC, OUT = map(pathlib.Path, sys.argv[1:6]); G = CK / "g34"; rows = []
J = lambda p: json.loads(pathlib.Path(p).read_text())
def pick(S, f, **k): v = [x[f] for x in S if all(x.get(a) == b for a, b in k.items())]; assert len(v) == 1, (f, k, len(v)); return float(v[0])
def avg(R, f, **k): v = [x[f] for x in R if all(x.get(a) == b for a, b in k.items())]; assert v, k; return float(np.mean(v))
def add(c, metric, ln, lv, cn, cv, effort, verdict): rows.append(dict(campaign=c, metric=metric, learned=ln, learned_value=lv, control=cn, control_value=cv, effort=effort, learned_better_on_quality=bool(lv < cv - 1e-12), verdict=verdict))

s = J(G / "hybrid_bound_control_results.json")["summary"]
for sp in ("validation", "shift"):
    a, b = pick(s, "q", split=sp, mode="CERTIFIED"), pick(s, "q", split=sp, mode="BOUND_ONLY")
    add(f"G3.4a {sp}", "recursive Q evaluations at zero regret", "CERTIFIED (learned order)", a, "BOUND_ONLY", b, f"{100*(a/b-1):+.1f}% evaluations; no timing", "small saving, reversed in G3.4b")
o = J(G / "optimized_search_results.json"); t = o["timingSummary"]; modes = sorted({x["mode"] for x in t}); lm = [m for m in modes if "LEARN" in m.upper()][0]; bm = [m for m in modes if "BOUND" in m.upper()][0]
for h in (1, 3, 5): a, b = pick(t, "meanMsPerCall", h=h, mode=lm), pick(t, "meanMsPerCall", h=h, mode=bm); add(f"G3.4b H{h}", "ms per root decision at zero regret", lm, a, bm, b, f"{100*(a/b-1):+.1f}% time", "learned slower")
c1 = J(G / "catalogue_scale_results.json"); s = c1["summary"]; tm = c1["timingSummary"]; r = pick(tm, "meanMs", n=96, mode="LEARNED") / pick(tm, "meanMs", n=96, mode="LOOKAHEAD")
for sp in ("validation", "shift"): add(f"G3.4c.1 {sp}", "root regret, 96 actions, k=4", "LEARNED", pick(s, "regret", split=sp, n=96, h=2, mode="LEARNED", k=4), "LOOKAHEAD", pick(s, "regret", split=sp, n=96, h=2, mode="LOOKAHEAD", k=4), f"learned {r:.2f}x slower", "mixed quality, slower")
s = J(G / "costly_evaluator_results.json")["summary"]; sps = sorted({x["split"] for x in s})
for sp in sps: add(f"G3.4c.2 {sp}", "root regret, 96 actions, k=4", "LEARNED", pick(s, "regret", split=sp, n=96, h=2, mode="LEARNED", k=4), "PROXY (analytic)", pick(s, "regret", split=sp, n=96, h=2, mode="PROXY", k=4), f"queries {pick(s,'queries',split=sp,n=96,h=2,mode='LEARNED',k=4):.0f} vs {pick(s,'queries',split=sp,n=96,h=2,mode='PROXY',k=4):.0f}", "mixed quality, more queries")
s = J(G / "misspecification_results.json")["summary"]; kinds = sorted({x["kind"] for x in s}); nk = [k for k in kinds if k.lower().startswith("neural") and "margin" not in k.lower()][0]; bk = [k for k in kinds if k.lower().startswith("beta") and "margin" not in k.lower()][0]
for sp in sorted({x["split"] for x in s}):
    for n in (8, 32): add(f"G3.4c.3 {sp} n={n}", "actual expected loss", nk, pick(s, "loss", split=sp, n=n, kind=nk), bk + " (shrinkage)", pick(s, "loss", split=sp, n=n, kind=bk), "n/a", "")
s = J(G / "shadow_router_results.json")["summary"]
for k in ("LINEAR", "NEURAL"): add("G3.4c.5a (one-step, shadow)", "local regret", k, pick(s, "regret", regime="all", kind=k), "ANALYTIC", pick(s, "regret", regime="all", kind="ANALYTIC"), "label cost not counted", "local gain only")
s = J(G / "closed_router_results.json")["summary"]
for k in ("LINEAR", "NEURAL"): add("G3.4c.5b (closed loop)", "total cost per period", k, pick(s, "cost", regime="all", kind=k), "PERIODIC6", pick(s, "cost", regime="all", kind="PERIODIC6"), "", "local gain of 5a does not transfer")
R = J(EV / "GCG01_5f_parallel_pilots/5f_parallel_A.json")["records"]
for n in (8, 16, 32, 48): add(f"5f.3a N={n}", "gap to MILP", "ML_PREFIX", avg(R, "gap", n=n, method="ML_PREFIX"), "GREEDY", avg(R, "gap", n=n, method="GREEDY"), f"median ms {np.median([x['ms'] for x in R if x['n']==n and x['method']=='ML_PREFIX']):.3f} vs {np.median([x['ms'] for x in R if x['n']==n and x['method']=='GREEDY']):.3f}", "")
R = J(EV / "GCG01_5f_rework_parallel/5f_rework_A.json")["records"]
for n in (16, 32, 48):
    for b in (16, 64): add(f"5f.3b N={n} budget={b}", "gap to MILP", "LEARNED order", avg(R, "gap", n=n, budget=b, mode="LEARNED"), "MARGINAL order", avg(R, "gap", n=n, budget=b, mode="MARGINAL"), "same score budget", "")
def seq(name, path, ks):
    R = J(path)["records"]
    for h in (4, 5):
        for reg in ("matched", "goal_shift"): add(f"{name} H{h} {reg}", "root regret, one exact branch", "ML", avg(R, "regret", h=h, regime=reg, k=1, mode="ML"), "MPC2", avg(R, "regret", h=h, regime=reg, k=1, mode="MPC2"), f"ms {avg(R,'ms',h=h,regime=reg,k=1,mode='ML'):.2f} vs {avg(R,'ms',h=h,regime=reg,k=1,mode='MPC2'):.2f}", "")
seq("5f.3c", EV / "GCG01_5f_rework2_parallel/5f_rework2_A.json", 1); seq("supplement A", EV / "GCG01_2026-12-17_supplement/5f_rework3_A.json", 1)
R = J(RP / "5f3d4d_primary_rework3/5f_rework3_A.json")["records"]
for h, cap in ((4, 64), (4, 256), (5, 64), (5, 256), (5, 100000)):
    for reg in ("matched", "goal_shift"): add(f"5f.3d H{h} cap={cap} {reg}", "roll-out regret", "ML root order", avg(R, "regret", h=h, regime=reg, cap=cap, mode="ML"), "BOUND", avg(R, "regret", h=h, regime=reg, cap=cap, mode="BOUND"), f"nodes {avg(R,'nodes',h=h,regime=reg,cap=cap,mode='ML'):.0f} vs {avg(R,'nodes',h=h,regime=reg,cap=cap,mode='BOUND'):.0f}", "")
R = J(EV / "GCG01_E1_parallel_2026-12-17/A_results.json")["records"]
for n in (1, 3, 5): add(f"E1-A {2*n+1} actions", "root regret, one exact branch", "LEARNED", avg(R, "regret", n=n, cap=1, mode="LEARNED"), "exact at effective horizon (=MPC2 ranking pass)", 0.0, f"nodes {avg(R,'nodes',n=n,cap=1,mode='LEARNED'):.1f} vs {avg(R,'rank_nodes',n=n,cap=1,mode='MPC2'):.1f} (reported MPC2: {avg(R,'nodes',n=n,cap=1,mode='MPC2'):.1f})", "control is exact and certified")
R = J(EV / "GCG01_AEF_2026-12-17/A_next.json")["records"]
for n in (1, 3, 5):
    for cap in (128, 512): add(f"A_next {2*n+1} actions cap={cap}", "root regret", "LEARNED", avg(R, "regret", n=n, cap=cap, mode="LEARNED"), "MPC1", avg(R, "regret", n=n, cap=cap, mode="MPC1"), f"ms {avg(R,'ms',n=n,cap=cap,mode='LEARNED'):.2f} vs {avg(R,'ms',n=n,cap=cap,mode='MPC1'):.2f}", "")
T = J(TC)
for k, v in T.items():
    if k != "SUMMARY": add(k, "regret", v["best_learned"], v["best_learned_regret"], "MPC1", v["MPC1"], f"TERMINAL rule {v['TERMINAL']:.4f}", "")
for x in rows: print(f"{x['campaign']:38s} {x['metric'][:38]:38s} {x['learned'][:22]:22s} {x['learned_value']:.6f}  |  {x['control'][:30]:30s} {x['control_value']:.6f}  {'LEARNED<' if x['learned_better_on_quality'] else '        '} {x['effort']}")

# How MPC2 was scored in A_next: its ranking pass (two-step look-ahead, budget 2) is already the exact solution.
acc = {}
for n in (1, 3, 5):
    for cap in (128, 512):
        q = [x for x in R if x["n"] == n and x["cap"] == cap and x["mode"] == "MPC2"]; known = [x for x in q if x["rank_nodes"] > 0]
        acc[f"{2*n+1} actions cap={cap}"] = dict(families=len(q), exact_solution_known_after_ranking=len(known), interrupted_while_re_evaluating_it=sum(x["interrupted"] for x in known),
            mean_ranking_states=float(np.mean([x["rank_nodes"] for x in q])), regret_charged=float(np.mean([x["regret"] for x in q])), families_charged_regret_although_solution_known=sum(x["regret"] > 1e-9 for x in known))
print("\nMPC2 accounting in A_next"); [print("  ", k, v) for k, v in acc.items()]
OUT.write_text(json.dumps(dict(rows=rows, A_next_MPC2_accounting=acc), indent=1))
