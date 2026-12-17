# GCG-01 — Qualification hold / independent reviewer checklist
2026-12-17. Maintainer requested completing four archival/reproduction/review items before restarting scientific experiments. New scientific experiments on HOLD. Verification reruns only; no G4, promotion, merge, or architecture integration.

## Gate Q1 — original evidence
- Verify original evidence bytes, hashes, and archive members against GCG01_REPRODUCIBILITY_AUDIT_2026-12-17.md. Preserve exact original ZIPs, not re-generated substitutes.
- Combined evidence ZIP GCG01_REPRO_EVIDENCE_2026-12-17.zip has SHA256 44e7ea2e6d844802a1283aca609033eded99ee092d9d70decc2fc8292c07a838. It is not in GitHub as of this audit. A normal authenticated Git client is required for the transfer. No credentials in the repo.
- Recover missing GCG01_2026-12-17_spectral_and_rework.zip (expected SHA256 3f8d455f495e9ccb5e6f02c9e435a59f2802a50b3c5816e40ee0e3e5d8e3da52); conversation + Library exact-title lookup found no match. Distinguish original evidence from regenerated replay. If irrecoverable, record the loss explicitly and obtain maintainer acceptance of the narrower evidence scope; never fabricate the missing data.
- E2 exact transformation is in the E1 ZIP. Preserve it via the normal evidence transfer; do not overwrite the principal spectral files.
- Status OPEN.

## Gate Q2 — verify historical results
- Same-environment replay of five Python archive campaigns completed. 77,414 primary rows (records arrays), numerical/discrete agreement outside timing. Two pair-distance comparisons fail strict tolerance; record them as such.
- Supplementary campaign exceeded execution limit; full original primary S1 data unavailable. Historical JS sources present (25 scripts), not all independently replayed.
- Preserve original thresholds, publish all exceptions. Numerical comparisons need absolute/relative tolerances based on data types and scientific use, declared before a new verification run; do not relax retrospective strict verdicts.
- Replay all historical scripts from pinned sources/configuration, check all guard/optimality assertions and raw tables/plots against the documented report. Identify summary-only versus record-level evidence. Explicitly document irrecoverable or unverified campaigns.
- Status PARTIAL.

## Gate Q3 — isolated environment
- Clean venv creation attempted, dependency download unavailable in current session: pip reported no matching distribution for numpy==2.3.5. This is an environment/access failure, not proof the package/version does not exist. Current same-environment repeats do not count as clean installation.
- In an independently provisioned Linux CPU environment: clone pinned revision, install pinned versions (requirements-repro.txt, CPU torch 2.10.0+cpu, Python 3.13.5, Node 22.16.0); record OS, architecture, BLAS, compiler, package lock, install logs. No GPU needed for these pilots. Run the archival replays, compare reference rows with declared tolerance, record all failures. Test package dependencies from a real clean checkout, not from already installed site-packages.
- Status OPEN; no independent clean installation achieved.

## Gate Q4 — independent scientific review
A human researcher not responsible for the original runs must complete and sign the review. AI-assisted self-checks are not independent review. Suggested review task: reproduce at least one analytical S-A check, one S-F sampling/truncation result, one historical A optimum/bound result and one S-E representation comparison, then check every remaining claim against evidence inventory and limitations. Assess all hypotheses and confirm no forced convergence or premature novelty.
- [ ] Can explain original question, charter and experimental evolution without chats.
- [ ] Can locate original inputs/outputs, version and seeds, and rerun from GitHub.
- [ ] Can trace negative results, corrections, caveats, comparison baselines and decisions.
- [ ] Confirms that numerical errors, timing, safety assumptions and statistical unit are handled honestly.
- [ ] Distinguishes local repeatability, independent reproducibility and scientific validity.
- [ ] Records unresolved findings and required corrective actions.
- Reviewer name / affiliation / date: pending.
- Reviewed commit and environment: pending.
- Verdict PASS / REWORK / FAIL with evidence: pending.
- Status OPEN.

## Release rule
All four gates must be explicitly closed with evidence, or a formally narrowed scope must be accepted by the maintainer after review. Until then, no new scientific experimentation. The scientific STOP/REWORK/CONTINUE dispositions in the experiment register remain intact; this is a separate quality hold, not a scientific STOP verdict. No automatic closure based on completion of a checklist or on an AI assertion.
