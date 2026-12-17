// GCG-01 S0.3: exploratory multi-horizon oracle cross-check and sensitivity. Node: node s03_oracle.mjs [--corpus]
function runS03(emitCorpus=false){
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

  let checks=0;const check=(x,msg)=>{if(!x)throw Error(msg);checks++;};
  const dot=(a,b)=>sum(a.map((x,i)=>x*b[i]));
  // Separate homogeneous Bellman recursion, no posterior() or solve(), no division except admissibility test.
  function massOracle(c,w,h){
    const m=sum(w);if(m===0)return {value:0,a:null,q:{}};
    const q={};
    for(const a of ["GO","NO_GO","ABSTAIN"]){
      if(a==="GO"&&w[2]+w[3]>(c.maxRisk+1e-12)*m)continue;
      q[a]=dot(w,states.map(s=>terminal(c,a,s)));
    }
    if(h>0)for(const a of nonterminal){
      if(a==="MITIGATE"&&c.regime==="no_intervention")continue;
      // Construct joint mass of (s',o) explicitly from (s,s',o).
      let v=m*c.costs[a];
      for(const o of observations(a)){
        const child=[0,0,0,0];
        for(const s of states)for(const t of states)child[t]+=w[s]*trans(c,a,s,t)*obs(c,a,t,o);
        v+=massOracle(c,child,h-1).value;
      }q[a]=v;
    }
    let a=null,value=Infinity;
    for(const k of actions)if(k in q&&q[k]<value-1e-12*m){a=k;value=q[k];}
    return {value,a,q};
  }
  // Reference action scores from the normalized-belief solver, independently of mass recursion.
  function actionValues(c,b,h){
    const q={};
    for(const a of actions){
      if(!allowed(c,b,h,a))continue;
      if(!nonterminal.includes(a))q[a]=dot(b,states.map(s=>terminal(c,a,s)));
      else{q[a]=c.costs[a];for(const o of observations(a)){const p=posterior(c,b,a,o);if(p.p>0)q[a]+=p.p*solve(c,p.b,h-1).value;}}
    }return q;
  }
  const seed=20261216,r=rng(seed),uniform=(a,b)=>a+(b-a)*r();
  const families=[], corpus=[];
  // Entire family stays in one split. Validation and challenge are exploratory only.
  // Three disjoint predeclared seed-stream blocks; no historical ED-POMDP seeds.
  for(let i=0;i<180;i++){
    const split=i<120?"train":i<150?"validation":"challenge";
    const p=uniform(.05,.95),w=uniform(.15,.85);
    const c={regime:i%5===0?"no_intervention":"degraded",goal:"sampled",horizon:3,
      unsafe:uniform(2,15),noGo:uniform(.5,4),abstain:uniform(.15,3),
      maxRisk:i%3===0?uniform(.02,.3):1,repair:uniform(.15,.98),
      goodAcc:uniform(.7,.95),badAcc:uniform(.5,.65),expAcc:uniform(.82,.99),
      costs:{CHEAP:uniform(.02,.25),EXPENSIVE:uniform(.15,.9),MITIGATE:uniform(.05,1)}};
    // Fixed probability of bad health, different observed evidence-quality contexts.
    const bA=[1-p,0,p,0],bB=[0,1-p,0,p],bM=bA.map((v,j)=>w*v+(1-w)*bB[j]);
    const family={id:"f"+String(i).padStart(3,"0"),split,config:c,p,w,horizons:[]};
    for(let h=0;h<=3;h++){
      const values=[];
      for(const [context,b] of [["reliable",bA],["degraded",bB],["pooled",bM]]){
        const first=solve(c,b,h),alt=massOracle(c,b,h),q=actionValues(c,b,h);
        check(Math.abs(first.value-alt.value)<1e-9,"oracle value mismatch");
        check(Math.abs(q[first.a]-alt.value)<1e-9,"chosen action regret");
        check(Object.keys(q).join(",")===Object.keys(alt.q).join(","),"action set mismatch");
        for(const a in q)check(Math.abs(q[a]-alt.q[a])<1e-9,"action value mismatch");
        check(Math.abs(evaluate(c,first,b).loss-first.value)<1e-9,"state-path value mismatch");
        values.push({context,a:first.a,value:first.value});
        // Model-derived belief is observable-history statistic, not sampled true state.
        // Pooled context is a separate information contract, not a row with an erased feature and unchanged labels.
        if(emitCorpus)corpus.push({family_id:family.id,split,context,horizon:h,belief:b,health_marginal:p,goal:{unsafe:c.unsafe,no_go:c.noGo,abstain:c.abstain,max_risk:c.maxRisk},model:{regime:c.regime,repair:c.repair,good_accuracy:c.goodAcc,bad_accuracy:c.badAcc,exp_accuracy:c.expAcc,costs:c.costs},action_values:q,oracle_action:first.a,oracle_value:first.value});
      }
      const informed=w*values[0].value+(1-w)*values[1].value, pooled=values[2].value;
      check(pooled+1e-9>=informed,"information monotonicity");
      family.horizons.push({h,values,informed,pooled,regret:Math.max(0,pooled-informed),different:values[0].a!==values[1].a});
    }
    families.push(family);
  }
  const quantile=(a,p)=>{const s=[...a].sort((a,b)=>a-b);return s[Math.floor((s.length-1)*p)];};
  const summary=[];
  for(const split of ["train","validation","challenge"])for(let h=0;h<=3;h++){
    const rows=families.filter(f=>f.split===split).map(f=>f.horizons[h]),reg=rows.map(x=>x.regret);
    summary.push({split,h,n:rows.length,differentActions:rows.filter(x=>x.different).length,positiveRegret:reg.filter(x=>x>1e-9).length,meanRegret:sum(reg)/rows.length,medianRegret:quantile(reg,.5),p90Regret:quantile(reg,.9),maxRegret:Math.max(...reg)});
  }
  return {status:"EXPLORATORY_ONLY",seed,families:families.length,oracleComparisons:families.length*4*3,checks,summary,details:families,...(emitCorpus?{corpus}:{}),limitations:["Both oracles share transition, observation and terminal kernels; independent recursion is not independent model validation.","Parameters sampled from chosen synthetic ranges, not representative of industrial data.","Challenge is exploratory and already inspected; never reuse for confirmatory inference.","Only initial known/pooled beliefs at each horizon; no trajectory corpus or neural training yet.","Belief caps are conditional on model; information monotonicity is checked for these sampled cases, not a theorem under arbitrary belief-dependent constraints."]};

}
console.log(JSON.stringify(runS03(typeof process!=='undefined'&&process.argv.includes('--corpus')),null,2));
