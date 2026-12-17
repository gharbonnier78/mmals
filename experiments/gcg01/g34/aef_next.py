"""Three parallel developmental pilots using the archived factorial code."""
import inspect,json,concurrent.futures as cf
from pathlib import Path
import numpy as np
from scipy.linalg import qr,eigh,svd
import spectral_factorial as m
D=Path(__file__).parent

def A():
 s=inspect.getsource(m.A).replace('202612340','202612400').replace('202612341','202612401').replace('range(80)','range(48)').replace('range(24)','range(16)').replace('train_families=80','train_families=48').replace('test_families=24','test_families=16')
 s=s.replace('(.6+.8*f))) for f in np.linspace(.35,1,n)]','(.6+.8*f)*(1+.45*np.sin(9*f) if n==5 else 1))) for f in np.linspace(.35,1,n)]')
 s=s.replace('def make(c,n):','def make(c,n,limit=1000000):').replace('nonlocal calls;calls+=1;',"nonlocal calls\n   if calls>=limit:raise OverflowError('cap')\n   calls+=1;")
 s=s.replace("for cap in ((1,2) if mode!='FULL' else (100,)):","for cap in ((128,512) if mode!='FULL' else (1000000,)):").replace('Q,term,av,lb,count=make(c,n);start=', 'Q,term,av,lb,count=make(c,n,cap);start=')
 start=s.index("     if mode=='LOWER':order=");end=s.index('     lower=min',start)
 s=s[:start]+'''     interrupted=False;rank_nodes=0
     try:
      if mode=='LOWER':order=sorted(actions,key=lambda a:(bounds[a],a))
      elif mode=='LEARNED':
       v=rbf((np.array([features(b,c,h,bu,a,n) for a in actions])-mu)/sd,X,gx)@w;order=[actions[j] for j in np.argsort(v)]
      elif mode=='FULL':order=actions
      else:order=sorted(actions,key=lambda a:(Q(b,int(mode[-1]),bu,a),a))
      rank_nodes=count()
      for a in order:
       if mode!='FULL' and bounds[a]>=value-1e-12:pruned+=1;continue
       value=min(value,Q(b,h,bu,a));checked+=1
     except OverflowError:interrupted=True
     pending=actions if interrupted else []
     assert count()<=cap
'''+s[end:]
 s=s.replace('full_nodes=full_nodes,ms=','full_nodes=full_nodes,interrupted=int(interrupted),ms=')
 env=m.__dict__.copy();exec(s,env);return env['A']()

def E():
 s=inspect.getsource(m.E).replace('202612300','202612410').replace('202612320','202612420').replace('range(5)','range(3)').replace('200,\'matched\'','120,\'matched\'').replace('60,r','40,r').replace('train_families_per_seed=200','train_families_per_seed=120').replace('test_families_per_seed_regime=60,seeds=5','test_families_per_seed_regime=40,seeds=3')
 s=s.replace('oracle(b,c,2,1)','oracle(b,c,3,2)').replace('feat(pr,c,2,1,','feat(pr,c,3,2,').replace('oracle(b,c,1,1)','oracle(b,c,1,2)').replace('c[6]*=.8','c[6]*=.8;c[7]*=2;c[8]*=.8')
 s=s.replace('rows.append((feat(pr,c,3,2,[(3,o)]),b,c,q,p))','''a=int(rng.choice([2,3,4]));nxt=step(b,c,a);_,z,ob=nxt[int(rng.choice(len(nxt),p=[v[0] for v in nxt]))];y=feat(pr,c,2,2-int(a!=2),[(3,o),(a,ob)]);rows.append((feat(pr,c,3,2,[(3,o)]),b,c,q,p,y))''')
 s=s.replace('(_,b,c,q,_)','(_,b,c,q,_,_)')
 s=s.replace('  for name,target in', '''  Y=np.array([r[5] for r in tr]);ym,ys=standard(Y);Y=(Y-ym)/ys
  def wh(a):v,u=eigh(a.T@a/len(a)+.001*np.eye(a.shape[1]));return (u*(1/np.sqrt(v)))@u.T
  wx,wy=wh(X),wh(Y);u,_,_=svd(wx@(X.T@Y/len(X))@wy);tc=X@wx@u[:,:6]
  for k in (2,6):
   z=tc[:,:k]/np.maximum(tc[:,:k].std(0),1e-8);W=np.linalg.solve(system,z);evaluate('TCCA',k,Kx@W,lambda xx,rows:rbf(xx,X,gx)@W)
  for name,target in''')
 env=m.__dict__.copy()|{'svd':svd};exec(s,env);return env['E']()

def F():
 N=128;t=np.arange(N);U=np.cos(np.pi*(t[:,None]+.5)*np.arange(N)[None,:]/N)*np.sqrt(2/N);U[:,0]=1/np.sqrt(N)
 L=np.diag(np.r_[1,np.full(N-2,2),1])-np.eye(N,k=1)-np.eye(N,k=-1);lam=2-2*np.cos(np.pi*np.arange(N)/N);assert np.max(abs(U.T@U-np.eye(N)))<1e-12 and np.max(abs(L@U-U*lam))<1e-12
 rows=[];rng=np.random.default_rng(202612430);design={}
 for k in (8,16,32):
  V=U[:,:k];_,_,piv=qr(V.T,pivoting=True,mode='economic');idx=list(piv[:k]);design[k,1]=idx.copy()
  for f in (2,4):
   while len(idx)<min(N,k*f):
    lev=np.sum((V@np.linalg.inv(V[idx].T@V[idx]+1e-8*np.eye(k)))*V,axis=1);lev[idx]=-1;idx.append(int(np.argmax(lev)))
   design[k,f]=idx.copy()
 for trial in range(40):
  a=rng.normal(size=8)/np.sqrt(np.arange(1,9));base=U[:,:8]@a;base=base/(np.std(base)+1e-9)*.35;loc=int(rng.integers(10,N-10));bump=1.1*np.exp(-.5*((t-loc)/1.4)**2);noise=rng.normal(0,.035,N);order=rng.permutation(N)
  for scenario in ('bandlimited','localized'):
   x=base+(bump if scenario=='localized' else 0);y=x+noise;critical=x>.7;cost=np.where(critical,20.,1.)
   for k in (8,16,32):
    V=U[:,:k]
    for factor in (1,2,4):
     n=min(N,k*factor)
     for mode in ('UNIFORM','RANDOM','SPECTRAL','ADAPTIVE'):
      if mode=='UNIFORM':idx=np.round(np.linspace(0,N-1,n)).astype(int)
      elif mode=='RANDOM':idx=order[:n]
      elif mode=='SPECTRAL':idx=design[k,factor]
      else:
       idx=list(np.round(np.linspace(0,N-1,k)).astype(int))
       while len(idx)<n:
        pred=V@np.linalg.lstsq(V[idx],y[idx],rcond=None)[0];distance=np.min(abs(t[:,None]-np.array(idx)[None,:]),axis=1);score=distance*(.15+np.exp(-abs(pred-.7)/.2));score[idx]=-1;idx.append(int(np.argmax(score)))
      M=V[idx];pred=V@np.linalg.lstsq(M,y[idx],rcond=None)[0];det=pred>.7;assert len(set(idx))==n
      rows.append(dict(trial=trial,scenario=scenario,k=k,m=n,factor=factor,mode=mode,rank_ok=int(np.linalg.matrix_rank(M)==k),cond=float(np.linalg.cond(M)),rmse=float(np.sqrt(np.mean((pred-x)**2))),regret=float(np.mean(cost*(det!=critical))),recall=float(det[critical].mean()) if critical.any() else None,fp=float(det[~critical].mean()) if (~critical).any() else None))
 summary=[]
 for key in sorted({(r['scenario'],r['k'],r['factor'],r['mode']) for r in rows}):
  rr=[r for r in rows if (r['scenario'],r['k'],r['factor'],r['mode'])==key];z=dict(zip(['scenario','k','factor','mode'],key))
  for field in ('rank_ok','rmse','regret','recall','fp'):
   vals=[r[field] for r in rr if r[field] is not None];z[field]=float(np.mean(vals)) if vals else None
  z['median_cond']=float(np.median([r['cond'] for r in rr]));summary.append(z)
 return dict(N=N,noise_sd=.035,records=rows,summary=summary)

if __name__=='__main__':
 with cf.ProcessPoolExecutor(3) as pool:
  fs={pool.submit(fn):name for name,fn in [('A',A),('E',E),('F',F)]}
  for fut in cf.as_completed(fs):
   name=fs[fut]
   try:v=fut.result();(D/f'{name}_next.json').write_text(json.dumps(v,indent=2));print(name,len(v['records']),flush=True)
   except Exception as e:print(name,repr(e),flush=True);raise
