// GCG-01 G3.4b memoized recursive branch and bound. Node: node optimized_search.mjs
function runG34b(){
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
    const acc=a==="EXPENSIVE"?(c.expAcc??.95):c.regime==="clean"?(c.goodAcc??.85):degraded(t)?(c.badAcc??.5):(c.goodAcc??.85);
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



  const A=actions,mean=x=>sum(x)/x.length,random=rng(202612168),u=(a,b)=>a+(b-a)*random();
  const seedList=[93331,93332,93333],families=[],train=[],Z=6,epochs=45,probeEpochs=45;
  let checks=0;const check=(x,m)=>{if(!x)throw Error(m);checks++;};
  function context(c,h){return [h/3,c.unsafe/15,c.noGo/4,c.abstain/3,c.maxRisk,+(c.regime==="no_intervention"),c.repair,c.goodAcc,c.badAcc,c.expAcc,c.costs.CHEAP,c.costs.EXPENSIVE,c.costs.MITIGATE];}
  function input(c,r,h,hist){
    const x=[r.p,...[0,1,2].map(i=>+(i===r.type)),r.type===2?r.w:0,...context(c,h)];
    for(let i=0;i<3;i++){const e=hist[i];x.push(...nonterminal.map(a=>+(e?.a===a)),...["positive","negative","none"].map(o=>+(e?.o===o)));}
    return x;
  }
  function targets(c,b,h){
    const mask=A.map(a=>allowed(c,b,h,a)),q=A.map((a,i)=>{
      if(!mask[i])return 0;if(!nonterminal.includes(a))return sum(states.map(s=>b[s]*terminal(c,a,s)));
      let v=c.costs[a];for(const o of observations(a)){const post=posterior(c,b,a,o);if(post.p>0)v+=post.p*solve(c,post.b,h-1).value;}return v;
    });
    let best=-1;for(let i=0;i<A.length;i++)if(mask[i]&&(best===-1||q[i]<q[best]-1e-12))best=i;
    check(Math.abs(q[best]-solve(c,b,h).value)<1e-9,"Q consistency");
    // Interventional observation predictions at a fixed two-step predictive horizon, independent of remaining decision budget.
    // These are exact teacher probabilities, not sampled future targets or JEPA latent predictions.
    const probes=[["CHEAP"],["EXPENSIVE"],["CHEAP","CHEAP"],["CHEAP","EXPENSIVE"],["EXPENSIVE","CHEAP"],["EXPENSIVE","EXPENSIVE"],["MITIGATE","CHEAP"],["MITIGATE","EXPENSIVE"]];
    const pred=probes.map(seq=>{let bb=b,prob=1;for(const act of seq){const o=act==="MITIGATE"?"none":"positive",p=posterior(c,bb,act,o);prob*=p.p;bb=p.b;if(!bb)break;}return prob;});
    const pm=probes.map(seq=>!seq.includes("MITIGATE")||c.regime!=="no_intervention");
    return {mask,q:q.map(Math.log1p),best,pred,pm};
  }
  for(let i=0;i<135;i++){
    const split=i<85?"train":i<110?"validation":"shift",shift=split==="shift";
    const c={regime:i%5===0?"no_intervention":"degraded",unsafe:u(2,15),noGo:u(.5,4),abstain:u(.15,3),maxRisk:i%3===0?u(.02,.3):1,repair:u(.15,.98),goodAcc:u(.7,.95),badAcc:u(.5,.65),expAcc:u(.82,.99),costs:{CHEAP:shift?u(.25,.55):u(.02,.25),EXPENSIVE:shift?u(.08,.35):u(.15,.9),MITIGATE:u(.05,1)}};
    const p=u(.05,.95),w=u(.15,.85);
    const roots=[{type:0,p,w,b:[1-p,0,p,0]},{type:1,p,w,b:[0,1-p,0,p]},{type:2,p,w,b:[(1-p)*w,(1-p)*(1-w),p*w,p*(1-w)]}];
    families.push({id:"g34b-"+i,split,c,roots});
  }
  const sample=rng(933300);
  for(const f of families.filter(f=>f.split==="train"))for(const root of f.roots){
    function add(b,h,hist){const t=targets(f.c,b,h);train.push({x:input(f.c,root,h,hist),ctx:context(f.c,h),...t});}
    add(root.b,3,[]);
    for(let k=0;k<2;k++){
      let b=root.b,hist=[];
      for(let h=3;h>0;h--){const aa=nonterminal.filter(a=>allowed(f.c,b,h,a)),a=aa[Math.floor(sample()*aa.length)],os=observations(a),ps=os.map(o=>posterior(f.c,b,a,o)),idx=draw(ps.map(p=>p.p),sample);
        b=ps[idx].b;hist=[...hist,{a,o:os[idx]}];check(b!==null,"history reachable");add(b,h-1,hist);}
    }
  }
  const D=train[0].x.length,C=train[0].ctx.length,O=20;
  const mu=Array.from({length:D},(_,j)=>mean(train.map(d=>d.x[j]))),sd=mu.map((m,j)=>Math.sqrt(mean(train.map(d=>(d.x[j]-m)**2)))||1);
  const normalize=x=>x.map((v,j)=>(v-mu[j])/sd[j]);
  train.forEach(d=>d.x=normalize(d.x));
  function adam(w){const m=w.map(()=>0),v=w.map(()=>0);let t=0;return (g,n)=>{t++;for(let j=0;j<w.length;j++){let x=g[j]/n;m[j]=.9*m[j]+.1*x;v[j]=.999*v[j]+.001*x*x;w[j]-=.003*(m[j]/(1-.9**t))/(Math.sqrt(v[j]/(1-.999**t))+1e-8);}};}
  function shuffle(order,r){for(let i=order.length-1;i>0;i--){let j=Math.floor(r()*(i+1));[order[i],order[j]]=[order[j],order[i]];}}
  function fit(kind,seed){
    const r=rng(seed),enc=Array.from({length:Z*(D+1)},()=>.2*(2*r()-1)),head=Array.from({length:O*(Z+C+1)},()=>.2*(2*r()-1));
    const encOpt=adam(enc),headOpt=adam(head),order=train.map((_,i)=>i);
    const embed=x=>Array.from({length:Z},(_,j)=>{let v=enc[j*(D+1)+D];for(let k=0;k<D;k++)v+=enc[j*(D+1)+k]*x[k];return Math.tanh(v);});
    function linear(w,x,n){const stride=x.length+1;return Array.from({length:n},(_,a)=>{let v=w[a*stride+x.length];for(let j=0;j<x.length;j++)v+=w[a*stride+j]*x[j];return v;});}
    if(kind!=="R0")for(let e=0;e<epochs;e++){
      shuffle(order,r);
      for(let start=0;start<order.length;start+=48){
        const batch=order.slice(start,start+48),ge=enc.map(()=>0),gh=head.map(()=>0);
        for(const i of batch){
          const d=train[i],z=embed(d.x),xx=[...z,...d.ctx],out=linear(head,xx,O),dy=out.map(()=>0);
          const predict=kind==="R1"||kind==="R3",imitate=kind==="R2",value=kind==="R3"||kind==="R4";
          if(predict){const n=d.pm.filter(Boolean).length;for(let j=0;j<8;j++)if(d.pm[j])dy[j]=2*(out[j]-d.pred[j])/n;}
          if(imitate){const m=Math.max(...out.slice(8,14)),exp=out.slice(8,14).map(v=>Math.exp(v-m)),den=sum(exp);for(let j=0;j<6;j++)dy[8+j]=exp[j]/den-+(j===d.best);}
          if(value){const n=d.mask.filter(Boolean).length;for(let j=0;j<6;j++)if(d.mask[j])dy[14+j]=2*(out[14+j]-d.q[j])/n;}
          if(kind==="R3")for(let j=0;j<dy.length;j++)dy[j]*=.5;
          for(let a=0;a<O;a++){for(let j=0;j<xx.length;j++)gh[a*(xx.length+1)+j]+=dy[a]*xx[j];gh[a*(xx.length+1)+xx.length]+=dy[a];}
          for(let j=0;j<Z;j++){let dz=0;for(let a=0;a<O;a++)dz+=dy[a]*head[a*(xx.length+1)+j];dz*=1-z[j]*z[j];for(let k=0;k<D;k++)ge[j*(D+1)+k]+=dz*d.x[k];ge[j*(D+1)+D]+=dz;}
        }
        encOpt(ge,batch.length);headOpt(gh,batch.length);
      }
    }
    // Same new linear Q decoder, frozen encoder. Identical label budget and decoder initialization.
    const pr=rng(seed+500),probe=Array.from({length:6*(Z+C+1)},()=>.1*(2*pr()-1)),opt=adam(probe);
    const data=train.map(d=>({...d,xx:[...embed(d.x),...d.ctx]}));
    for(let e=0;e<probeEpochs;e++){
      shuffle(order,pr);
      for(let start=0;start<order.length;start+=48){const batch=order.slice(start,start+48),g=probe.map(()=>0);
        for(const i of batch){const d=data[i],o=linear(probe,d.xx,6),n=d.mask.filter(Boolean).length;
          for(let a=0;a<6;a++)if(d.mask[a]){const v=2*(o[a]-d.q[a])/n;for(let j=0;j<d.xx.length;j++)g[a*(d.xx.length+1)+j]+=v*d.xx[j];g[a*(d.xx.length+1)+d.xx.length]+=v;}}
        opt(g,batch.length);
      }
    }
    return {kind,seed,predict:(c,root,h,hist)=>linear(probe,[...embed(normalize(input(c,root,h,hist))),...context(c,h)],6).map(v=>-v),encode:(c,root,h,hist)=>embed(normalize(input(c,root,h,hist))),enc,probe};
  }


  const models=seedList.map(seed=>fit("R3",seed));
  const modes=["MEMO_FULL","MEMO_BOUND","MEMO_LEARNED"];
  // Same exact memo keys, transitions, terminal incumbent and recursion in both pruning modes.
  // Learned ordering only at the root; descendants always use cached immediate-cost ordering.
  function plan(c,b,h,m,root,mode){
    const memo=new Map(),work={q:0,updates:0,cacheHits:0,nodes:0,pruned:0,proposals:0,terminal:0};
    function rec(b,h,isRoot){
      const key=h+"|"+b.join(",");
      if(memo.has(key)){work.cacheHits++;return memo.get(key);}
      work.nodes++;
      const valid=A.filter(a=>allowed(c,b,h,a)),term=valid.filter(a=>!nonterminal.includes(a)),nt=valid.filter(a=>nonterminal.includes(a));
      const vals=new Map();
      for(const a of term){work.q++;work.terminal++;vals.set(a,sum(states.map(s=>b[s]*terminal(c,a,s))));}
      let incumbent=Math.min(...vals.values());
      let order=[...nt];
      if(mode!=="MEMO_FULL"){
        order.sort((a,b)=>c.costs[a]-c.costs[b]||A.indexOf(a)-A.indexOf(b));
        if(isRoot&&mode==="MEMO_LEARNED"&&order.filter(a=>c.costs[a]<=incumbent+1e-12).length>1){
          const scores=m.predict(c,root,h,[]);work.proposals++;
          order.sort((a,b)=>scores[A.indexOf(b)]-scores[A.indexOf(a)]||A.indexOf(a)-A.indexOf(b));
        }
      }
      for(const a of order){
        if(mode!=="MEMO_FULL"&&c.costs[a]>incumbent+1e-12){work.pruned++;continue;}
        work.q++;
        let v=c.costs[a];
        for(const o of observations(a)){work.updates++;const p=posterior(c,b,a,o);if(p.p>0)v+=p.p*rec(p.b,h-1,false).v;}
        vals.set(a,v);incumbent=Math.min(incumbent,v);
      }
      let v=Infinity,a=null;for(const k of A)if(vals.has(k)&&vals.get(k)<v-1e-12){v=vals.get(k);a=k;}
      const result={a,v};memo.set(key,result);return result;
    }
    const result=rec(b,h,true);return {...result,...work};
  }
  const cases=[];
  for(const f of families.filter(f=>f.split!=="train"))for(const root of f.roots)for(const m of models)for(const h of [1,3,5])cases.push({family:f.id,split:f.split,c:f.c,root,m,h});
  const records=[];
  // Cross-check original uncached oracle on every root once per family/context/horizon up to H=3.
  const oracleCache=new Map();
  for(const t of cases){
    const rr=modes.map(mode=>({mode,...plan(t.c,t.root.b,t.h,t.m,t.root,mode)}));
    for(const x of rr)check(x.a===rr[0].a&&Math.abs(x.v-rr[0].v)<1e-9,"optimized planner equivalence");
    if(t.h<=3){
      const key=t.family+"|"+t.root.type+"|"+t.h;
      if(!oracleCache.has(key))oracleCache.set(key,solve(t.c,t.root.b,t.h));
      const oracle=oracleCache.get(key);check(oracle.a===rr[0].a&&Math.abs(oracle.value-rr[0].v)<1e-9,"uncached oracle agreement");
    }
    for(const x of rr)records.push({family:t.family,split:t.split,context:t.root.type,seed:t.m.seed,h:t.h,...x});
  }
  // Aggregate wall-clock over whole fixed batches, no per-call sub-ms claims.
  // Interleave orders across six rounds; no training, data generation, oracle checks or serialization timed.
  // Includes fresh memo allocation, admissibility, sorting, feature/NN inference and all planning recursion.
  // Does not include executed observation filtering because this is single root planning, not rollout.
  let checksum=0;const timings=[];
  for(const h of [1,3,5]){
    const batch=cases.filter(t=>t.h===h);
    for(const mode of modes)for(const t of batch.slice(0,30))checksum+=plan(t.c,t.root.b,t.h,t.m,t.root,mode).v;
    for(let round=0;round<6;round++)for(let j=0;j<modes.length;j++){
      const mode=modes[(j+round)%modes.length],start=Date.now();
      for(const t of batch)checksum+=plan(t.c,t.root.b,t.h,t.m,t.root,mode).v;
      const elapsed=Date.now()-start;
      timings.push({h,round,mode,calls:batch.length,elapsedMs:elapsed});
    }
  }
  const summary=[];
  for(const split of ["validation","shift"])for(const h of [1,3,5])for(const mode of modes){
    const rr=records.filter(r=>r.split===split&&r.h===h&&r.mode===mode),get=k=>mean(rr.map(r=>r[k]));
    summary.push({split,h,mode,n:rr.length,...Object.fromEntries(["q","updates","cacheHits","nodes","pruned","proposals","terminal"].map(k=>[k,get(k)]))});
  }
  const timingSummary=[];
  for(const h of [1,3,5])for(const mode of modes){
    const rr=timings.filter(r=>r.h===h&&r.mode===mode),vals=rr.map(r=>r.elapsedMs).sort((a,b)=>a-b);
    timingSummary.push({h,mode,callsPerRound:rr[0].calls,elapsedMs:vals,medianBatchMs:(vals[2]+vals[3])/2,meanMsPerCall:mean(vals)/rr[0].calls});
  }
  return {status:"DEVELOPMENT_OPTIMIZED_ROOT_SEARCH",seed:202612168,seeds:seedList,trainingRows:train.length,cases:cases.length,checks,uncachedOracleCases:oracleCache.size,summary,timingSummary,timings,checksum,records,limits:["Timing from execution harness V8, Date.now millisecond clock; hardware/load/runtime version unpinned; no production speed claims","H=5 root goal horizon extrapolation outside training H<=3, only empty history; no sequential policy scaling or action-space expansion","Learned root ordering only, no typed inverse integration","Exact model and same finite-horizon loss; no real-world safety or model misspecification","Memo keys exact floating representation, no approximate merging","No independent CI or confirmation"]};

}
console.log(JSON.stringify(runG34b(),null,2));
