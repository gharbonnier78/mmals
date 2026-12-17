# G3.4c.5f.3c / 5f.4c — Parallel sequential ranking and decision-sensitive geometry
2026-12-16 | DEVELOPMENT | REWORK & CONTINUE (bounded, independently per axis)

## Scope and reproducibility
Both Python CPU processes actually executed concurrently. Reuse original helper code from parallel_pilots.py and rework_parallel.py via AST extraction; all three exact sources in same directory. Git blobs respectively f2da700ccea99b383efa4a788e3645f80321b512, fcbd88a71938aba88edee8d708f9eff56f410db5, 7a1ac808c345258ddfeb27b02bca097b58749bcb (verified). Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python rework2_parallel.py. Raw JSON, sources and log in conversation bundle GCG01_5f_rework2_parallel.zip, SHA256 7ca144d822ad3bf0653928f272b702b498abb2c497611e5d29aaa6fc7f68e6c0. Source SHA256 52e82756e4eb2503944ae8fc31668bb1361aec29528c7c74b44c658c092acb89; A JSON c47eae2344bc70b1a8fdf1e0f25723a992a8824a0e0f237a14b1ae920b1f0068; B JSON 8e515be75e52194c7b5ee6c2506082189a10831b881a90e6f3ec10a4ad158a88. 3744 A, 2520 B rollout, 984 B pair records; repeated seeds/methods not independent. CPU single-thread per process, torch 2.10.0+cpu, scipy 1.17.0, sklearn 1.8.0. No independent rerun or full raw GitHub transfer in this increment. No G4 or H1–H4 promotion.

## A — sequential costly evaluation, root proposal (not closed-loop)
Prior static allocation learning remained inferior to classical marginal ordering; preserve that negative result and MILP/Greedy/Beam8/other baselines in package, no pointless repeated static tuning. Now use same four-state health/reliability model from B, H3/4 train, H4/5 test, B3. 200 fresh training families, 48 new test families (24 per horizon), seeds 202612230/231, three torch seeds 2301–2303, 80 Adam epochs, 15 input features incl exact current belief, public config, H/B, 32/16 tanh MLP Q-advantage regression. Same information available to classical. No belief estimation claim. Compare immediate cost ordering (LOWER), exact short-horizon Q ordering (MPC1/2), ML and FULL. Always evaluate admissible terminal GO/HOLD; choose k=1,2,3 nonterminal candidates, evaluate their full horizon Q with exact optimal continuation using shared memoized V within each decision; count cache-miss V nodes incl short-horizon ranking. Independent unpruned original oracle validates each candidate value, nonnegative regret. Root-only comparison, NOT executed full learned policy rollout or safety proof. Goal shift public L x1.5, HOLD x.65, cap x.8. Timing includes scaling/inference or short-horizon ranking and exact evaluation, excludes oracle/teacher and data generation. Concurrent CPU, single timing per trial, not isolated latency.

| H | regime | method | k | mean root regret | optimal root % | mean V nodes | mean ms |
|---|---|---|---|---|---|---|---|
|5|matched|LOWER|1|.045587|45.83|256.46|3.897|
|5|matched|MPC1|1|.013649|70.83|257.8|4.062|
|5|matched|MPC2|1|.003464|87.50|266.3|4.002|
|5|matched|ML|1|.003019|88.89|247.5|4.526|
|5|matched|FULL|3|0|100|621|9.280|
|5|goal shift|LOWER|1|.009950|83.33|256.46|3.798|
|5|goal shift|MPC1|1|.005452|87.50|259.5|3.856|
|5|goal shift|MPC2|1|.000405|95.83|273.88|3.996|
|5|goal shift|ML|1|.002663|91.67|255.17|4.163|
|5|goal shift|FULL|3|0|100|621|9.534|

H4 MPC2 k1 zero regret matched and shifted; ML .002006/.002759. At H5 k2 matched MPC2 zero regret, ML .000453; all four rankers zero under H5 goal shift k2. At H5 matched k1 learned vs MPC2 paired family wins/ties/losses (average seeds) 2/21/1; H4 matched 0/21/3, H4 goal 0/23/1, H5 goal 0/22/2. Small apparent H5 mean improvement is not robust. No latency win vs MPC2; no lifecycle break-even shown. Next bounded A: classical admissible branch-and-bound (nonnegative immediate cost lower bound + stronger relaxed lower bound), budgeted expansion rather than just root k, full rollout, genuinely larger action catalog and repeated isolated timing. Include all existing relevant controls; don't inflate costs artificially.

## B — decision-sensitive representation regularizer
Use original H3 B2 four-state model; exact guard/mask on known model, no oracle recursion for learned actions, no misspecification protection. 120 natural training families x4 rows (seed 202612233) plus 120 distinct paired training families x3 contrasts x2 rows (seed 202612232): total 1200 rows. Train-only scaler. Positive finite cross-regret >.01 yields 156 training pairs. Three pair types: (i) root same physical prior, reliability prior .1/.9; (ii) same physical and reliability state, change goal L x1.6 and HOLD x.6, same cap; (iii) two reachable positive-audit histories with different reliability priors and prior physical risks chosen algebraically so posterior physical risk exactly equal; same model and contract, H2/B1. Assert posterior equality. Cross-regret = average excess oracle Q cost of swapping optimal first actions; omit infinite or <=.01 from primary pair diagnostic. 60 held-out families seed 202612234, 180 pairs, 82 finite positive (35 reliability,17 goal,30 history); no enrichment after test. Contrast types same as train, so generalization to new families within these contrast types, not completely novel concepts or hidden regimes. Evaluate natural root rollouts matched, goal change L x1.5/HOLD x.65/cap x.8, audit accuracy .70/.50 public. Goal shift related to pair training contrast, explicitly not untouched goal family. 3 seeds 2311–2313. RAW direct history 579 params; Q/JOINT/JOINT_PAIR same encoder/heads 992 params, identical data/initialization and 35 pretrain +35 frozen-encoder Q probe epochs, same sampled pairs in all modes. JOINT_PAIR adds .1 * mean(max(0,1-||z_i-z_j||)^2) to predictive + Q losses for positive pairs only. Margin 1 and weight .1 chosen before run as development defaults, not tuned or confirmatory. No same-optimal-pair contraction, no proof of global metric sufficiency or identifiability. Geometry alone can be rescaled; decision correctness is the main endpoint.

| mode | matched regret | goal-shift regret | audit-shift regret |
|---|---:|---:|---:|
|EXACT|0|0|0|
|MPC1|.0041125|.0017703|.0016009|
|RAW|.0894070|.0256891|.0638787|
|Q|.0819228|.0203924|.1013708|
|JOINT|.0829655|.0259864|.1192469|
|JOINT_PAIR|.0557002|.0151501|.1098144|

JOINT_PAIR vs matched JOINT, regret reduction about 32.9%, goal shift 41.7%, audit shift 7.9%. Pair-family average seeds wins/ties/losses 34/14/12, 19/30/11, 23/24/13. All three seeds lower regret matched and goal shift; two of three audit shift. Still much worse than classical, RAW best learned audit shift.

| pair type | families | RAW both optimal % | Q % | JOINT % | JOINT_PAIR % | JOINT pair regret | JOINT_PAIR pair regret |
|---|---:|---:|---:|---:|---:|---:|---:|
|reliability|35|20.95|28.57|7.62|43.81|.048710|.025729|
|goal|17|49.02|58.82|41.18|62.75|.024586|.010012|
|history|30|27.78|44.44|20.00|62.22|.041747|.021586|

All 3 seeds improve both-optimal frequency within each pair type vs JOINT. RAW has lower mean pair regret than JOINT_PAIR on reliability (.024601) and history (.019357), despite lower exact-choice frequency. Mean latent distances increase (JOINT -> JOINT_PAIR reliability .322->1.127; history .338->1.110; goal .684->.948); increases unsurprising from loss, not independently proof of useful geometry. All masks/rollout nonnegative regret checks pass. No comparison to predictive-only PRED in this increment (preserved previous reference); no capacity-matched RAW, uncertainty interval, calibration, predictive probe, negative pair control or unseen pair type. No statistical confirmation. Distinguish loss weighting/training from causally established representation mechanism.

## Decision
A REWORK: current sequential ML ranking sometimes competitive with MPC2 but no robust speed or quality dominance. B REWORK & CONTINUE: matched ablation supports investigating decision-sensitive latent regularization; need normalized-distance/random-pair controls, same-optimal pairs, unseen contrasts and matched raw/belief controls, repeat on fresh families and report trade-offs. Do not select architecture from these inspected results or declare novelty. Scientific gate remains STOP/REWORK/CONTINUE. No official INTACT/TPUT integration. All package baselines retained.

## En français simple
Un robot peut apprendre à regarder moins de chemins avant de décider, mais regarder deux virages avec les mathématiques classiques est encore très efficace. L'autre expérience apprend au robot à ne pas confondre deux situations qui demandent des décisions différentes, même quand le risque physique est identique. Ce changement améliore les décisions du réseau, mais le planificateur classique reste meilleur. C'est un résultat ciblé, pas une victoire générale du ML.
