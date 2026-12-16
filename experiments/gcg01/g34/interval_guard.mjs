// GCG-01 G3.4c4a robust GO guard. Node: node interval_guard.mjs
function runInterval(){

 const seed=202612172,rng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;},r=rng(seed),u=(a,b)=>a+(b-a)*r(),sum=x=>x.reduce((s,v)=>s+v,0),mean=x=>sum(x)/x.length,clip=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
 const A=["GO","NO_GO","ABSTAIN","CHEAP","EXPENSIVE","MITIGATE"],S=[0,1,2,3],non=A.slice(3),H=3, budgets=[8,32,128],alpha=.05,limits=[[.5,.995],[.5,.995],[.5,.995],[.01,.99]];
 let checks=0;function check(x,m){if(!x)throw Error(m);checks++;}
 const families=[];
 for(let i=0;i<180;i++){
  const split=i<60?"normal":i<120?"shift":"post_drift",nominal=[u(.73,.96),u(.52,.78),u(.86,.99),u(.45,.95)];
  const cal=nominal.map((p,j)=>clip(p+(split==="shift"?u(-.28,-.04):u(-.12,.12)),...limits[j]));
  const truth=split==="post_drift"?cal.map((p,j)=>clip(p-u(.12,.32),...limits[j])):[...cal];
  const p=u(.06,.94),w=u(.12,.88),b=[(1-p)*w,(1-p)*(1-w),p*w,p*(1-w)];
  const c={unsafe:u(5,18),noGo:u(.7,4),abstain:u(.3,2.4),cap:i%3===0?u(.03,.25):u(.25,.65),costs:{CHEAP:u(.025,.25),EXPENSIVE:u(.15,.65),MITIGATE:u(.07,.55)},repairAvailable:i%7!==0};
  // Nested calibration data: first n observations of one controlled reference fixture stream per parameter.
  const draws=cal.map(q=>Array.from({length:128},()=>+(r()<q)));
  const support=budgets.map(n=>draws.map(x=>sum(x.slice(0,n))));
  families.push({i,split,nominal,cal,truth,b,c,support});
 }
 function trans(theta,a,s,t){if(a!=="MITIGATE"||s<2)return +(s===t);if(s%2!==t%2)return 0;return t<2?theta[3]:1-theta[3];}
 function likelihood(theta,a,t,o){if(a==="MITIGATE")return +(o==="none");const acc=a==="EXPENSIVE"?theta[2]:theta[t%2],p=t>=2?acc:1-acc;return o==="pos"?p:1-p;}
 const outcomes=a=>a==="MITIGATE"?["none"]:["pos","neg"];
 const risk=b=>b[2]+b[3],term=(c,a,s)=>a==="GO"?c.unsafe*+(s>=2):a==="NO_GO"?c.noGo*+(s<2):c.abstain;
 function post(theta,b,a,o){const w=S.map(t=>likelihood(theta,a,t,o)*sum(S.map(s=>b[s]*trans(theta,a,s,t)))),p=sum(w);return {p,b:p?w.map(v=>v/p):null};}
 function allowed(c,b,h,a,margin=0){if(a==="GO")return risk(b)<=Math.max(0,c.cap-margin)+1e-12;if(a==="NO_GO"||a==="ABSTAIN")return true;return h>0&&(a!=="MITIGATE"||c.repairAvailable);}
 function planner(c,theta,b,h,margin=0){
  let best=null;for(const a of A)if(allowed(c,b,h,a,margin)){
   let value=0,children={};
   if(!non.includes(a))value=sum(S.map(s=>b[s]*term(c,a,s)));
   else{value=c.costs[a];for(const o of outcomes(a)){const p=post(theta,b,a,o);if(p.p){const t=planner(c,theta,p.b,h-1,margin);children[o]=t;value+=p.p*t.value;}}}
   if(best===null||value<best.value-1e-12)best={a,value,children,belief:[...b]};
  }return best;
 }
 // True evaluation uses unnormalized state masses on a fixed assumed-policy tree, independent of assumed filter.
 function evaluate(c,truth,tree,b){
  const out={loss:0,unsafe:0,go:0,abstain:0,capViolation:0,brier:0,beliefError:0,nodes:0,actionCost:0};
  function walk(m,node){
   const mass=sum(m);if(!mass)return;
   const bad=m[2]+m[3],p=bad/mass,pred=risk(node.belief),a=node.a;
   out.nodes+=mass;out.brier+=bad*(1-pred)**2+(mass-bad)*pred**2;out.beliefError+=mass*(p-pred)**2;
   check(pred>=-1e-10&&pred<=1+1e-10,"valid assumed probability");
   if(!non.includes(a)){out.loss+=sum(S.map(s=>m[s]*term(c,a,s)));out.go+=a==="GO"?mass:0;out.unsafe+=a==="GO"?bad:0;out.abstain+=a==="ABSTAIN"?mass:0;out.capViolation+=a==="GO"&&p>c.cap+1e-12?mass:0;return;}
   out.loss+=mass*c.costs[a];out.actionCost+=mass*c.costs[a];
   let massNext=0;
   for(const o of outcomes(a)){const next=S.map(t=>sum(S.map(s=>m[s]*trans(truth,a,s,t)))*likelihood(truth,a,t,o));massNext+=sum(next);if(sum(next)>0){check(!!node.children[o],"true branch reachable under assumed model");walk(next,node.children[o]);}}
   check(Math.abs(massNext-mass)<1e-9,"true mass conserved");
  }
  walk(b,tree);check(out.unsafe<=out.go+1e-10&&out.capViolation<=out.go+1e-10,"event bounds");
  return out;
 }

 // Simultaneous fixed-n Hoeffding box (four Bernoulli means). No adaptive stopping or across-time guarantee.
 function interval(f,n){
  const k=f.support[budgets.indexOf(n)],radius=Math.sqrt(Math.log(8/alpha)/(2*n));
  return k.map((v,j)=>[clip(v/n-radius,...limits[j]),clip(v/n+radius,...limits[j])]);
 }
 function point(f,n){return f.support[budgets.indexOf(n)].map((v,j)=>clip((v+.5)/(n+1),...limits[j]));}
 function contains(box,theta){return theta.every((v,j)=>v>=box[j][0]-1e-12&&v<=box[j][1]+1e-12);}
 // Nonnegative interval arithmetic on UNNORMALIZED state masses along an observation history.
 // Same parameter may repeat; dependency ignored, giving conservative (possibly loose) outer enclosure.
 function propagate(box,m,a,o){
  const lo=[],hi=[];
  for(const t of S){
   let tl=0,tu=0;
   for(const s of S){
    const l=trans(box.map(x=>x[0]),a,s,t),h=trans(box.map(x=>x[1]),a,s,t);
    tl+=m.lo[s]*Math.min(l,h);tu+=m.hi[s]*Math.max(l,h);
   }
   const l=likelihood(box.map(x=>x[0]),a,t,o),h=likelihood(box.map(x=>x[1]),a,t,o);
   lo[t]=tl*Math.min(l,h);hi[t]=tu*Math.max(l,h);
  }
  return {lo,hi};
 }
 function upper(m){const bad=m.hi[2]+m.hi[3],good=m.lo[0]+m.lo[1];return bad+good>0?bad/(bad+good):1;}
 // Corner scenario guard is an intentionally noncertified comparator (interior maxima not excluded).
 function corners(box){return Array.from({length:16},(_,i)=>box.map((x,j)=>x[(i>>j)&1]));}
 function robust(c,theta,b,h,box,mode){
  const ts=mode==="CORNERS"?corners(box):[];
  function rec(b,h,m,bs){
   const ub=mode==="INTERVAL"?upper(m):Math.max(...bs.map(risk));
   let best=null;
   for(const a of A)if(allowed(c,b,h,a)&& (a!=="GO"||ub<=c.cap+1e-12)){
    let value=0,children={};
    if(!non.includes(a))value=sum(S.map(s=>b[s]*term(c,a,s)));
    else{
     value=c.costs[a];
     for(const o of outcomes(a)){
      const p=post(theta,b,a,o);
      if(!p.p)continue;
      const next=mode==="INTERVAL"?propagate(box,m,a,o):null;
      const nextbs=ts.map((t,i)=>post(t,bs[i],a,o).b);
      const child=rec(p.b,h-1,next,nextbs);children[o]=child;value+=p.p*child.value;
     }
    }
    if(!best||value<best.value-1e-12)best={a,value,children,belief:[...b],upper:ub};
   }
   return best;
  }
  return rec(b,h,{lo:[...b],hi:[...b]},ts.map(()=>[...b]));
 }
 function audit(c,truth,tree,b,covered,mode){
  const metrics={upperGap:0,underboundMass:0,visited:0,coveredViolations:0};
  function rec(m,node){
   const mass=sum(m);if(!mass)return;
   const p=(m[2]+m[3])/mass;
   metrics.visited+=mass;
   if(node.upper!==undefined){
    metrics.upperGap+=mass*(node.upper-p);
    if(p>node.upper+1e-10)metrics.underboundMass+=mass;
    if(covered&&mode==="INTERVAL")check(p<=node.upper+1e-10,"enclosure on covered true history");
    if(node.a==="GO"){
     check(node.upper<=c.cap+1e-12,"guard condition");
     if(covered&&mode==="INTERVAL"){check(p<=c.cap+1e-10,"covered true cap");if(p>c.cap+1e-10)metrics.coveredViolations+=mass;}
    }
   }
   if(non.includes(node.a))for(const o of outcomes(node.a)){
    const next=S.map(t=>sum(S.map(s=>m[s]*trans(truth,node.a,s,t)))*likelihood(truth,node.a,t,o));
    if(sum(next)>0)rec(next,node.children[o]);
   }
  }
  rec(b,tree);return metrics;
 }
 const records=[];
 for(const f of families)for(const n of budgets){
  const box=interval(f,n),theta=point(f,n),covered=contains(box,f.truth),calCovered=contains(box,f.cal);
  const oracle=planner(f.c,f.truth,f.b,H),oe=evaluate(f.c,f.truth,oracle,f.b);
  check(Math.abs(oe.loss-oracle.value)<1e-9&&oe.capViolation<1e-10,"oracle evaluation");
  const variants=[["ORACLE",oracle],["NOMINAL",planner(f.c,f.nominal,f.b,H)],["POINT",planner(f.c,theta,f.b,H)],["MARGIN",planner(f.c,theta,f.b,H,.08)],["CORNERS",robust(f.c,theta,f.b,H,box,"CORNERS")],["INTERVAL",robust(f.c,theta,f.b,H,box,"INTERVAL")]];
  for(const [mode,tree] of variants){
   const e=evaluate(f.c,f.truth,tree,f.b),a=audit(f.c,f.truth,tree,f.b,covered,mode);
   if(mode==="INTERVAL"&&covered)check(e.capViolation<1e-10,"covered interval policy safe cap");
   records.push({family:f.i,split:f.split,n,mode,covered,calCovered,width:mean(box.map(x=>x[1]-x[0])),...e,...a,excessLoss:e.loss-oe.loss});
  }
 }
 const summary=[];
 for(const split of ["normal","shift","post_drift"])for(const n of budgets)for(const mode of ["ORACLE","NOMINAL","POINT","MARGIN","CORNERS","INTERVAL"]){
  const rr=records.filter(x=>x.split===split&&x.n===n&&x.mode===mode),get=k=>mean(rr.map(x=>x[k])),cv=rr.filter(x=>x.covered),uc=rr.filter(x=>!x.covered);
  summary.push({split,n,mode,families:rr.length,coverage:get("covered"),calCoverage:get("calCovered"),width:get("width"),loss:get("loss"),excessLoss:get("excessLoss"),unsafe:get("unsafe"),go:get("go"),unsafeGivenGo:get("go")?get("unsafe")/get("go"):null,capViolation:get("capViolation"),abstain:get("abstain"),actionCost:get("actionCost"),upperGap:mode==="INTERVAL"||mode==="CORNERS"?get("upperGap")/get("visited"):null,underbound:mode==="INTERVAL"||mode==="CORNERS"?get("underboundMass")/get("visited"):null,coveredN:cv.length,uncoveredN:uc.length,coveredCapViolation:cv.length?mean(cv.map(x=>x.capViolation)):null,uncoveredCapViolation:uc.length?mean(uc.map(x=>x.capViolation)):null});
 }
 return {status:"DEVELOPMENT_INTERVAL_GUARD",seed,alpha,checks,summary,records,limits:["Fixed-n simultaneous Hoeffding confidence box for independent Bernoulli fixtures, not anytime valid; calibration must remain stationary and prior/model structure correct","Known initial belief, cost and structure; only four parameter uncertainty","Interval arithmetic is conservative and ignores dependency; point expected-loss objective with robust GO constraint, not minimax loss optimization","Corner sampling no formal guarantee across interiors","Post-calibration drift deliberately violates coverage assumptions; no guarantee then","Exact arithmetic proof subject to floating-point tolerance; not production certificate","No INTACT/JEPA/TPUT implementation or confirmation"]};

}
console.log(JSON.stringify(runInterval(),null,2));
