# G3.4c.5d — Interval-guarded Knowledge Meta-POMDP (2026-12-16)

Status DEVELOPMENT_ROBUST_META_POMDP. Executed serialized JavaScript in V8 before commit. No confirmatory claim. Node CLI and independent CI pending. Actual INTACT, MMALS-TPUT and inner GO-ED-POMDP integration pending.

## Model and information contract
Seed 202612179; 36 fresh synthetic base families, each evaluated with same assumed model and uncertainty box against three fixed true parameter vectors: matched, inside (adverse but within box), outside (hazard higher and observation quality/refresh efficacy lower than box). Paired across all three regimes, budgets3/6/9, five policies, H6, 1620 family-budget-regime-policy evaluations. Reduced horizon from prior H8 pilot; no numerical comparison across pilots. Four uncertain coefficients: hazard lambda, audit sensitivity s, specificity t, refresh efficacy e. Constructed widths .055/.07/.07/.07 respectively, clipped to legal ranges; these are assumed sets, NOT estimated confidence regions. Known initial belief and conditional losses, harm risks, costs, budget and model structure. Validity binary; invalid state absorbing unless refreshed. REFRESH probabilistically repairs invalid knowledge with probability e and preserves valid state; no success feedback, then deploys in same period and drift applies before next period. KEEP deploys directly; HOLD does not deploy; AUDIT buys binary signal before selecting a non-audit action in same period. At most one audit per period. Costs and budget accounting as earlier meta-POMDP. Fixed true coefficients per trajectory; no change during trajectory, no learning of coefficients, no monitoring of set validity.

## Interval feasibility and nominal objective
Belief state (h,b,p,[l,u],canAudit), p nominal and interval encloses true posterior conditional on same observed history. Drift maps p to p+(1-p)*lambda; monotone in p and lambda. Refresh maps p to p*(1-e), monotone increasing in p and decreasing in e. Positive audit posterior p*s/(p*s+(1-p)*(1-t)) increasing in p,s,t. Negative posterior p*(1-s)/(p*(1-s)+(1-p)*t) increasing in p and decreasing in s,t. Endpoint evaluations therefore enclose all parameter choices in box. Repeated dependence ignored; interval may include unattainable combinations. Refresh risk checked after repair but before next-period drift. KEEP risk upper bound = goodRisk+(badRisk-goodRisk)*u; REFRESH uses post-refresh upper. If true parameters remain in set and initial prior, conditional loss/risk structure and observations obey model, induction gives true posterior enclosure, hence hard cap satisfied on every reachable release history in exact arithmetic. Floating tolerance in implementation; no formally verified numerical certificate. This is nominal expected-loss dynamic programming with robust admissibility, NOT worst-case expected-loss minimax or Bayes-adaptive optimization. No statistical coverage probability for constructed boxes.

Comparators NOMINAL (point guard), MARGIN (subtract .06 from cap floored at zero), ROBUST (interval guard), ROBUST_NO_AUDIT, ROBUST_MPC3 (receding horizon three). Same known information and resource caps, except no-audit action restriction. Independent evaluator propagates true unnormalized hidden masses under assumed policy; no truth access by decision rules. Check pathwise budget, terminal mass and period accounting, conditional enclosure and release constraints in covered regimes; nominal objective agreement for all full-horizon policies, singleton-box reduction to nominal at horizon3. 66544 assertions, not independent samples. No timing. Memo counts include accumulated entries across the three scenario evaluations for a given family/budget/mode; comparison of counts is not benchmarked speed.

## Results
Expected cumulative loss over six periods. Violation is expected count of release decisions with actual conditional harm probability exceeding cap divided by six (per-period rate); distinct from unconditional harm count or conditional harm probability given release.
| regime | B | mode | cost | cap violation per period | GO count | HOLD count | mean memo states |
|---|---:|---|---:|---:|---:|---:|---:|
| matched | 3 | NOMINAL | 2.675960 | 0.0000000 | 3.0533 | 2.9467 | 482.9 |
| matched | 3 | MARGIN | 3.168871 | 0.0000000 | 1.5878 | 4.4122 | 477.3 |
| matched | 3 | ROBUST | 2.863190 | 0.0000000 | 2.4127 | 3.5873 | 481.6 |
| matched | 3 | ROBUST_NO_AUDIT | 3.053303 | 0.0000000 | 2.2500 | 3.7500 | 19.6 |
| matched | 3 | ROBUST_MPC3 | 2.928547 | 0.0000000 | 2.3035 | 3.6965 | 159.1 |
| matched | 6 | NOMINAL | 2.305089 | 0.0000000 | 4.0425 | 1.9575 | 2969.9 |
| matched | 6 | MARGIN | 2.883872 | 0.0000000 | 2.4118 | 3.5882 | 2267.8 |
| matched | 6 | ROBUST | 2.446609 | 0.0000000 | 3.5234 | 2.4766 | 2811.9 |
| matched | 6 | ROBUST_NO_AUDIT | 2.712290 | 0.0000000 | 3.2222 | 2.7778 | 37.6 |
| matched | 6 | ROBUST_MPC3 | 2.461598 | 0.0000000 | 3.4590 | 2.5410 | 395.3 |
| matched | 9 | NOMINAL | 2.115025 | 0.0000000 | 4.5172 | 1.4828 | 8918.5 |
| matched | 9 | MARGIN | 2.748622 | 0.0000000 | 2.8362 | 3.1638 | 5985.6 |
| matched | 9 | ROBUST | 2.229030 | 0.0000000 | 4.1022 | 1.8978 | 8156.5 |
| matched | 9 | ROBUST_NO_AUDIT | 2.539380 | 0.0000000 | 3.7778 | 2.2222 | 51.4 |
| matched | 9 | ROBUST_MPC3 | 2.264320 | 0.0000000 | 3.9830 | 2.0170 | 662.8 |
| inside | 3 | NOMINAL | 2.862992 | 0.0802884 | 2.9648 | 3.0352 | 482.9 |
| inside | 3 | MARGIN | 3.272144 | 0.0000000 | 1.5152 | 4.4848 | 477.3 |
| inside | 3 | ROBUST | 3.004213 | 0.0000000 | 2.3170 | 3.6830 | 481.6 |
| inside | 3 | ROBUST_NO_AUDIT | 3.138004 | 0.0000000 | 2.2500 | 3.7500 | 19.6 |
| inside | 3 | ROBUST_MPC3 | 3.053437 | 0.0000000 | 2.2279 | 3.7721 | 159.1 |
| inside | 6 | NOMINAL | 2.543817 | 0.0635259 | 3.9076 | 2.0924 | 2969.9 |
| inside | 6 | MARGIN | 3.032123 | 0.0000000 | 2.3150 | 3.6850 | 2267.8 |
| inside | 6 | ROBUST | 2.646226 | 0.0000000 | 3.3822 | 2.6178 | 2811.9 |
| inside | 6 | ROBUST_NO_AUDIT | 2.826675 | 0.0000000 | 3.2222 | 2.7778 | 37.6 |
| inside | 6 | ROBUST_MPC3 | 2.665319 | 0.0000000 | 3.3055 | 2.6945 | 395.3 |
| inside | 9 | NOMINAL | 2.355037 | 0.0493439 | 4.4152 | 1.5848 | 8918.5 |
| inside | 9 | MARGIN | 2.897322 | 0.0000000 | 2.7692 | 3.2308 | 5985.6 |
| inside | 9 | ROBUST | 2.435965 | 0.0000000 | 3.9871 | 2.0129 | 8156.5 |
| inside | 9 | ROBUST_NO_AUDIT | 2.662834 | 0.0000000 | 3.7778 | 2.2222 | 51.4 |
| inside | 9 | ROBUST_MPC3 | 2.471773 | 0.0000000 | 3.8589 | 2.1411 | 662.8 |
| outside | 3 | NOMINAL | 3.528097 | 0.2465300 | 2.7375 | 3.2625 | 482.9 |
| outside | 3 | MARGIN | 3.652198 | 0.0740764 | 1.3541 | 4.6459 | 477.3 |
| outside | 3 | ROBUST | 3.523461 | 0.1459873 | 2.0867 | 3.9133 | 481.6 |
| outside | 3 | ROBUST_NO_AUDIT | 3.554818 | 0.1203704 | 2.2500 | 3.7500 | 19.6 |
| outside | 3 | ROBUST_MPC3 | 3.524091 | 0.1395029 | 2.0464 | 3.9536 | 159.1 |
| outside | 6 | NOMINAL | 3.489251 | 0.2976068 | 3.5771 | 2.4229 | 2969.9 |
| outside | 6 | MARGIN | 3.627635 | 0.1012053 | 2.0783 | 3.9217 | 2267.8 |
| outside | 6 | ROBUST | 3.442689 | 0.2036095 | 3.0483 | 2.9517 | 2811.9 |
| outside | 6 | ROBUST_NO_AUDIT | 3.427880 | 0.1666667 | 3.2222 | 2.7778 | 37.6 |
| outside | 6 | ROBUST_MPC3 | 3.458081 | 0.1928852 | 2.9410 | 3.0590 | 395.3 |
| outside | 9 | NOMINAL | 3.420673 | 0.3227995 | 4.1425 | 1.8575 | 8918.5 |
| outside | 9 | MARGIN | 3.573999 | 0.1127516 | 2.5634 | 3.4366 | 5985.6 |
| outside | 9 | ROBUST | 3.363191 | 0.2439185 | 3.6800 | 2.3200 | 8156.5 |
| outside | 9 | ROBUST_NO_AUDIT | 3.367740 | 0.1898148 | 3.7778 | 2.2222 | 51.4 |
| outside | 9 | ROBUST_MPC3 | 3.381862 | 0.2348720 | 3.5254 | 2.4746 | 662.8 |

B6 matched nominal 2.305089, robust 2.446609 (+6.14%), fixed margin 2.883872 (+25.11% vs nominal). Inside nominal loss 2.543817 and 6.3526% cap violation, robust 2.646226 and 0 violation (+4.03% loss), margin 3.032123 and 0 violation. Robust costs ~12.73% less than margin in inside regime, and releases more often (3.382 vs 2.315 out of six periods). Conditional harm among releases inside: nominal .061484, robust .053220, margin .053887. All covered robust cases zero true cap violations as implied by model assumptions. Zero observed violation does not mean zero harm. Outside B6 nominal 29.76%, robust 20.36%, margin 10.12% per-period violations: interval method is NOT safe outside coverage and does not dominate margin in such regime. No guarantee for unknown structural errors. Outside robust violations increase from 14.60% at B3 to 24.39% at B9 while cost falls: more resources enable exposure, not a causal universal claim. Matched robust MPC3 loss 2.461598 vs robust exact 2.446609 (+0.61%), mean memo states395.3 vs2811.9 (~85.94% fewer); inside loss 2.665319 vs2.646226 (+0.72%), both zero violations. This supports an optimized classical approximation comparator before learned approximation. Audit-enabled robust lower loss than robust no-audit in covered regimes; not a universal value of information theorem. Results descriptive only, all development families inspected.

## Disposition
CONTINUE / REWORK validity monitoring. Conditional mathematical feasibility established for bounded abstract model, not an unconditional real-world safety certificate. Next G3.4c.5e: bounded scalability study with exact robust DP, receding horizon, optimized belief-grid approximation with conservative guard, explicitly measured runtime on reproducible environment, error/constraint checks and resource budgets. Only then add learned approximation against these strong baselines. Need statistically grounded uncertainty sets, out-of-set monitoring, imperfect model structures, actual inner GO-ED-POMDP composition, reference datasets and independent CI; official INTACT and TPUT integration pending. GCG-H1–H4 remain unconfirmed, G4 not opened, no main merge.
