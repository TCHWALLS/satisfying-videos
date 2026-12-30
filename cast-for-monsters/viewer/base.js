// The player base: plot, six tanks at any level, glass, water and swimming fish.
import { THREE, build } from './brick.js';
const glass = new THREE.MeshBasicMaterial({ color: '#e8faff', transparent: true, opacity: .06, depthWrite: false }), water = new THREE.MeshBasicMaterial({ color: '#35b8ff', transparent: true, opacity: .11, depthWrite: false, side: THREE.DoubleSide });
export function tank(M) {
  const b = build(M);
  for (const p of M.panes) { const s = p.hi.map((v, i) => v - p.lo[i]), m = new THREE.Mesh(new THREE.BoxGeometry(...s), p.kind === 'glass' ? glass : water); m.position.set(...p.hi.map((v, i) => (v + p.lo[i]) / 2)); m.renderOrder = p.kind === 'glass' ? 2 : 1; b.root.add(m); }
  return Object.assign(b, { swim: M.swim });
}
// Evenly spaced racetrack loops, the same maths as roblox/scripts/TankFish.client.luau
export function swimPose(S, i, n, t) {
  const L = S.layers, l = i % L, m = Math.ceil((n - l) / L), k = Math.floor(i / L), f = S.fish, [w, h, d] = S.hi.map((v, q) => v - S.lo[q]);
  const r = d / 2 - f * .28, a = Math.max(0, w / 2 - f * .3 - r), P = 4 * a + 2 * Math.PI * r; let s = ((k / m + l * .37) * P + t * (1.1 + f * .16)) % P, x, z, dx, dz;
  const arc = Math.PI * r;
  if (s < 2 * a) { x = -a + s; z = -r; dx = 1; dz = 0; } else if ((s -= 2 * a) < arc) { const q = s / r; x = a + Math.sin(q) * r; z = -Math.cos(q) * r; dx = Math.cos(q); dz = Math.sin(q); }
  else if ((s -= arc) < 2 * a) { x = a - s; z = r; dx = -1; dz = 0; } else { const q = (s - 2 * a) / r; x = -a - Math.sin(q) * r; z = Math.cos(q) * r; dx = -Math.cos(q); dz = -Math.sin(q); }
  return { x: (S.lo[0] + S.hi[0]) / 2 + x, y: S.lo[1] + h * (l + .5) / L + Math.sin(t * 1.3 + i) * .06 * f, z: (S.lo[2] + S.hi[2]) / 2 + z, yaw: Math.atan2(-dx, -dz) + Math.sin(t * 5 + i * 2) * .09 };
}
