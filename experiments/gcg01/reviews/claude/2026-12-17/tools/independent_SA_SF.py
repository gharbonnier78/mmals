#!/usr/bin/env python3
"""Independent re-derivation of S-A (CCA / whitened linear JEPA) and S-F (sampling vs truncation).

No function is imported from GCG-01.  The synthetic inputs are regenerated from the textual
description and the published seeds (same order of random draws, otherwise the comparison would be
between two different samples); every downstream computation uses a different algorithm:
  S-A: Bjorck-Golub QR-CCA instead of eigen-whitening; closed-form population predictions;
       optimality attacked by direct search instead of SLSQP on the same formula.
  S-F: scipy.fft DCT instead of an explicit cosine basis, normal equations/QR instead of lstsq.
usage: independent_SA_SF.py EVIDENCE REPLAY_PY OUT.json
"""
import json, math, pathlib, sys
import numpy as np
from scipy import fft, linalg
from scipy.stats import norm, t as tdist
EV, RP, OUT = map(pathlib.Path, sys.argv[1:4]); rep = {}
L = lambda p: json.loads(pathlib.Path(p).read_text())

# =========================== S-A ======================================================
S = L(RP / "S1_primary_spectral/spectral_transfer.json")           # byte-identical to the published hash
checks = {(c["seed"], c["stable"], c["k"]): c for c in S["checks"]}
N = 12000; w_can = w_id = 0.0; below = 0; gaps = []
rng_search = np.random.default_rng(987654321)                       # reviewer's own stream
for seed in range(202612240, 202612250):
    r = np.random.default_rng(seed); mix = np.linalg.qr(r.normal(size=(4, 4)))[0]
    for stable in (True, False):
        def draw():
            rho = np.array([0., .99 if stable else 0., .75]); sc = np.array([3., 1., 1.])
            x = r.normal(size=(N, 3)) * sc; y = x * rho + r.normal(size=(N, 3)) * sc * np.sqrt(1 - rho ** 2)
            e = (r.random(N) < .04).astype(float); e2 = (r.random(N) < (.04 + .2 * (e - .04))).astype(float)
            return np.c_[x, e - .04] @ mix, np.c_[y, e2 - .04] @ mix
        X, Y = draw(); draw()                                        # second draw = historical test set, unused here
        X = X - X.mean(0); Y = Y - Y.mean(0)
        Qx, Qy = np.linalg.qr(X)[0], np.linalg.qr(Y)[0]              # QR-based CCA
        U, s, Vt = np.linalg.svd(Qx.T @ Qy)
        C = Qx.T @ Qy
        for k in (1, 2, 3, 4):
            c = checks[seed, stable, k]
            w_can = max(w_can, float(np.max(np.abs(s - c["canonical"]))))
            zx, zy = math.sqrt(N) * Qx @ U[:, :k], math.sqrt(N) * Qy @ Vt.T[:, :k]
            P = zx.T @ zy / N                                        # closed-form predictor, no lstsq
            mse = float(np.mean(np.sum((zx @ P - zy) ** 2, axis=1)))
            w_id = max(w_id, abs(mse - c["mse"]), abs(mse - (k - float(s[:k] @ s[:k]))))
        # optimality of the canonical subspaces: random search + alternating ascent, k=2
        k = 2; best = k - float(s[:k] @ s[:k]); lo = np.inf
        for _ in range(200):
            A = np.linalg.qr(rng_search.normal(size=(4, k)))[0]; B = np.linalg.qr(rng_search.normal(size=(4, k)))[0]
            lo = min(lo, k - np.linalg.norm(A.T @ C @ B) ** 2)
            for _ in range(60):
                A = np.linalg.svd(C @ B, full_matrices=False)[0]; B = np.linalg.svd(C.T @ A, full_matrices=False)[0]
            v = k - np.linalg.norm(A.T @ C @ B) ** 2; below += v < best - 1e-9; gaps.append(v - best)
rep["S_A_identity"] = dict(datasets=20, configurations=80, max_abs_canonical_correlation_difference=w_can,
                           max_abs_difference_loss_vs_formula_and_vs_project=w_id,
                           direct_search_runs=len(gaps), runs_below_theoretical_minimum=int(below),
                           runs_reaching_minimum_within_1e_6=int(sum(g < 1e-6 for g in gaps)))
print("S-A:", json.dumps(rep["S_A_identity"], indent=1))

# Closed-form predictions of the nuisance "experiments" (no simulation at all)
half_normal = math.sqrt(2 / math.pi) / 2
rec = S["records"]; m = lambda st, k, me, g, f="regret": float(np.mean([x[f] for x in rec if (x["stable"], x["k"], x["method"], x["goal"]) == (st, k, me, g)]))
SS = L(EV / "GCG01_2026-12-17_supplement/spectral_transfer_results.json")["records"]
ms = lambda st, k, me, g, f="regret": float(np.mean([x[f] for x in SS if (x["stable"], x["k"], x["mode"], x["goal"]) == (st, k, me, g)]))
pred = [("S1 stable TCCA k1 operational regret", half_normal, m(True, 1, "TCCA", 0), "E|o|/2 : encoder keeps rho=.99 nuisance, decision is a coin flip"),
        ("S1 stable PCA k1 operational regret", half_normal, m(True, 1, "PCA", 0), "E|o|/2 : encoder keeps variance-9 noise"),
        ("S1 unpredictable TCCA k1 operational regret", 0.0, m(False, 1, "TCCA", 0), "encoder keeps the rho=.75 task mode"),
        ("S1 unpredictable TCCA k2 critical recall", 1.0, m(False, 2, "TCCA", 1, "recall"), "rho=.2 rare mode is second in rank"),
        ("S1 stable TCCA k2 critical regret", 20 * .04, m(True, 2, "TCCA", 1), "20 x P(rare) : never raising the alarm (+ false alarms)"),
        ("Supplement stable TCCA k1 operational regret", .5, ms(True, 1, "TCCA", 0), "unit cost, coin flip"),
        ("Supplement IID TCCA k1 operational regret", 0.0, ms(False, 1, "TCCA", 0), "task mode kept (finite-sample sign errors)")]
rep["S_B_C_closed_form"] = [dict(quantity=a, predicted_without_experiment=round(b, 6), observed=round(c, 6), reason=d) for a, b, c, d in pred]
for x in rep["S_B_C_closed_form"]: print("   ", x)
an = L(EV / "GCG01_2026-12-17_supplement/spectral_transfer_results.json")["analytic"]
rep["supplement_SLSQP"] = dict(starts=len(an["numerical"]), success=sum(v["success"] for v in an["numerical"]),
                               max_gap_to_0_6171=max(abs(v["loss"] - .6171) for v in an["numerical"]),
                               note="final code asserts any(...) where the first version asserted all(...); all five starts pass anyway")
print("supplement SLSQP:", rep["supplement_SLSQP"])

# =========================== S-F ======================================================
n = 128; tt = np.arange(n); rng = np.random.default_rng(202612430); sig = []
for _ in range(40):
    a = rng.normal(size=8) / np.sqrt(np.arange(1, 9)); co = np.zeros(n); co[:8] = a
    base = fft.idct(co, norm="ortho"); base = base / (np.std(base) + 1e-9) * .35
    loc = int(rng.integers(10, n - 10)); noise = rng.normal(0, .035, n); order = rng.permutation(n)
    sig.append((base, 1.1 * np.exp(-.5 * ((tt - loc) / 1.4) ** 2), noise, order))
def score(p, x):
    cr = x > .7; d = p > .7
    return float(np.sqrt(np.mean((p - x) ** 2))), float(np.mean(np.where(cr, 20., 1.) * (d != cr))), (float(d[cr].mean()) if cr.any() else None)
PC = {(q["trial"], q["k"], q["noisy"]): q for q in L(EV / "GCG01_AEF_2026-12-17/F_projection_control.json")["records"]}
w = 0.0; tab = {}
for k in (8, 16, 32, 64, 128):
    for nz in (False, True):
        vals = []
        for i, (b, bump, no, _) in enumerate(sig):
            x = b + bump; c = fft.dct(x + no if nz else x, norm="ortho"); c[k:] = 0; v = score(fft.idct(c, norm="ortho"), x); vals.append(v); o = PC[i, k, nz]
            w = max(w, abs(v[0] - o["rmse"]), abs(v[1] - o["regret"]), 0 if v[2] is None else abs(v[2] - o["recall"]))
        tab[f"k={k} {'noisy' if nz else 'noiseless'}"] = [round(float(np.mean([v[j] for v in vals if v[j] is not None])), 5) for j in range(3)]
# a priori truncation error of the bump alone, from its DCT tail: no simulation of signals or decisions
tail = {k: round(float(np.sqrt(np.mean([np.sum(fft.dct(b[1], norm="ortho")[k:] ** 2) / n for b in sig]))), 5) for k in (8, 16, 32, 64)}
rep["S_F_projection"] = dict(rows=400, max_abs_difference_with_archive=w, table_rmse_regret_recall=tab, rms_truncation_error_predicted_from_bump_spectrum=tail)
print("S-F projection:", json.dumps(rep["S_F_projection"], indent=1))

# sampling part: independent re-implementation of the four acquisition rules
B = fft.idct(np.eye(n), norm="ortho", axis=0)                        # columns = DCT-II modes
des = {}
for k in (8, 16, 32):
    V = B[:, :k]; R = V.copy(); idx = []                            # pivoted Gram-Schmidt on rows = QR with pivoting
    for _ in range(k):
        j = int(np.argmax(np.sum(R ** 2, axis=1))); idx.append(j); q = R[j] / np.linalg.norm(R[j]); R = R - np.outer(R @ q, q)
    des[k, 1] = list(idx)
    for f in (2, 4):
        while len(idx) < min(n, k * f):
            G = linalg.cho_factor(V[idx].T @ V[idx] + 1e-8 * np.eye(k)); lev = np.einsum("ij,ji->i", V, linalg.cho_solve(G, V.T)); lev[idx] = -1; idx.append(int(np.argmax(lev)))
        des[k, f] = list(idx)
FR = {(q["trial"], q["scenario"], q["k"], q["factor"], q["mode"]): q for q in L(EV / "GCG01_AEF_2026-12-17/F_next.json")["records"]}
dev = {}; cnt = {}; decision_changes = {}
for i, (b, bump, no, order) in enumerate(sig):
    for sc in ("bandlimited", "localized"):
        x = b + (bump if sc == "localized" else 0); y = x + no
        for k in (8, 16, 32):
            V = B[:, :k]
            for f in (1, 2, 4):
                mm = min(n, k * f)
                for mode in ("UNIFORM", "RANDOM", "SPECTRAL", "ADAPTIVE"):
                    if mode == "UNIFORM": ix = np.rint(np.linspace(0, n - 1, mm)).astype(int)
                    elif mode == "RANDOM": ix = order[:mm]
                    elif mode == "SPECTRAL": ix = np.array(des[k, f])
                    else:
                        ix = list(np.rint(np.linspace(0, n - 1, k)).astype(int))
                        while len(ix) < mm:
                            q, rr = np.linalg.qr(V[ix]); p = V @ linalg.solve_triangular(rr, q.T @ y[ix])
                            dist = np.min(np.abs(tt[:, None] - np.array(ix)[None]), axis=1); g = dist * (.15 + np.exp(-np.abs(p - .7) / .2)); g[ix] = -1; ix.append(int(np.argmax(g)))
                        ix = np.array(ix)
                    q, rr = np.linalg.qr(V[ix]); p = V @ linalg.solve_triangular(rr, q.T @ y[ix]); v = score(p, x); o = FR[i, sc, k, f, mode]
                    key = "cond<=1e8" if o["cond"] <= 1e8 else "1e8<cond<=1e14" if o["cond"] <= 1e14 else "cond>1e14 (numerically rank deficient)"
                    dev[key] = max(dev.get(key, 0), abs(v[0] - o["rmse"]) / max(o["rmse"], 1e-12)); cnt[key] = cnt.get(key, 0) + 1
                    decision_changes[key] = decision_changes.get(key, 0) + (abs(v[1] - o["regret"]) > 1e-12)
rep["S_F_sampling"] = dict(rows=2880, rows_by_conditioning=cnt, max_relative_rmse_difference=dev, rows_with_different_decision_regret=decision_changes)
print("S-F sampling:", json.dumps(rep["S_F_sampling"], indent=1))

# paired intervals that the F report explicitly left out (re-analysis of archived records only)
def paired(sc, k, f, a, b, fld):
    g = lambda mo: {t_: FR[t_, sc, k, f, mo][fld] for t_ in range(40)}
    A_, B_ = g(a), g(b); d = np.array([A_[t_] - B_[t_] for t_ in range(40) if A_[t_] is not None and B_[t_] is not None]); h = tdist.ppf(.975, len(d) - 1) * d.std(ddof=1) / math.sqrt(len(d))
    return [round(float(d.mean()), 5), round(float(d.mean() - h), 5), round(float(d.mean() + h), 5), len(d)]
rep["S_F_paired_adaptive_vs_uniform"] = {f"{sc} k{k} factor{f} {fld}": paired(sc, k, f, "ADAPTIVE", "UNIFORM", fld) for sc, k, f in
    (("localized", 16, 2), ("localized", 32, 2), ("localized", 8, 2), ("localized", 8, 4), ("localized", 16, 4), ("bandlimited", 8, 2), ("bandlimited", 8, 4), ("bandlimited", 16, 2), ("bandlimited", 32, 2)) for fld in ("regret", "rmse")}
print("S-F paired ADAPTIVE-UNIFORM (mean, 95% low, high, n):"); [print("   ", k, v) for k, v in rep["S_F_paired_adaptive_vs_uniform"].items()]
same = all(FR[t_, sc, k, 1, "ADAPTIVE"]["rmse"] == FR[t_, sc, k, 1, "UNIFORM"]["rmse"] for t_ in range(40) for sc in ("bandlimited", "localized") for k in (8, 16, 32))
rnd = [q for q in FR.values() if q["mode"] == "RANDOM" and q["factor"] == 1]
rep["S_F_notes"] = dict(adaptive_equals_uniform_at_factor_1=same, RANDOM_factor1_rows=len(rnd), rows_cond_over_1e6=sum(q["cond"] > 1e6 for q in FR.values()),
                        of_which_RANDOM_factor1=sum(q["cond"] > 1e6 for q in rnd), of_which_full_numerical_rank=sum(q["cond"] > 1e6 and q["rank_ok"] == 1 for q in FR.values()))
cell = sorted((q["rmse"] for q in rnd if q["k"] == 8 and q["scenario"] == "bandlimited"), reverse=True)
rep["S_F_notes"]["k8_RANDOM_bandlimited"] = dict(mean_rmse=float(np.mean(cell)), median_rmse=float(np.median(cell)), share_of_mean_from_one_signal=cell[0] / sum(cell))
print(rep["S_F_notes"]); OUT.write_text(json.dumps(rep, indent=1))
