"""Build everything: GLB models for Roblox Studio, mutation textures, rig data and viewer data.
    python3 export.py"""
import io, json, os, struct, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
import creatures, zones
from kit import BOX, SPIKE, TAPER, SKIN
from pack import pack
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
GRID, TILE, MAXTRI = 32, 32, 19000            # Studio's importer caps a mesh at 20,000 triangles

# --- unit block shapes as lists of (corner loop, uv loop) ---------------------------------
def faces():
    c = lambda *s: np.array(s, float)*.5; q = [(0, 0), (1, 0), (1, 1), (0, 1)]
    box = [([c(1,-1,1), c(1,-1,-1), c(1,1,-1), c(1,1,1)], q), ([c(-1,-1,-1), c(-1,-1,1), c(-1,1,1), c(-1,1,-1)], q), ([c(-1,1,1), c(1,1,1), c(1,1,-1), c(-1,1,-1)], q),
           ([c(-1,-1,1), c(1,-1,1), c(1,1,1), c(-1,1,1)], q), ([c(1,-1,-1), c(-1,-1,-1), c(-1,1,-1), c(1,1,-1)], q), ([c(-1,-1,-1), c(1,-1,-1), c(1,-1,1), c(-1,-1,1)], q)]
    b = [c(-1,-1,0), c(0,-1,1), c(1,-1,0), c(0,-1,-1)]; t = c(0,1,0)
    sp = [([b[i], b[(i+1) % 4], t], [(.1, .1), (.9, .1), (.5, .9)]) for i in range(4)]
    s = [c(-1,-1,-1), c(-1,-1,1), c(1,-1,1), c(1,-1,-1)]; T = [np.array([p[0]*.55, .5, p[2]*.55]) for p in s]
    tp = [([s[i], s[(i+1) % 4], T[(i+1) % 4], T[i]], q) for i in range(4)]+[(T, q)]
    return {BOX: box, SPIKE: sp, TAPER: tp, SKIN: box[:5]}
F = faces(); TRI = {k: sum(len(f[0])-2 for f in v) for k, v in F.items()}

# --- colours --------------------------------------------------------------------------------
def ramp(st, t): n = len(st)-1; i = min(n-1, int(t*n)); f = t*n-i; return [a+(b-a)*f for a, b in zip(st[i], st[i+1])]
def hsv(h, s, v): import colorsys; return [x*255 for x in colorsys.hsv_to_rgb(h % 1, s, v)]
def hue(r, g, b):
    M, m = max(r, g, b), min(r, g, b); d = M-m
    return .6 if d < 12 else (((g-b)/d) % 6 if M == r else (b-r)/d+2 if M == g else (r-g)/d+4)/6
def mutate(kind, c, p):
    r, g, b = c
    if kind == 'Normal': return c
    l = min(1, (.3*r+.55*g+.15*b)/255*.78+.2); h = hue(r, g, b)
    if kind == 'Golden': return ramp([[92,48,6],[214,138,14],[255,201,40],[255,244,170]], l)
    if kind == 'Neon': return ramp([[24,8,52], hsv(h*1.7+.45,.95,.75), hsv(h*1.7+.45,.75,1), [255,255,255]], l)
    if kind == 'Frozen': return ramp([[24,70,140],[74,160,228],[164,222,250],[246,253,255]], l)
    if kind == 'Radioactive': return ramp([[14,28,14],[42,110,20],[132,232,22],[236,255,120]], l)
    k = hsv(p, .74, 1); return ramp([[k[0]*.35, k[1]*.35, k[2]*.45], k, [(x+255)/2 for x in k]], l)
MUTS = ['Normal', 'Golden', 'Neon', 'Frozen', 'Radioactive', 'Prismatic']
def stamp(style):
    t = np.full((TILE, TILE), 1.0); w = TILE
    def bev(a, b, s, e): t[b:b+e, a:a+s] = 1.1; t[b:b+s, a:a+e] = 1.1; t[b+s-e:b+s, a:a+s] = .78; t[b:b+s, a+s-e:a+s] = .78
    if style:
        for i in range(4):
            for j in range(4): bev(i*8+2, j*8+2, 4, 1)
    else: bev(0, 0, w, 2)
    return t[..., None]
STAMP = [stamp(0), stamp(1)]

def glb(path, prims, png):
    """prims: [(name, pos, nrm, uv, idx, glow_hex|None)]"""
    bin_, views, acc, meshes, nodes = bytearray(), [], [], [], []
    def view(b, target=None):
        while len(bin_) % 4: bin_.append(0)
        views.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(b), **({'target': target} if target else {}))); bin_.extend(b); return len(views)-1
    mats = [dict(name='Bricks', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.75))]; glow = {}
    for name, P, N, T, I, g in prims:
        a = []
        for d, ty in ((P, 'VEC3'), (N, 'VEC3'), (T, 'VEC2')):
            x = dict(bufferView=view(d.astype('<f4').tobytes(), 34962), componentType=5126, count=len(d), type=ty)
            if d is P: x['min'], x['max'] = [float(v) for v in d.min(0).astype('f4')], [float(v) for v in d.max(0).astype('f4')]
            acc.append(x); a.append(len(acc)-1)
        acc.append(dict(bufferView=view(I.astype('<u4').tobytes(), 34963), componentType=5125, count=len(I), type='SCALAR'))
        if g and g not in glow:
            lin = [round((int(g[i:i+2], 16)/255)**2.2, 4) for i in (0, 2, 4)]; glow[g] = len(mats); mats.append(dict(name='Glow_'+g, pbrMetallicRoughness=dict(baseColorFactor=lin+[1], metallicFactor=0, roughnessFactor=1), emissiveFactor=lin))
        meshes.append(dict(name=name, primitives=[dict(attributes=dict(POSITION=a[0], NORMAL=a[1], TEXCOORD_0=a[2]), indices=len(acc)-1, material=glow[g] if g else 0)])); nodes.append(dict(name=name, mesh=len(meshes)-1))
    iv = view(png)
    while len(bin_) % 4: bin_.append(0)
    root = os.path.splitext(os.path.basename(path))[0]; nodes.append(dict(name=root, children=list(range(len(nodes)))))
    J = dict(asset=dict(version='2.0', generator='cast-for-monsters'), scene=0, scenes=[dict(nodes=[len(nodes)-1])], nodes=nodes, meshes=meshes, materials=mats, accessors=acc, bufferViews=views,
             buffers=[dict(byteLength=len(bin_))], images=[dict(bufferView=iv, mimeType='image/png')], samplers=[dict(magFilter=9729, minFilter=9987)], textures=[dict(source=0, sampler=0)])
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(bin_))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(bin_), b'BIN\0')+bin_)

def export(m, out, creature):
    B = m.B; col = np.array([b[3] for b in B], 'u1'); allp = np.array([b[0] for b in B]); z = allp@np.array([.9, .9, .5]); span = float((allp.max(0)-allp.min(0)).max())
    n = 110 if creature else 500
    img = Image.fromarray(col[None]).quantize(n, method=Image.Quantize.MEDIANCUT, dither=0) if n <= 256 else None
    if img: pal = np.array(img.getpalette()[:n*3]).reshape(-1, 3); ci = np.array(img)[0]; cc = [tuple(int(v) for v in pal[i]) for i in ci]
    else: q = np.minimum(255, (np.round(col/12)*12)).astype(int); cc = [tuple(int(v) for v in c) for c in q]
    band = np.floor((z-allp.min(0)@np.array([.9, .9, .5]))/span*12).astype(int) % 8 if creature else np.zeros(len(B), int)
    tiles = {}; tid = [tiles.setdefault((cc[i], B[i][5], int(band[i])), len(tiles)) for i in range(len(B))]
    if len(tiles) > GRID*GRID:                    # too many: fold rare tiles into the nearest common one
        cnt = np.bincount(tid); keys = list(tiles); keep = np.argsort(-cnt)[:GRID*GRID]; K = np.array([[*keys[k][0], keys[k][1]*999, keys[k][2]*40] for k in keep]); mp = {}
        for i, k in enumerate(keys): mp[i] = int(np.argmin(np.abs(K-np.array([*k[0], k[1]*999, k[2]*40])).sum(1)))
        tid = [mp[t] for t in tid]; tiles = {keys[k]: i for i, k in enumerate(keep)}
    def atlas(kind):
        A = np.zeros((GRID*TILE, GRID*TILE, 3), 'u1')
        for (c, st, bd), i in tiles.items(): y, x = divmod(i, GRID); A[y*TILE:(y+1)*TILE, x*TILE:(x+1)*TILE] = np.clip(STAMP[st]*np.array(mutate(kind, c, bd/8)), 0, 255)
        f = io.BytesIO(); Image.fromarray(A).save(f, 'PNG', optimize=True); return f.getvalue()
    # group blocks into meshes under the triangle cap
    groups, glows = {}, []
    for i, b in enumerate(B):
        g = None
        if b[6]:
            for h in glows:
                if sum(abs(x-y) for x, y in zip(h, b[3])) < 90: g = h; break
            else: g = b[3]; glows.append(g)
        groups.setdefault((b[7], g), []).append(i)
    prims, info, tot = [], [], 0
    for (part, g), ids in groups.items():
        if not creature: ids.sort(key=lambda i: (B[i][0][0] > 0, -B[i][0][2]))
        chunks, cur, t = [], [], 0
        for i in ids:
            k = TRI[B[i][4]]
            if t+k > MAXTRI: chunks.append(cur); cur, t = [], 0
            cur.append(i); t += k
        chunks.append(cur)
        for c, ch in enumerate(chunks):
            P, N, T, I = [], [], [], []
            for i in ch:
                p, R, s, _, sh, st, _, _ = B[i]; ty, tx = divmod(tid[i], GRID); s = np.array(s)
                for loop, uv in F[sh]:
                    v = [p+R@(q*s) for q in loop]; nn = np.cross(v[1]-v[0], v[2]-v[0]); l = np.linalg.norm(nn); nn = nn/l if l > 1e-12 else R[:, 1]; o = len(P)
                    for q, (a, b_) in zip(v, uv): P.append(q); N.append(nn); T.append(((tx+.06+.88*a)/GRID, (ty+.06+.88*(1-b_))/GRID))
                    for k in range(1, len(loop)-1): I += [o, o+k, o+k+1]
            P = np.array(P); hx = '%02X%02X%02X' % g if g else None; name = f'{part}_{c+1}' if not g else f'{part}_Glow_{hx}'+(f'_{c+1}' if c else '')
            prims.append((name, P, np.array(N), np.array(T), np.array(I), hx)); lo, hi = P.min(0), P.max(0); tot += len(I)//3
            info.append(dict(name=name, part=part, center=[round(float(x), 4) for x in (lo+hi)/2], size=[round(float(x), 4) for x in hi-lo]))
    os.makedirs(out, exist_ok=True); glb(f'{out}/{m.name}.glb', prims, atlas('Normal'))
    if creature:
        os.makedirs(f'{ROOT}/roblox/textures', exist_ok=True)
        for k in MUTS: open(f'{ROOT}/roblox/textures/{m.name}_{k}.png', 'wb').write(atlas(k))
    return info, tot, len(prims)

def job(a):
    kind, i = a; m = (creatures.ALL[i][2] if kind == 'c' else zones.ALL[i])()
    info, tri, n = export(m, f"{ROOT}/roblox/{'creatures' if kind == 'c' else 'zones'}", kind == 'c')
    os.makedirs(f'{ROOT}/viewer/data', exist_ok=True); json.dump(pack(m), open(f'{ROOT}/viewer/data/{m.name}.json', 'w'), separators=(',', ':'))
    return kind, i, m.name, m.rig, info, len(m.B), tri, n

def lua(v, ind='\t'):
    if v is None: return 'nil'
    if isinstance(v, bool): return str(v).lower()
    if isinstance(v, (int, float)): return ('%.4f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
    if isinstance(v, str): return json.dumps(v)
    if isinstance(v, list): return '{ '+', '.join(lua(x) for x in v)+' }'
    return '{ '+', '.join(f'{k} = {lua(x)}' for k, x in v.items() if x is not None)+' }'

if __name__ == '__main__':
    with Pool(4) as p: R = p.map(job, [('z', i) for i in range(5)]+[('c', i) for i in range(10)], 1)
    L = ['-- Generated by tools/export.py. Do not edit by hand.', '-- Joints, mesh centres and sizes in file space (studs), used by CreatureAnimator.', 'return {']
    for k, i, name, rig, info, nb, tri, n in R:
        print(f'{name:26} {nb:6} bricks {tri:7} triangles {n:3} meshes')
        if k == 'c':
            L.append(f'\t{name} = {{'); L.append(f'\t\tzone = {lua(creatures.ALL[i][0])}, rarity = {lua(creatures.ALL[i][1])},'); L.append('\t\tjoints = {')
            L += [f'\t\t\t{lua(dict(name=r, **v))},' for r, v in rig.items()]; L.append('\t\t},'); L.append('\t\tmeshes = {'); L += [f'\t\t\t{lua(q)},' for q in info]; L += ['\t\t},', '\t},']
    L.append('\t_zones = {'); L += [f"\t\t{name} = {lua({k: v for k, v in next(q for q in info if q['name'] == 'Ground_1').items() if k in ('center', 'size')})}," for k, i, name, rig, info, *_ in R if k == 'z']; L.append('\t},')
    L.append('}'); open(f'{ROOT}/roblox/scripts/RigData.luau', 'w').write('\n'.join(L)+'\n')
