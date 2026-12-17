import json, concurrent.futures as cf, time, numpy as np, torch
from torch import nn
from functools import lru_cache
from sklearn.preprocessing import StandardScaler
from pathlib import Path
from rework2_parallel import family,step,cost,oracle,mask,summary
D=Path(__file__).parent

def A():
 torch.set_num_threads(1)
 def f(b,c,h,bu):return np.r_[b,c,h/5,bu/3]
 r=np.random.default_rng(202612250);tr=[(*family(r),h,3) for h in (3,4) for _ in range(80)];X=np.array([f(*z) for z in tr]);sc=StandardScaler().fit(X);Xt=torch.tensor(sc.transform(X),dtype=torch.float32);qs=np.array([oracle(*z) for z in tr]);m=np.isfinite(qs);Y=torch.tensor(np.where(m,qs-np.min(qs,axis=1)[:,None],0),dtype=torch.float32);M=torch.tensor(m);nets=[];fits=[]
 for seed in (2501,2502,2503):
  torch.manual_seed(seed);net=nn.Sequential(nn.Linear(X.shape[1],32),nn.Tanh(),nn.Linear(32,16),nn.Tanh(),nn.Linear(16,5));opt=torch.optim.Adam(net.parameters(),lr=.003);t=time.perf_counter()
  for _ in range(60):
   for ix in torch.randperm(len(X)).split(32):
    loss=((net(Xt[ix])-Y[ix])**2)[M[ix]].mean();opt.zero_grad();loss.backward();opt.step()
  nets.append(net);fits.append(time.perf_counter()-t)
 def plan(b,c,h,bu,mode,cap,net):
  @lru_cache(None)
  def mdp(x,h,bu):
   v=min(x*c[4],c[5]);
   if h:
    for a in (2,4):
     if a==4 and not bu:continue
     p=(x*(1-c[1]) if a==4 else x);p=p+(1-p)*c[0]
     v=min(v,cost(c,a)+(1-p)*mdp(0,h-1,bu-int(a!=2))+p*mdp(1,h-1,bu-int(a!=2)))
   return v
  def lb(z,hh,bb,a):
   return cost(c,a)+sum(p*((1-q[2:].sum())*mdp(0,hh-1,bb-int(a!=2))+q[2:].sum()*mdp(1,hh-1,bb-int(a!=2))) for p,q,_ in step(z,c,a))
  work=0;skips=0
  @lru_cache(None)
  def V(bt,hh,bb):
   nonlocal work
   if work>=cap:raise RuntimeError('cap')
   work+=1;return solve(np.array(bt),hh,bb,False)[1]
  def Q(z,hh,bb,a):
   if a==0:return float(z[2:].sum()*c[4])
   if a==1:return float(c[5])
   return cost(c,a)+sum(p*V(tuple(q),hh-1,bb-int(a!=2)) for p,q,_ in step(z,c,a))
  def solve(z,hh,bb,root):
   nonlocal skips
   ad=np.flatnonzero(mask(z,c,hh,bb));term=[int(a) for a in ad if a<2];a=min(term,key=lambda a:Q(z,hh,bb,a));v=Q(z,hh,bb,a);non=[int(a) for a in ad if a>=2];bounds={a:lb(z,hh,bb,a) for a in non}
   if root and mode=='ML':
    pred=net(torch.tensor(sc.transform(f(z,c,hh,bb)[None]),dtype=torch.float32)).detach().numpy()[0];non.sort(key=lambda a:(pred[a],a))
   else:non.sort(key=lambda a:(bounds[a],a))
   complete=True
   for j in non:
    if bounds[j]>v+1e-12:skips+=1;continue
    try:q=Q(z,hh,bb,j)
    except RuntimeError as e:
     if str(e)!='cap' or not root:raise
     complete=False;break
    if q<v-1e-12 or abs(q-v)<=1e-12 and j<a:a,v=j,q
   return a,v,complete
  a,v,done=solve(b,h,bu,True);return a,v,done,work,mdp.cache_info().misses,skips
 r=np.random.default_rng(202612251);test=[(*family(r),h,3) for h in (4,5) for _ in range(12)];rows=[]
 for fid,(pr,c0,H,B) in enumerate(test):
  for regime in ('matched','goal_shift'):
   c=c0.copy()
   if regime=='goal_shift':c[4]*=1.5;c[5]*=.65;c[6]*=.8
   exact=min(oracle(pr,c,H,B))
   for cap in (64,256,100000):
    for mode,seed,net in [('BOUND',0,None)]+[('ML',s,n) for s,n in zip((2501,2502,2503),nets)]:
     work=mdp=skip=mass=done_mass=0.;t=time.perf_counter()
     def walk(b,h,bu,p):
      nonlocal work,mdp,skip,mass,done_mass
      a,v,done,w,m,s=plan(b,c,h,bu,mode,cap,net);work+=p*w;mdp+=p*m;skip+=p*s;mass+=p;done_mass+=p*done;assert mask(b,c,h,bu)[a] and w<=cap
      if a<2:return float(b[2:].sum()*c[4]) if a==0 else float(c[5])
      return cost(c,a)+sum(prob*walk(q,h-1,bu-int(a!=2),p*prob) for prob,q,_ in step(b,c,a))
     val=walk(pr,H,B,1.);assert val>=exact-1e-8
     if cap==100000:assert abs(val-exact)<1e-8
     rows.append(dict(family=fid,h=H,regime=regime,cap=cap,mode=mode,seed=seed,regret=val-exact,nodes=work,relax_nodes=mdp,skips=skip,certified=done_mass/mass,ms=(time.perf_counter()-t)*1000))
 return dict(fits=fits,summary=summary(rows,['h','regime','cap','mode'],['regret','nodes','relax_nodes','certified','ms']),records=rows)

def B():
 import inspect, rework2_parallel as prev
 src=inspect.getsource(prev.B)
 src=src.replace('def B():','def run_B():',1).replace('202612232','202612252').replace('202612233','202612253').replace('202612234','202612254').replace('(2311,2312,2313)','(2511,2512,2513)')
 src=src.replace("test_pairs=[(fid,kind,a,b,*cross(a,b)) for fid,(pr,c) in enumerate(test) for kind,a,b in pairs(pr,c)]", "test_pairs=[(fid,kind,a,b,*cross(a,b)) for fid,(pr,c) in enumerate(test) for kind,a,b in pairs(pr,c)]\n for fid,(pr,c) in enumerate(test):\n  c2=c.copy();c2[7]*=4; a,b=state(pr,c),state(pr,c2);test_pairs.append((fid,'audit_cost',a,b,*cross(a,b)))")
 src=src.replace("r=np.random.default_rng(202612254);test=", "rp=np.random.default_rng(202612255);rnd=[]\n for kind in ('reliability','goal','history'):\n  pool=[(i,j) for k,i,j,v in train_pairs if k==kind and np.isfinite(v)];n=sum(k==kind and np.isfinite(v) and v>.01 for k,i,j,v in train_pairs);rnd.extend([pool[i] for i in rp.choice(len(pool),n,replace=False)])\n RI=torch.tensor([i for i,j in rnd]);RJ=torch.tensor([j for i,j in rnd]);assert len(RI)==len(I)\n r=np.random.default_rng(202612254);test=")
 src=src.replace("('RAW','Q','JOINT','JOINT_PAIR')","('RAW','Q','JOINT','JOINT_PAIR','JOINT_RANDOM')")
 src=src.replace("dist=torch.linalg.vector_norm(enc(X[I[pi]])-enc(X[J[pi]]),dim=1);pen=torch.relu(1-dist).square().mean()", "ii,jj=(RI,RJ) if mode=='JOINT_RANDOM' else (I,J);u=nn.functional.normalize(enc(X[ii[pi]]),dim=1);v=nn.functional.normalize(enc(X[jj[pi]]),dim=1);dist=torch.linalg.vector_norm(u-v,dim=1);pen=torch.relu(1-dist).square().mean()")
 src=src.replace("if mode=='JOINT_PAIR':loss=loss+.1*pen","if mode in ('JOINT_PAIR','JOINT_RANDOM'):loss=loss+.1*pen")
 src=src.replace("if not np.isfinite(v) or v<=.01:continue","if not np.isfinite(v):continue")
 src=src.replace("dist=float(torch.linalg.vector_norm(encode(a)-encode(b)))","dist=float(torch.linalg.vector_norm(nn.functional.normalize(encode(a),dim=1)-nn.functional.normalize(encode(b),dim=1)))")
 src=src.replace("kind=kind,cross_regret=v","kind=kind,positive=int(v>.01),cross_regret=v")
 src=src.replace("['mode','kind'],['both_optimal'","['mode','kind','positive'],['both_optimal'")
 src=src.replace("for k in ('reliability','goal','history')}","for k in ('reliability','goal','history','audit_cost')}")
 env=vars(prev).copy();exec(src,env);return env['run_B']()

if __name__=='__main__':
 with cf.ProcessPoolExecutor(2) as pool:
  fs={pool.submit(fn):name for name,fn in [('A',A),('B',B)]}
  for f in cf.as_completed(fs):
   name=fs[f];v=f.result();(D/f'5f_rework3_{name}.json').write_text(json.dumps(v,indent=2));print(name,'complete',len(v['records']),flush=True)
