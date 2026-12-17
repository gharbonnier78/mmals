# G3.3b — geometry and non-bottleneck references (2026-12-16)

Status DEVELOPMENT_GEOMETRY_PROXY_ONLY; exploratory, not confirmatory. Run `node experiments/gcg01/g33/geometry_pilot.mjs`. Exact function executed in V8 before commit. Node CLI and independent CI remain pending. Upstream INTACT Colab evidence independent of this work; no official INTACT/JEPA/HIJP training claimed.

## Design

New synthetic parameter families with seed 202612165; 85 train, 25 validation, 25 cost shift; training history seed 813300. Three initial information contracts, sampled reachable action-observation histories, 1785 training rows; held-out diagnostic behavior seed 813399, 300 histories per evaluation split (25 families x 3 contexts x 4 horizons). Training seeds 81331/2/3. Same six-dimensional encoders R0-R4, 45 pretrain epochs (except random R0) and 45 common frozen Q-probe epochs as G3.3a. Added RAW: normalized uncompressed input history plus public context, linear Q decoder (300 parameters); BELIEF: exact four-coordinate posterior plus context, linear Q decoder (108 parameters). Latent decoders have 120 parameters, with learned encoder and pretraining head additional. References do not match capacity, information, supervision or total compute; RAW is a simple linear reference, not a strong end-to-end nonlinear history network. BELIEF uses the correct model, hence privileged sufficient statistic rather than realistic learned representation. All policies use exact Bayesian posterior for admissibility and common full closed-loop evaluation. 21 decoder fits (15 latent, 6 references); only 12 encoder pretrains, not 21 independently learned representations. 38,411 assertions passed, not independent test cases. No timing measured.

## Policy results

| Representation | validation regret | cost-shift regret | shift unsafe GO |
|---|---:|---:|---:|
| R0 | .611366 | .446844 | .008601 |
| R1 prediction | .265043 | .135902 | .003980 |
| R2 imitation | .249485 | .216198 | .003906 |
| R3 prediction + Q | .213591 | .132818 | .003855 |
| R4 Q only | .219053 | .139017 | .004225 |
| RAW linear | .270779 | .195102 | .001867 |
| BELIEF linear | .138427 | .086005 | .007999 |

R3 lowest mean among latent variants in both splits, but R3 vs R1/R4 shift advantages small (2.27% and 4.46%). R3 vs R4 shift better in two of three seeds; no stable winner across studies and no significance claims. BELIEF has much lower regret, but larger unconditional unsafe-GO probability than R3 on shift. Compare loss, release rate, abstention and actual unsafe GO jointly. Lower unsafe GO not necessarily better safety policy. RAW lower unsafe GO than R3 but higher regret. No conclusion that compression itself improves generalization: model classes and training supervision differ.

Paired family effects, averaging each family's three training-seed differences first (R3 minus comparator regret; negative = R3 better; ties within 1e-9):
```json
[
  {
    "split": "validation",
    "comparator": "R1",
    "n": 25,
    "win": 18,
    "tie": 1,
    "loss": 6,
    "delta": -0.051452555238278325
  },
  {
    "split": "validation",
    "comparator": "R2",
    "n": 25,
    "win": 16,
    "tie": 0,
    "loss": 9,
    "delta": -0.03589458858382684
  },
  {
    "split": "validation",
    "comparator": "R4",
    "n": 25,
    "win": 15,
    "tie": 1,
    "loss": 9,
    "delta": -0.005462653743057262
  },
  {
    "split": "validation",
    "comparator": "RAW",
    "n": 25,
    "win": 19,
    "tie": 0,
    "loss": 6,
    "delta": -0.05718807286420093
  },
  {
    "split": "validation",
    "comparator": "BELIEF",
    "n": 25,
    "win": 6,
    "tie": 2,
    "loss": 17,
    "delta": 0.07516384383187438
  },
  {
    "split": "shift",
    "comparator": "R1",
    "n": 25,
    "win": 9,
    "tie": 5,
    "loss": 11,
    "delta": -0.0030836982298309158
  },
  {
    "split": "shift",
    "comparator": "R2",
    "n": 25,
    "win": 20,
    "tie": 3,
    "loss": 2,
    "delta": -0.08337981958336166
  },
  {
    "split": "shift",
    "comparator": "R4",
    "n": 25,
    "win": 10,
    "tie": 4,
    "loss": 11,
    "delta": -0.006198652334087708
  },
  {
    "split": "shift",
    "comparator": "RAW",
    "n": 25,
    "win": 16,
    "tie": 4,
    "loss": 5,
    "delta": -0.062284274249414004
  },
  {
    "split": "shift",
    "comparator": "BELIEF",
    "n": 25,
    "win": 2,
    "tie": 3,
    "loss": 20,
    "delta": 0.046812759295932975
  }
]
```

## Geometry and representation diagnostics

Participation rank = trace(C)^2 / trace(C^2) for centered latent covariance C. This is a second-moment effective dimension, not numerical matrix rank or entropy effective rank; varies with sampling distribution. Also report total variance and minimum marginal standard deviation. All five latent models retain nonzero variance, so no complete constant-output collapse observed on these histories; this does not exclude dimensional, functional or local collapse. Fit fixed ridge probes on train-only latent + public context to reconstruct exact beliefs (coordinate RMSE; not calibrated simplex probabilities) and eight teacher predictive-event probabilities. Predictive probe training includes slots for prohibited repair counterfactuals but evaluation masks them; disclose this as diagnostic limitation. No independent prediction data. Probes include bypass context, not latent-only; a context-only control is missing.

| Model | Shift participation rank (max 6) | Shift belief RMSE | Shift prediction RMSE |
|---|---:|---:|---:|
| R0 | 4.511 | .27010 | .18114 |
| R1 | 3.587 | .16394 | .08861 |
| R2 | 4.302 | .26836 | .12457 |
| R3 | 3.085 | .22067 | .09381 |
| R4 | 3.500 | .26506 | .10120 |

R1 retains more linearly decodable belief and prediction information than R3, yet R3 has slightly lower average shift regret. R0 has highest participation rank but worst decision regret. Neither high rank nor accurate reconstruction alone establishes decision sufficiency. Lower rank for R3 does not prove desirable minimality. R3 validation rank 2.446 vs R1 3.194, shift 3.085 vs 3.587. In the fixed known-reliable vs known-degraded root pairs (same initial risk, public model, goal, horizon), cross-regret is the symmetric cost of swapping optimal first actions while assuming optimal continuation. Compare Euclidean latent distance normalized by sqrt(trace(C)). On normal validation R3 has distance/cross-regret Pearson correlation ~0.260, R1 ~0.124, R4 ~0.099 (means over seeds, descriptive, not significant). In cost-shift all 25 controlled root pairs have zero positive cross-regret: distance/regret correlation undefined and no positive-cross-regret distance group. This is a mechanism coverage failure, not evidence that decision geometry generalizes. Do not repair or discard these inspected results. Design a new targeted development set with positive cross-regret at multiple reachable histories and shifts; report prevalence in natural sampled families separately.

## Decision and next work

CONTINUE, REWORK diagnostic coverage. No architecture winner. Add nonlinear full-history Q control, context-only and latent-only probes, matched capacity and training-cost comparisons, conditional distance metrics (goal, history and admissibility), uncertainty calibration, matched policy rollouts. Define physical intent vs epistemic intent explicitly before inverse architecture: physical target state/observable predicate, epistemic target evidence distribution or posterior predicate, terminal action contract; hindsight goals cannot leak hidden state or counterfactual future information at deployment. Build separate inverse-only and shared local/future intent operators on matched sampled trajectories, then a predictive consistency variant; distinguish INTACT-inspired from faithful upstream. G3.4 verification study still pending. GCG-H1-H4 unchanged; no claim promoted, no modifications to frozen ED-POMDP/MMALS evidence.
