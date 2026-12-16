# G3.4c.5f.1a — Classical limits: horizon and budget — 2026-12-16

Status DEVELOPMENT / CONTINUE BOUNDED CLASSICAL DIAGNOSTICS. No learned training, no G4, no claim promotion.

## Design
Seed 202612181; six fresh paired synthetic families with same binary knowledge-validity state, four actions, fixed parameter uncertainty box and robust admissibility as G3.4c.5e. Cases (H,B)=(8,6),(16,6),(32,6),(64,6),(16,3),(16,12). Six methods EXACT, MPC1/3/5/7, GRID20. 216 family-case-method attempts; 165 completed, 51 capped, 495 completed truth evaluations (matched, adverse within box, outside). 139161 assertions including partial runs, not independent samples. Cap 30000 expanded nonterminal cache-miss states per family/case/method across root planning and all three evaluation trees; fixed cap is a development resource control, not a practical deadline or memory bound. No fallback on cap; discard incomplete outcome metrics. Record all capped attempts and paired comparisons on common completed families. Exact posterior interval maintained in evaluation, grid rounds interval outward in planning. Same nominal expected loss objective with robust guard, not minimax. Single V8 execution, Date.now coarse timings, no independent Node/CI or repeated timing.

## Results
Budget 6: completed out of six families.
| Mode | H8 | H16 | H32 | H64 |
|---|---:|---:|---:|---:|
| EXACT | 6 | 0 | 0 | 0 |
| MPC1 | 6 | 6 | 6 | 6 |
| MPC3 | 6 | 6 | 6 | 6 |
| MPC5 | 6 | 6 | 5 | 5 |
| MPC7 | 6 | 4 | 3 | 0 |
| GRID20 | 6 | 6 | 6 | 2 |

Mean expanded states (all attempts, including censored): MPC3 597, 1355, 2772, 5593; EXACT 14379, 30000, 30000, 30000. MPC3 covered adverse per-period loss .487243, .534788, .558560, .570447; release fractions .363736, .181868, .090934, .045467. MPC1 covered loss .506622, .543842, .563087, .572710; MPC1 is a meaningful strong control. H8 exact covered loss .486731, MPC3 +0.105%; H16 B3 exact .555960 vs MPC3 .556669 (+0.127%). H16 B6 MPC5 .534490 vs MPC3 .534788 (all six); H32/H64 MPC5 comparison must use paired completed subset (n=5, per-period differences -0.000178/-0.000089), not raw means. H16 B12 MPC5 completes only two, MPC7/exact none, MPC3 six; MPC3 covered loss .497347 vs MPC1 .514646 and GRID20 .513676. No exact reference at H>=16 B>=6; cannot infer approximation regret there. Mean total V8 time MPC3 H8/H16/H32/H64 B6 2.83/7/12.33/23 ms, includes exhaustive truth evaluation, not per-decision latency.

All completed covered releases satisfy cap (checked). Outside box H16 B12 MPC3 15.10% violations per period, MPC1 11.49%, GRID20 8.88%; differing release fractions .319/.222/.250 in covered regime. No unconditional safety, no superiority inferred from lower violation alone. H64 B6 release only 4.55% for MPC3, hence long horizon largely HOLD after finite budget consumption; decline in per-period violations/loss differences does not establish improved intelligence. Fixed budget / increasing horizon is resource dilution as well as planning complexity. No evidence that ML necessary. No inference beyond six synthetic families and these controls.

## Scope decision
First axis completed as development. Exact search hits chosen cap, but short-horizon classical methods remain tractable and competitive. Do not select neural architecture on this evidence. Next G3.4c.5f.1b: separate action-space or multiple knowledge objects scaling from horizon, with meaningful coupled/shared-budget decisions and simple decomposed/greedy/beam/MPC references; include budget proportional to horizon as sensitivity and explicit release/goal success constraints to avoid trivial HOLD. Define bounded experiments and do not inflate complexity merely to favor ML. If no useful decision difficulty found, record negative result and narrow/stop ML comparison; otherwise freeze 5f.2 protocol before new held-out evaluation. Independent rerun, timings and source-fidelity INTACT pending; TPUT deferred.

## Artifacts
- classical_limits.mjs (3164c1ba23eff93318f078c36d8ca13d76cd8138)
- classical_limits_results.json (315f72588433020aef5b8f687a67eaa4bbfe70ff)
- Run: node classical_limits.mjs > rerun.json
- Figure: ../explain/g34c5f1a_classical_limits.svg

FR: regarder davantage devant soi coûte plus cher mais n'améliore pas forcément les décisions. Le calcul complet atteint notre plafond, tandis que regarder une ou trois périodes suffit dans ces petits mondes. Attention : attendre presque tout le temps lorsque le budget est épuisé rend le problème artificiellement facile. Il faut donc tester des décisions plus riches, pas conclure que l'IA apprenante est nécessaire.
