#!/usr/bin/env python3
"""Same code, same seeds, same machine, two floating-point kernel sets: what moves?

Compares the regenerated outputs of replay_python.py obtained with the host default kernels (AVX-512)
and with AVX2/Haswell kernels.  Fields are grouped by scientific role, because the project's single strict
tolerance treats a changed decision and a changed cache counter in the same way.  Sections "records" and
"pairs" hold individual rows; "summary" holds the means that the project publishes.
usage: portability_summary.py RAW_DEFAULT RAW_AVX2 OUT.json
"""
import json, math, pathlib, sys
A, B, OUT = map(pathlib.Path, sys.argv[1:4]); rep = {}
ROLE = {"decision": ("regret", "optimal", "gap", "mean_gap", "loss", "go", "both_optimal", "pair_regret", "learned_distinct", "recall", "fp", "cert", "certified", "checked", "evaluated", "evals"),
        "search effort": ("nodes", "rank_nodes", "ranking_nodes", "full_nodes", "relax_nodes", "skips", "pruned"), "latent distance": ("distance",), "reconstruction error": ("rmse", "prediction_mse", "target_r2", "mse"), "conditioning": ("cond", "median_cond")}
num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
for d in sorted(p for p in A.iterdir() if p.is_dir()):
    for f in sorted(d.glob("*.json")):
        if f.name == "replay_report.json" or not (B / d.name / f.name).exists(): continue
        x, y = json.loads(f.read_text()), json.loads((B / d.name / f.name).read_text()); out = {}
        for sec in ("records", "pairs", "summary"):
            if not isinstance(x.get(sec), list): continue
            for role, keys in ROLE.items():
                n = ch = 0; mr = ma = 0.0; where = set(); rows = set()
                for i, (r, s) in enumerate(zip(x[sec], y[sec])):
                    for k in keys:
                        if k in r and num(r[k]) and num(s[k]):
                            n += 1
                            if not math.isclose(r[k], s[k], rel_tol=1e-8, abs_tol=1e-10):
                                ch += 1; rows.add(i); ma = max(ma, abs(r[k] - s[k])); mr = max(mr, abs(r[k] - s[k]) / max(abs(r[k]), abs(s[k])))
                                if role == "decision": where.add(str({q: r[q] for q in ("method", "mode", "k", "goal") if q in r}))
                if n: out[f"{sec}: {role}"] = dict(values=n, outside_strict=ch, rows=len(rows), max_relative_change=mr, max_absolute_change=ma) | ({"where": sorted(where)} if where else {})
        rep[f"{d.name}/{f.name}"] = out
        print(f"{d.name}/{f.name}")
        moved = {k: v for k, v in out.items() if v["outside_strict"]}
        if not moved: print("      no value outside the strict tolerance")
        for k, v in moved.items(): print(f"      {k:32s} {v['outside_strict']:5d} of {v['values']:5d} values, {v['rows']:4d} rows, max relative {v['max_relative_change']:.3g}, max absolute {v['max_absolute_change']:.3g}", "only in " + "; ".join(v["where"]) if v.get("where") else "")
mean = max((v["max_relative_change"] for o in rep.values() for k, v in o.items() if k == "summary: search effort"), default=0)
print(f"\nlargest relative change of a published mean of search effort: {100 * mean:.2f}%")
print("rows whose decision or regret changes:", {k: o["records: decision"]["rows"] for k, o in rep.items() if o.get("records: decision", {}).get("rows")})
OUT.write_text(json.dumps(rep, indent=1))
