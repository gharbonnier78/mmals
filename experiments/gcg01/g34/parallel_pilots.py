import json,time,os,concurrent.futures as cf
import numpy as np
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import lil_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
import torch
from torch import nn
D=os.path.dirname(__file__)
mean=lambda a:float(np.mean(a));median=lambda a:float(np.median(a))
def A():
 def instance(rng,n):
  b=n//4;p=rng.uniform(.06,.55,n);hi=p+rng.uniform(.015,.07,n);e=rng.uniform(.8,.98,n);lo=e-rng.uniform(.015,.05,n);c=rng.uniform(.03,.16,n)
  edges=sorted({tuple(sorted((i,(i+1)%n))) for i in range(n)}|{tuple(sorted((i,int(j)))) for i,j in enumerate(rng.integers(0,n,n)) if i!=j});goals=[(i,) for i in range(n)]+edges;hold=rng.uniform(.35,1.4,len(goals));bad=hold*rng.uniform(1.3,3.8,len(goals));good=hold*rng.uniform(.01,.12,len(goals));cap=rng.uniform(.1,.3,len(goals));norm=hold.sum();lin=c.copy();const=0.;quad=[]
  for k,ids in enumerate(goals):
   def local(bits):
    ix=np.array(ids);x=np.array(bits);risk=1-np.prod(1-p[ix]*(1-e[ix]*x));upper=1-np.prod(1-hi[ix]*(1-lo[ix]*x));return min(hold[k],good[k]+(bad[k]-good[k])*risk) if upper<=cap[k] else hold[k]
   a=local([0]*len(ids));const+=a
   if len(ids)==1:lin[ids[0]]+=local([1])-a
   else:
    v,w=local([1,0]),local([0,1]);lin[ids[0]]+=v-a;lin[ids[1]]+=w-a;quad.append(local([1,1])-v-w+a)
  ij=np.array(edges);q=np.array(quad);m=len(q);adj=np.zeros((n,n));adj[ij[:,0],ij[:,1]]=q;adj+=adj.T
  F=np.column_stack([p,hi,e,lo,c,lin,adj.sum(1),np.maximum(adj,0).sum(1),np.minimum(adj,0).sum(1),(adj!=0).sum(1),np.full(n,b/n)])
  mat=lil_matrix((1+3*m,n+m));mat[0,:n]=1;ub=np.zeros(1+3*m);ub[0]=b
  for k,(i,j) in enumerate(edges):
   y=n+k;a=1+3*k;mat[a,y]=1;mat[a,i]=-1;mat[a+1,y]=1;mat[a+1,j]=-1;mat[a+2,i]=1;mat[a+2,j]=1;mat[a+2,y]=-1;ub[a+2]=1
  t=time.perf_counter();res=milp(np.r_[lin,q],integrality=np.r_[np.ones(n),np.zeros(m)],bounds=Bounds(0,1),constraints=LinearConstraint(mat.tocsr(),-np.inf,ub),options={'time_limit':5,'mip_rel_gap':1e-9});tm=(time.perf_counter()-t)*1000
  assert res.status==0,res.message;y=(res.x[:n]>.5).astype(int);opt=(const+res.fun)/norm
  def score(sel):
   x=np.zeros(n);x[list(sel)]=1;return (const+lin@x+.5*x@adj@x)/norm
  assert abs(score(np.flatnonzero(y))-opt)<1e-8 and y.sum()<=b
  return n,b,F,lin,adj,score,y,opt,tm
 def generate(seed,ns,k):
  r=np.random.default_rng(seed);return [instance(r,n) for n in ns for _ in range(k)]
 train=generate(202612190,[8,16,32],24);test=generate(202612192,[8,16,32,48],8);X=np.concatenate([x[2] for x in train]);Y=np.concatenate([x[6] for x in train]);sc=StandardScaler().fit(X);t=time.perf_counter();model=MLPClassifier(hidden_layer_sizes=(24,12),max_iter=30,random_state=202612201,learning_rate_init=.003).fit(sc.transform(X),Y);train_s=time.perf_counter()-t;records=[]
 for i,(n,b,F,lin,adj,score,y,opt,tm) in enumerate(test):
  def prefix(order):return min(score(order[:k]) for k in range(b+1))
  def beam():
   beam=[frozenset()];best=score([])
   for _ in range(b):
    cand={s|{j} for s in beam for j in range(n) if j not in s};ordered=sorted((score(s),tuple(sorted(s)),s) for s in cand)[:8];best=min(best,ordered[0][0]);beam=[x[2] for x in ordered]
   return best
  def greedy():
   chosen=[];delta=lin.copy();best=score([])
   for _ in range(b):
    j=int(np.argmin(delta))
    if delta[j]>=-1e-12:break
    chosen.append(j);delta+=adj[j];delta[chosen]=np.inf;best=score(chosen)
   return best
  methods={'RANK':lambda:prefix(np.argsort(lin)),'GREEDY':greedy,'BEAM8':beam,'ML_PREFIX':lambda:prefix(np.argsort(-model.predict_proba(sc.transform(F))[:,1]))};records.append(dict(n=n,i=i,method='MILP',loss=opt,gap=0,ms=tm))
  for name,fn in methods.items():
   ts=[];vals=[]
   for _ in range(10):
    t=time.perf_counter();v=fn();ts.append((time.perf_counter()-t)*1000);vals.append(v)
   assert min(vals)>=opt-1e-8;records.append(dict(n=n,i=i,method=name,loss=vals[0],gap=vals[0]-opt,ms=median(ts)))
 summary=[dict(n=n,method=m,gap=mean([z['gap'] for z in records if z['n']==n and z['method']==m]),ms=median([z['ms'] for z in records if z['n']==n and z['method']==m])) for n in [8,16,32,48] for m in ['MILP','RANK','GREEDY','BEAM8','ML_PREFIX']]
 return dict(train_families=72,test_families=32,train_rows=len(Y),teacher_s=sum(x[-1] for x in train)/1000,train_s=train_s,params=sum(x.size for x in model.coefs_+model.intercepts_),iterations=model.n_iter_,summary=summary,records=records)
def B():
 torch.set_num_threads(1)
 def family(r):
  p=r.uniform(.08,.7);rel=r.uniform(.15,.85);return np.array([(1-p)*rel,(1-p)*(1-rel),p*rel,p*(1-rel)]),np.array([r.uniform(.03,.18),r.uniform(.55,.9),r.uniform(.8,.98),r.uniform(.5,.7),r.uniform(3,14),r.uniform(.45,1.4),r.uniform(.12,.4),r.uniform(.04,.18),r.uniform(.2,.8)])
 def step(b,c,a):
  haz,eff,acc,deg,*_=c
  if a==3:
   lik=np.array([1-acc,1-deg,acc,deg]);return [(float(b@lik),b*lik/(b@lik),1),(float(b@(1-lik)),b*(1-lik)/(b@(1-lik)),0)]
  x=b.copy()
  if a==4:x[:2]+=x[2:]*eff;x[2:]*=1-eff
  x[2:]+=x[:2]*haz;x[:2]*=1-haz
  return [(1.,x,2)]
 def cost(c,a):return c[7] if a==3 else c[8] if a==4 else .025
 def oracle(b,c,h,bu):
  p=b[2:].sum();q=np.full(5,np.inf);q[0]=p*c[4] if p<=c[6] else np.inf;q[1]=c[5]
  if h:
   for a in [2,3,4]:
    if bu>=int(a!=2):q[a]=cost(c,a)+sum(prob*min(oracle(bb,c,h-1,bu-int(a!=2))) for prob,bb,o in step(b,c,a))
  return q
 def row(pr,c,b,h,bu,hist):
  hv=np.zeros((3,4))
  for k,(a,o) in enumerate(hist):hv[k]=[1,a/4,o/2,int(a==3)]
  x=np.r_[pr[2:].sum(),pr[[0,2]].sum(),c,h/3,bu/2,hv.ravel()];q=oracle(b,c,h,bu);return x,q,np.isfinite(q),np.array([b[2:].sum(),step(b,c,3)[0][0],step(b,c,4)[0][1][2:].sum()])
 def generate(seed,n):
  r=np.random.default_rng(seed);fs=[];rows=[]
  for _ in range(n):
   pr,c=family(r);fs.append((pr,c));b=pr.copy();hist=[];bu=2
   for h in [3,2,1,0]:
    rows.append(row(pr,c,b,h,bu,hist))
    if h:
     a=int(r.choice([2]+([3,4] if bu else [])));opts=step(b,c,a);_,b,o=opts[int(r.choice(len(opts),p=[v[0] for v in opts]))];hist.append((a,o));bu-=int(a!=2)
  return fs,rows
 _,rows=generate(202612194,100);test,_=generate(202612195,50);X=np.array([z[0] for z in rows]);sc=StandardScaler().fit(X);X=torch.tensor(sc.transform(X),dtype=torch.float32);Q=torch.tensor(np.array([np.where(z[2],z[1],0) for z in rows]),dtype=torch.float32);M=torch.tensor(np.array([z[2] for z in rows]),dtype=torch.bool);P=torch.tensor(np.array([z[3] for z in rows]),dtype=torch.float32);records=[];times={};params={}
 def qloss(out,q,m):return ((out-q)**2)[m].mean()
 def rollout(pr,c,b,h,bu,hist,choose):
  a=choose(pr,c,b,h,bu,hist)
  if a==0:assert b[2:].sum()<=c[6]+1e-10;return np.array([b[2:].sum()*c[4],1.])
  if a==1:return np.array([c[5],0.])
  ret=sum(prob*rollout(pr,c,bb,h-1,bu-int(a!=2),hist+[(a,o)],choose) for prob,bb,o in step(b,c,a));ret[0]+=cost(c,a);return ret
 for mode in ['RAW','PRED','Q','JOINT']:
  for seed in [202612211,202612212,202612213]:
   torch.manual_seed(seed);t=time.perf_counter();enc=nn.Sequential(nn.Linear(X.shape[1],24),nn.Tanh(),nn.Linear(24,6),nn.Tanh()) if mode!='RAW' else nn.Identity();dim=6 if mode!='RAW' else X.shape[1];qh=nn.Sequential(nn.Linear(dim,16),nn.Tanh(),nn.Linear(16,5));ph=nn.Linear(dim,3);params[mode]=sum(p.numel() for p in list(enc.parameters())+list(qh.parameters())+list(ph.parameters()));opt=torch.optim.Adam(list(enc.parameters())+list(qh.parameters())+list(ph.parameters()),lr=.003)
   for ep in range(45):
    for ix in torch.randperm(len(X)).split(48):
     z=enc(X[ix]);q=qloss(qh(z),Q[ix],M[ix]);p=((ph(z)-P[ix])**2).mean();loss=p if mode=='PRED' else q+p if mode=='JOINT' else q;opt.zero_grad();loss.backward();opt.step()
   if mode!='RAW':
    qh=nn.Sequential(nn.Linear(dim,16),nn.Tanh(),nn.Linear(16,5));opt=torch.optim.Adam(qh.parameters(),lr=.003);Z=enc(X).detach()
    for ep in range(45):
     for ix in torch.randperm(len(X)).split(48):
      loss=qloss(qh(Z[ix]),Q[ix],M[ix]);opt.zero_grad();loss.backward();opt.step()
   times[f'{mode}:{seed}']=time.perf_counter()-t
   def choose(pr,c,b,h,bu,hist):
    x,q,mask,pred=row(pr,c,b,h,bu,hist);v=qh(enc(torch.tensor(sc.transform(x[None]),dtype=torch.float32))).detach().numpy()[0];v[~mask]=np.inf;return int(np.argmin(v))
   for i,(pr,c) in enumerate(test):
    v,g=rollout(pr,c,pr,3,2,[],choose);base=min(oracle(pr,c,3,2));assert v>=base-1e-8;records.append(dict(mode=mode,seed=seed,family=i,loss=float(v),regret=float(v-base),go=float(g)))
 for i,(pr,c) in enumerate(test):
  for mode,look in [('EXACT',3),('MPC1',1),('MPC3',3)]:
   v,g=rollout(pr,c,pr,3,2,[],lambda pr,c,b,h,bu,hist:int(np.argmin(oracle(b,c,min(h,look),bu))));records.append(dict(mode=mode,seed=0,family=i,loss=float(v),regret=float(v-min(oracle(pr,c,3,2))),go=float(g)))
 summary=[dict(mode=m,loss=mean([r['loss'] for r in records if r['mode']==m]),regret=mean([r['regret'] for r in records if r['mode']==m]),go=mean([r['go'] for r in records if r['mode']==m])) for m in ['EXACT','MPC1','MPC3','RAW','PRED','Q','JOINT']]
 return dict(train_families=100,train_rows=len(rows),test_families=50,params=params,train_times=times,summary=summary,records=records)
if __name__=='__main__':
 with cf.ProcessPoolExecutor(2) as pool:
  futures={pool.submit(fn):name for name,fn in [('A',A),('B',B)]}
  for fut in cf.as_completed(futures):
   name=futures[fut];result=fut.result();open(f'{D}/5f_parallel_{name}.json','w').write(json.dumps(result,indent=2));print(name,json.dumps({k:v for k,v in result.items() if k!='records'}),flush=True)
