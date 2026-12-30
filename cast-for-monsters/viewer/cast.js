// Playable casting loop: train, cast, catch, upgrade. Same maths as roblox/scripts/Casting.luau.
import { THREE } from './brick.js';
import { ZONES, LEN } from './world.js';
import { figure, sample } from './trainer.js';
export const gain = (D, g, reb) => D.gyms[g - 1][1] * (1 + reb * D.rebirth.bonus);
export const strength = (D, p, rod) => p * D.rods[rod - 1][1];
export function distance(D, s) {
  const R = D.reach, n = R.length - 1; if (s <= 1) return D.shore;
  for (let z = 0; z < n; z++) if (s < R[z + 1]) { const a = z ? D.length * z : D.shore; return a + (D.length * (z + 1) - a) * Math.log(s / R[z]) / Math.log(R[z + 1] / R[z]); }
  return D.length * n;
}
export const zoneAt = (D, d) => Math.min(D.reach.length - 1, Math.max(1, Math.floor(d / D.length) + 1));
export const timing = (D, o) => D.timing.find(q => o <= q[1]) || D.timing[D.timing.length - 1];
export const short = n => { const u = ['', 'K', 'M', 'B', 'T', 'Qa', 'Qi', 'Sx']; let i = 0; while (n >= 1000 && i < u.length - 1) { n /= 1000; i++; } return (n >= 100 ? n.toFixed(0) : n.toFixed(1).replace(/\.0$/, '')) + u[i]; };
export const zoneName = z => ZONES[z - 1]?.name || 'Zone ' + z;
const RAR = [['Common', 60, 1], ['Uncommon', 25, 4], ['Rare', 10, 20], ['Epic', 4, 75], ['Legendary', .9, 300], ['Secret', .1, 2500]];

export function game({ W, base, proto, D, MOVES, pads, ground, yard, setTank, setGym, PETS, $, still }) {
  const SLOT = 2, G = {}, P = pads[SLOT], A = P.yaw * Math.PI / 180, local = (x, y, z) => new THREE.Vector3(x, y, z).applyAxisAngle(new THREE.Vector3(0, 1, 0), A).add(new THREE.Vector3(P.x, ground, P.z)), F = figure(P.colour), me = F.root, SW = MOVES[0];
  const bob = new THREE.Mesh(new THREE.SphereGeometry(1.1, 12, 8), new THREE.MeshBasicMaterial({ color: '#ff3b4e' })), ring = new THREE.Mesh(new THREE.RingGeometry(.8, 1, 32).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#fff', transparent: true })), line = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3()]), new THREE.LineBasicMaterial({ color: '#fff' })); line.frustumCulled = false;
  const all = [me, bob, ring, line]; all.forEach(o => { o.visible = false; W.scene.add(o); });
  let phase = 'train', at = 0, aim = 0, hold = 0, rod, rodTip = [0, 8, 0], land, fish, taps = [], ui = 0, on = false, pump = 0; const bar = $('bar'), needle = $('needle'), v = new THREE.Vector3(), tgt = new THREE.Vector3(), tip = new THREE.Vector3();
  bar.style.background = (() => { const c = ['#2affe0', '#3ddc4a', '#ffd21f', '#ff3b4e'], s = []; let q = 0; D.timing.forEach((t, i) => { const w = Math.min(1, t[1]) * 50; s.unshift([50 - w, 50 - q, c[i]]); q = w; }); const L = s.map(([a, b, k]) => `${k} ${a}% ${b}%`), Rr = [...s].reverse().map(([a, b, k]) => `${k} ${100 - b}% ${100 - a}%`); return `linear-gradient(90deg,${[...L, ...Rr]})`; })();
  async function setRod(n) { const r = await proto('Rod' + n); if (n !== G.rod) return; rod = r.root.clone(); rodTip = r.tip; F.hold(rod); gymTo(G.gym); }
  const gymTo = (g, pop) => setGym(SLOT, g, pop, G.rod);
  function load(s) { Object.assign(G, { power: s.power, cash: s.cash, gym: s.gym, rod: s.rod, tank: s.tank, reb: s.rebirths, best: s.best + 1, fish: [...s.fish] }); setTank(SLOT, s.tank); setRod(s.rod); phase = 'train'; paint(true); }
  const income = () => G.fish.reduce((a, b) => a + b, 0), list = { gym: () => D.gyms, rod: () => D.rods, tank: () => D.tanks.map((c, i) => ['Tank', i + 3, c]) };
  function buy(k) { const n = list[k]()[G[k]]; if (!n || G.cash < n[2]) return; G.cash -= n[2]; G[k]++; k === 'gym' ? gymTo(G.gym, true) : k === 'rod' ? setRod(G.rod) : setTank(SLOT, G.tank, true); paint(true); }
  function rebirth() { const z = D.rebirth.first + G.reb; if (G.reb >= D.rebirth.max || G.best < z) return; G.reb++; G.power = 1; paint(true); }
  function press() { if (!on) return; if (phase === 'train') { phase = 'aim'; at = 0; aim = 0; } else if (phase === 'aim') { const o = Math.abs(Math.sin(at * 3.4)), t = timing(D, o), d = Math.max(D.shore, Math.min(D.length * (D.reach.length - 1), distance(D, strength(D, G.power, G.rod)) * t[2])); launch(d, t[0]); } paint(true); }
  function launch(d, name) {
    const z = zoneAt(D, d); let q = Math.random() * 100, r = RAR[0]; for (const k of RAR) { r = k; if ((q -= k[1]) < 0) break; } const inc = 25 ** (z - 1) * r[2];
    land = { d, name, z, r, inc, T: still ? .3 : 1 + d / 480 }; phase = 'fly'; at = 0;
    const pair = PETS[z - 1]; if (fish) { W.scene.remove(fish); fish = null; } if (pair) { const pick = r[0] === 'Common' ? pair[0] : pair[1][2] === r[0] ? pair[1] : null; if (pick) proto(pick[0] + '_Mini').then(m => { fish = m.root.clone(); fish.scale.setScalar(9 / m.len); fish.visible = false; W.scene.add(fish); }); }
  }
  function catchFish() { const cap = G.tank + 2, before = income(); G.fish = [...G.fish, land.inc].sort((a, b) => b - a).slice(0, cap); land.kept = income() > before; phase = 'land'; at = 0; G.best = Math.max(G.best, land.z); paint(true); }
  function tap(x, y) {
    if (!on || phase !== 'train') return; const now = performance.now(); taps = taps.filter(t => now - t < 1000); if (taps.length >= 4) return; taps.push(now); const g = gain(D, G.gym, G.reb) * D.tap; G.power += g; pump = 1;
    const e = document.createElement('span'); e.className = 'pop'; e.textContent = '+' + short(g); e.style.left = (x ?? innerWidth / 2) + 'px'; e.style.top = (y ?? innerHeight * .4) + 'px'; document.body.append(e); setTimeout(() => e.remove(), 700); paint();
  }
  function paint(full) {
    if (!on) return; const reach = distance(D, strength(D, G.power, G.rod)), z = zoneAt(D, reach), next = D.reach[z];
    if (phase === 'land') { $('name').textContent = `${Math.floor(land.d)} studs`; $('inc').textContent = `${land.name}! ${land.r[0]} catch, $${short(land.inc)}/s`; $('info').textContent = `${zoneName(land.z)}. ${land.kept ? 'Added to your tank' : 'Your tank is full of better fish'}`; }
    else if (phase === 'fly') { $('name').textContent = `${Math.floor(land.d * Math.min(1, at / land.T))} studs`; $('inc').textContent = land.name + '!'; $('info').textContent = ''; }
    else { $('name').textContent = `Power ${short(G.power)}`; $('inc').textContent = `$${short(G.cash)}, earning $${short(income())}/s`; $('info').textContent = `Reach ${Math.floor(reach)} studs, ${zoneName(z)}. ${z < D.reach.length - 1 ? `${zoneName(z + 1)} needs ${short(next / D.rods[G.rod - 1][1])} power` : 'Final zone'}`; }
    $('train').textContent = `Tap to train +${short(gain(D, G.gym, G.reb) * D.tap)}`; $('train').disabled = phase !== 'train'; $('cast').textContent = phase === 'aim' ? 'Release' : 'Cast'; $('cast').disabled = phase === 'fly' || phase === 'land'; bar.hidden = phase !== 'aim';
    for (const [k, l] of [['gym', 'Training zone'], ['rod', 'Rod'], ['tank', 'Tank']]) { const n = list[k]()[G[k]], b = $('up-' + k); b.disabled = !n || G.cash < n[2]; b.innerHTML = `<b>${l} ${G[k]}</b><small>${n ? `$${short(n[2])}: ${k === 'gym' ? short(n[1]) + '/s' : k === 'rod' ? 'x' + n[1] : n[1] + ' fish'}` : 'Max level'}</small>`; }
    const rz = D.rebirth.first + G.reb, b = $('up-reb'), mx = G.reb >= D.rebirth.max; b.disabled = mx || G.best < rz; b.innerHTML = `<b>Rebirth ${G.reb}</b><small>${mx ? 'Max' : G.best < rz ? 'Reach ' + zoneName(rz) : `Training x${G.reb + 2}`}</small>`;
  }
  function frame(dt, t, pos, look) {
    const k = 1 - Math.exp(-dt * (phase === 'fly' ? 7 : 3.4)), pt = innerWidth < innerHeight ? 1 : 0; at += dt; ui += dt; pump = Math.max(0, pump - dt * 5); G.cash += income() * dt; base.visible = true;
    const T = P.trainer; me.visible = phase !== 'train'; if (T) T.T.visible = phase === 'train';
    if (phase === 'train') { G.power += gain(D, G.gym, G.reb) * dt; if (T) T.update(still ? 0 : dt, 1 + pump * .9); bob.visible = line.visible = ring.visible = false; if (fish) fish.visible = false; tgt.copy(local(pt ? -20 : -19, pt ? -1 : -7, -17)); { const a = (MOVES[G.gym - 1].view + 4) * Math.PI / 180, d = pt ? 42 : 36; v.copy(local(-20 + Math.sin(a) * d, pt ? 15 : 12, -17 - Math.cos(a) * d)); } }
    else {
      me.position.set(0, 3, 1); me.rotation.y = 0; F.pose(sample(SW, phase === 'aim' ? .3 + Math.sin(at * 6) * .15 : Math.min(1.25, .6 + at)), SW);
      if (phase === 'aim') { needle.style.left = 50 + Math.sin(at * 3.4) * 50 + '%'; bob.visible = line.visible = ring.visible = false; tgt.set(0, pt ? 2 : -14, -30); v.set(pt ? 5 : 8, 15, pt ? 32 : 30); }
      else {
        const u = phase === 'fly' ? Math.min(1, at / land.T) : 1; bob.visible = line.visible = true; bob.position.set(0, u < 1 ? 11 * (1 - u) + Math.sin(u * Math.PI) * (10 + land.d * .1) : Math.sin(t * 4) * .3, 1 - (land.d + 1) * u);
        me.updateMatrixWorld(true); if (rod) { tip.set(...rodTip); rod.localToWorld(tip); } const L = line.geometry.attributes.position; L.setXYZ(0, tip.x, tip.y, tip.z); L.setXYZ(1, bob.position.x, bob.position.y, bob.position.z); L.needsUpdate = true;
        tgt.copy(bob.position); tgt.y -= pt ? 5 : 9; v.set(9, bob.position.y + 13, bob.position.z + 34); if (u >= 1 && phase === 'fly') catchFish();
        if (phase === 'land') { ring.visible = at < 1.2; ring.position.set(0, .3, bob.position.z); ring.scale.setScalar(1 + at * 14); ring.material.opacity = Math.max(0, 1 - at / 1.2); if (fish) { const h = Math.sin(Math.min(1, at / 1.6) * Math.PI); fish.visible = at < 1.6; fish.position.set(0, h * 13 - 1, bob.position.z); fish.rotation.set((at - .8) * 1.4, 1.9, 0); } if (at > 3) { phase = 'train'; paint(true); } }
      }
    }
    if (pos.distanceTo(v) > 160 && phase !== 'fly') { pos.copy(v).add(new THREE.Vector3(0, 12, 14)); look.copy(tgt); } pos.lerp(v, k); look.lerp(tgt, k); if (ui > .1) { ui = 0; paint(); }
  }
  $('cast').onclick = press; $('train').onclick = () => tap(); for (const k of ['gym', 'rod', 'tank']) $('up-' + k).onclick = () => buy(k); $('up-reb').onclick = rebirth;
  return { G, load, tap, frame, press, launch, get phase() { return phase; }, enter() { on = true; paint(true); }, leave() { on = false; phase = 'train'; all.forEach(o => o.visible = false); if (fish) fish.visible = false; } };
}
