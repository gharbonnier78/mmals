#!/usr/bin/env python3
"""Verify/extract the original consolidated evidence. No network or Git writes."""
import argparse, hashlib, json, pathlib, zipfile

EXPECTED="44e7ea2e6d844802a1283aca609033eded99ee092d9d70decc2fc8292c07a838"
FILES={
 "GCG01_2026-12-17_supplement.zip":"3d3bfffbf55da6d0e6b570997a54495cd551b91bf79e4f589637d9b7f6ce3c86",
 "GCG01_5f_parallel_pilots.zip":"76e98291111236ba8c7946a32d7d4e9ac47ca2fcb7d1f182114292d2ec8d6157",
 "GCG01_5f_rework2_parallel.zip":"7ca144d822ad3bf0653928f272b702b498abb2c497611e5d29aaa6fc7f68e6c0",
 "GCG01_5f_rework_parallel.zip":"e37c07aadbefb85c1a173e19520f81adb31dbfddfbedea6ae6ad2ac8891cd401",
 "GCG01_AEF_2026-12-17.zip":"9a1cfb5a67556dfd3a4d5610e7ddc82d51ee0f75668ca7c3fe2a7462c4decd4c",
 "GCG01_E1_parallel_2026-12-17.zip":"4b02995242cd2422496ef9d84ff19461b30889d170cec784f5b1d453709746ca",
 "milp_allocation_results.json":"e994c2190d9d2334691a2b7e95834c76b5d4bbded52936b0ec388203427e598b",
}
def digest(b):return hashlib.sha256(b).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument("archive",type=pathlib.Path);p.add_argument("--dest",type=pathlib.Path);args=p.parse_args()
 if digest(args.archive.read_bytes())!=EXPECTED:raise SystemExit("FAIL outer SHA-256")
 with zipfile.ZipFile(args.archive) as z:
  if z.testzip() is not None:raise SystemExit("FAIL CRC")
  manifest=json.loads(z.read("manifest.json"))
  if {f["name"]:f["sha256"] for f in manifest["files"]}!=FILES:raise SystemExit("FAIL manifest")
  data={name:z.read("evidence/"+name) for name in FILES}
  if any(digest(b)!=FILES[name] for name,b in data.items()):raise SystemExit("FAIL inner SHA-256")
  for name,b in data.items():print("PASS",name,len(b),FILES[name])
  if args.dest:
   args.dest.mkdir(parents=True,exist_ok=True)
   paths={args.dest/name:b for name,b in data.items()}|{args.dest/"manifest.json":z.read("manifest.json")}
   for path,b in paths.items():
    if path.exists() and path.read_bytes()!=b:raise SystemExit("FAIL refusing to overwrite "+str(path))
   for path,b in paths.items():path.write_bytes(b)
 print("PASS 7 original evidence members; missing primary S1 archive remains open")
if __name__=="__main__":main()
