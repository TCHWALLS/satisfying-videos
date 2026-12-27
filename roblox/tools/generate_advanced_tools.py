"""Generates the tier 2-6 tools and weapons plus the special tools (.glb). Usage: python3 generate_advanced_tools.py
Units are studs. Y runs along the handle, the hand grips at the origin, working side faces +X.
One builder per tool; each material changes the silhouette (level 0-4) as well as the colours."""
import os, sys
import numpy as np
OUT = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(OUT, ".."))
import kit
from kit import *
keep = ("wood", "dwood", "pale", "steel", "dsteel", "black", "bronze", "bronze2", "red", "white", "cloth", "teal", "cyan", "lava", "purple", "volt", "orange", "storm", "obsid", "void", "blue", "green")
pal = {k: kit.P[k] for k in keep}
pal.update(iron=((164,168,178),.45,.4,0), iron_e=((216,220,228),.5,.25,0), leather=((96,62,44),0,.85,0), stl=((104,126,158),.5,.3,0), stl_e=((210,224,242),.5,.18,0), wine=((132,44,52),0,.8,0),
           brass=((202,148,56),.5,.3,0), brass_e=((250,212,118),.5,.22,0), navy=((52,66,108),0,.75,0), hel=((66,44,50),.35,.35,0), hel_e=((255,104,30),0,.4,1), ash=((58,50,52),0,.9,0),
           rift=((66,46,108),.35,.25,0), rift_e=((196,112,255),0,.3,1), rtrim=((206,190,236),.45,.25,0), rgrip=((40,30,62),0,.8,0), pinkg=((255,150,226),0,.4,1))
kit.P.clear(); kit.P.update(pal); kit.ROWS[:] = list(pal)
#            level, body, edge, trim, inlay glow, grip, shaft, gem
MATS = {"Iron": (0, "iron", "iron_e", "dsteel", None, "leather", "wood", "steel"), "Steel": (1, "stl", "stl_e", "bronze2", None, "wine", "dwood", "bronze2"),
        "Thunderbrass": (2, "brass", "brass_e", "storm", "cyan", "navy", "dwood", "cyan"), "Hellsteel": (3, "hel", "hel_e", "dsteel", "lava", "ash", "black", "lava"),
        "Riftmetal": (4, "rift", "rift_e", "rtrim", "pinkg", "rgrip", "void", "purple")}

def plate(s, st, row, **k):
    """Blade skinned through stations: centre, width dir, thickness dir, half width -/+, half thickness, edge thickness."""
    s.loft([[c - a * w + b * e, c - a * w * .5 + b * t, c + a * v * .5 + b * t, c + a * v + b * e, c + a * v - b * e, c + a * v * .5 - b * t, c - a * w * .5 - b * t, c - a * w - b * e] for c, a, b, w, v, t, e in st], row, **k)
def layered(s, st, M, inlay=(1, -1), core=.7):
    """Thin bright cutting edge, thicker body, and a glowing line down the middle for the magic metals."""
    plate(s, [(c, a, b, w, v, t * .5, .012) for c, a, b, w, v, t, e in st], M[2]); plate(s, [(c, a, b, w * core, v * core, t, t * .45) for c, a, b, w, v, t, e in st], M[1])
    if M[4]: plate(s, [(c, a, b, max(w * .16, .012), max(v * .16, .012), t * 1.2 + .012, t * 1.1 + .012) for c, a, b, w, v, t, e in st[inlay[0]:inlay[1]]], M[4])
def gems(s, c, r, z, row):
    for k in (-1, 1): s.lathe(V(*c) + Z * k * (z - .06), [(0, r), (.1, r), (.17, r * .5)], row, 6, Z * k)
def handle(s, M, lo, hi, r=.15, grip=.55):
    L, body, edge, trim, glow, gr, shaft, gem = M
    s.rod((0, lo + .1, 0), (0, hi, 0), r, shaft, r * .95); s.lathe((0, -grip, 0), [(0, r * 1.15), (.3, r * 1.32), (grip, r * 1.2), (grip * 2 - .3, r * 1.32), (grip * 2, r * 1.15)], gr, 8)
    for i in range(4): y = -grip * .75 + i * grip * .5; s.lathe((0, y - .03, 0), [(0, r * 1.36), (.06, r * 1.36)], shaft if L != 3 else "hel", 8)
    for y in (-grip, grip): s.lathe((0, y - .07, 0), [(0, r * 1.35), (.03, r * 1.55), (.11, r * 1.55), (.14, r * 1.35)], trim, 8)
    if L >= 2: s.lathe((0, hi - .75, 0), [(0, r * 1.2), (.05, r * 1.35), (.1, r * 1.2)], glow, 8)
    pommel(s, M, lo, r)
def pommel(s, M, lo, r):
    L, body, edge, trim, glow, gr, shaft, gem = M
    if L == 0: s.lathe((0, lo - .1, 0), [(0, r * .9), (.08, r * 1.45), (.24, r * 1.45), (.3, r * 1.1)], body, 8)
    elif L == 1: s.lathe((0, lo - .16, 0), [(0, r * .5), (.12, r * 1.6), (.22, r * 1.6), (.36, r)], trim, 8)
    elif L == 2: s.lathe((0, lo - .06, 0), [(0, r * 1.5), (.1, r * 1.7), (.26, r)], trim, 8); s.lathe((0, lo - .34, 0), [(0, .02), (.14, r * 1.1), (.32, r * 1.1)], glow, 6)
    elif L == 3: s.lathe((0, lo - .04, 0), [(0, r * 1.6), (.12, r * 1.8), (.28, r)], body, 6); s.gem((0, lo + .02, 0), -Y, .55, r * .95, trim, 5); [s.gem((np.cos(a) * r, lo + .06, np.sin(a) * r), V(np.cos(a), -.5, np.sin(a)), .32, .07, trim, 4) for a in np.arange(4) * TAU / 4]
    else: s.lathe((0, lo - .04, 0), [(0, r * 1.5), (.12, r * 1.6), (.26, r)], trim, 6); s.gem((0, lo + .04, 0), -Y, .52, r * 1.2, gem, 6); [s.gem((x * r * .8, lo, 0), V(x * .7, -1, 0), .3, .08, "pinkg", 5) for x in (-1, 1)]
def collar(s, M, y, w, h, z, cap=True):
    """Block that holds the head on the handle."""
    L, body, edge, trim, glow, gr, shaft, gem = M
    s.box((0, y, 0), (w * 2, h * 2, z * 2), trim if L in (2, 4) else body, .07); gems(s, (0, y, 0), .13 if L < 2 else .17, z + .03, gem)
    if L in (1, 3): [s.box((i * w * .82, y, 0), (.1, h * 2 + .08, z * 2 + .08), trim, .02) for i in (-1, 1)]
    if cap:
        s.lathe((0, y + h - .05, 0), [(0, .2), (.2, .2), (.27, .12)], trim, 8)
        if L == 2: s.lathe((0, y + h + .15, 0), [(0, .1), (.1, .13), (.24, .04)], glow, 6)
        if L == 3: s.gem((0, y + h + .1, 0), Y, .5, .13, trim, 5)
        if L == 4: s.gem((0, y + h + .1, 0), Y, .55, .16, gem, 6)

def pickaxe(s, M):
    L = M[0]; handle(s, M, -1.1, 3.0); W = (1.8, 1.95, 2.0, 2.05, 2.15)[L]; C = (.45, .7, .55, .6, .85)[L]; st = []
    for x in np.linspace(-1, 1, 15):
        q = abs(x); y = 2.76 - C * q ** 2; up = np.cross(Z, unit(V(1, -np.sign(x) * q * C * 2 / W, 0))); h = (.27, .24, .27, .3, .27)[L] * (1 - q ** 2.2) + .025; jag = 0
        if L == 2: jag = .09 * (1 if int(round(q * 7)) % 2 else -1) * (0 < q < .95)
        if L == 3: h *= 1.18 if int(round(q * 7)) % 2 else .86
        st.append((V(x * W, y, 0) + up * jag, up, Z, h, h, .17 * (1 - q ** 2.6) + .02, 0))
    layered(s, st, M, (1, -1)); collar(s, M, 2.76, .32, .38, .26)
    if L == 1: [s.box((i * .75, 2.76 - C * .15, 0), (.14, .5, .4), M[3], .03, rz=-i * 17) for i in (-1, 1)]
    if L == 3: [s.gem((i * x * W, 2.8 - C * x * x, 0), V(i * .35, 1, 0), .55 - x * .3, .12, M[3], 5) for i in (-1, 1) for x in (.32, .55)]
    if L == 4: [s.gem((i * x * W, 2.8 - C * x * x, 0), V(i * .5, 1, 0), .6 - x * .4, .12, M[7], 6) for i in (-1, 1) for x in (.3, .48)]

def axe(s, M):
    L = M[0]; handle(s, M, -1.1, 2.95); c = 2.45
    lo, hi, X0 = ((.82, .66, 1.25), (1.2, .6, 1.3), (.95, .88, 1.3), (1.0, .95, 1.3), (1.15, 1.1, 1.35))[L]
    def bit(k=1):
        f = lambda x, l, h, t: (V(x, c, 0), Y, Z, l, h, t, t * .5)
        plate(s, [f(.2, .3, .3, .19), f(.45 * k, .25, .27, .14), f(.8 * k, .25 + lo * .2, .24 + hi * .2, .11), f(1.05 * k, .1 + lo * .62, .1 + hi * .6, .085), f(X0 * k, lo * .96, hi * .96, .06)], M[1])
        ks = np.linspace(-1, 1, 13); cut = []
        for i, q in enumerate(ks):
            j = (.09 if i % 2 else -.03) if L == 3 and abs(q) < .95 else (.07 * (1 if i % 4 < 2 else -1)) if L == 2 and abs(q) < .9 else 0
            cut.append((V(X0 * k + (.32 if L != 4 else .42) * (1 - q * q) - .02 + j, c + (hi if q > 0 else lo) * q * 1.1, 0), X, Z, .3 * (1 - q * q) + .1, .02, .07, .01))
        plate(s, cut, M[2])
        if M[4]: plate(s, [(V(X0 * k - .28 + .3 * (1 - q * q), c + (hi if q > 0 else lo) * q * .72, 0), X, Z, .045, .045, .12, .11) for q in np.linspace(-1, 1, 9)], M[4])
        elif L == 1: s.rod((X0 * k - .12, c - .45, -.1), (X0 * k - .12, c - .45, .1), .09, M[3], m=8)
    bit()
    if L in (3, 4):
        with s.at(ry=180): bit(.86)
    elif L == 2:
        s.rod((-.2, c, 0), (-.95, c, 0), .15, "storm"); [s.torus((-.42 - i * .19, c, 0), X, .2, .06, M[4] if i % 2 else M[1], 10, 5) for i in range(3)]; s.ball((-1.0, c, 0), .2, M[4], 7)
    else: s.box((-.5, c, 0), (.5, .52 - .1 * L, .4), M[1], .08); (s.gem((-.65, c, 0), -X, .6, .17, M[2], 4) if L else None)
    collar(s, M, c, .3, .4, .25)

def shovel(s, M):
    L = M[0]; handle(s, M, -1.5, 2.5, .15, .6); y0 = 2.35
    prof = [((0, .3), (.12, .62), (.6, .66), (.85, .5), (1, .04)), ((0, .25), (.12, .6), (.55, .7), (.85, .42), (1, .03)), ((0, .3), (.1, .72), (.35, .6), (.42, .74), (.72, .56), (.78, .66), (1, .03)),
            ((0, .35), (.1, .74), (.3, .62), (.36, .76), (.55, .6), (.61, .7), (.78, .5), (.84, .56), (1, .03)), ((0, .25), (.12, .8), (.28, .62), (.65, .78), (.88, .42), (1, .02))][L]; H = (1.6, 1.75, 1.8, 1.9, 2.0)[L]
    layered(s, [(V(0, y0 + q * H, .13 * (1 - (2 * q - 1) ** 2)), X, Z, w, w, .085 * min(1, w * 4), 0) for q, w in prof], M, (1, -1), .8)
    s.lathe((0, y0 - .45, 0), [(0, .2), (.05, .25), (.5, .23), (1.0, .1)], M[3], 8); gems(s, (0, y0 - .12, 0), .12, .25, M[7])
    if L == 3: [s.gem((i * .6, y0 + .22, 0), V(i, .1, 0), .42, .12, M[3], 5) for i in (-1, 1)]
    if L == 4: [s.gem((i * .62, y0 + .28, 0), V(i, .5, 0), .45, .13, M[7], 6) for i in (-1, 1)]

def hoe(s, M):
    L = M[0]; handle(s, M, -1.1, 2.95); W = (.62, .7, .74, .78, .84)[L]
    path = [(.2, 2.78, .2, .12), (.5, 2.78, .2, .1), (.85, 2.68, W * .45, .085), (1.1, 2.44, W * .85, .07), (1.24, 2.1, W, .055), (1.3, 1.72, W * 1.02, .04), (1.31, 1.52, W * .98, .015)]; st = []
    for i, (x, y, w, t) in enumerate(path): p, q = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]; d = unit(V(q[0] - p[0], q[1] - p[1], 0)); st.append((V(x, y, 0), Z, np.cross(d, Z), w, w, t, t * .7))
    plate(s, st, [M[1]] * 5 + [M[2]])
    if M[4]: plate(s, [(c, a, b, .06, .06, t + .03, t + .02) for c, a, b, w, v, t, e in st[1:-1]], M[4])
    if L == 1: s.box((1.02, 2.5, 0), (.2, .16, W * 1.75), M[3], .04, rz=-45)
    if L >= 2: [s.gem((1.29, 1.62, k * W * .82), -Y + X * .05, .45, .13, M[2], 5) for k in ((-1, 0, 1) if L > 2 else (-1, 1))]
    collar(s, M, 2.78, .28, .27, .23); s.box((-.42, 2.78, 0), (.4, .36, .34), M[1], .07)
    if L == 3: s.gem((-.55, 2.78, 0), -X, .5, .14, M[3], 5)
    if L == 4: s.gem((-.55, 2.78, 0), -X, .55, .16, M[7], 6)

BLADE = [[(0, .9, .9), (.08, 1, 1), (.7, .95, .95), (.88, .7, .7), (1, .04, .04)], [(0, .78, .78), (.05, 1, 1), (.3, .8, .8), (.68, .9, .9), (.86, .6, .6), (1, .03, .03)],
         [(0, .85, .85), (.28, .98, .8), (.34, .68, 1.12), (.58, .82, .86), (.64, 1.08, .62), (.86, .62, .56), (1, .03, .03)],
         [(0, .8, .8), (.1, 1.2, 1.2), (.15, .85, .85), (.3, 1.18, 1.18), (.35, .84, .84), (.5, 1.12, 1.12), (.55, .8, .8), (.7, 1.0, 1.0), (.75, .72, .72), (1, .03, .03)],
         [(0, .6, .6), (.07, 1.15, 1.15), (.18, .74, .74), (.58, 1.14, 1.14), (.82, .72, .72), (1, .02, .02)]]
def sword(s, M, H=3.6, W=.3, g=.95, gl=.42, r=.15):
    """Sword family: blade length, blade half width, guard half width, grip half length."""
    L, body, edge, trim, glow, gr, shaft, gem = M; y = gl + .14
    s.lathe((0, -gl - .05, 0), [(0, r * 1.05), (.2, r * 1.25), (gl, r * 1.1), (gl * 2, r * 1.2), (gl * 2 + .1, r * 1.1)], gr, 8); n = max(3, int(gl * 6))
    for i in range(n): s.lathe((0, -gl + .08 + i * (gl * 2 - .16) / (n - 1) - .025, 0), [(0, r * 1.36), (.05, r * 1.36)], shaft if L < 2 else trim, 8)
    pommel(s, M, -gl - .22, r * 1.05); k = g / .95; bar = lambda pts, t=.13: plate(s, [(V(x, y + dy, 0), Y, Z, h, h, t * (1 if abs(x) < g * .9 else .7), t * .6) for x, dy, h in pts], trim if L in (1, 2, 4) else body)
    if L == 0: bar([(-g, 0, .1), (-g * .9, 0, .14), (0, 0, .13), (g * .9, 0, .14), (g, 0, .1)])
    elif L == 1: bar([(x * g, .22 * abs(x) ** 2 * k, h) for x, h in ((-1.05, .05), (-.92, .15), (-.5, .09), (0, .16), (.5, .09), (.92, .15), (1.05, .05))])
    elif L == 2:
        bar([(x * g, dy * k, h) for x, dy, h in ((-1.1, .42, .02), (-.8, .12, .1), (-.62, .2, .09), (-.3, 0, .13), (0, 0, .18), (.3, 0, .13), (.62, .2, .09), (.8, .12, .1), (1.1, .42, .02))]); [s.ball((i * .62 * g, y + .2 * k, 0), .15, glow, 7) for i in (-1, 1)]
    elif L == 3:
        bar([(x * g, dy * k, h) for x, dy, h in ((-1.05, -.3, .02), (-.85, -.04, .11), (-.4, .04, .13), (0, 0, .2), (.4, .04, .13), (.85, -.04, .11), (1.05, -.3, .02))], .16); [s.gem((i * .5 * g, y + .08, 0), V(i * .5, 1, 0), .5 * k, .11, "dsteel", 5) for i in (-1, 1)]
    else:
        bar([(x * g, dy * k, h) for x, dy, h in ((-1.05, .5, .02), (-.95, .2, .1), (-.55, -.02, .12), (0, 0, .2), (.55, -.02, .12), (.95, .2, .1), (1.05, .5, .02))]); [s.gem((i * .55 * g, y - .02, 0), V(i * .45, -1, 0), .42 * k, .11, gem, 6) for i in (-1, 1)]
    gems(s, (0, y, 0), .13 + .02 * L, .15, gem)
    layered(s, [(V(0, y + .08 + q * H, 0), X, Z, w * W, v * W, (.1 + W * .06) * min(1, (1.02 - q) * 5), 0) for q, w, v in BLADE[L]], M, (0, -1), .66)
    if L < 2: plate(s, [(V(0, y + .1 + q * H, 0), X, Z, w, w, .1 + W * .06 + .02, .1 + W * .06 + .015) for q, w in ((0, W * .2), (.55, W * .15), (.7, .012))], trim if L else edge)
def greatsword(s, M): sword(s, M, 4.7, .5, 1.25, .7, .17)
def dagger(s, M): sword(s, M, 1.65, .24, .55, .36, .13)

def spear(s, M):
    L, body, edge, trim, glow, gr, shaft, gem = M; handle(s, M, -3.0, 3.0, .12, .6); y = 3.0
    s.lathe((0, y - .5, 0), [(0, .15), (.06, .21), (.4, .18), (.75, .1)], trim, 8); [s.lathe((0, -1.6 + i * 3.4, 0), [(0, .13), (.04, .17), (.16, .17), (.2, .13)], trim, 8) for i in (0, 1)]
    layered(s, [(V(0, y + q * (1.5 + .12 * L), 0), X, Z, w, v, .11 * min(1, (1.02 - q) * 4), 0) for q, w, v in [(a, b * (.36 if L != 4 else .4), c * (.36 if L != 4 else .4)) for a, b, c in ([(0, .35, .35), (.2, 1, 1), (.45, .85, .85), (1, .02, .02)], [(0, .3, .3), (.25, 1.05, 1.05), (.5, .7, .7), (1, .02, .02)], BLADE[2], BLADE[3], [(0, .3, .3), (.2, 1.25, 1.25), (.32, .75, .75), (.55, .95, .95), (1, .02, .02)])[L]]], M, (0, -1), .66)
    if L == 1: s.box((0, y - .15, 0), (1.0, .14, .16), trim, .05)
    if L == 2: [(s.bar((i * .1, y - .2, 0), (i * .5, y - .05, 0), .12, .14, trim), s.gem((i * .48, y - .1, 0), V(i * .1, 1, 0), .8, .1, glow, 4)) for i in (-1, 1)]
    if L == 3: [s.gem((i * .1, y - .2, 0), V(i, .6 * j, 0), .7, .12, trim, 5) for i in (-1, 1) for j in (1, -.6)]
    if L == 4: [s.gem((i * .1, y - .15, 0), V(i, .9, 0), .75, .13, gem, 6) for i in (-1, 1)]
    gems(s, (0, y - .22, 0), .11, .19, gem)
    s.lathe((0, y - .95, 0), [(0, .14), (.05, .19), (.3, .19), (.35, .14)], "red" if L < 2 else gr, 8)

def warhammer(s, M):
    L, body, edge, trim, glow, gr, shaft, gem = M; handle(s, M, -1.4, 3.3, .18, .65); c = 3.2; R = (.6, .6, .66, .72, .7)[L]
    prof = [(-1.15, R * .88), (-1.05, R), (-.75, R), (-.62, R * .72), (.62, R * .72), (.75, R), (1.05, R), (1.15, R * .88)]
    s.lathe((0, c, 0), prof, [edge if L < 3 else body, body, body, body, body, body, edge if L < 3 else body], 8, X)
    if L != 4: s.lathe((0, c, 0), [(-.3, R * .8), (-.22, R * .92), (.22, R * .92), (.3, R * .8)], trim, 8, X)
    if L == 0: [s.lathe((i * .9, c, 0), [(-.05, R * 1.04), (.05, R * 1.04)], trim, 8, X) for i in (-1, 1)]
    if L == 1: [s.lathe((i * .68, c, 0), [(-.07, R * .96), (.07, R * .96)], trim, 8, X) for i in (-1, 1)]; s.gem((0, c + .4, 0), Y, .75, .18, edge, 4)
    if L == 2:
        [s.torus((i * x, c, 0), X, R * .78, .07, glow, 14, 5) for i in (-1, 1) for x in (.42, .56)]; [s.lathe((i * 1.13, c, 0), [(0, R * .55), (.06, R * .5)], glow, 8, X * i) for i in (-1, 1)]; [s.gem((i * .9, c + R * .85, 0), Y + X * i * .2, .5, .13, trim, 4) for i in (-1, 1)]
    if L == 3:
        for i in (-1, 1): s.lathe((i * .9, c, 0), [(-.06, R * 1.03), (.06, R * 1.03)], glow, 8, X); s.lathe((i * 1.13, c, 0), [(0, R * .7), (.05, R * .66)], glow, 8, X * i); s.gem((i * 1.1, c, 0), X * i, .5, .22, trim, 5); [s.gem((i * 1.1, c + R * .55 * np.sin(a), R * .55 * np.cos(a)), X * i, .32, .13, trim, 5) for a in np.arange(4) * TAU / 4 + .78]
        s.gem((0, c + .5, 0), Y, .7, .2, trim, 5)
    if L == 4:
        [s.gem((i * 1.0, c + R * .5 * np.sin(a) * (k > 0), R * .5 * np.cos(a) * (k > 0)), X * i + (Y * np.sin(a) + Z * np.cos(a)) * .22 * (k > 0), .75 - .25 * (k > 0), .3 if not k else .2, gem if k % 2 == 0 else "pinkg", 6) for i in (-1, 1) for k in range(6) for a in [k * TAU / 5]]
        s.lathe((0, c, 0), [(-.45, R * .8), (-.35, R * .95), (.35, R * .95), (.45, R * .8)], trim, 8, X); [s.torus((i * .56, c, 0), X, R * .78, .06, glow, 14, 5) for i in (-1, 1)]; s.gem((0, c + .5, 0), Y, .7, .2, gem, 6)
    gems(s, (0, c, 0), .2, R * .92, gem)

def bow(s, M):
    L, body, edge, trim, glow, gr, shaft, gem = M; H = 2.35 + .08 * L; ys = np.linspace(-1, 1, 23); st = []; P = []
    for q in ys:
        a = abs(q); x = .12 - 1.0 * a ** 2 + (.75 + .1 * L) * max(0, a - .72) ** 1.5 * 4
        if L == 2: x += .07 * (1 if int(round(a * 11)) % 2 else -1) * (.25 < a < .9)
        P.append(V(x, q * H, 0))
    for i, (q, p) in enumerate(zip(ys, P)):
        a = abs(q); d = unit(P[min(i + 1, 22)] - P[max(i - 1, 0)]); w = (.17 + .02 * L) * (1 - a ** 2.5) + .05
        if L == 3 and .2 < a < .95: w *= 1.3 if int(round(a * 11)) % 2 else .85
        st.append((p, np.cross(d, Z), Z, w, w, .1 * (1 - a * .5), 0))
    layered(s, st, M, (1, -1), .74); s.lathe((.12, -.45, 0), [(0, .19), (.1, .23), (.45, .2), (.8, .23), (.9, .19)], gr, 8); [s.lathe((.12, y - .05, 0), [(0, .25), (.1, .25)], trim, 8) for y in (-.45, .45)]
    for k in (0, 1):
        i = 2 if not k else 20; p = P[i]; s.lathe(p - Y * .07, [(0, .13), (.14, .13)], trim, 8); sg = 1 if k else -1
        if L >= 2: gems(s, P[11 + sg * 5], .1, .12, gem)
        if L == 1: s.box(P[11 + sg * 4], (.36, .12, .26), trim, .03, rz=-sg * 20)
        if L == 3: [s.gem(P[11 + sg * j] + X * .1, V(1, sg * .5, 0), .4, .09, trim, 5) for j in (4, 6, 8)]
        if L == 4: [s.gem(P[11 + sg * j] + X * .08, V(1, sg * .7, 0), .5 - .04 * j, .1, gem if j % 2 else "pinkg", 6) for j in (3, 5, 7)]
    with s.part("String"): s.rod(P[2], P[20], .028, glow or "cloth", m=5)

def arrow(s, M):
    L, body, edge, trim, glow, gr, shaft, gem = M; s.rod((0, -1.35, 0), (0, 1.15, 0), .06, shaft if L != 0 else "pale", m=7); s.lathe((0, .88, 0), [(0, .07), (.04, .11), (.25, .1), (.3, .07)], trim, 7); s.lathe((0, -1.42, 0), [(0, .05), (.03, .09), (.14, .09)], trim, 7)
    layered(s, [(V(0, 1.05 + q * .75, 0), X, Z, w * .22, w * .22, .06 * min(1, (1.02 - q) * 4), 0) for q, w in ([(0, .3), (.2, 1), (1, .03)], [(0, .3), (.12, 1.15), (.4, .7), (1, .03)], [(0, .4), (.15, 1.1), (.35, .6), (.45, .85), (1, .03)], [(0, .4), (.1, 1.3), (.25, .75), (.4, 1.0), (.5, .6), (1, .03)], [(0, .3), (.2, 1.3), (.32, .8), (1, .03)])[L]], M, (0, -1), .62)
    for k in range(3):
        a = k * TAU / 3 + .5; d = V(np.cos(a), 0, np.sin(a)); n = np.cross(Y, d); plate(s, [(d * (.03 + w / 2) + Y * y, d, n, w / 2 + .03, w / 2, .016, .008) for y, w in ((-1.28, .16), (-1.16, .27), (-.82, .23), (-.5, .03))], ("white", "red", "blue", "lava", "purple")[L] if k else ("red", "white", "volt", "black", "rtrim")[L])

# ---------------------------------------------------------------- one-off tools
def rod_(s):  # fishing rod: cork grip, reel, bent tip, line and bobber
    s.lathe((0, -1.0, 0), [(0, .12), (.06, .17), (.3, .15), (1.2, .13), (1.6, .15), (1.7, .11)], "pale", 8); [s.lathe((0, y, 0), [(0, .18), (.08, .18)], "bronze2", 8) for y in (-1.02, .62)]
    P = [V(.95 * q ** 2.4, .65 + 4.6 * q, 0) for q in np.linspace(0, 1, 9)]; [s.rod(p, q, .1 - .009 * i, "dwood", .091 - .009 * i, 7) for i, (p, q) in enumerate(zip(P, P[1:]))]; [s.torus(P[i] + X * .11, unit(P[i] - P[i - 1]), .07, .022, "bronze2", 9, 5) for i in (2, 4, 6, 8)]; [s.lathe(P[i] - Y * .05, [(0, .115), (.1, .115)], "red", 7) for i in (2, 4, 6)]
    s.box((.24, .35, 0), (.3, .5, .16), "bronze", .04)
    with s.part("Reel"): s.lathe((.48, .35, -.2), [(0, .3), (.06, .3), (.07, .2), (.33, .2), (.34, .3), (.4, .3)], ["bronze2", "bronze2", "white", "bronze2", "bronze2"], 10, Z); s.bar((.48, .35, .24), (.48, .72, .24), .07, .07, "steel"); s.rod((.48, .7, .2), (.48, .7, .42), .07, "dwood")
    t = P[8] + X * .13
    with s.part("Line"): s.rod(t + Y * .02, t - Y * 2.3, .018, "white", m=5); s.lathe(t - Y * 2.2, [(-.2, .06), (-.08, .17), (.05, .17)], "white", 8); s.lathe(t - Y * 2.2, [(.05, .17), (.16, .12), (.26, .03)], "red", 8); s.rod(t - Y * 2.3, t - Y * 2.75, .018, "white", m=5); s.torus(t - Y * 2.88 + X * .02, Z, .12, .03, "steel", 10, 5, .3, 1.05)
def net(s):
    s.rod((0, -1.5, 0), (0, 2.4, 0), .13, "wood"); s.lathe((0, -.6, 0), [(0, .16), (.6, .18), (1.2, .16)], "blue", 8); [s.lathe((0, y, 0), [(0, .19), (.1, .19)], "bronze2", 8) for y in (-.65, .55, -1.55, 2.2)]; c = V(0, 3.3, 0); R = 1.0
    s.torus(c, Z, R, .09, "bronze", 20, 6); n = 12; pt = lambda k, j: c + V(np.cos(k * TAU / n), np.sin(k * TAU / n), 0) * R * (1 - (j / 4) ** 2 * .92) + V(0, 0, -1) * j * .4 + V(0, -.12, 0) * j
    for j in range(4):
        for k in range(n): s.rod(pt(k, j), pt(k + (1 if j % 2 else 0), j + 1), .03, "white", m=4); s.rod(pt(k, j + 1), pt(k + 1, j + 1), .03, "white", m=4)
def wrench(s):  # links machines and copies settings
    s.box((0, .3, 0), (.42, 3.0, .24), "bronze", .08); s.lathe((0, -.6, 0), [(0, .27), (.08, .31), (1.12, .31), (1.2, .27)], "red", 8); [s.box((0, y, 0), (.52, .1, .36), "bronze2", .03) for y in (-.66, .66)]; s.box((0, 1.25, 0), (.18, .7, .3), "cyan", .04)
    s.torus((0, -1.35, 0), Z, .3, .13, "bronze2", 14, 6); s.lathe((0, 2.0, 0), [(-.2, .42), (-.12, .52), (.12, .52), (.2, .42)], "bronze2", 10, Z); gems(s, (0, 2.0, 0), .17, .22, "cyan")
    for i in (-1, 1): plate(s, [(V(x * i, y, 0), unit(V(i, .0, 0)), Z, w, w, .17, .13) for x, y, w in ((.3, 2.0, .2), (.52, 2.35, .2), (.56, 2.7, .19), (.48, 3.0, .12))], "bronze2")
def grapple(s):
    s.box((0, 0, 0), (.36, 1.1, .34), "leather", .1); s.box((0, -.6, 0), (.46, .16, .44), "bronze2", .05); s.box((.1, .85, 0), (.8, .75, .56), "dsteel", .1); s.box((.36, .35, 0), (.1, .42, .12), "bronze2", .03)
    s.torus((.42, .08, 0), Z, .2, .05, "bronze2", 10, 5); s.rod((.1, 1.15, 0), (.1, 2.3, 0), .2, "steel"); s.lathe((.1, 2.1, 0), [(0, .2), (.05, .28), (.2, .28), (.25, .22)], "bronze2", 8)
    with s.part("Drum"): s.lathe((-.45, .9, -.3), [(0, .42), (.08, .42), (.09, .32), (.51, .32), (.52, .42), (.6, .42)], ["bronze", "bronze", "cloth", "bronze", "bronze"], 10, Z)
    with s.part("Hook"):
        s.rod((.1, 2.2, 0), (.1, 2.9, 0), .11, "steel"); s.lathe((.1, 2.75, 0), [(0, .12), (.08, .2), (.22, .2), (.32, .08)], "bronze2", 8)
        for k in range(3):
            a = k * TAU / 3; d = V(np.cos(a), 0, np.sin(a)); q = [V(.1, 2.9, 0), V(.1, 3.15, 0) + d * .4, V(.1, 3.0, 0) + d * .75, V(.1, 2.6, 0) + d * .85]; [s.rod(p, e, .085, "steel", .085 if i < 2 else .01, 6) for i, (p, e) in enumerate(zip(q, q[1:]))]; [s.ball(p, .095, "steel", 6) for p in q[1:3]]
def staff(kind):
    shaft, trim, gem, gem2 = {"Glow": ("dwood", "bronze2", "teal", "white"), "Storm": ("storm", "brass", "cyan", "white"), "Ember": ("black", "hel", "lava", "volt"), "Void": ("void", "rtrim", "purple", "pinkg")}[kind]
    def f(s):
        s.rod((0, -2.3, 0), (0, 2.6, 0), .13, shaft, .12); s.lathe((0, -.6, 0), [(0, .16), (.3, .19), (.6, .17), (.9, .19), (1.2, .16)], dict(Glow="leather", Storm="navy", Ember="ash", Void="rgrip")[kind], 8)
        for y in (-.65, .6, 1.5): s.lathe((0, y, 0), [(0, .15), (.03, .2), (.1, .2), (.13, .15)], trim, 8)
        s.lathe((0, -2.4, 0), [(0, .04), (.15, .18), (.4, .15)], trim, 8); s.lathe((0, 2.45, 0), [(0, .14), (.12, .3), (.24, .34), (.32, .22)], trim, 8); c = V(0, 3.35, 0)
        if kind == "Glow":  # mushroom lantern
            s.lathe((0, 2.6, 0), [(0, .16), (.6, .13), (.75, .2)], "pale", 8); s.lathe((0, 3.25, 0), [(0, .85), (.08, .9), (.4, .68), (.65, .3), (.72, .05)], gem, 10); [s.lathe(V(np.cos(a) * r, y, np.sin(a) * r), [(-.06, .12), (.05, .09)], "white", 6, V(np.cos(a), 1.1, np.sin(a))) for a, r, y in ((.3, .62, 3.72), (1.9, .55, 3.78), (3.3, .64, 3.7), (4.7, .5, 3.82), (5.6, .7, 3.62))]; [s.gem((np.cos(a) * .2, 2.65, np.sin(a) * .2), V(np.cos(a), .9, np.sin(a)), .5, .09, gem, 5) for a in (0, 2.1, 4.2)]
        elif kind == "Storm":  # orb held in a tuning fork of brass prongs
            for k in range(4):
                a = k * TAU / 4; d = V(np.cos(a), 0, np.sin(a)); q = [Y * 2.65 + d * .2, Y * 2.95 + d * .62, Y * 3.55 + d * .66, Y * 4.15 + d * .3]; [s.rod(p, e, .085, trim, .085 if i < 2 else .015, 6) for i, (p, e) in enumerate(zip(q, q[1:]))]; [s.ball(p, .095, trim, 6) for p in q[1:3]]; s.rod(q[2], c + d * .4, .035, "white", m=5)
            s.rod((0, 2.7, 0), (0, 3.0, 0), .1, trim); s.ball(c, .46, gem, 10)
        elif kind == "Ember":  # claw of black horns around a burning core
            for k in range(5):
                a = k * TAU / 5; d = V(np.cos(a), 0, np.sin(a)); q = [Y * 2.6 + d * .2, Y * 2.95 + d * .55, Y * 3.5 + d * .62, Y * 4.05 + d * .28]; [s.rod(p, e, (.13, .12, .1)[i], trim, (.12, .1, .01)[i], 5) for i, (p, e) in enumerate(zip(q, q[1:]))]
            s.lathe((0, 2.7, 0), [(0, .25), (.35, .46), (.7, .36), (1.5, .02)], gem, 7); [s.gem(V(np.cos(a) * .22, 3.0, np.sin(a) * .22), V(np.cos(a) * .25, 1, np.sin(a) * .25), 1.0, .15, "volt", 5) for a in (.6, 2.7, 4.8)]
        else:  # crescent with a rift crystal locked in the middle
            plate(s, [(c + V(np.cos(a), np.sin(a), 0) * .82, V(np.cos(a), np.sin(a), 0), Z, w, w, .1, .05) for a, w in zip(np.radians(np.linspace(-240, 60, 15)), .2 * np.sin(np.linspace(.12, np.pi - .12, 15)))], trim); s.gem(c - Y * .75, Y, 1.75, .3, gem, 6); [s.gem(c - Y * .55, V(i * .55, 1, 0), .8, .17, gem2, 6) for i in (-1, 1)]; [s.gem(c + V(i * .72, -.5, 0), V(i, -.45, 0), .45, .11, gem, 6) for i in (-1, 1)]
    return f

KINDS = dict(Pickaxe=pickaxe, Axe=axe, Shovel=shovel, Hoe=hoe, Sword=sword, Greatsword=greatsword, Dagger=dagger, Spear=spear, WarHammer=warhammer, Bow=bow, Arrow=arrow)
GROUPS = {f"All{m}Tools": {f"{m}_{k}": (lambda s, f=f, M=M: f(s, M)) for k, f in KINDS.items()} for m, M in MATS.items()}
GROUPS["AllSpecialTools"] = {"FishingRod": rod_, "BugNet": net, "Wrench": wrench, "GrapplingHook": grapple, "Staff_Glow": staff("Glow"), "Staff_Storm": staff("Storm"), "Staff_Ember": staff("Ember"), "Staff_Void": staff("Void")}
if __name__ == "__main__": export(OUT, GROUPS, 12000)
