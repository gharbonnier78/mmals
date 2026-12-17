import json,time,concurrent.futures as cf
from pathlib import Path
from functools import lru_cache
import numpy as np
import torch
from torch import nn
from sklearn.preprocessing import StandardScaler
from rework_parallel import helpers
D=Path(__file__).parent
E=helpers('B',['family','step','cost','oracle','row','generate'])
family,step,cost,oracle,row,generate=[E[k] for k in ('family','step','cost','oracle','row','generate')]
def mask(b,c,h,bu):return np.array([b[2:].sum()<=c[6],True,h>0,h>0 and bu>0,h>0 and bu>0])
def prior(p,rel):return np.array([(1-p)*rel,(1-p)*(1-rel),p*rel,p*(1-rel)])
def feat(pr,c,h,bu,hist):
 hv=np.zeros((3,4))
 for k,(a,o) in enumerate(hist):hv[k]=[1,a/4,o/2,int(a==3)]
 return np.r_[pr[2:].sum(),pr[[0,2]].sum(),c,h/3,bu/2,hv.ravel()]
def summary(rows,keys,metrics):
 out=[]
 for key in sorted({tuple(r[k] for k in keys) for r in rows}):
  rr=[r for r in rows if tuple(r[k] for k in keys)==key];out.append(dict(zip(keys,key))|{'n':len(rr)}|{m:float(np.mean([r[m] for r in rr])) for m in metrics})
 return out

def A():
 torch.set_num_threads(1)
 def case(r,h):
  b,c=family(r);return b,c,h,3
 def afeat(b,c,h,bu):return np.r_[b,c,h/5,bu/3]
 def planner(c):
  calls=0
  @lru_cache(None)
  def V(bt,hh,bb):
   nonlocal calls;calls+=1
   z=np.array(bt);return min(Q(z,hh,bb,a) for a in np.flatnonzero(mask(z,c,hh,bb)))
  def Q(z,hh,bb,a):
   if a==0:return float(z[2:].sum()*c[4])
   if a==1:return float(c[5])
   return cost(c,a)+sum(p*V(tuple(q),hh-1,bb-int(a!=2)) for p,q,_ in step(z,c,a))
  return Q,lambda:calls
 r=np.random.default_rng(202612230);tr=[case(r,h) for h in (3,4) for _ in range(100)]
 X=np.array([afeat(*z) for z in tr]);sc=StandardScaler().fit(X);Xt=torch.tensor(sc.transform(X),dtype=torch.float32);targets=[];masks=[]
 for b,c,h,bu in tr:
  q=oracle(b,c,h,bu);m=np.isfinite(q);targets.append(np.where(m,q-min(q),0));masks.append(m)
 Y=torch.tensor(np.array(targets),dtype=torch.float32);M=torch.tensor(np.array(masks),dtype=torch.bool)
 r=np.random.default_rng(202612231);test=[case(r,h) for h in (4,5) for _ in range(24)];records=[];fits=[]
 for seed in (2301,2302,2303):
  torch.manual_seed(seed);net=nn.Sequential(nn.Linear(X.shape[1],32),nn.Tanh(),nn.Linear(32,16),nn.Tanh(),nn.Linear(16,5));opt=torch.optim.Adam(net.parameters(),lr=.003);t=time.perf_counter()
  for _ in range(80):
   for ix in torch.randperm(len(X)).split(32):
    loss=((net(Xt[ix])-Y[ix])**2)[M[ix]].mean();opt.zero_grad();loss.backward();opt.step()
  fits.append({'seed':seed,'train_s':time.perf_counter()-t,'train_mse':float(((net(Xt)-Y)**2)[M].mean().detach())})
  for fid,(b,c,h,bu) in enumerate(test):
   for regime in ('matched','goal_shift'):
    c1=c.copy()
    if regime=='goal_shift':c1[4]*=1.5;c1[5]*=.65;c1[6]*=.8
    true=oracle(b,c1,h,bu);best=min(true);ad=np.flatnonzero(mask(b,c1,h,bu));terms=[int(a) for a in ad if a<2];non=[int(a) for a in ad if a>=2]
    for k in (1,2,3):
     for mode in ('LOWER','MPC1','MPC2','ML','FULL'):
      if mode=='FULL' and k!=3:continue
      t=time.perf_counter();Q,work=planner(c1)
      if mode=='ML':
       v=net(torch.tensor(sc.transform(afeat(b,c1,h,bu)[None]),dtype=torch.float32)).detach().numpy()[0];order=sorted(non,key=lambda a:(v[a],a))
      elif mode=='LOWER':order=sorted(non,key=lambda a:(cost(c1,a),a))
      elif mode=='FULL':order=non
      else:
       look=1 if mode=='MPC1' else 2;order=sorted(non,key=lambda a:(Q(b,look,bu,a),a))
      ranking_nodes=work();chosen=terms+order[:k];vals=[Q(b,h,bu,a) for a in chosen];a=chosen[int(np.argmin(vals))];value=min(vals);assert abs(value-true[a])<1e-8 and value>=best-1e-8
      records.append(dict(seed=seed,family=fid,h=h,regime=regime,k=k,mode=mode,regret=float(value-best),optimal=int(value-best<1e-8),nodes=work(),ranking_nodes=ranking_nodes,ms=(time.perf_counter()-t)*1000))
 return dict(train_families=len(tr),test_families=len(test),fits=fits,summary=summary(records,['h','regime','k','mode'],['regret','optimal','nodes','ranking_nodes','ms']),records=records)

def B():
 torch.set_num_threads(1)
 def state(pr,c,h=3,bu=2,hist=(),b=None):return (pr,c,pr if b is None else b,h,bu,list(hist))
 def datum(s):
  pr,c,b,h,bu,hist=s;return row(pr,c,b,h,bu,hist)
 def pairs(pr,c):
  p=pr[2:].sum();a=prior(p,.1);b=prior(p,.9);c2=c.copy();c2[4]*=1.6;c2[5]*=.6
  yield 'reliability',state(a,c),state(b,c)
  yield 'goal',state(pr,c),state(pr,c2)
  ss=[]
  for rel in (.1,.9):
   lb=rel*c[2]+(1-rel)*c[3];lg=1-lb;pp=p*lg/(p*lg+(1-p)*lb);q=prior(pp,rel);z=step(q,c,3)[0][1];assert abs(z[2:].sum()-p)<1e-10;ss.append(state(q,c,2,1,[(3,1)],z))
  yield 'history',*ss
 def cross(s,t):
  a=datum(s)[1];b=datum(t)[1];i=int(np.argmin(a));j=int(np.argmin(b));v=(a[j]-a[i]+b[i]-b[j])/2;return float(v),i,j
 r=np.random.default_rng(202612232);train=[family(r) for _ in range(120)];_,natural=generate(202612233,120);data=list(natural);train_pairs=[]
 for pr,c in train:
  for kind,a,b in pairs(pr,c):
   v,i,j=cross(a,b);ix=len(data);data.extend([datum(a),datum(b)]);train_pairs.append((kind,ix,ix+1,v))
 X0=np.array([z[0] for z in data]);sc=StandardScaler().fit(X0);X=torch.tensor(sc.transform(X0),dtype=torch.float32);Q=torch.tensor(np.array([np.where(z[2],z[1],0) for z in data]),dtype=torch.float32);M=torch.tensor(np.array([z[2] for z in data]),dtype=torch.bool);P=torch.tensor(np.array([z[3] for z in data]),dtype=torch.float32)
 pos=[(i,j) for _,i,j,v in train_pairs if np.isfinite(v) and v>.01];I=torch.tensor([i for i,j in pos]);J=torch.tensor([j for i,j in pos]);assert len(I)>0
 r=np.random.default_rng(202612234);test=[family(r) for _ in range(60)];test_pairs=[(fid,kind,a,b,*cross(a,b)) for fid,(pr,c) in enumerate(test) for kind,a,b in pairs(pr,c)];records=[];diag=[];fits=[]
 def qloss(out,q,m):return ((out-q)**2)[m].mean()
 def rollout(s,choose):
  pr,c,b,h,bu,hist=s;a=choose(s);assert mask(b,c,h,bu)[a]
  if a==0:return float(b[2:].sum()*c[4])
  if a==1:return float(c[5])
  return cost(c,a)+sum(prob*rollout(state(pr,c,h-1,bu-int(a!=2),hist+[(a,o)],bb),choose) for prob,bb,o in step(b,c,a))
 for mode in ('RAW','Q','JOINT','JOINT_PAIR'):
  for seed in (2311,2312,2313):
   torch.manual_seed(seed);raw=mode=='RAW';enc=nn.Identity() if raw else nn.Sequential(nn.Linear(X.shape[1],24),nn.Tanh(),nn.Linear(24,6),nn.Tanh());dim=X.shape[1] if raw else 6;qh=nn.Sequential(nn.Linear(dim,16),nn.Tanh(),nn.Linear(16,5));ph=nn.Linear(dim,3);opt=torch.optim.Adam(list(enc.parameters())+list(qh.parameters())+list(ph.parameters()),lr=.003);t0=time.perf_counter()
   for ep in range(35):
    for ix in torch.randperm(len(X)).split(64):
     z=enc(X[ix]);q=qloss(qh(z),Q[ix],M[ix]);p=((ph(z)-P[ix])**2).mean();loss=q+p if mode.startswith('JOINT') else q
     pi=torch.randint(len(I),(32,));dist=torch.linalg.vector_norm(enc(X[I[pi]])-enc(X[J[pi]]),dim=1);pen=torch.relu(1-dist).square().mean()
     if mode=='JOINT_PAIR':loss=loss+.1*pen
     opt.zero_grad();loss.backward();opt.step()
   qh=nn.Sequential(nn.Linear(dim,16),nn.Tanh(),nn.Linear(16,5));opt=torch.optim.Adam(qh.parameters(),lr=.003);Z=enc(X).detach()
   for ep in range(35):
    for ix in torch.randperm(len(X)).split(64):
     loss=qloss(qh(Z[ix]),Q[ix],M[ix]);opt.zero_grad();loss.backward();opt.step()
   fits.append(dict(mode=mode,seed=seed,train_s=time.perf_counter()-t0,params=sum(p.numel() for p in list(enc.parameters())+list(qh.parameters())+list(ph.parameters()))))
   def encode(s):
    pr,c,b,h,bu,hist=s;return enc(torch.tensor(sc.transform(feat(pr,c,h,bu,hist)[None]),dtype=torch.float32)).detach()
   def choose(s):
    pr,c,b,h,bu,hist=s;v=qh(encode(s)).detach().numpy()[0];v[~mask(b,c,h,bu)]=np.inf;return int(np.argmin(v))
   for fid,(pr,c) in enumerate(test):
    for regime in ('matched','goal_shift','audit_shift'):
     cc=c.copy()
     if regime=='goal_shift':cc[4]*=1.5;cc[5]*=.65;cc[6]*=.8
     if regime=='audit_shift':cc[2]=.70;cc[3]=.50
     s=state(pr,cc);v=rollout(s,choose);o=min(oracle(pr,cc,3,2));assert v>=o-1e-8;records.append(dict(mode=mode,seed=seed,family=fid,regime=regime,regret=float(v-o)))
   for fid,kind,a,b,v,i,j in test_pairs:
    if not np.isfinite(v) or v<=.01:continue
    aa,bb=choose(a),choose(b);qa,qb=datum(a)[1],datum(b)[1];dist=float(torch.linalg.vector_norm(encode(a)-encode(b)));diag.append(dict(mode=mode,seed=seed,family=fid,kind=kind,cross_regret=v,distance=dist,both_optimal=int(qa[aa]-qa[i]<1e-8 and qb[bb]-qb[j]<1e-8),pair_regret=float((qa[aa]-qa[i]+qb[bb]-qb[j])/2)))
 for fid,(pr,c) in enumerate(test):
  for regime in ('matched','goal_shift','audit_shift'):
   cc=c.copy()
   if regime=='goal_shift':cc[4]*=1.5;cc[5]*=.65;cc[6]*=.8
   if regime=='audit_shift':cc[2]=.70;cc[3]=.50
   for mode,look in [('MPC1',1),('EXACT',3)]:
    s=state(pr,cc);v=rollout(s,lambda s:int(np.argmin(oracle(s[2],s[1],min(s[3],look),s[4]))));records.append(dict(mode=mode,seed=0,family=fid,regime=regime,regret=float(v-min(oracle(pr,cc,3,2)))))
 counts={k:sum(kind==k and np.isfinite(v) and v>.01 for _,kind,_,_,v,_,_ in test_pairs) for k in ('reliability','goal','history')}
 return dict(train_rows=len(data),train_positive_pairs=len(pos),test_families=len(test),positive_test_pairs=counts,fits=fits,summary=summary(records,['mode','regime'],['regret']),diagnostic=summary(diag,['mode','kind'],['both_optimal','pair_regret','distance']),records=records,pairs=diag)

if __name__=='__main__':
 with cf.ProcessPoolExecutor(2) as pool:
  fs={pool.submit(fn):name for name,fn in [('A',A),('B',B)]}
  for f in cf.as_completed(fs):
   name=fs[f];v=f.result();(D/f'5f_rework2_{name}.json').write_text(json.dumps(v,indent=2));print(name,json.dumps({k:x for k,x in v.items() if k not in ('records','pairs')}),flush=True)
