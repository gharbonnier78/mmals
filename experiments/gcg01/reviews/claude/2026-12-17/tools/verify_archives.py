#!/usr/bin/env python3
"""GCG-01 independent review, gate Q1.

Re-computes the whole SHA-256 chain of the qualification kit and compares it with
every hash published in the repository. Nothing is modified; output is JSON.

usage: verify_archives.py KIT.zip REPO_GCG01_DIR OUT.json
Written from scratch by the reviewer; does not import any GCG-01 code.
"""
import hashlib, io, json, pathlib, re, sys, zipfile

kit, repo, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
sha = lambda b: hashlib.sha256(b).hexdigest()
blob = lambda b: hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()

# Every 64-hex / 40-hex token quoted anywhere in the repository documentation.
published, where = set(), {}
for p in sorted(repo.rglob("*")):
    if p.suffix in (".md", ".json", ".py") and p.stat().st_size < 60000:
        for tok in re.findall(r"\b(?:[0-9a-f]{64}|[0-9a-f]{40})\b", p.read_text(errors="replace")):
            published.add(tok); where.setdefault(tok, set()).add(str(p.relative_to(repo)))

rep = {"kit": {}, "members": [], "nested": [], "missing": [], "github_blobs": {}}
raw = kit.read_bytes()
rep["kit"] = {"file": kit.name, "bytes": len(raw), "sha256": sha(raw), "published_in_repo": sha(raw) in published}

repo_blobs = {}
for p in repo.rglob("*"):
    if p.is_file():
        repo_blobs.setdefault(blob(p.read_bytes()), []).append(str(p.relative_to(repo)))


def walk(zbytes, prefix, depth):
    with zipfile.ZipFile(io.BytesIO(zbytes)) as z:
        bad = z.testzip()
        assert bad is None, (prefix, bad)
        for info in z.infolist():
            b = z.read(info)
            row = {"path": prefix + info.filename, "depth": depth, "bytes": len(b), "sha256": sha(b),
                   "git_blob": blob(b), "zip_mtime": "%04d-%02d-%02dT%02d:%02d:%02d" % info.date_time,
                   "sha256_published": sha(b) in published,
                   "published_in": sorted(where.get(sha(b), [])),
                   "git_blob_published": blob(b) in published,
                   "present_in_github_as": repo_blobs.get(blob(b), [])}
            if info.filename.endswith(".json"):
                try:
                    j = json.loads(b); row["json_ok"] = True
                    if isinstance(j, dict):
                        row["record_counts"] = {k: len(v) for k, v in j.items() if isinstance(v, list)}
                except ValueError as e:
                    row["json_ok"] = False; row["json_error"] = str(e)
            rep["members"].append(row)
            if info.filename.endswith(".zip"):
                walk(b, prefix + info.filename + "!", depth + 1)


walk(raw, "", 1)
missing = "3f8d455f495e9ccb5e6f02c9e435a59f2802a50b3c5816e40ee0e3e5d8e3da52"
rep["missing"] = [{"name": "GCG01_2026-12-17_spectral_and_rework.zip", "expected_sha256": missing,
                   "found_in_kit": any(m["sha256"] == missing for m in rep["members"])}]
n = [m for m in rep["members"]]
rep["summary"] = {
    "kit_hash_matches_published": rep["kit"]["published_in_repo"],
    "members_total": len(n),
    "members_with_published_sha256": sum(m["sha256_published"] for m in n),
    "raw_json_members": sum(m["path"].endswith(".json") and "!" in m["path"] for m in n),
    "python_members": sum(m["path"].endswith(".py") for m in n),
    "python_members_identical_to_github": sum(m["path"].endswith(".py") and bool(m["present_in_github_as"]) for m in n),
    "python_members_absent_from_github": sorted({m["path"].split("!")[-1] + " " + m["git_blob"] for m in n
                                                 if m["path"].endswith(".py") and not m["present_in_github_as"]}),
    "record_rows": sum(sum(v for k, v in m.get("record_counts", {}).items() if k in ("records", "pairs", "spectra"))
                       for m in n if "evidence/" in m["path"] and "!" in m["path"].split("evidence/")[1]),
}
out.write_text(json.dumps(rep, indent=1))
print(json.dumps(rep["summary"], indent=1))
for m in n:
    if m["path"].endswith((".json", ".zip")):
        print("PUBLISHED " if m["sha256_published"] else "unpublished", m["sha256"][:16], m["path"], m.get("record_counts", ""))
