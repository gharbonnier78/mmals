# G3.4c.5f.1b — Coupled knowledge allocation — 2026-12-16

Status DEVELOPMENT / CONTINUE WITH BOUNDED CLASSICAL CONTROL. No ML training, no G4, no claim promotion.

## Protocol
Seed 202612182. Five size/budget cases (N,B)=(8,2),(16,4),(32,8),(48,12),(16,8); six independently generated synthetic families per case and topology (singleton-only or singleton plus pair goals with ring and random edges). 60 instances, 300 scheduled method-instance evaluations: 264 completed, 36 exact enumerations skipped by combinatorial cap, no approximate method hit cap. 792 completed matched/inside/outside truth evaluations, plus toy diagnostic. 15,478,452 assertions (mostly repeated per-candidate/goal feasibility checks, not independent samples). Families generated separately per case/topology; cross-size comparisons descriptive, not nested or paired across sizes. Within instance all methods share identical data. One-period allocation only: select at most B refreshes, each charged once with heterogeneous objective cost. Each goal may release if its robust risk upper bound is below cap and nominal expected release loss is less than hold loss. Conditional independence of binary knowledge invalidity events is assumed; shared nodes create dependence across goal outcomes but expected costs additive. No audit, repeated drift, goal-level release coupling, observed feedback, or temporal learning. All refreshes have unit resource usage; different monetary costs. No fixed minimum release target; report release fraction and normalized loss relative to total hold loss. Outside truth deliberately exceeds constructed prior/efficacy intervals. Policy fixes nominal release decisions when independently recalculating truth costs and violations. Covered guard conditional on independence and parameter coverage; not a real-world guarantee.

## Classical methods
EXACT enumerate all subsets of size <=B if count <=30,000, otherwise explicitly skip. RANK static score based on incident bad-loss weights times nominal risk reduction minus refresh cost; evaluate ordered prefixes. GREEDY best single strictly improving marginal action. PAIR best single or pair strictly improving absolute loss (not gain per resource; can spend two units at once, not guaranteed better than GREEDY). BEAM8 retains eight best subsets per depth, explores even if intermediate costs worsen. All cache distinct evaluated subsets, report count and single V8 wall-clock time; not same units as prior DP state expansions. Ties deterministic. No optimized incremental scoring, MILP/CP-SAT, exact independent decomposition, or repeated controlled timing.

## Mechanism diagnostic
Two nodes with prior invalidity .4, refresh efficacy .95, cost .05 each; pair goal hold cost 1, bad loss 3, cap .1. One refresh does not satisfy cap; both give risk 1-.98^2=.0396 and normalized loss .2188 including both costs. GREEDY stays at hold loss 1; EXACT, RANK, PAIR, BEAM8 attain .2188. This is a deliberately constructed counterexample to single-step greedy, not an estimate of real-world prevalence or a reason to require ML.

## Results: coupled goals
| N/B | Method | nominal normalized loss | adverse in-box normalized loss | subsets scored | mean V8 ms |
|---|---|---|---|---|---|
| 16/4 | EXACT | .752497 | .767402 | 2517 | 63.5 |
| 16/4 | RANK | .817237 | .831283 | 5 | .33 |
| 16/4 | GREEDY | .755459 | .769628 | 59 | 1.33 |
| 16/4 | PAIR | .757186 | .773050 | 242 | 6.17 |
| 16/4 | BEAM8 | .752497 | .767402 | 300.83 | 8.67 |
| 48/12 | RANK | .819880 | .831674 | 13 | 1.33 |
| 48/12 | GREEDY | .751778 | .764498 | 511 | 35.67 |
| 48/12 | PAIR | .746956 | .760015 | 5712 | 401.17 |
| 48/12 | BEAM8 | .746004 | .759574 | 3590.83 | 253.67 |

At N16/B4 BEAM8 matches exact in all six coupled instances (nonnegative oracle gaps, zero mean); ~88.05% fewer subset scores. GREEDY +0.394% nominal mean loss with ~97.66% fewer scores. PAIR worse than GREEDY on this small sample; no monotonic improvement guarantee. N48/B12 BEAM8 nominal mean loss ~0.768% lower than GREEDY but ~7.03x subset scores; no exact optimality claim. Outside-box per-goal violations N48/B12 GREEDY 14.00%, BEAM8 13.29%, PAIR 13.76%, RANK 11.86%; covered adverse release fractions ~30.85%,31.68%,31.80%,26.23% respectively. All covered release decisions passed cap checks. Lower outside violation may be due to fewer releases; not unconditional safety. Independent singleton goals: GREEDY matches enumerated exact small cases; all sizes GREEDY/PAIR/BEAM8 mean losses coincide. Indeed with independent singleton goals and unit resource cost one can compute the exact per-node incremental savings and choose top B positive savings; exhaustive enumeration is an unnecessarily weak reference at scale.

## Stronger classical reference
This one-period coupled model can be formulated exactly as a binary quadratic objective with cardinality constraint: for each goal precompute nominal loss (min admissible release or hold) for each local refresh combination. Singleton terms linear, pair terms f00+(f10-f00)x_i+(f01-f00)x_j+(f11-f10-f01+f00)x_ix_j. Add refresh costs. Linearize y_ij=x_i*x_j by y<=x_i,y<=x_j,y>=x_i+x_j-1 and 0<=y<=1. This gives an exact MILP for the stated model, with optimality certificates or bounds, unlike enumeration at larger N. Independent singleton exact ranking by actual savings and MILP are necessary stronger controls before any learned comparison. No MILP execution in this increment. A structural classical reformulation may remove the apparent problem.

## Disposition
The experiment is a mechanism and benchmark validation, not a novel algorithm. Practical mapping to evidence refresh and verification allocation is conceptual only: a test provides information about system health and may discover a problem, whereas this pilot assumes refresh probabilistically reduces knowledge invalidity with no observed result. Distinguish testing/observation, evidence invalidation, physical mitigation, release decisions and shared common-cause risks in any realistic demonstration. See ../explain/GCG01_APPLICATION_NOVELTY_CHECK_FR.md. Stop expansion if no operational need or no credible research gap. Next: specify one credible applied decision, strong mathematical reference, and measurable incremental research question before any new learning run. H1–H4 remain unconfirmed.

## Artifacts
- coupled_allocation.mjs (1ef4f3d95ba008ebb8b3408378c3a8961e62bc13)
- coupled_allocation_results.json (150430f9b9631c8dea96bf80f559b9f5a1af5fb1)
- Figure: ../explain/g34c5f1b_coupled_allocation.svg
- Run: node coupled_allocation.mjs > rerun.json
