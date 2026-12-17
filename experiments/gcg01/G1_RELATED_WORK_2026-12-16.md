# GCG-01 — bounded related-work review v1.0 (2026-12-16)

## Review scope and status
Targeted narrative review for G1 development closure, not systematic review or evidence of novelty. Search of publisher proceedings, JMLR, arXiv abstracts and official project pages on 2026-12-16: POMDP/information state, predictive representations, value equivalence/bisimulation, goal-conditioned imitation, latent world models, inverse planning, constraints, evidence acquisition and continual routing. Prioritize original sources; no independent replication of 2026 preprints. Full proof-level comparison and broader citation snowballing remain required before publication. Review distinguishes source findings, internal diagnostics, and proposed work.

## Literature matrix
| Source | Established or author-reported contribution | Implication for GCG |
|---|---|---|
| Kaelbling, Littman & Cassandra (1998), Planning and acting in partially observable stochastic domains, https://doi.org/10.1016/S0004-3702(98)00023-X | Belief-state planning and exact/approximate POMDP solutions | Full belief is a reference, not new representation theory. |
| Littman, Sutton & Singh (2001), Predictive Representations of State, https://proceedings.neurips.cc/paper_files/paper/2001/hash/1e4d36177d71bbb3558e43af9577d70e-Abstract.html | Action-conditioned future observation predictions can form state representations | Predictive sufficiency includes observation dynamics, not just health signal. |
| Subramanian et al. (2022), Approximate Information State, https://jmlr.org/papers/v23/20-1165.html | History statistics supporting expected rewards and controlled next-state/observation prediction, with approximate planning bounds | GCG's exact sufficiency sketch is substantially known; benchmark AIS-inspired reward/observation targets. |
| Grimm et al. (2020), Value Equivalence Principle, https://arxiv.org/abs/2011.03506 | Equivalence of Bellman updates relative to chosen policies/functions | Decision-relevant compression is established. Changing goal classes changes required equivalence. |
| Ferns, Panangaden & Precup (2004/2011), bisimulation metrics; taxonomy https://doi.org/10.1007/s10994-022-06242-4 | State similarity from reward and transition dynamics | Compare functional metrics, not arbitrary Euclidean geometry. |
| Wang et al. (2024), Building Minimal and Reusable Causal State Abstractions, https://ut-austin-rpl.github.io/publications/2024/02/20/wang-aaai24-building/ | Task-specific abstraction with reusable causal dynamics | Multi-goal minimal abstraction already has strong prior art. |
| Schaul et al. (2015), Universal Value Function Approximators, https://proceedings.mlr.press/v37/schaul15.html | State-goal value approximation | Goal-conditioned value regression essential baseline. |
| Andrychowicz et al. (2017), Hindsight Experience Replay, https://arxiv.org/abs/1707.01495 | Relabel goals from achieved trajectories | Future-state intent is not novel. |
| Ghosh et al. (2021), Learning to Reach Goals via Iterated Supervised Learning, https://mlanthology.org/iclr/2021/ghosh2021iclr-learning/ | Goal-conditioned imitation with self-generated goal relabeling | Compare direct action imitation; goal relabeling must respect evidence semantics. |
| Hafner et al. (2019), Dream to Control, https://arxiv.org/abs/1912.01603 | Learn behavior through imagined latent trajectories | Latent learned planning and actor amortization already exist. |
| Santana, Thiébaux & Williams (2016), RAO*, https://dspace.mit.edu/entities/publication/839ffa98-84e4-4d87-8b3d-1499a1f5cdcb | Chance-constrained POMDP planning with explicit execution risk | Our local posterior cap is not equivalent to cumulative chance constraints. |
| ConstrainedZero (2024), https://ijcai.org/proceedings/2024/746 | Learned failure surrogates and adaptive safety constraints for POMDP planning | Learned proposer/verifier combination is not novel generically. |
| Information avoidance and overvaluation in sequential decision making under epistemic constraints (2026), https://www.sciencedirect.com/science/article/pii/S0951832026008793 | Under conflicting epistemic constraints information value can be negative | Nonnegative regret seen in S0.3 is not a universal theorem with belief-based admissibility. |
| Balestriero & LeCun, LeJEPA (2025), https://arxiv.org/abs/2511.08544 | Gaussian embedding regularization | Anti-collapse is different from decision sufficiency. |
| Maes et al., LeWorldModel (2026), https://le-wm.github.io/ | Action-conditioned latent model and CEM planning; author reports compact single-GPU training | Forward-search baseline; raw-pixel setting differs from root belief supervision. |
| Klindt, LeCun & Balestriero (2026), https://klindtlab.github.io/lejepa-identifiability/ | Linear identifiability under stated stationary additive-noise/Gaussian conditions | No automatic transfer to discrete quality regimes or POMDP histories. |
| Sun, Zhao & Zhang (2026), INTACT, https://arxiv.org/abs/2607.26056v2 | Shared local/future intent action law, asymmetric gradient paths, direct and guarded control; author-reported visual tasks | Compare inverse-only, shared operator, forward search and optional verification; no guaranteed belief calibration. |
| Du et al. (2026), HIJP, https://arxiv.org/abs/2610.23615 | Hindsight inverse model with forward latent consistency | Closest adjacent search-free method; must compare before architectural novelty. |
| Sun et al. (2026), SADL, https://arxiv.org/abs/2611.21596 | Encoder-level anti-collapse; author reports 50% to 0% collapse in tested settings | Optional isolated stability ablation; not evidence of uncertainty preservation. |

## Internal positioning
ED-POMDP Step 2 https://github.com/gharbonnier78/ed-pomdp/pull/10 : no corrected terminal-loss superiority; 94.19% of Brier-improving pairs kept terminal action. E4 https://github.com/gharbonnier78/ed-pomdp/pull/14 : goal/framing contract, empirical scope not established. EGFR https://github.com/gharbonnier78/ed-pomdp/pull/15 : candidate generation and falsification draft. TPUT https://github.com/gharbonnier78/mmals-tput : energy routing, memory and geometry hypotheses. None grants novelty or validates GCG.

## Revised research gap and operational contribution
Not a new general sufficiency theorem, not first goal-conditioned action predictor, not first safe latent planner, not first combination of search and learned proposal. Candidate contribution is a bounded comparative study of learned intent-to-action interfaces for *mixed epistemic and state-changing action* under explicit evidence-quality uncertainty, goal/loss changes, abstention and model-dependent admissibility. Ask when a shared intent operator preserves the distinction between changing the world and changing beliefs, and when approximate information-state/value targets or explicit verifier are necessary to preserve decision quality. A negative result is useful. Novelty of this precise combination is not proven by a targeted review; inspect active perception, dual control, POMDP representation learning, risk-constrained belief compression and offline RL in depth before submission.

## Comparison contract
Phase A (current): oracle-supervised root policy on identical model/goal/horizon features, risk-only vs full belief, matched capacity and labels; terminal heuristic; value regression as UVFA-style reference. Oracle-derived admissibility mask available equally; report raw infeasible proposals, guarded regret, optimal-action coverage and family-level paired results. No true state or labels as input. Phase B: trajectory histories, action-conditioned observation and expected loss prediction (AIS/PSR-inspired), matched goal-only and inverse-only baselines, forward-search, shared local/future goal operator and HIJP-inspired consistency. Keep raw history and full-belief references; compare epistemic vs intervention regimes and cost shifts. Phase C: explicit verification/top-k/fallback, report total compute incl. training; compare cheap heuristic verifier and exact planner. Phase D: TPUT routing/dual memory only after independent evidence. For goals that concern belief or proof rather than physical states, define goal predicates and semantic validity before hindsight relabeling; do not assume future observation is an acceptable goal contract.

## Gate
G1 targeted development review complete; publication-grade systematic review, formal novelty adjudication, independent reviewer and actual upstream INTACT reproduction pending. GCG-H1–H4 remain NONE/UNTESTED as new empirical claims. S0.3 model-derived sensitivity is exploratory diagnostic only. Proceed to CPU baseline pilot, without changing frozen ED-POMDP or Geometry-MMALS claims.


## Bibliographic addendum — 2026-12-17 — Puterman & Chan (2026)

Martin L. Puterman and Timothy C. Y. Chan, *Markov Decision Processes and Reinforcement Learning*, Cambridge University Press, 2026. Online publication 2026-11-06, print 2026-12-10. DOI https://doi.org/10.1017/9781009093118.

Access (checked 2026-12-17):
- Author's prepublication access and terms: https://sites.google.com/view/martin-puterman/new-book
- Authors' chapter repository: https://github.com/martyput/MDP_book
- Co-author's university page: https://chan.mie.utoronto.ca/book/
- Publisher's table of contents: https://www.cambridge.org/core/books/markov-decision-processes-and-reinforcement-learning/8246CDE4981501A5DE26A8FC608B0C5F

Prepublication downloads are for personal use only; authors expressly prohibit redistribution, resale and use in derivative works. Store links, citations and independently authored scientific notes only; no third-party PDFs, copied figures, substantial text, or reused code without separate permission. Cite final edition and mark prepublication version when consulted.

Review status: publisher chapter abstracts and contents checked, not full-text or proof-level review. Section/theorem numbers and exact preprint/print correspondence remain to be verified. The following is an original proposed exploitation map, not author claims or a new experimental result.

| Chapter / source | Candidate topic | Target and concrete follow-up |
|---|---|---|
| 2, MDP fundamentals; 4–5 finite/discounted horizons | state/action/reward conventions, Bellman recursion, exact policy/value references | S0.3 oracle protocol and historical A: audit terminal vs cumulative cost, sign convention, horizon, stopping and exact continuation; check assumptions before comparing MPC/learned ordering. |
| 8, pp.396–470, https://doi.org/10.1017/9781009093118.009 | information state, Bayesian update, exact finite-horizon piecewise-linear convex reward value and approximate POMDP solutions | GO-ED-POMDP and G34C5C/D meta-POMDP; historical B, S-D/E: belief oracle, action-conditioned updates, compare decision boundaries and policy regret. With cost minimization sign/curvature reverses under equivalent assumptions; belief-dependent guards may invalidate classical piecewise-linear structure. Check rather than assume. |
| 9, pp.477–540, https://doi.org/10.1017/9781009093118.010 | value approximation, least-squares methods, approximate linear programming | historical A/B and S-D/E: compare matched-capacity value/advantage regression, classical feature baselines, approximate dynamic programming, held-out goals and loss shifts; evaluate Bellman residual and actual decision loss, not reconstruction alone. |
| 10, pp.541–652, https://doi.org/10.1017/9781009093118.011 | tabular Monte Carlo, TD, Q-learning, SARSA | independent simulator/reference checks for GCG and GO-ED-POMDP when learning unknown dynamics is relevant; preserve known-model exact reference; compare exploration, variance, cost and separate seeds. |
| 11, pp.653–732, https://doi.org/10.1017/9781009093118.012 | simulation with function approximation, Q-learning, policy gradient, actor-critic; brief MCTS discussion | INTACT comparison and MMALS goal-adaptive control/TPUT only where applicable; compare learned policy against value-based planner with matched information, online/offline compute accounting and explicit guard/fallback. No forced integration. |
| 8–9, conditional relevance to S-F | decision margin / approximate value sensitivity to a compressed information state | Investigate connection between spectral truncation, observation acquisition, reconstruction error and regret. Book is not established as a graph sampling or spectral geometry reference: separate primary literature needed. |

### Reading / implementation gates
- PC26-R1 (priority 1): chapter 8; record exact section/theorem, assumptions, sign conventions, applicability to evidence-quality uncertainty, action-dependent observations and admissibility. Compare to Kaelbling et al. and approximate information states already cited.
- PC26-R2 (priority 1): chapter 9 and chapters 4–5; identify suitable classical approximators/bounds and matched baselines for S-D/E and A; distinguish root tests from full rollouts.
- PC26-R3 (priority 2): chapters 10–11; select learning baseline only if research question requires learning unknown dynamics or policies. No automatic architectural changes.
- PC26-R4 (priority 2): S-F connection is an open cross-domain hypothesis; retain sampling vs truncation vs noise separation and use dedicated spectral sampling references.
- For each item record exact citation, version, assumptions, independent derivation or implementation, experiment ID, and outcome (STOP/REWORK/CONTINUE). All currently READING_PENDING; no new claim, no G4, no changes to frozen evidence or ED-POMDP claim registry. This textbook supports baseline discipline, not proof of GCG novelty.
