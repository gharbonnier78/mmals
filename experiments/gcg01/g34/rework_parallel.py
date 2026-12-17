import ast,json,time,concurrent.futures as cf,warnings
from pathlib import Path
import numpy as np
import torch
from torch import nn
from scipy.optimize import milp,Bounds,LinearConstraint
from scipy.sparse import lil_matrix
from sklearn.preprocessing import StandardScaler
from sklearn.neural_network import MLPClassifier
from sklearn.exceptions import ConvergenceWarning
D=Path(__file__).parent
mean=lambda a:float(np.mean(a)) if len(a) else None
def helpers(axis,names):
 tree=ast.parse((D/'parallel_pilots.py').read_text()); parent=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name==axis)
 env=globals().copy();exec(compile(ast.Module(body=[x for x in parent.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[]),'parallel_pilots.py','exec'),env);return env

def A():
 instance=helpers('A',['instance'])['instance'];r=np.random.default_rng(202612220);tr=[instance(r,n) for n in (8,16,32) for _ in range(24)];r=np.random.default_rng(202612221);te=[instance(r,n) for n in (16,32,48) for _ in range(8)]
 X=np.concatenate([t[2] for t in tr]);Y=np.concatenate([t[6] for t in tr]);sc=StandardScaler().fit(X);records=[];fits=[]
 for seed in (2201,2202,2203):
  with warnings.catch_warnings(record=True) as w:
   warnings.simplefilter('always');net=MLPClassifier(hidden_layer_sizes=(24,12),max_iter=150,random_state=seed,learning_rate_init=.003).fit(sc.transform(X),Y)
  fits.append(dict(seed=seed,iterations=net.n_iter_,warning=any(issubclass(x.category,ConvergenceWarning) for x in w)))
  for i,(n,b,F,lin,adj,score,y,opt,tm) in enumerate(te):
   S=set();delta=lin.copy()
   for _ in range(b):
    j=int(np.argmin(delta))
    if delta[j]>=-1e-12:break
    S.add(j);delta+=adj[j];delta[list(S)]=np.inf
   start=score(S);assert start>=opt-1e-8
   for budget in (16,64):
    for mode in ('STATIC','MARGINAL','LEARNED','FULL_SWAP','GREEDY'):
     t=time.perf_counter();cur=set(S);v=start;used=0;limit=budget if mode not in ('FULL_SWAP','GREEDY') else (100000 if mode=='FULL_SWAP' else 0)
     prob=net.predict_proba(sc.transform(F))[:,1] if mode=='LEARNED' else None
     while used<limit:
      inside=sorted(cur);outside=sorted(set(range(n))-cur);d=lin+adj[:,inside].sum(1) if inside else lin.copy();moves=[(i,j) for i in inside for j in outside]+[(i,-1) for i in inside]+([(-1,j) for j in outside] if len(cur)<b else [])
      if not moves:break
      def key(move):
       i,j=move
       if mode=='LEARNED':return (0 if i<0 else prob[i])-(0 if j<0 else prob[j])
       a=lin if mode=='STATIC' else d
       return (0 if j<0 else a[j])-(0 if i<0 else a[i])
      moves.sort(key=lambda m:(key(m),m));best=v;new=None
      for i0,j in moves[:limit-used]:
       q=cur.copy()
       if i0>=0:q.remove(i0)
       if j>=0:q.add(j)
       z=score(q);used+=1
       if z<best-1e-12:best=z;new=q
      if new is None:break
      cur,v=new,best
     assert len(cur)<=b and opt-1e-8<=v<=start+1e-8
     records.append(dict(seed=seed,n=n,family=i,budget=budget,mode=mode,gap=v-opt,evals=used,ms=(time.perf_counter()-t)*1000))
 summary=[]
 for n in (16,32,48):
  for budget in (16,64):
   for mode in ('STATIC','MARGINAL','LEARNED','FULL_SWAP','GREEDY'):
    rr=[z for z in records if (z['n'],z['budget'],z['mode'])==(n,budget,mode)];summary.append(dict(n=n,budget=budget,mode=mode,gap=mean([z['gap'] for z in rr]),evals=mean([z['evals'] for z in rr]),median_ms=float(np.median([z['ms'] for z in rr]))))
 return dict(train_families=len(tr),test_families=len(te),fits=fits,summary=summary,records=records)

def B():
 torch.set_num_threads(1);env=helpers('B',['family','step','cost','oracle','row','generate']);family,step,cost,oracle,row,generate=[env[k] for k in ('family','step','cost','oracle','row','generate')]
 _,rows=generate(202612222,160);r=np.random.default_rng(202612223);test=[family(r) for _ in range(60)]
 def mask(b,c,h,bu):return np.array([b[2:].sum()<=c[6],True,h>0,h>0 and bu>0,h>0 and bu>0])
 def features(pr,c,h,bu,hist):
  hv=np.zeros((3,4))
  for k,(a,o) in enumerate(hist):hv[k]=[1,a/4,o/2,int(a==3)]
  return np.r_[pr[2:].sum(),pr[[0,2]].sum(),c,h/3,bu/2,hv.ravel()]
 X0=np.array([z[0] for z in rows]);sc=StandardScaler().fit(X0);X=torch.tensor(sc.transform(X0),dtype=torch.float32);Q=torch.tensor(np.array([np.where(z[2],z[1],0) for z in rows]),dtype=torch.float32);M=torch.tensor(np.array([z[2] for z in rows]),dtype=torch.bool);P=torch.tensor(np.array([z[3] for z in rows]),dtype=torch.float32)
 def transform(x,mode):
  if mode=='CONTEXT':x=x.clone();x[...,13:]=0
  return x
 def qloss(out,q,m):return ((out-q)**2)[m].mean()
 def rollout(pr,c,b,h,bu,hist,choose):
  a=choose(pr,c,b,h,bu,hist);assert mask(b,c,h,bu)[a]
  if a==0:return b[2:].sum()*c[4]
  if a==1:return c[5]
  return cost(c,a)+sum(prob*rollout(pr,c,bb,h-1,bu-int(a!=2),hist+[(a,o)],choose) for prob,bb,o in step(b,c,a))
 def pair(i,pr,c):
  p=pr[2:].sum();a=np.array([(1-p)*.1,(1-p)*.9,p*.1,p*.9]);b=np.array([(1-p)*.9,(1-p)*.1,p*.9,p*.1]);qa=oracle(a,c,3,2);qb=oracle(b,c,3,2);ia=int(np.argmin(qa));ib=int(np.argmin(qb));return i,a,b,c,float((qa[ib]-qa[ia]+qb[ia]-qb[ib])/2),ia,ib
 pairs=[pair(i,pr,c) for i,(pr,c) in enumerate(test)];pos=[];r2=np.random.default_rng(202612224);attempts=0
 for i in range(1500):
  pr,c=family(r2);p=pair(i,pr,c);attempts+=1
  if p[4]>1e-6:pos.append(p)
  if len(pos)==40:break
 rec=[];diag=[];params={}
 for mode in ('RAW','CONTEXT','PRED','Q','JOINT'):
  for seed in (2211,2212,2213):
   torch.manual_seed(seed);dim=X.shape[1];latent=mode!='RAW';enc=nn.Sequential(nn.Linear(dim,24),nn.Tanh(),nn.Linear(24,6),nn.Tanh()) if latent else nn.Identity();d=6 if latent else dim;qh=nn.Sequential(nn.Linear(d,16),nn.Tanh(),nn.Linear(16,5));ph=nn.Linear(d,3);params[mode]=sum(p.numel() for p in list(enc.parameters())+list(qh.parameters())+list(ph.parameters()));opt=torch.optim.Adam(list(enc.parameters())+list(qh.parameters())+list(ph.parameters()),lr=.003);XX=transform(X,mode)
   for ep in range(45):
    for ix in torch.randperm(len(X)).split(64):
     z=enc(XX[ix]);q=qloss(qh(z),Q[ix],M[ix]);p=((ph(z)-P[ix])**2).mean();loss=p if mode=='PRED' else q+p if mode=='JOINT' else q;opt.zero_grad();loss.backward();opt.step()
   qh=nn.Sequential(nn.Linear(d,16),nn.Tanh(),nn.Linear(16,5));opt=torch.optim.Adam(qh.parameters(),lr=.003);Z=enc(XX).detach()
   for ep in range(45):
    for ix in torch.randperm(len(X)).split(64):
     loss=qloss(qh(Z[ix]),Q[ix],M[ix]);opt.zero_grad();loss.backward();opt.step()
   def encode(pr,c,h,bu,hist):return enc(transform(torch.tensor(sc.transform(features(pr,c,h,bu,hist)[None]),dtype=torch.float32),mode)).detach()
   def choose(pr,c,b,h,bu,hist):
    v=qh(encode(pr,c,h,bu,hist)).detach().numpy()[0];v[~mask(b,c,h,bu)]=np.inf;return int(np.argmin(v))
   for i,(pr,c0) in enumerate(test):
    for regime in ('matched','goal_shift','audit_shift'):
     c=c0.copy()
     if regime=='goal_shift':c[4]*=1.5;c[5]*=.65;c[6]*=.8
     if regime=='audit_shift':c[2]=.70;c[3]=.50
     v=rollout(pr,c,pr,3,2,[],choose);o=min(oracle(pr,c,3,2));assert v>=o-1e-8;rec.append(dict(mode=mode,seed=seed,family=i,regime=regime,regret=float(v-o),loss=float(v)))
   for group,pp in [('natural',pairs),('targeted',pos)]:
    for i,a,b,c,cr,ia,ib in pp:
     za=encode(a,c,3,2,[]);zb=encode(b,c,3,2,[]);aa=choose(a,c,a,3,2,[]);ab=choose(b,c,b,3,2,[]);qa=oracle(a,c,3,2);qb=oracle(b,c,3,2);diag.append(dict(mode=mode,seed=seed,group=group,family=i,cross_regret=cr,distance=float(torch.linalg.vector_norm(za-zb)),oracle_distinct=ia!=ib,learned_distinct=aa!=ab,both_optimal=bool(qa[aa]-qa[ia]<1e-8 and qb[ab]-qb[ib]<1e-8)))
 for i,(pr,c0) in enumerate(test):
  for regime in ('matched','goal_shift','audit_shift'):
   c=c0.copy()
   if regime=='goal_shift':c[4]*=1.5;c[5]*=.65;c[6]*=.8
   if regime=='audit_shift':c[2]=.70;c[3]=.50
   for mode,look in [('EXACT',3),('MPC1',1),('MPC3',3)]:
    v=rollout(pr,c,pr,3,2,[],lambda pr,c,b,h,bu,hist:int(np.argmin(oracle(b,c,min(h,look),bu))));rec.append(dict(mode=mode,seed=0,family=i,regime=regime,loss=float(v),regret=float(v-min(oracle(pr,c,3,2)))))
 summary=[dict(mode=m,regime=g,regret=mean([z['regret'] for z in rec if z['mode']==m and z['regime']==g])) for m in ('EXACT','MPC1','MPC3','RAW','CONTEXT','PRED','Q','JOINT') for g in ('matched','goal_shift','audit_shift')]
 ds=[]
 for m in ('RAW','CONTEXT','PRED','Q','JOINT'):
  for group in ('natural','targeted'):
   rr=[z for z in diag if z['mode']==m and z['group']==group and z['cross_regret']>1e-6];ds.append(dict(mode=m,group=group,n=len(rr),distinct=mean([z['learned_distinct'] for z in rr]),both_optimal=mean([z['both_optimal'] for z in rr]),distance=mean([z['distance'] for z in rr])))
 return dict(train_rows=len(rows),test_families=len(test),params=params,natural_positive=sum(p[4]>1e-6 for p in pairs),targeted_attempts=attempts,targeted_positive=len(pos),summary=summary,diagnostic=ds,records=rec,pairs=diag)
if __name__=='__main__':
 with cf.ProcessPoolExecutor(2) as pool:
  fs={pool.submit(fn):name for name,fn in [('A',A),('B',B)]}
  for f in cf.as_completed(fs):
   name=fs[f];v=f.result();(D/f'5f_rework_{name}.json').write_text(json.dumps(v,indent=2));print(name,json.dumps({k:x for k,x in v.items() if k not in ('records','pairs')}),flush=True)
