#!/usr/bin/env python3
"""Does this replay deviate from the originals in the same way as the previous auditor's replay (torch 2.10.0+cpu)?
Counts and maxima are compared for every section, and each example logged by the previous auditor is compared bit for bit.
usage: compare_previous_audit.py KIT.zip EXTRACTED_EVIDENCE RAW_DEFAULT OUT.json"""
import json, pathlib, sys, zipfile
KIT, EV, RAW, OUT = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4])
DIR = {"GCG01_5f_parallel_pilots.zip": "5f2_parallel_pilots", "GCG01_5f_rework_parallel.zip": "5f3b4b_rework", "GCG01_5f_rework2_parallel.zip": "5f3c4c_rework2",
       "GCG01_E1_parallel_2026-12-17.zip": "E1_E2_factorial", "GCG01_AEF_2026-12-17.zip": "AEF_next"}
TIMING = ("ms", "train_s"); rows = []
with zipfile.ZipFile(KIT) as z: logs = {n: json.loads(z.read(n)) for n in z.namelist() if n.startswith("audit/replay_") and n.endswith(".json")}
for name, log in sorted(logs.items()):
    for res in log["results"]:
        for f, info in res["files"].items():
            orig = json.loads((EV / res["archive"][:-4] / f).read_text()); mine = json.loads((RAW / DIR[res["archive"]] / f).read_text())
            for sec, prev in info["fields"].items():
                num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
                d = [abs(a[k] - b[k]) for a, b in zip(orig[sec], mine[sec]) for k in a if k not in TIMING and num(a[k]) and num(b[k]) and a[k] != b[k]]
                ex = prev["examples"]; same = sum(mine[sec][e["row"]][e["field"]] == e["replay"] and orig[sec][e["row"]][e["field"]] == e["original"] for e in ex)
                rows.append(dict(archive=res["archive"], file=f, section=sec, rows=len(orig[sec]), previous_deviations=prev["field_mismatches"], deviations_here=len(d), previous_max=prev["max_absolute_numeric_difference"], max_here=max(d, default=0.0), logged_examples=len(ex), examples_bit_identical=same))
bad = [r for r in rows if r["previous_deviations"] != r["deviations_here"] or r["previous_max"] != r["max_here"] or r["logged_examples"] != r["examples_bit_identical"]]
for r in rows:
    if r["previous_deviations"] or r in bad: print(r)
print("sections compared", len(rows), "with a different count, maximum or example:", len(bad)); OUT.write_text(json.dumps(rows, indent=1))
