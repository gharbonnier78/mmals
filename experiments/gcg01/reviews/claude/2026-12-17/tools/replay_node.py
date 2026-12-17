#!/usr/bin/env python3
"""GCG-01 independent review, gate Q2: replay of the 25 historical JavaScript scripts.

usage: replay_node.py NODE_BINARY GCG01_CHECKOUT OUT_DIR [script ...]

The project's own harness (qualification/replay_node.py) had never been executed and, by design,
reports a mismatch for every script that stores wall-clock values.  Here wall-clock fields are
declared explicitly below, counted separately, and everything else must match.
"""
import json, os, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from jsoncmp import compare

NODE, CK, OUT = sys.argv[1], pathlib.Path(sys.argv[2]).resolve(), pathlib.Path(sys.argv[3]).resolve()
R = {"s0/s0.mjs": "s0/development_smoke.json", "s0/s02_coverage.mjs": "s0/s02_coverage_results.json",
     "s0/s03_oracle.mjs": "s0/s03_oracle_results.json", "g31/baseline_pilot.mjs": "g31/baseline_pilot_results.json",
     "g32/closed_loop.mjs": "g32/closed_loop_results.json"}
for s in ("geometry_pilot", "history_latent", "typed_intent"):
    R[f"g33/{s}.mjs"] = f"g33/{s}_results.json"
for s in ("catalogue_scale", "classical_limits", "closed_router", "controlled_monitor", "costly_evaluator", "coupled_allocation",
          "freshness_monitor", "hybrid", "hybrid_bound_control", "interval_guard", "meta_pomdp", "misspecification",
          "optimized_search", "robust_meta_pomdp", "robust_scalability", "sequential_monitor", "shadow_router"):
    R[f"g34/{s}.mjs"] = f"g34/{s}" + ("_summary.json" if s == "sequential_monitor" else "_results.json")
assert len(R) == 25

# Wall-clock fields, and fields computed from them (projections/thresholds of the costly evaluator).
TIMING = {
    "g34/catalogue_scale.mjs": {"trainingMs", "ms", "meanMs", "raw"},
    "g34/costly_evaluator.mjs": {"trainingMs", "labelMs", "ms", "meanMs", "raw", "projections", "extraMs", "thresholdMs"},
    "g34/classical_limits.mjs": {"rootMs", "totalMs", "msComplete"},
    "g34/robust_scalability.mjs": {"rootMs", "totalMs"},
    "g34/coupled_allocation.mjs": {"elapsed", "ms"},
    "g34/optimized_search.mjs": {"elapsedMs", "medianBatchMs", "meanMsPerCall"},
}
OUT.mkdir(parents=True, exist_ok=True)
rep = {"node": subprocess.check_output([NODE, "--version"], text=True).strip(),
       "v8": subprocess.check_output([NODE, "-p", "process.versions.v8"], text=True).strip(), "cases": {}}
corpus = OUT / "s03_corpus.json"
for script in (sys.argv[4:] or R):
    ref = CK / R[script]
    args = [NODE, str(CK / script)]
    if script == "g31/baseline_pilot.mjs":
        if not corpus.exists():
            corpus.write_bytes(subprocess.run([NODE, str(CK / "s0/s03_oracle.mjs"), "--corpus"], capture_output=True, check=True).stdout)
        args.append(str(corpus))
    t = time.time()
    p = subprocess.run(args, cwd=CK, capture_output=True)
    dt = time.time() - t
    stem = script.replace("/", "_").removesuffix(".mjs")
    (OUT / f"{stem}.json").write_bytes(p.stdout)
    if p.stderr:
        (OUT / f"{stem}.stderr.log").write_bytes(p.stderr)
    e = {"reference": R[script], "exit": p.returncode, "seconds": round(dt, 2), "declared_timing_fields": sorted(TIMING.get(script, []))}
    if p.returncode == 0:
        e.update(compare(json.loads(ref.read_text()), json.loads(p.stdout), TIMING.get(script, frozenset())))
    else:
        e["status"] = "ERROR"; e["stderr"] = p.stderr.decode(errors="replace")[-600:]
    rep["cases"][script] = e
    (OUT / "node_replay_report.json").write_text(json.dumps(rep, indent=1))
    print(f"{script:34s} {e['status']:34s} {dt:7.1f}s scalars={e.get('scalars')} exact={e.get('exact')} outside={e.get('outside_strict')} timing={e.get('timing_scalars')} struct={e.get('structure_count')}", flush=True)
