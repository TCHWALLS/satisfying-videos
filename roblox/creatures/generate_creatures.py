"""Generates enemies, bosses and passive animals as skinned, rigged meshes (.glb). Usage: python3 generate_creatures.py
Needs numpy, pillow, scipy, scikit-image, libigl and fast-simplification.
Units are studs, feet at y = 0, facing +Z. Left / Right are the creature's own sides (+X is left)."""
import os, sys
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(OUT, ".."))
import kit
from kit import *
pal = {k: kit.P[k] for k in ("wood", "dwood", "pale", "stone", "dstone", "steel", "dsteel", "black", "gold", "cloth", "red", "blue", "green", "obsid", "void", "storm", "white", "leaf", "fire", "lava", "cyan", "purple", "teal", "volt", "lime", "pink")}
pal.update(slime=((104,208,112),0,.2,0), slime2=((178,244,170),0,.2,0), wool=((248,240,224),0,.95,0), pig=((242,168,164),0,.8,0), pig2=((214,116,124),0,.8,0), cream=((250,224,178),0,.85,0), moss=((108,150,64),0,.95,0), fur=((230,112,46),0,.85,0),
           bee=((252,196,58),0,.8,0), ash=((86,76,82),0,.9,0), crust=((58,40,44),0,.85,0), cap=((126,82,176),0,.7,0), sky=((150,192,236),0,.85,0), brass=((202,148,56),.5,.3,0), skin=((112,92,150),0,.8,0), bark=((116,82,54),0,.95,0))
kit.P.clear(); kit.P.update(pal); kit.ROWS[:] = list(pal)
from rigkit import *
LR = ((1, "Left"), (-1, "Right"))

def hoof(s, r, row="dwood"): return lambda c: s.box(c + Y * (-c[1] + r * .55) + Z * r * .1, (r * 2.3, r * 1.1, r * 2.5), row, r * .25)
def paw(s, r, row, toe=None):
    def f(c):
        s.box((c[0], r * .5, c[2] + r * .5), (r * 2.4, r, r * 3.1), row, r * .3)
        if toe: [s.gem((c[0] + k * r * .75, r * .35, c[2] + r * 1.9), Z - Y * .15, r * .8, r * .28, toe, 5) for k in (-1, 0, 1)]
    return f
def fist(s, r, row, claw=None, d=(0, -1, .1)):
    def f(c):
        s.box(c + unit(d) * r * .6, (r * 1.9, r * 1.9, r * 2), row, r * .3)
        if claw: [s.gem(c + unit(d) * r * 1.2 + X * k * r * .6 + Z * r * .5, V(k * .1, -1, .35), r * 1.5, r * .3, claw, 5) for k in (-1, 0, 1)]
    return f
def four(s, F, B, r, row, row2, foot, hy, bend=.12):
    """Four legs. F and B are (half spacing, z) for the front and back pair."""
    for tag, (x, z), k in (("Front", F, 1), ("Back", B, -1)):
        for i, side in LR: s.limb(f"{tag}{side}Leg", (i * x, hy, z), (i * x, hy * .5, z + bend * k), (i * x, r * .9, z), (r * 1.15, r, r * .85), row, row2, foot)
def smile(s, c, w, row="black", r=.035): c = V(*c); P = [c + V(k * w, abs(k) * w * .35, -abs(k) * w * .15) for k in (-1, -.5, 0, .5, 1)]; [s.rod(p, q, r, row, m=5) for p, q in zip(P, P[1:])]
def horn(s, P, r, row, tip=None, m=7):
    n = len(P) - 1; s.tube(P, [r * (1 - i / n) + .012 for i in range(n + 1)], [row] * (n - max(1, n // 3)) + [tip or row] * max(1, n // 3), m)
def slab(s, a, b, w, row, rows=None):
    """Angular four-sided-ish block running from a to b, widths given at even steps."""
    a, b = V(*a), V(*b); n = len(w) - 1
    with s.mode("soft"): s.tube([a + (b - a) * k / n for k in range(n + 1)], w, list(rows or [row] * n), 6)
def shroom(s, c, h, r, cap="teal", lean=(0, 0, 0), stem="cream"): c = V(*c); d = unit(Y + V(*lean)); s.rod(c, c + d * h, r * .32, stem, r * .26, 6); s.lathe(c + d * h * .85, [(0, r * .9), (r * .2, r), (r * .6, r * .7), (r * .85, r * .15)], cap, 8, d)
def leafy(s, c, d, L, row="leaf", w=.26, n=Y): s.feather(c, d, L, L * w, row, None, n, L * .06)
def bolt(s, pts, w, row, t=.07):
    n = len(pts) - 1; s.tube(pts, [w * (1 - i / n) * (.8 if i % 2 else 1) + .012 for i in range(n + 1)], row, 4)

# ================================================================ passive animals
def puffsheep(s):
    s.tris = 2200
    with s.bone("Body", (0, 1.7, 0)):
        s.egg((0, 1.95, -.1), (1.2, 1.05, 1.4), "wool", 12)
        with s.mode("soft"):  # curls melt into one fleece
          for a in range(3):
            for k in range(8 - a * 2): t = k * TAU / (8 - a * 2) + a * .4; s.ball((np.cos(t) * (1.12 - a * .32), 1.75 + a * .55, np.sin(t) * (1.3 - a * .4) - .1), .46 - a * .02, "wool", 8)
        with s.mode("soft"): s.ball((0, 2.95, -.1), .55, "wool", 8)
        with s.bone("Head", (0, 2.1, 1.1)):
            s.hull([(1.0, 2.1, .4, .42), (1.4, 2.15, .52, .55), (1.85, 2.05, .46, .46), (2.12, 1.95, .3, .28)], "cream")
            with s.mode("soft"): [s.ball(p, r, "wool", 8) for p, r in (((0, 2.7, 1.35), .4), ((.34, 2.6, 1.3), .32), ((-.34, 2.6, 1.3), .32))]
            for i, side in LR:
                s.eye((i * .34, 2.22, 1.86), (i * .45, 0, 1), .14)
                with s.bone(side + "Ear", (i * .45, 2.35, 1.35)): s.feather((i * .42, 2.36, 1.35), (i, -.3, 0), .62, .19, "cream", "pig", Z)
            s.box((0, 2.0, 2.12), (.2, .12, .1), "pig2", .03); smile(s, (0, 1.82, 2.08), .11)
        with s.bone("Tail", (0, 2.0, -1.35)): s.ball((0, 2.0, -1.6), .34, "wool", 7)
        four(s, (.55, .65), (.55, -.8), .2, "cream", "cream", hoof(s, .22), 1.3)
def cluckle(s):
    s.tris = 900
    with s.bone("Body", (0, .85, 0)):
        s.egg((0, 1.2, 0), (.85, .82, .92), "wool", 10); s.egg((0, .95, .3), (.62, .55, .62), "cream", 8)
        with s.bone("Tail", (0, 1.5, -.7)): [s.feather((0, 1.4, -.7), V(k * .45, 1 - abs(k) * .3, -.9), .85, .2, "wool", "fur", X + Y * .01) for k in (-1, 0, 1)]
        with s.bone("Head", (0, 1.75, .25)):
            s.egg((0, 2.05, .35), (.5, .5, .5), "wool", 10); [s.ball((0, 2.55 - abs(k) * .06, .38 + k * .24), .17 - abs(k) * .03, "red", 7) for k in (1, 0, -1)]; [s.eye((i * .33, 2.12, .72), (i * .7, 0, 1), .11) for i in (1, -1)]
            s.gem((0, 2.02, .74), Z + Y * .02, .4, .14, "bee", 4); [s.ball((i * .3, 1.9, .74), .07, "pig", 6) for i in (1, -1)]
            with s.bone("Beak", (0, 1.95, .76)): s.gem((0, 1.92, .74), Z - Y * .1, .3, .11, "bee", 4); s.ball((0, 1.76, .84), .1, "red", 6)
        for i, side in LR:
            with s.bone(side + "Wing", (i * .76, 1.5, .15)): [s.feather((i * .8, 1.45 - k * .13, .2 - k * .05), V(i * .12, -.35 - k * .15, -1), .95 - k * .15, .22, "wool", "cream", X) for k in range(3)]
            s.limb(side + "Leg", (i * .32, .6, 0), (i * .32, .34, -.04), (i * .32, .1, 0), (.11, .07, .06), "bee", "bee", lambda c: [s.rod(c, V(c[0] + a, .05, c[2] + b), .055, "bee", .03, 5) for a, b in ((0, .32), (.2, .24), (-.2, .24), (0, -.18))])
def mudsnout(s):
    s.tris = 1100
    with s.bone("Body", (0, 1.3, 0)):
        s.hull([(-1.5, 1.45, .6, .6), (-1.2, 1.45, .95, .9), (-.3, 1.4, 1.1, 1.02), (.6, 1.45, 1.02, .95), (1.05, 1.5, .7, .7)], "pig", 12); [s.egg(p, r, "bark", 7) for p, r in (((.75, 1.9, -.6), (.42, .3, .5)), ((-.8, 1.4, .2), (.33, .4, .42)), ((-.4, 2.18, -.3), (.42, .22, .4)))]
        with s.bone("Head", (0, 1.6, .85)):
            s.hull([(.8, 1.65, .6, .6), (1.2, 1.7, .74, .7), (1.7, 1.65, .62, .58), (1.95, 1.58, .42, .38)], "pig", 10); s.lathe((0, 1.5, 1.85), [(0, .36), (.3, .38), (.36, .33)], "pig2", 10, Z); [s.eye((i * .15, 1.52, 2.2), Z, .07, "crust", None, 1.4) for i in (1, -1)]
            for i, side in LR:
                s.eye((i * .42, 1.9, 1.7), (i * .5, .1, 1), .13); s.gem((i * .4, 1.3, 1.8), V(i * .5, 1, .5), .34, .09, "white", 5)
                with s.bone(side + "Ear", (i * .5, 2.2, 1.2)): s.feather((i * .45, 2.15, 1.2), V(i * .9, .55, .2), .7, .26, "pig", "pig2", Z)
            smile(s, (0, 1.2, 1.9), .16)
        s.chain("Tail", [(0, 1.7, -1.4), (.12, 1.85, -1.62), (-.08, 2.0, -1.75), (.1, 2.1, -1.88)], (.1, .09, .07, .03), "pig2", 6)
        four(s, (.6, .65), (.6, -.85), .23, "pig", "pig", hoof(s, .24, "crust"), .95, .06)
def mossycow(s):
    with s.bone("Body", (0, 2.2, 0)):
        s.hull([(-1.9, 2.5, .75, .7), (-1.5, 2.5, 1.12, 1.02), (-.3, 2.4, 1.25, 1.18), (.8, 2.5, 1.2, 1.1), (1.35, 2.65, .85, .85)], "cream", 12); [s.egg(p, r, "bark", 8) for p, r in (((1.0, 2.5, -.7), (.36, .6, .65)), ((-1.05, 2.7, .3), (.36, .5, .6)), ((-.95, 2.1, -1.0), (.36, .45, .45)))]
        s.egg((0, 3.42, -.3), (.95, .34, 1.35), "moss", 10); s.egg((.7, 3.2, .3), (.45, .3, .6), "leaf", 8); [s.gem((x * 1.12, 3.05, z), V(x * .35, -1, 0), .7, .2, "moss", 5) for x, z in ((1, -.1), (-1, -.5), (1, -1.1), (-1, .6))]
        shroom(s, (-.35, 3.6, -.8), .4, .34, "red"); shroom(s, (.05, 3.65, -.35), .3, .22, "red"); [s.ball((x, y, z), .13, "white", 6) for x, y, z in ((.4, 3.72, .3), (.2, 3.76, .6), (-.5, 3.62, .4))]; [s.ball((x, y + .1, z), .07, "bee", 6) for x, y, z in ((.4, 3.74, .3), (.2, 3.78, .6), (-.5, 3.64, .4))]
        s.egg((0, 1.35, -.7), (.42, .32, .45), "pig", 8); [s.rod((i * .16, 1.2, -.7 + k * .16), (i * .17, .98, -.7 + k * .17), .07, "pig2", .05, 6) for i in (1, -1) for k in (1, -1)]
        with s.bone("Neck", (0, 2.9, 1.1)):
            s.hull([(.9, 2.8, .7, .75), (1.5, 3.05, .58, .62), (1.9, 3.2, .5, .52)], "cream")
            with s.bone("Head", (0, 3.2, 1.75)):
                s.hull([(1.6, 3.3, .5, .5), (1.95, 3.35, .62, .6), (2.4, 3.2, .52, .5), (2.65, 3.05, .5, .4)], "cream"); s.hull([(2.5, 3.0, .54, .42), (2.8, 2.98, .56, .42), (2.95, 2.95, .42, .3)], "pig"); s.egg((0, 3.88, 1.95), (.48, .24, .42), "moss", 8)
                [s.eye((i * .22, 3.08, 2.93), Z, .07, "pig2", None) for i in (1, -1)]; s.egg((.4, 3.5, 2.2), (.27, .34, .3), "bark", 7)
                for i, side in LR:
                    s.eye((i * .5, 3.42, 2.46), (i * .6, 0, 1), .16); horn(s, [(i * .4, 3.75, 1.9), (i * .85, 3.95, 1.95), (i * 1.0, 4.35, 2.05)], .16, "pale", "white")
                    with s.bone(side + "Ear", (i * .55, 3.55, 1.85)): s.feather((i * .5, 3.55, 1.85), V(i, -.15, -.1), .78, .22, "bark", "cream", Z)
                with s.bone("Jaw", (0, 2.85, 2.3)): s.hull([(2.2, 2.72, .36, .18), (2.7, 2.66, .42, .16), (2.86, 2.68, .3, .1)], "pig")
        t = s.chain("Tail", [(0, 2.95, -1.8), (0, 2.6, -2.1), (0, 2.1, -2.2), (0, 1.6, -2.2)], (.12, .1, .08, .07), "cream", 6)
        with s.on(t[-1]): s.gem((0, 1.7, -2.2), -Y, .6, .2, "moss", 6)
        four(s, (.72, .95), (.72, -1.3), .29, "cream", "cream", hoof(s, .31, "crust"), 1.7)
def glowsnail(s):
    s.tris = 900
    s.bones["Body"] = ("Root", V(0, .3, 0))
    with s.on("Body"):
        s.chain("Neck", [(0, .35, .9), (0, .7, 1.5), (0, 1.35, 1.85)], (.5, .46, .42), "sky", 10); s.chain("Foot", [(0, .32, -.7), (0, .25, -1.5), (0, .16, -2.2)], (.52, .36, .08), "sky", 10, .75); s.hull([(-1.1, .3, .5, .3), (-.3, .32, .68, .34), (.6, .34, .66, .36), (1.1, .42, .5, .42)], "sky")
        with s.bone("Shell", (0, .7, -.2)):
            n = 15; pr = None
            for q in range(n + 1):  # spiral of shrinking rings
                t = q / n; a = -2.0 + t * TAU * 1.45; R = 1.0 * (1 - t) ** .9; c = V(0, 1.55 + np.sin(a) * R, -.25 - np.cos(a) * R); d = V(0, np.sin(a), -np.cos(a)); r = .72 * (1 - t * .62) + .02; ring = [c + (d * np.cos(p) + X * np.sin(p) * 1.05) * r for p in np.arange(10) * TAU / 10]
                if pr is not None: s.loft([pr, ring], "cap" if q % 3 else "teal")
                pr = ring
            s.ball((0, 1.55, -.25), .55, "teal", 8); s.egg((0, .75, -.1), (.55, .4, .75), "cap", 8)
        with s.on("Neck2"):
            s.egg((0, 1.5, 1.95), (.46, .42, .46), "sky", 10); smile(s, (0, 1.38, 2.4), .13); [s.ball((i * .3, 1.42, 2.27), .08, "pink", 6) for i in (1, -1)]
            for i, side in LR:
                e = s.chain(side + "Stalk", [(i * .2, 1.75, 1.95), (i * .3, 2.15, 2.0), (i * .38, 2.5, 2.08)], (.11, .09, .08), "sky", 7)
                with s.on(e[-1]): s.ball((i * .39, 2.6, 2.1), .22, "white", 8); s.eye((i * .39, 2.6, 2.29), Z, .14)
def cloudray(s):
    H = 3.4
    with s.bone("Body", (0, H, 0)):
        s.hull([(-1.5, H, .3, .14), (-.9, H, .8, .38), (.2, H + .02, 1.1, .5), (1.1, H, .95, .42), (1.55, H, .6, .22)], "sky", 12); s.hull([(-1.0, H - .2, .5, .25), (.2, H - .25, .8, .34), (1.2, H - .18, .6, .26)], "white", 10)
        with s.mode("soft"): [s.ball((x, H + y, z), r, "wool", 8) for x, y, z, r in ((0, .5, -.1, .55), (.5, .38, .2, .4), (-.5, .38, .1, .42), (.2, .4, -.65, .42), (-.3, .38, -.6, .36), (0, .42, .5, .4))]
        smile(s, (0, H - .06, 1.58), .22, r=.045)
        for i, side in LR:
            s.eye((i * .62, H + .12, 1.32), (i * .55, .2, 1), .16); s.ball((i * .5, H - .08, 1.5), .09, "pink", 6); horn(s, [(i * .38, H, 1.4), (i * .5, H - .05, 1.85), (i * .4, H - .05, 2.1)], .14, "sky", "white")
            st = [(.6, 1.15, -1.0, 0, .34), (1.4, .95, -.95, .04, .26), (2.2, .55, -.95, .1, .18), (3.0, 0, -1.0, .2, .11), (3.7, -.7, -1.2, .32, .03)]; J = [(.7, 0), (1.7, .05), (2.7, .15)]; par = s.b; N = []
            for q, (x, y) in enumerate(J): N.append(f"{side}Wing{q + 1}"); s.bones[N[-1]] = (par, V(i * x, H + y, -.1)); par = N[-1]
            with s.blend(*N): s.loft([[V(i * x, H + y + b * t, zb + (zf - zb) * a) for a, b in ((0, 0), (.35, .8), (.7, 1), (1, 0), (.7, -.8), (.35, -.7))] for x, zf, zb, y, t in st], ["sky", "sky", "sky", "white"])
        t = s.chain("Tail", [(0, H, -1.3), (0, H, -2.1), (0, H + .05, -2.9), (0, H + .15, -3.7)], (.17, .12, .09, .05), "sky", 7)
        with s.on(t[-1]): [s.ball((x, H + .15 + y, z), r, "wool", 7) for x, y, z, r in ((0, 0, -3.8, .28), (.2, .05, -3.65, .2), (-.18, .08, -3.7, .2))]
def emberfox(s):
    s.tris = 1400
    with s.bone("Body", (0, 1.4, 0)):
        s.hull([(-1.25, 1.55, .4, .42), (-.8, 1.55, .58, .56), (.2, 1.5, .6, .56), (.85, 1.6, .56, .58), (1.15, 1.75, .38, .42)], "fur"); s.hull([(.3, 1.28, .4, .36), (.95, 1.4, .42, .42), (1.22, 1.6, .28, .34)], "cream")
        with s.bone("Neck", (0, 1.9, .95)):
            s.rod((0, 1.75, .9), (0, 2.35, 1.3), .42, "fur", .38)
            with s.bone("Head", (0, 2.35, 1.25)):
                s.hull([(1.0, 2.5, .46, .44), (1.35, 2.55, .66, .56), (1.75, 2.45, .52, .44), (2.1, 2.3, .26, .22), (2.42, 2.26, .15, .13)], "fur"); s.hull([(1.7, 2.24, .42, .24), (2.1, 2.18, .24, .15), (2.4, 2.18, .13, .1)], "cream"); s.ball((0, 2.33, 2.44), .1, "black", 7)
                for i, side in LR:
                    s.eye((i * .36, 2.58, 1.83), (i * .55, .15, 1), .13); s.gem((i * .55, 2.35, 1.5), V(i, -.45, -.1), .36, .15, "cream", 5)
                    with s.bone(side + "Ear", (i * .4, 2.95, 1.3)): s.gem((i * .38, 2.85, 1.3), V(i * .28, 1, 0), .85, .24, "fur", 4); s.gem((i * .39, 2.88, 1.4), V(i * .28, 1, .02), .62, .16, "fire", 4)
        t = s.chain("Tail", [(0, 1.7, -1.15), (0, 1.75, -1.7), (0, 2.05, -2.3), (0, 2.6, -2.75), (0, 3.2, -2.9)], (.2, .38, .5, .46, .2), ["fur", "fur", "fur", "fire"], 9)
        with s.on(t[-1]): [s.gem((x, 2.85, -2.85 + z), V(x * .8, 1, z - .1), L, .24, r, 5) for x, z, L, r in ((0, 0, 1.15, "volt"), (.26, .05, .9, "fire"), (-.26, .05, .85, "fire"), (0, -.26, .9, "lava"))]
        [s.gem((0, 2.0 - k * .02, .6 - k * .4), V(0, 1, -.7), .45, .14, "fire", 5) for k in range(4)]
        four(s, (.34, .7), (.36, -.85), .17, "fur", "crust", paw(s, .17, "crust"), 1.2, .1)
def bee(s):
    s.tris = 900
    H = 2.6
    with s.bone("Body", (0, H, 0)):
        s.hull([(-.95, H, .3, .3), (-.75, H, .58, .56), (-.42, H, .7, .68), (-.1, H, .74, .72), (.22, H, .7, .68), (.5, H, .5, .5)], ["crust", "bee", "crust", "bee", "bee"], 10, 2.1)
        with s.bone("Stinger", (0, H, -.9)): s.gem((0, H, -.9), -Z, .42, .13, "black", 5)
        with s.bone("Head", (0, H + .05, .45)):
            s.egg((0, H + .08, .75), (.55, .52, .45), "bee", 10); [s.ball((i * .34, H - .06, 1.1), .08, "pig", 6) for i in (1, -1)]; smile(s, (0, H - .1, 1.17), .1)
            for i, side in LR:
                s.eye((i * .27, H + .14, 1.13), (i * .4, 0, 1), .14)
                with s.bone(side + "Antenna", (i * .2, H + .5, .8)): s.rod((i * .2, H + .48, .8), (i * .34, H + .9, 1.0), .04, "crust", m=5); s.ball((i * .35, H + .93, 1.02), .09, "crust", 6)
        for i, side in LR:
            with s.bone(side + "Wing", (i * .3, H + .62, 0)): s.feather((i * .2, H + .6, .05), V(i, .55, -.25), 1.3, .4, "sky", "white", Z + Y * .3, .05)
            with s.bone(side + "BackWing", (i * .3, H + .6, -.35)): s.feather((i * .2, H + .56, -.3), V(i, .4, -.7), .95, .3, "sky", "white", Z + Y * .5, .05)
            for k in range(3):
                with s.bone(f"{side}Leg{k + 1}", (i * .32, H - .55, .3 - k * .3)): s.rod((i * .3, H - .55, .3 - k * .3), (i * .42, H - .95, .34 - k * .34), .06, "crust", .035, 5)

# ================================================================ verdant enemies
def jelly(s, row, hi, eyes, dark):
    for n, p, y in (("Low", "Root", .15), ("Middle", "Low", 1.0), ("Top", "Middle", 1.85)): s.bones[n] = (p, V(0, y, 0))
    with s.blend("Low", "Middle", "Top"):
        s.lathe((0, 0, 0), [(0, 1.5), (.2, 1.85), (.65, 1.95), (1.15, 1.8), (1.65, 1.45), (2.1, .92), (2.35, .35)], row, 12); [s.egg((np.cos(t) * 1.7, .2, np.sin(t) * 1.7), (.5, .22, .5), row, 7) for t in np.arange(6) * TAU / 6 + .5]
    with s.on("Middle"):
        [s.eye((i * .55, 1.22, 1.62), (i * .3, .22, 1), .24, *eyes) for i in (1, -1)]
    with s.on("Low"): s.hull([(1.68, .74, .34, .1), (1.95, .74, .3, .08)], dark, 8)
def slime(s):
    s.tris = 900
    jelly(s, "slime", "slime2", ("black", "white"), "green")
    with s.on("Middle"): [s.egg(p, r, "slime2", 7) for p, r in (((-1.0, 1.5, .95), (.2, .16, .12)), ((-1.28, 1.22, .92), (.1, .08, .08)), ((1.35, 1.0, -.95), (.2, .2, .2)), ((-1.2, .9, -1.2), (.25, .25, .2)))]
    with s.on("Top"):
        with s.bone("Sprout", (0, 2.3, 0)): s.rod((0, 2.2, 0), (0, 2.75, .05), .07, "moss", m=6); [leafy(s, (0, 2.7, .05), V(i, .55, .1), .8, "leaf", .3) for i in (1, -1)]
def magmaslime(s):
    s.tris = 1300
    jelly(s, "lava", "fire", ("volt", None), "volt")
    with s.on("Low"): [s.rock((np.cos(t) * 1.68, .5 + .15 * (k % 2), np.sin(t) * 1.68), (.5, .42, .5), "crust", 7) for k, t in enumerate(np.arange(9) * TAU / 9 + .3) if abs(np.cos(t)) > .35 or np.sin(t) < 0]
    with s.on("Middle"): [s.rock((np.cos(t) * 1.42, 1.42, np.sin(t) * 1.42), (.46, .36, .46), "crust", 7) for t in (0, .75, 2.4, 3.14, 4.0, 4.7, 5.4)]; [s.bar((i * .25, 1.52, 1.62), (i * .85, 1.72, 1.36), .16, .16, "crust") for i in (1, -1)]
    with s.on("Top"):
        s.rock((0, 2.12, 0), (.85, .36, .85), "crust")
        with s.bone("Flame", (0, 2.3, 0)): s.gem((0, 2.3, 0), Y, 1.1, .4, "volt", 6); [s.gem((np.cos(t) * .3, 2.3, np.sin(t) * .3), V(np.cos(t) * .5, 1, np.sin(t) * .5), .75, .26, "fire", 5) for t in np.arange(5) * TAU / 5]
def thornspitter(s):
    with s.bone("Base", (0, 0, 0)):
        s.lathe((0, 0, 0), [(0, .95), (.2, 1.0), (.5, .55), (.7, .4)], "bark", 9); [s.rod((np.cos(t) * .5, .25, np.sin(t) * .5), (np.cos(t) * 1.35, .06, np.sin(t) * 1.35), .16, "bark", .04, 6) for t in np.arange(5) * TAU / 5 + .3]
    for k in range(4):
        t = k * TAU / 4 + .78; d = V(np.cos(t), 0, np.sin(t))
        with s.bone(f"Leaf{k + 1}", d * .4 + Y * .5): s.feather(d * .3 + Y * .5, d + Y * .45, 1.7, .5, "leaf", "moss", Y, .08)
    n = s.chain("Stem", [(0, .5, 0), (0, 1.3, -.35), (0, 2.2, -.4), (0, 3.0, 0), (0, 3.3, .35)], (.36, .32, .28, .27, .3), "green", 8)
    for k, (b, p) in enumerate(zip(n, ((0, .9, -.15), (0, 1.75, -.42), (0, 2.6, -.2)))):
        with s.on(b): [s.gem(V(*p) + d * .2, d + Y * .3, .42, .1, "pale", 5) for d in (V(1, 0, .3), V(-1, 0, .1), V(0, 0, -1))]
    with s.on(n[-1]):
        with s.bone("Head", (0, 3.4, .35)):
            s.egg((0, 3.55, .1), (.72, .72, .62), "cap", 10); s.hull([(.1, 3.85, .85, .5), (.8, 3.95, .9, .5), (1.4, 3.85, .7, .36), (1.75, 3.75, .4, .18)], "cap"); s.hull([(.2, 3.52, .6, .14), (1.4, 3.6, .5, .12)], "pink", 8)
            [s.gem((x, 3.66, z), -Y + Z * .15, .4, .1, "white", 5) for x, z in ((.62, .9), (-.62, .9), (.5, 1.35), (-.5, 1.35), (.2, 1.62), (-.2, 1.62))]; [s.eye((i * .5, 4.28, .95), (i * .6, .8, .7), .19, "volt", "black") for i in (1, -1)]; [s.egg((x, y, z), r, "pink", 7) for x, y, z, r in ((0, 4.4, .6, .2), (.55, 4.2, .3, .17), (-.6, 4.15, .35, .16), (0, 4.28, 1.15, .13))]
            for k in range(7): t = k * TAU / 7 + .2; d = V(np.cos(t), np.sin(t), 0); s.feather(V(0, 3.6, -.12) + d * .5, d - Z * .35, 1.05, .34, "leaf", "lime", Z, .08)
            with s.bone("Jaw", (0, 3.35, .2)): s.hull([(.1, 3.25, .72, .3), (.8, 3.22, .78, .32), (1.35, 3.3, .6, .24), (1.65, 3.38, .34, .12)], "cap"); [s.gem((x, 3.42, z), Y + Z * .1, .32, .09, "white", 5) for x, z in ((.6, .85), (-.6, .85), (.4, 1.4), (-.4, 1.4))]
def mossback(s):
    with s.bone("Body", (0, 1.4, 0)):
        s.rock((0, 1.95, -.1), (1.75, 1.3, 1.85), "stone", 10); s.rock((0, 1.15, 0), (1.4, .6, 1.6), "dstone", 9); [s.rock(p, r, "stone") for p, r in (((.95, 2.5, -.7), (.75, .65, .75)), ((-1.0, 2.4, .3), (.7, .6, .75)), ((-.5, 2.8, -.9), (.65, .5, .6)))]
        s.egg((.1, 3.12, .05), (1.05, .35, 1.1), "moss", 9); s.egg((-.7, 2.95, -.8), (.7, .3, .6), "leaf", 8); [s.gem(p, V(p[0] * .2, -1, 0), .7, .2, "moss", 5) for p in ((1.35, 2.75, .4), (-1.45, 2.65, -.3), (.9, 2.9, .95))]
        shroom(s, (.5, 3.35, -.1), .4, .32, "red"); shroom(s, (.05, 3.4, .35), .28, .2, "red"); [s.gem(p, V(*d), .75, .2, "teal", 5) for p, d in (((1.45, 2.0, -.5), (1, .6, -.2)), ((1.5, 1.75, .0), (1, .1, .2)), ((-1.5, 1.9, -.6), (-1, .5, -.3)))]
        with s.bone("Head", (0, 1.5, 1.4)):
            s.rock((0, 1.5, 2.05), (.72, .62, .75), "dstone", 9); s.box((0, 1.92, 2.3), (1.15, .3, .7), "stone", .1); [s.eye((i * .32, 1.62, 2.72), (i * .25, 0, 1), .14, "volt", None, .8) for i in (1, -1)]
            with s.bone("Jaw", (0, 1.2, 1.9)): s.box((0, 1.05, 2.3), (1.0, .32, .95), "stone", .1); [s.gem((i * .32, 1.15, 2.65), Y, .32, .1, "white", 5) for i in (1, -1)]
        for tag, z in (("Front", 1.0), ("Back", -1.15)):
            for i, side in LR:
                with s.bone(f"{tag}{side}Leg", (i * 1.15, 1.1, z)): slab(s, (i * 1.1, 1.5, z), (i * 1.3, .1, z + .05), (.62, .6, .52, .58), "dstone", ("dstone", "dstone", "stone")); s.box((i * 1.3, .12, z + .1), (1.0, .24, 1.1), "dstone", .06)
        with s.bone("Tail", (0, 1.3, -1.7)): s.rock((0, 1.2, -1.95), (.4, .35, .5), "dstone")

# ================================================================ hollow enemies
def spider(s, row, trim, glow, legw=.17):
    with s.bone("Body", (0, 1.5, 0)):
        s.egg((0, 1.55, .3), (.8, .58, .85), row, 10)
        with s.bone("Abdomen", (0, 1.65, -.35)):
            s.egg((0, 2.0, -1.55), (1.2, 1.05, 1.4), row, 12); s.hull([(-.8, 1.8, .4, .36), (-.2, 1.65, .4, .36)], trim, 8)
            for k, (y, z, r) in enumerate(((2.85, -.8, .3), (3.02, -1.5, .36), (2.85, -2.2, .28))): s.egg((0, y, z), (r, .14, r * 1.1), glow, 7); [s.egg((i * (.55 + .1 * (k == 1)), y - .22, z), (.18, .14, .2), glow, 6) for i in (1, -1)]
            s.gem((0, 1.7, -2.8), -Z - Y * .2, .4, .18, trim, 5)
        with s.bone("Head", (0, 1.5, .95)):
            s.egg((0, 1.5, 1.4), (.58, .48, .52), row, 10); [s.eye((i * x, y, z), (i * x * 1.3, .3, 1), r, glow, None, 1) for i in (1, -1) for x, y, z, r in ((.2, 1.62, 1.86, .13), (.42, 1.72, 1.7, .09), (.15, 1.85, 1.68, .09))]
            for i, side in LR:
                with s.bone(side + "Fang", (i * .2, 1.25, 1.75)): s.ball((i * .2, 1.25, 1.78), .17, trim, 7); s.gem((i * .2, 1.2, 1.84), V(-i * .15, -1, .2), .55, .13, "white", 5)
        for i, side in LR:
            for k, a in enumerate(np.radians([52, 16, -18, -52])):
                d = V(i * np.cos(a), 0, np.sin(a)); h = V(i * .55, 1.55, .3) + d * .15 + Z * (.4 - k * .27) * .6; kn = h + d * 1.35 + Y * 1.25; f = h + d * 2.9; f[1] = .02
                mid = kn + (f - kn) * .6; s.limb(f"{side}Leg{k + 1}", h, kn, mid, (legw * 1.15, legw * 1.05, legw * .7), row, row)
                with s.on(f"{side}Leg{k + 1}Lower"): s.gem(mid - (f - kn) * .04, f - kn, np.linalg.norm(f - kn) * .44, legw * .85, trim, 6); s.gem(kn - Y * .04, Y + d * .35, legw * 3, legw * 1.05, glow, 6)
def crawler(s): spider(s, "ash", "cap", "teal")
def sporeshroom(s):
    with s.bone("Body", (0, .8, 0)):
        s.hull([(.55, 0, .75, .7), (.85, 0, .95, .9), (1.6, .02, .88, .84), (2.3, 0, .68, .66)], "cream", 10, 2.2, ax="y"); [s.eye((i * .34, 1.6, .84), (i * .3, .1, 1), .17, "black", "teal") for i in (1, -1)]; s.egg((0, 1.2, .88), (.2, .14, .12), "crust", 8); [s.bar((i * .15, 1.84, .84), (i * .56, 1.96, .7), .1, .09, "pale") for i in (1, -1)]
        with s.bone("Cap", (0, 2.2, 0)):
            s.lathe((0, 2.1, 0), [(0, 1.2), (.1, 1.75), (.35, 1.9), (.8, 1.6), (1.25, 1.0), (1.5, .3)], ["pale", "cap", "cap", "cap", "cap"], 12)
            for y, R, n, r in ((2.62, 1.76, 7, .27), (3.12, 1.25, 5, .23)):
                for t in np.arange(n) * TAU / n + y: d = V(np.cos(t), 0, np.sin(t)); s.lathe(d * R * .96 + Y * y, [(-.05, r * 1.15), (.08, r), (.16, r * .6)], "teal", 7, d + Y * (.35 if y < 3 else .9))
            s.lathe((0, 3.5, 0), [(0, .42), (.2, .36), (.24, .24)], "pale", 8); s.lathe((0, 3.52, 0), [(0, .22), (.24, .2)], "teal", 7)
        for i, side in LR:
            s.limb(side + "Arm", (i * .85, 1.45, .05), (i * 1.25, 1.1, .1), (i * 1.4, .78, .35), (.2, .19, .2), "cream", None, lambda c: s.ball(c - Y * .08, .27, "pale", 7))
            with s.bone(side + "Leg", (i * .42, .7, 0)): s.rod((i * .42, .75, 0), (i * .45, .25, 0), .3, "cream", .3); s.egg((i * .46, .2, .12), (.36, .2, .48), "pale", 8)
def golem(s):
    s.tris = 1300
    with s.bone("Hips", (0, 1.9, 0)):
        s.rock((0, 1.95, 0), (.85, .5, .65), "dstone")
        with s.bone("Torso", (0, 2.2, 0)):
            s.hull([(2.0, 0, .78, .6), (2.5, 0, .95, .72), (3.1, .02, 1.4, .95), (3.9, 0, 1.75, 1.0), (4.4, -.05, 1.3, .8), (4.6, -.05, .7, .5)], ["dstone", "stone", "stone", "stone", "stone"], 8, 4, ax="y"); s.gem((0, 3.3, .85), Z, .35, .3, "teal", 6); [s.bar((i * .25, 3.35 + j * .22, .98), (i * .8, 3.5 + j * .5, .82), .09, .09, "teal") for i in (1, -1) for j in (1, -1)]
            for x, y, L, r, d in ((0, 3.9, 2.0, .42, (0, 1, -.8)), (.6, 3.7, 1.5, .33, (.5, 1, -.8)), (-.6, 3.7, 1.6, .33, (-.5, 1, -.8)), (.35, 3.1, 1.2, .3, (.4, .5, -1)), (-.4, 3.0, 1.1, .28, (-.4, .4, -1)), (0, 2.75, .9, .25, (0, .1, -1))): s.gem((x, y, -.65), V(*d), L, r, "teal" if x >= 0 else "cyan", 6)
            with s.bone("Head", (0, 4.2, .25)): s.hull([(4.0, .3, .5, .5), (4.5, .4, .62, .6), (4.95, .3, .48, .46)], "stone", 8, 4, ax="y"); s.box((0, 4.72, .72), (1.1, .26, .5), "dstone", .08); [s.eye((i * .25, 4.48, .98), Z, .12, "teal", None, .7) for i in (1, -1)]; s.box((0, 4.15, .62), (.75, .28, .6), "dstone", .08)
            for i, side in LR:
                a, b, c = V(i * 1.6, 3.9, 0), V(i * 2.05, 2.75, .05), V(i * 2.1, 1.6, .3)
                with s.bone(side + "Arm", a):
                    slab(s, a + V(-i * .15, .45, 0), b + V(0, .12, 0), (.62, .72, .5, .4), "stone"); s.gem(a + Y * .4, V(i * .6, 1, -.2), .8, .22, "teal", 5); s.rod(a + (b - a) * .6, b, .36, "dstone", .36, 6)
                    with s.bone(side + "ArmLower", b):
                        slab(s, b + Y * .2, c - Y * .35, (.38, .5, .66, .74), "stone", ("dstone", "stone", "stone")); s.box(c + V(0, -.42, .02), (1.2, .62, 1.0), "stone", .12); [s.box(c + V(k * .4, -.6, .42), (.36, .56, .5), "dstone", .1) for k in (-1, 0, 1)]; s.box(c + V(-i * .62, -.3, .3), (.34, .5, .42), "dstone", .1)
    for_legs(s, "Hips", .62, 1.7, .42, "dstone", "stone", 1.25)
def for_legs(s, hips, x, y, r, row, row2, foot=1.2, z=0, toe=None):
    with s.on(hips):
        for i, side in LR: s.limb(side + "Leg", (i * x, y, z), (i * (x + .08), y * .52, z + .12), (i * (x + .1), .35 * r / .42, z), (r, r * .9, r * .85), row, row2, lambda c: (s.box((c[0], r * .4, c[2] + r * .4), (r * 2.2 * foot, r * .8, r * 3 * foot), row2, r * .2), toe and [s.gem((c[0] + k * r * .7, r * .3, c[2] + r * 1.7), Z - Y * .1, r * 1.0, r * .3, toe, 5) for k in (-1, 0, 1)]))

# ================================================================ tempest enemies
def sparkwisp(s):
    H = 2.8
    with s.bone("Body", (0, H, 0)):
        s.ball((0, H, 0), .92, "cyan", 10); [s.eye((i * .32, H + .12, .8), (i * .3, .1, 1), .2, "black", "white", 1.3) for i in (1, -1)]; s.egg((0, H - .3, .84), (.16, .12, .08), "black", 7); s.lathe((0, H + .55, 0), [(0, .85), (.12, .95), (.3, .72), (.42, .5)], "storm", 9)
        with s.bone("Crest", (0, H + .9, 0)): [bolt(s, [(x * .3, H + .85, z), (x * .75, H + 1.25, z), (x * .6, H + 1.4, z), (x * 1.05, H + 1.95 + .3 * (x == 0), z)], .2, "volt") for x, z in ((1, 0), (-1, 0), (0, .1))]
        for i, side in LR:
            with s.bone(side + "Arm", (i * .8, H, 0)):
                bolt(s, [(i * .75, H, 0), (i * 1.25, H + .25, .1), (i * 1.2, H - .05, .15)], .19, "volt")
                with s.bone(side + "ArmLower", (i * 1.2, H - .05, .15)): bolt(s, [(i * 1.2, H - .05, .15), (i * 1.7, H + .1, .3), (i * 1.62, H - .15, .38), (i * 2.05, H - .1, .55)], .16, "volt")
        n = s.chain("Tail", [(0, H - .5, 0), (0, H - 1.15, -.1), (0, H - 1.7, -.35), (0, H - 2.2, -.25), (0, H - 2.6, .05)], (.78, .56, .38, .2, .02), ["cyan", "sky", "cyan", "white"], 9)
def harpy(s):
    with s.bone("Hips", (0, 2.1, 0)):
        s.egg((0, 2.1, 0), (.55, .5, .5), "storm")
        with s.bone("Tail", (0, 2.0, -.35)): [s.feather((0, 2.0, -.3), V(k * .4, -.55, -1), 1.6, .26, "storm", "volt", Y + Z * .4) for k in (-1, 0, 1)]
        with s.bone("Torso", (0, 2.4, 0)):
            s.hull([(2.2, 0, .5, .45), (2.8, .05, .74, .62), (3.3, .05, .72, .55), (3.6, .05, .45, .4)], "sky", 10, 2.2, ax="y"); [s.feather((x, y, .55 - abs(x) * .3), V(0, -1, .3), .5, .2, "white", None, Z) for x, y in ((0, 3.45), (.32, 3.3), (-.32, 3.3), (.16, 3.0), (-.16, 3.0), (.42, 2.95), (-.42, 2.95))]
            with s.bone("Head", (0, 3.65, .1)):
                s.egg((0, 4.05, .15), (.58, .55, .55), "sky", 10); s.egg((0, 4.0, .5), (.46, .4, .3), "white", 9); [s.eye((i * .22, 4.1, .8), (i * .25, 0, 1), .15, "volt", "black") for i in (1, -1)]; [s.bar((i * .06, 4.2, .84), (i * .5, 4.42, .62), .12, .12, "storm") for i in (1, -1)]; s.gem((0, 3.98, .72), Z - Y * .35, .5, .16, "bee", 4)
                with s.bone("Beak", (0, 3.85, .7)): s.gem((0, 3.83, .68), Z - Y * .55, .3, .11, "bee", 4)
                with s.bone("Crest", (0, 4.5, 0)): [s.feather((k * .15, 4.45, 0), V(k * .45, 1, -.75), 1.0 - abs(k) * .12, .19, "storm", "volt", Z) for k in (-2, -1, 0, 1, 2)]
            for i, side in LR:  # wings are spread in the rest pose
                a, b, c = V(i * .65, 3.4, 0), V(i * 1.9, 3.65, -.1), V(i * 3.2, 3.5, -.2)
                with s.bone(side + "Wing", a):
                    s.ball(a, .27, "storm", 7); s.rod(a, b, .22, "storm", .18); [s.feather(a + (b - a) * q + Y * .02 * k, V(i * .12, -.5, -1), 1.5, .32, "sky", "white", Y - Z * .5) for k, q in enumerate((.1, .4, .7, .98))]
                    with s.bone(side + "WingLower", b):
                        s.ball(b, .19, "storm", 7); s.rod(b, c, .18, "storm", .1); [s.feather(b + (c - b) * q + Y * .02 * k, V(i * (.2 + q * .8), -.45, -1), 1.7 + q * .3, .33, "storm", "volt", Y - Z * .45) for k, q in enumerate((.12, .4, .68, .95))]; s.gem(c, V(i, -.1, .3), .5, .11, "bee", 5)
        for i, side in LR: s.limb(side + "Leg", (i * .33, 1.9, 0), (i * .36, 1.15, .2), (i * .36, .22, 0), (.3, .15, .11), "storm", "bee", lambda c: (s.claws(c, .75, .13, "bee"), s.gem(c, -Z - Y * .2, .45, .12, "bee", 5)))
def curl(s, i, c, R, r, row, tip, turns=1.15):
    """Ram horn curling round the side of the head, moving outward."""
    c = V(*c); P = [c + V(i * (.12 + t * .55), np.sin(1.9 + t * TAU * turns) * R * (1 - t * .35), np.cos(1.9 + t * TAU * turns) * R * (1 - t * .35)) for t in np.linspace(0, 1, 11)]; horn(s, P, r, row, tip, 7)
def thunderram(s):
    with s.bone("Body", (0, 2.1, 0)):
        s.hull([(-1.8, 2.4, .7, .7), (-1.3, 2.4, 1.05, 1.0), (0, 2.4, 1.2, 1.15), (.9, 2.6, 1.2, 1.2), (1.4, 2.7, .85, .9)], "storm", 12)
        for a, (ang, L, w) in enumerate(((-12, .95, .42), (22, .95, .44), (54, .95, .44))):  # overlapping locks of storm wool, hanging close to the body
            for k in range(6):
                for i in (1, -1):
                    t = np.radians(ang); z = 1.3 - k * .53 + (a % 2) * .22; g = 1.0 if -1.2 < z < 1.2 else .93; o = V(i * np.cos(t), np.sin(t), 0)
                    s.feather(V(0, 2.5, z) + o * 1.13 * g, V(i * (.12 + .75 * np.sin(t)), -1 + .35 * np.sin(t), -.3), L, w, "storm" if a % 2 else "dsteel", "steel", o + V(i * .2, 0, 0), .26)
        for k in range(6): s.feather((0, 3.6 - (k == 5) * .15, 1.15 - k * .5), V(0, -.12, -1), .8, .5, "storm", "steel", Y, .3)
        [bolt(s, [(x, 3.5, z), (x * 1.3, 3.95, z - .15), (x * .9, 4.05, z - .2), (x * 1.6, 4.65, z - .45)], .17, "volt") for x, z in ((.3, .6), (-.3, .1), (.3, -.5), (-.25, -1.0))]
        with s.bone("Neck", (0, 2.9, 1.0)):
            s.hull([(.8, 2.85, .8, .85), (1.5, 3.1, .7, .75), (1.9, 3.2, .55, .58)], "dsteel")
            with s.bone("Head", (0, 3.2, 1.7)):
                s.hull([(1.6, 3.3, .52, .55), (2.05, 3.35, .6, .6), (2.6, 3.05, .45, .45), (2.95, 2.85, .32, .3)], "steel"); s.box((0, 3.72, 2.15), (.75, .4, .75), "dsteel", .12); [s.eye((i * .42, 3.35, 2.45), (i * .7, .1, 1), .15, "volt", None, .8) for i in (1, -1)]; [s.bar((i * .2, 3.52, 2.55), (i * .55, 3.6, 2.35), .13, .13, "black") for i in (1, -1)]; [s.eye((i * .13, 2.9, 3.0), Z, .06, "black", None) for i in (1, -1)]
                [curl(s, i, (i * .32, 2.98, 2.12), .8, .3, "brass", "volt") for i in (1, -1)]
                with s.bone("Jaw", (0, 2.8, 2.2)): s.hull([(2.1, 2.72, .35, .2), (2.6, 2.6, .32, .17), (2.85, 2.6, .22, .12)], "steel")
        with s.bone("Tail", (0, 2.7, -1.7)): s.gem((0, 2.7, -1.7), V(0, -.3, -1), .7, .28, "volt", 6)
        four(s, (.68, .9), (.68, -1.25), .27, "dsteel", "steel", hoof(s, .3, "brass"), 1.7)

# ================================================================ ember enemies
def batwing(s, i, side, a, L, row, bone):
    a = V(*a); e = a + V(i * .55, .75, -.25) * L; T = [a + V(i * x, y, -.35) * L for x, y in ((1.75, .75), (1.5, -.15), (.75, -.55))]
    with s.bone(side + "Wing", a):
        s.rod(a, e, .1 * L, bone, .07 * L, 6); s.plate([a, e, (e + T[2]) / 2 * 1 + V(0, .05, 0), T[2]], Z, .06, row)
        with s.bone(side + "WingLower", e):
            s.ball(e, .1 * L, bone, 6); [s.rod(e, t, .065 * L, bone, .02, 5) for t in T]; s.gem(e, V(i * .2, 1, 0), .35 * L, .08 * L, bone, 5)
            for p, q in zip(T, T[1:]): s.plate([e, p, (p + q) / 2 * .8 + e * .2, q], Z, .06, row)
def ashimp(s):
    with s.bone("Hips", (0, 1.1, 0)):
        s.egg((0, 1.1, 0), (.48, .4, .42), "ash")
        with s.bone("Torso", (0, 1.3, 0)):
            s.hull([(1.1, 0, .42, .38), (1.5, .02, .6, .5), (1.95, 0, .55, .44), (2.15, 0, .3, .3)], "ash", 10, 2.2, ax="y"); s.egg((0, 1.45, .3), (.38, .42, .25), "crust", 8); [s.bar((x, y, .54), (-x * .4, y - .16, .55), .06, .06, "lava") for x, y in ((.22, 1.65), (-.18, 1.42))]
            with s.bone("Head", (0, 2.1, .05)):
                s.egg((0, 2.65, .15), (.82, .66, .68), "ash", 10); [s.eye((i * .33, 2.68, .77), (i * .3, .1, 1), .2, "volt", "black", 1) for i in (1, -1)]; [s.bar((i * .1, 2.82, .86), (i * .62, 3.05, .66), .13, .12, "crust") for i in (1, -1)]; s.hull([(.7, 2.33, .34, .1), (.83, 2.33, .3, .08)], "lava", 8); [s.gem((x, 2.4, .8), -Y, .17, .06, "white", 4) for x in (-.2, .2)]
                for i, side in LR:
                    horn(s, [(i * .45, 3.1, .15), (i * .85, 3.4, .1), (i * .85, 3.85, .25)], .17, "crust", "lava")
                    with s.bone(side + "Ear", (i * .7, 2.65, 0)): s.feather((i * .7, 2.65, 0), V(i, .35, -.25), .85, .22, "ash", "crust", Z)
                with s.bone("Flame", (0, 3.15, 0)): [s.gem((x, 3.1, z), V(x * .6, 1, z - .2), L, .2, r, 5) for x, z, L, r in ((0, 0, .95, "volt"), (.22, .05, .65, "fire"), (-.22, .05, .65, "fire"), (0, -.25, .75, "lava"))]
            for i, side in LR: s.limb(side + "Arm", (i * .55, 1.85, 0), (i * .95, 1.45, .1), (i * 1.05, 1.05, .4), (.16, .13, .13), "ash", None, fist(s, .19, "crust", "lava")); batwing(s, i, side, (i * .25, 1.8, -.35), 1.0, "crust", "ash")
        t = s.chain("Tail", [(0, 1.05, -.35), (0, .75, -.8), (0, .85, -1.3), (0, 1.35, -1.6)], (.14, .11, .09, .06), "ash", 6)
        with s.on(t[-1]): s.gem((0, 1.25, -1.55), V(0, 1, -.35), .55, .2, "lava", 4)
    for_legs(s, "Hips", .3, .95, .17, "ash", "crust", 1.1)
def knight(s):
    with s.bone("Hips", (0, 2.5, 0)):
        s.box((0, 2.5, 0), (1.3, .6, .85), "crust", .12); [s.plate([(i * .1, 2.6, .5), (i * .72, 2.6, .46), (i * .66, 1.9, .56), (i * .3, 1.6, .6), (i * .1, 1.8, .58)], Z, .14, "obsid") for i in (1, -1)]; s.box((0, 2.68, 0), (1.45, .22, 1.0), "dsteel", .05); s.gem((0, 2.68, .48), Z, .2, .16, "lava", 6)
        with s.bone("Torso", (0, 2.8, 0)):
            s.hull([(2.7, 0, .62, .42), (3.3, .02, .95, .6), (4.0, 0, 1.12, .66), (4.4, 0, .75, .5)], "obsid", 8, 3, ax="y"); [s.bar((x0, y0, .68), (x1, y1, .68), .08, .08, "lava") for x0, y0, x1, y1 in ((0, 3.9, -.3, 3.55), (-.3, 3.55, -.1, 3.3), (-.1, 3.3, -.3, 3.0), (0, 3.9, .4, 3.7), (-.3, 3.55, -.65, 3.65))]
            [s.gem((x, 4.2, -.4), V(x * .5, 1, -.8), .8, .2, "obsid", 5) for x in (-.4, 0, .4)]
            with s.bone("Head", (0, 4.45, 0)):
                s.box((0, 4.98, 0), (.95, 1.05, 1.0), "obsid", .16, .85); s.box((0, 4.95, .5), (.74, .13, .12), "lava", .02); s.box((0, 4.72, .52), (.1, .4, .1), "dsteel", .02); s.box((0, 4.52, .3), (.8, .24, .55), "dsteel", .06); [horn(s, [(i * .42, 5.2, 0), (i * .8, 5.45, .05), (i * .85, 5.95, .15)], .15, "dsteel", "lava") for i in (1, -1)]; [s.gem((0, 5.4, .3 - k * .3), V(0, 1, -.4), .5, .13, "lava", 5) for k in range(3)]
            for i, side in LR:
                def hand(c, i=i): s.box(c - Y * .1, (.46, .46, .48), "obsid", .08)
                s.limb(side + "Arm", (i * 1.2, 4.0, 0), (i * 1.5, 3.1, 0), (i * 1.5, 2.45, .5), (.27, .24, .22), "crust", "crust", hand)
                with s.on(side + "Arm"): s.rock((i * 1.3, 4.15, 0), (.56, .44, .56), "obsid"); s.gem((i * 1.45, 4.35, 0), V(i * .7, 1, 0), .65, .2, "obsid", 5)
                with s.on(side + "ArmLower"): s.box((i * 1.5, 2.78, .25), (.62, .62, .6), "obsid", .1, rx=-38)
            with s.on("RightArmEnd"), s.piece("Sword"), s.at(-1.5, 2.35, .5, rx=62):
                s.rod((0, -.5, 0), (0, .5, 0), .1, "dwood"); s.gem((0, -.45, 0), -Y, .35, .16, "lava", 5); s.box((0, .55, 0), (1.0, .18, .3), "dsteel", .05)
                s.loft([[V(x * w, .6 + q * 2.9, z * t) for x, z in ((-1, 0), (0, 1), (1, 0), (0, -1))] for q, w, t in ((0, .24, .1), (.3, .32, .11), (.35, .22, .1), (.75, .3, .09), (.8, .2, .08), (1, .02, .02))], "obsid"); s.loft([[V(x * .07, .7 + q * 2.2, z * .13) for x, z in ((-1, 0), (0, 1), (1, 0), (0, -1))] for q in (0, 1)], "lava")
            with s.on("LeftArmEnd"), s.piece("Shield"), s.at(1.62, 2.6, .85, ry=12):
                for k, (g, z, r) in enumerate(((1, 0, "dsteel"), (.88, .09, "obsid"))): s.plate([(x * g, y * g, z) for x, y in ((-.85, 1.2), (0, 1.45), (.85, 1.2), (.85, -.3), (0, -1.55), (-.85, -.3))], Z, .18, r)
                s.gem((0, .15, .15), Z, .32, .3, "lava", 6); [s.bar((0, .15, .2), (x, y, .2), .09, .09, "lava") for x, y in ((.55, .85), (-.55, .85), (.5, -.4), (-.5, -.4), (0, -1.1))]; s.box((0, 0, -.2), (.3, .5, .3), "dwood", .05)
    for_legs(s, "Hips", .42, 2.25, .3, "crust", "obsid", 1.05)
    for side, i in (("Left", 1), ("Right", -1)):
        with s.on(side + "LegLower"): s.gem((i * .48, 1.2, .3), Z + Y * .5, .42, .2, "dsteel", 5); s.box((i * .5, .7, .08), (.68, .75, .68), "obsid", .1)

# ================================================================ rift enemies
def riftling(s):
    with s.bone("Hips", (0, 1.75, -.35)):
        s.egg((0, 1.75, -.35), (.5, .42, .45), "skin")
        with s.bone("Torso", (0, 1.95, -.3)):
            s.chain("Spine", [(0, 1.8, -.4), (0, 2.5, -.3), (0, 3.0, .2)], (.45, .66, .5), "skin", 9)
            with s.on("Spine2"):
                [s.gem((0, 2.3 + k * .32, -.82 + k * .3), V(0, 1 - k * .1, -1), .75 - k * .08, .19, "purple", 5) for k in range(3)]; s.gem((0, 2.65, .38), Z - Y * .2, .24, .22, "pink", 6)
                with s.bone("Head", (0, 3.05, .35)):
                    s.hull([(.2, 3.15, .42, .42), (.6, 3.25, .58, .5), (1.05, 3.15, .5, .42), (1.4, 3.02, .28, .24)], "void"); s.loft([[V(x, 3.24 + y, z) for x, y in ((0, .34 * k), (.09 * k, 0), (0, -.34 * k), (-.09 * k, 0))] for z, k in ((1.1, 1), (1.42, .75))], "pink"); [s.eye((i * .36, 3.32, 1.05), (i * .7, .1, 1), .12, "purple", None, 1.4) for i in (1, -1)]
                    for i, side in LR:
                        with s.bone(side + "Ear", (i * .4, 3.55, .45)): s.gem((i * .38, 3.5, .45), V(i * .55, .8, -.9), 1.15, .2, "void", 5); s.gem((i * .42, 3.55, .5), V(i * .55, .8, -.85), .75, .13, "pink", 5)
                    with s.bone("Jaw", (0, 2.9, .5)): s.hull([(.5, 2.8, .34, .14), (1.0, 2.76, .32, .13), (1.3, 2.78, .18, .08)], "void"); [s.gem((x, 2.85, 1.15 - abs(x) * .5), Y, .2, .06, "white", 4) for x in (-.18, 0, .18)]
                for i, side in LR: s.limb(side + "Arm", (i * .62, 2.85, .1), (i * 1.2, 1.9, .3), (i * 1.15, .85, .75), (.19, .15, .15), "skin", "void", lambda c: [s.gem(c + X * k * .12, V(k * .22, -1, .35), .85, .1, "purple", 5) for k in (-1, 0, 1)])
        s.chain("Tail", [(0, 1.7, -.7), (0, 1.35, -1.3), (0, 1.4, -1.95), (0, 1.85, -2.4)], (.2, .14, .1, .02), ["skin", "void", "purple"], 6)
        for i, side in LR:
            a, b, c, d = V(i * .38, 1.65, -.35), V(i * .55, 1.15, .2), V(i * .55, .6, -.5), V(i * .55, .1, -.2)
            with s.bone(side + "Leg", a):
                s.ball(a, .26, "skin", 7); s.rod(a, b, .24, "skin", .17)
                with s.bone(side + "LegLower", b):
                    s.ball(b, .18, "void", 7); s.rod(b, c, .16, "void", .12)
                    with s.bone(side + "LegEnd", c): s.ball(c, .13, "void", 7); s.rod(c, d, .12, "void", .1); s.claws(d, .55, .1, "purple", 3, .6, drop=-.1)
def voideye(s):
    H = 4.0
    with s.bone("Body", (0, H, 0)):
        s.ball((0, H, 0), 1.35, "white", 12); s.lathe((0, H, 0), [(-1.42, .25), (-1.2, .95), (-.6, 1.42), (0, 1.52), (.35, 1.5), (.55, 1.38)], "void", 12, Z)
        for t in np.arange(9) * TAU / 9: d = V(np.cos(t), np.sin(t), 0); s.gem(d * 1.3 + V(0, H, .1), d + Z * .25, .7 if int(t * 9 / TAU + .5) % 2 else 1.05, .2, "purple", 5)
        with s.bone("Pupil", (0, H, 0)): s.lathe((0, H, 0), [(1.1, .8), (1.3, .68), (1.42, .45)], "purple", 12, Z); s.lathe((0, H, 0), [(1.38, .44), (1.47, .34)], "pink", 10, Z); s.loft([[V(x * .11, H + y * .4, z) for x, y in ((0, 1), (1, 0), (0, -1), (-1, 0))] for z in (1.4, 1.54)], "black"); s.ball((-.25, H + .3, 1.36), .1, "white", 6)
        for q, nm in ((1, "UpperLid"), (-1, "LowerLid")):
            with s.bone(nm, (0, H, 0)): s.loft([[V(np.cos(t) * 1.47 * np.cos(e), H + q * np.sin(e) * 1.47, np.sin(t) * 1.47 * np.cos(e)) * k + V(0, H * (1 - k), 0) for t, k in [(t, 1) for t in np.linspace(.25, np.pi - .25, 9)] + [(t, .93) for t in np.linspace(np.pi - .25, .25, 9)]] for e in (.62, .85, 1.1, 1.35)], "skin")
        for k in range(6):
            t = k * TAU / 6 + .52; d = V(np.cos(t), 0, np.sin(t)); n = s.chain(f"Tentacle{'ABCDEF'[k]}", [Y * (H - 1.05) + d * .6, Y * (H - 1.8) + d * .95, Y * (H - 2.6) + d * .85, Y * (H - 3.3) + d * 1.15], (.27, .2, .14, .03), ["void", "skin", "purple"], 7)
def mimic(s):
    with s.bone("Body", (0, .9, 0)):
        for i in (1, -1): s.box((i * 1.42, 1.5, 0), (.2, 1.5, 2.0), "wood", .04); s.box((0, 1.5, i * .92), (2.8, 1.5, .2), "wood", .04)
        s.box((0, .85, 0), (2.9, .24, 2.0), "dwood", .04); [s.box((x, y, z), (.34, 1.56, .34), "brass", .05) for x in (-1.4, 1.4) for z in (-.9, .9) for y in (1.5,)]; [s.box((0, y, z), (2.7, .14, .1), "dwood", .02) for y in (1.25, 1.75) for z in (1.03, -1.03)]; s.box((0, 2.2, 1.0), (2.9, .14, .16), "brass", .03); s.box((0, 1.75, 0), (2.7, .2, 1.7), "void", 0)
        [s.gem((x, 1.95, .8), Y + Z * .05, .5 - .1 * (k % 2), .15, "white", 5) for k, x in enumerate(np.linspace(-1.1, 1.1, 7))]; [s.gem((i * 1.2, 1.9, z), Y, .42, .13, "white", 5) for i in (1, -1) for z in (.3, -.2)]
        with s.bone("Lid", (0, 2.25, -.95)):
            A = np.linspace(0, np.pi, 8); s.loft([[V(x, 2.28 + np.sin(a) * .85, np.cos(a) * 1.0) for a in A] for x in (-1.48, 1.48)], "wood"); [s.loft([[V(x + dx, 2.26 + np.sin(a) * .93, np.cos(a) * 1.07) for a in A] for dx in (-.17, .17)], "brass") for x in (-1.33, 0, 1.33)]
            s.box((0, 2.35, 1.05), (.55, .6, .22), "brass", .06); s.loft([[V(x, 2.4 + y, z) for x, y in ((0, .16), (.1, 0), (0, -.2), (-.1, 0))] for z in (1.1, 1.2)], "purple"); [s.gem((x, 2.33, .78), -Y + Z * .05, .5, .14, "white", 5) for x in np.linspace(-.95, .95, 6)]
            [s.eye((i * .7, 2.36, .45), (i * .1, -1, .35), .3, "pink", None, 1) for i in (1, -1)]
        t = s.chain("Tongue", [(0, 1.8, -.3), (0, 1.88, .2), (0, 1.9, .55), (0, 1.88, .8)], (.42, .42, .38, .25), "pink", 8, .3)
        for i, side in LR:
            for tag, z in (("Front", .7), ("Back", -.7)):
                a, b, c = V(i * 1.2, .85, z), V(i * 1.75, 1.0, z * 1.35), V(i * 1.95, .05, z * 1.6)
                with s.bone(f"{tag}{side}Leg", a):
                    s.rod(a, b, .17, "void", .14, 6)
                    with s.bone(f"{tag}{side}LegLower", b): s.gem(b - Y * .1, V(i * .3, 1, 0), .42, .17, "purple", 6); s.gem(b, c - b, np.linalg.norm(c - b), .15, "void", 6)

# ================================================================ bosses
def mosshorn(s):
    s.tris = 2200
    with s.scaled(2.6):
        with s.bone("Body", (0, 2.7, 0)):
            s.hull([(-1.9, 3.0, .55, .6), (-1.5, 3.0, .85, .85), (-.4, 2.9, .92, .9), (.7, 3.05, 1.0, 1.05), (1.35, 3.25, .72, .8)], "bark", 12)
            for k in range(7): t = np.radians(-50 + k * 47); [s.bar((np.cos(t) * .9, 2.98 + np.sin(t) * .9, z), (np.cos(t + .15) * .95, 3.0 + np.sin(t + .15) * .95, z + .9), .28, .16, "dwood" if (k + j) % 2 else "wood") for j, z in enumerate((-1.35, -.4))]
            s.egg((0, 3.85, -.2), (.75, .28, 1.35), "moss", 10); s.egg((0, 3.95, .9), (.7, .42, .65), "leaf", 9); [s.gem((i * .75, 3.6, z), V(i * .3, -1, 0), .85, .2, "moss", 5) for i in (1, -1) for z in (-.9, -.2, .5)]; [shroom(s, *a) for a in (((.3, 4.05, -.6), .28, .24, "red"), ((-.25, 4.08, -.35), .35, .3, "red"), ((-.35, 4.0, -.95), .22, .18, "red"))]
            [s.gem((x, 3.95, z), V(x, 1, -.2), .5, .11, "leaf", 5) for x, z in ((.3, .2), (-.3, .3), (.4, .7), (-.45, .8))]; s.gem((0, 3.0, 1.35), Z, .3, .26, "lime", 6)
            with s.bone("Neck", (0, 3.5, 1.0)):
                s.chain("NeckBend", [(0, 3.35, .85), (0, 4.05, 1.5), (0, 4.75, 1.85)], (.72, .52, .42), "bark", 10)
                with s.on("NeckBend1"): [s.feather((i * .3 * (k % 2), 4.2 - k * .22, 1.6 - k * .08), V(i * .3, -1, .35), .85, .24, "moss" if k % 2 else "leaf", None, Z) for k in range(4) for i in ((1, -1) if k % 2 else (1,))]
                with s.on("NeckBend2"), s.bone("Head", (0, 4.8, 1.85)):
                    s.hull([(1.6, 4.95, .42, .42), (2.0, 5.0, .5, .46), (2.5, 4.8, .36, .34), (3.0, 4.6, .26, .24), (3.2, 4.55, .18, .16)], "wood"); s.egg((0, 5.38, 1.9), (.4, .16, .4), "moss", 8); s.box((0, 4.72, 3.18), (.3, .2, .16), "crust", .05); [s.eye((i * .37, 4.98, 2.42), (i * .9, .15, .8), .11, "lime", None, .9) for i in (1, -1)]; [s.bar((i * .22, 5.2, 2.5), (i * .47, 5.2, 2.2), .1, .1, "dwood") for i in (1, -1)]
                    with s.bone("Jaw", (0, 4.6, 2.2)): s.hull([(2.1, 4.5, .28, .14), (2.7, 4.35, .24, .12), (3.05, 4.32, .16, .08)], "wood"); s.gem((0, 4.3, 2.8), -Y - Z * .2, .6, .16, "moss", 5)
                    for i, side in LR:
                        with s.bone(side + "Ear", (i * .4, 5.1, 1.75)): leafy(s, (i * .38, 5.1, 1.75), V(i, .1, -.4), .75, "leaf", .28, Z)
                        with s.bone(side + "Antler", (i * .25, 5.35, 1.8)):
                            M = [(i * .22, 5.3, 1.8), (i * .7, 5.85, 1.6), (i * 1.35, 6.2, 1.5), (i * 1.75, 6.85, 1.6), (i * 1.75, 7.6, 1.85)]; horn(s, M, .2, "bark", "wood"); B = [(M[1], (i * .55, 6.6, 1.9)), (M[2], (i * 1.15, 7.05, 1.75)), (M[2], (i * 2.1, 6.3, 1.7)), (M[3], (i * 2.4, 7.2, 1.7))]
                            for p, q in B: s.rod(p, q, .1, "bark", .04, 6)
                            for p in [b for _, b in B] + [M[4]]:
                                for k in range(6): t = k * TAU / 6 + p[1]; leafy(s, p, V(np.cos(t), .35, np.sin(t)), .72, "leaf" if k % 2 else "moss", .3)
                                [leafy(s, p, V(np.cos(t) * .6, 1, np.sin(t) * .6), .66, "leaf", .32, V(-np.cos(t), .6, -np.sin(t))) for t in np.arange(4) * TAU / 4 + .5]
                            [s.gem(p, -Y, .45, .06, "moss", 4) for p in (M[2], M[3])]
            with s.bone("Tail", (0, 3.4, -1.8)): [leafy(s, (0, 3.35, -1.75), V(k * .4, .15 - abs(k) * .3, -1), .8, "leaf" if k else "moss", .26) for k in (-1, 1, 0)]
            for tag, x, z, k in (("Front", .58, .85, 1), ("Back", .56, -1.35, -1)):
                for i, side in LR:
                    def f(c, i=i): s.box((c[0], .16, c[2] + .06), (.5, .32, .58), "crust", .08); [s.gem((c[0], .28, c[2]), V(np.cos(t), .15, np.sin(t)), .42, .1, "moss", 5) for t in (.5, 2.2, 3.9, 5.4)]
                    s.limb(f"{tag}{side}Leg", (i * x, 2.6, z), (i * (x + .06), 1.4, z + .16 * k), (i * (x + .06), .36, z - .05), (.36, .23, .19), "bark", "wood", f)
def glowmother(s):
    s.tris = 2200
    with s.scaled(3.0):
        spider(s, "crust", "cap", "teal", .19)
        with s.on("Abdomen"):
            [shroom(s, *a) for a in (((.5, 2.75, -1.2), .55, .42, "teal", (.5, 0, .1)), ((-.5, 2.75, -1.45), .7, .5, "teal", (-.5, 0, 0)), ((.45, 2.65, -2.1), .45, .34, "teal", (.6, 0, -.5)), ((-.35, 2.7, -2.2), .4, .3, "teal", (-.4, 0, -.7)), ((.0, 2.95, -1.85), .8, .4, "purple", (0, 0, -.2)))]
            for i, y, z, r in ((1, 1.45, -2.3, .34), (-1, 1.4, -2.0, .38), (1, 1.2, -1.5, .3), (-1, 1.25, -1.2, .28)): s.ball((i * .8, y, z), r, "cream", 8); s.ball((i * .92, y - .05, z - .06), r * .72, "teal", 7)
        with s.on("Head"):
            for k in range(5): t = np.radians(30 + k * 30); shroom(s, (np.cos(t) * .36, 1.86, 1.25), .32 + .16 * (k == 2), .15 + .05 * (k == 2), "teal" if k % 2 else "purple", (np.cos(t) * .7, 0, .1))
            for i, side in LR:
                with s.bone(side + "Feeler", (i * .4, 1.35, 1.7)): s.limb(side + "FeelerTip", (i * .42, 1.35, 1.7), (i * .75, 1.55, 2.2), (i * .55, 1.0, 2.6), (.11, .09, .05), "cap", "crust", lambda c: s.gem(c + V(.02 * np.sign(c[0]), .06, -.06), V(-.3 * np.sign(c[0]), -.4, 1), .4, .085, "white", 5))
        with s.on("Body"): [s.gem((i * .42, 1.9, .45 - k * .3), V(i * .5, 1, -.2), .5, .12, "cap", 5) for i in (1, -1) for k in range(3)]
def roc(s):
    H = 4.4
    with s.scaled(2.1):
        with s.bone("Body", (0, H, 0)):
            s.hull([(-1.9, H + .15, .5, .4), (-1.3, H + .05, .95, .8), (0, H, 1.2, 1.05), (.9, H + .15, 1.05, 1.0), (1.4, H + .4, .7, .72)], "storm", 12); s.hull([(-1.0, H - .35, .6, .5), (.2, H - .4, .9, .72), (1.1, H - .1, .75, .7), (1.45, H + .2, .5, .5)], "white", 10); [s.feather((x, H - .1 - abs(x) * .1, 1.35 - abs(x) * .4), V(x * .2, -1, .1), .75, .24, "sky", None, Z) for x in (-.6, -.2, .2, .6)]
            n = s.chain("Neck", [(0, H + .5, 1.1), (0, H + 1.15, 1.75), (0, H + 1.7, 2.1)], (.68, .52, .46), "storm", 10)
            with s.on(n[0]): [s.feather((np.cos(t) * .5, H + .85 + np.sin(t) * .4, 1.3), V(np.cos(t) * .9, np.sin(t) * .6 - .1, -.5), .75, .26, "sky", "volt", Z) for t in np.arange(9) * TAU / 9]
            with s.on(n[1]), s.bone("Head", (0, H + 1.8, 2.1)):
                s.hull([(1.7, H + 1.95, .46, .46), (2.15, H + 2.0, .6, .55), (2.65, H + 1.9, .44, .42), (2.85, H + 1.85, .32, .32)], "white"); s.hull([(2.65, H + 1.88, .36, .3), (3.1, H + 1.85, .27, .25), (3.5, H + 1.68, .16, .17), (3.72, H + 1.4, .05, .06)], "brass", 8); [s.eye((i * .45, H + 2.08, 2.5), (i * .9, .1, .7), .15, "volt", "black", .85) for i in (1, -1)]; [s.bar((i * .25, H + 2.28, 2.75), (i * .6, H + 2.35, 2.3), .14, .13, "storm") for i in (1, -1)]
                with s.bone("Beak", (0, H + 1.65, 2.6)): s.hull([(2.55, H + 1.58, .27, .13), (3.0, H + 1.52, .2, .1), (3.4, H + 1.46, .08, .05)], "brass", 8)
                with s.bone("Crest", (0, H + 2.4, 2.0)): [bolt(s, [(k * .16, H + 2.35, 2.05), (k * .35, H + 2.75, 1.7), (k * .25, H + 2.85, 1.55), (k * .55, H + 3.45 - abs(k) * .1, 1.0)], .16, "volt") for k in (-1, 0, 1)]
            for i, side in LR:
                a, b, c, d = V(i * .95, H + .45, .5), V(i * 2.6, H + .95, .75), V(i * 4.4, H + .85, .35), V(i * 5.6, H + .75, -.2)
                with s.bone(side + "Wing", a):
                    s.ball(a, .42, "storm", 8); s.rod(a, b, .38, "storm", .3); [s.feather(a + (b - a) * q + Y * .03 * k, V(i * .08, -.1, -1), 2.3, .44, "sky", "white", Y) for k, q in enumerate((0, .3, .6, .9))]; [s.feather(a + (b - a) * q + Y * .22, V(i * .1, -.05, -1), 1.2, .36, "storm", None, Y) for q in (.15, .5, .85)]
                    with s.bone(side + "WingLower", b):
                        s.ball(b, .32, "storm", 8); s.rod(b, c, .3, "storm", .2); [s.feather(b + (c - b) * q + Y * .03 * k, V(i * (.12 + q * .3), -.08, -1), 2.5, .46, "storm", "volt", Y) for k, q in enumerate((.1, .36, .62, .9))]; [s.feather(b + (c - b) * q + Y * .2, V(i * .25, -.05, -1), 1.2, .36, "storm", None, Y) for q in (.2, .55, .9)]; s.gem(b, V(0, .3, 1), .5, .16, "volt", 5)
                        with s.bone(side + "WingTip", c): s.ball(c, .21, "storm", 7); s.rod(c, d, .2, "storm", .08); [s.feather(c + (d - c) * q, V(i * (.55 + q * .75), 0, -1 + q * .45), 2.3 - q * .2, .36, "storm", "volt", Y) for q in (.05, .35, .65, .95)]
                def talon(q): s.claws(q, 1.0, .2, "crust", 3, .75, drop=-.2); s.gem(q, -Z - Y * .25, .7, .18, "crust", 5)
                s.limb(side + "Leg", (i * .55, H - .65, -.2), (i * .62, H - 1.9, .2), (i * .62, .45, -.15), (.48, .22, .17), "storm", "brass", talon)
            with s.bone("Tail", (0, H + .15, -1.7)): [s.feather((k * .12, H + .15 - abs(k) * .03, -1.6), V(k * .3, -.12, -1), 2.6 - abs(k) * .25, .4, "storm" if k % 2 else "sky", "volt", Y) for k in (-2, 2, -1, 1, 0)]
def titan(s):
    s.tris = 2400
    with s.scaled(2.7):
        with s.bone("Hips", (0, 2.0, 0)):
            s.rock((0, 2.1, 0), (1.0, .55, .75), "crust", 9); s.box((0, 2.35, 0), (1.9, .24, 1.4), "brass", .06)
            with s.bone("Torso", (0, 2.45, 0)):
                s.hull([(2.3, 0, .85, .62), (3.0, .02, 1.3, .9), (3.9, 0, 1.75, 1.05), (4.5, -.05, 1.45, .85), (4.75, -.05, .8, .55)], "crust", 10, 3, ax="y")
                s.lathe((0, 3.5, .85), [(-.1, .74), (.14, .74), (.2, .66)], "brass", 10, Z); s.lathe((0, 3.5, .9), [(0, .58), (.24, .58), (.34, .3)], "lava", 10, Z); [s.box((x, 3.5, 1.2), (.1, 1.2 - abs(x) * .6, .14), "dsteel", .02) for x in (-.3, 0, .3)]
                [s.bar((i * a, b, z), (i * c, d, z2), .1, .1, "lava") for i in (1, -1) for a, b, c, d, z, z2 in ((.75, 3.7, 1.15, 4.0, .98, .95), (1.15, 4.0, 1.05, 4.35, .95, .82), (.7, 3.1, 1.0, 2.85, .9, .78))]; [s.rock((i * .8, 4.55, -.45), (.7, .5, .6), "ash") for i in (1, -1)]
                for i in (1, -1): s.lathe((i * .75, 4.6, -.6), [(0, .3), (.9, .26), (.92, .34), (1.1, .34)], "dsteel", 8); s.lathe((i * .75, 5.62, -.6), [(0, .24), (.12, .2)], "lava", 7); [s.lathe((i * .75, 4.6 + y, -.6), [(0, .33), (.1, .33)], "brass", 8) for y in (.3, .65)]
                with s.bone("Head", (0, 4.7, .3)):
                    s.box((0, 5.05, .4), (1.0, .85, .95), "ash", .14, .9); s.box((0, 5.42, .55), (1.15, .24, .85), "dsteel", .07); [s.box((i * .25, 5.12, .88), (.28, .13, .1), "volt", .02, rz=i * 14) for i in (1, -1)]
                    with s.bone("Jaw", (0, 4.8, .3)): s.box((0, 4.62, .5), (1.1, .34, .9), "dsteel", .08); [s.box((x, 4.82, .9), (.13, .18, .1), "lava", .02) for x in (-.36, -.12, .12, .36)]
                    [horn(s, [(i * .45, 5.35, .3), (i * .9, 5.5, .35), (i * 1.05, 5.95, .5)], .18, "crust", "lava") for i in (1, -1)]; s.gem((0, 5.45, .3), Y, .7, .24, "fire", 5)
                for i, side in LR:
                    a, b, c = V(i * 1.95, 4.2, 0), V(i * 2.45, 2.95, .05), V(i * 2.5, 1.75, .45)
                    with s.bone(side + "Arm", a):
                        slab(s, a + V(-i * .2, .42, 0), b + Y * .3, (.7, .9, .66, .52), "crust"); s.box(a + V(i * .1, .64, 0), (1.35, .34, 1.35), "brass", .08, rz=-i * 16); s.rod(a, b, .4, "lava", .36);  [s.gem(a + V(i * .2, .6, z), V(i * .4, 1, z), .6, .18, "dsteel", 5) for z in (-.35, .35)]
                        with s.bone(side + "ArmLower", b):
                            s.ball(b, .42, "lava", 8); s.rod(b, c, .4, "lava", .45); slab(s, b + (c - b) * .18, c - Y * .2, (.48, .66, .72, .6), "crust")
                            with s.bone(side + "ArmEnd", c):
                                if i > 0: s.rock(c - Y * .15, (.62, .55, .62), "crust"); [s.limb(f"LeftFinger{k + 2}", c + V(k * .36, -.45, .35), c + V(k * .4, -.8, .6), c + V(k * .36, -1.1, .45), (.17, .15, .1), "crust", "lava") for k in (-1, 0, 1)]
                                else: s.box(c - Y * .5, (1.15, .9, 1.7), "dsteel", .14); [s.box(c - Y * .5 + Z * z, (1.3, 1.05, .22), "brass", .05) for z in (-.55, .55)]; s.box(c - Y * .5 + Z * .86, (.8, .6, .1), "lava", .03); s.box(c - Y * .02, (.8, .3, .8), "crust", .08)
        with s.on("Hips"):
            for i, side in LR: s.limb(side + "Leg", (i * .75, 1.9, 0), (i * .9, 1.1, .15), (i * .95, .4, 0), (.5, .42, .42), "crust", "lava", lambda c: (s.box((c[0], .22, c[2] + .15), (1.15, .44, 1.45), "crust", .1), [s.box((c[0] + k * .36, .2, c[2] + .9), (.3, .34, .3), "dsteel", .06) for k in (-1, 0, 1)]))
        for i, side in LR:
            with s.on(side + "LegLower"): slab(s, (i * .9, 1.15, .14), (i * .95, .45, .02), (.5, .58, .62), "crust"); s.lathe((i * .92, 1.05, .5), [(0, .34), (.26, .32), (.34, .2)], "brass", 8, Z)
def unmaker(s):
    s.tris = 2200
    with s.scaled(2.8):
        with s.bone("Body", (0, 3.4, 0)):
            s.chain("Robe", [(0, 3.7, 0), (0, 2.8, -.05), (0, 1.9, -.2), (0, 1.0, -.55), (0, .3, -1.1)], (.85, .95, .72, .42, .04), ["void", "void", "skin", "purple"], 11, .8)
            for q, y, R, L in ((1, 3.0, .76, 1.5), (2, 2.1, .62, 1.3)):
                for k in range(8):
                    t = k * TAU / 8 + q * .4; d = V(np.cos(t), 0, np.sin(t) * .8)
                    with s.on(f"Robe{q}"): s.feather(d * R + Y * y, V(d[0] * .25, -1, d[2] * .25 - .1), L, .32, "void" if k % 2 else "skin", "purple", d, .07)
            with s.bone("Torso", (0, 3.7, 0)):
                s.hull([(3.5, 0, .7, .52), (4.1, 0, .95, .62), (4.8, -.05, 1.35, .7), (5.2, -.05, 1.0, .55), (5.4, -.05, .5, .4)], "void", 10, 2.6, ax="y"); s.gem((0, 4.6, .5), Z, .5, .42, "pink", 6); s.torus((0, 4.6, .62), Z, .56, .09, "brass", 14, 6)
                for i in (1, -1):
                    [s.bar((i * .5, 4.6 + y, .66), (i * 1.05, 4.7 + y * 2.2, .5), .09, .09, "purple") for y in (.12, -.12)]; s.rock((i * 1.3, 5.1, -.05), (.55, .4, .5), "skin"); [s.gem((i * (1.1 + k * .22), 5.3, -.1), V(i * (.2 + k * .35), 1, -.2), 1.15 - k * .25, .19, "purple" if k % 2 == 0 else "pink", 6) for k in range(3)]
                [s.gem((x, 4.9 - abs(x) * .3, -.55), V(x * 1.2, .7, -1), 1.3, .2, "purple", 6) for x in (-.6, -.2, .2, .6)]
                with s.bone("Head", (0, 5.45, .1)):
                    s.hull([(5.35, .1, .36, .34), (5.7, .15, .52, .5), (6.15, .12, .55, .52), (6.45, .08, .38, .38)], "void", 10, 2.4, ax="y"); s.plate([(-.36, 6.2, .66), (.36, 6.2, .66), (.3, 5.72, .7), (0, 5.42, .66), (-.3, 5.72, .7)], Z, .14, "white"); [s.loft([[V(i * .17 + x * .11, 5.98 + y * .07 + i * x * .03, z) for x, y in ((-1, 0), (0, 1), (1, .6), (0, -1))] for z in (.7, .8)], "pink") for i in (1, -1)]; s.loft([[V(x * .05, 5.68 + y * .15, z) for x, y in ((-1, 0), (0, 1), (1, 0), (0, -1))] for z in (.7, .79)], "purple")
                    with s.bone("Crown", (0, 6.4, .08)): s.torus((0, 6.38, .1), Y, .5, .09, "brass", 12, 6); [s.gem((np.cos(t) * .5, 6.4, .1 + np.sin(t) * .5), V(np.cos(t) * .3, 1, np.sin(t) * .3), 1.2 if k == 2 else .85 if k % 2 == 0 else .6, .16, "pink" if k % 2 else "purple", 6) for k, t in enumerate(np.arange(8) * TAU / 8)]
                # four arms, one stolen from each earlier boss
                def wood(c): [s.gem(c, V(k * .35, -1, .25), .8, .14, "wood", 5) for k in (-1, 0, 1)]; [leafy(s, c + Y * .12, V(np.cos(t), .3, np.sin(t)), .6, "leaf" if k % 2 else "moss", .32) for k, t in enumerate(np.arange(6) * TAU / 6)]
                def lava(c): s.rock(c - Y * .15, (.52, .5, .52), "crust"); [s.box(c + V(k * .26, -.5, .3), (.22, .3, .28), "lava", .05) for k in (-1, 0, 1)]
                s.limb("UpperLeftArm", (1.35, 4.95, 0), (2.3, 5.2, .2), (2.9, 4.4, .75), (.3, .24, .2), "bark", "bark", wood)
                with s.on("UpperLeftArmLower"): [horn(s, [p, V(*p) + V(.3, .45, 0), V(*p) + V(.25, .85, .1)], .1, "wood") for p in ((2.4, 5.05, .3), (2.65, 4.75, .5))]
                s.limb("UpperRightArm", (-1.35, 4.95, 0), (-2.3, 5.2, .2), (-2.8, 4.35, .75), (.36, .34, .38), "lava", "lava", lava)
                with s.on("UpperRightArm"): slab(s, (-1.5, 5.0, .05), (-2.15, 5.15, .17), (.4, .48, .4), "crust")
                with s.on("UpperRightArmLower"): slab(s, (-2.42, 4.98, .33), (-2.8, 4.35, .75), (.4, .5, .52), "crust")
                a, b, c = V(1.0, 4.15, 0), V(1.95, 4.0, .5), V(2.3, 2.6, 1.1)
                s.limb("LowerLeftArm", a, b, b + (c - b) * .55, (.24, .2, .16), "crust", "crust", lambda q: s.gem(q, c - b, .95, .17, "cap", 6))
                with s.on("LowerLeftArmLower"): s.gem(b - Y * .05, V(.5, 1, 0), .6, .27, "teal", 6)
                s.limb("LowerRightArm", -a * V(1, -1, -1), b * V(-1, 1, 1), V(-2.25, 3.1, 1.0), (.24, .2, .17), "storm", "storm", lambda q: s.claws(q, .75, .14, "brass", 3, .7, V(0, -1, .5), 0))
                with s.on("LowerRightArm"): [s.feather((-1.2 - k * .3, 4.12 - k * .04, .1 + k * .15), V(-.3, -.6, -.9), 1.0, .24, "storm", "volt", Y) for k in range(3)]

GROUPS = {"animals": dict(Puffsheep=puffsheep, Cluckle=cluckle, Mudsnout=mudsnout, MossyCow=mossycow, Glowsnail=glowsnail, CloudRay=cloudray, EmberFox=emberfox, Bee=bee),
          "enemies": dict(Slime=slime, ThornSpitter=thornspitter, Mossback=mossback, CaveCrawler=crawler, SporeShroom=sporeshroom, CrystalGolem=golem, SparkWisp=sparkwisp, StormHarpy=harpy, ThunderRam=thunderram,
                          MagmaSlime=magmaslime, AshImp=ashimp, ObsidianKnight=knight, Riftling=riftling, VoidEye=voideye, Mimic=mimic),
          "bosses": dict(OldMosshorn=mosshorn, Glowmother=glowmother, StormcallerRoc=roc, ForgeTitan=titan, TheUnmaker=unmaker)}
if __name__ == "__main__": export_rigs(OUT, GROUPS, 23000)
