# G3.3a — History bottleneck proxy study (2026-12-16)

Status DEVELOPMENT_LATENT_PROXY_ONLY. Run `node experiments/gcg01/g33/history_latent.mjs`. Executed the serialized function in V8 before committing; Node CLI and independent CI remain pending. Results are exact expectations under the synthetic model, not real system observations, and no new confirmatory claims. Official INTACT Colab run is a separate workstream; this experiment does not depend on its completion.

## Design

135 new parameter families: 85 train, 25 validation, 25 cost shift; deterministic seed 202612164, history seed 803300. Training root + two sampled reachable histories through horizon three per context: 1785 rows (duplicates possible). Three initial information contracts: reliable known, degraded known, pooled quality. Inputs are initial public prior risk, observed quality-context indicator, mixture weight if pooled, public goal/model/horizon, and padded chronological action-observation history. No posterior belief or oracle label enters encoder or decoder as a feature. The guard still has exact Bayesian belief for admissibility; thus this is a learned proposer with an external exact-model guard, not independent belief estimation or safety certification. Initial quality may be observed in the known contexts; it is not sampled latent truth. All methods share public context bypass to the decoder; six-dimensional bottleneck is not the full decision state. 36 input features, 222 encoder parameters, 400 nominal pretraining head parameters, 120 fresh linear decoder parameters. Same initialization seeds 80331/2/3, train-only standardization, 45 epochs for each trained encoder and 45 for common frozen-encoder Q decoder, Adam .003, batch 48. R0 skips pretraining, so compute not matched to R1–R4. 23,457 assertions passed; not independent test cases. Public goal/model features also enter encoder. No timing measured.

R1 predicts exact teacher probabilities for eight selected action-conditioned positive-observation events over one or two steps, including after repair when allowed. These counterfactual predictive targets are fixed horizon, independent of remaining decision budget. They do not reconstruct the full observation law or constitute JEPA. R2 imitates oracle action with cross entropy; does not implement inverse dynamics or shared local/future intent, so not INTACT. R3 averages predictive MSE and admissible log1p Q MSE, R4 Q-only. R0 random frozen encoder. All five train a new Q decoder on the same labels; total supervision differs by pretraining objective, so R3 vs R1/R2 is not a pure matched-information ablation. R3 vs R4 isolates adding prediction to Q supervision at fixed nominal parameter count and epochs, but loss scale/gradient effects differ. No raw-history/uncompressed Q baseline, learned guard, predictive probe accuracy or independent geometric diagnostics yet. Those omissions limit conclusions.

## Results (mean over three seeds, equal families and three equally weighted contexts)

| Model | Validation regret | Shift regret | Shift total loss | Shift unsafe GO | Shift action cost |
|---|---:|---:|---:|---:|---:|
| R0 | .376135 | .603155 | 1.006330 | .041901 | .495874 |
| R1 | .180627 | .179321 | .582496 | .013425 | .381857 |
| R2 | .150753 | .292068 | .695243 | .019712 | .447364 |
| R3 | .146913 | .134499 | .537674 | .014816 | .320237 |
| R4 | .149456 | .146173 | .549348 | .016110 | .334974 |

Oracle loss .446759 normal / .403175 shift. Risk is unconditional unsafe GO probability per episode, not conditional failure given GO. Regret is full closed-loop expected loss minus exact oracle, not root action regret. R3 shift regret 25.0% lower than R1 and 54.0% lower than R2 on average, but 8.0% lower than R4 only; R3 beats R4 on just 1/3 matched shift training seeds (R3 .101682/.184496/.117319 vs R4 .162760/.182809/.092951). R1 has lower unsafe-GO probability than R3 on shift; R3 is not uniformly superior on safety. R2 degrades under cost shift, consistent with G3.2 classification sensitivity; mechanisms remain untested. All seeds share families; no statistical significance or confirmatory inference.

Paired family summaries (mean over seeds within each family, lower R3 regret = win; ties tolerance 1e-9):
```json
[
  {
    "split": "validation",
    "comparator": "R1",
    "n": 25,
    "win": 15,
    "tie": 3,
    "loss": 7,
    "delta": -0.033714242290905555
  },
  {
    "split": "validation",
    "comparator": "R2",
    "n": 25,
    "win": 15,
    "tie": 1,
    "loss": 9,
    "delta": -0.00383990804980798
  },
  {
    "split": "validation",
    "comparator": "R4",
    "n": 25,
    "win": 11,
    "tie": 4,
    "loss": 10,
    "delta": -0.0025433794213598317
  },
  {
    "split": "shift",
    "comparator": "R1",
    "n": 25,
    "win": 18,
    "tie": 6,
    "loss": 1,
    "delta": -0.04482172147100604
  },
  {
    "split": "shift",
    "comparator": "R2",
    "n": 25,
    "win": 25,
    "tie": 0,
    "loss": 0,
    "delta": -0.1575687220367659
  },
  {
    "split": "shift",
    "comparator": "R4",
    "n": 25,
    "win": 15,
    "tie": 5,
    "loss": 5,
    "delta": -0.011674080280795786
  }
]
```

## Next work and gate

CONTINUE, but no architecture winner. Before comparing actual JEPA/INTACT, freeze a new development experiment with (1) raw-history uncompressed value baseline and full-belief reference on same families; (2) compare predictive probe accuracy, belief reconstruction, rank/collapse and action-boundary aliasing, using common held-out diagnostics; (3) define local action intent and future goal intent with separate physical vs epistemic predicates, no invalid hindsight relabelling; (4) inverse-only/shared operator and forward consistency with matched trajectory data, capacity and supervision; (5) compare exact-model top-k verification and fallback with computation accounting and full rollout metrics. Do not select based on the already inspected families. GCG-H1–H4 remain NONE/UNTESTED as new empirical claims. G3.3a is a proxy pilot only; G3.3b actual latent predictive/inverse architecture and G3.4 verification not executed. INTACT upstream replication pending user Colab evidence. No changes to frozen ED-POMDP/MMALS claims.
