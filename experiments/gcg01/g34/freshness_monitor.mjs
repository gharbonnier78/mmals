// GCG-01 G3.4c4d randomized drift onset and accumulated evidence. Node: node freshness_monitor.mjs
function runFreshness(){

 const seed=202612175,rng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;},r=rng(seed),u=(a,b)=>a+(b-a)*r(),sum=x=>x.reduce((s,v)=>s+v,0),mean=x=>sum(x)/x.length,clip=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
 const A=["GO","NO_GO","ABSTAIN","CHEAP","EXPENSIVE","MITIGATE"],S=[0,1,2,3],non=A.slice(3),H=2,T=24,change=8,N=64,M=8,alpha=.05,limits=[[.5,.995],[.5,.995],[.5,.995],[.01,.99]],auditUnit=.0005;
 let checks=0;function check(x,m){if(!x)throw Error(m);checks++;}
 const families=[];
 for(let i=0;i<160;i++){
  const split=i<40?"stable":i<80?"abrupt":i<120?"gradual":"upward",initial=[u(.73,.96),u(.52,.78),u(.86,.99),u(.45,.95)],delta=initial.map(()=>u(.08,.30)),onset=5+Math.floor(u(0,10));
  const truth=Array.from({length:T},(_,t)=>initial.map((p,j)=>clip(p+(split==="upward"?1:-1)*delta[j]*(split==="stable"?0:split==="gradual"?clip((t-onset+1)/10,0,1):+(t>=onset)),...limits[j])));
  const p=u(.06,.94),w=u(.12,.88),b=[(1-p)*w,(1-p)*(1-w),p*w,p*(1-w)];
  const c={unsafe:u(5,18),noGo:u(.7,4),abstain:u(.3,2.4),cap:i%3===0?u(.03,.25):u(.25,.65),costs:{CHEAP:u(.025,.25),EXPENSIVE:u(.15,.65),MITIGATE:u(.07,.55)},repairAvailable:i%7!==0};
  // Separate potential reference-labelled audit streams, shared across strategies.
  const counts=(theta,n)=>theta.map(q=>{let k=0;for(let j=0;j<n;j++)k+=+(r()<q);return k;});
  const full=truth.map(q=>counts(q,N)),sentinel=truth.map(q=>q.map(p=>Array.from({length:32},()=>+(r()<p))));
  families.push({i,split,onset,truth,b,c,full,sentinel});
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


 const modes=[{name:"FROZEN"},{name:"PERIODIC6",period:6},{name:"PERIODIC2",period:2},{name:"EXACT16",m:16},{name:"CUM16",m:16,cumulative:true},{name:"CUM16_EXP6",m:16,cumulative:true,expiry:6}],cap=4096,windows=[3,6];
 // All possible calibration-reference epochs s and monitoring endpoints t, both windows and 4 channels.
 // Union bound controls probability of ANY false alarm under a stationary family, including adaptive resets.
 const tests=4*windows.length*T*(T-1)/2,threshold=alpha/tests,rad=Math.sqrt(Math.log(8*T/alpha)/(2*N));
 const cumThreshold=alpha/(4*T*(T-1)/2); const lf=[0];for(let i=1;i<=N+32*T;i++)lf.push(lf[i-1]+Math.log(i));
 const lc=(n,k)=>k<0||k>n?-Infinity:lf[n]-lf[k]-lf[n-k];
 const pCache=new Map();
 function fisher(x,n,y,m){
  const key=[x,n,y,m].join(",");if(pCache.has(key))return pCache.get(key);
  const k=x+y,lo=Math.max(0,k-m),hi=Math.min(n,k);let left=0,right=0;
  for(let a=lo;a<=hi;a++){const p=Math.exp(lc(n,a)+lc(m,k-a)-lc(n+m,k));if(a<=x)left+=p;if(a>=x)right+=p;}
  const p=Math.min(1,2*Math.min(left,right));check(p>=0&&p<=1,"p value");pCache.set(key,p);return p;
 }
 function calibrate(f,t){const k=f.full[t];return {theta:k.map((v,j)=>clip((v+.5)/(N+1),...limits[j])),box:k.map((v,j)=>[clip(v/N-rad,...limits[j]),clip(v/N+rad,...limits[j])]),raw:k.map(v=>v/N),counts:k,epoch:t};}
 const contains=(box,p)=>p.every((v,j)=>v>=box[j][0]-1e-12&&v<=box[j][1]+1e-12);
 const records=[],epochRecords=[];
 for(const f of families){
  const oracle=f.truth.map(theta=>evaluate(f.c,theta,planner(f.c,theta,f.b,H),f.b));
  for(const mode of modes){
   let cal=calibrate(f,0),window=[],alarms=[],resets=[0],spent=4*N,blocked=0,tot={loss:0,unsafe:0,go:0,capViolation:0,abstain:0,covered:0,oracleLoss:0};
   for(let t=0;t<T;t++){
    let samples=t===0?4*N:0,alarm=false,reset=false;
    if(t>0&&mode.period&&t%mode.period===0)reset=true;
    if(t>0&&mode.m){
     const m=mode.m;spent+=4*m;samples+=4*m;
     window.push(f.sentinel[t].map(v=>sum(v.slice(0,m))));if(!mode.cumulative&&window.length>6)window.shift();
     if(mode.name==="HEUR8"&&window.length>=3){
      const recent=window.slice(-3);alarm=cal.raw.some((p,j)=>p-mean(recent.map(v=>v[j]/m))>.17);
     }else if(mode.cumulative){
      if(window.length>=1)for(let j=0;j<4;j++)if(fisher(cal.counts[j],N,sum(window.map(v=>v[j])),m*window.length)<=cumThreshold)alarm=true;
     }else if(mode.name.startsWith("EXACT")){
      for(const w of windows)if(window.length>=w){
       const recent=window.slice(-w);
       for(let j=0;j<4;j++)if(fisher(cal.counts[j],N,sum(recent.map(v=>v[j])),m*w)<=threshold)alarm=true;
      }
     }
     if(alarm){alarms.push(t);reset=true;} if(mode.expiry&&t-cal.epoch>=mode.expiry)reset=true;
    }
    // Reserve all remaining sentinel samples. Common hard budget, actual usage varies.
    if(reset){const reserve=mode.m?4*mode.m*(T-1-t):0;
     if(spent+4*N+reserve<=cap){cal=calibrate(f,t);spent+=4*N;samples+=4*N;window=[];resets.push(t);}
     else blocked++;
    }
    check(spent<=cap&&cal.epoch<=t,"causal budget");
    const covered=contains(cal.box,f.truth[t]),tree=robust(f.c,cal.theta,f.b,H,cal.box,"INTERVAL"),e=evaluate(f.c,f.truth[t],tree,f.b);
    if(covered)check(e.capViolation<1e-10,"conditional enclosure");
    const row={family:f.i,split:f.split,mode:mode.name,t,samples,alarm,age:t-cal.epoch,covered:+covered,oracleLoss:oracle[t].loss,...e};
    epochRecords.push(row);for(const k in tot)tot[k]+=row[k];
   }
   const first=alarms.find(t=>t>=f.onset),drift=f.split!=="stable";
   records.push({family:f.i,split:f.split,onset:f.onset,mode:mode.name,...Object.fromEntries(Object.keys(tot).map(k=>[k,tot[k]/T])),auditSamples:spent,totalCost:(tot.loss+spent*auditUnit)/T,alarms:alarms.length,falseAlarms:alarms.filter(t=>!drift||t<f.onset).length,detected:drift&&mode.m?+(first!==undefined):null,delay:drift&&first!==undefined?first-f.onset:null,blocked,resets,alarmTimes:alarms});
  }
 }
 const summary=[];
 for(const split of ["stable","abrupt","gradual","upward"])for(const mode of modes){
  const rr=records.filter(x=>x.split===split&&x.mode===mode.name),get=k=>mean(rr.map(x=>x[k])),det=rr.filter(x=>x.delay!==null);
  summary.push({split,mode:mode.name,n:rr.length,...Object.fromEntries(["loss","unsafe","go","capViolation","abstain","covered","oracleLoss","auditSamples","totalCost","alarms","falseAlarms","blocked"].map(k=>[k,get(k)])),detectionRate:rr[0].detected===null?null:get("detected"),delayDetected:det.length?mean(det.map(x=>x.delay)):null,anyFalseAlarm:mean(rr.map(x=>+(x.falseAlarms>0)))});
 }
 return {status:"DEVELOPMENT_FRESHNESS_MONITORING",seed,T,H,N,alpha,tests,threshold,cumThreshold,rad,cap,auditUnit,checks,summary,records,epochCount:epochRecords.length,limits:["Two-sided Fisher conditional tests valid for independent same-probability Bernoulli samples under stationary null, Bonferroni across all potential windows/ref pairs; separate calibration and sentinel streams","False-alarm control is per family over 24 epochs; cumulative test uses one window per reference/end pair; not across families or indefinite time, not post-change false alarm control","Common budget ceiling not equal spend; periodic schedules fixed, no optimal audit allocation","Reference-labelled synthetic audits and fresh H2 deployment episodes; randomized onset, upward and downward drift, no structural change","Detected means at least one post-onset alarm, not verified cause; expiry resets not counted as alarms","No actual INTACT/TPUT or confirmation"]};

}
console.log(JSON.stringify(runFreshness(),null,2));
