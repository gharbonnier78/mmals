#!/usr/bin/env python3
"""Independent checks of the mathematical foundations and of data hygiene (no training, no new campaign).

 1. S0.3 JavaScript oracle re-solved in exact rational arithmetic in another language (2 160 values).
 2. Robust interval planner of 5f.1a (EXACT, MPC1, MPC3; H8 and H16, B6) re-implemented and re-evaluated.
 3. Fisher exact p-values of the drift monitors against scipy's hypergeometric law.
 4. Full-observation relaxation used as branch-and-bound certificate (5f.3d): is it always a lower bound?
 5. Cross-regret counterexample (triangle inequality, indefinite exponential kernel).
 6. Train/test separation of every Python campaign, and seed re-use across campaigns.
 7. How much of the 'decision pair' gain is obtained by random pairs.
 8. Direction of the headline timing statements on this machine.
usage: independent_foundations.py GCG01_CHECKOUT EVIDENCE REPLAY_PY NODE OUT.json
"""
import itertools, json, math, pathlib, subprocess, sys, tempfile
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
import numpy as np
from scipy.stats import hypergeom, t as tdist
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import gcg_model as M
CK, EV, RP, NODE, OUT = (pathlib.Path(p) for p in sys.argv[1:6]); rep = {}
L = lambda p: json.loads(pathlib.Path(p).read_text())

# 1 ------------------------------------------------------------------------------------------
S = L(CK / "s0/s03_oracle_results.json"); A = ["GO", "NO_GO", "ABSTAIN", "CHEAP", "EXPENSIVE", "MITIGATE"]; n = diff = 0; worst = 0.0; lossy = defaultdict(int)
for fam in S["details"]:
    c = fam["config"]; fx = lambda v: F(float(v)); U, N0, AB, rp, ga, ba, ea, mr = (fx(c[k]) for k in ("unsafe", "noGo", "abstain", "repair", "goodAcc", "badAcc", "expAcc", "maxRisk"))
    co = {k: fx(v) for k, v in c["costs"].items()}; noint = c["regime"] == "no_intervention"
    @lru_cache(None)
    def V(m, h):                                   # m = (good/reliable, good/degraded, bad/reliable, bad/degraded), unnormalised
        T = sum(m); bad = m[2] + m[3]
        if not T: return F(0), None
        q = {}
        if bad <= (mr + F(1, 10 ** 12)) * T: q["GO"] = U * bad
        q["NO_GO"] = N0 * (T - bad); q["ABSTAIN"] = AB * T
        if h:
            for a in ("CHEAP", "EXPENSIVE"):
                acc = (ea, ea) if a == "EXPENSIVE" else (ga, ba)
                pos = (m[0] * (1 - acc[0]), m[1] * (1 - acc[1]), m[2] * acc[0], m[3] * acc[1]); q[a] = co[a] * T + V(pos, h - 1)[0] + V(tuple(x - y for x, y in zip(m, pos)), h - 1)[0]
            if not noint: q["MITIGATE"] = co["MITIGATE"] * T + V((m[0] + rp * m[2], m[1] + rp * m[3], m[2] * (1 - rp), m[3] * (1 - rp)), h - 1)[0]
        a = min((k for k in A if k in q), key=lambda k: (q[k], A.index(k))); return q[a], a
    p, w = fx(fam["p"]), fx(fam["w"]); ctx = dict(reliable=(1 - p, F(0), p, F(0)), degraded=(F(0), 1 - p, F(0), p)); ctx["pooled"] = tuple(w * x + (1 - w) * y for x, y in zip(ctx["reliable"], ctx["degraded"]))
    for hz in fam["horizons"]:
        own = {}
        for v in hz["values"]:
            m = ctx[v["context"]]; val, a = V(m, hz["h"]); own[v["context"]] = val; worst = max(worst, abs(float(val) - v["value"])); diff += a != v["a"]; n += 1
        lossy[f"H={hz['h']}"] += own["pooled"] - (w * own["reliable"] + (1 - w) * own["degraded"]) > F(1, 10 ** 9)
rep["S0.3_oracle"] = dict(values=n, max_abs_difference=worst, different_optimal_actions=diff, families=len(S["details"]), families_where_erasing_evidence_quality_costs_value=dict(lossy)); print("1.", rep["S0.3_oracle"])

# 2 ------------------------------------------------------------------------------------------
def lcg(seed):
    s = seed
    while True: s = (s * 1664525 + 1013904223) & 0xFFFFFFFF; yield s / 4294967296
g = lcg(202612181); u = lambda a, b: a + (b - a) * next(g); clip = lambda x: max(.01, min(.99, x)); fams = []
for _ in range(6):
    c = {k: u(*r) for k, r in (("h", (.04, .22)), ("s", (.76, .94)), ("t", (.76, .94)), ("e", (.83, .97)), ("gl", (.03, .18)), ("bl", (.55, 2.1)), ("hl", (.25, .95)), ("rc", (.12, .75)), ("ac", (.015, .14)), ("gr", (.001, .025)), ("br", (.20, .65)), ("cap", (.04, .18)), ("p0", (.03, .45)))}
    c["gr"] = min(c["gr"], c["cap"] / 2); bx = {k: (clip(c[k] - d), clip(c[k] + d)) for k, d in (("h", .055), ("s", .07), ("t", .07), ("e", .07))}
    ins = dict(c); [ins.__setitem__(k, u(c[k], bx[k][1]) if k == "h" else u(bx[k][0], c[k])) for k in ("h", "s", "t", "e")]
    out = dict(c); out["h"] = clip(bx["h"][1] + u(.08, .18)); out["s"] = clip(bx["s"][0] - u(.04, .12)); out["t"] = clip(bx["t"][0] - u(.04, .12)); out["e"] = clip(bx["e"][0] - u(.08, .18)); fams.append((c, bx, dict(matched=c, inside=ins, outside=out)))
def odds(p, lr): return p * lr / (p * lr + 1 - p)
def make(c, bx):
    hr = lambda q: c["gr"] + (c["br"] - c["gr"]) * q; ls = lambda q: c["gl"] + (c["bl"] - c["gl"]) * q; dr = lambda q, h: q + (1 - q) * h
    def nxt(p, l, v, a, o=None):
        if a == "A":
            if o: return odds(p, c["s"] / (1 - c["t"])), odds(l, bx["s"][0] / (1 - bx["t"][0])), odds(v, bx["s"][1] / (1 - bx["t"][1]))
            return odds(p, (1 - c["s"]) / c["t"]), odds(l, (1 - bx["s"][1]) / bx["t"][1]), odds(v, (1 - bx["s"][0]) / bx["t"][0])
        if a == "R": p, l, v = p * (1 - c["e"]), l * (1 - bx["e"][1]), v * (1 - bx["e"][0])
        return dr(p, c["h"]), dr(l, bx["h"][0]), dr(v, bx["h"][1])
    def ok(a, b, v, can): return hr(v) <= c["cap"] if a == "K" else b >= 3 and hr(v * (1 - bx["e"][0])) <= c["cap"] if a == "R" else can and b >= 1 if a == "A" else True
    @lru_cache(None)
    def J(h, b, p, l, v, can):
        if not h: return 0., None
        best = (math.inf, None)
        for a in "KHRA":
            if not ok(a, b, v, can): continue
            if a == "A": pp = p * c["s"] + (1 - p) * (1 - c["t"]); x = c["ac"] + pp * J(h, b - 1, *nxt(p, l, v, a, 1), False)[0] + (1 - pp) * J(h, b - 1, *nxt(p, l, v, a, 0), False)[0]
            else: x = {"K": ls(p), "H": c["hl"], "R": c["rc"] + ls(p * (1 - c["e"]))}[a] + J(h - 1, b - 3 * (a == "R"), *nxt(p, l, v, a), True)[0]
            if x < best[0] - 1e-12: best = (x, a)
        return best
    return J, nxt
def run(c, bx, tr, H, B, look):
    J, nxt = make(c, bx)
    def walk(h, b, p, l, v, g_, d, can):
        m = g_ + d
        if not h or not m: return np.zeros(2)
        a = J(min(h, look), b, p, l, v, can)[1]
        if a == "A": return np.array([m * tr["ac"], 0]) + walk(h, b - 1, *nxt(p, l, v, a, 1), g_ * (1 - tr["t"]), d * tr["s"], False) + walk(h, b - 1, *nxt(p, l, v, a, 0), g_ * tr["t"], d * (1 - tr["s"]), False)
        cost = viol = 0.
        if a == "R": g_, d = g_ + d * tr["e"], d * (1 - tr["e"]); cost += m * tr["rc"]
        if a == "H": cost += m * tr["hl"]
        else: cost += g_ * tr["gl"] + d * tr["bl"]; viol += m * (tr["gr"] + (tr["br"] - tr["gr"]) * d / m > tr["cap"] + 1e-10)
        return np.array([cost, viol]) + walk(h - 1, b - 3 * (a == "R"), *nxt(p, l, v, a), g_ * (1 - tr["h"]), d + g_ * tr["h"], True)
    return walk(H, B, c["p0"], c["p0"], c["p0"], 1 - c["p0"], c["p0"], True) / H
C1 = {(r["H"], r["B"], r["family"], r["mode"]): r for r in L(CK / "g34/classical_limits_results.json")["records"]}; w = 0.0; n = 0
for H, look, mode in ((8, 99, "EXACT"), (8, 1, "MPC1"), (8, 3, "MPC3"), (16, 1, "MPC1"), (16, 3, "MPC3")):
    for i, (c, bx, tr) in enumerate(fams):
        for reg, tt in tr.items():
            v = run(c, bx, tt, H, 6, look); o = C1[H, 6, i, mode]["results"][reg]; w = max(w, abs(v[0] - o["lossPerPeriod"]), abs(v[1] - o["violation"])); n += 1
rep["5f.1a_robust_planner"] = dict(policy_evaluations=n, methods="EXACT H8, MPC1/MPC3 H8 and H16, B6, three truths", max_abs_difference_loss_or_violation=w); print("2.", rep["5f.1a_robust_planner"])

# 3 ------------------------------------------------------------------------------------------
src = (CK / "g34/controlled_monitor.mjs").read_text()
block = src[src.index("const lf=[0]"):src.index("function calibrate(")]          # log-factorials + fisher(), unchanged
with tempfile.TemporaryDirectory() as td:
    js = pathlib.Path(td) / "f.mjs"
    js.write_text("const check=()=>{},N=64;\n" + block + "\nconst o=[];for(const m of [24,48,96,192])for(let x=0;x<=64;x+=2)for(let y=0;y<=m;y+=Math.max(1,m/24))o.push([x,y,m,fisher(x,64,y,m)]);console.log(JSON.stringify(o));")
    p = subprocess.run([str(NODE), str(js)], capture_output=True, text=True)
if p.returncode: rep["fisher"] = dict(error=p.stderr[-300:])
else:
    T = json.loads(p.stdout); e = 0.0
    for x, y, m, pv in T:
        h = hypergeom(64 + m, x + y, 64); q = min(1., 2 * min(h.cdf(x), h.sf(x - 1))); e = max(e, abs(q - pv) / q)
    rep["fisher"] = dict(p_values=len(T), max_relative_difference_to_scipy=e, bonferroni_tests=4 * 2 * 24 * 23 // 2, threshold=.05 / 2208)
print("3.", rep["fisher"])

# 4 ------------------------------------------------------------------------------------------
def relaxed(c):
    @lru_cache(None)
    def D(x, h, b):                                   # fully observed health, no admissibility cap
        v = min(x * c[4], c[5])
        if h:
            for a in (M.WAIT, M.MIT):
                if a == M.MIT and not b: continue
                p = x * (1 - c[1]) if a == M.MIT else x; p = p + (1 - p) * c[0]; v = min(v, (c[8] if a == M.MIT else .025) + (1 - p) * D(0, h - 1, b - (a == M.MIT)) + p * D(1, h - 1, b - (a == M.MIT)))
        return v
    return D
r = np.random.default_rng(202612251); nodes = viol = tight = 0; gap = []
for _ in range(24):
    pr, c0 = M.family(r)
    for reg in ("matched", "goal"):
        c = M.shift(c0, reg); D = relaxed(c); st = [(tuple(pr), 5, 3)]; seen = set()
        while st:
            b, h, bu = st.pop()
            if (b, h, bu) in seen or not h: continue
            seen.add((b, h, bu)); q = M.solve(np.array(b), c, h, bu)
            for a in [M.WAIT] + ([M.AUDIT, M.MIT] if bu else []):
                lb = {M.WAIT: .025, M.AUDIT: c[7], M.MIT: c[8]}[a]
                for pb, z, _ in M.step(np.array(b), c, a): y = z[2:].sum(); lb += pb * ((1 - y) * D(0, h - 1, bu - (a != M.WAIT)) + y * D(1, h - 1, bu - (a != M.WAIT))); st.append((tuple(z), h - 1, bu - int(a != M.WAIT)))
                nodes += 1; viol += lb > q[a] + 1e-9; gap.append(q[a] - lb)
rep["full_observation_bound"] = dict(action_nodes_checked=nodes, violations=int(viol), mean_slack=float(np.mean(gap)), note="this is the QMDP/MDP relaxation bound of the POMDP literature"); print("4.", rep["full_observation_bound"])

# 5 ------------------------------------------------------------------------------------------
Q = np.array([[0, 10], [0, .1], [.1, 0]]); am = Q.argmin(1); cr = np.array([[(Q[i, am[j]] - Q[i].min() + Q[j, am[i]] - Q[j].min()) / 2 for j in range(3)] for i in range(3)])
rep["cross_regret"] = dict(dAB=cr[0, 1], dBC=cr[1, 2], dAC=cr[0, 2], triangle_violated=bool(cr[0, 2] > cr[0, 1] + cr[1, 2]), eig_exp_minus_d=[float(v) for v in np.linalg.eigvalsh(np.exp(-cr))]); print("5.", rep["cross_regret"])

# 6 ------------------------------------------------------------------------------------------
USE = {"5f.4a": ([202612194], [202612195]), "5f.4b": ([202612222], [202612223, 202612224]), "5f.3c A": ([202612230], [202612231]), "5f.4c": ([202612232, 202612233], [202612234]), "5f.3d A": ([202612250], [202612251]), "5f.4d": ([202612252, 202612253], [202612254]),
       "supplement A": ([202612240], [202612241]), "supplement B": ([202612242, 202612243], [202612244]), "E1 A": ([202612340], [202612341]), "E1": ([202612300 + i for i in range(5)], [202612320 + i for i in range(5)]), "E2": ([202612350 + i for i in range(5)], [202612370 + i for i in range(5)]),
       "A_next": ([202612400], [202612401]), "E_next": ([202612410 + i for i in range(3)], [202612420 + i for i in range(3)])}
def firsts(seed): r = np.random.default_rng(seed); return [tuple(np.r_[M.family(r)[1]]) for _ in range(40)]
allv = defaultdict(set)
for k, (tr, te) in USE.items():
    for s in tr + te: [allv[f].add((k, s)) for f in firsts(s)]
s1 = set(range(202612240, 202612250)); supS = {202612246} | {202612250 + i for i in range(10)} | {202612260 + i for i in range(10)} | {202612280 + i for i in range(10)}; used = {k: set(a + b) for k, (a, b) in USE.items()} | {"S1 primary": s1, "supplement S": supS}
rep["seeds"] = dict(train_test_seed_overlap_within_campaign={k: sorted(set(a) & set(b)) for k, (a, b) in USE.items() if set(a) & set(b)}, identical_family_drawn_in_two_places=sum(len(v) > 1 for v in allv.values()),
                    integer_seeds_shared_between_campaigns={f"{a} / {b}": sorted(used[a] & used[b]) for a, b in itertools.combinations(used, 2) if used[a] & used[b]}); print("6.", json.dumps(rep["seeds"]))

# 7 ------------------------------------------------------------------------------------------
def ci(d): d = np.asarray(d, float); h = tdist.ppf(.975, len(d) - 1) * d.std(ddof=1) / math.sqrt(len(d)); return [round(float(x), 4) for x in (d.mean(), d.mean() - h, d.mean() + h)]
share = {}
for nm, pth in (("primary", RP / "5f3d4d_primary_rework3/5f_rework3_B.json"), ("supplement", EV / "GCG01_2026-12-17_supplement/5f_rework3_B.json")):
    P = [x for x in L(pth)["pairs"] if x["cross_regret"] > .01]
    for kd in ("reliability", "goal", "history", "audit_cost"):
        f = {m: defaultdict(list) for m in ("JOINT", "JOINT_RANDOM", "JOINT_PAIR")}
        [f[x["mode"]][x["family"]].append(x["both_optimal"]) for x in P if x["kind"] == kd and x["mode"] in f]
        me = {m: {k: np.mean(v) for k, v in f[m].items()} for m in f}; a = {m: 100 * np.mean(list(v.values())) for m, v in me.items()}; gain = a["JOINT_PAIR"] - a["JOINT"]
        share[f"{nm} {kd}"] = dict(pairs=len(me["JOINT"]), both_optimal_pct={m: round(v, 2) for m, v in a.items()}, share_of_gain_obtained_by_random_pairs=None if gain <= 0 else round((a["JOINT_RANDOM"] - a["JOINT"]) / gain, 3),
                                   PAIR_minus_RANDOM_ci95=ci([me["JOINT_PAIR"][k] - me["JOINT_RANDOM"][k] for k in me["JOINT"]]))
rep["random_pair_control"] = share; print("7."); [print("  ", k, v) for k, v in share.items()]

# 8 ------------------------------------------------------------------------------------------
def mt(path, sel, f="ms", red=np.median): return float(red([x[f] for x in L(path)["records"] if sel(x)]))
tm = {}
for lab, o, nw in (("E1-A 11 actions cap1: LEARNED vs MPC2", EV / "GCG01_E1_parallel_2026-12-17/A_results.json", RP / "E1_E2_factorial/A_results.json"),):
    tm[lab] = {w_: [mt(p_, lambda x, m=m: x["n"] == 5 and x["cap"] == 1 and x["mode"] == m, red=np.mean) for m in ("LEARNED", "MPC2")] for w_, p_ in (("archived_ms", o), ("this_machine_ms", nw))}
tm["5f.3c H5 matched k1: ML vs MPC2"] = {w_: [mt(p_, lambda x, m=m: x["h"] == 5 and x["k"] == 1 and x["regime"] == "matched" and x["mode"] == m, red=np.mean) for m in ("ML", "MPC2")] for w_, p_ in (("archived_ms", EV / "GCG01_5f_rework2_parallel/5f_rework2_A.json"), ("this_machine_ms", RP / "5f3c4c_rework2/5f_rework2_A.json"))}
tm["5f.3a N48: GREEDY, ML_PREFIX, BEAM8, MILP"] = {w_: [mt(p_, lambda x, m=m: x["n"] == 48 and x["method"] == m) for m in ("GREEDY", "ML_PREFIX", "BEAM8", "MILP")] for w_, p_ in (("archived_ms", EV / "GCG01_5f_parallel_pilots/5f_parallel_A.json"), ("this_machine_ms", RP / "5f2_parallel_pilots/5f_parallel_A.json"))}
tm["5f.1c N96: GREEDY, BEAM8, MILP"] = {w_: [mt(p_, lambda x, m=m: x["n"] == 96 and x["method"] == m) for m in ("GREEDY", "BEAM8", "MILP")] for w_, p_ in (("archived_ms", EV / "outer/evidence/milp_allocation_results.json"), ("this_machine_ms", RP / "5f1c_milp/milp_allocation_results.json"))}
rep["timing_direction"] = tm; print("8."); [print("  ", k, v) for k, v in tm.items()]
OUT.write_text(json.dumps(rep, indent=1))
