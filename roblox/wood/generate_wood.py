"""Generates log and leaf/cap block meshes (.glb). Usage: python3 generate_wood.py
Shares helpers with ../ores/generate_ores.py. Every block is exactly 4x4x4 studs."""
import io, os, sys
import numpy as np
from PIL import Image
OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OUT, "..", "ores"))
from generate_ores import H, RAMP, TEX, crystal, frame, glb, hull_rings, nugget, outward, ramp, unit, vein

Y = np.array([0., 1, 0]); W = H - .07; CORE = H - .2
SIDES = [np.array(v, float) for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))]
ROWS = ("bark", "gap", "end", "ring", "accent", "leaf", "leaf2", "under")  # texture rows
ROW, BAND = 14, 14 * 8

# Colours per row; glow lists the rows that emit light.
# bark: columns, gap width, wobble, cuts per column, twist
WOODS = {
    "Oak":         dict(bark=(124,84,50), gap=(58,36,22), end=(206,160,102), ring=(160,112,64), accent=(96,62,36),
                        leaf=(76,142,50), leaf2=(112,174,62), under=(34,74,32), glow=(), style=(6,.075,.09,1,0), shape="broad"),
    "Birch":       dict(bark=(228,222,208), gap=(150,140,126), end=(240,214,164), ring=(210,176,120), accent=(52,46,46),
                        leaf=(158,186,58), leaf2=(222,196,70), under=(84,108,34), glow=(), style=(4,.02,.03,0,0), shape="kite"),
    "Pine":        dict(bark=(172,88,48), gap=(78,36,24), end=(232,176,108), ring=(196,122,66), accent=(226,150,50),
                        leaf=(34,98,66), leaf2=(56,130,82), under=(16,50,40), glow=(), style=(5,.06,.05,4,0), shape="needle"),
    "Glowcap":     dict(bark=(158,190,182), gap=(76,120,122), end=(196,214,196), ring=(140,178,164), accent=(64,240,206),
                        leaf=(22,122,130), leaf2=(30,146,148), under=(150,226,206), glow=("accent",), style=(5,.035,.05,0,0), shape="cap"),
    "Stormwood":   dict(bark=(92,106,130), gap=(44,52,74), end=(156,172,198), ring=(110,128,160), accent=(80,170,255),
                        leaf=(62,82,156), leaf2=(104,190,255), under=(28,36,82), glow=("accent","leaf2"), style=(5,.07,.12,1,0), shape="jagged"),
    "Cloudwillow": dict(bark=(196,204,222), gap=(122,138,178), end=(216,200,192), ring=(164,156,186), accent=(190,206,240),
                        leaf=(204,216,240), leaf2=(158,190,238), under=(112,140,194), glow=(), style=(5,.05,.2,0,0), shape="strand"),
    "Ashwood":     dict(bark=(66,60,62), gap=(255,98,24), end=(116,102,98), ring=(74,64,64), accent=(255,140,40),
                        leaf=(150,42,30), leaf2=(255,116,30), under=(62,20,22), glow=("gap","accent","leaf2"), style=(5,.05,.13,3,0), shape="jagged"),
    "Driftwood":   dict(bark=(192,178,156), gap=(112,98,84), end=(222,208,180), ring=(176,158,130), accent=(134,114,92),
                        leaf=(134,156,122), leaf2=(176,184,142), under=(74,92,76), glow=(), style=(6,.06,.06,0,2), shape="kite"),
    "Voidwood":    dict(bark=(58,42,84), gap=(22,14,38), end=(116,76,160), ring=(74,46,112), accent=(214,150,255),
                        leaf=(78,40,132), leaf2=(122,62,190), under=(28,14,54), glow=("accent",), style=(6,.07,.1,1,0), shape="broad"),
}

def bark(w, rng, add, sink):
    cols, gap, wob, cuts, twist = w["style"]
    levels = np.linspace(-H, H, 9)
    for n in SIDES:
        a = np.cross(Y, n); sp = 2 * W / cols
        base = np.linspace(-W, W, cols + 1)
        if twist: base = -W + sp * np.arange(-twist, cols + 1)
        ph = rng.uniform(0, 6)
        jit = rng.uniform(-wob, wob, (len(base), 9)); jit[:, -1] = jit[:, 0]  # same top and bottom, so logs stack
        def edge(k, y):
            t = (y + H) / (2 * H)
            x = base[k] + np.interp(y, levels, jit[k]) + wob * np.sin(2 * np.pi * t + ph + k * .4)
            if twist: x += sp * twist * t
            elif k in (0, cols): x = base[k]
            return np.clip(x, -W, W)
        for k in range(len(base) - 1):
            cs = sorted((-H + (i + .5 + (.5 if k % 2 else 0) + rng.uniform(-.2, .2)) * 2 * H / cuts) for i in range(cuts)) if cuts else []
            cs = [c for c in cs if abs(c) < H - .25]
            ends = [-H] + [v for c in cs for v in (c - gap * .7, c + gap * .7)] + [H]
            for lo, hi in zip(ends[::2], ends[1::2]):
                ys = sorted({lo, hi, *[l for l in levels if lo + .12 < l < hi - .12]})
                secs = []
                for y in ys:
                    l, r = edge(k, y), edge(k + 1, y)
                    l += gap * (l > -W + 1e-6); r -= gap * (r < W - 1e-6)
                    if r - l < .03: l = r = (l + r) / 2
                    m = l + (r - l) * rng.uniform(.35, .65) if abs(y) < H - 1e-6 else (l + r) / 2
                    e = .06 if (y in (lo, hi) and abs(y) < H - 1e-6) else 0
                    s = min(.06, (r - l) / 4)
                    P = lambda x, d: a * x + n * (d - sink) + Y * y
                    top = H - .035 - e
                    secs.append([P(l, H - .25), P(l + s * (l > -W), top), P(m, H - e), P(r - s * (r < W), top), P(r, H - .25)])
                tone = rng.uniform(-.07, .07)
                for u, v in zip(secs, secs[1:]):
                    c = (np.mean(u, 0) + np.mean(v, 0)) / 2; t = []
                    for i in range(4): t += [[u[i], v[i + 1], u[i + 1]], [u[i], v[i], v[i + 1]]]
                    add(outward(t, c), "bark", tone)
                for s, d in ((secs[0], Y), (secs[-1], -Y)):
                    add(outward([[s[0], s[i], s[i + 1]] for i in (1, 2, 3)], np.mean(s, 0) + d), "bark", tone - .05)
        # recessed layer seen through the gaps
        q = [a * x + n * CORE + Y * y for x, y in ((-CORE, -H), (CORE, -H), (CORE, H), (-CORE, H))]
        add(outward([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], 0 * n), "gap", 0, 0)

def ends(w, rng, add):
    """Growth rings on the top and bottom."""
    m = 28; rad = [1, .86, .8, .62, .56, .38, .32, .14]
    for s in (1, -1):
        ang = np.arange(m) * 2 * np.pi / m + np.pi / 4; wob = rng.uniform(-.03, .03, m); loops = []
        for i, r in enumerate(rad):
            pts = []
            for x, o in zip(ang, wob):
                d = np.array([np.cos(x), 0, np.sin(x)]); sq = 1 / np.abs(d).max()
                k = r ** 1.5; R = r * CORE * (sq * k + 1.06 * (1 - k)) * (1 + (o if i else 0))
                pts.append(d * R + Y * s * (H - (0 if i in (0, 7) else .05 if i % 2 else .03)))
            loops.append(pts)
        for i, (u, v) in enumerate(zip(loops, loops[1:])):
            for j in range(m):
                k = (j + 1) % m
                add(outward([[u[j], u[k], v[k]], [u[j], v[k], v[j]]], -Y * s * 9), "ring" if i % 2 else "end", 0, .04)
        c = Y * s * (H - .03)
        add(outward([[loops[-1][j], loops[-1][(j + 1) % m], c] for j in range(m)], -Y * s * 9), "ring", -.05)

def log(name, w, rng, add):
    bark(w, rng, add, 0 if name in ("Ashwood", "Cloudwillow") else .06); ends(w, rng, add)
    for n in SIDES:
        a = np.cross(Y, n); at = lambda x, y, d=0: a * x + Y * y + n * (H - d)
        if name == "Birch":
            for i in range(8):  # dark flecks
                y = -1.7 + i * .48 + rng.uniform(-.1, .1); x = rng.uniform(-1.3, 1.3); L = rng.uniform(.25, .6); h = rng.uniform(.05, .11)
                r = lambda k, d: [at(np.clip(x + px * L * k, -W, W), y + py * h * k, d) for px, py in ((-1, 0), (-.4, 1), (.5, .8), (1, 0), (.4, -1), (-.5, -.8))]
                add(outward(hull_rings([r(1, .1), r(.95, 0)]), at(x, y, .05)), "accent")
        elif name in ("Glowcap", "Voidwood"):
            for i in range(6 if name == "Glowcap" else 11):
                r = rng.uniform(.12, .27) if name == "Glowcap" else rng.uniform(.07, .13)
                c = at(rng.uniform(-1.6, 1.6), -1.65 + (i + rng.uniform(.1, .9)) * 3.3 / (6 if name == "Glowcap" else 11))
                add(outward(nugget(c, n, r, rng), c - n * .1), "accent")
        elif name == "Stormwood":
            x0 = rng.uniform(-.5, .5); xs = [x0] + [x0 + (.4 if i % 2 else -.4) + rng.uniform(-.15, .15) for i in range(5)] + [x0]
            pts = [at(x, y, .17) for x, y in zip(xs, np.linspace(-1.75, 1.75, 7))]
            f = [pts[3], pts[3] + a * .5 + Y * .3, pts[3] + a * .65 + Y * .8, pts[3] + a * 1.0 + Y * 1.05]
            for p, wd in ((pts, .17), (f, .12)):
                add([t if np.dot(np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0])), n) >= 0 else [t[0], t[2], t[1]] for t in vein(p, n, wd, rng)], "accent")
        elif name in ("Driftwood", "Oak", "Pine"):  # knots, or resin beads on pine
            for i in range(1 if name == "Oak" else 2):
                c = at(rng.uniform(-1.1, 1.1), (-.9 if i else .7) + rng.uniform(-.4, .4)); r = .14 if name == "Pine" else rng.uniform(.26, .36)
                add(outward(nugget(c, n, r, rng), c - n * .1), "accent")

LEAF = {  # outline (along, across), length, width, leaves per row
    "broad":  ([(0, 0), (.3, .8), (.65, 1), (1, 0)], .84, .33, 7),
    "kite":   ([(0, 0), (.45, 1), (1, 0)], .72, .28, 8),
    "jagged": ([(0, 0), (.25, 1), (.45, .5), (.6, .8), (1, 0)], .9, .34, 7),
    "strand": ([(0, 0), (.2, .8), (.7, .9), (1, 0)], 1.15, .21, 8),
    "needle": ([(0, 1), (1, 0)], .72, .1, 7),
}

def leaves(name, w, rng, add):
    half = H - .24
    for n in SIDES + [Y, -Y]:
        a, b = frame(n) if abs(n[1]) > .5 else (np.cross(Y, n), Y)
        q = [n * half + a * x * half + b * y * half for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        add(outward([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], 0 * n), "under", -.1, 0)
        shape, L0, W0, N = LEAF[w["shape"]]
        for i in range(N):
            for j in range(N):
                u, v = [(k + .5 + rng.uniform(-.35, .35)) / N * 2 * H - H for k in (i, j)]
                th0 = rng.uniform(0, 2 * np.pi)
                for k in range(6 if w["shape"] == "needle" else 1):
                    th = th0 + k * np.pi / 3
                    if w["shape"] == "strand": th = -np.pi / 2 + rng.uniform(-.35, .35)  # hangs down
                    d = a * np.cos(th) + b * np.sin(th); s = np.cross(n, d)
                    L, wd = L0 * rng.uniform(.8, 1.15), W0 * rng.uniform(.85, 1.15)
                    c = a * u + b * v - (0 if w["shape"] == "needle" else 1) * d * L / 2
                    lo, hi = H - .2 + rng.uniform(0, .08), H - rng.uniform(0, .06)
                    P = lambda t, x, fold: np.clip(c + d * L * t + s * wd * x + n * (lo + (hi - lo) * t ** .6 - fold), -H, H)
                    row = "leaf2" if rng.random() < (.16 if "leaf2" in w["glow"] else .3) else "leaf"; tone = rng.uniform(-.1, .1); t = []
                    if name == "Voidwood" and rng.random() < .1: row, L, wd = "accent", L * .45, wd * .45  # stars
                    for (t0, x0), (t1, x1) in zip(shape, shape[1:]):
                        for sg in (1, -1):
                            A, B, C, D = P(t0, 0, 0), P(t1, 0, 0), P(t1, sg * x1, .06 * x1), P(t0, sg * x0, .06 * x0)
                            t += [[A, B, C], [A, C, D]]
                    add([f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), n) >= 0 else [f[0], f[2], f[1]] for f in t], row, tone)

def cap(name, w, rng, add):
    """Mushroom cap: glowing spots on top and sides, gills underneath."""
    from generate_ores import rock
    spots, anchors = [], []
    for n in SIDES + [Y]:
        a, b = frame(n)
        for u, v, r in ((-.8, .7, .6), (.85, .95, .34), (.75, -.6, .5), (-.9, -.95, .34), (0, .1, .2)):
            c = n * H + a * (u + rng.uniform(-.2, .2)) + b * (v + rng.uniform(-.2, .2)); anchors.append((c, r))
            spots += outward(nugget(c, n, r, rng), c - n * .15)
    body = [t for t in outward(rock(rng, 6, anchors), np.zeros(3)) if not all(p[1] < -H + .25 and max(abs(p[0]), abs(p[2])) <= W + 1e-6 for p in t)]
    for t in body: add([t], "leaf" if rng.random() < .8 else "leaf2")
    add(spots, "accent")
    q = [np.array([x * W, -H + .22, z * W]) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    add(outward([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], 0 * Y), "leaf", -.2, 0)
    for i in range(11):
        x = -W + (i + .5) * 2 * W / 11
        r = [[np.array([x + dx, y, z]) for dx, y in ((-.13, -H + .23), (-.04, -H), (.04, -H), (.13, -H + .23))] for z in (-W, 0, W)]
        for u, v in zip(r, r[1:]):
            t = []
            for k in range(3): t += [[u[k], v[k + 1], u[k + 1]], [u[k], v[k], v[k + 1]]]
            add(outward(t, (np.mean(u, 0) + np.mean(v, 0)) / 2 + Y * .1), "under")
    for n in SIDES:  # close the shallow rim around the gills
        a = np.cross(Y, n); q = [n * W + a * x * W + Y * y for x, y in ((-1, -H), (1, -H), (1, -H + .23), (-1, -H + .23))]
        add(outward([[q[0], q[1], q[2]], [q[0], q[2], q[3]]], n * 9), "leaf2")

def build(full):
    name, kind = full.rsplit("_", 1); w = WOODS[name]; i = list(WOODS).index(name)
    rng = np.random.default_rng(500 + i * 2 + (kind != "Log")); P, N, UV = [], [], []
    def add(tris, row, tone=0, var=.07):
        for t in tris:
            t = [np.asarray(p, float) for p in t]; g = np.cross(t[1] - t[0], t[2] - t[0])
            if np.linalg.norm(g) < 1e-6: continue
            f = rng.uniform(-var, var)
            for p in t:
                depth = H - np.abs(p).max()  # darker the deeper it sits
                s = .56 + tone + f - (0 if row in ("gap", "accent", "end", "ring", "under") else depth * 1.1)
                P.append(p); N.append(unit(g)); UV.append((np.clip(s, .03, .97) * RAMP / TEX, (i * BAND + (ROWS.index(row) + .5) * ROW) / TEX))
    {"Log": log, "Leaves": leaves, "Cap": cap}[kind](name, w, rng, add)
    return [np.array(x, "<f4") for x in (P, N, UV)]

def textures():
    col, orm, emi = (np.zeros((TEX, TEX, 3)) for _ in range(3)); x = np.clip(np.arange(TEX) / RAMP, 0, 1)
    for i, w in enumerate(WOODS.values()):
        for k, row in enumerate(ROWS):
            y = i * BAND + k * ROW; c = np.array(w[row], float)
            r = ramp(c, np.minimum(c * 1.3 + 26, 255), x)
            col[y:y + ROW] = r; orm[y:y + ROW] = (0, 255 * (.35 if row == "accent" else .85), 0)
            if row in w["glow"]: emi[y:y + ROW] = r * .6
    def png(a):
        f = io.BytesIO(); Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(f, "PNG", optimize=True); return f.getvalue()
    return [png(col), png(orm), png(emi)]

if __name__ == "__main__":
    tex = textures(); cache = {}
    names = [f"{n}_{k}" for n in WOODS for k in ("Log", "Cap" if n == "Glowcap" else "Leaves")]
    make = lambda n: cache.setdefault(n, None) or cache.__setitem__(n, build(n)) or cache[n]
    for n in names: glb(f"{OUT}/{n}.glb", [n], tex, make, "WoodAtlas")
    glb(f"{OUT}/AllWood.glb", names, tex, make, "WoodAtlas")
