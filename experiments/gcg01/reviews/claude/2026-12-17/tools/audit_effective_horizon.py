#!/usr/bin/env python3
"""How much of axis A's search effort is spent on the dominated WAIT action?

Uses the project's own planners, unchanged (their source is extracted from the nested functions), on the
project's own test families, and only changes the nominal horizon H down to the AUDIT/MITIGATE budget B.
audit_benchmark.py shows that this leaves every value and every optimal action unchanged.
  a) 5f.3d  - branch-and-bound BOUND, H=4/5 (as published) against H=3, budget 3, full roll-outs
  b) 5f.3c  - memoised exact planner, states visited at H=5, 4, 3
usage: audit_effective_horizon.py G34_DIR OUT.json
"""
import inspect, json, pathlib, sys, textwrap
import numpy as np
sys.path.insert(0, sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); rep = {}
import rework2_parallel as r2, rework3_parallel as r3
from rework2_parallel import family, oracle, step, cost, mask


def nested(fn, name, stop):
    s = inspect.getsource(fn); a = s.index(f" def {name}("); return textwrap.dedent(s[a:s.index(stop, a)])


ns = dict(r3.__dict__); exec(nested(r3.A, "plan", "\n r=np.random"), ns); plan = ns["plan"]
ns2 = dict(r2.__dict__); exec(nested(r2.A, "planner", "\n r=np.random"), ns2); planner = ns2["planner"]


def rollout(pr, c, H, B, cap):
    work = mass = done_mass = 0.0
    def walk(b, h, bu, p):
        nonlocal work, mass, done_mass
        a, v, done, w, *_ = plan(b, c, h, bu, "BOUND", cap, None); work += p * w; mass += p; done_mass += p * done
        if a < 2: return float(b[2:].sum() * c[4]) if a == 0 else float(c[5])
        return cost(c, a) + sum(q * walk(z, h - 1, bu - int(a != 2), p * q) for q, z, _ in step(b, c, a))
    return walk(pr, H, B, 1.0), work, done_mass / mass


r = np.random.default_rng(202612251); fam = [(*family(r), h) for h in (4, 5) for _ in range(12)]
for reg in ("matched", "goal_shift"):
    for cap in (64, 256):
        pub, eff = [], []
        for pr, c0, H in fam:
            c = c0.copy()
            if reg == "goal_shift": c[4] *= 1.5; c[5] *= .65; c[6] *= .8
            ex = min(oracle(pr, c, H, 3)); v, w, d = rollout(pr, c, H, 3, cap); pub.append((v - ex, w, d, H)); v, w, d = rollout(pr, c, 3, 3, cap); eff.append((v - ex, w, d, H))
        for h in (4, 5):
            P = np.array([x[:3] for x in pub if x[3] == h]); E = np.array([x[:3] for x in eff if x[3] == h])
            rep[f"5f.3d {reg} cap={cap} published H={h}"] = dict(published=dict(regret=P[:, 0].mean(), nodes=P[:, 1].mean(), certified=P[:, 2].mean()), at_effective_horizon_3=dict(regret=E[:, 0].mean(), nodes=E[:, 1].mean(), certified=E[:, 2].mean()))
r = np.random.default_rng(202612231); fam = [family(r) for _ in range(48)][24:]; cnt = {h: [] for h in (3, 4, 5)}
for b, c in fam:
    for h in cnt:
        Q, work = planner(c); [Q(b, h, 3, a) for a in np.flatnonzero(mask(b, c, h, 3))]; cnt[h].append(work())
rep["5f.3c exact planner, mean memo states (24 H5 families)"] = {f"H={h}": float(np.mean(v)) for h, v in cnt.items()}
rep = {k: (json.loads(json.dumps(v, default=float))) for k, v in rep.items()}
for k, v in rep.items(): print(k, json.dumps({a: ({x: round(y, 6) for x, y in b.items()} if isinstance(b, dict) else round(b, 2)) for a, b in v.items()}))
OUT.write_text(json.dumps(rep, indent=1))
