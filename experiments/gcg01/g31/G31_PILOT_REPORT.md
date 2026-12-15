# G3.1 first CPU baseline pilot — 2026-12-16

Status: DEVELOPMENT_PILOT_ONLY. G1 bounded related-work review complete for development, publication-grade review pending. No new confirmatory claim. GCG-H1–H4 remain NONE/UNTESTED as new empirical claims.

## Reproduction
```sh
node experiments/gcg01/s0/s03_oracle.mjs --corpus > /tmp/gcg01_corpus.json
node experiments/gcg01/g31/baseline_pilot.mjs /tmp/gcg01_corpus.json > /tmp/gcg01_baseline.json
```
Executed same corpus and pilot function in V8 before commit. Node CLI/CI not independently run. Full stdout includes weights and training normalization; committed results omit weights to reduce size; deterministic seeds permit regeneration. No latency measurement or GPU needed. 606 parameters each, one tanh hidden layer width 24, 18 inputs, six scores; three fixed training seeds, 100 epochs, Adam 0.003, batch 32, no tuning/early stopping. B1 pads four belief coordinates with zeros so nominal parameter count equal, effective capacity may differ. Training standardization fit on train only. B3 uses log1p admissible Q targets; B1/B2 use oracle action cross entropy, so B3 receives richer supervision, not a pure architectural ablation. All share risk, goal, model parameter and horizon inputs; no true sampled state, family ID, context label or oracle values as inputs. Mask deterministically computed from public model/goal/risk/horizon, verified against admissible Q maps. Pooled rows excluded: 960 train / 240 validation / 240 challenge (120/30/30 disjoint families). Challenge already inspected during S0.3; no untouched confirmatory split. Family averaging, seeds summarized separately; no formal hypothesis tests.

## Results (mean over three training seeds; B0 deterministic)
| Model | Validation regret | Challenge regret | Challenge optimal action | Raw inadmissible on challenge |
|---|---:|---:|---:|---:|
| B0 terminal heuristic | 0.091381 | 0.256691 | 57.92% | 6.67% |
| B1 risk-only imitation | 0.052817 | 0.084403 | 63.33% | 1.94% |
| B2 full-belief imitation | 0.032582 | 0.067357 | 72.50% | 2.64% |
| B3 full-belief Q regression | 0.020543 | 0.027782 | 76.94% | 12.92% |

Regret = Q*(selected root action) - V*(root), after deterministic masking, assuming optimal continuation. This is not realized multi-step policy regret, not calibration, and not unsafe-GO rate. Root mask only removes model-inadmissible actions, not true-state unsafe decisions. B2 improves mean regret vs B1 by 20.2% on challenge, in all three seeds; near-zero train regret indicates substantial generalization gap. B3 lowers challenge regret further but receives richer Q supervision and proposes more raw inadmissible actions; training masks its regression loss but leaves inadmissible scores unconstrained. Do not interpret raw comparison as a fair safety ranking or B3 as an established winner. B2/B3 both include oracle action in top-2 feasible proposals in ~90.42% of challenge rows; top-k is not a real verifier result and B0 top-k not meaningful for terminal-only baseline. Absolute regret in synthetic loss units. No external validity, no proof of learned latent geometry, no INTACT or JEPA training. All three seeds share the same family split; seeds are not independent environment replications.

## Decision and next increment
CONTINUE exploratory, no architecture selection. Add matched value-supervision risk-only counterpart B3a; quantify per-family paired effects and sensitivity to novel costs/goals with a new development family seed; evaluate full closed-loop rollout with model-derived beliefs and guard, actual unsafe GO, total acquisition/intervention loss and latency including mask and fallback. Separate constrained action proposal coverage from true safety. Use history-derived inputs in a later controlled trajectory benchmark, no hidden state leakage; compare AIS-inspired prediction, goal-conditioned imitation, inverse-only, shared local/future intent, forward search and HIJP-inspired consistency on identical data. Do not call models INTACT until source fidelity assessed. Run NB01 in GPU Colab separately (not run). No changes to existing ED-POMDP or MMALS evidence registers. Independent reviewer and confirmatory protocol required before claim promotion.
