# GCG-01 — Reproducibility report

Reviewer: Claude (Anthropic, model Opus 5.5), second evaluator, AI. Executed on 17 December 2026 (UTC).
Reviewed commit: `d5e1a5ae4f88e357c615566132119086c7e35e99` (PR #4). Finding numbers refer to [FINDINGS_REGISTER.csv](FINDINGS_REGISTER.csv).

"Reproduced" is used only for code that was executed in this review. The historical criterion (rtol 1·10⁻⁸, atol 1·10⁻¹⁰ on floats, equality elsewhere) is applied unchanged.

## 1. Result

Every historical campaign was executed in a clean, independent environment: nine Python campaigns, the MILP study and 25 JavaScript scripts. Wherever an original exists, all decisions, regrets and losses match it.

| Gate | Finding | Verdict |
|---|---|---|
| Q1 — original evidence | 7 of 7 available originals verified and placed in GitHub on the review branch. One archive is still lost; its main file was recovered by content | PARTIAL |
| Q2 — historical results | All campaigns replayed, including those never verified before. Three fail the strict rule, on float32 diagnostics only, and the rule itself depends on the processor | PARTIAL |
| Q3 — isolated environment | Clean installation and full replay achieved. One deviation, shown below to have no visible effect, remains for the maintainer to accept | PASS |
| Q4 — independent review | Delivered by an AI evaluator that took no part in the original runs; the human signature required by the project is missing | PARTIAL |

## 2. Environment (Q3)

| Component | Value |
|---|---|
| Machine | Virtual machine, Linux 6.18, x86-64, 2 cores, Intel Xeon with AVX-512, Ubuntu 24.04.5, no GPU used |
| Python | CPython 3.13.5 (standalone build, Clang 20.1.4), new empty virtual environment |
| Packages | The 15 pins of `requirements-repro.txt`, installed from PyPI without error |
| PyTorch | **Deviation**: 2.10.0+cu128 from PyPI, run on CPU. The CPU index `download.pytorch.org` was not reachable |
| BLAS | OpenBLAS 0.3.30 (NumPy, SciPy), MKL 2024.2 (PyTorch), one thread per process |
| Node | 22.16.0, V8 12.4.254.21, official npm binary package |
| Second solver | Separate environment with OR-Tools 9.15.6755, used only for cross-checks |

The directory `environment/` holds the install logs, `pip freeze`, the hardware description and a hash-pinned lock file, which the project lacked (RR-10). The earlier failure ("no matching distribution for numpy==2.3.5") was an access problem, as the project suspected.

Both environments were created for this review. No package, file or result came from the original runs, except the archives under test.

**Effect of the deviation.** The previous audit used the pinned build, 2.10.0+cpu. Its float32 differences and mine are the same: equal counts, equal maxima, equal values wherever it logged them (section 5). The two builds therefore behave alike on these fields. A run with the exact pinned build remains the cleanest way to close the point.

## 3. Original evidence (Q1)

**Chain of custody.** The kit hash matches the published value `a2538d9d…27b58e`. So do the evidence bundle (`44e7ea2e…07a838`), its 7 members and 13 of the 16 raw JSON files inside the archives. The other three, in the supplement, have no individually published hash. The six ZIP files hold 90,810 rows, pairs included, as the audit states; spectra and the MILP table are counted apart. (`results/Q1_archive_verification.json`)

**Source identity.** 22 of the 26 archived Python files are identical to GitHub. Four exist only in the archives: the E2 transformation `rework_e.py`, the generated supplement script, the original `extend_rework.py`, and a first version of the supplement's spectral script.

**Transfer.** The seven originals and the earlier audit logs are committed on the review branch with the project's own importer, under `experiments/gcg01/evidence/2026-12-17/` and `experiments/gcg01/qualification/replays/`. No historical file was modified.

**Summary-only evidence.** Before this review, three campaigns had no row-level data in the repository or the kit: G3.4c.4b (8,640 epoch rows removed from the committed file), the network weights of G3.1, and the lost archive below. All three are regenerated in `raw/`. INTACT stays summary-only.

**The lost archive** `GCG01_2026-12-17_spectral_and_rework.zip` (RR-02):

| Member | Status after this review |
|---|---|
| `spectral_transfer.json` (S-A, S-B, S-C primary) | Regenerated from GitHub; its SHA-256 equals the published hash `817f90b1…63f7ab`. Content recovered, copy in `recovered/` |
| `5f_rework3_A.json` (5f.3d) | Regenerated. Contains wall-clock times, so its hash can never match. Every regret and state count in the report's tables is found again |
| `5f_rework3_B.json` (5f.4d) | Same situation |
| The ZIP itself | Still missing. Regenerated files are kept apart from originals and labelled as such |

## 4. Replays (Q2)

### 4.1 Python and MILP

| Campaign | Primary rows | Decisions, regrets, losses | Outside the strict rule |
|---|---:|---|---|
| 5f.1c MILP | 90 | Identical | None |
| 5f.2 / 5f.3a / 5f.4a | 910 | Identical | None |
| 5f.3b / 5f.4b | 3,960 | Identical | 1,019 latent distances (max 6.0·10⁻⁷) |
| 5f.3c / 5f.4c | 6,264 | Identical | 575 latent distances (max 4.2·10⁻⁷), 3 training errors |
| S-A/B/C primary | 800 | File identical to the published hash | None |
| 5f.3d / 5f.4d primary | 3,636 | No original to compare. All 86 table cells of the report (S-A/B/C included) match, timings excluded | Not applicable |
| Supplement, spectral | 400 | File identical | None |
| Supplement, A and B | 6,192 | Identical | 2,928 latent distances (max 2.1·10⁻⁶), 3 training errors |
| E1, E2 and catalogue | 51,048 | Identical; E1 and E2 files identical byte for byte | None |
| A/E/F and projection | 15,232 | Identical; the four published fingerprints are found again | None |

88,532 primary rows in total. They are not independent observations. (`results/inventory.json`, and each campaign's `replay_report.json` in `raw/`)

The supplement was previously "not verified" because of a time limit. It runs here in 39 seconds (RR-06).

### 4.2 JavaScript

All 25 scripts run on Node 22.16.0. Of 582,621 compared values, none falls outside the strict rule. Twenty-two scripts are identical to the last bit; three (`geometry_pilot`, `typed_intent`, `misspecification`) differ by at most 2·10⁻¹³ in relative terms. Two scripts print one extra key that was removed from the committed file on purpose (`weights`, `epochRecords`). 2,290 wall-clock values are excluded and listed by name. (`results/node_replay_report.json`)

### 4.3 Traceability of the reports

| Check | Result |
|---|---|
| Numbers with at least 4 significant digits in 29 reports | 2,372 tokens; 2,228 derived directly from raw data |
| The remaining 144 tokens | Reviewed by hand: dates, seeds, counts and timings; intervals and ratios are recomputed in the next line. No transcription error found |
| Confidence intervals, win/tie/loss counts and headline ratios | 67 of 67 recomputed identically |
| Numbers in the 11 result figures | 86; one label is rounded twice (62.8% for 62.745%, figure of 5f.4c) |
| Rounded MILP table in GitHub against the original | Every row is a faithful rounding |
| Relative links in the documentation | 140, none broken |

This traceability deserves credit (RR-13).

## 5. Known discrepancies, examined

**Latent distances (RR-05).** My replay deviates exactly as the previous auditor's did: same counts (1,019 and 575), same maxima (5.960·10⁻⁷ and 4.172·10⁻⁷), and the 20 values logged then are found again to the last bit (`results/compare_previous_audit.json`). The difference is therefore systematic, between the original run and later ones. I then varied the instruction sets of PyTorch, MKL, oneDNN and OpenBLAS (`results/rootcause_distance.json`). Changing the float32 libraries alone moves the distances within the same range, never by more than 1·10⁻⁶, and no decision changes. The mechanism is float32 rounding, as the project suspected. No setting reproduces the original values, so the original platform is not identified. The strict verdict stays FAIL on this field.

**Simulation gap in S0 (RR-12).** The README reported 0.43014 simulated against 0.449875 exact and asked for a diagnosis. With the exact variance, z = −2.28. The same draw is reused in four cells. With another generator and 400,000 episodes, every cell lies within ±1.9 standard errors. The gap is sampling noise; the item can be closed.

**Degenerate rows in S-A primary (RR-09).** 24 of 800 rows change completely on another instruction set, with regret moving by up to 0.89. They all belong to VALUE_SHARED with one dimension. Both singular values equal 1 there, so rounding picks the direction. The report warned that this case is not interpretable. One row of the supplement changes for a similar reason: the predicted value of 141 test samples is zero up to rounding, and its sign decides the action. (`results/probe_rounding_flip.json`)

**Ill-conditioned designs in S-F (SR-13).** 28 of 2,880 rows have a condition number above 10⁸. 24 of them leave the strict tolerance on another instruction set. Their reconstruction error moves by at most 3·10⁻⁴ in relative terms, and no decision changes.

## 6. The strict verdict depends on the processor (RR-03, RR-04)

I ran the project's own harness, unchanged, on the same machine and the same archives. Only the OpenBLAS kernel changes:

| Archive | SkylakeX (AVX-512, automatic here) | Haswell | Zen | Prescott |
|---|---|---|---|---|
| 5f parallel pilots | PASS | PASS | PASS | PASS |
| 5f rework, rework 2, supplement | FAIL (distances) | FAIL | FAIL | FAIL |
| E1 and catalogue | PASS | **FAIL** | **FAIL** | **FAIL** |
| A/E/F | PASS | **FAIL** | **FAIL** | **FAIL** |

A researcher without an AVX-512 processor would follow the documented commands and see five failures out of six, with nothing scientifically wrong.

**Cause.** Planners cache beliefs under their exact floating-point value. A difference in the last bit creates a new cache entry. "Memo nodes", the main efficiency metric of axis A, is therefore a property of the processor as well as of the algorithm. Individual counters move by up to 17%, published means by less than 1%. (`results/portability_summary.json`)

**What stays stable.** Across instruction sets, decisions and regrets change in 25 rows only (24 in S-A primary, 1 in the supplement). All are one-dimensional supervised encoders, where rounding decides the direction or the sign (section 5).

**Correction.** Define acceptance by type of field, before any new run:

| Field | Proposed rule |
|---|---|
| Decision, regret, loss, optimality | Strict, as today |
| State counters | Compare campaign means, tolerance to be fixed in advance; in future code, round cache keys |
| Float32 diagnostics | Absolute tolerance suited to float32, declared in advance |
| Degenerate or ill-conditioned rows | Flagged by a criterion (equal singular values, condition number), reported apart |
| Wall-clock | Never compared |

This proposal applies to future qualification runs. The historical verdicts above are left as they are.

## 7. Project tools, tested as documented

| Tool | Result |
|---|---|
| `import_evidence.py` | Works, verifies, refuses to overwrite |
| `replay_archive.py` | Works. It ignores `summary`, `checks`, `fits` and `diagnostic`, and exits with code 0 even when a campaign fails (RR-08) |
| `replay_node.py` | Executed for the first time. Correct, but 8 of 25 scripts can never pass: 6 store wall-clock times, 2 have one extra key (RR-08) |
| `requirements-repro.txt` | Installs cleanly. PyTorch is missing from the file, and no hashes are given (RR-10) |

## 8. Could an outside researcher take over?

Yes for reading and re-running; with difficulty for changing the code.

**What works.** One entry point, an ordered reading list, a register, stable identifiers for seeds, honest limits, working links, deterministic scripts that finish in seconds. I needed none of the ChatGPT conversations to reconstruct the approach.

**What hinders (RR-11).** Counts below are in `results/inventory.json`.

- The raw data and the E2 script were not in GitHub before this review.
- There is no test and no continuous integration. Internal assertions are plentiful, but they run only with the campaigns.
- The code is very dense: lines of up to 506 characters in Python and 1,061 in JavaScript, one-letter names, under 1% comment lines in Python.
- Several campaigns are produced by editing the source text of an earlier one and executing the result. All 68 substitutions are correct today; a missed one would pass silently.
- Four naming systems overlap: G3.x, 5f.x with axes A and B, S-A to S-F, and E1/E2 with A/E/F. "A" and "E" each have several meanings. There is no glossary.
- Some paragraphs run to 355 words, in telegraphic style.

**Priority for a takeover:** a one-page glossary, one library holding the POMDP, the planners and the metrics, and a test suite built from the oracle checks of this review.

## 9. Not verified

- The lost ZIP. For 5f.3d and 5f.4d primary, only the published tables could be compared, not the rows, the latent distances or the raw timings.
- Wall-clock values. Only the direction of four headline comparisons was checked, and it holds on this machine.
- The original platform of the 16 December runs.
- The Colab evidence for INTACT: two summaries with hashes, raw archives not in the kit. No training was run by anyone.
- A processor of another family. Other instruction sets were emulated by configuration, on one machine.

## 10. Contents of this directory and how to re-run

| Path | Content |
|---|---|
| `tools/` | The reviewer's scripts. `run_all.sh` runs everything in order |
| `logs/` | One log per step, with the exact command |
| `results/` | Verification results in JSON |
| `raw/` | Complete regenerated outputs, compressed, with each campaign's replay report: Python with the default instruction set, Python with AVX2, JavaScript |
| `recovered/` | `spectral_transfer.regenerated.json`, whose hash equals the published one |
| `environment/` | Package lists, lock file, hardware, BLAS, install logs |
| `MANIFEST.sha256` | Hash of every file in this directory |

```bash
tools/run_all.sh CHECKOUT_AT_d5e1a5a KIT.zip VENV_PINNED VENV_REVIEW /path/to/node-22.16.0 OUT_DIR
```

`VENV_PINNED` is the environment of section 2. `VENV_REVIEW` is any Python 3.13 with NumPy, SciPy and OR-Tools; the versions used are in `environment/pip_freeze_review_venv.txt`. Allow about 30 minutes on two cores. The scripts import GCG-01 code only where that code is the object of the test; the re-implementations are in `gcg_model.py` and the `independent_*` files.
