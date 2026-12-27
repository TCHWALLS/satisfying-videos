"""Generates the seven main armor sets (.glb), four pieces each. Usage: python3 generate_armor.py
Modelled as worn on a standard blocky character (4x5x1 studs): feet at y = 0, front facing +Z.
Every body part has its own mesh so it follows the limb. Weld to: Helmet > Head, Chest > UpperTorso, Shoulder > UpperArm,
Bracer > LowerArm, Belt > LowerTorso, Thigh > UpperLeg, Knee and Boot > LowerLeg. Left / Right are the wearer's own sides."""
import os, sys
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(OUT, ".."))
import kit
from kit import *
base = {k: kit.P[k] for k in ("black", "white", "red", "bronze2", "dsteel", "cyan", "lava", "purple", "leaf", "pale", "cloth", "storm", "teal", "verd", "wood")}
base.update(bark=((112,78,50),0,.9,0), bark_e=((166,120,76),0,.85,0), moss=((104,142,62),0,.95,0), cop=((204,100,54),.5,.32,0), cop_e=((246,160,104),.5,.25,0), leather=((92,60,44),0,.85,0),
            iron=((150,155,166),.45,.4,0), iron_e=((214,218,226),.5,.25,0), under=((58,60,72),0,.85,0), stl=((104,126,158),.5,.3,0), stl_e=((210,224,242),.5,.18,0), wine=((138,40,50),0,.8,0),
            brass=((202,148,56),.5,.3,0), brass_e=((250,212,118),.5,.22,0), navy=((48,60,100),0,.75,0), hel=((66,44,50),.35,.35,0), hel_e=((112,70,68),.35,.3,0), ash=((40,36,40),0,.9,0),
            rift=((66,46,108),.35,.25,0), rtrim=((206,190,236),.45,.25,0), rgrip=((36,28,56),0,.8,0), pinkg=((255,150,226),0,.4,1))
kit.P.clear(); kit.P.update(base); kit.ROWS[:] = list(base)
#       level, body, edge, trim, cloth underneath, glow, gem
SETS = {"Bark": (0, "bark", "bark_e", "moss", "leather", None, "leaf"), "Copper": (1, "cop", "cop_e", "cop_e", "leather", None, "verd"), "Iron": (2, "iron", "iron_e", "dsteel", "under", None, "iron_e"),
        "Steel": (3, "stl", "stl_e", "bronze2", "wine", None, "bronze2"), "Thunderbrass": (4, "brass", "brass_e", "storm", "navy", "cyan", "cyan"),
        "Hellsteel": (5, "hel", "hel_e", "dsteel", "ash", "lava", "lava"), "Riftmetal": (6, "rift", "rtrim", "rtrim", "rgrip", "purple", "purple")}
SIDES = ((-1, "Right"), (1, "Left"))

def shell(s, prof, row, x=0, z=0, b=.14, **k):
    """Chamfered box with a changing outline: prof is (height, half width, half depth)."""
    s.loft([[V(x + i, y, z + j) for i, j in ((-w + b, -d), (w - b, -d), (w, -d + b), (w, d - b), (w - b, d), (-w + b, d), (-w, d - b), (-w, -d + b))] for y, w, d in prof], row, **k)
def plate(s, st, row, **k):
    s.loft([[c - a * w + b * t * .3, c - a * w * .4 + b * t, c + a * w * .4 + b * t, c + a * w + b * t * .3, c + a * w - b * t * .3, c + a * w * .4 - b * t, c - a * w * .4 - b * t, c - a * w - b * t * .3] for c, a, b, w, t in st], row, **k)
def horn(s, pts, r, row, tip=None):
    pts = [V(*p) for p in pts]; n = len(pts) - 1
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        s.rod(p, q, r * (1 - i / n), (tip or row) if i == n - 1 else row, max(.012, r * (1 - (i + 1) / n)), 7)
        if i: s.ball(p, r * (1 - i / n) * 1.0, row, 7)
def bolt(s, pts, w, row, t=.06):
    """Flat lightning fin through points."""
    pts = [V(*p) for p in pts]; n = len(pts); st = []
    for i, p in enumerate(pts): d = unit(pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]); a = unit(np.cross(d, X if abs(d[0]) < .5 and abs(d[2]) > .3 else Z)); st.append((p, a, np.cross(d, a), max(.012, w * (1 - i / (n - 1)) ** .8), t))
    plate(s, st, row)
def leaf(s, c, d, L=.4, row="leaf"):
    d = unit(d); a = unit(np.cross(d, Z)); c = V(*c); L *= 1.25; plate(s, [(c + d * L * q, a, np.cross(d, a), L * w, .035) for q, w in ((-.12, .07), (.3, .3), (.65, .22), (1, .02))], row)
def gem(s, c, n, r, row, frame=None):
    c = V(*c); n = unit(n)
    if frame: s.lathe(c, [(-.04, r * 1.45), (.05, r * 1.45), (.08, r * 1.2)], frame, 8, n)
    s.lathe(c, [(-.02, r), (.1, r), (.17, r * .5)], row, 6, n)

def helmet(s, M):
    L, body, edge, trim, under, glow, gm = M
    with s.part("Helmet"):
        s.box((0, 4.57, -.69), (1.56, 1.16, .2), body, .04); [s.box((i * .7, 4.57, -.05), (.2, 1.16, 1.4), body, .04) for i in (-1, 1)]
        top = {0: [(5.14, .84, .84), (5.3, .8, .8), (5.42, .5, .5)], 1: [(5.1, .84, .84), (5.35, .74, .74), (5.55, .5, .5), (5.63, .2, .2)], 2: [(5.12, .82, .82), (5.38, .72, .74), (5.56, .4, .5)], 3: [(5.12, .82, .82), (5.4, .7, .76), (5.62, .34, .5)],
               4: [(5.12, .84, .84), (5.36, .76, .78), (5.55, .4, .5)], 5: [(5.12, .84, .84), (5.4, .74, .78), (5.52, .5, .56)], 6: [(5.12, .84, .84), (5.34, .76, .78), (5.48, .5, .55)]}[L]
        shell(s, top, body, b=.1); s.box((0, 5.1, .7), (1.52, .3, .24), edge if L != 6 else trim, .06)
        if L == 0:
            for i in range(5): s.box((-.6 + i * .3, 4.68, -.79), (.26, 1.3 - .1 * (i % 2), .1), "bark_e" if i % 2 else "bark", .03)
            for i in (-1, 1):
                for k in range(3): s.box((i * .81, 4.72 - .06 * (k % 2), -.45 + k * .42), (.1, 1.2, .36), "bark_e" if k == 1 else "bark", .03)
                horn(s, [(i * .6, 5.2, 0), (i * .95, 5.6, -.05), (i * 1.0, 6.05, .05)], .1, "bark_e"); horn(s, [(i * .93, 5.56, -.05), (i * 1.3, 5.8, 0)], .075, "bark_e"); leaf(s, (i * 1.0, 5.95, .05), V(i * .6, 1, .2), .36); leaf(s, (i * 1.22, 5.75, 0), V(i, .4, .2), .32)
            [s.box(c, z, "moss", .04) for c, z in (((0, 5.14, .84), (1.84, .15, .16)), ((0, 5.14, -.84), (1.84, .15, .16)), ((.86, 5.14, 0), (.16, .15, 1.8)), ((-.86, 5.14, 0), (.16, .15, 1.8)))]; [leaf(s, (x, 5.15, .82), V(x * .8, .9, .45), .34, "leaf" if x else "moss") for x in (-.45, 0, .45)]
        if L == 1:
            [s.box((i * .56, 4.5, .7), (.3, .85, .16), body, .05) for i in (-1, 1)]; s.box((0, 4.78, .76), (.2, .55, .16), edge, .05); s.box((0, 5.45, -.05), (.18, .42, 1.35), edge, .06)
            [gem(s, (x, 5.1, .82), Z, .07, gm) for x in (-.55, 0, .55)]; [gem(s, (i * .8, 5.0, .1), X * i, .13, gm, edge) for i in (-1, 1)]
        if L == 2:
            [s.box((i * .5, 4.38, .72), (.46, .76, .18), body, .05) for i in (-1, 1)]; s.box((0, 4.72, .8), (.22, .72, .16), edge, .05); s.box((0, 5.35, 0), (.24, .42, 1.6), trim, .07); [s.box((i * .8, 4.68, -.05), (.1, .22, 1.3), trim, .03) for i in (-1, 1)]; s.box((0, 4.05, -.72), (1.4, .24, .3), trim, .06)
            [s.lathe((i * .5, 4.3 + k * .24, .8), [(0, .06), (.05, .04)], trim, 6, Z) for i in (-1, 1) for k in (0, 1)]
        if L == 3:
            shell(s, [(4.0, .5, .2), (4.3, .7, .26), (4.95, .74, .22)], body, 0, .7, .12); s.box((0, 4.76, .92), (1.2, .13, .1), "black", 0); s.box((0, 4.42, .96), (.12, .75, .1), trim, .03); [s.box((i * (.2 + k * .15), 4.34, .95), (.06, .26, .06), "black", 0) for i in (-1, 1) for k in range(3)]
            [s.lathe((i * .78, 4.85, .35), [(0, .2), (.1, .2), (.14, .12)], trim, 8, X * i) for i in (-1, 1)]; s.box((0, 5.6, -.05), (.2, .3, 1.2), trim, .06)
            for k in range(7): t = k / 6; s.gem((0, 5.6 - .1 * t, .45 - t * 1.05), V(0, 1 - t * .75, -.5 - t * .8), .85 + .35 * np.sin(t * 3), .2, "wine" if k % 2 else "red", 6)
        if L == 4:
            [s.box((i * .56, 4.42, .7), (.32, .8, .18), body, .05) for i in (-1, 1)]; bolt(s, [(0, 5.2, .84), (.02, 5.5, .8), (-.03, 5.75, .72), (0, 6.15, .6)], .2, trim, .07); gem(s, (0, 5.12, .82), Z, .17, gm, trim)
            for i in (-1, 1):
                gem(s, (i * .8, 4.85, 0), X * i, .16, gm, trim); bolt(s, [(i * .86, 4.85, 0), (i * 1.05, 5.25, -.2), (i * .98, 5.4, -.35), (i * 1.25, 5.8, -.5), (i * 1.16, 5.95, -.65), (i * 1.4, 6.45, -.8)], .24, edge); bolt(s, [(i * .85, 4.7, -.1), (i * 1.05, 4.95, -.4), (i * 1.0, 5.05, -.55), (i * 1.25, 5.35, -.85)], .17, trim); s.box((i * .56, 4.42, .8), (.08, .56, .05), glow, 0)
        if L == 5:
            shell(s, [(3.95, .38, .22), (4.3, .68, .28), (4.95, .76, .22)], body, 0, .72, .12)
            for i in (-1, 1):
                with s.at(i * .34, 4.72, .97, rz=i * 16): s.box((0, 0, 0), (.44, .16, .08), glow, 0)
                horn(s, [(i * .65, 5.15, .15), (i * 1.15, 5.35, .25), (i * 1.4, 5.8, .3), (i * 1.25, 6.35, .15)], .24, trim, "white"); s.gem((i * .4, 5.35, -.1), V(i * .3, 1, -.2), .55, .13, trim, 5); s.box((i * .82, 4.55, -.1), (.06, .7, .1), glow, 0)
            [s.gem((x, 4.26, .95), -Y + Z * .1, .4 - abs(x) * .2, .08, "white", 5) for x in (-.36, -.12, .12, .36)]; s.gem((0, 5.45, .3), V(0, 1, .2), .6, .15, trim, 5); gem(s, (0, 5.1, .82), Z, .15, gm, trim)
        if L == 6:
            shell(s, [(4.0, .42, .2), (4.35, .68, .26), (4.95, .74, .22)], body, 0, .7, .12); s.box((0, 4.74, .93), (1.16, .14, .08), glow, 0); s.box((0, 4.4, .95), (.1, .5, .08), "pinkg", 0); [s.box(c, z, trim, .04) for c, z in (((0, 5.14, .84), (1.84, .15, .16)), ((0, 5.14, -.84), (1.84, .15, .16)), ((.86, 5.14, 0), (.16, .15, 1.8)), ((-.86, 5.14, 0), (.16, .15, 1.8)))]
            for k in range(9):
                a = np.pi / 2 + k * TAU / 9; d = V(np.cos(a), 0, np.sin(a)); s.gem(Y * 5.1 + d * .84, Y + d * .28, 1.15 if k == 0 else .85 if k % 2 == 0 else .6, .17 if k % 2 == 0 else .13, "purple" if k % 2 == 0 else "pinkg", 6)
            [gem(s, (i * .8, 4.75, 0), X * i, .16, gm, trim) for i in (-1, 1)]

def chest(s, M):
    L, body, edge, trim, under, glow, gm = M
    with s.part("Chest"):
        shell(s, [(2.32, 1.0, .58), (2.75, 1.0, .6), (3.9, 1.05, .6), (4.03, .9, .56)], under, b=.07)
        shell(s, [(2.72, .82, .64), (3.05, 1.0, .72), (3.6, 1.08, .76), (3.86, 1.02, .7), (4.04, .72, .56)], body); [s.box((0, 2.42 + k * .18, 0), (1.9 - .06 * k, .15, 1.3), body if k % 2 else edge, .04) for k in range(2)]
        s.loft([[V(x, y, z) for x, y in ((-.42, 3.98), (.42, 3.98), (.42, 4.14), (-.42, 4.14))] for z in (.5, .62)], trim); s.box((0, 4.03, -.56), (1.3, .3, .2), trim, .05); [s.box((i * .6, 4.05, 0), (.18, .22, 1.1), trim, .05) for i in (-1, 1)]
        if L == 0:
            for i in range(5): s.box((-.76 + i * .38, 3.35 - .05 * (i % 2), .78), (.34, 1.2, .12), "bark_e" if i % 2 else "bark", .04); s.box((-.76 + i * .38, 3.35 - .05 * (i % 2), -.76), (.34, 1.2, .12), "bark" if i % 2 else "bark_e", .04)
            [s.box((0, y, 0), (2.22, .13, 1.76), "cloth", .04) for y in (3.0, 3.62)]; [leaf(s, (x, 3.98, .6), V(x, .1 - .3 * abs(x), .8), .36, r) for x, r in ((-.5, "leaf"), (-.18, "moss"), (.18, "leaf"), (.5, "moss"))]; s.lathe((.62, 3.3, .84), [(0, .1), (.12, .1)], "pale", 7, Z); s.lathe((.62, 3.3, .94), [(0, .22), (.1, .16), (.14, .05)], "red", 8, Z)
            return
        for i in (-1, 1):  # chest plates
            s.loft([[V(i * x, y, .72 + z) for x, y in ((.05, 3.06), (.6, 2.98), (.95, 3.2), (.98, 3.62), (.72, 3.86), (.05, 3.8))] for z in (-.05, .1)] + [[V(i * x, y, .88) for x, y in ((.12, 3.14), (.56, 3.08), (.84, 3.26), (.86, 3.58), (.66, 3.76), (.12, 3.72))]], body if L in (1, 4, 5) else edge if L == 2 else body)
        s.box((0, 3.42, -.76), (1.5, .95, .12), edge if L < 3 else trim if L > 3 else body, .05)
        if L != 3: s.box((0, 3.3, -.8), (.2, 1.2, .14), trim if L < 4 else body, .05)
        if L == 1: s.box((0, 3.4, .86), (.14, .9, .12), edge, .04); [gem(s, (i * .5, 3.42, .87), Z, .12, gm, edge) for i in (-1, 1)]; [gem(s, (i * .78, y, .8), Z, .06, gm) for i in (-1, 1) for y in (3.3,)]
        if L == 2: s.box((0, 3.42, .87), (.16, .95, .12), trim, .04); s.box((0, 3.02, .8), (1.7, .13, .16), trim, .04); [s.lathe((i * .82, y, .82), [(0, .07), (.07, .05)], trim, 6, Z) for i in (-1, 1) for y in (3.3, 3.6)]
        if L == 3:
            s.box((0, 3.4, .88), (.12, 1.0, .1), trim, .03); s.loft([[V(x, y, z) for x, y in ((-.3, 3.66), (.3, 3.66), (.3, 3.4), (0, 3.08), (-.3, 3.4))] for z in (.85, .98)], trim); s.loft([[V(x, y, z) for x, y in ((-.2, 3.58), (.2, 3.58), (.2, 3.4), (0, 3.2), (-.2, 3.4))] for z in (.96, 1.02)], "red")
            s.loft([[V(-w, y, z), V(-w * .5, y, z - .07), V(0, y, z), V(w * .5, y, z - .07), V(w, y, z), V(w, y, z + .08), V(0, y, z + .08), V(-w, y, z + .08)] for y, w, z in ((4.02, .72, -.72), (3.7, .8, -.92), (2.7, .88, -.96), (1.6, .98, -1.08), (.95, 1.04, -1.2))], ["red", "red", "red", "wine"]); s.box((0, 4.0, -.76), (1.6, .2, .22), trim, .05); [gem(s, (i * .7, 4.0, -.86), -Z, .12, trim) for i in (-1, 1)]
        if L == 4: gem(s, (0, 3.42, .86), Z, .24, gm, trim); [bolt(s, [(i * .2, 3.42, .9), (i * .45, 3.6, .9), (i * .5, 3.42, .9), (i * .9, 3.72, .85)], .08, glow, .05) for i in (-1, 1)]; [s.lathe((i * .5, 3.4, -.78), [(0, .2), (.45, .2), (.5, .12)], ("storm"), 8, V(0, .25, -1)) for i in (-1, 1)]; [s.ball((i * .5, 3.53, -1.27), .16, glow, 7) for i in (-1, 1)]; s.box((0, 2.86, .68), (.9, .08, .08), glow, 0)
        if L == 5:
            gem(s, (0, 3.45, .86), Z, .22, gm, trim); [s.bar((i * a, b, .9), (i * c, d, z), .08, .08, glow) for i in (-1, 1) for a, b, c, d, z in ((.2, 3.3, .5, 3.12, .88), (.22, 3.5, .8, 3.62, .88), (.12, 3.2, .3, 2.8, .7))]
            for k in range(3): s.gem((0, 3.8 - k * .42, -.8), V(0, .5, -1), .62 - k * .08, .15, trim, 5)
            for i in (-1, 1): s.gem((i * .7, 3.98, .42), V(i * .3, 1, .5), .4, .1, trim, 5)
        if L == 6:
            s.gem((0, 3.12, .8), V(0, 1, .12), .75, .2, gm, 6); [s.gem((i * .06, 3.2, .8), V(i * .75, 1, .1), .55, .13, "pinkg", 6) for i in (-1, 1)]; [s.bar((i * .3, 3.2, .9), (i * .86, 3.6, .87), .07, .07, trim) for i in (-1, 1)]
            [s.gem((i * .4, 3.75 - k * .3, -.78), V(i * (.55 + k * .15), .9 - k * .45, -.8), 1.05 - k * .2, .15, gm if k % 2 == 0 else "pinkg", 6) for i in (-1, 1) for k in range(3)]

def arms(s, M):
    L, body, edge, trim, under, glow, gm = M
    for i, side in SIDES:
        x = i * 1.5
        with s.part(side + "Shoulder"):
            shell(s, [(2.98, .55, .55), (3.95, .55, .55)], under, x, b=.06); shell(s, [(3.22, .6, .6), (3.42, .64, .64), (3.5, .6, .6)], edge, x, b=.1); shell(s, [(3.44, .64, .64), (3.66, .7, .7), (3.98, .68, .68), (4.16, .5, .52), (4.24, .24, .26)], body, x + i * .04)
            o = x + i * .72
            if L == 0: [s.box((x + i * .03, 4.2 - k * .2, 0), (1.2 + k * .12, .16, 1.24 + k * .1), "bark_e" if k % 2 else "bark", .05, rz=-i * 12) for k in range(3)]; [leaf(s, (x + i * .1, 4.25, z), V(i * .8, .8, z), .42, r) for z, r in ((-.35, "moss"), (0, "leaf"), (.35, "moss"))]
            if L == 1: s.box((x + i * .04, 3.62, 0), (1.46, .12, 1.46), edge, .04); gem(s, (x + i * .72, 3.86, 0), X * i, .15, gm, edge); gem(s, (x, 3.86, .68), Z, .09, gm)
            if L == 2: s.box((x + i * .04, 3.62, 0), (1.46, .14, 1.46), trim, .05); s.box((x + i * .1, 4.14, 0), (.26, .3, 1.25), edge, .06)
            if L == 3: s.box((x + i * .04, 3.62, 0), (1.46, .13, 1.46), trim, .05); shell(s, [(3.9, .58, .6), (4.12, .62, .64), (4.32, .4, .44), (4.4, .15, .2)], edge, x + i * .1); s.box((o + i * .02, 3.95, 0), (.12, .4, .4), trim, .05); s.box((x - i * .42, 4.24, 0), (.14, .5, 1.1), body, .05)
            if L == 4: gem(s, (o, 3.86, 0), X * i, .19, gm, trim); s.box((x + i * .04, 3.6, 0), (1.46, .12, 1.46), trim, .04); [bolt(s, [(x + i * .25, 4.1, z), (x + i * .6, 4.35, z), (x + i * .58, 4.5, z), (x + i * .95, 4.72 + .25 * (z == 0), z)], .2, edge if z else trim) for z in (-.38, 0, .38)]
            if L == 5: s.box((x + i * .04, 3.6, 0), (1.46, .1, 1.46), glow, .02); [s.gem((x + i * a, 4.0 + b, z), V(i * c, 1, z * .6), l, .17, trim, 5) for a, b, c, z, l in ((.1, .12, .35, 0, .85), (.45, 0, .9, .32, .65), (.45, 0, .9, -.32, .65))]; gem(s, (x, 3.84, .68), Z, .13, gm, trim)
            if L == 6: s.box((x + i * .04, 3.6, 0), (1.46, .12, 1.46), trim, .04); [s.gem((x + i * a, 4.05, z), V(i * c, 1, z * .7), l, r, row, 6) for a, c, z, l, r, row in ((.15, .35, 0, 1.05, .2, gm), (.4, .85, .28, .75, .15, "pinkg"), (.4, .85, -.28, .75, .15, "pinkg"), (0, .1, -.38, .6, .13, gm), (0, .1, .38, .6, .13, gm))]; gem(s, (o, 3.82, 0), X * i, .16, gm, trim)
        with s.part(side + "Bracer"):
            shell(s, [(2.32, .56, .56), (2.44, .6, .6), (2.92, .63, .63), (3.04, .6, .6)], body, x, b=.1); [s.box((x, y, 0), (1.3, .11, 1.3), trim if L else "cloth", .04) for y in (2.42, 2.94)]; o = x + i * .62
            if L == 0: [s.box((x + i * .58, 2.68, z), (.12, .62, .3), "bark_e", .04) for z in (-.32, 0, .32)]; leaf(s, (x + i * .6, 2.9, 0), V(i * .6, 1, 0), .34)
            elif L in (1, 4, 6): gem(s, (o, 2.68, 0), X * i, .14, gm, trim); gem(s, (x, 2.68, .61), Z, .1, gm)
            elif L == 2: s.box((o, 2.68, 0), (.14, .36, .7), edge, .05)
            elif L == 3: s.box((o, 2.72, 0), (.16, .56, .5), edge, .05); s.box((o + i * .06, 2.72, 0), (.1, .4, .12), trim, .03)
            else: [s.gem((o - i * .04, 2.52 + k * .3, 0), V(i, .7, 0), .5, .12, trim, 5) for k in range(2)]; s.box((x, 2.68, .62), (.5, .08, .06), glow, 0)
            if L == 4: bolt(s, [(o, 2.75, -.2), (o + i * .2, 3.0, -.3), (o + i * .15, 3.1, -.38), (o + i * .32, 3.4, -.5)], .14, edge)
            if L == 6: [s.gem((o - i * .05, 2.86, z), V(i * .5, 1, z), .5, .1, "pinkg", 6) for z in (-.3, .3)]

def legs(s, M):
    L, body, edge, trim, under, glow, gm = M
    with s.part("Belt"):
        shell(s, [(1.93, 1.03, .57), (2.34, 1.05, .59)], under, b=.07); shell(s, [(2.06, 1.07, .62), (2.3, 1.08, .64)], trim if L != 0 else "leather")
        for i in (-1, 1):  # hip plates hang from the belt
            s.loft([[V(i * x, y, z) for x, y in ((.16, 2.14), (.92, 2.14), (.86, 1.62), (.52, 1.42), (.2, 1.6))] for z in (.6, .74)], body); s.box((i * 1.08, 1.86, 0), (.16, .56, .9), body, .05)
            if L in (3, 6): s.box((i * .54, 1.82, .75), (.1, .5, .06), trim if L == 3 else glow, .02)
            if L == 5: s.box((i * .54, 1.8, .75), (.08, .42, .05), glow, 0); s.gem((i * 1.12, 1.9, 0), V(i, .5, 0), .5, .13, trim, 5)
            if L == 0: leaf(s, (i * .36, 2.1, .74), V(i * .1, -1, .12), .46, "moss"); leaf(s, (i * .74, 2.1, .76), V(i * .25, -1, .12), .46)
            if L == 4: bolt(s, [(i * .75, 2.05, .77), (i * .55, 1.85, .77), (i * .62, 1.8, .77), (i * .45, 1.56, .77)], .07, glow, .04)
        if L in (3, 5, 6): s.loft([[V(x, y, z) for x, y in ((-.17, 2.1), (.17, 2.1), (.15, 1.3), (0, 1.14), (-.15, 1.3))] for z in (.63, .72)], under if L != 3 else "red")
        s.box((0, 2.18, .68), (.42, .34, .14), edge if L else "pale", .06); gem(s, (0, 2.18, .74), Z, .11, gm)
    for i, side in SIDES:
        x = i * .5
        with s.part(side + "Thigh"):
            shell(s, [(1.12, .54, .55), (1.96, .54, .55)], under, x, b=.05); shell(s, [(1.24, .5, .1), (1.4, .54, .12), (1.8, .54, .12), (1.9, .46, .1)], body, x, .54, .06); s.box((i * .99, 1.52, 0), (.14, .56, .8), body, .05); s.box((x, 1.3, 0), (1.12, .1, 1.18), trim if L != 0 else "cloth", .03)
        with s.part(side + "Knee"):
            shell(s, [(.72, .55, .56), (1.14, .55, .56)], under, x, b=.05); shell(s, [(.8, .4, .12), (.92, .5, .2), (1.12, .5, .2), (1.24, .36, .12)], edge if L != 6 else body, x, .58, .1)
            if L == 0: leaf(s, (x, 1.16, .72), V(0, 1, .4), .3)
            elif L in (2, 3): s.box((x, 1.02, .78), (.2, .36, .1), trim, .04)
            elif L == 5: s.gem((x, 1.02, .7), V(0, .35, 1), .55, .16, trim, 5); s.box((x, .86, .74), (.6, .07, .08), glow, 0)
            else: gem(s, (x, 1.02, .77), Z, .12, gm, trim)
            if L == 6: [s.gem((x + k * .28, 1.08, .68), V(k * .5, 1, .5), .42, .09, "pinkg", 6) for k in (-1, 1)]

def boots(s, M):
    L, body, edge, trim, under, glow, gm = M
    for i, side in SIDES:
        x = i * .5
        with s.part(side + "Boot"):
            s.box((x, .07, .1), (1.08, .14, 1.36), "black" if L > 1 else "leather", .03); shell(s, [(.1, .55, .7), (.3, .55, .68), (.46, .54, .5)], body, x, .1, b=.06); shell(s, [(.12, .55, .56), (.76, .57, .59), (.84, .6, .62), (.92, .57, .59)], body, x, b=.07)
            shell(s, [(.1, .5, .22), (.3, .48, .2), (.42, .38, .1)], edge if L != 6 else trim, x, .62, .1); s.box((x, .82, 0), (1.24, .13, 1.28), trim, .05); o = x + i * .56
            if L == 0: [s.box((x, y, 0), (1.16, .08, 1.2), "cloth", .03) for y in (.5, .64)]; leaf(s, (x + i * .3, .84, .6), V(i * .4, 1, .5), .34); leaf(s, (x - i * .1, .84, .6), V(-i * .2, 1, .5), .28, "moss")
            if L == 1: gem(s, (o, .6, 0), X * i, .12, gm, edge)
            if L == 2: s.box((x, .56, .56), (.4, .36, .12), edge, .04); s.lathe((o, .58, 0), [(0, .1), (.07, .07)], trim, 6, X * i)
            if L == 3: s.box((x, .6, .57), (.22, .5, .14), trim, .04); s.rod((x, .3, -.5), (x, .3, -.85), .06, trim, m=6); s.gear((x, .3, -.9), X, .15, .06, 6, trim, trim)
            if L == 4: gem(s, (o, .6, 0), X * i, .13, gm, trim); [bolt(s, [(o, .55 + k * .12, -.1), (o + i * .14, .8 + k * .16, -.4), (o + i * .1, .86 + k * .18, -.52), (o + i * .22, 1.1 + k * .28, -.85)], .15, edge if k else trim) for k in (0, 1)]
            if L == 5: [s.gem((x + k * .26, .24, .78), V(k * .2, .1, 1), .34, .1, trim, 5) for k in (-1, 0, 1)]; s.gem((x, .55, -.5), V(0, .6, -1), .5, .13, trim, 5); s.box((o, .56, 0), (.06, .1, .6), glow, 0)
            if L == 6: gem(s, (x, .62, .56), Z, .12, gm, trim); [s.gem((o - i * .05, .5, z), V(i * .45, 1, z), .75 - abs(z), .12, gm if z == 0 else "pinkg", 6) for z in (-.3, 0, .25)]

def chestplate(s, M): chest(s, M); arms(s, M)
PIECES = dict(Helmet=helmet, Chestplate=chestplate, Leggings=legs, Boots=boots)
GROUPS = {f"All{n}Armor": {f"{n}_{p}": (lambda s, f=f, M=M: f(s, M)) for p, f in PIECES.items()} for n, M in SETS.items()}
if __name__ == "__main__": export(OUT, GROUPS, 15000)
