# S0.3 — multi-horizon oracle qualification and representation sensitivity
Date: 2026-12-16. Status: exploratory development evidence; no learned model, no claim promotion. Prior S0/S0.2 preserved.

## Execution and design
`node experiments/gcg01/s0/s03_oracle.mjs` prints results. Executed exact source in V8 before commit and re-executed with corpus enabled after fetching it back. Node runtime and CI not independently run. 180 synthetic parameter families from a single deterministic PRNG stream (seed 20261216), allocated by index to 120 training, 30 validation and 30 exploratory challenge families. These are disjoint family blocks, not independent random-seed replicates. All three groups have been inspected; none is a confirmatory holdout. Each family varies risk prior, mixture weight, action costs, observation accuracy, intervention effect, loss coefficients and optional posterior risk cap. Four horizons and three information contexts give 2160 oracle comparisons. 19,740 assertions passed (not independent tests). Two solvers use distinct normalized-belief and unnormalized-mass recursion, but share model kernels, loss and admissibility semantics. A third check evaluates the chosen policy by latent state paths; this is not independent validation of physical model assumptions.

## Main diagnostic
For each family compare known reliable context A, known degraded context B, and erased initial context (pooled prior). Health marginal identical at the root. Both known-context policies use the same action catalogue and goal. The pooled policy retains later observations and correctly updates its own belief; no hidden-state inputs. Regret = V(pooled) - [w V(A)+(1-w)V(B)]. It was nonnegative up to numerical tolerance in all sampled cases. With belief-dependent risk constraints, unrestricted value-of-information monotonicity must not be assumed without a separate argument about admissibility and what information the policy may ignore.

| Horizon | Different optimal first action | Positive compression regret (>1e-9) |
|---|---:|---:|
| 0 | 0/180 | 0/180 |
| 1 | 55/180 | 55/180 |
| 2 | 85/180 | 88/180 |
| 3 | 95/180 | 102/180 |

At H=0 evidence quality does not directly enter terminal losses in this simulator; the two contexts have identical risk and admissibility. This null is a model property, not general proof that compression is harmless at H=0. At H=3 mean regret is approximately 0.03865 units over the sampled families. The frequency and magnitude depend on synthetic parameter ranges, horizon and chosen loss model. No statistical significance or external generalization inferred. Distinct actions may tie; positive regret is defined by value. Model posterior cap is not real-world safety.

## First baseline corpus (generated on demand)
`node experiments/gcg01/s0/s03_oracle.mjs --corpus > /tmp/gcg01_s03_corpus.json`
Verified actual corpus generation: 2160 rows, 1440 train / 360 validation / 360 exploratory challenge, zero family overlap. All rows from a family (contexts and horizons) stay together. The corpus contains initial model-derived belief, health marginal, model parameters and goal contract, horizon, admissible-action value map, oracle action and value. Oracle labels and values are targets/evaluation only; never inputs. No sampled true state is included. Known reliable/degraded means known from history, not leaked simulator truth. Pooled context is a separate information contract and its own oracle label, not a feature-deletion variant with an unchanged label.

### Planned baseline protocol
First task: root-action imitation only, equal oracle-label budget and fixed family splits.
B0: terminal loss heuristic (same admissibility mask).
B1: shallow MLP, health marginal + shared model/goal/horizon features.
B2: same MLP parameter budget as practicable, full belief + shared features.
B3: masked action-value regression with the same full-belief features and supervised target budget; separate comparison from action classification.
Use identical pre-processing fitted to train only; report infeasible proposals before filtering and fallback after filtering, oracle regret, optimal-action coverage (ties allowed), latency and training cost. Compare root regret using paired family weighting, not row independence. For B1/B2 context-removal comparison evaluate known-context rows, with equal input features except belief representation. Pooled oracle is an information-loss reference, not a model that can be used to peek at context labels. B1 can infer context only if legitimate features reveal it; shared configuration is identical within each paired family. Do not mix in pooled rows without explicit task design. No claim about learned representation sufficiency from this oracle-only diagnostic.

Next trajectory task: construct observation/history episodes using declared behavior policies and independent seeds; include local and future-goal intents, action coverage, causal history masks, and held-out environment families. R1/R2/R3 comparison requires matched data and capacity; an oracle-supervised MLP is not INTACT or JEPA. Define predictive target, goal interface, evidence-aware auxiliary losses, and ablations before training. Fit on training data only; reserve newly generated untouched confirmatory families after protocol freeze.

## Gates
G2.4 multi-horizon solver cross-check passed for sampled development cases. Full G2 qualification remains partial (kernel assumptions, numeric corner cases, independent CI and external reproduction pending). G3 baseline preparation complete at root-label dataset level; no training or latency benchmark. G1 literature gap and official INTACT Colab notebook execution remain pending. GCG-H1–H4 remain NONE/UNTESTED as new empirical claims. STOP/REWORK/CONTINUE: CONTINUE to matched CPU baseline pilot and separate GPU reproduction. No industrial or mainline changes.
