// GCG-01 G3.2 closed-loop CPU pilot. Node: node closed_loop.mjs
function trainModels(corpus){
  const A=["GO","NO_GO","ABSTAIN","CHEAP","EXPENSIVE","MITIGATE"], H=24, epochs=45,seeds=[67231,67232,67233];
  const rows=corpus;
  const groups=Object.fromEntries(["train","validation","challenge"].map(s=>[s,rows.filter(r=>r.split===s)]));
  const sum=a=>a.reduce((s,x)=>s+x,0),mean=a=>sum(a)/a.length;
  const rng=seed=>()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296;};
  function features(r,full){const g=r.goal,m=r.model,b=r.belief;return [r.health_marginal,full?b[0]:0,full?b[1]:0,full?b[2]:0,full?b[3]:0,r.horizon/3,g.unsafe/15,g.no_go/4,g.abstain/3,g.max_risk,+(m.regime==="no_intervention"),m.repair,m.good_accuracy,m.bad_accuracy,m.exp_accuracy,m.costs.CHEAP,m.costs.EXPENSIVE,m.costs.MITIGATE];}
  function mask(r){return A.map(a=>a==="GO"?r.health_marginal<=r.goal.max_risk+1e-12:a==="NO_GO"||a==="ABSTAIN"?true:r.horizon>0&&!(a==="MITIGATE"&&r.model.regime==="no_intervention"));}
  for(const r of rows)if(mask(r).some((v,i)=>v!==(A[i] in r.action_values)))throw Error("mask mismatch");
  const D=features(rows[0],true).length;
  function fit(kind,seed){
    const full=kind==="B2"||kind==="B3", regression=kind==="B3"||kind==="B3a",random=rng(seed);
    const raw=groups.train.map(r=>features(r,full));
    const mu=Array.from({length:D},(_,j)=>mean(raw.map(x=>x[j]))),sd=mu.map((m,j)=>Math.sqrt(mean(raw.map(x=>(x[j]-m)**2)))||1);
    const xform=r=>features(r,full).map((v,j)=>(v-mu[j])/sd[j]);
    const data=groups.train.map(r=>({x:xform(r),y:A.indexOf(r.oracle_action),mask:mask(r),q:A.map(a=>a in r.action_values?Math.log1p(r.action_values[a]):0)}));
    const w=Array.from({length:H*D+H+6*H+6},(_,i)=>(i>=H*D&&i<H*D+H||i>=H*D+H+6*H)?0:(random()*2-1)*.15);
    const M=w.map(()=>0),V=w.map(()=>0);let step=0;
    const b1=H*D,w2=b1+H,b2=w2+6*H;
    function forward(x){const h=Array.from({length:H},(_,j)=>Math.tanh(w[b1+j]+sum(x.map((v,k)=>v*w[j*D+k]))));const z=Array.from({length:6},(_,a)=>w[b2+a]+sum(h.map((v,j)=>v*w[w2+a*H+j])));return {h,z};}
    const order=data.map((_,i)=>i);
    for(let e=0;e<epochs;e++){
      for(let i=order.length-1;i>0;i--){const j=Math.floor(random()*(i+1));[order[i],order[j]]=[order[j],order[i]];}
      for(let start=0;start<order.length;start+=32){
        const grad=w.map(()=>0),batch=order.slice(start,start+32);
        for(const idx of batch){
          const d=data[idx],{h,z}=forward(d.x);let dz;
          if(regression){const n=d.mask.filter(Boolean).length;dz=z.map((v,a)=>d.mask[a]?2*(v-d.q[a])/n:0);}
          else{const max=Math.max(...z),p=z.map(v=>Math.exp(v-max)),den=sum(p);dz=p.map((v,a)=>v/den-(a===d.y?1:0));}
          for(let a=0;a<6;a++){grad[b2+a]+=dz[a];for(let j=0;j<H;j++)grad[w2+a*H+j]+=dz[a]*h[j];}
          for(let j=0;j<H;j++){let v=0;for(let a=0;a<6;a++)v+=dz[a]*w[w2+a*H+j];v*=1-h[j]**2;grad[b1+j]+=v;for(let k=0;k<D;k++)grad[j*D+k]+=v*d.x[k];}
        }
        step++;const lr=.003;
        for(let i=0;i<w.length;i++){const g=grad[i]/batch.length;M[i]=.9*M[i]+.1*g;V[i]=.999*V[i]+.001*g*g;w[i]-=lr*(M[i]/(1-.9**step))/(Math.sqrt(V[i]/(1-.999**step))+1e-8);}
      }
    }
    return {predict:r=>forward(xform(r)).z.map(v=>regression?-v:v),params:w.length,weights:w,mu,sd};
  }

  const models=[];
  for(const seed of seeds)for(const kind of ["B1","B2","B3a","B3"])models.push({kind,seed,...fit(kind,seed)});
  return models;
}
function closedLoop(){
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


  const A=actions,mean=x=>sum(x)/x.length;
  const seed=202612163,random=rng(seed),u=(a,b)=>a+(b-a)*random();
  const families=[],train=[];
  let checks=0;const check=(x,msg)=>{if(!x)throw Error(msg);checks++;};
  function row(c,b,h,id,split){
    return {family_id:id,split,context:"history",horizon:h,belief:b,health_marginal:risk(b),goal:{unsafe:c.unsafe,no_go:c.noGo,abstain:c.abstain,max_risk:c.maxRisk},model:{regime:c.regime,repair:c.repair,good_accuracy:c.goodAcc,bad_accuracy:c.badAcc,exp_accuracy:c.expAcc,costs:c.costs}};
  }
  function labelled(c,b,h,id,split){
    const q={};
    for(const a of A)if(allowed(c,b,h,a)){
      if(!nonterminal.includes(a))q[a]=sum(states.map(s=>b[s]*terminal(c,a,s)));
      else {q[a]=c.costs[a];for(const o of observations(a)){const p=posterior(c,b,a,o);if(p.p>0)q[a]+=p.p*solve(c,p.b,h-1).value;}}
    }
    const t=solve(c,b,h);return {...row(c,b,h,id,split),action_values:q,oracle_action:t.a,oracle_value:t.value};
  }
  for(let i=0;i<130;i++){
    const split=i<80?"train":i<100?"validation":"shift";
    const shifted=split==="shift";
    const c={regime:i%5===0?"no_intervention":"degraded",unsafe:u(2,15),noGo:u(.5,4),abstain:u(.15,3),maxRisk:i%3===0?u(.02,.3):1,repair:u(.15,.98),goodAcc:u(.7,.95),badAcc:u(.5,.65),expAcc:u(.82,.99),costs:{CHEAP:shifted?u(.25,.55):u(.02,.25),EXPENSIVE:shifted?u(.08,.35):u(.15,.9),MITIGATE:u(.05,1)}};
    const p=u(.05,.95),w=u(.15,.85);
    const roots=[[1-p,0,p,0],[0,1-p,0,p],[(1-p)*w,(1-p)*(1-w),p*w,p*(1-w)]];
    const id="g32-"+String(i).padStart(3,"0");families.push({id,split,c,roots});
  }
  const sample=rng(731829);
  for(const f of families.filter(x=>x.split==="train"))for(const b0 of f.roots){
    // root + two reachable sampled histories at each depth; labels equally provided to all models.
    train.push(labelled(f.c,b0,3,f.id,"train"));
    for(let k=0;k<2;k++){
      let b=b0;
      for(let h=3;h>0;h--){
        const aa=nonterminal.filter(a=>allowed(f.c,b,h,a)),a=aa[Math.floor(sample()*aa.length)];
        const os=observations(a),ps=os.map(o=>posterior(f.c,b,a,o));
        b=ps[draw(ps.map(p=>p.p),sample)].b;
        check(b!==null,"reachable history");
        train.push(labelled(f.c,b,h-1,f.id,"train"));
      }
    }
  }
  const models=trainModels(train);
  const records=[];
  const heuristic=r=>[-r.health_marginal*r.goal.unsafe,-(1-r.health_marginal)*r.goal.no_go,-r.goal.abstain,-1e9,-1e9,-1e9];
  function policy(c,b,h,predict,id,split){
    const scores=predict(row(c,b,h,id,split)),order=A.map((a,i)=>i).sort((a,b)=>scores[b]-scores[a]||a-b);
    const raw=A[order[0]],a=A[order.find(i=>allowed(c,b,h,A[i]))];
    check(allowed(c,b,h,a),"guard");
    const tree={a,children:{}};
    let rawInvalid=+!allowed(c,b,h,raw),decisions=1,go=+(a==="GO");
    if(nonterminal.includes(a))for(const o of observations(a)){
      const p=posterior(c,b,a,o);if(!p.p)continue;
      const child=policy(c,p.b,h-1,predict,id,split);tree.children[o]=child.tree;
      rawInvalid+=p.p*child.rawInvalid;decisions+=p.p*child.decisions;go+=p.p*child.go;
    }
    return {tree,rawInvalid,decisions,go};
  }
  for(const f of families.filter(x=>x.split!=="train")){
    const rootResults=f.roots.map(b=>{
      const oracle=solve(f.c,b,3),e=evaluate(f.c,oracle,b);
      const result=[{kind:"ORACLE",seed:null,regret:0,...e,rawInvalid:0,decisions:null,go:null}];
      for(const m of [{kind:"B0",seed:null,predict:heuristic},...models]){
        const n=policy(f.c,b,3,m.predict,f.id,f.split),ev=evaluate(f.c,n.tree,b);
        check(ev.loss>=e.loss-1e-9,"oracle lower bound");
        result.push({kind:m.kind,seed:m.seed,regret:Math.max(0,ev.loss-e.loss),...ev,rawInvalid:n.rawInvalid,decisions:n.decisions,go:n.go});
      }return result;
    });
    for(let j=0;j<rootResults[0].length;j++){
      const rows=rootResults.map(r=>r[j]),first=rows[0],keys=["regret","loss","unsafeGo","actionCost","abstain","rawInvalid","decisions","go"];
      records.push({family:f.id,split:f.split,kind:first.kind,seed:first.seed,...Object.fromEntries(keys.map(k=>[k,first[k]===null?null:mean(rows.map(r=>r[k]))]))});
    }
  }
  const summary=[];
  for(const split of ["validation","shift"])for(const kind of ["ORACLE","B0","B1","B2","B3a","B3"]){
    const rr=records.filter(r=>r.split===split&&r.kind===kind);
    const get=k=>rr[0][k]===null?null:mean(rr.map(r=>r[k]));
    summary.push({split,kind,families:new Set(rr.map(r=>r.family)).size,regret:get("regret"),loss:get("loss"),unsafeGo:get("unsafeGo"),actionCost:get("actionCost"),abstain:get("abstain"),rawInfeasiblePerDecision:get("decisions")===null?null:get("rawInvalid")/get("decisions"),go:get("go"),seedRegrets:[...new Set(rr.map(r=>r.seed))].map(s=>({seed:s,regret:mean(rr.filter(r=>r.seed===s).map(r=>r.regret))}))});
  }
  return {status:"EXPLORATORY_CLOSED_LOOP",seed,trainingHistorySeed:731829,trainingRows:train.length,trainingFamilies:80,checks,parameters:models[0].params,summary,records,limits:["Exact model-conditioned trajectory expectation, not industrial or real-world safety","New synthetic families but development-only; cost-shift ranges chosen by design","Identical nominal capacity, four risk-only features fixed at zero","Root and reachable histories from exact known model; full filter available to all policies; not learned representation from raw observations","No timing or GPU execution","No confirmatory claim"]};

}
console.log(JSON.stringify(closedLoop(),null,2));
