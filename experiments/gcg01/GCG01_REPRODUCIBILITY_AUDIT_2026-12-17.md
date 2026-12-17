# GCG-01 — Reproducibility and takeover audit — 2026-12-17

## Conclusion / verdict
Documentation and source traceability are substantial; complete repository-only reproduction of all historical campaigns is NOT qualified. At audit snapshot [246565a](https://github.com/gharbonnier78/mmals/commit/246565a5ae81b76659c180559c21d856e1398221), PR #4 was open/draft/unmerged, 117 changed files (41 Markdown, 36 Python/MJS, 26 JSON, 13 SVG, 1 notebook). All 47 relative links in GCG01_COMPARATIVE_PACKAGE.md were present in the changed-file inventory. These checks are inventory checks, not a review of every statement or independent replication. This audit adds a [start guide](README.md) and [register](GCG01_EXPERIMENT_REGISTER.md); original historical evidence is unchanged.

## Actual repeat, latest A/E/F
Six source blobs fetched at pinned snapshot were compared to the exact original local ZIP:
| File in g34 | Git blob SHA-1 | Match |
|---|---|---|
| aef_next.py | d17748e01e1422c404a86f458d6432166d7b8c54 | yes |
| f_projection_control.py | dac3b5b19ef6bf063ba8a701743782d992b2d881 | yes |
| spectral_factorial.py | 1dfae1ad1d9e695267647e9d6095f43d904de565 | yes |
| rework2_parallel.py | 7a1ac808c345258ddfeb27b02bca097b58749bcb | yes |
| rework_parallel.py | fcbd88a71938aba88edee8d708f9eff56f410db5 | yes |
| parallel_pilots.py | f2da700ccea99b383efa4a788e3645f80321b512 | yes |

Extracted original ZIP into a fresh temporary directory, copied original results aside and ran aef_next.py (three CPU processes), then f_projection_control.py in a separate temp directory. Same local Python environment, OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1. Compared rows in order and keys; all non-timing numeric differences exactly zero (comparison tolerance rtol=1e-8, atol=1e-10); ignored only field ms. Projection JSON matched exactly including summary. No network download, fresh venv installation, independent evaluator, hardware transfer or isolated timing repeat. This is verified local repeatability with GitHub source identity, not independent reproducibility.

| Result | Rows | Mismatches outside measured runtime | Canonical record SHA-256 (exclude ms) |
|---|---:|---:|---|
| A_next.json | 432 | 0 | b30a2165106f377c478a28ab7b14e1806d35cfb9ece9cfbd1cf3e11d99241191 |
| E_next.json | 11520 | 0 | e66de1cec083ebc929691ec4ef406b239bacad9efe16018c60b6839ba407f5cc |
| F_next.json | 2880 | 0 | 04758d65aa723e68626e54c6f704f1f46ad3145be49d9fb8e848e94cc757826c |
| F_projection_control.json | 400 | 0 | 628761aeb575092bd95ce911d432309f960313a23f02623a9fceaf13f70fa894 |

Total 15,232 records, not independent samples. Timing excluded, not validated. Source code is not a formal proof of correctness. Existing report limitations remain (A root-only, E oracle verification/known-model guard, F path graph, no universal claims). See [actual report](g34/GCG01_AEF_PARALLEL_REPORT_2026-12-17.md).

## Reproduce from GitHub without the chat
A researcher with access to the private repository can use these commands (Linux CPU; source pinned at the audit baseline). The install commands are a proposed reconstruction of the observed environment, not yet tested on a clean machine. The requirements file was added after the source snapshot, so copy it from the current branch before checking out the source snapshot, or use the current branch and verify the six Git blob hashes. Work in a new directory, do not overwrite original results.
```bash
git clone --branch research/goal-conditioned-geometry-intact-2026-12 https://github.com/gharbonnier78/mmals.git
cd mmals
cp experiments/gcg01/requirements-repro.txt ../gcg01-requirements-repro.txt
git checkout --detach 246565a5ae81b76659c180559c21d856e1398221
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r ../gcg01-requirements-repro.txt
python -m pip install --index-url https://download.pytorch.org/whl/cpu 'torch==2.10.0+cpu'
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd experiments/gcg01/g34
python aef_next.py
python f_projection_control.py
```
Observed runtime Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, sklearn 1.8.0, torch 2.10.0+cpu. Direct and selected transitive versions in requirements-repro.txt, not a hashed wheel lock. Node v22.16.0 available in this audit environment; historical V8 JS executions were not all made in Node or revalidated. Earlier MJS reports include commands; e.g. node classical_limits.mjs > rerun.json. Do not compare wall times across runtimes without control.

Compute reference fingerprints in g34 (canonical JSON list of rows, sorted object keys, compact separators, exclude only ms):
```python
import hashlib, json
from pathlib import Path
for name in ("A_next.json", "E_next.json", "F_next.json", "F_projection_control.json"):
    records = json.loads(Path(name).read_text())["records"]
    clean = [{k: v for k, v in row.items() if k != "ms"} for row in records]
    payload = json.dumps(clean, sort_keys=True, separators=(",", ":"), allow_nan=True).encode()
    print(name, len(clean), hashlib.sha256(payload).hexdigest())
```
A different floating-point library/platform can change exact hashes; if so compare raw values with declared tolerances, verify decision outcomes and all guard checks, investigate differences, never silently normalize decision changes. For full historical replay use per-campaign reports and their exact originals; supplemental runs are not identical to primary runs. E2 transform was not committed (tool blocked earlier), exact original rework_e.py exists in the E1 bundle, hash a2d84f3daec4262ff99993eed9e99cffbefb0d03 (Git blob). Some scripts deliberately derive variants from prior source; preserve exact dependencies and execute in isolated directories. The supplementary extend_rework.py on GitHub intentionally changes output names from the original ZIP to avoid overwriting the principal campaign.

## Raw archive inventory — outstanding GitHub transfer
The following six original ZIPs are accessible in the audited conversation mount. All ZIP CRC checks passed, JSON parsed, source hashes inventoried. The MILP full precision file also exists. These are NOT currently committed as files in GitHub; the package and reports link to their names/checksums. Older 26 JSON files in the PR include results or summaries and should not be equated to all raw data.
| Original filename | SHA-256 | Bytes |
|---|---|---:|
| GCG01_5f_parallel_pilots.zip | 76e98291111236ba8c7946a32d7d4e9ac47ca2fcb7d1f182114292d2ec8d6157 | 21055 |
| GCG01_5f_rework_parallel.zip | e37c07aadbefb85c1a173e19520f81adb31dbfddfbedea6ae6ad2ac8891cd401 | 85126 |
| GCG01_5f_rework2_parallel.zip | 7ca144d822ad3bf0653928f272b702b498abb2c497611e5d29aaa6fc7f68e6c0 | 116029 |
| GCG01_2026-12-17_supplement.zip | 3d3bfffbf55da6d0e6b570997a54495cd551b91bf79e4f589637d9b7f6ce3c86 | 212688 |
| GCG01_E1_parallel_2026-12-17.zip | 4b02995242cd2422496ef9d84ff19461b30889d170cec784f5b1d453709746ca | 294396 |
| GCG01_AEF_2026-12-17.zip | 9a1cfb5a67556dfd3a4d5610e7ddc82d51ee0f75668ca7c3fe2a7462c4decd4c | 157673 |
| milp_allocation_results.json | e994c2190d9d2334691a2b7e95834c76b5d4bbded52936b0ec388203427e598b | 24525 |

Combined handoff ZIP created and verified byte-for-byte: GCG01_REPRO_EVIDENCE_2026-12-17.zip, 841540 bytes, SHA256 44e7ea2e6d844802a1283aca609033eded99ee092d9d70decc2fc8292c07a838. It contains evidence/ original archives, manifest.json and README.txt. Six ZIPs contain 90,810 records including pair records, excluding MILP file. Not 90,810 independent observations. The combined ZIP is provided as a conversation artifact, NOT as an uploaded GitHub file. No available GitHub connector operation accepts its file reference for binary transfer. Store it (or its original archives) in a versioned evidence directory on this research branch using a normal authenticated Git client; verify hash after transfer. Do not add credentials or private unrelated files.

MISSING ORIGINAL: GCG01_2026-12-17_spectral_and_rework.zip (primary S1 and 5f.3d/4d, expected SHA256 3f8d455f495e9ccb5e6f02c9e435a59f2802a50b3c5816e40ee0e3e5d8e3da52 per prior report) not found in current mount or conversation file listing. Sources and reports in GitHub; original raw archive unverified here. Recover original or label a regenerated rerun distinctly. Do NOT substitute the supplement, fabricate historical runtimes, or treat the two campaigns as repetitions of the same experiment. Official INTACT install/preflight is not a trained replication. E2 script is in original E1 ZIP only, not current GitHub. Need also check older exact V8 run provenance, reports and figures before asserting complete independent reproducibility.

## Exit criteria for repository-only handover
1. Upload and hash-verify all original evidence files and missing source transformation; recover or explicitly record irrecoverable historical evidence.
2. Freeze exact source commit plus executable configurations and dependency lock/CPU environment; clean checkout/installation verified.
3. Independently rerun representative and then all claimed experiments; report tolerances, mismatch details, timing limitations, negative evidence and failures.
4. Verify full traceability from each report/plot to raw data and code, including metric definitions and hypotheses; maintain the S-A–S-F register and unchanged original charter IDs.
5. Obtain a third-party review of comprehension, reproduction and scientific claims; keep draft PR until reviewed. These are audit closure criteria, not claims that work is already complete.

No new scientific hypothesis promoted; no G4/merge. Research may continue in parallel subject to pertinence, while archival gaps remain explicit.
