"""Reviewer's own implementation of the four-state health/reliability POMDP used by axes A, B and S-E.

Written from the textual model description (G34C5F2_PARALLEL_PILOTS_REPORT.md, section B), on unnormalised
state masses, without importing GCG-01 code.  Only the order of the random draws follows the published
generators, so that the same synthetic families are obtained.  Validated against the project's oracle() by
audit_benchmark.py (exact rational version) and by independent_SE.py (24 300 archived records).
"""
from functools import lru_cache
import numpy as np

GO, HOLD, WAIT, AUDIT, MIT = range(5)
NAMES = ["GO", "HOLD", "WAIT", "AUDIT", "MITIGATE"]
# c = [hazard, repair efficacy, accuracy if reliable, accuracy if degraded, bad loss, HOLD loss, GO cap, AUDIT cost, MITIGATE cost]


def solve(b, c, H, B, use_wait=True):
    """Q-values of the five actions at belief b, horizon H, AUDIT/MITIGATE budget B; also counts visited masses."""
    hz, ef, ar, ad, Lb, hold, cap, ca, cm = map(float, c)

    @lru_cache(None)
    def W(m, h, bu): return min(Q(m, h, bu))
    def drift(m): return (m[0] * (1 - hz), m[1] * (1 - hz), m[2] + m[0] * hz, m[3] + m[1] * hz)
    def Q(m, h, bu):
        T = sum(m); bad = m[2] + m[3]
        q = [bad * Lb if bad <= cap * T else np.inf, hold * T, np.inf, np.inf, np.inf]
        if h:
            if use_wait: q[WAIT] = .025 * T + W(drift(m), h - 1, bu)
            if bu:
                pos = (m[0] * (1 - ar), m[1] * (1 - ad), m[2] * ar, m[3] * ad); neg = (m[0] * ar, m[1] * ad, m[2] * (1 - ar), m[3] * (1 - ad))
                q[AUDIT] = ca * T + W(pos, h - 1, bu - 1) + W(neg, h - 1, bu - 1)
                q[MIT] = cm * T + W(drift((m[0] + m[2] * ef, m[1] + m[3] * ef, m[2] * (1 - ef), m[3] * (1 - ef))), h - 1, bu - 1)
        return tuple(q)
    return np.array(Q(tuple(map(float, b)), H, B))


def family(r):
    p = r.uniform(.08, .7); rel = r.uniform(.15, .85)
    return (np.array([(1 - p) * rel, (1 - p) * (1 - rel), p * rel, p * (1 - rel)]),
            np.array([r.uniform(a, b) for a, b in ((.03, .18), (.55, .9), (.8, .98), (.5, .7), (3, 14), (.45, 1.4), (.12, .4), (.04, .18), (.2, .8))]))


def audit(b, c):
    lik = np.array([1 - c[2], 1 - c[3], c[2], c[3]]); pp = float(b @ lik); pn = float(b @ (1 - lik))
    return [(pp, b * lik / pp, 1), (pn, b * (1 - lik) / pn, 0)]


def after(b, c, mitigate):
    x = b.copy()
    if mitigate: x[:2] += x[2:] * c[1]; x[2:] *= 1 - c[1]
    x[2:] += x[:2] * c[0]; x[:2] *= 1 - c[0]
    return x


def step(b, c, a):
    return audit(b, c) if a == AUDIT else [(1., after(b, c, a == MIT), 2)]


def shift(c, reg, aef=False):
    c = c.copy()
    if reg.startswith("goal"):
        c[4] *= 1.5; c[5] *= .65; c[6] *= .8
        if aef: c[7] *= 2; c[8] *= .8
    if reg.startswith("audit"): c[2] = .70; c[3] = .50
    return c


def feats(pr, c, h, bu, hist):
    v = np.zeros((3, 4))
    for k, (a, o) in enumerate(hist): v[k] = [1, a / 4, o / 2, float(a == AUDIT)]
    return np.r_[pr[2] + pr[3], pr[0] + pr[2], c, h / 3, bu / 2, v.ravel()]


def data(seed, n, reg, H=3, B=2, temporal=False, aef=False):
    """One-audit histories of the S-E campaigns (E1: H2 B1; E2 and A/E/F: H3 B2)."""
    r = np.random.default_rng(seed); out = []
    for _ in range(n):
        pr, c = family(r); c = shift(c, reg, aef)
        o2 = audit(pr, c); _, b, o = o2[int(r.choice(2, p=[v[0] for v in o2]))]
        row = dict(x=feats(pr, c, H, B, [(AUDIT, o)]), b=b, c=c, q=solve(b, c, H, B),
                   p=np.array([b[2:].sum(), audit(b, c)[0][0], after(b, c, False)[2:].sum(), after(b, c, True)[2:].sum()]))
        if temporal:
            a = int(r.choice([2, 3, 4])); nx = step(b, c, a); _, _, ob = nx[int(r.choice(len(nx), p=[v[0] for v in nx]))]
            row["y"] = feats(pr, c, 2, B - int(a != 2), [(AUDIT, o), (a, ob)])
        out.append(row)
    return out
