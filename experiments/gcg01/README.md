# GCG-01 — Start here / Guide de reprise
17 décembre 2026 | Research branch, draft PR #4 | Evidence status: developmental, not confirmatory

This guide is the entry point for a new researcher who has no access to the original chats. Historical scripts and reports remain authoritative for individual runs. The branch is not merged into main.

## Reading order
1. [Original research charter](../../docs/program/GCG_01_GOAL_CONDITIONED_GEOMETRY_RESEARCH_CHARTER_2026-12-16.md): question, original H1–H4, boundaries, gates.
2. [French explanation and research discipline](explain/GCG01_EXPLAINER_AND_RESEARCH_DISCIPLINE_FR.md), [application and novelty checkpoint](explain/GCG01_APPLICATION_NOVELTY_CHECK_FR.md), and [spectral transfer](explain/GCG01_SPECTRAL_TRANSFER_2026-12-17.md): rationale, changes of method, mathematical foundations and related work.
3. [Experiment register](GCG01_EXPERIMENT_REGISTER.md): what has been run, what was learned, open questions, STOP/REWORK/CONTINUE. S-A–S-F are aliases for the spectral transfer experiments, not replacements of historical A/B or original gate identifiers.
4. [Comparative package](GCG01_COMPARATIVE_PACKAGE.md): index of all tools and controls; it is not yet a unified software library.
5. [Handover](GCG01_HANDOVER.md): chronological decisions and next work.
6. [Reproducibility audit and commands](GCG01_REPRODUCIBILITY_AUDIT_2026-12-17.md): pinned source snapshot, environment, exact evidence gaps, rerun checks, archive hashes. [CPU requirements](requirements-repro.txt).

## Scientific reading rule
Keep prediction, representation, sampling and planning separate. Classical controls (exact DP, MILP, Greedy, Beam, MPC and pruning) are retained; a learned mechanism must earn its place by fair comparison. JEPA, INTACT, GO-ED-POMDP and MMALS are independent sources or candidates, not an integration objective. Negative evidence is retained. The official INTACT notebook evidence covers installation/preflight, not a replicated trained result. No scientific novelty or H1–H4 confirmation has been established by the current pilots. G4 has not opened.

## Resume without ambiguity
Read the register and the newest handover entry before choosing a branch. Keep historical experiment IDs, seeds, code and result files unchanged; new runs get new IDs. Record actual completed/failed runs separately from proposed work. For a new campaign include exact configuration, code version, environment, data split, raw outputs, tests, metric definitions, limitations, and an explicit decision. Mark exploratory versus confirmatory evidence. Relevance remains a gate: STOP if no relevant path remains, otherwise REWORK or CONTINUE according to evidence.

## Audit status
At source snapshot 246565a5ae81b76659c180559c21d856e1398221, 117 changed files and all 47 relative links in the comparative index were found. Six scripts for latest A/E/F exactly match the locally executed bundle. The complete latest A/E/F numerical rerun plus F projection control (15,232 records) matched locally excluding measured runtime. This was in the same software environment and is NOT an independent clean-install replication. Several historical raw archives are not in GitHub yet. See the audit for precise inventory and missing evidence. Do not claim repository-only reproducibility of every historical run.

## Current priority — qualification hold
The maintainer requested completing the four reproducibility/archival gates before new scientific experimentation. Start with [qualification hold](GCG01_QUALIFICATION_HOLD_2026-12-17.md), [historical replay checkpoint](GCG01_HISTORICAL_REPLAY_CHECKPOINT_2026-12-17.md), and [qualification transfer and replay instructions](qualification/README.md). No new scientific runs while the hold remains. Local replay verified 77,414 primary records, but strict pair diagnostics, raw transfer, clean environment and independent review remain open.
