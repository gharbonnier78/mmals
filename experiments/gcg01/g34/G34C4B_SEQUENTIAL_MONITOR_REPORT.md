# G3.4c.4b — Sequential validity monitoring (2026-12-16)

Status DEVELOPMENT_SEQUENTIAL_VALIDITY_MONITORING. CONTINUE / REWORK detector. No confirmatory claim. Exact JS source executed twice in V8; Node CLI and independent CI pending. Full epoch result upload returned a connection error; compact verified results retain all family aggregates, epoch summaries and sensitivity. Complete 8640 epoch rows reproducible by running source; no claim that original full upload succeeded.

## Design
Seed 202612173; 90 new synthetic families (30 stable, 30 abrupt, 30 gradual), 24 periods t=0..23, drift begins t=8; gradual drift ramps over ten periods. Four coefficients decrease by .14-.32 before clipping to legal bounds. Same four-state health/evidence-quality model and six actions as G3.4c.4a; H2 rather than H3 for repeated pilot. Each period is a fresh independent deployment episode with same family prior and costs, true parameters constant within episode. No actual deployment observations shared across periods; controlled reference-labelled Bernoulli audit counts only. All methods use paired potential audit streams: full 64 observations per coefficient and separate sentinel 8 per coefficient per epoch. Potential samples generated for simulation but charged/accessed only when strategy requests them. Initial full calibration common, then FROZEN none, PERIODIC every 6 periods, ADAPTIVE sentinel each period and reset if 3-period mean falls >.17 below latest calibration sample mean on any channel, ADAPTIVE_EXPIRY same plus refresh at age 8. Reset clears sentinel window; full calibration separate from sentinel data. Detector is heuristic, threshold chosen without formal calibration; detection rate defined as at least one alarm after true drift onset, so chance false alarms may count as detections; delay conditional on alarm, not time to successful identification. Expiry-triggered updates not counted as alarms. Periodic not a detector. Audit costs illustrative .0005 per individual Bernoulli observation. No strategy has truth access for decisions. No matched total audit budget; comparison is costed policies, not equal-resource efficacy. 80,454 assertions; 8640 policy-period evaluations, not independent samples.

## Uncertainty contract
Each potential fixed full audit block uses Hoeffding simultaneous box radius sqrt(log(8*T/alpha)/(2*N))=.253926 (T=24,N=64,alpha=.05), clipped to legal bounds. Union bound over all prespecified potential blocks/channels gives >=.95 simultaneous coverage of calibration-time parameters assuming valid independent within-block reference trials; selection of blocks adaptively does not invalidate this finite-horizon coverage bound. This is NOT a confidence sequence for changing parameters or a guarantee of current-model coverage after aging. Use point expected-loss objective with interval GO guard, not minimax expected loss. True cap violation zero checked on all covered episodes. True-state mass propagation independent of assumed filter. No structural misspecification, within-episode drift, numerical formal verification, real safety or timing claims.

## Results (mean per period except audit sample total and alarm delay)
| regime | strategy | actual decision loss | audit samples/24 periods | total cost | current coverage | cap violation |
|---|---|---:|---:|---:|---:|---:|
| stable | FROZEN | .520246 | 256 | .525580 | 1 | 0 |
| stable | PERIODIC | .533710 | 1024 | .555043 | 1 | 0 |
| stable | ADAPTIVE | .528715 | 1478.4 | .559515 | 1 | 0 |
| stable | ADAPTIVE_EXPIRY | .531429 | 1794.13 | .568807 | 1 | 0 |
| abrupt | FROZEN | .755450 | 256 | .760784 | .488889 | 0 |
| abrupt | PERIODIC | .678684 | 1024 | .700017 | .877778 | 0 |
| abrupt | ADAPTIVE | .653415 | 1785.6 | .690615 | .981944 | 0 |
| abrupt | ADAPTIVE_EXPIRY | .648586 | 1905.07 | .688275 | .988889 | 0 |
| gradual | FROZEN | .797696 | 256 | .803029 | .680556 | .002466 |
| gradual | PERIODIC | .657265 | 1024 | .678598 | 1 | 0 |
| gradual | ADAPTIVE | .665281 | 1777.07 | .702303 | .998611 | 0 |
| gradual | ADAPTIVE_EXPIRY | .657686 | 1964.8 | .698620 | .998611 | 0 |

All calibration-time truths covered in observed blocks, not proof of actual 100% coverage. Uncovered episodes need not violate cap. Stable adaptive false alarms 1.9 mean, 80% families at least one; expiry 1.667, 86.67%. Abrupt adaptive post-onset alarm fraction 100%, conditional mean delay .833 periods; expiry 96.67%, delay 1.862. Gradual both 100%, delays 3.4/4.133. Pre-change any false alarm 53.33% abrupt for both, 30% gradual for both. High false alarm rate makes current detector unsuitable for qualification; no formal detection guarantee. Cost advantage abrupt expiry vs periodic at .0005 modest .011742 per period (1.68%). Break-even illustrative audit cost (.678684-.648586)*24/(1905.067-1024)≈.000820 per sample. At .001 periodic better; at .005 frozen lowest scalar cost in abrupt despite lower coverage. Scalar cost minimization does not replace hard risk contract. Stable frozen and gradual periodic are lowest measured total cost at .0005. Regime-specific best ex post is not a deployable router because regime is unknown. 

## Next gate
REWORK detector before G4. Compare statistically controlled two-sample sequential change detection (finite-horizon alpha spending or appropriate anytime-valid methods), matched audit-budget policies, periodic phase sensitivity, abrupt/gradual/no-change plus bidirectional and structural drift. Include missed changes, detection delays and false alerts under distinct validation families, budgeted reacquisition, model age and validity gates. Separate monitor from audit allocation policy; no tuning on inspected families for confirmation. Then G3.4c.5 adaptive routing among qualified estimators with full costs, common histories, no truth access, shadow routing first. Actual INTACT and TPUT integration pending; GCG-H1–H4 remain unconfirmed, G4 not opened, no main merge.
