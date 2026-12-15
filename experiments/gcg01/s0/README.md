# GCG-01 S0 development increment — 2026-12-16

Status: G0 draft review pending; G1 source fidelity partial; G2 executable smoke only; G3-G5 not started. No empirical claim promotion. This is a standalone dependency-free JavaScript reference model, not an INTACT, JEPA, MMALS-TPUT or full GO-ED-POMDP implementation.

## Run

Node.js (modern version supporting optional chaining):
```sh
node experiments/gcg01/s0/s0.mjs > /tmp/gcg01-smoke.json
```
The function was executed in a V8 JavaScript isolate before committing; the exact function source was serialized into the module and its output recorded in development_smoke.json. Node CLI execution and CI are not yet independently verified. No GPU or confidential data required for S0b. The run exercises 488 assertions (including repeated normalization checks and deterministic seed replay), not 488 independent test cases.

## Model contract and decisions

Four latent states: (health good/bad, evidence reliable/degraded). Prior [0.35,0.15,0.35,0.15] in that order. Quality remains constant; tests do not change health; mitigation repairs bad health with probability 0.75 and no direct observation of repair. Cheap-test accuracy 0.85 in reliable states, 0.5 in degraded states (0.85 for all in clean regime); expensive-test accuracy 0.95 independent of quality. Observations conditionally independent given state; persistent latent quality creates dependence across cheap tests marginally. Costs CHEAP 0.08, EXPENSIVE 0.32, MITIGATE 0.38. Horizon 3 nonterminal steps, then terminal action. Goals release (unsafe GO 4, unnecessary NO_GO 2), assurance (10,1), strict (10,1 plus posterior risk cap 0.15). Abstain always costs 1.4. Correct terminal actions cost zero. Strict cap applies only to the model's estimated posterior, not realized safety. No-intervention regime shares degraded observation model and removes mitigation. All constants are illustrative development choices, not calibrated industrial values or preregistered margins.

Oracle enumerates every admissible action and reachable observation branch, applies Bayes update, and minimizes expected cumulative loss. Evaluation separately traverses actual latent-state paths conditional on the chosen history-dependent policy, then a seeded generative simulator samples state paths. Policies only use observable history and model prior. Restricted baselines are optimal within cheap-test-only or terminal-only action sets, not full implementations of prior ED-POMDP baselines. Tie-breaking uses fixed action order. Arithmetic is floating point; "exact" means exhaustive finite-tree enumeration, not symbolic rational calculation.

## Results (development only)

9 model/goal cells × 3 policies = 27 configurations; 10,000 sampled episodes/configuration, seed 721801; exact expectation is the main diagnostic, simulation is a smoke cross-check. The same seed is reused across configurations for replay; different policies consume different numbers of draws, so this is not a paired common-random-number experimental design. No p-values or claims of statistical significance.

| Regime / goal | Full oracle loss | Cheap-only loss | Terminal-only loss | Oracle first action |
|---|---:|---:|---:|---|
| clean / release | 0.34735 | 0.36265 | 1.00000 | CHEAP |
| clean / assurance | 0.35961 | 0.35961 | 0.50000 | CHEAP |
| degraded / release | 0.47000 | 0.72075 | 1.00000 | EXPENSIVE |
| degraded / assurance | 0.44988 | 0.50000 | 0.50000 | CHEAP |
| no intervention / release | 0.47000 | 0.72075 | 1.00000 | EXPENSIVE |
| no intervention / assurance | 0.44988 | 0.50000 | 0.50000 | CHEAP |

Strict equals assurance on all existing cells: cap nonbinding on optimal paths, although initial GO is correctly masked. Removing mitigation changes neither initial choice nor reported value in degraded cells. This is a design limitation, not evidence that mitigation is useless. In release/degraded, oracle unsafe-GO probability is 0.025 vs cheap-only 0.045375 and terminal-only zero (which never releases). Safety and loss must be reported jointly. Oracle <= restricted baseline by construction, so differences are not evidence of architectural superiority. A reported 0.43014 simulated loss vs 0.449875 exact loss for degraded/assurance warrants Monte Carlo uncertainty diagnostics before quantitative acceptance; no simulation agreement threshold was tested.

## Next gate: REWORK benchmark coverage before learned policies

- Add predeclared cells with binding safety cap, strictly optimal mitigation, goal reversal, meaningful abstention, impossible targets and explicit heterogeneous evidence costs. Validate intended mechanisms and action frequencies, not just first actions.
- Audit belief equivalence/aliasing: same marginal health but different quality beliefs, compare optimal action/value and information-acquisition consequences.
- Add independent oracle verification (e.g. explicit policy enumeration at H=1/2 or alpha-vector calculation), stronger sampling tests with uncertainty intervals, explicit exogenous streams if paired comparisons desired, and CI. Seed 721801 is development only. No reuse of historical ED-POMDP confirmation seeds.
- Freeze source/config manifest for the upstream run and implement matched goal-only, inverse-only, shared local/goal and forward-search comparators with matched data access. Define local and goal intents for epistemic vs intervention actions explicitly; no use of true hidden state in deployment inputs.
- Only then run learning pilot. TPUT and SADL deferred to isolated ablations.

## G1 source fidelity and upstream reproduction checklist

Checked 2026-12-16: https://arxiv.org/abs/2607.26056v2 (revised 2026-12-03); https://github.com/zju3dv/INTACT-JEPA (public README, mutable main); https://arxiv.org/abs/2610.23615v1 (HIJP); https://arxiv.org/abs/2605.26379v2 (LeJEPA identifiability). INTACT uses shared action likelihood with local successor and future-goal intents; local successor gradients attached, future goal endpoint detached. Four-slot grammar includes current latent, intent displacement, elementwise interaction and previous-action embedding. No direct alignment of intent displacements. HIJP uses future-goal relabeling and forward consistency; include as related comparator in literature review. Identifiability theorem's assumptions do not automatically hold for binary hidden states and degraded evidence.

Official upstream README specifies Ubuntu 22.04 / Python 3.10 / PyTorch 2.6.0 / CUDA 12.4, PushT and other LeWM datasets, checkpoint manifests, modes Direct/CEM/Guarded A and corrected causal history. Start with one task PushT; use same checkpoint for direct vs CEM vs guarded and same reset seeds/protocol. Official vs CLEAR-LeWM scoring must be separate. Upstream smoke checks optimizer path only; checkpoint evaluation is distinct from training replication. Use official instructions, not a bespoke substitute:
```sh
git clone https://github.com/zju3dv/INTACT-JEPA.git
cd INTACT-JEPA
git rev-parse HEAD # record before execution; pin exact commit
bash scripts/install.sh cu124
source .venv/bin/activate
cp .env.example .env
# configure dataset and output paths; source fleet_env and verify CUDA/data
source scripts/fleet_env.sh
"$INTACT_PYTHON" scripts/verify_install.py --require-cuda
"$INTACT_PYTHON" scripts/verify_data.py
CUDA_VISIBLE_DEVICES=0 bash scripts/train.sh goal pusht --smoke --run-name gcg01_smoke
```
Before accuracy run record git SHA, dataset and checkpoint hashes, config, evaluator, reset seeds, history mode, hardware, CUDA/SDPA, training provenance, all results and failures. Exact upstream git SHA unavailable from web inspection; dataset/checkpoint bytes not downloaded or verified. Upstream reproduction NOT_RUN; no validated fidelity or novelty claim. G1 literature review incomplete. No industrial application authorized.
