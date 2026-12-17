# G3.4c.4c — Finite-horizon statistically controlled drift monitoring (2026-12-16)

Status DEVELOPMENT_CONTROLLED_MONITORING. CONTINUE / REWORK monitor power and audit allocation. No confirmatory claim. Exact serialized JS executed in V8 before commit; Node CLI and independent CI pending.

## Design and information contract
New seed 202612174; 120 families (40 stable, 40 abrupt, 40 gradual). 24 epochs, drift onset fixed at t=8; gradual ramp 10 epochs; downward parameter changes .14-.32 before legal clipping. Same binary health/evidence-quality model, H2 fresh deployment episode per epoch, exact true-state mass evaluator and interval guard as G3.4c.4b. Shared potential audit streams: full N=64 per channel, separate nested sentinel M=8 or32 per channel. Policies access only requested reference-labelled counts, not truth. Five strategies: PERIODIC6/2, HEUR8 (prior downward mean drop >.17 over last 3), EXACT8/32. All have cap4096 individual Bernoulli audit trials over 24 epochs, reserve all future sentinel expenditure before resetting, charge initial full block; actual expenditure varies, not equal spending. No blocked resets observed. Periodic phases aligned to t=0; PERIODIC2 refreshes exactly at abrupt onset by design, favorable alignment; vary onset and phases in subsequent study. No actual deployment observations, structural misspecification, within-episode drift or bidirectional drift. Reference-labelled audits synthetic. Audit unit cost .0005 illustrative. No timing. 129650 assertions (not independent tests), 14400 policy-period evaluations; result file retains 600 family-policy records and aggregates, not individual epoch rows. All development outcomes inspected.

## Finite-horizon statistical guarantee
For each potential reference epoch s and sentinel window ending t>s (window wholly after s), compare 64 calibration Bernoulli observations to 3 or6 blocks of independent sentinel trials with Fisher conditional two-sided p= min(1,2*min(left,right)), hypergeometric tails conditional on total successes. Under stationary null, both samples independent with same Bernoulli probability; conditional p is super-uniform. Enumerate at most 4 channels * 2 windows * 24*23/2 = 2208 comparisons; each threshold .05/2208=0.0000226449275362. Union bound over all possible reference/window pairs controls probability of ANY false alarm <=.05 over one stable family and 24 prespecified epochs, even if reference epoch chosen after prior alarms. Overlapping windows need not be independent. No guarantee across families, beyond horizon, post-change false alarms, or dependence/nonrepresentative trials. Separate interval calibration union bound radius sqrt(log(8*T/.05)/(2*64)); coverage only for calibration-time parameter, not deployment validity. Separate 5% budgets for alarm and calibration; not a joint 95% guarantee. Exact arithmetic argument, floating numerical implementation not formally verified. Empirical zero alerts in 40 stable families is NOT proof of actual zero false-alarm probability. Detection metric is any post-onset alarm (not causal attribution); delay conditional on detection; undetected families excluded from delay average. Fixed conservative multiplicity correction may explain low power.

## Results
| regime | method | decision loss | audit trials | total cost | current coverage | cap violation |
|---|---|---:|---:|---:|---:|---:|
| stable | PERIODIC6 | 0.536586 | 1024.0 | 0.557919 | 1.000000 | 0.000000 |
| stable | PERIODIC2 | 0.537564 | 3072.0 | 0.601564 | 1.000000 | 0.000000 |
| stable | HEUR8 | 0.536109 | 1446.4 | 0.566243 | 1.000000 | 0.000000 |
| stable | EXACT8 | 0.516212 | 992.0 | 0.536879 | 1.000000 | 0.000000 |
| stable | EXACT32 | 0.516212 | 3200.0 | 0.582879 | 1.000000 | 0.000000 |
| abrupt | PERIODIC6 | 0.653505 | 1024.0 | 0.674838 | 0.866667 | 0.000000 |
| abrupt | PERIODIC2 | 0.623328 | 3072.0 | 0.687328 | 1.000000 | 0.000000 |
| abrupt | HEUR8 | 0.630770 | 1728.0 | 0.666770 | 0.972917 | 0.000000 |
| abrupt | EXACT8 | 0.688388 | 1120.0 | 0.711721 | 0.688542 | 0.000000 |
| abrupt | EXACT32 | 0.638374 | 3417.6 | 0.709574 | 0.905208 | 0.000000 |
| gradual | PERIODIC6 | 0.601850 | 1024.0 | 0.623184 | 0.998958 | 0.000000 |
| gradual | PERIODIC2 | 0.593898 | 3072.0 | 0.657898 | 1.000000 | 0.000000 |
| gradual | HEUR8 | 0.599679 | 1836.8 | 0.637945 | 1.000000 | 0.000000 |
| gradual | EXACT8 | 0.673742 | 1100.8 | 0.696675 | 0.785417 | 0.000965 |
| gradual | EXACT32 | 0.641299 | 3411.2 | 0.712365 | 0.900000 | 0.000000 |

Stable any false alert: HEUR8 82.5%, EXACT8/32 0/40 each. Abrupt post-onset alarm fraction 100/50/85%, conditional delay .90/7.55/3.50; gradual 100/42.5/82.5%, delay 3.00/10.353/9.545 (HEUR8/EXACT8/EXACT32). HEUR8 high power partly reflects false alarms; pre-change any alert abrupt 40%, gradual27.5%, controlled tests 0 observed. No detection qualification. EXACT8 gradual cap violation .000965 probability per episode; occurs in uncovered periods only, despite statistical alarm control. All covered histories pass interval safety checks. EXACT32 zero observed violations but no universal safety guarantee. Stable EXACT8 lower scalar cost than periodic among tested methods, but FROZEN not included this time; no claim optimal. Abrupt HEUR8 lowest scalar cost but false-alert rate unacceptable for qualification; among controlled monitoring and periodic, PERIODIC6 lowest scalar cost. Gradual PERIODIC6 best tested scalar cost. PERIODIC2 coverage1 both shifts, favorable onset alignment. EXACT32 uses more audit observations than PERIODIC2 in both shifts and higher decision loss. No evidence of economic superiority over periodic schedule.

## Next gate
REWORK: separate statistical validity from practical utility. Compare less conservative prespecified alpha allocation, likelihood-ratio/e-process or change-point methods with nuisance baseline uncertainty, and budgeted targeted channel acquisition. Include FROZEN and periodic schedules across randomized drift onset/phase, smaller and upward drift, matched actual budget where possible, common evaluation trajectories, explicit tolerated detection delay/missed detection/false alert and risk criteria. Do not select on inspected families for confirmation. Consider a conservative validity policy (expiry/hold) distinct from detector. G3.4c.5 shadow routing only after these controls, using public model age, audit history and costs; no hidden regime inputs. Actual INTACT and TPUT integration pending. GCG-H1-H4 unconfirmed; G4 not opened; no main merge.
