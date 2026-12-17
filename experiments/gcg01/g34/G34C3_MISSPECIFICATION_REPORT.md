# G3.4c.3 — Parameter misspecification and matched audit calibration (2026-12-16)

Status DEVELOPMENT_MODEL_MISSPECIFICATION. Serialized JS function executed in V8 before commit. Node CLI and independent CI pending. No claim promoted.

## Design and information contracts
Seed 202612171; 240 new families (140 train, 50 validation, 50 shifted). Binary health and evidence-quality state; CHEAP/EXPENSIVE binary observations, unobserved repair, terminal GO/NO_GO/ABSTAIN. Horizon 3. Known initial prior, actual costs, action feasibility and model structure for all; only four coefficients (good/bad cheap-test accuracy, expensive-test accuracy, repair efficacy) misspecified. Nominal parameters drawn from bounded distributions; actual parameters differ by uniform +/- .12 normally and systematic -.28 to -.04 under shift, clipped to valid ranges. This tests static parameter mismatch, not unknown causal structure, sensor bias outside symmetric likelihood class or post-calibration drift. Shift jointly affects four parameters; mechanisms not isolated.

Reference-labelled audit fixtures supply Bernoulli success counts per coefficient, generated independently conditional on truth. They represent controlled known-health tests or verified repair outcomes, not ordinary unlabelled production histories. 8 or 32 per coefficient (32 or 128 total); separate support samples for each budget, not nested, so budget comparisons not paired sequential acquisition. Training families have an independent 64-trial audit query per coefficient, reused across two support budgets. 1120 training rows (not 1120 independent families). The true parameters are used by simulator to generate counts, and by evaluation/oracle only; never supplied to deployed estimators. All estimators receive nominal coefficients and same local support counts; pooled calibration methods use same training query labels. BETA selects nominal-centered shrinkage strength from {0,2,4,8,16,32,64} by train-only audit query log loss, separately for channel/budget; includes Jeffreys .5 pseudocounts, clipped to legal ranges. LINEAR logistic calibration (8 parameters) and NEURAL tanh hidden12 (109 parameters) trained with Bernoulli cross entropy gradient, Adam 1800 steps batch48, three seeds 96331/2/3, train-only normalization. They have same input descriptors/labels/update count but different capacity. BETA is empirical-Bayes point estimator, not full Bayesian posterior planning. No uncertainty-aware model learning yet. Fixed margin variants reduce admissible GO risk cap by .08 (floored at zero) within assumed model, including during planning; not a confidence bound, not a certificate. No timing measured.

Exact finite-horizon assumed-model policy tree evaluated by independent unnormalized true state mass propagation, using actual transition/observation coefficients, not assumed posterior to evaluate harm. True oracle constrained by true posterior cap; signed excess loss vs oracle may be negative if a competing method violates true cap, so not an unconditional regret lower bound. Report expected actual loss, GO probability, unconditional unsafe GO probability, ratio P(unsafe GO)/P(GO) across equal families, probability of GO at history whose TRUE posterior risk exceeds family-specific cap, abstention, action costs, expected per-decision Brier and posterior-risk RMSE. Brier and posterior errors evaluated on each policy's visited histories, not common fixed histories; compare cautiously due to different distributions. Parameter RMSE directly uses truth for evaluation only. 28797 assertions including mass conservation and oracle agreement, not independent test cases. Families and results inspected, no confirmation.

## Results (50 families per split, 3 seeds for trained models)
32 observations per coefficient:
| regime | method | actual expected loss | unsafe GO | unsafe given GO | true cap violation |
|---|---|---:|---:|---:|---:|
| normal | oracle | .467532 | .004578 | .011176 | 0 |
| normal | nominal | .506287 | .007536 | .017103 | 0 |
| normal | beta | .479942 | .004804 | .011944 | 0 |
| normal | linear | .506324 | .006872 | .015567 | 0 |
| normal | neural | .485759 | .006000 | .014319 | .001620 |
| shift | oracle | .699149 | .010222 | .032957 | 0 |
| shift | nominal | .907729 | .030951 | .077961 | .045983 |
| shift | beta | .732288 | .013005 | .039065 | 0 |
| shift | linear | .801475 | .020117 | .055339 | .019245 |
| shift | neural | .748928 | .014902 | .044401 | .001848 |
| shift | beta margin | .757408 | .012884 | .041176 | 0 |
| shift | neural margin | .769821 | .013939 | .044440 | .000742 |

Shift excess loss reduced vs nominal by beta 84.1%, neural 76.1%, linear 50.9%. At n32 beta beats each neural seed in mean actual loss for both splits. At n8 normal neural is marginally better mean (.486321 vs .486811), shift beta better (.768496 vs .779115). No significance claim; family-paired differences averaged across shared training seeds:
```json
[
  {
    "split": "validation",
    "n": 8,
    "win": 9,
    "tie": 31,
    "loss": 10,
    "mean": -0.0004896595662758333
  },
  {
    "split": "validation",
    "n": 32,
    "win": 5,
    "tie": 35,
    "loss": 10,
    "mean": 0.005817057025410075
  },
  {
    "split": "shift",
    "n": 8,
    "win": 5,
    "tie": 37,
    "loss": 8,
    "mean": 0.010619007030878133
  },
  {
    "split": "shift",
    "n": 32,
    "win": 4,
    "tie": 34,
    "loss": 12,
    "mean": 0.016639830686737002
  }
]
```
At n32 shift parameter RMSE nominal .16209, beta .07518, linear .12256, neural .08746. Visited-history true posterior RMSE .10847, .04084, .07849, .05126 respectively. Fixed margin reduces unsafe GO marginally but increases loss, and does NOT eliminate true cap violations for neural under shift or for either estimator at n8 shift. At n32 beta no observed cap violation in sampled families, NOT proof or guarantee of zero risk. Margin can reduce unconditional unsafe GO while increasing unsafe conditional on GO due to fewer releases. No safety dominance.

## Next gate
REWORK H1 / CONTINUE GCG-01. In a known small parametric structure, train-calibrated Bayesian shrinkage is a strong baseline. Learning can help vs uncorrected model but no incremental advantage established over statistics. Next G3.4c.4a: robust interval or posterior-uncertainty propagation with explicit model coverage assumptions; evaluate cost of conservatism and out-of-set failure. G3.4c.4b: genuinely sequential calibration budgets, post-calibration drift, change detection and routing among nominal/BETA/learned/abstain; quantify audit cost and repeated decisions, distinguish adaptation from static fitting. Need independent common-history calibration, uncertainty intervals, matched richer nonlinear model misspecification, unsupervised observation learning with identifiability analysis, and actual INTACT/typed inverse integration. No new GPU evidence. GCG-H1–H4 remain unconfirmed; G4 not opened, no main merge.
