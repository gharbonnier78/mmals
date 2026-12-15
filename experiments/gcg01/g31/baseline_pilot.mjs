// Node CPU pilot; generate corpus with s03_oracle.mjs --corpus first.
import fs from 'node:fs';
function pilot(corpus){
  const A=["GO","NO_GO","ABSTAIN","CHEAP","EXPENSIVE","MITIGATE"], H=24, epochs=100,seeds=[46121,46122,46123];
  const rows=corpus.filter(r=>r.context!=="pooled");
  const groups=Object.fromEntries(["train","validation","challenge"].map(s=>[s,rows.filter(r=>r.split===s)]));
  const sum=a=>a.reduce((s,x)=>s+x,0),mean=a=>sum(a)/a.length;
  const rng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  function features(r,full){const g=r.goal,m=r.model,b=r.belief;return [r.health_marginal,full?b[0]:0,full?b[1]:0,full?b[2]:0,full?b[3]:0,r.horizon/3,g.unsafe/15,g.no_go/4,g.abstain/3,g.max_risk,+(m.regime==="no_intervention"),m.repair,m.good_accuracy,m.bad_accuracy,m.exp_accuracy,m.costs.CHEAP,m.costs.EXPENSIVE,m.costs.MITIGATE];}
  function mask(r){return A.map(a=>a==="GO"?r.health_marginal<=r.goal.max_risk+1e-12:a==="NO_GO"||a==="ABSTAIN"?true:r.horizon>0&&!(a==="MITIGATE"&&r.model.regime==="no_intervention"));}
  for(const r of rows)if(mask(r).some((v,i)=>v!==(A[i] in r.action_values)))throw Error("mask mismatch");
  const D=features(rows[0],true).length;
  function fit(kind,seed){
    const full=kind!=="B1", regression=kind==="B3",random=rng(seed);
    const raw=groups.train.map(r=>features(r,full));
    const mu=Array.from({length:D},(_,j)=>mean(raw.map(x=>x[j]))),sd=mu.map((m,j)=>Math.sqrt(mean(raw.map(x=>(x[j]-m)**2)))||1);
    const xform=r=>features(r,full).map((v,j)=>(v-mu[j])/sd[j]);
    const data=groups.train.map(r=>({x:xform(r),y:A.indexOf(r.oracle_action),mask:mask(r),q:A.map(a=>a in r.action_values?Math.log1p(r.action_values[a]):0)}));
    const w=Array.from({length:H*D+H+6*H+6},(_,i)=>(i>=H*D&&i<H*D+H||i>=H*D+H+6*H)?0:(random()*2-1)*.15);
    const M=w.map(()=>0),V=w.map(()=>0);let step=0;
    const b1=H*D,w2=b1+H,b2=w2+6*H;
    function forward(x){const h=Array.from({length:H},(_,j)=>Math.tanh(w[b1+j]+sum(x.map((v,k)=>v*w[j*D+k]))));const z=Array.from({length:6},(_,a)=>w[b2+a]+sum(h.map((v,j)=>v*w[w2+a*H+j])));return {h,z};}
    const order=data.map((_,i)=>i);
    for(let e=0;e<epochs;e++){
      for(let i=order.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[order[i],order[j]]=[order[j],order[i]];}
      for(let start=0;start<order.length;start+=32){
        const grad=w.map(()=>0),batch=order.slice(start,start+32);
        for(const idx of batch){
          const d=data[idx],{h,z}=forward(d.x);let dz;
          if(regression){const n=d.mask.filter(Boolean).length;dz=z.map((v,a)=>d.mask[a]?2*(v-d.q[a])/n:0);}
          else{const max=Math.max(...z),p=z.map(v=>Math.exp(v-max)),den=sum(p);dz=p.map((v,a)=>v/den-(a===d.y?1:0));}
          for(let a=0;a<6;a++){grad[b2+a]+=dz[a];for(let j=0;j<H;j++)grad[w2+a*H+j]+=dz[a]*h[j];}
          for(let j=0;j<H;j++){let v=0;for(let a=0;a<6;a++)v+=dz[a]*w[w2+a*H+j];v*=1-h[j]**2;grad[b1+j]+=v;for(let k=0;k<D;k++)grad[j*D+k]+=v*d.x[k];}
        }
        step++;const lr=.003;
        for(let i=0;i<w.length;i++){const g=grad[i]/batch.length;M[i]=.9*M[i]+.1*g;V[i]=.999*V[i]+.001*g*g;w[i]-=lr*(M[i]/(1-.9**step))/(Math.sqrt(V[i]/(1-.999**step))+1e-8);}
      }
    }
    return {predict:r=>forward(xform(r)).z.map(v=>regression?-v:v),params:w.length,weights:w,mu,sd};
  }
  function evaluate(predict,split){
    const rr=groups[split],res=[];
    for(const r of rr){
      const scores=predict(r),valid=mask(r),rank=A.map((a,i)=>i).sort((a,b)=>scores[b]-scores[a]||a-b);
      const raw=rank[0],sel=rank.find(i=>valid[i]),q=r.action_values[A[sel]],reg=Math.max(0,q-r.oracle_value);
      const top2=rank.filter(i=>valid[i]).slice(0,2);
      res.push({id:r.family_id,context:r.context,h:r.horizon,raw:A[raw],selected:A[sel],infeasible:+!valid[raw],regret:reg,optimal:+(reg<1e-9),top2:+top2.some(i=>r.action_values[A[i]]-r.oracle_value<1e-9)});
    }
    const fam={};for(const r of res)(fam[r.id]??=[]).push(r);
    const fmean=key=>mean(Object.values(fam).map(rr=>mean(rr.map(r=>r[key]))));
    return {n:res.length,families:Object.keys(fam).length,regret:fmean("regret"),optimal:fmean("optimal"),rawInfeasible:fmean("infeasible"),top2:fmean("top2"),byH:[0,1,2,3].map(h=>({h,regret:mean(res.filter(r=>r.h===h).map(r=>r.regret))})),familyRegret:Object.fromEntries(Object.entries(fam).map(([id,rr])=>[id,mean(rr.map(r=>r.regret))]))};
  }
  function heuristic(r){const p=r.health_marginal,g=r.goal;return [-p*g.unsafe,-(1-p)*g.no_go,-g.abstain,-1e9,-1e9,-1e9];}
  const results=[],weights=[];
  for(const split of ["train","validation","challenge"])results.push({kind:"B0",seed:null,split,...evaluate(heuristic,split)});
  for(const seed of seeds)for(const kind of ["B1","B2","B3"]){
    const model=fit(kind,seed);weights.push({kind,seed,weights:model.weights,mu:model.mu,sd:model.sd});
    for(const split of ["train","validation","challenge"])results.push({kind,seed,split,params:model.params,...evaluate(model.predict,split)});
  }
  const summary=[];
  for(const split of ["train","validation","challenge"])for(const kind of ["B0","B1","B2","B3"]){
    const rs=results.filter(r=>r.kind===kind&&r.split===split);
    summary.push({split,kind,runs:rs.length,regret:mean(rs.map(r=>r.regret)),optimal:mean(rs.map(r=>r.optimal)),rawInfeasible:mean(rs.map(r=>r.rawInfeasible)),top2:mean(rs.map(r=>r.top2)),seedRegrets:rs.map(r=>r.regret)});
  }
  return {status:"DEVELOPMENT_PILOT_ONLY",seeds,epochs,hidden:H,features:D,parameters:weights[0].weights.length,counts:Object.fromEntries(Object.entries(groups).map(([s,r])=>[s,r.length])),summary,results,weights};
}
const input=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
console.log(JSON.stringify(pilot(input.corpus),null,2));
