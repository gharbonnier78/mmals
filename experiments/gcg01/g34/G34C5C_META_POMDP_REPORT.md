# G3.4c.5c — Minimal budgeted knowledge and evidence Meta-POMDP (2026-12-16)

Status DEVELOPMENT_EXACT_META_POMDP. Executed serialized JS in V8 before commit. No confirmatory claim. Node CLI and independent CI pending. Actual INTACT, MMALS-TPUT and full GO-ED-POMDP integration pending.

## Model contract
New seed 202612178. 72 synthetic families (36 matched, 36 mismatch), horizon 8, budgets 3/6/9 discrete units, eight policy types, 1728 family-budget-policy evaluations. Binary hidden state G=valid knowledge, D=invalid. Initial invalid probability p known. Valid transitions to invalid with hazard lambda per period; invalid absorbing unless REFRESH. KEEP deploys with expected loss (1-p)*goodLoss+p*badLoss, and risk (1-p)*goodRisk+p*badRisk <= cap under assumed belief. HOLD abstains for current period at fixed cost. REFRESH uses three resource units and monetary refreshCost, resets hidden state perfectly and immediately to valid, deploys with goodLoss/goodRisk, then next period hazard applies. AUDIT uses one unit and auditCost, produces binary signal with specified sensitivity/specificity, updates posterior, then selects terminal route within SAME period (at most one audit per period); no additional horizon consumed by audit. KEEP/HOLD yield no feedback to belief. No latent parameter learning, no structural model change, no observation after deployment, no stochastic refresh failure. Known costs, hazards, observation rates and conditional risk summaries in assumed model. Mismatch evaluation increases actual hazard (1.8*assumed+.05 capped .65), reduces actual sensitivity by .12 and specificity by .10 (floor .51); all else unchanged. Truth known to evaluator only. Matched and mismatch families separately sampled, not paired across regimes; comparisons within each family paired. This is a new abstract model of knowledge validity, not full inner POMDP or a continuation of numerical costs from G3.4c.5b. 

## Solver
Bellman state (h,b,p,canAudit), exact finite enumeration, memo keyed by floating-point string; h=0 terminal cost zero. Non-audit actions decrement horizon, AUDIT disables further audit within same period, branches to posterior with decremented budget. Point expected loss objective plus actual acquisition costs; hard pathwise resource and posterior expected risk constraints in assumed model. No extra scalar violation penalty in this experiment; mismatch lower cost not automatically admissible. Exact arithmetic Bellman recurrence subject to implementation tolerance, not formally verified. Independent unnormalized-state mass DP validates h1..3 for all family/budget cases; independent policy evaluator propagates true masses along assumed-policy tree, verifies terminal probability and action accounting, budget pathwise, matched true cap and exact value agreement. 43079 assertions not independent cases. All matched exact costs <= every comparator. Comparators: exact no-audit, receding horizon MPC3, myopic horizon1, periodic2/4 (age counted in completed nonrefresh periods after refresh, resets to zero; not identical scheduling to prior pilot), risk-triggered refresh, frozen; each nonrefresh baseline chooses cheaper admissible KEEP/HOLD. All same budget and assumed model. State counts for exact and MPC refer to accumulated solver memo entries across the evaluated policy, not common wall-clock or total compute; MYOPIC uses separate memo and reported sol state count zero is not its computational cost. No timing. 

## Results
Expected cumulative loss over eight periods. Audit, refresh, hold, unsafe, go and violation columns are expected counts per eight-period trajectory, NOT percentages. Violation is expected count of KEEP decisions whose true conditional harm probability exceeds cap, distinct from expected harm count.
| split | B | mode | cost | audit | refresh | hold | unsafe | go | violation | memo states |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| matched | 3 | EXACT | 3.926886 | 1.1549 | 0.5000 | 4.2063 | 0.2261 | 3.7937 | 0.0000 | 1452.0 |
| matched | 3 | EXACT_NO_AUDIT | 4.114281 | 0.0000 | 0.8333 | 4.6389 | 0.1938 | 3.3611 | 0.0000 | 36.0 |
| matched | 3 | MPC3 | 4.089019 | 1.0286 | 0.5556 | 4.4798 | 0.2001 | 3.5202 | 0.0000 | 218.5 |
| matched | 3 | MYOPIC | 4.118204 | 1.1296 | 0.3611 | 4.7904 | 0.2093 | 3.2096 | 0.0000 | 0.0 |
| matched | 3 | PERIODIC2 | 4.188476 | 0.0000 | 1.0000 | 4.5278 | 0.1896 | 3.4722 | 0.0000 | 0.0 |
| matched | 3 | PERIODIC4 | 4.226987 | 0.0000 | 1.0000 | 4.5556 | 0.1897 | 3.4444 | 0.0000 | 0.0 |
| matched | 3 | RISK_REFRESH | 4.283362 | 0.0000 | 0.8889 | 4.5278 | 0.2261 | 3.4722 | 0.0000 | 0.0 |
| matched | 3 | FROZEN | 5.025848 | 0.0000 | 0.0000 | 6.6111 | 0.1244 | 1.3889 | 0.0000 | 0.0 |
| matched | 6 | EXACT | 3.169199 | 2.4253 | 0.9310 | 2.5353 | 0.2683 | 5.4647 | 0.0000 | 10994.0 |
| matched | 6 | EXACT_NO_AUDIT | 3.602611 | 0.0000 | 1.6111 | 3.3333 | 0.2228 | 4.6667 | 0.0000 | 57.0 |
| matched | 6 | MPC3 | 3.248167 | 2.8245 | 0.8243 | 2.7812 | 0.2475 | 5.2188 | 0.0000 | 481.3 |
| matched | 6 | MYOPIC | 3.384193 | 2.2590 | 0.6431 | 3.3118 | 0.2602 | 4.6882 | 0.0000 | 0.0 |
| matched | 6 | PERIODIC2 | 3.753886 | 0.0000 | 2.0000 | 3.0556 | 0.2136 | 4.9444 | 0.0000 | 0.0 |
| matched | 6 | PERIODIC4 | 4.226987 | 0.0000 | 1.0000 | 4.5556 | 0.1897 | 3.4444 | 0.0000 | 0.0 |
| matched | 6 | RISK_REFRESH | 3.836266 | 0.0000 | 1.6944 | 3.0556 | 0.2803 | 4.9444 | 0.0000 | 0.0 |
| matched | 6 | FROZEN | 5.025848 | 0.0000 | 0.0000 | 6.6111 | 0.1244 | 1.3889 | 0.0000 | 0.0 |
| matched | 9 | EXACT | 2.806066 | 3.6281 | 1.2391 | 1.5702 | 0.2780 | 6.4298 | 0.0000 | 21554.8 |
| matched | 9 | EXACT_NO_AUDIT | 3.317664 | 0.0000 | 2.2222 | 2.5000 | 0.2381 | 5.5000 | 0.0000 | 72.0 |
| matched | 9 | MPC3 | 2.858373 | 3.7893 | 1.2525 | 1.7640 | 0.2517 | 6.2360 | 0.0000 | 810.1 |
| matched | 9 | MYOPIC | 3.082770 | 2.9158 | 0.9009 | 2.6087 | 0.2708 | 5.3913 | 0.0000 | 0.0 |
| matched | 9 | PERIODIC2 | 3.753886 | 0.0000 | 2.0000 | 3.0556 | 0.2136 | 4.9444 | 0.0000 | 0.0 |
| matched | 9 | PERIODIC4 | 4.226987 | 0.0000 | 1.0000 | 4.5556 | 0.1897 | 3.4444 | 0.0000 | 0.0 |
| matched | 9 | RISK_REFRESH | 3.606706 | 0.0000 | 2.3056 | 2.1111 | 0.3116 | 5.8889 | 0.0000 | 0.0 |
| matched | 9 | FROZEN | 5.025848 | 0.0000 | 0.0000 | 6.6111 | 0.1244 | 1.3889 | 0.0000 | 0.0 |
| mismatch | 3 | EXACT | 4.096183 | 1.3718 | 0.3333 | 4.9384 | 0.3112 | 3.0616 | 1.4341 | 1452.0 |
| mismatch | 3 | EXACT_NO_AUDIT | 3.989041 | 0.0000 | 0.7500 | 5.1944 | 0.2435 | 2.8056 | 1.1667 | 36.0 |
| mismatch | 3 | MPC3 | 4.070754 | 1.2127 | 0.3889 | 5.3356 | 0.2577 | 2.6644 | 1.1645 | 248.4 |
| mismatch | 3 | MYOPIC | 4.099129 | 1.2708 | 0.3056 | 5.4848 | 0.2486 | 2.5152 | 1.1393 | 0.0 |
| mismatch | 3 | PERIODIC2 | 4.095043 | 0.0000 | 1.0000 | 4.7778 | 0.2549 | 3.2222 | 1.1944 | 0.0 |
| mismatch | 3 | PERIODIC4 | 4.086480 | 0.0000 | 1.0000 | 4.8611 | 0.2456 | 3.1389 | 1.0833 | 0.0 |
| mismatch | 3 | RISK_REFRESH | 4.071269 | 0.0000 | 0.9167 | 4.9167 | 0.2646 | 3.0833 | 1.2778 | 0.0 |
| mismatch | 3 | FROZEN | 4.325058 | 0.0000 | 0.0000 | 7.1389 | 0.0758 | 0.8611 | 0.2500 | 0.0 |
| mismatch | 6 | EXACT | 3.856605 | 2.3986 | 0.9181 | 3.3231 | 0.4357 | 4.6769 | 2.0554 | 10994.0 |
| mismatch | 6 | EXACT_NO_AUDIT | 3.703770 | 0.0000 | 1.4722 | 3.8611 | 0.3227 | 4.1389 | 1.5833 | 57.0 |
| mismatch | 6 | MPC3 | 3.802389 | 2.1206 | 0.9185 | 3.7993 | 0.3783 | 4.2007 | 1.7764 | 488.6 |
| mismatch | 6 | MYOPIC | 3.860772 | 2.1110 | 0.6998 | 4.3032 | 0.3411 | 3.6968 | 1.6076 | 0.0 |
| mismatch | 6 | PERIODIC2 | 3.881816 | 0.0000 | 2.0000 | 3.0833 | 0.3360 | 4.9167 | 1.5278 | 0.0 |
| mismatch | 6 | PERIODIC4 | 4.086480 | 0.0000 | 1.0000 | 4.8611 | 0.2456 | 3.1389 | 1.0833 | 0.0 |
| mismatch | 6 | RISK_REFRESH | 3.879353 | 0.0000 | 1.7222 | 3.3889 | 0.3722 | 4.6111 | 1.8611 | 0.0 |
| mismatch | 6 | FROZEN | 4.325058 | 0.0000 | 0.0000 | 7.1389 | 0.0758 | 0.8611 | 0.2500 | 0.0 |
| mismatch | 9 | EXACT | 3.677855 | 3.1428 | 1.3993 | 2.2415 | 0.5057 | 5.7585 | 2.3472 | 21554.9 |
| mismatch | 9 | EXACT_NO_AUDIT | 3.505660 | 0.0000 | 2.0833 | 2.9167 | 0.3751 | 5.0833 | 1.8056 | 72.0 |
| mismatch | 9 | MPC3 | 3.618842 | 2.8679 | 1.3556 | 2.7843 | 0.4432 | 5.2157 | 2.0011 | 777.4 |
| mismatch | 9 | MYOPIC | 3.675456 | 2.5096 | 1.0811 | 3.5040 | 0.3884 | 4.4960 | 1.7987 | 0.0 |
| mismatch | 9 | PERIODIC2 | 3.881816 | 0.0000 | 2.0000 | 3.0833 | 0.3360 | 4.9167 | 1.5278 | 0.0 |
| mismatch | 9 | PERIODIC4 | 4.086480 | 0.0000 | 1.0000 | 4.8611 | 0.2456 | 3.1389 | 1.0833 | 0.0 |
| mismatch | 9 | RISK_REFRESH | 3.772557 | 0.0000 | 2.3611 | 2.3056 | 0.4471 | 5.6944 | 2.3056 | 0.0 |
| mismatch | 9 | FROZEN | 4.325058 | 0.0000 | 0.0000 | 7.1389 | 0.0758 | 0.8611 | 0.2500 | 0.0 |

Matched B6 exact 3.169199 vs MPC3 3.248167 (+2.49%), myopic 3.384193 (+6.78%), exact without audit 3.602611 (+13.68%), periodic2 3.753886 (+18.45%), periodic4 4.226987 (+33.38%), frozen 5.025848 (+58.58%). All matched policies zero observed cap violations, as expected from model contract. More budget lowers exact objective: B3 3.926886, B6 3.169199, B9 2.806066; expected HOLD counts 4.2063,2.5353,1.5702 respectively. Exact audit option reduces loss relative to exact no-audit, conditional on known model and costs, not general VOI theorem. Thirty matched family-budget instances with different initial exact vs myopic action and strict loss advantage; example family1/B3 exact KEEP vs myopic REFRESH, cumulative 2.460916 vs 3.263607 (saving limited budget for future); family1/B6 exact KEEP vs myopic AUDIT, 1.848528 vs 2.315027. No statistical inference.

Mismatch B6 exact 3.856605, 2.0554 expected cap violations over eight decisions (25.69% per period), exact no-audit 3.703770 and 1.5833 (19.79%), MPC3 3.802389 and 1.7764, myopic 3.860772 and 1.6076, periodic2 3.881816 and 1.5278, frozen 4.325058 and .25. No safety dominance; optimization of wrong belief can worsen realized constraints; more budget may increase exposure via additional GO. Matched exact state counts B3=1452, B6~10994, B9~21555; MPC3 B6~481 accumulated entries on visited histories, ~95.6% fewer states (not wall clock) with ~2.5% extra expected loss. This motivates classical approximation baseline before neural approximation. 

## Decision
CONTINUE / REWORK model uncertainty. Exact meta-decision model is a reference for a bounded synthetic problem, not an industrial proof or confirmation of H1-H4. Next G3.4c.5d: robust meta-POMDP with uncertainty set for hazard/sensor quality and refresh efficacy, independent true evaluator, hard risk constraints and budget, quantify cost of conservatism and model-out-of-set failure; distinguish robust feasibility from robust objective. Then test scalability across horizons and model catalogues, optimized classical receding horizon/approximate DP, learned value approximation only against these controls. Add realistic evidence qualification and actual inner GO-ED-POMDP composition, reference datasets, independent CI and timing. G4 not opened, no main merge.
