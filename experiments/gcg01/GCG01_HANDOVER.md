# GCG-01 — Handover Part 2 — 2026-12-16

Canonical charter: ../../docs/program/GCG_01_GOAL_CONDITIONED_GEOMETRY_RESEARCH_CHARTER_2026-12-16.md. PR #4 remains draft/open; no main merge.
Last completed development experiment: G3.4c.5e, see g34/G34C5E_ROBUST_SCALABILITY_REPORT.md. Source and paired results archived. MPC3 substantially reduces memo states while preserving conditional covered-model guard in synthetic pilot; not an INTACT result. Outside-box failures remain.
## En français simple
On veut apprendre à une intelligence non seulement à trouver une action qui atteint un but, mais à savoir si ses connaissances suffisent pour agir, si elles vieillissent et si une vérification vaut son coût. Le but scientifique initial reste de déterminer si une représentation apprise peut accélérer une décision justifiée, sans perdre les distinctions nécessaires. Les expériences successives ont élargi le périmètre vers la gestion de connaissances et le raisonnement robuste. Ce détour a fourni des contrôles classiques, pas encore la validation de la géométrie apprise. Il faut maintenant revenir à la comparaison initiale.
## Next
1. Freeze classical comparator and rerun independently (exact on small cases, MPC3; grid alternative).
2. G3.4c.5f proposed: learned goal-conditioned proposal with independent admissibility guard, versus strong classical methods; evidence-aware vs predictive-only ablation and matched budgets, including training/fallback. No claim of INTACT fidelity.
3. In parallel finish official INTACT source fidelity and PushT smoke/evaluation; installation evidence only is currently archived.
4. Bound model-invalidity monitoring and preserve outside-box adverse evidence. Do not claim unconditional safety.
5. G4 only after a bounded reproducible signal: preregister confirmatory study. TPUT isolated later. H1–H4 unconfirmed. No roadmap change to ED-POMDP/MMALS.
Decision: CONTINUE with scope constraint; REWORK if learned method does not add value; STOP incremental integration if simple controls dominate.

## Part 2 — methodological checkpoint
See [French explainer and research discipline](explain/GCG01_EXPLAINER_AND_RESEARCH_DISCIPLINE_FR.md) and its three vector SVG figures. G3.4c.5f tests incremental learned value; no prior preference for ML or hybrid, no mandatory GPU migration. Retain classical solution if sufficient. Thresholds and held-out confirmatory protocol must be frozen before evaluation. No new experiment executed in this checkpoint.

## G3.4c.5f.1a — 2026-12-16
Executed horizon/budget sweep, [report](g34/G34C5F1A_CLASSICAL_LIMITS_REPORT.md), [figure](explain/g34c5f1a_classical_limits.svg). Exact capped at H16+ B6; MPC1/3 complete all cases; long horizon with fixed budget largely HOLD. No ML necessity established. Next bounded 5f.1b: coupled knowledge objects/action scale, proportional budget sensitivity, simple decomposed controls; stop/narrow if no useful gap. H1–H4 unconfirmed; no G4 or merge.

## G3.4c.5f.1b — application and novelty checkpoint
Executed coupled allocation pilot, [report](g34/G34C5F1B_COUPLED_ALLOCATION_REPORT.md), [figure](explain/g34c5f1b_coupled_allocation.svg). Classical beam/greedy strong; exact MILP reformulation identified, not run. [Application and prior-art checkpoint](explain/GCG01_APPLICATION_NOVELTY_CHECK_FR.md): known problems, novelty unestablished. Next gate: realistic decision contract, strong classical MILP and targeted prior-art gap; stop/rework if no credible benefit. Do not launch ML merely to fulfill roadmap. H1–H4 unconfirmed.

## Maintainer direction — REWORK & CONTINUE without relevance gate
2026-12-16: user explicitly removes relevance as a blocking prerequisite. Continue exploration; report negative results and relevance/novelty uncertainties without imposing a stop gate on that basis. This supersedes relevance-gate language above; scientific validation boundaries still apply.
G3.4c.5f.1c executed: [MILP report](g34/G34C5F1C_MILP_REPORT.md), [figure](explain/g34c5f1c_milp_comparison.svg). 30/30 optimal static instances up to N96. Next 5f.2 controlled decision-learning comparison protocol, no presumption of ML superiority. No G4 or merge.

## Correction de la décision du mainteneur — 2026-12-16
La consigne précédente « sans condition de pertinence bloquante » résultait d'une mauvaise interprétation. Elle est expressément annulée. STOP si une piste n'est plus pertinente; REWORK si la question reste pertinente mais la méthode doit être corrigée; CONTINUE si la voie est justifiée; REWORK & CONTINUE si une piste prometteuse nécessite une correction. Un résultat négatif n'implique pas automatiquement STOP. Décision actuelle: REWORK & CONTINUE, recentrage sur la suffisance décisionnelle des représentations apprises sous incertitude et changement de but. Les références classiques sont des contrôles, non un objectif autonome. 5f.2 doit spécifier une comparaison falsifiable avant toute nouvelle évaluation; pas de confirmation H1–H4, pas de G4, pas de merge.

## Parallel pilots 5f.3a / 5f.4a — 2026-12-16
User directed parallel execution and cumulative comparison package. See [package index](GCG01_COMPARATIVE_PACKAGE.md), [pilot report](g34/G34C5F2_PARALLEL_PILOTS_REPORT.md), [exact executed source](g34/parallel_pilots.py), [figure](explain/g34c5f_parallel_pilots.svg). A: greedy dominates tested ML prefix in loss and time; B: joint predictive+Q improves average learned regret but all learned worse than MPC1; geometry and shift diagnostic not yet done. A/B were reduced development pilots, not full planned 5f.2 protocol or confirmatory study. Source byte-identical checked; raw JSON local zip (hashes in report), GitHub raw archive pending. Next independently: A bounded learned ordering vs same-budget classical local search if justified; B targeted paired aliasing and held-out goal/regime shift, lightweight admissibility mask and matched controls. Preserve all baselines, STOP if irrelevant; REWORK & CONTINUE current disposition. No H1–H4 confirmation, no G4/merge.
