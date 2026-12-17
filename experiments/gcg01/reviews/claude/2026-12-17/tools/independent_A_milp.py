#!/usr/bin/env python3
"""Independent check of axis A, static allocation (G3.4c.5f.1c): are the 30 'MILP optima' really optimal?

The project used SciPy/HiGHS on a linearised pairwise model.  Here
  * the instances are regenerated from the published seed and textual description, the objective
    being evaluated DIRECTLY goal by goal (no quadratic reformulation);
  * optimality is established by a different solver family (OR-Tools CP-SAT, pure integer, table
    constraints on goal states instead of product linearisation), with its own proof of optimality;
  * Greedy and Beam-8 are re-implemented and compared with the archived losses.
usage: independent_A_milp.py EVIDENCE OUT.json      (run in the review venv, which has ortools)
"""
import json, pathlib, sys
import numpy as np, ortools
from ortools.sat.python import cp_model
EV, OUT = map(pathlib.Path, sys.argv[1:3])
R = json.loads((EV / "outer/evidence/milp_allocation_results.json").read_text())
ref = {(r["n"], r["f"], r["method"]): r for r in R["records"]}
rng = np.random.default_rng(202612183); SCALE = 10 ** 9; out = []
for n, b in [(8, 2), (16, 4), (32, 8), (48, 12), (96, 24)]:
    for f in range(6):
        p = rng.uniform(.06, .55, n); hi = p + rng.uniform(.015, .07, n); e = rng.uniform(.80, .98, n); lo = e - rng.uniform(.015, .05, n); c = rng.uniform(.03, .16, n)
        ring = {tuple(sorted((i, (i + 1) % n))) for i in range(n)}; extra = {tuple(sorted((i, int(j)))) for i, j in enumerate(rng.integers(0, n, n)) if i != j}
        goals = [(i,) for i in range(n)] + sorted(ring | extra)
        hold = rng.uniform(.35, 1.4, len(goals)); bad = hold * rng.uniform(1.3, 3.8, len(goals)); good = hold * rng.uniform(.01, .12, len(goals)); cap = rng.uniform(.10, .30, len(goals))

        def goal_cost(k, sel):                      # robust admissibility, then cheaper of release / hold
            ok = up = 1.0
            for i, s in zip(goals[k], sel):
                ok *= 1 - p[i] * (1 - e[i] if s else 1.0); up *= 1 - hi[i] * (1 - lo[i] if s else 1.0)
            return min(hold[k], good[k] + (bad[k] - good[k]) * (1 - ok)) if 1 - up <= cap[k] + 1e-12 else hold[k]

        def total(sel):
            s = set(sel); return sum(goal_cost(k, [i in s for i in g]) for k, g in enumerate(goals)) + sum(c[i] for i in s)
        norm = hold.sum()
        M = cp_model.CpModel(); x = [M.NewBoolVar(f"x{i}") for i in range(n)]; M.Add(sum(x) <= b); terms = [int(round(c[i] * SCALE)) * x[i] for i in range(n)]
        for k, g in enumerate(goals):
            if len(g) == 1:
                c0, c1 = (int(round(goal_cost(k, [s]) * SCALE)) for s in (0, 1)); terms += [c0, (c1 - c0) * x[g[0]]]
            else:
                st = [M.NewBoolVar(f"g{k}_{j}") for j in range(4)]; M.AddExactlyOne(st)
                M.Add(x[g[0]] == st[2] + st[3]); M.Add(x[g[1]] == st[1] + st[3])
                terms += [int(round(goal_cost(k, [j >> 1, j & 1]) * SCALE)) * st[j] for j in range(4)]
        M.Minimize(sum(terms)); sv = cp_model.CpSolver(); sv.parameters.num_workers = 2; sv.parameters.max_time_in_seconds = 300
        status = sv.Solve(M); chosen = [i for i in range(n) if sv.Value(x[i])]
        opt = total(chosen) / norm; bound = sv.BestObjectiveBound() / SCALE / norm

        def beam(width):
            fr = [frozenset()]; best = total(fr[0])
            for _ in range(b):
                cand = {s | {i} for s in fr for i in range(n) if i not in s}
                o = sorted((total(s), tuple(sorted(s))) for s in cand)[:width]
                if width == 1 and o[0][0] >= best - 1e-12 * norm: break
                best = min(best, o[0][0]); fr = [frozenset(s) for _, s in o]
            return best / norm
        g1, g8 = beam(1), beam(8)
        row = dict(n=n, b=b, f=f, cpsat_status=sv.StatusName(status), cpsat_optimum=opt, cpsat_lower_bound=bound, archived_milp=ref[n, f, "MILP"]["loss"],
                   diff_milp=ref[n, f, "MILP"]["loss"] - opt, diff_greedy=ref[n, f, "GREEDY"]["loss"] - g1, diff_beam8=ref[n, f, "BEAM8"]["loss"] - g8)
        out.append(row); print(n, f, row["cpsat_status"], f"opt={opt:.12f} archived={row['archived_milp']:.12f} diff={row['diff_milp']:+.2e} greedy {row['diff_greedy']:+.1e} beam {row['diff_beam8']:+.1e}", flush=True)
S = dict(solver=f"OR-Tools CP-SAT {ortools.__version__}", instances=len(out), proven_optimal=sum(r["cpsat_status"] == "OPTIMAL" for r in out),
         max_abs_diff_milp=max(abs(r["diff_milp"]) for r in out), max_abs_diff_greedy=max(abs(r["diff_greedy"]) for r in out), max_abs_diff_beam8=max(abs(r["diff_beam8"]) for r in out))
print(S); OUT.write_text(json.dumps(dict(summary=S, rows=out), indent=1))
