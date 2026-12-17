# G3.4c.5f.1c — Structural MILP comparator — 2026-12-16

Status DEVELOPMENT / REWORK & CONTINUE (maintainer direction: no relevance gate blocking continuation). Scientific relevance/novelty remains a reported dimension, not a prerequisite for exploration. No confirmation or merge.

## Design and execution
Python/SciPy 1.17.0 HiGHS MILP, CPU, OPENBLAS_NUM_THREADS=1, seed 202612183. Fresh NumPy RNG synthetic instances (not the same as 5f.1b). Six paired families per size N=8,16,32,48,96, budget N/4, singleton and pair goals (ring plus random edges), 30 instances, 90 method-instance evaluations. One-period nominal expected loss with robust admissibility under independent invalidity assumption. Same objective and coefficient table for greedy, beam width 8 and MILP. No observations, temporal dynamics or ML. Precompute local loss for each binary pattern, express quadratic objective as constant + linear terms + pair products. Introduce continuous y in [0,1] with y<=x_i,y<=x_j,y>=x_i+x_j-1; binary x ensures exact product. Cardinality sum(x)<=B. Solve with 5s limit, relative MIP gap tolerance 1e-9. Direct original local objective vs reformulated score checked for every MILP solution; independent enumeration of reformulated score for 12 small cases; all assertions passed. All 30 optimal solver statuses and reported gap 0. Numerical optimality within solver tolerances, not formal exact arithmetic proof.

## Results
| N | B | MILP mean loss | Greedy mean loss | Beam8 mean loss | MILP median ms | Greedy median ms | Beam8 median ms |
|---:|---:|---:|---:|---:|---:|---:|---:|
|8|2|.802062|.803014|.802062|8.054|.137|.369|
|16|4|.780144|.782408|.780144|9.591|.420|1.604|
|32|8|.763655|.772456|.763832|25.109|1.833|9.390|
|48|12|.772180|.775975|.773290|98.886|3.623|24.048|
|96|24|.757234|.764647|.759979|381.353|15.442|116.828|

N96: greedy +0.979% nominal mean loss, 24.7x lower median time; Beam8 +0.362%, 3.26x lower median time. Ratios of means/medians, not paired speedup means. Max MILP time 1726.525 ms. Beam8 not always better than greedy (one N48 instance). All methods use coefficient precomputation, timings exclude construction; MILP timing includes solver invocation but not matrix construction, heuristic time includes candidate generation/scoring, excludes initial empty score. Single CPU environment, no repeated timing, independent CI pending. No new outside-box evaluation, no empirical safety or industrial claim. Robust guard is baked into local objective under model assumptions. No comparison across execution environments. Small sample and sparse pair topology; not universal scalability claims. Full original local run output separately downloadable in conversation; GitHub per-family rounded transcription (9 decimals loss, 4 decimals ms), rerunnable Python source produces full precision. 

## Interpretation and next step
Classical structural reformulation solves larger instances than enumerator. This is a useful exact reference for static cases, not a new algorithm or evidence for ML. Per maintainer instruction continue without relevance as blocking gate. Record prior-art/utility concerns as observations. Next 5f.2: define controlled decision-learning experiment (fixed information contract, static MILP teacher/greedy/beam controls; history-based sequential extension with observation distinct from mitigation; explicit training/test split, cost accounting and frozen criteria before confirmatory test). Do not require learning to win. Official INTACT reproduction remains separate. H1–H4 unconfirmed; G4 not opened.

## Artifacts
- milp_allocation.py (ab03e7613849415cd2d1bf0e30781d5ef0f21b62)
- milp_allocation_results_rounded.json (43e8b653db558b3295ac872515c3e7ef38e64cb5)
- Run: OPENBLAS_NUM_THREADS=1 python milp_allocation.py > rerun.json
- Figure: ../explain/g34c5f1c_milp_comparison.svg

## Rectification de gouvernance (2026-12-16)
Le mainteneur a corrigé la consigne de continuation : la pertinence demeure un critère de décision. Les passages ci-dessus indiquant une poursuite inconditionnelle sont supersédés. STOP si la piste n'est plus pertinente; REWORK & CONTINUE lorsqu'une voie prometteuse nécessite une correction. Les résultats expérimentaux ne sont pas modifiés. Décision actuelle: recentrer sur la question de représentation et de décision; ne pas multiplier les variantes d'optimisation statique sans justification.
