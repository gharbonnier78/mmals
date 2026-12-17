// GCG-01 G3.4c.5e development pilot. Node: node robust_scalability.mjs
function run(){
 const seed=202612180;let s=seed, rnd=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296},u=(a,b)=>a+(b-a)*rnd(),clip=x=>Math.max(.01,Math.min(.99,x)),mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
 const clock=()=>Date.now(), keys=["hazard","sens","spec","eff"], A=["KEEP","HOLD","REFRESH","AUDIT"];let checks=0;
 function check(c,m){if(!c)throw Error(m);checks++}
 const families=Array.from({length:8},(_,id)=>{let c={hazard:u(.04,.22),sens:u(.76,.94),spec:u(.76,.94),eff:u(.83,.97),goodLoss:u(.03,.18),badLoss:u(.55,2.1),holdLoss:u(.25,.95),refreshCost:u(.12,.75),auditCost:u(.015,.14),goodRisk:u(.001,.025),badRisk:u(.20,.65),cap:u(.04,.18),prior:u(.03,.45)};c.goodRisk=Math.min(c.goodRisk,c.cap/2);const box=Object.fromEntries(keys.map(k=>[k,[clip(c[k]-(k==="hazard"?.055:.07)),clip(c[k]+(k==="hazard"?.055:.07))]]));const inside={...c,...Object.fromEntries(keys.map(k=>[k,k==="hazard"?u(c[k],box[k][1]):u(box[k][0],c[k])]))};const outside={...c,hazard:clip(box.hazard[1]+u(.08,.18)),sens:clip(box.sens[0]-u(.04,.12)),spec:clip(box.spec[0]-u(.04,.12)),eff:clip(box.eff[0]-u(.08,.18))};return{id,c,box,truths:{matched:c,inside,outside}}});
 const risk=(c,p)=>c.goodRisk+(c.badRisk-c.goodRisk)*p,loss=(c,p)=>c.goodLoss+(c.badLoss-c.goodLoss)*p,drift=(p,h)=>p+(1-p)*h,repair=(p,e)=>p*(1-e);
 function post(p,s,t,o){const a=o===0?s:1-s,b=o===0?1-t:t;return p*a/(p*a+(1-p)*b)}
 function trans(f,p,l,v,a,o){const {c,box:k}=f;if(a==="AUDIT")return o===0?[post(p,c.sens,c.spec,o),post(l,k.sens[0],k.spec[0],o),post(v,k.sens[1],k.spec[1],o)]:[post(p,c.sens,c.spec,o),post(l,k.sens[1],k.spec[1],o),post(v,k.sens[0],k.spec[0],o)];if(a==="REFRESH"){p=repair(p,c.eff);l=repair(l,k.eff[1]);v=repair(v,k.eff[0])}return[drift(p,c.hazard),drift(l,k.hazard[0]),drift(v,k.hazard[1])]}
 function feasible(f,b,v,a,can){const {c,box}=f;return a==="KEEP"?risk(c,v)<=c.cap:a==="REFRESH"?b>=3&&risk(c,repair(v,box.eff[0]))<=c.cap:a==="AUDIT"?can&&b>=1:true}
 function solver(f,mode){const c=f.c,memo=new Map(),n=mode.startsWith("GRID")?Number(mode.slice(4)):0;
 function quant(p,l,v){if(!n)return[p,l,v];return [Math.round(p*n)/n,Math.floor(l*n)/n,Math.ceil(v*n)/n]}
 function dp(h,b,p,l,v,can=true){if(!h)return{a:"END",val:0};[p,l,v]=quant(p,l,v);const key=[h,b,p,l,v,+can].join("|");if(memo.has(key))return memo.get(key);let best={val:Infinity};
 for(const a of A){if(!feasible(f,b,v,a,can))continue;let val=0;
 if(a==="AUDIT"){let pr=p*c.sens+(1-p)*(1-c.spec);val=c.auditCost;for(let o=0;o<2;o++)val+=(o===0?pr:1-pr)*dp(h,b-1,...trans(f,p,l,v,a,o),false).val}
 else{val=(a==="KEEP"?loss(c,p):a==="REFRESH"?c.refreshCost+loss(c,repair(p,c.eff)):c.holdLoss)+dp(h-1,b-(a==="REFRESH"?3:0),...trans(f,p,l,v,a),true).val}
 if(val<best.val-1e-12)best={a,val}}
 memo.set(key,best);return best}
 return {dp,states:()=>memo.size,act:(h,b,p,l,v,can)=>dp(mode==="MPC3"?Math.min(h,3):h,b,p,l,v,can).a}}
 function evalTruth(f,H,B,mode,truth,sol,covered){let cost=0,viol=0,go=0,mass=0,audits=0,refreshes=0;const c=f.c;
 function walk(h,b,p,l,v,g,d,can){const m=g+d;if(!m)return;if(!h){mass+=m;check(b>=0,"budget");return}if(covered)check(d/m>=l-1e-10&&d/m<=v+1e-10,"enclosure");
 const a=sol.act(h,b,p,l,v,can);check(feasible(f,b,v,a,can),"exact live guard");
 if(a==="AUDIT"){cost+=m*truth.auditCost;audits+=m;for(let o=0;o<2;o++)walk(h,b-1,...trans(f,p,l,v,a,o),g*(o===0?1-truth.spec:truth.spec),d*(o===0?truth.sens:1-truth.sens),false);return}
 if(a==="REFRESH"){g+=d*truth.eff;d*=1-truth.eff;cost+=m*truth.refreshCost;refreshes+=m}
 if(a==="HOLD")cost+=m*truth.holdLoss;else{go+=m;cost+=g*truth.goodLoss+d*truth.badLoss;let violation=risk(truth,d/m)>truth.cap+1e-10;if(violation)viol+=m;if(covered)check(!violation,"covered cap")}
 walk(h-1,b-(a==="REFRESH"?3:0),...trans(f,p,l,v,a),g*(1-truth.hazard),d+g*truth.hazard,true)}
 walk(H,B,c.prior,c.prior,c.prior,1-c.prior,c.prior,true);check(Math.abs(mass-1)<1e-8,"mass");return{cost,violation:viol/H,go,audits,refreshes}}
 const cases=[[4,6],[6,6],[8,6],[8,9],[12,6]], records=[];
 for(const [H,B] of cases)for(const f of families)for(const mode of [...(H<=8?["EXACT"]:[]),"MPC3","GRID10","GRID20","GRID40"]){const t=clock(),sol=solver(f,mode);const root=sol.dp(mode==="MPC3"?Math.min(H,3):H,B,f.c.prior,f.c.prior,f.c.prior,true),rootMs=clock()-t;const rootStates=sol.states();const results={};for(const [regime,truth] of Object.entries(f.truths)){results[regime]=evalTruth(f,H,B,mode,truth,sol,regime!=="outside");if(mode==="EXACT"&&regime==="matched")check(Math.abs(results[regime].cost-root.val)<1e-8,"oracle objective")}records.push({H,B,family:f.id,mode,rootMs,totalMs:clock()-t,rootStates,states:sol.states(),results})}
 const summary=[];for(const [H,B] of cases)for(const mode of [...(H<=8?["EXACT"]:[]),"MPC3","GRID10","GRID20","GRID40"]){const rr=records.filter(x=>x.H===H&&x.B===B&&x.mode===mode);const item={H,B,mode,n:rr.length,rootMs:mean(rr.map(x=>x.rootMs)),totalMs:mean(rr.map(x=>x.totalMs)),rootStates:mean(rr.map(x=>x.rootStates)),states:mean(rr.map(x=>x.states))};for(const regime of ["matched","inside","outside"]){item[regime]=Object.fromEntries(["cost","violation","go"].map(k=>[k,mean(rr.map(x=>x.results[regime][k]))]));}summary.push(item)}
 return{seed,checks,cases,summary,records,limits:["development only; fresh eight paired families","uniform grids round nominal to nearest, lower down and upper up in planner; exact interval maintained at runtime and exact guard checked","timings Date.now wall clock single run, not controlled hardware benchmark; state counts not latency","exact omitted H12 by design; no optimality claim there","fixed synthetic uncertainty box; no protection outside box; no INTACT or TPUT integration"]};
}
console.log(JSON.stringify(run(),null,2));
