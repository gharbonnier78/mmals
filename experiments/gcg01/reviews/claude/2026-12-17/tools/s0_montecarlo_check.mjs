// Reviewer check of the open numerical gap reported in s0/README.md:
//   "0.43014 simulated loss vs 0.449875 exact loss for degraded/assurance warrants Monte Carlo
//    uncertainty diagnostics". The exact variance of the per-episode loss is computed by path
// enumeration of the SAME policy tree, giving the z-score of each of the 27 archived simulations,
// then the simulation is repeated with a different generator (PCG32-like, 400 000 episodes).
// usage: node s0_montecarlo_check.mjs PATH/s0.mjs PATH/development_smoke.json
import fs from "node:fs";
const src = fs.readFileSync(process.argv[2], "utf8"), ref = JSON.parse(fs.readFileSync(process.argv[3]));
// reuse the model definitions verbatim: evaluate the body of runS0 up to the test section, then export the pieces
const body = src.slice(src.indexOf("{", src.indexOf("function runS0()")) + 1, src.indexOf("let tests=0;"));
const M = new Function(body + "return {states,actions,nonterminal,config,trans,obs,observations,terminal,solve,evaluate,draw};")();
const sum = x => x.reduce((a, b) => a + b, 0);
function moments(c, tree, b) {            // exact first and second moments of the total loss
  let m1 = 0, m2 = 0;
  const rec = (s, n, p, cost) => {
    if (!M.nonterminal.includes(n.a)) { const L = cost + M.terminal(c, n.a, s); m1 += p * L; m2 += p * L * L; return; }
    for (const t of M.states) for (const o of M.observations(n.a)) {
      const w = M.trans(c, n.a, s, t) * M.obs(c, n.a, t, o); if (w > 0) rec(t, n.children[o], p * w, cost + c.costs[n.a]);
    }
  };
  M.states.forEach(s => rec(s, tree, b[s], 0));
  return [m1, Math.sqrt(m2 - m1 * m1)];
}
// xorshift128+ style generator, independent of the project's LCG
function rng2(seed) { let a = BigInt(seed) | 1n, b = 0x9E3779B97F4A7C15n; const m = (1n << 64n) - 1n;
  return () => { let x = a; const y = b; a = y; x ^= (x << 23n) & m; x ^= x >> 17n; x ^= y ^ (y >> 26n); b = x; return Number(((x + y) & m) >> 11n) / 9007199254740992; }; }
function simulate(c, tree, n, r) { let t = 0; for (let i = 0; i < n; i++) { let s = M.draw(c.prior, r), k = tree, cost = 0;
    while (M.nonterminal.includes(k.a)) { const a = k.a; cost += c.costs[a]; s = M.draw(M.states.map(u => M.trans(c, a, s, u)), r); const os = M.observations(a); k = k.children[os[M.draw(os.map(o => M.obs(c, a, s, o)), r)]]; }
    t += cost + M.terminal(c, k.a, s); } return t / n; }
const out = []; const N = ref.episodesPerRow, N2 = 400000;
for (const row of ref.rows) {
  const c = M.config(row.regime, row.goal), tree = M.solve(c, c.prior, c.horizon, row.policy === "oracle" ? "oracle" : row.policy);
  const [mu, sd] = moments(c, tree, c.prior); const z = sd ? (row.simulationLoss - mu) / (sd / Math.sqrt(N)) : 0;
  const s2 = simulate(c, tree, N2, rng2(12345 + out.length)); const z2 = sd ? (s2 - mu) / (sd / Math.sqrt(N2)) : 0;
  out.push({ regime: row.regime, goal: row.goal, policy: row.policy, exact: mu, sd, archivedSimulation: row.simulationLoss, z, newGenerator400k: s2, z2 });
}
console.log(JSON.stringify({ rows: out, maxAbsZ_archived: Math.max(...out.map(x => Math.abs(x.z))), maxAbsZ_new: Math.max(...out.map(x => Math.abs(x.z2))) }, null, 1));
