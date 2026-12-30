// The playable loop: train, cast, bite, reel in or let it swim, upgrade. Same maths as the scripts in roblox/scripts.
import { THREE } from './brick.js';
import { ZONES, LEN } from './world.js';
import { figure, sample } from './trainer.js';
import { sampleMoves, runTime, placeCreature, restless } from './bite.js';
import * as Bet from './gamble.js';
import { hud, short, RARCOL } from './ui.js';
export { short };
export const zoneName = z => ZONES[z - 1]?.name || 'Zone ' + z;
export const strength = (D, p, rod) => p * D.rods[rod - 1][1];
export function distance(D, s) {
  const R = D.reach, n = R.length - 1; if (s <= 1) return D.shore;
  for (let z = 0; z < n; z++) if (s < R[z + 1]) { const a = z ? D.length * z : D.shore; return a + (D.length * (z + 1) - a) * Math.log(s / R[z]) / Math.log(R[z + 1] / R[z]); }
  return D.length * n;
}
export const zoneAt = (D, d) => Math.min(D.reach.length - 1, Math.max(1, Math.floor(d / D.length) + 1));
export const timing = (D, o) => D.timing.find(q => o <= q[1]) || D.timing[D.timing.length - 1];
export const catchScale = (box, s) => { const z = box.getSize(new THREE.Vector3()), m = Math.max(z.x, z.y, z.z); return Math.min(70, Math.max(9, m * s)) / m; };
export const MUTNAME = ['None', 'Golden', 'Neon', 'Frozen', 'Radioactive', 'Prismatic'];

export function game({ W, base, creature, proto, D, C, S, roster, MOVES, pads, ground, setTank, setGym, root, still, rng = Math.random }) {
  const SLOT = 2, G = { own: new Set(), seen: new Set(), party: 0 }, P = pads[SLOT], A = P.yaw * Math.PI / 180, local = (x, y, z) => new THREE.Vector3(x, y, z).applyAxisAngle(new THREE.Vector3(0, 1, 0), A).add(new THREE.Vector3(P.x, ground, P.z)), F = figure(P.colour), me = F.root, SW = MOVES[0];
  const bob = new THREE.Mesh(new THREE.SphereGeometry(1.1, 12, 8), new THREE.MeshBasicMaterial({ color: '#ff3b4e' })), ring = new THREE.Mesh(new THREE.RingGeometry(.8, 1, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#fff', transparent: true })), line = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]), new THREE.LineBasicMaterial({ color: '#fff' })); line.frustumCulled = false;
  const all = [me, bob, ring, line]; all.forEach(o => { o.visible = false; W.scene.add(o); });
  const HAND = new THREE.Vector3(0, .6, -6), hook = new THREE.Vector3(), sinkHook = new THREE.Vector3(), v = new THREE.Vector3(), tgt = new THREE.Vector3(), tip = new THREE.Vector3(), mouth = new THREE.Vector3(), s = [];
  let phase = 'train', at = 0, rod, rodTip = [0, 8, 0], land, f, fish, grow = 1, clock = 0, taps = [], ui = 0, on = false, pump = 0, splash = 9, left = 0, busy = 0, token = 0;
  const pass = k => S.passes.find(q => q.key === k), has = k => G.own.has(k), mult = k => S.passes.reduce((a, q) => a * (has(q.key) && q[k] || 1), 1), pets = () => S.passes.filter(q => q.pet && has(q.key));
  const cap = () => G.tank + 2 + (has('TankSpace') ? pass('TankSpace').space : 0), income = () => { const L = G.fish.map(q => q.inc); return (L.reduce((a, b) => a + b, 0) + pets().length * Math.max(1, ...L)) * mult('income'); }, gain = () => D.gyms[G.gym - 1][1] * (1 + G.reb * D.rebirth.bonus) * mult('power') * (G.party > 0 ? 2 : 1);
  const tankList = () => [...G.fish.map(q => [q.file, q.mut]), ...pets().map(q => [q.pet[0], q.pet[1] - 1])], showTank = pop => setTank(SLOT, G.tank, pop, tankList());
  async function setRod(n) { const r = await proto('Rod' + n); if (n !== G.rod) return; rod = r.root.clone(); rodTip = r.tip; F.hold(rod); setGym(SLOT, G.gym, false, n); }
  const stock = inc => { let z = 1; while (z < 10 && inc >= 25 ** z) z++; const m = inc / 25 ** (z - 1), r = C.rarity.reduce((a, q, i) => m >= q.income ? i + 1 : a, 1), L = roster.zones[z - 1].filter(c => c.rarity === r); return { file: L[Math.floor(Math.random() * L.length)].file, mut: 0, inc }; };
  function load(q) { Object.assign(G, { power: q.power, cash: q.cash, gym: q.gym, rod: q.rod, tank: q.tank, reb: q.rebirths, best: q.best + 1, fish: q.fish.map(stock) }); G.fish.forEach(x => G.seen.add(x.file)); showTank(); setRod(q.rod); reset(); }
  const lists = { gym: () => D.gyms, rod: () => D.rods, tank: () => D.tanks.map((c, i) => ['Tank', i + 3, c]) };
  function upgrade(k) { const n = lists[k]()[G[k]]; if (!n || G.cash < n[2]) return; G.cash -= n[2]; G[k]++; k === 'gym' ? setGym(SLOT, G.gym, true, G.rod) : k === 'rod' ? setRod(G.rod) : showTank(true); paint(); }
  const rebZone = () => D.rebirth.first + G.reb;
  const grant = q => { const h = q.cash || q.power || 0; return Math.max(q.least || 0, h * 3600 * (q.cash ? income() : gain())); };
  function buy(k) { const p = pass(k), q = p || S.products.find(x => x.key === k); if (p) { if (has(k)) return; G.own.add(k); if (p.cash) G.cash += p.cash; if (p.fish) { const [file, size, mut] = p.fish, c = roster.by[file]; add({ file, mut: mut - 1, inc: Bet.worth(C, { zone: c.zone, rarity: c.rarity - 1, size: size - 1, mut: mut - 1 }) }); } showTank(true); } else if (q.party) G.party = q.party * 60; else if (q.cash) G.cash += grant(q); else G.power += grant(q); U.toast(`Preview only: Roblox would ask you to confirm ${q.robux} Robux. ${q.name} is on so you can try it.`); paint(); }
  function add(q) { const before = G.fish.length; G.fish.push(q); G.fish.sort((a, b) => b.inc - a.inc); const out = G.fish.length > cap() ? G.fish.pop() : null; G.seen.add(q.file); showTank(true); return out === q ? 'full' : out ? 'swap' : before ? 'add' : 'first'; }
  // ---- the catch ----
  const say = (a, b, c) => U.big(a, b, c), mod = o => o && (o.root.visible = true), drop = () => { if (fish) { W.scene.remove(fish.root); fish = null; } };
  function reset() { phase = 'train'; at = 0; U.card(null); say(); drop(); token++; paint(); }
  function cast() { if (!on) return; if (phase === 'train') { phase = 'aim'; at = 0; U.close(); } else if (phase === 'aim') { const t = timing(D, Math.abs(Math.sin(at * 3.4))); launch(Math.max(D.shore, Math.min(D.length * (D.reach.length - 1), distance(D, strength(D, G.power, G.rod)) * t[2])), t[0]); } paint(); }
  function launch(d, name) { land = { d, name, T: still ? .3 : 1 + d / 480 }; f = Bet.hook(C, roster, zoneAt(D, d), rng); fish = null; bring(f); phase = 'fly'; at = 0; hook.set(0, 0, -d); say(name + '!', '', ['#7dffe8', '#8dff7a', '#ffe14a', '#ff9d8a'][D.timing.findIndex(q => q[0] === name)]); paint(); }
  async function bring(q) { const t = ++token, m = await creature(q.c.file); if (t !== token) return; drop(); m.paint(MUTNAME[q.mut]); m.root.visible = false; W.scene.add(m.root); fish = m; fish.base = catchScale(m.box, C.size[q.size].scale); grow = 1; }
  const card = () => { const k = Bet.last(C, f), o = k ? null : Bet.chances(C, f); left = C.seconds; U.card({ title: Bet.title(C, f), rarity: C.rarity[f.rarity].name, light: ['#dfe9f1', '#8dff7a', '#8accff', '#dcb0ff', '#ffc46a', '#ff9ab4'][f.rarity], worth: Bet.worth(C, f) * mult('income'), omen: k ? 3 : Bet.sign(C, f), sign: k ? 'It is worn out. Time to reel it in' : C.omen[Bet.sign(C, f)].name, odds: o }); };
  const go = p => { phase = p; at = 0; paint(); };
  function choose() { go('choose'); say(); card(); }
  function reel() { if (phase !== 'choose') return; U.card(null); say(); go('land'); }
  function swim() { if (phase !== 'choose' || Bet.last(C, f)) return; U.card(null); say('...'); go('swim'); }
  function resolve() {
    const was = fish.base, r = Bet.swim(C, roster, f, rng); if (r === 'lost') { say(); go('escape'); return; }
    if (r === 'eaten') { say('Something bigger ate it!', '', '#ffc46a'); bring(f); go('bite'); return; }
    if (r === 'grow') { fish.base = catchScale(fish.box, C.size[f.size].scale); grow = was / fish.base; splash = 0; say(C.size[f.size].name + '!', 'It grew', '#8dff7a'); } else if (r === 'mutate') { fish.paint(MUTNAME[f.mut]); splash = 0; say(MUTNAME[f.mut] + '!', 'It mutated', '#ffb0f8'); } else say('Still there', '', '#dff3ff');
    busy = r === 'nothing' ? .8 : 1.5; go('show');
  }
  function landed() { const inc = Bet.worth(C, f), r = add({ file: f.c.file, mut: f.mut, inc }); G.best = Math.max(G.best, f.zone); say(Bet.title(C, f), `$${short(inc * mult('income'))}/s. ${r === 'full' ? 'Your tank is full of better fish' : r === 'swap' ? 'It took the place of your weakest fish' : 'Added to your tank'}`, RARCOL[f.rarity] === '#7f95a8' ? '#fff' : ['#fff', '#8dff7a', '#8accff', '#dcb0ff', '#ffc46a', '#ff9ab4'][f.rarity]); }
  function tap(x, y) { if (!on || phase !== 'train') return; const now = performance.now(); taps = taps.filter(t => now - t < 1000); if (taps.length >= 4) return; taps.push(now); const g = gain() * D.tap; G.power += g; pump = 1; U.float(x, y, '+' + short(g)); }
  const U = hud(root, { D, C, S, roster, zoneName, on: { cast, tap, reel, swim, upgrade, buy, owns: has, seen: () => G.seen, zone: () => zoneAt(D, distance(D, strength(D, G.power, G.rod))), now: q => q.party ? G.party > 0 ? `${Math.ceil(G.party / 60)} min left` : '' : q.cash ? '$' + short(grant(q)) : '+' + short(grant(q)) + ' Power',
    rebirth() { if (G.reb < D.rebirth.max && G.best >= rebZone()) { G.reb++; G.power = 1; paint(); } }, rebirthInfo: () => ({ now: G.reb + 1, max: G.reb >= D.rebirth.max, ready: G.reb < D.rebirth.max && G.best >= rebZone(), zone: zoneName(rebZone()) }) } });
  function paint() {
    if (!on) return; const str = strength(D, G.power, G.rod), d = distance(D, str), z = zoneAt(D, d), R = D.reach, end = z >= R.length - 1, a = z > 1 ? D.length * (z - 1) : D.shore, g = gain();
    U.paint({ phase, card: phase === 'choose', cash: G.cash, income: income(), power: G.power, gain: `+${short(g)} a second${G.party > 0 ? ', party on' : ''}`, tap: g * D.tap, zone: `${zoneName(z)}, ${Math.floor(d)} studs`, progress: Math.min(1, (d - a) / (D.length * z - a)), next: end ? 'The last zone' : `${zoneName(z + 1)} at ${short(R[z] / D.rods[G.rod - 1][1])} Power`,
      ups: [['gym', 'Training'], ['rod', 'Rod'], ['tank', 'Tank']].map(([k, n]) => { const q = lists[k]()[G[k]]; return [k, n, G[k], q?.[2], q && (k === 'gym' ? short(q[1]) + '/s' : k === 'rod' ? 'x' + q[1] : cap() + 1 + ' fish'), q && G.cash >= q[2]]; }) });
  }
  function moveFish(dt, t) {
    if (!fish) return; const mv = f.c.moves, k = phase; let q, h = hook; grow += (1 - grow) * Math.min(1, dt * 6);
    if (k === 'bite') q = sampleMoves(roster.beats, mv.bite, at, s); else if (k === 'escape') q = sampleMoves(roster.beats, mv.escape, at, s); else if (k === 'land') q = sampleMoves(roster.beats, mv.land, at, s);
    else { q = restless(roster.beats, mv, t, s); if (k === 'swim') { const y = Math.sin(Math.min(1, at / 1.7) * Math.PI); h = sinkHook.copy(hook); h.y -= y * fish.box.getSize(v).y * fish.base * 1.1; h.x += Math.sin(at * 3.6) * y * 7; q[7] = 3; } }
    clock += dt * (.6 + .4 * q[7]); fish.root.visible = true; placeCreature(fish.root, fish.box, q, h, HAND, fish.base * grow); fish.pose(clock, q[7], q[8]);
  }
  function frame(dt, t, pos, look) {
    const k = 1 - Math.exp(-dt * (phase === 'fly' ? 7 : phase === 'land' ? 5 : 3.4)), pt = innerWidth < innerHeight ? 1 : 0; at += dt; ui += dt; splash += dt; pump = Math.max(0, pump - dt * 5); G.cash += income() * dt; G.party = Math.max(0, G.party - dt); base.visible = true; if (has('AutoTrain') && phase !== 'train') G.power += gain() * dt;
    const T = P.trainer; me.visible = phase !== 'train'; if (T) T.T.visible = phase === 'train';
    if (phase === 'train') { G.power += gain() * dt; if (T) T.update(still ? 0 : dt, 1 + pump * .9); bob.visible = line.visible = ring.visible = false; tgt.copy(local(pt ? -20 : -19, pt ? -1 : -5, -17)); const a = (MOVES[G.gym - 1].view + 4) * Math.PI / 180, d = pt ? 46 : 38; v.copy(local(-20 + Math.sin(a) * d, pt ? 15 : 12, -17 - Math.cos(a) * d)); }
    else {
      const pull = phase === 'land' && at < runTime(f.c.moves.land) * .6 || phase === 'choose' || phase === 'swim'; me.position.set(0, 3, 1); me.rotation.y = 0; F.pose(sample(SW, phase === 'aim' ? .3 + Math.sin(at * 6) * .15 : pull ? .35 + Math.sin(t * 9) * .06 : Math.min(1.25, .6 + at)), SW);
      if (phase === 'aim') { U.needle(50 + Math.sin(at * 3.4) * 50); bob.visible = line.visible = ring.visible = false; tgt.set(0, pt ? 2 : -10, -30); v.set(pt ? 5 : 8, 15, pt ? 32 : 30); }
      else {
        const u = phase === 'fly' ? Math.min(1, at / land.T) : 1; bob.material.color.set(has('VIP') ? '#ffc81f' : '#ff3b4e'); bob.position.set(0, u < 1 ? 11 * (1 - u) + Math.sin(u * Math.PI) * (10 + land.d * .1) : Math.sin(t * 4) * .3, 1 - (land.d + 1) * u); bob.visible = line.visible = true; let end = bob.position, size = 9;
        if (phase !== 'fly') { moveFish(dt, t); if (fish) { const z = fish.box.getSize(mouth); size = Math.max(z.x, z.y, z.z) * fish.base; fish.box.getCenter(mouth); mouth.z = fish.box.min.z; fish.root.updateMatrixWorld(true); fish.root.localToWorld(mouth); const mv = f.c.moves; if (phase !== 'bite' || at > mv.bite[0][1]) { bob.visible = false; end = mouth; } if (phase === 'escape' && s.beat >= mv.escape.length - 1) line.visible = false; } }
        me.updateMatrixWorld(true); if (rod) { tip.set(...rodTip); rod.localToWorld(tip); } const L = line.geometry.attributes.position; L.setXYZ(0, tip.x, tip.y, tip.z); L.setXYZ(1, end.x, end.y, end.z); L.needsUpdate = true;
        const near = phase === 'land' && fish ? s[9] : 0; tgt.copy(phase === 'fly' ? bob.position : hook).lerp(HAND, near); tgt.y += phase === 'fly' ? 0 : size * .16; const r = phase === 'fly' ? 26 : (14 + size * (pt ? 1.75 : 1.2)) * (1 - near * .25); tgt.y -= phase === 'choose' ? r * (pt ? .3 : .25) : r * .04; v.set(r * .42, Math.max(5, r * .4) + (phase === 'fly' ? bob.position.y : 0), r).add(tgt.clone().setY(0)); v.x = Math.min(17 + near * 12, v.x + near * 5);
        ring.visible = splash < 1.2; if (ring.visible) { ring.position.set(0, .3, hook.z); ring.scale.setScalar(1 + splash * (8 + size)); ring.material.opacity = Math.max(0, 1 - splash / 1.2); }
        if (phase === 'fly' && u >= 1) { splash = 0; go('wait'); } else if (phase === 'wait' && at > .7) { say(at > 6 ? 'Loading' : ''); if (fish) { say('Bite!', '', '#ffe14a'); go('bite'); } }
        else if (phase === 'bite') { if (!fish) at = 0; else if (at >= runTime(f.c.moves.bite)) choose(); } else if (phase === 'choose') { left -= dt; U.time(Math.max(0, left / C.seconds)); if (left <= 0) reel(); } else if (phase === 'swim' && at > (still ? .4 : 1.7)) resolve(); else if (phase === 'show' && at > busy) choose();
        else if (phase === 'escape') { if (s.beat >= f.c.moves.escape.length - 1 && !land.gone) { land.gone = true; splash = 0; say('It got away', f.c.name + ' broke the line', '#ffb0a8'); } if (at > runTime(f.c.moves.escape) + .9) reset(); } else if (phase === 'land') { if (s[9] >= 1 && !land.done) { land.done = true; landed(); } if (at > runTime(f.c.moves.land) + 1.1) reset(); }
      }
    }
    if (pos.distanceTo(v) > 160 && phase !== 'fly') { pos.copy(v).add(new THREE.Vector3(0, 12, 14)); look.copy(tgt); } pos.lerp(v, k); look.lerp(tgt, k); if (ui > .12) { ui = 0; paint(); }
  }
  return { G, U, show: () => showTank(), load, tap, frame, cast, launch, reel, swim, buy, add, get phase() { return phase; }, get fish() { return f; }, set rng(x) { rng = x; }, enter() { on = true; reset(); }, leave() { reset(); on = false; U.close(); all.forEach(o => o.visible = false); } };
}
