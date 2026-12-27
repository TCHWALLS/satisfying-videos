"""Generates the accessories and fusions (.glb). Usage: python3 generate_accessories.py
Modelled as worn on a standard blocky character (4x5x1 studs): feet at y = 0, front facing +Z, same space as the armor.
Every accessory has its own spot, so any three can be worn together. Files ending in _OverArmor sit further out: use them
when the body part underneath is armored (QuartzEye: only for Iron, Steel, Hellsteel and Riftmetal; the open-faced helmets use the normal one). Weld each one to the body part listed in WELD."""
import os, sys
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(OUT, ".."))
from kit import *
WELD = dict(EmberRing="RightHand", BloodfireRing="RightHand", MagnetRing="LeftHand", TreasureMagnet="LeftHand", ThornBand="LeftLowerArm", CloudBootsCharm="RightLowerLeg", StormAnklet="LeftLowerLeg", QuartzEye="Head", EngineersGoggles="Head",
            VampireFang="UpperTorso", FeatherPendant="UpperTorso", ObsidianHeart="UpperTorso", SpikedHeart="UpperTorso", MerchantsBadge="UpperTorso", SkywalkerCharm="UpperTorso", LuckyCoin="LowerTorso", MinersCompass="LowerTorso")

def path(s, pts, r, row, m=7, k=1.12):
    pts = [V(*p) for p in pts]
    for p, q in zip(pts, pts[1:]): s.rod(p, q, r, row, m=m)
    for p in pts: s.ball(p, r * k, row, m)
def band(s, x, y, half, h, t, row, bev=.04):
    """Square band around a blocky limb."""
    o = half + t / 2
    for k in (-1, 1): s.box((x, y, k * o), (2 * half + 2 * t, h, t), row, bev); s.box((x + k * o, y, 0), (t, h, 2 * half + .02), row, min(bev, .02))
def slab(s, c, pts, t, row, bevel=.85, n=Z):
    """Flat shape with a rounded front, outline given around its centre, facing the viewer."""
    c = V(*c); a = unit(np.cross(Y, n)); f = lambda k, z: [c + a * x * k + Y * y * k + n * z for x, y in pts]; s.loft([f(1, -t / 2), f(1, t * .15), f(bevel, t / 2)], row)
def disc(s, c, r, t, row, n=Z, m=14): s.lathe(c, [(-t / 2, r), (t * .25, r), (t / 2, r * .9)], row, m, n)
def set_gem(s, c, r, row, frame, n=Z):
    c = V(*c); s.lathe(c, [(-.06, r * 1.4), (.05, r * 1.4), (.09, r * 1.15)], frame, 8, n); s.lathe(c, [(0, r), (.12, r), (.2, r * .5)], row, 6, n)
def feather(s, c, d, L, row, tip, side=None, w=.24):
    """Blade of plume with a quill down the middle."""
    c = V(*c); d = unit(d); a = unit(np.cross(d, Z if side is None else side)); b = unit(np.cross(d, a)); st = ((0, .15), (.18, .75), (.5, 1), (.78, .8), (.93, .4), (1, .05))
    ring = lambda q, k: [c + d * L * q + a * w * L * k * i + b * j for i, j in ((-1, 0), (0, .05), (1, 0), (0, -.05))]
    s.loft([ring(*p) for p in st], [row] * 3 + [tip] * 2); s.rod(c - d * L * .12, c + d * L * .82, .035, "white", .02, 5)
def horseshoe(s, c, R, r, body, tip, k=1):
    c = V(*c); arc = [c + V(np.cos(t), np.sin(t), 0) * R for t in np.linspace(0, np.pi, 8)]; path(s, arc, r, body, 8, .98)
    for i in (-1, 1): s.box(c + V(i * R, -.09 * k, 0), (r * 2.3, .24 * k, r * 2.3), body, .03); s.box(c + V(i * R, -.28 * k, 0), (r * 2.4, .17 * k, r * 2.4), tip, .03)
def cord(s, A, low, row, r=.05, w=.72):
    """Necklace: round the back of the neck, over the shoulders, meeting at the pendant."""
    f = .56 if not A else 1.02
    if not A: P = lambda i: [(i * w, 4.05, -.5), (i * w, 4.05, .5), (i * w * .8, 3.85, f), (0, low, f)]
    else: P = lambda i: [(i * .78, 4.16, -.84), (i * .78, 4.2, .5), (i * w * .82, 3.92, .9), (i * .3, (low + 3.92) / 2, f), (0, low, f)]
    for i in (-1, 1): path(s, P(i), r, row)
    s.rod(P(-1)[0], P(1)[0], r, row); return f
def clasp(s, c, n=Z): s.torus(c, n, .1, .035, "gold", 10, 5)

# ---- hands
def ember(s, A):
    x, y = -1.5, 2.14; band(s, x, y, .5, .2, .12, "hell"); band(s, x, y, .5, .07, .15, "lava", .01); s.box((x, y, .66), (.5, .34, .14), "gold", .05); set_gem(s, (x, y, .74), .16, "lava", "gold")
    for i in (-1, 1): s.gem((x + i * .2, y + .08, .68), V(i * .5, 1, .5), .34, .08, "fire", 5)
    s.gem((x, y + .1, .7), V(0, 1, .5), .42, .1, "volt", 5); s.gem((x - .62, y, 0), -X, .22, .1, "lava", 5)
def bloodfire(s, A):
    x, y = -1.5, 2.14; band(s, x, y, .5, .26, .14, "black"); band(s, x, y, .5, .09, .18, "red", .01); s.box((x, y, .7), (.66, .42, .16), "gold", .06); set_gem(s, (x, y, .79), .2, "lava", "gold")
    for i in (-1, 1): s.gem((x + i * .27, y - .1, .72), V(i * .1, -1, .1), .46, .09, "white", 6); s.gem((x + i * .26, y + .1, .72), V(i * .6, 1, .5), .5, .1, "fire", 5); s.gem((x + i * .13, y + .12, .74), V(i * .2, 1, .55), .6, .1, "volt", 5)
    for z in (-.3, .3): s.gem((x - .64, y, z), V(-1, .4, 0), .36, .1, "fire", 5)
    set_gem(s, (x - .68, y, 0), .12, "red", "gold", -X)
def magnet(s, A):
    x, y = 1.5, 2.14; band(s, x, y, .5, .2, .12, "steel"); s.box((x, y, .66), (.3, .3, .14), "dsteel", .04); horseshoe(s, (x, y - .02, .78), .22, .09, "red", "white"); s.lathe((x + .6, y, 0), [(0, .13), (.12, .13), (.16, .08)], "red", 8, X)
def treasure(s, A):
    x, y = 1.5, 2.14; band(s, x, y, .5, .24, .14, "gold"); band(s, x, y, .5, .08, .17, "red", .01); s.box((x, y, .7), (.34, .36, .16), "gold", .05); horseshoe(s, (x, y - .06, .86), .33, .1, "gold", "red", 1.1)
    disc(s, (x, y - .06, .86), .24, .14, "gold"); s.gem((x, y - .06, .9), Z, .17, .13, "lime", 4)
    for t in (.6, 1.57, 2.54): s.gem((x + np.cos(t) * .38, y - .06 + np.sin(t) * .38, .86), V(np.cos(t), np.sin(t), .3), .24, .08, "lime", 6)
    set_gem(s, (x + .68, y, 0), .13, "lime", "gold", X)
def thorn(s, A):
    x, y, h = 1.5, 2.68, .74 if A else .5
    for k in (0, 1):  # two vines crossing over each other around the arm
        n = 16; C = []
        for i in range(n + 1): t = i / n * TAU + .39; c = V(np.cos(t), 0, np.sin(t)); q = h + .07 + .03 * (i % 2 == k); C.append(V(x, y + .13 * np.sin(t * 4 + k * np.pi), 0) + c * min(q / max(abs(c[0]), abs(c[2])), q * 1.3))
        path(s, C, .075, ("dwood", "green")[k], 5)
        for i in range(k, n, 2): p = C[i]; d = unit((p - V(x, y, 0)) * V(1, 0, 1)); s.gem(p, d + Y * .35 * (1 if k else -1), .32, .075, ("pale", "red")[k], 5)
    f = h + .12; s.lathe((x, y, f), [(-.06, .17), (.06, .2), (.12, .1)], "red", 7, Z); [s.gem((x + np.cos(t) * .12, y + np.sin(t) * .12, f), V(np.cos(t), np.sin(t), .5), .22, .09, "red", 5) for t in np.arange(5) * TAU / 5]; s.ball((x, y, f + .1), .07, "volt", 7)

# ---- ankles
def puffs(s, c, k=1, row="white"):
    for x, y, z, r in ((0, .02, 0, .27), (0, -.03, .28, .21), (0, -.03, -.28, .22), (.03, .2, -.1, .19), (.03, .16, .14, .16), (.1, -.06, .05, .2)): s.ball(V(*c) + V(x, y, z) * k, r * k, row, 8, .9)
def cloud(s, A):
    x, y, h = -.5, .56, .6 if A else .5; band(s, x, y, h, .16, .08, "blue"); s.box((x, y, h + .08), (.24, .24, .1), "gold", .04); set_gem(s, (x, y, h + .13), .09, "cyan", "gold")
    with s.at(x - h - .2, y + .02, 0, ry=180): puffs(s, (0, 0, 0))
    for k in range(3): feather(s, (x - h - .2, y + .12 - .08 * k, -.3), V(-.35, .8 - .38 * k, -1), .72 - .12 * k, "white", "cyan", X + Y * .2)
def anklet(s, A):
    x, y, h = .5, .56, .62 if A else .5; band(s, x, y, h, .22, .1, "storm"); band(s, x, y, h, .07, .13, "cyan", .01)
    B = [(-.02, .36), (.16, .36), (.06, .08), (.18, .08), (-.1, -.38), (-.02, -.04), (-.15, -.04)]; slab(s, (x + h + .15, y, 0), [(a * 1.25, b) for a, b in B], .12, "volt", n=X); slab(s, (x, y, h + .15), [(a * 1.1, b * .8) for a, b in B], .12, "volt")
    for z in (-.36, .36): s.gem((x + h + .08, y, z), V(1, .7, z * .4), .32, .085, "cyan", 5)

# ---- head
def quartz(s, A):
    x, y, z, side = .23, 4.68, .66 if not A else 1.06, .62 if not A else .84
    s.lathe((x, y, z), [(-.06, .25), (.05, .27), (.1, .22)], "gold", 12, Z); s.lathe((x, y, z), [(0, .2), (.12, .2), (.2, .11)], "pink", 6, Z); s.gem((x, y, z + .12), Z, .12, .07, "white", 4)
    path(s, [(x + .24, y, z), (side + .04, y, z - .04), (side + .04, y, .05)], .045, "gold", 6); s.lathe((side - .02, y, .05), [(0, .17), (.1, .17), (.14, .1)], "gold", 8, X); s.gem((side + .08, y, .05), X, .14, .1, "pink", 6)
    for t in (.5, 1.57, 2.64): s.gem((x + np.cos(t) * .22, y + np.sin(t) * .22, z), V(np.cos(t), np.sin(t), .15), .24, .07, "pink", 6)
def goggles(s, A):
    y, h = 5.02 if not A else 5.12, .6 if not A else .87; band(s, 0, y, h, .2, .07, "dwood"); f = h + .1; s.box((0, y, f), (.22, .12, .12), "bronze2", .03)
    for i in (-1, 1):
        c = V(i * .33, y + .02, f); s.lathe(c, [(-.06, .27), (.14, .27), (.2, .22)], "bronze2", 12, Z); s.lathe(c, [(0, .2), (.22, .2), (.26, .14)], "teal", 10, Z)
        for t in np.arange(4) * TAU / 4 + .78: s.lathe(c + V(np.cos(t), np.sin(t), 0) * .24 + Z * .12, [(0, .045), (.09, .035)], "dsteel", 6, Z)
        s.gear((i * (h + .1), y, .1), X, .22, .1, 8, "bronze"); s.lathe((i * (h + .1), y, .1), [(0, .1), (.1, .08)], "dsteel", 7, X * i)
    s.rod((h + .12, y + .05, .1), (h + .12, y + .62, .02), .035, "steel", m=6); s.ball((h + .12, y + .66, .015), .08, "red", 8)

# ---- neck and chest
def fang(s, A):
    f = cord(s, A, 3.62, "black"); clasp(s, (0, 3.6, f + .02)); s.lathe((0, 3.62, f + .04), [(0, .1), (.08, .15), (.24, .14), (.28, .1)], "gold", 8, -Y); set_gem(s, (0, 3.45, f + .15), .07, "red", "gold")
    P = [V(0, 3.4, f + .04), V(.02, 3.22, f + .06), V(0, 3.04, f + .05), V(-.07, 2.86, f)]
    for i, (p, q) in enumerate(zip(P, P[1:])): s.rod(p, q, (.13, .115, .08)[i], "white", (.115, .08, .008)[i], 8)
    s.ball(P[1], .117, "white", 8); s.ball(P[2], .082, "white", 8); [s.ball((i * .16, 3.7 + .02, f), .085, "red", 7) for i in (-1, 1)]
def pendant(s, A):
    f = cord(s, A, 3.1, "dwood", .045, .86); clasp(s, (0, 3.08, f + .02)); s.lathe((0, 3.06, f + .03), [(0, .08), (.05, .12), (.18, .12), (.22, .08)], "cyan", 8, -Y)
    feather(s, (0, 2.9, f + .06), -Y, .78, "white", "blue", w=.21)
    for i in (-1, 1): feather(s, (i * .05, 2.92, f + .02), V(i * .5, -1, 0), .58, "cyan", "blue", w=.2); s.ball((i * .13, 3.2, f), .075, "gold", 7)
HEART = [(0, .17), (.12, .29), (.26, .3), (.36, .18), (.34, .0), (.2, -.19), (0, -.38), (-.2, -.19), (-.34, .0), (-.36, .18), (-.26, .3), (-.12, .29)]
def heart(s, A, k=1):
    c = V(.52 if not A else .64, 3.42, (.56 if not A else .93)); H = lambda q: [(x * q * k, y * q * k) for x, y in HEART]; slab(s, c, H(1.12), .14, "gold", .94); slab(s, c + Z * .1, H(.92), .2, "obsid", .6); C = c + Z * .2
    for a, b in (((0, .1), (.1, 0)), ((.1, 0), (-.03, -.09)), ((-.03, -.09), (.03, -.2)), ((.1, 0), (.17, .06)), ((-.03, -.09), (-.13, -.02))): s.bar(C + V(*a, 0) * k, C + V(*b, 0) * k, .045, .05, "purple")
    return c
def spiked(s, A):
    c = heart(s, A, 1.12) + Z * .02
    for x, y in HEART[1:6] + HEART[7:]: s.gem(c + V(x, y, 0) * 1.12, V(x, y + .02, .12), .36, .085, "red", 5)
    s.gem(c - Y * .4, -Y + Z * .1, .42, .1, "red", 5); [s.gem(c + V(i * .2, .12, .16) * 1.1, V(i * .3, .25, 1), .26, .085, "red", 5) for i in (-1, 1)]
def badge(s, A):
    c = V(-.52 if not A else -.64, 3.42, .57 if not A else .94)
    for i in (-1, 1): s.loft([[c + V(x, y, z) for x, y in ((i * .02, -.1), (i * .24, -.1), (i * .32, -.62), (i * .19, -.53), (i * .06, -.62))][::i] for z in (-.05, .03)], "blue")
    slab(s, c, [(np.cos(t) * r, np.sin(t) * r) for j in range(16) for t, r in [(j * TAU / 16, .36 if j % 2 else .3)]], .14, "gold", .9); s.lathe(c + Z * .04, [(0, .24), (.06, .24), (.08, .2)], "blue", 12, Z)
    for j in range(3): s.box(c + V((-.02, .02, 0)[j], -.11 + j * .09, .13), (.24, .075, .12), "gold" if j != 1 else "volt", .02)
def sky(s, A):
    z = -.58 if not A else -1.14; c = V(0, 3.35, z)
    for i in (-1, 1): s.bar((i * .55, 4.06, .45 if not A else .5), (i * .55, 4.06 if not A else 4.22, z), .16, .09, "blue"); s.bar((i * .55, 4.06 if not A else 4.22, z), (i * .12, 3.45, z), .14, .08, "blue"); s.bar((i * .55, 4.06, .45 if not A else .5), (i * .55, 3.72, .56 if not A else .92), .16, .09, "blue"); s.box((i * .55, 3.7, .57 if not A else .95), (.22, .22, .12), "gold", .04)
    with s.at(c[0], c[1], c[2] - .06, ry=90): puffs(s, (0, 0, 0), 1.15)
    set_gem(s, c - Z * .36, .15, "cyan", "gold", -Z)
    for i, side in ((-1, "Right"), (1, "Left")):
        with s.part(side + "Wing"):
            r = c + V(i * .22, .1, -.06); e = r + V(i * .62, .5, -.12); s.rod(r, e, .1, "gold", .07, 7); s.ball(r, .13, "gold", 8); s.ball(e, .09, "gold", 7)
            for k in range(5): q = k / 4; feather(s, r + (e - r) * (1 - q * .85) - Z * .015 * k, V(i * (1 - q * .55), .75 - q * 1.35, -.1), 1.25 - q * .5, "white", ("cyan", "blue")[k % 2], w=.16)

# ---- belt
def coin(s, A):
    z = .57 if not A else .9; x, y = .5, 1.68; s.box((x, 2.16, z), (.24, .2, .12), "dwood", .04)
    for k in range(3): s.torus((x, 2.1 - k * .11, z + .05), Z if k % 2 == 0 else X, .075, .028, "gold", 8, 5)
    disc(s, (x, y - .02, z + .05), .33, .13, "gold", m=16); s.torus((x, y - .02, z + .1), Z, .27, .035, "volt", 16, 5); s.rod((x, y - .04, z + .13), (x + .08, y - .22, z + .13), .03, "green", m=5)
    for t in np.arange(4) * TAU / 4 + .78: s.lathe((x + np.cos(t) * .09, y + np.sin(t) * .09, z + .1), [(0, .085), (.06, .085), (.09, .05)], "green", 7, Z)
def compass(s, A):
    z = .57 if not A else .9; x, y = -.5, 1.66; s.box((x, 2.16, z), (.24, .2, .12), "dwood", .04); [s.torus((x, 2.1 - k * .1, z + .05), Z if k % 2 == 0 else X, .07, .028, "steel", 8, 5) for k in range(2)]
    s.lathe((x, y, z + .05), [(-.09, .33), (.06, .35), (.12, .3)], "bronze2", 14, Z); s.lathe((x, y, z + .1), [(0, .27), (.06, .27), (.075, .25)], "cloth", 14, Z); s.lathe((x, y + .31, z + .05), [(0, .09), (.1, .09)], "bronze", 7)
    for t in np.arange(4) * TAU / 4: s.box((x + np.cos(t) * .22, y + np.sin(t) * .22, z + .17), (.06, .06, .05), "dwood", .01)
    with s.part("Needle"): s.lathe((x, y, z + .17), [(-.02, .05), (.08, .05)], "gold", 8, Z); d = V(.5, .85, 0); a = V(.85, -.5, 0); [s.loft([[V(x, y, z + .2) + unit(d) * k * p + unit(a) * w + Z * q for p, w in ((0, -.06), (0, .06), (.21, 0))] for q in (-.02, .03)], r) for k, r in ((1, "purple"), (-1, "steel"))]

NAMES = dict(EmberRing=ember, VampireFang=fang, QuartzEye=quartz, ObsidianHeart=heart, ThornBand=thorn, CloudBootsCharm=cloud, StormAnklet=anklet, FeatherPendant=pendant, MagnetRing=magnet, LuckyCoin=coin, MinersCompass=compass, MerchantsBadge=badge, EngineersGoggles=goggles)
FUSED = dict(SkywalkerCharm=sky, BloodfireRing=bloodfire, TreasureMagnet=treasure, SpikedHeart=spiked)
HANDS = ("EmberRing", "BloodfireRing", "MagnetRing", "TreasureMagnet")  # hands stay bare, so rings need one fit only
fit = lambda T, A: {n + ("_OverArmor" if A else ""): (lambda s, f=f: f(s, A)) for n, f in T.items() if not (A and n in HANDS)}
GROUPS = {"AllAccessories": fit(NAMES, 0), "AllFusions": fit(FUSED, 0), "AllAccessories_OverArmor": {**fit(NAMES, 1), **fit(FUSED, 1)}}
if __name__ == "__main__": export(OUT, GROUPS, 19000)
