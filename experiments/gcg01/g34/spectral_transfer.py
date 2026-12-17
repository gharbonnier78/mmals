import json, numpy as np
from pathlib import Path
D=Path(__file__).parent
SEEDS=list(range(202612240,202612250)); KS=(1,2,3,4); N=12000

def white(x):
 c=x.T@x/len(x);v,u=np.linalg.eigh(c);assert min(v)>1e-10
 return (u/np.sqrt(v))@u.T

def cca(x,y):
 a,b=white(x),white(y);u,s,vt=np.linalg.svd(a@x.T@y@b/len(x),full_matrices=False)
 return a@u,b@vt.T,s

def data(r,n,stable):
 rho=np.array([0.,.99 if stable else 0.,.75,.2]);scale=np.array([3.,1.,1.]);x=r.normal(size=(n,3))*scale;y=x*rho[:3]+r.normal(size=(n,3))*scale*np.sqrt(1-rho[:3]**2)
 rare=(r.random(n)<.04).astype(float);rare2=(r.random(n)<(.04+rho[3]*(rare-.04))).astype(float)
 return np.c_[x,rare-.04],np.c_[y,rare2-.04]

def oracle_cost(z):return np.c_[-z[:,2],1-21*(z[:,3]+.04)]
def linear(z,y):return np.linalg.lstsq(np.c_[np.ones(len(z)),z],y,rcond=None)[0]

def run():
 records=[];checks=[]
 for seed in SEEDS:
  r=np.random.default_rng(seed);mix=np.linalg.qr(r.normal(size=(4,4)))[0]
  for stable in (True,False):
   xt,yt=data(r,N,stable); xe,ye=data(r,N,stable);x=xt@mix;y=yt@mix;ex=xe@mix;ey=ye@mix
   mx,my=x.mean(0),y.mean(0);x-=mx;y-=my;ex-=mx;ey-=my
   a,b,s=cca(x,y);ev,pc=np.linalg.eigh(x.T@x/len(x));pc=pc[:,::-1];_,ss,vt=np.linalg.svd(x,full_matrices=False);assert np.allclose(ev[::-1],ss**2/len(x))
   for k in KS:
    zx,zy=x@a[:,:k],y@b[:,:k];p=np.linalg.lstsq(zx,zy,rcond=None)[0];mse=np.mean(np.sum((zx@p-zy)**2,axis=1));err=abs(mse-(k-s[:k]@s[:k]));assert err<1e-9 and np.max(np.abs(zx.T@zx/len(x)-np.eye(k)))<1e-9
    c=white(x)@x.T@y@white(y)/len(x);assert np.allclose(np.sort(np.linalg.eigvalsh(c.T@c))[::-1],s*s)
    checks.append(dict(seed=seed,stable=stable,k=k,canonical=s.tolist(),mse=mse,formula_error=err))
    targets=oracle_cost(xt);truth=oracle_cost(xe)
    shared=cca(x,targets-targets.mean(0))[0];methods={'PCA':pc[:,:k],'TCCA':a[:,:k],'RAW':np.eye(4),'VALUE_SHARED':shared[:,:min(k,2)]}
    for g in (0,1):
     goal=cca(x,targets[:,g:g+1]-targets[:,g:g+1].mean(0))[0];methods_g=methods|{'VALUE_GOAL':goal}
     for name,w in methods_g.items():
      z=x@w;zz=ex@w;coef=linear(z,targets[:,g]);pred=np.c_[np.ones(len(zz)),zz]@coef;wrong=(pred<0)!=(truth[:,g]<0);loss=np.abs(truth[:,g])*wrong
      rec=float(np.mean(pred[xe[:,3]>.5]<0)) if g==1 else None
      target_r2=1-np.mean((pred-truth[:,g])**2)/np.var(truth[:,g]);z0=z-z.mean(0);zz0=zz-z.mean(0);wh=white(z0);z0=z0@wh;zz0=zz0@wh;future=y@w;ef=ey@w;fm=future.mean(0);wf=white(future-fm);future=(future-fm)@wf;ef=(ef-fm)@wf;pred_f=np.c_[np.ones(len(zz0)),zz0]@linear(z0,future);pmse=np.mean((pred_f-ef)**2)
      records.append(dict(seed=seed,stable=stable,k=k,goal=g,method=name,dim=w.shape[1],regret=float(loss.mean()),recall=rec,target_r2=float(target_r2),prediction_mse=float(pmse)))
 return dict(seeds=SEEDS,checks=checks,records=records)
if __name__=='__main__':
 out=run();(D/'spectral_transfer.json').write_text(json.dumps(out,indent=2));print('spectral completed',len(out['records']),len(out['checks']))
