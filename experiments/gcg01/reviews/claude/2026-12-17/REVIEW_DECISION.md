# GCG-01 — Review decision

Reviewer: Claude (Anthropic, model Opus 5.5), second evaluator, AI. Date: 17 December 2026 (UTC).
Reviewed commit: `d5e1a5ae4f88e357c615566132119086c7e35e99` (PR #4).
Details: [SCIENTIFIC_REVIEW.md](SCIENTIFIC_REVIEW.md), [REPRODUCIBILITY_REPORT.md](REPRODUCIBILITY_REPORT.md), [FINDINGS_REGISTER.csv](FINDINGS_REGISTER.csv).

## Recommendation

**REWORK of the qualification. The hold on new scientific campaigns stays in force until the conditions below are met.**

The decision belongs to the programme maintainer.

## Reasons

**Reproducibility is no longer the obstacle.** Every historical campaign was executed in a clean, independent environment. Wherever an original exists, all decisions, regrets and losses match it. The reports transcribe the data without error. Oracles, bounds and optima resist independent re-implementation.

**The benchmark is the obstacle.** Two findings are blocking:

- One action of the sequential model, WAIT, is never useful. The horizon therefore has no effect, and the main effort metric counts wasted work (SR-01).
- In axis B, every learned representation does worse on average than deciding at once, in 10 of 13 test cells. Comparing them says nothing about geometry (SR-03).

More runs on this benchmark would add evidence of the same kind. They would not answer the programme's question.

**The acceptance rule also needs rework.** The same correct replication passes or fails according to the processor (RR-03).

## Verdicts

| Qualification point | Verdict | Main reason | Findings |
|---|---|---|---|
| Q1 — original evidence | PARTIAL | 7 of 7 available originals verified and transferred; one archive lost, main file recovered by content | RR-01, RR-02 |
| Q2 — historical results | PARTIAL | All campaigns replayed; the strict rule fails on float32 diagnostics and depends on the processor | RR-03 to RR-09 |
| Q3 — isolated environment | PASS | Clean installation and full replay; one deviation for the maintainer to accept (PyTorch build) | RR-10 |
| Q4 — independent review | PARTIAL | AI review delivered; human signature missing | Checklist below |
| S0 / S0.3 oracle | PASS | Confirmed in exact arithmetic, in another language | SR-18, RR-12 |
| S-A linear CCA–JEPA | PASS | Correct identity; no bearing on a trained JEPA | SR-07 |
| S-B, S-C nuisance | PARTIAL | Reproduced; outcome known in closed form | SR-07 |
| S-D goal change | PARTIAL | Sufficiency holds by construction | SR-07 |
| S-E geometries | REWORK | Metric information never used; degenerate and missing controls | SR-04 to SR-06 |
| S-F sampling and truncation | PARTIAL | Correct; known theory; fragile means; one good lead | SR-13, SR-14 |
| Axis A, static allocation (MILP) | PASS | 30/30 optima proved by another solver | SR-18 |
| Axis A, sequential benchmark | REWORK | Useless action, inert horizon, penalised comparator | SR-01, SR-02 |
| Axis A, learned ordering | FAIL | In eleven campaigns, no gain survives both a stronger control and the next campaign | SR-10 |
| Axis B, representations | REWORK | Below a trivial rule | SR-03, SR-11 |
| Classical planning, monitoring, routing | PASS | Identical replays, key formulas re-implemented | SR-18, RR-07 |
| JEPA and INTACT | NOT VERIFIED | Never trained | SR-09 |
| Novelty and related work | REWORK | Closest precedents missing | SR-12 |
| Takeover by an outside researcher | PARTIAL | Reading and re-running yes; changing the code is risky | RR-11 |

FAIL applies to the hypothesis on this class of problem. It is not a judgement on learned planning in general.

## Conditions to propose lifting the hold

| # | Condition | Evidence expected | Needs computing? |
|---|---|---|---|
| 1 | Sequential benchmark corrected: every action useful somewhere, effective depth published, not solved by a two-step look-ahead | Admission sheet with the share of optimal nodes per action, and the regrets of TERMINAL, MPC1 and MPC2 | Yes |
| 2 | Simple controls restored, and a learning gate: learned policies beat TERMINAL before any comparison of representations | Updated protocol and tables | Yes |
| 3 | S-E rebuilt to use the metric, or renamed | Revised protocol or register entry | Optional |
| 4 | Acceptance rule by type of field, fixed before the next run, with the BLAS kernel recorded | Revised qualification document and harness | No |
| 5 | Register updated: STOP for learned root ordering; S-A, S-B and S-C relabelled; related work completed | Revised register and review | No |
| 6 | Loss of the primary archive and PyTorch deviation accepted in writing; recovered file labelled "regenerated" | Maintainer's note | No |
| 7 | Human review signed | Block below | No |

**What could reopen first.** S-F and a small official INTACT reproduction are not affected by the two blocking findings. They could be proposed once conditions 4, 6 and 7 are met, each with a protocol fixed in advance.

## Limits

- This review promotes no hypothesis and ran no new scientific campaign.
- It does not replace the human review that gate Q4 requires.
- PR #4 was not merged. No historical file was modified. The review and the transferred evidence sit on the branch `review/gcg01-claude-2026-12-17`, which starts from the reviewed commit.

## Gate Q4 checklist, prepared for the human reviewer

These are the answers of an AI evaluator. They help the human reviewer; they do not close the gate.

| Item of the hold document | Answer | Where to check |
|---|---|---|
| Question, charter and evolution explainable without chats | Yes, from the repository alone | SCIENTIFIC_REVIEW, section 2 |
| Inputs, outputs, versions and seeds located; rerun possible from GitHub | Yes on the review branch, except the lost archive | REPRODUCIBILITY_REPORT, sections 3 and 4 |
| Negative results, corrections, baselines and decisions traceable | Mostly. The trivial control disappears after G3.2 without a stated reason, and one relaxed assertion is not reported | SR-03, SR-16 |
| Numerical errors, timing, safety assumptions and statistical unit handled honestly | Yes. Reports state their limits; timings stay unqualified | SR-17, RR-13, RR-14 |
| Local repeatability, independent reproducibility and validity kept apart | Yes in the project's documents. This review finds the second strong and the third insufficient | SCIENTIFIC_REVIEW, section 3 |
| Open findings and corrective actions recorded | Yes | FINDINGS_REGISTER.csv |

The four suggested tasks (S-A check, S-F result, axis A optimum, S-E comparison) are done in `tools/independent_SA_SF.py`, `independent_A_milp.py` and `independent_SE.py`. Each runs in under a minute and can be repeated by the human reviewer.

## Human review

| Field | Value |
|---|---|
| Reviewer, affiliation | pending |
| Reviewed commit and environment | pending |
| Verdict (PASS / REWORK / FAIL) and evidence | pending |
| Date, signature | pending |
