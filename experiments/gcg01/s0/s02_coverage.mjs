// GCG-01 S0.2: preserve original S0; model primitives copied from s0.mjs.
function runCoverage(){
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
    const acc=a==="EXPENSIVE"?.95:c.regime==="clean"?.85:degraded(t)?.5:.85;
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

  let tests=0;const check=(x,msg)=>{if(!x)throw Error(msg);tests++;};
  const base=config("degraded","release");
  const C=(name,patch)=>({...base,name,horizon:1,...patch,costs:{...base.costs,...patch.costs}});
  // Initial development attempt at EXPENSIVE=.32 failed alias separation: both prefer EXPENSIVE.
  // Adjusted to .45 in both cells before confirmation; not a frozen or sampled test population.
  const cases=[
    C("alias_reliable",{prior:[.5,0,.5,0],costs:{MITIGATE:2,EXPENSIVE:.45}}),
    C("alias_degraded",{prior:[0,.5,0,.5],costs:{MITIGATE:2,EXPENSIVE:.45}}),
    C("goal_release",{prior:[.8,0,.2,0],horizon:0}),
    C("goal_assurance",{prior:[.8,0,.2,0],horizon:0,unsafe:10,noGo:1}),
    C("cap_free",{prior:[.8,0,.2,0],horizon:0,abstain:3}),
    C("cap_binding",{prior:[.8,0,.2,0],horizon:0,abstain:3,maxRisk:.1}),
    C("repair_available",{prior:[.2,0,.8,0],repair:.95,costs:{MITIGATE:.05,CHEAP:2,EXPENSIVE:2}}),
    C("repair_removed",{prior:[.2,0,.8,0],regime:"no_intervention",repair:.95,costs:{MITIGATE:.05,CHEAP:2,EXPENSIVE:2}}),
    C("abstention",{prior:[.5,0,.5,0],horizon:0,unsafe:10,noGo:10,abstain:.5}),
    C("unreachable_zero_risk",{prior:[.8,0,.2,0],regime:"no_intervention",maxRisk:0,horizon:1})
  ];
  function oneStep(c){
    const terminals=["GO","NO_GO","ABSTAIN"];
    const pick=w=>{const total=sum(w);let min=Infinity,sel=null;if(!total)return {value:0,a:null};for(const a of terminals){
      if(a==="GO"&&(w[2]+w[3])/total>c.maxRisk+1e-12)continue;
      const v=sum(states.map(s=>w[s]*terminal(c,a,s)));if(v<min-1e-12){min=v;sel=a;}}
      return {value:min,a:sel};};
    const imm=pick(c.prior);let best=imm.value,action=imm.a;
    if(c.horizon===1)for(const a of nonterminal){
      if(a==="MITIGATE"&&c.regime==="no_intervention")continue;
      let v=c.costs[a];for(const o of observations(a)){
        const w=states.map(t=>sum(states.map(s=>c.prior[s]*trans(c,a,s,t)*obs(c,a,t,o))));
        v+=pick(w).value;
      }if(v<best-1e-12){best=v;action=a;}
    }return {value:best,a:action};
  }
  function audit(c,n,b,h){
    check(allowed(c,b,h,n.a),"chosen action admissible");
    if(!nonterminal.includes(n.a))return;
    for(const o of observations(n.a)){const p=posterior(c,b,n.a,o);if(p.p>0){check(!!n.children[o],"reachable child");audit(c,n.children[o],p.b,h-1);}}
  }
  function monte(c,tree,n,seed){
    const r=rng(seed);let sx=0,sxx=0,unsafe=0;
    for(let i=0;i<n;i++){
      let s=draw(c.prior,r),node=tree,cost=0;const u=Array.from({length:3},()=>[r(),r()]);let k=0;
      while(nonterminal.includes(node.a)){
        const a=node.a;cost+=c.costs[a];s=draw(states.map(t=>trans(c,a,s,t)),()=>u[k][0]);
        const os=observations(a);node=node.children[os[draw(os.map(o=>obs(c,a,s,o)),()=>u[k][1])]];k++;
      }const l=cost+terminal(c,node.a,s);sx+=l;sxx+=l*l;unsafe+=+(node.a==="GO"&&bad(s));
    }const mean=sx/n,se=Math.sqrt(Math.max(0,(sxx-sx*sx/n)/(n-1))/n);return {mean,se,unsafeGo:unsafe/n};
  }
  const rows=cases.map(c=>{
    const t=solve(c,c.prior,c.horizon),alt=oneStep(c),e=evaluate(c,t,c.prior);
    check(close(t.value,alt.value)&&t.a===alt.a,"independent H1 enumeration");check(close(t.value,e.loss),"path evaluator");audit(c,t,c.prior,c.horizon);
    const mc=monte(c,t,50000,961217);check(Math.abs(mc.mean-e.loss)<=5*mc.se+1e-9,"MC five-SE diagnostic");
    return {case:c.name,config:c,first:t.a,exact:e,independent:alt,simulation:mc};
  });
  const by=Object.fromEntries(rows.map(r=>[r.case,r]));
  check(by.alias_reliable.first==="CHEAP"&&by.alias_degraded.first==="EXPENSIVE","same health marginal, different evidence action");
  check(close(risk(cases[0].prior),risk(cases[1].prior)),"same marginal");
  check(by.goal_release.first==="GO"&&by.goal_assurance.first==="NO_GO","goal reversal");
  check(by.cap_free.first==="GO"&&by.cap_binding.first==="NO_GO","binding cap");
  check(by.repair_available.first==="MITIGATE"&&by.repair_removed.first==="NO_GO","strictly useful mitigation");
  check(by.abstention.first==="ABSTAIN","abstention");
  const uc=cases[9];check(!allowed(uc,uc.prior,1,"GO"),"initial impossible GO");
  for(const a of ["CHEAP","EXPENSIVE"])for(const o of observations(a)){const p=posterior(uc,uc.prior,a,o);check(p.p>0&&!allowed(uc,p.b,0,"GO"),"unreachable GO after observation");}
  const mix=C("aliased_mixture",{prior:[.25,.25,.25,.25],costs:{MITIGATE:2,EXPENSIVE:.45}});
  const pooled=solve(mix,mix.prior,1),vFull=(by.alias_reliable.exact.loss+by.alias_degraded.exact.loss)/2;
  check(pooled.value>vFull+1e-10,"strict cost of discarded context");
  return {status:"CONSTRUCTED_DEVELOPMENT_MECHANISM_COVERAGE",tests,seed:961217,episodesPerCase:50000,rows,compression:{fullContextLoss:vFull,pooledLoss:pooled.value,regret:pooled.value-vFull,pooledFirst:pooled.a},limits:["H<=1 independent oracle check only","constructed cases, not inferential evidence","model posterior cap is not real-world safety guarantee","no learned models"]};

}
console.log(JSON.stringify(runCoverage(),null,2));
