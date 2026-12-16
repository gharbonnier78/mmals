# G3.4b — Optimized recursive search and measured latency (2026-12-16)

Status DEVELOPMENT_OPTIMIZED_ROOT_SEARCH. No claim promoted. Exact serialized JS function executed in V8 before commit. Node CLI and independent CI pending. G3.4a remains unchanged.

## Design
New deterministic seed 202612168, 135 synthetic families (85 train, 25 validation, 25 cost shift), history seed 933300; 1785 training rows, R3 model seeds 93331/2/3. Same trained history bottleneck proxy as G3.3a, not official INTACT or typed inverse from G3.3c. Exact belief and model available to planners. Evaluate 50 held-out development families x 3 initial contexts x 3 training seeds x 3 horizons (1,3,5) = 1350 paired root cases. Classical results replicated across seeds for pairing, not independent observations. Horizons 1 and 5 use empty history and are outside the root-specific training horizon 3; H=5 also outside all training horizon support. No trajectory scaling or action-space expansion yet.

MEMO_FULL: exhaustive recursion with fresh per-root memo keyed by exact float belief string and horizon; no approximate merging. MEMO_BOUND: same memo, evaluate feasible terminal actions first as incumbent, nonterminal actions sorted by immediate cost, skip if immediate cost exceeds incumbent plus tolerance. Nonnegative future loss makes this bound valid. Recursive pruning used at all depths. MEMO_LEARNED: identical recursion and bound, replaces nonterminal ordering only at root with R3 scores when more than one candidate passes initial bound; no learned order at descendants. Same deterministic tie order at return. All methods agree on optimal action and value across 1350 cases; original uncached oracle independently cross-checked 300 unique roots at H<=3. At H=5 equivalence is relative to memoized exhaustive solver, not separately checked against original uncached solver. 8265 assertions, not independent test cases. Shared model kernels, no physical-model validation.

## Operation counts
Mean recursive action-value evaluations per root:
| Split | H | Memo full | Memo bound | Memo learned |
|---|---:|---:|---:|---:|
| validation | 1 | 18.920 | 16.453 | 16.453 |
| validation | 3 | 417.827 | 185.853 | 185.853 |
| validation | 5 | 7024.973 | 1511.067 | 1521.173 |
| shift | 1 | 18.933 | 12.653 | 12.653 |
| shift | 3 | 413.040 | 118.960 | 118.960 |
| shift | 5 | 6951.893 | 1113.720 | 1113.720 |

Learned ordering gives no reduction in Q counts in five of six split/horizon cells, and increases work ~0.67% in validation H=5. This is negative evidence for the incremental acceleration of THIS root ordering in THIS problem. It does not test general learned planning superiority, official INTACT, learned recursive ordering, or larger action spaces. Memoized branch-and-bound already eliminates substantial search. Earlier G3.4a positive count reduction against nonoptimized baseline cannot justify neural acceleration.

## Timing pilot
Date.now millisecond clock in current V8 execution harness; hardware, runtime version, CPU load unpinned. Six rounds x 450 calls per strategy/horizon, rotate method order, 30 warmup calls per method/horizon. Includes fresh memo allocation, all root and recursive search, bounds, sorting, eligibility, feature transforms and learned inference; excludes training, data generation, oracle checks, output serialization and executed observation filtering (root-only test). No individual sub-ms timing precision claim: aggregate batches timed, mean per call derived. Raw batches retained; repeated calls not independent environment samples.
| H | Memo full mean ms/call | Memo bound | Memo learned |
|---|---:|---:|---:|
| 1 | .037037 | .029630 | .048889 |
| 3 | .875185 | .320741 | .341111 |
| 5 | 15.607037 | 2.884815 | 2.961481 |

At H=5 bound-only ~5.41x faster than memo full; learned adds ~2.66% over bound-only (H=3 +6.35%, H=1 +65%; short batches have coarse timer resolution). All six paired aggregate batches for learned exceeded classical bound-only in each horizon. No production timing claim; repeat pinned runtime with monotonic high-resolution clock, randomized/interleaved batches, hardware and versions recorded, full deployment accounting. Training overhead would further burden learned option. No latency noninferiority margin or confirmatory inference.

## Disposition
REWORK acceleration hypothesis, CONTINUE research. H1/H3 broad claims remain unconfirmed; current incremental root-ordering result unfavorable. Do not select neural method merely because it beats an unoptimized oracle. Next test: increase action-space size and observation branching with realistic heterogeneous action effects and costs; freeze a matched optimized classical comparator, compare approximate learned proposals under explicit regret/safety budgets and amortization across many goals; separately test model misspecification and actual typed inverse/INTACT integration. No tuning on this inspected set, no confirmation or main merge. If matched controls show no incremental benefit, use classical planning and keep learned representations for contexts with unavailable/expensive exact model. GCG-H2/H4 unchanged. Official Colab reproduction remains separate; no new user-side evidence.
