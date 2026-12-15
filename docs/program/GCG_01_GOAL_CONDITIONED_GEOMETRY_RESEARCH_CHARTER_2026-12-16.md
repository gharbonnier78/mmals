# Goal-conditioned geometry for evidence-aware learning, planning and adaptive routing

**Research charter GCG-01 — v0.1 | 2026-12-16 | DRAFT / EXPLORATORY**

## 1. Purpose and scope

Investigate when learned latent representations and amortized intent-to-action operators preserve the distinctions necessary for goal-conditioned decisions under partial observability, evidence cost, hard constraints and changing regimes. Compare INTACT with GO-ED-POMDP and MMALS-TPUT at shared decision interfaces, rather than claiming that they are interchangeable algorithms. This is a parallel research track, not a change to RC2I, Geometry-MMALS G1 qualification, ED-POMDP Milestone 2R or the E4/EGFR evidence boundaries.

**RQ1 (primary):** At fixed information and resource budgets, can joint forward/inverse representation learning reduce online decision cost without materially increasing expected decision loss or constraint violations?
**RQ2:** Which information about hidden states, evidence quality, admissibility and goals must survive compression for actions to remain justified?
**RQ3:** Can a learned action proposal improve an explicit governed decision process, including acquisition, intervention, abstention and stopping?
**RQ4 (deferred):** Can contextual route selection and dual memory improve adaptation and retention across regime/goal changes?

Research contribution sought: a conditional, falsifiable account of decision-relevant representation sufficiency and the trade-off between amortized inference and explicit search. Novelty is not established by this charter; a structured literature review is required.

## 2. Source dossier and attribution

* Sun et al., INTACT: Isomorphic Intent-to-Action Learning for Search-Free World Models, arXiv:2607.26056v2, revised 2026-12-03, https://arxiv.org/abs/2607.26056v2 ; https://github.com/zju3dv/INTACT-JEPA . The shared action-law operator uses local physical and future-goal intents with shared input grammar, not a claim of pointwise latent equality or a universal linear difference vector. The authors report 95.61% macro success over four visual tasks and about 300x planner-side latency reduction relative to CEM; these are author-reported, task-specific results, not independently reproduced here. Pin exact source commit, version, weights, data and evaluation configuration before replication.
* Balestriero & LeCun, LeJEPA, arXiv:2511.08544v3, https://arxiv.org/abs/2511.08544v3 . Forward alignment and Gaussian regularization; not a guarantee of governance sufficiency.
* Klindt, LeCun & Balestriero, When Does LeJEPA Learn a World Model?, arXiv:2605.26379v2, revised 2026-11-09, https://arxiv.org/abs/2605.26379v2 . Linear identifiability under stated distributional and transition assumptions; no universal POMDP identifiability guarantee.
* Sun et al., SADL, arXiv:2611.21596v1, https://arxiv.org/abs/2611.21596v1 . Encoder-level anti-collapse regularizer; stability is not decision sufficiency. Optional ablation only.
* Beyond Action Prediction: Learning Search-Free Planning in Latent Space, arXiv:2610.23615, https://arxiv.org/abs/2610.23615 . HIJP is an adjacent comparator for search-free inverse-plus-forward planning; inspect version, authors and protocol during literature review.
* Internal: ED-POMDP Step 2.8 https://github.com/gharbonnier78/ed-pomdp/pull/10 ; Milestone 2R https://github.com/gharbonnier78/ed-pomdp/blob/main/docs/POST_STEP2_BET_REGISTER.md ; GO-ED-POMDP E4 v0.2 https://github.com/gharbonnier78/ed-pomdp/pull/14 (open conceptual extension, broad superiority unsupported); EGFR https://github.com/gharbonnier78/ed-pomdp/pull/15 (draft); MMALS-TPUT v1.1 https://github.com/gharbonnier78/mmals-tput/blob/main/README.md ; RC2O/TPUT bridge https://github.com/gharbonnier78/mmals-tput/blob/main/docs/RC2O_RL_MAPPING.md .
* Expand related work: POMDP belief sufficiency (Kaelbling, Littman & Cassandra 1998), state abstraction/bisimulation and predictive state representations, goal-conditioned imitation and hindsight relabelling, amortized planning, constrained POMDPs, uncertainty calibration, continual routing, offline RL coverage and selective prediction. These are review targets, not a completed survey.

## 3. Formal interface and scope separation

Let framing f fix system boundary, stakeholders, action catalogue, hard constraints, and admissible goals g. Hidden state s includes process state x and evidence-production quality q. History h contains observations, action history, provenance, remaining budget and time. The exact model belief b(s|h,f) is a reference when known; approximate inference is a separate ablation.

A learned statistic z=E(h,f) may support a forward transition model, observation prediction and a goal-conditioned proposal distribution Q(a|z,g,f). The actual INTACT construction must be reproduced before labelling any adaptation INTACT; a simple latent difference network is only an INTACT-inspired baseline. Goals may be target observations, structured predicates or utility/constraint contracts; they are not automatically equivalent. Acquisition actions update information and incur cost; physical interventions alter dynamics; routing actions select resources and may influence later observations; stopping/terminal actions commit, defer or abstain.

GO-ED-POMDP selects a feasible policy minimizing expected cumulative loss (terminal loss plus acquisition/intervention costs, with specified horizon), conditional on framing and goal. In a hybrid, a proposal distribution generates candidate actions; a separately specified verifier checks admissibility and evaluates risk/utility, with fallback to explicit planning and abstention. Hard constraints are not traded against lower average loss. MMALS-TPUT selects contextual routes to models, memory and tools; this affects cost and information available to the decision layer, not automatically the physical state.

No equivalence between latent Euclidean distance, Fisher-Rao belief geometry, energy-guided route geometry or action-law similarity is assumed. The appropriate comparison is at the induced decision and observation laws under shared contexts.

## 4. Initial theoretical result (worked counterexample, not an experiment)

A latent representation that predicts a performance signal perfectly need not preserve enough information for a governed decision. Construct a one-step system with observed history revealing q in {good,bad}, equal prior probability, constant performance signal x=0, actions GO and STOP. Loss: GO costs 0 for good and 10 for bad; STOP costs 1 in either state. A representation z=x merges both histories and is perfect for predicting x. A policy seeing q chooses GO for good and STOP for bad, expected loss 0.5. A z-only policy chooses STOP (expected loss 1 versus GO loss 5). Any randomization has loss at least 1. Thus prediction-perfect compression can incur excess decision loss 0.5 even with optimal downstream action selection. This is a constructed logical counterexample only; it is not evidence that INTACT fails.

A stronger candidate sufficiency condition for a finite-horizon problem: histories merged by z must share goal/framing, feasible action set, conditional immediate expected losses, and conditional distribution of the next compressed state for every admissible action. With matching terminal losses, induction on remaining horizon makes the optimal value and at least one optimal action invariant within each equivalence class. This is a proof sketch under exact conditions, not a novelty claim or a guarantee for learned approximations. Include time/budget in z or context. Approximate bounds and safety under model error remain open. Counterexample and proof sketch should receive independent review.

## 5. Hypotheses and falsification

All new empirical claims evidence_level=NONE, polarity=UNTESTED; status=PROPOSED. No claim promoted by document creation.

| ID | Hypothesis | Primary endpoint / falsification |
|---|---|---|
| GCG-H1 | Joint local/goal action-law training amortizes planning relative to matched forward search and goal-conditioned imitation. | End-to-end online latency superiority AND noninferior expected loss AND safety guard; failure on any criterion defeats joint claim. Training cost reported separately and amortized over explicit workloads. |
| GCG-H2 | Retaining evidence quality and ambiguity reduces regret in deliberately aliased POMDP conditions versus matched predictive-only compression. | Difference in loss in aliased vs observable regime (interaction); safety measured separately; no benefit or adverse effect rejects practical claim under specified conditions. |
| GCG-H3 | Propose-and-verify reduces online cost vs exhaustive governed search at acceptable loss and safety. | Candidate coverage of oracle-admissible optimal action, total cost, loss and unsafe action rates; count fallback costs and abstentions. |
| GCG-H4 | TPUT routing and dual memory improve adaptation/retention under regime shifts. | Deferred; compare to static router and replay at equal memory/compute/exposure budgets; reject if non-regression fails. |

Margins, sample sizes, statistical tests and primary estimands must be frozen after development pilots and before confirmatory access. Distinguish unsupported, inconclusive, and not-testable. Do not equate lack of statistical significance with noninferiority.

## 6. Study S0: first research-stage benchmark design

### S0a: reproduction, separate from comparison
Run official INTACT on a small supported task with upstream settings, recorded version/commit/environment, data and checkpoint hashes, independent seeds, hardware, direct and matched search modes. Record reported vs reproduced success, latency and resource accounting. A reduced reproduction is a smoke test, not a full replication. If assets/hardware unavailable, document blocker and label adapted implementation as inspired, not reproduction.

### S0b: minimal decision benchmark
Finite horizon (initial development proposal H=3), binary latent health x and evidence quality q, controlled prior, noisy cheap/expensive tests and a mitigation action. Available actions: cheap test, expensive independent test, mitigate, stop/GO, stop/NO GO, abstain; CONDITIONAL GO deferred until compensating controls are explicitly defined. Generate latent transitions and observation likelihood tables with fixed synthetic truth; impose independent test or correlated evidence regimes; include a no-intervention epistemic-only variant. Set goal contracts with distinct loss ratios and deadlines; held-out goals/regimes must not leak via relabelling. Include both state-changing and knowledge-changing actions, clear costs, and an observable-state diagnostic. Compute exact finite-horizon belief-tree oracle for each model, also give an oracle-aware feasible-action check for synthetic evaluation only. Never give hidden simulator variables to learned policies at deployment.

First define and unit-test transition/observation normalization, seed independence, impossible goal cases, aliased histories and feasible action masks. Use an illustrative loss matrix (unsafe GO 10, unnecessary NO GO 1, abstention explicit cost); freeze true costs and action semantics only after exploratory sensitivity analysis. For synthetic benchmarks, unsafe GO means actual latent bad at commit. Runtime guard can check action eligibility and estimated risk, not hidden truth. Reference oracle uses the model and observable history, not hidden true state.

### Baselines and experimental factors
B0 simple threshold/heuristic with evidence costs; B1 exact belief-tree GO-ED-POMDP-style policy; B2 forward JEPA-style representation plus explicit search; B3 matched goal-conditioned imitation network; B4 inverse-only learner; B5 jointly trained local/goal plus forward operator (INTACT-inspired until fidelity established); H1 B5 proposals + governed verifier, top-k and fallback; diagnostic oracle full observation only as upper-information reference. Hold observation history, training samples, parameter budgets where feasible, action catalogue, goals and feasibility rules constant. Avoid giving oracle policy labels only to one method; distinguish observational trajectories from expert demonstrations. Test sparse vs exploratory trajectory coverage, history vs current-only encoding, evidence-quality features, joint vs inverse-only, and goal-only supervision. TPUT and SADL are later isolated ablations; do not start with the full hybrid.

### Measurements
Primary: expected total loss, unsafe GO/constraint violations, online end-to-end decision latency. Secondary: goal success, regret relative to belief oracle, acquisition/intervention costs, abstention, action-boundary crossing, candidate coverage, Brier/ECE for calibrated probabilities where available, latent effective rank and aliasing, training compute, total lifecycle cost and fallback overhead. Compute energy only with measurement or labelled proxy. Report loss and safety by goal/regime, uncertainty intervals, failed runs, seeds, and paired comparisons on common environment scenarios. Episodes grouped by independent seed or environment family; do not treat correlated timesteps as independent.

### Data and governance
Development seeds new and disjoint from ED-POMDP historical headline seeds. Confirmatory seeds inaccessible until code/protocol freeze. Split by trajectory/environment family, with separate goal/regime holdouts and no evaluation-only true state in training inputs. All generated data synthetic and non-confidential. Pin environment, code, config, random seeds, hardware, results manifest and hashes. No industrial deployment, autonomous release authority, client data or LLM execution-path changes.

## 7. Gates and next deliverables

G0 research definition: this draft and counterexample; independent review pending.
G1 related-work gap and upstream reproducibility manifest; source versions pinned and replication criteria defined.
G2 executable S0 simulator + exact oracle + baseline tests; exploratory only.
G3 development comparison and mechanism diagnosis, including failure and cost; decide STOP/REWORK/CONTINUE.
G4 preregister new confirmatory study only if G3 justifies it; freeze thresholds, sample size, seeds and code.
G5 isolated TPUT routing/memory extension only after appropriate geometry gates and S0 value signal. Industrial shadow exploration later and separately governed.

STOP if no meaningful incremental value over simple baselines or unsafe behavior cannot be bounded; REWORK if simulator or representation fails validity checks or coverage inadequate; CONTINUE only for a bounded, reproducible effect with acceptable cost and safety. No gate passed merely by writing code or producing a positive narrative.

## 8. Prior evidence that must remain visible

ED-POMDP Step 2: 3,360 policy episodes, no terminal loss contrast survived Holm correction; 1,054/1,119 Brier-improving pairs retained identical terminal action (94.19%), descriptive post-hoc. CLM-VOI-001 remains NOT_SUPPORTED_STEP2. E4 broad goal-conditioned superiority unsupported; adaptive governance formal conditional claim untested empirically. TPUT C0 smoke is pipeline evidence, G1 variants not qualified, C2-C5 not claimed. A new model cannot retroactively repair these outcomes.

## 9. Decision and ownership

Incubate in MMALS Research Chronicle, with links to ED-POMDP and TPUT; later register reviewed source capsules, claim records and run manifests in MMALS Research Observatory under its schemas, after checking schema and review gates. No registry changes in this increment. Technical work owner: research maintainer; reviewer: independent human or separately evaluated reviewer; decisions on gate passage remain with maintainer. Next actionable increment: source fidelity manifest plus small deterministic simulator/oracle and tests, not an industrial integration or new mainline architecture.

**Status:** definition initiated; formal toy example derived on paper; no INTACT execution, no training, no benchmark runs, no independent review, no new empirical evidence.
