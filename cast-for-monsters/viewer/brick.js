// Draws packed brick models with instancing and animates their joints.
import * as THREE from './three.module.min.js';

const geos = (() => {
  const box = new THREE.BoxGeometry(1, 1, 1);
  const cone = (top) => {           // four-sided shard (top=0) or frustum
    const b = [[-.5,-.5,0],[0,-.5,.5],[.5,-.5,0],[0,-.5,-.5]], sq = [[-.5,-.5,-.5],[-.5,-.5,.5],[.5,-.5,.5],[.5,-.5,-.5]];
    const B = top ? sq : b, pos = [], uv = [];
    const T = B.map(p => [p[0]*top, .5, p[2]*top]);
    for (let i = 0; i < 4; i++) { const j = (i+1)%4;
      pos.push(...B[i], ...B[j], ...T[j]); uv.push(.08,.08,.92,.08,top?.92:.5,.92);
      if (top) { pos.push(...B[i], ...T[j], ...T[i]); uv.push(.08,.08,.92,.92,.08,.92); } }
    if (top) { pos.push(...T[0],...T[1],...T[2],...T[0],...T[2],...T[3]); uv.push(0,0,0,1,1,1,0,0,1,1,1,0); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos,3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv,2)); g.computeVertexNormals(); return g;
  };
  return [box, cone(0), cone(.55), box];
})();

function tile(style) {
  const c = document.createElement('canvas'), S = c.width = c.height = 128, x = c.getContext('2d');
  x.fillStyle = '#f2f2f2'; x.fillRect(0,0,S,S);
  const bev = (a,b,w,h,e,up) => { x.fillStyle = up?'#fff':'#c4c4c4'; x.fillRect(a,b,w,e); x.fillRect(a,b,e,h); x.fillStyle = up?'#bcbcbc':'#fff'; x.fillRect(a,b+h-e,w,e); x.fillRect(a+w-e,b,e,h); };
  if (style) for (let i=0;i<4;i++) for (let j=0;j<4;j++) { x.fillStyle='#fafafa'; x.fillRect(i*32+9,j*32+9,14,14); bev(i*32+9,j*32+9,14,14,2,true); }
  else { bev(0,0,S,S,7,true); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
let mats;
const getMats = () => mats ||= [0,1].map(s => [new THREE.MeshStandardMaterial({map: tile(s), roughness:.72}), new THREE.MeshBasicMaterial({map: tile(s), toneMapped:false})]);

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

export function build(M) {
  M.span ||= (M.rig, M.sc*65535);
  const raw = Uint8Array.from(atob(M.data), c => c.charCodeAt(0)).buffer, n = M.n;
  const P = new Uint16Array(raw,0,n*3), Q = new Int16Array(raw,n*6,n*4), S = new Uint16Array(raw,n*14,n*3), C = new Uint8Array(raw,n*20,n*3), F = new Uint8Array(raw,n*23,n*2);
  const root = new THREE.Group(), idx = {}, nodes = M.rig.map((r,i) => { idx[r.name]=i; const g = new THREE.Group(); g.name=r.name; return g; });
  M.rig.forEach((r,i) => { const par = r.parent==null ? null : M.rig[idx[r.parent]], pp = par ? par.pivot : [0,0,0];
    nodes[i].position.set(r.pivot[0]-pp[0], r.pivot[1]-pp[1], r.pivot[2]-pp[2]); (par ? nodes[idx[r.parent]] : root).add(nodes[i]); });
  const groups = new Map();
  for (let i=0;i<n;i++) { const k = F[i*2]+F[i*2+1]*256; (groups.get(k) || groups.set(k,[]).get(k)).push(i); }
  const meshes = [], m4 = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(), col = new THREE.Color();
  for (const [k, list] of groups) {
    const f = k & 255, part = k >> 8, piv = M.rig[part].pivot, glow = f>>3&1;
    const mesh = new THREE.InstancedMesh(geos[f&3], getMats()[f>>2&1][glow], list.length);
    list.forEach((i,j) => { p.set(P[i*3]*M.sc+M.lo[0]-piv[0], P[i*3+1]*M.sc+M.lo[1]-piv[1], P[i*3+2]*M.sc+M.lo[2]-piv[2]);
      q.set(Q[i*4]/32767,Q[i*4+1]/32767,Q[i*4+2]/32767,Q[i*4+3]/32767).normalize(); s.set(S[i*3]*M.mx,S[i*3+1]*M.mx,S[i*3+2]*M.mx); mesh.setMatrixAt(j, m4.compose(p,q,s)); });
    mesh.castShadow = !glow; mesh.receiveShadow = !glow; mesh.userData.list = list; nodes[part].add(mesh); meshes.push(mesh);
  }
  const paint = (mut) => { const f = MUT[mut];
    for (const mesh of meshes) mesh.userData.list.forEach((i,j) => { let r=C[i*3],g=C[i*3+1],b=C[i*3+2];
      if (f) { const l = Math.min(1,(.3*r+.55*g+.15*b)/255*.78+.2); [r,g,b] = f(l,hue(r,g,b),Math.floor((P[i*3]*.9+P[i*3+1]*.9+P[i*3+2]*.5)*M.sc/M.span*12)%8/8); }
      mesh.setColorAt(j, col.setRGB(r/255,g/255,b/255,THREE.SRGBColorSpace)); });
    meshes.forEach(m => { if (m.instanceColor) m.instanceColor.needsUpdate = true; }); };
  paint('None');
  const ax = M.rig.map(r => new THREE.Vector3(...r.axis));
  const pose = t => M.rig.forEach((r,i) => { if (r.amp) nodes[i].quaternion.setFromAxisAngle(ax[i], r.amp*Math.PI/180*Math.sin(t*r.freq*Math.PI*2*.6+r.phase)); });
  const box = new THREE.Box3(); for (let i=0;i<n;i++) box.expandByPoint(p.set(P[i*3]*M.sc+M.lo[0],P[i*3+1]*M.sc+M.lo[1],P[i*3+2]*M.sc+M.lo[2]));
  return { root, paint, pose, box, n };
}
export { THREE };
