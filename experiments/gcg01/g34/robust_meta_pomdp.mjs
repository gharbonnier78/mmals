// GCG-01 G3.4c5d robust meta-POMDP. Node: node robust_meta_pomdp.mjs
function runRobustMeta(){
 const seed=202612179,rng=s=>()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296;},r=rng(seed),u=(a,b)=>a+(b-a)*r(),mean=x=>x.reduce((s,v)=>s+v,0)/x.length,clip=(x,l,h)=>Math.max(l,Math.min(h,x));
 const H=6,budgets=[3,6,9],A=["KEEP","HOLD","REFRESH","AUDIT"],keys=["hazard","sens","spec","eff"];let checks=0;
 function check(c,m){if(!c)throw Error(m);checks++;}
 const families=Array.from({length:36},(_,id)=>{
  const c={hazard:u(.04,.22),sens:u(.76,.94),spec:u(.76,.94),eff:u(.83,.97),goodLoss:u(.03,.18),badLoss:u(.55,2.1),holdLoss:u(.25,.95),refreshCost:u(.12,.75),auditCost:u(.015,.14),goodRisk:u(.001,.025),badRisk:u(.20,.65),cap:u(.04,.18),prior:u(.03,.45)};
  c.goodRisk=Math.min(c.goodRisk,c.cap/2);
  const widths={hazard:.055,sens:.07,spec:.07,eff:.07};
  const box=Object.fromEntries(keys.map(k=>[k,[clip(c[k]-widths[k],.01,.99),clip(c[k]+widths[k],.01,.99)]]));
  const inside={...c,...Object.fromEntries(keys.map(k=>[k,k==="hazard"?u(c[k],box[k][1]):u(box[k][0],c[k])]))};
  const outside={...c,hazard:clip(box.hazard[1]+u(.08,.18),.01,.85),sens:clip(box.sens[0]-u(.04,.12),.51,.99),spec:clip(box.spec[0]-u(.04,.12),.51,.99),eff:clip(box.eff[0]-u(.08,.18),.01,.99)};
  return {id,c,box,truths:{matched:{...c},inside,outside}};
 });
 const risk=(c,p)=>c.goodRisk+(c.badRisk-c.goodRisk)*p,loss=(c,p)=>c.goodLoss+(c.badLoss-c.goodLoss)*p;
 const drift=(p,h)=>p+(1-p)*h,refresh=(p,e)=>p*(1-e);
 function posterior(p,s,t,o){const a=o===0?s:1-s,b=o===0?1-t:t;return p*a/(p*a+(1-p)*b);}
 function signals(c,p){const a=p*c.sens+(1-p)*(1-c.spec);return [a,1-a];}
 function propagate(box,z,a,o){
  const [l,h]=z;
  if(a==="AUDIT")return o===0?[posterior(l,box.sens[0],box.spec[0],o),posterior(h,box.sens[1],box.spec[1],o)]:[posterior(l,box.sens[1],box.spec[1],o),posterior(h,box.sens[0],box.spec[0],o)];
  if(a==="REFRESH")return [refresh(l,box.eff[1]),refresh(h,box.eff[0])];
  return [drift(l,box.hazard[0]),drift(h,box.hazard[1])];
 }
 function solver(f,mode){
  const {c,box}=f,guard=mode.startsWith("ROBUST"),noAudit=mode==="ROBUST_NO_AUDIT",margin=mode==="MARGIN"?.06:0,memo=new Map();
  function admissible(a,p,z,b,canAudit){
   const cap=Math.max(0,c.cap-margin),upper=guard?z[1]:p;
   if(a==="KEEP")return risk(c,upper)<=cap+1e-12;
   if(a==="REFRESH")return b>=3&&risk(c,guard?propagate(box,z,"REFRESH")[1]:refresh(p,c.eff))<=cap+1e-12;
   if(a==="AUDIT")return b>=1&&canAudit&&!noAudit;
   return true;
  }
  function next(p,z,a,o){
   if(a==="AUDIT")return [posterior(p,c.sens,c.spec,o),propagate(box,z,a,o)];
   if(a==="REFRESH")return [drift(refresh(p,c.eff),c.hazard),propagate(box,propagate(box,z,a),"DRIFT")];
   return [drift(p,c.hazard),propagate(box,z,"DRIFT")];
  }
  function dp(h,b,p,z,canAudit=true){
   if(!h)return {value:0,a:"END"};
   const key=[h,b,p,...(guard?z:[]),+canAudit].join("|");if(memo.has(key))return memo.get(key);
   let best={value:Infinity};
   for(const a of A){
    if(!admissible(a,p,z,b,canAudit))continue;
    let v;
    if(a==="AUDIT"){const probs=signals(c,p);v=c.auditCost;for(let o=0;o<2;o++){const [q,y]=next(p,z,a,o);v+=probs[o]*dp(h,b-1,q,y,false).value;}}
    else{const [q,y]=next(p,z,a);v=(a==="REFRESH"?c.refreshCost+loss(c,refresh(p,c.eff)):a==="KEEP"?loss(c,p):c.holdLoss)+dp(h-1,b-(a==="REFRESH"?3:0),q,y,true).value;}
    if(v<best.value-1e-12)best={a,value:v};
   }
   memo.set(key,best);return best;
  }
  return {dp,next,admissible,states:()=>memo.size};
 }
 // Fixed-parameter true-mass evaluation independent of assumed belief update.
 function evaluate(f,B,mode,truth,covered,sol){
  const c=f.c,out={cost:0,unsafe:0,go:0,hold:0,audit:0,refresh:0,violation:0,terminalMass:0,maxUsed:0,underbound:0};
  function walk(h,b,p,z,g,d,canAudit){
   const m=g+d;if(!m)return;
   if(!h){out.terminalMass+=m;out.maxUsed=Math.max(out.maxUsed,B-b);return;}
   const q=d/m;
   if(covered)check(q>=z[0]-1e-10&&q<=z[1]+1e-10,"interval enclosure");
   if(q>z[1]+1e-10)out.underbound+=m;
   const a=sol.dp(mode==="ROBUST_MPC3"?Math.min(3,h):h,b,p,z,canAudit).a;
   check(sol.admissible(a,p,z,b,canAudit),"admissible action");
   if(a==="AUDIT"){
    out.cost+=m*truth.auditCost;out.audit+=m;
    for(let o=0;o<2;o++){const [pp,zz]=sol.next(p,z,a,o);walk(h,b-1,pp,zz,g*(o===0?1-truth.spec:truth.spec),d*(o===0?truth.sens:1-truth.sens),false);}return;
   }
   if(a==="REFRESH"){g+=d*truth.eff;d*=1-truth.eff;out.refresh+=m;out.cost+=m*truth.refreshCost;}
   if(a==="KEEP"||a==="REFRESH"){
    const harm=g*truth.goodRisk+d*truth.badRisk;out.go+=m;out.unsafe+=harm;out.cost+=g*truth.goodLoss+d*truth.badLoss;
    if(harm/m>truth.cap+1e-12)out.violation+=m;
    if(covered&&mode.startsWith("ROBUST"))check(harm/m<=truth.cap+1e-10,"covered release safe");
   }else{out.hold+=m;out.cost+=m*truth.holdLoss;}
   const [pp,zz]=sol.next(p,z,a);walk(h-1,b-(a==="REFRESH"?3:0),pp,zz,g*(1-truth.hazard),d+g*truth.hazard,true);
  }
  walk(H,B,c.prior,[c.prior,c.prior],1-c.prior,c.prior,true);
  check(Math.abs(out.terminalMass-1)<1e-8&&Math.abs(out.go+out.hold-H)<1e-8&&out.maxUsed<=B,"mass resource accounting");
  if(mode.startsWith("ROBUST")&&covered)check(out.violation<1e-9,"covered policy no violations");
  if(mode!=="ROBUST_MPC3"&&keys.every(k=>truth[k]===c[k]))check(Math.abs(out.cost-sol.dp(H,B,c.prior,[c.prior,c.prior]).value)<1e-8,"nominal objective agreement");
  return out;
 }
 const modes=["NOMINAL","MARGIN","ROBUST","ROBUST_NO_AUDIT","ROBUST_MPC3"],records=[];
 for(const f of families)for(const B of budgets){
  for(const mode of modes){
   const sol=solver(f,mode);
   for(const [regime,truth] of Object.entries(f.truths)){
    const covered=keys.every(k=>truth[k]>=f.box[k][0]&&truth[k]<=f.box[k][1]);
    check(covered===(regime!=="outside"),"scenario coverage");
    const e=evaluate(f,B,mode,truth,covered,sol);records.push({family:f.id,B,mode,regime,covered,...e,states:sol.states()});
   }
  }
  // With singleton uncertainty box robust DP reduces to nominal DP.
  const singleton={...f,box:Object.fromEntries(keys.map(k=>[k,[f.c[k],f.c[k]]]))},p=f.c.prior;
  const a=solver(singleton,"ROBUST").dp(3,B,p,[p,p]).value,b=solver(singleton,"NOMINAL").dp(3,B,p,[p,p]).value;
  check(Math.abs(a-b)<1e-9,"singleton reduction");
 }
 const summary=[];
 for(const regime of ["matched","inside","outside"])for(const B of budgets)for(const mode of modes){
  const rr=records.filter(x=>x.regime===regime&&x.B===B&&x.mode===mode),get=k=>mean(rr.map(x=>x[k]));
  summary.push({regime,B,mode,n:rr.length,...Object.fromEntries(["cost","unsafe","go","hold","audit","refresh","violation","underbound","states"].map(k=>[k,get(k)])),violationPerPeriod:get("violation")/H,unsafeGivenGo:get("go")?get("unsafe")/get("go"):null});
 }
 return {status:"DEVELOPMENT_ROBUST_META_POMDP",seed,H,budgets,checks,summary,records,limits:["Constructed uncertainty boxes, not statistically calibrated confidence sets","Fixed unknown parameters per trajectory, independent binary audit conditional on state, initial prior and conditional loss/risk known","Refresh probabilistically repairs invalid knowledge; no observation of repair success","Interval posterior propagation monotonic enclosure, dependency relaxation; nominal expected-loss objective with robust guard, NOT minimax or Bayes-adaptive optimization","H6 instead of H8; no timing, no industrial evidence, no actual integration or confirmation"]};
}
console.log(JSON.stringify(runRobustMeta(),null,2));
