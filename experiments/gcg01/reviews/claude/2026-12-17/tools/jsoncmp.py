"""Recursive JSON comparison used for every replay of this review (reviewer's own code).

Differences with the project's harness (qualification/replay_archive.py, replay_node.py):
  * every key is compared, not only records/pairs/spectra (summary, checks, fits, analytic ... included);
  * three verdict levels are reported side by side and never merged:
      EXACT   - bit-identical JSON scalars,
      STRICT  - the historical criterion, rtol=1e-8 / atol=1e-10 on floats, exact on everything else,
      outside - fields violating STRICT, with count and maximum absolute/relative deviation per field;
  * wall-clock fields are listed explicitly and counted separately, never silently dropped.
The STRICT tolerance is the one fixed by the project before this review. It is not relaxed here.
"""
import json, math, collections

RTOL, ATOL = 1e-8, 1e-10


def compare(ref, new, timing=frozenset(), max_examples=8):
    st = dict(scalars=0, exact=0, strict=0, timing_scalars=0)
    fields, examples, structure = {}, [], []

    def note(path, kind, x, y):
        key = ".".join("[]" if isinstance(p, int) else str(p) for p in path)
        f = fields.setdefault(key, dict(not_exact=0, not_strict=0, max_abs=0.0, max_rel=0.0, kind=kind))
        f["not_exact"] += 1
        if kind in ("float", "int"):
            d = abs(x - y)
            f["max_abs"] = max(f["max_abs"], d)
            f["max_rel"] = max(f["max_rel"], d / max(abs(x), abs(y), 1e-300))
        bad = kind != "float" or not math.isclose(x, y, rel_tol=RTOL, abs_tol=ATOL)
        if bad:
            f["not_strict"] += 1
            if len(examples) < max_examples:
                examples.append(dict(path=path, expected=repr(x)[:160], actual=repr(y)[:160]))
        return not bad

    def walk(x, y, path, timed):
        if isinstance(x, dict) and isinstance(y, dict):
            if x.keys() != y.keys():
                structure.append(dict(path=path, missing=sorted(map(str, x.keys() - y.keys())),
                                      extra=sorted(map(str, y.keys() - x.keys()))))
            for k in x:
                if k in y:
                    walk(x[k], y[k], path + [k], timed or k in timing)
        elif isinstance(x, list) and isinstance(y, list):
            if len(x) != len(y):
                structure.append(dict(path=path, expected_len=len(x), actual_len=len(y)))
            for i, (u, v) in enumerate(zip(x, y)):
                walk(u, v, path + [i], timed)
        else:
            if timed:
                st["timing_scalars"] += 1
                return
            st["scalars"] += 1
            isnum = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
            if type(x) is type(y) and (x == y or (isinstance(x, float) and math.isnan(x) and math.isnan(y))):
                st["exact"] += 1; st["strict"] += 1
            elif isnum(x) and isnum(y) and math.isfinite(x) and math.isfinite(y):
                # ints that became floats (or differ) are only accepted when numerically equal
                if isinstance(x, int) and isinstance(y, int):
                    note(path, "int", x, y)
                elif note(path, "float", float(x), float(y)):
                    st["strict"] += 1
            else:
                note(path, "value", x, y)

    walk(ref, new, [], False)
    status = ("EXACT" if st["exact"] == st["scalars"] else "STRICT" if st["strict"] == st["scalars"] else "OUTSIDE_STRICT")
    if structure:
        status = "STRUCTURE_DIFFERS/" + status
    return dict(status=status, **st, outside_strict=st["scalars"] - st["strict"], structure=structure[:20],
                structure_count=len(structure), fields=fields, examples=examples)


def canonical_sha(records, drop):
    import hashlib
    clean = [{k: v for k, v in r.items() if k not in drop} for r in records]
    return hashlib.sha256(json.dumps(clean, sort_keys=True, separators=(",", ":"), allow_nan=True).encode()).hexdigest()
