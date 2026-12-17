# G3.3c — Typed inverse action proposal pilot (2026-12-16)

Status DEVELOPMENT_TYPED_INVERSE_PROXY. Run node experiments/gcg01/g33/typed_intent.mjs. Exact function executed in V8 before commit; Node CLI and independent CI pending. No new confirmatory claims.

## Semantics

Standalone one-step diagnostic environment, not the existing sequential GO-ED-POMDP simulator: latent binary health and quality, five actions WAIT, CHEAP, EXPENSIVE, REPAIR_LIGHT, REPAIR_STRONG. Physical effect is prior bad-health probability minus predicted bad-health probability after the state transition, before observing any outcome. Epistemic effect is mutual information I(health_after; observation | belief, action), measured in bits, using entropy of the health marginal after transition minus expected posterior entropy. Tests have zero physical effect; unobserved repair has zero epistemic effect even if it changes health entropy. No sampled hidden state exposed. Goal is an explicit typed target expected effect, with penalty times positive shortfall plus action cost. WAIT is allowed, so infeasible or too expensive target attainment can rationally be forgone. Target/penalty independent of future realized observation; no hindsight leakage at goal inference. Repair feasibility explicitly checked. This is a soft target contract, not hard target attainment or full cumulative planning.

Local inverse examples cover each feasible action in each of two requested effect coordinates (type is not the true action class). Local epistemic target is realized entropy change, possibly negative, not expected information gain. Local physical target uses model-predicted expected physical effect, not observed physical truth; hybrid teacher-generated diagnostic, not empirical physical transition inverse. Source tag local/goal explicit, penalty zero for local. Multiple actions can produce identical effects; local action labels may be intrinsically ambiguous. In particular WAIT and tests may be identical in physical effect; repair and WAIT have zero epistemic effect. No claim of identifying a unique action law.

## Design

180 new parameter families: 110 train, 35 validation, 35 cost-shift, deterministic seed 202612166; history/observation seed 913300; 3 root beliefs and 3 reachable history depths per family. 5940 goal training rows, 9324 local auxiliary rows, 3780 evaluation rows. Fresh goal targets drawn uniformly .01-.65, penalties 2-12. Evaluation families now inspected; not confirmation. 45,576 assertions checked incl. probability conservation, expected effects, semantics, feasibility. Not independent test cases. 525 parameters, tanh MLP width 20, 20 input features, five action logits, 4185 Adam steps batch 64, seeds 91331/2/3. Both deployed operators receive the same explicit current belief, public config and desired contract, same nominal capacity/update budget. Shared trains on goal rows duplicated twice plus local rows (extra labels; fewer expected goal exposures per fixed steps). Goal-only trains on goal rows alone. Train-only normalization fitted using pooled training inputs including local examples for both. Comparison is shared vs goal-only, not a fully capacity/compute/label-matched comparison of separate specialized local and goal operators. No standalone local specialist trained. No encoder or JEPA latent learning in this increment; not upstream INTACT or a faithful reproduction.

## Results

| Split/type | Goal-only regret | Shared regret | Goal-only top2 regret | Shared top2 regret | Shared top2 optimum coverage |
|---|---:|---:|---:|---:|---:|
| validation physical | .007978 | .007767 | .000305 | .000335 | 99.12% |
| validation epistemic | .044926 | .043032 | .005745 | .003835 | 95.98% |
| shift physical | .053454 | .042593 | .006135 | .008008 | 94.64% |
| shift epistemic | .145359 | .051854 | .015011 | .006227 | 96.68% |

Regret relative to exact one-step goal-contract oracle after feasibility filter. Means across equally weighted families, goals and seeds. Top-2 verifier evaluates two feasible candidates with exact contract model (full mean feasible candidate count 4.714); reduction ~57.6% in candidate count only, not wall-clock or total compute. Top-2 oracle coverage allows ties. No safety claims (no terminal GO in this diagnostic); no latency measured. Shared shift epistemic regret reduction ~64.3% on mean, but substantial seed instability in goal-only (.07995/.30342/.05271) and shared (.07078/.05446/.03033). Shared wins all three paired shift epistemic seed means; physical shift wins only one of three, with worse top-2 regret and coverage than goal-only on physical shift. No statistical tests. No broad shared-operator superiority. Family paired means:
```json
[
  {
    "split": "validation",
    "type": "physical",
    "win": 16,
    "tie": 6,
    "loss": 13,
    "mean": -0.00021076161348960329
  },
  {
    "split": "validation",
    "type": "epistemic",
    "win": 20,
    "tie": 0,
    "loss": 15,
    "mean": -0.0018944936828260543
  },
  {
    "split": "shift",
    "type": "physical",
    "win": 19,
    "tie": 4,
    "loss": 12,
    "mean": -0.010861469631199475
  },
  {
    "split": "shift",
    "type": "epistemic",
    "win": 34,
    "tie": 0,
    "loss": 1,
    "mean": -0.09350505997816992
  }
]
```

## Next gate

CONTINUE, REWORK controls. Add matched goal exposures and matched local-label budget, separate specialist and balanced physical/epistemic heads, exact ambiguity-aware set or distribution target, held-out goal types and alternative cost/likelihood shifts. Integrate with history-derived latent representations and future multi-step goal predicates; distinguish realized local effects vs expected future targets. Do not select architecture using these inspected families alone. G3.4 next: common sequential benchmark, exact-model proposal verification with top-k/fallback and actual operation counts/latency incl. filter/inference, cumulative loss, unsafe GO, abstention and goal success. This one-step verifier is a preliminary proxy, not GO-ED-POMDP integration. Official INTACT Colab evidence remains separate; no claim about GPU progress. GCG-H1–H4 remain unconfirmed. Prior evidence preserved.
