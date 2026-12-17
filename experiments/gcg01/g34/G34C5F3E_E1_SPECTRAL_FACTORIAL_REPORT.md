# GCG-01 — E1 spectral kernel factorial and A catalogue expansion
2026-12-17 | DEVELOPMENT | REWORK & CONTINUE

## Execution and boundaries
A and E1 executed concurrently in two CPU processes, each single BLAS thread; E2 rework executed separately after observing E1's easy baseline. No new confirmatory gate, no H1–H4 promotion, no mandatory cross-program integration. Retain all previous comparator artifacts. Reuses original family/step/oracle/feat functions via rework2_parallel.py and its archived dependencies. A: 648 records. E1 and E2: 25,200 records each; 51,048 total records, not independent samples. Exact primary source Git blob 1dfae1ad1d9e695267647e9d6095f43d904de565 verified against local. E2 uses a small local source transformation (horizon/budget and fresh seeds), included in ZIP. GitHub upload of the E2 transformation was blocked by the tool; it remains in ZIP. Raw GitHub upload not completed. No independent rerun.

## A — expanded action catalogue, root proposal
Four-state partially observable health and reliability, exact known-model belief, H3 B2. Extend WAIT by n audit and n mitigation variants with strength f in linspace(.35,1,n); costs scaled by .6+.8*f. Audit likelihood interpolated toward .5; mitigation efficacy scaled by f. n=1 gives weakest variant only, not the original single-action configuration. n=3/5 include full-strength variants. Same 24 new test families seed 202612341 paired across catalogue sizes; 80 training families seed 202612340 at n=3, 560 action rows, 30,325 teacher memo nodes. Supervised RBF kernel ridge (not neural or a representation-learning result) ranks root nonterminal action advantage from exact belief, contract and action descriptors. No hidden truth. Reference full memoized optimal continuation; compare LOWER (nonnegative one-step relaxed lower bound), MPC1/2 ranking, LEARNED ranking, FULL. All restricted modes exact terminal GO/HOLD and identical bound pruning with cap 1 or 2 fully evaluated nonterminal branches; exact continuation inside each selected root branch. FULL without pruning, cap100. Validate lower bounds against independently evaluated full root candidate values and all certificates; no false certificates. Root-only, no full rollout. Count memo nodes incl ranking, not bound computations or kernel operations; wall time includes these except teacher/preprocessing and offline oracle. Concurrent CPU timings single run, not isolated. A result JSON has a summary key collision ('n' overwritten by row count); catalogue size correctly retained in every raw record. Table below uses raw-record grouping by n, not overwritten summary labels.

| Nonterminal actions | Mode (cap1 unless FULL) | Mean regret | Optimal % | Mean nodes | Mean ms |
|---:|---|---:|---:|---:|---:|
|3|LOWER|.001218|95.83|20.96|.525|
|3|MPC1|0|100|25.21|.590|
|3|MPC2|0|100|41.29|.990|
|3|LEARNED|.001218|95.83|21.83|.802|
|3|FULL|0|100|56.71|1.261|
|7|LOWER|.022481|70.83|110.54|1.690|
|7|MPC1|.003864|91.67|110.08|1.614|
|7|MPC2|0|100|205.25|3.053|
|7|LEARNED|0|100|91.63|1.669|
|7|FULL|0|100|378.79|5.237|
|11|LOWER|.022481|70.83|271.58|3.710|
|11|MPC1|.003864|91.67|251.13|3.171|
|11|MPC2|0|100|491.33|6.161|
|11|LEARNED|0|100|205.96|3.053|
|11|FULL|0|100|987.71|10.752|

At n5 cap1, learned 58.08% fewer nodes and ~50.46% lower mean time than MPC2, matching optimum on 24/24 families; all cap1 certificates zero. At n3 similar quality/nodes signal. At n1 MPC1 better quality/time. n5 cap2 learned also exact mean regret, 316.17 nodes vs MPC2 592.46; no certificate. All 24 shared test families not 72 independent ones. n5 adds interpolated strengths; it is not radically new action type or arbitrary catalogue shift. Cannot claim closed-loop benefit or statistical robustness, equal total resource budget, lifecycle break-even, or universal optimality. Next A: stronger classical action-specific ranking (incl full-observation relaxed bound already in package), matched total expansion budget, richer held-out action/cost types and full rollout; isolated repeated timing. Avoid tuning same inspected sample.

## E — spectral geometry factorial
Five independent training/test seed blocks per pilot, 200 training families and 60 new test families per regime per seed. One reachable audit observation, remaining H2 B1 for E1 (train seeds 202612300..304, test 320..324), H3 B2 for E2 (350..354, 370..374). Regimes matched, declared goal shift bad loss x1.5, HOLD x.65, cap x.8, declared audit shift accuracies .70/.50. Same seed paired across regimes; same base family draws but audit observation may differ. E2 is development rework with fresh data, not a replication of E1. Same exact model known to guard, no hidden truth or test labels in encoder. Evaluate first action with exact optimal continuation, NOT a full learned rollout. All methods share public contract bypass to decoder and exact terminal GO/HOLD cost/feasibility (computed from same known belief; in harness extracted from oracle Q vector). Thus this is a partial compression of history information, not entire decision state, and guard/terminal bypass can hide deficiencies. All nonterminal actions WAIT/AUDIT/MITIGATE and HOLD admissible at evaluated root. No mixed feasibility distance. Advantage target is Q(a)-Q(HOLD) for three nonterminal actions; not minimum-centered advantage nor cross-regret metric. Use Gaussian RBF of standardized target vectors, median nonzero squared distance bandwidth, centered kernel eigendecomposition, top k=2,6 whitened coordinate scores. Five target geometries HISTORY (observable input), PHYSICAL (posterior bad probability), BELIEF (four-state posterior), PREDICTIVE (bad probability, audit positive probability, wait and mitigation next bad probabilities), ADVANTAGE (teacher cost contrasts). PSD verified for every training kernel: worst eigenvalue -2.84e-14 E1/-2.69e-14 E2 numerical roundoff. Same input-space RBF kernel ridge maps observable histories to target embedding; common ridge decoder estimates Q(a)-Q(HOLD), with all public context bypass. Same rows, capacity, fitting hyperparameters for spectral modes; different teacher supervision by design, not an unsupervised comparison. No test target kernels/eigendecomposition. Raw history, exact-model belief and context-only ridge controls differ in dimension/encoder; not equal total parameter/memory budget. DIRECT selects predicted cheapest action plus true terminal options; VERIFY1 selects best predicted nonterminal candidate then uses its true full-horizon Q with terminal costs. Oracle Q precomputed for evaluation, so VERIFY1 simulates exact verification of one candidate, not an operational timing or cost measurement. No trained temporal SpecWM, quasimetric, bisimulation, successor or official INTACT replication.

E1: MPC1 returned exact first action on all 900 family/regime evaluations; inadequate discrimination. Preserve E1 as negative/ceiling diagnostic. E2 changes remaining horizon and budget together; causal effect of either not isolated. E2 root regret (k2 spectral unless otherwise specified):
| Geometry | Matched DIRECT | Goal DIRECT | Audit DIRECT | Matched VERIFY1 | Goal VERIFY1 | Audit VERIFY1 |
|---|---:|---:|---:|---:|---:|---:|
|HISTORY|.023346|.015772|.021948|.003097|.002449|.002025|
|PHYSICAL|.020727|.012897|.024334|.003954|.000443|.002320|
|BELIEF|.018041|.012146|.015688|.002333|.000758|.000603|
|PREDICTIVE|.021416|.012365|.021671|.003937|.000273|.000603|
|ADVANTAGE|.019320|.019246|.026302|.004281|.001342|.002034|
|RAW 25|.017861|.013942|.024918|.001707|.000170|.002407|
|BELIEF_RAW 4|.014287|.013255|.018223|.001354|0|.001027|
|CONTEXT only|.042803|.019308|.017454|.009151|.006833|.001564|
|MPC1 reference|.007788|.003460|.001557|not applicable|not applicable|not applicable|
|EXACT reference|0|0|0|not applicable|not applicable|not applicable|

E2 k2 DIRECT advantage minus predictive paired seed-mean difference matched -.002096 [-.004667,.000475], goal +.006881 [-.002148,.015910], audit +.004631 [-.011173,.020435]; 95% descriptive t intervals across five seed blocks, no multiplicity correction. VERIFY1 advantage minus belief matched +.001948 [.000211,.003686], goal +.000585 [-.000536,.001705], audit +.001431 [-.002368,.005230]. No stable advantage of decision-cost geometry; predictive/belief geometries competitive, belief stronger in multiple conditions. E1 same caution: k2 ADVANTAGE matched DIRECT .019974 vs BELIEF .022117, but VERIFY1 .005094 vs .001668; audit DIRECT .044983 vs .026823. Replacing planner changes ranking. More dimensions not uniformly helpful; consult raw k6 results. Learned VERIFY1 sometimes beats MPC1 in E2 regret, but has more expensive full continuation and exact guard; not matched compute. This is a valuable counterexample to assuming goal-conditioned geometry necessarily superior. No evidence of novelty or global sufficiency.

## Next disposition
A REWORK & CONTINUE: promising limited catalogue ranking signal; check against stronger classical references and total compute. B/E REWORK & CONTINUE: do not privilege ADVANTAGE; use belief, predictive and history controls, compare genuinely new goal combinations and hidden reliability shifts, stratify high cross-regret/rare losses and retained belief information; add actual temporal spectral baseline on trajectories and common operational planner. If no meaningful geometry-specific benefit, narrow or stop that variant. Factorial separation helps prevent attributing verifier gains to representation. No forced integration among INTACT/GO-ED-POMDP/MMALS.

## Reproducibility
Primary source spectral_factorial.py SHA256 f5723abafb7da231f19614cb92b73faa9656b27b95daeb38e1fdf630142581df, Git blob verified. E2 rework_e.py SHA256 7603f25867cc0efd9cef05de2d28f77dc2ed5a0e64749d83d210240f3468e9a8, included in ZIP (GitHub creation blocked). Raw A JSON SHA256 a35dc99f9846522a170cb45955818e2b02f709264e661f451ac72f499175c71d; E1 49d7c566e652480445a11a33ad956f5644fd04bdd9d20aa5005823aeccfbdaa5; E2 221b5e91aaebd3236badb3885e30ca87e3f6160aaa040a18c28d062a3214fba1. Bundle GCG01_E1_parallel_2026-12-17.zip SHA256 4b02995242cd2422496ef9d84ff19461b30889d170cec784f5b1d453709746ca. Extract in isolated directory, OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python spectral_factorial.py, then python rework_e.py under same env. E2 transform changes oracle(b,c,2,1) to oracle(b,c,3,2), feat horizon/budget similarly, MPC1 budget to 2, training/test seeds to 350/370 bases. No independent reproduction; raw JSON full GitHub transfer pending.
