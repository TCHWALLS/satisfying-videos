"""Generates the 11 craftable ore deposits (.glb). Usage: python3 generate_deposits.py
Each is exactly one block (4x4x4 studs, origin at the bottom centre) and a drill sits on top.
The cage metal shows the lowest drill tier that can mine it."""
import importlib.util, os, sys
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(OUT, ".."))
import kit
from kit import *
sp = importlib.util.spec_from_file_location("generate_ores", os.path.join(OUT, "../ores/generate_ores.py")); ores = importlib.util.module_from_spec(sp); sp.loader.exec_module(ores)

TIER = dict(Stone="bronze", Coal="bronze", Copper="bronze", Iron="bronze", Quartz="bronze", Gold="electrum", Glowshard="electrum",
            Stormsteel="electrum", Skyglass="electrum", Emberite="hell", Obsidian="hell")
RIVET = dict(bronze="bronze2", electrum="white", hell="steel")
SHOW = dict(Stone=((172,176,184), (206,210,218)), Coal=((44,44,54), (84,86,104)), Obsidian=((104,66,164), (164,118,232)))  # clearer in a big lump
# this family has its own palette: cage metals, then rock / ore / bright ore for each deposit
pal = {k: kit.P[k] for k in ("bronze", "bronze2", "electrum", "hell", "steel", "dsteel", "white")}
for n in TIER:
    rock, ore, hi, shape, metal, rough, glow = ores.ORES[n]; ore, hi2 = SHOW.get(n) or (ore, tuple((np.array(ore) * .5 + np.array(hi) * .5).astype(int)))
    pal.update({n + "_rock": (tuple(int(c * (.62 if n == "Stone" else .9)) for c in rock), 0, .9, 0), n: (ore, metal, rough, glow), n + "_hi": (hi2, metal, rough, glow)})
kit.P.clear(); kit.P.update(pal); kit.ROWS[:] = list(pal)

R = 1.78  # half width of the rock core; ore stands proud of it but stays inside the cube
def lump(s, c, n, r, d, row, m=8):
    """Faceted nugget half sunk into a face."""
    a, b = basis(n); ph = s.rng.uniform(0, 3); j = lambda: s.rng.uniform(.86, 1.1, m); q = ph + np.arange(m) * TAU / m
    s.loft([[c + n * h + (a * np.cos(t) + b * np.sin(t)) * r * k * f for t, f in zip(q, j())] for h, k in ((-.35, .9), (d * .35, 1), (d * .85, .66), (d, .28))], row, var=.09)

def face(s, n, up, name, shape, top):
    side = np.cross(up, n); at = lambda u, v, d=0: n * (R + d) + side * u + up * v; f = s.rng.choice([-1, 1]); lo = name; hi = name + "_hi"
    if shape in ("nugget", "none"):
        spots = [(-.42, .38, .88), (.72, -.5, .76), (.78, .72, .5), (-.75, -.88, .5), (-.02, -.72, .4), (.22, 1.12, .34), (-1.12, -.22, .3), (-1.15, 1.15, .28), (1.22, .15, .25)]
        for k, (u, v, r) in enumerate(spots): lump(s, at(u * f, v), n, r, .1 + .09 * r / .9, hi if k in (1, 4, 7) else lo, 9 if r > .6 else 7)
    elif shape in ("crystal", "shard"):
        thin = shape == "crystal"; roots = [(0, 0 if top else -1.0, 1.0)] + ([] if top else [(.85 * f, .75, .5), (-1.0 * f, .85, .42)])
        for u, v, k in roots:
            full = top or k < 1; N = (9 if thin else 7) if full else (7 if thin else 5)
            for i in range(N):
                a = i * TAU / N + s.rng.uniform(-.12, .12) if full else np.radians(np.linspace(-12, 192, N)[i]); L = (1.3 if top else 2.1 if abs(i - (N - 1) / 2) < 1 else 1.55 if i % 2 else 1.1) * k * s.rng.uniform(.9, 1.05); r = (.3 if thin else .44) * (k ** .6) * s.rng.uniform(.85, 1.1)
                d = side * np.cos(a) + up * np.sin(a)
                for ax, w in ((side, u), (up, v)):  # stay inside the cage
                    c = abs(d @ ax)
                    if c > .2: L = min(L, (1.52 - w * np.sign(d @ ax)) / c)
                s.gem(at(u, v, .19 - r * (1 if thin else .9)), d, L, r, hi if i % 3 == 1 else lo, 6 if thin else 5)
            lump(s, at(u, v), n, .42 * k + .12, .19, hi)
    else:  # vein: thick bolts running through the whole face
        def bolt(pts, r0, r1, row):
            q = [at(u * f, v) for u, v in pts]; w = np.linspace(r0, r1, len(q))
            for i, (p, e) in enumerate(zip(q, q[1:])):
                d = unit(e - p); k = np.cross(n, d); sec = lambda c, r: [c + k * r * x + n * h for x, h in ((-1, -.2), (-.92, .04), (-.35, .19), (.35, .19), (.92, .04), (1, -.2))]
                tip = i == len(q) - 2; s.loft([sec(p - d * w[i] * .45, w[i]), sec(e + d * (0 if tip else w[i + 1] * .45), .03 if tip else w[i + 1])], row, var=.06)
        bolt([(0, 0), (-.5, .62), (-.12, .8), (-.62, 1.5)], .4, .2, lo); bolt([(0, 0), (.5, -.62), (.12, -.8), (.62, -1.5)], .4, .2, lo)
        bolt([(-.1, .1), (.62, .42), (.66, .86), (1.42, 1.3)], .3, .16, lo); bolt([(.1, -.1), (-.62, -.42), (-.66, -.86), (-1.42, -1.3)], .3, .16, lo)
        bolt([(.62, .42), (1.0, .02), (1.5, -.12)], .2, .12, hi); bolt([(-.62, -.42), (-1.0, -.02), (-1.5, .12)], .2, .12, hi); bolt([(-.5, .62), (-1.0, .6), (-1.45, 1.05)], .2, .12, hi); bolt([(.5, -.62), (1.0, -.6), (1.45, -1.05)], .2, .12, hi)
        lump(s, at(0, 0), n, .5, .2, hi)

def deposit(name):
    def f(s):
        shape = ores.ORES[name][3]; m = TIER[name]; ores.H, ores.SIZE = R, R * 2
        with s.at(0, 2, 0):
            s.solid += 1
            for t in ores.outward(ores.rock(s.rng, 6, []), np.zeros(3)): s.tri(*t, name + "_rock", 0, .1)
            for n in (X, -X, Z, -Z): face(s, n, Y, name, shape, False)
            face(s, Y, Z, name, shape, True)  # the underside is never seen, so it stays plain rock
            for i in (-1, 1):  # cage: posts, rails, corner caps, rivets
                for j in (-1, 1):
                    s.box((i * 1.83, 0, j * 1.83), (.32, 3.9, .32), m, .05)
                    for k in (-1, 1):
                        s.box((i * 1.83, j * 1.83, 0), (.32, .32, 3.9), m, .05); s.box((0, i * 1.83, j * 1.83), (3.9, .32, .32), m, .05)
                        s.box((i * 1.74, k * 1.74, j * 1.74), (.52, .52, .52), "dsteel", .07)
                        for ax, p in ((X * i, V(i * 1.96, k * 1.74, j * 1.74)), (Z * j, V(i * 1.74, k * 1.74, j * 1.96))): s.rod(p, p + ax * .04, .11, RIVET[m], m=6)
    return f
GROUPS = {"AllDeposits": {"Deposit_" + n: deposit(n) for n in TIER}}
if __name__ == "__main__": export(OUT, GROUPS, 9000)
