# G3.4c.2 — Costly evaluator and public-proxy control (2026-12-16)

Status DEVELOPMENT_COSTLY_EVALUATOR_SENSITIVITY. REWORK H1 / CONTINUE GCG-01. No claim promoted. Serialized JS function executed in V8 before commit. Node CLI and independent CI remain pending.

## Design and scope
New seed 202612170; 90 synthetic families (48 training, 21 validation, 21 shifted). Nested catalogues N=24,48,96 for evaluation; training N=6,12,24, H=2. Same binary health/quality model, binary test observations and heterogeneous repair actions as G3.4c.1. Exact belief, action costs and goal supplied to all. True action transition coefficients available only through the stipulated exact evaluator for ranking/verification; public descriptors are noisy clipped versions (uniform perturbation +/- .06 normal and +/- .14 shift). Shift also changes cost distributions: cannot separate noise shift from cost shift. Approximation strategies see identical public descriptors. Underlying evaluator is cheap analytical code; expensive backend is a hypothetical cost model, not an actual remote Digital Twin. Exact coefficients are stored in simulator for convenience; in a real stationary POMDP, retrieving them once per action or sharing cache across decisions may remove the assumed cost advantage. No independent simulator or latency measurement of expensive service.

Cache exact queries within each root plan by exact floating belief string and action ID. Count unique query, cache hit, branching updates, ranking and recursive Q work separately. Exact reference uses same child solver as prior study; root pruning checked against exhaustive root evaluation. Approximate strategies cap nonterminal exact root evaluations at k=2,4,8 with terminal actions evaluated separately and exact one-step continuation. COST ranks by immediate cost; LOOKAHEAD uses actual model one-step value for all feasible nonterminal candidates (cached root transitions reused in verification); PROXY computes analytical one-step value using public noisy descriptors, no exact queries for ranking; LEARNED uses action-wise 441-parameter tanh scorer trained on exact log1p Q labels using public descriptors only. No official INTACT/JEPA, typed inverse integration, learned history, or GO-ED-POMDP repository integration. Equal root caps do not imply equal computational cost. 1906 training labels, 18544 distinct-within-plan backend queries for labels, 3 seeds 95331/2/3, 24 nominal epochs. Measured local label generation 63 ms, three-model fit 7207 ms. 4300 assertions (not independent tests). Evaluation families now inspected; no confirmation.

## Quality and exact-query counts (H2,N96,k4)
| split | strategy | regret | optimum fraction | mean exact queries |
|---|---|---:|---:|---:|
| normal | EXACT | 0 | 1 | 991.43 |
| normal | COST | .011761 | .7619 | 193.67 |
| normal | LOOKAHEAD | .001032 | .9524 | 240.71 |
| normal | PROXY | .001032 | .9524 | 164.33 |
| normal | LEARNED | 0 | 1 | 174.63 |
| shift | EXACT | 0 | 1 | 2015.05 |
| shift | COST | .026538 | .4762 | 219.19 |
| shift | LOOKAHEAD | .001617 | .9524 | 243.38 |
| shift | PROXY | .011299 | .9048 | 152.67 |
| shift | LEARNED | .012877 | .7778 | 182.30 |

All learned quality/count results above average 3 seeds; other strategies deterministic. No significance inference; 21 families per split. Learned zero regret in normal sampled families, not guaranteed optimality; under joint shift learned regret ~14% higher than cheap analytical proxy and ~8x exact lookahead. Proxy uses fewer exact queries in both splits. No uniform dominance. Root regret only, not realized sequential safety.

## Timing, cost projection and amortization
Measured local H2 batch wall-clock includes ranking, local evaluator and planning with fresh cache, 42 families pooled, four interleaved rounds per size/method, learned seed 95331 only. Date.now coarse clock, unpinned V8/hardware/load. At N96,k4: exact 3.542 ms, cost .482 ms, exact lookahead .679 ms, analytical proxy .637 ms, learned 3.179 ms. Different from 3-seed table, use same one-seed query/quality records for projections. Project T_m(c)=T_local,m+c*Q_m for a uniform additional serial cost c in ms per unique backend request. Assumes no batching/parallelism/cross-decision caching; does not measure a remote service. At N96 learned saves 67.405 queries vs lookahead, pays 2.5 ms local overhead, so time-only crossover c≈.03709 ms/query; learned regret .004573 vs lookahead .001325, thus not equal quality. Vs PROXY learned adds 16.143 queries AND 2.542 ms local overhead; no nonnegative surcharge crossover in this measured-seed pooled comparison. Pooled learned regret .004573 vs proxy .006166, so speed dominance of proxy not uniform quality dominance. Normal and shifted family metrics above show qualitative reversal. At N24/48/96 learned has no projected time crossover vs proxy. At N96 learned may be faster than exact even at c=0 but is approximate; not a same-quality comparison. 

Illustrative amortization accounting: upfront cost = 7207 + 63 + 18544*c ms for all three model fits and label queries, not just one deployed seed; no storage/maintenance or re-training costs. If positive per-decision saving vs comparator, break-even ceiling upfront/saving. Otherwise no crossover. These are scenario calculations, not a measured amortization experiment or economic justification. Same-seed pooled quality differs, so break-even is computational only.
```json
[
  {
    "surcharge": 0,
    "upfrontMs": 7270,
    "lookaheadMs": 0.6785714285714286,
    "proxyMs": 0.6369047619047619,
    "learnedMs": 3.1785714285714284,
    "breakEvenVsLookahead": null,
    "breakEvenVsProxy": null
  },
  {
    "surcharge": 0.01,
    "upfrontMs": 7455.44,
    "lookaheadMs": 3.099047619047619,
    "proxyMs": 2.221904761904762,
    "learnedMs": 4.925,
    "breakEvenVsLookahead": null,
    "breakEvenVsProxy": null
  },
  {
    "surcharge": 0.1,
    "upfrontMs": 9124.4,
    "lookaheadMs": 24.883333333333333,
    "proxyMs": 16.486904761904764,
    "learnedMs": 20.642857142857142,
    "breakEvenVsLookahead": 2152,
    "breakEvenVsProxy": null
  },
  {
    "surcharge": 1,
    "upfrontMs": 25814,
    "lookaheadMs": 242.72619047619045,
    "proxyMs": 159.13690476190476,
    "learnedMs": 177.82142857142856,
    "breakEvenVsLookahead": 398,
    "breakEvenVsProxy": null
  },
  {
    "surcharge": 10,
    "upfrontMs": 192710,
    "lookaheadMs": 2421.154761904762,
    "proxyMs": 1585.6369047619048,
    "learnedMs": 1749.6071428571427,
    "breakEvenVsLookahead": 287,
    "breakEvenVsProxy": null
  }
]
```

## Next gate
REWORK H1: expensive evaluation alone does not justify learning when an analytical surrogate is available. Preserve normal-regime favorable quality and shifted adverse comparison. G3.4c.3 next: independently generate true system and assumed planning model, compare matched exact-assumed-model, cheap analytical proxy, learned from actual observations, and guarded hybrid; explicitly measure actual expected loss, calibration, unsafe GO conditional and unconditional, abstention and model error, with no privileged true-state or true-coefficient features. Distinguish model learning from action ranking, and avoid giving learned method extra information without matched data controls. Include misspecification of transition/observation/cost parameters, independent evaluator, quality-cost frontier and robust baseline. Real expensive simulator evaluation, optimized vectorized inference, horizon/action branching and cross-decision cache still pending. No new GPU evidence. GCG-H1–H4 remain unconfirmed; G4 not opened; no main merge.
