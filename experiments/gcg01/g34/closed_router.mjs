// GCG-01 G3.4c5b closed-loop routing on fresh families. Node: node closed_router.mjs
function runClosedRoute(){

 const seed=202612176,rng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;},r=rng(seed),u=(a,b)=>a+(b-a)*r(),sum=x=>x.reduce((s,v)=>s+v,0),mean=x=>sum(x)/x.length,clip=(v,lo,hi)=>Math.max(lo,Math.min(hi,v));
 const A=["GO","NO_GO","ABSTAIN","CHEAP","EXPENSIVE","MITIGATE"],S=[0,1,2,3],non=A.slice(3),H=2,T=24,change=8,N=64,M=8,alpha=.05,limits=[[.5,.995],[.5,.995],[.5,.995],[.01,.99]],auditUnit=.0005;
 let checks=0;function check(x,m){if(!x)throw Error(m);checks++;}
 const families=[];
 for(let i=0;i<240;i++){
  const split=i<60?"stable":i<120?"abrupt":i<180?"gradual":"upward",initial=[u(.73,.96),u(.52,.78),u(.86,.99),u(.45,.95)],delta=initial.map(()=>u(.08,.30)),onset=5+Math.floor(u(0,10));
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



 const rad=Math.sqrt(Math.log(8*T/alpha)/(2*N)),penalty=5,refreshCost=4*N*auditUnit,monitorCost=4*16*auditUnit;
 const route=["KEEP","REFRESH","HOLD"],seeds=[97331,97332,97333];
 const calFrom=k=>({theta:k.map((v,j)=>clip((v+.5)/(N+1),...limits[j])),box:k.map((v,j)=>[clip(v/N-rad,...limits[j]),clip(v/N+rad,...limits[j])]),raw:k.map(v=>v/N)});
 const score=e=>e.loss+penalty*e.capViolation;
 const rows=[];
 for(const f of families){
   const split=f.i%60<36?"train":"development";
   let cal=calFrom(f.full[0]),epoch=0,history=[];
   for(let t=1;t<T;t++){
     const obs=f.sentinel[t].map(v=>sum(v.slice(0,16))/16);
     history.push(obs);if(history.length>3)history.shift();
     const recent=obs.map((_,j)=>mean(history.map(v=>v[j])));
     const diff=recent.map((v,j)=>v-cal.raw[j]),age=t-epoch;
     const keepTree=robust(f.c,cal.theta,f.b,H,cal.box,"INTERVAL");
     // Approximate classical one-epoch valuation: current recent reference mean as proxy for truth
     // and expected fresh audit mean. No actual fresh block or true coefficient in this comparator.
     const proxy=recent.map((v,j)=>clip(v,...limits[j]));
     const pc=calFrom(proxy.map(v=>v*N));
     const proxyTree=robust(f.c,pc.theta,f.b,H,pc.box,"INTERVAL");
     const pk=evaluate(f.c,proxy,keepTree,f.b),pr=evaluate(f.c,proxy,proxyTree,f.b);
     const classical=[score(pk),score(pr)+refreshCost,f.c.abstain];
     const x=[age/6,t/T,...f.b,...cal.theta,...obs,...recent,...diff,f.c.unsafe/18,f.c.noGo/4,f.c.abstain/2.4,f.c.cap,...Object.values(f.c.costs),+f.c.repairAvailable,keepTree.value,classical[0],classical[1]];
     // Evaluation and training targets only: potential reference block and true model.
     const fresh=calFrom(f.full[t]),freshTree=robust(f.c,fresh.theta,f.b,H,fresh.box,"INTERVAL");
     const keep=evaluate(f.c,f.truth[t],keepTree,f.b),ref=evaluate(f.c,f.truth[t],freshTree,f.b),hold=evaluate(f.c,f.truth[t],{a:"ABSTAIN",children:{},belief:f.b},f.b);
     const ys=[score(keep),score(ref)+refreshCost,score(hold)];
     rows.push({family:f.i,regime:f.split,split,t,age,x,classical,ys,metrics:[keep,ref,hold],oracle:Math.min(...ys),holdCost:f.c.abstain,maxdiff:Math.max(...diff.map(Math.abs))});
     // Behavior history is fixed periodic6, never altered by shadow choices.
     if(t%6===0){cal=fresh;epoch=t;history=[];}
   }
 }
 const train=rows.filter(x=>x.split==="train"),test=rows.filter(x=>x.split==="development"),D=train[0].x.length;
 const mu=Array.from({length:D},(_,j)=>mean(train.map(x=>x.x[j]))),sd=mu.map((m,j)=>Math.sqrt(mean(train.map(x=>(x.x[j]-m)**2)))||1);
 const norm=x=>x.map((v,j)=>(v-mu[j])/sd[j]);
 const data=train.map(r=>({x:norm(r.x),y:r.ys.slice(0,2)}));
 function fit(kind,seed){
   const r=rng(seed),W=16,dim=kind==="LINEAR"?D:W,offset=kind==="LINEAR"?0:W*(D+1),len=offset+2*(dim+1),w=Array.from({length:len},()=>.06*(2*r()-1)),mom=w.map(()=>0),v=w.map(()=>0);
   function forward(x){const z=kind==="LINEAR"?x:Array.from({length:W},(_,j)=>Math.tanh(w[j*(D+1)+D]+sum(x.map((a,k)=>a*w[j*(D+1)+k]))));return {z,y:[0,1].map(j=>w[offset+j*(dim+1)+dim]+sum(z.map((a,k)=>a*w[offset+j*(dim+1)+k])))};}
   for(let t=1;t<=2400;t++){const g=w.map(()=>0);
    for(let b=0;b<48;b++){const d=data[Math.floor(r()*data.length)],{z,y}=forward(d.x),dy=y.map((a,j)=>a-d.y[j]);
     for(let j=0;j<2;j++){g[offset+j*(dim+1)+dim]+=dy[j];for(let k=0;k<dim;k++)g[offset+j*(dim+1)+k]+=dy[j]*z[k];}
     if(kind!=="LINEAR")for(let j=0;j<W;j++){const dz=(1-z[j]*z[j])*sum(dy.map((a,k)=>a*w[offset+k*(dim+1)+j]));g[j*(D+1)+D]+=dz;for(let k=0;k<D;k++)g[j*(D+1)+k]+=dz*d.x[k];}
    }
    for(let j=0;j<len;j++){const a=g[j]/48;mom[j]=.9*mom[j]+.1*a;v[j]=.999*v[j]+.001*a*a;w[j]-=.002*(mom[j]/(1-.9**t))/(Math.sqrt(v[j]/(1-.999**t))+1e-8);}
   }
   return {kind,seed,parameters:len,predict:x=>forward(norm(x)).y};
 }
 const models=seeds.flatMap(seed=>["LINEAR","NEURAL"].map(kind=>fit(kind,seed)));
 const argmin=x=>x.reduce((j,v,i)=>v<x[j]-1e-12?i:j,0);

 const newSeed=202612177,rr=rng(newSeed),uu=(a,b)=>a+(b-a)*rr(),cap=4096, freshFamilies=[];
 for(let i=0;i<120;i++){
  const split=i<30?"stable":i<60?"abrupt":i<90?"gradual":"upward",initial=[uu(.73,.96),uu(.52,.78),uu(.86,.99),uu(.45,.95)],delta=initial.map(()=>uu(.08,.30)),onset=5+Math.floor(uu(0,10));
  const truth=Array.from({length:T},(_,t)=>initial.map((p,j)=>clip(p+(split==="upward"?1:-1)*delta[j]*(split==="stable"?0:split==="gradual"?clip((t-onset+1)/10,0,1):+(t>=onset)),...limits[j])));
  const p=uu(.06,.94),w=uu(.12,.88),b=[(1-p)*w,(1-p)*(1-w),p*w,p*(1-w)];
  const c={unsafe:uu(5,18),noGo:uu(.7,4),abstain:uu(.3,2.4),cap:i%3===0?uu(.03,.25):uu(.25,.65),costs:{CHEAP:uu(.025,.25),EXPENSIVE:uu(.15,.65),MITIGATE:uu(.07,.55)},repairAvailable:i%7!==0};
  const counts=(theta,n)=>theta.map(q=>{let k=0;for(let j=0;j<n;j++)k+=+(rr()<q);return k;});
  freshFamilies.push({i,split,onset,truth,b,c,full:truth.map(q=>counts(q,N)),sentinel:truth.map(q=>q.map(p=>Array.from({length:16},()=>+(rr()<p))))});
 }
 const strategies=[{kind:"FROZEN"},{kind:"PERIODIC6",period:6},{kind:"PERIODIC2",period:2},{kind:"HEURISTIC",monitor:true},{kind:"ANALYTIC",monitor:true},{kind:"AMORTIZED",monitor:true},...models.map(m=>({...m,monitor:true})),...models.map(m=>({...m,kind:m.kind+"_EXP6",monitor:true,expiry:6}))];
 const records=[];
 const contains=(box,p)=>p.every((v,j)=>v>=box[j][0]-1e-12&&v<=box[j][1]+1e-12);
 for(const f of freshFamilies)for(const m of strategies){
  let cal=calFrom(f.full[0]),epoch=0,history=[],spent=4*N,refresh=0,hold=0,blocked=0,ood=0,tot={loss:0,capViolation:0,unsafe:0,go:0,abstain:0,covered:0};
  for(let t=0;t<T;t++){
   let a=0,keepTree=robust(f.c,cal.theta,f.b,H,cal.box,"INTERVAL"),age=t-epoch;
   if(t>0&&m.period&&t%m.period===0)a=1;
   if(t>0&&m.monitor){
    spent+=4*16;
    const obs=f.sentinel[t].map(v=>sum(v)/16);history.push(obs);if(history.length>3)history.shift();
    const recent=obs.map((_,j)=>mean(history.map(v=>v[j]))),diff=recent.map((v,j)=>v-cal.raw[j]);
    const proxy=recent.map((v,j)=>clip(v,...limits[j])),pc=calFrom(proxy.map(v=>v*N)),proxyTree=robust(f.c,pc.theta,f.b,H,pc.box,"INTERVAL");
    const pk=evaluate(f.c,proxy,keepTree,f.b),pr=evaluate(f.c,proxy,proxyTree,f.b),classical=[score(pk),score(pr)+refreshCost,f.c.abstain];
    const x=[age/6,t/T,...f.b,...cal.theta,...obs,...recent,...diff,f.c.unsafe/18,f.c.noGo/4,f.c.abstain/2.4,f.c.cap,...Object.values(f.c.costs),+f.c.repairAvailable,keepTree.value,classical[0],classical[1]];
    if(age>6)ood++;
    if(m.kind==="HEURISTIC")a=age>=6||Math.max(...diff.map(Math.abs))>.17?1:0;
    else if(m.kind==="ANALYTIC")a=argmin(classical);
    else if(m.kind==="AMORTIZED"){
      // Receding-horizon proxy, assumes same current model/goal for next <=6 periods.
      const k=Math.min(6,T-t);a=argmin([score(pk)*k,score(pr)*k+refreshCost,f.c.abstain*k]);
    }else a=argmin([...m.predict(x),f.c.abstain]);
    if(m.expiry&&age>=m.expiry)a=1;
   }
   if(a===1){
    const reserve=m.monitor?4*16*(T-1-t):0;
    if(spent+4*N+reserve<=cap){cal=calFrom(f.full[t]);epoch=t;history=[];spent+=4*N;refresh++;keepTree=robust(f.c,cal.theta,f.b,H,cal.box,"INTERVAL");}
    else{blocked++;a=2;}
   }
   if(a===2)hold++;
   const covered=contains(cal.box,f.truth[t]),tree=a===2?{a:"ABSTAIN",children:{},belief:f.b}:keepTree,e=evaluate(f.c,f.truth[t],tree,f.b);
   check(spent<=cap&&epoch<=t,"causal budget");if(covered)check(e.capViolation<1e-10,"conditional enclosure");
   for(const k of Object.keys(tot))tot[k]+=k==="covered"?+covered:e[k];
  }
  records.push({family:f.i,regime:f.split,kind:m.kind,seed:m.seed??null,...Object.fromEntries(Object.keys(tot).map(k=>[k,tot[k]/T])),auditSamples:spent,refresh,hold:hold/T,blocked,ood:ood/(T-1),cost:(tot.loss+penalty*tot.capViolation+spent*auditUnit)/T});
 }
 const kinds=[...new Set(strategies.map(x=>x.kind))],summary=[];
 for(const regime of ["all","stable","abrupt","gradual","upward"])for(const kind of kinds){
  const rs=records.filter(x=>(regime==="all"||x.regime===regime)&&x.kind===kind),get=k=>mean(rs.map(x=>x[k]));
  summary.push({regime,kind,families:new Set(rs.map(x=>x.family)).size,...Object.fromEntries(["cost","loss","capViolation","unsafe","go","abstain","covered","auditSamples","refresh","hold","blocked","ood"].map(k=>[k,get(k)]))});
 }
 return {status:"DEVELOPMENT_CLOSED_LOOP_ROUTING",trainingSeed:seed,newSeed,seeds,checks,trainingRows:train.length,evaluationFamilies:freshFamilies.length,periods:T,cap,penalty,auditUnit,summary,records,limits:["Same deterministic training code and seeds as shadow; weights retrained, not loaded from a persisted checkpoint","New test families from distinct seed, still synthetic and inspected development only","Closed-loop audit decisions alter later calibration and buffer; fresh independent deployment episode each epoch, HOLD terminal for that epoch only","Training histories age<=6; closed-loop age>6 extrapolation recorded, expiry forces refresh or HOLD if budget insufficient","All audit costs charged, learned/analytic monitor each epoch, periodic/frozen do not; compute/training costs excluded","AMORTIZED classical proxy assumes stationarity for up to six periods, not optimal sequential VOI","Penalty 5 not hard risk guarantee; conditional interval guard only, no true-model access in policies","No actual TPUT/INTACT integration or confirmation"]};

}
console.log(JSON.stringify(runClosedRoute(),null,2));
