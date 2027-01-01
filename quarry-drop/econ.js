// Money, upgrades and contracts. No DOM, so it can be balanced from Node.
const Econ = (() => {
  const S = { cash: 0, total: 0, tonnes: 0, job: 0, jobT: 0, L: { auto: 0, blast: 0, tier: 0, jaw: 0, rolls: 0, mill: 0, screen: 0, belt: 0, cap: 0, haul: 0, price: 0 } };
  const L = S.L, PER_T = 4, pct = (a, b) => `${Math.round(a * 100)}% → ${Math.round(b * 100)}%`;
  const autoRate = l => l ? .35 + .075 * (l - 1) : 0, jawP = l => 1 + .45 * l, powr = l => l ? 1.6 + .5 * (l - 1) : 0;
  const belt = l => 1 + .1 * l, cap = l => 1 + .2 * l, haul = l => 1 + .18 * l, price = l => Math.pow(1.18, l), cool = l => 48 - 4 * l;
  // tab, name, max level, first cost, growth, what the next level does
  const UP = {
    auto: ['quarry', 'Hydraulic hammer', 10, 60, 1.75, l => l ? `${(autoRate(l) * 60).toFixed(0)} → ${(autoRate(l + 1) * 60).toFixed(0)} boulders a minute` : 'Breaks boulders off the face on its own'],
    blast: ['quarry', 'Blasting', 8, 250, 2.2, l => l ? `Recharge ${cool(l)}s → ${cool(l + 1)}s` : 'Bring down the whole face at once'],
    tier: ['quarry', 'New seam', 6, 0, 0, l => `${TIERS[l + 1].name}: worth ${(TIERS[l + 1].mult / TIERS[l].mult).toFixed(1)}× more, ${Math.round((TIERS[l + 1].hard / TIERS[l].hard - 1) * 100)}% harder`],
    jaw: ['crush', 'Jaw crusher', 25, 40, 1.42, l => `Force ${pct(jawP(l), jawP(l + 1))}`],
    rolls: ['crush', 'Roll crusher', 22, 800, 1.42, l => l ? `Force ${pct(powr(l), powr(l + 1))}` : 'Toothed rolls grind rubble into gravel'],
    mill: ['crush', 'Impact mill', 22, 6000, 1.42, l => l ? `Force ${pct(powr(l), powr(l + 1))}` : 'Spinning bars smash gravel into grit', 'rolls'],
    screen: ['crush', 'Screen and return lift', 1, 32000, 1, () => 'Sends oversize back round; sieved stone sells for 50% more', 'mill'],
    belt: ['crush', 'Conveyor speed', 10, 150, 1.8, l => `Speed ${pct(belt(l), belt(l + 1))}`],
    cap: ['haul', 'Truck capacity', 8, 120, 2, l => `${(cap(l) * 8).toFixed(1)} t → ${(cap(l + 1) * 8).toFixed(1)} t a load`],
    haul: ['haul', 'Truck engines', 8, 180, 2, l => `Speed ${pct(haul(l), haul(l + 1))}`],
    price: ['haul', 'Sales office', 40, 300, 1.6, l => `Price ${pct(price(l), price(l + 1))}`],
  };
  const JOBS = [['Farmhouse drive', 60], ['Village bridge', 150], ['Grain silos', 300], ['Railway station', 500], ['Highway viaduct', 800], ['Hydro dam', 1200], ['City tower', 1800]];
  const cost = k => k === 'tier' ? (TIERS[L.tier + 1] || {}).cost : Math.round(UP[k][3] * Math.pow(UP[k][4], L[k]));
  const maxed = k => L[k] >= UP[k][2], locked = k => UP[k][6] && !L[UP[k][6]] ? UP[k][6] : null;
  const can = k => !maxed(k) && !locked(k) && S.cash >= cost(k);
  const apply = () => Object.assign(Plant.cfg, { auto: autoRate(L.auto), jaw: jawP(L.jaw), rolls: powr(L.rolls), mill: powr(L.mill), screen: L.screen > 0, belt: belt(L.belt), cap: cap(L.cap), haul: haul(L.haul), tier: L.tier });
  const buy = k => { if (!can(k)) return false; S.cash -= cost(k); L[k]++; apply(); return true; };
  const unit = () => PER_T * price(L.price) * (L.screen ? 1.5 : 1);
  const job = () => { const i = S.job % JOBS.length, lap = Math.floor(S.job / JOBS.length), need = Math.round(JOBS[i][1] * Math.pow(3, lap)); return { kind: i, name: JOBS[i][0] + (lap ? ` ${lap + 1}` : ''), need, reward: Math.round(need * unit() * TIERS[L.tier].mult * .9) }; };
  // a truckload arrives: returns money earned and the finished job, if any
  const sell = (pay, t) => {
    const $ = pay * unit(); S.cash += $; S.total += $; S.tonnes += t; S.jobT += t; let done = null; const j = job();
    if (S.jobT >= j.need) { done = j; S.cash += j.reward; S.total += j.reward; S.job++; S.jobT = 0; }
    return { $, done };
  };
  const load = d => { if (!d || !d.L) return; for (const k of ['cash', 'total', 'tonnes', 'job', 'jobT']) if (isFinite(d[k])) S[k] = +d[k]; for (const k in L) if (isFinite(d.L[k])) L[k] = Math.max(0, Math.min(UP[k][2], d.L[k] | 0)); apply(); };
  apply();
  return { S, UP, cost, maxed, locked, can, buy, job, sell, load, cool, apply };
})();
