import json,time,concurrent.futures as cf
from pathlib import Path
from functools import lru_cache
import numpy as np
from scipy.linalg import eigh
from scipy.spatial.distance import cdist
from rework2_parallel import family,step,oracle,feat,summary
D=Path(__file__).parent

def standard(x):return x.mean(0),np.maximum(x.std(0),1e-6)
def rbf(x,y,g):return np.exp(-cdist(x,y,'sqeuclidean')/g)
def width(x):
 d=cdist(x,x,'sqeuclidean');return max(float(np.median(d[d>1e-12])),1e-6) if np.any(d>1e-12) else 1.
def ridge(X,Y):return np.linalg.solve(X.T@X+.1*np.eye(X.shape[1]),X.T@Y)

def E():
 def data(seed,n,reg):
  rng=np.random.default_rng(seed);rows=[]
  for i in range(n):
   pr,c=family(rng)
   if reg=='goal':c[4]*=1.5;c[5]*=.65;c[6]*=.8
   if reg=='audit':c[2]=.70;c[3]=.50
   opts=step(pr,c,3);_,b,o=opts[int(rng.choice(2,p=[v[0] for v in opts]))];q=oracle(b,c,2,1);assert np.isfinite(q[1:]).all()
   p=np.array([b[2:].sum(),step(b,c,3)[0][0],step(b,c,2)[0][1][2:].sum(),step(b,c,4)[0][1][2:].sum()]);rows.append((feat(pr,c,2,1,[(3,o)]),b,c,q,p))
  return rows
 records=[];spectra=[]
 for seed in range(5):
  tr=data(202612300+seed,200,'matched');tests={r:data(202612320+seed,60,r) for r in ('matched','goal','audit')};X=np.array([r[0] for r in tr]);C=np.array([r[2] for r in tr]);B=np.array([r[1] for r in tr]);P=np.array([r[4] for r in tr]);Q=np.array([r[3][1:]-r[3][1] for r in tr]);xm,xs=standard(X);cm,cs=standard(C);X=(X-xm)/xs;C=(C-cm)/cs;gx=width(X);Kx=rbf(X,X,gx);system=Kx+.03*np.eye(len(X))
  def evaluate(name,k,Z,encode):
   W=ridge(np.c_[np.ones(len(X)),C,Z],Q)
   for reg,rows in tests.items():
    xx=(np.array([r[0] for r in rows])-xm)/xs;cc=(np.array([r[2] for r in rows])-cm)/cs;zz=encode(xx,rows);pred=np.c_[np.ones(len(rows)),cc,zz]@W
    for i,(_,b,c,q,_) in enumerate(rows):
     terms=[a for a in (0,1) if np.isfinite(q[a])];p=np.r_[q[0],q[1]+pred[i]];order=sorted([2,3,4],key=lambda a:(p[a],a));best=min(q)
     for planner,act in [('DIRECT',min(terms+[2,3,4],key=lambda a:(p[a],a))),('VERIFY1',min(terms+order[:1],key=lambda a:(q[a],a)))]:
      gap=float(q[act]-best);assert gap>=-1e-10 and np.isfinite(q[act]);records.append(dict(seed=seed,regime=reg,family=i,mode=name,k=k,planner=planner,regret=gap,optimal=int(gap<1e-9)))
  for name,target in {'HISTORY':X,'PHYSICAL':B[:,2:].sum(1)[:,None],'BELIEF':B,'PREDICTIVE':P,'ADVANTAGE':Q[:,1:]}.items():
   mu,sd=standard(target);T=(target-mu)/sd;K=rbf(T,T,width(T));Kc=K-K.mean(0)[None,:]-K.mean(1)[:,None]+K.mean();v,U=eigh(Kc);assert v[0]>-1e-8;ix=np.argsort(v)[::-1];v=v[ix];U=U[:,ix];spectra.append(dict(seed=seed,mode=name,min_eigen=float(v[-1]),first6_fraction=float(v[:6].sum()/v.clip(0).sum())))
   for k in (2,6):
    Z=U[:,:k]*np.sqrt(v[:k]);Z/=np.maximum(Z.std(0),1e-8);W=np.linalg.solve(system,Z);evaluate(name,k,Kx@W,lambda xx,rows:rbf(xx,X,gx)@W)
  evaluate('RAW',X.shape[1],X,lambda xx,rows:xx);evaluate('BELIEF_RAW',4,B,lambda xx,rows:np.array([r[1] for r in rows]));evaluate('CONTEXT',0,np.zeros((len(X),0)),lambda xx,rows:np.zeros((len(rows),0)))
  for reg,rows in tests.items():
   for i,(_,b,c,q,_) in enumerate(rows):
    for name,act in [('MPC1',int(np.argmin(oracle(b,c,1,1)))),('EXACT',int(np.argmin(q)))]:
     gap=float(q[act]-min(q));records.append(dict(seed=seed,regime=reg,family=i,mode=name,k=0,planner='REFERENCE',regret=gap,optimal=int(gap<1e-9)))
 return dict(train_families_per_seed=200,test_families_per_seed_regime=60,seeds=5,records=records,spectra=spectra,summary=summary(records,['regime','mode','k','planner'],['regret','optimal']))

def A():
 def catalog(c,n):return [(-1,0.,.025)]+[(3,float(f),float(c[7]*(.6+.8*f))) for f in np.linspace(.35,1,n)]+[(4,float(f),float(c[8]*(.6+.8*f))) for f in np.linspace(.35,1,n)]
 def make(c,n):
  cat=catalog(c,n);calls=0
  def terminal(b):return [(float(c[5]),1)]+([(float(b[2:].sum()*c[4]),0)] if b[2:].sum()<=c[6] else [])
  def tr(b,a):
   typ,f,w=cat[a-2];cc=c.copy()
   if typ==3:cc[2:4]=.5+f*(c[2:4]-.5)
   if typ==4:cc[1]*=f
   return step(b,cc,2 if typ==-1 else typ)
  def av(h,bu):return list(range(2,2+len(cat))) if h and bu else [2] if h else []
  @lru_cache(None)
  def V(bt,h,bu):
   nonlocal calls;calls+=1;b=np.array(bt);return min([x[0] for x in terminal(b)]+[Q(b,h,bu,a) for a in av(h,bu)])
  def Q(b,h,bu,a):return cat[a-2][2]+sum(p*V(tuple(q),h-1,bu-int(a!=2)) for p,q,_ in tr(b,a))
  def lb(b,h,bu,a):return cat[a-2][2]+sum(p*min([x[0] for x in terminal(q)]+[cat[j-2][2] for j in av(h-1,bu-int(a!=2))]) for p,q,_ in tr(b,a))
  return Q,terminal,av,lb,lambda:calls
 def features(b,c,h,bu,a,n):
  typ,f,w=catalog(c,n)[a-2];return np.r_[b,c,h/4,bu/2,typ==3,typ==4,f,w]
 rng=np.random.default_rng(202612340);X=[];Y=[];teacher_nodes=0
 for _ in range(80):
  b,c=family(rng);h=3;bu=2;n=3;Q,term,av,lb,count=make(c,n);values=[Q(b,h,bu,a) for a in av(h,bu)];base=min([x[0] for x in term(b)]+values)
  for a,v in zip(av(h,bu),values):X.append(features(b,c,h,bu,a,n));Y.append(v-base)
  teacher_nodes+=count()
 X=np.array(X);Y=np.array(Y);mu,sd=standard(X);X=(X-mu)/sd;gx=width(X);K=rbf(X,X,gx);w=np.linalg.solve(K+.1*np.eye(len(X)),Y)
 rng=np.random.default_rng(202612341);test=[family(rng) for _ in range(24)];records=[]
 for n in (1,3,5):
  for i,(b,c) in enumerate(test):
   h=3;bu=2;Q,term,av,lb,count=make(c,n);values={a:Q(b,h,bu,a) for a in av(h,bu)};best=min([x[0] for x in term(b)]+list(values.values()));full_nodes=count();assert all(lb(b,h,bu,a)<=v+1e-10 for a,v in values.items())
   for mode in ('LOWER','MPC1','MPC2','LEARNED','FULL'):
    for cap in ((1,2) if mode!='FULL' else (100,)):
     Q,term,av,lb,count=make(c,n);start=time.perf_counter();actions=av(h,bu);bounds={a:lb(b,h,bu,a) for a in actions};value=min(x[0] for x in term(b));checked=0;pending=[];pruned=0
     if mode=='LOWER':order=sorted(actions,key=lambda a:(bounds[a],a))
     elif mode=='LEARNED':
      v=rbf((np.array([features(b,c,h,bu,a,n) for a in actions])-mu)/sd,X,gx)@w;order=[actions[j] for j in np.argsort(v)]
     elif mode=='FULL':order=actions
     else:order=sorted(actions,key=lambda a:(Q(b,int(mode[-1]),bu,a),a))
     rank_nodes=count()
     for a in order:
      if mode!='FULL' and bounds[a]>=value-1e-12:pruned+=1;continue
      if checked>=cap:pending.append(a);continue
      value=min(value,Q(b,h,bu,a));checked+=1
     lower=min([value]+[bounds[a] for a in pending]);cert=int(value-lower<=1e-9);assert lower<=best+1e-9 and value>=best-1e-9 and (not cert or abs(value-best)<1e-9)
     records.append(dict(n=n,actions=len(actions),family=i,mode=mode,cap=cap,regret=float(value-best),optimal=int(value-best<1e-9),cert=cert,nodes=count(),rank_nodes=rank_nodes,checked=checked,pruned=pruned,full_nodes=full_nodes,ms=(time.perf_counter()-start)*1000))
 return dict(train_families=80,train_rows=len(X),test_families=24,teacher_nodes=teacher_nodes,records=records,summary=summary(records,['n','mode','cap'],['regret','optimal','cert','nodes','rank_nodes','ms','checked']))

if __name__=='__main__':
 with cf.ProcessPoolExecutor(2) as pool:
  jobs={pool.submit(fn):name for name,fn in [('A',A),('E',E)]}
  for fut in cf.as_completed(jobs):
   name=jobs[fut];v=fut.result();(D/f'{name}_results.json').write_text(json.dumps(v,indent=2));print(name,'complete',len(v['records']),flush=True)
