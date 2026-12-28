// Arena, models, particles and timing for the boss attack viewer. Front of every boss = -Z, 1 unit = 1 stud.
import * as THREE from 'three';
const bin = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer;
const V = (x, y, z) => new THREE.Vector3(x, y, z);
const NAV = 19, CELL = 4;
export const smooth = u => u <= 0 ? 0 : u >= 1 ? 1 : u * u * (3 - 2 * u);

export class Stage {
  constructor(canvas, data) {
    this.data = data;
    this.gl = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    this.gl.shadowMap.enabled = true;
    this.gl.shadowMap.type = THREE.PCFShadowMap;
    this.scene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(38, 16 / 9, 1, 400);
    this.hemi = new THREE.HemisphereLight(0xffffff, 0x9a8fae, 1.55);
    this.sun = new THREE.DirectionalLight(0xfff2d8, 1.9);
    this.sun.position.set(26, 52, -30);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    Object.assign(this.sun.shadow.camera, { left: -44, right: 44, top: 44, bottom: -44, near: 5, far: 130 });
    this.sun.shadow.bias = -0.0012;
    this.scene.add(this.hemi, this.sun, this.sun.target);
    this.sun.target.position.set(0, 0, -8);
    this.palette = data.palette.map(h => new THREE.Color('#' + h));
    this.solid = new THREE.MeshLambertMaterial({ vertexColors: true });
    this.glowing = new THREE.MeshBasicMaterial({ vertexColors: true });
    this.glass = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true, opacity: 0.55 });
    this.geo = {};
    this.live = [];
    this.makeParticles();
    this.makePlayer();
    this.mats = {
      ring: this.pixelTex((x, y) => { const d = Math.hypot(x - 7.5, y - 7.5); return d < 8 && d > 6.2; }),
      disc: this.pixelTex((x, y) => Math.hypot(x - 7.5, y - 7.5) < 7.6), bar: this.pixelTex(() => true),
    };
    this.t = 0; this.follow = [0, 0, 0, 0];
  }
  pixelTex(f) {
    const c = document.createElement('canvas'); c.width = c.height = 16; const g = c.getContext('2d'); g.fillStyle = '#fff';
    for (let y = 0; y < 16; y++) for (let x = 0; x < 16; x++) if (f(x, y)) g.fillRect(x, y, 1, 1);
    const t = new THREE.CanvasTexture(c); t.magFilter = t.minFilter = THREE.NearestFilter; return t;
  }
  tileMat(b64) {
    const t = new THREE.TextureLoader().load('data:image/png;base64,' + b64); t.magFilter = THREE.NearestFilter; t.colorSpace = THREE.SRGBColorSpace;
    return new THREE.MeshLambertMaterial({ map: t });
  }
  // ---- models
  geometry(key, p) {
    if (this.geo[key]) return this.geo[key];
    const v = new Int16Array(bin(p.v)), c = new Uint16Array(bin(p.c)), g = new THREE.BufferGeometry();
    const pos = new Float32Array(v.length), col = new Float32Array(v.length);
    for (let i = 0; i < v.length; i++) pos[i] = v[i] / 256;
    c.forEach((k, i) => { const q = this.palette[k]; for (let j = 0; j < 3; j++) col.set([q.r, q.g, q.b], i * 9 + j * 3); });
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals();
    return this.geo[key] = g;
  }
  model(name) {
    const root = new THREE.Group(), nodes = {}, home = {}, list = this.data.models[name];
    for (const p of list) {
      const glow = p.n.endsWith('Glow'), m = new THREE.Mesh(this.geometry(name + p.n, p), glow ? this.glowing : p.n.endsWith('Glass') ? this.glass : this.solid);
      m.castShadow = !glow; m.receiveShadow = !glow; nodes[p.n] = m; home[p.n] = V(...p.at);
    }
    for (const p of list) (p.p ? nodes[p.p] : root).add(nodes[p.n]);
    for (const p of list) { nodes[p.n].position.copy(home[p.n]); if (p.p) nodes[p.n].position.sub(home[p.p]); nodes[p.n].userData.home = nodes[p.n].position.clone(); }
    return { root, nodes };
  }
  setBoss(info) {
    this.info = info; this.attack = null;
    if (this.boss) this.scene.remove(this.boss.root);
    if (this.floor) this.scene.remove(this.floor);
    this.boss = this.model(info.id); this.scene.add(this.boss.root);
    const [side, top] = this.data.tiles[info.floor], a = this.tileMat(side), b = this.tileMat(top);
    this.floor = new THREE.InstancedMesh(new THREE.BoxGeometry(CELL, CELL, CELL), [a, a, b, a, a, a], NAV * NAV);
    this.floor.receiveShadow = true; this.floor.frustumCulled = false; this.scene.add(this.floor);
    this.scene.background = new THREE.Color(info.sky);
    this.scene.fog = new THREE.Fog(info.sky, 75, 150);
    this.hemi.intensity = info.light ?? 1.55; this.sun.intensity = info.sun ?? 1.9;
    this.reset();
  }
  makePlayer() {
    const g = this.player = new THREE.Group(), L = this.limbs = {}, m = c => new THREE.MeshLambertMaterial({ color: c });
    const box = (n, w, h, d, c, x, y, parent = g) => {
      const q = new THREE.Group(), k = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), c); k.position.y = -h / 2; k.castShadow = true; q.position.set(x, y, 0); q.add(k); parent.add(q); L[n] = q; return q;
    };
    const skin = m('#f2c9a5'), shirt = m('#2f7fe0'), pants = m('#39405a');
    box('torso', 2, 2, 1, shirt, 0, 4); box('legL', .92, 2, .95, pants, -.5, 2); box('legR', .92, 2, .95, pants, .5, 2); box('armL', .9, 2, .9, skin, -1.5, 3.95); box('armR', .9, 2, .9, skin, 1.5, 3.95);
    const h = new THREE.Mesh(new THREE.CylinderGeometry(.62, .62, 1.2, 20), skin); h.position.y = 4.62; h.castShadow = true; g.add(h);
    const hair = new THREE.Mesh(new THREE.CylinderGeometry(.68, .68, .5, 20), m('#6b4128')); hair.position.y = 5.1; g.add(hair);
    this.scene.add(g);
  }
  makeParticles() {
    this.maxP = 700; this.parts = [];
    this.pm = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial(), this.maxP);
    this.pm.frustumCulled = false; this.pm.castShadow = false;
    for (let i = 0; i < this.maxP; i++) this.pm.setColorAt(i, new THREE.Color(1, 1, 1));
    this.scene.add(this.pm);
  }
  rnd(a = 0, b = 1) { this.seed = (this.seed * 16807) % 2147483647; return a + (b - a) * (this.seed / 2147483647); }

  // ---- timeline
  reset() {
    for (const l of this.live) this.scene.remove(l.o);
    this.live = []; this.parts = []; this.t = 0; this.prev = -1e-6; this.seed = 12345; this.shakeAmt = 0; this.gone = {}; this.hits = []; this.lastMe = null;
    this.pose();
  }
  play(attack) { this.attack = attack; this.reset(); }
  step(dt) {
    this.prev = this.t === 0 ? -1e-6 : this.t; this.t += dt; this.dt = dt; this.clock = (this.clock || 0) + dt;
    this.pose();
    for (const l of [...this.live]) {
      l.age += dt; const u = Math.min(1, l.age / l.dur); l.fn(l.o, u, l.age);
      if (u >= 1) { l.end && l.end(l.o); this.scene.remove(l.o); this.live.splice(this.live.indexOf(l), 1); }
    }
    this.checkHits();
    this.stepParticles(dt); this.stepFloor(dt);
    this.shakeAmt *= Math.exp(-dt * 6);
  }
  pose() {
    if (!this.boss) return;
    const N = this.boss.nodes; this.off = {}; this.me_ = { x: 0, y: 0, z: -21, ry: 0, lean: 0 };
    this.info.idle(this, this.t); if (this.attack) this.attack.run(this, this.t);
    for (const n in N) {
      const o = this.off[n], k = N[n], h = k.userData.home; if (n.endsWith('Glow') || n.endsWith('Glass')) continue;
      if (!o) { k.position.copy(h); k.rotation.set(0, 0, 0); k.scale.setScalar(1); continue; }
      k.position.set(h.x + o.x, h.y + o.y, h.z + o.z); k.rotation.set(o.rx, o.ry, o.rz, 'YXZ'); k.scale.setScalar(o.s);
    }
    const r = this.off.root || { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0 }; this.boss.root.position.set(r.x, r.y, r.z); this.boss.root.rotation.set(r.rx, r.ry, r.rz, 'YXZ');
    this.boss.root.updateMatrixWorld(true);
    // player: run cycle comes from how far they moved
    const m = this.me_, g = this.player, d = this.lastMe ? Math.hypot(m.x - this.lastMe.x, m.z - this.lastMe.z) : 0, run = Math.min(1, d / ((this.dt || .03) * 9));
    this.lastMe = { ...m }; const w = Math.sin(this.t * 16) * run; const face = run > .3 && this.lastDir ? this.lastDir : 0;
    g.position.set(m.x, m.y, m.z); g.rotation.y = Math.atan2(m.x - r.x, m.z - r.z) + Math.PI + face; g.rotation.y = Math.atan2(r.x - m.x, r.z - m.z);
    const L = this.limbs, air = m.y > .3; L.legL.rotation.x = air ? -.7 : w; L.legR.rotation.x = air ? .5 : -w; L.armL.rotation.x = air ? 2.6 : -w; L.armR.rotation.x = air ? 2.6 : (m.aim ? -1.5 : w);
  }
  /** keyframes: k(t0,v0, t1,v1, ...) eased between, held outside */
  k(...a) {
    const t = this.t; if (t <= a[0]) return a[1];
    for (let i = 2; i < a.length; i += 2) if (t <= a[i]) return a[i - 1] + (a[i + 1] - a[i - 1]) * smooth((t - a[i - 2]) / (a[i] - a[i - 2]));
    return a[a.length - 1];
  }
  /** offsets for one part; values add up */
  p(name, add) {
    if (name !== 'root' && !this.boss.nodes[name]) throw Error('no part ' + name);
    const o = this.off[name] || (this.off[name] = { x: 0, y: 0, z: 0, rx: 0, ry: 0, rz: 0, s: 1 }); for (const q in add) o[q] = q === 's' ? o[q] * add[q] : o[q] + add[q]; return o;
  }
  at(t, fn) { if (this.prev < t && this.t >= t) fn(); }
  every(a, b, gap, fn) { let i = 0; for (let t = a; t <= b + 1e-6; t += gap, i++) { const n = i; this.at(t, () => fn(n)); } }
  me(o) { Object.assign(this.me_, o); }
  hop(t0, h = 6, d = .7) { const u = (this.t - t0) / d; if (u > 0 && u < 1) this.me_.y += 4 * h * u * (1 - u); }
  wp(part, x = 0, y = 0, z = 0) { return this.boss.nodes[part].localToWorld(V(x, y, z)); }

  // ---- things that appear
  prop(name, dur, fn, end) { const o = this.model(name).root, g = new THREE.Group(); g.add(o); this.scene.add(g); const l = { o: g, dur, fn, end, age: 0 }; this.live.push(l); fn(g, 0, 0); return g; }
  shoot(name, a, b, dur, { arc = 0, scale = 1, spin = 0, face = true, trail, hit, safe } = {}) {
    const from = a.clone(), to = b.clone(); let last = from.clone();
    const g = this.prop(name, dur, (o, u, age) => {
      const p = from.clone().lerp(to, u); p.y += 4 * arc * u * (1 - u); o.scale.setScalar(scale * Math.min(1, .3 + age * 8));
      const q = Math.min(1, u + .02), n = from.clone().lerp(to, q); n.y += 4 * arc * q * (1 - q); o.position.copy(p);
      if (face && n.distanceTo(p) > 1e-4) { o.lookAt(n); o.children[0].rotation.y = Math.PI; }
      if (spin) o.children[0].rotation.z = age * spin;
      if (trail && u > 0) this.burst(p.x, p.y, p.z, 1, trail, 1.5, .5, .5, .5);
      last.copy(p);
    }, o => hit && hit(to)); this.live.find(l => l.o === g).hit = { shot: safe ? 0 : .75, n: name }; return g;
  }
  flat(tex, color, op) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: tex, color, transparent: true, opacity: op, depthWrite: false })); m.rotation.x = -Math.PI / 2; return m; }
  /** ground warning that fills up, then the hit lands */
  mark(x, z, r, dur, color = '#ff2d2d') {
    const g = new THREE.Group(), a = this.flat(this.mats.ring, color, .95), b = this.flat(this.mats.disc, color, .5); g.add(a, b); a.scale.setScalar(r * 2); a.position.y = .1; b.position.y = .07; g.position.set(x, 0, z); this.scene.add(g);
    this.live.push({ hit: { r }, o: g, dur, age: 0, fn: (o, u) => { b.scale.setScalar(Math.max(.01, r * 2 * u)); a.material.opacity = .65 + .3 * Math.sin(u * 30); } });
  }
  lane(x0, z0, x1, z1, w, dur, color = '#ff2d2d') {
    const g = new THREE.Group(), len = Math.hypot(x1 - x0, z1 - z0), a = this.flat(this.mats.bar, color, .3), b = this.flat(this.mats.bar, color, .45); g.add(a, b);
    g.position.set(x0, 0, z0); g.rotation.y = Math.atan2(x0 - x1, z0 - z1); a.scale.set(w, len, 1); a.position.set(0, .07, -len / 2); this.scene.add(g);
    this.live.push({ o: g, dur, age: 0, fn: (o, u) => { const l = Math.max(.01, len * u); b.scale.set(w, l, 1); b.position.set(0, .1, -l / 2); } });
  }
  /** expanding ring of cubes to jump over */
  ring(x, z, r1, dur, color, h = 1.6, r0 = 2, y = 0) {
    const n = 72, m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color }), n * 2), M = new THREE.Matrix4(), Q = new THREE.Quaternion(); m.frustumCulled = false; this.scene.add(m);
    const pale = new THREE.Color(color).lerp(new THREE.Color('#fff'), .55), base = new THREE.Color(color); m.material.color.set('#fff'); for (let i = 0; i < n * 2; i++) m.setColorAt(i, i < n ? base : pale);
    this.live.push({
      hit: { ring: [x, z, r0, r1, h * .8] }, o: m, dur, age: 0, fn: (o, u) => {
        const r = r0 + (r1 - r0) * u, f = 1 - Math.max(0, (u - .8) / .2);
        for (let i = 0; i < n * 2; i++) {
          const top = i >= n, a = (i % n) / n * Math.PI * 2, w = Math.max(.6, 2 * Math.PI * r / n) * 1.02, hh = h * f * (.75 + .25 * Math.sin(i * 2.4 + u * 20)) * (top ? .35 : 1);
          Q.setFromAxisAngle(V(0, 1, 0), -a); const rr = r + (top ? .1 : 0); M.compose(V(x + Math.cos(a) * rr, y + (top ? h * f * .9 : hh / 2), z + Math.sin(a) * rr), Q, V(top ? .7 : 1.2, Math.max(.02, hh), w)); m.setMatrixAt(i, M);
        } m.instanceMatrix.needsUpdate = true;
      }
    });
  }
  /** glowing square beam between two points, rebuilt each frame by fn(u) -> [from, to, width] */
  beam(dur, color, fn) {
    const g = new THREE.Group(), a = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color, transparent: true, opacity: .55, depthWrite: false })), b = new THREE.Mesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: new THREE.Color(color).lerp(new THREE.Color('#fff'), .7) })); g.add(a, b); this.scene.add(g); const l = {};
    this.live.push(Object.assign(l, { o: g, dur, age: 0, fn: (o, u) => { const [p, q, w] = fn(u); l.hit = { beam: [p, q, w] }; const L = p.distanceTo(q); o.position.copy(p); o.lookAt(q); a.scale.set(w, w, L); b.scale.set(w * .5, w * .5, L); a.position.z = b.position.z = L / 2; } }));
  }
  /** puddle of glowing or liquid cubes left on the ground */
  pool(x, z, r, dur, color, light = '#ffffff') {
    const n = 26, m = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: '#fff' }), n), M = new THREE.Matrix4(), S = [], c = new THREE.Color(color), w = new THREE.Color(light); m.frustumCulled = false;
    for (let i = 0; i < n; i++) { const a = this.rnd(0, 6.28), d = r * Math.sqrt(this.rnd()) * .85; S.push([x + Math.cos(a) * d, z + Math.sin(a) * d, this.rnd(.8, 1.9), this.rnd(0, 6)]); m.setColorAt(i, c.clone().lerp(w, this.rnd(0, .4))); }
    this.scene.add(m); this.live.push({ o: m, dur, age: 0, fn: (o, u, age) => { const f = Math.min(1, age * 5) * Math.min(1, (1 - u) * 5); S.forEach((s, i) => { M.makeScale(s[2] * f + .001, .3 + .15 * Math.sin(age * 5 + s[3]), s[2] * f + .001); M.setPosition(s[0], .1, s[1]); m.setMatrixAt(i, M); }); m.instanceMatrix.needsUpdate = true; } });
  }
  burst(x, y, z, n, colors, speed = 10, up = 8, size = .7, life = .9) {
    const C = Array.isArray(colors) ? colors : [colors];
    for (let i = 0; i < n && this.parts.length < this.maxP; i++) { const a = this.rnd(0, 6.283), s = speed * this.rnd(.3, 1); this.parts.push({ x, y, z, vx: Math.cos(a) * s, vz: Math.sin(a) * s, vy: up * this.rnd(.4, 1.2), s: size * this.rnd(.5, 1.2), a: 0, l: life * this.rnd(.6, 1.2), c: new THREE.Color(C[Math.floor(this.rnd(0, C.length - .001))]), g: 24 }); }
  }
  /** particles drawn in towards a point: a charge-up */
  gather(p, color, r = 5) { const a = this.rnd(0, 6.28), b = this.rnd(-1, 1), q = V(Math.cos(a) * r, b * r * .7, Math.sin(a) * r); this.parts.push({ x: p.x + q.x, y: p.y + q.y, z: p.z + q.z, vx: -q.x * 2.4, vy: -q.y * 2.4, vz: -q.z * 2.4, s: .5, a: 0, l: .4, c: new THREE.Color(color), g: 0 }); }
  /** test aid: lists everything that touches the player, so the shown dodges are real */
  checkHits() {
    const m = this.me_, say = w => { if (this.hits[this.hits.length - 1]?.w !== w) this.hits.push({ w, t: +this.t.toFixed(2), x: +m.x.toFixed(1), z: +m.z.toFixed(1) }); };
    for (const l of this.live) {
      const h = l.hit, p = l.o.position; if (!h) continue;
      if (h.r && l.age >= l.dur - this.dt * 1.01 && m.y < 1 && Math.hypot(p.x - m.x, p.z - m.z) < h.r) say('circle');
      if (h.ring) { const u = Math.min(1, l.age / l.dur), q = h.ring[2] + (h.ring[3] - h.ring[2]) * u, d = Math.hypot(h.ring[0] - m.x, h.ring[1] - m.z); if (u < .9 && Math.abs(q - d) < .8 && m.y < h.ring[4]) say('ring'); }
      if (h.shot && l.age > .1 && Math.hypot(p.x - m.x, p.z - m.z) < h.shot && p.y > m.y - .4 && p.y < m.y + 5.4) say('shot ' + h.n);
      if (h.beam) { const a = h.beam[0], b = h.beam[1], ab = b.clone().sub(a); let best = 9; for (const y of [0, 1.5, 3, 4.5]) { const q = V(m.x, m.y + y, m.z), k = Math.max(0, Math.min(1, q.clone().sub(a).dot(ab) / ab.lengthSq())); best = Math.min(best, q.distanceTo(a.clone().addScaledVector(ab, k))); } if (best < .5 + h.beam[2] * .4) say('beam'); }
    }
  }
  shake(a) { this.shakeAmt = Math.max(this.shakeAmt, a); }
  stepParticles(dt) {
    const M = new THREE.Matrix4(); this.parts = this.parts.filter(p => (p.a += dt) < p.l);
    for (let i = 0; i < this.maxP; i++) {
      const p = this.parts[i]; if (!p) { M.makeScale(0, 0, 0); this.pm.setMatrixAt(i, M); continue; }
      p.vy -= p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.g && p.y < p.s / 2) { p.y = p.s / 2; p.vy *= -.35; p.vx *= .7; p.vz *= .7; }
      const s = p.s * Math.min(1, (1 - p.a / p.l) * 2.5); M.makeScale(s, s, s); M.setPosition(p.x, p.y, p.z); this.pm.setMatrixAt(i, M); this.pm.setColorAt(i, p.c);
    }
    this.pm.instanceMatrix.needsUpdate = true; this.pm.instanceColor.needsUpdate = true;
  }
  /** floor cells can fall away: erase([[i,j],...], seconds until they return) */
  erase(cells, back) { cells.forEach(([i, j], n) => { this.gone[i + ',' + j] = { t: this.t + n * .02, back: this.t + back + n * .02 }; }); }
  stepFloor() {
    const M = new THREE.Matrix4(), h = (NAV - 1) / 2; let n = 0;
    for (let i = 0; i < NAV; i++) for (let j = 0; j < NAV; j++, n++) {
      const x = i - h, z = j - h - 2, d = Math.hypot(x, z + 2); let y = -2, s = 1; const g = this.gone[x + ',' + z]; if (d > 9.3) s = 0;
      if (g && this.t > g.t) { const u = this.t < g.back ? smooth((this.t - g.t) / .45) : 1 - smooth((this.t - g.back) / .4); s = 1 - u; y = -2 - 5 * u; }
      s = Math.max(s, .0001); M.makeScale(s, s, s); M.setPosition(x * CELL, y, z * CELL); this.floor.setMatrixAt(n, M);
    } this.floor.instanceMatrix.needsUpdate = true;
  }
  // ---- camera
  view(yaw = 0, pitch = 0, zoom = 1) {
    const c = this.info.cam || {}, asp = this.cam.aspect, fit = asp < 1.3 ? 1 + (1.3 - asp) * .75 : 1, D = (c.d || 56) * .74 * fit * zoom + this.follow[3], a = (c.yaw ?? .62) + yaw, b = Math.min(1.45, Math.max(.06, (c.pitch ?? .3) + pitch)), T = V(...(c.at || [0, 5, -8]));
    const r = this.boss.root.position, base = this.info.id === 'Skysunder' ? 7 : 1.5, up = Math.max(0, Math.min(14, r.y - base)), f = this.follow, e = this.t < .05 ? 1 : 1 - Math.exp(-(this.dt || 0) * 5);
    const m = this.me_, back = Math.max(0, -m.z - 21);
    const want = [up * .5 - back * .25, r.x * .3, Math.max(-24, Math.min(12, r.z)) * .25 - back * .5, up * .9 + back * .9]; want.forEach((w, i) => { f[i] += (w - f[i]) * e; }); T.y += f[0]; T.x += f[1]; T.z += f[2];
    const sh = this.shakeAmt, q = this.t * 60; T.x += Math.sin(q * 1.3) * sh; T.y += Math.cos(q * 1.7) * sh;
    this.cam.position.set(T.x + Math.sin(a) * Math.cos(b) * D, T.y + Math.sin(b) * D, T.z - Math.cos(a) * Math.cos(b) * D); this.cam.lookAt(T);
  }
  size(w, h, dpr = 1) { this.gl.setPixelRatio(dpr); this.gl.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); }
  draw() { this.gl.render(this.scene, this.cam); }
}
