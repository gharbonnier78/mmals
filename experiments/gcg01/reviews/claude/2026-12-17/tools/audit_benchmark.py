#!/usr/bin/env python3
"""Independent audit of the Python POMDP benchmark used by axes A, B and S-E.

1. Re-solves the model with the reviewer's own solver (exact rational arithmetic on
   unnormalised state masses, written from the textual model description in
   G34C5F2_PARALLEL_PILOTS_REPORT.md section B) and compares with the project's oracle().
2. Measures whether WAIT is ever optimal, and therefore what the horizon H really adds
   once the AUDIT/MITIGATE budget B is fixed.
3. Checks which comparators coincide with the exact planner BY CONSTRUCTION.

Same generators and seeds as the historical campaigns; no training, no new hypothesis.
usage: audit_benchmark.py G34_DIR OUT.json
"""
import json, sys, pathlib
from fractions import Fraction as F
from functools import lru_cache
import numpy as np
sys.path.insert(0, sys.argv[1])
from rework2_parallel import family, oracle, step, cost  # project code under audit
import spectral_factorial as SF

OUT = pathlib.Path(sys.argv[2]); rep = {}
GO, HOLD, WAIT, AUDIT, MITIGATE = range(5)


# ---- 1. reviewer's solver ----------------------------------------------------------
def my_solver(c):
    """c = [hazard, repair efficacy, accuracy if reliable, accuracy if degraded, bad loss L,
            HOLD loss, GO risk cap, AUDIT cost, MITIGATE cost]; WAIT costs 0.025."""
    hz, eff, ar, ad, L, hold, cap, ca, cm = (F(float(x)) for x in c)
    w = F(0.025)

    @lru_cache(None)
    def W(m, h, b):                       # minimal expected cost times total mass
        q = Q(m, h, b)
        return min(v for v in q if v is not None)

    @lru_cache(None)
    def Q(m, h, b):                       # m = (good&reliable, good&degraded, bad&reliable, bad&degraded)
        tot = sum(m); bad = m[2] + m[3]
        q = [None] * 5
        if bad <= cap * tot:
            q[GO] = bad * L
        q[HOLD] = hold * tot
        if h:
            drift = lambda x: (x[0] * (1 - hz), x[1] * (1 - hz), x[2] + x[0] * hz, x[3] + x[1] * hz)
            q[WAIT] = w * tot + W(drift(m), h - 1, b)
            if b:
                pos = (m[0] * (1 - ar), m[1] * (1 - ad), m[2] * ar, m[3] * ad)
                neg = tuple(x - y for x, y in zip(m, pos))
                q[AUDIT] = ca * tot + W(pos, h - 1, b - 1) + W(neg, h - 1, b - 1)
                rep_ = (m[0] + m[2] * eff, m[1] + m[3] * eff, m[2] * (1 - eff), m[3] * (1 - eff))
                q[MITIGATE] = cm * tot + W(drift(rep_), h - 1, b - 1)
        return tuple(q)
    return Q


def families(seed, n):
    r = np.random.default_rng(seed); return [family(r) for _ in range(n)]


worst = 0.0; compared = 0; argmin_diff = 0
for seed, n, H, B in [(202612195, 50, 3, 2), (202612234, 60, 3, 2), (202612223, 60, 3, 2)]:
    for pr, c in families(seed, n):
        Q = my_solver(c); p = tuple(F(float(x)) for x in pr); tot = sum(p)
        mine = Q(p, H, B); theirs = oracle(pr, c, H, B)
        for a in range(5):
            assert (mine[a] is None) == (not np.isfinite(theirs[a]))
            if mine[a] is not None:
                d = abs(float(mine[a] / tot) - theirs[a]); worst = max(worst, d); compared += 1
        fa = min((v, i) for i, v in enumerate(mine) if v is not None)[1]
        argmin_diff += fa != int(np.argmin(theirs))
rep["oracle_cross_check"] = dict(families=170, action_values=compared, max_abs_difference=worst, different_optimal_action=argmin_diff)
print("oracle vs reviewer's rational solver:", rep["oracle_cross_check"])


# ---- 2. is WAIT ever useful? -------------------------------------------------------
def reachable(pr, c, H, B):
    stack = [(tuple(pr), H, B)]; seen = set()
    while stack:
        b, h, bu = stack.pop()
        if (b, h, bu) in seen: continue
        seen.add((b, h, bu))
        if h:
            for a in [WAIT] + ([AUDIT, MITIGATE] if bu else []):
                for _, q, _ in step(np.array(b), c, a):
                    stack.append((tuple(q), h - 1, bu - int(a != WAIT)))
    return seen


def shift(c, reg):
    c = c.copy()
    if reg == "goal": c[4] *= 1.5; c[5] *= .65; c[6] *= .8
    if reg == "audit": c[2] = .70; c[3] = .50
    return c


nodes = wait_opt = 0; wait_margin = []
for seed, n, H, B in [(202612195, 50, 3, 2), (202612223, 60, 3, 2), (202612234, 60, 3, 2), (202612254, 60, 3, 2), (202612244, 60, 3, 2)]:
    for pr, c0 in families(seed, n):
        for reg in ("matched", "goal", "audit"):
            c = shift(c0, reg)
            for b, h, bu in reachable(pr, c, H, B):
                if not h: continue
                q = oracle(np.array(b), c, h, bu); others = np.delete(q, WAIT)
                nodes += 1; m = float(q[WAIT] - others.min()); wait_margin.append(m)
                wait_opt += m <= 1e-12
rep["wait_action"] = dict(decision_nodes_with_h_ge_1=nodes, nodes_where_WAIT_is_optimal_or_tied=wait_opt,
                          smallest_margin_WAIT_minus_best=min(wait_margin), WAIT_cost=0.025)
print("WAIT:", rep["wait_action"])

# ---- horizon is inert once H >= B ----------------------------------------------------
res = {}
for name, seed, per_h, hs, B in [("5f3c_A_rework2", 202612231, 24, (4, 5), 3), ("supplement_A", 202612241, 24, (4, 5), 3), ("5f3d_A_rework3", 202612251, 12, (4, 5), 3)]:
    r = np.random.default_rng(seed); worstV = worstQ = 0.0; same = 0; n = 0
    for h in hs:
        for _ in range(per_h):
            pr, c0 = family(r)
            for reg in ("matched", "goal"):
                c = shift(c0, reg)
                qB, qH = oracle(pr, c, B, B), oracle(pr, c, h, B)
                keep = [GO, HOLD, AUDIT, MITIGATE]; fin = np.isfinite(qB[keep])
                worstQ = max(worstQ, float(np.max(np.abs(qB[keep][fin] - qH[keep][fin]))))
                worstV = max(worstV, abs(float(qB.min() - qH.min()))); same += int(np.argmin(qB) == np.argmin(qH)); n += 1
    res[name] = dict(cases=n, tested_horizons=hs, budget=B, max_abs_V_H_minus_V_B=worstV,
                     max_abs_Q_difference_on_GO_HOLD_AUDIT_MITIGATE=worstQ, same_optimal_action=same)
rep["horizon_beyond_budget_changes_nothing"] = res
print("V(H=4,5 ; B=3) against V(H=3 ; B=3):", json.dumps(res, indent=1))

# ---- 3. comparators that are exact by construction ----------------------------------
def count_equal(seedbase, ns, H, B, look, tseeds=1):
    eq = n = 0; w = 0.0
    for s in range(tseeds):
        for reg in ("matched", "goal", "audit"):
            rng = np.random.default_rng(seedbase + s)
            for _ in range(ns):
                pr, c = family(rng); c = shift(c, reg)
                opts = step(pr, c, AUDIT); _, b, _ = opts[int(rng.choice(2, p=[v[0] for v in opts]))]
                q, m = oracle(b, c, H, B), oracle(b, c, look, B)
                gap = float(q[int(np.argmin(m))] - q.min()); eq += gap < 1e-9; n += 1; w = max(w, gap)
    return dict(H=H, B=B, look_ahead=look, cases=n, look_ahead_action_is_exactly_optimal=eq, max_regret=w)
rep["E1_MPC1"] = count_equal(202612320, 60, 2, 1, 1, 5)
rep["E2_MPC1"] = count_equal(202612370, 60, 3, 2, 1, 5)
rep["E2_MPC2_not_reported_by_project"] = count_equal(202612370, 60, 3, 2, 2, 5)
print("E1 MPC1:", rep["E1_MPC1"]); print("E2 MPC1:", rep["E2_MPC1"]); print("E2 MPC2:", rep["E2_MPC2_not_reported_by_project"])


# catalogue environment of axis A (H3, B2): is the MPC2 *ranking pass* already the exact solution?
import inspect, textwrap
src = inspect.getsource(SF.A)
body = textwrap.dedent(src[src.index(" def catalog(c,n)"):src.index(" def features(")])
ns = dict(SF.__dict__); exec(body, ns)          # project's own catalogue model, unchanged
catres = {}
for label, seed, nf in [("E1_A_results (24 families)", 202612341, 24), ("A_next (16 families)", 202612401, 16)]:
    rng = np.random.default_rng(seed); fam = [family(rng) for _ in range(nf)]
    for n in (1, 3, 5):
        wd = 0.0; wopt = 0; equal = 0
        for b, c in fam:
            Q, term, av, lb, cnt = ns["make"](c, n)
            acts = av(3, 2); q3 = np.array([Q(b, 3, 2, a) for a in acts]); q2 = np.array([Q(b, 2, 2, a) for a in acts])
            t = min(x[0] for x in term(b)); wd = max(wd, float(np.max(np.abs(q3[1:] - q2[1:]))))
            wopt += q3[0] <= min(t, q3[1:].min()) + 1e-12; equal += min(t, q3.min()) == min(t, q2.min())
        catres[f"{label} n={n} ({2*n+1} actions)"] = dict(max_abs_Q3_minus_Q2_on_budgeted_actions=wd, families_where_WAIT_optimal=int(wopt),
                                                           families_where_MPC2_ranking_already_gives_optimal_value=int(equal), families=nf)
rep["catalogue_MPC2_ranking_is_exact_solution"] = catres
print(json.dumps(catres, indent=1))
OUT.write_text(json.dumps(rep, indent=1))
