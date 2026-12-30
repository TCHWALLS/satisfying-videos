// Plays a creature's own bite, break-off and reel-in. Same maths as roblox/scripts/CatchAnimator.luau
import { THREE } from './brick.js';
const N = 10;
// where a run of beats is at time t: out = [side, up, away, pitch, yaw, roll, size, gain, jaw, reeled]
export function sampleMoves(BEATS, run, t, out = []) {
  let i = 0; while (i < run.length - 1 && t >= run[i][1]) t -= run[i++][1];
  const [name, sec, far] = run[i], B = BEATS[name], K = B.keys, u = Math.min(1, Math.max(0, t / sec)); let k = 0; while (k < K.length - 2 && u >= K[k + 1][0]) k++;
  const a = K[k], b = K[k + 1], w = (u - a[0]) / (b[0] - a[0]), p = K[Math.max(0, k - 1)], q = K[Math.min(K.length - 1, k + 2)];
  for (let c = 1; c <= N; c++) { let v; if (B.smooth && c < 8) { const m = b[0] - a[0], ma = k ? (b[c] - p[c]) / (b[0] - p[0]) * m : b[c] - a[c], mb = k < K.length - 2 ? (q[c] - a[c]) / (q[0] - a[0]) * m : b[c] - a[c], w2 = w * w, w3 = w2 * w; v = (2 * w3 - 3 * w2 + 1) * a[c] + (w3 - 2 * w2 + w) * ma + (3 * w2 - 2 * w3) * b[c] + (w3 - w2) * mb; }
    else v = a[c] + (b[c] - a[c]) * (B.smooth ? w : w * w * (3 - 2 * w)); out[c - 1] = c < 4 ? v * far : v; }
  if (i && run[0].reel) out[9] = 1; out.beat = i; out.u = u; return out;
}
export const runTime = run => run.reduce((a, b) => a + b[1], 0);
const R = Math.PI / 180, fwd = new THREE.Vector3(), base = new THREE.Vector3(), e = new THREE.Euler(), off = new THREE.Vector3(), qb = new THREE.Quaternion(), qe = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
// Puts the creature in the world. Its mouth meets the hook; reeled 0..1 carries it to hand (a point on the ground in front of the player).
export function placeCreature(root, box, s, hook, hand, scale) {
  const c = box.getCenter(new THREE.Vector3()), z = box.getSize(new THREE.Vector3()), unit = Math.max(z.x, z.y, z.z) * .8 * scale, p = s[9], S = scale * Math.max(.01, s[6]);
  base.copy(hook).lerp(hand, p); base.y += z.y * scale * (.08 + .42 * p); fwd.copy(hand).sub(hook); qb.setFromAxisAngle(Y, Math.atan2(-fwd.x, -fwd.z));
  off.set(s[0] * unit, s[1] * unit, s[2] * unit + z.z * scale / 2).applyQuaternion(qb); base.add(off); qe.setFromEuler(e.set(s[3] * R, s[4] * R, s[5] * R, 'YXZ')); root.quaternion.copy(qb).multiply(qe); root.scale.setScalar(S);
  root.position.copy(c).multiplyScalar(-S).applyQuaternion(root.quaternion).add(base); return base;
}
// the creature's own fight beat, gentler and looping, while the player makes up their mind
export function restless(BEATS, moves, t, out) { const b = moves.escape[0], T = b[1] * 1.6; return sampleMoves(BEATS, [[b[0], T, b[2] * .45]], t % T, out); }
export function readRoster(D) { for (const c of D.creatures) c.moves.land[0].reel = true; D.by = Object.fromEntries(D.creatures.map(c => [c.file, c])); D.zones = [...Array(10)].map((_, z) => D.creatures.filter(c => c.zone === z + 1)); return D; }
