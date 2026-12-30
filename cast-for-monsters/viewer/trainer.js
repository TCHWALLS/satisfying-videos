// A blocky player doing the exercise of a training zone. Same maths as roblox/scripts/TrainingAnimator.client.luau
import { THREE } from './brick.js';
export function sample(M, t) {
  const K = M.keys; t = ((t % M.time) + M.time) % M.time; let i = 0; while (i < K.length - 2 && t >= K[i + 1][0]) i++;
  const a = K[i], b = K[i + 1]; let u = (t - a[0]) / (b[0] - a[0]); if (!M.linear) u = u * u * (3 - 2 * u); return a.slice(1).map((v, k) => v + (b[k + 1] - v) * u);
}
const R = Math.PI / 180, X = new THREE.Vector3(1, 0, 0), geo = {}, mats = {};
export function figure(shirt = '#ff5147') {
  const root = new THREE.Group(), body = new THREE.Group(), waist = new THREE.Group(), add = (p, x, y, z, w, h, d, c) => { const m = new THREE.Mesh(geo[[w, h, d]] ||= new THREE.BoxGeometry(w, h, d), mats[c] ||= new THREE.MeshStandardMaterial({ color: c })); m.position.set(x, y, z); m.castShadow = m.receiveShadow = true; p.add(m); };
  const joint = (p, x, y) => { const g = new THREE.Group(); g.position.set(x, y, 0); p.add(g); return g; }; root.add(body); body.add(waist); waist.position.y = 2;
  const legR = joint(body, .5, 2), legL = joint(body, -.5, 2), armR = joint(waist, 1.5, 1.6), armL = joint(waist, -1.5, 1.6), item = joint(waist, 0, 0);
  for (const l of [legR, legL]) { add(l, 0, -.8, 0, .95, 1.6, 1, '#2b5fa8'); add(l, 0, -1.8, 0, .98, .4, 1.04, '#ffffff'); } for (const a of [armR, armL]) { add(a, 0, .05, 0, .95, .8, 1, shirt); add(a, 0, -.95, 0, .93, 1.2, .98, '#ffd29b'); }
  add(waist, 0, 1, 0, 2, 2, 1, shirt); add(waist, 0, 2.6, 0, 1.2, 1.2, 1.2, '#ffd29b'); add(waist, 0, 3.25, 0, 2, .25, 2, '#ffe39a'); add(waist, 0, 3.55, 0, 1.2, .5, 1.2, '#ffe39a'); for (const x of [-.25, .25]) add(waist, x, 2.7, -.6, .16, .3, .06, '#10283f');
  const HAND = 1.5, v = new THREE.Vector3(), w = new THREE.Vector3();
  return { root, item, pose(k, M) {
    armR.rotation.set(k[0] * R, 0, k[1] * R); armL.rotation.set(k[2] * R, 0, k[3] * R); legR.rotation.x = k[4] * R; legL.rotation.x = k[5] * R; waist.rotation.set(k[6] * R, k[7] * R, 0); body.position.y = k[8]; body.rotation.y = k[9] * R;
    item.rotation.set((k[0] + (M.grip || 0)) * R, 0, 0); v.set(0, -HAND, 0).applyEuler(armR.rotation).add(armR.position); if (!M.one) v.add(w.set(0, -HAND, 0).applyEuler(armL.rotation).add(armL.position)).multiplyScalar(.5); item.position.copy(v);
  }, hold(o) { item.clear(); if (o) item.add(o); }, hands(out) { root.updateWorldMatrix(true, true); return armR.localToWorld(out.set(0, -HAND, 0)).add(armL.localToWorld(w.set(0, -HAND, 0))).multiplyScalar(.5); } };
}
// place a mover for value m; returns nothing, moves the group
export function moveMover(g, V, m, out) {
  g.position.set(0, 0, 0); g.quaternion.identity(); if (V.kind === 'flash') g.visible = m > .5; else if (V.kind === 'spin') { const p = new THREE.Vector3(...V.pivot); g.quaternion.setFromAxisAngle(new THREE.Vector3(...V.axis), V.amount * m * R); g.position.copy(p).sub(p.clone().applyQuaternion(g.quaternion)); } else g.position.set(...V.axis).multiplyScalar(V.amount * m);
}
const ropeMat = new THREE.MeshStandardMaterial({ color: '#ffe6b0' }), ropeGeo = new THREE.BoxGeometry(.28, .28, 1);
const strand = () => { const m = new THREE.Mesh(ropeGeo, ropeMat); m.castShadow = true; m.visible = false; return m; };
const span = (m, a, b, parent) => { m.visible = true; m.position.copy(a).add(b).multiplyScalar(.5); m.scale.set(1, 1, a.distanceTo(b)); m.lookAt(parent.localToWorld(b.clone())); };
export function trainer(proto, MOVES, shirt) {
  const T = new THREE.Group(), F = figure(shirt), rope = strand(), cable = strand(), bits = [], a = new THREE.Vector3(), b = new THREE.Vector3(); T.add(F.root, rope, cable); T.visible = false; let M, mover, t = 0, tok = 0;
  const sparkGeo = new THREE.BoxGeometry(.45, .45, .45);
  return { T, F, get mover() { return mover; }, get M() { return M; }, async set(level, rod) {
    const n = MOVES[level - 1], k = ++tok, [it, mv] = await Promise.all([n.item && proto(n.item === 'Rod' ? 'Rod' + rod : n.item), n.mover && proto(`Gym${level}_Move`)]); if (k !== tok) return;
    if (M !== n) { t = 0; if (mover) T.remove(mover); mover = mv && mv.root.clone(); if (mover) T.add(mover); } M = n; F.hold(it && it.root.clone()); F.root.position.set(n.at[0], 0, n.at[1]); F.root.rotation.y = n.face * R; rope.visible = cable.visible = false; T.visible = true;
  }, seek(s) { t = s; }, update(dt, speed = 1) {
    if (!M) return; const was = t % M.time; t += dt * speed; const now = t % M.time, k = sample(M, t), V = M.mover; F.pose(k, M); if (mover) moveMover(mover, V, k[10]);
    if (M.rope) { b.set(...M.rope); if (M.ride) b.applyQuaternion(mover.quaternion).add(mover.position); T.worldToLocal(F.hands(a)); span(rope, a, b, T); } if (M.cable) { a.set(...M.cable[0]); b.set(...M.cable[1]).add(mover.position); span(cable, a, b, T); }
    for (const [at, x, y, z, c] of M.fx) if (was <= at ? now > at || now < was : now > at && now < was) for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(sparkGeo, new THREE.MeshBasicMaterial({ color: c })); m.position.set(x, y, z); const q = i * 2.4; bits.push({ m, v: new THREE.Vector3(Math.cos(q) * (3 + i % 3 * 2), 7 + i % 4 * 2, Math.sin(q) * (3 + i % 3 * 2)), l: .7 }); T.add(m); }
    for (let i = bits.length; i--;) { const s = bits[i]; s.l -= dt; if (s.l <= 0) { T.remove(s.m); s.m.material.dispose(); bits.splice(i, 1); continue; } s.v.y -= 26 * dt; s.m.position.addScaledVector(s.v, dt); s.m.scale.setScalar(s.l / .7); }
  } };
}
