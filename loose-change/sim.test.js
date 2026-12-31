// Plays the game with a simple "buy the best payback" player and prints how long each rank takes.
const D = require('./data.js');
function play(coinRate, legacy = 0) {
  const S = D.fresh(); S.legacy = legacy; let t = 0, next = 0; const out = [];
  while (t < 60 * 3600) {
    const dt = 1, inc = D.income(S), w = D.STAGES[D.stageOf(S)].w, W = w.reduce((a, b) => a + b);
    const coin = w.reduce((a, x, k) => a + x / W * D.coinWorth(S, k, inc.tot), 0);
    const g = inc.tot * (S.life > 5e3 ? .92 : 1) + coin * coinRate * (1 + S.up.street * .05) + D.JOBS[S.job].pay * inc.m / D.SHIFT * 1.3;
    S.cash += g * dt; S.life += g * dt; t += dt; S.exp += dt / D.SHIFT;
    for (let k = 0; k < 20; k++) {
      const m = inc.m, c = [];
      D.BIZ.forEach((b, i) => { const lv = S.biz[i]; for (const n of [1, ...D.STEPS.filter(s => s > lv).slice(0, 1).map(s => s - lv)]) { const a = D.bizBase(S, i); S.biz[i] += n; const z = D.bizBase(S, i); S.biz[i] -= n; c.push([D.costN(i, lv, n), (z - a) * m, () => { S.spent[i] += D.costN(i, lv, n); S.biz[i] += n }]) } });
      D.ASSETS.forEach(a => { if (!S.own[a.id]) c.push([a.cost, a.rent ? a.rent * m : inc.biz / inc.m * a.st, () => S.own[a.id] = 1]) });
      D.MUSEUM.forEach(a => { if (!S.mus[a.i]) c.push([a.cost, inc.biz / inc.m * a.p, () => S.mus[a.i] = 1]) });
      if (S.up.eye < 60) c.push([D.UPS.eye.cost(S.up.eye), .3 * coin * coinRate * .5, () => S.up.eye++]);
      const j = D.JOBS[S.job + 1]; if (j && S.exp >= j.need) c.push([j.cost, (j.pay - D.JOBS[S.job].pay) / 30 * m, () => { S.job++; S.exp = 0 }]);
      const best = c.filter(x => x[1] > 0).map(x => [x[0] / x[1] + x[0] / g, x]).sort((a, b) => a[0] - b[0])[0]?.[1];
      if (best && best[0] <= S.cash) { S.cash -= best[0]; best[2]() } else break;
    }
    const nw = D.worth(S).tot;
    while (next < D.RIVALS.length && nw > D.RIVALS[next].w) { out.push(`${D.RIVALS[next].n.padEnd(20)} ${D.money(D.RIVALS[next].w).padStart(8)}  ${(t / 60).toFixed(1)} min  inc ${D.money(D.income(S).tot)}`); next++ }
    if (next === D.RIVALS.length) break;
  }
  return out;
}
console.log(play(1.2).join('\n')); console.log('idle player:', play(.15).at(-1)); console.log('second life (15 heirlooms):', play(1.2, 15).at(-1));
