"""Full sampling control: separate spectral truncation from observation noise."""
import json
from pathlib import Path
import numpy as np
N=128;t=np.arange(N);U=np.cos(np.pi*(t[:,None]+.5)*np.arange(N)[None,:]/N)*np.sqrt(2/N);U[:,0]=1/np.sqrt(N)
rng=np.random.default_rng(202612430);rows=[]
for trial in range(40):
 a=rng.normal(size=8)/np.sqrt(np.arange(1,9));base=U[:,:8]@a;base=base/(np.std(base)+1e-9)*.35;loc=int(rng.integers(10,N-10));x=base+1.1*np.exp(-.5*((t-loc)/1.4)**2);noise=rng.normal(0,.035,N);rng.permutation(N);crit=x>.7;cost=np.where(crit,20.,1.)
 for k in (8,16,32,64,128):
  for noisy in (False,True):
   V=U[:,:k];pred=V@(V.T@(x+noise if noisy else x));det=pred>.7;rows.append(dict(trial=trial,k=k,noisy=noisy,rmse=float(np.sqrt(np.mean((pred-x)**2))),regret=float(np.mean(cost*(det!=crit))),recall=float(det[crit].mean()) if crit.any() else None))
summary=[]
for k in (8,16,32,64,128):
 for noisy in (False,True):
  rr=[r for r in rows if r['k']==k and r['noisy']==noisy];summary.append(dict(k=k,noisy=noisy,**{v:float(np.mean([r[v] for r in rr if r[v] is not None])) for v in ('rmse','regret','recall')}))
Path(__file__).with_name('F_projection_control.json').write_text(json.dumps(dict(records=rows,summary=summary),indent=2));print(json.dumps(summary,indent=2))
