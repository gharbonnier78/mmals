# GCG-01 — A/E/F parallel developmental pilots — 2026-12-17
Status REWORK & CONTINUE subject to pertinence. A, E and F executed concurrently in three Python CPU processes (single BLAS threads); supplemental F full-projection control executed afterwards. No confirmation, G4 or merge. No priority to integration of research programs.

## A — matched memo-state budget and altered action costs
Reuse spectral_factorial.py A via deterministic source edits; 48 new training families seed 202612400, 336 action examples, 18,185 teacher memo nodes; 16 fresh test families seed 202612401 shared across catalogue sizes 3/7/11 nonterminal actions. H3 B2. At 11 actions, both audit and mitigation costs multiplied by 1+.45 sin(9f), an unseen nonmonotone price-strength relation; size and cost change confounded, no separate matched N11 arm. Same exact belief information, kernel ridge ranker, LOWER, MPC1, MPC2 and FULL. Cap 128/512 total cache-miss V states within each root decision including ranking; no partial candidate used, conservative pending set includes all actions on interruption. Bounds and oracle validation unchanged. Counts do not include bound arithmetic, kernel ops or offline training; not equal total compute or time. Root decisions with exact continuation, not a rollout. Timing one concurrent CPU run, no isolated repeats. 432 records. Original summary field n collision remains, use raw catalogue n.

| Nonterminal actions | cap | method | mean regret | optimal fraction | mean nodes | mean ms |
|---:|---:|---|---:|---:|---:|---:|
|7|128|LOWER|.030556|.75|128|1.831|
|7|128|MPC1|.000270|.9375|128|2.018|
|7|128|MPC2|.050137|.75|128|1.990|
|7|128|LEARNED|0|1|128|2.192|
|11|128|LOWER|.045072|.8125|128|1.994|
|11|128|MPC1|0|1|128|2.196|
|11|128|MPC2|.045072|.8125|128|2.242|
|11|128|LEARNED|0|1|128|3.067|
|11|512|LOWER|.008592|.8125|512|7.486|
|11|512|MPC1|0|1|512|8.202|
|11|512|MPC2|0|1|512|8.144|
|11|512|LEARNED|0|1|512|7.926|
|11|1000000|FULL|0|1|988.5625|13.366|

All capped 11-action searches interrupted, zero certificates even when optimum reached. MPC2 can exhaust ranking budget before exact branch evaluation. Learned ranking advantage over MPC2 at low cap not evidence over stronger cheap MPC1; latter equal regret and lower mean time in 11-action cap128. At cap512, all three tied in regret, timing differences not robust. At 7 actions cap128, modest gain vs MPC1 on one of 16 families, no certificate. Next A: stop repeatedly tuning this small root benchmark; if pertinent test full-state relaxed bound, full rollout, independent action-cost/type variations, adaptive expansion and timing in isolation. Keep all earlier package references and negative results.

## E — temporal CCA and combined goal change
Reuse E2 construction, 3 independent seed blocks, 120 training and 40 test families per regime per seed, seeds 202612410–412 and 420–422. H3 B2 after one audit. Added a subsequent randomly selected WAIT/AUDIT/MITIGATE transition to form observed adjacent history pairs; regularized TCCA (ridge .001 covariance whitening, SVD). TCCA coordinates become regression targets for identical RBF input encoder and common decoder as other spectral kernels, k2/6. Stable prior/config coordinates present in both views; can dominate TCCA, not action-conditioned temporal geometry or full VAMP. Combined public goal shift includes L x1.5, HOLD x.65, cap x.8, audit cost x2, mitigation cost x.8. Audit shift known .70/.50. No hidden model misspecification. Common exact terminal cost/guard bypass and public contract, candidate VERIFY1 uses precomputed exact Q, no operational timing. Different target supervision intentionally; no equal label budget. 11,520 records, 120 families per regime, not independent method repeats. k2 DIRECT regret:
| mode | matched | combined goal | audit |
|---|---:|---:|---:|
|TCCA|.018778|.030792|.035157|
|HISTORY|.023189|.038661|.044603|
|PHYSICAL|.017429|.007203|.012749|
|BELIEF|.019441|.009728|.018744|
|PREDICTIVE|.018575|.008415|.018313|
|ADVANTAGE|.021763|.029158|.018379|
|BELIEF_RAW|.014909|.015483|.017789|
|CONTEXT|.042594|.009431|.023395|
|MPC1|.005218|.000482|.000585|

PHYSICAL wins among k2 DIRECT targets here, unlike prior E2 belief winner; exact belief reference remains strong. VERIFY1 k2 matched BELIEF/PREDICTIVE .000282, TCCA .000864, ADVANTAGE .004452; shifted goal TCCA .002791, physical/predictive .002029, ADVANTAGE .003564, context .004613. MPC1 strong on shifts. No general superiority; stable context shortcut and limited dynamics make temporal test preliminary. Next: separate stable contract from changing observations in temporal target, use action-conditioned transitions and new goal families; actual common planner with matched resources. No need to force intersection with A or F.

## F — graph spectral sampling versus truncation
Path graph N128, analytic orthonormal DCT-II basis, Laplacian eigenvalues 2-2cos(pi*j/N); orthonormality and eigen-equation checked <1e-12. 40 paired random signals seed202612430, baseline exactly first 8 modes with std .35; localized scenario adds Gaussian bump amplitude1.1 width1.4 vertices random interior location. Same Gaussian observation noise sd .035 and random index order within each pair. Critical threshold .7, weighted classification loss20 per missed critical vertex,1 false alarm, divided by128. Recall averaged over signals containing critical vertices (not pooled events). k8/16/32 retained modes, m=min(128,k*factor), factors1/2/4. UNIFORM evenly spaced incl endpoints; RANDOM without replacement; SPECTRAL pivoted QR then leverage-greedy regularized information design; ADAPTIVE starts uniform k, sequentially selects unsampled vertex maximizing distance from samples times (.15+exp(-abs(pred-.7)/.2)), based only on previously measured noisy values. All reconstruct with least squares on selected spectral basis, no regularization in inverse. Same budget and estimator, no privileged peak localization. 2880 records. Noiseless exact reconstruction requires actual bandlimit and full rank; noise amplifies via pseudoinverse. With out-of-band signal no rank condition guarantees exact recovery. Not a real-world guarantee or universal Nyquist factor.

| k | signal | factor | mode | RMSE | mean regret | recall |
|---:|---|---:|---|---:|---:|---:|
|8|bandlimited|1|UNIFORM|.03260|.09688|.84258|
|8|bandlimited|1|SPECTRAL|.03262|.08145|.86548|
|8|bandlimited|2|SPECTRAL|.02362|.03359|.94318|
|8|bandlimited|4|SPECTRAL|.01525|.03633|.96271|
|8|bandlimited|4|ADAPTIVE|.01775|.02051|.97192|
|16|localized|2|UNIFORM|.10842|.29219|.54746|
|16|localized|2|ADAPTIVE|.11710|.22695|.57355|
|32|localized|2|UNIFORM|.05964|.19375|.68310|
|32|localized|2|ADAPTIVE|.06671|.14492|.72022|
|32|localized|4|all|.05721|.16562|.68920|

Bandlimited k8 factor1 RANDOM mean RMSE7285, median cond882.8, all numerical rank8. Heavy tail due to unstable inverse; not representative of typical random design. k32 factor1 RANDOM 39/40 full numerical rank. Rank alone not sufficient for robustness. Adaptive may help decision loss without lower RMSE (k32 factor2), not uniformly better; at all128 samples all methods coincide. No confidence intervals in first F pilot; same seeds and regimes paired, not independent records. Add paired bootstrap in future fresh campaign, conditioning/regularization controls and irregular graph/manifold, varying anomaly width and location, factors5/10 where feasible, explicit spectral tail bounds and adaptive bandwidth rather than only sampling density.

### F full projection control
400 records, same 40 localized signals and noise; observe all128 vertices, project onto first k orthonormal modes. Separates truncation from acquisition. Noiseless/with noise recall %: k8 45.52/44.47, k16 55.95/53.56, k32 70.78/68.92, k64 99.62/95.13, k128 100/93.08. Noisy regret k64 .08418 vs k128 .09707; illustrative denoising advantage, not optimized or confirmed. Noiseless RMSE k8 .12982, k16 .10209, k32 .05458, k64 .00688, k128 ~4.5e-15. Noise-free k128 exact within precision. More measurements cannot recover a mode deliberately discarded by projection. Event recall is sensitive to threshold and noise, not just spectral error. Decision margin and admissibility separate; no general guarantee from these averages.

## Reproducibility
Actual sources verified Git blobs aef_next.py d17748e01e1422c404a86f458d6432166d7b8c54 and f_projection_control.py dac3b5b19ef6bf063ba8a701743782d992b2d881. Depends on unchanged spectral_factorial.py and original helper files in same directory. Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python aef_next.py, then python f_projection_control.py with same environment. Bundle GCG01_AEF_2026-12-17.zip SHA256 9a1cfb5a67556dfd3a4d5610e7ddc82d51ee0f75668ca7c3fe2a7462c4decd4c, all source, log, 15,232 raw records. Raw JSON SHA256 A 850756d4aeedf1ac4f10ab5bacf9cd3505298469df53aedda6f40b194ff5f7f8; E 2fba97517ab54458e8d5ca8f5df6ba9809def782276ab53a9e4afffa91964244; F e13824a4dc92726871a79e57439cb572e20be81e720a2952dff5cfbf5e1fc0bb; projection 8a63de1894bd952d4d5f01df9dfddb6bdb64afeef0e55438a9a000c070e80860. Initial launch failed due to tool session limitation; smaller completed campaign executed normally. Independent rerun and raw GitHub transfer pending. No new literature or novelty assessment in this increment.
