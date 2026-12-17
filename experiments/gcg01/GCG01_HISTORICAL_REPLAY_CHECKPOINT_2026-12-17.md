# GCG-01 — Historical replay checkpoint — 2026-12-17
Audit-only; no new experiments. Local original ZIPs extracted into fresh temporary directories, using Python 3.13.5 and installed CPU packages (NumPy 2.3.5, SciPy 1.17.0, sklearn 1.8.0, torch 2.10.0+cpu); threads pinned, PYTHONHASHSEED=0. Strict per-field float comparison rtol=1e-8, atol=1e-10; discrete fields exact, measured runtime fields excluded. Record and pair arrays compared separately in original row order. Derived summaries and analytical objects are not uniformly verified by this replay; this is not a scientific correctness review. Historical archives unchanged.

| Archive | Primary records | Pair diagnostics | Strict result |
|---|---:|---:|---|
| GCG01_5f_parallel_pilots.zip | 910 identical | n/a | PASS |
| GCG01_5f_rework_parallel.zip | 3960 identical | 1500 compared, 1019 mismatched fields, maximum absolute difference 5.960464477539062e-7 | FAIL strict |
| GCG01_5f_rework2_parallel.zip | 6264 identical | 984 compared, 575 mismatches, all distance field, max 4.172325134277344e-7 | FAIL strict |
| GCG01_E1_parallel_2026-12-17.zip | 51048 identical | 50 spectral records also match | PASS |
| GCG01_AEF_2026-12-17.zip | 15232 identical | 15 spectral records also match | PASS |
| GCG01_2026-12-17_supplement.zip | incomplete | execution time limit | NOT VERIFIED |
| GCG01_2026-12-17_spectral_and_rework.zip | missing original archive | not compared | NOT VERIFIED |
| earlier JavaScript / MILP | historical files indexed, not all replayed in this checkpoint | — | OPEN |

Primary total 77,414 matched rows (timing excluded); pair total 2,484 diagnostic rows. No independent observations claim. Initial rework2 attempt timed out, subsequent attempt completed. The first rework comparison did not capture a full per-field mismatch histogram; examples are distance fields and max absolute difference is <6e-7. The second explicitly identified all 575 mismatches as distances. Do not claim strict full equivalence or silently relax tolerance. Float32 rounding is a plausible explanation, not an independently proven cause. All primary results matched exactly. No clean-machine or third-party review. Clean venv creation succeeded but dependency download was blocked/unavailable (no matching distribution for numpy==2.3.5 from the accessible index). Historical source and raw result checks remain incomplete. Original supplement execution timed out; do not count it as a pass.

Evidence: local replay_01.json, replay_02.json, replay_03.json, replay_04.json and replay_archive.py archived in the downloadable audit package; this report summarizes actual results. See [qualification hold](GCG01_QUALIFICATION_HOLD_2026-12-17.md) for all four release conditions. 
