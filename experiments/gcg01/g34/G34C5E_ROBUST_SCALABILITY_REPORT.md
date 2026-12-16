# G3.4c.5e — Bounded robust scalability pilot — 2026-12-16

Status: DEVELOPMENT / CONTINUE TO CONVERGENCE, REWORK model-validity monitoring. No G4 opening, no hypothesis promotion, no merge.

## Protocol
Fresh seed 202612180, eight synthetic paired families; same four fixed uncertain parameters, action semantics and constructed uncertainty boxes as G3.4c.5d. Cases (H,B)=(4,6),(6,6),(8,6),(8,9),(12,6). Exact robust nominal-objective DP (H<=8 only), rolling horizon MPC3, uniform grids with 10/20/40 subdivisions. The grid rounds the nominal probability to nearest and interval endpoints outward; its DP uses the rounded guard. Live evaluation maintains the exact interval and independently checks admissibility. A separate hidden-mass recursion evaluates each policy in matched, adverse in-box and outside-box truth. No hidden truth supplied to decision policy. 192 family/case/policy records, 576 truth evaluations, 49,316 assertions (not independent observations). Exact oracle objective agreement in matched cases; pathwise budget, mass conservation, enclosure and covered cap checked. Date.now wall-clock root and total (planning plus all three evaluations) measured in one V8 execution, not controlled hardware or latency-per-decision measurement. Node CLI reproducible source; independent Node/CI rerun and repeated timing pending.

## Main results
H8 B9 (mean over eight paired families):
| Method | matched loss | adverse in-box loss | outside loss | covered cap violation per period | outside violation per period | memo states total | total ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| EXACT | 3.037606 | 3.307454 | 4.553575 | 0 | 28.5921% | 71331.5 | 308.25 |
| MPC3 | 3.109920 | 3.374995 | 4.499947 | 0 | 22.5919% | 1154.875 | 6.125 |
| GRID10 | 3.370738 | 3.588297 | 4.464995 | 0 | 15.5991% | 1842.5 | 12.75 |
| GRID20 | 3.244000 | 3.460958 | 4.471003 | 0 | 22.6568% | 4321.5 | 27.125 |
| GRID40 | 3.128988 | 3.381308 | 4.575182 | 0 | 28.4311% | 8891.625 | 50.5 |

MPC3 +2.38% matched loss and +2.04% adverse in-box loss vs exact; 98.38% fewer total memo entries. Exact H8 B6 15,513.75 entries vs MPC3 609.375, adverse loss 3.561155 vs 3.589016 (+0.78%). H12 B6 exact omitted by design; MPC3 in-box loss 5.751457 and GRID40 5.761951, without oracle optimality claim. All tested covered cases zero cap violations; outside-box violations persist. Coarse grid reduces release frequency, and lower outside violation does not establish unconditional protection. Grid refinement does not guarantee monotonically improved realized policy performance. No evidence for learned approximation, geometric superiority or TPUT. Small exploratory sample; no preregistered thresholds, independent review, resource profiling, timing replicates or statistical inference.

## Disposition
MPC3 is the strongest simple comparator in these pilot configurations; keep exact reference for tractable cases and GRID40 as alternative. Do not endlessly extend the meta-POMDP. Next G3.4c.5f (proposed): freeze comparison interface, independent reproduction of classical controls, then matched learned proposal/verification against exact/MPC3 with goal-conditioned features and an evidence-aware vs predictive-only ablation. Use a held-out family/goal/regime design, compare total costs incl training/fallback, separately record safety and out-of-set sensitivity. Model-validity monitoring remains a bounded parallel blocker, not license to claim safety under arbitrary shift. Upstream INTACT PushT smoke/training/evaluation and source fidelity still pending. TPUT routing extension deferred. GCG-H1–H4 remain unconfirmed.

## Reproducibility
- robust_scalability.mjs (source commit 26b0ed62d9852108ce7b10b82ade99305f84b9af)
- robust_scalability_results.json (results commit 05c4b680aa9a3db16b1e691849f687b37b718094)
- Run: node robust_scalability.mjs > rerun.json (timings differ). No client data.
