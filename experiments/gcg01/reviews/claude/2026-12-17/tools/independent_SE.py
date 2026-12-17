#!/usr/bin/env python3
"""Independent re-implementation of S-E (E2 factorial: spectral target geometries) + diagnosis.

Nothing is imported from GCG-01.  Model, features, shifts and protocol are rewritten from the report
G34C5F3E_E1_SPECTRAL_FACTORIAL_REPORT.md; seeds and order of random draws are the published ones.
Differences of method, on purpose:
  * the POMDP is solved on unnormalised masses;
  * kernel PCA = top eigenvectors of the centred kernel from numpy.linalg.eigh, encoder = sklearn KernelRidge,
    decoder = sklearn Ridge;
  * the EIGENVALUES ARE NEVER USED.  If the archived records are reproduced anyway, the 'geometry'
    (metric information carried by the spectrum) plays no role in the project's comparison.
usage: independent_SE.py EVIDENCE OUT.json     (review venv)
"""
import json, pathlib, sys
from collections import defaultdict
import numpy as np
from scipy.stats import t as tdist
from sklearn.kernel_ridge import KernelRidge
from sklearn.linear_model import Ridge
EV, OUT = map(pathlib.Path, sys.argv[1:3]); rep = {}
L = lambda p: json.loads((EV / p).read_text())["records"]
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from gcg_model import GO, HOLD, WAIT, AUDIT, MIT, NAMES, data, solve

st = lambda x: (x.mean(0), np.maximum(x.std(0), 1e-6)); sq = lambda a, b: np.maximum(((a[:, None] - b[None]) ** 2).sum(-1), 0)
def med(x): d = sq(x, x); d = d[d > 1e-12]; return max(float(np.median(d)), 1e-6)

arch = {(r["seed"], r["regime"], r["family"], r["mode"], r["k"], r["planner"]): r for r in L("GCG01_E1_parallel_2026-12-17/E_rework_results.json")}
n = same_opt = 0; worst = 0.0; mism = defaultdict(int); mpc2 = defaultdict(list); const = defaultdict(list); first = defaultdict(int)
for s in range(5):
    tr = data(202612350 + s, 200, "matched"); te = {g: data(202612370 + s, 60, g) for g in ("matched", "goal", "audit")}
    X, C, Bl, P, Q = (np.array([r[k] for r in tr]) for k in ("x", "c", "b", "p", "q")); Q = Q[:, 1:] - Q[:, 1:2]
    xm, xs = st(X); cm, cs = st(C); X = (X - xm) / xs; C = (C - cm) / cs; gx = med(X); Kx = np.exp(-sq(X, X) / gx)
    reps = {}
    for name, T in dict(HISTORY=X, PHYSICAL=Bl[:, 2:].sum(1)[:, None], BELIEF=Bl, PREDICTIVE=P, ADVANTAGE=Q[:, 1:]).items():
        mu, sd = st(T); T = (T - mu) / sd; K = np.exp(-sq(T, T) / med(T)); J = np.eye(len(K)) - 1 / len(K); U = np.linalg.eigh(J @ K @ J)[1][:, ::-1]
        for k in (2, 6):
            Z = U[:, :k] * np.sqrt(len(K))                              # unit-variance eigenvectors; NO eigenvalue enters
            kr = KernelRidge(alpha=.03, kernel="precomputed").fit(Kx, Z); reps[name, k] = (kr.predict(Kx), lambda xx, rows, kr=kr: kr.predict(np.exp(-sq(xx, X) / gx)))
    reps["RAW", 25] = (X, lambda xx, rows: xx); reps["BELIEF_RAW", 4] = (Bl, lambda xx, rows: np.array([r["b"] for r in rows])); reps["CONTEXT", 0] = (np.zeros((len(X), 0)), lambda xx, rows: np.zeros((len(rows), 0)))
    for (name, k), (Z, enc) in reps.items():
        dec = Ridge(alpha=.1, fit_intercept=False, solver="cholesky").fit(np.c_[np.ones(len(X)), C, Z], Q)
        for g, rows in te.items():
            xx = (np.array([r["x"] for r in rows]) - xm) / xs; cc = (np.array([r["c"] for r in rows]) - cm) / cs; pr = dec.predict(np.c_[np.ones(len(rows)), cc, enc(xx, rows)])
            for i, r in enumerate(rows):
                q = r["q"]; ph = np.r_[q[0], q[1] + pr[i]]; te_ = [a for a in (0, 1) if np.isfinite(q[a])]; best = min([2, 3, 4], key=lambda a: (ph[a], a))
                acts = dict(DIRECT=min(te_ + [2, 3, 4], key=lambda a: (ph[a], a)), VERIFY1=min(te_ + [best], key=lambda a: (q[a], a)))
                for pl, a in acts.items():
                    o = arch[s, g, i, name, k, pl]; d = abs(float(q[a] - q.min()) - o["regret"]); n += 1; worst = max(worst, d); mism[name, k, pl] += d > 1e-8
    for g, rows in te.items():
        for i, r in enumerate(rows):
            q = r["q"]; a1 = int(np.argmin(solve(r["b"], r["c"], 1, 2))); worst = max(worst, abs(float(q[a1] - q.min()) - arch[s, g, i, "MPC1", 0, "REFERENCE"]["regret"])); n += 1
            mpc2[g].append(float(q[int(np.argmin(solve(r["b"], r["c"], 2, 2)))] - q.min())); first[g, int(np.argmin(q))] += 1
            for a, nm in ((HOLD, "always HOLD"), (AUDIT, "always AUDIT"), (MIT, "always MITIGATE")): const[g, nm].append(float(q[a] - q.min()))
            const[g, "GO if admissible else HOLD"].append(float((q[0] if np.isfinite(q[0]) else q[1]) - q.min())); const[g, "best immediate terminal"].append(float(min(q[0], q[1]) - q.min()))
rep["E2_reimplementation"] = dict(records_compared=n, max_abs_regret_difference=worst, records_differing=int(sum(mism.values())), eigenvalues_used=False)
rep["E2_references_missing_from_report"] = dict(MPC2={g: float(np.mean(v)) for g, v in mpc2.items()}, constant_policies={f"{g} | {a}": round(float(np.mean(v)), 6) for (g, a), v in const.items()},
    optimal_first_action_counts={f"{g} | {NAMES[a]}": c for (g, a), c in sorted(first.items())})
print(json.dumps(rep, indent=1))

# ---- what the archived E2 records can and cannot resolve --------------------------------------
recs = list(arch.values())
def block(mode, k, pl, reg):
    g = defaultdict(list)
    for r in recs:
        if (r["mode"], r["k"], r["planner"], r["regime"]) == (mode, k, pl, reg): g[r["seed"]].append(r["regret"])
    return np.array([np.mean(g[s]) for s in sorted(g)])
tab = {}
for reg in ("matched", "goal", "audit"):
    for pl in ("DIRECT", "VERIFY1"):
        raw = block("RAW", 25, pl, reg)
        for g in ("HISTORY", "PHYSICAL", "BELIEF", "PREDICTIVE", "ADVANTAGE"):
            d = block(g, 2, pl, reg) - raw; h = tdist.ppf(.975, 4) * d.std(ddof=1) / np.sqrt(5)
            tab[f"{reg} {pl} {g}(k2) - RAW(linear)"] = [round(float(v), 5) for v in (d.mean(), d.mean() - h, d.mean() + h, raw.mean())]
better = [k for k, v in tab.items() if v[2] < 0]; worse = [k for k, v in tab.items() if v[1] > 0]
rep["E2_spectral_vs_plain_linear_ridge_on_raw_history"] = dict(columns=["mean difference", "95% low", "95% high", "RAW mean regret"], rows=tab, comparisons=len(tab), spectral_significantly_better=better, spectral_significantly_worse=worse)
print("spectral vs linear RAW: ", len(tab), "comparisons; better:", better, "; worse:", worse)
hw = [(v[2] - v[1]) / 2 / v[3] for v in tab.values() if v[3] > 0]
rep["E2_resolution"] = dict(median_CI_halfwidth_as_fraction_of_RAW_regret=float(np.median(hw)), note="5 independent blocks; differences below roughly this fraction cannot be detected")
print(rep["E2_resolution"])

# ---- TCCA control of the A/E/F campaign: what does it encode? ----------------------------------
tc = []
for s in range(3):
    tr = data(202612410 + s, 120, "matched", temporal=True, aef=True); X = np.array([r["x"] for r in tr]); Y = np.array([r["y"] for r in tr])
    (xm, xs), (ym, ys) = st(X), st(Y); X = (X - xm) / xs; Y = (Y - ym) / ys
    def wh(a): v, u = np.linalg.eigh(a.T @ a / len(a) + .001 * np.eye(a.shape[1])); return (u / np.sqrt(v)) @ u.T
    U, sv, _ = np.linalg.svd(wh(X) @ (X.T @ Y / len(X)) @ wh(Y)); Z = X @ wh(X) @ U[:, :6]
    S = np.c_[np.ones(len(X)), X[:, :11]]                             # prior (2) + contract/model constants (9): identical at t and t+1
    r2 = [1 - float(np.sum((z - S @ np.linalg.lstsq(S, z, rcond=None)[0]) ** 2) / np.sum((z - z.mean()) ** 2)) for z in Z.T]
    tc.append(dict(seed_block=s, top12_singular_values=[round(float(v), 5) for v in sv[:13]], R2_of_first_6_TCCA_coordinates_on_time_constant_inputs=[round(v, 5) for v in r2],
                   static_columns_identical_in_both_views=bool(np.allclose(X[:, :11], Y[:, :11]))))
rep["AEF_TCCA_diagnosis"] = tc; print(json.dumps(tc, indent=1)); OUT.write_text(json.dumps(rep, indent=1))
