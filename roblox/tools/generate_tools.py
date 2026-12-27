"""Generates the tier one (wood, stone, copper) tool and weapon meshes (.glb). Usage: python3 generate_tools.py
Units are studs. Y runs along the handle, the hand grips at the origin, working side faces +X."""
import io, os, sys
import numpy as np
from PIL import Image
OUT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(OUT, "..", "ores"))
from generate_ores import RAMP, frame, glb, ramp, unit
X, Y, Z = np.eye(3); TEX, ROW = 256, 18
ROWS = {"bark": (104,70,44), "wood": (184,134,82), "pale": (222,180,122), "ring": (170,120,70), "peg": (128,86,50),
        "fiber": (206,196,138), "leaf": (92,160,58), "char": (62,48,42),
        "stone": (122,126,134), "flint": (172,178,186), "copper": (206,102,56), "shine": (240,150,96), "verd": (84,168,146)}
METAL = ("copper", "shine")

class Mesh:
    def __init__(s, seed): s.rng = np.random.default_rng(seed); s.P, s.N, s.UV = [], [], []
    def tri(s, a, b, c, row, tone=0, var=.06):
        g = np.cross(b - a, c - a)
        if np.linalg.norm(g) < 1e-7: return
        v = np.clip(.52 + tone + s.rng.uniform(-var, var), .03, .97) * RAMP / TEX
        for p in (a, b, c): s.P.append(p); s.N.append(unit(g)); s.UV.append((v, (list(ROWS).index(row) + .5) * ROW / TEX))
    def loft(s, rings, row, end=None, tone=0, var=.06):
        """Skins a list of rings into a closed solid. row may be a list, one per segment."""
        rings = [np.asarray(r, float) for r in rings]; m = len(rings[0])
        k = len(rings) // 2; mid = rings[k] - rings[k].mean(0)
        loc = rings[min(k + 1, len(rings) - 1)].mean(0) - rings[k - 1].mean(0)
        if np.dot(sum(np.cross(mid[i], mid[(i + 1) % m]) for i in range(m)), loc) < 0: rings = [r[::-1] for r in rings]
        for q, (u, v) in enumerate(zip(rings, rings[1:])):
            r = row[q] if isinstance(row, list) else row
            for i in range(m):
                j = (i + 1) % m; t = tone + s.rng.uniform(-.04, .04)
                if (i + q) % 2: s.tri(u[i], u[j], v[j], r, t, var); s.tri(u[i], v[j], v[i], r, t, var)
                else: s.tri(u[i], u[j], v[i], r, t, var); s.tri(u[j], v[j], v[i], r, t, var)
        ra, rb = (row[0], row[-1]) if isinstance(row, list) else (row, row)
        for r, flip, rw in ((rings[0], 1, end or ra), (rings[-1], 0, end or rb)):
            c = r.mean(0)
            for i in range(m):
                a, b = r[i], r[(i + 1) % m]
                s.tri(c, b, a, rw, .05) if flip else s.tri(c, a, b, rw, .05)
    def rod(s, pts, rad, row, m=7, rough=.08, end="pale", flat=1, **k):
        """Round-ish stick through pts with a radius at each point."""
        pts = [np.array(p, float) for p in pts]; ph = s.rng.uniform(0, 6); rings = []
        for i, (p, r) in enumerate(zip(pts, rad)):
            d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
            a = unit(np.cross(Z, d)) if abs(d[2]) < .9 else X; b = np.cross(d, a)
            rings.append([p + (a * np.cos(t) + b * np.sin(t) * flat) * r * s.rng.uniform(1 - rough, 1 + rough)
                          for t in ph + np.arange(m) * 2 * np.pi / m])
        s.loft(rings, row, end, **k)
    def plate(s, stations, row, chip=0, **k):
        """Carved blade. Station: centre, width direction, thickness direction, half width -/+, thickness, edge thickness."""
        J = lambda ring: [np.array(p) + s.rng.uniform(-chip, chip, 3) for p in ring]
        s.loft([J([c - w * a + e * b, c - w * a * .45 + t * b, c + v * a * .45 + t * b, c + v * a + e * b,
                 c + v * a - e * b, c + v * a * .45 - t * b, c - w * a * .45 - t * b, c - w * a - e * b])
                for c, a, b, w, v, t, e in stations], row, **k)
    def handle(s, lo, hi, r=.17, grip=.55):
        """Whittled stick: bark left on at the grip, bare wood above and below."""
        ys = np.array([lo, lo + .12, lo + .3, -grip, -grip + .02, -.15, .2, grip, grip + .02, *np.linspace(grip + .5, hi, 4)])
        bend = lambda y: .05 * np.sin(y * 1.5 + .6)
        rad = [r * .95, r * 1.25, r * 1.05, r, r * 1.28, r * 1.22, r * 1.3, r * 1.22, r, r * .97, r * 1.03, r, r * .97]
        s.rod([(bend(y), y, bend(y + 2) * .6) for y in ys], rad, ["wood"] * 4 + ["bark"] * 4 + ["wood"] * 4)
    def fine_handle(s, lo, hi, r=.15, grip=.55):
        """Straight turned handle with a dark grip and copper fittings."""
        s.rod([(0, y, 0) for y in (lo + .1, -grip)], [r, r], "wood", 8, .02)
        s.rod([(0, y, 0) for y in (-grip, -.2, .2, grip)], [r * 1.12, r * 1.25, r * 1.2, r * 1.12], "bark", 8, .03)
        s.rod([(0, y, 0) for y in (grip, (grip + hi) / 2, hi)], [r, r * .92, r], "wood", 8, .02)
        for y in (-grip, grip): s.rod([(0, y - .06, 0), (0, y + .06, 0)], [r * 1.35] * 2, "copper", 8, 0, "shine")
        s.rod([(0, y, 0) for y in (lo - .08, lo, lo + .16, lo + .22)], [r * .8, r * 1.4, r * 1.4, r * 1.05], "copper", 8, 0, "shine")
    def lash(s, y, hx, hy, hz, below=True):
        """Plant fiber tied crosswise around a head, plus wraps on the handle."""
        for off in (-.1, .02, .14):
            for sg in (1, -1):
                q = [(-hx * sg + off, y - hy), (hx * sg + off, y + hy)]
                for z in (hz, -hz): s.rod([(*q[0], z), (*q[1], z)], [.052, .052], "fiber", 5, .05, "fiber", tone=s.rng.uniform(-.08, .08))
                for p in q: s.rod([(*p, -hz), (*p, hz)], [.052, .052], "fiber", 5, .05, "fiber")
        for i in range(4 if below else 0):
            yy = y - hy - .12 - i * .1; s.rod([(0, yy - .055, 0), (0, yy, 0), (0, yy + .055, 0)], [.21, .25, .21], "fiber", 8, .03, "fiber", tone=s.rng.uniform(-.1, .1))
    def rivet(s, x, y, z):
        for sg in (1, -1): s.rod([(x, y, sg * (z - .1)), (x, y, sg * z), (x, y, sg * (z + .05))], [.09, .09, .05], "verd", 6, 0, "verd")
    def peg(s, c, d, L=.1, r=.075):
        c, d = np.array(c, float), np.array(d, float); s.rod([c - d * L, c + d * L], [r, r * .85], "peg", 6, end="peg")
    def wedge(s, y, r=.17):
        """Handle end poking through the head, split by a wedge."""
        s.rod([(0, y - .2, 0), (0, y + .1, 0)], [r * 1.05, r], "wood", 7)
        s.plate([(np.array([0, y, 0]), X, Z, .14, .14, .03, .03), (np.array([0, y + .17, 0]), X, Z, .16, .16, .045, .045)], "peg")
    def grain(s, c, n, r, m=10, row=("pale", "ring")):
        """End-grain rings on a flat face."""
        a, b = frame(n); rad = [1, .8, .72, .5, .42, .2, 0]; w = s.rng.uniform(.94, 1.06, m)
        L = [[c + n * (.005 + .006 * (i % 2)) + (a * np.cos(t) + b * np.sin(t)) * r * q * o for t, o in zip(np.arange(m) * 2 * np.pi / m, w)] for i, q in enumerate(rad)]
        for i, (u, v) in enumerate(zip(L, L[1:])):
            for j in range(m):
                k = (j + 1) % m
                for t in ((u[j], u[k], v[k]), (u[j], v[k], v[j])):
                    s.tri(*(t if np.dot(np.cross(t[1] - t[0], t[2] - t[0]), n) > 0 else (t[0], t[2], t[1])), row[i % 2], .02, .03)

v3 = lambda *p: np.array(p, float)

def pickaxe(s):
    s.handle(-1.1, 2.75); st = []
    for x in np.linspace(-1.75, 1.75, 11):
        q = abs(x) / 1.75; y = 2.72 - .5 * q ** 2; d = unit(v3(1, -np.sign(x) * q * .57, 0)); up = np.cross(Z, d)
        h, t = .3 * (1 - q ** 1.6) + .035, .24 * (1 - q ** 1.8) + .03
        st.append((v3(x, y, 0) + up * s.rng.uniform(-.025, .025), up, Z, h, h, t, t * .55))
    s.plate(st, ["char"] + ["pale"] * 8 + ["char"])
    s.plate([(v3(x, 2.7, 0), Y, Z, h, h, t, t * .8) for x, h, t in ((-.36, .34, .27), (-.3, .4, .32), (.3, .4, .32), (.36, .34, .27))], "wood")
    for x in (-.17, .17): s.peg((x, 2.7, .3), Z); s.peg((x, 2.7, -.3), -Z)
    s.wedge(3.05)

def axe(s):
    s.handle(-1.1, 2.75)
    s.plate([(v3(x, 2.5 + dy, 0), Y, Z, lo, hi, t, e) for x, dy, lo, hi, t, e in (
        (-.55, 0, .3, .3, .2, .16), (-.45, 0, .36, .36, .26, .2), (.32, 0, .36, .36, .26, .2), (.6, 0, .4, .37, .2, .13),
        (.95, -.03, .62, .47, .14, .08), (1.25, -.06, .82, .62, .09, .045), (1.42, -.07, .84, .66, .05, .02), (1.5, -.07, .66, .5, .015, .008))],
        ["wood"] * 4 + ["pale"] * 3)
    for y in (2.35, 2.67): s.peg((0, y, .24), Z); s.peg((0, y, -.24), -Z)
    s.wedge(2.9)

def hoe(s):
    s.handle(-1.1, 2.95)
    path = [(-.36, 2.78, .2, .17), (-.28, 2.78, .26, .2), (.3, 2.78, .26, .2), (.62, 2.74, .26, .13), (.92, 2.58, .42, .1), (1.12, 2.28, .58, .08), (1.22, 1.95, .62, .05), (1.26, 1.72, .6, .015)]
    st = []
    for i, (x, y, w, t) in enumerate(path):
        p, q = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]; d = unit(v3(q[0] - p[0], q[1] - p[1], 0))
        st.append((v3(x, y, 0), Z, np.cross(d, Z), w, w * s.rng.uniform(.95, 1.03), t, t * .7))
    s.plate(st, ["wood"] * 3 + ["pale"] * 4)
    s.peg((0, 2.78, .24), Z); s.peg((0, 2.78, -.24), -Z); s.wedge(3.05)

def mallet(s):
    s.handle(-.95, 1.7, .16, .5)
    s.plate([(v3(x, 1.75, 0), Y, Z, h, h, t, t * .72) for x, h, t in ((-.88, .4, .38), (-.78, .48, .46), (-.3, .45, .43), (.3, .45, .43), (.78, .48, .46), (.88, .4, .38))],
            ["pale", "pale", "wood", "pale", "pale"])
    for sx in (-1, 1): s.grain(v3(sx * .883, 1.75, 0), X * sx, .33)
    for sz in (-1, 1): s.peg((0, 1.75, sz * .42), Z * sz, .08, .1)
    s.wedge(2.22, .15)

def sword(s):
    s.rod([(0, y, 0) for y in (-.82, -.72, -.5, -.42)], [.17, .26, .25, .15], "wood", 7)
    s.rod([(0, y, 0) for y in (-.46, -.2, .1, .42)], [.16, .19, .175, .18], "bark", 7)
    s.rod([(x, .5 + .1 * (abs(x) / .8) ** 2, 0) for x in (-.86, -.76, -.4, 0, .4, .76, .86)], [.12, .17, .15, .2, .15, .17, .12], "wood", 7)
    for sz in (-1, 1): s.peg((0, .5, sz * .19), Z * sz, .07, .09)
    st = [(v3(0, y, 0), X, Z, w * a, w * b, t, .028) for y, w, a, b, t in (
        (.5, .27, 1, 1, .13), (.85, .33, 1, 1, .13), (1.35, .3, 1, 1.03, .125), (1.62, .3, .84, 1, .12), (1.9, .31, 1, 1, .12), (2.5, .31, 1, 1, .115),
        (2.78, .3, 1, .82, .11), (3.05, .31, 1, 1, .105), (3.45, .27, 1, 1, .09), (3.8, .15, 1, 1, .06), (4.02, .02, 1, 1, .02))]
    s.plate(st, ["pale"] * 9 + ["char"], var=.05)

def war_hammer(s):
    s.handle(-1.4, 3.2, .19, .65); c = 3.2; m = 9
    xs = [-1.12, -1.02, -.72, -.7, -.3, .3, .7, .72, 1.02, 1.12]; r = [.66, .74, .75, .8, .83, .82, .8, .75, .74, .66]
    s.rod([(x, c, 0) for x in xs], r, ["pale", "wood", "wood", "bark", "bark", "bark", "wood", "wood", "pale"], m, .045)
    for sx in (-1, 1): s.grain(v3(sx * 1.125, c, 0), X * sx, .6, 12)
    s.rod([(.38, c + .3, .62), (.5, c + .42, .98)], [.15, .09], "bark", 6)  # snapped twig
    s.wedge(4.05, .19)

def bow(s):
    ys = np.array([-2.3, -2.12, -1.8, -1.3, -.8, -.42, -.4, 0, .4, .42, .8, 1.3, 1.8, 2.12, 2.3]); q = np.abs(ys) / 2.3
    x = .1 - 1.0 * q ** 2 + .32 * np.clip(q - .75, 0, 1) * 4 * .9
    rad = [.06, .1, .1, .125, .15, .165, .21, .2, .21, .165, .15, .125, .1, .1, .06]
    s.rod(list(zip(x, ys, 0 * ys)), rad, ["pale"] + ["wood"] * 4 + ["bark"] * 4 + ["wood"] * 4 + ["pale"], 7, .06, flat=1.15)
    sx = x[1]
    s.rod([(sx - .1, -2.12, 0), (sx - .13, 0, 0), (sx - .1, 2.12, 0)], [.028] * 3, "fiber", 5, 0, "fiber")
    for y in (-2.12, 2.12): s.rod([(sx - .02, y - .07, 0), (sx - .02, y + .07, 0)], [.15, .15], "fiber", 7, .03, "fiber", flat=1.05)

def arrow(s, tip=True):
    s.rod([(0, y, 0) for y in (-1.3, -1.2, -.4, .5, 1.1)], [.06, .07, .062, .066, .062], "wood", 6, .06)
    if tip: s.rod([(0, y, 0) for y in (1.0, 1.08, 1.5, 1.62)], [.075, .11, .035, .006], ["pale", "pale", "char"], 6, .05)
    for k in range(3):
        a = 2 * np.pi * k / 3 + .5; d = v3(np.cos(a), 0, np.sin(a)); n = np.cross(Y, d)
        s.plate([(d * .04 + d * w / 2 + Y * y, d, n, w / 2 + .02, w / 2, .018, .006) for y, w in ((-1.22, .1), (-1.12, .3), (-.8, .26), (-.45, .03))], "leaf", tone=.05 * k)

# ---- stone: chipped rock tied on with plant fiber
def st_pickaxe(s):
    s.handle(-1.1, 3.05); st = []
    for x in (-1.6, -1.45, -1.05, -.6, -.2, .2, .6, 1.05, 1.45, 1.6):
        q = abs(x) / 1.6; y = 2.65 - .42 * q ** 2; up = np.cross(Z, unit(v3(1, -np.sign(x) * q * .5, 0)))
        h, t = .36 * (1 - q ** 1.8) + .05, .27 * (1 - q ** 2) + .05
        st.append((v3(x, y, 0), up, Z, h, h, t, t * .5))
    s.plate(st, ["flint"] * 2 + ["stone"] * 5 + ["flint"] * 2, .035, var=.1); s.lash(2.65, .26, .4, .33)

def st_axe(s):
    s.handle(-1.1, 3.0)
    s.plate([(v3(x, 2.45 + dy, 0), Y, Z, lo, hi, t, e) for x, dy, lo, hi, t, e in (
        (-.6, 0, .24, .26, .16, .1), (-.42, 0, .36, .38, .27, .18), (0, 0, .4, .42, .3, .2), (.4, 0, .42, .42, .27, .17), (.75, -.03, .58, .5, .21, .1),
        (1.08, -.05, .74, .6, .13, .06), (1.32, -.05, .7, .56, .05, .02))], ["stone"] * 4 + ["flint"] * 2, .04, var=.1)
    s.lash(2.45, .26, .44, .33)

def st_hoe(s):
    s.handle(-1.1, 3.05); st = []
    path = [(-.42, 2.74, .2, .12), (-.25, 2.76, .27, .2), (.3, 2.74, .3, .2), (.62, 2.66, .4, .16), (.95, 2.42, .54, .14), (1.14, 2.08, .6, .1), (1.22, 1.74, .5, .03)]
    for i, (x, y, w, t) in enumerate(path):
        p, q = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]; d = unit(v3(q[0] - p[0], q[1] - p[1], 0))
        st.append((v3(x, y, 0), Z, np.cross(d, Z), w, w, t, t * .6))
    s.plate(st, ["stone"] * 4 + ["flint"] * 2, .035, var=.1); s.lash(2.74, .22, .26, .32)

def st_sword(s):
    s.rod([(0, y, 0) for y in (-.84, -.72, -.52, -.42)], [.16, .27, .27, .16], "stone", 7, .1, "stone")
    s.rod([(0, y, 0) for y in (-.46, -.2, .1, .42)], [.16, .19, .175, .18], "bark", 7)
    s.rod([(x, .52, 0) for x in (-.8, -.7, 0, .7, .8)], [.12, .16, .17, .16, .12], "wood", 7)
    s.plate([(v3(0, y, 0), X, Z, w * a, w * b, t, .03) for y, w, a, b, t in ((.5, .24, 1, 1, .15), (.8, .34, 1, 1, .17), (1.2, .38, .9, 1.02, .17),
        (1.5, .36, 1.05, .86, .16), (1.8, .38, .92, 1.03, .16), (2.15, .37, 1.04, .88, .155), (2.5, .36, .9, 1.02, .145), (2.85, .33, 1.03, .88, .13), (3.2, .27, .95, 1, .11), (3.55, .16, 1, 1, .07), (3.78, .03, 1, 1, .025))],
        ["stone"] * 8 + ["flint"] * 2, .03, var=.12)
    for x in (-.24, .24):
        for sg in (1, -1): s.rod([(x - .1 * sg, .3, .17 * sg), (x + .1 * sg, .74, .17 * sg)], [.05, .05], "fiber", 5, .05, "fiber")
    s.lash(.54, .22, .18, .21, False)

def st_war_hammer(s):
    s.handle(-1.4, 3.75, .19, .65); c = 3.15
    s.plate([(v3(x, c, 0), Y, Z, h, h, t, t * .62) for x, h, t in ((-1.15, .5, .46), (-1.0, .68, .64), (-.5, .72, .7), (0, .66, .62), (.5, .72, .7), (1.0, .68, .64), (1.15, .5, .46))],
            ["flint", "stone", "stone", "stone", "stone", "flint"], .06, var=.12)
    s.lash(c, .36, .74, .72)

# ---- copper: clean polished metal, dark grip, a little green patina on the rivets
def cu_pickaxe(s):
    s.fine_handle(-1.1, 3.05); st = []
    for x in np.linspace(-1.9, 1.9, 13):
        q = abs(x) / 1.9; y = 2.78 - .62 * q ** 2; up = np.cross(Z, unit(v3(1, -np.sign(x) * q * .65, 0)))
        h, t = .25 * (1 - q ** 2) + .03, .17 * (1 - q ** 2.4) + .025; st.append((v3(x, y, 0), up, Z, h, h, t, t * .35))
    s.plate(st, ["shine"] * 2 + ["copper"] * 8 + ["shine"] * 2, var=.03)
    s.plate([(v3(x, 2.76, 0), Y, Z, h, h, t, t * .8) for x, h, t in ((-.34, .3, .22), (-.27, .38, .28), (.27, .38, .28), (.34, .3, .22))], "copper", var=.03)
    s.rivet(0, 2.76, .27); s.rod([(0, 3.05, 0), (0, 3.2, 0), (0, 3.27, 0)], [.2, .2, .12], "copper", 8, 0, "shine")

def cu_axe(s):
    s.fine_handle(-1.1, 2.95)
    s.plate([(v3(x, 2.5 + dy, 0), Y, Z, lo, hi, t, e) for x, dy, lo, hi, t, e in (
        (-.5, 0, .2, .2, .16, .12), (-.42, 0, .3, .3, .24, .19), (.26, 0, .32, .32, .24, .19), (.42, 0, .28, .28, .17, .1), (.75, -.02, .36, .36, .12, .06),
        (1.05, -.05, .6, .56, .09, .045), (1.3, -.08, .86, .74, .065, .03))], ["copper"] * 6, var=.03)
    # curved cutting edge
    s.plate([(v3(1.3 + .32 * (1 - (k * 1.0) ** 2) - .02, 2.45 + .8 * k - .05, 0), X, Z, .3 * (1 - k ** 2) + .1, .02, .05, .01) for k in np.linspace(-1, 1, 9)], "shine", var=.03)
    s.rivet(0, 2.5, .23); s.rod([(0, 2.8, 0), (0, 3.0, 0), (0, 3.08, 0)], [.19, .19, .11], "copper", 8, 0, "shine")

def cu_hoe(s):
    s.fine_handle(-1.1, 2.95); st = []
    path = [(-.36, 2.78, .16, .14), (-.28, 2.78, .24, .2), (.26, 2.78, .24, .2), (.5, 2.78, .18, .1), (.82, 2.7, .26, .075), (1.08, 2.46, .56, .065), (1.22, 2.12, .7, .05), (1.28, 1.78, .72, .035), (1.29, 1.64, .7, .012)]
    for i, (x, y, w, t) in enumerate(path):
        p, q = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]; d = unit(v3(q[0] - p[0], q[1] - p[1], 0))
        st.append((v3(x, y, 0), Z, np.cross(d, Z), w, w, t, t * .7))
    s.plate(st, ["copper"] * 7 + ["shine"], var=.03)
    s.rivet(0, 2.78, .23); s.rod([(0, 2.95, 0), (0, 3.08, 0), (0, 3.15, 0)], [.19, .19, .11], "copper", 8, 0, "shine")

def cu_sword(s):
    s.rod([(0, y, 0) for y in (-.92, -.84, -.66, -.5, -.42)], [.12, .24, .28, .2, .14], "copper", 8, 0, "shine", var=.03)
    s.rod([(0, y, 0) for y in (-.46, -.2, .1, .42)], [.145, .18, .165, .16], "bark", 8, .02)
    for y in (-.22, 0, .22): s.rod([(0, y - .035, 0), (0, y + .035, 0)], [.195] * 2, "copper", 8, 0, "copper")
    s.plate([(v3(x, .52 + .16 * (abs(x) / .9) ** 2, 0), Y, Z, h, h, t, t * .6) for x, h, t in ((-.95, .06, .08), (-.86, .15, .13), (-.5, .1, .12), (0, .16, .19), (.5, .1, .12), (.86, .15, .13), (.95, .06, .08))], "copper", var=.03)
    s.rivet(0, .52, .17)
    B = [(.6, .3), (.95, .27), (1.5, .27), (2.2, .32), (2.8, .35), (3.3, .31), (3.75, .19), (4.1, .02)]
    s.plate([(v3(0, y, 0), X, Z, w, w, .1 * min(1, w * 5), .014) for y, w in B], ["copper"] * 6 + ["shine"], var=.025)
    s.plate([(v3(0, y, 0), X, Z, w, w, t, .06) for y, w, t in ((.6, .09, .13), (2.4, .075, .125), (3.35, .02, .1))], "shine", var=.02)

def cu_war_hammer(s):
    s.fine_handle(-1.4, 3.3, .18, .65); c = 3.2
    prof = ((-1.2, .56), (-1.12, .68), (-.82, .68), (-.74, .52), (-.4, .5), (.4, .5), (.74, .52), (.82, .68), (1.12, .68), (1.2, .56))
    ring = lambda x, h: [v3(x, c + h * np.cos(t) * k, h * np.sin(t) * k) for t in np.arange(8) * np.pi / 4 + np.pi / 8 for k in (1.08,)]
    s.loft([ring(x, h) for x, h in prof], ["shine"] + ["copper"] * 7 + ["shine"], "shine", var=.03)
    s.loft([ring(x, h) for x, h in ((-.3, .54), (-.24, .61), (.24, .61), (.3, .54))], "copper", var=.03)
    s.rivet(0, c, .6); s.rod([(0, c + .5, 0), (0, c + .8, 0), (0, c + .9, 0)], [.24, .24, .14], "copper", 8, 0, "shine")

def tipped(row, edge, chip):
    def f(s):
        arrow(s, False)
        s.plate([(v3(0, y, 0), X, Z, w, w, t, .012) for y, w, t in ((1.0, .06, .06), (1.1, .19, .06), (1.35, .13, .05), (1.68, .008, .008))], [row, edge, edge], chip, var=.05)
        for y in (.86, .94, 1.02): s.rod([(0, y - .04, 0), (0, y + .04, 0)], [.095] * 2, "fiber", 6, .03, "fiber")
    return f

def shovel(s):
    s.handle(-1.5, 2.7, .16, .6)
    s.plate([(v3(0, y, .1 * (y > 2.5)), X, Z, w, w, t, t * .5) for y, w, t in ((2.0, .2, .2), (2.3, .3, .2), (2.5, .56, .13), (3.3, .62, .11), (3.75, .5, .08), (4.0, .26, .04))], ["wood"] * 3 + ["pale", "char"])
    for y in (2.2,): s.peg((0, y, .2), Z); s.peg((0, y, -.2), -Z)

def st_shovel(s):
    s.handle(-1.5, 2.9, .16, .6)
    s.plate([(v3(0, y, 0), X, Z, w, w, t, t * .4) for y, w, t in ((2.35, .3, .16), (2.55, .56, .2), (3.0, .66, .19), (3.5, .6, .15), (3.85, .4, .1), (4.15, .06, .03))], ["stone"] * 3 + ["flint"] * 2, .035, var=.1)
    s.lash(2.68, .2, .2, .2)

def cu_shovel(s):
    s.fine_handle(-1.5, 2.5, .15, .6)
    s.plate([(v3(0, y, .1 * np.sin(max(0, y - 2.4) * 1.9)), X, Z, w, w, t, .02) for y, w, t in ((2.3, .22, .1), (2.45, .56, .09), (2.7, .62, .08), (3.4, .62, .07), (3.8, .42, .05), (4.05, .04, .02))], ["copper"] * 4 + ["shine"], var=.03)
    s.rod([(0, y, 0) for y in (1.85, 1.92, 2.4, 2.95)], [.19, .24, .22, .08], "copper", 8, 0, "shine"); s.rivet(0, 2.15, .22)

TOOLS = {"Wood_Pickaxe": pickaxe, "Wood_Axe": axe, "Wood_Hoe": hoe, "Wood_Mallet": mallet,
         "Wood_Sword": sword, "Wood_WarHammer": war_hammer, "Wood_Bow": bow, "Wood_Arrow": arrow,
         "Stone_Pickaxe": st_pickaxe, "Stone_Axe": st_axe, "Stone_Hoe": st_hoe, "Stone_Sword": st_sword, "Stone_WarHammer": st_war_hammer, "Stone_Arrow": tipped("stone", "flint", .015),
         "Copper_Pickaxe": cu_pickaxe, "Copper_Axe": cu_axe, "Copper_Hoe": cu_hoe, "Copper_Sword": cu_sword, "Copper_WarHammer": cu_war_hammer, "Copper_Arrow": tipped("copper", "shine", 0),
         "Wood_Shovel": shovel, "Stone_Shovel": st_shovel, "Copper_Shovel": cu_shovel}

def build(name):
    s = Mesh(900 + list(TOOLS).index(name)); TOOLS[name](s)
    return [np.array(a, "<f4") for a in (s.P, s.N, s.UV)]

def textures():
    col, orm = np.zeros((TEX, TEX, 3)), np.zeros((TEX, TEX, 3)); x = np.clip(np.arange(TEX) / RAMP, 0, 1)
    for i, c in enumerate(ROWS.values()):
        orm[i * ROW:(i + 1) * ROW] = (0, 255 * (.32 if list(ROWS)[i] in METAL else .85), 255 * (.5 if list(ROWS)[i] in METAL else 0))
        col[i * ROW:(i + 1) * ROW] = ramp(c, np.minimum(np.array(c) * 1.3 + 24, 255), x)
    def png(a):
        f = io.BytesIO(); Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(f, "PNG", optimize=True); return f.getvalue()
    return [png(col), png(orm), png(np.zeros((4, 4, 3)))]

if __name__ == "__main__":
    tex = textures()
    for n in TOOLS: glb(f"{OUT}/{n}.glb", [n], tex, build, "ToolAtlas")
    for k in ("Wood", "Stone", "Copper"): glb(f"{OUT}/All{k}Tools.glb", [n for n in TOOLS if n.startswith(k)], tex, build, "ToolAtlas")
    glb(f"{OUT}/AllTierOneTools.glb", list(TOOLS), tex, build, "ToolAtlas")
