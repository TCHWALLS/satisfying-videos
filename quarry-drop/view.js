// Draws the plant with three.js. Reads Plant and Physics, never changes them.
const View = (() => {
  const P = Physics, M = Plant, T3 = THREE, V3 = T3.Vector3;
  const C = { red: 0xd2402a, dark: 0x33383d, steel: 0x8b9196, pale: 0xefe8d8, rubber: 0x26282a, stone: 0xdcc9a2, grass: 0x86a04f, road: 0x6f6a63, yellow: 0xf2b632 };
  const box = document.getElementById('scene');
  const gl = new T3.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  const small = Math.min(innerWidth, innerHeight) < 600;
  gl.setPixelRatio(Math.min(devicePixelRatio || 1, small ? 1.75 : 2));
  gl.shadowMap.enabled = true; gl.shadowMap.type = T3.PCFSoftShadowMap;
  gl.toneMapping = T3.ACESFilmicToneMapping; gl.toneMappingExposure = 1.12;
  box.appendChild(gl.domElement);
  const scene = new T3.Scene(), cam = new T3.PerspectiveCamera(28, 1, 1, 400);
  scene.fog = new T3.Fog(0xe9e0cb, 110, 260);

  // --- light and sky ------------------------------------------------------------
  scene.add(new T3.HemisphereLight(0xcfe8f5, 0xb89c6a, 1.5));
  const sun = new T3.DirectionalLight(0xfff0d2, 3.1);
  sun.position.set(26, 46, 44); sun.target.position.set(2, 8, 0); sun.castShadow = true;
  sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048);
  Object.assign(sun.shadow.camera, { left: -34, right: 34, top: 32, bottom: -32, near: 5, far: 120 });
  sun.shadow.bias = -.0006; sun.shadow.normalBias = .05;
  scene.add(sun, sun.target);
  const sky = new T3.Mesh(new T3.SphereGeometry(300, 24, 12), new T3.ShaderMaterial({
    side: T3.BackSide, fog: false, depthWrite: false,
    vertexShader: 'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
    fragmentShader: 'varying vec3 p;void main(){float h=clamp(p.y*2.2+.12,0.,1.);vec3 c=mix(vec3(.96,.89,.76),vec3(.38,.67,.82),pow(h,.7));gl_FragColor=vec4(c,1.);}' }));
  scene.add(sky);

  // --- helpers --------------------------------------------------------------------
  const mats = {};
  const mat = (c, o = {}) => mats[c + JSON.stringify(o)] ||= new T3.MeshStandardMaterial({ color: c, roughness: .75, metalness: .05, ...o });
  const cube = new T3.BoxGeometry(1, 1, 1);
  const add = (g, m, parent = scene) => { const o = new T3.Mesh(g, m); o.castShadow = o.receiveShadow = true; parent.add(o); return o; };
  const bx = (x, y, z, w, h, d, c, parent, rot = 0) => { const o = add(cube, c.isMaterial ? c : mat(c), parent); o.position.set(x, y, z); o.scale.set(w, h, d); o.rotation.z = rot; return o; };
  const cyl = (x, y, z, r, len, c, parent, seg = 20, r2 = r) => { const o = add(new T3.CylinderGeometry(r, r2, len, seg), c.isMaterial ? c : mat(c), parent); o.position.set(x, y, z); return o; };
  const zcyl = (x, y, z, r, len, c, parent, seg) => { const o = cyl(x, y, z, r, len, c, parent, seg); o.rotation.x = Math.PI / 2; return o; };
  const canvasTex = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new T3.CanvasTexture(c); t.colorSpace = T3.SRGBColorSpace; t.anisotropy = 4; return t; };
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const group = () => { const g = new T3.Group(); scene.add(g); return g; };

  // --- quarry landscape -------------------------------------------------------------
  // A bench of blasted stone: jittered box, strata painted by height, turf on top.
  function bench(x0, x1, y0, y1, z0, z1, grass = true, rough = .55, haze = 0) {
    const w = x1 - x0, h = y1 - y0, d = z1 - z0, n = v => Math.max(2, Math.round(v / 1.9));
    let g = new T3.BoxGeometry(w, h, d, n(w), n(h), n(d));
    const p = g.attributes.position, seen = {};
    for (let i = 0; i < p.count; i++) {
      const k = [p.getX(i), p.getY(i), p.getZ(i)].map(v => v.toFixed(2)).join();
      const j = seen[k] ||= [(rnd() - .5) * rough * 1.6, (rnd() - .5) * rough * (p.getY(i) > h / 2 - .01 ? .4 : 1), (rnd() - .5) * rough * 1.6];
      p.setXYZ(i, p.getX(i) + j[0], p.getY(i) + j[1], p.getZ(i) + j[2]);
    }
    g = g.toNonIndexed(); g.computeVertexNormals();
    const q = g.attributes.position, nr = g.attributes.normal, col = new Float32Array(q.count * 3), c = new T3.Color(), a = new T3.Color(0xdcc69a), b = new T3.Color(0xbb9a68), e = new T3.Color(0xf0e2c0), gr = new T3.Color(C.grass), hz = new T3.Color(0xddd6c2);
    for (let i = 0; i < q.count; i += 3) {
      const y = (q.getY(i) + q.getY(i + 1) + q.getY(i + 2)) / 3 + (y0 + y1) / 2, s = Math.sin(y * 1.15) * .5 + .5;
      c.copy(a).lerp(s > .6 ? e : b, Math.abs(s - .5) * .9).multiplyScalar(.9 + rnd() * .2);
      if (grass && nr.getY(i) > .75) c.copy(gr).multiplyScalar(.85 + rnd() * .3);
      c.lerp(hz, haze);
      for (let k = 0; k < 3; k++) col.set([c.r, c.g, c.b], (i + k) * 3);
    }
    g.setAttribute('color', new T3.BufferAttribute(col, 3));
    const m = add(g, mats.stone ||= new T3.MeshStandardMaterial({ vertexColors: true, roughness: 1 }));
    m.position.set((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); return m;
  }
  bench(-46, -10.3, 21.8, 31.5, -18, 2.6);            // working face
  bench(-46, -11.6, 8, 22, -18, 4.2, false);
  bench(-46, -11.4, -7.2, 8.4, -18, 6, true);
  bench(-60, -14, 30, 38, -40, -17, true, .55, .3);
  bench(-16, 4, -7.2, 22, -34, -12, true, .5, .38);
  bench(3, 17, -7.2, 13, -32, -13, true, .5, .38);
  bench(16, 24, -7.2, 4, -34, -16, true, .5, .38);
  bench(-16, 30, -7.2, 27, -60, -33, true, .6, .6);
  bench(28, 72, -7.2, 9, -70, -46, true, .6, .6);
  bench(60, 110, -7.2, 16, -80, -44, true, .6, .65);
  const ground = add(new T3.PlaneGeometry(420, 260), mat(0xc9b283, { roughness: 1 }));
  ground.rotation.x = -Math.PI / 2; ground.position.y = -7.02; ground.castShadow = false;
  const turf = add(new T3.PlaneGeometry(260, 120), mat(0x94a95c, { roughness: 1 })); turf.rotation.x = -Math.PI / 2; turf.position.set(146, -7.01, 10);
  const road = bx(40, -7.02, 0, 104, .06, 5.4, C.road); road.castShadow = false;
  for (let x = -8; x < 90; x += 5) { const s = bx(x, -6.98, 2.35, 2.4, .03, .14, C.pale); s.castShadow = false; }
  // tunnel the trucks come out of
  bx(-11.2, -3.9, 0, .9, 6.4, 5.4, 0xb9b2a4); bx(-10.72, -4.3, 0, .1, 5.5, 4.1, new T3.MeshBasicMaterial({ color: 0x17130f }));
  for (let k = 0; k < 34; k++) {     // scrub and pines
    const x = k < 20 ? 18 + rnd() * 70 : -40 + rnd() * 26, z = k < 20 ? (rnd() < .6 ? -20 - rnd() * 22 : 9 + rnd() * 14) : -16 + rnd() * 14, y = k < 20 ? -7 : 31.3, s = .7 + rnd() * .9;
    if (k < 20 && x < 46 && z < 0) continue;
    cyl(x, y + .6 * s, z, .16 * s, 1.4 * s, 0x6b4a30, scene, 6);
    for (let j = 0; j < 3; j++) { const o = add(new T3.ConeGeometry((1.3 - j * .33) * s, 1.7 * s, 7), mat(j % 2 ? 0x4f7440 : 0x5d8448, { flatShading: true })); o.position.set(x, y + (1.6 + j * .95) * s, z); o.rotation.y = rnd() * 6; }
  }

  // --- rocks -----------------------------------------------------------------------
  // jagged stones: an icosphere sliced by random planes
  function stone() {
    let g = new T3.IcosahedronGeometry(1.14, 2); const p = g.attributes.position, cuts = [], v = new V3();
    for (let i = 0; i < 13; i++) cuts.push([new V3(rnd() - .5, rnd() - .5, rnd() - .5).normalize(), .7 + rnd() * .25]);
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i);
      for (let pass = 0; pass < 2; pass++) for (const [n, d] of cuts) { const k = v.dot(n) - d; if (k > 0) v.addScaledVector(n, -k); }
      p.setXYZ(i, v.x, v.y, v.z);
    }
    g.computeVertexNormals(); return g;
  }
  const rockMat = new T3.MeshStandardMaterial({ roughness: .92, flatShading: true });
  rockMat.onBeforeCompile = s => {
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aDmg;varying float vDmg;varying vec3 vLp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvDmg=aDmg;vLp=position;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vDmg;varying vec3 vLp;').replace('#include <color_fragment>', `#include <color_fragment>
      if(vDmg>.03){vec3 w=vLp+.09*sin(vLp.yzx*11.)+.05*sin(vLp.zxy*23.);
      float c=min(min(abs(dot(w,vec3(.7,.6,.35))),abs(dot(w,vec3(-.5,.75,.4))-.1)),min(abs(dot(w,vec3(.1,-.45,.88))+.12),abs(dot(w,vec3(.9,-.3,-.2))+.2)));
      diffuseColor.rgb*=mix(1.,.12,1.-smoothstep(.02*vDmg,.03+.1*vDmg,c));}`);
  };
  const KINDS = 4, CAP = P.MAX + 20, rocks = [];
  for (let k = 0; k < KINDS; k++) {
    const g = stone(), m = new T3.InstancedMesh(g, rockMat, CAP);
    m.dmg = new T3.InstancedBufferAttribute(new Float32Array(CAP), 1).setUsage(T3.DynamicDrawUsage); g.setAttribute('aDmg', m.dmg);
    m.instanceMatrix.setUsage(T3.DynamicDrawUsage); m.instanceColor = new T3.InstancedBufferAttribute(new Float32Array(CAP * 3), 3).setUsage(T3.DynamicDrawUsage);
    m.castShadow = m.receiveShadow = true; m.frustumCulled = false; scene.add(m); rocks.push(m);
  }
  const tierCol = TIERS.map(t => new T3.Color(t.color)), dustCol = new T3.Color(0xf6eedd), tc = new T3.Color(), mm = new T3.Matrix4(), qq = new T3.Quaternion(), pp = new V3(), ss = new V3();
  const kindOf = tone => Math.floor(Math.abs(tone) * 997) % KINDS;
  const paint = (tier, tone, dust) => { const s = .8 + .38 * (Math.abs(tone * 7.3) % 1); tc.copy(tierCol[tier]).multiplyScalar(s); if (dust > 0) tc.lerp(dustCol, Math.min(.6, dust)); return tc; };
  function put(tone, x, y, z, r, q, tier, dust, dmg) {
    const m = rocks[kindOf(tone)], i = m.count++; if (i >= CAP) { m.count = CAP; return; }
    mm.compose(pp.set(x, y, z), q, ss.setScalar(r)); mm.toArray(m.instanceMatrix.array, i * 16);
    paint(tier, tone, dust).toArray(m.instanceColor.array, i * 3); m.dmg.array[i] = dmg;
  }
  const slotQ = M.slots.map(() => new T3.Quaternion().random());

  // --- plant structure -----------------------------------------------------------------
  const HZ = P.HALF_Z, W = HZ * 2, B = P.boxes, parts = M.parts;
  const beltTex = canvasTex(64, 64, (g, w, h) => { g.fillStyle = '#3a3c3e'; g.fillRect(0, 0, w, h); g.fillStyle = '#55585a'; g.fillRect(0, 0, 9, h); g.fillStyle = '#2c2e30'; g.fillRect(9, 0, 5, h); });
  const holeTex = canvasTex(64, 64, (g, w, h) => { g.fillStyle = '#a3a8ab'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.roundRect(11, 11, 42, 42, 8); g.fill(); });
  beltTex.wrapS = beltTex.wrapT = holeTex.wrapS = holeTex.wrapT = T3.RepeatWrapping;
  const movers = [], belts = [];
  const kit = { base: group(), rolls: group(), noRolls: group(), mill: group(), screen: group() };
  function plateMesh(b, m, parent, depth = W) { const o = add(cube, m, parent); o.position.set(b.cx, b.cy, 0); o.scale.set(b.L, b.t, depth); o.rotation.z = Math.atan2(b.uy, b.ux); return o; }
  const special = new Set(Object.values(parts));
  B.forEach((b, i) => {
    if (i === 0 || b.ay === M.BED.y && b.by === M.BED.y || b.ay === M.BED.top || b.by === M.BED.top) return;
    if (special.has(b) || i === 2) return;
    const isGrate = b.t === .15, isFunnel = b.ay === 13.8 || b.by === 13.8;
    if (isGrate) {
      const g = new T3.BoxGeometry(1, 1, 1), t = holeTex.clone(); t.repeat.set(b.L / .55, W / .55); t.needsUpdate = true;
      plateMesh(b, new T3.MeshStandardMaterial({ map: t, alphaTest: .5, metalness: .4, roughness: .5, side: T3.DoubleSide }), kit.mill);
    } else plateMesh(b, mat(b.t === .5 ? C.steel : C.dark, { metalness: .35, roughness: .55 }), isFunnel ? kit.noRolls : kit.base);
  });
  for (const b of [parts.feeder, parts.belt1, parts.belt2, parts.pan, parts.deck, parts.deckEnd]) {
    const isBelt = b === parts.belt1 || b === parts.belt2 || b === parts.feeder, deck = b === parts.deck, par = deck || b === parts.deckEnd ? kit.screen : kit.base;
    let m;
    if (isBelt) { const t = beltTex.clone(); t.repeat.set(b.L / .7, 1); t.needsUpdate = true; belts.push([b, t]); m = new T3.MeshStandardMaterial({ map: t, roughness: .9 }); }
    else if (deck) { const t = holeTex.clone(); t.repeat.set(b.L / .55, W / .55); t.needsUpdate = true; m = new T3.MeshStandardMaterial({ map: t, alphaTest: .5, metalness: .4, roughness: .5, side: T3.DoubleSide }); }
    else m = mat(C.steel, { metalness: .4, roughness: .5 });
    const o = plateMesh(b, m, par), rot = o.rotation.z, rails = [o];
    for (const z of [HZ + .08, -HZ - .08]) { const r = add(cube, mat(C.red), par); r.position.set(b.cx, b.cy - .04, z); r.scale.set(b.L + .3, b.t + .22, .16); r.rotation.z = rot; rails.push(r); }
    if (isBelt) for (const e of [[b.ax, b.ay], [b.bx, b.by]]) { zcyl(e[0] - b.nx * .16, e[1] - b.ny * .16, 0, .19, W + .5, C.dark, par, 14); }
    if (!isBelt || b === parts.feeder) movers.push([b, rails.map(r => [r, r.position.clone()])]);
  }
  // jaw: ribbed swinging plate, flywheel, pitman
  const swing = new T3.Group(); kit.base.add(swing);
  const ribbed = (parent, L, t, c) => { bx(0, 0, 0, L, t, W, mat(c, { metalness: .5, roughness: .45 }), parent); for (let k = -3; k <= 3; k++) bx(0, t / 2, k * .4, L * .96, .14, .16, mat(0xb5babd, { metalness: .6, roughness: .35 }), parent); };
  ribbed(swing, parts.swing.L, parts.swing.t, C.steel);
  bx(0, -.42, 0, parts.swing.L * .8, .4, W * .8, C.red, swing);
  const fixed = new T3.Group(), fb = B[2]; kit.base.add(fixed); fixed.position.set(fb.cx, fb.cy, 0); fixed.rotation.z = Math.atan2(fb.uy, fb.ux); ribbed(fixed, fb.L, fb.t, C.steel);
  const wheels = [];
  const wheel = (x, y, z, r, par, sp) => {
    const g = new T3.Group(); par.add(g); g.position.set(x, y, z);
    const rim = add(new T3.TorusGeometry(r, r * .13, 8, 28), mat(C.red), g); zcyl(0, 0, 0, r * .2, .5, C.dark, g);
    for (let k = 0; k < 5; k++) { const s = bx(0, 0, 0, r * 1.9, r * .13, .12, C.red, g); s.rotation.z = k * Math.PI / 5; } wheels.push([g, sp]);
  };
  wheel(1.9, 20.2, 1.9, 1.15, kit.base, 'jaw'); zcyl(1.9, 20.2, .4, .2, 3.4, C.dark, kit.base);
  bx(2.6, 18.3, -.2, 1.7, 2.2, 2.4, C.red, kit.base); bx(2.6, 19.5, -.2, 1.9, .2, 2.6, C.dark, kit.base);
  // rolls
  const drum = (x, toothed) => {
    const g = new T3.Group(); kit.rolls.add(g); g.position.set(x, M.CY, 0);
    zcyl(0, 0, 0, M.RR - .06, W - .06, mat(0x7c8388, { metalness: .55, roughness: .4 }), g, 32);
    const t = new T3.InstancedMesh(new T3.ConeGeometry(.15, .26, 4), mat(0xc3c8ca, { metalness: .6, roughness: .35 }), 12 * 6), o = new T3.Object3D(); t.castShadow = true;
    for (let a = 0, i = 0; a < 12; a++) for (let b = 0; b < 6; b++, i++) { const an = (a + (b % 2) * .5) * Math.PI / 6; o.position.set(Math.cos(an) * (M.RR + .02), Math.sin(an) * (M.RR + .02), -1.15 + b * .46); o.rotation.z = an - Math.PI / 2; o.updateMatrix(); t.setMatrixAt(i, o.matrix); }
    g.add(t); return g;
  };
  const d1 = drum(M.CX1), d2 = drum(M.CX2);
  wheel(M.CX1, M.CY, 1.85, .8, kit.rolls, 'rollL'); wheel(M.CX2, M.CY, 1.85, .8, kit.rolls, 'rollR');
  bx(10.1, 12.6, -.3, 1.2, 1.6, 1.8, C.red, kit.rolls);
  // mill
  const rotor = new T3.Group(); kit.mill.add(rotor); rotor.position.set(M.MX, M.MY, 0);
  zcyl(0, 0, 0, .58, W - .1, mat(C.red, { metalness: .3, roughness: .5 }), rotor, 24);
  for (let k = 0; k < 4; k++) { const g = new T3.Group(); g.rotation.z = k * Math.PI / 2; rotor.add(g); bx(.75, 0, 0, .5, .26, W - .12, mat(0xc3c8ca, { metalness: .6, roughness: .3 }), g); }
  wheel(M.MX, M.MY, 1.85, .72, kit.mill, 'mill'); bx(-3.2, 6.1, -.3, 1.3, 1.5, 1.8, C.red, kit.mill);
  // elevator
  bx(10.5, 8.5, -1.5, 2, 18.6, .14, C.dark, kit.screen); for (const x of [9.55, 11.5]) for (const z of [-1.5, 1.5]) bx(x, 8.5, z, .18, 18.8, .18, C.red, kit.screen);
  zcyl(10.5, 17.6, 0, .55, 2.9, C.dark, kit.screen); zcyl(10.5, -.4, 0, .55, 2.9, C.dark, kit.screen); bx(10.5, -.95, 0, 2.1, .2, 3, C.dark, kit.screen);
  const buckets = []; for (let k = 0; k < 9; k++) buckets.push(bx(10.5, 0, 0, 1.3, .12, 2.3, C.steel, kit.screen));
  for (const x of [9.6, 11.4]) bx(x, -4, -1.2, .3, 6, .3, C.red, kit.screen);
  // back panels, glass, frame, walkways
  const panel = (x0, x1, y0, y1, c = 0x4a5157, par = kit.base) => bx((x0 + x1) / 2, (y0 + y1) / 2, -HZ - .12, x1 - x0, y1 - y0, .2, mat(c, { roughness: .8 }), par);
  panel(-3.3, 1.9, 16.6, 24); panel(3.3, 9.3, 11.4, 15.6); panel(-2.5, 1.8, 4.4, 10.2); panel(3.6, 7.1, -2.9, .7); panel(-9.7, -3.2, 21.2, 23.2);
  const glass = new T3.MeshStandardMaterial({ color: 0xdff2f7, transparent: true, opacity: .1, roughness: .05, metalness: .2, depthWrite: false });
  const pane = (x0, x1, y0, y1) => { const o = bx((x0 + x1) / 2, (y0 + y1) / 2, HZ + .06, x1 - x0, y1 - y0, .05, glass, kit.base); o.castShadow = o.receiveShadow = false; for (const y of [y0, y1]) bx((x0 + x1) / 2, y, HZ + .08, x1 - x0 + .2, .14, .16, C.red, kit.base); for (const x of [x0, x1]) bx(x, (y0 + y1) / 2, HZ + .08, .14, y1 - y0, .16, C.red, kit.base); };
  pane(-3.2, 1.75, 16.9, 23.6); pane(3.4, 9.15, 11.7, 15.1); pane(-2.35, 1.65, 4.6, 9); pane(3.6, 7.05, -2.9, .5);
  for (const [x, y] of [[-3.7, 24], [2.6, 17], [9.6, 15.4], [-3.4, 15]]) bx(x, (y - 7) / 2, -2.1, .42, y + 7, .42, C.red, kit.base);
  for (const [y, x0, x1] of [[16.2, -3.7, 9.6], [10.7, -3.4, 9.6], [4.2, -3.4, 9.6]]) {
    bx((x0 + x1) / 2, y, -2.9, x1 - x0, .16, 1.9, 0x7a8186, kit.base); bx((x0 + x1) / 2, y + 1.05, -3.8, x1 - x0, .08, .08, C.yellow, kit.base); bx((x0 + x1) / 2, y + .6, -3.8, x1 - x0, .06, .06, C.yellow, kit.base);
    for (let x = x0; x <= x1; x += 2.2) bx(x, y + .55, -3.8, .08, 1.1, .08, C.yellow, kit.base);
  }
  for (const x of [-8.6, -4.4]) bx(x, 15.4, -1.9, .36, 12.4, .36, C.red, kit.base);
  bx(-6.6, 21.15, -3.6, 7, .22, 4, 0x7a8186, kit.base);
  // name plates
  const plates = {};
  const sign = (txt, x, y, w = 2.9) => {
    const t = canvasTex(384, 96, (g, W0, H0) => { g.fillStyle = '#efe8d8'; g.fillRect(0, 0, W0, H0); g.strokeStyle = '#1f2326'; g.lineWidth = 6; g.strokeRect(9, 9, W0 - 18, H0 - 18); g.fillStyle = '#1f2326'; g.font = '700 54px "Saira Condensed", "Arial Narrow", sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(txt, W0 / 2, H0 / 2 + 3, W0 - 44); });
    const o = add(cube, new T3.MeshStandardMaterial({ map: t, roughness: .7 }), scene); o.position.set(x, y, HZ + .3); o.scale.set(w, w / 4, .08); return o;
  };
  const makeSigns = () => { plates.jaw = sign('Jaw crusher', -.7, 24.1); plates.rolls = sign('Roll crusher', 6.3, 15.65); plates.mill = sign('Impact mill', -.4, 9.55, 2.7); plates.bin = sign('Load-out', 5.3, .95, 2.3); };
  (document.fonts && document.fonts.load ? document.fonts.load('700 54px "Saira Condensed"') : Promise.resolve()).catch(() => 0).then(makeSigns);
  const gateMesh = plateMesh(parts.gate, mat(C.yellow), kit.base);

  // --- hydraulic hammer -------------------------------------------------------------------
  const rig = group(); rig.position.set(-4.9, 21.3, -3.7);
  for (const z of [-1, 1]) bx(0, .4, z, 3, .75, .6, C.dark, rig);
  const turret = new T3.Group(); turret.position.y = .9; rig.add(turret);
  bx(-.35, .6, 0, 2.3, 1.1, 1.8, C.yellow, turret); bx(.35, 1.4, .5, 1, 1.3, .8, C.yellow, turret); bx(.5, 1.5, .5, .8, .8, .84, mat(0x23404c, { roughness: .2 }), turret); bx(-1.3, .5, 0, .6, .8, 1.9, C.dark, turret);
  const L1 = 4.1, L2 = 3.4, boom = new T3.Group(), stick = new T3.Group(); boom.position.set(.7, .8, -.35); turret.add(boom); boom.add(stick); stick.position.x = L1;
  bx(L1 / 2, .1, 0, L1, .46, .42, C.yellow, boom); bx(L1 * .45, .5, 0, L1 * .5, .14, .14, C.steel, boom);
  bx(L2 * .28, 0, 0, L2 * .6, .34, .34, C.yellow, stick); bx(L2 * .7, 0, 0, 1.1, .46, .46, C.dark, stick); const chisel = cyl(L2 * .95, 0, 0, .05, 1, C.steel, stick, 8, .13); chisel.rotation.z = -Math.PI / 2;
  const aim = new V3(-7.6, 24.5, 0), want = new V3(), sh = new V3();

  // --- trucks --------------------------------------------------------------------------------
  const BED = M.BED, fleet = [];
  function makeTruck() {
    const g = group(), cx = (BED.x0 + BED.x1) / 2, bl = BED.x1 - BED.x0, wh = [];
    bx(cx + .9, -5.95, 0, bl + 2.4, .35, 1.5, C.dark, g);
    bx(9.45, -5.1, 0, 1.9, 1.7, 2.5, C.red, g); bx(9.5, -3.95, 0, 1.5, .9, 2.3, C.red, g); bx(9.78, -3.95, 0, 1.06, .68, 2.36, mat(0x1f3b47, { roughness: .15 }), g); bx(10.5, -5.6, 0, .3, .5, 2.5, C.dark, g);
    for (const z of [-.9, .9]) bx(10.43, -5.05, z, .1, .28, .4, new T3.MeshBasicMaterial({ color: 0xfff3c9 }), g);
    bx(8.38, -3.9, .95, .16, 2.3, .16, C.steel, g);
    for (const x of [3.9, 5.5, 9.3]) for (const z of [-1.15, 1.15]) { const w = zcyl(x, -6.35, z, .66, .5, 0x1e1f20, g, 18); const h = new T3.Group(); g.add(h); h.position.set(x, -6.35, z * 1.23); zcyl(0, 0, 0, .3, .1, C.pale, h, 8); bx(0, 0, .06, .5, .1, .06, C.dark, h); wh.push(h); }
    const bed = new T3.Group(); bed.position.set(BED.x0, BED.y - .2, 0); g.add(bed);
    const o = (x, y, z, w, h, d) => bx(x - BED.x0, y - BED.y + .2, z, w, h, d, mat(C.pale), bed), H = BED.top - BED.y, my = BED.y + H / 2;
    o(cx, BED.y - .1, 0, bl + .3, .2, W + .3); o(BED.x0 - .1, my - .25, 0, .18, H - .5, W + .3); o(BED.x1 + .1, my, 0, .18, H, W + .3); o(cx, my, -HZ - .1, bl + .3, H, .16);
    o(cx, my - .1, HZ + .1, bl + .3, H - .2, .16); for (let x = BED.x0 + .4; x < BED.x1; x += 1.05) o(x, my - .1, HZ + .2, .16, H - .1, .14);
    const cargo = new T3.InstancedMesh(rocks[0].geometry, mat(0xffffff, { flatShading: true, roughness: .92 }), 420); cargo.instanceColor = new T3.InstancedBufferAttribute(new Float32Array(1260), 3); cargo.count = 0; cargo.frustumCulled = false; cargo.castShadow = cargo.receiveShadow = true; bed.add(cargo);
    return { g, bed, cargo, wh, n: -1, owner: null };
  }
  for (let i = 0; i < 6; i++) fleet.push(makeTruck());
  function drawTrucks() {
    for (const f of fleet) if (f.owner && !M.trucks.includes(f.owner)) f.owner = null;
    for (const t of M.trucks) {
      let f = fleet.find(k => k.owner === t) || fleet.find(k => !k.owner); if (!f) continue;
      if (f.owner !== t) { f.owner = t; f.n = -1; }
      f.g.visible = true; f.g.position.x = t.x; f.g.position.y = t.v > .3 ? Math.sin(t.x * 5) * .025 : 0; f.bed.rotation.z = Math.sin(t.tilt * Math.PI / 2) * .72;
      for (const w of f.wh) w.rotation.z = -t.x / .66;
      if (f.n !== t.cargo.length) {
        f.n = t.cargo.length; f.cargo.count = Math.min(420, f.n); const off = f.n - f.cargo.count;
        for (let i = 0; i < f.cargo.count; i++) { const c = t.cargo[i + off]; mm.compose(pp.set(c.x - BED.x0, c.y - BED.y + .2, c.z), qq.fromArray(c.q), ss.setScalar(c.r)); f.cargo.setMatrixAt(i, mm); f.cargo.setColorAt(i, paint(c.tier, c.tone, .1)); }
        f.cargo.instanceMatrix.needsUpdate = f.cargo.instanceColor.needsUpdate = true;
      }
    }
    for (const f of fleet) if (!f.owner) f.g.visible = false;
  }

  // --- job sites: each is a list of blocks that rise as stone arrives ---------------------------
  const X = 32, Z = -11, G = -7;
  const grid = (n, fn) => Array.from({ length: n }, (_, i) => fn(i));
  const SITES = [
    () => [[0, 0, 7, 13, .2, 3, 0xbdb5a4], [0, 0, 0, 9, .5, 6, 0xbdb5a4], [-2.2, .5, 0, 4.4, 3, 5.4, 0xf4ead6], [2.2, .5, 0, 4.4, 3, 5.4, 0xf4ead6], [-2.2, 1.6, 2.75, 1.3, 1.1, .1, 0x35596a], [2.4, 1.6, 2.75, 1.3, 1.1, .1, 0x35596a], [0, .5, 2.75, 1.2, 2, .1, 0x9c3f2c], [0, 3.5, 0, 9.6, 1.6, 6.2, 0xb8492f, 'roof'], [3, 4, -1, .8, 2, .8, 0x8f8a80]],
    () => [...grid(4, i => [-9 + i * 6, 0, 0, 1.3, 3.6, 4, 0xb8b0a0]), ...grid(3, i => [-6 + i * 6, 3.6, 0, 6, .8, 4.6, 0xcfc8b8]), [0, 4.4, 2.2, 18.6, .8, .3, 0xd2402a], [0, 4.4, -2.2, 18.6, .8, .3, 0xd2402a], [0, 4.4, 0, 18.6, .08, 3.8, 0x4d4b48]],
    () => [[0, 0, 0, 20, .5, 7, 0xbdb5a4], ...grid(4, i => [-7 + i * 4.6, .5, 0, 3.9, 7.5, 3.9, 0xe9e4d8, 'cyl']), ...grid(4, i => [-7 + i * 4.6, 8, 0, 4.2, 1.6, 4.2, 0x8b9196, 'cone']), [0, 9.7, 0, 16, .5, .8, 0xd2402a]],
    () => [[0, 0, 3, 22, 1, 4, 0xcfc8b8], [0, 0, -2, 20, 1, 7, 0xbdb5a4], ...grid(8, i => [-8.7 + i * 2.5, 1, 1, .6, 4, .6, 0xf4ead6, 'cyl']), [0, 1, -3, 18, 4.5, 4, 0xe3c48e], [0, 5, 0, 20, .7, 5, 0xf4ead6], [0, 5.7, -1.5, 20, 2.2, 7, 0x3f6b66, 'roof'], [0, 5.5, -3, 3.4, 6, 3.4, 0xe3c48e], [0, 11.5, -3, 4, 2.6, 4, 0x3f6b66, 'cone']],
    () => [...grid(5, i => [-14 + i * 7, 0, 0, 1.6, 9, 3.4, 0xc4bcac]), ...grid(4, i => [-10.5 + i * 7, 9, 0, 7, 1, 5, 0xd9d2c2]), [0, 10, 0, 28.6, .1, 4.2, 0x4d4b48], ...grid(2, i => [-7 + i * 14, 10, 0, .8, 8, .8, 0xd2402a]), [0, 10, 2.4, 28.6, .7, .2, 0xefe8d8]],
    () => [...grid(5, i => [0, i * 2, -i * .35, 30 - i * .6, 2, 6 - i * .7, i % 2 ? 0xcac3b4 : 0xd6cfc0]), ...grid(4, i => [-9 + i * 6, 1, 2.2, 1.4, 7, 1, 0xa9a294]), [0, 10, -1.4, 30, .5, 3.4, 0x4d4b48], ...grid(3, i => [-8 + i * 8, 10.5, -1.4, 2.2, 2.2, 2.2, 0xd2402a])],
    () => [[0, 0, 0, 14, 1.2, 10, 0xbdb5a4], ...grid(11, i => [0, 1.2 + i * 2, 0, 8 - (i > 6 ? 2 : 0), 1.85, 7 - (i > 6 ? 2 : 0), i % 2 ? 0x6fa3b5 : 0xefe8d8]), [0, 23.2, 0, 3, 2, 3, 0xd2402a], [0, 25.2, 0, .25, 5, .25, 0x8b9196]],
  ];
  const site = group(); site.position.set(X, G, Z); const pad = bx(X, G, Z, 32, .1, 13, 0xb9a57c); pad.castShadow = false;
  let siteKind = -1, blocks = [];
  function setSite(k) {
    if (siteKind === k) return; siteKind = k; site.clear(); const geo = { cyl: new T3.CylinderGeometry(.5, .5, 1, 18), cone: new T3.ConeGeometry(.5, 1, 18) };
    const s = new T3.Shape(); s.moveTo(-.5, -.5); s.lineTo(.5, -.5); s.lineTo(0, .5); s.closePath(); geo.roof = new T3.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false }); geo.roof.translate(0, 0, -.5);
    blocks = SITES[k % SITES.length]().map(b => { const o = add(geo[b[7]] || cube, mat(b[6]), site); o.userData = b; o.visible = false; return o; });
  }
  let shown = 0;
  function drawSite(p, dt) {
    shown += (p - shown) * Math.min(1, dt * 3); if (p < shown - .3) shown = p;
    const n = shown * blocks.length;
    blocks.forEach((o, i) => { const b = o.userData, k = Math.max(0, Math.min(1, n - i)); o.visible = k > .02; const h = b[4] * k; o.scale.set(b[3], h || .01, b[5]); o.position.set(b[0], b[1] + h / 2, b[2]); });
  }

  // --- dust ----------------------------------------------------------------------------------
  const ND = 420, dp = new Float32Array(ND * 3), dv = new Float32Array(ND * 3), da = new Float32Array(ND * 2), dc = new Float32Array(ND * 3), dl = new Float32Array(ND), dm = new Float32Array(ND); let di = 0;
  const dg = new T3.BufferGeometry(); dg.setAttribute('position', new T3.BufferAttribute(dp, 3)); dg.setAttribute('a', new T3.BufferAttribute(da, 2)); dg.setAttribute('color', new T3.BufferAttribute(dc, 3));
  const dMat = new T3.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { s: { value: 1 } },
    vertexShader: 'attribute vec2 a;attribute vec3 color;varying vec3 c;varying float o;uniform float s;void main(){c=color;o=a.y;vec4 m=modelViewMatrix*vec4(position,1.);gl_Position=projectionMatrix*m;gl_PointSize=a.x*s/-m.z;}',
    fragmentShader: 'varying vec3 c;varying float o;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(c,o*smoothstep(1.,.1,d));}' });
  const dust = new T3.Points(dg, dMat); dust.frustumCulled = false; scene.add(dust);
  function puff(x, y, z, n, sp, size, color) {
    tc.set(color).lerp(dustCol, .55);
    for (let k = 0; k < n; k++) { const i = di = (di + 1) % ND, j = i * 3; dp[j] = x + (Math.random() - .5) * size; dp[j + 1] = y + (Math.random() - .5) * size; dp[j + 2] = z + (Math.random() - .5) * size; dv[j] = (Math.random() - .5) * sp; dv[j + 1] = Math.random() * sp * .6; dv[j + 2] = (Math.random() - .3) * sp; dm[i] = dl[i] = .5 + Math.random() * .8; da[i * 2] = size * (.8 + Math.random()); dc[j] = tc.r; dc[j + 1] = tc.g; dc[j + 2] = tc.b; }
  }
  function drawDust(dt) {
    for (let i = 0; i < ND; i++) { const j = i * 3; if (dl[i] <= 0) { da[i * 2 + 1] = 0; continue; } dl[i] -= dt; for (let k = 0; k < 3; k++) { dp[j + k] += dv[j + k] * dt; dv[j + k] *= 1 - 2.2 * dt; } da[i * 2] += dt * 1.1; da[i * 2 + 1] = Math.max(0, dl[i] / dm[i]) * .42; }
    dg.attributes.position.needsUpdate = dg.attributes.a.needsUpdate = dg.attributes.color.needsUpdate = true;
  }

  // --- camera -----------------------------------------------------------------------------------
  const VIEWS = { plant: [0, 12, 0, 23, 41], quarry: [-5.2, 24.6, 0, 13, 13], jaw: [-.2, 19.2, 0, 9.5, 11], rolls: [5.4, 12.6, 0, 10, 8.5], mill: [.9, 6.6, 0, 9, 8.5], screen: [3.8, 1.8, 0, 16, 10], loading: [4.8, -3, 0, 15, 11], site: [30, -2.6, -6, 24, 15] };
  const now = { x: -2, y: 21, z: 0, w: 15, h: 15, yaw: .32, pitch: .16, zoom: 1 }, goal = { ...now }; let shake = 0, view = '';
  const go = (name, snap) => { const v = VIEWS[name]; view = name; Object.assign(goal, { x: v[0], y: v[1], z: v[2], w: v[3], h: v[4], zoom: 1, yaw: name === 'site' ? .12 : .32, pitch: .16 }); if (snap) Object.assign(now, goal); };
  const orbit = (dx, dy) => { goal.yaw = Math.max(-.95, Math.min(1.15, goal.yaw - dx * .006)); goal.pitch = Math.max(-.02, Math.min(.85, goal.pitch + dy * .005)); };
  const pan = (dx, dy) => { const k = now.h * now.zoom / box.clientHeight * 1.1; goal.x = Math.max(-16, Math.min(46, goal.x - dx * k)); goal.y = Math.max(-5, Math.min(32, goal.y + dy * k)); };
  const zoom = k => { goal.zoom = Math.max(.35, Math.min(1.9, goal.zoom * k)); };
  function drawCam(dt) {
    const e = 1 - Math.exp(-dt * 5); for (const k in now) now[k] += (goal[k] - now[k]) * e;
    const t = Math.tan(cam.fov * Math.PI / 360), free = Math.max(.35, 1 - (pad0 + pad1) / box.clientHeight), D = Math.max(now.h / 2 / t / free, now.w / 2 / t / cam.aspect) * now.zoom + 2; shake *= Math.exp(-dt * 5);
    const cp = Math.cos(now.pitch), j = () => (Math.random() - .5) * shake;
    cam.position.set(now.x + Math.sin(now.yaw) * cp * D + j(), Math.max(-6, now.y + Math.sin(now.pitch) * D + j()), now.z + Math.cos(now.yaw) * cp * D); cam.lookAt(now.x, now.y, now.z);
    dMat.uniforms.s.value = gl.domElement.height / (2 * t) ; sky.position.copy(cam.position);
  }
  // keep the subject clear of the HUD above and the buttons below
  let pad0 = 0, pad1 = 0;
  const inset = (a, b) => { pad0 = a; pad1 = b; size(); };
  function size() { const w = box.clientWidth, h = box.clientHeight; if (!w || !h) return; gl.setSize(w, h, false); cam.aspect = w / h; cam.setViewOffset(w, h, 0, (pad1 - pad0) / 2, w, h); cam.updateProjectionMatrix(); }
  new ResizeObserver(size).observe(box); size();

  // --- picking ------------------------------------------------------------------------------------
  const ray = new T3.Raycaster(), nd = new T3.Vector2();
  function pick(px, py) {
    const b = box.getBoundingClientRect(); nd.set((px - b.left) / b.width * 2 - 1, 1 - (py - b.top) / b.height * 2); ray.setFromCamera(nd, cam);
    const o = ray.ray.origin, d = ray.ray.direction; let best = 1e9, res = null;
    const test = (x, y, z, r, v) => { pp.set(x, y, z).sub(o); const t = pp.dot(d); if (t > 0 && pp.lengthSq() - t * t < r * r && t < best) { best = t; res = v; } };
    for (let i = 0; i < P.n; i++) test(P.x[i], P.y[i], P.z[i], Math.max(P.r[i], .3) * 1.1, { rock: i });
    if (res) return res;
    M.slots.forEach((s, i) => test(s.x, s.y, s.z, 1, { slot: i })); if (res) return res;
    const k = -o.z / d.z, x = o.x + d.x * k, y = o.y + d.y * k;
    if (x < -7.4 && x > -17 && y > 22 && y < 33) return { face: 1 };
    if (x > 2.5 && x < 11 && y < -3 && y > -7.2) return { truck: 1 };
    return null;
  }
  const project = (x, y, z) => { pp.set(x, y, z).project(cam); return [(pp.x + 1) / 2 * box.clientWidth, (1 - pp.y) / 2 * box.clientHeight, pp.z < 1]; };

  // --- frame ----------------------------------------------------------------------------------------
  let time = 0, lift = 0;
  function draw(dt, progress) {
    time += dt; const c = M.cfg, R = M.run;
    for (const m of rocks) m.count = 0;
    for (let i = 0; i < P.n; i++) put(P.tone[i], P.x[i], P.y[i], P.z[i], P.r[i], qq.set(P.qx[i], P.qy[i], P.qz[i], P.qw[i]), P.tier[i], P.dust[i], P.r[i] > .28 ? Math.max(0, 1 - P.hp[i] / P.hp0[i]) : 0);
    M.slots.forEach((s, i) => { const k = 1 - (1 - s.grow) ** 2; put(s.tone, s.x - .9 * (1 - k), s.y, s.z, s.r * (.75 + .35 * k), slotQ[i], c.tier, 0, M.arm.slot === i && c.auto ? M.arm.t * .8 : 0); });
    for (const m of rocks) m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = m.dmg.needsUpdate = true;
    const s = parts.swing; swing.position.set(s.cx, s.cy, 0); swing.rotation.z = Math.atan2(s.uy, s.ux);
    for (const [b, t] of belts) t.offset.x = (t.offset.x - b.sv * dt / .7) % 1;
    for (const [b, os] of movers) { const k = Math.abs(b.sv) > .1 ? .035 : 0, ph = time * 60; for (const [o, p0] of os) o.position.set(p0.x + Math.cos(ph) * k, p0.y + Math.sin(ph) * k, p0.z); }
    d1.rotation.z = -M.rollA; d2.rotation.z = M.rollA; rotor.rotation.z = M.millA;
    for (const [g, k] of wheels) g.rotation.z = k === 'jaw' ? -M.jawPhase * .5 : k === 'rollL' ? -M.rollA : k === 'rollR' ? M.rollA : M.millA;
    kit.rolls.visible = c.rolls > 0; kit.noRolls.visible = !c.rolls; kit.mill.visible = c.mill > 0; kit.screen.visible = !!c.screen;
    if (plates.rolls) { plates.rolls.visible = c.rolls > 0; plates.mill.visible = c.mill > 0; }
    const gx = parts.gate.on ? 0 : -2.1; gateMesh.position.x += (parts.gate.cx + gx - gateMesh.position.x) * Math.min(1, dt * 12);
    lift = (lift + dt * 5 * c.belt) % 2; buckets.forEach((b, i) => b.position.y = .1 + i * 2 + lift - 1);
    rig.visible = c.auto > 0;
    if (c.auto) {
      const A = M.arm, sl = A.slot >= 0 ? M.slots[A.slot] : null, hit = sl ? (A.t > .35 && A.t < .7 ? .12 * Math.sin(time * 70) - .1 : A.t >= .7 ? .5 : .25) : .9;
      if (sl) want.set(sl.x + .75 + hit, sl.y + .15, sl.z); else want.set(-6.8, 25, -.5); aim.lerp(want, Math.min(1, dt * 11));
      turret.updateWorldMatrix(true, false); sh.copy(aim).sub(rig.position); turret.rotation.y = Math.atan2(-sh.z, sh.x);
      const h = Math.hypot(sh.x, sh.z) - .7, v = sh.y - 1.7, dd = Math.min(L1 + L2 - .02, Math.hypot(h, v)), b = -Math.acos(Math.max(-1, Math.min(1, (dd * dd - L1 * L1 - L2 * L2) / (2 * L1 * L2))));
      stick.rotation.z = b; boom.rotation.z = Math.atan2(v, h) - Math.atan2(L2 * Math.sin(b), L1 + L2 * Math.cos(b));
    }
    drawTrucks(); drawSite(progress, dt); drawDust(dt); drawCam(dt); gl.render(scene, cam);
  }
  // called when frames run long: trade sharpness, then shadows, for speed
  let tier = 0;
  function lighten() { tier++; if (tier === 1) gl.setPixelRatio(Math.min(1.25, devicePixelRatio || 1)); else if (tier === 2) gl.setPixelRatio(1); else if (tier === 3) sun.castShadow = false; else return; size(); }
  return { draw, lighten, inset, go, orbit, pan, zoom, pick, project, puff, setSite, SITE_COUNT: SITES.length, SITE_POS: [X, G, Z], jolt: a => { shake = Math.min(1.2, shake + a); }, get view() { return view; }, el: gl.domElement, now };
})();
