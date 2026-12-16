# G3.4c.5f.3b / 5f.4b — Parallel rework, 2026-12-16

Status DEVELOPMENT, REWORK. A static learned ordering remains unsupported; B has an adverse geometry diagnostic alongside lower average regret in some regimes. No H1–H4 confirmation, G4 or merge. Preserve all earlier comparison methods and results.

## Reproducibility and design
Two concurrent CPU processes, numpy 2.3.5, scipy 1.17.0, sklearn 1.8.0, torch 2.10.0+cpu. Reuse original parallel_pilots.py helper functions verbatim via AST extraction; source in same directory. Run OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python rework_parallel.py. Raw JSON, log and both sources exported as GCG01_5f_rework_parallel.zip in conversation. SHA256: source 0106d6c9a1870334f41def064eddcce028017e6369867f2cedc9ebc7705d7aca; A JSON 8fc2157e7108b212282df803820c978ceb6fd75602e853b57d13756fabdb34e1; B JSON ba1c2e8b4b85a3f10895707eef097576d464dfe310fac8121714c36d64a1e479. 720 A records, 3240 B rollout records, 1500 pair diagnostic records; repeated seeds and methods are not independent samples. Full raw JSON not yet in GitHub; local zip is exact.

## A — same-budget local search
Fresh seeds 202612220/221, 72 training and 24 test families (8 each N16/32/48), unit resource budget N/4, optimal MILP teacher; three MLP seeds 2201–2203, all 150 iterations with convergence warnings. All start at same incremental Greedy solution. Allowed moves add, remove, swap, same exact objective and cardinality guard. Static order by linear terms, marginal order by current individual marginal contributions (swap interaction correction not included in ordering), learned order by node teacher membership probability. Evaluate at most 16 or 64 candidates, keep best improving move, restart with remaining budget. Full neighborhood reference separate much larger cap, not global optimality certificate; MILP remains optimum. Greedy shared start and MILP teacher time excluded from local timings; candidate generation/sorting and learned inference included; single measurement per family/seed, concurrent CPU processes.

| N | score budget | greedy gap | static gap | marginal gap | learned gap | full neighborhood gap |
|---:|---:|---:|---:|---:|---:|---:|
|16|16|.00621515|.00421426|.00335960|.00459461|.00266356|
|16|64|.00621515|.00335960|.00266356|.00335960|.00266356|
|32|16|.00725131|.00566637|.00451560|.00519736|.00312834|
|32|64|.00725131|.00525616|.00451560|.00478720|.00312834|
|48|16|.00642288|.00642288|.00566371|.00624694|.00492410|
|48|64|.00642288|.00601241|.00566371|.00579997|.00492410|

Gap normalized by HOLD objective, not relative MILP percentage. Family-level learned minus marginal averaged across neural seeds: wins/ties/losses N16 budget16 0/6/2, N32 0/6/2, N48 0/5/3; budget64 0/7/1, 0/6/2, 0/7/1. Same families reused at both budgets. N48 B64 median local time .6164 ms marginal vs .8515 learned vs 2.8153 full neighborhood (mean 777 evaluations). All objective and budget assertions passed. Negative result for learned ranking in this setup. No need to tune this static learner indefinitely. Note: an exact swap delta can be computed cheaply from the quadratic coefficients, so a still stronger classical local search is available. Retain the package and pivot A to costly evaluator or sequential setting only if this addresses a real question, not to manufacture ML wins.

## B — representation under declared shifts and paired reliability diagnostics
160 training families/640 rows, 60 new test families, seeds 202612222/223; three neural seeds 2211–2213. Reuse original four-state physical health and fixed hidden audit-source reliability, H3, B2. Separate observed audit from physical mitigation. Independent light mask from exact belief and known cap, no oracle recursion in neural action selection; guard still privileged exact-model belief, no misspecification protection. RAW uncompressed input with nonlinear decoder (579 parameters incl heads), CONTEXT masks standardized history, PRED/Q/JOINT same six-coordinate encoder (992 params), 45 training epochs then 45 frozen-probe epochs for all methods. RAW capacity differs; CONTEXT retains public reliability prior and goal. Prediction targets teacher generated, not JEPA. Matched, goal_shift (bad loss x1.5, hold x.65, cap x.8) and audit_shift (known accuracies .70/.50), paired within test families. These are declared model changes supplied to filter and features, not hidden drift or OOD robustness guarantee. Audit shift can make decisions easier; report absolute regret, not relative changes alone. No independent rerun or latency benchmark.

| method | matched regret | goal-shift regret | audit-shift regret |
|---|---:|---:|---:|
|EXACT / MPC3|0|0|0|
|MPC1|.005456|.004440|.000212|
|RAW|.086576|.042206|.047571|
|CONTEXT|.091359|.039175|.062742|
|PRED|.105698|.102627|.151016|
|Q|.097495|.024975|.071158|
|JOINT|.074738|.021285|.084465|

JOINT lowest learned regret matched and goal-shift; RAW best learned audit-shift. All learned substantially worse than classical. No winner across regimes.

Pairs: same physical prior and same goal/model, different public prior probability of reliable audit source .1 vs .9 (hidden quality itself not exposed). Cross-regret = average excess optimal-continuation cost when swapping the two oracle first actions. 40/60 naturally sampled contexts have positive cross-regret >1e-6 under the prescribed contrast; separately sample until 40 positive pairs found in 53 attempts, using seed 202612224. This is diagnostic enrichment, not prevalence estimate for real systems. Same physical marginal and initial GO admissibility; changing reliability can change the best action. At target positives, 40 pairs x 3 seeds, percentages:
| mode | chooses distinct first actions | both first actions optimal |
|---|---:|---:|
|RAW|87.50|55.83|
|CONTEXT|77.50|45.83|
|PRED|65.00|18.33|
|Q|69.17|37.50|
|JOINT|40.00|15.83|

JOINT worse than Q and RAW on this mechanism even though mean rollout regret is better in two regimes. Natural positive pairs both optimal RAW50.00%, CONTEXT48.33%, PRED11.67%, Q35.00%, JOINT22.50%. Distinct choices alone do not prove correctness. Latent Euclidean distance is not directly comparable across encoders/scales; raw standardized distance constant because only one coordinate varies. Targeted distance/cross-regret correlations by seed JOINT .080/-.147/.239; Q .257/.160/.001; no stable relation. This is an adverse diagnostic for decision-relevant geometry, not proof of total collapse. Pair inputs at root differ in prior, not history; need additional matched reachable-history pairs and goal contrasts. All rollout masks and regret checks passed. No statistical claims.

## Disposition
A: STOP this specific static neural-ranking variant as a priority, preserve as negative control; retain MILP, greedy, beam, marginal, full swap, all prior references. Rework A toward costly evaluation/partial observability only with explicit mechanism and same-budget controls. B: REWORK & CONTINUE: strong RAW and belief references, paired goal/reliability histories, test a decision-equivalence or cross-regret-aware objective separately from prediction+Q. Predefine pair sampling and loss weights on development data; no tuning on held-out families. Need show that distinctions matter, not merely lower average regret. Do not equate any result with upstream INTACT or MMALS-TPUT. No confirmation.

## En français simple
A: le réseau apprend à choisir l'ordre de recherche, mais le calcul marginal classique fait au moins aussi bien sur toutes les familles moyennées. B: deux robots voient le même risque physique, mais l'un dispose d'une source plus fiable. Le modèle JOINT prend parfois de meilleures décisions en moyenne, tout en confondant plus souvent ces deux situations. La moyenne peut donc masquer une faiblesse de représentation. C'est cette faiblesse que nous devons expliquer avant d'ajouter des mécanismes.
