# G3.4c.5f.2 / 5f.3a / 5f.4a — parallel developmental pilots, 2026-12-16

Status: REWORK & CONTINUE. Both Python CPU experiments executed concurrently via ProcessPoolExecutor(2). No confirmatory result, no G4, no main merge. Maintain the classical comparison package (MILP, exhaustive DP, MPC1/3/5/7, greedy, ranking, pair, Beam8 and grids) as reusable teacher, reference, guard and validation toolkit. Not every method is applicable to every task; never discard earlier baselines or evidence.

## 5f.2 — protocol and scope
Separate A (amortized static action selection, H1/H3 proxy) from B (history/goal conditioned representation, H2 proxy). Null: no incremental benefit over strong classical or matched learned controls. Development thresholds proposed for A: mean absolute normalized loss excess <=.01, report fraction >.02 and worst case; all feasibility checks; at least 20% lower median latency than fastest quality-matched classical comparator. These are exploratory screening thresholds, not application requirements or confirmatory margins. B: compare predictive-only, Q-only, joint and raw-history under common information and guard, then targeted positive cross-regret pairs, natural prevalence, goal and regime shift; require competitive loss, constraints and cost. No mandatory ML, GPU, convergence or positive result. STOP if irrelevant, REWORK if invalid/unfair, CONTINUE for justified next question.

The present run is a smaller pilot than the proposed full protocol (A one seed, 72 rather than 144 training families, no tuning split, no stress N96; B no tuning split, no targeted pairs or held-out goal/regime shift, no context-only reference, no timings). Test families disjoint from training but now inspected. A/B were executed concurrently, so timing is not isolated; no confirmatory inference or claim of preregistration. Do not silently select models based on these results.

## A — static allocation, supervised teacher imitation
Reuse same static pairwise singleton/pair cost structure and robust admissibility as 5f.1c. New NumPy seeds 202612190 train, 202612192 test, 72 training families (24 per N8/16/32), 1344 node examples, 32 evaluation families (8 each N8/16/32/48), unit budget N/4, no cross-split family leakage. All 104 MILP labels optimal within solver tolerances, no hidden truth used. Same coefficients across methods; shared node 11 features including linear term, incident quadratic summary, degree, budget fraction. StandardScaler fitted train only. sklearn MLP 24/12, 601 parameters, seed 202612201, 30 iterations, convergence warning. Learner ranks nodes, evaluates exact objective on feasible prefixes including empty; no autonomous release, local robust guard already in coefficients. No learned local search or raw unguarded comparison yet. Classical greedy incrementally updates marginal gains (stronger than previous full rescoring), Beam8 and linear rank. Teacher MILP solve-only .968s total; fit .057s; generation/preprocessing excluded. Repeated 10 timings of heuristic/ML call, MILP single solve. No full lifecycle/end-to-end benchmark; same precomputed coefficients, feature construction and matrix setup excluded. CPU processes concurrent. All losses checked >= MILP within tolerance. No independent rerun or outside-box simulation here.

| N | method | mean excess vs MILP (normalized HOLD units) | median ms |
|---:|---|---:|---:|
|8|MILP|0|2.461735|
|8|rank|.020418|.017221|
|8|greedy|.006683|.018923|
|8|beam8|0|.195807|
|8|ML prefix|.015324|.123145|
|16|MILP|0|15.538848|
|16|rank|.023852|.028015|
|16|greedy|.008018|.033275|
|16|beam8|0|1.667699|
|16|ML prefix|.024471|.153799|
|32|MILP|0|8.502004|
|32|rank|.030084|.051179|
|32|greedy|.002798|.062617|
|32|beam8|.00001870|8.360256|
|32|ML prefix|.028193|.165449|
|48|MILP|0|12.151381|
|48|rank|.035909|.077587|
|48|greedy|.006974|.096310|
|48|beam8|.001272|21.903082|
|48|ML prefix|.028455|.208534|

ML fails mean .01 screen in all sizes, greedy meets it in all sizes and is faster; 19/32 ML gaps >.02 vs 4/32 greedy. Negative result for this architecture/protocol, not all ML. No economic break-even versus greedy because measured online time is worse. Beam8 strongest approximation in loss; faster MILP than beam at N48 in this run. Keep all controls. A next bounded rework: common exact coefficient verification and same-budget local search with learned vs classical ordering, training convergence and multiple seeds, separate isolated timing; only if useful to answer H1/H3, not repeated tuning to force victory.

## B — sequential history representation
New four-state model: physical health x good/bad and fixed hidden audit-source reliability q reliable/degraded; initial independent prior with public marginals; action WAIT drifts health (cost .025), MITIGATE repairs probabilistically then drifts (cost, no observation), AUDIT observes health with reliability-dependent likelihood (cost, no physical transition), GO terminal loss p_bad*L with known-model cap, HOLD terminal cost. H3, budget2 for AUDIT/MITIGATE, both consume a period. No hidden truth input. Exact belief-tree DP teacher; MPC1 and MPC3 (MPC3 equals exact at H3 by construction). Model conditional guard using exact filter; not robust to misspecification. Training seeds data 202612194, test 202612195; 100 train families/400 sampled history rows, 50 test families, exact expectation over policy observation branches. 25 observable features (prior marginals, config, remaining horizon and budget, padded action/observation history). Raw MLP Q learner; PRED/Q/JOINT same tanh encoder 24->6, predictive head three teacher events (bad marginal, positive audit probability, mitigated+drift bad marginal), value head 16->5, Adam .003, 45 epochs, frozen encoder + fresh Q head 45 epochs for latent models, 3 seeds 202612211–213. RAW only 45 epochs; capacity and training effort not matched to latent. Prediction targets teacher generated, not JEPA or INTACT. Parameter totals incl predictive head RAW579, latent992. Each learned action masked with exact admissible actions; evaluation helper computes full oracle Q to obtain mask, so absolutely no learned acceleration claim. Full learned policy regret relative to exact at same model. Assert GO risk cap at each reached history and nonnegative regret. No external uncertainty box or regime shift. No geometry diagnostic, goal holdout, statistical confidence, or deployment evidence.

| method | mean loss | mean regret | GO probability |
|---|---:|---:|---:|
|exact|.886656932|0|.245489759|
|MPC1|.900371226|.013714294|.178638025|
|MPC3|.886656932|0|.245489759|
|RAW|.996906248|.110249316|.156664905|
|PRED|1.039387241|.152730309|.077742597|
|Q|.990068671|.103411738|.158275585|
|JOINT|.980967615|.094310683|.178173314|

JOINT reduces mean regret vs PRED by 38.25%, vs Q by 8.80%, vs RAW by 14.46%. Q vs JOINT seed means Q=.092213/.127762/.090261, JOINT=.076908/.115368/.090656: JOINT better two of three, not uniform. Per-family means across seeds JOINT vs PRED 35 wins/2 ties/13 losses, vs Q 25/13/12, vs RAW 32/4/14. All learned much worse than classical, no net efficiency or causal evidence for geometry, and no scientific confirmation. Distinguish fewer GO from safety; model cap met by external exact mask, not learned representation.

Next B rework (5f.4b): independent lightweight guard avoiding oracle recursion; targeted pairs same physical marginal and goal, different reliability/history with positive cross-regret; naturally sampled prevalence; goal-change and observation-model shift separately; context-only, raw nonlinear and exact belief references with matched capacity/steps, compare prediction and decision probes, action boundary collisions, and full rollout loss. Add verifier/order ablation only after fairness. Current result justifies bounded diagnostic exploration; no obligation to continue if no pertinence. Upstream INTACT and TPUT remain separate/unconfirmed.

## Artifact provenance
Exact local source and raw JSON exported as GCG01_5f_parallel_pilots.zip in conversation. SHA256: parallel_pilots.py 7b81458597d6fcc949c1bca9b219d18ab9bfd3abb0b0d3643858d9afc1d7e5c5; 5f_parallel_A.json fcaedda1ea26d19dad5b8f7aa90bee911671892ac49a2151e018c5c674a7b252; 5f_parallel_B.json 39b8a294460b90b2b2cc1c5331b499c3f36cf87750e2647a03846a7580a23640. Source and raw bundle available locally; GitHub archive completeness tracked explicitly. Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python parallel_pilots.py. H1–H4 remain unconfirmed.
