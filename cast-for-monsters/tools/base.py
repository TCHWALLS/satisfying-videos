"""Player base: one plot with six tank pads, and the ten tank levels that go on them.
Tank space: x across, y up from the pad, z=0 is the front glass and +z runs back. Level n holds n+2 fish."""
from zones import *
import creatures
LEVELS = [('Starter Tank', 0), ('Bubble Box', 500), ('Reef Tank', 5e3), ('Castle Tank', 6e4), ('Treasure Vault', 7.5e5),
          ('Volcano Tank', 1e7), ('Crystal Temple', 1.5e8), ('Shipwreck Tank', 2.5e9), ('Kraken\'s Grip', 4e10), ('Monster Pond', 7.5e11)]

class Tank(Zone):
    def __init__(s, n, size, W, D, H, y0, top=30, side=8, front=6):
        Vox.__init__(s, f'Tank{n}', size, (-W//2-side, W//2+side), (0, y0+H+top), (-front, D+side)); s.static = True; s.r = random.Random(n); s.used = []; s.panes = []
        s.W, s.D, s.H, s.y0, s.level = W, D, H, y0, n
    def pane(s, kind, lo, hi): s.panes.append(dict(kind=kind, lo=[round(v*s.size, 3) for v in lo], hi=[round(v*s.size, 3) for v in hi]))
    def tank(s, post, rim, gravel, back, t=2, base=None, fill=.88):
        """slab, gravel, back wall, corner posts and top rim, with glass and water between them"""
        W, D, H, y = s.W/2, s.D, s.H, s.y0; B = lambda a, b, c: s.box(a, b, c, m=False)
        B((-W-t, y-3, -t), (W+t, y, D+t), base or rim); s.box((-W, y, 0), (W, y+2, D), s.mixc(gravel, .35, s.level), m=False); B((-W-t, y, D), (W+t, y+H, D+t), back)
        for x in (-W-t, W): B((x, y, -t), (x+t, y+H, 0), post); B((x, y, D), (x+t, y+H, D+t), post)
        for a, b in (((-W-t, -t), (W+t, 0)), ((-W-t, D), (W+t, D+t)), ((-W-t, -t), (-W, D+t)), ((W, -t), (W+t, D+t))): B((a[0], y+H, a[1]), (b[0], y+H+2, b[1]), rim)
        g = .35; s.pane('glass', (-W, y, -t/2-g), (W, y+H, -t/2+g)); s.pane('glass', (-W-t/2-g, y, 0), (-W-t/2+g, y+H, D)); s.pane('glass', (W+t/2-g, y, 0), (W+t/2+g, y+H, D)); s.pane('water', (-W-.2, y+.2, -.2), (W+.2, y+H*fill, D))
        s.swim_box((-W+2, y+3.5, 1.5), (W-2, y+H*fill-1, D*.62))
    def swim_box(s, lo, hi, layers=None): s.room = np.array(lo, float), np.array(hi, float)
    def finish(s):
        """After building, find the part of the water where the biggest fish can loop without touching scenery or each other."""
        super().finish(); O = np.pad((s.G > 0).cumsum(0).cumsum(1).cumsum(2), ((1, 0),)*3); lo0, hi0 = s.room; n = s.level+2; best = (0,); N = np.array(s.G.shape)
        def hits(P, r):
            A = np.clip(np.floor(P-r-s.lo), 0, N).astype(int); B = np.clip(np.ceil(P+r-s.lo), 0, N).astype(int); q = 0
            for i in (0, 1):
                for j in (0, 1):
                    for k in (0, 1): q = q+(-1)**(i+j+k+1)*O[(A, B)[i][:, 0], (A, B)[j][:, 1], (A, B)[k][:, 2]]
            return q.any()
        for layers in (1, 2, 3):
            m = math.ceil(n/layers)
            for y0 in np.arange(lo0[1], hi0[1]-4, 2):
                for z1 in np.arange(lo0[2]+6, hi0[2]+.1, 1.5):
                    w, h, d = hi0[0]-lo0[0], hi0[1]-y0, z1-lo0[2]; L = min(d*.86, h/layers*1.75)
                    while L > best[0]:
                        rx, rz = w/2-L*.3, d/2-L*.28
                        if rx >= rz and 4*(rx-rz)+2*pi*rz >= m*L*1.12: break
                        L *= .98
                    if L <= best[0]: continue
                    a = rx-rz; q = np.linspace(-pi/2, pi/2, 9); e = np.linspace(-a, a, 25); loop = np.concatenate([np.stack([e, 0*e-rz], 1), np.stack([e, 0*e+rz], 1), np.stack([a+np.cos(q)*rz, np.sin(q)*rz], 1), np.stack([-a-np.cos(q)*rz, np.sin(q)*rz], 1)])
                    while L > best[0] and hits(np.concatenate([np.stack([loop[:, 0], 0*loop[:, 0]+y0+h*(l+.5)/layers, loop[:, 1]+(lo0[2]+z1)/2], 1) for l in range(layers)]), np.array([.24, .28, .24])*L): L *= .96
                    if L > best[0]: best = (L, layers, [lo0[0], y0, lo0[2]], [hi0[0], hi0[1], z1])
        L, layers, lo, hi = best; s.swim = dict(lo=[round(float(v)*s.size, 3) for v in lo], hi=[round(float(v)*s.size, 3) for v in hi], layers=layers, fish=round(float(L)*s.size, 3)); return s
    def grass(s, x, z, h, a='#1fbf4a', b='#8cf23c'):
        for i in range(3): X, Z = x+(i-1)*2, z+(i % 2); hh = h-(i*3) % 4; [s.bx(X+(j//3 % 2), s.y0+1+j, Z, 1, 1, 1, s.C(b) if j > hh-3 else s.C(a)) for j in range(hh)]
    def coral(s, x, z, h, a, b, g):
        y = s.y0+1; s.pole([(x, y, z), (x, y+h*.5, z), (x+1, y+h, z)], prof((0, 2), (1, 1.2)), s.mixc([a, b], .4, 2)); s.bx(x+1, y+h-1, z, 2, 2, 2, s.C(g, True))
        for q, d in ((.3, -1), (.5, 1)): s.pole([(x, y+h*q, z), (x+d*4, y+h*q+1, z), (x+d*4, y+h*(q+.35), z)], 1, s.C(b)); s.bx(x+d*4, y+h*(q+.35), z, 2, 2, 2, s.C(g, True) if d > 0 else s.C(a))
    def crystal(s, x, y, z, L, lean=(0, 0), a='#19c8ff', b='#8af6ff', r=2.2):
        gl, m_, lt = s.C(a, True), s.C(a), s.C(b); s.pole([(x, y, z), (x+lean[0]*.5, y+L*.5, z+lean[1]*.5), (x+lean[0], y+L, z+lean[1])], prof((0, r*.9), (.65, r), (1, .7)), lambda c: np.where(c.u > .7, gl, np.where(np.floor((c.y+c.rx)/2) % 4 == 0, lt, m_)), e=3)

def t1():
    s = Tank(1, .4, 30, 18, 17, 13, 12); w, w2 = s.C('#e0a860'), s.C('#b0672a'); s.tank(w2, w2, ['#ffd96b', '#ffb52e'], s.C('#5fd0ff'), base=w)
    for x in (-10, 0, 10):                                                 # stand made of fish crates
        s.box((x-5, 0, 1), (x+5, 10, 17), lambda c: np.where((np.floor(c.y) % 5 == 0) | (np.abs(np.abs(c.rx-x)-4) < 1), w2, w), m=False)
    s.grass(-10, 13, 9); s.grass(9, 14, 7); s.rock(3, s.y0+1, 13, ('#8d97b5', '#aeb8d2')); return s
def t2():
    s = Tank(2, .4, 38, 20, 21, 10, 16); b, y = s.C('#1f8fff'), s.C('#ffd21f'); s.tank(b, b, ['#ff7ab8', '#ffa6d8', '#ffd0e8'], s.C('#7be0ff'), base=y)
    for x in (-17, 17): s.box((x-3, 0, 2), (x+3, 8, 18), y, m=False)
    s.box((-15, 0, 4), (15, 3, 16), b, m=False); s.box((-15, 2, 4), (-12, 8, 16), y, m=False); t = s.y0+s.H+2
    s.box((-19, t, 7), (19, t+3, 15), s.C('#ffffff'), m=False); s.box((-19, t-2, 6), (19, t, 7), s.C('#7af4ff', True), m=False); s.box((-19, t-2, 15), (19, t, 16), b, m=False); s.bx(0, t+3, 11, 14, 3, 6, y)
    s.pole([(16, t, 11), (22, t+2, 11), (24, t-6, 11), (24, 6, 11), (24, 1, 11)], 1.2, s.C('#ff4a8e')); s.bx(24, 0, 11, 7, 6, 9, s.C('#ff4a8e')); s.bx(24, 6, 11, 3, 2, 3, s.C('#ffe14a', True)); s.box((19, 1, 9), (22, 3, 13), y, m=False)
    s.grass(-13, 15, 13); s.grass(-6, 16, 9, '#b03bff', '#ff8cf5'); s.coral(12, 15, 9, '#ff5a1f', '#ffa03a', '#ffd23c'); return s
def t3():
    s = Tank(3, .4, 46, 25, 23, 8, 18); p, q = s.C('#ff6fb0'), s.C('#ffd3e6'); s.tank(p, p, ['#ffe19a', '#ffd0a8', '#ffb8d2'], s.mixc(['#19b8e8', '#3fd4ff', '#128fd0'], .12, 2), base=s.mixc(['#ff5a9a', '#ff8ab8', '#e02f8a'], .2, 1), t=3)
    s.blob(0, 2, 12, (24, 5, 13), ['#ff8ab8', '#e02f8a', '#ff5a9a'], 5); t = s.y0+s.H
    for i, x in enumerate(range(-22, 24, 6)): z = -2 if i % 2 else 26; s.blob(x, t+2, z, (3, 2.4, 2.6), ['#ff5a9a', '#ff9a4a'] if i % 3 else ['#8f3bff', '#b56bff']); s.bx(x, t+3, z, 2, 3+i % 3, 2, s.C('#ff5cf0' if i % 2 else '#ffe14a', True))
    for x, z, h, a, b, g in ((-17, 19, 15, '#ff2f6e', '#ff7aa8', '#ff5cf0'), (-7, 20, 9, '#ff8a1f', '#ffc04a', '#ffe14a'), (5, 20, 17, '#8f3bff', '#b56bff', '#2affe0'), (16, 19, 12, '#12b8e8', '#5fe0ff', '#2affe0')): s.coral(x, z, h, a, b, g)
    s.ell((12, s.y0+2, 16), (4, 1.6, 3), s.C('#b08aff'), m=False); s.ell((12, s.y0+4, 19), (4, 3.4, 1.4), s.C('#7a4be0'), m=False); s.bx(12, s.y0+3, 16, 2, 2, 2, s.C('#fff0ff', True)); return s
def t4():
    s = Tank(4, .4, 54, 30, 28, 6, 26, 10); st = s.mixc(['#8d97b5', '#aeb8d2', '#747fa3'], .25, 1); s.tank(st, st, ['#6fd048', '#3fae3a', '#9cf53a'], s.mixc(['#2f6fe0', '#1f56c0', '#4a8bff'], .1, 1), t=3, base=st); s.box((-26, 0, 2), (26, 4, 28), st, m=False); t = s.y0+s.H+2; rd = s.C('#ff3b3b'); gd = s.C('#ffc84a', True)
    for x in range(-27, 28, 6): [s.bx(x, t, z, 3, 3, 3, st) for z in (-1, 31)]
    for x in (-30, 30):                                                    # corner towers
        for z in (-1, 31): s.pole([(x, 0, z), (x, t+4, z)], 4.2, st, up=(0, 0, 1)); s.bx(x, t+4, z, 9, 2, 9, st); [s.bx(x, t+6+i*2, z, 8-i*2, 2, 8-i*2, rd) for i in range(4)]; s.bx(x, t+14, z, 1, 5, 1, s.C('#ffffff')); s.bx(x+2, t+16, z, 4, 3, 1, gd); s.box((x-1, t-8, z-5), (x+1, t-4, z+5), gd, m=False, only=True)
    y = s.y0+1; c2 = s.mixc(['#ffd0a8', '#ffe6c8', '#e8a878'], .3, 4)       # castle inside
    s.box((-12, y, 19), (12, y+10, 28), c2, m=False); [s.bx(x, y+10, 20, 2, 2, 2, c2) for x in range(-10, 12, 4)]; s.box((-3, y, 18), (3, y+6, 20), s.C('#3a1f5a'), m=False)
    for x, h in ((-12, 15), (12, 13), (0, 19)): s.bx(x, y, 24, 6, h, 6, c2); [s.bx(x, y+h+i, 24, 6-i*2, 1, 6-i*2, s.C('#b03bff')) for i in range(3)]; s.bx(x, y+h-5, 20.5, 2, 3, 1, gd)
    s.grass(-20, 22, 13); s.grass(20, 21, 15); return s
def t5():
    s = Tank(5, .5, 50, 28, 26, 6, 26, 10); g, g2, g3 = s.C('#ffc400'), s.C('#ffe566'), s.C('#d98f00'); gm = s.mixc(['#ffc400', '#ffe04a', '#e8a200'], .25, 1); s.tank(gm, gm, ['#ffd23c', '#ffb000', '#fff0a0'], s.mixc(['#6a1fb8', '#8a2fe0', '#4a128f'], .1, 1), t=3, base=s.C('#5a1a9a')); s.box((-23, 0, 2), (23, 4, 26), s.C('#3a0f6e'), m=False); t = s.y0+s.H+2
    for x in range(-24, 25, 8): s.bx(x, 3, -3.5, 3, 3, 2, s.C(('#ff2f6e', '#2affe0', '#4a8bff')[abs(x)//8 % 3], True))
    for x in (-27, 27): s.bx(x, 0, -1, 7, t+1, 5, gm); s.bx(x, t+1, -1, 9, 2, 7, g3); s.ell((x, t+6, -1), (4, 4, 4), s.C('#ff2f6e', True), m=False); s.bx(x, t+3, -1, 4, 2, 4, g)
    s.box((-26, t, 24), (26, t+3, 30), g3, m=False)                         # crown
    for i, x in enumerate(range(-20, 21, 10)): h = 15-abs(x)//4; s.box((x-3, t, 26), (x+3, t+h, 29), gm, m=False); s.fin([(x-3, t+h), (x+3, t+h), (x, t+h+5)], g, at=27.5, thick=1.5, plane='z', m=False); s.ell((x, t+h*.55, 26), (2, 2.4, 1.6), s.C(('#2affe0', '#ff2f6e')[i % 2], True), m=False)
    y = s.y0+1; s.blob(-13, y, 20, (10, 7, 7), ['#ffc400', '#ffe566', '#e8a200']); s.blob(15, y, 21, (8, 5, 6), ['#ffc400', '#ffe566'])
    w, w2 = s.C('#a0521f'), s.C('#6b3212'); s.bx(5, y, 20, 14, 7, 8, w); s.bx(5, y+6, 20, 14, 1, 8, g); s.bx(5, y+7, 20, 12, 2, 6, s.C('#ffe14a', True)); s.bx(5, y+8, 25, 14, 8, 3, w); [s.bx(5+q, y, 20, 2, 7, 9, g) for q in (-6, 6)]; s.bx(5, y+3, 15.5, 3, 3, 1, g2)
    [s.bx(q, y+6, z, 2, 2, 2, s.C(c, True)) for q, z, c in ((-15, 17, '#ff2f6e'), (-10, 19, '#2affe0'), (16, 19, '#4aff6a'))]; return s
def t6():
    s = Tank(6, .5, 57, 34, 29, 6, 34, 10); ob = s.mixc(['#2a1f33', '#3d2c4a', '#1c1424'], .2, 1); lv, lv2 = s.C('#ff6a00', True), s.C('#ffc21f', True); s.tank(ob, ob, ['#4a3a55', '#2f2438', '#6a4a5a'], s.mixc(['#7a1a2a', '#a02a2a', '#4f1024'], .12, 2), t=4, base=ob); s.box((-27, 0, 2), (27, 4, 32), ob, m=False); t = s.y0+s.H+2
    c = s.reg((-34, 0, -5), (34, t+1, 38), False); f = s.G[c.sl] > 0; edge = f & ((c.z < 0) | (np.abs(c.rx) > 28.5)); s.put(c, edge & (np.abs(noise(c.rx, c.y, c.z, .22, 8)-.5) < .035), lv, only=True)       # lava cracks
    y = s.y0; x0, z0, h = 6, 26, s.H+22; vc = s.mixc(['#3a2230', '#54303a', '#241420'], .2, 5); c = s.reg((x0-22, y, z0-20), (x0+22, y+h, z0+13), False); k = np.clip((c.y-y)/h, 0, 1); ang = np.arctan2(c.z-z0, c.rx-x0); R = 13*(1-k)**1.25+5.5+np.sin(ang*5)*1.2*(1-k); d = np.hypot(c.rx-x0, (c.z-z0)*1.35); body = (d < R) & (c.z < 37); s.put(c, body, vc); s.put(c, body & (d > R-2.2) & (np.sin(ang*3+k*5) > .72), lv); s.put(c, body & (k > .93) & (d < R-1.6), lv2)
    for a in range(5): q = a*1.26; L = 6+a % 3*3; s.pole([(x0+4*cos(q), y+h-3, z0+3*sin(q)), (x0+8*cos(q), y+h+4, z0+6*sin(q)), (x0+11*cos(q), y+h+4-L, z0+8*sin(q))], prof((0, 1.8), (1, 1.2)), lv2 if a % 2 else lv)
    for x in (-31, 31): [s.fin([(x-3, t-1), (x+3, t-1), (x*1.06, t+9)], ob, at=z, thick=2, plane='z', m=False) for z in (0, 14, 32)]
    for x, z in ((-20, 22), (-12, 27), (24, 25)): s.crystal(x, y+1, z, 12, (2, 1), '#ff3b1f', '#ffb04a')
    return s
def t7():
    s = Tank(7, .5, 64, 40, 33, 6, 40, 12); st = s.mixc(['#5a48c8', '#7a68e8', '#4334a0'], .18, 1); lt = s.C('#c8b8ff'); cy = s.C('#2affe0', True); s.tank(st, st, ['#b8a0ff', '#8f78f0', '#e0d0ff'], s.mixc(['#2a1a80', '#3d28a8', '#1c1060'], .1, 1), t=4, base=st); t = s.y0+s.H+2
    for i in range(3): s.box((-38+i*2, i*1.0, -5+i), (38-i*2, i+1, 45-i), lt if i == 1 else st, m=False)
    for x in (-34, 34):                                                    # carved columns
        for z in (-2, 20, 42): s.bx(x, 0, z, 7, t+2, 7, st); s.bx(x, 3, z, 9, 2, 9, lt); s.bx(x, t+1, z, 9, 2, 9, lt); s.box((x-4, 8, z-4), (x+4, t-3, z+4), lambda c: np.where((np.floor(c.y) % 6 < 3) & (np.abs(c.rx-x) < 1) | (np.floor(c.y) % 6 < 3) & (np.abs(c.z-z) < 1), cy, 0), m=False, only=True)
    for x, c_ in ((-34, '#ff5cf0'), (34, '#ff5cf0')): [s.crystal(x, t+2, z, 13, (0, 0), c_, '#ffc0fa', 2.6) for z in (-2, 42)]
    for i in range(5): s.box((-36+i*6, t+i*3, 24+i), (36-i*6, t+3+i*3, 44-i), lambda c: np.where(np.floor(c.y-t) % 3 == 0, lt, st(c)), m=False)          # stepped roof
    s.crystal(0, t+14, 34, 24, (0, 0), '#19c8ff', '#b0faff', 4.5); s.crystal(-6, t+13, 34, 13, (-5, 0), '#a43bff', '#dca0ff', 2.6); s.crystal(6, t+13, 34, 13, (5, 0), '#a43bff', '#dca0ff', 2.6)
    s.box((-5, t+3, 23), (5, t+11, 26), lt, m=False); s.ell((0, t+7, 23), (3.4, 3.4, 2), cy, m=False)
    y = s.y0+1
    for x, z, L, l, a, b in ((-26, 30, 24, (4, 0), '#19c8ff', '#8af6ff'), (-20, 33, 15, (-3, -2), '#a43bff', '#dca0ff'), (26, 30, 22, (-5, 0), '#ff5cf0', '#ffc0fa'), (19, 34, 14, (3, -2), '#19c8ff', '#8af6ff'), (-9, 35, 11, (2, 0), '#ff5cf0', '#ffc0fa'), (8, 35, 13, (-2, 0), '#2affc0', '#b0ffe8')): s.crystal(x, y, z, L, l, a, b, 2.8)
    return s
def t8():
    s = Tank(8, .65, 56, 37, 30, 5, 52, 14); w = ['#9a5a2c', '#b8743a', '#7a4320', '#5f3318']; W = [s.C(q) for q in w]; wd = s.mixc(w, .2, 1); gl = s.C('#4dffb0', True); gd = s.C('#ffc400'); s.tank(wd, wd, ['#e8c67a', '#d0a858', '#ffe19a'], s.mixc(['#14506a', '#1c6a88', '#0e3c54'], .1, 1), t=3, base=wd); s.box((-26, 0, 1), (26, 3, 35), W[2], m=False); t = s.y0+s.H+2
    # galleon crashed across the top of the tank, keel in the water
    y1, zc = t-10, 24; c = s.reg((-41, y1, zc-12), (41, t+24, zc+12), False); u = c.rx/38; hw = 10.5*np.sqrt(np.clip(1-np.clip(u-.2, 0, 1)**2*1.6, 0, 1))*np.clip(.35+(c.y-y1)/13, 0, 1); hh = y1+17+np.where(u < -.55, 10, 0)+np.where(u > .62, 5, 0); Z = np.abs(c.z-zc); ins = (np.abs(u) < 1) & (Z < hw) & (c.y < hh) & (c.y > y1+np.clip(np.abs(u)-.5, 0, 1)*14)
    pl = np.where(np.floor(c.y) % 3 == 0, W[3], np.where(np.floor(c.rx/7+np.floor(c.y/3)*.5) % 3 == 0, W[1], W[0])); s.put(c, ins & ~((Z < hw-1.8) & (c.y > hh-3)), pl); s.put(c, ins & (Z > hw-1.6) & (np.floor(c.y) == y1+14), gd)
    [s.box((x, y1+9, zc-13), (x+3, y1+12, zc+13), s.C('#1a1026'), m=False, only=True) for x in (-14, -4, 6, 16)]; s.box((-39, y1+18, zc-5), (-36, y1+23, zc+5), gl, m=False, only=True)
    for x, h in ((-10, 36), (14, 30)):
        s.box((x-1.5, y1+10, zc-1.5), (x+1.5, y1+17+h, zc+1.5), W[2], m=False); s.box((x-1, y1+13+h, zc-13), (x+1, y1+15+h, zc+13), W[1], m=False); sl = s.reg((x-1, y1+22, zc-12), (x+4, y1+14+h, zc+12), False); bul = np.floor(2.6*np.sin(np.clip((sl.y-y1-22)/(h-9), 0, 1)*pi)); rag = y1+23+h2(np.floor(sl.z/2), 0, x)*6; dz, dy = np.abs(sl.z-zc), sl.y-(y1+14+h*.62); sk = (np.hypot(dz, dy) < 5) & ~((np.hypot(dz-2.2, dy) < 1.5)) | (dz < 2.6) & (dy < -4) & (dy > -7) & (np.floor(sl.z) % 2 == 0)
        s.put(sl, (np.abs(sl.rx-x-bul-.5) < 1) & (sl.y > rag) & (sl.y < y1+13+h) & (dz < 11), np.where(sk, s.C('#2a1a44'), s.C('#e8f4ec'))); s.bx(x, y1+17+h, zc, 3, 3, 3, gl)
    s.pole([(34, y1+20, zc), (45, y1+27, zc)], 1.4, W[1]); q = s.C('#8a96b8')                              # bowsprit and hanging anchor
    s.box((30, t-4, -4), (33, t+2, 14), W[2], m=False); s.box((30, 8, -4), (32, t-2, -2), q, m=False); s.box((26, t-10, -4), (36, t-8, -2), W[1], m=False); s.fin([(23, 14), (25, 8), (31, 5), (37, 8), (39, 14), (35, 11), (31, 9), (27, 11)], q, at=-3, thick=1.2, plane='z', m=False); s.box((29, 5, -4), (33, 8, 2), q, m=False)
    for x in (-29, 29): s.bx(x, t, 36, 4, 6, 4, W[2]); s.bx(x, t+6, 36, 5, 5, 5, gl)
    y = s.y0+1; s.crate(-20, y+1, 30, 7); s.crate(-13, y+1, 32, 5); s.blob(18, y, 29, (8, 4, 5), ['#ffc400', '#ffe566', '#e8a200']); s.bx(18, y+3, 28, 3, 2, 3, s.C('#ffe14a', True)); s.grass(-26, 26, 15); s.grass(26, 31, 12); s.grass(2, 33, 9); return s
def t9():
    s = Tank(9, .65, 62, 43, 32, 5, 46, 16, 12); P = ['#3a0fa8', '#5a1fe0', '#8a3cff']; sk = s.mixc(P, .11, 3, [.3, .76]); PK, CY, CY2, K, OR = s.C('#ff7ae0'), s.C('#2affe0', True), s.C('#12b8c8'), s.C('#120826'), s.C('#ffb01f', True); ir = s.mixc(['#26335e', '#35477f', '#1a2446'], .2, 1); s.tank(ir, ir, ['#3a4a8a', '#26336a', '#5468b0'], s.mixc(['#0c1a5a', '#142878', '#081040'], .1, 1), t=4, base=ir); s.box((-30, 0, 1), (30, 3, 41), ir, m=False); t = s.y0+s.H+2
    c = s.reg((-36, 0, -5), (36, t+1, 48), False); s.put(c, (np.floor(c.y) % 8 == 3) & (np.floor(c.rx+c.z*1.0) % 6 < 2), s.C('#6a80c0'), only=True)       # rivets
    s.box((-35, t, 22), (35, t+2, 47), ir, m=False); x, z, y = 0, 33, t+2
    def col(c): un = (c.a < -40) | (c.a > 220); return np.where(un & ((c.u*15) % 1 < .5), CY, np.where(un, CY2, np.where((c.u*8) % 1 < .16, PK, sk(c))))
    for pts, r in (([(8, y+3, 26), (18, y+7, 12), (22, y+4, -5), (22, t-10, -8), (15, 14, -8), (22, 5, -8), (29, 8, -9)], 5), ([(10, y+3, 34), (26, y+8, 32), (39, y+2, 28), (41, t-14, 22), (40, 12, 14), (42, 4, 22)], 5.2), ([(10, y+4, 40), (22, y+12, 44), (33, y+22, 42), (34, y+33, 38), (28, y+36, 36)], 4.6), ([(5, y+3, 24), (8, y+6, 10), (8, y+3, -4), (6, t-9, -7), (9, t-15, -7)], 4)): s.tube(pts, prof((0, r), (.5, r*.76), (1, 1.6)), col, N=150)
    s.ell((x, y+8, z), (16, 11, 13), sk, e=2.6); s.tube([(0, y+10, z), (0, y+22, z+2), (0, y+33, z+4)], prof((0, 14), (.5, 14), (1, 8)), sk, up=(0, 0, -1)); s.paint(lambda c: (c.z < z-4) & (c.y > y+22) & (c.y < y+35) & ((c.x < 1) | (np.abs(c.y-y-26-c.x*1.1) < 1) & (c.x < 7) | (np.abs(c.y-y-30-c.x*1.1) < 1) & (c.x < 5)), CY)
    s.stamp(['kkkk........', 'koookkkk....', 'kooooooookkk', 'koooookkoook', '.kooookkoook', '..kkoooooook', '....kkkkkkk.'], dict(k=K, o=OR), y+17, 0, 'z', x=2, out=2); s.fin([(9, y+26), (24, y+30), (30, y+38), (18, y+36), (7, y+34)], lambda c: np.where(c.e < 1.6, PK, s.C('#8a3cff')), at=z+4, thick=1.5, plane='z')
    y = s.y0+1; bn = s.mixc(['#ffffff', '#dfe8ff', '#b8c8f5'], .3, 1)                                       # sea monster bones inside
    for i in range(5): q = -20+i*8; h = 15-abs(i-2)*2; s.pole([(q, y, 27), (q-1, y+h, 29), (q, y+h+2, 35), (q, y+h-2, 41), (q, y, 41)], prof((0, 1), (.5, 1.5), (1, 1)), bn)
    s.pole([(-24, y+13, 35), (0, y+17, 35), (22, y+13, 35)], 1.6, bn); [s.crystal(q, y, 38, L, (0, 0), '#2affc0', '#b0ffe8', 2.2) for q, L in ((-27, 16), (27, 13), (0, 9))]; return s
def t10():
    s = Tank(10, .65, 70, 57, 14, 0, 58, 0, 1); s.lo = np.array([-36, 0, -1]); s.n = (72, 78, 59); s.G = np.zeros(s.n, np.int16); s.Pt = np.zeros(s.n, np.int16)
    c = s.reg((-36, 0, -1), (36, 77, 58), False); X, Y, Z = c.rx, c.y, c.z; ax = np.abs(X); d = np.sqrt((X/29)**2+((Z-20)/21)**2); wob = (noise(X[:, :1], 0*Z[:, :1], Z[:, :1], .13, 4)-.5)
    land = (d+wob*.16 > 1) | (Y < 2); land &= ~((ax < 24) & (Z < 9) & (Y > 2)); plot = (ax < 35) & (Z > 0) & (Z < 57); hill = 15+np.floor(np.clip((Z-38)/3, 0, 9)*(3.2+wob*3))*1.0+np.floor(np.clip((ax-27)/3, 0, 2)); hill = np.where(Z < 8, 15, hill)
    rk = s.mixc(['#6c7598', '#8d97b5', '#54608a', '#a6b0d0'], .16, 2); ms = s.mixc(['#2fbf2a', '#58de2e', '#9cf53a', '#1fa035'], .14, 3); s.put(c, plot & land & (Y < hill), rk); s.put(c, plot & (Y < 2), s.mixc(['#ffe19a', '#f2cf7a', '#3fae8a'], .15, 5)); dl = 2+np.floor(h2(np.floor(X/2), np.floor(Z/2), 5)*3); s.put(c, plot & land & (Y < hill) & (Y > hill-dl) & (Y > 11), ms)
    # carved window at the front
    fr = s.mixc(['#ffc400', '#ffe04a', '#e8a200'], .3, 1); s.box((-26, 0, -1), (26, 2, 2), fr, m=False); s.box((-26, 13, -1), (26, 16, 2), fr, m=False); [s.box((a, 0, -1), (a+3, 16, 2), fr, m=False) for a in (-26, 23)]; [s.bx(a, 14, -.5, 3, 3, 1, s.C('#2affe0', True)) for a in (-18, -6, 6, 18)]
    s.panes = []; s.pane('glass', (-23, 2, .3), (23, 20, .9)); s.pane('water', (-29.5, 1.8, .9), (29.5, 19.4, 41.5)); s.swim_box((-22, 3.2, 3), (22, 18.4, 27), 2)
    # dragon-skull waterfall
    bn = s.mixc(['#ffffff', '#dfe8ff', '#b8c8f5'], .18, 2); wf, wf2 = s.C('#19c8ff', True), s.C('#c8f8ff', True); z0 = 47; s.ell((0, 45, z0), (15, 13, 12), bn, e=2.8, m=False); s.ell((0, 40, z0-10), (9.5, 7, 9), bn, e=3, m=False); s.box((-14, 14, z0-4), (14, 40, 57), rk, m=False)
    s.tube([(9, 53, z0), (17, 61, z0+3), (26, 63, z0+2), (31, 71, z0-3)], prof((0, 4), (.6, 2.8), (1, 1)), lambda c: np.where(np.floor(c.u*12) % 3 == 0, s.C('#8a7aa8'), s.C('#b8a8d8'))); s.box((3, 44, z0-13), (13, 51, z0-7), s.C('#120826')); s.ell((8, 47, z0-11.5), (3.4, 2.6, 2.6), s.C('#ff3b1f', True)); s.fin([(1, 50), (14, 57), (15, 54), (2, 48)], bn, at=z0-12, thick=2, plane='z'); s.box((2, 41, z0-20), (4, 43, z0-16), s.C('#120826'))
    s.box((-8, 32, z0-18), (8, 36, z0-2), s.C('#3a1040'), m=False); [s.box((a, 32, z0-19), (a+2, 37, z0-17), s.C('#fffbe0')) for a in (5, 8)]; [s.box((8, 32, b), (10, 37, b+2), s.C('#fffbe0')) for b in (z0-15, z0-11)]
    f = s.reg((-7, 2, z0-20), (7, 35, z0-6), False); s.put(f, (np.abs(f.rx) < 6) & (f.z > z0-18.5-np.clip(33-f.y, 0, 4)*.4) & (f.z < z0-15) & (f.y < 34) & (f.y > 2), np.where((np.floor(f.rx/2)+np.floor(f.y/5+h2(np.floor(f.rx/2), 0, 1)*4)) % 3 == 0, wf2, wf)); s.box((-9, 11.5, z0-22), (9, 13, z0-14), wf2, m=False)
    for a, b in ((-31, 12), (31, 14)): s.tree(a, int(15), b, 14, fruit='#ffd23c', R=5)
    for a, b, L, q in ((-28, 40, 17, '#ff5cf0'), (-23, 44, 11, '#a43bff'), (28, 41, 15, '#19c8ff'), (24, 45, 10, '#2affc0')): s.crystal(a, 16, b, L, (a*.1, 0), q, '#e0d8ff', 2.6)
    for a in (-29, 29): s.bx(a, 14, 3, 5, 6, 5, bn); s.bx(a, 20, 3, 7, 2, 7, s.C('#ffc400')); s.bx(a, 22, 3, 5, 4, 5, s.C('#ff8a1f', True)); s.bx(a, 26, 3, 3, 3, 3, s.C('#ffe14a', True))
    for a, b in ((-25, 17), (-14, 32), (17, 33), (0, 34), (25, 19)): s.bx(a, 1, b, 1, 12, 1, s.C('#1fa035')); l = s.reg((a-5, 12, b-5), (a+5, 14, b+5), False); s.put(l, (np.hypot(l.rx-a, l.z-b) < 4) & (l.y > 12) & (l.y < 13) & ~((np.abs(l.z-b) < 1) & (l.rx > a+1)), s.C('#4ad62e')); s.bx(a-1, 13, b, 2, 2, 2, s.C('#ff8cf5', True))
    s.blob(-24, 16, 34, (5, 3, 4), ['#ffc400', '#ffe566', '#e8a200'])
    s.G, s.Pt = (np.insert(q, [8]*7, q[:, 8:9], 1) for q in (s.G, s.Pt)); s.n = s.G.shape; return s     # deepen the pond
TANKS = [t1, t2, t3, t4, t5, t6, t7, t8, t9, t10]

# Everything stands on a ring around RING_Z, open toward the lane. Angle 0 is the back of the ring, minus is the player's left.
RING_R, RING_Z, GROUND = 70, 84, 4
def slot(deg): t = math.radians(deg); return dict(x=round(RING_R*sin(t), 4), z=round(RING_Z+RING_R*cos(t), 4), yaw=deg)
PADS = [dict(slot(-100+40*i), stand=f'TankStand{i+1}') for i in range(6)]
SPOTS = dict(robux=dict(slot(-137), stand='RobuxSpot', item=[0, 5, 11]), training=dict(slot(137), stand='TrainingSpot', stations=[[-12, 0, 7], [0, 0, 7], [12, 0, 7]]))

def plain(name, X, Y, Z, parts=('Ground',)):
    s = Zone.__new__(Zone); Vox.__init__(s, name, 1.0, X, Y, Z); s.static = True; s.parts = list(parts); s.rig = {p: dict(s.rig['Body']) for p in s.parts}; s.part = s.parts[0]; s.r = random.Random(5); s.seed = 5; s.used = []; return s
def text(s, l, y, z, col, k=1):
    """letters facing the ring centre (-z), one block thick"""
    for ci, ch in enumerate(l):
        for r, dg in enumerate(G5[ch]):
            for q in range(3):
                if int(dg) >> (2-q) & 1: a = math.floor((len(l)*4-1)*k/2)-(ci*4+q+1)*k; s.box((a, y-(r+1)*k, z), (a+k, y-r*k, z+1), col, m=False)

def player_base():
    s = plain('PlayerBase', (-122, 122), (-5, 48), (0, 208), ('Ground', 'Cliffs')); c = s.reg((-122, -5, 0), (122, 24, 208), False); X, Y, Z = c.rx, c.y, c.z; dz = Z-RING_Z; r = np.hypot(X, dz); an = np.arctan2(X, dz); g = 3
    wob = np.floor((noise(np.round(np.sin(an)*20), 0*X, np.round(np.cos(an)*20), .23, 4)-.5)*6); e = 117+wob; land = (r < e) | ((np.abs(X) < 58) & (Z < 60))
    s.put(c, land & (Y < g), s.mixc(['#d98a35', '#b9651f', '#e8a048'], .1, 1)); s.put(c, land & (Y < g) & (Y > g-1.2-np.where((r > e-2) | (Z < 1), np.floor(h2(np.floor(an*60), np.floor(X/2), 1)*3)+1, 0)), s.mixc(['#2fbf2a', '#4ad62e', '#8cf23c', '#3fcf34'], .06, 2))
    o, y, w = s.C('#ff9a1f'), s.C('#ffd21f'), s.C('#ffffff'); nw = s.C('#ffffff', True); top = (Y < g) & (Y > g-1); chk = np.where((np.floor((X+130)/6.5)+np.floor(Z/6.5)) % 2 == 0, o, y); st = s.mixc(['#aeb8d2', '#c8d2ea', '#8d97b5'], .12, 3); lane = (np.abs(X) < 13) & (Z < RING_Z)
    walk = (r > 40) & (r < 58) & ~((np.abs(X) < 13) & (dz < 0)); s.put(c, top & (r < 74) & (r > 58), st); s.put(c, top & walk, chk)                          # stone apron and ring walk
    s.put(c, top & (lane | (r < 18)), chk); lip = (Y < g+1) & (Y > g-1); s.put(c, lip & (np.abs(X) > 13) & (np.abs(X) < 14) & (Z < RING_Z-17), nw); s.put(c, (Y < g) & (Y > g-1) & (np.abs(r-18.5) < .8) & ~lane, nw); s.put(c, top & (np.abs(r-58.5) < .7) & ~lane, nw); s.put(c, top & (np.abs(r-39.5) < .7) & ~lane, w)
    s.put(c, (Y < g+1) & (Y > g-1) & (r < 9), w); s.put(c, (Y < g+2) & (Y > g) & (r < 7), nw)                                                                    # spawn plate in the middle
    wd, wl = s.C('#8a4f22'), s.C('#c98a45')                                                                                                                 # gate over the lane entrance
    for sg in (1, -1): s.box((sg*15, g-1, 2), (sg*19, g+26, 6), lambda c: np.where(np.floor(c.y/3) % 2 == 0, wd, wl), m=False); s.box((sg*14, g+26, 1), (sg*20, g+28, 7), nw, m=False)
    s.box((-19, g+11, 3), (19, g+25, 5), wd, m=False); s.box((-18, g+12, 2), (18, g+24, 6), s.C('#1f6fe8'), m=False); s.box((-20, g+25, 2), (20, g+27, 6), s.C('#2affe0', True), m=False)
    for li, l in enumerate(('MONSTER', 'TANKS')):
        for ci, ch in enumerate(l):
            for q_, dg in enumerate(G5[ch]):
                for q in range(3):
                    if int(dg) >> (2-q) & 1: a = math.floor(-(len(l)*4-1)/2+ci*4+q); yy = g+22-li*6-q_; s.box((a, yy, 6), (a+1, yy+1, 7), w, m=False); s.box((-a-1, yy, 1), (-a, yy+1, 2), w, m=False)
    for deg in (-150, -80, -40, 0, 40, 80, 150):                                                                                                              # planters on the lawn
        t = math.radians(deg); x, z = 29*sin(t), RING_Z+29*cos(t); s.blob(x, g, z, (3.4, 3, 3.4), ['#1fae32', '#58de2e']); s.bx(x, g+2, z, 2, 3, 2, s.C(['#ff5cf0', '#ffe14a', '#2affe0'][abs(deg)//40 % 3], True))
    # low rock wall behind the ring, open at the lane
    s.part = 'Cliffs'; H = 5+np.floor(noise(np.round(np.sin(an)*14), 0*X, np.round(np.cos(an)*14), .3, 7)*9); back = np.abs(an) < 2.5; cl = (r > 112.5+np.floor(h2(np.floor(an*24), np.floor(Y/5), 3)*2)) & (r < e) & back
    s.put(c, cl & (Y < g+H), s.mixc(['#a8481c', '#c25a22', '#8a3816', '#d97a35'], .1, 6)); s.put(c, cl & (Y < g+H+1) & (Y > g+H-1-np.floor(h2(np.floor(an*50), 0, 10)*3)), s.mixc(['#2fbf2a', '#58de2e', '#9cf53a'], .14, 9)); s.part = 'Ground'
    for deg in (-120, -80, -40, 0, 40, 80, 120): t = math.radians(deg); s.tree(round(106*sin(t)), g, round(RING_Z+106*cos(t)), 13, R=5)
    return s

def stand(i):
    """Plot for tank i in tank space: y 0 is the floor the tank rests on, -z faces the middle of the ring."""
    s = plain(f'TankStand{i+1}', (-26, 26), (-2, 6), (-20, 44)); st = s.mixc(['#aeb8d2', '#c8d2ea', '#8d97b5'], .14, i); dk, gd, w = s.C('#54608a'), s.C('#ffc400'), s.C('#ffffff', True)
    s.box((-23, -1, -3), (23, 0, 40), dk, m=False); s.box((-22, -1, -2), (22, 0, 39), st, m=False); s.box((-14, -1, -16), (14, 0, -3), gd, m=False); s.box((-13, -1, -15), (13, 0, -3), dk, m=False)
    for x0, icon, a, b in ((5, ['..#..', '.###.', '#####', '..#..', '..#..'], '#1c8a34', '#3dff5a'), (-12, ['.####', '#.#..', '.###.', '..#.#', '####.'], '#c98a12', '#ffe14a')):
        s.box((x0, 0, -12), (x0+7, 1, -5), s.C(a), m=False)
        for r, row in enumerate(icon):
            for q, ch in enumerate(row):
                if ch == '#': s.box((x0+5-q, 0, -7-r), (x0+6-q, 1, -6-r), s.C(b, True), m=False)
    for r, dg in enumerate(G5[str(i+1)]):
        for q in range(3):
            if int(dg) >> (2-q) & 1: s.box((1-2*q, -1, -6-2*r), (3-2*q, 0, -4-2*r), w, m=False)
    return s

def arch(s, l, frame, board, neon, sub=None):
    for sg in (1, -1): s.box((sg*17, -1, 20), (sg*20, 22, 23), frame, m=False); s.box((sg*16, 22, 19), (sg*20, 24, 24), neon, m=False)
    s.box((-17, 11, 21), (17, 22, 23), frame, m=False); s.box((-17, 12, 20), (17, 21, 22), board, m=False); s.box((-17, 22, 20), (17, 23, 23), neon, m=False); text(s, l, 19, 19, s.C('#ffffff'))

def robux_spot():
    s = plain('RobuxSpot', (-22, 22), (-2, 30), (-6, 28)); p = s.mixc(['#7a2fe8', '#8a3cff', '#6a1fd0'], .12, 2); gd, gd2, nw = s.C('#ffc400'), s.C('#ffe566'), s.C('#ffe14a', True); s.box((-20, -1, -4), (20, 0, 25), gd, m=False); s.box((-19, -1, -3), (19, 0, 24), p, m=False)
    c = s.reg((-16, -1, -4), (16, 6, 25), False); r = np.hypot(c.rx, c.z-11)
    for R, h, q in ((12, 1, gd), (10, 2, nw), (9, 3, gd2), (8, 4, s.C('#5a1fb8')), (7, 5, gd)): s.put(c, (r < R) & (c.y > h-1) & (c.y < h), q)
    arch(s, 'LIMITED', gd, s.C('#5a1fb8'), nw)
    for x in (-16, 16): s.bx(x, 0, 1, 4, 5, 4, gd); s.bx(x, 5, 1, 2, 4, 2, s.C('#ff5cf0', True)); s.bx(x, 6, 1, 4, 2, 4, s.C('#ff5cf0', True))
    return s

def training_spot():
    s = plain('TrainingSpot', (-22, 22), (-2, 30), (-6, 28)); m = s.mixc(['#1f8fff', '#3aa0ff', '#1478e0'], .12, 2); w, rd, dk, cy = s.C('#ffffff'), s.C('#ff3b2f'), s.C('#2a3450'), s.C('#2affe0', True); s.box((-20, -1, -4), (20, 0, 25), rd, m=False); s.box((-19, -1, -3), (19, 0, 24), m, m=False)
    c = s.reg((-20, -1, -4), (20, 1, 25), False)
    for x, _, z in SPOTS['training']['stations']: r = np.hypot(c.rx-x, c.z-z); s.put(c, (c.y < 0) & (r < 5.2), w); s.put(c, (c.y < 0) & (r < 4.3), dk); s.put(c, (c.y < 0) & (r < 2.2), cy)       # where players stand
    arch(s, 'TRAINING', rd, s.C('#1450c8'), cy)
    for x in (-13, 13):                                                                                                                                     # weights along the back edge
        s.bx(x, 0, 17.5, 7, 2, 2, s.C('#c8d2ea')); [s.bx(x+q, 0, 17.5, 2, 5, 5, dk) for q in (-3, 3)]
    return s
PLOT = [player_base]+[lambda i=i: stand(i) for i in range(6)]+[robux_spot, training_spot]


def mini(fn):
    """light one-mesh version of a creature for tanks: every f x f x f blocks become one"""
    m = fn(); f = 2 if (m.G > 0).sum() < 14000 else 3 if (m.G > 0).sum() < 45000 else 4; n = [-(-q//f)*f for q in m.n]; off = [int(-m.lo[0]) % f, 0, 0]; G = np.zeros([q+f*2 for q in n], np.int16); G[tuple(slice(o, o+q) for o, q in zip(off, m.n))] = m.G
    if off[0]: lo0 = m.lo[0]-off[0]
    else: lo0 = m.lo[0]
    n = [q//f for q in G.shape]; B = G.reshape(n[0], f, n[1], f, n[2], f).transpose(0, 2, 4, 1, 3, 5).reshape(*n, -1); cnt = (B > 0).sum(-1); fill = cnt >= f**3*.3; v = Vox(m.name+'_Mini', m.size*f, (0, n[0]), (0, n[1]), (0, n[2])); v.lo = np.array([lo0/f, m.lo[1]/f, m.lo[2]/f]); v.pal, v.ids, v.static = m.pal, m.ids, True
    gl = np.array([False]+[g for _, g in m.pal[1:]])
    for p in np.argwhere(fill): q = B[tuple(p)]; q = q[q > 0]; b = np.bincount(q, minlength=len(m.pal)).astype(float); b[gl] *= 1.8; v.G[tuple(p)] = b.argmax()
    v.weld(v.G > 0); v.check(); P = np.argwhere(v.G > 0); lo, hi = P.min(0), P.max(0)+1; v.G = v.G[tuple(slice(a, b) for a, b in zip(lo, hi))]; v.Pt = np.zeros_like(v.G); v.n = v.G.shape; v.lo = -np.array(v.n)/2; v.len = float(max(v.n)*v.size); return v
MINIS = [lambda q=q: mini(q[2]) for q in creatures.ALL]
