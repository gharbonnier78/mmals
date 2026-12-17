# GCG-01 — Comparative Experiment Package
2026-12-16 | Part 2 | REWORK & CONTINUE

The package is cumulative: earlier work is retained as reusable teachers, classical decision controls, validators, stress tests, and failure evidence. It is an index of existing executables/reports, not yet a unified importable library. Avoid comparing different model semantics or timings across runtimes without explicit matching. Do not require all methods to be relevant to every task.

| Component | Purpose | Executable / evidence |
|---|---|---|
| Initial research and claim boundaries | Definition, related work, S0 exact oracle | [S0 protocol](s0/S03_ORACLE_AND_BASELINE_PROTOCOL.md), [related work](G1_RELATED_WORK_2026-12-16.md) |
| Neural history encoders / geometry | Earlier predictive/value/typed intent controls | [history latent](g33/history_latent.mjs), [geometry](g33/geometry_pilot.mjs), [typed intent](g33/typed_intent.mjs) |
| Exact search / pruning | Classical and learned proposal order, certificate | [hybrid control](g34/hybrid_bound_control.mjs), [optimized search](g34/optimized_search.mjs) |
| Catalogue, evaluator cost, misspecification | Stress cases | [catalogue](g34/catalogue_scale.mjs), [costly evaluator](g34/costly_evaluator.mjs), [misspecification](g34/misspecification.mjs) |
| Interval and monitoring | Knowledge validity and conditional safeguards | [interval](g34/interval_guard.mjs), [sequential](g34/sequential_monitor.mjs), [controlled](g34/controlled_monitor.mjs), [freshness](g34/freshness_monitor.mjs) |
| Routing and meta-POMDP | Dynamic routing and knowledge decisions | [shadow](g34/shadow_router.mjs), [closed](g34/closed_router.mjs), [meta-POMDP](g34/meta_pomdp.mjs), [robust](g34/robust_meta_pomdp.mjs) |
| Classical sequential scales | Exact DP, MPC horizons, grid | [scalability](g34/robust_scalability.mjs), [horizon/budget sweep](g34/classical_limits.mjs) |
| Coupled static allocation | Enumeration, rank, greedy, pair, Beam8 | [allocation](g34/coupled_allocation.mjs) |
| Structural exact reference | MILP/HiGHS teacher; Greedy/Beam8 | [MILP](g34/milp_allocation.py) |
| Parallel A/B | Learned allocation and learned history representations | [source](g34/parallel_pilots.py), [report](g34/G34C5F2_PARALLEL_PILOTS_REPORT.md) |
| Official upstream INTACT | Separate replication track | [notebook](notebooks/GCG01_NB01_INTACT_Colab.ipynb) |

A/B source verified byte-identical to executed local Python: Git blob f2da700ccea99b383efa4a788e3645f80321b512. Raw JSON bundle exported in conversation; hashes in report. For an executable rerun: Python with numpy, scipy, sklearn, torch, CPU; OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python g34/parallel_pilots.py. Timings are machine/load dependent. Future refactoring: shared environment and adapters with tests showing equivalence to original scripts, then common timing/guard/seed manifests; preserve original artifacts intact. No registry promotion or main merge.

## Parallel rework 5f.3b / 5f.4b
[Executable source](g34/rework_parallel.py) (verified identical Git blob fcbd88a71938aba88edee8d708f9eff56f410db5), [report](g34/G34C5F3B_4B_REWORK_REPORT.md), [vector figure](explain/g34c5f3b4b_rework.svg). A adds same-budget static/marginal/learned local search and full-neighborhood controls. B adds lightweight exact-belief admissibility, declared goal/audit shifts, context-only control and reliability-pair diagnostics. Keep earlier MILP, Beam8, Greedy, POMDP, MPC, grids, monitoring and learned methods. Exact raw JSON and source bundle exported locally; raw GitHub transfer not completed. No claims promoted.

## Parallel rework 5f.3c / 5f.4c — sequential ranking and decision-sensitive geometry
- [Executable source](g34/rework2_parallel.py), [report](g34/G34C5F3C_4C_DECISION_GEOMETRY_REPORT.md), [vector figure](explain/g34c5f4c_decision_geometry.svg).
- A: root proposal with shared memoized exact continuation; immediate cost, MPC1/2, learned, FULL. Retain prior static MILP/Greedy/Beam8 results. B: RAW/Q/JOINT/JOINT_PAIR, same six-coordinate learned bottleneck and matched seeds; three pair contrasts, external exact guard. Pair diagnostic and raw rollout evidence are separate.
- Executed source verified byte-identical to local (blob 7a1ac808c345258ddfeb27b02bca097b58749bcb). Raw JSON and log available in conversation ZIP GCG01_5f_rework2_parallel.zip, full raw GitHub transfer not completed. No confirmatory evidence; no INTACT or TPUT integration.

## 2026-12-17 — spectral transfer + parallel rework
- [Integrated transfer note, verified references and mathematical caveats](explain/GCG01_SPECTRAL_TRANSFER_2026-12-17.md), [executed report](g34/G34C5F3D_4D_SPECTRAL_REPORT.md), [vector figure](explain/gcg01_spectral_transfer_results.svg).
- [Spectral source](g34/spectral_transfer.py) adds SVD/PCA/TCCA/whitened linear JEPA oracle, supervised value CCA (shared and goal-specific) and RAW. Nuisance/rare-signal counterexample, not full JEPA/SpecWM. [Rework source](g34/rework3_parallel.py) adds relaxed fully observed branch-and-bound, learned root ordering, complete policy rollout and stratified random-pair regularization control.
- Both sources verified byte-identical to CPU execution (blobs e72ec15d77b6f5bedea482b10d908443a77106c0 and 7da7de48f7f50a5b15d6aae2b421f85f4bc9b522). Raw bundle GCG01_2026-12-17_spectral_and_rework.zip SHA256 3f8d455f495e9ccb5e6f02c9e435a59f2802a50b3c5816e40ee0e3e5d8e3da52, available in conversation; full raw transfer pending. Prior artifacts and classical comparators retained. Next factorial comparisons with PSD advantage profile kernel and common planners, not mandatory neural superiority.

### Supplemental campaign — 2026-12-17
[Supplement report](g34/G34C5F3D_4D_SPECTRAL_SUPPLEMENT_REPORT.md), [spectral source](g34/spectral_transfer_supplement.py), [rework generator](g34/extend_rework.py), [figure](explain/gcg01_spectral_supplement.svg). Distinct from primary 5f.3d/4d/S1. Adds independent constrained SLSQP check, matched nuisance intervention, root relaxed bounds, random pair and zero-cross-regret contraction controls. Exact raw ZIP in conversation; full raw GitHub transfer pending. Preserve all prior evidence.

## 2026-12-17 — E1/E2 and expanded action catalogue
[Source](g34/spectral_factorial.py), [report](g34/G34C5F3E_E1_SPECTRAL_FACTORIAL_REPORT.md), [figure](explain/gcg01_e2_geometry_factorial.svg). A: action-descriptor kernel ridge, 3/7/11 nonterminal actions, same exact verifier, LOWER/MPC1/MPC2/FULL controls. E: five PSD kernel target geometries, same observable history encoder and common decoder, DIRECT vs VERIFY1, raw/belief/context controls, 2/6 dimensions. E1 easy MPC1 ceiling; E2 fresh horizon/budget rework. Exact source verified, local ZIP with all raw records and E2 transformation (GitHub transfer of transformation and raw results incomplete). Prior tools retained, no mandatory integration.

## 2026-12-17 — A/E/F parallel pilots
[Report](g34/GCG01_AEF_PARALLEL_REPORT_2026-12-17.md), [parallel source](g34/aef_next.py), [full-projection control](g34/f_projection_control.py), [vector figure](explain/gcg01_f_sampling_projection.svg). Adds matched root memo-state caps, temporal CCA, graph spectral sampling with QR/leverage/adaptive selection and explicit truncation/noise control. All prior tools retained. Exact source blobs verified; raw ZIP GCG01_AEF_2026-12-17.zip, raw transfer pending. No mandatory integration.

## Takeover and reproducibility audit — 2026-12-17
[Start guide](README.md), [experiment register](GCG01_EXPERIMENT_REGISTER.md), [reproducibility audit](GCG01_REPRODUCIBILITY_AUDIT_2026-12-17.md), [observed CPU dependencies](requirements-repro.txt). At pinned snapshot 246565a all 47 index links exist; 6 A/E/F source blobs match local ZIP, rerun 15,232 records exact outside timing. Same environment only, independent reproduction pending. Six local raw bundles consolidated and hash verified, NOT uploaded to GitHub; primary S1 raw archive missing in current mount. Explicit archival gaps and closure criteria in audit.
