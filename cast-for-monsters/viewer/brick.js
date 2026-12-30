// Draws packed stud-voxel models and animates their joints.
import * as THREE from './three.module.min.js';

// One stud per block face: raised rounded square, lit top-left edge, dark bottom-right edge.
function studTile() {
  const c = document.createElement('canvas'), S = c.width = c.height = 128, x = c.getContext('2d'), k = S / 32;
  x.fillStyle = '#e6e6e6'; x.fillRect(0, 0, S, S);
  x.strokeStyle = 'rgba(0,0,0,.24)'; x.lineWidth = k * 1.1; x.strokeRect(0, 0, S, S);
  const rr = (o, w, f) => { x.beginPath(); x.roundRect(o * k, o * k, w * k, w * k, 3.2 * k); x.fillStyle = f; x.fill(); };
  x.save(); x.translate(1.7 * k, 1.9 * k); rr(8, 16, '#6e6e6e'); x.restore(); x.save(); x.translate(-.8 * k, -.8 * k); rr(8, 16, '#ffffff'); x.restore(); rr(8, 16, '#f6f6f6');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
let mats;
const getMats = () => mats ||= [new THREE.MeshStandardMaterial({ map: studTile(), vertexColors: true, roughness: .62 }), new THREE.MeshBasicMaterial({ vertexColors: true, color: new THREE.Color(1.8, 1.8, 1.8), toneMapped: false })];

// Same recolouring as tools/export.py, so what you see is what you import.
const ramp = (st, t) => { const n = st.length-1, i = Math.min(n-1, Math.floor(t*n)), f = t*n-i; return st[i].map((v,k) => v+(st[i+1][k]-v)*f); };
export const MUT = {
  None: null,
  Golden: l => ramp([[92,48,6],[214,138,14],[255,201,40],[255,244,170]], l),
  Neon: (l,h) => ramp([[24,8,52],[...hsv(h*1.7+.45,.95,.75)],[...hsv(h*1.7+.45,.75,1)],[255,255,255]], l),
  Frozen: l => ramp([[24,70,140],[74,160,228],[164,222,250],[246,253,255]], l),
  Radioactive: l => ramp([[14,28,14],[42,110,20],[132,232,22],[236,255,120]], l),
  Prismatic: (l,h,p) => { const c = hsv(p,.74,1); return ramp([[c[0]*.35,c[1]*.35,c[2]*.45],c,[(c[0]+255)/2,(c[1]+255)/2,(c[2]+255)/2]], l); },
};
function hsv(h,s,v){ h=((h%1)+1)%1*6; const i=Math.floor(h),f=h-i,p=v*(1-s),q=v*(1-s*f),t=v*(1-s*(1-f)); return [[v,t,p],[q,v,p],[p,v,t],[p,q,v],[t,p,v],[v,p,q]][i%6].map(x=>x*255); }
const hue = (r,g,b) => { const M=Math.max(r,g,b),m=Math.min(r,g,b),d=M-m; if(d<12) return .6; return (M===r?((g-b)/d+6)%6:M===g?(b-r)/d+2:(r-g)/d+4)/6; };

// face corner layout: the two in-plane axes for each of the six directions
const AX = [[1, 2], [1, 2], [0, 2], [0, 2], [0, 1], [0, 1]];
const lin = v => { v /= 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); };
export function build(M) {
  const D = Uint8Array.from(atob(M.data), c => c.charCodeAt(0)), n = M.n, sz = M.size, root = new THREE.Group(), idx = {};
  const nodes = M.rig.map((r, i) => { idx[r.name] = i; const g = new THREE.Group(); g.name = r.name; return g; });
  const piv = M.rig.map(r => r.pivot.map(v => v * sz));
  M.rig.forEach((r, i) => { const p = r.parent == null ? -1 : idx[r.parent], q = p < 0 ? [0, 0, 0] : piv[p]; nodes[i].position.set(piv[i][0] - q[0], piv[i][1] - q[1], piv[i][2] - q[2]); (p < 0 ? root : nodes[p]).add(nodes[i]); });
  const groups = new Map(), box = new THREE.Box3(), v3 = new THREE.Vector3();
  for (let i = 0; i < n; i++) { const o = i * 6, k = D[o + 5] * 2 + M.pal[D[o + 4] - 1][3]; let g = groups.get(k); if (!g) groups.set(k, g = []); g.push(o); }
  const meshes = [];
  for (const [k, L] of groups) {
    const part = k >> 1, glow = k & 1, m = L.length, P = new Uint8Array(m * 16), N = new Int8Array(m * 16), UV = new Uint8Array(m * 8), I = new Uint32Array(m * 6);
    L.forEach((o, f) => {
      const b = D[o + 3], d = b & 7, s = 1 + (b >> 3 & 1), ao = b >> 4, [a0, a1] = AX[d], ax = d >> 1, pos = !(d & 1), q = f * 4;
      for (let c = 0; c < 4; c++) {
        const w = (q + c) * 4, u = (c === 1 || c === 2) ? s : 0, v = c > 1 ? s : 0;
        P[w] = D[o]; P[w + 1] = D[o + 1]; P[w + 2] = D[o + 2]; P[w + a0] += u; P[w + a1] += v; P[w + ax] += pos ? 1 : 0; N[w + ax] = pos ? 127 : -127;
        UV[(q + c) * 2] = ax === 0 ? v : u; UV[(q + c) * 2 + 1] = ax === 0 ? u : v;
      }
      const flip = (ao & 1) + (ao >> 2 & 1) > (ao >> 1 & 1) + (ao >> 3 & 1) ? 1 : 0, cc = pos === (ax !== 1), t = flip ? [1, 2, 3, 1, 3, 0] : [0, 1, 2, 0, 2, 3];
      for (let j = 0; j < 6; j++) I[f * 6 + j] = q + t[cc ? j : 5 - j];
    });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 4)); g.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); g.setAttribute('uv', new THREE.BufferAttribute(UV, 2)); g.setAttribute('color', new THREE.BufferAttribute(new Uint16Array(m * 16), 4, true)); g.setIndex(new THREE.BufferAttribute(I, 1));
    const mesh = new THREE.Mesh(g, getMats()[glow]); mesh.scale.setScalar(sz); mesh.position.set(...[0, 1, 2].map(j => M.lo[j] * sz - piv[part][j])); mesh.castShadow = !glow; mesh.receiveShadow = !glow; mesh.userData.L = L; nodes[part].add(mesh); meshes.push(mesh);
    g.computeBoundingBox(); g.computeBoundingSphere(); box.union(new THREE.Box3(g.boundingBox.min.clone().multiplyScalar(sz).add(v3.set(...M.lo).multiplyScalar(sz)), g.boundingBox.max.clone().multiplyScalar(sz).add(v3)));
  }
  const paint = mut => { const f = MUT[mut], memo = {};
    for (const mesh of meshes) { const A = mesh.geometry.attributes.color, C = A.array;
      mesh.userData.L.forEach((o, i) => {
        const band = mut === 'Prismatic' ? Math.floor((D[o] * .9 + D[o + 1] * .9 + D[o + 2] * .5) / 7) % 8 & 6 : 0, key = D[o + 4] * 8 + band;
        const c = memo[key] ||= (() => { let [r, g, b] = M.pal[D[o + 4] - 1]; if (f) { const l = Math.min(1, (.3 * r + .55 * g + .15 * b) / 255 * .78 + .2); [r, g, b] = f(l, hue(r, g, b), band / 8); } return [lin(r) * 65535, lin(g) * 65535, lin(b) * 65535]; })();
        const ao = D[o + 3] >> 4; for (let q = 0; q < 4; q++) { const e = ao >> q & 1 ? .56 : 1, w = (i * 4 + q) * 4; C[w] = c[0] * e; C[w + 1] = c[1] * e; C[w + 2] = c[2] * e; C[w + 3] = 65535; }
      }); A.needsUpdate = true; } };
  paint('None');
  const ax = M.rig.map(r => new THREE.Vector3(...r.axis));
  // gain: how hard the joints work. jaw: 1 wide open, below 0 shut. Same maths as CreatureAnimator.luau
  const jaws = M.rig.map(r => /^Jaw/.test(r.name) ? -26 : r.name === 'Lid' ? 34 : 0);
  const pose = (t, gain = 1, jaw = 0) => M.rig.forEach((r, i) => { if (r.amp) nodes[i].quaternion.setFromAxisAngle(ax[i], (Math.max(-48, Math.min(48, r.amp * gain * Math.sin(t * r.freq * Math.PI * 1.2 + r.phase))) * (jaws[i] && jaw ? .3 : 1) + jaws[i] * Math.max(-.12, Math.min(1.6, jaw))) * Math.PI / 180); });
  return { root, paint, pose, box, n: M.blocks };
}
export { THREE };
