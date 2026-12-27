"""Modelling kit with a skeleton: every creature is one skinned mesh (plus breakable pieces) driven by named bones.
Bones have no built-in rotation, so rotating one turns the part around the model's own X (nod), Y (turn) and Z (tilt) axes."""
import json, os, struct
from contextlib import contextmanager
import numpy as np
from kit import *
import kit
HARD = ("Jaw", "Beak", "Lid", "UpperLid", "LowerLid", "Pupil", "Shell", "Stinger")

class Rig(Kit):
    def __init__(s, seed=1): super().__init__(seed); s.bones = {"Root": (None, np.zeros(3))}; s.b, s.pc = "Root", "Body"; s.blends = {}; s.m = None; s.softs = {}; s.fk = 0; s.fw = {}; s.detail = 1; s.tris = 1500; s.key()
    def key(s): s.cur = f"{s.pc}/{s.b}"
    @contextmanager
    def on(s, b):
        """Draw onto an existing bone."""
        o, s.b = s.b, b; s.key(); yield; s.b = o; s.key()
    @contextmanager
    def bone(s, name, p):
        """New bone pivoting at p, child of the current one."""
        assert name not in s.bones, name; s.bones[name] = (s.b, s.R @ V(*p) + s.T)
        with s.on(name): yield
    @contextmanager
    def piece(s, name): o, s.pc = s.pc, name; s.key(); yield; s.pc = o; s.key()  # separate mesh on the same skeleton
    @contextmanager
    def blend(s, *names):
        """Soft skin: vertices bend smoothly between these bones."""
        k = "~" + ">".join(names); s.blends[k] = names
        with s.on(k): yield
    @contextmanager
    def mode(s, m):
        """soft: melts into the skin. crisp: stays a separate hard piece."""
        o, s.m = s.m, m; yield; s.m = o
    def skin(s, size):
        """Chooses soft for real body masses and crisp for small details and anything on a moving jaw."""
        return s.mode(s.m or ("soft" if size > .2 and s.b not in HARD else "crisp"))
    def tri(s, a, b, c, row, tone=0, var=.03):
        if s.m != "soft": return super().tri(a, b, c, row, tone, var)
        s.softs.setdefault((s.solid, s.cur, s.m), []).append((s.R @ a + s.T, s.R @ b + s.T, s.R @ c + s.T, row)); s.fk = max(s.fk, np.linalg.norm(s.R[0]))
    def tube(s, pts, radii, row, m=8, sq=1):
        """Continuous tapered tube through points."""
        pts = [V(*p) for p in pts]; n = len(pts) - 1; rings = []; pa = None
        for i, p in enumerate(pts):
            d = unit(unit(pts[min(i + 1, n)] - p) * (i < n) + unit(p - pts[max(i - 1, 0)]) * (i > 0)) if 0 < i < n else unit(pts[min(i + 1, n)] - pts[max(i - 1, 0)])
            if pa is None: a = np.cross(Y, d) if abs(d[1]) < .9 else np.cross(d, Z) if d[1] > 0 else np.cross(Z, d)
            else: a = pa - d * np.dot(pa, d)
            a = unit(a); b = np.cross(d, a); pa = a; rings.append([p + (a * np.cos(t) + b * np.sin(t) * sq) * radii[i] for t in (np.arange(m) + .5) * TAU / m])
        s.loft(rings, row)
    def chain(s, name, pts, radii, row, m=8, sq=1):
        """Bendy tube (tail, neck, tentacle). One bone per point but the last: name1, name2 ... Returns the bone names."""
        n = len(pts) - 1; names = [f"{name}{i + 1}" if n > 1 else name for i in range(n)]; par = s.b
        for q, p in zip(names, pts): s.bones[q] = (par, s.R @ V(*p) + s.T); par = q
        with s.blend(*names), s.skin(max(radii)): s.tube(pts, radii, row, m, sq)
        return names
    # ---- shapes
    def hull(s, st, row, m=10, p=2.5, var=.03, ax="z"):
        """Rounded body. Stations are (distance along the axis, sideways centre, half width, half height)."""
        c, n = lambda t: np.sign(np.cos(t)) * abs(np.cos(t)) ** (2 / p), lambda t: np.sign(np.sin(t)) * abs(np.sin(t)) ** (2 / p); T = (np.arange(m) + .5) * TAU / m
        f = (lambda q, o, w, h, t: V(c(t) * w, o + n(t) * h, q)) if ax == "z" else (lambda q, o, w, h, t: V(c(t) * w, q, o + n(t) * h))
        with s.skin(max(min(k[2], k[3]) for k in st)): s.loft([[f(*k, t) for t in T] for k in st], row, var=var)
    def egg(s, c, r, row, m=10, p=2.2, jit=0):
        c = V(*c); r = V(*(r if np.ndim(r) else (r, r, r))); R = []
        for h in np.radians([-80, -48, -16, 16, 48, 80]):
            R.append([c + r * V(np.sign(np.cos(t)) * abs(np.cos(t)) ** (2 / p) * np.cos(h), np.sin(h), np.sign(np.sin(t)) * abs(np.sin(t)) ** (2 / p) * np.cos(h)) * (1 + s.rng.uniform(-jit, jit)) for t in (np.arange(m) + .5) * TAU / m])
        with s.skin(min(r)): s.loft(R, row, var=.03 + jit * .4)
    def rock(s, c, r, row, m=8): s.egg(c, r, row, m, 2.6, .1)
    def plate(s, pts, n, t, row): n = unit(n); s.loft([[V(*p) + n * k * t for p in pts] for k in (-.5, .5)], row)
    def feather(s, c, d, L, w, row, tip=None, n=Y, t=.06):
        c, d = V(*c), unit(d); a = unit(np.cross(n, d)); b = np.cross(d, a); st = ((0, .45), (.3, .95), (.68, 1), (.88, .7), (1, .08))
        s.loft([[c + d * L * q + a * w * k * i + b * t * j * (1.1 - q * .7) for i, j in ((-1, 0), (0, 1), (1, 0), (0, -1))] for q, k in st], [row, row, tip or row, tip or row])
    def limb(s, name, a, b, c, r, row, row2=None, foot=None):
        """Two-bone arm or leg with round joints, and a third bone when it has a foot or hand."""
        a, b, c = V(*a), V(*b), V(*c); r = r if np.ndim(r) else (r, r * .85, r * .7); row2 = row2 or row
        with s.bone(name, a):
            with s.bone(name + "Lower", b):
                k = f"~knee {name}"; ax = unit(unit(b - a) + unit(c - b)); s.blends[k] = ("knee", name, name + "Lower", s.R @ b + s.T, unit(s.R @ ax), r[1] * 1.1 * np.linalg.norm(s.R[0]))
                with s.on(k), s.skin(9): s.tube([a - unit(b - a) * r[0] * .7, a, a + (b - a) * .45, b, b + (c - b) * .3, c + unit(c - b) * r[2] * .3], [r[0] * .75, r[0] * 1.12, r[0], r[1] * 1.02, r[1] * .98, r[2]], [row, row, row, row2, row2])
                if foot:
                    with s.bone(name + "End", c): foot(c)
    def eye(s, c, n, r, row="black", glint="white", tall=1.15):
        n = unit(n); c = V(*c); a = unit(np.cross(Y, n)); b = np.cross(n, a)
        s.loft([[c + n * h * r + (a * np.cos(t) + b * np.sin(t) * tall) * r * k for t in np.arange(8) * TAU / 8 + .39] for h, k in ((-.5, .8), (0, 1), (.35, .75), (.5, .2))], row)
        if glint: s.ball(c + n * r * .38 + (b * .42 * tall - a * .32 * (1 if n[0] < .01 else 1)) * r, r * .27, glint, 6)
    def claws(s, c, L, r, row, n=3, spread=.7, d=Z, drop=-.25):
        """Toes or talons fanning out from a point."""
        for q in np.linspace(-1, 1, n): R = rot(0, q * spread * 57.3 / 1.2, 0); s.gem(c, R @ (unit(d) + Y * drop), L, r, row, 5)

def weights(k, key, p):
    """Influence of every bone on points p for a part drawn on this key."""
    names = list(k.bones); idx = {n: i for i, n in enumerate(names)}; W = np.zeros((len(p), len(names)))
    if key not in k.blends: W[:, idx[key]] = 1; return W
    bs = k.blends[key]
    if bs[0] == "knee":
        _, u, l, b, ax, w = bs; t = np.clip((p - b) @ ax / (2 * w) + .5, 0, 1); t = t * t * (3 - 2 * t); W[:, idx[u]] = 1 - t; W[:, idx[l]] = t; return W
    if len(bs) == 1: W[:, idx[bs[0]]] = 1; return W
    q = [k.bones[i][1] for i in bs]; best = np.full(len(p), 1e9)
    for i in range(len(bs) - 1):
        d = q[i + 1] - q[i]; t = np.clip((p - q[i]) @ d / (d @ d), 0, 1); e = np.linalg.norm(p - q[i] - t[:, None] * d, axis=1); m = e < best - 1e-6; best[m] = e[m]; t = t * t * (3 - 2 * t)
        W[m] = 0; W[m, idx[bs[i]]] = 1 - t[m]; W[m, idx[bs[i + 1]]] = t[m]
    return W

def fuse(k, tris=1500, melt=.075, cell=.075):
    """Melts all soft solids into one continuous low-poly skin with smooth bone weights and per-face colours."""
    import igl, fast_simplification
    from skimage.measure import marching_cubes
    if not k.softs: return k
    K = k.fk; melt, cell = melt * K, cell * K / k.detail; S = []
    for (sid, cur, m), ts in k.softs.items():
        P = np.array([t[:3] for t in ts]).reshape(-1, 3); v, inv = np.unique(P.round(6), axis=0, return_inverse=True); f = inv.reshape(-1, 3); ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); S.append((v, f[ok], np.array([ROWS.index(t[3]) for t in ts])[ok], cur, m))
    sd = lambda q, v, f: igl.signed_distance(np.asfortranarray(q), np.asfortranarray(v), np.asfortranarray(f.astype(np.int64)), igl.SIGNED_DISTANCE_TYPE_FAST_WINDING_NUMBER)[:2]
    solid = [x for x in S if x[4] == "soft"]; lo = np.min([x[0].min(0) for x in solid], 0) - 3 * cell; hi = np.max([x[0].max(0) for x in solid], 0) + 3 * cell; n = np.ceil((hi - lo) / cell).astype(int) + 1; pad = 5 * melt; acc = np.zeros(n)
    for v, f, *_ in solid:
        a = np.maximum(((v.min(0) - pad - lo) / cell).astype(int), 0); b = np.minimum(np.ceil((v.max(0) + pad - lo) / cell).astype(int) + 1, n); g = np.stack(np.meshgrid(*[lo[i] + cell * np.arange(a[i], b[i]) for i in range(3)], indexing="ij"), -1)
        d = sd(g.reshape(-1, 3), v, f)[0].reshape(g.shape[:3]); acc[a[0]:b[0], a[1]:b[1], a[2]:b[2]] += np.exp(np.clip(-d / melt, -40, 40))
    F = -melt * np.log(acc + 1e-9); v, f, *_ = marching_cubes(F, 0, spacing=(cell,) * 3); v = v + lo
    import scipy.sparse as sp
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = sp.coo_matrix((np.ones(len(e) * 2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v),) * 2).tocsr(); A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    for a in (.5, -.51) * 4: v = v + a * (A @ v - v)  # irons out ripples without shrinking
    if len(f) > tris: v, f = fast_simplification.simplify(v.astype("f4"), f.astype("i4"), target_count=int(tris), agg=5)
    v = np.asarray(v, float); T = v[f]
    if np.einsum("ij,ij->i", T[:, 0], np.cross(T[:, 1], T[:, 2])).sum() < 0: f = f[:, ::-1]; T = v[f]
    g = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(g, axis=1); ok = L > 1e-9; f = f[ok]; N = g[ok] / L[ok][:, None]
    # nearest colour at every corner; faces that straddle two colours are cut exactly along the border
    D = np.full((len(v), len(ROWS)), 1e3); W = np.zeros((len(v), len(k.bones)))
    for sv, sf, rows, cur, m in S:
        d = sd(v, sv, sf)[0]; W += weights(k, cur.split("/")[1], v) * np.exp(np.clip(-d / (melt * 1.6), -40, 12))[:, None]; R = np.unique(rows)
        for r in R: D[:, r] = np.minimum(D[:, r], d if len(R) == 1 else d - abs(d) + np.sqrt(igl.point_mesh_squared_distance(v, sv, sf[rows == r].astype(np.int64))[0]))
    W /= W.sum(1, keepdims=True); lab = D.argmin(1); C = {}; tv, tw, out = list(v), list(W), []
    def cut(a, b):
        if lab[a] == lab[b]: return None
        q = (min(a, b), max(a, b))
        if q not in C: x, y = q; dx, dy = D[x, lab[y]] - D[x, lab[x]], D[y, lab[x]] - D[y, lab[y]]; t = dx / (dx + dy + 1e-12); C[q] = len(tv); tv.append(v[x] + (v[y] - v[x]) * t); tw.append(W[x] + (W[y] - W[x]) * t)
        return C[q]
    for n_, (a, b, c) in zip(N, f):
        tone = np.clip(.52 + k.rng.uniform(-.03, .03), .03, .97) * RAMP / TEX; u = len({lab[a], lab[b], lab[c]})
        if u == 1: fs = [((a, b, c), lab[a])]
        elif u == 2:
            while lab[b] != lab[c]: a, b, c = b, c, a
            p, q = cut(a, b), cut(c, a); fs = [((a, p, q), lab[a]), ((p, b, c), lab[b]), ((p, c, q), lab[b])]
        else:
            p, q, r = cut(a, b), cut(b, c), cut(c, a); o = len(tv); tv.append((v[a] + v[b] + v[c]) / 3); tw.append((W[a] + W[b] + W[c]) / 3); fs = [(x, lab[y]) for y, xs in ((a, ((a, p, o), (a, o, r))), (b, ((b, q, o), (b, o, p))), (c, ((c, r, o), (c, o, q)))) for x in xs]
        out += [(x, l, n_, tone) for x, l in fs]
    k.solid += 1; k.parts["Body/~skin"] = [(*(tv[i] for i in x), n_, t, (l + .5) * ROW / TEX, k.solid, ROWS[l]) for x, l, n_, t in out]; k.fw["~skin"] = np.array([[tw[i] for i in x] for x, *_ in out]).reshape(-1, len(k.bones)); k.softs = {}
    return k

def glb_rig(path, name, k, tex):
    blob, views, acc = bytearray(), [], []; names = list(k.bones); idx = {n: i for i, n in enumerate(names)}; piv = {n: k.bones[n][1] for n in names}
    def view(b): views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(b)}); blob.extend(b + b"\0" * (-len(b) % 4)); return len(views) - 1
    def add(a, ty, ct=5126, mm=False):
        a = np.asarray(a, {5126: "<f4", 5121: "u1"}[ct]); d = {"bufferView": view(a.tobytes()), "componentType": ct, "count": len(a), "type": ty}
        if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        acc.append(d); return len(acc) - 1
    nodes = [{"name": n, "translation": (piv[n] - (piv[k.bones[n][0]] if k.bones[n][0] else 0)).tolist()} for n in names]
    for n in names:
        if k.bones[n][0]: nodes[idx[k.bones[n][0]]].setdefault("children", []).append(idx[n])
    meshes, tops, groups = [], [0], {}
    for key, ts in k.parts.items(): pc, b = key.split("/"); groups.setdefault(pc, []).append((b, ts))
    for pc, gs in groups.items():
        P, N, U, J, W = [], [], [], [], []
        for b, ts in gs:
            p = np.array([t[:3] for t in ts]).reshape(-1, 3); P.append(p); N.append(np.repeat([t[3] for t in ts], 3, 0)); U.append(np.repeat([t[4:6] for t in ts], 3, 0)); j, w = np.zeros((len(p), 4)), np.zeros((len(p), 4))
            M = k.fw[b] if b in k.fw else weights(k, b, p); o = np.argsort(-M, 1)[:, :4]; w = np.take_along_axis(M, o, 1); w[w < .02] = 0; w /= w.sum(1, keepdims=True); j[:] = np.pad(np.where(w > 0, o, 0), ((0, 0), (0, 4 - o.shape[1]))); w = np.pad(w, ((0, 0), (0, 4 - w.shape[1])))
            J.append(j); W.append(w)
        P, N, U, J, W = map(np.concatenate, (P, N, U, J, W)); at = dict(POSITION=add(P, "VEC3", mm=True), NORMAL=add(N, "VEC3"), TEXCOORD_0=add(U, "VEC2"), JOINTS_0=add(J, "VEC4", 5121), WEIGHTS_0=add(W, "VEC4"))
        full = name if pc == "Body" else f"{name}_{pc}"; meshes.append({"name": full, "primitives": [{"attributes": at, "material": 0}]}); nodes.append({"name": full, "mesh": len(meshes) - 1, "skin": 0}); tops.append(len(nodes) - 1)
    ibm = np.tile(np.eye(4), (len(names), 1, 1)); ibm[:, 3, :3] = [-piv[n] for n in names]
    doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"name": name, "nodes": tops}], "nodes": nodes, "meshes": meshes, "skins": [{"joints": list(range(len(names))), "skeleton": 0, "inverseBindMatrices": add(ibm.reshape(-1, 16), "MAT4")}], "accessors": acc, "bufferViews": views,
           "materials": [{"name": "CreatureAtlas", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}, "emissiveTexture": {"index": 2}, "emissiveFactor": [1, 1, 1]}],
           "textures": [{"source": i} for i in range(3)], "images": [{"bufferView": view(t), "mimeType": "image/png"} for t in tex]}
    doc["buffers"] = [{"byteLength": len(blob)}]; j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4)
    with open(path, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob)

def export_rigs(out, groups, seed):
    tex = textures()
    for gi, (g, models) in enumerate(groups.items()):
        os.makedirs(f"{out}/{g}", exist_ok=True)
        for i, (n, f) in enumerate(models.items()):
            k = Rig(seed + gi * 100 + i); f(k); fuse(k, k.tris); p = np.array([t[:3] for ts in k.parts.values() for t in ts]).reshape(-1, 3)
            glb_rig(f"{out}/{g}/{n}.glb", n, k, tex); print(f"{n:16}{len(p) // 3:6} tris  {np.ptp(p, 0).round(1)}  ground {p[:, 1].min():.2f}  {len(k.bones)} bones")
