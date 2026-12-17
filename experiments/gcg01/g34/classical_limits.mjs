// GCG-01 G3.4c.5f.1 classical limits. Node: node classical_limits.mjs
function run(){
 const seed=202612181;let s=seed,r=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296},u=(a,b)=>a+(b-a)*r(),clip=x=>Math.max(.01,Math.min(.99,x)),mean=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:null;
 const keys=["hazard","sens","spec","eff"],A=["KEEP","HOLD","REFRESH","AUDIT"],cap=30000;let checks=0;
 function check(c,m){if(!c)throw Error(m);checks++}
 const families=Array.from({length:6},(_,id)=>{let c={hazard:u(.04,.22),sens:u(.76,.94),spec:u(.76,.94),eff:u(.83,.97),goodLoss:u(.03,.18),badLoss:u(.55,2.1),holdLoss:u(.25,.95),refreshCost:u(.12,.75),auditCost:u(.015,.14),goodRisk:u(.001,.025),badRisk:u(.20,.65),cap:u(.04,.18),prior:u(.03,.45)};c.goodRisk=Math.min(c.goodRisk,c.cap/2);const box=Object.fromEntries(keys.map(k=>[k,[clip(c[k]-(k==="hazard"?.055:.07)),clip(c[k]+(k==="hazard"?.055:.07))]]));const inside={...c,...Object.fromEntries(keys.map(k=>[k,k==="hazard"?u(c[k],box[k][1]):u(box[k][0],c[k])]))};const outside={...c,hazard:clip(box.hazard[1]+u(.08,.18)),sens:clip(box.sens[0]-u(.04,.12)),spec:clip(box.spec[0]-u(.04,.12)),eff:clip(box.eff[0]-u(.08,.18))};return{id,c,box,truths:{matched:c,inside,outside}}});
 const risk=(c,p)=>c.goodRisk+(c.badRisk-c.goodRisk)*p,loss=(c,p)=>c.goodLoss+(c.badLoss-c.goodLoss)*p,drift=(p,h)=>p+(1-p)*h,repair=(p,e)=>p*(1-e);
 function post(p,s,t,o){const a=o===0?s:1-s,b=o===0?1-t:t;return p*a/(p*a+(1-p)*b)}
 function trans(f,p,l,v,a,o){const {c,box:k}=f;if(a==="AUDIT")return o===0?[post(p,c.sens,c.spec,o),post(l,k.sens[0],k.spec[0],o),post(v,k.sens[1],k.spec[1],o)]:[post(p,c.sens,c.spec,o),post(l,k.sens[1],k.spec[1],o),post(v,k.sens[0],k.spec[0],o)];if(a==="REFRESH"){p=repair(p,c.eff);l=repair(l,k.eff[1]);v=repair(v,k.eff[0])}return[drift(p,c.hazard),drift(l,k.hazard[0]),drift(v,k.hazard[1])]}
 function feasible(f,b,v,a,can){const {c,box}=f;return a==="KEEP"?risk(c,v)<=c.cap:a==="REFRESH"?b>=3&&risk(c,repair(v,box.eff[0]))<=c.cap:a==="AUDIT"?can&&b>=1:true}
 function solver(f,mode){const c=f.c,memo=new Map(),n=mode==="GRID20"?20:0,look=mode.startsWith("MPC")?Number(mode.slice(3)):Infinity;let expanded=0;
 function quant(p,l,v){if(!n)return[p,l,v];return [Math.round(p*n)/n,Math.floor(l*n)/n,Math.ceil(v*n)/n]}
 function dp(h,b,p,l,v,can=true){if(!h)return{a:"END",val:0};[p,l,v]=quant(p,l,v);const key=[h,b,p,l,v,+can].join("|");if(memo.has(key))return memo.get(key);if(expanded>=cap)throw Error("STATE_BUDGET");expanded++;let best={val:Infinity};
 for(const a of A){if(!feasible(f,b,v,a,can))continue;let val=0;
 if(a==="AUDIT"){let pr=p*c.sens+(1-p)*(1-c.spec);val=c.auditCost;for(let o=0;o<2;o++)val+=(o===0?pr:1-pr)*dp(h,b-1,...trans(f,p,l,v,a,o),false).val}
 else{val=(a==="KEEP"?loss(c,p):a==="REFRESH"?c.refreshCost+loss(c,repair(p,c.eff)):c.holdLoss)+dp(h-1,b-(a==="REFRESH"?3:0),...trans(f,p,l,v,a),true).val}
 if(val<best.val-1e-12)best={a,val}}
 memo.set(key,best);return best}
 return {dp,expanded:()=>expanded,act:(h,b,p,l,v,can)=>dp(Math.min(h,look),b,p,l,v,can),look}}
 function evalTruth(f,H,B,truth,sol,covered){let cost=0,viol=0,go=0,mass=0,audits=0,refreshes=0;const c=f.c;
 function walk(h,b,p,l,v,g,d,can){const m=g+d;if(!m)return;if(!h){mass+=m;check(b>=0,"budget");return}if(covered)check(d/m>=l-1e-10&&d/m<=v+1e-10,"enclosure");
 const a=sol.act(h,b,p,l,v,can).a;check(feasible(f,b,v,a,can),"exact live guard");
 if(a==="AUDIT"){cost+=m*truth.auditCost;audits+=m;for(let o=0;o<2;o++)walk(h,b-1,...trans(f,p,l,v,a,o),g*(o===0?1-truth.spec:truth.spec),d*(o===0?truth.sens:1-truth.sens),false);return}
 if(a==="REFRESH"){g+=d*truth.eff;d*=1-truth.eff;cost+=m*truth.refreshCost;refreshes+=m}
 if(a==="HOLD")cost+=m*truth.holdLoss;else{go+=m;cost+=g*truth.goodLoss+d*truth.badLoss;let violation=risk(truth,d/m)>truth.cap+1e-10;if(violation)viol+=m;if(covered)check(!violation,"covered cap")}
 walk(h-1,b-(a==="REFRESH"?3:0),...trans(f,p,l,v,a),g*(1-truth.hazard),d+g*truth.hazard,true)}
 walk(H,B,c.prior,c.prior,c.prior,1-c.prior,c.prior,true);check(Math.abs(mass-1)<1e-8,"mass");return{cost,lossPerPeriod:cost/H,violation:viol/H,go,releaseFraction:go/H,audits,refreshes}}
 const cases=[[8,6],[16,6],[32,6],[64,6],[16,3],[16,12]],modes=["EXACT","MPC1","MPC3","MPC5","MPC7","GRID20"],records=[];
 for(const [H,B] of cases)for(const f of families)for(const mode of modes){const t=Date.now(),sol=solver(f,mode);let rootMs=null,rootStates=null,results=null,status="complete";try{const root=sol.act(H,B,f.c.prior,f.c.prior,f.c.prior,true);rootMs=Date.now()-t;rootStates=sol.expanded();results={};for(const [regime,truth] of Object.entries(f.truths)){results[regime]=evalTruth(f,H,B,truth,sol,regime!=="outside");if(mode==="EXACT"&&regime==="matched")check(Math.abs(results[regime].cost-root.val)<1e-8,"oracle objective")}}catch(e){if(e.message!=="STATE_BUDGET")throw e;status="state_budget_exceeded";results=null}
 records.push({H,B,family:f.id,mode,status,rootMs,rootStates,totalMs:Date.now()-t,expanded:sol.expanded(),results})}
 const summary=[];for(const [H,B] of cases)for(const mode of modes){const all=records.filter(x=>x.H===H&&x.B===B&&x.mode===mode),rr=all.filter(x=>x.status==="complete");const item={H,B,mode,completed:rr.length,attempted:all.length,expandedAll:mean(all.map(x=>x.expanded)),expandedComplete:mean(rr.map(x=>x.expanded)),msComplete:mean(rr.map(x=>x.totalMs))};for(const regime of ["matched","inside","outside"]){item[regime]=Object.fromEntries(["lossPerPeriod","violation","releaseFraction"].map(k=>[k,mean(rr.map(x=>x.results[regime][k]))]));}summary.push(item)}
 const paired=[];for(const [H,B] of cases)for(const mode of modes.filter(x=>x!=="MPC3")){const rr=records.filter(x=>x.H===H&&x.B===B&&x.mode===mode&&x.status==="complete").map(x=>[x,records.find(y=>y.H===H&&y.B===B&&y.family===x.family&&y.mode==="MPC3"&&y.status==="complete")]).filter(x=>x[1]);paired.push({H,B,mode,n:rr.length,insideDelta:mean(rr.map(([a,b])=>a.results.inside.lossPerPeriod-b.results.inside.lossPerPeriod)),matchedDelta:mean(rr.map(([a,b])=>a.results.matched.lossPerPeriod-b.results.matched.lossPerPeriod))})}
 return{seed,checks,cap,cases,modes,summary,paired,records,limits:["development only; six fresh paired families","state expansion cap per family/case/method shared across root and three evaluations, not memory/time cap or per-decision deadline","incomplete results censored, paired comparisons on common completed families only","single V8 wall-clock run; timing not controlled","same binary state/action semantics, only horizon and budget vary","exact live interval guard, nominal objective; coverage conditional, outside-box not safe","fixed budget across horizon sweep implies reduced resources per period; no multidimensional or learned test"]};
}
console.log(JSON.stringify(run(),null,2));
