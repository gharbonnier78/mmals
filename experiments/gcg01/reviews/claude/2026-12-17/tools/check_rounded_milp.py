#!/usr/bin/env python3
"""Is the rounded MILP table committed to GitHub a faithful rounding of the original full-precision file?
usage: check_rounded_milp.py GCG01_CHECKOUT EXTRACTED_EVIDENCE OUT.json"""
import json, pathlib, sys
CK, EV, OUT = map(pathlib.Path, sys.argv[1:4])
small = json.loads((CK / "g34/milp_allocation_results_rounded.json").read_text()); full = json.loads((EV / "outer/evidence/milp_allocation_results.json").read_text())
res = dict(values=0, equal=0, worst_rounding_error=0.0, different=[])
def walk(a, b, path):
    if isinstance(a, dict):
        if set(a) != set(b): res["different"].append(dict(path=path, only_rounded=sorted(set(a) - set(b)), only_full=sorted(set(b) - set(a))))
        for k in a.keys() & b.keys(): walk(a[k], b[k], f"{path}.{k}")
    elif isinstance(a, list):
        if len(a) != len(b): res["different"].append(dict(path=path, lengths=[len(a), len(b)]))
        for i, (x, y) in enumerate(zip(a, b)): walk(x, y, f"{path}[{i}]")
    else:
        res["values"] += 1
        if isinstance(a, float) or isinstance(b, float):
            d = len(repr(float(a)).split(".")[1]) if "e" not in repr(a) else 12; e = abs(a - b); res["worst_rounding_error"] = max(res["worst_rounding_error"], e)
            ok = e <= .500001 * 10 ** -min(d, 12) or any(round(b, n) == a for n in range(13))
        else: ok = a == b
        res["equal"] += ok
        if not ok: res["different"].append(dict(path=path, rounded=a, full=b))
walk(small, full, "$"); med = [d for d in res["different"] if "rounded" in d]; rec = [d for d in med if ".records" in d["path"]]
res["record_values_not_a_faithful_rounding"] = len(rec); res["all_value_differences_are_medians_of_rounded_times"] = all(d["path"].endswith("median_ms") and abs(d["rounded"] - d["full"]) < 1e-4 for d in med)
print({k: v for k, v in res.items() if k != "different"}); print("renamed or missing keys:", sorted({str((d["only_rounded"], d["only_full"])) for d in res["different"] if "only_full" in d})); OUT.write_text(json.dumps(res, indent=1))
