"""Build everything: GLB models for Roblox Studio, mutation textures, rig data and viewer data.
    python3 export.py          everything, about a minute
    python3 export.py data     only the script data and viewer lists, from the last full run (use after changing numbers or moves)"""
import io, json, os, pickle, struct, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image
import base, bites, cast, catch, gear, icons, moves, roster, shop, zones2 as zones
from pack import pack
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MAXQ = 9500                       # Studio's importer caps a mesh at 20,000 triangles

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
def stud(px):
    """2x2 raised rounded studs, lit top-left and dark bottom-right"""
    k = 4; S = px//2*k; y, x = (np.mgrid[0:S, 0:S]+.5)/S
    def rr(dx, dy): q = np.maximum(np.abs(np.stack([x-.5-dx, y-.5-dy]))-.15, 0); return np.hypot(*q) < .1
    t = np.full((S, S), .93); t[(x < .018) | (x > .982) | (y < .018) | (y > .982)] = .8; t[rr(.05, .055)] = .52; t[rr(-.025, -.025)] = 1.08; t[rr(0, 0)] = 1.0
    return np.tile(t.reshape(px//2, k, px//2, k).mean((1, 3)), (2, 2))

def glb(path, prims, png):
    """prims: [(name, pos, nrm, uv, vertex colour, idx, glow_hex|None)]"""
    bin_, views, acc, meshes, nodes = bytearray(), [], [], [], []
    def view(b, target=None):
        while len(bin_) % 4: bin_.append(0)
        views.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(b), **({'target': target} if target else {}))); bin_.extend(b); return len(views)-1
    mats = [dict(name='Studs', pbrMetallicRoughness=dict(baseColorTexture=dict(index=0), metallicFactor=0, roughnessFactor=.75))]; glow = {}
    for name, P, N, T, K, I, g in prims:
        a = []
        for d, ty in ((P, 'VEC3'), (N, 'VEC3'), (T, 'VEC2')):
            x = dict(bufferView=view(d.astype('<f4').tobytes(), 34962), componentType=5126, count=len(d), type=ty)
            if d is P: x['min'], x['max'] = [float(v) for v in d.min(0).astype('f4')], [float(v) for v in d.max(0).astype('f4')]
            acc.append(x); a.append(len(acc)-1)
        acc.append(dict(bufferView=view(K.tobytes(), 34962), componentType=5121, normalized=True, count=len(K), type='VEC4'))
        acc.append(dict(bufferView=view(I.astype('<u2').tobytes(), 34963), componentType=5123, count=len(I), type='SCALAR'))
        if g and g not in glow:
            lin = [round((int(g[i:i+2], 16)/255)**2.2, 4) for i in (0, 2, 4)]; glow[g] = len(mats); mats.append(dict(name='Glow_'+g, pbrMetallicRoughness=dict(baseColorFactor=lin+[1], metallicFactor=0, roughnessFactor=1), emissiveFactor=lin))
        meshes.append(dict(name=name, primitives=[dict(attributes=dict(POSITION=a[0], NORMAL=a[1], TEXCOORD_0=a[2], COLOR_0=len(acc)-2), indices=len(acc)-1, material=glow[g] if g else 0)])); nodes.append(dict(name=name, mesh=len(meshes)-1))
    iv = view(png)
    while len(bin_) % 4: bin_.append(0)
    root = os.path.splitext(os.path.basename(path))[0]; nodes.append(dict(name=root, children=list(range(len(nodes)))))
    J = dict(asset=dict(version='2.0', generator='cast-for-monsters'), scene=0, scenes=[dict(nodes=[len(nodes)-1])], nodes=nodes, meshes=meshes, materials=mats, accessors=acc, bufferViews=views,
             buffers=[dict(byteLength=len(bin_))], images=[dict(bufferView=iv, mimeType='image/png')], samplers=[dict(magFilter=9729, minFilter=9987)], textures=[dict(source=0, sampler=0)])
    j = json.dumps(J, separators=(',', ':')).encode(); j += b' '*(-len(j) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28+len(j)+len(bin_))+struct.pack('<I4s', len(j), b'JSON')+j+struct.pack('<I4s', len(bin_), b'BIN\0')+bin_)

CORNERS = {0: (1, 2), 1: (0, 2), 2: (0, 1)}
def export(m, out, creature, textures=True, ATLAS=1024):
    Q = m.quads(True, m.name.startswith('Hub') and 'floor' or not creature).astype(int); p, d, size, ao, col, part = Q[:, :3], Q[:, 3], Q[:, 4], Q[:, 5], Q[:, 6], Q[:, 7]; ax = d >> 1
    swap = (ax == 0) & True; ao = np.where(swap, (ao & 5) | (ao >> 3 & 1) << 1 | (ao >> 1 & 1) << 3, ao)          # corner bits -> uv order
    glow = np.array([False]+[g for _, g in m.pal[1:]])[col]; band = (np.floor((p@np.array([.9, .9, .5]))/7).astype(int) % 8)//2*2 if creature else np.zeros(len(Q), int)
    # atlas: one big tile (2x2 studs) per colour and rainbow band, neighbours in similar colours, so mipmaps stay clean.
    # Corner shading travels as vertex colour.
    key = np.stack([col, band], 1)[~glow]; tiles, tid = np.unique(key, axis=0, return_inverse=True); tid = tid.ravel(); grid = max(8, int(np.ceil(np.sqrt(len(tiles))))); grid += grid % 2; px = ATLAS//grid//2*2; tex = stud(px)[..., None]
    pos = np.array([(i % grid, i//grid) for i in range(len(tiles))])
    def atlas(kind):
        A = np.zeros((ATLAS, ATLAS, 3), 'u1'); A[:] = mutate(kind, m.pal[tiles[-1][0] if len(tiles) else 1][0], .5)
        for (c, b), (tx, ty) in zip(tiles, pos): A[ty*px:(ty+1)*px, tx*px:(tx+1)*px] = np.clip(tex*np.array(mutate(kind, m.pal[c][0], b/8)), 0, 255)
        f = io.BytesIO(); Image.fromarray(A).save(f, 'PNG', optimize=True); return f.getvalue()
    UV = np.zeros((len(Q), 2)); UV[~glow] = pos.reshape(-1, 2)[tid]
    prims, info, tot, glows = [], [], 0, {}
    for g in sorted({(int(a), int(c) if q else 0) for a, c, q in zip(part, col, glow)}):
        sel = np.nonzero((part == g[0]) & ((col == g[1]) & glow if g[1] else ~glow))[0]
        if not creature: sel = sel[np.lexsort((-p[sel, 2], p[sel, 0] > m.n[0]//2))]
        hx = '%02X%02X%02X' % m.pal[g[1]][0] if g[1] else None
        for c in range(0, len(sel), MAXQ):
            i = sel[c:c+MAXQ]; n = len(i); V = np.repeat(p[i][:, None].astype(float), 4, 1); T = np.zeros((n, 4, 2)); N = np.zeros((n, 4, 3)); K = np.full((n, 4, 4), 255, 'u1'); r = np.arange(n); s = size[i]; X = ax[i]; plus = d[i] % 2 == 0
            V[r, :, X] += plus[:, None]; N[r, :, X] = np.where(plus, 1, -1)[:, None]
            for q, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
                ua = np.where(X == 0, 2, 0); va = np.where(X == 1, 2, 1); V[r, q, ua] += u*s; V[r, q, va] += v*s
                w = np.where(s == 2, 1, .5); e = 4/px; T[:, q, 0] = (UV[i, 0]+np.clip(u*w, e, 1-e))*px/ATLAS; T[:, q, 1] = (UV[i, 1]+np.clip((1-v)*w, e, 1-e))*px/ATLAS; K[:, q, :3] = np.where(ao[i] >> q & 1, 143, 255)[:, None]
            ccw = plus == (X == 2); o = np.arange(n)[:, None]*4; a = ao[i]; flip = (a & 1)+(a >> 2 & 1) > (a >> 1 & 1)+(a >> 3 & 1); I = np.where(flip[:, None], [[1, 2, 3, 1, 3, 0]], [[0, 1, 2, 0, 2, 3]]); I = np.where(ccw[:, None], I, I[:, ::-1])+o
            V = ((V+m.lo)*m.size).reshape(-1, 3); lo, hi = V.min(0), V.max(0); pn = m.parts[g[0]]; k = c//MAXQ+1; name = f'{pn}_{k}' if not hx else f'{pn}_Glow_{hx}'+(f'_{k}' if k > 1 else '')
            prims.append((name, V, N.reshape(-1, 3), T.reshape(-1, 2), K.reshape(-1, 4), I.ravel(), hx)); tot += 2*n; info.append(dict(name=name, part=pn, center=[round(float(x), 4) for x in (lo+hi)/2], size=[round(float(x), 4) for x in hi-lo]))
            if hx: glows[hx] = {k: '%02X%02X%02X' % tuple(int(min(255, max(0, x))) for x in mutate(k, m.pal[g[1]][0], .5)) for k in MUTS[1:]}
    os.makedirs(out, exist_ok=True); glb(f'{out}/{m.name}.glb', prims, atlas('Normal'))
    if creature and textures:
        os.makedirs(f'{ROOT}/roblox/textures', exist_ok=True)
        for k in MUTS: open(f'{ROOT}/roblox/textures/{m.name}_{k}.png', 'wb').write(atlas(k))
    rig = {k: dict(v, pivot=[round(x*m.size, 4) for x in v['pivot']]) for k, v in m.rig.items()}
    return info, tot, len(prims), rig, glows, px

def job(a):
    kind, i = a; m = roster.ALL[i][2]() if kind == 'c' else zones.ALL[i]() if kind == 'z' else base.TANKS[i]().finish() if kind == 't' else base.MINIS[i]() if kind == 'm' else gear.GYMS[i]()[0].finish() if kind == 'g' else gear.GYMS[i]()[1].finish() if kind == 'v' else gear.PROPS[i]() if kind == 'o' else icons.ALL[i]() if kind == 'i' else gear.RODS[i]() if kind == 'r' else base.PLOT[i]()
    out = f"{ROOT}/roblox/{dict(c='creatures', z='zones').get(kind, 'base')}"; info, tri, n, rig, glows, px = export(m, out, not (kind == 'z' or (kind == 'b' and i < 4)), kind in 'cm', 512 if kind in 'mrvoi' else 1024)
    os.makedirs(f'{ROOT}/viewer/data', exist_ok=True); P = pack(m, m.quads(True, 'floor' if kind == 'b' and i < 4 else kind == 'z')); P['lo'] = [float(v) for v in m.lo]; x = {k: getattr(m, k) for k in ('panes', 'swim', 'len', 'tip') if hasattr(m, k)}; P.update(x); json.dump(P, open(f'{ROOT}/viewer/data/{m.name}.json', 'w'), separators=(',', ':'))
    return kind, i, m.name, rig, info, int((m.G > 0).sum()), tri, n, glows, px, x

def lua(v, ind='\t'):
    if v is None: return 'nil'
    if isinstance(v, bool): return str(v).lower()
    if isinstance(v, (int, float)): return ('%.4f' % v).rstrip('0').rstrip('.') if isinstance(v, float) else str(v)
    if isinstance(v, str): return json.dumps(v)
    if isinstance(v, list): return '{ '+', '.join(lua(x) for x in v)+' }'
    return '{ '+', '.join(f'{k} = {lua(x)}' for k, x in v.items() if x is not None)+' }'

if __name__ == '__main__':
    CACHE = f'{ROOT}/tools/.export.pickle'
    if sys.argv[1:] == ['data']: R = pickle.load(open(CACHE, 'rb'))
    else:
      with Pool(4) as p: R = p.map(job, [('z', i) for i in range(len(zones.ALL))]+[('c', i) for i in range(len(roster.ALL))]+[('m', i) for i in range(len(roster.ALL))]+[('b', i) for i in range(len(base.PLOT))]+[(k, i) for k in 'tgr' for i in range(10)]+[('v', i) for i in gear.MOVERS]+[('o', i) for i in range(len(gear.PROPS))]+[('i', i) for i in range(len(icons.ALL))], 1)
    pickle.dump(R, open(CACHE, 'wb')); bites.check([q[2] for q in R if q[0] == 'c']); HEAD = '-- Generated by tools/export.py. Do not edit by hand.'; ZL = [[] for _ in roster.ZONES]; roll = []
    for k, i, name, rig, info, nb, tri, n, glows, px, x in R:
        print(f'{name:26} {nb:6} blocks {tri:7} triangles {n:3} meshes  {px//2}px studs  one connected piece')
        if k == 'c':
            zone, rar, _, shown = roster.ALL[i]; zi = roster.ZONES.index(zone); L = ZL[zi]; lo = np.min([np.array(q['center'])-np.array(q['size'])/2 for q in info], 0); hi = np.max([np.array(q['center'])+np.array(q['size'])/2 for q in info], 0); box = [round(float(v), 3) for v in [*(lo+hi)/2, *(hi-lo)]]
            roll.append(dict(file=name, name=shown, zone=zi+1, rarity=roster.ORDER.index(rar)+1, box=box, moves=bites.timing(name, max(box[3:]))))
            L.append(f'\t{name} = {{'); L.append(f'\t\tname = {lua(shown)}, zone = {zi+1}, rarity = {roster.ORDER.index(rar)+1}, box = {lua(box)},'); L.append('\t\tjoints = {')
            L += [f'\t\t\t{lua(dict(name=r, **v))},' for r, v in rig.items()]; L.append('\t\t},'); L.append('\t\tmeshes = {'); L += [f'\t\t\t{lua(q)},' for q in info]; L += ['\t\t},', '\t\tglow = {']; L += [f'\t\t\t["{h}"] = {lua(q)},' for h, q in glows.items()]; L += ['\t\t},', '\t},']
    for z, L in enumerate(ZL): open(f'{ROOT}/roblox/scripts/RigZone{z+1}.luau', 'w').write('\n'.join([HEAD, '-- '+roster.ZONES[z]+': joints, mesh centres and sizes in file space (studs), used by CreatureAnimator.', 'return {']+L+['}'])+'\n')
    L = [HEAD, '-- Every creature by model name, gathered from RigZone1 to RigZone10 (Studio limits how long one script can be).', 'local RigData = {}', f'for zone = 1, {len(ZL)} do', '\tfor name, data in require(script.Parent:WaitForChild("RigZone" .. zone)) do', '\t\tRigData[name] = data', '\tend', 'end', 'RigData._zones = {']; L += [f"\t\t{name} = {lua({k: v for k, v in next(q for q in info if q['name'] == 'Ground_1').items() if k in ('center', 'size')})}," for k, i, name, rig, info, *_ in R if k == 'z']; L += ['}', 'RigData._order = '+lua([q[2] for q in R if q[0] == 'z']), '', 'return RigData']; L = [q.replace('\t\tZone', '\tZone') for q in L]
    C = [HEAD.replace('export.py', 'export.py from tools/bites.py'), '-- Every creature has its own bite, break-off (escape) and reel-in (land), each a run of beats: { beat, seconds, how far }.', '-- Beat keys: time, side, up, away, pitch, yaw, roll, size, joint strength, jaw, reeled in.', 'return {', '\tmoves = {']
    C += ['\t\t'+q['file']+' = '+lua(q['moves'])+',' for q in roll]+['\t},', '\tbeats = {']
    for n, b in bites.ALLB.items(): C += [f'\t\t{n} = {{ smooth = {lua(b["smooth"])}, keys = {{']+['\t\t\t'+lua(q)+',' for q in b['keys']]+['\t\t} },']
    open(f'{ROOT}/roblox/scripts/CatchMoves.luau', 'w').write('\n'.join(C+['\t},', '}'])+'\n'); json.dump(dict(creatures=roll, beats=bites.ALLB), open(f'{ROOT}/viewer/data/roster.json', 'w'), separators=(',', ':'))
    SH = ['\ticons = {']+['\t\t'+q[2][5:]+' = '+lua(dict(model=q[2], ref=dict(mesh=q[4][0]['name'], size=q[4][0]['size'], center=q[4][0]['center'])))+',' for q in R if q[0] == 'i']+['\t},']
    for key in ('passes', 'products'): SH += [f'\t{key} = {{']+['\t\t'+lua(dict(q, id=0))+',' for q in getattr(shop, key.upper())]+['\t},']
    open(f'{ROOT}/roblox/scripts/ShopData.luau', 'w').write('\n'.join([HEAD.replace('export.py', 'export.py from tools/shop.py'), '-- Prices in Robux. Ids are kept in ShopIds, so rebuilding never wipes them.', 'return {']+[q.replace(', id = 0', '') for q in SH]+['}'])+'\n'); json.dump(dict(passes=shop.PASSES, products=shop.PRODUCTS), open(f'{ROOT}/viewer/data/shop.json', 'w'))
    named = lambda L, *k: [dict(zip(k, q)) for q in L]; D = dict(rarity=named(catch.RARITY, 'name', 'chance', 'income'), size=named(catch.SIZE, 'name', 'income', 'scale'), mutation=named(catch.MUTATION, 'name', 'income', 'chance'), loss=catch.LOSS, swim=catch.SWIM, omen=[dict(name=n, chance=c, **{'change': v}) for n, c, v in catch.OMEN], seconds=catch.SECONDS)
    json.dump(D, open(f'{ROOT}/viewer/data/catch.json', 'w'), separators=(',', ':')); open(f'{ROOT}/roblox/scripts/CatchData.luau', 'w').write('\n'.join([HEAD.replace('export.py', 'export.py from tools/catch.py'), '-- Chances in %. loss: gets away, per round. swim: what happens when it does not. omen: what the player sees first, and what it changes.', 'return {']+['\t'+k+' = '+('{\n'+''.join('\t\t'+lua(q)+',\n' for q in v)+'\t}' if isinstance(v, list) and isinstance(v[0], dict) else lua(v))+',' for k, v in D.items()]+['}'])+'\n')
    open(f'{ROOT}/roblox/scripts/RigData.luau', 'w').write('\n'.join(L)+'\n')
    big = lambda info: max(info, key=lambda q: np.prod(q['size'])*('Glow' not in q['name']))
    ref = lambda info: dict(mesh=big(info)['name'], center=big(info)['center'], size=big(info)['size'])
    T = ['-- Generated by tools/export.py. Do not edit by hand (costs come from tools/cast.py).', 'return {', '\tlevels = {']
    for k, i, name, rig, info, nb, tri, n, glows, px, x in R:
        if k == 't': T.append('\t\t'+lua(dict(model=name, name=base.LEVELS[i][0], cost=int(base.LEVELS[i][1]), capacity=i+3, ref=ref(info), swim=x['swim'], panes=x['panes']))+',')
    T += ['\t},', '\tfish = {']; T += [f"\t\t{name[:-5]} = {lua(dict(model=name, length=round(x['len'], 3), ref=ref(info), glow={}))},".replace('glow = {  }', 'glow = { '+', '.join(f'["{h}"] = {lua(q)}' for h, q in glows.items())+' }') for k, i, name, rig, info, nb, tri, n, glows, px, x in R if k == 'm']
    SR = {q[2]: dict(model=q[2], ref=ref(q[4])) for q in R if q[0] == 'b'}; full = lambda p: dict(p, stand=SR[p['stand']])
    T += ['\t},', '\thub = {']+['\t\t'+lua(dict(model=q[2], ref=ref(q[4])))+',' for q in R if q[0] == 'b' and q[1] < 4]+['\t},', f'\tground = {base.GROUND},', '\t-- places in every plot, relative to its tank', '\tyard = '+lua(base.YARD)+',', '\tpads = {']+['\t\t'+lua(full(p))+',' for p in base.PADS]+['\t},', '}']; open(f'{ROOT}/roblox/scripts/TankData.luau', 'w').write('\n'.join(T)+'\n')
    json.dump(dict(pads=[dict(p, colour=c) for p, c in zip(base.PADS, base.TEAM)], yard=base.YARD, hub=[f'Hub{i+1}' for i in range(4)], ground=base.GROUND, levels=base.LEVELS), open(f'{ROOT}/viewer/data/base.json', 'w'))
    G = ['-- Generated by tools/export.py from tools/cast.py. Do not edit by hand.', 'return {']
    for key, kind, src, f in (('gyms', 'g', cast.GYMS, 'gain'), ('rods', 'r', cast.RODS, 'mult')):
        G.append(f'\t{key} = {{'); G += ['\t\t'+lua(dict(model=q[2], name=src[q[1]][0], cost=int(src[q[1]][2]), ref=ref(q[4]), tip=q[10].get('tip'), **{f: src[q[1]][1]}))+',' for q in R if q[0] == kind]; G.append('\t},')
    G += [f'\tlength = {cast.LEN}, -- studs per zone', '\treach = '+lua([int(v) for v in cast.REACH])+', -- strength at the start of each zone, then the end of the last', f'\tshore = {cast.SHORE}, -- shortest cast', f'\ttap = {cast.TAP},', '\ttiming = {']+['\t\t'+lua(dict(name=n, within=w, mult=m))+',' for n, w, m in cast.CAST]+['\t},', '\trebirth = '+lua(cast.REBIRTH)+',', '}']; open(f'{ROOT}/roblox/scripts/CastData.luau', 'w').write('\n'.join(G)+'\n')
    json.dump(dict(gyms=cast.GYMS, rods=cast.RODS, tanks=cast.TANKS, reach=cast.REACH, length=cast.LEN, shore=cast.SHORE, tap=cast.TAP, timing=cast.CAST, rebirth=cast.REBIRTH, stages=cast.simulate(seed=3, snap=(0, 10, 60, 300, 1500))), open(f'{ROOT}/viewer/data/cast.json', 'w'))
    A = ['-- Generated by tools/export.py from tools/moves.py. Do not edit by hand.', '-- keys: time, right arm x z, left arm x z, right leg, left leg, waist x y, height, turn, mover', 'return {', '\tprops = {']+['\t\t'+lua(dict(model=q[2], ref=ref(q[4])))+',' for q in R if q[0] == 'o']+['\t},', '\tmoves = {']
    MV = {q[1]: dict(model=q[2], ref=ref(q[4])) for q in R if q[0] == 'v'}
    for i, q in enumerate(moves.MOVES): A += ['\t\t{']+[f'\t\t\t{k} = {lua(dict(MV[i], **v) if k == "mover" else v)},' for k, v in q.items() if k not in ('keys', 'view')]+['\t\t\tkeys = {']+[f'\t\t\t\t{lua(k)},' for k in q['keys']]+['\t\t\t},', '\t\t},']
    open(f'{ROOT}/roblox/scripts/MoveData.luau', 'w').write('\n'.join(A+['\t},', '}'])+'\n'); json.dump(moves.MOVES, open(f'{ROOT}/viewer/data/moves.json', 'w'), separators=(',', ':'))
