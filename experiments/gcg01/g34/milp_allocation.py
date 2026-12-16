import itertools, json, time
import numpy as np
import scipy
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import lil_matrix

SEED=202612183
CASES=[(8,2),(16,4),(32,8),(48,12),(96,24)]

def run():
    rng=np.random.default_rng(SEED); records=[]
    for n,b in CASES:
        for f in range(6):
            p=rng.uniform(.06,.55,n); hi=p+rng.uniform(.015,.07,n); e=rng.uniform(.80,.98,n); lo=e-rng.uniform(.015,.05,n); c=rng.uniform(.03,.16,n)
            edges=sorted({tuple(sorted((i,(i+1)%n))) for i in range(n)} | {tuple(sorted((i,int(j)))) for i,j in enumerate(rng.integers(0,n,n)) if i!=j})
            goals=[(i,) for i in range(n)]+edges; hold=rng.uniform(.35,1.4,len(goals)); bad=hold*rng.uniform(1.3,3.8,len(goals)); good=hold*rng.uniform(.01,.12,len(goals)); cap=rng.uniform(.10,.30,len(goals)); norm=hold.sum()
            def local(k,pattern):
                ids=np.array(goals[k]); x=np.array(pattern); q=p[ids]*(1-e[ids]*x); upper=hi[ids]*(1-lo[ids]*x); risk=1-np.prod(1-q); bound=1-np.prod(1-upper); return min(hold[k],good[k]+(bad[k]-good[k])*risk) if bound<=cap[k]+1e-12 else hold[k]
            constant=0.; lin=c.copy(); quad=[]
            for k,ids in enumerate(goals):
                a=local(k,[0]*len(ids)); constant+=a
                if len(ids)==1: lin[ids[0]]+=local(k,[1])-a
                else:
                    v=local(k,[1,0]); w=local(k,[0,1]); lin[ids[0]]+=v-a; lin[ids[1]]+=w-a; quad.append(local(k,[1,1])-v-w+a)
            q=np.array(quad); ei=np.array(edges); m=len(edges)
            def score(sel):
                x=np.zeros(n); x[list(sel)]=1; return (constant+lin@x+q@(x[ei[:,0]]*x[ei[:,1]]))/norm
            def direct(sel):
                return (sum(local(k,[int(i in sel) for i in ids]) for k,ids in enumerate(goals))+sum(c[i] for i in sel))/norm
            A=lil_matrix((1+3*m,n+m)); A[0,:n]=1; lb=np.full(1+3*m,-np.inf); ub=np.zeros(1+3*m); ub[0]=b
            for k,(i,j) in enumerate(edges):
                y=n+k; a=1+3*k; A[a,y]=1; A[a,i]=-1; A[a+1,y]=1; A[a+1,j]=-1; A[a+2,i]=1; A[a+2,j]=1; A[a+2,y]=-1; ub[a+2]=1
            t=time.perf_counter(); res=milp(np.r_[lin,q],integrality=np.r_[np.ones(n),np.zeros(m)],bounds=Bounds(0,1),constraints=LinearConstraint(A.tocsr(),lb,ub),options={'time_limit':5.,'mip_rel_gap':1e-9}); ms=(time.perf_counter()-t)*1000
            assert res.x is not None, res.message
            chosen=frozenset(np.flatnonzero(res.x[:n]>.5)); opt=score(chosen); assert len(chosen)<=b and abs(opt-direct(chosen))<1e-9 and abs(opt-(constant+res.fun)/norm)<1e-8
            if n<=16 and b<=4:
                brute=min(score(s) for k in range(b+1) for s in itertools.combinations(range(n),k)); assert abs(opt-brute)<1e-8
            def heuristic(width):
                beam=[frozenset()]; best=score(beam[0]); count=0; t=time.perf_counter(); cache={beam[0]:best}
                for _ in range(b):
                    candidates={s|{i} for s in beam for i in range(n) if i not in s}
                    for s in candidates:
                        if s not in cache: cache[s]=score(s); count+=1
                    ordered=sorted(candidates,key=lambda s:(cache[s],tuple(sorted(s))))[:width]; val=cache[ordered[0]]
                    if width==1 and val>=best-1e-12: break
                    best=min(best,val); beam=ordered
                return best,count,(time.perf_counter()-t)*1000
            for name,width in [('GREEDY',1),('BEAM8',8)]:
                loss,count,t=heuristic(width); assert loss>=opt-1e-8 or res.status!=0
                records.append(dict(n=n,b=b,f=f,method=name,loss=loss,ms=t,subsets=count,gap_to_milp=loss-opt))
            records.append(dict(n=n,b=b,f=f,method='MILP',loss=opt,ms=ms,status=int(res.status),mip_gap=float(res.mip_gap),lower_bound=(constant+res.mip_dual_bound)/norm,variables=n+m,edges=m,branch_nodes=int(res.mip_node_count)))
    summary=[]
    for n,b in CASES:
        for method in ['MILP','GREEDY','BEAM8']:
            rr=[r for r in records if r['n']==n and r['method']==method]; summary.append(dict(n=n,b=b,method=method,loss=float(np.mean([r['loss'] for r in rr])),median_ms=float(np.median([r['ms'] for r in rr])),max_ms=max(r['ms'] for r in rr),optimal=sum(r.get('status')==0 for r in rr) if method=='MILP' else None,mean_gap=float(np.mean([r.get('gap_to_milp',0) for r in rr]))))
    return dict(seed=SEED,scipy=scipy.__version__,summary=summary,records=records)
if __name__=='__main__': print(json.dumps(run(),indent=2))
