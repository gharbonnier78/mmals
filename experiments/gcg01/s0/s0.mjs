// GCG-01 S0 development smoke: dependency-free ES module. Run: node s0.mjs
function runS0(){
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
  let tests=0;function check(x,msg){if(!x)throw Error(msg);tests++;}
  const rows=[];
  for(const regime of ["clean","degraded","no_intervention"])for(const goal of ["release","assurance","strict"]){
    const c=config(regime,goal);
    for(const a of nonterminal)for(const s of states){
      check(close(sum(states.map(t=>trans(c,a,s,t))),1),"transition normalization");
      check(close(sum(observations(a).map(o=>obs(c,a,s,o))),1),"observation normalization");
    }
    for(const a of nonterminal){
      const ps=observations(a).map(o=>posterior(c,c.prior,a,o));
      check(close(sum(ps.map(p=>p.p)),1),"predictive observation normalization");
      ps.filter(p=>p.p>0).forEach(p=>check(close(sum(p.b),1),"posterior normalization"));
      states.forEach(t=>check(close(sum(ps.map(p=>p.p*(p.b?.[t]??0))),sum(states.map(s=>c.prior[s]*trans(c,a,s,t)))),"Bayes total probability"));
    }
    const oracle=solve(c,c.prior,c.horizon),cheap=solve(c,c.prior,c.horizon,"cheap_only"),terminalOnly=solve(c,c.prior,c.horizon,"terminal_only");
    check(oracle.value<=cheap.value+1e-10,"oracle <= cheap");
    check(cheap.value<=terminalOnly.value+1e-10,"cheap <= terminal");
    check(solve(c,c.prior,1).value<=solve(c,c.prior,0).value+1e-10,"horizon monotonic");
    if(goal==="strict")check(!allowed(c,c.prior,3,"GO"),"risk gate");
    if(regime==="no_intervention")check(!allowed(c,c.prior,3,"MITIGATE"),"no intervention mask");
    for(const [mode,tree] of [["oracle",oracle],["cheap_only",cheap],["terminal_only",terminalOnly]]){
      const e=evaluate(c,tree,c.prior);check(close(e.loss,tree.value),"independent exact evaluator agrees");
      const sim=simulate(c,tree,10000,721801);check(JSON.stringify(sim)===JSON.stringify(simulate(c,tree,10000,721801)),"seed replay");
      rows.push({regime,goal,policy:mode,first:tree.a,...e,simulationLoss:sim[0],simulationUnsafeGo:sim[1]});
    }
  }
  const c=config("degraded","assurance");
  check(close(solve(c,[1,0,0,0],0).value,0),"known good GO");
  check(close(solve(c,[0,0,1,0],0).value,0),"known bad NO_GO");
  check(close(risk(posterior(c,[0,.5,0,.5],"CHEAP","positive").b),.5),"degraded test uninformative");
  check(risk(posterior(c,[.5,0,.5,0],"CHEAP","positive").b)>.5,"good test informative");
  check(close(risk(posterior(c,c.prior,"MITIGATE","none").b),.125),"mitigation transition");
  return {status:"DEVELOPMENT_SMOKE_ONLY",tests,seed:721801,episodesPerRow:10000,rows};
}
console.log(JSON.stringify(runS0(), null, 2));
