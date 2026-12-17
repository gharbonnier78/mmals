# Qualification-only transfer and independent run
New scientific experiments on hold. See [gate](../GCG01_QUALIFICATION_HOLD_2026-12-17.md) and [actual checkpoint](../GCG01_HISTORICAL_REPLAY_CHECKPOINT_2026-12-17.md).
 
## Q1 — normal authenticated Git transfer
Download original GCG01_REPRO_EVIDENCE_2026-12-17.zip from the conversation, place it on your machine or in a Codespace connected to this private repo. Work on research/goal-conditioned-geometry-intact-2026-12, not main.
```bash
git switch research/goal-conditioned-geometry-intact-2026-12
git pull --ff-only
python experiments/gcg01/qualification/import_evidence.py /path/to/GCG01_REPRO_EVIDENCE_2026-12-17.zip --dest experiments/gcg01/evidence/2026-12-17
git add experiments/gcg01/evidence/2026-12-17
git diff --cached --stat
git commit -m "Archive verified original GCG-01 raw evidence"
git push origin research/goal-conditioned-geometry-intact-2026-12
```
The script verifies the exact outer archive and all seven inner files before copying; it refuses to overwrite different bytes. It does not push, recover missing primary S1, or automatically close Q1. The raw archives contain the exact E2 transformation. Audit outputs in the separate conversation audit package can be added under qualification/replays/ after validating the manifest. Do not mix regenerated and original outputs. 
## Q2/Q3
Follow the pinned environment instructions in the prior audit. Run qualification/replay_archive.py with the imported evidence directory as input and a new output file. Compare primary records and pairs separately; use original strict tolerances and report any field-specific secondary tolerance analysis separately. Historical JavaScript (25 scripts) and earlier MILP replay still require checks. No independent install in the current session.
## Q4
Use the checklist in the qualification hold. An independent researcher must sign, not the original author or an AI claiming independence. 

## Verified checkpoint and remaining actions
The importer was executed locally: outer and all seven inner SHA-256 checks passed, and a conflicting existing file was rejected. GitHub importer blob bc0187d1553e8ebe639e9decf07e85454dde63e4 matches the tested local source. Replay harness blob f26eaf12a5528c7f8f40b185105876f4ccb97cf8 matches local. Qualification kit GCG01_QUALIFICATION_KIT_2026-12-17.zip SHA256 a2538d9d3d9f81967a3edc1dcabeec1f98c17c16382cd0619a29b0ea2427b58e contains the unchanged evidence ZIP, local replay JSON logs, importer and replay script. Kit itself remains a conversation artifact, not committed. After importing the original evidence, copy audit logs from kit to qualification/replays/ and commit separately; preserve manifest. The historical Node harness is prepared, not executed in this session. In clean environment run:
```bash
python experiments/gcg01/qualification/replay_archive.py experiments/gcg01/evidence/2026-12-17 --out /tmp/gcg01-python-replay.json --workers 1 --timeout 300
python experiments/gcg01/qualification/replay_node.py --out /tmp/gcg01-node-replay --timeout 300
```
Python harness status must be read from JSON (process exit does not prove pass); check all six expected archives are present. Node harness reports strict mismatches including timings, which must be reviewed separately. Missing primary archive and independent reviewer remain explicit blockers.
