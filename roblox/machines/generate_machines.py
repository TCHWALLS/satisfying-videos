"""Generates conveyors, drills and automated machines (.glb). Usage: python3 generate_machines.py"""
import os, sys
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(OUT, ".."))
from kit import *
T = {"Bronze": dict(f="bronze", l="wood", m="bronze2", g=None), "Electrum": dict(f="electrum", l="dsteel", m="cyan", g="cyan"), "Hellsteel": dict(f="hell", l="black", m="fire", g="lava")}

# ------------------------------------------------------------------ conveyors
def chevron(s, t, x, y, z, ry=0, rx=0):
    with s.part("Belt"), s.at(x, y, z, ry, rx):
        for off in ((0,) if t != "Hellsteel" else (-.2, .2)):
            for i in (-1, 1): s.box((i * .42, .03, off - .02), (1.0, .06, .2 if t != "Hellsteel" else .15), T[t]["m"], 0, ry=i * 32)

def leg(s, t, x, z, h=1.45, foot=True):
    s.box((x, h / 2, z), (.42, h, .42), T[t]["l"], .05)
    if foot: s.box((x, .1, z), (.62, .2, .62), T[t]["f"], .05)

def straight(t):
    def f(s):
        c = T[t]; s.box((0, 1.75, 0), (2.9, .5, 4), "rubber", 0)
        for i in (-1, 1):
            s.box((i * 1.7, 1.85, 0), (.5, .95, 4), c["f"], .06)
            for z in (-1.4, 1.4): leg(s, t, i * 1.6, z)
            for z in (-1.5, -.5, .5, 1.5): s.rod((i * 1.93, 1.8, z), (i * 2.0, 1.8, z), .17, "dsteel" if t == "Bronze" else "black", m=6)
            if c["g"]: s.box((i * 1.7, 2.34, 0), (.16, .08, 3.6), c["g"], 0)
            if t == "Hellsteel":
                for z in (-1, 1): s.box((i * 1.72, 1.2, z * 1.0), (.5, .5, .7), "dsteel", .06)
        s.box((0, .7, 1.4), (2.9, .22, .22), c["l"], 0); s.box((0, .7, -1.4), (2.9, .22, .22), c["l"], 0)
        if t != "Bronze": s.box((0, 1.15, 0), (1.5, .75, 1.7), "dsteel", .1); s.box((0, .95, 0), (1.6, .14, 1.2), c["g"], 0)
        for z in (-1.5, -.5, .5, 1.5): chevron(s, t, 0, 2, z)
    return f

def corner(t):
    """Enters from the back, leaves to the right (+X)."""
    def f(s):
        c = T[t]; o = V(2, 0, -2); A = np.linspace(np.pi, np.pi / 2, 9)
        def arc(r0, r1, y0, y1, row):
            s.loft([[o + V(np.cos(a) * r, y, np.sin(a) * r) for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))] for a in A], row)
        arc(.5, 3.5, 1.5, 2, "rubber"); arc(.05, .55, 1.38, 2.32, c["f"]); arc(3.45, 3.95, 1.38, 2.32, c["f"])
        if c["g"]: arc(.22, .38, 2.3, 2.38, c["g"]); arc(3.62, 3.78, 2.3, 2.38, c["g"])
        for x, z in ((-1.6, -1.5), (1.5, 1.6), (1.55, -1.55), (-.55, .55)): leg(s, t, x, z)
        for a in np.radians([168, 146, 124, 102]):
            p = o + V(np.cos(a), 0, np.sin(a)) * 2; chevron(s, t, p[0], 2, p[2], ry=180 - np.degrees(a))
    return f

def ramp_(t):
    """Climbs one full block front to back."""
    def f(s):
        c = T[t]; s.bar((0, 1.75, -2), (0, 5.75, 2), 2.9, .5, "rubber")
        for i in (-1, 1):
            s.bar((i * 1.7, 1.9, -2), (i * 1.7, 5.9, 2), .5, 1.1, c["f"])
            if c["g"]: s.bar((i * 1.7, 2.48, -1.9), (i * 1.7, 6.28, 1.9), .16, .08, c["g"])
            leg(s, t, i * 1.6, -1.5, 1.7); leg(s, t, i * 1.6, 1.5, 4.7); s.bar((i * 1.6, .5, -1.4), (i * 1.6, 3.4, 1.5), .22, .3, c["l"])
        s.box((0, 2.4, 1.5), (3, .25, .25), c["l"], 0)
        for z in (-1.5, -.5, .5, 1.5): chevron(s, t, 0, 4 + z, z, rx=-45)
    return f

def housing(s, ins, outs, roof="steel"):
    """One block junction box. Sides: 0 front, 90 right, 180 back, 270 left."""
    s.box((0, .85, 0), (3.5, 1.5, 3.5), "dsteel", .1); s.box((0, 1.8, 0), (3.9, .4, 3.9), "rubber", .04)
    for i in (-1, 1):
        for j in (-1, 1): s.box((i * 1.72, 1.8, j * 1.72), (.5, 3.5, .5), "bronze", .07)
    s.box((0, 3.72, 0), (3.96, .5, 3.96), roof, .1)
    for a in (0, 90, 180, 270):
        with s.at(ry=a):
            k = "blue" if a in ins else "orange" if a in outs else None
            if k: s.box((0, 3.72, 1.93), (2.8, .36, .14), k, .03)
            else: s.box((0, 2.7, 1.75), (3, 1.6, .2), "dsteel", .03)

def splitter(s):
    housing(s, (180,), (0, 90, 270)); s.box((0, 4.05, 0), (1, .22, 1), "bronze2", .06); s.arrow((0, 4.06, -1.2), 0, 1.1, "blue", .8)
    for a in (0, 90, 270):
        with s.at(ry=a): s.arrow((0, 4.06, 1.2), 0, 1.1, "orange", .8)
    with s.part("Diverter"): s.box((0, 2.6, 0), (.25, 1.1, 1.7), "bronze2", .06)

def merger(s):
    housing(s, (90, 180, 270), (0,)); s.box((0, 4.05, 0), (1, .22, 1), "bronze2", .06); s.arrow((0, 4.06, 1.2), 0, 1.1, "orange", .8)
    for a in (90, 180, 270):
        with s.at(ry=a): s.arrow((0, 4.06, 1.2), 180, 1.1, "blue", .8)

def filter_(s):
    housing(s, (180,), (0, 90)); s.lathe((0, 3.95, 0), [(0, 1.1), (.35, 1.0), (.5, .8)], "bronze", 10); s.ball((0, 4.45, 0), .62, "teal", 10)
    s.torus((0, 4.5, 0), Y, .68, .1, "bronze2", 12)
    with s.at(0, 4.35, 1.45, rx=-35): s.box((0, 0, 0), (2.2, .16, .85), "dsteel", .05); [s.box((x, .1, 0), (.5, .08, .5), r, .03) for x, r in ((-.65, "copper"), (0, "gold"), (.65, "steel"))]

def overflow(s):
    housing(s, (180,), (0, 270)); s.box((0, 4.3, 0), (1.7, .8, 1.2), "steel", .1); s.dial((0, 4.35, .6), Z, .48); s.light((.55, 4.7, 0), "fire", .18); s.light((-.55, 4.7, 0), "lime", .18)
    with s.part("Gate"): s.box((-1.86, 2.7, 0), (.14, 1.4, 2.6), "red", .04)

def tunnel(s):
    """Belt dives under a hood; place a second one facing away as the exit."""
    s.bar((0, 1.75, -2), (0, .45, 1.6), 2.9, .5, "rubber")
    for i in (-1, 1): s.bar((i * 1.7, 1.85, -2), (i * 1.7, 1.35, 0), .5, 1.0, "bronze"); s.box((i * 1.7, .5, 0), (.5, 1, 3.9), "stone", .06)
    arch = [(-1.95, 0), (-1.95, 2.6), (-1.3, 3.5), (0, 3.9), (1.3, 3.5), (1.95, 2.6), (1.95, 0)]
    s.loft([[V(x, y, z) for x, y in arch] for z in (.1, 1.98)], "stone"); s.loft([[V(x * .74, y * .84, z) for x, y in arch] for z in (0, .12)], "black")
    for a, b in zip(arch, arch[1:]): s.bar((*a, .05), (*b, .05), .34, .34, "bronze") if abs(a[0] - b[0]) > .1 else s.box((a[0] * .95, 1.3, .05), (.3, 2.6, .34), "bronze", .04)
    s.arrow((0, 3.98, 1.05), 0, 1.3, "orange", .9); [chevron(s, "Bronze", 0, 2 - .36 * (z + 2) + .02, z, rx=20) for z in (-1.5, -.6)]

def lift(s):
    """Raises items one block."""
    s.base(1, 1); s.box((0, 1.6, -1.4), (2.6, .4, 1.2), "rubber", .04); s.box((0, 5.75, 1.4), (2.6, .4, 1.2), "rubber", .04)
    for i in (-1, 1):
        for j in (-1, 1): s.box((i * 1.72, 4, j * 1.72), (.42, 7.8, .42), "bronze", .06)
        for y in (1, 4.4): s.bar((i * 1.72, y, -1.7), (i * 1.72, y + 3, 1.7), .2, .25, "wood"); s.box((i * 1.72, y, 0), (.25, .25, 3.4), "wood", 0)
    s.box((0, 7.85, 0), (3.9, .4, 3.9), "steel", .08); s.box((0, 3.95, -1.85), (3.2, .4, .3), "blue", .05); s.box((0, 7.5, 1.9), (3.2, .35, .2), "orange", .05)
    with s.part("Bucket"): s.box((0, 3.6, 0), (2.7, .3, 1.7), "steel", .06); [s.box((i * 1.3, 3.95, 0), (.18, .7, 1.7), "steel", .04) for i in (-1, 1)]
    for i in (-1, 1): s.rod((i * 1.35, 1, 0), (i * 1.35, 7.7, 0), .09, "black", m=6)
    with s.part("Gear"): s.gear((0, 8.35, 0), X, .75, .3, 10, "bronze")

# ------------------------------------------------------------------ drills (sit on top of a deposit, spout overhangs the belt in front)
def bit(s, x, z, r, L, row, edge, y=2.3):
    s.lathe((x, y, z), [(0, r * .9), (.2, r), (L * .25, r * .95), (L, .02)], row, 8, -Y); n = 15
    for a, b in zip(range(n), range(1, n + 1)):
        q = [V(x, y, z) + V(np.cos(i * 1.05) * k, -.2 - (L - .35) * i / n, np.sin(i * 1.05) * k) for i in (a, b) for k in [r * (1 - .93 * max(0, i / n - .15) / .85) + .06]]
        s.bar(q[0], q[1], .16, .16, edge)

def drill(t):
    def f(s):
        c = T[t]; n = list(T).index(t); H = (4.6, 5.2, 5.8)[n]; b = ("bronze", "electrum", "hell")[n]; e = ("bronze2", "cyan", "lava")[n]
        for i in (-1, 1):
            for j in (-1, 1):
                s.box((i * 1.65, .15, j * 1.65), (.65, .3, .65), "dsteel", .06); s.bar((i * 1.65, .2, j * 1.65), (i * 1.35, 2.9, j * 1.35), .42, .42, ("wood", "steel", "black")[n])
            s.box((i * 1.55, 1.3, 0), (.2, .25, 3), ("dwood", "dsteel", "dsteel")[n], .04)
        s.box((0, 1.3, -1.55), (3, .25, .2), "dsteel", .04); s.box((0, 2.95, 0), (3.6, .6, 3.6), b, .12); s.box((0, 3.95, 0), (2.7, 1.5, 2.7), ("steel", "dsteel", "black")[n], .2); s.box((0, H + .15, 0), (3, .4, 3), b, .12)
        if n: s.box((0, (4.7 + H) / 2 - .1, 0), (2.4, H - 4.6, 2.4), "dsteel", .1)
        with s.part("Bit"):
            if n < 2: bit(s, 0, 0, (.85, 1.0)[n], 2.75, ("steel", "electrum")[n], ("bronze2", "white")[n], 2.7)
            else: bit(s, 0, 0, 1.15, 2.8, "dsteel", "fire", 2.75)
        # spout: catches ore at the base and drops it on the belt in front
        s.box((0, .95, 1.75), (2.0, 1.1, .5), b, .08); s.bar((0, .75, 1.8), (0, -.55, 3.2), 1.7, .3, "dsteel")
        for i in (-1, 1): s.bar((i * .9, .95, 1.8), (i * .9, -.35, 3.25), .2, .7, "orange")
        # fuel hopper at the back
        s.lathe((0, 3.5, -1.9), [(0, .5), (.7, 1.0), (.95, 1.0)], "blue", 4); s.lathe((0, 4.38, -1.9), [(0, .75), (.08, .75)], "black", 4)
        if n == 0:
            s.lathe((.75, 4.9, -.6), [(0, .4), (1.3, .34), (1.35, .5), (1.6, .5)], "dsteel", 8, end="black"); s.dial((0, 4.0, 1.36), Z, .5)
            with s.part("Gear"): s.gear((1.6, 4.0, 0), X, .95, .3, 10, "bronze")
        elif n == 1:
            for i in (-1, 1): [s.torus((i * .85, H + .5 + k * .28, 0), Y, .38, .11, "copper", 10) for k in range(3)]; s.rod((i * .85, H + .3, 0), (i * .85, H + 1.35, 0), .24, "dsteel"); s.ball((i * .85, H + 1.5, 0), .3, "cyan", 8)
            for y in (3.6, 4.0, 4.4): s.box((0, y, 1.38), (1.9, .14, .1), "cyan", 0)
            with s.part("Gear"): s.gear((1.65, 4, 0), X, .95, .35, 12, "electrum", "dsteel")
        else:
            for i in (-1, 1):
                for j in (-1, 1): s.bar((i * 1.3, H + .2, j * 1.3), (i * 1.75, H + 1.6, j * 1.75), .4, .4, "hell"); s.gem((i * 1.72, H + 1.5, j * 1.72), V(i * .3, 1, j * .3), .75, .24, "dsteel", 4)
                s.box((i * 1.4, 4, 0), (.16, 1.0, 1.7), "lava", .03); [s.box((i * 1.46, 4, z), (.2, 1.3, .16), "hell", 0) for z in (-.5, 0, .5)]
            s.lathe((0, H + .3, 0), [(0, 1.0), (.5, .85), (.6, .6)], "hell", 8); s.ball((0, H + 1.0, 0), .55, "lava", 8); s.box((0, 4, 1.4), (1.7, .9, .12), "lava", .03); [s.box((x, 4, 1.46), (.16, 1.1, .16), "hell", 0) for x in (-.5, 0, .5)]
            with s.part("Gear"): s.gear((0, H + .62, 0), Y, 1.35, .3, 12, "dsteel", "hell")
    return f

# ------------------------------------------------------------------ gathering
def chopper(s):  # 3x3: tree grows on the centre plot
    s.base(3, 3); s.box((0, .75, 0), (4.4, .6, 4.4), "wood", .08); s.box((0, .95, 0), (3.9, .4, 3.9), "dirt", .05)
    s.rod((0, 1.1, 0), (0, 2.0, 0), .12, "dwood"); [s.lathe((0, 1.7, 0), [(0, .1), (.3, .32), (.8, .02)], "leaf", 5, V(np.cos(a), .9, np.sin(a))) for a in (0, 2.1, 4.2)]
    s.torus((0, .75, 0), Y, 4.3, .22, "steel", 24, 4)
    s.box((-4.3, 2.2, -4.3), (2.4, 3.6, 2.4), "steel", .15); s.box((-4.3, 4.2, -4.3), (2.7, .4, 2.7), "bronze", .1); s.light((-4.3, 4.4, -4.3), "lime")
    with s.part("SawArm"):
        s.box((4.3, 1.35, 0), (1.5, .8, 1.9), "bronze", .12); s.box((4.3, 2.4, 0), (.8, 1.6, .8), "dsteel", .08); s.bar((4.3, 3, 0), (2.7, 3, 0), .5, .5, "bronze")
    with s.part("Blade"): s.saw((2.5, 2.6, 0), Y, 1.35, n=16)
    s.box((0, 1.6, 5.1), (3.4, 3.1, 1.6), "steel", .12); s.port(0, 5.9, "out"); s.box((0, 1.6, -5.1), (3.4, 3.1, 1.6), "steel", .12); s.port(0, -5.9, "in", 180)

def planter(s):  # 3x1
    s.base(3, 1); s.box((0, 2.0, 0), (11.4, 1.6, 2.6), "green", .15); s.box((0, 1.6, -1.6), (3.4, 2.4, .7), "steel", .1); s.port(0, -1.9, "in", 180)
    s.lathe((0, 2.8, 0), [(0, 1.0), (1.4, 2.0), (1.8, 2.0)], "bronze", 4); s.lathe((0, 4.5, 0), [(0, 1.7), (.12, 1.7)], "dirt", 4)
    for i in range(9): a = s.rng.uniform(-.8, .8, 2); s.ball((a[0], 4.68, a[1]), .17, "pale", 6)
    for x in (-4, 0, 4):
        s.pipe([(x, 2.3, 1.2), (x, 2.3, 2.0), (x, .9, 2.0)], .3, "bronze", "bronze2"); s.lathe((x, .95, 2.0), [(0, .34), (.6, .12)], "dsteel", 8, -Y); s.box((x, 2.85, 0) if x else (2.6, 2.85, 0), (1.1, .14, 1.1), "leaf", .04)
    for x in (-3, 3): s.pipe([(x * .3, 3.4, 0), (x, 3.4, 0), (x, 2.7, 0)], .24, "bronze", "bronze2")

def harvester(s):  # 3x1, reel faces the crops, output at the back
    s.base(3, 1, .4); s.box((0, 1.9, -.8), (11.4, 2.6, 2), "red", .15); s.box((0, 3.3, -.8), (11, .3, 1.7), "steel", .08); s.port(0, -1.9, "out", 180)
    for i in (-1, 1): s.bar((i * 5.6, 2.4, -.2), (i * 5.6, 1.9, 1.7), .3, .9, "bronze"); s.gear((i * 5.85, 1.9, 1.5), X, .7, .2, 9, "steel"); s.light((i * 4.4, 3.45, -.8), "volt")
    with s.part("Reel"):
        s.rod((-5.4, 1.9, 1.5), (5.4, 1.9, 1.5), .2, "dsteel")
        for k in range(5):
            a = k * TAU / 5; y, z = 1.9 + 1.3 * np.cos(a), 1.5 + 1.3 * np.sin(a); s.box((0, y, z), (10.6, .18, .4), "bronze2", .03, rx=np.degrees(a)); [s.bar((x, 1.9, 1.5), (x, y, z), .16, .16, "steel") for x in (-5.1, 0, 5.1)]

def mobgrinder(s):  # 3x3 pit, walk mobs in from above
    s.base(3, 3); s.box((0, .6, 0), (8, .3, 8), "black", 0)
    for a in (0, 90, 180, 270):
        with s.at(ry=a):
            s.box((0, 2, 5), (11.8, 3.2, 1.8), "dsteel", .15)
            for k in range(-4, 5): s.box((k * 1.28, 3.66, 5), (.66, .14, 1.7), "volt" if k % 2 else "black", .02)
            s.bar((0, 3.4, 4.2), (0, 1.6, 2.9), 7.6, .25, "steel")
    for i in (-1, 1):
        with s.part(f"Roller{'L' if i < 0 else 'R'}"):
            s.rod((i * 1.45, 1.9, -3.7), (i * 1.45, 1.9, 3.7), .95, "steel", m=10)
            for r in range(6):
                for k in range(5): a = k * TAU / 5 + r * .5; s.gem((i * 1.45 + .85 * np.cos(a), 1.9 + .85 * np.sin(a), -3.2 + r * 1.28), V(np.cos(a), np.sin(a), 0), .55, .24, "red", 4)
    s.port(0, 5.95, "out"); s.box((4.9, 4.6, -4.9), (1.6, 1.8, 1.6), "red", .12); s.dial((4.9, 4.7, -4.1), Z, .5)

def pump(s):  # 1x2
    s.base(1, 2); s.lathe((0, .5, -1.7), [(0, 1.6), (.2, 1.7), (3.4, 1.7), (3.8, 1.3)], "water", 12); [s.torus((0, y, -1.7), Y, 1.72, .14, "bronze", 14) for y in (.8, 2.3, 3.8)]
    for a in range(4): t = a * TAU / 4 + .78; s.box((1.7 * np.cos(t), 2.3, -1.7 + 1.7 * np.sin(t)), (.3, 3.2, .3), "bronze", .04)
    s.box((0, 1.5, 1.9), (2.6, 2, 2.6), "blue", .15); s.dial((-1.32, 1.7, 1.9), -X, .55); s.pipe([(0, 1.5, 3.1), (0, 1.5, 3.8)], .55, "bronze", "bronze2")
    s.lathe((0, 2.5, 1.9), [(0, .7), (2, .7), (2.2, .5)], "steel", 10); s.pipe([(0, 4.2, -1.7), (0, 5.4, -1.7), (0, 5.4, .3), (0, 3.4, .8)], .32, "bronze", "bronze2")
    with s.part("Piston"): s.rod((0, 4.6, 1.9), (0, 6.2, 1.9), .25, "white"); s.box((0, 6.3, 1.9), (1.1, .4, 1.1), "bronze2", .08)

# ------------------------------------------------------------------ processing (2 wide: belt lane on the left, x = -2)
def lane(s, D, x=-2):
    s.port(x, D * 2 - .08, "out"); s.port(x, -D * 2 + .08, "in", 180)

def smelter(s):  # 2x2
    s.base(2, 2); s.bricks((0, 3.1, 0), (7.5, 5.2, 7.5), "brick", 7, 1.5); lane(s, 2); s.box((0, 5.85, 0), (7.8, .45, 7.8), "dsteel", .1)
    for i in (-1, 1):
        for j in (-1, 1): s.box((i * 3.7, 3.1, j * 3.7), (.55, 5.4, .55), "steel", .08)
    for a, x in ((0, 2), (90, 0), (270, 0)):
        with s.at(ry=a): s.box((x, 2.3, 3.78), (2.5, 2.3, .35), "dsteel", .1); s.box((x, 2.3, 3.9), (1.9, 1.7, .2), "fire", .03); [s.box((x + k * .6, 2.3, 4.0), (.16, 1.8, .14), "black", 0) for k in (-1, 0, 1)]
    s.lathe((1.6, 6, -1.6), [(0, 1.3), (.8, .95), (3.2, .85), (3.25, 1.1), (3.7, 1.1)], "steel", 10, end="black"); s.lathe((-1.7, 6, 1.2), [(0, 1.5), (.5, 1.5), (.9, 1.2)], "bronze", 10); s.lathe((-1.7, 6.9, 1.2), [(0, 1.0), (.08, 1.0)], "lava", 10)

def sawmill(s):  # 2x3
    s.base(2, 3); s.box((-2, 1.2, 0), (3.6, 1.5, 11.4), "wood", .1); s.box((-2, 1.9, 0), (2.8, .22, 11.6), "rubber", .03); lane(s, 3)
    for z in (-4.6, 4.6): s.box((-2, 2.5, z), (3.7, 3.4, 2.4), "steel", .12)
    s.box((2, 1.9, 0), (3.4, 3, 6.5), "green", .15); s.planks((2, 3.5, 0), (3.4, .25, 6.5), 4, "wood", "z")
    with s.part("Blade"): s.saw((-.35, 2.6, 0), X, 2.0, n=20, w=.14)
    s.bar((-.3, 4.9, -1.8), (-.3, 4.9, 1.8), .5, .3, "volt"); [s.bar((.6, 3.4, z), (-.3, 4.9, z), .3, .3, "dsteel") for z in (-1.6, 1.6)]
    s.lathe((-2.2, 2.55, -2.9), [(0, .75), (2.6, .75)], "dwood", 8, Z, "pale")
    with s.part("Gear"): s.gear((3.85, 2.2, 1.5), X, 1.3, .3, 12, "bronze")
    s.lathe((2, 3.6, -1.8), [(0, .9), (.9, .9), (1.2, .5), (2.4, .4)], "steel", 8)
    for k in range(3): s.box((2 + (k - 1) * .05, 3.75 + k * .22, 1.6), (1.6, .2, 2.8), "pale", .03, tone=(k - 1) * .06)

def grinder(s):  # 2x2
    s.base(2, 2); s.box((0, 2.2, 0), (7.3, 3.4, 7.3), "steel", .2); lane(s, 2); s.box((0, 4.05, 0), (7.6, .5, 7.6), "bronze", .1)
    s.lathe((0, 4.3, 0), [(0, 1.7), (2.2, 3.5), (2.8, 3.5)], "dsteel", 8); s.lathe((0, 6.95, 0), [(0, 3.1), (.18, 3.1)], "black", 8)
    for i in range(16): t = i * 2.4; a = V(np.cos(t), np.sin(t)) * .62 * i ** .5; s.box((a[0], 7.55 - .03 * i, a[1]), s.rng.uniform(.8, 1.4, 3), "stone", .12, ry=i * 40, rx=i * 23, tone=s.rng.uniform(-.1, .1))
    for i in (-1, 1):
        with s.part(f"Gear{'L' if i < 0 else 'R'}"): s.gear((3.8, 2.3, i * 1.35), X, 1.5 if i < 0 else 1.25, .35, 12 if i < 0 else 10, "bronze")
    s.box((2, 2.2, 3.7), (2.4, 1.8, .2), "dsteel", .06); s.dial((2, 2.3, 3.8), Z, .65)

def mixer(s):  # 3x2, two inputs
    s.base(3, 2); s.box((0, 1.9, 0), (11.4, 2.8, 7.4), "dsteel", .2); s.box((0, 3.4, 0), (11.6, .35, 7.6), "bronze", .08)
    for x in (-4, 4): s.box((x, 2.3, -2.7), (3.6, 3.6, 2.2), "steel", .1); s.port(x, -3.9, "in", 180)
    s.box((0, 2.3, 2.7), (3.6, 3.6, 2.2), "steel", .1); s.port(0, 3.92, "out")
    s.lathe((0, 3.5, -.3), [(0, 2.2), (.5, 2.9), (2.8, 3.1), (3.2, 2.9)], "brick", 12); [s.torus((0, y, -.3), Y, 3.05, .16, "steel", 16) for y in (4.4, 6.1)]; s.lathe((0, 6.6, -.3), [(0, 2.6), (.16, 2.6)], "lava", 12)
    for x, r in ((-4.2, "copper"), (4.2, "steel")): s.lathe((x, 3.5, .8), [(0, 1.1), (2.4, 1.1), (2.9, .7)], r, 10); s.pipe([(x, 6.2, .8), (x, 7.6, .8), (x * .45, 7.6, 0), (x * .3, 6.9, 0)], .3, "bronze", "bronze2")
    with s.part("Stirrer"): s.rod((0, 6.4, -.3), (0, 8.6, -.3), .2, "dsteel"); s.box((0, 6.85, -.3), (3.8, .3, .5), "steel", .06)
    s.bar((-1.6, 8.7, -.3), (1.6, 8.7, -.3), .7, .5, "bronze"); [s.bar((i * 1.6, 8.7, -.3), (i * 2.9, 6.4, -.3), .4, .4, "bronze") for i in (-1, 1)]

def press(s):  # 1x2
    s.base(1, 2); s.box((0, 1.2, 0), (3.6, 1.5, 7.6), "dsteel", .1); s.box((0, 1.9, 0), (2.8, .22, 7.7), "rubber", .03)
    for z in (-2.9, 2.9): s.box((0, 2.6, z), (3.7, 2.9, 1.8), "steel", .1)
    s.port(0, 3.85, "out"); s.port(0, -3.85, "in", 180)
    for i in (-1, 1):
        for j in (-1, 1): s.rod((i * 1.5, 1.5, j * 1.5), (i * 1.5, 7, j * 1.5), .26, "white")
    s.box((0, 7.3, 0), (3.9, 1.1, 4.1), "orange", .15); s.lathe((0, 7.8, 0), [(0, 1.1), (1.1, 1.1), (1.4, .8)], "steel", 10); s.box((0, 2.15, 0), (2.7, .3, 2.6), "steel", .05)
    with s.part("Ram"): s.box((0, 4.3, 0), (3.6, 1.1, 3.6), "bronze", .12); s.box((0, 3.6, 0), (2.4, .5, 2.4), "steel", .08); s.rod((0, 4.8, 0), (0, 6.8, 0), .55, "white", m=10)
    for k in (-1, 0, 1): s.box((k * .95, 7.3, 2.07), (.45, .9, .06), "black", 0, rz=25)

def cooker(s):  # 2x2
    s.base(2, 2); s.box((0, 2, 0), (7.4, 3, 7.4), "cloth", .2); s.box((0, 3.6, 0), (7.7, .35, 7.7), "copper", .1); lane(s, 2)
    s.box((2, 2, 3.7), (2.6, 2, .2), "dsteel", .08); s.box((2, 2, 3.8), (2, 1.4, .14), "fire", .03); s.rod((1, 3.2, 3.95), (3, 3.2, 3.95), .1, "copper")
    s.lathe((1.6, 3.8, -.6), [(0, 1.5), (.4, 1.9), (2.0, 1.9), (2.1, 2.1), (2.3, 2.1)], "copper", 12); s.lathe((1.6, 6.05, -.6), [(0, 1.75), (.1, 1.75)], "orange", 12); [s.ball((1.6 + a, 6.15, -.6 + b), .28, r, 6) for a, b, r in ((.6, .5, "red"), (-.7, .2, "leaf"), (.1, -.8, "pale"))]
    for i, (r, h) in enumerate((("red", 1.9), ("green", 1.5), ("volt", 2.1))): s.lathe((-2.6, 3.8, 2.2 - i * 1.9), [(0, .65), (h, .65), (h + .3, .4)], r, 8); s.rod((-2.6, 4.05 + h, 2.2 - i * 1.9), (-2.6, 4.4 + h, 2.2 - i * 1.9), .45, "bronze2")
    with s.part("Ladle"): s.rod((1.6, 6, -.6), (2.4, 8.2, -1.2), .12, "dwood"); s.ball((2.45, 8.3, -1.25), .22, "dwood", 6)

def loom(s):  # 2x2
    s.base(2, 2); s.box((0, 1.2, 0), (7.4, 1.5, 7.4), "wood", .1); s.box((-2, 2.4, 0), (3.7, 3.2, 7.5), "steel", .12); lane(s, 2)
    for z in (-3.1, 3.1): [s.box((x, 4.4, z), (.55, 6.6, .55), "dwood", .07) for x in (.4, 3.4)]; s.box((1.9, 7.5, z), (3.8, .5, .6), "bronze", .08)
    for z in (-3, 3): s.rod((0, 6.9 if z > 0 else 2.6, z), (3.8, 6.9 if z > 0 else 2.6, z), .45, "pale")
    for k in range(9): s.bar((.8 + k * .28, 2.8, -2.7), (.8 + k * .28, 6.8, 2.7), .1, .1, "white" if k % 2 else "red")
    with s.part("Shuttle"): s.box((1.9, 4.9, .1), (3.4, .4, .8), "bronze", .08)
    s.rod((.7, 2.7, 2.6), (3.1, 2.7, 2.6), .85, "blue", m=12); [s.lathe((-2, 4.1, z), [(0, .7), (.15, .7), (.2, .5), (1.3, .35), (1.35, .55), (1.5, .55)], ["dwood", "dwood", r, "dwood", "dwood"], 10) for z, r in ((-2.2, "red"), (0, "white"), (2.2, "blue"))]

# ------------------------------------------------------------------ crafting
def gearcutter(s):  # 2x2
    s.base(2, 2); s.box((0, 2.1, 0), (7.4, 3.2, 7.4), "steel", .2); lane(s, 2); s.box((0, 3.85, 0), (7.6, .35, 7.6), "bronze", .08)
    s.box((2.6, 5.8, 0), (1.8, 3.8, 3), "dsteel", .15); s.box((.4, 7.0, 0), (4.4, 1, 2.2), "orange", .15); s.lathe((0, 4, 0), [(0, 1.9), (.3, 1.9)], "dsteel", 12)
    with s.part("Gear"): s.gear((0, 4.55, 0), Y, 1.6, .45, 12, "bronze2", "steel")
    with s.part("Cutter"): s.lathe((-1.1, 6.7, 0), [(0, .5), (.7, .5), (.8, .3), (1.5, .3)], "steel", 8, -Y); s.saw((-1.1, 5.2, 0), Y, .6, n=10, w=.14)
    s.gear((2, 2.1, 3.8), Z, 1.15, .22, 10, "bronze"); s.light((2.9, 7.68, 0), "lime"); [s.gear((-2.7, 4.15 + k * .22, -2.4), Y, .8, .18, 9, "copper") for k in range(3)]

def circuit(s):  # 2x2
    s.base(2, 2, trim="electrum"); s.box((0, 2.1, 0), (7.4, 3.2, 7.4), "white", .25); lane(s, 2); s.box((0, 3.8, 0), (7.5, .3, 7.5), "dsteel", .08)
    s.box((0, 4.05, 0), (4.4, .22, 4.4), "green", .04)
    for a, b in ((-1.4, -1.6), (.9, -1.2), (-1, 1.2), (1.4, 1.5)): s.box((a, 4.26, b), (.9, .26, .7), "black", .04); s.bar((a, 4.19, b), (a, 4.19, -b * .2), .14, .06, "gold"); s.bar((a, 4.19, -b * .2), (0, 4.19, 0), .14, .06, "gold")
    s.box((0, 4.3, 0), (1.1, .35, 1.1), "electrum", .06)
    for i in (-1, 1): s.box((i * 3.1, 5.6, -1.5), (.8, 3.4, .8), "steel", .1)
    s.box((0, 7.2, -1.5), (7, .7, .9), "electrum", .1)
    with s.part("Laser"): s.box((.6, 6.7, -1.5), (1.3, 1, 1.3), "dsteel", .1); s.lathe((.6, 6.2, -1.5), [(0, .4), (.6, .12)], "electrum", 8, -Y); s.rod((.6, 5.6, -1.5), (.6, 4.3, -1.5), .06, "cyan", m=5)
    s.box((2, 2.2, 3.72), (2.5, 1.7, .16), "black", .04); [s.box((1.3 + k * .47, 1.75 + h / 2, 3.83), (.3, h, .08), "cyan", 0) for k, h in enumerate((.5, .9, .7, 1.1))]

def assembler(s):  # 3x3
    s.base(3, 3, trim="electrum"); s.box((0, 1.6, 0), (11.2, 2.2, 11.2), "dsteel", .25); s.box((0, 2.85, 0), (11.5, .4, 11.5), "electrum", .1); s.box((0, 3.1, 0), (6, .3, 6), "steel", .1); s.box((0, 3.3, 0), (4.4, .16, 4.4), "cyan", .02); s.box((0, 3.4, 0), (4, .16, 4), "dsteel", .02)
    for x, z, k, a in ((0, 5.6, "out", 0), (0, -5.6, "in", 180), (5.6, 0, "in", 90), (-5.6, 0, "in", 270)):
        with s.at(ry=a): s.box((0, 2.3, 4.9), (3.6, 3.6, 1.6), "steel", .1); s.port(0, 5.8, k)
    for n, (i, j) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        s.lathe((i * 4.2, 3, j * 4.2), [(0, 1.1), (.7, .9)], "bronze", 10)
        with s.part(f"Arm{n + 1}"):
            a, b, c = V(i * 4.2, 3.8, j * 4.2), V(i * 4.0, 7.0, j * 4.0), V(i * 1.5, 6.4, j * 1.5); s.bar(a, b, .7, .7, "orange"); s.ball(b, .6, "dsteel", 8); s.bar(b, c, .5, .55, "orange"); s.ball(c, .42, "dsteel", 8); s.rod(c, c - Y * 1.1, .2, "steel"); [s.box(c + V(k * .28, -1.4, 0), (.14, .7, .3), "steel", .02) for k in (-1, 1)]
    s.box((0, 4.1, 0), (1.5, 1.2, 1.5), "bronze2", .12)
    with s.part("Gear"): s.gear((0, 4.95, 0), Y, .8, .3, 10, "gold")

# ------------------------------------------------------------------ storage
def crane_box(s, kind):  # loader (belt -> chest) and unloader (chest -> belt), 1x1
    s.base(1, 1); s.box((0, 2.1, 0), (3.5, 3.4, 3.5), "wood", .12); [s.box((i * 1.6, 2.1, j * 1.6), (.5, 3.5, .5), "bronze", .06) for i in (-1, 1) for j in (-1, 1)]
    s.port(0, -1.82, "in", 180); s.port(0, 1.82, "out"); load = kind == "Loader"; r = "blue" if load else "orange"
    s.box((0, 3.95, 0), (3.8, .35, 3.8), "steel", .08); s.lathe((0, 4.1, 0), [(0, .8), (.8, 1.6), (1.1, 1.6)] if load else [(0, 1.6), (.3, 1.6), (1.1, .8)], r, 4)
    if load: s.lathe((0, 5.13, 0), [(0, 1.3), (.1, 1.3)], "black", 4)
    for i in (-1, 1):
        with s.at(i * 1.78, 2.3, 0, rz=90): s.arrow((0, 0, 0), 0 if load else 0, 1.9, r, 1.3)
    s.light((1.45, 4.1, 1.45), "lime" if load else "volt", .16)

def silo(s):  # 2x2
    s.base(2, 2); s.lathe((0, 2.8, 0), [(0, 1.5), (1.5, 3.4), (9, 3.4), (10.6, 1.6), (10.9, .8)], "steel", 14); [s.torus((0, y, 0), Y, 3.42, .15, "bronze", 18) for y in (4.6, 7, 9.4, 11.7)]
    for i in (-1, 1):
        for j in (-1, 1): s.bar((i * 3.2, .5, j * 3.2), (i * 2.6, 5, j * 2.6), .5, .5, "dsteel")
    s.lathe((0, 13.6, 0), [(0, .9), (.4, .9), (.7, .4)], "bronze", 10); s.box((0, 7.8, 3.38), (1.3, 6, .3), "dsteel", .06); s.box((0, 6.7, 3.5), (.8, 3.4, .2), "volt", .02); s.box((0, 9.3, 3.5), (.8, 1.7, .2), "black", .02)
    [s.box((x, 7, -3.5), (.15, 11, .15), "bronze", 0) for x in (-.6, .6)]; [s.box((0, 2 + k, -3.5), (1.2, .12, .12), "bronze", 0) for k in range(11)]
    s.box((-2, 2.1, 0), (3.4, 3.3, 7.4), "dsteel", .1); lane(s, 2)

def packer(s):  # 1x3
    s.base(1, 3); s.box((0, 1.2, 0), (3.6, 1.5, 11.5), "dsteel", .1); s.box((0, 1.9, 0), (2.8, .22, 11.6), "rubber", .03); s.box((0, 3.4, -2.6), (3.8, 4.6, 6), "blue", .2); s.box((0, 5.8, -2.6), (3.9, .4, 6.2), "steel", .08); s.port(0, -5.75, "in", 180)
    s.lathe((0, 6, -3.4), [(0, .9), (1.4, 1.8), (1.7, 1.8)], "bronze", 4); s.lathe((0, 7.72, -3.4), [(0, 1.5), (.08, 1.5)], "black", 4); s.box((0, 2.75, .42), (2.7, 1.6, .1), "black", 0)
    for z, k in ((2.1, 1), (4.5, .98)): s.planks((0, 2.95, z), (1.8 * k, 1.8, 1.8 * k), 3, "pale", "h"); [s.box((i * .85, 2.95, z + j * .85), (.22, 1.86, .22), "dwood", .03) for i in (-1, 1) for j in (-1, 1)]
    for i in (-1, 1): s.box((i * 1.72, 2.2, 3.1), (.3, .5, 5.4), "orange", .05)
    s.dial((1.9, 4, -1.4), X, .55); s.box((1.92, 4, -3.8), (.12, 1.4, 1.8), "volt", .03); s.box((1.98, 4, -3.8), (.1, .8, .8), "dwood", .03)
    with s.part("Stamper"): s.box((0, 4.9, .95), (2, .4, .8), "steel", .06); s.rod((0, 5.1, .95), (0, 6.2, .95), .2, "white")
    s.bar((0, 6.2, .3), (0, 6.2, 1.4), 1, .4, "steel")

# ------------------------------------------------------------------ selling
def coin(s, c, r=.8, ax=Z): s.rod(V(*c), V(*c) + unit(ax) * .2, r, "gold", m=12); s.rod(V(*c) + unit(ax) * .2, V(*c) + unit(ax) * .24, r * .7, "bronze2", m=12)

def seller(s):  # 2x2
    s.base(2, 2, trim="gold"); s.box((0, 2.5, 0), (7.4, 4, 7.4), "green", .25); s.box((0, 4.7, 0), (7.7, .5, 7.7), "gold", .12); s.port(-2, -3.82, "in", 180)
    s.box((0, 6.3, -.6), (5.4, 2.8, 4.6), "dsteel", .2); s.box((0, 6.4, 1.74), (4.4, 1.9, .16), "black", .04)
    for k, h in enumerate((.4, .8, .6, 1.2, 1.5)): s.box((-1.6 + k * .8, 5.65 + h / 2, 1.86), (.5, h, .08), "lime", 0)
    s.box((0, 2.4, 3.72), (3.6, 1.6, .2), "dsteel", .08); s.box((0, 2.2, 3.84), (2.8, .7, .1), "black", 0); s.box((0, 1.4, 4.0), (3.2, .25, .7), "gold", .05); [coin(s, (x, 1.55 + .05 * i, 4.0), .4, Y) for i, x in enumerate((-.8, .1, .8))]
    with s.part("Coin"): coin(s, (0, 9.2, -.7), 1.2)
    s.rod((0, 7.6, -.6), (0, 8.1, -.6), .2, "gold")

def shop(s):  # 3x2
    s.base(3, 2, .3, "dwood", "bronze"); s.planks((0, 1.7, 2.2), (11, 2.8, 1.6), 8, "wood", "y"); s.box((0, 3.25, 2.2), (11.6, .35, 2.2), "pale", .08); s.planks((0, 4.4, -3.4), (11, 8, .4), 8, "wood", "y")
    for i in (-1, 1): s.box((i * 5.5, 4.1, 3.2), (.5, 7.8, .5), "dwood", .07); s.box((i * 5.5, 4.4, -3.4), (.5, 8.4, .6), "dwood", .07)
    for k in range(8): s.bar((-5.1 + k * 1.457, 8.9, -3.5), (-5.1 + k * 1.457, 7.5, 3.9), 1.43, .25, "red" if k % 2 else "white"); s.box((-5.1 + k * 1.457, 7.2, 3.95), (1.4, .7, .18), "red" if k % 2 else "white", .06)
    for y in (4.2, 6.2): s.box((0, y, -2.7), (10.4, .22, 1.2), "pale", .05)
    for x, y, r in ((-4, 4.3, "red"), (-2.4, 4.3, "teal"), (3.6, 4.3, "purple"), (-3.2, 6.3, "volt"), (2.6, 6.3, "cyan"), (4.2, 6.3, "pink")): s.lathe((x, y, -2.7), [(0, .4), (.6, .4), (.8, .16), (1.1, .16)], r, 8)
    s.port(0, -3.62, "in", 180); [s.box((x, 3.7, 2.2), (.7, .5, .7), r, .1) for x, r in ((-3.8, "gold"), (-2.8, "copper"), (3, "steel"))]; coin(s, (0, 7.9, 4.15), .75); s.lathe((4.4, 3.4, 2.2), [(0, .5), (.4, .45), (.6, .15)], "gold", 10)

def contract(s):  # 2x1
    s.base(2, 1, .3, "dwood"); s.planks((0, 1.9, 0), (7.4, 3.2, 3.4), 4, "wood", "h"); [s.box((i * 3.6, 1.9, j * 1.6), (.5, 3.4, .5), "bronze", .06) for i in (-1, 1) for j in (-1, 1)]; s.port(-2, -1.85, "in", 180)
    s.box((0, 3.6, 0), (7.2, .2, 3.2), "black", 0); [s.box((x, 3.75, z), (1.2, .7, 1.2), r, .1, ry=a) for x, z, r, a in ((-2.4, .3, "pale", 10), (-.6, -.4, "copper", 30), (1.2, .4, "pale", -12), (2.7, -.3, "steel", 20))]
    for i in (-1, 1): s.box((i * 2.6, 5, -1.45), (.35, 4.4, .35), "dwood", .05)
    s.box((0, 6.2, -1.4), (6.2, 2.9, .3), "dwood", .06)
    for x, y, a in ((-1.9, 6.3, 4), (0, 6.1, -5), (1.9, 6.35, 3)): s.box((x, y, -1.2), (1.5, 2, .08), "cloth", .02, rz=a); [s.box((x, y + .5 - k * .35, -1.14), (1, .1, .05), "dwood", 0, rz=a) for k in range(3)]; s.ball((x, y + .85, -1.12), .13, "red", 6); s.rod((x + .4, y - .65, -1.16), (x + .4, y - .65, -1.08), .2, "lime", m=8)

def incinerator(s):  # 2x2
    s.base(2, 2); s.lathe((0, .5, 0), [(0, 3.6), (.6, 3.7), (4, 3.3), (5.2, 2.2), (5.6, 1.5)], "dsteel", 12); [s.torus((0, y, 0), Y, r, .18, "red", 16) for y, r in ((1.2, 3.72), (4.3, 3.4))]
    s.box((-2, 2.2, -2.4), (3.5, 3.5, 2.6), "steel", .1); s.port(-2, -3.75, "in", 180); s.lathe((0, 6, 0), [(0, 1.3), (3, 1.1), (3.1, 1.4), (3.6, 1.4)], "steel", 10, end="black"); s.flame((0, 9.4, 0), 1.8, .8, 5)
    s.box((0, 2.7, 3.35), (3.2, 2.6, .7), "steel", .12); s.box((0, 2.7, 3.7), (2.5, 1.9, .2), "lava", .03); [s.box((x, 2.7, 3.82), (.2, 2, .16), "black", 0) for x in (-.8, 0, .8)]
    for k in range(4): s.box((-1.2 + k * .8, 4.35, 3.62), (.45, .5, .12), "volt" if k % 2 else "black", .02)
    s.dial((3.3, 3, 1), V(1, .1, .3), .6)

GROUPS = {
    "AllConveyors": {**{f"Conveyor_{t}": straight(t) for t in T}, **{f"Corner_{t}": corner(t) for t in T}, **{f"Ramp_{t}": ramp_(t) for t in T},
                     "Splitter": splitter, "Merger": merger, "Filter": filter_, "OverflowGate": overflow, "Tunnel": tunnel, "Lift": lift},
    "AllDrillsGathering": {**{f"Drill_{t}": drill(t) for t in T}, "AutoChopper": chopper, "Planter": planter, "Harvester": harvester, "MobGrinder": mobgrinder, "WaterPump": pump},
    "AllProcessing": {"AutoSmelter": smelter, "AutoSawmill": sawmill, "AutoGrinder": grinder, "AlloyMixer": mixer, "PlatePress": press, "AutoCooker": cooker, "AutoLoom": loom, "GearCutter": gearcutter, "CircuitMaker": circuit, "Assembler": assembler},
    "AllStorageSelling": {"Loader": lambda s: crane_box(s, "Loader"), "Unloader": lambda s: crane_box(s, "Unloader"), "Silo": silo, "Packer": packer, "AutoSeller": seller, "ShopStand": shop, "ContractCrate": contract, "Incinerator": incinerator}}
if __name__ == "__main__": export(OUT, GROUPS, 3000)
