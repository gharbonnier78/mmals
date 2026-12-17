#!/usr/bin/env bash
# GCG-01 independent review: complete verification run, in order.  No new scientific experiment.  About 30 minutes on two cores.
# usage: run_all.sh CHECKOUT_AT_d5e1a5a KIT.zip VENV_PINNED VENV_REVIEW NODE_22.16.0 OUT_DIR
#   ONLY="20_effective_horizon 21_synthesis" run_all.sh ...   replays selected steps in an existing OUT_DIR
set -u
CK=$(realpath "$1"); KIT=$(realpath "$2"); VP=$(realpath "$3"); VR=$(realpath "$4"); NODE=$(realpath "$5"); OUT=$(realpath -m "$6")
T=$(dirname "$(realpath "$0")"); G=$CK/experiments/gcg01; EV=$OUT/evidence_extracted; mkdir -p "$OUT"/{logs,results,raw} "$EV/outer"; cd "$OUT"
unset OPENBLAS_CORETYPE OPENBLAS_L2_SIZE; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
P=$VP/bin/python; R=$VR/bin/python
step() { local n=$1; shift; [ -n "${ONLY:-}" ] && [[ " $ONLY " != *" $n "* ]] && return 0; echo "=== $n  $(date -u +%FT%TZ)"; { echo "\$ $*" | sed "s#$OUT#OUT#g;s#$CK#CHECKOUT#g;s#$T#tools#g;s#$VP#VENV_PINNED#g;s#$VR#VENV_REVIEW#g"; "$@"; } > "logs/$n.log" 2>&1; echo "    exit=$?  $(tail -1 "logs/$n.log" | cut -c1-200)"; }
step 01_archives            $R -I $T/verify_archives.py "$KIT" $G results/Q1_archive_verification.json
( cd "$EV/outer" && unzip -qo "$KIT" GCG01_REPRO_EVIDENCE_2026-12-17.zip && unzip -qo GCG01_REPRO_EVIDENCE_2026-12-17.zip ); for z in "$EV"/outer/evidence/*.zip; do d="$EV/$(basename "${z%.zip}")"; mkdir -p "$d"; unzip -qo "$z" -d "$d"; done
step 02_python_default      $P $T/replay_python.py $G "$EV" raw/python_default
export REPLAY_EXTRA_ENV='{"OPENBLAS_CORETYPE":"Haswell","MKL_ENABLE_INSTRUCTIONS":"AVX2","ATEN_CPU_CAPABILITY":"avx2"}'
step 03_python_avx2         $P $T/replay_python.py $G "$EV" raw/python_avx2; unset REPLAY_EXTRA_ENV
step 04_portability         $R $T/portability_summary.py raw/python_default raw/python_avx2 results/portability_summary.json
step 05_node                $R $T/replay_node.py $NODE $G raw/node
mkdir -p project_evidence; step 06_project_importer $P $G/qualification/import_evidence.py "$EV/outer/GCG01_REPRO_EVIDENCE_2026-12-17.zip" --dest project_evidence
for ct in auto SkylakeX Haswell Zen Prescott; do [ $ct = auto ] && unset OPENBLAS_CORETYPE || export OPENBLAS_CORETYPE=$ct
  step 07_project_python_harness_$ct $P $G/qualification/replay_archive.py project_evidence --out results/project_python_harness_$ct.json --workers 1 --timeout 600; done; unset OPENBLAS_CORETYPE
selected() { [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $1 "* ]]; }
if selected 08_project_node_harness; then ( export PATH=$(dirname $NODE):$PATH; rm -rf project_node; step 08_project_node_harness $P $G/qualification/replay_node.py --out project_node --timeout 600; cp project_node/report.json results/project_node_harness.json ); fi
W=$OUT/g34src; mkdir -p "$W"; cp $G/g34/*.py "$W"/
step 09_rootcause_distance  $P $T/rootcause_distance.py "$W" "$EV" results/rootcause_distance.json
step 10_trace_numbers       $R $T/trace_numbers.py $G "$EV" raw/python_default results/trace_numbers.json
step 11_check_intervals     $R $T/check_intervals.py $G "$EV" raw/python_default results/check_intervals.json
step 12_source_surgery      $P $T/audit_source_surgery.py "$W" "$EV" results/audit_source_surgery.json
step 13_audit_benchmark     $P $T/audit_benchmark.py "$W" results/audit_benchmark.json
step 14_trivial_controls    $R $T/audit_trivial_controls.py "$EV" raw/python_default results/audit_trivial_controls.json
step 15_independent_SA_SF   $R $T/independent_SA_SF.py "$EV" raw/python_default results/independent_SA_SF.json
step 16_independent_A_milp  $R $T/independent_A_milp.py "$EV" results/independent_A_milp.json
step 17_independent_SE      $R $T/independent_SE.py "$EV" results/independent_SE.json
step 18_foundations         $R $T/independent_foundations.py $G "$EV" raw/python_default $NODE results/independent_foundations.json
step 19_s0_montecarlo       bash -c "$NODE $T/s0_montecarlo_check.mjs $G/s0/s0.mjs $G/s0/development_smoke.json | tee results/s0_montecarlo_check.json"
step 20_effective_horizon   $P $T/audit_effective_horizon.py "$W" results/audit_effective_horizon.json
step 21_synthesis           $R $T/synthesis_learned_vs_control.py $G "$EV" raw/python_default results/audit_trivial_controls.json results/synthesis_learned_vs_control.json
step 22_primary_tables      $R $T/check_primary_tables.py $G raw/python_default results/check_primary_tables.json
step 23_rounding_flip       $P $T/probe_rounding_flip.py $G results/probe_rounding_flip.json
step 24_rounded_milp        $R $T/check_rounded_milp.py $G "$EV" results/check_rounded_milp.json
step 25_previous_audit      $R $T/compare_previous_audit.py "$KIT" "$EV" raw/python_default results/compare_previous_audit.json
step 26_inventory           $R $T/inventory.py $G "$EV" raw/python_default raw/node results/inventory.json
echo "=== done $(date -u +%FT%TZ)"
