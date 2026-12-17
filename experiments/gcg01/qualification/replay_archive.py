#!/usr/bin/env python3
"""Historical archive replay; original files never overwritten."""
import argparse, concurrent.futures, hashlib, json, math, os, pathlib, signal, subprocess, sys, tempfile, time, zipfile
CAMPAIGNS={
 'GCG01_5f_parallel_pilots.zip':['parallel_pilots.py'],
 'GCG01_5f_rework_parallel.zip':['rework_parallel.py'],
 'GCG01_5f_rework2_parallel.zip':['rework2_parallel.py'],
 'GCG01_2026-12-17_supplement.zip':['rework3_parallel.py','spectral_transfer.py'],
 'GCG01_E1_parallel_2026-12-17.zip':['spectral_factorial.py','rework_e.py'],
 'GCG01_AEF_2026-12-17.zip':['aef_next.py','f_projection_control.py'],
}
IGNORED={'ms','train_s','teacher_s','wall_ms','elapsed_ms','train_time','train_times'}
def compare_rows(a,b):
 if len(a)!=len(b): return {'original':len(a),'replay':len(b),'status':'FAIL','reason':'row count'}
 examples=[]; count=0; max_abs=0.; by_field={}; by_field_max={}; diagnostic_only=0
 for i,(r,s) in enumerate(zip(a,b)):
  if set(r)-IGNORED!=set(s)-IGNORED:
   count+=1
   if len(examples)<10:examples.append({'row':i,'reason':'keys'})
   continue
  for k,v in r.items():
   if k in IGNORED:continue
   w=s[k]
   if isinstance(v,float) and isinstance(w,(float,int)) and not isinstance(w,bool):
    ok=(math.isnan(v) and math.isnan(w)) or math.isclose(v,w,rel_tol=1e-8,abs_tol=1e-10)
    if math.isfinite(v) and math.isfinite(w):max_abs=max(max_abs,abs(v-w))
   else:ok=type(v)==type(w) and v==w
   if not ok:
    count+=1; by_field[k]=by_field.get(k,0)+1
    if isinstance(v,(float,int)) and isinstance(w,(float,int)) and math.isfinite(v) and math.isfinite(w):
     by_field_max[k]=max(by_field_max.get(k,0.),abs(v-w))
     if k=="distance" and abs(v-w)<=1e-6:diagnostic_only+=1
    if len(examples)<10:examples.append({'row':i,'field':k,'original':v,'replay':w})
 return {'original':len(a),'replay':len(b),'status':'PASS' if not count else 'FAIL','field_mismatches':count,'by_field':by_field,'by_field_max':by_field_max,'distance_only_within_1e_6':diagnostic_only,'max_absolute_numeric_difference':max_abs,'examples':examples}
def replay(root,archive,scripts,timeout):
 path=root/archive; out={'archive':archive,'scripts':[],'files':{},'sha256':hashlib.sha256(path.read_bytes()).hexdigest()};start=time.monotonic()
 with tempfile.TemporaryDirectory(prefix='gcg01-replay-') as td:
  d=pathlib.Path(td)
  with zipfile.ZipFile(path) as z:
   assert z.testzip() is None
   originals={n:json.loads(z.read(n)) for n in z.namelist() if n.endswith('.json')}
   for n in z.namelist():
    if n.endswith('.py'):
     assert pathlib.Path(n).name==n
     (d/n).write_bytes(z.read(n))
  env=os.environ.copy()|{'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONHASHSEED':'0'}
  for script in scripts:
   try:
    p=subprocess.Popen([sys.executable,str(d/script)],cwd=d,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,start_new_session=True)
    stdout,stderr=p.communicate(timeout=timeout)
    out['scripts'].append({'script':script,'exit':p.returncode,'stderr_tail':stderr[-1200:],'stdout_tail':stdout[-400:]})
   except subprocess.TimeoutExpired:
    os.killpg(p.pid,signal.SIGKILL);p.communicate();out['scripts'].append({'script':script,'exit':None,'reason':'timeout'})
  for n,a in originals.items():
   p=d/n
   if not p.exists():out['files'][n]={'status':'MISSING_REPLAY'};continue
   b=json.loads(p.read_text()); fields={k:compare_rows(a[k],b[k]) if k in b else {'status':'MISSING_KEY'} for k in ('records','pairs','spectra') if k in a}
   out['files'][n]={'status':'PASS' if fields and all(x['status']=='PASS' for x in fields.values()) else 'FAIL','fields':fields}
   if 'analytic' in a:out['files'][n]['analytic_exact']=a['analytic']==b.get('analytic')
  out['status']='PASS' if all(x['exit']==0 for x in out['scripts']) and all(x['status']=='PASS' for x in out['files'].values()) else 'FAIL'
 out['elapsed_s']=time.monotonic()-start
 return out
def main():
 p=argparse.ArgumentParser();p.add_argument('root',type=pathlib.Path);p.add_argument('--out',type=pathlib.Path,required=True);p.add_argument('--only',nargs='*');p.add_argument('--workers',type=int,default=2);p.add_argument('--timeout',type=int,default=120);args=p.parse_args();results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as e:
  jobs={e.submit(replay,args.root,n,s,args.timeout):n for n,s in CAMPAIGNS.items() if (args.root/n).exists() and (not args.only or n in args.only)}
  for f in concurrent.futures.as_completed(jobs):
   try:r=f.result()
   except Exception as exc:r={'archive':jobs[f],'status':'ERROR','error':repr(exc)}
   results.append(r);args.out.write_text(json.dumps({'python':sys.version,'results':results},indent=2));print(r['archive'],r['status'],round(r.get('elapsed_s',0),2),flush=True)
if __name__=='__main__':main()
