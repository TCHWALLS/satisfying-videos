"""Training zones (Gym1..10, dropped into the front right of a plot, same space as the tank) and fishing rods (Rod1..10, grip at 0, tip up +y)."""
from base import *
import cast
GX, GZ = -20, -15
def gym(n, mat, edge, glow=None, cell=0):
    """18 x 26 floor with a raised trim. The player stands at GX, GZ and needs about 7 studs clear."""
    s = plain(f'Gym{n}', (-38, -4), (-2, 40), (-36, 2)); F = s.reg((-29, -1, -31), (-11, 0, -5), False); s.box((-29, -1, -31), (-11, 0, -5), s.C(edge), m=False)
    s.box((-28, -1, -30), (-12, 0, -6), s.mixc(mat, .1, n) if not cell else (lambda q: np.array([s.C(h) for h in mat])[((np.floor(q.rx/cell)+np.floor(q.z/cell)) % len(mat)).astype(int)]), m=False)
    if glow: r = np.hypot(F.rx-GX, F.z-GZ); s.put(F, (np.abs(r-4.5) < .75) & (F.y < 0), s.C(glow, True))
    return s
def mover(n, P): return plain(f'Gym{n}_Move', (-38, -4), (-2, 40), (-36, 2))
def ringx(s, x, y, z, R, t, col, w=1, ax='z'):
    """ring facing along ax"""
    c = s.reg((x-R-2, y-R-2, z-R-2), (x+R+2, y+R+2, z+R+2), False); D = dict(x=c.rx-x, y=c.y-y, z=c.z-z); o = [k for k in 'xyz' if k != ax]; r = np.hypot(D[o[0]], D[o[1]]); s.put(c, (np.abs(r-R) < t) & (np.abs(D[ax]) < w/2+.01), col)
def chain(s, x, y0, y1, z, col): [s.bx(x, y, z, 2 if q % 2 else 1, 1, 1 if q % 2 else 2, col) for q, y in enumerate(range(y0, y1))]

def g1():
    s = gym(1, ['#c98a45', '#b8743a', '#d89a55'], '#7a4326'); wd, wl, rp = s.C('#7a4326'), s.C('#a8642e'), s.C('#ffe6b0'); c = s.reg((-28, -1, -30), (-12, 0, -6), False); s.put(c, (np.floor(c.z) % 4 == 0) & (c.z > -23) & (c.y < 0), wd)
    s.box((-28, -1, -30), (-12, 0, -23), s.C('#1fa8ff'), m=False); s.box((-28, -1, -29), (-12, 0, -28), s.C('#8fe3ff'), m=False); s.box((-25, -1, -26), (-21, 0, -25), s.C('#8fe3ff'), m=False)              # practice pool
    for x, z in ((-28.5, -30), (-11.5, -30), (-28.5, -22), (-11.5, -22), (-28.5, -6)): s.bx(x, 0, z, 2, 5, 2, wd); s.bx(x, 5, z, 3, 1, 3, wl)
    for x in (-28.5, -11.5): s.pole([(x, 4, -30), (x, 2.4, -26), (x, 4, -22)], 1, rp)
    s.bx(-28, 6, -30, 2, 3, 2, s.C('#ffe14a', True)); s.bx(-27, 0, -9, 5, 6, 5, lambda c: np.where(np.floor(c.y) % 3 == 1, s.C('#5b6684'), wl)); s.bx(-27, 6, -9, 3, 1, 3, s.C('#1fa8ff')); s.pole([(-13, 0, -7), (-14, 10, -6)], 1, wd); s.pole([(-14, 9, -6), (-14, 14, -7)], 1, wl); s.crate(-14, 0, -7, 4)
    m = mover(1, 0); m.ell((GX, 1.5, -26.5), (2.4, 2.2, 2.4), lambda c: np.where(c.y > 1.6, m.C('#ff3b2f'), m.C('#ffffff')), m=False); m.bx(GX, 3, -26.5, 1, 2, 1, m.C('#ffe14a', True)); return s, m
def g2():
    s = gym(2, ['#f2cf7a', '#e8bf62', '#ffdf98'], '#1f8f3a', '#ffe14a'); wd, rp, st = s.mixc(['#8a4f22', '#a8642e'], .15, 1), s.C('#ffe6b0'), s.C('#8d97b5'); s.bx(GX, 0, -6.5, 4, 17, 3, wd); [s.bx(GX, y, -6.5, 5, 2, 4, rp) for y in (3, 12)]; ringx(s, GX, 9, -8.5, 1.8, .8, s.C('#c8d2ea'), 1); s.ell((GX, 18, -6.5), (4, 3, 3), s.C('#ff3b2f'), m=False)       # bungee post
    for sg in (-1, 1): s.pole([(GX+sg*1, 14, -6.5), (GX+sg*7, 0, -6.5)], 1.2, wd)
    for z, h, col in ((-28, 9, '#ff5a4a'), (-21, 6, '#ffd21f'), (-11, 6, '#2aa8ff')): s.bx(-28, 0, z, 2, h, 2, wd); s.fin([(-29, h-1), (-24, h-3), (-29, h-5)], s.C(col), at=z, thick=1, plane='z', m=False)
    [s.ell((x, 1, z), (2, 1.6, 2), st, m=False) for x, z in ((-13, -29), (-15, -28), (-13, -7))]; return s, None
def g3():
    s = gym(3, ['#8a6a4a', '#9a7a56', '#7a5a3c'], '#ffb52e'); wd, wl, mt, rp = s.mixc(['#8a4f22', '#a8642e'], .15, 1), s.C('#c98a45'), s.C('#8d97b5'), s.C('#ffe6b0')
    for x in (-29, -12): s.bx(x, 0, -8, 2, 18, 3, wd); s.bx(x, 0, -8, 4, 2, 5, mt); s.pole([(x, 11, -8), (x, 17.5, -13)], 1.2, wl)
    s.box((-32, 18, -14), (-10, 20, -11), wd, m=False); s.box((-32, 18, -9), (-10, 20, -7), wd, m=False); [s.box((x, 18, -14), (x+2, 20, -7), wl, m=False) for x in (-30, -13)]
    for x in (GX, -26.5): s.bx(x, 16, -12.5, 1, 3, 1, mt); ringx(s, x, 16.5, -12.5, 1.6, .9, s.C('#ffd21f'), 3)                       # pulleys
    s.crate(-14, 0, -28, 4); s.crate(-26, 0, -28, 5); s.crate(-26, 5, -28, 3); s.bx(-14, 4, -28, 3, 1, 3, rp); s.bx(-31, 14, -12.5, 2, 3, 2, s.C('#ffc84a', True)); s.bx(-31, 16, -12.5, 1, 3, 1, mt)
    m = mover(3, 0); m.ell((-26.5, 3, -12.5), (3, 3.6, 3), lambda c: np.where((np.floor(c.y) == 1) | (np.floor(c.y) == 4), m.C('#5b6684'), m.C('#b8743a')), e=3.2, m=False); m.bx(-26.5, 5, -12.5, 1, 3, 1, m.C('#ffe6b0')); return s, m
def g4():
    s = gym(4, ['#5b6684', '#6c7598', '#4a5472'], '#2aa8ff', '#2affe0'); st, ch, rs = s.mixc(['#8a96b8', '#9aa6c8', '#7884a6'], .2, 2), s.C('#c8d2ea'), s.C('#b8543a')
    for x, z in ((-29.5, -7), (GX, -4.5), (-10.5, -7), (-30, -16)): s.bx(x, 0, z, 2, 14, 2, st); s.bx(x, 14, z, 3, 2, 3, s.C('#2affe0', True))                                                 # throwing cage
    for y in (4, 8, 12): s.pole([(-30, y, -16), (-29.5, y, -7), (GX, y, -4.5), (-10.5, y, -7)], 1, ch)
    s.bx(-13, 0, -29, 3, 3, 3, st); s.bx(-27, 0, -28.5, 5, 2, 5, st); s.bx(-27, 2, -28.5, 2, 12, 2, rs); s.bx(-27, 11, -28.5, 7, 2, 2, rs); ringx(s, -27, 15, -28.5, 1.6, .8, rs, 2); s.fin([(-32, 7), (-31, 4), (-27, 2), (-23, 4), (-22, 7), (-25, 5.5), (-27, 4.8), (-29, 5.5)], rs, at=-28.5, thick=2, plane='z', m=False); return s, None
def g5():
    s = gym(5, ['#1a1440', '#241b58'], '#ff5cf0', '#2affe0', cell=2); dk, pk, cy, ye = s.C('#2a2440'), s.C('#ff5cf0', True), s.C('#2affe0', True), s.C('#ffe14a', True); c = s.reg((-28, -1, -30), (-12, 0, -6), False); s.put(c, ((np.floor(c.rx+28) % 5 == 2) | (np.floor(c.z+30) % 5 == 2)) & (np.hypot(c.rx-GX, c.z-GZ) > 5.5) & (c.y < 0), s.C('#8a3cff', True))
    for z, R, col in ((-23, 3.6, cy), (-26.5, 4.6, pk), (-30, 5.6, ye)): ringx(s, GX, 6, z, R, .75, col); s.bx(GX, 0, z, 3, math.ceil(6-R), 2, dk)                             # hoops
    s.box((-28, 1, -7), (-12, 15, -5), dk, m=False); s.box((-28, 0, -8), (-12, 1, -4), pk, m=False); s.box((-27, 2, -8), (-13, 14, -6), s.C('#0c0826'), m=False)                                                        # scoreboard
    for i, h in enumerate((2, 3, 5, 7, 10)): s.box((-26+i*2.5, 3, -9), (-24+i*2.5, 3+h, -7), (cy, cy, s.C('#7dff5a', True), ye, pk)[i], m=False)
    for x in (-29, -11): s.bx(x, 0, -6, 3, 19, 3, dk); s.bx(x, 5, -6, 4, 1, 4, cy); s.bx(x, 11, -6, 4, 1, 4, pk); s.bx(x, 19, -6, 4, 2, 4, ye)
    s.box((-29, 16, -7), (-11, 18, -5), pk, m=False)
    m = mover(5, 0); m.ell((GX, 6, -17.5), (1.5, 1.5, 1.5), m.C('#ffffff', True), m=False); return s, m
def g6():
    s = gym(6, ['#2f3a5a', '#3a4668', '#26304c'], '#ff8a1f', '#ffd21f'); st, og, dk = s.mixc(['#8d97b5', '#a6b0d0'], .2, 2), s.C('#ff8a1f'), s.C('#1c2440'); 
    for x in (-30, -28): s.box((x-1, 0, -18), (x, 5, -12), og, m=False)
    s.box((-31, 0, -20), (-27, 2, -10), dk, m=False); s.bx(-30, 3, -15, 5, 2, 2, st)                                                                                                                      # reel bed
    s.tube([(-30, 0, -7), (-31, 14, -7), (-29, 26, -13), (-24, 33, -21), (-19, 34, -28)], prof((0, 2.6), (.5, 1.8), (1, 1.1)), lambda c: np.where(np.floor(c.u*18) % 3 == 0, og, np.where(np.floor(c.u*18) % 3 == 1, s.C('#ffffff'), s.C('#2affe0', True))), m=False)              # giant rod over the player
    s.bx(-18.5, 34, -28.5, 2, 2, 2, s.C('#ff3b2f', True)); chain(s, -18.5, 25, 34, -28.5, st); s.pole([(-18.5, 25, -28.5), (-18.5, 21, -28.5), (-16, 20, -28.5), (-15, 23, -28.5)], 1.2, s.C('#ffd21f')); s.bx(-13, 0, -7, 3, 5, 3, dk); s.bx(-13, 5, -7, 2, 3, 2, s.C('#ffd21f', True)); s.bx(-13, 0, -29, 3, 3, 3, dk)
    m = mover(6, 0); c = m.reg((-29, 0, -22), (-23, 13, -8), False); r = np.hypot(c.y-4, c.z+15); a_ = np.arctan2(c.y-4, c.z+15); m.put(c, (r < 4) & (r > 2.7) & (np.abs(c.rx+26.5) < 1.6), m.C('#ffd21f')); m.put(c, (r < 3) & (np.abs(np.sin(a_*2)*r) < 1) & (np.abs(c.rx+26.5) < 1), m.C('#c8d2ea')); m.put(c, (r < 1.6) & (np.abs(c.rx+26) < 2), m.C('#5b6684')); m.box((-25, 5, -16), (-22, 6, -14), m.C('#ff3b2f'), m=False); return s, m
def g7():
    s = gym(7, ['#2a1f33', '#3d2c4a', '#1c1424'], '#ff6a00'); lv, l2 = s.C('#ff6a00', True), s.C('#ffc21f', True); rk = s.mixc(['#3a2230', '#54303a', '#241420'], .2, 5); c = s.reg((-29, -1, -31), (-11, 0, -5), False); s.put(c, (np.abs(noise(c.rx, 0*c.rx, c.z, .22, 8)-.5) < .035) & (np.hypot(c.rx-GX, c.z-GZ) > 4), lv, only=True); s.put(c, (c.rx < -26) & (c.z > -24) | (c.z > -8), l2, only=True)
    c = s.reg((-36, -1, -16), (-8, 30, 2), False); r = np.hypot(c.rx+28.5, (c.z+6)*1.2); s.put(c, (r < 7-c.y*.2+noise(c.rx, c.y, c.z, .3, 2)*2) & (c.y < 23) & (c.z < -3), rk); s.put(c, (r < 2.6) & (c.y < 25) & (c.y > 20), l2); s.put(c, (r < 7.4-c.y*.2+noise(c.rx, c.y, c.z, .3, 2)*2) & (np.abs(c.rx+27.5+np.sin(c.y*.5)) < 1.5) & (c.z < -8) & (c.y < 21), lv)                    # chimney with a lavafall
    s.bx(-13.5, 0, -7, 5, 14, 4, rk); s.bx(-13.5, 4, -9, 3, 5, 1, l2); s.bx(-13.5, 14, -7, 6, 2, 5, s.C('#5b6684')); s.box((-26, 14, -8), (-12, 16, -6), s.C('#5b6684'), m=False); [chain(s, x, 9, 14, -7, s.C('#8d97b5')) for x in (-18, -21)]; s.bx(-18, 7, -7, 3, 2, 1, s.C('#c8d2ea')); s.bx(-21, 6, -7, 2, 3, 1, s.C('#c8d2ea'))
    mt = s.C('#8d97b5'); s.bx(GX, 0, -21, 5, 1, 4, s.C('#5b6684')); s.bx(GX, 1, -21, 8, 2, 4, mt); s.bx(GX-5, 2, -21, 2, 1, 2, mt)                                             # anvil
    m = mover(7, 0); m.bx(GX, 3, -21, 2, 1, 5, m.C('#ffc21f', True)); return s, m
def g8():
    s = gym(8, ['#1c3a8a', '#2448a8', '#142c6c'], '#c8d2ea', '#2affff'); cy, w, dk, cu = s.C('#2affff', True), s.C('#ffffff', True), s.C('#2a3450'), s.C('#ff9a3a')
    for x, z, h in ((-28, -7, 22), (-12.5, -7, 22), (-28.5, -28, 11)):
        s.bx(x, 0, z, 5, 3, 5, dk); s.bx(x, 3, z, 2, h-3, 2, dk); [s.bx(x, y, z, 5 if y < h*.6 else 4, 1, 5 if y < h*.6 else 4, cu) for y in range(4, h-1, 2)]; s.ell((x, h+1, z), (2.6, 2.6, 2.6), cy, m=False)
    cl = s.mixc(['#4a5a9a', '#5a6cb0', '#3c4a86'], .12, 4); [s.ell((x, y, z), r, cl, e=2.6, m=False) for x, y, z, r in ((-20, 27, -13, (9, 4, 6)), (-26, 26, -9, (5, 4, 5)), (-14, 26, -9, (5, 4, 5)), (-18, 30, -13, (5, 3, 4)), (-24, 29, -14, (4, 3, 4)))]; s.pole([(-28, 23, -7), (-23, 24.5, -11), (-17, 23.4, -11), (-12.5, 23, -7)], 1, w)      # storm cloud
    m = mover(8, 0); m.pole([(-20, 24, -14), (-18, 21, -15), (-22, 18, -14), (-19, 15, -15), (-20, 11, -14.5)], prof((0, 1.8), (1, 1)), m.C('#ffffff', True)); return s, m
def tent(s, P, r=2.8): pk, cy, vi, dv = s.C('#ff7ae0'), s.C('#2affe0', True), s.C('#5a1fe0'), s.C('#3a0fa8'); s.tube(P, prof((0, r), (.6, r*.68), (1, 1)), lambda c: np.where(np.floor(c.u*16) % 4 == 0, cy, np.where(c.a < -20, pk, np.where(np.floor(c.u*16) % 4 == 2, dv, vi))), m=False)
def g9():
    s = gym(9, ['#1a0f3a', '#26164f', '#120a2a'], '#8a3cff', '#ff5cf0'); st = s.mixc(['#4a3a7a', '#5a4a90', '#3a2c62'], .2, 2); c = s.reg((-30, -1, -33), (-10, 2, -21), False); r = np.hypot((c.rx-GX)/8.6, (c.z+26.5)/4.4); s.put(c, (r < 1) & (r > .78) & (c.y < 1), st); s.put(c, (r < .8) & (c.y < 0), s.C('#12d8c8', True))              # kraken pool
    for P in ([(-28, 0, -7), (-33, 11, -7), (-30, 22, -9), (-23, 25, -13), (-20, 21, -14)], [(-12.5, 0, -7), (-8, 10, -6), (-10, 19, -8), (-15, 21, -11)], [(-28.5, 0, -21), (-34, 8, -21), (-32, 15, -19), (-27, 16, -18)]): tent(s, P)
    sk = s.mixc(['#3a0fa8', '#5a1fe0', '#8a3cff'], .12, 3); s.ell((GX, 6, -6), (6, 8, 3), sk, m=False); s.box((-26, -1, -7), (-14, 1, -5), sk, m=False)
    for sg in (-1, 1): s.bx(GX+sg*3, 7, -9, 4, 3, 2, s.C('#ffe14a', True)); s.bx(GX+sg*2.5, 7, -10, 1, 3, 1, s.C('#120826')); s.box((GX+sg*3-2, 10, -11), (GX+sg*3+2, 11, -8), s.C('#2a0a78'), m=False)
    m = mover(9, 0); tent(m, [(GX, -1, -28), (GX, 6, -30), (GX, 12, -28.5), (GX, 12, -25), (GX, 8, -24)], 2.4); return s, m
def g10():
    s = gym(10, ['#ffffff', '#ffe9a0'], '#ffc400', '#c05cff', cell=3); gd = s.mixc(['#ffc400', '#ffe04a', '#e8a200'], .2, 1); cy, w, vi = s.C('#2affff', True), s.mixc(['#ffffff', '#e8eeff'], .2, 2), s.C('#c05cff', True)
    for x, z, h in ((-28, -7, 20), (-12, -7, 20), (-28.5, -29, 6), (-11.5, -29, 6)): s.bx(x, 0, z, 5, 2, 5, gd); s.bx(x, 2, z, 3, h-4, 3, lambda c: np.where(np.floor(c.rx+c.z) % 3 == 0, s.C('#d8deff'), s.C('#ffffff'))); s.bx(x, h-2, z, 5, 2, 5, gd); s.ell((x, h+2, z), (2.2, 2.6, 2.2), cy, m=False)
    s.box((-30, 18, -9), (-10, 20, -5), gd, m=False); s.fin([(-30, 20), (-10, 20), (-20, 27)], w, at=-7, thick=3, plane='z', m=False); s.bx(GX, 21, -9, 4, 4, 1, vi)
    s.bx(GX, 0, -6.5, 8, 3, 3, gd); s.bx(GX, 3, -6.5, 2, 8, 2, gd); s.bx(GX, 10, -6.5, 10, 2, 2, gd); [s.fin([(GX+q-1, 12), (GX+q+1, 12), (GX+q+1, 15 if q else 17), (GX+q, 17.5 if q else 19), (GX+q-1, 15 if q else 17)], cy, at=-6.5, thick=2, plane='z', m=False) for q in (-4, 0, 4)]                   # trident altar
    m = mover(10, 0); ringx(m, GX, 3, GZ, 6.6, .8, m.C('#ffc400'), 2, 'y')
    for q in range(6): t = q*pi/3; x, z = GX+6.6*cos(t), GZ+6.6*sin(t); m.ell((x, 3.5, z), (1.2, 1.9, 1.2), m.C(('#2affff', '#ff5cf0')[q % 2], True), e=1.4, m=False)
    return s, m
GYMS = [g1, g2, g3, g4, g5, g6, g7, g8, g9, g10]
import moves
MOVERS = [i for i, q in enumerate(moves.MOVES) if 'mover' in q]
def anchor():
    s = Vox('Anchor', .2, (-16, 16), (-6, 32), (-4, 4)); s.static = True; st, rp = s.mixc(['#8a96b8', '#a6b0d0'], .3, 1), s.C('#ffe6b0'); s.box((-1, -3, -1), (1, 9, 1), rp, m=False); s.box((-2, 8, -2), (2, 25, 2), st, m=False); s.box((-7, 10, -2), (7, 13, 2), st, m=False); s.fin([(-13, 17), (-11, 23), (-5, 28), (0, 29), (5, 28), (11, 23), (13, 17), (9, 20), (5, 23), (0, 24), (-5, 23), (-9, 20)], st, at=0, thick=4, plane='z', m=False); return s.finish()
def hammer():
    s = Vox('Hammer', .2, (-10, 10), (-6, 32), (-10, 10)); s.static = True; s.box((-1, -4, -1), (1, 22, 1), s.C('#8a4f22'), m=False); s.box((-5, 20, -5), (5, 29, 5), s.mixc(['#5b6684', '#6c7598'], .3, 1), m=False); [s.box((-6, 19, z), (6, 30, z+2), s.C('#ff8a1f', True), m=False) for z in (-6, 4)]; return s.finish()
PROPS = [anchor, hammer]

def rod(n, L, grip, shaft, reel, tip, extra=None, r=(1.6, .9), path=None):
    s = Vox(f'Rod{n}', .16, (-16, 16), (-8, 92), (-12, 12)); s.static = True; P = path or [(0, 8, 0), (0, L, 0)]; s.tube([(0, -6, 0), (0, 9, 0)], 1.7, grip(s), m=False, up=(0, 0, 1)); s.tube(P, prof((0, r[0]), (1, r[1])), shaft(s), m=False, up=(0, 0, 1)); s.ell((0, 12, -3.4), (2, 3, 3), reel(s), m=False); s.box((2, 11, -5), (4, 13, -3), s.C('#ffffff'), m=False)
    a, y, z = P[-1]; s.ell((a, y, z), (1.6, 1.6, 1.6), s.C(tip, True), m=False)
    if extra: extra(s)
    s.tip = [round(float(v)*s.size, 3) for v in (a, y+1, z)]; return s.finish()
flatc = lambda h, g=False: lambda s: s.C(h, g)
band = lambda *h, k=5, g=None: lambda s: (lambda C_: lambda c: np.array(C_)[(np.floor(c.y/k).astype(int)) % len(C_)])([s.C(q, g is not None and i in g) for i, q in enumerate(h)])
RODS = [
 lambda: rod(1, 46, flatc('#8a5a2c'), band('#a0703a', '#b8844a', k=7), flatc('#6b4a2a'), '#ffe14a', lambda s: s.tube([(1, 26, 0), (6, 33, 1)], 1, s.C('#a0703a'), m=False), path=[(0, 8, 0), (2, 22, 0), (-1, 34, 0), (2, 46, 0)]),
 lambda: rod(2, 52, flatc('#3f7a2a'), lambda s: lambda c: np.where(np.floor(c.y) % 8 == 0, s.C('#3f8a2a'), s.C('#a8d84a')), flatc('#c98a45'), '#7dff5a', lambda s: [s.box((-4, y, -1), (-1, y+1, 1), s.C('#58de2e'), m=False) for y in (24, 40)]),
 lambda: rod(3, 56, flatc('#2a3450'), band('#ff3b2f', '#ffffff', k=6), flatc('#1f8fff'), '#ff5a4a'),
 lambda: rod(4, 58, flatc('#ff9a4a'), band('#ff6fb0', '#ff8ab8', '#e02f8a', k=4), flatc('#8f3bff'), '#ff5cf0', lambda s: [s.tube([(0, y, 0), (d*4, y+3, 0), (d*5, y+8, 0)], 1.2, s.C('#ff5a9a'), m=False) or s.ell((d*5, y+9, 0), (1.4, 1.4, 1.4), s.C('#ffe14a', True), m=False) for y, d in ((20, 1), (32, -1), (43, 1))]),
 lambda: rod(5, 62, band('#2a3450', '#ff8a1f', k=3), band('#c8d2ea', '#8d97b5', k=9), flatc('#ff8a1f'), '#ffffff', lambda s: (s.ell((0, 12, -4), (3, 4.6, 4.6), s.C('#5b6684'), m=False), [s.box((-3, y, -3), (3, y+2, 3), s.C('#5b6684'), m=False) for y in (22, 38, 52)])),
 lambda: rod(6, 66, flatc('#1f1648'), band('#ff5cf0', '#2a1f5a', '#2affe0', '#2a1f5a', k=5, g=(0, 2)), flatc('#8a3cff'), '#2affe0', lambda s: [s.box((-4, y, -4), (4, y+1, 4), s.C('#2affe0', True), m=False) for y in (24, 44)]),
 lambda: rod(7, 70, flatc('#241420'), lambda s: lambda c: np.where(noise(c.rx, c.y, c.z, .35, 3) > .56, s.C('#ff6a00', True), s.C('#3a2230')), flatc('#ff6a00', True), '#ffc21f', lambda s: [s.fin([(0, y), (d*8, y+9), (0, y+6)], s.C('#54303a'), at=0, thick=2, plane='z', m=False) for y, d in ((20, 1), (30, -1), (40, 1), (50, -1))], r=(2.6, 1.4)),
 lambda: rod(8, 74, flatc('#142c6c'), band('#2affff', '#ffffff', k=6, g=(0, 1)), flatc('#c8d2ea'), '#ffffff', lambda s: (s.ell((0, 18, 0), (5, 3, 5), s.C('#2448a8'), m=False), s.tube([(-6, 26, 0), (0, 32, 0), (6, 28, 0)], 1.2, s.C('#2448a8'), m=False)), r=(2, 1.2), path=[(0, 8, 0), (0, 26, 0), (6, 38, 0), (-4, 46, 0), (5, 60, 0), (0, 74, 0)]),
 lambda: rod(9, 78, flatc('#120826'), lambda s: lambda c: np.where(np.floor(c.y/3) % 4 == 0, s.C('#ff7ae0'), np.where(np.floor(c.y/3) % 4 == 2, s.C('#2affe0', True), s.C('#5a1fe0'))), flatc('#ffe14a', True), '#ff5cf0', lambda s: (s.ell((0, 20, 0), (6, 5, 5), s.C('#3a0fa8'), m=False), s.box((-3, 18, -7), (3, 23, -4), s.C('#ffe14a', True), m=False), s.box((-1, 18, -8), (1, 23, -6), s.C('#120826'), m=False)), r=(3.4, 1.4), path=[(0, 8, 0), (5, 34, 2), (-5, 50, -2), (4, 66, 0), (10, 76, 0), (4, 78, 0)]),
 lambda: rod(10, 84, flatc('#7a2fe8'), band('#ffc400', '#ffe566', k=6), flatc('#2affff', True), '#ffffff', lambda s: (s.box((-12, 60, -2), (12, 64, 2), s.C('#ffc400'), m=False), [s.fin([(q-2, 63), (q+2, 63), (q+2, h-6), (q, h), (q-2, h-6)], s.C('#2affff', True), at=0, thick=3, plane='z', m=False) for q, h in ((-10, 82), (10, 82), (0, 91))], [s.box((-4, y, -4), (4, y+3, 4), s.C('#ffe566'), m=False) for y in (18, 36)], s.ell((0, 60, 0), (4, 4, 4), s.C('#c05cff', True), m=False)), r=(2.6, 2)),
]
