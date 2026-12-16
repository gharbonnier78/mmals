# G3.4a — Certified hybrid and nonlearned pruning control (2026-12-16)

Status DEVELOPMENT_HYBRID_BOUND_CONTROL. Both exact function sources executed in V8 before commit. Node CLI/CI, runtime timing and independent reproduction not run. No empirical claim promotion.

## Design
New deterministic seed 202612167, 135 synthetic families (85 training, 25 validation, 25 cost shift), history seed 923300, 1785 training rows, three R3 model seeds 92331/2/3. Same history bottleneck and frozen Q decoder as G3.3a. R3 is a prediction+value supervised proxy, NOT official INTACT. G3.3c typed inverse is not integrated; this is a staged integration of R3 and the internal exact POMDP solver, not the GO-ED-POMDP repository or its adaptive-governance layer. Exact Bayesian filter and known model available to all strategies. Each policy replans at each reached history; all reachable observation branches evaluated exactly. No sampled true-state inputs to proposer. Equal family/context/seed weighting. Development families now inspected. 32,807 assertions in control run (26,597 initial run), not independent tests; same seed families rerun for control, not new independent evidence.

## Methods and certificate
DIRECT selects highest-ranked admissible action. TOP2 evaluates exact Q* for up to two feasible candidates, using exhaustive optimal continuation, then replans after observation. CERTIFIED starts with the same two candidates. For every other admissible action, lower bound L(a) is its exact terminal loss or immediate nonterminal cost, since all subsequent losses are nonnegative. Given incumbent U = min exact evaluated Q*, skip any action with L(a)>U+1e-12. Evaluate the others exactly and select the best, with deterministic tie order. Proof: Q*(a)>=L(a)>U>=new incumbent for any skipped action; evaluated candidates include every possible better or tied action within numerical tolerance. This certificate depends on exact model, nonnegative future costs, same admissibility semantics, finite horizon and numerical tolerance; not a real-world safety guarantee. BOUND_ONLY uses identical certificate but initial order by the same lower bounds without a learned model. FULL evaluates all admissible root actions and exhaustive continuation. No memoization or recursive pruning in any comparator, so not an optimized classical planner comparison. Every reached CERTIFIED/BOUND_ONLY/FULL choice checked against original solver; expected loss agrees. TOP2's continuation is not actually a commitment to optimal future decisions because it replans using its restricted policy; full rollout regret is measured separately.

## Outcomes
| split | strategy | cumulative regret | full recursive Q evaluations / episode | planning posterior updates / episode | fallback decisions |
|---|---|---:|---:|---:|---:|
| validation | DIRECT | .241224 | 0 | 0 | n/a |
| validation | TOP2 | .038744 | 286.77 | 84.76 | n/a |
| validation | CERTIFIED | 0 | 385.02 | 113.72 | 40.14% |
| validation | BOUND_ONLY | 0 | 392.63 | 115.83 | 24.81% |
| validation | FULL | 0 | 544.69 | 158.72 | n/a |
| shift | DIRECT | .090022 | 0 | 0 | n/a |
| shift | TOP2 | .030765 | 286.79 | 83.60 | n/a |
| shift | CERTIFIED | 0 | 320.73 | 93.46 | 24.12% |
| shift | BOUND_ONLY | 0 | 343.03 | 100.15 | 6.94% |
| shift | FULL | 0 | 547.95 | 159.42 | n/a |

Zero means within numerical tolerance (mean regret <1e-16). Q counts include all recursive descendants for each root candidate, not merely root calls. CERTIFIED reduces recursive Q counts vs FULL by 29.31% normal and 41.47% shift; vs BOUND_ONLY only 1.94% and 6.50%. BOUND_ONLY already saves 27.92% and 37.40% vs FULL. Thus most of the apparent gain is obtainable by nonlearned pruning. No net speedup claim. Fallback means any additional exact root candidate evaluation, not necessarily full search. Exact policy modes have identical trajectories and expected costs; direct/top2 can visit different histories. Oracle checking and evaluation harness are not counted as deployment work. Planning updates counted separately from executed observation filter updates. Model proposal calls ~1.98 and 1.89 per episode for certified modes, each requires 36x6 encoder and 19x6 decoder dot products plus normalization/tanh/sort. Bound-only sort recomputes lower bounds in comparator; reported lower count is nominal six ranking bounds plus skipped-candidate checks, not precise implementation operations. Do not compare summed counts as elapsed time. Need cache bounds and use optimized recursive branch-and-bound/memoization baseline, pinned runtime repeated latency measurements incl. feature transform, inference, guard, bound calculation, fallback and observation filter. Training cost separate. 

Unsafe GO probability per episode: validation DIRECT .041537, TOP2 .011727, certified/full .010684; shift DIRECT .007162, TOP2 .006071, certified/full .006979. Not conditional on release; fewer GO may lower unsafe GO at higher loss. Certified equals oracle on loss and unsafe GO, not zero unsafe GO. No safety dominance claimed.

## Disposition
CONTINUE with REWORK of acceleration hypothesis. Mathematical certificate mechanism passes synthetic oracle equivalence checks. Incremental neural value over simple nonlearned control is small and may disappear in timing. No architecture selection; preserve adverse/comparative result. Next: optimized nonlearned recursive pruning/memoization and learned ordering within same algorithm, actual latency benchmark, multi-horizon scaling and model misspecification, integrate typed inverse on consistent action/goal contract before G3.4 completion, upstream GPU replication separate. GCG-H1/H3 remain unconfirmed, H2/H4 unchanged. No confirmation or main merge.
