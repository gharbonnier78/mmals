#!/usr/bin/env python3
"""Traceability audit: is every precise number printed in a report derivable from the raw data?

For each report, every numeric token with at least 4 significant digits is looked up, at its printed
precision, in the pool of values obtained from the corresponding raw JSON:
  - every scalar outside per-record lists (summary, diagnostics, parameters ...),
  - means (and medians) of every numeric record field over every subset of categorical keys,
  - the same values x100 (percentages).
Tokens that are not found are listed for manual review: most are legitimate derived quantities
(differences, ratios, hashes, seeds), the others are candidate transcription errors.
A match proves derivability, not correctness of the interpretation.

usage: trace_numbers.py GCG01_CHECKOUT EVIDENCE_ROOT REPLAY_PY_DIR OUT.json
"""
import itertools, json, math, pathlib, re, sys
from collections import defaultdict
CK, EV, RP, OUT = map(pathlib.Path, sys.argv[1:5])
G = CK / "g34"
J = {
 "g31/G31_PILOT_REPORT.md": [CK/"g31/baseline_pilot_results.json"],
 "g32/G32_CLOSED_LOOP_REPORT.md": [CK/"g32/closed_loop_results.json"],
 "g33/G33A_HISTORY_LATENT_REPORT.md": [CK/"g33/history_latent_results.json"],
 "g33/G33B_GEOMETRY_REPORT.md": [CK/"g33/geometry_pilot_results.json"],
 "g33/G33C_TYPED_INTENT_REPORT.md": [CK/"g33/typed_intent_results.json"],
 "g34/G34A_HYBRID_REPORT.md": [G/"hybrid_bound_control_results.json", G/"hybrid_results.json"],
 "g34/G34B_OPTIMIZED_SEARCH_REPORT.md": [G/"optimized_search_results.json"],
 "g34/G34C1_CATALOGUE_SCALE_REPORT.md": [G/"catalogue_scale_results.json"],
 "g34/G34C2_COSTLY_EVALUATOR_REPORT.md": [G/"costly_evaluator_results.json"],
 "g34/G34C3_MISSPECIFICATION_REPORT.md": [G/"misspecification_results.json"],
 "g34/G34C4A_INTERVAL_GUARD_REPORT.md": [G/"interval_guard_results.json"],
 "g34/G34C4B_SEQUENTIAL_MONITOR_REPORT.md": [G/"sequential_monitor_summary.json"],
 "g34/G34C4C_CONTROLLED_MONITOR_REPORT.md": [G/"controlled_monitor_results.json"],
 "g34/G34C4D_FRESHNESS_MONITOR_REPORT.md": [G/"freshness_monitor_results.json"],
 "g34/G34C5A_SHADOW_ROUTER_REPORT.md": [G/"shadow_router_results.json"],
 "g34/G34C5B_CLOSED_ROUTER_REPORT.md": [G/"closed_router_results.json"],
 "g34/G34C5C_META_POMDP_REPORT.md": [G/"meta_pomdp_results.json"],
 "g34/G34C5D_ROBUST_META_POMDP_REPORT.md": [G/"robust_meta_pomdp_results.json"],
 "g34/G34C5E_ROBUST_SCALABILITY_REPORT.md": [G/"robust_scalability_results.json"],
 "g34/G34C5F1A_CLASSICAL_LIMITS_REPORT.md": [G/"classical_limits_results.json"],
 "g34/G34C5F1B_COUPLED_ALLOCATION_REPORT.md": [G/"coupled_allocation_results.json"],
 "g34/G34C5F1C_MILP_REPORT.md": [EV/"outer/evidence/milp_allocation_results.json"],
 "g34/G34C5F2_PARALLEL_PILOTS_REPORT.md": sorted((EV/"GCG01_5f_parallel_pilots").glob("*.json")),
 "g34/G34C5F3B_4B_REWORK_REPORT.md": sorted((EV/"GCG01_5f_rework_parallel").glob("*.json")),
 "g34/G34C5F3C_4C_DECISION_GEOMETRY_REPORT.md": sorted((EV/"GCG01_5f_rework2_parallel").glob("*.json")),
 "g34/G34C5F3D_4D_SPECTRAL_REPORT.md": [RP/"S1_primary_spectral/spectral_transfer.json", RP/"5f3d4d_primary_rework3/5f_rework3_A.json", RP/"5f3d4d_primary_rework3/5f_rework3_B.json"],
 "g34/G34C5F3D_4D_SPECTRAL_SUPPLEMENT_REPORT.md": sorted((EV/"GCG01_2026-12-17_supplement").glob("*.json")),
 "g34/G34C5F3E_E1_SPECTRAL_FACTORIAL_REPORT.md": sorted((EV/"GCG01_E1_parallel_2026-12-17").glob("*.json")),
 "g34/GCG01_AEF_PARALLEL_REPORT_2026-12-17.md": sorted((EV/"GCG01_AEF_2026-12-17").glob("*.json")),
}


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def flatten(rec, pre=""):
    out = {}
    for k, v in rec.items():
        if isinstance(v, dict): out.update(flatten(v, pre + k + "."))
        else: out[pre + k] = v
    return out


def pool_from(js):
    vals = set()
    def add(v):
        if is_num(v): vals.add(float(v)); vals.add(100.0 * v)
    def walk(x):
        if isinstance(x, dict):
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
        else: add(x)
    for k, v in js.items():
        if isinstance(v, list) and len(v) > 60 and isinstance(v[0], dict):
            rows = [flatten(r) for r in v]
            keys = [c for c in rows[0] if all(not isinstance(r.get(c), (list, float)) for r in rows) and len({str(r.get(c)) for r in rows}) <= 40
                    and c not in ("regret", "optimal", "nodes", "cert", "learned_distinct", "both_optimal", "full_nodes", "rank_ok", "checked")]
            nums = [c for c in rows[0] if sum(is_num(r.get(c)) or isinstance(r.get(c), bool) for r in rows) > len(rows) * .2 and c not in ("seed", "family", "trial")]
            keys = [c for c in keys if c not in ("params", "goals")][:9]
            for r in range(0, min(len(keys), 6) + 1):
                for sub in itertools.combinations(keys, r):
                    if r >= 5 and len(keys) > 7: continue
                    g = defaultdict(list)
                    for row in rows: g[tuple(str(row.get(c)) for c in sub)].append(row)
                    if len(g) > 2500: continue
                    for rr in g.values():
                        for c in nums:
                            xs = [float(x[c]) for x in rr if x.get(c) is not None and not isinstance(x.get(c), (list, str))]
                            if xs:
                                add(sum(xs) / len(xs))
                                if c in ("ms", "cond"):
                                    s = sorted(xs); n = len(s); add((s[(n - 1) // 2] + s[n // 2]) / 2); add(max(s))
        else: walk(v)
    return vals


NUM = re.compile(r"(?<![\w.\-/])[-+]?(?:\d+(?:,\d{3})+|\d*\.\d+|\d+)(?:e-?\d+)?(?![\w\-]*[a-zA-Z]{3,}\d|\d)")
FIG = {"g34c5e_results": [G/"robust_scalability_results.json"], "g34c5f1a_classical_limits": [G/"classical_limits_results.json"],
       "g34c5f1b_coupled_allocation": [G/"coupled_allocation_results.json"], "g34c5f1c_milp_comparison": [EV/"outer/evidence/milp_allocation_results.json"],
       "g34c5f_parallel_pilots": sorted((EV/"GCG01_5f_parallel_pilots").glob("*.json")), "g34c5f3b4b_rework": sorted((EV/"GCG01_5f_rework_parallel").glob("*.json")),
       "g34c5f4c_decision_geometry": sorted((EV/"GCG01_5f_rework2_parallel").glob("*.json")), "gcg01_e2_geometry_factorial": sorted((EV/"GCG01_E1_parallel_2026-12-17").glob("*.json")),
       "gcg01_f_sampling_projection": sorted((EV/"GCG01_AEF_2026-12-17").glob("F_*.json")), "gcg01_spectral_supplement": sorted((EV/"GCG01_2026-12-17_supplement").glob("spectral*.json")),
       "gcg01_spectral_transfer_results": [RP/"S1_primary_spectral/spectral_transfer.json"]}
J |= {f"explain/{k}.svg": v for k, v in FIG.items()}
rep = {}
for md, files in J.items():
    text = (CK / md).read_text(); svg = md.endswith(".svg"); MIN = 3 if svg else 4
    if svg:                                                          # only the text printed in the figure, decimal commas normalised
        text = " ; ".join(re.sub(r"<[^>]+>", "", m) for m in re.findall(r"<text[^>]*>(.*?)</text>", text, flags=re.S))
        text = re.sub(r"(?<=\d)[\u00a0\u202f ](?=\d{3}\b)", "", text); text = re.sub(r"(?<=\d),(?=\d)", ".", text)
    text = re.sub(r"```json.*?```", "", text, flags=re.S)          # paired JSON blocks are checked separately
    text = re.sub(r"https?://\S+|\b[0-9a-f]{16,}\b|2026\d{5,}|`[^`]*`", " ", text)
    pool = set()
    for f in files: pool |= pool_from(json.loads(pathlib.Path(f).read_text()))
    srt = sorted(pool)
    import bisect
    ok = 0; miss = []
    for m in NUM.finditer(text):
        tok = m.group().replace(",", "").lstrip("+")
        digits = re.sub(r"e.*", "", tok).replace("-", "").replace(".", "").lstrip("0")
        if len(digits) < MIN: continue
        v = float(tok); dec = len(tok.split("e")[0].split(".")[1]) if "." in tok else 0
        ex = int(tok.split("e")[1]) if "e" in tok else 0
        tol = 0.5000001 * 10 ** (-dec + ex)
        hit = False
        for s in (v, -v):
            i = bisect.bisect_left(srt, s - tol)
            if i < len(srt) and srt[i] <= s + tol: hit = True
        if hit: ok += 1
        else: miss.append((m.group(), text[max(0, m.start() - 60):m.end() + 30].replace("\n", " ")))
    rep[md] = dict(tokens=ok + len(miss), derivable=ok, to_review=[dict(token=a, context=b) for a, b in miss])
    print(f"{md:55s} tokens={ok+len(miss):4d} derivable={ok:4d} to review={len(miss)}", flush=True)
tot = lambda f: [sum(v[k] for m, v in rep.items() if m.endswith(f)) for k in ("tokens", "derivable")]
print("REPORTS (>=4 significant digits) tokens, derivable:", tot(".md")); print("FIGURES (>=3 significant digits) tokens, derivable:", tot(".svg"))
OUT.write_text(json.dumps(rep, indent=1, ensure_ascii=False))
