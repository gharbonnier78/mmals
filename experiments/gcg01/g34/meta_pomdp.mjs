// GCG-01 G3.4c5c minimal exact meta-POMDP. Node: node meta_pomdp.mjs
function runMeta(){
 const seed=202612178,rng=s=>()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;},r=rng(seed),u=(a,b)=>a+(b-a)*r(),mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
 const actions=["KEEP","HOLD","REFRESH","AUDIT"],H=8,limits=[3,6,9];let checks=0;
 function check(c,m){if(!c)throw Error(m);checks++;}
 const families=Array.from({length:72},(_,id)=>{
   const split=id<36?"matched":"mismatch";
   const c={hazard:u(.03,.24),sens:u(.72,.97),spec:u(.72,.97),goodLoss:u(.03,.18),badLoss:u(.55,2.1),holdLoss:u(.25,.95),refreshCost:u(.12,.75),auditCost:u(.015,.14),goodRisk:u(.001,.025),badRisk:u(.17,.65),cap:u(.04,.18),prior:u(.03,.45)};
   c.goodRisk=Math.min(c.goodRisk,c.cap/2);
   const truth=split==="matched"?{...c}:{...c,hazard:Math.min(.65,c.hazard*1.8+.05),sens:Math.max(.51,c.sens-.12),spec:Math.max(.51,c.spec-.10)};
   return {id,split,c,truth};
 });
 const pred=(c,p)=>p+(1-p)*c.hazard;
 const risk=(c,p)=>c.goodRisk+(c.badRisk-c.goodRisk)*p;
 const loss=(c,p)=>c.goodLoss+(c.badLoss-c.goodLoss)*p;
 const obs=(c,p)=>{const a=p*c.sens+(1-p)*(1-c.spec);return [{pr:a,p:p*c.sens/a},{pr:1-a,p:p*(1-c.sens)/(1-a)}];};
 const feasible=(c,p,b,a)=>a==="KEEP"?risk(c,p)<=c.cap+1e-12:a==="REFRESH"?b>=3:a==="AUDIT"?b>=1:true;
 function solver(c,allowAudit=true){
  const memo=new Map();let calls=0;
  function dp(h,b,p,canAudit=true){
   if(h===0)return {value:0,a:"END"};
   const key=[h,b,p,+canAudit].join("|");if(memo.has(key))return memo.get(key);
   calls++;
   let best={value:Infinity};
   for(const a of actions){
    if(!feasible(c,p,b,a)||a==="AUDIT"&&(!canAudit||!allowAudit))continue;
    let v;
    if(a==="AUDIT")v=c.auditCost+obs(c,p).reduce((s,o)=>s+o.pr*dp(h,b-1,o.p,false).value,0);
    else if(a==="REFRESH")v=c.refreshCost+c.goodLoss+dp(h-1,b-3,c.hazard,true).value;
    else v=(a==="KEEP"?loss(c,p):c.holdLoss)+dp(h-1,b,pred(c,p),true).value;
    if(v<best.value-1e-12)best={value:v,a};
   }
   memo.set(key,best);return best;
  }
  return {dp,stats:()=>({calls,entries:memo.size})};
 }
 // Independent exact reference for H<=3: unnormalized hidden validity mass.
 function massDP(c,h,b,g,d,canAudit=true){
  if(!h)return 0;const m=g+d;if(m<=0)return 0;let v=m*c.holdLoss+massDP(c,h-1,b,g*(1-c.hazard),d+g*c.hazard,true);
  if(g*c.goodRisk+d*c.badRisk<=m*c.cap+1e-12)v=Math.min(v,g*c.goodLoss+d*c.badLoss+massDP(c,h-1,b,g*(1-c.hazard),d+g*c.hazard,true));
  if(b>=3)v=Math.min(v,m*(c.refreshCost+c.goodLoss)+massDP(c,h-1,b-3,m*(1-c.hazard),m*c.hazard,true));
  if(b>=1&&canAudit)v=Math.min(v,m*c.auditCost+massDP(c,h,b-1,g*(1-c.spec),d*c.sens,false)+massDP(c,h,b-1,g*c.spec,d*(1-c.sens),false));
  return v;
 }
 function evaluate(f,B,kind){
  const {c,truth}=f,sol=solver(c,kind!=="EXACT_NO_AUDIT"),my=solver(c),o={cost:0,audit:0,refresh:0,hold:0,keep:0,unsafe:0,go:0,violation:0,maxBudgetUsed:0,terminalMass:0,firstAction:null};
  function choose(h,b,p,age,canAudit){
   if(kind==="EXACT"||kind==="EXACT_NO_AUDIT")return sol.dp(h,b,p,canAudit).a;
   if(kind==="MYOPIC")return my.dp(1,b,p,canAudit).a;
   if(kind==="MPC3")return sol.dp(Math.min(h,3),b,p,canAudit).a;
   if(kind==="PERIODIC2"||kind==="PERIODIC4"){
    const interval=kind==="PERIODIC2"?2:4;
    if(b>=3&&age>=interval)return "REFRESH";
   }
   if(kind==="RISK_REFRESH"&&b>=3&&!feasible(c,p,b,"KEEP"))return "REFRESH";
   return feasible(c,p,b,"KEEP")&&loss(c,p)<=c.holdLoss?"KEEP":"HOLD";
  }
  function walk(h,b,p,g,d,age,canAudit){
   const m=g+d;if(!m)return;
   if(!h){o.terminalMass+=m;o.maxBudgetUsed=Math.max(o.maxBudgetUsed,B-b);return;}
   const a=choose(h,b,p,age,canAudit);if(o.firstAction===null)o.firstAction=a;
   check(feasible(c,p,b,a)&&!(a==="AUDIT"&&!canAudit),"admissible causal action");
   if(a==="AUDIT"){
    o.cost+=m*truth.auditCost;o.audit+=m;const q=obs(c,p);
    walk(h,b-1,q[0].p,g*(1-truth.spec),d*truth.sens,age,false);
    walk(h,b-1,q[1].p,g*truth.spec,d*(1-truth.sens),age,false);return;
   }
   if(a==="REFRESH"){o.cost+=m*(truth.refreshCost+truth.goodLoss);o.refresh+=m;o.go+=m;o.unsafe+=m*truth.goodRisk;walk(h-1,b-3,c.hazard,m*(1-truth.hazard),m*truth.hazard,0,true);return;}
   if(a==="KEEP"){o.cost+=g*truth.goodLoss+d*truth.badLoss;o.keep+=m;o.go+=m;const harm=g*truth.goodRisk+d*truth.badRisk;o.unsafe+=harm;if(harm/m>truth.cap+1e-12)o.violation+=m;}
   else{o.cost+=m*truth.holdLoss;o.hold+=m;}
   walk(h-1,b,pred(c,p),g*(1-truth.hazard),d+g*truth.hazard,age+1,true);
  }
  walk(H,B,c.prior,1-c.prior,c.prior,0,true);
  check(Math.abs(o.terminalMass-1)<1e-8,"terminal mass");check(Math.abs(o.go+o.hold-H)<1e-8,"episode accounting");check(o.maxBudgetUsed<=B,"budget pathwise");
  if(f.split==="matched")check(o.violation<1e-9,"matched cap");
  if(kind==="EXACT"&&f.split==="matched")check(Math.abs(o.cost-sol.dp(H,B,c.prior).value)<1e-8,"independent evaluator agreement");
  return {...o,states:sol.stats().entries};
 }
 const records=[];
 const modes=["EXACT","EXACT_NO_AUDIT","MPC3","MYOPIC","PERIODIC2","PERIODIC4","RISK_REFRESH","FROZEN"];
 for(const f of families){
   const sol=solver(f.c);
   for(const h of [1,2,3])for(const B of limits){const a=sol.dp(h,B,f.c.prior).value,b=massDP(f.c,h,B,1-f.c.prior,f.c.prior);check(Math.abs(a-b)<1e-9,"mass DP agreement");}
   for(const B of limits)for(const kind of modes)records.push({family:f.id,split:f.split,B,kind,...evaluate(f,B,kind)});
 }
 const summary=[];
 for(const split of ["matched","mismatch"])for(const B of limits)for(const kind of modes){
  const rr=records.filter(x=>x.split===split&&x.B===B&&x.kind===kind);
  summary.push({split,B,kind,n:rr.length,...Object.fromEntries(["cost","audit","refresh","hold","unsafe","go","violation","states"].map(k=>[k,mean(rr.map(x=>x[k]))])),firstRefresh:mean(rr.map(x=>+(x.firstAction==="REFRESH"))),firstAudit:mean(rr.map(x=>+(x.firstAction==="AUDIT")))});
 }
 const matched=records.filter(x=>x.split==="matched");
 for(const x of matched.filter(x=>x.kind==="EXACT")){
  for(const z of matched.filter(z=>z.family===x.family&&z.B===x.B))check(x.cost<=z.cost+1e-8,"optimality against comparator");
 }
 const witnesses=[];
 for(const x of matched.filter(x=>x.kind==="EXACT")){
  const m=matched.find(z=>z.family===x.family&&z.B===x.B&&z.kind==="MYOPIC");
  if(x.firstAction!==m.firstAction&&x.cost<m.cost-1e-6)witnesses.push({family:x.family,B:x.B,exact:x.firstAction,myopic:m.firstAction,costExact:x.cost,costMyopic:m.cost,parameters:families[x.family].c});
 }
 return {status:"DEVELOPMENT_EXACT_META_POMDP",seed,H,limits,checks,summary,records,witnessCount:witnesses.length,witnesses:witnesses.slice(0,8),limitsOfStudy:["New abstract binary hidden knowledge-validity state, not same full four-state inner POMDP; loss/risk are synthetic conditional summaries","Refresh assumed perfect and immediate; audit noisy signal; at most one audit per period; no observation after keep or hold; hazard known to planner, not learned","Exact finite horizon objective with pathwise resource and posterior expected risk constraints in assumed model; not universal physical safety","Mismatch only hazard and observation rates, perfect refresh retained; no online parameter learning","No timing or learned approximation yet; no actual TPUT/INTACT or confirmatory test"]};
}
console.log(JSON.stringify(runMeta(),null,2));
