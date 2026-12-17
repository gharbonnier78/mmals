"""CPU linear representation controls. All train/test episodes are disjoint."""
import json
from pathlib import Path
import numpy as np
from scipy.linalg import eigh,svd
from scipy.optimize import minimize
from scipy.stats import t
D=Path(__file__).parent

def white(x):
 c=x.T@x/len(x);v,U=eigh(c);return (U*(1/np.sqrt(np.maximum(v,1e-10))))@U.T

def cca(x,y,k):
 x=x-x.mean(0);y=y-y.mean(0);wx,wy=white(x),white(y);U,s,V=svd(wx@(x.T@y/len(x))@wy,full_matrices=False);return wx@U[:,:k],wy@V.T[:,:k],s[:k]

def analytic():
 rng=np.random.default_rng(202612246);rho=np.array([.98,.65,.25,0]);C=np.diag(rho);k=2;pred=k-np.sum(rho[:k]**2)
 def unpack(w):return w[:8].reshape(4,2),w[8:].reshape(4,2)
 def loss(w):u,v=unpack(w);return k-np.linalg.norm(u.T@C@v)**2
 def eq(w):u,v=unpack(w);return np.r_[(u.T@u-np.eye(k))[np.triu_indices(k)],(v.T@v-np.eye(k))[np.triu_indices(k)]]
 vals=[]
 for _ in range(5):
  u=np.linalg.qr(rng.normal(size=(4,2)))[0];v=np.linalg.qr(rng.normal(size=(4,2)))[0];res=minimize(loss,np.r_[u.ravel(),v.ravel()],constraints={'type':'eq','fun':eq},method='SLSQP',bounds=[(-1.,1.)]*16,options={'ftol':1e-12,'maxiter':500});vals.append({'loss':float(res.fun),'constraint_error':float(max(abs(eq(res.x)))),'success':bool(res.success)})
 assert any(v['success'] and abs(v['loss']-pred)<1e-7 for v in vals)
 x=rng.normal(size=(40000,4));y=x*rho+rng.normal(size=x.shape)*np.sqrt(1-rho*rho);x=x@rng.normal(size=(4,4));y=y@rng.normal(size=(4,4));a,b,s=cca(x,y,k);z=(x-x.mean(0))@a;w=(y-y.mean(0))@b;P=np.linalg.lstsq(z,w,rcond=None)[0];err=np.mean(np.sum((z@P-w)**2,axis=1));assert abs(err-(k-s@s))<1e-8;assert max(abs((z.T@z/len(z)-np.eye(k)).ravel()))<1e-7
 return dict(population_rho=rho.tolist(),population_loss=float(pred),numerical=vals,sample_rho=s.tolist(),sample_loss=float(err),sample_formula=float(k-s@s),white_error=float(max(abs((z.T@z/len(z)-np.eye(k)).ravel()))))

def generate(seed,n,stable,M):
 rng=np.random.default_rng(seed);L=12;op=rng.normal(size=(n,L));rare=rng.random((n,L))<.04;noise=rng.normal(size=(n,L))*5;nu=rng.normal(size=(n,L));
 for j in range(1,L):op[:,j]=.72*op[:,j-1]+np.sqrt(1-.72**2)*op[:,j];rare[:,j]=np.where(rng.random(n)<.2,rare[:,j-1],rare[:,j]);
 if stable:nu[:]=nu[:,:1]
 # Same one-dimensional marginal nuisance distribution; independent of task. Orthogonal observation mixing.
 raw=np.stack([noise,2*nu,op,.25*rare],-1);x=raw@M
 return x[:,:-1].reshape(-1,4),x[:,1:].reshape(-1,4),op[:,:-1].ravel(),rare[:,:-1].ravel()

def ci(a):
 a=np.array(a);return [float(a.mean()),float(t.ppf(.975,len(a)-1)*a.std(ddof=1)/np.sqrt(len(a)))]

def run():
 records=[]
 for seed in range(10):
  M=np.linalg.qr(np.random.default_rng(202612250+seed).normal(size=(4,4)))[0]
  for stable in (False,True):
   x,y,o,r=generate(202612260+seed,600,stable,M);xt,yt,ot,rt=generate(202612280+seed,300,stable,M);xm=x.mean(0);ym=y.mean(0);xc=x-xm;yc=y-ym;X=xt-xm;Y=yt-ym
   # Costs of action 1 minus action 0: operational sign decision; rare alarm 20 FN vs 1 FP.
   g=np.column_stack([-np.sign(o),1-21*r.astype(float)]);gt=np.column_stack([-np.sign(ot),1-21*rt.astype(float)])
   U,s,V=svd(xc,full_matrices=False);pca=V.T;ca,cb,cs=cca(x,y,4);ga,_,_=cca(x,g,2)
   for k in (1,2,4):
    for mode in ('PCA','TCCA','GOAL_MULTI','GOAL_SPECIFIC','RAW'):
     if mode=='RAW' and k!=4:continue
     for goal in (0,1):
      if mode=='GOAL_MULTI' and k==4:continue
      if mode=='GOAL_SPECIFIC' and k!=1:continue
      if mode=='PCA':a,b=pca[:,:k],pca[:,:k]
      elif mode=='TCCA':a,b=ca[:,:k],cb[:,:k]
      elif mode=='GOAL_MULTI':a,b=ga[:,:k],ga[:,:k]
      elif mode=='GOAL_SPECIFIC':a,_,_=cca(x,g[:,goal:goal+1],1);b=a
      else:a=b=np.eye(4)
      z=xc@a;zt=X@a;w=yc@b;wt=Y@b;wscale=white(w);w=w@wscale;wt=wt@wscale;pred=np.linalg.lstsq(z,w,rcond=None)[0];mse=float(np.mean((zt@pred-wt)**2))
      # Common linear value decoder and exact two-action argmin, same labels for decoder;
      # goal-specific encoder gets extra supervision; no claim of equal label budget.
      design=np.c_[np.ones(len(z)),z];coef=np.linalg.lstsq(design,g[:,goal],rcond=None)[0];val=np.c_[np.ones(len(zt)),zt]@coef;act=val<0;delta=gt[:,goal];regret=float(np.maximum(np.where(act,delta,-delta),0).mean());recall=float(act[rt].mean()) if goal==1 else None
      records.append(dict(seed=seed,stable=stable,k=k,mode=mode,goal=goal,regret=regret,mse=mse,recall=recall))
 summary=[]
 for stable,k,mode,goal in sorted({(z['stable'],z['k'],z['mode'],z['goal']) for z in records}):
  rr=[z for z in records if (z['stable'],z['k'],z['mode'],z['goal'])==(stable,k,mode,goal)];summary.append(dict(stable=stable,k=k,mode=mode,goal=goal,regret=ci([z['regret'] for z in rr]),mse=ci([z['mse'] for z in rr]),recall=ci([z['recall'] for z in rr]) if goal else None))
 return dict(analytic=analytic(),records=records,summary=summary)
if __name__=='__main__':
 v=run();(D/'spectral_transfer_results.json').write_text(json.dumps(v,indent=2));print(json.dumps(v['analytic'],indent=1));print(json.dumps([z for z in v['summary'] if z['k']==1 or z['mode']=='RAW' or (z['k']==2 and z['mode']=='TCCA')],indent=1))
