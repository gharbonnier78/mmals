# GCG-01 — Independent scientific review

Reviewer: Claude (Anthropic, model Opus 5.5), second evaluator, AI. Date: 17 December 2026 (UTC).
Reviewed object: PR #4, commit `d5e1a5ae4f88e357c615566132119086c7e35e99`, directory `experiments/gcg01/`.

Key statements carry a label. **[V]** = verified in this review, by execution, recalculation or reading of the code; the result file is named where there is one. **[I]** = interpretation of the reviewer. Finding numbers (SR-xx, RR-xx) refer to [FINDINGS_REGISTER.csv](FINDINGS_REGISTER.csv).

## 1. Result in brief

The numbers are right. The benchmark, as built, cannot answer the question the programme asks.

- **Calculation is sound.** The oracles, the MILP optima, the bounds, the intervals and the statistical tests survive independent re-implementation. No data leakage was found.
- **The sequential benchmark contains an action that is never useful.** Without it the horizon has no effect, and several "strong comparators" become the exact solution. Of the two favourable signals for a learned search order, one disappears and the other shrinks from 58% to 24%.
- **The learned representations of axis B have not learned the task.** In 10 of 13 test cells all of them do worse on average than deciding immediately. Differences between them say nothing about geometry.
- **Experiment S-E does not compare geometries.** It compares which subspace is kept; the metric information is cancelled before use.
- **No JEPA and no INTACT model has been trained.** The charter's hypotheses H1–H4 remain untested, as the project itself states. No novelty is established, which the project also states.

Negative results are reported honestly. Three of them are attributed to the wrong cause (section 7).

## 2. What was asked, and what was done

The charter (15 December, 18:05) asks whether a learned, goal-conditioned representation can speed up a decision without losing the distinctions that justify it. It sets four hypotheses, gates G0–G5 and a stop rule: stop "if no meaningful incremental value over simple baselines". The qualification hold came 39 hours later, after 157 commits.

| Phase | Content | What it established |
|---|---|---|
| S0–S0.3 | Small POMDP with hidden health and evidence quality; exact oracle | Erasing evidence quality costs nothing at horizon 0 and changes value in 55, 88 and 102 of 180 families at horizons 1, 2 and 3 |
| G3.1–G3.3 | Learned imitators, history encoders, geometry probes | First adverse results under cost shift; richer belief input can hurt |
| G3.4a–c.2 | Learned proposals against pruning, larger catalogues, costly evaluators | Little or no gain over classical pruning or an analytic proxy |
| G3.4c.3–c.5e | Calibration, drift monitoring, routing, robust meta-POMDP | Useful classical references, outside the charter's question (the project says so) |
| 5f.1–5f.4d | Static allocation and MILP; axis A (planning) and axis B (representation) | Classical methods ahead; mixed effects of pair regularisation |
| S-A–S-F, E1/E2, A/E/F | Spectral transfer: CCA, nuisance, goals, kernels, graph sampling | Correct textbook facts and first pilots |

JEPA, INTACT, GO-ED-POMDP and MMALS are treated here as independent sources. Their convergence is not used as a criterion.

## 3. Blocking findings

### 3.1 Waiting is never useful, so the horizon does nothing (SR-01)

**[V]** The Python POMDP of axes A, B and S-E offers GO, HOLD, WAIT, AUDIT and MITIGATE. Over the 18,240 decision nodes reachable from the axis B test families, WAIT is optimal in none. It always loses by at least 0.025, its own cost. Nothing in the model rewards waiting: health only degrades, the audit budget never refills, and deferral earns nothing. The same holds at the root of every axis A and catalogue family tested. This is a numerical fact on these families, not a theorem. (`results/audit_benchmark.json`)

**[V]** Once AUDIT and MITIGATE are limited to a budget B, extra horizon is therefore inert. On 240 cases the values and the optimal actions at H=4 or 5 with B=3 are exactly those at H=3.

**[V]** Axis A measures search effort, and most of that effort is spent expanding WAIT. The exact planner of 5f.3c visits 621 states at H=5 and 83 at H=3, for the same answer. Re-running the project's own branch-and-bound at H=3 gives zero regret in all eight capped cells. Four of them:

| 5f.3d, classical BOUND planner | Cap | Regret, as published | Regret at H=3 | States, as published | States at H=3 |
|---|---:|---:|---:|---:|---:|
| H=4 matched | 64 | 0.1365 | 0 | 66.7 | 70.6 |
| H=5 matched | 64 | 0.0197 | 0 | 64.0 | 59.8 |
| H=5 matched | 256 | 0.0045 | 0 | 257.6 | 68.7 |
| H=5 goal shift | 256 | 0.0148 | 0 | 214.7 | 57.1 |

The learned root order beat BOUND in four of the eight capped cells, most clearly at H=5, cap 256 (0.0017 against 0.0045 matched; 0 against 0.0148 shifted). That was one of the two favourable signals for learning in axis A; section 3.3 covers the other. At the effective horizon nothing is left to gain: BOUND is exact in all eight. (`results/audit_effective_horizon.json`)

**Correction.** Remove WAIT, or give waiting a real value (information that arrives with time, a refilled budget, a cost of premature commitment). Report the effective depth of every benchmark.

### 3.2 Learned representations do not reach a trivial rule (SR-03)

**[V]** The rule TERMINAL takes the cheaper admissible option between GO and HOLD at once. It needs only quantities that the networks already receive. It was the B0 control of G3.1 and G3.2, and the project's own comparison contract names it. It then disappeared from every later study of representations, without a stated reason. Evaluated on the same test families (`results/audit_trivial_controls.json`):

| Campaign, regime | TERMINAL | Best learned | One-step look-ahead (MPC1) |
|---|---:|---:|---:|
| 5f.4a matched | 0.0829 | 0.0943 | 0.0137 |
| 5f.4b matched / goal / audit | 0.0754 / 0.0121 / 0.0133 | 0.0747 / 0.0213 / 0.0476 | 0.0055 / 0.0044 / 0.0002 |
| 5f.4c matched / goal / audit | 0.0596 / 0.0149 / 0.0024 | 0.0557 / 0.0152 / 0.0639 | 0.0041 / 0.0018 / 0.0016 |
| 5f.4d (regenerated) matched / goal / audit | 0.0664 / 0.0123 / 0.0098 | 0.0819 / 0.0253 / 0.0344 | 0.0200 / 0.0027 / 0.0000 |
| Supplement matched / goal / audit | 0.0673 / 0.0140 / 0.0153 | 0.0378 / 0.0151 / 0.0159 | 0.0145 / 0.0027 / 0.0000 |

In 10 of these 13 cells every learned mode is worse on average than TERMINAL; in 5 the 95% interval against the best learned mode excludes zero. Learning is better with an interval excluding zero in one cell, the supplement's matched regime. The best learned mode is chosen after the fact, which favours learning. S-E does better: there the best learned mode beats TERMINAL on average in 7 of 9 cells, 4 of them with an interval excluding zero. Across axis B and S-E together, no learned mode beats MPC1 in any of 22 cells (direct decisions, without exact verification).

**[I]** In axis B, comparing JOINT, Q and JOINT_PAIR therefore compares models that have not learned the task. Under-training is a plausible cause (two stages of 35 to 45 epochs, 400 to 1,200 rows); it was not tested here.

**Correction.** Put TERMINAL, MPC1 and the exact planner in every table. Require learned policies to beat TERMINAL before any statement about representations.

### 3.3 Comparators that are exact by construction, and one that is penalised (SR-02)

**[V]** In E1 the budget is 1. Since waiting is useless, a one-step look-ahead *is* the exact planner. "MPC1 optimal in 900/900" is an identity, not a sign that the test is "too easy". In E2, in the E part of A/E/F and in axis B the budget is 2, so a two-step look-ahead is exact (zero regret everywhere). The reports show MPC1, sometimes MPC3, and never mention that MPC2 is exact.

**[V]** In the enlarged catalogue, the ranking pass of MPC2 already returns the exact solution. The harness then charges it for evaluating one branch again:

| 11 actions, E1-A | States | Regret | Certificate possible |
|---|---:|---:|---|
| MPC2 as reported | 491.3 | 0 | no |
| Exact solution (= its ranking pass) | 270.8 | 0 | yes |
| LEARNED + one exact branch | 206.0 | 0 | no |

The published saving of 58% becomes 24% against a planner that is exact and can certify its answer. In A/E/F, with 7 actions and cap 128, MPC2 knew the exact solution after 110 states in all 16 families. It was interrupted while recomputing it. Four families were then charged a loss, hence the reported mean regret of 0.0501. The report notes that MPC2 can exhaust its budget on ranking; it does not note that this ranking was already the solution. (`results/synthesis_learned_vs_control.json`)

### 3.4 S-E compares subspaces, not geometries (SR-04, SR-05, SR-06)

**[V]** I re-implemented E2 without using any kernel eigenvalue. All 24,300 archived records are reproduced, with a maximum difference of 4·10⁻¹⁶. The reason is simple: each coordinate is divided by its standard deviation, which cancels the spectrum. Distances, tempering and metric structure never reach the decision. (`results/independent_SE.json`)

**[V]** A plain *linear* ridge on the raw history holds its ground. In 30 comparisons (5 targets, 3 regimes, 2 planners, k=2), no spectral target is better with a 95% interval excluding zero, and five are worse. These intervals rest on 5 independent blocks. Their half-width is about 60% of the reference regret, so moderate effects cannot be seen either way.

**[V]** The temporal CCA control is degenerate. Twelve canonical values exceed 0.997 because the contract, the prior and the first audit are repeated in both views. Time-constant inputs explain 87% to 100% of its first six coordinates. The report suspected this; it is the dominant effect.

**Missing control.** The same kernel encoder regressed directly on the action values, without a spectral target.

### 3.5 The information contract leaves no room for a learned proposer (SR-08)

**[I]** At decision time every learned policy receives the exact admissibility mask, computed from the exact belief. The exact model is thus available, and an exact plan costs at most a few hundred states, a few milliseconds. A learned proposer can only win where the model or the belief is unknown or expensive. G3.4b reached this conclusion on 16 December. G3.4c.2 then tried a costly evaluator; axes A and B went back to an exact and cheap model. H1 and H3 cannot be supported in this setting, whatever the network.

## 4. Assessment by qualification point

| Point | What was verified | Verdict |
|---|---|---|
| S0 / S0.3 oracle | 2,160 values and actions re-solved in exact rational arithmetic, in another language: 0 different action, max difference 4·10⁻¹⁶ | PASS |
| S-A linear CCA–JEPA | QR-based CCA instead of whitening: same correlations (6·10⁻¹⁵) and same loss identity (4·10⁻¹⁴) on 80 configurations; 4,000 direct searches never go below the theoretical minimum | PASS, as an identity |
| S-B, S-C nuisance | Reproduced. The headline values follow from closed forms without any experiment | PARTIAL |
| S-D goal change | Reproduced. Two known goals, both linear in two coordinates: sufficiency holds by construction | PARTIAL |
| S-E geometries | Section 3.4 | REWORK |
| S-F sampling and truncation | 400 projection rows (9·10⁻¹⁵) and 2,852 of 2,880 sampling rows (5·10⁻⁹) re-implemented, same decisions; known theory, fragile means | PARTIAL |
| Axis A, static allocation | 30/30 optima proved by a different solver (CP-SAT), max difference 9·10⁻¹⁶ | PASS |
| Axis A, sequential benchmark | Oracle and lower bound correct; sections 3.1 and 3.3 | REWORK |
| Axis A, learned ordering | Section 5 | FAIL |
| Axis B, representations | Section 3.2 | REWORK |
| G3.4c.3–c.5e, 5f.1a classical | Replays identical; 3,300 Fisher p-values and 90 robust-policy evaluations re-implemented | PASS |
| JEPA and INTACT | Installation evidence only; no training, no evaluation | NOT VERIFIED |
| Novelty and related work | Section 6 | REWORK |

Three precisions on this table.

- **S-A is correct and limited.** It holds for two separate linear encoders under hard whitening. It says nothing about a shared encoder, a soft regulariser, a nonlinearity or a trained model. "Validation of linear JEPA" overstates it; "check of the CCA identity" is accurate.
- **S-B and S-C are illustrations.** With one latent dimension and a nuisance of correlation 0.99, the decision is a coin flip. The expected regret is E|o|/2 = 0.3989; the report finds 0.3998. The supplement's 0.5026 is predicted at 0.5.
- **S-F is right but needs robust summaries.** The published mean error of 7,285 for random designs at 8 modes comes for 79% from one signal out of 40; the median is 5.27. Another 28 rows have a condition number above 10⁸, and for two of them the value depends on the solver. Medians, or a filter on conditioning, should replace these means.

### Hypotheses after this review

None is promoted. The statuses agree with those the project gives itself, except ST-H4.

| Hypothesis | Closest evidence in the repository | Status |
|---|---|---|
| GCG-H1: joint local/goal training amortises planning | No such model was trained; learned proposers only (section 5) | Untested; cannot be supported under the present information contract (3.5) |
| GCG-H2: keeping evidence quality reduces regret when states are aliased | S0.3 shows that evidence quality has value in the model. The charter's endpoint, aliased against observable regime, was never computed | Untested as specified |
| GCG-H3: propose, then verify, costs less at acceptable loss | Adverse or unconfirmed pilots (section 5) | Not supported so far; cannot be under the present contract (3.5) |
| GCG-H4: TPUT routing and dual memory | Deferred by the project | Untested |
| ST-H1: a predictable nuisance can displace the task | S-B and S-C; closed form | True as a constructed example |
| ST-H2, ST-H3: goal-conditioned compression, goal switches | S-D; two known goals, linear setting, no unseen goal | Shown in that setting only |
| ST-H4: belief and history geometry | S-E | The project calls it exploratory; as built, S-E cannot inform it (3.4) |
| ST-H5: a specific MMALS contribution | None | Untested |

## 5. Learned component against the strongest non-learned control

Same information on both sides. Values are read from the archived JSON. (`results/synthesis_learned_vs_control.json`)

| Campaign | Result | Outcome |
|---|---|---|
| G3.4a | 1.9% and 6.5% fewer recursive evaluations at equal loss; no timing | Small saving |
| G3.4b | 65%, 6% and 3% slower at H=1, 3, 5, at equal loss | Control better |
| G3.4c.1 | Regret 0.0027 against 0.0045, then 0.0021 against 0.0006 under shift; 6.6 times slower | Mixed, dearer |
| G3.4c.2 | Regret 0 against 0.0010, then 0.0129 against 0.0113 under shift; more queries | Mixed, dearer |
| G3.4c.3 | Bayesian shrinkage better in 3 of 4 settings | Control better |
| G3.4c.5a, then 5b | Local regret 0.0074 against 0.0130; closed-loop cost 0.6110 against 0.6015 | Local gain lost in closed loop |
| 5f.3a | Gap to the optimum 2 to 10 times that of Greedy, and slower | Control better |
| 5f.3b | 0 wins, 37 ties, 11 losses against the marginal order | Control better |
| 5f.3c | 2 wins, 87 ties, 7 losses against MPC2 | Control better |
| 5f.3d | Advantage at H=5, cap 256, gone at the effective horizon | Artefact |
| Supplement A | MPC2 better in 3 of 4 cells | Control better |
| E1-A | Regret 0 with 7 and 11 actions, like the exact planner, in 16% and 24% fewer states but without a certificate | Small saving |
| A/E/F part A | 16 new families: same regret as MPC1 in five settings of six | Saving not confirmed |
| Axis B, S-E | MPC1 better in 22 of 22 cells | Control better |

**[I]** The charter's stop rule applies to the learned ordering of root actions (SR-10). The static variant was rightly stopped on 16 December. The sequential one stays at REWORK in the register. Yet in eleven campaigns on learned proposals, no gain survives both a stronger control and the next campaign. The A/E/F report itself advises to stop tuning this small benchmark. I recommend STOP for this hypothesis on this class of problem, with the evidence preserved.

## 6. Novelty

The project claims none, which is right. The related-work review covers information states, value equivalence, bisimulation and recent JEPA work. It misses the closest precedents of several experiments (SR-12). The papers marked "No" below are cited nowhere in the GCG-01 files or in the charter.

| GCG-01 element | Closest precedent | Cited? |
|---|---|---|
| Prediction is not decision sufficiency; equivalence classes that preserve the optimum | [Li, Walsh and Littman 2006](https://researchr.org/publication/LiWL06-0); for histories under partial observation, [Ni et al., ICLR 2024](https://arxiv.org/abs/2401.08898) | No |
| Whitened linear JEPA and CCA | [Balestriero and LeCun 2022](https://arxiv.org/abs/2205.11508): self-supervised objectives as spectral methods, CCA included | No |
| Full-observation relaxation, branch-and-bound, anytime root search (5f.3d) | MDP/QMDP bounds and online POMDP search, surveyed by [Ross et al., JAIR 2008](https://arxiv.org/abs/1401.3436) | No |
| Pivoted and leverage-based sampling of band-limited graph signals (S-F) | [Anis, Gadde and Ortega](https://arxiv.org/abs/1510.00297); [Puy et al. 2018](https://arxiv.org/abs/1511.05118) | No |
| Adaptive sampling near a critical threshold (S-F) | Straddle heuristic and [level-set estimation, Gotovos et al. 2013](https://www.ijcai.org/Abstract/13/202) | No |
| Propose, then verify locally | [INTACT](https://arxiv.org/abs/2607.26056v2) itself reports an optional local verification step | Yes |
| Predictable nuisance captures a small latent | [Van Assel 2026](https://huguesva.github.io/blog/2026/world-models/) | Yes |

I checked five cited sources against their pages (INTACT, HIJP, SpecWM, Van Assel, Czinner). The project reports their figures and scope faithfully.

## 7. Bias, leakage and the reading of negative results

**Leakage: none found.** **[V]** Training and test seeds are disjoint in the 13 sequential Python campaigns, and the families compared (the first 40 of each seed) are all distinct. Scaling uses training data only (read in the code). Oracle values serve as labels or for evaluation. The privileged inputs (exact mask, exact terminal costs) are disclosed. All 68 text substitutions that generate campaign variants found their target (`results/audit_source_surgery.json`).

**Confirmation bias: well controlled in writing, less so in practice.**

- In its favour: a dedicated protocol, adverse results kept, no promoted hypothesis, explicit limits in every report.
- **[V]** The trivial control is absent from axis B, where learning fails it (SR-03).
- **[I]** A failing hypothesis was renewed through new variants instead of meeting the stop rule (SR-10).
- **[V]** In the supplement, an assertion changed from "all five optimisations reach the optimum" to "any of them does" after a failed attempt. The report mentions the failed attempt, not the relaxed assertion. It has no effect: all five pass (SR-16).
- **[V]** Every test family has been inspected, and intervals are not corrected for multiplicity. The reports say so.

**Negative results read with the wrong cause.**

1. "E1 is too easy" (MPC1 perfect). The cause is the budget of 1, not the difficulty of the draw.
2. "A learned ranking signal that does not persist." The signal was measured against a comparator charged twice, in a benchmark dominated by a useless action.
3. "No stable advantage of decision-cost geometry." The protocol could not have shown one: metric information is cancelled, and resolution is about 60%.

**Findings that deserve credit.**

- **[V]** Random pairs give 70% to 94% of the pair-regularisation gain on reliability and history contrasts, as the project suspected. A specific effect remains on *reliability*: +8.7 points [1.8; 15.6] in the primary campaign and +8.3 [0.5; 16.1] in the supplement, uncorrected. It is small, and it is the only contrast between these two modes whose interval excludes zero in both campaigns (SR-11).
- **[V]** In S-F, adaptive sampling lowers the decision regret while *raising* the reconstruction error. The 95% intervals exclude zero on both sides in 3 of 9 settings, uncorrected. **[I]** This is the clearest trace of the programme's central idea, that reconstruction quality and decision quality can part ways (SR-14).
- The cross-regret counterexample (no triangle inequality, indefinite exponential kernel) is correct and useful.

## 8. Foundations checked

**[V]** All items below are in `results/independent_foundations.json`, `independent_SA_SF.json`, `independent_A_milp.json` and `audit_benchmark.json`.

| Item | Check | Result |
|---|---|---|
| Charter §4 counterexample and sufficiency sketch | By hand | Correct; standard result under exact conditions |
| CCA optimum k − Σσ² and 2k − 2Σσ | Derivation (Ky Fan) and direct search | Correct |
| Python POMDP oracle | Reviewer's solver, rational arithmetic, 739 action values, 170 families | 4·10⁻¹⁶, same optimal actions |
| Full-observation lower bound | 24,176 action nodes | 0 violation |
| Robust interval planner (5f.1a) | Re-implemented: exact, MPC1, MPC3; 90 evaluations | 1·10⁻¹⁵ |
| Drift tests | 3,300 p-values against the hypergeometric law; union bound of 2,208 tests | 1·10⁻¹² |
| Cross-regret counterexample | Recomputed | Identical eigenvalues |

## 9. Limits of this review

- Both the programme and this review are AI-assisted work. This review is independent of the original runs and of the conversations behind them. It is not the human review required by gate Q4.
- The effective-horizon and TERMINAL checks use the project's models, families and seeds. They test the benchmark; they are not new campaigns.
- I did not test whether longer training would lift axis B above the trivial rule, nor whether another benchmark would favour learning.
- Safety, industrial relevance and external validity are outside what synthetic data can show.

## 10. Recommended scientific sequence

1. **Qualify the benchmark before any learning.** Publish an admission sheet: share of nodes where each action is optimal, effective depth, regret of TERMINAL, MPC1 and MPC2. Refuse a benchmark that a two-step look-ahead solves.
2. **Change the information contract, or stop H1 and H3.** Learned policies should act without the exact belief, against planners under the same restriction.
3. **Add a learning gate.** Beat TERMINAL on the matched regime first. Compare representations second.
4. **Rebuild S-E or rename it.** Use the metric (distances, eigenvalue weighting), remove time-constant inputs from the temporal target, add the direct regression control, and size the number of blocks for the effect sought.
5. **Close S-A, and file S-B/S-C as analytical notes.**
6. **Close the learned ordering of root actions** under the charter's stop rule.
7. **If one line is to reopen first, S-F is the best candidate**: a short protocol fixed in advance, against straddle and level-set baselines.
8. **Run one small official INTACT reproduction**, or remove INTACT from the scope of claims.

None of these steps was executed. No hypothesis is promoted by this review.
