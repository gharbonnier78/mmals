# G3.4c.5b — Closed-loop adaptive routing (2026-12-16)

Status DEVELOPMENT_CLOSED_LOOP_ROUTING. REWORK local-to-longitudinal transfer. No confirmatory claim. Serialized JavaScript executed in V8 before commit. Node CLI and independent CI pending. No actual INTACT or TPUT integration.

## Design and information contract
Same deterministic training code, data generation seed 202612176, 3312 training rows and three training seeds 97331/2/3 as G3.4c.5a; weights regenerated, not loaded from a persisted checkpoint. New evaluation seed 202612177; 120 fresh families, 30 per stable, abrupt downward, gradual downward, upward regime. Randomized onset 5..14. Same four-state H2 POMDP, interval guard, full calibration block 64 per coefficient, sentinel 16 per coefficient, 24 periods. Fresh deployment episode each period conditional on current regime; no latent deployment-state carryover. Unlike shadow, chosen REFRESH updates subsequent calibration, age and history buffer; HOLD ends only the current episode. No regime label, true parameter or future audit outcomes enter router inputs. Truth used for simulation, evaluation and prior training labels only. No online model retraining. All initial calibration, acquired sentinel and fresh audit costs charged at .0005 per sample; FROZEN and periodic strategies do not acquire sentinels. Hard total audit cap4096, reserve remaining sentinel budget before refresh, denied refresh falls back to HOLD. No cost for actual computation, training, or privileged label production; no wall-clock measurement. Objective per period = real expected loss + 5*true risk cap violation probability + audit cost. Penalty fixed illustrative, not hard safety contract. Calibration coverage conditional on model and data assumptions; true cap checks on covered episodes. 1,043,812 assertions are implementation checks, not independent samples. 120 families, 18 policy instances per family (six fixed baselines, six learned fits, six expiry variants), 51840 policy-period evaluations excluding training and auxiliary proxy evaluations. All evaluation outcomes inspected; no confirmation.

Classical controls: FROZEN, PERIODIC6/2, HEURISTIC age>=6 or max absolute discrepancy>.17, ANALYTIC single-period proxy, AMORTIZED proxy assuming current costs and proxy truth stationary for up to six remaining periods, charging refresh once. AMORTIZED not optimal VOI or dynamic programming meta-policy. Learned LINEAR/NEURAL same features, 68/578 parameters, original normalization and training. EXP6 variants force refresh at age6 or HOLD when insufficient budget. Age>6 proxy features extrapolate beyond training support; this is one detectable form of distribution shift, not exhaustive OOD detection. In learned expiry variants no observed blocked refresh. All methods use point expected-loss inner objective constrained by interval risk bound, not robust minimax objective.

## Results
| regime | method | total cost | loss | audit samples | coverage | cap violation | meta-HOLD | age>6 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| all | FROZEN | 0.619441 | 0.613624 | 256.0 | 0.809028 | 0.0000968 | 0.000000 | 0.000000 |
| all | PERIODIC6 | 0.601482 | 0.580148 | 1024.0 | 0.976736 | 0.0000000 | 0.000000 | 0.000000 |
| all | PERIODIC2 | 0.641704 | 0.577704 | 3072.0 | 0.994444 | 0.0000000 | 0.000000 | 0.000000 |
| all | HEURISTIC | 0.661198 | 0.589464 | 3443.2 | 0.994792 | 0.0000000 | 0.021181 | 0.005072 |
| all | ANALYTIC | 0.609703 | 0.568770 | 1964.8 | 0.865972 | 0.0000000 | 0.051042 | 0.627174 |
| all | AMORTIZED | 0.616209 | 0.566787 | 2372.3 | 0.891319 | 0.0000000 | 0.044444 | 0.488406 |
| all | LINEAR | 0.613480 | 0.573184 | 1934.2 | 0.887269 | 0.0000000 | 0.127083 | 0.586111 |
| all | NEURAL | 0.611008 | 0.570178 | 1959.8 | 0.893403 | 0.0000000 | 0.073264 | 0.581884 |
| all | LINEAR_EXP6 | 0.625867 | 0.572148 | 2578.5 | 0.978241 | 0.0000000 | 0.088773 | 0.000000 |
| all | NEURAL_EXP6 | 0.625688 | 0.571688 | 2592.0 | 0.978241 | 0.0000000 | 0.075926 | 0.000000 |
| stable | FROZEN | 0.485072 | 0.479739 | 256.0 | 1.000000 | 0.0000000 | 0.000000 | 0.000000 |
| stable | PERIODIC6 | 0.507690 | 0.486356 | 1024.0 | 1.000000 | 0.0000000 | 0.000000 | 0.000000 |
| stable | PERIODIC2 | 0.555340 | 0.491340 | 3072.0 | 1.000000 | 0.0000000 | 0.000000 | 0.000000 |
| stable | HEURISTIC | 0.575582 | 0.504382 | 3417.6 | 1.000000 | 0.0000000 | 0.020833 | 0.007246 |
| stable | ANALYTIC | 0.514294 | 0.473850 | 1941.3 | 1.000000 | 0.0000000 | 0.018056 | 0.653623 |
| stable | AMORTIZED | 0.523786 | 0.476941 | 2248.5 | 1.000000 | 0.0000000 | 0.016667 | 0.563768 |
| stable | LINEAR | 0.519774 | 0.480278 | 1895.8 | 1.000000 | 0.0000000 | 0.086111 | 0.602415 |
| stable | NEURAL | 0.519024 | 0.478994 | 1921.4 | 1.000000 | 0.0000000 | 0.053241 | 0.604348 |
| stable | LINEAR_EXP6 | 0.534081 | 0.480303 | 2581.3 | 1.000000 | 0.0000000 | 0.060648 | 0.000000 |
| stable | NEURAL_EXP6 | 0.533313 | 0.479358 | 2589.9 | 1.000000 | 0.0000000 | 0.064815 | 0.000000 |
| abrupt | FROZEN | 0.882421 | 0.877088 | 256.0 | 0.625000 | 0.0000000 | 0.000000 | 0.000000 |
| abrupt | PERIODIC6 | 0.805223 | 0.783889 | 1024.0 | 0.950000 | 0.0000000 | 0.000000 | 0.000000 |
| abrupt | PERIODIC2 | 0.832522 | 0.768522 | 3072.0 | 0.988889 | 0.0000000 | 0.000000 | 0.000000 |
| abrupt | HEURISTIC | 0.864026 | 0.787493 | 3673.6 | 0.990278 | 0.0000000 | 0.030556 | 0.002899 |
| abrupt | ANALYTIC | 0.808548 | 0.766326 | 2026.7 | 0.715278 | 0.0000000 | 0.144444 | 0.611594 |
| abrupt | AMORTIZED | 0.821486 | 0.770730 | 2436.3 | 0.736111 | 0.0000000 | 0.134722 | 0.486957 |
| abrupt | LINEAR | 0.805827 | 0.764790 | 1969.8 | 0.779630 | 0.0000000 | 0.196296 | 0.572464 |
| abrupt | NEURAL | 0.807592 | 0.765784 | 2006.8 | 0.801852 | 0.0000000 | 0.126389 | 0.548309 |
| abrupt | LINEAR_EXP6 | 0.816909 | 0.762598 | 2606.9 | 0.956019 | 0.0000000 | 0.145833 | 0.000000 |
| abrupt | NEURAL_EXP6 | 0.815816 | 0.761209 | 2621.2 | 0.956019 | 0.0000000 | 0.108796 | 0.000000 |
| gradual | FROZEN | 0.643115 | 0.635847 | 256.0 | 0.859722 | 0.0003871 | 0.000000 | 0.000000 |
| gradual | PERIODIC6 | 0.643339 | 0.622006 | 1024.0 | 1.000000 | 0.0000000 | 0.000000 | 0.000000 |
| gradual | PERIODIC2 | 0.694559 | 0.630559 | 3072.0 | 1.000000 | 0.0000000 | 0.000000 | 0.000000 |
| gradual | HEURISTIC | 0.712983 | 0.638938 | 3554.1 | 0.995833 | 0.0000000 | 0.026389 | 0.005797 |
| gradual | ANALYTIC | 0.647349 | 0.605660 | 2001.1 | 0.913889 | 0.0000000 | 0.026389 | 0.618841 |
| gradual | AMORTIZED | 0.651014 | 0.600791 | 2410.7 | 0.930556 | 0.0000000 | 0.011111 | 0.473913 |
| gradual | LINEAR | 0.646067 | 0.604852 | 1978.3 | 0.931019 | 0.0000000 | 0.068981 | 0.562319 |
| gradual | NEURAL | 0.640975 | 0.599583 | 1986.8 | 0.923611 | 0.0000000 | 0.032407 | 0.585024 |
| gradual | LINEAR_EXP6 | 0.672934 | 0.618445 | 2615.5 | 1.000000 | 0.0000000 | 0.055093 | 0.000000 |
| gradual | NEURAL_EXP6 | 0.674071 | 0.618930 | 2646.8 | 1.000000 | 0.0000000 | 0.035185 | 0.000000 |
| upward | FROZEN | 0.467155 | 0.461822 | 256.0 | 0.751389 | 0.0000000 | 0.000000 | 0.000000 |
| upward | PERIODIC6 | 0.449675 | 0.428341 | 1024.0 | 0.956944 | 0.0000000 | 0.000000 | 0.000000 |
| upward | PERIODIC2 | 0.484396 | 0.420396 | 3072.0 | 0.988889 | 0.0000000 | 0.000000 | 0.000000 |
| upward | HEURISTIC | 0.492200 | 0.427044 | 3127.5 | 0.993056 | 0.0000000 | 0.006944 | 0.004348 |
| upward | ANALYTIC | 0.468622 | 0.429244 | 1890.1 | 0.834722 | 0.0000000 | 0.015278 | 0.624638 |
| upward | AMORTIZED | 0.468551 | 0.418685 | 2393.6 | 0.898611 | 0.0000000 | 0.015278 | 0.428986 |
| upward | LINEAR | 0.482253 | 0.442816 | 1893.0 | 0.838426 | 0.0000000 | 0.156944 | 0.607246 |
| upward | NEURAL | 0.476442 | 0.436353 | 1924.3 | 0.848148 | 0.0000000 | 0.081019 | 0.589855 |
| upward | LINEAR_EXP6 | 0.479544 | 0.427248 | 2510.2 | 0.956944 | 0.0000000 | 0.093519 | 0.000000 |
| upward | NEURAL_EXP6 | 0.479552 | 0.427255 | 2510.2 | 0.956944 | 0.0000000 | 0.094907 | 0.000000 |

Periodic6 is lowest aggregate scalar cost among tested methods (.601482) and has coverage .976736. Learned neural .611008, linear .613480; audit counts 1959.8/1934.2 vs 1024, coverage .893403/.887269. Neural 1.58% higher total cost vs Periodic6, linear 1.99% higher. Analytical .609703 better aggregate cost than either learned method. Neural slightly better than periodic6 in gradual regime only, .640975 vs .643339, but lower coverage (.923611 vs 1). FROZEN gradual slightly cheaper than periodic6 but nonzero true cap violation. Ex-post regime winner is not a deployable policy. Neural age>6 on 58.19% of monitored periods; linear 58.61%. Forced expiry restores age support and coverage .978241 for both but increases cost. Zero observed violation for all except frozen, so safety discrimination weak; no general safety guarantee. Local shadow gains did not transfer to longitudinal aggregate economics. Differences descriptive, not statistically confirmed. Family-paired differences vs Periodic6 (negative favors comparator; learned average over shared seeds):
```json
[
  {
    "regime": "all",
    "kind": "LINEAR",
    "n": 120,
    "win": 25,
    "tie": 0,
    "loss": 95,
    "mean": 0.01199852185751282
  },
  {
    "regime": "all",
    "kind": "NEURAL",
    "n": 120,
    "win": 25,
    "tie": 0,
    "loss": 95,
    "mean": 0.009526537373260457
  },
  {
    "regime": "all",
    "kind": "NEURAL_EXP6",
    "n": 120,
    "win": 12,
    "tie": 0,
    "loss": 108,
    "mean": 0.024206420796916504
  },
  {
    "regime": "all",
    "kind": "ANALYTIC",
    "n": 120,
    "win": 29,
    "tie": 0,
    "loss": 91,
    "mean": 0.008221626473992187
  },
  {
    "regime": "stable",
    "kind": "LINEAR",
    "n": 30,
    "win": 4,
    "tie": 0,
    "loss": 26,
    "mean": 0.012084667206056419
  },
  {
    "regime": "stable",
    "kind": "NEURAL",
    "n": 30,
    "win": 4,
    "tie": 0,
    "loss": 26,
    "mean": 0.011334142605973683
  },
  {
    "regime": "stable",
    "kind": "NEURAL_EXP6",
    "n": 30,
    "win": 2,
    "tie": 0,
    "loss": 28,
    "mean": 0.02562384676699776
  },
  {
    "regime": "stable",
    "kind": "ANALYTIC",
    "n": 30,
    "win": 5,
    "tie": 0,
    "loss": 25,
    "mean": 0.006604642632843627
  },
  {
    "regime": "abrupt",
    "kind": "LINEAR",
    "n": 30,
    "win": 9,
    "tie": 0,
    "loss": 21,
    "mean": 0.0006040411294421682
  },
  {
    "regime": "abrupt",
    "kind": "NEURAL",
    "n": 30,
    "win": 8,
    "tie": 0,
    "loss": 22,
    "mean": 0.002368848717346426
  },
  {
    "regime": "abrupt",
    "kind": "NEURAL_EXP6",
    "n": 30,
    "win": 7,
    "tie": 0,
    "loss": 23,
    "mean": 0.01059361297031094
  },
  {
    "regime": "abrupt",
    "kind": "ANALYTIC",
    "n": 30,
    "win": 9,
    "tie": 0,
    "loss": 21,
    "mean": 0.003325302607860553
  },
  {
    "regime": "gradual",
    "kind": "LINEAR",
    "n": 30,
    "win": 7,
    "tie": 0,
    "loss": 23,
    "mean": 0.0027271708348086668
  },
  {
    "regime": "gradual",
    "kind": "NEURAL",
    "n": 30,
    "win": 7,
    "tie": 0,
    "loss": 23,
    "mean": -0.002364068375114923
  },
  {
    "regime": "gradual",
    "kind": "NEURAL_EXP6",
    "n": 30,
    "win": 3,
    "tie": 0,
    "loss": 27,
    "mean": 0.030731231265049355
  },
  {
    "regime": "gradual",
    "kind": "ANALYTIC",
    "n": 30,
    "win": 7,
    "tie": 0,
    "loss": 23,
    "mean": 0.004009604522451568
  },
  {
    "regime": "upward",
    "kind": "LINEAR",
    "n": 30,
    "win": 5,
    "tie": 0,
    "loss": 25,
    "mean": 0.03257820825974402
  },
  {
    "regime": "upward",
    "kind": "NEURAL",
    "n": 30,
    "win": 6,
    "tie": 0,
    "loss": 24,
    "mean": 0.026767226544836653
  },
  {
    "regime": "upward",
    "kind": "NEURAL_EXP6",
    "n": 30,
    "win": 0,
    "tie": 0,
    "loss": 30,
    "mean": 0.02987699218530784
  },
  {
    "regime": "upward",
    "kind": "ANALYTIC",
    "n": 30,
    "win": 8,
    "tie": 0,
    "loss": 22,
    "mean": 0.018946956132813005
  }
]
```

## Next gate
REWORK G3.4c.5: do not simply tune neural architecture. Separate cost of monitoring acquisition from cost of route action, add budget/age/freshness contract as input, train under diverse causal behavior histories including genuinely stale ages and varying audit costs; estimate future value across multiple periods with no future audit information. Compare a targeted low-cost monitor plus periodic fallback, simple budgeted meta-planning, learned value of information and fixed baselines under matched budgets; evaluate hard risk/coverage feasibility before scalar cost. Need stress cases with binding risk constraints and natural prevalence kept separate, structural model mismatch, independent implementation/CI and actual INTACT/TPUT integration. GCG-H1–H4 remain unconfirmed; G4 not opened, no main merge.
