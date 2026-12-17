#!/usr/bin/env python3
"""Recomputes every confidence interval and paired win/tie/loss count quoted in the Python-campaign reports, and
the headline ratios of all reports, from the raw records (original archives; result files in GitHub for JavaScript;
regenerated data for the primary S1 / 5f.3d / 5f.4d campaign whose archive is missing).
usage: check_intervals.py GCG01_CHECKOUT EVIDENCE REPLAY_PY OUT.json"""
import json, pathlib, sys
from collections import defaultdict
import numpy as np
from scipy.stats import t as tdist
CK, EV, RP, OUT = map(pathlib.Path, sys.argv[1:5])
L = lambda p: json.loads(pathlib.Path(p).read_text())
rows = []


def ci(d):
    d = np.asarray(d, float); n = len(d); h = tdist.ppf(.975, n - 1) * d.std(ddof=1) / np.sqrt(n)
    return float(d.mean()), float(d.mean() - h), float(d.mean() + h)


def chk(campaign, what, printed, computed, dec=6):
    p = [printed] if np.isscalar(printed) else list(printed); c = [computed] if np.isscalar(computed) else list(computed)
    ok = len(p) == len(c) and all(abs(a - b) <= .5000001 * 10 ** -dec for a, b in zip(p, c))
    rows.append(dict(campaign=campaign, quantity=what, printed=p, recomputed=[round(float(x), dec + 2) for x in c], match=bool(ok)))
    print("OK  " if ok else "DIFF", campaign, "|", what, "| printed", p, "| recomputed", [round(float(x), dec + 1) for x in c])


def fam(R, a, b, sel, fld="regret", key="mode", unit="family"):
    """per-family difference a-b after averaging neural seeds inside each family."""
    g = defaultdict(lambda: defaultdict(list))
    for r in R:
        if sel(r) and r[key] in (a, b): g[r[unit]][r[key]].append(r[fld])
    return [np.mean(v[a]) - np.mean(v[b]) for _, v in sorted(g.items()) if a in v and b in v]


def wtl(d, eps=1e-9): d = np.asarray(d); return [int((d < -eps).sum()), int((abs(d) <= eps).sum()), int((d > eps).sum())]


# --- S1 primary (regenerated, byte-identical to the published hash of the lost original)
S = L(RP / "S1_primary_spectral/spectral_transfer.json")
for st, pr in ((True, [.989958, .749543, .198052, .010547]), (False, [.752246, .192583, .018307, .003997])):
    chk("S1 primary", f"mean canonical correlations stable={st}", pr, np.mean([c["canonical"] for c in S["checks"] if c["k"] == 4 and c["stable"] == st], axis=0))
chk("S1 primary", "max identity residual", 4.3521e-14, max(c["formula_error"] for c in S["checks"]), 17)
def s1(k, g):
    f = lambda st: np.array([r["regret"] for r in S["records"] if r["method"] == "TCCA" and r["k"] == k and r["goal"] == g and r["stable"] == st])
    return ci(f(True) - f(False))
chk("S1 primary", "TCCA k1 operational regret, stable-unpredictable", [.399778, .396227, .403328], s1(1, 0))
chk("S1 primary", "TCCA k2 critical regret, stable-unpredictable", [.817850, .792740, .842960], s1(2, 1))

# --- 5f.3d A and 5f.4d B primary (regenerated)
A = L(RP / "5f3d4d_primary_rework3/5f_rework3_A.json")["records"]; B = L(RP / "5f3d4d_primary_rework3/5f_rework3_B.json")["records"]
for reg, pr, w in (("matched", [-.002863, -.007532, .001805], [2, 10, 0]), ("goal_shift", [-.014817, -.047429, .017795], [1, 11, 0])):
    d = fam(A, "ML", "BOUND", lambda r: r["h"] == 5 and r["cap"] == 256 and r["regime"] == reg)
    chk("5f.3d A", f"H5 cap256 ML-BOUND {reg}", pr, ci(d)); chk("5f.3d A", f"H5 cap256 win/tie/loss {reg}", w, wtl(d), 0)
for reg, p1, p2 in (("matched", [-.006360, -.015566, .002846], [-.001176, -.013098, .010747]), ("goal_shift", [-.004492, -.011920, .002936], [-.004681, -.014239, .004878]),
                    ("audit_shift", [-.022359, -.031803, -.012915], [-.013656, -.026144, -.001167])):
    chk("5f.4d B", f"PAIR-RANDOM {reg}", p1, ci(fam(B, "JOINT_PAIR", "JOINT_RANDOM", lambda r: r["regime"] == reg)))
    chk("5f.4d B", f"PAIR-JOINT {reg}", p2, ci(fam(B, "JOINT_PAIR", "JOINT", lambda r: r["regime"] == reg)))

# --- supplement
SB = L(EV / "GCG01_2026-12-17_supplement/5f_rework3_B.json")["records"]
for reg, pr in (("matched", [-.002174, -.009562, .005213]), ("goal_shift", [-.007971, -.014400, -.001542]), ("audit_shift", [-.007335, -.015191, .000521])):
    chk("supplement B", f"PAIR-RANDOM {reg}", pr, ci(fam(SB, "JOINT_PAIR", "JOINT_RANDOM", lambda r: r["regime"] == reg)))
SS = L(EV / "GCG01_2026-12-17_supplement/spectral_transfer_results.json")["records"]
f = lambda st: np.array([r["regret"] for r in SS if r["mode"] == "TCCA" and r["k"] == 1 and r["goal"] == 0 and r["stable"] == st])
chk("supplement S", "TCCA k1 operational regret, stable-IID", [.496909, .486182, .507636], ci(f(True) - f(False)))

# --- E2
E2 = L(EV / "GCG01_E1_parallel_2026-12-17/E_rework_results.json")["records"]
def e2(a, b, pl, reg, k=2): return fam(E2, a, b, lambda r: r["planner"] == pl and r["regime"] == reg and r["k"] == k, unit="seed")
for reg, p1, p2 in (("matched", [-.002096, -.004667, .000475], [.001948, .000211, .003686]), ("goal", [.006881, -.002148, .015910], [.000585, -.000536, .001705]),
                    ("audit", [.004631, -.011173, .020435], [.001431, -.002368, .005230])):
    chk("E2", f"k2 DIRECT ADVANTAGE-PREDICTIVE {reg}", p1, ci(e2("ADVANTAGE", "PREDICTIVE", "DIRECT", reg)))
    chk("E2", f"k2 VERIFY1 ADVANTAGE-BELIEF {reg}", p2, ci(e2("ADVANTAGE", "BELIEF", "VERIFY1", reg)))
A1 = L(EV / "GCG01_E1_parallel_2026-12-17/A_results.json")["records"]
m = lambda mode, fl: np.mean([r[fl] for r in A1 if r["n"] == 5 and r["cap"] == 1 and r["mode"] == mode])
chk("E1-A", "11 actions: nodes saved by LEARNED vs MPC2 (%)", 58.08, 100 * (1 - m("LEARNED", "nodes") / m("MPC2", "nodes")), 2)
chk("E1-A", "11 actions: time saved by LEARNED vs MPC2 (%)", 50.46, 100 * (1 - m("LEARNED", "ms") / m("MPC2", "ms")), 2)

# --- 5f.2 / 5f.3b-4b / 5f.3c-4c paired counts and ratios
P = L(EV / "GCG01_5f_parallel_pilots/5f_parallel_B.json")["records"]; mm = lambda mo: np.mean([r["regret"] for r in P if r["mode"] == mo])
for o, pr, w in (("PRED", 38.25, [35, 2, 13]), ("Q", 8.80, [25, 13, 12]), ("RAW", 14.46, [32, 4, 14])):
    chk("5f.4a", f"JOINT regret reduction vs {o} (%)", pr, 100 * (1 - mm("JOINT") / mm(o)), 2)
    chk("5f.4a", f"JOINT vs {o} win/tie/loss over 50 families", w, wtl(fam(P, "JOINT", o, lambda r: True)), 0)
RA = L(EV / "GCG01_5f_rework_parallel/5f_rework_A.json")["records"]
for n, w16, w64 in ((16, [0, 6, 2], [0, 7, 1]), (32, [0, 6, 2], [0, 6, 2]), (48, [0, 5, 3], [0, 7, 1])):
    for bu, w in ((16, w16), (64, w64)):
        chk("5f.3b", f"LEARNED vs MARGINAL win/tie/loss N{n} budget {bu}", w, wtl(fam(RA, "LEARNED", "MARGINAL", lambda r: r["n"] == n and r["budget"] == bu, "gap")), 0)
R2A = L(EV / "GCG01_5f_rework2_parallel/5f_rework2_A.json")["records"]
for h, reg, w in ((5, "matched", [2, 21, 1]), (4, "matched", [0, 21, 3]), (4, "goal_shift", [0, 23, 1]), (5, "goal_shift", [0, 22, 2])):
    chk("5f.3c", f"k1 ML vs MPC2 win/tie/loss H{h} {reg}", w, wtl(fam(R2A, "ML", "MPC2", lambda r: r["h"] == h and r["k"] == 1 and r["regime"] == reg)), 0)
R2B = L(EV / "GCG01_5f_rework2_parallel/5f_rework2_B.json")["records"]
for reg, w, pct in (("matched", [34, 14, 12], 32.9), ("goal_shift", [19, 30, 11], 41.7), ("audit_shift", [23, 24, 13], 7.9)):
    d = fam(R2B, "JOINT_PAIR", "JOINT", lambda r: r["regime"] == reg); chk("5f.4c", f"JOINT_PAIR vs JOINT win/tie/loss {reg}", w, wtl(d), 0)
    q = lambda mo: np.mean([r["regret"] for r in R2B if r["mode"] == mo and r["regime"] == reg]); chk("5f.4c", f"regret reduction {reg} (%)", pct, 100 * (1 - q("JOINT_PAIR") / q("JOINT")), 1)

# --- MILP ratios
ML = L(EV / "outer/evidence/milp_allocation_results.json"); s = {(x["n"], x["method"]): x for x in ML["summary"]}
chk("5f.1c", "N96 greedy mean loss excess (%)", .979, 100 * (s[96, "GREEDY"]["loss"] / s[96, "MILP"]["loss"] - 1), 3)
chk("5f.1c", "N96 Beam8 mean loss excess (%)", .362, 100 * (s[96, "BEAM8"]["loss"] / s[96, "MILP"]["loss"] - 1), 3)
chk("5f.1c", "N96 median time ratio MILP/greedy", 24.7, s[96, "MILP"]["median_ms"] / s[96, "GREEDY"]["median_ms"], 1)
chk("5f.1c", "N96 median time ratio MILP/Beam8", 3.26, s[96, "MILP"]["median_ms"] / s[96, "BEAM8"]["median_ms"], 2)
chk("5f.1c", "optimal statuses", 30, sum(r.get("status") == 0 for r in ML["records"] if r["method"] == "MILP"), 0)
# --- JavaScript reports: headline ratios (result files committed in GitHub)
G = lambda f: L(CK / f)["summary"]
z = {(x["split"], x["kind"]): x["regret"] for x in G("g32/closed_loop_results.json")}
chk("G3.2", "B2 vs B1 regret, validation reduction and shift increase (%)", [40.1, 103.6], [100 * (1 - z["validation", "B2"] / z["validation", "B1"]), 100 * (z["shift", "B2"] / z["shift", "B1"] - 1)], 1)
z = {(x["split"], x["mode"]): x["q"] for x in G("g34/hybrid_bound_control_results.json")}
for sp, pr in (("validation", [29.31, 27.92, 1.94]), ("shift", [41.47, 37.40, 6.50])):
    chk("G3.4a", f"recursive Q counts saved, {sp}: CERTIFIED/FULL, BOUND/FULL, CERTIFIED/BOUND (%)", pr, [100 * (1 - z[sp, a] / z[sp, b]) for a, b in (("CERTIFIED", "FULL"), ("BOUND_ONLY", "FULL"), ("CERTIFIED", "BOUND_ONLY"))], 2)
z = {(x["split"], x["cost"], x["mode"]): x["total"] for x in L(CK / "g34/sequential_monitor_summary.json")["sensitivity"]}; d = z["abrupt", .0005, "PERIODIC"] - z["abrupt", .0005, "ADAPTIVE_EXPIRY"]
chk("G3.4c.4b", "cost advantage, abrupt", .011742, d); chk("G3.4c.4b", "same, in % of the periodic cost", 1.68, 100 * d / z["abrupt", .0005, "PERIODIC"], 2)
z = {(x["split"], x["B"], x["kind"]): x for x in G("g34/meta_pomdp_results.json")}
chk("G3.4c.5c", "matched B6 excess cost: MPC3, myopic, no audit, periodic2, periodic4, frozen (%)", [2.49, 6.78, 13.68, 18.45, 33.38, 58.58], [100 * (z["matched", 6, k]["cost"] / z["matched", 6, "EXACT"]["cost"] - 1) for k in ("MPC3", "MYOPIC", "EXACT_NO_AUDIT", "PERIODIC2", "PERIODIC4", "FROZEN")], 2)
chk("G3.4c.5c", "mismatch B6 violations per period: exact, no audit (%)", [25.69, 19.79], [100 * z["mismatch", 6, k]["violation"] / 8 for k in ("EXACT", "EXACT_NO_AUDIT")], 2)
z = {(x["regime"], x["B"], x["mode"]): x for x in G("g34/robust_meta_pomdp_results.json")}
chk("G3.4c.5d", "MPC3 memo states saved, matched B6 (%)", 85.94, 100 * (1 - z["matched", 6, "ROBUST_MPC3"]["states"] / z["matched", 6, "ROBUST"]["states"]), 2)
z = {(x["H"], x["B"], x["mode"]): x for x in G("g34/robust_scalability_results.json")}; e, m = z[8, 9, "EXACT"], z[8, 9, "MPC3"]
chk("G3.4c.5e", "H8 B9 MPC3: matched loss, in-box loss, memo entries saved (%)", [2.38, 2.04, 98.38], [100 * (m["matched"]["cost"] / e["matched"]["cost"] - 1), 100 * (m["inside"]["cost"] / e["inside"]["cost"] - 1), 100 * (1 - m["states"] / e["states"])], 2)
z = {(x["N"], x["B"], x["type"], x["mode"]): x for x in G("g34/coupled_allocation_results.json")}; e = z[16, 4, "coupled", "EXACT"]
chk("5f.1b", "N16 B4 subset scores saved: BEAM8, GREEDY (%)", [88.05, 97.66], [100 * (1 - z[16, 4, "coupled", k]["visits"] / e["visits"]) for k in ("BEAM8", "GREEDY")], 2)
chk("5f.1b", "N16 B4 GREEDY nominal loss excess (%)", .394, 100 * (z[16, 4, "coupled", "GREEDY"]["matched"]["loss"] / e["matched"]["loss"] - 1), 3)
b, g = z[48, 12, "coupled", "BEAM8"], z[48, 12, "coupled", "GREEDY"]
chk("5f.1b", "N48 B12 BEAM8 vs GREEDY: loss reduction (%)", .768, 100 * (1 - b["matched"]["loss"] / g["matched"]["loss"]), 3); chk("5f.1b", "N48 B12 BEAM8 vs GREEDY: subset scores ratio", 7.03, b["visits"] / g["visits"], 2)
OUT.write_text(json.dumps(dict(total=len(rows), matching=sum(r["match"] for r in rows), checks=rows), indent=1))
print("\nTOTAL", len(rows), "matching", sum(r["match"] for r in rows))
