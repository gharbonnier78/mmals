# G3.4c.4d — Randomized drift onset, accumulated evidence and expiration (2026-12-16)

Status DEVELOPMENT_FRESHNESS_MONITORING. CONTINUE / REWORK monitor utility. No confirmatory claim. Serialized JavaScript executed in V8 before commit; Node CLI and independent CI remain pending.

## Design
New seed 202612175. 160 families, 40 per regime: stable, abrupt downward, gradual downward over ten epochs, abrupt upward. Onset uniform integer 5..14, parameter magnitude .08..30 before legal clipping (some channels can have smaller realized changes). Twenty-four epochs; fresh H2 deployment episode per epoch; four unknown Bernoulli coefficients; reference-labelled synthetic audits. All methods share potential calibration blocks of 64 observations/channel and nested independent sentinel blocks, using 16 observations/channel/epoch for monitoring methods. Same interval guard and true-state mass evaluator as G3.4c.4c. Six strategies: FROZEN; PERIODIC6; PERIODIC2; EXACT16 (Fisher tests, last 3 and 6 blocks); CUM16 (Fisher tests, all sentinel blocks since latest calibration); CUM16_EXP6 (cumulative test plus mandatory refresh at age six, subject to budget). Common audit ceiling 4096, not equal realized spend. Initial calibration common; preserve future sentinel budget before any additional calibration. No blocked resets observed. Cost .0005 per individual audit observation; illustrative, no timing. 238078 assertions, not independent test cases. 23040 policy-period evaluations; result file retains 960 family-policy records and aggregates, not individual epoch rows.

## Statistical contract
Same two-sided conditional Fisher p-values as G3.4c.4c. EXACT16: union bound over 4 channels x 2 fixed window lengths x 24*23/2 possible reference/end pairs = 2208; per-test threshold .05/2208. CUM16 and CUM16_EXP6: one cumulative window per reference/end pair, at most 1104 comparisons, threshold .05/1104. Under a stationary null, with independent same-probability Bernoulli calibration and sentinel trials, each prespecified comparison is valid; union bound covers adaptive choice of reference epoch over one family and finite horizon. No claim beyond 24 epochs, under dependent audits, or for nonstationary null. Separate calibration interval coverage budget .05; no joint 95% guarantee for both. Fixed expiry is an operational refresh rule, not evidence that drift was detected. No e-process implemented in this increment; cumulative exact test is not an anytime-valid likelihood-ratio process. Detection = any post-onset alarm; delay conditional on detection, excludes missed families. Smaller realized change after clipping and late onset can limit detection power.

## Results
| regime | method | decision loss | audit trials | total cost | current coverage | cap violation |
|---|---|---:|---:|---:|---:|---:|
| stable | FROZEN | 0.597099 | 256.0 | 0.602432 | 1.000000 | 0.000000 |
| stable | PERIODIC6 | 0.603365 | 1024.0 | 0.624698 | 1.000000 | 0.000000 |
| stable | PERIODIC2 | 0.603307 | 3072.0 | 0.667307 | 1.000000 | 0.000000 |
| stable | EXACT16 | 0.597099 | 1728.0 | 0.633099 | 1.000000 | 0.000000 |
| stable | CUM16 | 0.597099 | 1728.0 | 0.633099 | 1.000000 | 0.000000 |
| stable | CUM16_EXP6 | 0.603365 | 2496.0 | 0.655365 | 1.000000 | 0.000000 |
| abrupt | FROZEN | 0.681775 | 256.0 | 0.687108 | 0.612500 | 0.000000 |
| abrupt | PERIODIC6 | 0.613971 | 1024.0 | 0.635305 | 0.933333 | 0.000000 |
| abrupt | PERIODIC2 | 0.594660 | 3072.0 | 0.658660 | 0.990625 | 0.000000 |
| abrupt | EXACT16 | 0.643618 | 1907.2 | 0.683351 | 0.835417 | 0.000000 |
| abrupt | CUM16 | 0.677172 | 1785.6 | 0.714372 | 0.643750 | 0.000000 |
| abrupt | CUM16_EXP6 | 0.613507 | 2528.0 | 0.666174 | 0.940625 | 0.000000 |
| gradual | FROZEN | 0.763626 | 256.0 | 0.768960 | 0.815625 | 0.000607 |
| gradual | PERIODIC6 | 0.657930 | 1024.0 | 0.679263 | 1.000000 | 0.000000 |
| gradual | PERIODIC2 | 0.650780 | 3072.0 | 0.714780 | 1.000000 | 0.000000 |
| gradual | EXACT16 | 0.715183 | 1843.2 | 0.753583 | 0.882292 | 0.000000 |
| gradual | CUM16 | 0.741507 | 1740.8 | 0.777774 | 0.832292 | 0.000607 |
| gradual | CUM16_EXP6 | 0.657930 | 2496.0 | 0.709930 | 1.000000 | 0.000000 |
| upward | FROZEN | 0.485705 | 256.0 | 0.491038 | 0.716667 | 0.000000 |
| upward | PERIODIC6 | 0.455714 | 1024.0 | 0.477047 | 0.968750 | 0.000000 |
| upward | PERIODIC2 | 0.450763 | 3072.0 | 0.514763 | 0.991667 | 0.000000 |
| upward | EXACT16 | 0.467005 | 1907.2 | 0.506738 | 0.915625 | 0.000000 |
| upward | CUM16 | 0.477797 | 1779.2 | 0.514864 | 0.752083 | 0.000000 |
| upward | CUM16_EXP6 | 0.455311 | 2515.2 | 0.507711 | 0.971875 | 0.000000 |

### Monitoring
| regime | method | detected | conditional delay | any pre-change/stable false alarm |
|---|---|---:|---:|---:|
| stable | EXACT16 | n/a | n/a | 0.0% |
| stable | CUM16 | n/a | n/a | 0.0% |
| stable | CUM16_EXP6 | n/a | n/a | 0.0% |
| abrupt | EXACT16 | 70.0% | 5.21 | 0.0% |
| abrupt | CUM16 | 22.5% | 13.22 | 0.0% |
| abrupt | CUM16_EXP6 | 15.0% | 1.67 | 0.0% |
| gradual | EXACT16 | 45.0% | 11.22 | 0.0% |
| gradual | CUM16 | 5.0% | 11.00 | 0.0% |
| gradual | CUM16_EXP6 | 0.0% | n/a | 0.0% |
| upward | EXACT16 | 70.0% | 4.50 | 0.0% |
| upward | CUM16 | 20.0% | 10.88 | 0.0% |
| upward | CUM16_EXP6 | 7.5% | 3.00 | 0.0% |

Zero observed false alerts among 40 stable families for each controlled detector does not establish zero probability. Cumulative tests markedly underperform sliding windows in detection on this set despite less stringent per-test threshold: pre-change blocks can dilute evidence of a recent change; this is a plausible mechanism, not independently isolated. Expiry reduces time since reference and can refresh away a changed baseline, lowering the number of alarms. Do not rank conditional delay alone: CUM16_EXP6 abrupt delay 1.67 is based on only 6/40 detected families. Periodic6 lowest scalar total cost in all three changed regimes at .0005; frozen best stable. PERIODIC2 provides higher coverage in abrupt/upward at greater cost. Expiry improves coverage compared with cumulative-only but does not beat PERIODIC6 on scalar cost. Gradual FROZEN and CUM16 have nonzero cap violation .0006068; all covered episodes checked against conditional interval guarantee. Zero observed violation does not certify future safety. No strategy has regime/oracle access; ex-post regime winner is not a deployable policy. No superiority established for accumulated tests or learned routing.

## Disposition
Close this bounded detector comparison as exploratory negative evidence. Do not tune the cumulative detector further on these families. Next G3.4c.5: shadow routing feasibility on new families using only public history, model age, audit costs and uncertainty, with frozen periodic baselines and explicit risk/coverage constraints. Before any deployment, compare targeted acquisition and change-point/e-process alternatives with nuisance baseline uncertainty, under matched realized audit budgets and predeclared power/false-alert criteria. Need structural mismatch, independent implementation/CI, real calibration data, and official INTACT/TPUT integration. GCG-H1–H4 remain unconfirmed; G4 not opened; no main merge.
