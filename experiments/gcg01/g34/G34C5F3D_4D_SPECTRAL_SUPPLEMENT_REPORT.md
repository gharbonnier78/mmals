# GCG-01 — Supplemental rework and spectral controls — 2026-12-17

DEVELOPMENT, REWORK & CONTINUE subject to pertinence. Distinct from existing [5f.3d/4d/S1 campaign](G34C5F3D_4D_SPECTRAL_REPORT.md); do not pool as identical replications. Preserve charter H1–H4 and transfer questions ST-H1–ST-H5, all prior methods and negative results. No claim promotions, no G4/merge.

## A supplement — root pruning
Regenerate from unchanged rework2_parallel.py using extend_rework.py (GitHub version changes generated output filenames only to avoid overwriting existing campaign). Fresh train/test seeds 202612240/241, 200 training families, 48 test (24 H4,24 H5), 3 neural seeds 2401–2403. Same exact belief features and oracle, terminal candidates, shared memoized exact continuation; immediate cost and two-stage relaxed lower bound (minimum admissible immediate action/terminal cost with zero subsequent cost), short-horizon MPC2 and neural rankers. All costs nonnegative. Prune root actions whose lower bound exceeds incumbent within tolerance. Cap one or three exact nonterminal root evaluations; report certified gap from remaining candidates' lower bounds. Root only, not full rollout, not the existing 5f.3d full-observation relaxation. Original oracle computed before timed ranking for validation; terminal values read from it (algebraically direct), unreachable H1 branch in bound refers to oracle; no nonterminal oracle values used in rankers at H4/5. All tested lower bounds validated; no false certificates. 2592 records, repeated seeds not independent.

| H5 regime | cap | method | regret | optimal % | certificate % | mean memo states | mean ms |
|---|---:|---|---:|---:|---:|---:|---:|
|matched|1|RELAX|.04545|41.67|0|256.29|3.776|
|matched|1|MPC2|0|100|0|268|3.801|
|matched|1|ML|.00440|90.28|0|241.57|4.136|
|matched|3|FULL|0|100|100|620.375|9.068|
|matched|3|RELAX|0|100|100|594.625|8.685|
|matched|3|ML|0|100|100|594.625|9.124|
|goal shift|1|MPC2|0|100|0|270.71|3.968|
|goal shift|1|ML|.00838|86.11|0|252.42|4.170|

Root cap1 never certifies H5 decisions even if optimal; lower bound weak. No learned benefit at cap3, MPC2 stronger at cap1. Timings exploratory, not isolated repeated timing. A completed in initial execution; process interrupted before B output, B rerun separately with identical intended code. Do not claim both completed concurrently. Keep stronger pre-existing full rollout branch-and-bound control.

## B supplement — random pairs and contraction
240 training families (120 natural + 120 paired), 1200 rows, 163 finite positive pairs, train seeds 202612242/243, random pair pool seed245, new 60 test seed244, neural seeds2411–2413. Same architecture, optimization steps and rows as 5f.4c, unnormalized margin. JOINT_RANDOM selects equal count from all finite training contrasts without regard to cross-regret (may include positives; not stratified). JOINT_BOTH adds .05 squared-distance contraction for finite zero-cross-regret pairs to .1 positive margin loss. These are not globally equivalent states. Unseen pair type: audit cost x3, not used as paired training label; cost coordinate seen in natural training. All methods use exact admissibility mask. 3600 rollout and 4320 pair records; finite positive >.01 counts reliability36, goal20, history23, audit-cost18. Descriptive paired family intervals average seeds first (not adjusted for multiplicity).
| mode | matched regret | goal shift | audit shift |
|---|---:|---:|---:|
|MPC1|.014510|.002671|0|
|RAW|.088631|.035497|.015877|
|Q|.050793|.024998|.081467|
|JOINT|.041834|.029041|.086454|
|JOINT_RANDOM|.039935|.023059|.056724|
|JOINT_PAIR|.037760|.015088|.049389|
|JOINT_BOTH|.046108|.015655|.053131|

PAIR minus RANDOM paired mean (95% descriptive t interval): matched -.002174 [-.009562,.005213], goal -.007971 [-.014400,-.001542], audit -.007335 [-.015191,.000521]. Both first actions optimal on positive contrasts: reliability JOINT20.37/RANDOM48.15/PAIR56.48/BOTH32.41/RAW46.30%; history50.72/68.12/73.91/50.72/46.38%; goal46.67/45.00/53.33/51.67/46.67%; new audit-cost18.52/14.81/12.96/25.93/29.63%. The random control accounts for substantial gains. Positive selection still helps some endpoints; contraction is not uniformly beneficial and novel cost contrast is weak. RAW best learned audit shift, MPC1 stronger. No proof geometry superior. Compare separately with already archived normalized/stratified random-pair campaign; both caution against overclaiming.

## Spectral supplement — linear CCA oracle and matched nuisance intervention
Population whitened cross-covariance diag(.98,.65,.25,0), k2; profiled loss 2-||U^T C V||_F^2. Independent SLSQP constrained orthogonality optimization, five random starts seed202612246; first unbounded attempt failed (overflow/non-convergence), bounded rerun all five reached .6171 within 1e-7, max orthogonality residual 4.16e-14. On 40000 mixed Gaussian pairs, estimated canonical correlations .979779222/.652300786, regression sum squared loss .614536361142057 vs formula .614536361142038, whitening residual 3.78e-15. Verifies restricted linear equivalence, not nonlinear JEPA or official INTACT.

10 seeds, orthogonal observation mixing, 600 train and 300 independent test episodes of length12 (6600 and 3300 adjacent pairs per regime). Four modes: high variance Gaussian noise scale5, nuisance Gaussian scale2 either exactly constant per episode or IID per frame, operational AR(.72) unit variance, rare binary state p=.04, persistence .2 and amplitude .25. Paired RNG and identical task trajectories across nuisance regimes; separate fitted encoders. Two one-step binary decision goals: sign of operational state, miss rare event cost20 vs false positive1. Common linear cost-difference decoder and exact two-action argmin, loss excess relative to full-information optimum. Goal-supervised CCA uses extra training labels; not matched supervision vs PCA/TCCA. Goal-specific rank1 and shared rank2 are linear controls, not novel methods. Both goals known at training, input invertible, no observation noise/hidden states/actions in dynamics, no closed-loop planning or unseen-goal transfer. MSE per latent coordinate whitened on training; target spaces differ, not common-target prediction error. 400 records. CI across ten independent seeds, not frame-level.
| dim | nuisance | method | operational regret | critical regret | critical recall | latent MSE operational |
|---|---|---|---:|---:|---:|---:|
|1|IID|TCCA|.00567|.84761|.04408|.49439|
|1|stable|TCCA|.50258|.85724|.05064|0|
|1|stable|PCA|.49855|.84924|.01582|.99301|
|2|IID|TCCA|.00548|.01127|1|.75393|
|2|stable|TCCA|.00458|.85827|.05998|.24725|
|2|stable|GOAL_MULTI|.00436|0|1|.75211|
|1|stable|GOAL_SPECIFIC|.00436|0|1|goal-specific|
|4|stable|RAW|.00436|0|1|.62481|

TCCA k1 stable-IID operational regret paired difference +.496909 [ .486182,.507636 ]. Perfect stable latent prediction is useless for this decision, because nuisance is exactly constant and capacity limited. TCCA k2 recovers operational mode but misses rare mode when nuisance consumes slot. Shared 2-d representation solves both nearly as well as RAW; no necessity for goal-specific encoder at sufficient capacity. Separate goal encoders read original observation again; not possible to recover lost feature from a stored one-dimensional representation. ST-H1 demonstrated as constructed counterexample, not empirical universality. ST-H2/3 supported only in this constructed supervised setting. ST-H4 still exploratory in POMDP, ST-H5 untested.

## Literature and next steps
See [integrated note](../explain/GCG01_SPECTRAL_TRANSFER_2026-12-17.md). Add goal-conditioned bisimulation (https://ai.meta.com/research/publications/bisimulation-makes-analogies-in-goal-conditioned-reinforcement-learning/), value-aware model learning (https://proceedings.mlr.press/v54/farahmand17a.html), successor features (https://proceedings.neurips.cc/paper/2017/hash/350db081a661525235354dd3e19b8c05-Abstract.html). These closely anticipate broad claims. Key mathematical caution already noted: symmetric cross-regret is not necessarily a metric; exp(-cross-regret) need not be PSD. For Q profiles (0,10), (0,.1), (.1,0), cross-regret AB=0, BC=.1, AC=5.05. Compare PSD Gaussian kernel of normalized advantage profiles on common admissible action set against temporal/physical/belief kernels and supervised value CCA, with common downstream policy. Distinguish goal-dependent representation from goal-dependent decoder. No full SpecWM reproduction. Next B spectral factorial comparison, including unseen goal combinations, explicit capacity/supervision matching; A preserve controls, investigate common-representation planner comparison only if pertinent. No necessity of learned policy or convergence assumed.

## Artifacts
Exact supplemental spectral code spectral_transfer_supplement.py Git blob 13a606bba4bb2a745650b2a32054991d3556e54b verified. Original patch blob f633502b0a3d89d8c666fcc94a7e7082f11861cf verified; archived version uses distinct generated filenames to avoid overwrite. Original generated script blob 60bca57fa84f80c5af2716899251ebf90ab4f280 in local ZIP. Full raw results and original sources in GCG01_2026-12-17_supplement.zip SHA256 3d3bfffbf55da6d0e6b570997a54495cd551b91bf79e4f589637d9b7f6ce3c86. Raw GitHub upload pending. Run in isolated directory or use renamed GitHub patch, OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python extend_rework.py and python spectral_transfer_supplement.py. Independent rerun pending.
