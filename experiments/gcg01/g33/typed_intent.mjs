// GCG-01 G3.3c typed inverse proxy. Node: node typed_intent.mjs
function runIntent(){
 const A=["WAIT","CHEAP","EXPENSIVE","REPAIR_LIGHT","REPAIR_STRONG"], K=A.length, S=[0,1,2,3], sum=x=>x.reduce((a,b)=>a+b,0),mean=x=>sum(x)/x.length;
 const rng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
 const random=rng(202612166),u=(a,b)=>a+(b-a)*random(),risk=b=>b[2]+b[3],entropy=p=>p<=0||p>=1?0:-p*Math.log2(p)-(1-p)*Math.log2(1-p);
 let checks=0;function check(x,m){if(!x)throw Error(m);checks++;}
 const isRepair=a=>a.startsWith("REPAIR"),isTest=a=>a==="CHEAP"||a==="EXPENSIVE";
 function feasible(c,a){return !isRepair(a)||c.repairAvailable;}
 function transition(c,a,s,t){if(!isRepair(a)||s<2)return +(s===t);if(s%2!==t%2)return 0;const r=a==="REPAIR_LIGHT"?c.light:c.strong;return t<2?r:1-r;}
 function observe(c,a,t,o){if(!isTest(a))return +(o==="none");const acc=a==="EXPENSIVE"?c.exp:t%2?c.bad:c.good,p=t>=2?acc:1-acc;return o==="pos"?p:o==="neg"?1-p:0;}
 function effects(c,b,a){
   const prior=S.map(t=>sum(S.map(s=>b[s]*transition(c,a,s,t))));
   const os=isTest(a)?["pos","neg"]:["none"];
   const branches=os.map(o=>{const w=prior.map((v,t)=>v*observe(c,a,t,o)),p=sum(w);return {p,posterior:p?w.map(v=>v/p):null,o};}).filter(x=>x.p>0);
   check(Math.abs(sum(prior)-1)<1e-10&&Math.abs(sum(branches.map(x=>x.p))-1)<1e-10,"probability conservation");
   const physical=risk(b)-risk(prior),epistemic=entropy(risk(prior))-sum(branches.map(x=>x.p*entropy(risk(x.posterior))));
   check(physical>=-1e-10&&epistemic>=-1e-10,"nonnegative expected effects");
   if(isTest(a))check(Math.abs(physical)<1e-10,"test cannot change physical risk");
   if(!isTest(a))check(Math.abs(epistemic)<1e-10,"unobserved intervention has no information gain");
   return {physical,epistemic,branches};
 }
 // Typed goal asks for expected risk reduction OR expected information gain about health.
 // Penalize shortfall; cost included. WAIT may be selected. No future realized observation at goal inference.
 function contract(c,b,type,target,penalty,cache=null){
   const values=A.map((a,i)=>{if(!feasible(c,a))return null;const e=cache?cache[i]:effects(c,b,a);return c.costs[i]+penalty*Math.max(0,target-e[type]);});
   const best=values.reduce((j,v,i)=>v!==null&&(j===-1||v<values[j]-1e-12)?i:j,-1);
   return {values,best};
 }
 const families=[],local=[],goalTrain=[],evalRows=[];
 const sample=rng(913300),draw=(p)=>{let x=sample();for(let i=0;i<p.length;i++){x-=p[i];if(x<0)return i;}return p.length-1;};
 for(let i=0;i<180;i++){
   const split=i<110?"train":i<145?"validation":"shift",sh=split==="shift";
   const c={repairAvailable:i%7!==0,good:u(.72,.96),bad:u(.50,.67),exp:u(.83,.99),light:u(.12,.45),strong:u(.55,.98),costs:[0,sh?u(.28,.65):u(.03,.25),sh?u(.06,.32):u(.15,.80),sh?u(.25,.65):u(.05,.35),sh?u(.12,.42):u(.35,.95)]};
   const p=u(.06,.94),w=u(.12,.88);
   const roots=[[1-p,0,p,0],[0,1-p,0,p],[(1-p)*w,(1-p)*(1-w),p*w,p*(1-w)]];
   families.push({id:i,split,c});
   for(const root of roots){
     let b=root;
     for(let step=0;step<3;step++){
       const cache=A.map(a=>feasible(c,a)?effects(c,b,a):null);
       for(const type of ["physical","epistemic"]){
         for(let j=0;j<3;j++){
           const target=type==="physical"?u(.01,.65):u(.01,.65),penalty=u(2,12);
           const g=contract(c,b,type,target,penalty,cache),row={family:i,split,c,b:[...b],type,target,penalty,source:"goal",...g};
           (split==="train"?goalTrain:evalRows).push(row);
         }
         if(split==="train"){
           // Observed local successor yields a realized effect; type is the requested measured coordinate, NOT the executed action class.
           // Every feasible action is sampled in both typed coordinates; negative information gain is possible locally.
           for(let a=0;a<K;a++)if(cache[a]){
             const e=cache[a],o=e.branches[draw(e.branches.map(z=>z.p))];
             const realized=type==="physical"?e.physical:entropy(risk(S.map(t=>sum(S.map(s=>b[s]*transition(c,A[a],s,t))))))-entropy(risk(o.posterior));
             local.push({family:i,split,c,b:[...b],type,target:realized,penalty:0,source:"local",best:a});
           }
         }
       }
       if(step<2){
         const aa=A.map((_,i)=>i).filter(i=>cache[i]),a=aa[Math.floor(sample()*aa.length)],e=cache[a];
         b=e.branches[draw(e.branches.map(z=>z.p))].posterior;
       }
     }
   }
 }
 // Public state is exact belief for this operator-isolation study. No raw history encoder is claimed.
 function features(r){const c=r.c;return [...r.b,+(r.type==="physical"),+(r.type==="epistemic"),r.target,r.penalty/12,+(r.source==="local"),+c.repairAvailable,c.good,c.bad,c.exp,c.light,c.strong,...c.costs];}
 const D=features(goalTrain[0]).length,H=20,epochs=45,seeds=[91331,91332,91333],batchSize=64;
 // Equal architecture for deployed goal operator. Shared uses extra local supervision; separate local head
 // is trained independently and does not influence goal operator. No claim of equal total system parameters.
 const all=[...goalTrain,...local],mu=Array.from({length:D},(_,j)=>mean(all.map(r=>features(r)[j]))),sd=mu.map((m,j)=>Math.sqrt(mean(all.map(r=>(features(r)[j]-m)**2)))||1);
 const xform=r=>features(r).map((v,j)=>(v-mu[j])/sd[j]);
 function fit(rows,seed,steps){
   const r=rng(seed),data=rows.map(d=>({x:xform(d),y:d.best})),N=H*D+H+K*H+K,w=Array.from({length:N},()=>.15*(2*r()-1)),m=w.map(()=>0),v=w.map(()=>0),b1=H*D,w2=b1+H,b2=w2+K*H;
   function forward(x){const h=Array.from({length:H},(_,j)=>Math.tanh(w[b1+j]+sum(x.map((v,k)=>v*w[j*D+k])))),z=Array.from({length:K},(_,a)=>w[b2+a]+sum(h.map((v,j)=>v*w[w2+a*H+j])));return {h,z};}
   for(let t=1;t<=steps;t++){
     const g=w.map(()=>0);
     for(let n=0;n<batchSize;n++){const d=data[Math.floor(r()*data.length)],{h,z}=forward(d.x),mx=Math.max(...z),p=z.map(v=>Math.exp(v-mx)),den=sum(p),dz=p.map((v,a)=>v/den-+(a===d.y));
       for(let a=0;a<K;a++){g[b2+a]+=dz[a];for(let j=0;j<H;j++)g[w2+a*H+j]+=dz[a]*h[j];}
       for(let j=0;j<H;j++){let v=0;for(let a=0;a<K;a++)v+=dz[a]*w[w2+a*H+j];v*=1-h[j]**2;g[b1+j]+=v;for(let k=0;k<D;k++)g[j*D+k]+=v*d.x[k];}
     }
     for(let j=0;j<N;j++){const gg=g[j]/batchSize;m[j]=.9*m[j]+.1*gg;v[j]=.999*v[j]+.001*gg*gg;w[j]-=.003*(m[j]/(1-.9**t))/(Math.sqrt(v[j]/(1-.999**t))+1e-8);}
   }
   return {params:N,predict:r=>forward(xform(r)).z};
 }
 const steps=Math.ceil(goalTrain.length/batchSize)*epochs;
 // Shared balanced sampling via deterministic duplicated goals; equal optimization steps and goal labels available.
 // Shared gets fewer goal exposures, additional local data; goal-only receives more goal exposures.
 const shared=[...goalTrain,...goalTrain,...local],models=[];
 for(const seed of seeds){models.push({kind:"GOAL_ONLY",seed,...fit(goalTrain,seed,steps)});models.push({kind:"SHARED",seed,...fit(shared,seed,steps)});}
 const records=[];
 for(const m of models)for(const f of families.filter(f=>f.split!=="train"))for(const type of ["physical","epistemic"]){
   const rows=evalRows.filter(r=>r.family===f.id&&r.type===type),res=rows.map(r=>{
     const scores=m.predict(r),rank=A.map((_,i)=>i).sort((a,b)=>scores[b]-scores[a]||a-b),valid=rank.filter(i=>feasible(r.c,A[i]));
     check(valid.length>0&&r.values[valid[0]]!==null,"admissibility");
     const v=r.values[r.best],top=valid[0],top2=valid.slice(0,2),verified=top2.reduce((j,i)=>r.values[i]<r.values[j]?i:j,top2[0]);
     return {regret:r.values[top]-v,top2Regret:r.values[verified]-v,hit:+(r.values[top]-v<1e-9),coverage:+(r.values[verified]-v<1e-9),invalid:+!feasible(r.c,A[rank[0]]),verifiedCandidates:top2.length,fullCandidates:valid.length};
   });
   records.push({family:f.id,split:f.split,type,kind:m.kind,seed:m.seed,...Object.fromEntries(Object.keys(res[0]).map(k=>[k,mean(res.map(r=>r[k]))]))});
 }
 const summary=[];
 for(const split of ["validation","shift"])for(const type of ["physical","epistemic"])for(const kind of ["GOAL_ONLY","SHARED"]){
   const rr=records.filter(r=>r.split===split&&r.type===type&&r.kind===kind);
   const keys=["regret","top2Regret","hit","coverage","invalid","verifiedCandidates","fullCandidates"];
   summary.push({split,type,kind,families:new Set(rr.map(r=>r.family)).size,...Object.fromEntries(keys.map(k=>[k,mean(rr.map(r=>r[k]))])),seedRegrets:seeds.map(seed=>mean(rr.filter(r=>r.seed===seed).map(r=>r.regret)))});
 }
 return {status:"DEVELOPMENT_TYPED_INVERSE_PROXY",checks,seed:202612166,seeds,goalRows:goalTrain.length,localRows:local.length,evaluationRows:evalRows.length,steps,batchSize,parameters:models[0].params,summary,records,limitations:["Exact belief supplied; no learned latent encoder","One-step typed expected-effect goals, not future trajectory goal or upstream INTACT","Local realized entropy reduction differs from expected target; source indicator explicit","Shared operator has extra local supervision and different goal exposure at equal update budget","Top-2 exact verifier uses same synthetic model, not end-to-end GO-ED-POMDP or measured latency","No confirmatory evidence"]};
}
console.log(JSON.stringify(runIntent(),null,2));
