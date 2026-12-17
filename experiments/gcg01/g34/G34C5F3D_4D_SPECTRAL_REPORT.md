# G3.4c.5f.3d / 5f.4d + spectral transfer S1 — 2026-12-17
DEVELOPMENT, REWORK & CONTINUE subject to pertinence; H1–H4 unconfirmed. A and B run concurrently on CPU, spectral experiment run separately on CPU. All previous algorithms retained. No G4 or merge.

## S1 — analytical and nuisance benchmark
Python NumPy 2.3.5. Ten seeds 202612240–249; each regime train 12000 and independent test 12000 adjacent observation pairs; same distribution marginal by construction, independently generated across regimes, shared orthogonal observation rotation per seed. Noise variance9/rho0; nuisance variance1/rho .99 or 0; operational var1/rho .75; rare binary p=.04 var=.0384/rho .2 via stationary Bernoulli Markov transition. Independent modes; no actions in dynamics, one-step decisions only. Operational decision contrast -state (regret abs contrast on incorrect choice). Rare decision contrast 1-21*event (miss cost20, false alarm1). Linear decoder uses same teacher cost contrasts; representations PCA vs temporal CCA unsupervised, value CCA supervised on teacher cost labels, RAW full 4 dims privileged capacity not hidden input. Goal-specific projection rank1 even when k>1, shared value CCA rank min(k,2); k is ceiling not equal dimension for all. Shared target singular values both 1 (linear labels exactly recoverable), k1 canonical basis nonunique; no architecture conclusion from its k1 results. Two goals known at training; not unseen goal generalization. Test input only observed mixed vectors; no teacher labels at inference. Separate regime retraining; not OOD nuisance shift. CCA analytical identity 80 configurations (10 seeds x2 regimes x4 k), 800 result records. Validate SVD vs eigenspectrum, whitening, regression vs theoretical objective. Max formula residual 4.3521e-14. No gradient-trained JEPA, INTACT or full VAMP. Latent prediction MSE per coordinate in each method's own whitened latent (not fixed physical target; low errors do not imply better overall prediction). TCCA same left projection for downstream temporal prediction MSE, analytic loss separate uses both canonical projections.

| k | nuisance | method | operational regret | critical regret | critical recall | operational latent prediction MSE |
|---|---|---|---|---|---|---|
|1|stable|PCA|.399858|.813008|.001010|.995967|
|1|stable|TCCA|.399836|.816942|.028460|.019881|
|1|unpredictable|TCCA|.00005835|.804367|.002832|.435393|
|2|stable|PCA|.135714|.817383|.042099|.626478|
|2|stable|TCCA|.00001665|.818292|.038873|.230166|
|2|unpredictable|TCCA|.00003780|.000442|1.000000|.702157|
|2|stable or unpredictable|VALUE_SHARED|0|0|1|varies|
|1|stable or unpredictable|VALUE_GOAL|0|0|1|goal dependent|
|4|stable or unpredictable|RAW|0|0|1|varies|

Canonical means stable [.989958,.749543,.198052,.010547]; unpredictable [.752246,.192583,.018307,.003997]. Paired seed-mean t intervals (exploratory, no multiple comparison adjustment): stable minus unpredictable TCCA k1 operational regret +.399778 [.396227,.403328]; k2 critical regret +.817850 [.792740,.842960]. Note separate datasets under each regime, shared seed/rotation, statistical unit seed. Task-aware linear baselines solve by design; no new algorithm, not realistic closed-loop planning or evidence that goal-specific compression always needed. Shared two-dimensional representation already sufficient. Rare event false alarm and tail metrics should be expanded, not just recall.

## A — branch-and-bound full policy rollouts
Use original four-state health/reliability model and exact oracle. 160 train families H3/4 B3 seed202612250, 24 new test families H4/5 B3 seed202612251 (12/horizon), goal change publicly declared, 3 MLP seeds 2501–2503, 60 Adam epochs, exact current belief feature (not learned belief). Memoized full observation relaxation lower bound: remove terminal risk guard, give exact physical state after each transition; audit unnecessary when physical state known and positive cost, same budget/horizon. Since this relaxes information/admissibility, bound <= partial-observation constrained optimal continuation. Both methods same recursive bound pruning, terminal incumbent, budget and exact evaluator; ML ranks nonterminal actions at root of EACH live decision only, bound orders descendants. Cap 64/256/100000 cache-miss nonterminal/terminal V states per decision (root excluded), separate relaxation work reported; if interrupted, return best fully evaluated root action or terminal fallback, no certificate for unfinished search. Capped policy evaluated by exact expectation over all reached histories, not just root regret. Completed high-cap runs agree with independent oracle; guard assertions pass. Not real-world safety. Nodes expected per episode (can exceed per-decision cap), certification fraction probability-weighted visits. Wall times full evaluation tree, not per-decision isolated; B concurrently running. No stronger catalogue yet, no isolated repeated timing. 576 records.
| H | regime | cap | BOUND regret | ML regret | BOUND expected nodes | ML expected nodes | BOUND ms | ML ms |
|---|---|---|---|---|---|---|---|---|
|4|matched|64|.136531|.116497|66.73|72.64|2.79|3.92|
|4|matched|256|0|0|244.42|244.42|10.62|11.72|
|5|matched|64|.019736|.019736|64|64|2.22|2.48|
|5|matched|256|.004536|.001673|257.63|272.84|8.87|19.48|
|5|goal shift|256|.014817|0|214.67|222.36|5.39|6.28|
|5|matched|100000|0|0|467.75|467.75|13.56|15.37|

H5 cap256 matched: ML - BOUND paired family regret -.002863 [95% descriptive t interval -.007532,.001805], 2 wins/10 ties/0 losses; shifted -.014817 [-.047429,.017795], 1 win/11 ties/0 losses. Same family seeds averaged first. No robust improvement; lower regret at fixed per-decision cap does not imply equal total resource use; time higher. Exact high-cap costs same, no ML benefit. A retain classical branch-and-bound and ML root ordering negative/limited control; do not prioritize more same-task tuning; next if pertinent compare factorized/catalogue or spectral proposals at common expansion/time budget. Full current pipeline and earlier MILP/Greedy/Beam8/MPC remain in package.

## B — normalized decision pair vs random pair
Reuse prior B function through deterministic source edits (rework3_parallel.py); 120 natural + 120 paired training families, 1200 rows, seeds 202612252/253, 158 positive finite pairs cross-regret >.01. Fresh 60 test families 202612254, neural seeds2511–2513. Same mode architecture, train-only scaling, 35+35 epochs, fixed .1 loss coefficient, normalized pair embeddings unit length before Euclidean margin1 (does not normalize actual Q head input). JOINT_RANDOM selects equal numbers of finite pairs stratified by contrast type without cross-regret labels, may include positives; not a pure zero-cross-regret control. Same rows, seeds, steps, pair counts; same random pair set reused across seeds; raw capacity unmatched; no context-only/belief-network control this increment. External known-model mask. Evaluate both positive and low finite cross-regret <=.01, latter not necessarily exact-equivalent. New contrast audit cost x4 (not used as pair label in training, audit cost input and ordinary range seen). Test 42 reliability,18 goal,27 history,19 audit-cost finite positive pairs; 134 low finite pairs. 3060 rollout records, 3600 pair records (240 finite pairs x 15 neural fits). All learned model losses compared to oracle. No hidden regime robustness, no new PRED-only control (retained).

| model | matched regret | goal-shift | audit-shift |
|---|---|---|---|
|MPC1|.020018|.002735|.00000588|
|RAW|.091645|.030640|.034437|
|Q|.081863|.033716|.040335|
|JOINT|.084433|.029992|.058868|
|JOINT_RANDOM|.089617|.029804|.067571|
|JOINT_PAIR|.083257|.025312|.045212|

Pair vs random family-averaged paired difference (95% descriptive t intervals, 60 families, no multiplicity correction): matched -.006360 [-.015566,.002846], goal -.004492 [-.011920,.002936], audit -.022359 [-.031803,-.012915]. Pair vs JOINT -.001176 [-.013098,.010747], -.004681 [-.014239,.004878], -.013656 [-.026144,-.001167]. Signal strongest on declared audit change, still RAW and Q better in that regime. No inference of confirmatory significance.

| positive contrast | JOINT both-opt % | RANDOM | PAIR | RAW | Q |
|---|---|---|---|---|---|
|reliability|11.11|31.75|40.48|40.48|27.78|
|goal|48.15|38.89|48.15|40.74|38.89|
|history|17.28|54.32|56.79|56.79|39.51|
|audit cost|22.81|8.77|21.05|47.37|28.07|

Both-optimal is exact first action at both members (not full rollout). PAIR vs RANDOM advantage modest, random itself accounts for much improvement on history. Low cross-regret pairs: both-opt JOINT49.75%, PAIR45.02%, RANDOM42.29%; pair mean regret .021145/.017710/.024658; normalized distances .3974/.8355/.8844. Separation can affect states with little decision difference. New audit-cost contrast PAIR worse than RAW and Q and slightly worse than JOINT in both-opt frequency, although pair regret improved over JOINT (.042031 vs .065695). Do not declare superiority; pair specificity signal remains exploratory. Next PSD profile-based kernel and equivalent-pair controls, unseen goal/dynamics under shared representations, capacity matched. The spectral transfer complements B, not replaces it.

## Reproducibility
Exact sources in g34/spectral_transfer.py and rework3_parallel.py, verified Git blob e72ec15d77b6f5bedea482b10d908443a77106c0 and 7da7de48f7f50a5b15d6aae2b421f85f4bc9b522. Prior dependencies rework2_parallel.py, rework_parallel.py, parallel_pilots.py. Run with OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python spectral_transfer.py; same for rework3_parallel.py. Raw JSON bundle conversation artifact; SHA256 spectral 817f90b12395c39a9189a9db37e83ecb874a58a0758e796fa662c15f3163f7ab; A 6cd515cb070ac0e3f1613a2aeae12473c22661d30f03ccfd2037df224d60ea1d; B def37e64f0c6397522bc24a29a59b777b7cb6fbcf0e7b8ad9992c76b32aacb52. Independent rerun and raw GitHub transfer pending; do not claim independent confirmation.
