# G3.4c.5a — One-epoch shadow routing (2026-12-16)

Status DEVELOPMENT_SHADOW_ROUTING. CONTINUE / REWORK evaluation before closed-loop routing. No confirmatory claim. Serialized JavaScript executed in V8 before commit; Node CLI and independent CI pending. Actual INTACT and TPUT not integrated.

## Design
Seed 202612176; 240 fresh synthetic families, 60 in each of stable, abrupt downward, gradual downward, upward regimes. 36 per regime train, 24 per regime development (144/96 families), 23 evaluated epochs per family after initial calibration, 3312 training rows and 2208 development rows. H2 inner POMDP, same kernels/interval guard as G3.4c.4d. Fixed behavior history: PERIODIC6 calibration at t=0,6,12,18, with shadow decision evaluated BEFORE scheduled refresh; shared sentinel observations 16 per coefficient per epoch, last three blocks since last calibration. Recommendations never modify later history. This is a local counterfactual, NOT policy rollout, optimal VOI, or long-term economic evaluation. In particular KEEP inherits scheduled future calibrations; do not compare its shadow objective as if it represented an actually frozen longitudinal model. No real-world data.

Three meta-actions KEEP (reuse calibrated model), REFRESH (buy full 64 observations per coefficient and plan with fresh calibration), HOLD (immediate abstention, no within-period plan). All use same exact-model structure, point-loss inner planner with interval GO admissibility; validity guarantee conditional on true parameter coverage. REFRESH costs .128 in synthetic units; common sentinel cost .032 per epoch, shown separately; history-generation calibration costs excluded from shadow objective. In deployment KEEP and periodic methods need not pay sentinel cost; fair longitudinal comparison must charge actual data acquired and state transitions. Objective = actual expected episode loss + .128*refresh + 5*probability of true cap violation. Penalty fixed illustrative, NOT hard risk constraint or safety guarantee. Reference sees true coefficients and potential fresh audit draw, so clairvoyant lower bound on local objective, not deployable oracle or achievable EVSI. Labels for KEEP and REFRESH use simulator truth and sampled potential audit outcomes; training-only targets, no future audit or regime label in features. Real-world outcome label acquisition cost not modeled.

Comparators: KEEP, PERIODIC6, HEURISTIC (refresh when age>=6 or max absolute recent discrepancy>.17), ANALYTIC (recent sentinel means as proxy truth and expected fresh audit mean; evaluate both guarded policies under proxy, no future fresh data), LINEAR and NEURAL. Both trained regressors use same 33 public features incl. analytic predicted scores, training rows, update budget 2400 Adam steps batch48, seeds 97331/2/3. LINEAR 68 parameters, NEURAL 578 parameters tanh width16. HOLD objective known, not learned. Predict KEEP/REFRESH objectives, select minimum including HOLD. Training label cost and inference runtime not measured; no claim of economic advantage after amortization. Model seeds share family histories. 175166 assertions, including true mass conservation and local objective oracle bound, not independent test cases. Evaluation families now inspected, not confirmation.

## Results
| regime | method | local objective | regret | actual loss | refresh fraction | hold fraction | cap violation |
|---|---|---:|---:|---:|---:|---:|---:|
| all | KEEP | 0.603494 | 0.016800 | 0.603494 | 0.00000 | 0.00000 | 0.000000 |
| all | PERIODIC6 | 0.616038 | 0.029344 | 0.599343 | 0.13043 | 0.00000 | 0.000000 |
| all | HEURISTIC | 0.635059 | 0.048365 | 0.590074 | 0.35145 | 0.00000 | 0.000000 |
| all | ANALYTIC | 0.599657 | 0.012963 | 0.587483 | 0.09511 | 0.03895 | 0.000000 |
| all | LINEAR | 0.594101 | 0.007407 | 0.590294 | 0.02974 | 0.12319 | 0.000000 |
| all | NEURAL | 0.594433 | 0.007739 | 0.589873 | 0.03563 | 0.11866 | 0.000000 |
| all | ORACLE | 0.586694 | 0.000000 | 0.580259 | 0.05027 | 0.02989 | 0.000000 |
| stable | KEEP | 0.538327 | 0.007164 | 0.538327 | 0.00000 | 0.00000 | 0.000000 |
| stable | PERIODIC6 | 0.555409 | 0.024247 | 0.538714 | 0.13043 | 0.00000 | 0.000000 |
| stable | HEURISTIC | 0.575106 | 0.043943 | 0.538005 | 0.28986 | 0.00000 | 0.000000 |
| stable | ANALYTIC | 0.542804 | 0.011641 | 0.535383 | 0.05797 | 0.04529 | 0.000000 |
| stable | LINEAR | 0.534963 | 0.003800 | 0.534577 | 0.00302 | 0.11353 | 0.000000 |
| stable | NEURAL | 0.537067 | 0.005904 | 0.536680 | 0.00302 | 0.15278 | 0.000000 |
| stable | ORACLE | 0.531163 | 0.000000 | 0.530467 | 0.00543 | 0.04167 | 0.000000 |
| abrupt | KEEP | 0.800325 | 0.032609 | 0.800325 | 0.00000 | 0.00000 | 0.000000 |
| abrupt | PERIODIC6 | 0.809477 | 0.041761 | 0.792781 | 0.13043 | 0.00000 | 0.000000 |
| abrupt | HEURISTIC | 0.831010 | 0.063294 | 0.775589 | 0.43297 | 0.00000 | 0.000000 |
| abrupt | ANALYTIC | 0.787855 | 0.020139 | 0.770695 | 0.13406 | 0.03804 | 0.000000 |
| abrupt | LINEAR | 0.783029 | 0.015314 | 0.775686 | 0.05737 | 0.16304 | 0.000000 |
| abrupt | NEURAL | 0.781289 | 0.013574 | 0.772400 | 0.06944 | 0.15700 | 0.000000 |
| abrupt | ORACLE | 0.767716 | 0.000000 | 0.758208 | 0.07428 | 0.03623 | 0.000000 |
| gradual | KEEP | 0.628914 | 0.009324 | 0.628914 | 0.00000 | 0.00000 | 0.000000 |
| gradual | PERIODIC6 | 0.642083 | 0.022494 | 0.625388 | 0.13043 | 0.00000 | 0.000000 |
| gradual | HEURISTIC | 0.670663 | 0.051074 | 0.622663 | 0.37500 | 0.00000 | 0.000000 |
| gradual | ANALYTIC | 0.628881 | 0.009292 | 0.619142 | 0.07609 | 0.03804 | 0.000000 |
| gradual | LINEAR | 0.623841 | 0.004252 | 0.621445 | 0.01872 | 0.16425 | 0.000000 |
| gradual | NEURAL | 0.624518 | 0.004929 | 0.621117 | 0.02657 | 0.12319 | 0.000000 |
| gradual | ORACLE | 0.619589 | 0.000000 | 0.616111 | 0.02717 | 0.04167 | 0.000000 |
| upward | KEEP | 0.446411 | 0.018102 | 0.446411 | 0.00000 | 0.00000 | 0.000000 |
| upward | PERIODIC6 | 0.457185 | 0.028876 | 0.440489 | 0.13043 | 0.00000 | 0.000000 |
| upward | HEURISTIC | 0.463457 | 0.035148 | 0.424037 | 0.30797 | 0.00000 | 0.000000 |
| upward | ANALYTIC | 0.439089 | 0.010780 | 0.424712 | 0.11232 | 0.03442 | 0.000000 |
| upward | LINEAR | 0.434570 | 0.006261 | 0.429469 | 0.03986 | 0.05193 | 0.000000 |
| upward | NEURAL | 0.434860 | 0.006551 | 0.429295 | 0.04348 | 0.04167 | 0.000000 |
| upward | ORACLE | 0.428309 | 0.000000 | 0.416251 | 0.09420 | 0.00000 | 0.000000 |

Overall learned linear regret .007407 vs analytic .012963 (-42.9%), neural .007739 (-40.3%). Linear slightly better mean than neural; neural better in abrupt regime only. No significance inference. Mean local objective improvements are small in absolute units, and both learned methods recommend HOLD more frequently than the clairvoyant reference (12.32% and 11.87% vs 2.99%). HOLD is an explicit terminal decision, so abstention rate of inner planner not equivalent to meta-HOLD frequency. Zero cap violations for all methods including KEEP on these development histories: safety discrimination absent, penalty never realized for these candidate selections; not evidence of learned risk control. All regime choices exploratory. Family-paired differences for NEURAL relative to comparator (negative favors neural), averaged across epochs and seeds within family:
```json
[
  {
    "regime": "all",
    "other": "ANALYTIC",
    "n": 96,
    "win": 40,
    "tie": 44,
    "loss": 12,
    "mean": -0.0052236435079180575
  },
  {
    "regime": "all",
    "other": "LINEAR",
    "n": 96,
    "win": 15,
    "tie": 56,
    "loss": 25,
    "mean": 0.00033255605561601013
  },
  {
    "regime": "all",
    "other": "KEEP",
    "n": 96,
    "win": 20,
    "tie": 53,
    "loss": 23,
    "mean": -0.009060473957551924
  },
  {
    "regime": "stable",
    "other": "ANALYTIC",
    "n": 24,
    "win": 8,
    "tie": 14,
    "loss": 2,
    "mean": -0.005737063849464075
  },
  {
    "regime": "stable",
    "other": "LINEAR",
    "n": 24,
    "win": 2,
    "tie": 16,
    "loss": 6,
    "mean": 0.002103629761615345
  },
  {
    "regime": "stable",
    "other": "KEEP",
    "n": 24,
    "win": 3,
    "tie": 15,
    "loss": 6,
    "mean": -0.0012603604937447774
  },
  {
    "regime": "abrupt",
    "other": "ANALYTIC",
    "n": 24,
    "win": 11,
    "tie": 7,
    "loss": 6,
    "mean": -0.006565728346314016
  },
  {
    "regime": "abrupt",
    "other": "LINEAR",
    "n": 24,
    "win": 6,
    "tie": 11,
    "loss": 7,
    "mean": -0.0017402502117992806
  },
  {
    "regime": "abrupt",
    "other": "KEEP",
    "n": 24,
    "win": 10,
    "tie": 10,
    "loss": 4,
    "mean": -0.01903544688744156
  },
  {
    "regime": "gradual",
    "other": "ANALYTIC",
    "n": 24,
    "win": 11,
    "tie": 12,
    "loss": 1,
    "mean": -0.004363122046695831
  },
  {
    "regime": "gradual",
    "other": "LINEAR",
    "n": 24,
    "win": 4,
    "tie": 15,
    "loss": 5,
    "mean": 0.0006771419616468932
  },
  {
    "regime": "gradual",
    "other": "KEEP",
    "n": 24,
    "win": 4,
    "tie": 15,
    "loss": 5,
    "mean": -0.004395400318527047
  },
  {
    "regime": "upward",
    "other": "ANALYTIC",
    "n": 24,
    "win": 10,
    "tie": 11,
    "loss": 3,
    "mean": -0.004228659789198309
  },
  {
    "regime": "upward",
    "other": "LINEAR",
    "n": 24,
    "win": 3,
    "tie": 14,
    "loss": 7,
    "mean": 0.0002897027110010826
  },
  {
    "regime": "upward",
    "other": "KEEP",
    "n": 24,
    "win": 3,
    "tie": 13,
    "loss": 8,
    "mean": -0.011550688130494306
  }
]
```

## Next gate
G3.4c.5b: freeze trained models, execute genuinely closed-loop routing on NEW development families; apply refresh/hold to later model age, evidence buffer, budget and decisions, compare frozen/periodic/analytic/linear/neural and a simple cost-aware receding-horizon classical policy. Account for all calibration and sentinel costs, no clairvoyant access, enforce hard operational budget and model validity rules, measure coverage, actual unsafe GO, true cap violations, abstention and cumulative loss. Need train/eval history distribution shift checks, common-history calibration, deliberately binding risk cases with separate natural prevalence reporting, outcome-label costs, and independent CI. Current local shadow policy not qualified for deployment; do not infer general superiority of learned route selection. GCG-H1–H4 remain unconfirmed, G4 not opened, no main merge.
