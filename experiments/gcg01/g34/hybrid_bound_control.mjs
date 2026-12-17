// GCG-01 G3.4a bound-only control on same development families. Node: node hybrid_bound_control.mjs
function runG34(){
  // State index = 2*bad + degraded; both binary. Costs and probabilities are illustrative.
  const states=[0,1,2,3], sum=x=>x.reduce((a,b)=>a+b,0), bad=s=>s>>1, degraded=s=>s&1;
  const actions=["GO","NO_GO","ABSTAIN","CHEAP","EXPENSIVE","MITIGATE"];
  const nonterminal=actions.slice(3);
  const close=(x,y)=>Math.abs(x-y)<1e-10;
  const risk=b=>b[2]+b[3];
  function config(regime,goal){
    return {regime,goal,horizon:3,prior:[.35,.15,.35,.15],unsafe:goal==="release"?4:10,noGo:goal==="release"?2:1,abstain:1.4,maxRisk:goal==="strict"?.15:1,
      costs:{CHEAP:.08,EXPENSIVE:.32,MITIGATE:.38},repair:regime==="no_intervention"?0:.75};
  }
  function trans(c,a,s,t){
    if(a!=="MITIGATE")return +(s===t);
    if(degraded(s)!==degraded(t))return 0;
    if(!bad(s))return +(s===t);
    return bad(t)?1-c.repair:c.repair;
  }
  function obs(c,a,t,o){
    if(a==="MITIGATE")return +(o==="none");
    const acc=a==="EXPENSIVE"?(c.expAcc??.95):c.regime==="clean"?(c.goodAcc??.85):degraded(t)?(c.badAcc??.5):(c.goodAcc??.85);
    const pos=bad(t)?acc:1-acc;
    return o==="positive"?pos:o==="negative"?1-pos:0;
  }
  const observations=a=>a==="MITIGATE"?["none"]:["positive","negative"];
  function posterior(c,b,a,o){
    const w=states.map(t=>obs(c,a,t,o)*sum(states.map(s=>b[s]*trans(c,a,s,t))));
    const p=sum(w);return {p,b:p>0?w.map(x=>x/p):null};
  }
  function terminal(c,a,s){return a==="GO"?c.unsafe*bad(s):a==="NO_GO"?c.noGo*(1-bad(s)):c.abstain;}
  function allowed(c,b,h,a){
    if(a==="GO")return risk(b)<=c.maxRisk+1e-12;
    if(a==="NO_GO"||a==="ABSTAIN")return true;
    return h>0 && !(a==="MITIGATE"&&c.regime==="no_intervention");
  }
  // Horizon counts nonterminal actions; terminal actions always available.
  function solve(c,b,h,mode="oracle"){
    const candidates=actions.filter(a=>allowed(c,b,h,a) && (mode==="oracle"||!nonterminal.includes(a)||(mode==="cheap_only"&&a==="CHEAP")));
    let best=null;
    for(const a of candidates){
      let node={a,value:0,children:{}};
      if(!nonterminal.includes(a)){node.value=sum(states.map(s=>b[s]*terminal(c,a,s)));}
      else{
        node.value=c.costs[a];
        for(const o of observations(a)){
          const post=posterior(c,b,a,o);
          if(post.p>0){const n=solve(c,post.b,h-1,mode);node.children[o]=n;node.value+=post.p*n.value;}
        }
      }
      if(best===null||node.value<best.value-1e-12)best=node;
    }
    return best;
  }
  // Independent policy evaluator enumerates actual state paths; policy sees only history.
  function evaluate(c,tree,b){
    function walk(s,n){
      if(!nonterminal.includes(n.a))return [terminal(c,n.a,s),+(n.a==="GO"&&bad(s)),0,+(n.a==="ABSTAIN")];
      const out=[c.costs[n.a],0,c.costs[n.a],0];
      for(const t of states)for(const o of observations(n.a)){
        const w=trans(c,n.a,s,t)*obs(c,n.a,t,o);
        if(w===0)continue;
        if(!n.children[o])throw Error("missing reachable branch");
        const r=walk(t,n.children[o]);r.forEach((v,i)=>out[i]+=w*v);
      }
      return out;
    }
    const e=[0,0,0,0];states.forEach(s=>walk(s,tree).forEach((v,i)=>e[i]+=b[s]*v));
    return {loss:e[0],unsafeGo:e[1],actionCost:e[2],abstain:e[3]};
  }
  // Seeded generative simulator; independent episode randomness, development only.
  function rng(seed){let x=seed>>>0;return ()=>{x=(Math.imul(x,1664525)+1013904223)>>>0;return x/4294967296;};}
  function draw(p,r){let u=r();for(let i=0;i<p.length;i++){u-=p[i];if(u<0)return i;}return p.length-1;}
  function simulate(c,tree,n,seed){
    const r=rng(seed),tot=[0,0,0,0];
    for(let i=0;i<n;i++){
      let s=draw(c.prior,r),node=tree,cost=0;
      while(nonterminal.includes(node.a)){
        const a=node.a;cost+=c.costs[a];s=draw(states.map(t=>trans(c,a,s,t)),r);
        const os=observations(a);node=node.children[os[draw(os.map(o=>obs(c,a,s,o)),r)]];
      }
      tot[0]+=cost+terminal(c,node.a,s);tot[1]+=+(node.a==="GO"&&bad(s));tot[2]+=cost;tot[3]+=+(node.a==="ABSTAIN");
    }
    return tot.map(x=>x/n);
  }



  const A=actions,mean=x=>sum(x)/x.length,random=rng(202612167),u=(a,b)=>a+(b-a)*random();
  const seedList=[92331,92332,92333],families=[],train=[],Z=6,epochs=45,probeEpochs=45;
  let checks=0;const check=(x,m)=>{if(!x)throw Error(m);checks++;};
  function context(c,h){return [h/3,c.unsafe/15,c.noGo/4,c.abstain/3,c.maxRisk,+(c.regime==="no_intervention"),c.repair,c.goodAcc,c.badAcc,c.expAcc,c.costs.CHEAP,c.costs.EXPENSIVE,c.costs.MITIGATE];}
  function input(c,r,h,hist){
    const x=[r.p,...[0,1,2].map(i=>+(i===r.type)),r.type===2?r.w:0,...context(c,h)];
    for(let i=0;i<3;i++){const e=hist[i];x.push(...nonterminal.map(a=>+(e?.a===a)),...["positive","negative","none"].map(o=>+(e?.o===o)));}
    return x;
  }
  function targets(c,b,h){
    const mask=A.map(a=>allowed(c,b,h,a)),q=A.map((a,i)=>{
      if(!mask[i])return 0;if(!nonterminal.includes(a))return sum(states.map(s=>b[s]*terminal(c,a,s)));
      let v=c.costs[a];for(const o of observations(a)){const post=posterior(c,b,a,o);if(post.p>0)v+=post.p*solve(c,post.b,h-1).value;}return v;
    });
    let best=-1;for(let i=0;i<A.length;i++)if(mask[i]&&(best===-1||q[i]<q[best]-1e-12))best=i;
    check(Math.abs(q[best]-solve(c,b,h).value)<1e-9,"Q consistency");
    // Interventional observation predictions at a fixed two-step predictive horizon, independent of remaining decision budget.
    // These are exact teacher probabilities, not sampled future targets or JEPA latent predictions.
    const probes=[["CHEAP"],["EXPENSIVE"],["CHEAP","CHEAP"],["CHEAP","EXPENSIVE"],["EXPENSIVE","CHEAP"],["EXPENSIVE","EXPENSIVE"],["MITIGATE","CHEAP"],["MITIGATE","EXPENSIVE"]];
    const pred=probes.map(seq=>{let bb=b,prob=1;for(const act of seq){const o=act==="MITIGATE"?"none":"positive",p=posterior(c,bb,act,o);prob*=p.p;bb=p.b;if(!bb)break;}return prob;});
    const pm=probes.map(seq=>!seq.includes("MITIGATE")||c.regime!=="no_intervention");
    return {mask,q:q.map(Math.log1p),best,pred,pm};
  }
  for(let i=0;i<135;i++){
    const split=i<85?"train":i<110?"validation":"shift",shift=split==="shift";
    const c={regime:i%5===0?"no_intervention":"degraded",unsafe:u(2,15),noGo:u(.5,4),abstain:u(.15,3),maxRisk:i%3===0?u(.02,.3):1,repair:u(.15,.98),goodAcc:u(.7,.95),badAcc:u(.5,.65),expAcc:u(.82,.99),costs:{CHEAP:shift?u(.25,.55):u(.02,.25),EXPENSIVE:shift?u(.08,.35):u(.15,.9),MITIGATE:u(.05,1)}};
    const p=u(.05,.95),w=u(.15,.85);
    const roots=[{type:0,p,w,b:[1-p,0,p,0]},{type:1,p,w,b:[0,1-p,0,p]},{type:2,p,w,b:[(1-p)*w,(1-p)*(1-w),p*w,p*(1-w)]}];
    families.push({id:"g34-"+i,split,c,roots});
  }
  const sample=rng(923300);
  for(const f of families.filter(f=>f.split==="train"))for(const root of f.roots){
    function add(b,h,hist){const t=targets(f.c,b,h);train.push({x:input(f.c,root,h,hist),ctx:context(f.c,h),...t});}
    add(root.b,3,[]);
    for(let k=0;k<2;k++){
      let b=root.b,hist=[];
      for(let h=3;h>0;h--){const aa=nonterminal.filter(a=>allowed(f.c,b,h,a)),a=aa[Math.floor(sample()*aa.length)],os=observations(a),ps=os.map(o=>posterior(f.c,b,a,o)),idx=draw(ps.map(p=>p.p),sample);
        b=ps[idx].b;hist=[...hist,{a,o:os[idx]}];check(b!==null,"history reachable");add(b,h-1,hist);}
    }
  }
  const D=train[0].x.length,C=train[0].ctx.length,O=20;
  const mu=Array.from({length:D},(_,j)=>mean(train.map(d=>d.x[j]))),sd=mu.map((m,j)=>Math.sqrt(mean(train.map(d=>(d.x[j]-m)**2)))||1);
  const normalize=x=>x.map((v,j)=>(v-mu[j])/sd[j]);
  train.forEach(d=>d.x=normalize(d.x));
  function adam(w){const m=w.map(()=>0),v=w.map(()=>0);let t=0;return (g,n)=>{t++;for(let j=0;j<w.length;j++){let x=g[j]/n;m[j]=.9*m[j]+.1*x;v[j]=.999*v[j]+.001*x*x;w[j]-=.003*(m[j]/(1-.9**t))/(Math.sqrt(v[j]/(1-.999**t))+1e-8);}};}
  function shuffle(order,r){for(let i=order.length-1;i>0;i--){let j=Math.floor(r()*(i+1));[order[i],order[j]]=[order[j],order[i]];}}
  function fit(kind,seed){
    const r=rng(seed),enc=Array.from({length:Z*(D+1)},()=>.2*(2*r()-1)),head=Array.from({length:O*(Z+C+1)},()=>.2*(2*r()-1));
    const encOpt=adam(enc),headOpt=adam(head),order=train.map((_,i)=>i);
    const embed=x=>Array.from({length:Z},(_,j)=>{let v=enc[j*(D+1)+D];for(let k=0;k<D;k++)v+=enc[j*(D+1)+k]*x[k];return Math.tanh(v);});
    function linear(w,x,n){const stride=x.length+1;return Array.from({length:n},(_,a)=>{let v=w[a*stride+x.length];for(let j=0;j<x.length;j++)v+=w[a*stride+j]*x[j];return v;});}
    if(kind!=="R0")for(let e=0;e<epochs;e++){
      shuffle(order,r);
      for(let start=0;start<order.length;start+=48){
        const batch=order.slice(start,start+48),ge=enc.map(()=>0),gh=head.map(()=>0);
        for(const i of batch){
          const d=train[i],z=embed(d.x),xx=[...z,...d.ctx],out=linear(head,xx,O),dy=out.map(()=>0);
          const predict=kind==="R1"||kind==="R3",imitate=kind==="R2",value=kind==="R3"||kind==="R4";
          if(predict){const n=d.pm.filter(Boolean).length;for(let j=0;j<8;j++)if(d.pm[j])dy[j]=2*(out[j]-d.pred[j])/n;}
          if(imitate){const m=Math.max(...out.slice(8,14)),exp=out.slice(8,14).map(v=>Math.exp(v-m)),den=sum(exp);for(let j=0;j<6;j++)dy[8+j]=exp[j]/den-+(j===d.best);}
          if(value){const n=d.mask.filter(Boolean).length;for(let j=0;j<6;j++)if(d.mask[j])dy[14+j]=2*(out[14+j]-d.q[j])/n;}
          if(kind==="R3")for(let j=0;j<dy.length;j++)dy[j]*=.5;
          for(let a=0;a<O;a++){for(let j=0;j<xx.length;j++)gh[a*(xx.length+1)+j]+=dy[a]*xx[j];gh[a*(xx.length+1)+xx.length]+=dy[a];}
          for(let j=0;j<Z;j++){let dz=0;for(let a=0;a<O;a++)dz+=dy[a]*head[a*(xx.length+1)+j];dz*=1-z[j]*z[j];for(let k=0;k<D;k++)ge[j*(D+1)+k]+=dz*d.x[k];ge[j*(D+1)+D]+=dz;}
        }
        encOpt(ge,batch.length);headOpt(gh,batch.length);
      }
    }
    // Same new linear Q decoder, frozen encoder. Identical label budget and decoder initialization.
    const pr=rng(seed+500),probe=Array.from({length:6*(Z+C+1)},()=>.1*(2*pr()-1)),opt=adam(probe);
    const data=train.map(d=>({...d,xx:[...embed(d.x),...d.ctx]}));
    for(let e=0;e<probeEpochs;e++){
      shuffle(order,pr);
      for(let start=0;start<order.length;start+=48){const batch=order.slice(start,start+48),g=probe.map(()=>0);
        for(const i of batch){const d=data[i],o=linear(probe,d.xx,6),n=d.mask.filter(Boolean).length;
          for(let a=0;a<6;a++)if(d.mask[a]){const v=2*(o[a]-d.q[a])/n;for(let j=0;j<d.xx.length;j++)g[a*(d.xx.length+1)+j]+=v*d.xx[j];g[a*(d.xx.length+1)+d.xx.length]+=v;}}
        opt(g,batch.length);
      }
    }
    return {kind,seed,predict:(c,root,h,hist)=>linear(probe,[...embed(normalize(input(c,root,h,hist))),...context(c,h)],6).map(v=>-v),encode:(c,root,h,hist)=>embed(normalize(input(c,root,h,hist))),enc,probe};
  }

 const models=seedList.map(seed=>fit("R3",seed));
 const modes=["DIRECT","TOP2","CERTIFIED","BOUND_ONLY","FULL"];
 // Count each action-value evaluation, including recursive descendants, and every observation update.
 // No memoization in any mode; recompute at each executed history equally.
 function decision(c,b,h,rank,mode){
   const work={q:0,updates:0,roots:0,lower:0,fallback:0,proposals:["FULL","BOUND_ONLY"].includes(mode)?0:1};
   function qval(b,h,a){
     work.q++;
     if(!nonterminal.includes(a))return sum(states.map(s=>b[s]*terminal(c,a,s)));
     let v=c.costs[a];
     for(const o of observations(a)){work.updates++;const p=posterior(c,b,a,o);if(p.p>0)v+=p.p*full(p.b,h-1).v;}
     return v;
   }
   function full(b,h){
     let a=null,v=Infinity;
     for(const k of A)if(allowed(c,b,h,k)){const q=qval(b,h,k);if(q<v-1e-12){v=q;a=k;}}
     return {a,v};
   }
   const valid=A.filter(a=>allowed(c,b,h,a)),order=rank.filter(a=>valid.includes(a));
   check(valid.length>0&&order.length===valid.length,"candidate completeness");
   if(mode==="DIRECT")return {a:order[0],work};
   const vals={};
   function evaluateRoot(a){work.roots++;vals[a]=qval(b,h,a);}
   function best(){let a=null,v=Infinity;for(const k of A)if(k in vals&&vals[k]<v-1e-12){a=k;v=vals[k];}return {a,v};}
   for(const a of (mode==="FULL"?valid:order.slice(0,2)))evaluateRoot(a);
   if(mode==="CERTIFIED"||mode==="BOUND_ONLY"){
     const remaining=valid.filter(a=>!(a in vals));
     // Terminal bound is exact; nonterminal bound is immediate cost because all subsequent losses >=0.
     // Evaluate terminal bounds separately even though they are cheap; count them.
     const bounds=remaining.map(a=>{work.lower++;return {a,lb:nonterminal.includes(a)?c.costs[a]:sum(states.map(s=>b[s]*terminal(c,a,s)))};});
     // Strict conservative threshold preserves deterministic tie breaking.
     const uncertain=bounds.filter(x=>x.lb<=best().v+1e-12);
     if(uncertain.length){work.fallback++;for(const x of uncertain)evaluateRoot(x.a);}
     // Bounds of skipped candidates exceeded incumbent before fallback, so remain above final value.
   }
   const chosen=best();
   return {a:chosen.a,work};
 }
 function policy(c,root,b,h,hist,m,mode){
   const scores=["FULL","BOUND_ONLY"].includes(mode)?null:m.predict(c,root,h,hist);
   const lb=a=>nonterminal.includes(a)?c.costs[a]:sum(states.map(s=>b[s]*terminal(c,a,s))); const rank=mode==="FULL"?A:mode==="BOUND_ONLY"?[...A].sort((a,b)=>lb(a)-lb(b)||A.indexOf(a)-A.indexOf(b)):[...A].sort((a,b)=>scores[A.indexOf(b)]-scores[A.indexOf(a)]||A.indexOf(a)-A.indexOf(b));
   const d=decision(c,b,h,rank,mode),a=d.a; if(mode==="BOUND_ONLY")d.work.lower+=A.length;
   check(allowed(c,b,h,a),"guard");
   if(["CERTIFIED","BOUND_ONLY","FULL"].includes(mode))check(a===solve(c,b,h).a,"certified policy matches oracle");
   const tree={a,children:{}};
   let totals={...d.work,decisions:1,go:+(a==="GO"),filterUpdates:0};
   if(nonterminal.includes(a)){
     // Real action observation update: one update executed, not all hypothetical branches.
     totals.filterUpdates=1;
     for(const o of observations(a)){const p=posterior(c,b,a,o);if(!p.p)continue;const n=policy(c,root,p.b,h-1,[...hist,{a,o}],m,mode);tree.children[o]=n.tree;for(const k in totals)totals[k]+=p.p*n.totals[k];}
   }
   return {tree,totals};
 }
 const records=[];
 for(const f of families.filter(f=>f.split!=="train"))for(const m of models)for(const mode of modes){
   const rr=f.roots.map(root=>{const oracle=solve(f.c,root.b,3),p=policy(f.c,root,root.b,3,[],m,mode),e=evaluate(f.c,p.tree,root.b);
     check(e.loss>=oracle.value-1e-9,"oracle bound");
     if(["CERTIFIED","BOUND_ONLY","FULL"].includes(mode))check(Math.abs(e.loss-oracle.value)<1e-9,"certified loss matches oracle");
     return {...e,...p.totals,regret:Math.max(0,e.loss-oracle.value),oracle:oracle.value};
   });
   records.push({family:f.id,split:f.split,mode,seed:m.seed,...Object.fromEntries(Object.keys(rr[0]).map(k=>[k,mean(rr.map(r=>r[k]))]))});
 }
 const summary=[];
 for(const split of ["validation","shift"])for(const mode of modes){
   const rr=records.filter(r=>r.split===split&&r.mode===mode),get=k=>mean(rr.map(r=>r[k]));
   summary.push({split,mode,families:new Set(rr.map(r=>r.family)).size,...Object.fromEntries(["regret","loss","oracle","unsafeGo","actionCost","abstain","go","q","updates","roots","lower","fallback","proposals","decisions","filterUpdates"].map(k=>[k,get(k)])),fallbackPerDecision:get("fallback")/get("decisions"),seedRegrets:seedList.map(seed=>mean(rr.filter(r=>r.seed===seed).map(r=>r.regret)))});
 }
 return {status:"DEVELOPMENT_HYBRID_BOUND_CONTROL",seed:202612167,trainingHistorySeed:923300,seeds:seedList,trainingRows:train.length,families:135,checks,summary,records,limits:["R3 proxy not official INTACT; typed inverse from G3.3c not integrated","Exact POMDP model and filter; no actual GO-ED-POMDP repo integration","Top2 uses exact continuation for selected root candidates, replans each step; not a cheap approximate verifier","Certified fallback uses nonnegative costs and exact admissibility; no guarantee under model misspecification","Counts exclude inference arithmetic, feature transform, sorting, guard and training; proposal calls separately reported; no wall-clock measurement","No confirmation"]};

}
console.log(JSON.stringify(runG34(),null,2));
