"""Generate bounded A/B rework from the archived, unchanged rework2 source."""
from pathlib import Path
import subprocess,sys
p=Path(__file__).parent
s=(p/'rework2_parallel.py').read_text()
# A: replace root k experiment by exact root branch pruning, with valid relaxed lower bound.
s=s.replace('202612230','202612240').replace('202612231','202612241').replace('(2301,2302,2303)','(2401,2402,2403)')
s=s.replace('for k in (1,2,3):','for k in (1,3):').replace("('LOWER','MPC1','MPC2','ML','FULL')","('LOWER','RELAX','MPC2','ML','FULL')")
s=s.replace("elif mode=='LOWER':order=sorted(non,key=lambda a:(cost(c1,a),a))", "elif mode=='LOWER':order=sorted(non,key=lambda a:(cost(c1,a),a))\n      elif mode=='RELAX':order=sorted(non,key=lambda a:(lb(a),a))")
s=s.replace('t=time.perf_counter();Q,work=planner(c1)','''t=time.perf_counter();Q,work=planner(c1)
      def lb(a):
       if h==1:return true[a] # unreachable in H4/5 root experiment
       def relaxed(z):
        vals=[c1[5],.025]
        if z[2:].sum()<=c1[6]:vals.append(z[2:].sum()*c1[4])
        if bu-int(a!=2)>0:vals.extend([c1[7],c1[8]])
        return min(vals)
       return cost(c1,a)+sum(p*relaxed(z) for p,z,_ in step(b,c1,a))
      bounds={a:lb(a) for a in non};assert all(bounds[a]<=true[a]+1e-10 for a in non)''')
s=s.replace('ranking_nodes=work();chosen=terms+order[:k];vals=[Q(b,h,bu,a) for a in chosen];a=chosen[int(np.argmin(vals))];value=min(vals);assert abs(value-true[a])<1e-8 and value>=best-1e-8','''ranking_nodes=work();value=min(true[a] for a in terms);evaluated=0;pruned=0;pending=[]
      for a in order:
       if mode!='FULL' and bounds[a]>=value-1e-12:pruned+=1;continue
       if evaluated>=k:pending.append(a);continue
       v=Q(b,h,bu,a);assert abs(v-true[a])<1e-8;value=min(value,v);evaluated+=1
      lower=min([value]+[bounds[a] for a in pending]);cert=int(value-lower<=1e-9);assert value>=best-1e-8 and lower<=best+1e-8
      if cert:assert abs(value-best)<1e-8''')
s=s.replace('ranking_nodes=ranking_nodes,ms=', 'ranking_nodes=ranking_nodes,cert=cert,evaluated=evaluated,pruned=pruned,upper_gap=float(value-lower),ms=').replace("['regret','optimal','nodes','ranking_nodes','ms']","['regret','optimal','nodes','ranking_nodes','cert','evaluated','pruned','upper_gap','ms']")
# B: matched random-pair and same-action pair controls, fresh families; positive and negative diagnostics.
for a,b in [('202612232','202612242'),('202612233','202612243'),('202612234','202612244'),('(2311,2312,2313)','(2411,2412,2413)')]:s=s.replace(a,b)
s=s.replace("yield 'goal',state(pr,c),state(pr,c2)","yield 'goal',state(pr,c),state(pr,c2)\n  c3=c.copy();c3[7]*=3;yield 'audit_cost',state(pr,c),state(pr,c3)")
s=s.replace('for kind,a,b in pairs(pr,c):\n   v,i,j=cross(a,b);','for kind,a,b in pairs(pr,c):\n   if kind==\'audit_cost\':continue\n   v,i,j=cross(a,b);')
s=s.replace('assert len(I)>0','''assert len(I)>0
 pool=[(i,j) for _,i,j,v in train_pairs if np.isfinite(v)];rr=np.random.default_rng(202612245);rp=[pool[i] for i in rr.choice(len(pool),len(pos),replace=False)];RI=torch.tensor([i for i,j in rp]);RJ=torch.tensor([j for i,j in rp]);neg=[(i,j) for _,i,j,v in train_pairs if np.isfinite(v) and v<=1e-8];NI=torch.tensor([i for i,j in neg]);NJ=torch.tensor([j for i,j in neg]);assert len(NI)>0''')
s=s.replace("('RAW','Q','JOINT','JOINT_PAIR')","('RAW','Q','JOINT','JOINT_PAIR','JOINT_RANDOM','JOINT_BOTH')")
s=s.replace('pi=torch.randint(len(I),(32,));dist=torch.linalg.vector_norm(enc(X[I[pi]])-enc(X[J[pi]]),dim=1);pen=torch.relu(1-dist).square().mean()\n     if mode==\'JOINT_PAIR\':loss=loss+.1*pen', '''pi=torch.randint(len(I),(32,));ii,jj=(RI,RJ) if mode=='JOINT_RANDOM' else (I,J);dist=torch.linalg.vector_norm(enc(X[ii[pi]])-enc(X[jj[pi]]),dim=1);pen=torch.relu(1-dist).square().mean()
     ni=torch.randint(len(NI),(32,));nd=torch.linalg.vector_norm(enc(X[NI[ni]])-enc(X[NJ[ni]]),dim=1);negpen=nd.square().mean()
     if mode in ('JOINT_PAIR','JOINT_RANDOM','JOINT_BOTH'):loss=loss+.1*pen
     if mode=='JOINT_BOTH':loss=loss+.05*negpen''')
s=s.replace("if not np.isfinite(v) or v<=.01:continue","if not np.isfinite(v):continue\n    if v<=.01:kind=kind+'_nonpositive'")
s=s.replace("('reliability','goal','history')}","('reliability','goal','history','audit_cost')}")
s=s.replace('5f_rework2_','5f_rework3_supplement_')
(p/'rework3_supplement.py').write_text(s)
subprocess.run([sys.executable,str(p/'rework3_supplement.py')],check=True)
