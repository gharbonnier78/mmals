#!/usr/bin/env python3
"""Replay the 25 historical Node scripts. Preserve stdout and compare JSON recursively.
No automatic timing exemptions; reviewer classifies mismatches explicitly.
"""
import argparse, collections, json, math, pathlib, subprocess, tempfile
ROOT=pathlib.Path(__file__).resolve().parents[1]
CASES={
 "s0/s0.mjs":"s0/development_smoke.json",
 "s0/s02_coverage.mjs":"s0/s02_coverage_results.json",
 "s0/s03_oracle.mjs":"s0/s03_oracle_results.json",
 "g31/baseline_pilot.mjs":"g31/baseline_pilot_results.json",
 "g32/closed_loop.mjs":"g32/closed_loop_results.json",
 "g33/geometry_pilot.mjs":"g33/geometry_pilot_results.json",
 "g33/history_latent.mjs":"g33/history_latent_results.json",
 "g33/typed_intent.mjs":"g33/typed_intent_results.json",
}
for stem in ("catalogue_scale","classical_limits","closed_router","controlled_monitor","costly_evaluator","coupled_allocation","freshness_monitor","hybrid","hybrid_bound_control","interval_guard","meta_pomdp","misspecification","optimized_search","robust_meta_pomdp","robust_scalability","sequential_monitor","shadow_router"):
 CASES["g34/"+stem+".mjs"]="g34/"+stem+("_summary.json" if stem=="sequential_monitor" else "_results.json")

def compare(a,b):
 counts=collections.Counter(); examples=[]; checked=0
 def diff(path,x,y,reason):
  # Generalize list indices so one failed metric is recognizable.
  key=".".join("[]" if isinstance(p,int) else str(p) for p in path)
  counts[key+" ["+reason+"]"]+=1
  if len(examples)<20:examples.append({"path":path,"expected":repr(x)[:300],"actual":repr(y)[:300],"reason":reason})
 def walk(x,y,path):
  nonlocal checked
  if isinstance(x,dict) and isinstance(y,dict):
   if x.keys()!=y.keys():diff(path,sorted(x.keys()),sorted(y.keys()),"keys")
   for k in sorted(x.keys()&y.keys()):walk(x[k],y[k],path+[k])
  elif isinstance(x,list) and isinstance(y,list):
   if len(x)!=len(y):diff(path,len(x),len(y),"length")
   for i,(u,v) in enumerate(zip(x,y)):walk(u,v,path+[i])
  else:
   checked+=1
   if isinstance(x,(int,float)) and isinstance(y,(int,float)) and not isinstance(x,bool) and not isinstance(y,bool):
    if not ((isinstance(x,int) and isinstance(y,int) and x==y) or (not (isinstance(x,int) and isinstance(y,int)) and math.isclose(x,y,rel_tol=1e-8,abs_tol=1e-10))):diff(path,x,y,"numeric")
   elif type(x)!=type(y) or x!=y:diff(path,x,y,"value")
 walk(a,b,[])
 return {"strict_status":"PASS" if not counts else "REVIEW_MISMATCH","scalar_fields_checked":checked,"mismatches":dict(counts),"examples":examples}
def run(root,out,timeout):
 out.mkdir(parents=True,exist_ok=False)
 report={"node":subprocess.check_output(["node","--version"],text=True).strip(),"cases":{}}
 with tempfile.TemporaryDirectory(prefix="gcg01-js-") as tmp:
  corpus=pathlib.Path(tmp)/"corpus.json"
  for script,expected in CASES.items():
   entry={"reference":expected};report["cases"][script]=entry
   try:
    if not (root/script).is_file() or not (root/expected).is_file():raise FileNotFoundError(script+" / "+expected)
    args=["node",str(root/script)]
    if script=="g31/baseline_pilot.mjs":
     if not corpus.exists():
      p=subprocess.run(["node",str(root/"s0/s03_oracle.mjs"),"--corpus"],capture_output=True,check=True,timeout=timeout)
      json.loads(p.stdout);corpus.write_bytes(p.stdout)
     args.append(str(corpus))
    p=subprocess.run(args,cwd=root,capture_output=True,timeout=timeout)
    target=out/(script.replace("/","_")+".stdout.json")
    target.write_bytes(p.stdout);target.with_suffix(".stderr.log").write_bytes(p.stderr)
    entry["exit_code"]=p.returncode
    if p.returncode!=0:entry["strict_status"]="ERROR"
    else:entry.update(compare(json.loads((root/expected).read_bytes()),json.loads(p.stdout)))
   except Exception as e:entry.update(strict_status="ERROR",error=repr(e))
   (out/"report.json").write_text(json.dumps(report,indent=2))
   print(script,entry["strict_status"],flush=True)
 return report
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("--root",type=pathlib.Path,default=ROOT);p.add_argument("--out",type=pathlib.Path,required=True);p.add_argument("--timeout",type=int,default=180);a=p.parse_args()
 r=run(a.root.resolve(),a.out.resolve(),a.timeout)
 raise SystemExit(0 if all(x["strict_status"]=="PASS" for x in r["cases"].values()) else 1)
