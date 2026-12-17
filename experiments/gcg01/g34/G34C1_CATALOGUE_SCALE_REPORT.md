# G3.4c.1 — Catalogue scaling and the crossover question (2026-12-16)

Status DEVELOPMENT_ACTION_CATALOGUE_SCALING; no claim promoted. Executed serialized JS function in V8 before commit. Node CLI and independent CI pending. G3.4a/b and their negative results preserved.

## Design
Seed 202612169, 78 new synthetic families (42 training, 18 validation, 18 cost shift). Nested catalogue prefixes of 6,12,24,48,96 nominal actions, including GO, NO_GO, ABSTAIN, heterogeneous diagnostic tests (two binary-outcome likelihoods conditional on evidence quality), unobserved repair (heterogeneous efficacy). Forbidden repairs and GO masked by known model and risk cap. Family-specific costs, goals, risk and prior quality; shift changes cost distributions. Family blocks sampled from one deterministic stream; not independent seed replications. H=1,2 only. Exact belief supplied to all models; not a history-encoding or typed inverse experiment. Train scorer on 3318 oracle Q labels from sizes 6/12/24, test larger sizes as catalogue-size extrapolation. 441 parameters, three seeds 94331/2/3, tanh width20, log1p Q regression, Adam, 35 nominal epochs. No actual INTACT or GO-ED-POMDP repo integration. All evaluation families inspected, not confirmation.

Exact reference: terminal incumbent plus nonterminal immediate-cost pruning, exact H1 continuation with memoization; cross-check against exhaustive ROOT candidate evaluation sharing child solver. 9078 assertions include training target checks, root pruning equivalence and regret lower bounds; not independent test cases. H2 continuation is not independently verified here. No claim of physical-model validity. Root-only approximate planners evaluate all admissible terminal actions, then at most k=2,4,8 nonterminal candidates (possibly fewer due to bounds); exact continuation per evaluated candidate. COST orders by cost. LOOKAHEAD evaluates one-step value for all feasible nonterminal actions and ranks by it; at H1 it reuses exact scores directly and is NOT budget-matched. LEARNED evaluates all feasible nonterminal action descriptors by neural scalar scorer, then ranks. At H2 same cap on expensive root Q evaluations, not same total computation budget. Exact continuation and rank work logged separately. All methods use same model/goal/belief, but different computation and supervision. Root regret is not full rollout policy loss.

## H2 results at k=4 (mean regret)
| Split | N | COST | LOOKAHEAD | LEARNED |
|---|---:|---:|---:|---:|
| shift | 6 | 0 | 0 | 0 |
| shift | 12 | 0 | 0 | 0 |
| shift | 24 | 0 | 0 | 0 |
| shift | 48 | .008050 | 0 | .001392 |
| shift | 96 | .012445 | .000575 | .002113 |
| validation | 96 | .024494 | .004475 | .002674 |

At N96 validation learned improves mean regret versus lookahead by 40.2% (optimal 90.74% vs 88.89%); shift learned has 3.68x lookahead regret (optimal 88.89% vs 94.44%). Therefore no uniform quality dominance. At k8,N96 validation learned .000438 vs lookahead .001629, shift learned .0000103 vs lookahead 0; exact observed equality not a guarantee for future cases. At k2,N96 lookahead has lower regret in both splits. No hypothesis tests, small family counts; model seeds share evaluation families. No inference of real-world benefit.

## Work and timing
N96 shift k4: mean root exact Q 6.056 for all approximate methods, including terminal; child Q COST177.39, LOOKAHEAD154.61, LEARNED162.94; planning updates COST304.06, LOOKAHEAD414.00 (includes ranking), LEARNED280.48; learned performs 87.83 neural score calls per root, lookahead 87.83 rank Q calls. Exact reference root Q21.89, child1195.44, updates2082.28. Counts are not commensurable units of total computation; ranking the full catalogue remains O(N) for both.

Batch timing H2, all 36 evaluation families pooled, four interleaved rounds per method and size, k4 (exact unlimited), one learned seed 94331, fresh planner allocation. Date.now coarse clock in unpinned V8 runtime, excludes training and environment generation. N6-24 many sub-ms total batches; precision poor, do not claim relative small-case timing. N96:
- Exact 1.6389 ms/root (batch ms 56,58,60,62)
- COST .3056 ms/root (10,10,14,10)
- LOOKAHEAD .3889 ms/root (14,14,14,14)
- LEARNED 2.5486 ms/root (85,90,86,106)
Learned ~6.55x slower than lookahead, ~1.55x slower than exact even without training overhead in this implementation. Training three models recorded 17149 ms; not reproducible hardware benchmark. No amortization crossover where per-call learned cost exceeds comparator. Timing on same family set but one learned seed only; not a quality-latency Pareto curve across seeds. Need pinned Node/Python runtime and optimized batched/vectorized candidate scorer, high-resolution monotonic timer, broader cases, equal regret budgets. It is not evidence that every neural proposer is slower. 

## Decision
REWORK H1 / CONTINUE GCG-01. Increasing action count alone from 6 to96 does not establish a useful acceleration crossover. Learned ranking can improve quality at limited exact evaluations in normal regime, but fails to beat lookahead consistently under cost shift and is slower in this implementation. Keep result. Next G3.4c.2: explicitly distinguish cheap-known exact models vs costly/model-uncertain transition/evidence evaluation; increase branching and horizon gradually (do not extrapolate H2), add vectorized/shared descriptor ranking and strong classical baselines, repeated goal reuse with full amortization, explicit regret and calibration/safety constraints. Model misspecification requires a separate data-generation/assumed-model split and independent evaluator; do not simply claim learned method has better model. Typed inverse and official INTACT remain unintegrated, no new GPU evidence. GCG-H1–H4 remain unconfirmed; G4 not opened. No main merge.
