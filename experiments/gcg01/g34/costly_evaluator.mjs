// GCG-01 G3.4c2 costly evaluator sensitivity. Node: node costly_evaluator.mjs
function costlyPilot(){
 const seed=202612170,rand=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;},r=rand(seed),u=(a,b)=>a+(b-a)*r(),mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
 const sizes=[24,48,96],hs=[2],seeds=[95331,95332,95333],K=[2,4,8];
 let checks=0;const check=(x,m)=>{if(!x)throw Error(m);checks++;};
 function family(i,split){
  const shift=split==="shift",p=u(.05,.95),w=u(.12,.88),c={unsafe:u(2,15),noGo:u(.5,4),abstain:u(.15,3),cap:i%3===0?u(.03,.35):1,repairAvailable:i%7!==0};
  const b=[(1-p)*w,(1-p)*(1-w),p*w,p*(1-w)];
  const catalog=[{id:0,type:0,cost:0},{id:1,type:1,cost:0},{id:2,type:2,cost:0}];
  for(let j=3;j<96;j++){
   const repair=j%3===0,good=u(.60,.99),bad=u(.50,good),eff=u(.05,.98);
   const cost=repair?(shift?u(.08,.50):u(.12,1.05)):(shift?u(.10,.65):u(.025,.85));
   // Public proxy descriptors are noisy; exact backend parameters remain private.
   const noise=shift?.14:.06,clip=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
   const pg=clip(good+u(-noise,noise),.51,.99),pb=clip(bad+u(-noise,noise),.50,pg),pe=clip(eff+u(-noise,noise),.01,.99);
   catalog.push({id:j,type:repair?4:3,cost,good,bad,eff,pg,pb,pe});
  }
  return {id:i,split,c,b,catalog};
 }
 const families=Array.from({length:90},(_,i)=>family(i,i<48?"train":i<69?"validation":"shift"));
 const allowed=(c,b,a)=>a.type!==0||b[2]+b[3]<=c.cap+1e-12;
 function term(c,b,a){const p=b[2]+b[3];return a.type===0?c.unsafe*p:a.type===1?c.noGo*(1-p):c.abstain;}
 function terminalBest(c,b){return Math.min(c.noGo*(b[0]+b[1]),c.abstain,b[2]+b[3]<=c.cap+1e-12?c.unsafe*(b[2]+b[3]):Infinity);}
 function children(b,a){
  if(a.type===4){const e=a.eff;return [[1,[b[0]+e*b[2],b[1]+e*b[3],(1-e)*b[2],(1-e)*b[3]]]];}
  const pos=[(1-a.good)*b[0],(1-a.bad)*b[1],a.good*b[2],a.bad*b[3]],p=pos.reduce((s,v)=>s+v,0);
  return [[p,pos.map(v=>v/p)],[1-p,b.map((v,j)=>(v-pos[j])/(1-p))]];
 }
 function createPlanner(f,n,h){
  const {c,b}=f,aa=f.catalog.slice(0,n).filter(a=>a.type!==4||c.repairAvailable);
  const non=aa.filter(a=>a.type>=3),ordered=[...non].sort((a,b)=>a.cost-b.cost||a.id-b.id);
  const work={rootQ:0,childQ:0,updates:0,cache:0,pruned:0,rankQ:0,nn:0,queries:0,queryHits:0,proxyCalls:0};
  const memo=new Map(),backendCache=new Map();
  function backend(b,a){const key=a.id+"|"+b.join(",");if(backendCache.has(key)){work.queryHits++;return backendCache.get(key);}work.queries++;const v=children(b,a);backendCache.set(key,v);return v;}
  function one(b){const key=b.join(",");if(memo.has(key)){work.cache++;return memo.get(key);}let v=terminalBest(c,b);
   for(const a of ordered){if(a.cost>v+1e-12){work.pruned++;break;}work.childQ++;let q=a.cost;for(const [p,t] of backend(b,a)){work.updates++;q+=p*terminalBest(c,t);}if(q<v)v=q;}
   memo.set(key,v);return v;
  }
  function q(a,depth=h,rank=false){
   if(rank)work.rankQ++;else work.rootQ++;
   if(a.type<3)return term(c,b,a);
   let v=a.cost;for(const [p,t] of backend(b,a)){work.updates++;v+=p*(depth===1?terminalBest(c,t):one(t));}return v;
  }
  return {aa:aa.filter(a=>allowed(c,b,a)),non,work,q,c,b};
 }
 function features(f,a,n,h){
  const {c,b}=f;return [...b,c.unsafe/15,c.noGo/4,c.abstain/3,c.cap,+c.repairAvailable,Math.log2(n)/7,h/2,...[0,1,2,3,4].map(t=>+(a.type===t)),a.cost,a.pg||0,a.pb||0,a.pe||0];
 }
 const training=[];let labelQueries=0; const labelStart=Date.now();
 for(const f of families.filter(f=>f.split==="train"))for(const n of [6,12,24])for(const h of hs){
  const pl=createPlanner(f,n,h);for(const a of pl.aa){const q=pl.q(a);check(Number.isFinite(q)&&q>=0,"finite target");training.push({x:features(f,a,n,h),y:Math.log1p(q)});} labelQueries+=pl.work.queries;
 }
 const labelMs=Date.now()-labelStart; const D=training[0].x.length,H=20,mu=Array.from({length:D},(_,j)=>mean(training.map(t=>t.x[j]))),sd=mu.map((m,j)=>Math.sqrt(mean(training.map(t=>(t.x[j]-m)**2)))||1),norm=x=>x.map((v,j)=>(v-mu[j])/sd[j]);
 const data=training.map(t=>({x:norm(t.x),y:t.y}));
 function fit(seed){
  const r=rand(seed),N=H*(D+1)+H+1,w=Array.from({length:N},()=>.18*(2*r()-1)),m=w.map(()=>0),v=w.map(()=>0),offset=H*(D+1);
  function forward(x){const z=Array.from({length:H},(_,j)=>{let t=w[j*(D+1)+D];for(let k=0;k<D;k++)t+=w[j*(D+1)+k]*x[k];return Math.tanh(t);});let y=w[N-1];for(let j=0;j<H;j++)y+=w[offset+j]*z[j];return {z,y};}
  const batch=48,steps=Math.ceil(data.length/batch)*24;
  for(let t=1;t<=steps;t++){const g=w.map(()=>0);for(let k=0;k<batch;k++){const a=data[Math.floor(r()*data.length)],{z,y}=forward(a.x),dy=2*(y-a.y);g[N-1]+=dy;for(let j=0;j<H;j++){g[offset+j]+=dy*z[j];const dz=dy*w[offset+j]*(1-z[j]*z[j]);for(let l=0;l<D;l++)g[j*(D+1)+l]+=dz*a.x[l];g[j*(D+1)+D]+=dz;}}for(let j=0;j<N;j++){const gg=g[j]/batch;m[j]=.9*m[j]+.1*gg;v[j]=.999*v[j]+.001*gg*gg;w[j]-=.003*(m[j]/(1-.9**t))/(Math.sqrt(v[j]/(1-.999**t))+1e-8);}}
  return {seed,params:N,predict:(f,a,n,h)=>forward(norm(features(f,a,n,h))).y};
 }
 const trainingStart=Date.now(),models=seeds.map(fit),trainingMs=Date.now()-trainingStart;
 // Classical exact baseline: terminal incumbent + immediate cost ordered pruning, recursively optimized H1.
 // One-step ranks computed for ALL admissible actions, including terminal; their computation counted.
 function solve(f,n,h,mode,k,model){
  const p=createPlanner(f,n,h),{aa,work,c,b}=p;
  const terms=aa.filter(a=>a.type<3),non=aa.filter(a=>a.type>=3);
  const values=new Map();let best=Infinity,act=-1;
  function accept(a,q){values.set(a.id,q);if(q<best-1e-12||Math.abs(q-best)<=1e-12&&a.id<act){best=q;act=a.id;}}
  for(const a of terms)accept(a,p.q(a));
  let order=[...non].sort((a,b)=>a.cost-b.cost||a.id-b.id);
  if(mode==="LOOKAHEAD"){
   const scores=new Map(order.map(a=>[a.id,p.q(a,1,true)]));order.sort((a,b)=>scores.get(a.id)-scores.get(b.id)||a.id-b.id);
   if(h===1){for(const a of order)accept(a,scores.get(a.id));return {best,act,...work};}
  }
  if(mode==="PROXY"){const scores=new Map(order.map(a=>{work.proxyCalls++;const ap={...a,good:a.pg,bad:a.pb,eff:a.pe};let v=a.cost;for(const [p,t] of children(b,ap))v+=p*terminalBest(c,t);return [a.id,v];}));order.sort((a,b)=>scores.get(a.id)-scores.get(b.id)||a.id-b.id);}
  if(mode==="LEARNED"){const scores=new Map(order.map(a=>{work.nn++;return [a.id,model.predict(f,a,n,h)];}));order.sort((a,b)=>scores.get(a.id)-scores.get(b.id)||a.id-b.id);}
  let used=0;
  for(const a of order){
   if(mode!=="EXHAUSTIVE"&&a.cost>best+1e-12){work.pruned++;continue;}
   if(k!==null&&used>=k)break;
   accept(a,p.q(a));used++;
  }
  return {best,act,...work};
 }
 const records=[];
 for(const f of families.filter(f=>f.split!=="train"))for(const n of sizes)for(const h of hs){
  const exact=solve(f,n,h,"COST",null,null),full=solve(f,n,h,"EXHAUSTIVE",null,null);
  check(Math.abs(exact.best-full.best)<1e-9&&exact.act===full.act,"exact root pruning");
  for(const mode of ["COST","LOOKAHEAD","PROXY","LEARNED"])for(const k of K)for(const m of (mode==="LEARNED"?models:[null])){
   const v=solve(f,n,h,mode,k,m);check(v.best>=exact.best-1e-9,"regret lower bound");
   records.push({family:f.id,split:f.split,n,h,mode,k,seed:m?.seed??null,regret:Math.max(0,v.best-exact.best),optimal:+(Math.abs(v.best-exact.best)<1e-9),...v});
  }
  records.push({family:f.id,split:f.split,n,h,mode:"EXACT",k:null,seed:null,regret:0,optimal:1,...exact});
 }
 const summary=[];
 for(const split of ["validation","shift"])for(const n of sizes)for(const h of hs)for(const mode of ["EXACT","COST","LOOKAHEAD","PROXY","LEARNED"])for(const k of (mode==="EXACT"?[null]:K)){
  const rr=records.filter(x=>x.split===split&&x.n===n&&x.h===h&&x.mode===mode&&x.k===k);
  summary.push({split,n,h,mode,k,families:new Set(rr.map(x=>x.family)).size,...Object.fromEntries(["regret","optimal","rootQ","childQ","updates","rankQ","nn","pruned","queries","queryHits","proxyCalls"].map(k=>[k,mean(rr.map(x=>x[k]))]))});
 }
 // Batch wall clock: H2, all held-out families, top4 or exact, same cases, four interleaved rounds.
 const timings=[],modes=["EXACT","COST","LOOKAHEAD","PROXY","LEARNED"];let checksum=0;
 for(const n of sizes){
  const ff=families.filter(f=>f.split!=="train");
  for(const mode of modes)for(const f of ff.slice(0,4))checksum+=solve(f,n,2,mode==="EXACT"?"COST":mode,mode==="EXACT"?null:4,models[0]).best;
  for(let round=0;round<4;round++)for(let j=0;j<modes.length;j++){
   const mode=modes[(j+round)%modes.length],start=Date.now();for(const f of ff)checksum+=solve(f,n,2,mode==="EXACT"?"COST":mode,mode==="EXACT"?null:4,models[0]).best;
   timings.push({n,mode,round,calls:ff.length,ms:Date.now()-start});
  }
 }
 const timingSummary=[];for(const n of sizes)for(const mode of modes){const rr=timings.filter(x=>x.n===n&&x.mode===mode);timingSummary.push({n,mode,meanMs:mean(rr.map(x=>x.ms))/rr[0].calls,raw:rr.map(x=>x.ms)});}
 // Parametric cost sensitivity: backend surcharge per unique (belief,action) query.
 // No artificial sleep or actual remote simulator. Use only timed seed for matched cost projection.
 const projections=[];
 for(const n of sizes){
   const methods=["EXACT","COST","LOOKAHEAD","PROXY","LEARNED"];
   const stats=methods.map(mode=>{const rr=records.filter(x=>x.n===n&&x.h===2&&x.mode===mode&&x.k===(mode==="EXACT"?null:4)&&(mode!=="LEARNED"||x.seed===seeds[0]));return {mode,queries:mean(rr.map(x=>x.queries)),regret:mean(rr.map(x=>x.regret)),baseMs:timingSummary.find(x=>x.n===n&&x.mode===mode).meanMs};});
   for(const surcharge of [0,.001,.01,.1,1,10,100]){
     const rows=stats.map(x=>({...x,projectedMs:x.baseMs+surcharge*x.queries}));
     projections.push({n,surcharge,rows});
   }
 }
 const thresholds=[];
 for(const n of sizes){
  const rr=projections.find(x=>x.n===n&&x.surcharge===0).rows,l=rr.find(x=>x.mode==="LEARNED");
  for(const other of rr.filter(x=>x.mode!=="LEARNED")){
    const saving=other.queries-l.queries,extra=l.baseMs-other.baseMs;
    thresholds.push({n,other:other.mode,savedQueries:saving,extraMs:extra,thresholdMs:saving>0?Math.max(0,extra/saving):null,learnedRegret:l.regret,otherRegret:other.regret});
  }
 }
 return {status:"DEVELOPMENT_COSTLY_EVALUATOR_SENSITIVITY",seed,seeds,trainingRows:training.length,trainingMs,labelMs,labelQueries,parameters:models[0].params,checks,summary,records,timingSummary,timings,projections,thresholds,checksum,limits:["External backend cost is a hypothetical additive surcharge, not measured remote latency","Public descriptor proxy is noisy, exact transition coefficients private to evaluator; cost shift also increases descriptor noise so effects not isolated","Proxy one-step analytical ranking receives same descriptor information as learned scorer; exact one-step queries full backend","Unique query counts cache per root; no cross-decision or stationary kernel cache; if exact coefficients cheaply available surcharge inappropriate","Root H2 only, binary observations, no official INTACT or typed inverse","Timing unpinned coarse JS clock, one seed timed; no confirmatory evidence"]};
}
console.log(JSON.stringify(costlyPilot(),null,2));
