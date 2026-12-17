// GCG-01 G3.4c3 model misspecification pilot. Node: node misspecification.mjs
function runMisspec(){
 const seed=202612171, rng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;},r=rng(seed),u=(a,b)=>a+(b-a)*r(),sum=x=>x.reduce((s,v)=>s+v,0),mean=x=>sum(x)/x.length,clip=(v,lo,hi)=>Math.max(lo,Math.min(hi,v)),sig=x=>1/(1+Math.exp(-x));
 const A=["GO","NO_GO","ABSTAIN","CHEAP","EXPENSIVE","MITIGATE"],S=[0,1,2,3],non=A.slice(3),P=["good","bad","exp","repair"],budgets=[8,32],seeds=[96331,96332,96333],H=3;
 let checks=0;function check(x,m){if(!x)throw Error(m);checks++;}
 const limits=[[.5,.995],[.5,.995],[.5,.995],[.01,.99]];
 const families=[];
 const count=(p,n)=>{let k=0;for(let i=0;i<n;i++)k+=+(r()<p);return k;};
 for(let i=0;i<240;i++){
  const split=i<140?"train":i<190?"validation":"shift",sh=split==="shift";
  const nominal=[u(.73,.96),u(.52,.78),u(.86,.99),u(.45,.95)];
  const truth=nominal.map((p,j)=>clip(p+(sh?u(-.28,-.04):u(-.12,.12)),...limits[j]));
  const p=u(.06,.94),w=u(.12,.88),b=[(1-p)*w,(1-p)*(1-w),p*w,p*(1-w)];
  const c={unsafe:u(5,18),noGo:u(.7,4),abstain:u(.3,2.4),cap:i%3===0?u(.03,.25):u(.25,.65),costs:{CHEAP:u(.025,.25),EXPENSIVE:u(.15,.65),MITIGATE:u(.07,.55)},repairAvailable:i%7!==0};
  const support=budgets.map(n=>truth.map(q=>count(q,n))),query=split==="train"?truth.map(q=>count(q,64)):null;
  families.push({i,split,nominal,truth,b,c,support,query});
 }
 // Calibration observations are Bernoulli audit successes from controlled reference-labelled fixtures.
 // No true parameters or sampled hidden deployment states enter estimator features.
 function feature(f,j,n){const k=f.support[budgets.indexOf(n)][j];return [f.nominal[j],k/n,Math.log2(n)/5,...P.map((_,l)=>+(l===j))];}
 const rows=[];
 for(const f of families.filter(x=>x.split==="train"))for(const n of budgets)for(let j=0;j<4;j++)rows.push({x:feature(f,j,n),y:f.query[j]/64});
 const D=rows[0].x.length,mu=Array.from({length:D},(_,j)=>mean(rows.map(x=>x.x[j]))),sd=mu.map((m,j)=>Math.sqrt(mean(rows.map(x=>(x.x[j]-m)**2)))||1),norm=x=>x.map((v,j)=>(v-mu[j])/sd[j]);
 const train=rows.map(d=>({x:norm(d.x),y:d.y}));
 function fit(kind,seed){
  const rr=rng(seed),width=12,N=kind==="LINEAR"?D+1:width*(D+1)+width+1,w=Array.from({length:N},()=>.15*(2*rr()-1)),m=w.map(()=>0),v=w.map(()=>0),offset=width*(D+1);
  function forward(x){if(kind==="LINEAR")return {y:sig(w[D]+sum(x.map((v,j)=>v*w[j])))};const z=Array.from({length:width},(_,j)=>Math.tanh(w[j*(D+1)+D]+sum(x.map((v,k)=>v*w[j*(D+1)+k]))));return {z,y:sig(w[N-1]+sum(z.map((v,j)=>v*w[offset+j])))};}
  const batch=48,steps=1800;
  for(let t=1;t<=steps;t++){
   const g=w.map(()=>0);
   for(let k=0;k<batch;k++){const a=train[Math.floor(rr()*train.length)],{z,y}=forward(a.x),dy=y-a.y;
    if(kind==="LINEAR"){g[D]+=dy;for(let j=0;j<D;j++)g[j]+=dy*a.x[j];}
    else{g[N-1]+=dy;for(let j=0;j<width;j++){g[offset+j]+=dy*z[j];const dz=dy*w[offset+j]*(1-z[j]*z[j]);for(let l=0;l<D;l++)g[j*(D+1)+l]+=dz*a.x[l];g[j*(D+1)+D]+=dz;}}}
   for(let j=0;j<N;j++){const gg=g[j]/batch;m[j]=.9*m[j]+.1*gg;v[j]=.999*v[j]+.001*gg*gg;w[j]-=.003*(m[j]/(1-.9**t))/(Math.sqrt(v[j]/(1-.999**t))+1e-8);}
  }
  return {kind,seed,params:N,predict:x=>forward(norm(x)).y};
 }
 const models=seeds.flatMap(s=>["LINEAR","NEURAL"].map(k=>fit(k,s)));
 // Empirical Bayes prior strength selected from train-only independent audit-query log loss.
 const strengths=[0,2,4,8,16,32,64];
 function beta(f,j,n,strength){const k=f.support[budgets.indexOf(n)][j];return clip((k+strength*f.nominal[j]+.5)/(n+strength+1),...limits[j]);}
 const betaStrength={};
 for(const n of budgets)for(let j=0;j<4;j++){
  const scores=strengths.map(strength=>({strength,loss:mean(families.filter(f=>f.split==="train").map(f=>{const p=beta(f,j,n,strength),y=f.query[j]/64;return -y*Math.log(p)-(1-y)*Math.log1p(-p);}))}));
  betaStrength[n+"|"+j]=scores.sort((a,b)=>a.loss-b.loss)[0].strength;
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
 const records=[];
 for(const f of families.filter(f=>f.split!=="train"))for(const n of budgets){
  const oracle=planner(f.c,f.truth,f.b,H),oe=evaluate(f.c,f.truth,oracle,f.b);check(Math.abs(oe.loss-oracle.value)<1e-9&&oe.capViolation<1e-10,"true oracle evaluation");
  const methods=[{kind:"ORACLE",theta:f.truth},{kind:"NOMINAL",theta:f.nominal},{kind:"BETA",theta:P.map((_,j)=>beta(f,j,n,betaStrength[n+"|"+j]))}];
  for(const model of models)methods.push({kind:model.kind,seed:model.seed,theta:P.map((_,j)=>clip(model.predict(feature(f,j,n)),...limits[j]))});
  // Fixed margin guard only: no statistical certificate or truth information.
  for(const kind of ["BETA","NEURAL"])for(const m of methods.filter(x=>x.kind===kind))methods.push({...m,kind:kind+"_MARGIN",margin:.08});
  for(const m of methods){const tree=planner(f.c,m.theta,f.b,H,m.margin||0),e=evaluate(f.c,f.truth,tree,f.b);records.push({family:f.i,split:f.split,n,kind:m.kind,seed:m.seed??null,...e,excessLoss:e.loss-oe.loss,parameterMSE:mean(m.theta.map((v,j)=>(v-f.truth[j])**2))});}
 }
 const summary=[];
 for(const split of ["validation","shift"])for(const n of budgets)for(const kind of ["ORACLE","NOMINAL","BETA","LINEAR","NEURAL","BETA_MARGIN","NEURAL_MARGIN"]){
  const rr=records.filter(x=>x.split===split&&x.n===n&&x.kind===kind),get=k=>mean(rr.map(x=>x[k]));
  summary.push({split,n,kind,families:new Set(rr.map(x=>x.family)).size,loss:get("loss"),excessLoss:get("excessLoss"),unsafe:get("unsafe"),go:get("go"),unsafeGivenGo:get("go")?get("unsafe")/get("go"):null,capViolation:get("capViolation"),abstain:get("abstain"),brier:get("brier")/get("nodes"),beliefRMSE:Math.sqrt(get("beliefError")/get("nodes")),parameterRMSE:Math.sqrt(get("parameterMSE")),seedLosses:[...new Set(rr.map(x=>x.seed))].map(seed=>mean(rr.filter(x=>x.seed===seed).map(x=>x.loss)))});
 }
 return {status:"DEVELOPMENT_MODEL_MISSPECIFICATION",seed,seeds,checks,trainingRows:rows.length,betaStrength,modelParams:models.map(m=>({kind:m.kind,seed:m.seed,params:m.params})),summary,records,limits:["Reference-labelled controlled audit fixtures, not unsupervised observation learning; all estimators share calibration counts, learned models and beta selection share training audit outcomes","Known prior, true costs and model structure; only accuracy and repair coefficients misspecified","Systematic downward shift applied jointly, no post-calibration drift","True-state masses used only for evaluation and privileged oracle","Fixed margin not robust certificate; true cap violations evaluated separately; signed excess loss can be negative for violating policies","No actual INTACT, learned latent encoder, or real-world data; no confirmation"]};
}
console.log(JSON.stringify(runMisspec(),null,2));
