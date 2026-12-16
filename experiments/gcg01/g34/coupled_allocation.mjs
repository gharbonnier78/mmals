// GCG-01 G3.4c.5f.1b. Node: node coupled_allocation.mjs
function run(){
 const seed=202612182,cap=30000;let s=seed,r=()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return s/4294967296},u=(a,b)=>a+(b-a)*r(),mean=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:null,checks=0;
 function check(c,m){if(!c)throw Error(m);checks++}
 const cases=[[8,2],[16,4],[32,8],[48,12],[16,8]],modes=["EXACT","RANK","GREEDY","PAIR","BEAM8"],records=[];
 function family(N,B,type,id){
  const nodes=Array.from({length:N},()=>{const p=u(.06,.55),w=u(.015,.07),e=u(.80,.98),ew=u(.015,.05);return{p,hi:Math.min(.95,p+w),e,loE:e-ew,c:u(.03,.16),insideP:p+w*r(),insideE:e-ew*r(),outsideP:Math.min(.98,p+w+u(.04,.12)),outsideE:Math.max(.4,e-ew-u(.04,.12))}});
  const goals=[],seen=new Set();function add(ids){ids.sort((a,b)=>a-b);const k=ids.join(",");if(seen.has(k))return;seen.add(k);const hold=u(.35,1.4);goals.push({ids,hold,bad:u(1.3,3.8)*hold,good:u(.01,.12)*hold,cap:u(.10,.30)});}
  for(let i=0;i<N;i++)add([i]);
  if(type==="coupled"){for(let i=0;i<N;i++)add([i,(i+1)%N]);for(let i=0;i<N;i++){const j=Math.floor(r()*N);if(i!==j)add([i,j]);}}
  return{N,B,type,id,nodes,goals,bits:nodes.map((_,i)=>1n<<BigInt(i))};
 }
 function model(f,mask,truth="matched",policy=null){const {nodes,goals,bits}=f;let cost=0,used=0,go=0,viol=0,hold=0,weight=0;const p=[],hi=[],release=[];for(let i=0;i<nodes.length;i++){const n=nodes[i],sel=!!(mask&bits[i]);if(sel){cost+=n.c;used++}const q=truth==="inside"?n.insideP:truth==="outside"?n.outsideP:n.p,e=truth==="inside"?n.insideE:truth==="outside"?n.outsideE:n.e;p.push(q*(sel?1-e:1));hi.push(n.hi*(sel?1-n.loE:1));}
 for(let j=0;j<goals.length;j++){const g=goals[j];let survival=1,lower=1;for(const i of g.ids){survival*=1-p[i];lower*=1-hi[i]}const risk=1-survival,bound=1-lower,l=g.good+(g.bad-g.good)*risk;const yes=policy?policy[j]:bound<=g.cap+1e-12&&l<g.hold;release.push(yes);weight+=g.hold;if(yes){cost+=l;go++;if(risk>g.cap+1e-12)viol++;}else{cost+=g.hold;hold++}if(truth!=="outside")check(!yes||risk<=g.cap+1e-10,"covered release");}
 check(used<=f.B,"budget");return{cost,used,go,viol,hold,weight,release};}
 function combos(n,b){let v=1,sum=1;for(let i=1;i<=b;i++){v=v*(n-i+1)/i;sum+=v;if(sum>cap)return sum}return sum}
 function solve(f,mode){const cache=new Map();let best=0n,bv=Infinity,visits=0;const score=m=>{if(cache.has(m))return cache.get(m);if(visits>=cap)throw Error("CAP");visits++;const v=model(f,m).cost;cache.set(m,v);if(v<bv-1e-12){best=m;bv=v}return v;};let status="complete";const start=Date.now();
 try{score(0n);
 if(mode==="EXACT"){if(combos(f.N,f.B)>cap){status="not_attempted_combinatorial_cap"}else{function dfs(mask,start,left){score(mask);if(!left)return;for(let i=start;i<f.N;i++)dfs(mask|f.bits[i],i+1,left-1)}dfs(0n,0,f.B)}}
 if(mode==="RANK"){const weights=f.nodes.map((n,i)=>f.goals.filter(g=>g.ids.includes(i)).reduce((a,g)=>a+g.bad,0)*n.p*n.e-n.c);const order=weights.map((w,i)=>({w,i})).sort((a,b)=>b.w-a.w||a.i-b.i);let m=0n;for(let k=0;k<f.B;k++){m|=f.bits[order[k].i];score(m)}}
 if(mode==="GREEDY"||mode==="PAIR"){let m=0n,left=f.B;while(left){let candidate=m,v=score(m),used=0;for(let i=0;i<f.N;i++)if(!(m&f.bits[i])){let a=m|f.bits[i],q=score(a);if(q<v-1e-12){candidate=a;v=q;used=1}if(mode==="PAIR"&&left>=2)for(let j=i+1;j<f.N;j++)if(!(m&f.bits[j])){let b=a|f.bits[j],z=score(b);if(z<v-1e-12){candidate=b;v=z;used=2}}}if(!used)break;m=candidate;left-=used;}}
 if(mode==="BEAM8"){let beam=[0n];for(let depth=1;depth<=f.B;depth++){const next=new Map();for(const m of beam)for(const bit of f.bits)if(!(m&bit)){const a=m|bit;next.set(a,score(a))}beam=[...next].sort((a,b)=>a[1]-b[1]||(a[0]<b[0]?-1:1)).slice(0,8).map(x=>x[0]);}}
 }catch(e){if(e.message!=="CAP")throw e;status="capped"}
 const elapsed=Date.now()-start;
 if(status==="not_attempted_combinatorial_cap")return{status,visits,elapsed,results:null};
 const nominal=model(f,best),results={};for(const regime of ["matched","inside","outside"]){const z=model(f,best,regime,nominal.release);results[regime]={loss:z.cost/z.weight,release:z.go/f.goals.length,violation:z.viol/f.goals.length,used:z.used}}return{status,visits,elapsed,mask:best.toString(16),results};
 }
 // Minimal complementarity counterexample: neither singleton refresh enables the pair contract, both together do.
 const toy={N:2,B:2,bits:[1n,2n],nodes:[0,1].map(()=>({p:.4,hi:.4,e:.95,loE:.95,c:.05,insideP:.4,insideE:.95,outsideP:.5,outsideE:.9})),goals:[{ids:[0,1],hold:1,bad:3,good:0,cap:.1}]};const toyResults=Object.fromEntries(modes.map(m=>[m,solve(toy,m)]));check(toyResults.GREEDY.results.matched.used===0&&toyResults.EXACT.results.matched.used===2,"complementarity");
 for(const [N,B] of cases)for(const type of ["independent","coupled"])for(let id=0;id<6;id++){const f=family(N,B,type,id);const res=modes.map(mode=>({N,B,type,id,mode,goals:f.goals.length,...solve(f,mode)}));const exact=res[0];if(exact.status==="complete")for(const a of res.slice(1))check(a.results.matched.loss>=exact.results.matched.loss-1e-10,"oracle dominance");records.push(...res)}
 const summary=[];for(const [N,B] of cases)for(const type of ["independent","coupled"])for(const mode of modes){const all=records.filter(x=>x.N===N&&x.B===B&&x.type===type&&x.mode===mode),rr=all.filter(x=>x.status==="complete");let z={N,B,type,mode,n:rr.length,attempted:all.filter(x=>x.status!=="not_attempted_combinatorial_cap").length,goals:mean(all.map(x=>x.goals)),visits:mean(rr.map(x=>x.visits)),ms:mean(rr.map(x=>x.elapsed))};for(const regime of ["matched","inside","outside"])z[regime]=Object.fromEntries(["loss","release","violation","used"].map(k=>[k,mean(rr.map(x=>x.results[regime][k]))]));const pairs=rr.map(a=>[a,records.find(b=>b.N===N&&b.B===B&&b.type===type&&b.id===a.id&&b.mode==="EXACT"&&b.status==="complete")]).filter(x=>x[1]);z.oracleN=pairs.length;z.nominalGap=mean(pairs.map(([a,b])=>a.results.matched.loss-b.results.matched.loss));summary.push(z)}
 return{seed,cap,cases,modes,checks,toyResults,summary,records,limits:["One-period refresh allocation, no audit or temporal dynamics; independent knowledge invalidity events conditional on refresh; goals may share knowledge, losses additive","Refresh cost counted once, at most B refreshed objects; independent singleton goals vs singleton plus pair goals; normalized loss by total hold cost; violations per goal not per release","Guard assumes independent risks and true probabilities bounded; outside-box no guarantee","Exact skipped if subset count exceeds cap, no oracle claim in larger cases; capped approximate attempts retained as incumbents but excluded from complete means","Single V8 wall-clock execution; operation counts not comparable to prior DP state counts; no ML"]};
}
console.log(JSON.stringify(run(),null,2));
