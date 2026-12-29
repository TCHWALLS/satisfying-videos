// A running factory on the block grid. 1 unit = 1 stud, front of every machine = -Z at 0 turns, blocks are 4 studs.
import * as THREE from 'three';
const bin = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), CELL = 4;
const key = v => [v.x, v.y, v.z].map(a => Math.round(a * 4)).join();
const PAIRS = { out: 'in', liftAbove: 'liftBelow' };
const SPEED = 5, GAP = 2.3;
// what each machine makes: input good -> output good, how many, seconds. Makers have no input.
const JOBS = {
  OreDrill: [null, 'CopperOre', 1, 1.7], Crusher: ['CopperOre', 'CopperDust', 2, 1], AutoFurnace: ['CopperDust', 'CopperBar', 1, .8], AutoPress: ['CopperBar', 'CopperPlate', 1, .8],
  TreeFarm: [null, 'Log', 2, 5], AutoSawmill: ['Log', 'Planks', 2, 1.4], FishTrap: [null, 'CaughtFish', 1, 2.6], StoneMaker: [null, 'StoneChunk', 1, 3.6],
  CropHarvester: [null, 'WheatSheaf', 1, 1.8], Brewery: ['WheatSheaf', 'PotionVial', 1, 1.4],
};

// value of a list of [progress, value] keys at p
const along = (K, p) => { for (let i = 0; i < K.length; i++) if (p <= K[i][0]) { if (!i) return K[0][1]; const [a, x] = K[i - 1], [b, y] = K[i]; return b > a ? x + (y - x) * (p - a) / (b - a) : y; } return K[K.length - 1][1]; };

export class Factory {
  constructor(canvas, data) {
    this.data = data; this.t = 0; this.items = []; this.sold = 0; this.stored = 0; this.tier = 'Copper';
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    this.gl.shadowMap.enabled = true; this.gl.shadowMap.type = THREE.PCFShadowMap;
    const s = this.scene = new THREE.Scene(); s.background = new THREE.Color('#8fd0f5'); s.fog = new THREE.Fog('#8fd0f5', 130, 260);
    this.cam = new THREE.PerspectiveCamera(32, 16 / 9, 1, 600);
    const sun = new THREE.DirectionalLight(0xfff2d8, 2); sun.position.set(10, 80, -45); sun.target.position.set(-22, 0, 22); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096);
    Object.assign(sun.shadow.camera, { left: -66, right: 66, top: 50, bottom: -50, near: 5, far: 190 }); sun.shadow.bias = -0.0008;
    s.add(new THREE.HemisphereLight(0xffffff, 0x9a8fae, 1.6), sun, sun.target);
    this.palette = data.palette.map(h => new THREE.Color('#' + h));
    this.solid = new THREE.MeshLambertMaterial({ vertexColors: true });
    this.glowing = new THREE.MeshBasicMaterial({ vertexColors: true });
    this.glass = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: .3, depthWrite: false });
    this.geo = {}; this.machines = []; this.trims = [];
    this.island(); this.crops();
    for (const l of data.layout) this.place(...l);
    this.link(); this.cables(); this.person(); this.grid();
  }
  geometry(id, p, tier) {
    if (this.geo[id]) return this.geo[id];
    const v = new Int16Array(bin(p.v)), c = new Uint16Array(bin(p.c)), g = new THREE.BufferGeometry(), pos = Float32Array.from(v, a => a / 256), col = new Float32Array(v.length), base = this.data.tiers.Copper;
    c.forEach((k, i) => { let q = this.palette[k]; if (tier) { const n = base.indexOf(this.data.palette[k]); if (n >= 0) q = new THREE.Color('#' + this.data.tiers[tier][n]); } for (let j = 0; j < 3; j++) col.set([q.r, q.g, q.b], i * 9 + j * 3); });
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
    return this.geo[id] = g;
  }
  // ---- placing on the grid: the same sums as MachinePlacement.lua
  place(name, x, y, z, turns) {
    const info = this.data.info[name], [w, h, d] = info.cells, sw = turns % 2 ? d : w, sd = turns % 2 ? w : d, root = new THREE.Group(), parts = {};
    root.position.set((x + sw / 2) * CELL - 2, y * CELL, (z + sd / 2) * CELL - 2); root.rotation.y = turns * Math.PI / 2;
    for (const p of this.data.models[name]) {
      const glow = p.n.endsWith('Glow'), glass = p.n === 'Glass', trim = p.n === 'Trim', m = new THREE.Mesh(this.geometry(name + p.n, p, trim && 'Copper'), glow ? this.glowing : glass ? this.glass : this.solid);
      m.position.set(...p.at); m.castShadow = !glow && !glass; m.receiveShadow = !glow; root.add(m); parts[p.n] = m; m.userData.home = m.position.clone();
      if (trim) this.trims.push([m, name + p.n, p]);
      if (p.n === 'Liquid' && x < -9 && x > -13) m.material = new THREE.MeshBasicMaterial({ color: '#ff7a26' });
    }
    this.scene.add(root); root.updateMatrixWorld();
    const ports = info.ports.map(p => ({ k: p.k, at: V(...p.at).applyAxisAngle(UP, root.rotation.y).add(root.position), f: V(...p.f).applyAxisAngle(UP, root.rotation.y).round() }));
    const m = { name, info, root, parts, ports, cell: [x, y, z], size: [sw, h, sd], q: 0, clock: 0, jobs: 0, kick: 0, out: 0, line: [], turn: 0, phase: this.machines.length * .37 };
    root.traverse(o => o.userData.machine = m); this.machines.push(m); return m;
  }
  link() {
    const at = {}; for (const m of this.machines) for (const p of m.ports) (at[key(p.at)] ||= []).push([m, p]);
    this.links = 0;
    for (const m of this.machines) for (const p of m.ports) {
      const want = PAIRS[p.k]; if (!want) continue;
      const hit = at[key(p.at)].find(([o, q]) => q.k === want && key(q.f) === key(p.f.clone().negate()));
      if (hit) { p.to = hit[0]; p.port = hit[1]; this.links++; continue; }
      // a belt that ends in mid-air drops into a hopper underneath
      const spot = p.at.clone().addScaledVector(p.f, 2); let best = null;
      for (const o of this.machines) for (const q of o.ports) if (q.k === 'drop' && Math.hypot(q.at.x - spot.x, q.at.z - spot.z) < .1 && q.at.y < spot.y) best = [o, q];
      if (best) { p.to = best[0]; p.port = best[1]; p.fall = true; }
    }
    for (const m of this.machines) if (m.name === 'LiftBottom') { m.shaft = [m]; for (let n = m; (n = n.ports.find(p => p.k === 'liftAbove')?.to);) m.shaft.push(n); m.ready = true; }
    this.sender = this.machines.find(m => m.name === 'ItemSender'); this.receiver = this.machines.find(m => m.name === 'ItemReceiver');
  }
  isBelt(m) { return /^(Conveyor|Splitter|Merger|Sorter|Lift|Hopper)/.test(m.name); }
  // the path an item takes through a belt piece: points in studs
  path(m, from, to, fallFrom) {
    const a = from.at.clone(), b = to.at.clone(), mid = V(m.root.position.x, 0, m.root.position.z);
    if (m.name === 'Hopper') return [fallFrom.clone(), fallFrom.clone().lerp(V(mid.x, fallFrom.y, mid.z), .6).add(V(0, -.5, 0)), V(mid.x, b.y, mid.z), b];
    if (m.name === 'ConveyorRamp') return [a, b];
    mid.y = from.k === 'liftBelow' ? b.y : a.y; return [a, mid, b];
  }
  spawn(kind, m, port, from) {
    const mesh = new THREE.Mesh(this.geometry('good' + kind, this.data.goods[kind][0]), this.solid); mesh.castShadow = mesh.receiveShadow = true; this.scene.add(mesh);
    const it = { kind, mesh, face: 0 }; this.items.push(it); this.enter(it, m, port, from); return it;
  }
  room(m) { if (m.shaft) return m.ready; return !m.line.length || m.line[m.line.length - 1].s >= GAP; }
  exit(m) {
    const outs = m.ports.filter(p => (p.k === 'out' || p.k === 'liftAbove') && p.to); if (!outs.length) return null;
    return outs[m.turn++ % outs.length];
  }
  enter(it, m, port, from) {
    it.m = m; it.s = 0; it.to = this.exit(m); it.p = this.path(m, port, it.to || port, from); it.d = [0]; for (let i = 1; i < it.p.length; i++) it.d.push(it.d[i - 1] + it.p[i].distanceTo(it.p[i - 1])); m.line.push(it);
  }
  accepts(m, kind) { return JOBS[m.name]?.[0] === kind ? m.q < 4 : /StorageHub|AutoSeller|ItemSender/.test(m.name); }
  take(m, it) {
    it.m.line.splice(it.m.line.indexOf(it), 1); this.scene.remove(it.mesh); this.items.splice(this.items.indexOf(it), 1);
    if (m.name === 'AutoSeller') { this.sold++; m.kick = 1.2; } else if (m.name === 'StorageHub') { this.stored++; m.kick = 1.2; } else if (m === this.sender) { (this.sent ||= []).push([it.kind, 1]); } else m.q++;
  }
  step(dt) {
    this.t += dt;
    for (const m of this.machines) {
      const job = JOBS[m.name], outP = m.ports.find(p => p.k === 'out');
      if (job) {
        // works only with something to work on and somewhere to put it
        const secs = m.info.secs || job[3]; m.on = m.clock > 0 || (!job[0] || m.q > 0) && m.out < 3;
        if (m.on) { m.clock += dt; if (m.clock >= secs) { m.clock = 0; m.jobs++; if (job[0]) m.q--; m.out += job[2]; m.on = (!job[0] || m.q > 0) && m.out < 3; } }
        if (m.out > 0 && outP.to && this.room(outP.to)) { m.out--; this.spawn(job[1], outP.to, outP.port); }
      } else if (/StorageHub|AutoSeller/.test(m.name)) { m.kick = Math.max(0, m.kick - dt); m.on = m.kick > 0; } else m.on = true;
      if (m.shaft) this.lift(m, dt);
      if (m === this.receiver && this.sent?.length) { this.sent.forEach(q => q[1] -= dt); if (this.sent[0][1] <= 0 && this.room(outP.to)) this.spawn(this.sent.shift()[0], outP.to, outP.port); }
      this.animate(m, dt);
    }
    for (const it of [...this.items]) {
      const m = it.m, i = m.line.indexOf(it), end = it.d[it.d.length - 1], ahead = i > 0 ? m.line[i - 1].s - GAP : Infinity, v = m.name === 'Hopper' ? 11 : SPEED;
      it.s = Math.max(it.s, Math.min(it.s + v * dt, ahead, end));
      if (it.s >= end - 1e-6 && it.to) {
        const n = it.to.to; if (this.isBelt(n)) { if (this.room(n)) { m.line.splice(m.line.indexOf(it), 1); this.enter(it, n, it.to.port, it.to.fall ? it.p[it.p.length - 1] : null); } }
        else if (this.accepts(n, it.kind)) { this.take(n, it); continue; }
      }
      let k = 1; while (k < it.d.length - 1 && it.s > it.d[k]) k++;
      const a = it.p[k - 1], b = it.p[k], u = (it.s - it.d[k - 1]) / (it.d[k] - it.d[k - 1] || 1); it.mesh.position.lerpVectors(a, b, u);
      if (it.m.name === 'ConveyorRamp') it.mesh.position.y += .12;
      const dx = b.x - a.x, dz = b.z - a.z; if (Math.hypot(dx, dz) > .5) { const w = Math.atan2(-dz, dx); let e = w - it.face; e = Math.atan2(Math.sin(e), Math.cos(e)); it.face += e * Math.min(1, dt * 9); } it.mesh.rotation.y = it.face;
    }
    if (this.crop) for (const c of this.crop) { c.age = Math.min(1, c.age + dt / 9); const h = this.harvester; if (h) { const a = Math.atan2(c.z - h.root.position.z, c.x - h.root.position.x), r = -h.root.children.find(k => k === h.parts.Arms).rotation.y; const e = ((a - r) % (Math.PI / 2) + Math.PI / 2) % (Math.PI / 2); if (e < .12 && c.age >= 1) c.age = .15; } c.g.scale.y = c.age; }
  }
  // the same sums as MachineMotion.lua: `on` = has work, p = how far the job is (0-1)
  animate(m, dt) {
    const p = m.info.secs ? Math.min(1, m.clock / m.info.secs) : 0; if (m.on) m.time = (m.time ?? m.phase) + dt; const t = m.time ?? m.phase;
    for (const [n, a] of Object.entries(m.info.anim)) {
      const o = m.parts[n]; if (!o || a.lift) continue; o.position.copy(o.userData.home);
      if (a.show) o.visible = m.on && p >= a.show[0] && p < a.show[1];
      if (a.spin && (!a.during || p >= a.during[0] && p < a.during[1])) o.setRotationFromAxisAngle(V(...a.spin[0]), t * a.spin[1] * Math.PI * 2);
      if (a.swing) o.setRotationFromAxisAngle(V(...a.swing[0]), Math.sin(t / a.swing[2] * Math.PI * 2) * a.swing[1] * Math.PI / 180);
      if (a.tip) o.setRotationFromAxisAngle(V(...a.tip[0]), along(a.tip[1], p) * Math.PI / 180);
      if (a.slide) o.position.addScaledVector(V(...a.slide[0]), a.slide[1] * (1 - Math.cos(t / a.slide[2] * Math.PI * 2)) / 2);
      if (a.move) { const K = a.move[1]; let v = along(K, p); if (a.alternate && m.jobs % 2) v = K[K.length - 1][1] - v; o.position.addScaledVector(V(...a.move[0]), v); }
      if (a.grow) o.scale.setScalar(along(a.grow, p));
      if (a.stretch) o.scale.x = Math.max(.001, along(a.stretch[1], p));
      if (a.pulse) o.scale.setScalar(1 + Math.sin(t * 5) * a.pulse * .5);
    }
  }
  // one item at a time: the platform carries it up the shaft, then comes back down
  lift(b, dt) {
    const o = b.parts.Platform, home = o.userData.home.y, it = b.shaft.flatMap(m => m.line).find(i => Math.hypot(i.mesh.position.x - b.root.position.x, i.mesh.position.z - b.root.position.z) < .3);
    if (it) o.position.y = Math.max(home, it.mesh.position.y - b.root.position.y - .25); else if (!b.shaft.some(m => m.line.length)) o.position.y = Math.max(home, o.position.y - dt * 9);
    b.ready = o.position.y <= home + .05 && !b.shaft.some(m => m.line.length);
  }
  setTier(t) { this.tier = t; for (const [m, id, p] of this.trims) m.geometry = this.geometry(id + t, p, t); }
  // ---- surroundings
  tile(n) {
    const f = b => { const t = new THREE.TextureLoader().load('data:image/png;base64,' + b); t.magFilter = THREE.NearestFilter; t.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshLambertMaterial({ map: t }); };
    const [s, t] = this.data.tiles[n], a = f(s), b = s === t ? a : f(t), c = n === 'MeadowGrass' ? f(this.data.tiles.Dirt[0]) : a; return [a, a, b, c, a, a];
  }
  island() {
    // cells seen from the front: x right, y back, z up
    const B = {}, set = (x, y, z, m) => m ? B[[x, y, z]] = m : delete B[[x, y, z]];
    const r = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5; return s - Math.floor(s); };
    for (let x = -9; x <= 20; x++) for (let y = -2; y <= 13; y++) {
      const e = Math.min(x + 9, 20 - x, y + 2, 13 - y); if (e === 0 && r(x, y) < .55 || (Math.min(x + 9, 20 - x) < 2 && Math.min(y + 2, 13 - y) < 2)) continue;
      const deep = 2 + Math.round(e * .55 + r(y, x) * 1.4); for (let k = 0; k < deep; k++) set(x, y, -1 - k, k === 0 ? 'MeadowGrass' : k < 2 ? 'Dirt' : 'Stone');
    }
    for (const x of [0, 1]) { set(x, -2, -1); set(x, -1, -1); for (const y of [0, 1]) for (const z of [-1, -2]) set(x, y, z, 'CopperOre'); }
    for (let x = -8; x <= -5; x++) for (let y = 2; y <= 5; y++) { set(x, y, -1); set(x, y, -2, 'Sand'); set(x, y, -3, 'Stone'); }
    for (const x of [-4, -3]) { set(x, 3, -1); set(x, 3, -2, 'Stone'); }
    for (const x of [9, 10]) for (const y of [9, 10]) { set(x, y, -1); set(x, y, -2, 'Basalt'); }
    for (const y of [8, 9, 10]) for (const x of [-6, -5, -4]) if (B[[x, y, -1]]) set(x, y, -1, 'PackedDirt');
    for (const x of [4, 5, 6, 7]) { set(x, 8, 1, 'OakPlanks'); if (x === 4 || x === 7) set(x, 8, 0, 'StoneBrick'); }
    this.blocks = B; const by = {}; for (const [k, m] of Object.entries(B)) (by[m] ||= []).push(k.split(',').map(Number));
    const box = new THREE.BoxGeometry(CELL, CELL, CELL), M = new THREE.Matrix4();
    for (const [m, L] of Object.entries(by)) { const g = new THREE.InstancedMesh(box, this.tile(m), L.length); L.forEach(([x, y, z], i) => g.setMatrixAt(i, M.makeTranslation(-x * CELL, z * CELL + 2, y * CELL))); g.castShadow = g.receiveShadow = true; g.frustumCulled = false; this.scene.add(g); }
    const pool = (x0, y0, w, d, h, mat) => { const g = new THREE.Mesh(new THREE.BoxGeometry(w * CELL - .02, h, d * CELL - .02), mat); g.position.set(-(x0 + (w - 1) / 2) * CELL, -CELL + h / 2, (y0 + (d - 1) / 2) * CELL); g.receiveShadow = true; this.scene.add(g); };
    pool(-8, 2, 4, 4, 1.25, new THREE.MeshLambertMaterial({ color: '#3f9bee', transparent: true, opacity: .8 })); pool(9, 9, 2, 2, 3, new THREE.MeshBasicMaterial({ color: '#ff7a26' }));
  }
  crops() {
    this.crop = []; const stem = new THREE.MeshLambertMaterial({ color: '#7fbf3f' }), ear = new THREE.MeshLambertMaterial({ color: '#ffd83a' }), S = new THREE.BoxGeometry(.25, 2, .25), E = new THREE.BoxGeometry(.5, 1, .5), busy = new Set(['-5,9', '-5,8', '-4,10']);
    for (let x = -6; x <= -4; x++) for (let y = 8; y <= 10; y++) { if (busy.has(x + ',' + y)) continue; const g = new THREE.Group(); g.position.set(-x * CELL, 0, y * CELL);
      for (const a of [-1.25, -.25, .75]) for (const b of [-1, 0, 1]) { const s = new THREE.Mesh(S, stem), e = new THREE.Mesh(E, ear); s.position.set(a + .125, 1, b); e.position.set(a + .125, 2.25, b); s.castShadow = e.castShadow = true; g.add(s, e); }
      this.scene.add(g); this.crop.push({ g, x: -x * CELL, z: y * CELL, age: ((x * 3 + y * 5) % 7 + 7) % 7 / 7 * .8 + .2 }); }
    this.crop.length && queueMicrotask(() => this.harvester = this.machines.find(m => m.name === 'CropHarvester'));
  }
  cables() {
    const poles = this.machines.filter(m => m.name === 'PowerPole'), pts = [], top = p => p.root.position.clone().add(V(0, 11.1, 0));
    const wire = (a, b, sag) => { const n = Math.ceil(a.distanceTo(b) * 4.2); for (let i = 0; i <= n; i++) { const u = i / n, p = a.clone().lerp(b, u); p.y -= sag * 4 * u * (1 - u); pts.push(p.multiplyScalar(4).floor().addScalar(.5).divideScalar(4)); } };
    const inn = [poles[0]], out = poles.slice(1);
    while (out.length) { let best = [1e9]; for (const a of inn) for (const b of out) { const d = a.root.position.distanceTo(b.root.position); if (d < best[0]) best = [d, a, b]; } const [d, a, b] = best; wire(top(a), top(b), Math.min(2, d * .06)); inn.push(b); out.splice(out.indexOf(b), 1); }
    for (const m of this.machines) for (const p of m.ports) if (p.k === 'power' || p.k === 'powerOut') { if (m.name === 'Battery' && p.k === 'powerOut') continue; const q = poles.reduce((a, b) => a.root.position.distanceTo(p.at) < b.root.position.distanceTo(p.at) ? a : b); if (q.root.position.distanceTo(p.at) < 26) wire(top(q), p.at.clone().addScaledVector(p.f, .1), .6); }
    const g = new THREE.InstancedMesh(new THREE.BoxGeometry(.25, .25, .25), new THREE.MeshLambertMaterial({ color: '#33304a' }), pts.length), M = new THREE.Matrix4(); pts.forEach((p, i) => g.setMatrixAt(i, M.makeTranslation(p.x, p.y, p.z))); g.castShadow = true; g.frustumCulled = false; this.scene.add(g);
  }
  person() {
    const g = new THREE.Group(), b = (w, h, d, x, y, z, c) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshLambertMaterial({ color: c })); m.position.set(x, y, z); m.castShadow = true; g.add(m); };
    for (const s of [-1, 1]) { b(.96, 2, 1, s * .5, 1, 0, '#3b4a78'); b(.9, 2, 1, s * 1.5, 3, 0, '#f2c9a5'); b(.22, .3, .06, s * .28, 4.75, -.62, '#2a1d1a'); } b(2, 2, 1, 0, 3, 0, '#e8503a'); b(1.2, 1.2, 1.2, 0, 4.6, 0, '#f2c9a5'); b(1.4, .5, 1.4, 0, 5.3, 0, '#5a3b26');
    g.position.set(-11, 0, -4.5); g.rotation.y = .35; this.scene.add(g);
  }
  grid() {
    const g = this.overlay = new THREE.Group(), P = [], Q = [], edge = (L, a, b) => L.push(...a, ...b);
    for (const m of this.machines) { const [x, y, z] = m.cell, [w, h, d] = m.size, e = .03, X = i => (x + i) * CELL - 2 + (i ? e : -e), Y = i => (y + i) * CELL + (i ? e : 0), Z = i => (z + i) * CELL - 2 + (i ? e : -e);
      for (const [a, b] of [[0, 0], [w, 0], [0, h], [w, h]]) edge(P, [X(a), Y(b), Z(0)], [X(a), Y(b), Z(d)]); for (const [a, b] of [[0, 0], [w, 0], [0, d], [w, d]]) edge(P, [X(a), Y(0), Z(b)], [X(a), Y(h), Z(b)]); for (const [a, b] of [[0, 0], [h, 0], [0, d], [h, d]]) edge(P, [X(0), Y(a), Z(b)], [X(w), Y(a), Z(b)]); }
    for (const k of Object.keys(this.blocks)) { const [x, y, z] = k.split(',').map(Number); if (z !== -1) continue; const a = -x * CELL - 2, c = y * CELL - 2, h = .04; edge(Q, [a, h, c], [a + 4, h, c]); edge(Q, [a, h, c], [a, h, c + 4]); edge(Q, [a + 4, h, c + 4], [a, h, c + 4]); edge(Q, [a + 4, h, c + 4], [a + 4, h, c]); }
    for (const [L, c, o] of [[P, '#ffffff', 1], [Q, '#1d4a1f', .55]]) { const q = new THREE.BufferGeometry(); q.setAttribute('position', new THREE.Float32BufferAttribute(L, 3)); g.add(new THREE.LineSegments(q, new THREE.LineBasicMaterial({ color: c, transparent: o < 1, opacity: o }))); }
    g.visible = false; this.scene.add(g);
  }
  pick(nx, ny) {
    const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(nx, ny), this.cam);
    return r.intersectObjects(this.machines.map(m => m.root), true)[0]?.object.userData.machine;
  }
  view(target, yaw, pitch, dist) {
    const fit = Math.max(1, 1.62 / this.cam.aspect), d = dist * fit; this.cam.position.set(target.x + Math.sin(yaw) * Math.cos(pitch) * d, target.y + Math.sin(pitch) * d, target.z - Math.cos(yaw) * Math.cos(pitch) * d); this.cam.lookAt(target);
    this.scene.fog.near = d + 60; this.scene.fog.far = d + 260;
  }
  draw() { this.gl.render(this.scene, this.cam); }
  size(w, h, dpr = 1) { this.gl.setPixelRatio(dpr); this.gl.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); }
}
export const at = (x, y, z) => V(-x * CELL, z * CELL, y * CELL);
