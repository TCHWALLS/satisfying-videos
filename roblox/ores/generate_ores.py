"""Generates the ore block meshes (.glb) for Roblox Studio. Usage: python3 generate_ores.py
Needs numpy + pillow. One mesh per ore, 4x4x4 stud block, all sharing one texture."""
import io, json, os, struct
import numpy as np
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
SIZE, TEX, BAND = 4.0, 1024, 80
RAMP = 64  # shades are packed into few pixels so colours don't bleed on thin triangles
H = SIZE / 2

# name: rock colour, ore colour, ore highlight, shape, metalness, roughness, glow
ORES = {
    "Stone":      ((128,130,136), None,          None,          "none",    0.0, 0.90, 0),
    "Coal":       ((128,130,136), (38,38,46),    (96,98,116),   "nugget",  0.0, 0.45, 0),
    "Copper":     ((128,130,136), (208,104,56),  (255,178,120), "nugget",  0.5, 0.35, 0),
    "Iron":       ((128,130,136), (206,178,158), (255,240,226), "nugget",  0.5, 0.35, 0),
    "Quartz":     ((82,80,98),    (226,216,232), (255,255,255), "crystal", 0.0, 0.20, 0),
    "Gold":       ((82,80,98),    (246,178,32),  (255,238,130), "nugget",  0.6, 0.25, 0),
    "Glowshard":  ((58,62,82),    (52,226,190),  (206,255,240), "crystal", 0.0, 0.25, 1),
    "Stormsteel": ((84,98,122),   (70,140,255),  (190,228,255), "vein",    0.4, 0.30, 1),
    "Skyglass":   ((112,130,154), (150,216,250), (244,253,255), "crystal", 0.0, 0.10, 0),
    "Emberite":   ((66,50,50),    (255,92,20),   (255,214,90),  "vein",    0.0, 0.40, 1),
    "Obsidian":   ((40,30,58),    (76,48,120),   (178,136,236), "shard",   0.2, 0.12, 0),
    "Voidstone":  ((44,36,62),    (170,60,255),  (240,180,255), "crystal", 0.0, 0.20, 1),
}
AXES = [np.eye(3)[i] * s for i in range(3) for s in (1, -1)]

def frame(n):
    """Two directions lying in the plane with normal n."""
    a = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0])
    a = a / np.linalg.norm(a)
    return a, np.cross(n, a)

def unit(v): return v / np.linalg.norm(v)

def rock(rng, n, anchors):
    """Exact cube with a small even bevel. Edges are identical on every block so they tile;
    only the inside of each face is chiselled, and it is carved deeper where ore sits."""
    tris, bev, W = [], .07, H - .07
    for nrm in AXES:
        a, b = frame(nrm); grid = {}
        for i in range(n + 1):
            for j in range(n + 1):
                p = nrm * H + a * (i / n * 2 - 1) * W + b * (j / n * 2 - 1) * W
                if 0 < i < n and 0 < j < n:
                    p = p + (a * rng.uniform(-.27, .27) + b * rng.uniform(-.27, .27)) * SIZE / n
                    near = min((np.linalg.norm(p - c) - r for c, r in anchors), default=9)
                    p = p - nrm * (.2 if near < .1 else rng.uniform(0, .1))
                grid[i, j] = p
        for i in range(n):
            for j in range(n):
                q = [grid[i, j], grid[i + 1, j], grid[i + 1, j + 1], grid[i, j + 1]]
                split = [(0, 1, 2), (0, 2, 3)] if rng.random() < .5 else [(0, 1, 3), (1, 2, 3)]
                tris += [[q[x] for x in t] for t in split]
    for x in range(3):  # bevel strips and corners
        y, z = (x + 1) % 3, (x + 2) % 3
        for sy in (1, -1):
            for sz in (1, -1):
                def pt(vx, vy, vz):
                    p = np.zeros(3); p[x], p[y], p[z] = vx, vy, vz; return p
                q = [pt(-W, sy * H, sz * W), pt(W, sy * H, sz * W), pt(W, sy * W, sz * H), pt(-W, sy * W, sz * H)]
                tris += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    for c in np.array(np.meshgrid(*[(1, -1)] * 3)).T.reshape(-1, 3):
        tris.append([c * [H, W, W], c * [W, H, W], c * [W, W, H]])
    return tris

def hull_rings(rings, tip=None):
    """Joins rings of points into a solid; optional pointed tip."""
    t, m = [], len(rings[0])
    for r, s in zip(rings, rings[1:]):
        for i in range(m):
            j = (i + 1) % m
            t += [[r[i], r[j], s[j]], [r[i], s[j], s[i]]]
    top = rings[-1]
    c = np.mean(top, 0) if tip is None else tip
    return t + [[top[i], top[(i + 1) % m], c] for i in range(m)]

def ring(c, a, b, r, m, rng, j=0, ph=0):
    ang = [ph + (i + rng.uniform(-j, j)) * 2 * np.pi / m for i in range(m)]
    return [c + (a * np.cos(x) + b * np.sin(x)) * r * rng.uniform(1 - j, 1 + j) for x in ang]

def crystal(c, d, length, r, rng):
    a, b = frame(d); ph = rng.uniform(0, 6)
    return hull_rings([ring(c - d * .4, a, b, r * .75, 6, rng, 0, ph), ring(c + d * length * .62, a, b, r, 6, rng, 0, ph)],
                      c + d * length + a * r * .15)

def nugget(c, n, r, rng):
    """c lies on the block face; the stone is set into it."""
    a, b = frame(n); ph = rng.uniform(0, 6)
    return hull_rings([ring(c - n * .3, a, b, r, 7, rng, .13, ph), ring(c - n * .13, a, b, r * .97, 7, rng, .13, ph),
                       ring(c - n * .03, a, b, r * .58, 7, rng, .13, ph)], c)

def vein(pts, n, w, rng):
    """Jagged ridge following pts across a face."""
    t = []; secs = []
    for i, p in enumerate(pts):
        d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); s = np.cross(n, d)
        k = w * rng.uniform(.7, 1.3) * (.35 if i in (0, len(pts) - 1) else 1)
        secs.append([p - s * k - n * .3, p - s * k * .7 + n * .06, p + n * .17, p + s * k * .7 + n * .06, p + s * k - n * .3])
    for u, v in zip(secs, secs[1:]):
        for i in range(4): t += [[u[i], v[i + 1], u[i + 1]], [u[i], v[i], v[i + 1]]]
    for s, rev in ((secs[0], 0), (secs[-1], 1)):
        for i in range(1, 4): t.append([s[0], s[i + 1], s[i]] if rev else [s[0], s[i], s[i + 1]])
    return t

def outward(tris, centre):
    """Fix winding for convex pieces."""
    res = []
    for t in tris:
        t = [np.asarray(x) for x in t]
        res.append(t if np.dot(np.cross(t[1] - t[0], t[2] - t[0]), np.mean(t, 0) - centre) >= 0 else [t[0], t[2], t[1]])
    return res

def ore_parts(shape, rng):
    tris, anchors = [], []
    if shape == "none": return tris, anchors
    for f, n in enumerate(AXES):
        a, b = frame(n)
        at = lambda u, v: n * (H - (.17 if shape == "vein" else 0)) + a * u + b * v
        flip = rng.choice([-1, 1])
        if shape == "nugget":
            spots = [(-.95, .8 * flip, .56), (.85, .95 * flip, .36), (.65, -.65 * flip, .62), (-.85, -.95 * flip, .33), (-.05, .1, .25)]
            for u, v, r in spots:
                c = at(u + rng.uniform(-.2, .2), v + rng.uniform(-.2, .2)); anchors.append((c, r))
                tris += outward(nugget(c, n, r * rng.uniform(.9, 1.1), rng), c - n * .15)
        elif shape in ("crystal", "shard"):
            thin = shape == "crystal"  # crystals lie in the face, fanning out from a point
            for u, v in ((-.8, .75 * flip), (.8, -.75 * flip)):
                base = at(u + rng.uniform(-.12, .12), v + rng.uniform(-.12, .12)); ph = rng.uniform(0, 6)
                for k in range(5 if thin else 3):
                    ang = ph + k * 2 * np.pi / (5 if thin else 3) + rng.uniform(-.2, .2)
                    d = a * np.cos(ang) + b * np.sin(ang)
                    L, r = (rng.uniform(.68, .92) if k % 2 else rng.uniform(.45, .62), rng.uniform(.18, .24)) if thin else (rng.uniform(.5, .75), rng.uniform(.34, .42))
                    c = base - n * r + d * .12
                    anchors += [(base + d * L * t, r) for t in (.15, .6)]
                    piece = [[p - n * max(0, np.dot(p, n) - H) for p in t] for t in crystal(c, d, L, r, rng)]
                    tris += outward(piece, c + d * .1)
        elif shape == "vein":
            xs = np.linspace(-1.5, 1.5, 7)
            ys = [(.55 if i % 2 else -.35) * flip + rng.uniform(-.25, .25) for i in range(7)]
            main = [at(x, y) for x, y in zip(xs, ys)]
            sgn = np.sign(ys[3]) or 1
            fork = [main[3], at(xs[3] + .35, ys[3] + .5 * sgn), at(xs[3] + .1, ys[3] + .85 * sgn), at(xs[3] + .5, 1.45 * sgn)]
            fork2 = [main[2], at(xs[2] - .3, ys[2] - .5 * sgn), at(xs[2] + .1, ys[2] - .8 * sgn), at(xs[2] - .2, -1.45 * sgn)]
            for pts, w in ((main, .27), (fork, .2), (fork2, .18)):
                for p, q in zip(pts, pts[1:]): anchors += [(p, .25), ((p + q) / 2, .25)]
                for t in vein(pts, n, w, rng):
                    # ridge faces always face away from the block
                    t = [np.asarray(x) for x in t]
                    g = np.cross(t[1] - t[0], t[2] - t[0])
                    tris.append(t if np.dot(g, n) >= -1e-9 else [t[0], t[2], t[1]])
    return tris, anchors

def ramp(mid, hi, x):
    mid, hi = np.array(mid, float), np.array(hi, float)
    lo = mid * .38 + np.array([10, 6, 26]) * .5  # shadows lean cool
    x = x[:, None]
    return np.where(x < .5, lo + (mid - lo) * x * 2, mid + (hi - mid) * (x - .5) * 2)

def textures():
    col, orm = np.zeros((TEX, TEX, 3)), np.zeros((TEX, TEX, 3))
    emi = np.zeros((TEX, TEX, 3)); x = np.clip(np.arange(TEX) / RAMP, 0, 1)
    for i, (rockc, orec, hi, _, metal, rough, glow) in enumerate(ORES.values()):
        y = i * BAND
        r = ramp(rockc, np.minimum(np.array(rockc) * 1.45 + 12, 255), x)
        for k in range(48):  # moves from plain rock to rock lit by the ore
            g = np.clip((k - 8) / 32, 0, 1) * .6 * glow
            col[y + k] = r * (1 - g) + (np.array(orec or rockc) * (.35 + .65 * x[:, None])) * g
        orm[y:y + 48] = (0, .3 * 255 if orec and rockc[0] == 40 else .9 * 255, 0)
        if orec:
            col[y + 48:y + BAND] = ramp(orec, hi, x)
            orm[y + 48:y + BAND] = (0, rough * 255, metal * 255)
            if glow: emi[y + 48:y + BAND] = ramp(orec, hi, x) * .6
    def png(a):
        f = io.BytesIO(); Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(f, "PNG", optimize=True); return f.getvalue()
    return [png(col), png(orm), png(emi)]

def build(i, name):
    rockc, orec, hi, shape, *_, glow = ORES[name]
    rng = np.random.default_rng(100 + i)
    ore, anchors = ore_parts(shape, rng)
    body = outward(rock(rng, 6 if shape == "shard" else 8, anchors), np.zeros(3))
    P, N, UV = [], [], []
    for tris, is_ore in ((body, False), (ore, True)):
        for t in tris:
            g = np.cross(t[1] - t[0], t[2] - t[0])
            if np.linalg.norm(g) < 1e-7: continue
            n = unit(g); facet = rng.uniform(-.1, .1)
            for p in t:
                out = np.abs(p).max() - H
                if is_ore:
                    s, v = .46 + facet * 1.4 + np.clip(out, -.2, 0) * 1.2 + .06, 64
                else:
                    near = min((np.linalg.norm(p - c) - r for c, r in anchors), default=9)
                    s, v = .5 + facet + min(out, 0) * .6, 8
                    if glow: v = 8 + 32 * np.clip(1 - near / .75, 0, 1)
                    else: s -= .22 * np.clip(1 - near / .5, 0, 1)
                P.append(p); N.append(n); UV.append((np.clip(s, .02, .98) * RAMP / TEX, (i * BAND + v) / TEX))
    return [np.array(x, "<f4") for x in (P, N, UV)]

def glb(path, names, tex, make=None, mat="OreAtlas"):
    blob, views, acc, meshes, nodes = b"", [], [], [], []
    def view(b):
        nonlocal blob
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(b)}); blob += b + b"\0" * (-len(b) % 4)
        return len(views) - 1
    for k, name in enumerate(names):
        arr = make(name) if make else build(list(ORES).index(name), name); ids = []
        for a, ty in zip(arr, ("VEC3", "VEC3", "VEC2")):
            acc.append({"bufferView": view(a.tobytes()), "componentType": 5126, "count": len(a), "type": ty,
                        "min": a.min(0).tolist(), "max": a.max(0).tolist()}); ids.append(len(acc) - 1)
        meshes.append({"name": name, "primitives": [{"attributes": dict(zip(("POSITION", "NORMAL", "TEXCOORD_0"), ids)), "material": 0}]})
        nodes.append({"name": name, "mesh": k, "translation": [(k % 4) * 7., 0., (k // 4) * 7.] if len(names) > 1 else [0., 0., 0.]})
        if len(names) == 1: print(f"{name:18} {len(arr[0]) // 3:5} triangles  size {np.ptp(arr[0], 0).round(2)}")
    img = [{"bufferView": view(t), "mimeType": "image/png"} for t in tex]
    doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes,
           "materials": [{"name": mat, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}},
                          "emissiveTexture": {"index": 2}, "emissiveFactor": [1, 1, 1]}],
           "textures": [{"source": s} for s in range(3)], "images": img, "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(blob)}]}
    j = json.dumps(doc).encode(); j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(blob)) + struct.pack("<I4s", len(j), b"JSON") + j
                + struct.pack("<I4s", len(blob), b"BIN\0") + blob)

if __name__ == "__main__":
    tex = textures()
    for n in ORES: glb(f"{OUT}/{n}.glb", [n], tex)
    glb(f"{OUT}/AllOres.glb", list(ORES), tex)
