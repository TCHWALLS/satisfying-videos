"""Small modelling kit shared by the machine and station generators.
Units are studs, 1 block = 4 studs. Origin is the centre of the footprint at ground level.
Items enter at the back (-Z, blue ports) and leave at the front (+Z, orange ports); belts run at y = 2."""
import io, json, struct
from contextlib import contextmanager
import numpy as np
from PIL import Image
TEX, ROW, RAMP = 512, 12, 64
X, Y, Z = np.eye(3); TAU = 2 * np.pi
# name: colour, metalness, roughness, glow
P = dict(
    wood=((178,126,78),0,.85,0), dwood=((108,72,46),0,.85,0), pale=((224,184,128),0,.85,0), stone=((128,132,140),0,.9,0), dstone=((82,84,98),0,.9,0),
    brick=((158,88,66),0,.9,0), bronze=((178,118,54),.45,.35,0), bronze2=((226,172,92),.45,.3,0), steel=((146,158,174),.4,.35,0), dsteel=((76,84,102),.35,.45,0),
    black=((34,36,44),0,.8,0), copper=((206,102,56),.5,.32,0), verd=((84,168,146),0,.6,0), electrum=((236,216,136),.45,.28,0), hell=((74,50,56),.35,.35,0),
    gold=((246,182,44),.5,.28,0), rubber=((54,56,66),0,.9,0), cloth=((232,220,196),0,.95,0), red=((202,66,58),0,.6,0), blue=((64,132,222),0,.6,0),
    green=((92,162,72),0,.8,0), orange=((244,142,44),0,.6,0), glass=((176,224,240),0,.12,0), dirt=((112,78,54),0,.95,0), water=((66,152,232),0,.15,0),
    obsid=((56,40,82),.15,.15,0), void=((50,36,76),.1,.4,0), storm=((98,124,170),.4,.3,0), white=((236,238,242),0,.6,0), leaf=((74,176,90),0,.8,0),
    fire=((255,132,32),0,.5,1), lava=((255,88,20),0,.5,1), cyan=((84,216,255),0,.4,1), purple=((184,84,255),0,.4,1), teal=((64,240,200),0,.4,1),
    volt=((255,226,92),0,.4,1), lime=((130,244,110),0,.4,1), pink=((255,120,190),0,.4,1))
ROWS = list(P)

def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def V(*p): return np.array(p, float)
def basis(n):
    a = np.cross(n, Y if abs(n[1]) < .9 else X); a = unit(a); return a, np.cross(n, a)
def rot(rx=0, ry=0, rz=0):
    x, y, z = np.radians([rx, ry, rz]); c, s = np.cos, np.sin
    return (np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]]) @ np.array([[1, 0, 0], [0, c(x), -s(x)], [0, s(x), c(x)]])
            @ np.array([[c(z), -s(z), 0], [s(z), c(z), 0], [0, 0, 1]]))

class Kit:
    def __init__(s, seed=1): s.rng = np.random.default_rng(seed); s.parts = {}; s.solid = 0; s.cur = "Body"; s.R, s.T = np.eye(3), np.zeros(3)
    @contextmanager
    def part(s, name): old, s.cur = s.cur, name; yield; s.cur = old
    @contextmanager
    def at(s, x=0, y=0, z=0, ry=0, rx=0, rz=0):
        R, T = s.R, s.T; s.T = R @ V(x, y, z) + T; s.R = R @ rot(rx, ry, rz); yield; s.R, s.T = R, T
    @contextmanager
    def scaled(s, k, x=0): R, T = s.R, s.T; s.T = R @ V(x, 0, 0) + T; s.R = R * k; yield; s.R, s.T = R, T
    def tri(s, a, b, c, row, tone=0, var=.03):
        a, b, c = (s.R @ p + s.T for p in (a, b, c)); g = np.cross(b - a, c - a); L = np.linalg.norm(g)
        if L < 1e-8: return
        u = np.clip(.52 + tone + s.rng.uniform(-var, var), .03, .97) * RAMP / TEX; v = (ROWS.index(row) + .5) * ROW / TEX
        s.parts.setdefault(s.cur, []).append((a, b, c, g / L, u, v, s.solid, row))
    def loft(s, rings, row, end=None, tone=0, var=.03, caps=True):
        """Closed solid through a list of rings; row can be one per segment."""
        s.solid += 1; rings = [np.asarray(r, float) for r in rings]; m = len(rings[0]); T = []
        for q, (u, v) in enumerate(zip(rings, rings[1:])):
            r = row[q] if isinstance(row, (list, tuple)) else row
            for i in range(m): j = (i + 1) % m; T += [(u[i], u[j], v[j], r), (u[i], v[j], v[i], r)]
        r0, r1 = (row[0], row[-1]) if isinstance(row, (list, tuple)) else (row, row)
        if caps:
            for r, w, f in ((rings[0], end or r0, 1), (rings[-1], end or r1, 0)):
                c = r.mean(0)
                for i in range(m): a, b = r[i], r[(i + 1) % m]; T.append((c, b, a, w) if f else (c, a, b, w))
        o = np.mean([r.mean(0) for r in rings], 0)
        vol = sum(np.dot(a - o, np.cross(b - o, c - o)) for a, b, c, _ in T)
        for a, b, c, r in T: s.tri(*((a, b, c) if vol > 0 else (a, c, b)), r, tone, var)
    def box(s, c, size, row, bev=.07, top=1, tone=0, ry=0, rx=0, rz=0):
        w, h, d = np.array(size) / 2; b = min(bev, w * .45, h * .45, d * .45); R = rot(rx, ry, rz); c = V(*c)
        def ring(y, k, i):
            W, D = w * k - i, d * k - i
            q = [(-W, -D), (W, -D), (W, D), (-W, D)] if b < .01 else [(-W + b, -D), (W - b, -D), (W, -D + b), (W, D - b), (W - b, D), (-W + b, D), (-W, D - b), (-W, -D + b)]
            return [c + R @ V(x, y, z) for x, z in q]
        s.loft([ring(-h, 1, 0), ring(h, top, 0)] if b < .01 else [ring(-h, 1, b), ring(-h + b, 1, 0), ring(h - b, top, 0), ring(h, top, b)], row, tone=tone)
    def lathe(s, c, prof, row, m=10, ax=Y, end=None, tone=0, ph=None):
        """Turned shape: prof is a list of (distance along axis, radius)."""
        ax = unit(ax); a, b = basis(ax); c = V(*c); ph = np.pi / m if ph is None else ph
        s.loft([[c + ax * h + (a * np.cos(t) + b * np.sin(t)) * r for t in ph + np.arange(m) * TAU / m] for h, r in prof], row, end, tone)
    def rod(s, p, q, r, row, r2=None, m=8, end=None, tone=0):
        p, q = V(*p), V(*q); s.lathe(p, [(0, r), (np.linalg.norm(q - p), r if r2 is None else r2)], row, m, q - p, end, tone)
    def bar(s, p, q, w, h, row, tone=0):
        """Beam between two points; w is horizontal width, h vertical thickness."""
        p, q = V(*p), V(*q); d = q - p; side = unit(np.cross(Y, d)) if np.hypot(d[0], d[2]) > 1e-6 else X; up = Z if np.hypot(d[0], d[2]) <= 1e-6 else unit(np.cross(d, side)) if abs(d[1]) > 1.2 * np.hypot(d[0], d[2]) else Y
        s.loft([[o + side * i * w / 2 + up * j * h / 2 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for o in (p, q)], row, tone=tone)
    def pipe(s, pts, r, row, joint=None):
        for p, q in zip(pts, pts[1:]): s.rod(p, q, r, row)
        for p in pts[1:-1]: s.lathe(V(*p) - Y * r * 1.15, [(0, r * .7), (r * .5, r * 1.25), (r * 1.8, r * 1.25), (r * 2.3, r * .7)], joint or row, 8)
        for p, q in ((pts[0], pts[1]), (pts[-1], pts[-2])): d = unit(V(*q) - V(*p)); s.rod(V(*p) - d * .06, V(*p) + d * r * .7, r * 1.4, joint or row)
    def gear(s, c, ax, r, w, n, row, hub="bronze2"):
        ax = unit(ax); a, b = basis(ax); c = V(*c); ts = []
        for i in range(n): ts += [((i + o) * TAU / n, k) for o, k in ((0, .8), (.18, 1), (.5, 1), (.68, .8))]
        s.loft([[c + ax * h + (a * np.cos(t) + b * np.sin(t)) * r * k for t, k in ts] for h in (-w / 2, w / 2)], row)
        s.lathe(c, [(-w * .8, r * .2), (-w * .7, r * .3), (w * .7, r * .3), (w * .8, r * .2)], hub, 8, ax)
    def saw(s, c, ax, r, row="steel", n=18, w=.1):
        ax = unit(ax); a, b = basis(ax); c = V(*c)
        s.loft([[c + ax * h + (a * np.cos(i * np.pi / n) + b * np.sin(i * np.pi / n)) * r * (1 if i % 2 else .84) for i in range(2 * n)] for h in (-w / 2, w / 2)], row)
        s.rod(c - ax * w * 1.6, c + ax * w * 1.6, r * .25, "bronze2")
    def torus(s, c, ax, R, r, row, n=16, m=6, a0=0, a1=1):
        ax = unit(ax); a, b = basis(ax); c = V(*c); full = a1 - a0 >= 1; k = n + 1
        rings = [[c + (d := a * np.cos(t) + b * np.sin(t)) * (R + r * np.cos(p)) + ax * r * np.sin(p) for p in np.arange(m) * TAU / m] for t in np.linspace(a0, a1, k) * TAU]
        for u, v in zip(rings, rings[1:]):  # short convex links keep the winding right
            s.loft([u, v], row, caps=not full and (u is rings[0] or v is rings[-1]))
    def ball(s, c, r, row, m=10, sq=1): s.lathe(V(*c), [(r * sq * np.sin(t), r * np.cos(t)) for t in np.radians([-88, -60, -30, 0, 30, 60, 88])], row, m)
    def gem(s, c, d, L, r, row, m=6): s.lathe(V(*c), [(0, r * .7), (L * .6, r), (L, .01)], row, m, d)
    def shard(s, c, L, r, row): s.lathe(V(*c), [(-L / 2, .01), (-L * .1, r), (L * .15, r), (L / 2, .01)], row, 6)
    def flame(s, c, h, r, n=4):
        for i in range(n):
            t = i * TAU / n + .4; k = s.rng.uniform(.7, 1.1); o = V(np.cos(t), 0, np.sin(t)) * r * .55 * (i > 0)
            s.lathe(V(*c) + o, [(0, r * .3), (h * k * .3, r * .48), (h * k, .01)], "volt" if i == 0 else "fire", 6)
    def bricks(s, c, size, row, nr, bw, gap=.07, mortar="dstone", faces="xXzZ"):
        """Box dressed with individual bricks on its sides."""
        c = V(*c); w, h, d = size; s.box(c, (w - .16, h - .02, d - .16), mortar, 0); rh = h / nr
        for f, (n, L, off) in dict(z=(-Z, w, d), Z=(Z, w, d), x=(-X, d, w), X=(X, d, w)).items():
            if f not in faces: continue
            a = np.cross(Y, n)
            for r in range(nr):
                e = [-L / 2]; x = -L / 2 + (bw / 2 if r % 2 else bw)
                while x < L / 2 - bw * .3: e.append(x); x += bw
                e.append(L / 2)
                for p, q in zip(e, e[1:]):
                    o = c + n * (off / 2 - .05) + a * (p + q) / 2 + Y * (-h / 2 + (r + .5) * rh)
                    g, k = (q - p - gap) / 2, (rh - gap) / 2; t = s.rng.uniform(-.1, .1)
                    s.loft([[o + n * z + a * i * (g - ins) + Y * j * (k - ins) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, ins in ((-.05, 0), (.03, 0), (.08, .05))], row, tone=t)
    def planks(s, c, size, n, row, along="x", tone=0):
        """Row of boards filling a box. They run along one axis and sit side by side on another."""
        c = V(*c); w, h, d = size
        for i in range(n):
            t = tone + s.rng.uniform(-.09, .09); k = (i + .5) / n - .5
            o, z = {"x": ((0, 0, k * d), (w, h, d / n - .04)), "z": ((k * w, 0, 0), (w / n - .04, h, d)), "y": ((k * w, 0, 0), (w / n - .04, h, d)), "v": ((0, 0, k * d), (w, h, d / n - .04)), "h": ((0, k * h, 0), (w, h / n - .04, d))}[along]
            s.box(c + V(*o), z, row, .05, tone=t)
    def arrow(s, c, ry, L, row, w=.5, h=.12):
        """Flat arrow pointing along +Z before rotation."""
        with s.at(*c, ry=ry):
            s.box((0, 0, -L * .2), (w * .42, h, L * .6), row, 0)
            s.loft([[V(-w * .6, y, L * .08), V(w * .6, y, L * .08), V(0, y, L * .5)] for y in (-h / 2, h / 2)], row)
    def port(s, x, z, kind, ry=0, y=0, w=3.3):
        """Conveyor opening at belt height facing +Z. in = blue, out = orange."""
        c = "blue" if kind == "in" else "orange"
        with s.at(x, y, z, ry):
            s.box((0, 2.75, -.06), (w - .5, 1.9, .2), "black", 0)
            for i in (-1, 1): s.box((i * (w / 2 - .13), 2.6, .02), (.34, 2.5, .4), c, .06)
            s.box((0, 3.8, .02), (w, .4, .4), c, .06); s.box((0, 1.75, .02), (w - .55, .42, .4), "rubber", .04)
            s.arrow((0, 3.8, .25), 0, .01, c)
            with s.at(0, 3.8, .24, rx=90 if kind == "out" else -90): s.arrow((0, 0, 0), 0, .34, "white", .4, .06)
    def base(s, W, D, h=.5, row="dsteel", trim="bronze"):
        w, d = W * 4 - .1, D * 4 - .1; s.box((0, h / 2, 0), (w, h, d), row, .1)
        for i in (-1, 1):
            for j in (-1, 1): s.box((i * (w / 2 - .3), h / 2 + .06, j * (d / 2 - .3)), (.62, h + .12, .62), trim, .08)
    def bolts(s, pts, ax, row="bronze2", r=.1):
        for p in pts: s.rod(V(*p), V(*p) + unit(ax) * .09, r, row, r * .7, 6)
    def light(s, c, row, r=.2): s.lathe(V(*c), [(0, r * 1.3), (.12, r * 1.3)], "dsteel", 8); s.lathe(V(*c), [(.12, r), (.3, r * .9), (.42, r * .4)], row, 8)
    def dial(s, c, n, r, row="bronze2"):
        n = unit(n); c = V(*c); s.rod(c, c + n * .12, r, row, m=10); s.rod(c + n * .12, c + n * .15, r * .8, "white", m=10); a, b = basis(n)
        s.bar(c + n * .17, c + n * .17 + (a + b) * r * .45, .07, .07, "red")

def textures():
    col, orm, emi = (np.zeros((TEX, TEX, 3)) for _ in range(3)); x = np.clip(np.arange(TEX) / RAMP, 0, 1)[:, None]
    for i, (c, metal, rough, glow) in enumerate(P.values()):
        c = np.array(c, float); hi = np.minimum(c * 1.3 + 24, 255); lo = c * .38 + V(5, 3, 13)
        r = np.where(x < .5, lo + (c - lo) * x * 2, c + (hi - c) * (x - .5) * 2); k = slice(i * ROW, (i + 1) * ROW)
        col[k], orm[k] = r, (0, rough * 255, metal * 255)
        if glow: emi[k] = r * .65
    def png(a):
        f = io.BytesIO(); Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(f, "PNG", optimize=True); return f.getvalue()
    return [png(a) for a in (col, orm, emi)]

def glb(path, models, tex):
    """models: {name: Kit}. Each model becomes a node holding Body plus its moving parts."""
    blob, views, acc, meshes, nodes, roots = bytearray(), [], [], [], [], []
    def view(b):
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(b)}); blob.extend(b + b"\0" * (-len(b) % 4)); return len(views) - 1
    x = 0
    for name, k in models.items():
        kids = []
        allp = np.array([t[:3] for ts in k.parts.values() for t in ts]).reshape(-1, 3); w = np.ptp(allp[:, 0])
        for pn, ts in k.parts.items():
            p = np.array([t[:3] for t in ts]).reshape(-1, 3); piv = (p.min(0) + p.max(0)) / 2 if pn != "Body" else np.zeros(3); ids = []
            for a, ty in ((p - piv, "VEC3"), (np.repeat([t[3] for t in ts], 3, 0), "VEC3"), (np.repeat([t[4:6] for t in ts], 3, 0), "VEC2")):
                a = np.asarray(a, "<f4"); acc.append({"bufferView": view(a.tobytes()), "componentType": 5126, "count": len(a), "type": ty, "min": a.min(0).tolist(), "max": a.max(0).tolist()}); ids.append(len(acc) - 1)
            full = f"{name}_{pn}"; meshes.append({"name": full, "primitives": [{"attributes": dict(zip(("POSITION", "NORMAL", "TEXCOORD_0"), ids)), "material": 0}]})
            nodes.append({"name": full, "mesh": len(meshes) - 1, "translation": piv.tolist()}); kids.append(len(nodes) - 1)
        nodes.append({"name": name, "children": kids, "translation": [float(x + w / 2) if len(models) > 1 else 0., 0., 0.]}); roots.append(len(nodes) - 1); x += w + 3
    doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": roots}], "nodes": nodes, "meshes": meshes, "accessors": acc, "bufferViews": views,
           "materials": [{"name": "KitAtlas", "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}, "emissiveTexture": {"index": 2}, "emissiveFactor": [1, 1, 1]}],
           "textures": [{"source": i} for i in range(3)], "images": [{"bufferView": view(t), "mimeType": "image/png"} for t in tex]}
    doc["buffers"] = [{"byteLength": len(blob)}]; j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4)
    with open(path, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(blob), b"BIN\0") + blob)

def export(out, groups, seed):
    """groups: {file name: {model name: builder}}"""
    tex = textures()
    for gi, (g, models) in enumerate(groups.items()):
        built = {}
        for i, (n, f) in enumerate(models.items()):
            k = built[n] = Kit(seed + gi * 100 + i); f(k)
            p = np.array([t[:3] for ts in k.parts.values() for t in ts]).reshape(-1, 3)
            print(f"{n:22}{len(p) // 3:6} tris  {np.ptp(p, 0).round(1)}  parts: {', '.join(k.parts)}"); glb(f"{out}/{n}.glb", {n: k}, tex)
        glb(f"{out}/{g}.glb", built, tex)
