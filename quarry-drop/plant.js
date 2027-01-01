// The quarry plant as a simulation, top to bottom:
// cliff -> feeder -> jaw crusher -> belt 1 -> roll crusher -> belt 2 -> impact mill -> screen -> bin -> truck -> job site
// No drawing in here: view.js reads this state, game.js sets `cfg` and listens to `on`.
const TIERS = [
  { name: 'Limestone', mult: 1, hard: 1, color: 0xd9cbaa, cost: 0 },
  { name: 'Sandstone', mult: 2.5, hard: 1.35, color: 0xd08a52, cost: 2500 },
  { name: 'Granite', mult: 6, hard: 1.9, color: 0xa9837a, cost: 24000 },
  { name: 'Basalt', mult: 15, hard: 2.6, color: 0x5b6169, cost: 180000 },
  { name: 'Marble', mult: 38, hard: 3.5, color: 0xf4f1ea, cost: 1.3e6 },
  { name: 'Copper ore', mult: 95, hard: 4.8, color: 0x4f9a86, cost: 9e6 },
  { name: 'Gold quartz', mult: 240, hard: 6.5, color: 0xe8b93a, cost: 6e7 },
];
const GRADES = [
  { name: 'Boulder', min: .5, pay: 1 }, { name: 'Rubble', min: .31, pay: 1.6 },
  { name: 'Gravel', min: .205, pay: 2.6 }, { name: 'Grit', min: 0, pay: 4 },
];
const gradeOf = r => GRADES.findIndex(g => r >= g.min);

const Plant = (() => {
  const P = Physics, TONNES = 8, MIN_R = .165;
  const cfg = { auto: 0, jaw: 1, rolls: 0, mill: 0, screen: false, belt: 1, cap: 1, haul: 1, tier: 0 };
  const on = { break() {}, free() {}, sold() {}, hit() {}, truck() {}, lift() {} };
  const M = {
    cfg, on, time: 0, jawPhase: 0, jawX: 0, rollA: 0, millA: 0,
    run: { feed: true, belt1: true, belt2: true, jaw: true, rolls: true, mill: true },
    fill: { feed: 0, jaw: 0, belt1: 0, rolls: 0, belt2: 0, mill: 0, bin: 0, bed: 0 },
    slots: [], arm: { slot: -1, t: 0 }, trucks: [], flow: [0, 0, 0, 0],
  };
  const pl = P.plate;
  // --- static and moving parts -------------------------------------------------
  pl(-9.6, 33, -9.6, 22.4, { t: 2, mu: .2 });
  const feeder = pl(-9.7, 22.6, -3.0, 21.6, { sv: 1.6, mu: .6 });
  pl(-2.95, 21.5, -1.35, 17, { t: .5, mu: .15 });
  const SW = { px: .75, py: 21.5, bx: -.5, by: 17 };
  const swing = pl(SW.bx, SW.by, SW.px, SW.py, { t: .5, mu: .15 });
  pl(.8, 21.5, 1.7, 25, { mu: .1 });
  pl(-3.1, 17.2, -3.1, 15.4);
  const belt1 = pl(-3.1, 15.4, 4.2, 15.9, { mu: .9 });
  pl(3.45, 15.2, 3.45, 12.2, { mu: .1 });
  pl(9.05, 12.2, 9.05, 15, { mu: .1 });
  pl(8.9, 15, 11.2, 16.3, { mu: .05 });
  const CY = 12.4, RR = 1.25, CX1 = 4.74, CX2 = 7.76;
  const roll1 = P.roll(CX1, CY, RR), roll2 = P.roll(CX2, CY, RR);
  const funnelL = pl(3.45, 13.8, 5.1, 11.8, { mu: .1 }), funnelR = pl(7.4, 11.8, 9.05, 13.8, { mu: .1 });
  const belt2 = pl(1.6, 9.3, 9.3, 9, { mu: .9 });
  pl(9.35, 9, 9.35, 11.8);
  pl(-2.2, 11.4, -2.2, 5.3, { mu: .2 }); pl(1.5, 5.25, 1.5, 8.8, { mu: .2 });
  const MX = -.2, MY = 6.1, MR = 1;
  const rotor = P.roll(MX, MY, MR, { mu: .5 });
  const grateL = pl(-2.2, 5.45, -.2, 4.85, { mu: .05, t: .15 }), grateR = pl(-.2, 4.85, 1.5, 5.4, { mu: .05, t: .15 });
  pl(-2.75, 5.6, -2.75, 2.5);
  const deck = pl(-2.7, 3.7, 7, .8, { sv: 1.9, mu: .5, pass: .205, t: .12 });
  const deckEnd = pl(7, .8, 9.3, .1, { sv: 2, mu: .5, t: .12 });
  const pan = pl(-2.7, 2.7, 3.7, .75, { sv: 2.8, mu: .6 });
  pl(3.6, .6, 4.3, -2.9, { mu: .1 }); pl(6.6, -2.9, 7.05, .3, { mu: .1 });
  const gate = pl(4.3, -2.9, 6.6, -2.9, { mu: .3 });
  const BED = { x0: 2.9, x1: 8, y: -5.4, top: -3.5 };
  const bed = [pl(BED.x0, BED.y, BED.x1, BED.y, { mu: .7 }), pl(BED.x0, BED.top, BED.x0, BED.y, { t: .2, mu: .2 }), pl(BED.x1, BED.y, BED.x1, BED.top, { t: .2, mu: .2 })];
  Object.assign(M, { SW, BED, MX, MY, MR, CX1, CX2, CY, RR, parts: { feeder, swing, belt1, belt2, deck, deckEnd, pan, gate } });

  for (let a = 0; a < 4; a++) for (let b = 0; b < 2; b++)
    M.slots.push({ x: -9.05 - (a % 2) * .25, y: 24.3 + a * 1.35 + b * .3, z: (b ? .68 : -.68), r: .7, grow: 1, tone: Math.random() });

  // --- breaking rock ---------------------------------------------------------
  const harden = i => { P.hp0[i] = P.hp[i] = TIERS[P.tier[i]].hard * Math.pow(P.r[i] / .7, 1.1); };
  M.spawn = (x, y, z, r, tier) => {
    const i = P.add(x, y, z, r, tier);
    if (i >= 0) { P.worth[i] = r * r * r * TONNES * TIERS[tier].mult; harden(i); }
    return i;
  };
  const T = [[1, 1, 1], [-1, -1, 1], [-1, 1, -1], [1, -1, -1]];
  // Split into 3 or 4 stones placed where they sat inside the parent, so it visibly comes apart.
  M.split = i => {
    const r = P.r[i];
    if (r < MIN_R * 1.15 || P.n > P.MAX - 5) return false;
    const n = r > .3 ? 4 : 3, px = P.x[i], py = P.y[i], pz = P.z[i], vx = P.vx[i], vy = P.vy[i], vz = P.vz[i], tier = P.tier[i], w = P.worth[i], tone = P.tone[i];
    const a = Math.random() * 6.28, ca = Math.cos(a), sa = Math.sin(a), rs = [];
    let sum = 0;
    for (let k = 0; k < n; k++) { const q = r * (.54 + Math.random() * .17); rs.push(Math.max(MIN_R, q)); sum += q ** 3; }
    P.remove(i);
    for (let k = 0; k < n; k++) {
      const t = T[k], ox = (t[0] * ca - t[1] * sa) * r * .36, oy = (t[0] * sa + t[1] * ca) * r * .36, oz = t[2] * r * .36;
      const zl = P.HALF_Z - rs[k], j = P.add(px + ox, py + oy, Math.max(-zl, Math.min(zl, pz + oz)), rs[k], tier);
      P.vx[j] = vx * .5 + ox * 2.2; P.vy[j] = vy * .5 + oy * 1.5; P.vz[j] = vz * .5 + oz * 2.2;
      P.wx[j] = oy * 14; P.wy[j] = oz * 14; P.wz[j] = -ox * 14;
      P.worth[j] = w * rs[k] ** 3 / sum; P.tone[j] = tone + (Math.random() - .5) * .35; P.dust[j] = .35;
      harden(j);
    }
    on.break(px, py, pz, r, tier);
    return true;
  };
  M.hurt = (i, d) => { P.hp[i] -= d; return P.hp[i] <= 0 && M.split(i); };
  // a tap on a loose rock
  M.smash = i => { on.hit(P.x[i], P.y[i], P.z[i], P.r[i]); return M.hurt(i, P.hp0[i] * .55); };

  // --- quarry face -------------------------------------------------------------
  M.ready = () => M.slots.filter(s => s.grow >= 1);
  M.canMine = () => M.fill.feed < 3.4 && P.n < P.MAX - 190;
  M.mine = (s, force) => {
    if (!s || s.grow < .9 || (!force && !M.canMine()) || P.n > P.MAX - 90) return false;
    const i = M.spawn(s.x + .3, s.y, s.z, s.r, cfg.tier);
    if (i < 0) return false;
    P.vx[i] = 1.6 + Math.random() * 1.5; P.vy[i] = Math.random() * 1.5; P.wz[i] = -2 - Math.random() * 3; P.tone[i] = s.tone;
    s.grow = 0; s.r = .6 + Math.random() * .12; s.tone = Math.random();
    on.free(s.x, s.y, s.z);
    return true;
  };
  M.blast = () => { let k = 0; for (const s of M.slots) { s.grow = Math.max(s.grow, .95); if (M.mine(s, true)) k++; } return k; };

  // --- trucks --------------------------------------------------------------------
  const newTruck = x => ({ x, v: 0, state: 'arrive', tilt: 0, t: 0, cargo: [], pay: 0, tonnes: 0, load: 0, floor: BED.y });
  M.trucks.push(newTruck(-6));
  M.loading = () => M.trucks.find(t => t.state === 'load');
  const inBed = i => P.x[i] > BED.x0 - .1 && P.x[i] < BED.x1 + .1 && P.y[i] < -3.05 && P.y[i] > BED.y - .2;
  const setFloor = y => P.setPlate(bed[0], BED.x0, y, BED.x1, y);
  // turn a loose rock in the bed into cargo: weighed, priced, and drawn without being simulated
  function stow(t, i) {
    const g = gradeOf(P.r[i]), v = P.r[i] ** 3;
    t.pay += P.worth[i] * GRADES[g].pay; t.tonnes += v * TONNES; t.load += v; M.flow[g] += v * TONNES;
    t.cargo.push({ x: P.x[i], y: P.y[i], z: P.z[i], r: P.r[i], tier: P.tier[i], tone: P.tone[i], q: [P.qx[i], P.qy[i], P.qz[i], P.qw[i]] });
    P.remove(i);
  }
  // A heaped load can be hundreds of stones. Once it is deep, freeze the buried layer and raise the floor onto it.
  function pack(t) {
    let n = 0; for (let i = 0; i < P.n; i++) if (inBed(i)) n++;
    if (n < 90 || t.floor > BED.top - .5) return;
    t.floor += .22; setFloor(t.floor);
    for (let i = P.n - 1; i >= 0; i--) if (inBed(i) && P.y[i] < t.floor + .05) stow(t, i);
  }
  M.dispatch = () => {
    const t = M.loading();
    if (!t || M.fill.bed < .25) return false;
    for (let i = P.n - 1; i >= 0; i--) if (inBed(i)) {
      stow(t, i);
    }
    t.state = 'go'; M.fill.bed = 0; setFloor(BED.y); gate.on = true; M.trucks.push(newTruck(-22)); on.truck('go');
    return true;
  };
  const SITE = 23;
  function trucks(h) {
    for (const t of M.trucks) {
      const ahead = M.trucks[M.trucks.indexOf(t) - 1];
      if (t.state === 'arrive' || t.state === 'go') {
        let goal = t.state === 'arrive' ? 0 : SITE;
        if (ahead) goal = Math.min(goal, ahead.x - 10.5);
        const top = 9 * cfg.haul, want = Math.max(0, Math.min(top, (goal - t.x) * 3 * Math.sqrt(cfg.haul) + .15));
        t.v += Math.max(-60 * h, Math.min(14 * cfg.haul * h, want - t.v)); t.x += t.v * h;
        if (t.state === 'arrive' && t.x > -.04) { t.x = 0; t.v = 0; t.state = 'load'; on.truck('load'); }
        if (t.state === 'go' && t.x > SITE - .05) { t.v = 0; t.t = 0; t.state = 'dump'; }
      } else if (t.state === 'dump') {
        t.t += h * (.8 + cfg.haul * .4); t.tilt = Math.min(1, t.t / .8);
        if (t.cargo.length && t.t > .55) {
          t.cargo.slice(-46).forEach(c => {
            if (P.n > P.MAX - 60) return;
            const i = P.add(t.x + 2.4 + (c.x - BED.x0) * .45, c.y + .4 + (c.x - BED.x0) * .35, c.z, c.r, c.tier);
            P.vx[i] = -2.5 - Math.random() * 2; P.tone[i] = c.tone; P.die[i] = 2.2 + Math.random() * 1.6;
          });
          t.cargo = []; on.sold(t.pay, t.tonnes, t.x + 4);
        }
        if (t.t > 1.7) t.state = 'leave';
      } else if (t.state === 'leave') { t.tilt = Math.max(0, t.tilt - h * 1.5); t.v = Math.min(11 * cfg.haul, t.v + 10 * cfg.haul * h); t.x += t.v * h; }
    }
    if (M.trucks[0].x > 62) M.trucks.shift();
  }

  // --- interlocks: a stage stops when the next one is full, as in a real plant ------
  const swingGap = y => { // open width of the jaw at height y
    const k = (y - SW.by) / (SW.py - SW.by), l = -1.35 - 1.6 * k;
    return swing.ax + (SW.px - swing.ax) * k - l;
  };
  function census() {
    const F = M.fill; for (const k in F) F[k] = 0;
    for (let i = 0; i < P.n; i++) {
      const x = P.x[i], y = P.y[i], v = P.r[i] ** 3;
      if (P.lift[i] || x > 14) continue;
      if (y > 21.4) { if (x < -2.6) F.feed += v; else F.jaw += v; }
      else if (y > 16.9) F.jaw += v;
      else if (y > 15 && x < 4.3) F.belt1 += v;
      else if (y > 12) F.rolls += v;
      else if (y > 8.9 && x > 1.5) F.belt2 += v;
      else if (y > 4.8 && x < 1.6) F.mill += v;
      else if (y > -3 && y < .9 && x > 3.5 && x < 7.1) F.bin += v;
      else if (inBed(i)) F.bed += v;
    }
    const R = M.run, lim = (was, v, hi) => was ? v < hi : v < hi * .7;
    R.mill = lim(R.mill, F.bin, 2);
    R.belt2 = R.mill && lim(R.belt2, F.mill, .75);
    R.rolls = lim(R.rolls, F.belt2, 1.6);
    R.belt1 = lim(R.belt1, F.rolls, 1.15);
    R.jaw = lim(R.jaw, F.belt1, 1.5);
    R.feed = R.jaw && lim(R.feed, F.jaw, 1.7) && P.n < P.MAX - 150;
  }

  let tick = 0;
  const pend = [];   // rocks struck by the rotor this step; applied after the solver so indices stay valid
  M.step = () => {
    const h = P.DT, c = cfg, R = M.run; M.time += h;
    if (tick++ % 10 === 0) { const t = M.loading(); if (t && tick % 40 === 1) pack(t); census(); if (t) M.fill.bed += t.load; }
    // moving parts
    feeder.sv = R.feed ? 1.7 * Math.sqrt(c.belt) : 0;
    belt1.sv = R.belt1 ? 2.1 * c.belt : 0; belt2.sv = R.belt2 ? -2.1 * c.belt : 0;
    let squeeze = 0;
    if (R.jaw) M.jawPhase += h * (9 + Math.min(9, c.jaw));
    const bx = SW.bx + Math.sin(M.jawPhase) * .2, jv = (bx - swing.ax) / h;
    P.setPlate(swing, bx, SW.by, SW.px, SW.py); swing.vx = Math.max(-3, Math.min(3, jv * .5));
    if (jv < 0) squeeze = 1.7; else if (jv > 0) squeeze = .3;
    const rollsOn = c.rolls > 0, millOn = c.mill > 0;
    roll1.on = roll2.on = rollsOn; funnelL.on = funnelR.on = !rollsOn;
    const rw = R.rolls ? 1.5 + Math.min(1.8, c.rolls * .1) : 0;
    roll1.w = -rw; roll2.w = rw; M.rollA += rw * h;
    rotor.on = grateL.on = grateR.on = millOn; rotor.w = R.mill ? 6 : 0; M.millA += (R.mill ? 15 : 0) * h;
    deck.on = deckEnd.on = !!c.screen;
    grateL.pass = grateR.pass = R.mill ? .25 : 0;

    pend.length = 0; P.step();
    for (const i of [...new Set(pend)].sort((a, b) => b - a)) if (i < P.n) M.hurt(i, c.mill * .035);
    trucks(h);

    for (const s of M.slots) if (s.grow < 1) s.grow = Math.min(1, s.grow + h / 1.9);
    // hydraulic hammer
    const A = M.arm;
    if (c.auto > 0) {
      if (A.slot < 0) { if (M.canMine()) { const r = M.ready(); if (r.length) { A.slot = M.slots.indexOf(r[Math.random() * r.length | 0]); A.t = 0; } } }
      else { const was = A.t; A.t += h * c.auto; if (was < .7 && A.t >= .7) M.mine(M.slots[A.slot]); if (A.t >= 1) A.slot = -1; }
    }
    // crushing
    for (let i = P.n - 1; i >= 0; i--) {
      if (i >= P.n) continue;
      const x = P.x[i], y = P.y[i], r = P.r[i];
      if (P.lift[i]) {
        P.y[i] += 5 * c.belt * h;
        P.x[i] += (10.5 - P.x[i]) * h * 6;
        if (y > 17.2) { P.lift[i] = 0; P.vx[i] = -1.8; P.vy[i] = .5; P.vz[i] = 0; }
        continue;
      }
      if (P.die[i] > 0) { if (P.age[i] > P.die[i]) { P.r[i] -= h * .5; if (P.r[i] < .05) P.remove(i); } continue; }
      if (y > 16.8 && y < 21.5 && x > -3 && x < .9) {
        if (R.jaw && 2 * r > swingGap(y) * .94) M.hurt(i, c.jaw * squeeze * h);
      } else if (rollsOn && R.rolls && y > CY - .1 && y < CY + 1.1 && x > CX1 && x < CX2) {
        // pinned between the two cylinders once it has sunk to where it touches both
        const D = (CX2 - CX1) / 2, sit = Math.sqrt(Math.max(0, (RR + r) ** 2 - D * D));
        if (r > .25 && y - CY < sit + .12) M.hurt(i, c.rolls * 1.1 * h);
      } else if (c.screen && x > 9 && y < 3 && y > -2) { P.lift[i] = 1; P.vx[i] = P.vy[i] = P.vz[i] = 0; on.lift(); }
      else if (x < 14 && y < P.groundY + r + .25) { P.die[i] = P.age[i] + 1.5; }
      else if (x < -12 || y < -9 || y > 40 || x > 70) P.remove(i);
    }
    const t = M.loading();
    if (t) { gate.on = M.fill.bed >= c.cap; if (gate.on) M.dispatch(); } else gate.on = true;
    for (const b of bed) b.on = !!t || M.trucks.some(k => k.state === 'load');
  };
  // rotor bars: each strike damages and throws the rock
  rotor.onHit = (i, nx, ny) => {
    if (!M.run.mill || P.age[i] < .05) return;
    const r = P.r[i];
    if (Math.random() < .3) { P.vx[i] += -ny * 2.2 + nx * 1.3; P.vy[i] += nx * 2.2 + ny * 1.3; }
    if (r > .2) pend.push(i);
  };
  return M;
})();
