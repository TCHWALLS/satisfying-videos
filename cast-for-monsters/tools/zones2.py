"""Zones 6 to 10. Same ground, cliffs and signs as zones.py, new scenery."""
from zones import *
import zones
rnd = lambda *q: [int(round(v)) for v in q]
def arch(s, z, r, cols, H=34, up=(0, 0, 1)): s.used += [(41, z, 12), (-41, z, 12)]; s.pole([(-42, -2, z), (-37, H*.55, z), (-15, H, z), (15, H+1, z), (37, H*.55, z), (42, -2, z)], prof((0, r*1.6), (.3, r), (.5, r*.85), (.7, r), (1, r*1.6)), s.mixc(cols, .14, 4), up=up)
def spike(s, x, y, z, h, a, b, tip, r=2.4, lean=.2):
    t = x*1.7+z; gl = s.C(tip, True); s.pole([(x, y-1, z), (x+h*lean*.5*math.cos(t), y+h*.5, z+h*lean*.5*math.sin(t)), (x+h*lean*math.cos(t), y+h, z+h*lean*math.sin(t))], prof((0, r), (.6, r*.8), (1, .8)), lambda c: np.where(c.u > .74, gl, np.where(np.floor((c.y+c.rx)/2) % 3 == 0, s.C(b), s.C(a))), up=(0, 0, 1), e=3)
# ------------------------------------------------------------------ 6
def frozen_sea():
    s = Zone('Zone6_FrozenSea', 6, ['FROZEN', 'SEA'], 66, ['#7ab8e8', '#9fd4f8', '#5f9fd8'], ['#ffffff', '#eaf6ff', '#d4ecff', '#f6fbff'], ['#8fc4f0', '#6fa8e0', '#b0dcfa'], ['#4a86d0', '#5f9ce4', '#3a70b8', '#7ab4f0'], ['#b8e8ff', '#e8faff', '#8fd8ff'], ['#ffffff', '#e4f4ff', '#c8e8ff'], '#8af6ff', wall=46, sz=(-118, -30)); W = s.C('#ffffff')
    arch(s, -92, 4.6, ['#5fb0f0', '#8fd4ff', '#c8f0ff', '#e8fbff'])
    for i in range(13): u = -30+i*5; yy = 33-(abs(u)/33)**2*13; L = 4+(i*5) % 9; s.bx(u, int(yy-L), -92, 2, L+2, 2, s.C('#c8f0ff')); s.bx(u, int(yy-L-2), -92, 1, 2, 1, s.C('#8af6ff', True)); s.bx(u, int(yy+3), -92, 6, 2, 8, W)
    def pine(x, y, z):
        h = s.r.randint(13, 19); s.bx(x, y-1, z, 3, 6, 3, s.C('#6f4426'))
        for i in range(4): r = 7-i*1.6; Y = y+4+i*(h/4.6); q = s.reg((x-9, Y, z-9), (x+9, Y+h/3, z+9), False); d = np.maximum(np.hypot(q.rx-x, q.z-z), 0)+(q.y-Y)*.55; s.put(q, (d < r) & (q.y > Y) & (q.y < Y+h/3), np.where((q.y > Y+h/3-2.6) | (d > r-1) & (h2(np.floor(q.rx/2), np.floor(q.z/2), i) > .5), W, np.where(h2(np.floor(q.rx/2), np.floor(q.z/2), i+3) > .6, s.C('#1f8a6a'), s.C('#136a58'))))
        s.bx(x, y+h, z, 2, 3, 2, W)
    def igloo(x, z):
        y = s.g(x, z); s.used.append((x, z, 18)); sg = 1 if x > 0 else -1; q = s.reg((x-14, y-2, z-14), (x+14, y+15, z+14), False); r = np.sqrt((q.rx-x)**2+((q.y-y)*1.05)**2+(q.z-z)**2); k = (np.floor(q.y/3) % 2)*2; ed = (np.floor(q.y) % 3 == 0) | (np.floor((np.arctan2(q.z-z, q.rx-x)*11+k)) % 5 == 0); s.put(q, (r < 13.4) & (q.y > y-2), np.where(ed, s.C('#a8d4f4'), W)); s.box((x-sg*18, y-1, z-5), (x-sg*8, y+9, z+5), lambda c: np.where(np.floor(c.y) % 3 == 0, s.C('#a8d4f4'), W), m=False); s.box((x-sg*19, y, z-3), (x-sg*13, y+6, z+3), s.C('#1c3a6a'), m=False); s.box((x-sg*16, y+1, z-2), (x-sg*13, y+5, z+2), s.C('#ffb52e', True), m=False)
    igloo(47, -72); igloo(-47, -58)
    def snowman(x, y, z):
        for r, dy in ((4.4, 2.6), (3.3, 8), (2.6, 12.6)): s.ell((x, y+dy, z), (r, r, r), W, m=False)
        d = -1 if x > 0 else 1; s.bx(x+d*3, y+12, z, 3, 1, 1, s.C('#ff8a1f')); [s.bx(x+d*2, y+13, z+e, 2, 1, 1, s.C(K0)) for e in (-1, 1)]; s.bx(x, y+10, z, 6, 2, 6, s.C('#ff3b4e')); s.bx(x, y+15, z, 6, 1, 6, s.C('#2a3358')); s.bx(x, y+16, z, 4, 4, 4, s.C('#2a3358'))
    K0 = '#17131f'
    def berg(x, y, z, S=1.0): s.blob(x, y+3*S, z, (6*S, 6*S, 6*S), ['#5fb0f0', '#8fd4ff', '#c8f0ff'], 4); s.blob(x+2, y+8*S, z-1, (3.6*S, 6*S, 3.6*S), ['#8fd4ff', '#c8f0ff'], 4); s.bx(x+2, y+13*S, z-1, 5, 2, 5, W)
    s.scatter(lambda x, y, z: berg(x, y, z, 1.3), 5, gap=15); s.scatter(pine, 12, gap=12); s.scatter(snowman, 5, gap=10); s.scatter(lambda x, y, z: [spike(s, x+i*3, y, z+(i*5) % 4-2, 7+(i*7) % 9, '#19a8ff', '#8fe0ff', '#b8f8ff') for i in (-1, 0, 1)], 11, gap=9); s.scatter(lambda x, y, z: s.rock(x, y, z, ('#ffffff', '#d4ecff', '#b0dcfa')), 7); s.scatter(pine, 13, gap=9, top=True)
    for i, (x, z) in enumerate(((-18, -22), (19, -48), (-20, -64), (17, -108), (-17, -134), (20, -144))): s.blob(x, -4, z, (6, 4.4, 5), ['#8fd4ff', '#c8f0ff'], 4); s.bx(x, 0, z, 10, 1, 8, W); i % 2 and berg(x, -1, z, .7)
    return s.finish()
# ------------------------------------------------------------------ 7
def toxic_tide():
    s = Zone('Zone7_ToxicTide', 7, ['TOXIC', 'TIDE'], 77, ['#4a5a2a', '#5f6f34', '#38461f'], ['#6ab82a', '#86d43a', '#4f9a24', '#a4ec4a'], ['#4a3a54', '#3a2c44', '#5c4a68'], ['#3f3650', '#4e4462', '#322a42', '#5f5476'], ['#7ac83a', '#8a5ac8', '#5a8a4a'], ['#6fd82f', '#96f04a', '#c8ff6a'], '#c8ff3c', wall=46, sz=(-30, -122)); N = s.C('#b8ff3c', True); P = s.C('#ff5cf0', True)
    st, st2, st3 = s.C('#7a86a0'), s.C('#5a6480'), s.C('#a4b0c8'); Y, BK = s.C('#ffc81f'), s.C('#1a1a26')
    def barrel(x, y, z, side=False, h=9, r=4):
        q = s.reg((x-r-2, y-2, z-r-6), (x+r+2, y+h+2, z+r+6), False)
        if side: d = np.hypot(q.rx-x, q.y-y-r+1); t = q.z-z+h/2
        else: d = np.hypot(q.rx-x, q.z-z); t = q.y-y+1
        ring = (np.abs(t-h*.27) < .8) | (np.abs(t-h*.73) < .8); s.put(q, (d < r+ring*.7) & (t > 0) & (t < h), np.where(ring | (t < 1), s.C('#c98a0a'), np.where((np.abs(t-h*.5) < 1.6) & (np.floor((q.rx+q.z+300)/2) % 2 == 0), BK, np.where(t > h-1, N, Y))))
    def pile(x, y, z): barrel(x-4, y, z); barrel(x+5, y, z+1); barrel(x, y, z-9, True); barrel(x, y+9, z); s.blob(x+3, y, z+6, (6, 1.6, 5), ['#6fd82f', '#96f04a']); s.bx(x+3, y+1, z+6, 5, 1, 4, N)
    def pipe(sg, z, y=26):          # drain in the cliff, pouring slime to the water
        q = s.reg((sg*50, y-10, z-10), (sg*78, y+10, z+10), False); X = np.abs(q.rx); r = np.hypot(q.y-y, q.z-z); s.used.append((sg*60, z, 10)); s.put(q, (r < 9) & (X > 56) & (X < 77), np.where((np.floor(X) % 7 == 0), st3, np.where(np.floor(X/2) % 3 == 0, st2, st))); s.put(q, (r < 10) & (X > 54) & (X < 57), st3); s.put(q, (r < 6.4) & (X > 53) & (X < 57), s.C('#2f7a1a'))
        lo = s.g(sg*50, z)-1; h = y+4; q = s.reg((sg*46, lo, z-6), (sg*57, h, z+6), False); X = np.abs(q.rx); w = 5+np.floor(h2(np.floor(q.y/4), sg, z)*2); s.put(q, (X > 50+np.clip((q.y-y+6)*.5, 0, 6)) & (X < 56) & (np.abs(q.z-z) < w) & (q.y < y+3), np.where(np.floor(q.z-z+np.sin(q.y*.4)) % 4 == 0, N, np.where(np.floor(q.z-z) % 3 == 0, s.C('#96f04a'), s.C('#6fd82f')))); q = s.reg((sg*22, -8, z-8), (sg*54, 12, z+8), False); X = np.abs(q.rx); G = s.hm(np.floor(q.rx/3)*3+1.5, np.floor(q.z/3)*3+1.5); s.put(q, (X > 30) & (X < 54) & (np.abs(q.z-z) < 4.5+np.sin(X*.4)) & (q.y < G+1) & (q.y > G-2), np.where(h2(np.floor(q.rx/2), np.floor(q.z/2), 4) > .6, N, s.C('#6fd82f')))
    pipe(1, -58); pipe(-1, -94); pipe(1, -132, 22)
    def tower(x, z):                 # cooling tower
        y = s.g(x, z); s.used.append((x, z, 19)); q = s.reg((x-15, y-1, z-15), (x+15, y+42, z+15), False); r = np.hypot(q.rx-x, q.z-z); u = (q.y-y)/40; w = 13.4-6*np.sin(np.clip(u, 0, 1)*pi*.72)+u*2; bd = (np.floor(u*10) == 8) | (np.floor(u*10) == 6); s.put(q, (r < w) & (q.y < y+40) & ~((r < w-2) & (q.y > y+37)), np.where(bd, s.C('#ff4636'), np.where(np.floor(np.arctan2(q.z-z, q.rx-x)*6) % 2 == 0, s.C('#d8dce8'), s.C('#b8c0d4')))); s.blob(x, y+40, z, (8, 3, 8), ['#96f04a', '#c8ff6a']); s.bx(x, y+41, z, 9, 3, 9, N); s.bx(x+2, y+44, z+1, 5, 3, 5, s.C('#c8ff6a')); s.bx(x-1 if x > 0 else x+1, y+10, z, 2, 2, 2, N)
        q = s.reg((x-15, y+13, z-15), (x+15, y+29, z+15), False); r = np.hypot(q.rx-x, q.z-z); u = (q.y-y)/40; w = 13.4-6*np.sin(np.clip(u, 0, 1)*pi*.72)+u*2; dy, dz = q.y-y-20, q.z-z; a = np.hypot(dy, dz); t = np.arctan2(dy, dz)/(pi/3); s.put(q, (r > w-1.4) & (r < w+.8) & (a < 6.5) & ((q.rx-x)*(-1 if x > 0 else 1) > 0), np.where((a < 1.4) | (a > 2) & (np.floor(t+.5) % 2 == 0), BK, Y))
    tower(-47, -50); tower(48, -96)
    def shroom(x, y, z):
        h = s.r.randint(7, 14); a, b = s.r.choice([('#8a3bd8', P), ('#3f9a2a', N), ('#d83b9a', N)]); s.pole([(x, y-1, z), (x+1, y+h, z)], prof((0, 2.2), (1, 1.6)), s.C('#e8f0c8'), up=(0, 0, 1)); s.ell((x+1, y+h+1, z), (7, 4.4, 7), lambda c: np.where(h2(np.floor(c.rx/2), np.floor(c.z/2), 3) > .78, b, s.C(a)), m=False); s.cut(lambda c: (c.y < y+h) & (np.hypot(c.rx-x-1, c.z-z) > 2.4) & (c.y > y+h-4), False, (x-8, y+h-5, z-9), (x+10, y+h, z+9)); s.bx(x+1, y+h-1, z, 7, 1, 7, b)
    def dead(x, y, z): t = s.mixc(['#4a3a54', '#6a5478'], .3, 1); h = 15; s.pole([(x, y-1, z), (x+2, y+h*.5, z), (x, y+h, z)], prof((0, 2.6), (1, 1)), t); [(s.pole([(x+1, y+h*q, z), (x+1+6*math.cos(a), y+h*q+3, z+6*math.sin(a)), (x+1+8*math.cos(a), y+h*q+8, z+8*math.sin(a))], prof((0, 1.4), (1, .8)), t), s.blob(x+1+8*math.cos(a), y+h*q+8, z+8*math.sin(a), (2.6, 2.2, 2.6), ['#6fd82f', '#96f04a'])) for q, a in ((.4, .3), (.55, 2.6), (.7, 4.4))]
    def hazard(x, y, z): d = -1 if x > 0 else 1; s.bx(x, y-1, z, 1, 13, 1, st2); [s.box((x+d-.5, y+12-i, z-i*.62-1), (x+d+.5, y+13-i, z+i*.62+1), BK if i == 9 or i == 0 else Y, m=False) for i in range(10)]; s.box((x+d-1.5, y+5, z-1), (x+d+1.5, y+10, z+1), BK, m=False); s.box((x+d-1.5, y+3.9, z-1), (x+d+1.5, y+4.9, z+1), N, m=False)
    s.scatter(pile, 5, gap=15); s.scatter(shroom, 10, gap=11); s.scatter(hazard, 6, gap=9); s.scatter(dead, 7, gap=11); s.scatter(lambda x, y, z: (s.blob(x, y, z, (6, 2, 5), ['#6fd82f', '#96f04a']), s.bx(x, y+1, z, 6, 1, 5, N), s.bx(x+2, y+2, z+1, 2, 2, 2, N)), 8, gap=8); s.scatter(shroom, 7, gap=12, top=True); s.scatter(dead, 7, gap=11, top=True)
    for i, (x, z) in enumerate(((-19, -30), (18, -64), (-16, -76), (20, -104), (-20, -126), (14, -142))): barrel(x, -5, z, i % 2 == 1); s.blob(x, -6, z, (6, 3, 7), ['#4a5a2a', '#5f6f34'])
    return s.finish()
# ------------------------------------------------------------------ 8
def lava_ocean():
    s = Zone('Zone8_LavaOcean', 8, ['LAVA', 'OCEAN'], 88, ['#5a1f1a', '#7a2a1c', '#421614'], ['#54404a', '#6a5058', '#40303a', '#7e626a'], ['#3a2430', '#2a1822', '#4c3240'], ['#33202c', '#42293a', '#26161f', '#543648'], ['#ff6a1f', '#8a3a2a', '#6a4458'], ['#ff7a1f', '#ffa02f', '#ffd23c'], '#ffb52e', wall=48, sz=(-30, -118)); L1, L2 = s.C('#ff6a1f', True), s.C('#ffd23c', True); rk = s.mixc(['#33202c', '#4c3240', '#6a4c5a'], .2, 3)
    def volcano(x, z, H=50, R=19):
        y = s.g(x, z)-2; s.used.append((x, z, 24)); q = s.reg((x-R-2, y, z-R-2), (x+R+2, y+H+2, z+R+2), False); r = np.hypot(q.rx-x, q.z-z)+(noise(q.rx, q.y, q.z, .18, 2)-.5)*6; w = 6+(R-6)*np.clip(1-(q.y-y)/H, 0, 1)**1.4; a = np.arctan2(q.z-z, q.rx-x); str_ = np.abs(((a+np.sin(q.y*.2)*.16)*2.2) % 2.2-1.1) < .24; body = (r < w) & (q.y < y+H) & ~((r < w-2) & (q.y > y+H-4)); s.put(q, body, rk); s.put(q, body & str_ & (r > w-2) & (q.y > y+4), np.where(np.floor(q.y/3) % 2 == 0, L1, L2)); s.bx(x, y+H-4, z, 7, 2, 7, L2)
        for i, (dx, dz, h) in enumerate(((0, 0, 9), (2, 1, 5), (-2, -1, 6))): s.pole([(x+dx, y+H-3, z+dz), (x+dx*2, y+H+h, z+dz*2)], prof((0, 2.4), (1, 1)), L1 if i else L2, up=(0, 0, 1))
        for i, (dx, dz) in enumerate(((3, 0), (-3, 2), (0, -3))): s.blob(x+dx*1.5, y+H+9+i*3, z+dz*1.5, (5-i*.6, 3.4, 5-i*.6), ['#6a5a66', '#8a7a86'])
    volcano(50, -74); volcano(-50, -104, 42)
    # dragon skull arch over the lane
    bn = s.mixc(['#fff0d8', '#e8cfae', '#c8a888'], .2, 2); s.used += [(40, -52, 12), (-40, -52, 12)]; s.pole([(-41, -3, -52), (-39, 20, -52), (-22, 34, -52), (0, 37, -52), (22, 34, -52), (39, 20, -52), (41, -3, -52)], prof((0, 5.6), (.3, 3.4), (.5, 4), (.7, 3.4), (1, 5.6)), bn, up=(0, 0, 1)); s.ell((0, 41, -50), (13, 9, 11), bn, e=2.8, m=False); s.box((-7, 35, -40), (7, 43, -28), bn, m=False); [s.box((e*5-2.6, 40, -44), (e*5+2.6, 45, -37), s.C('#26161f'), m=False) for e in (1, -1)]; [s.box((e*5-1.4, 41, -43), (e*5+1.4, 44, -38), L1, m=False) for e in (1, -1)]; [s.box((x, 32, -31), (x+2, 36, -29), s.C('#ffffff'), m=False) for x in (-6, -2, 2, 5)]; [s.pole([(e*9, 46, -52), (e*18, 53, -56), (e*21, 62, -62)], prof((0, 3.4), (1, 1)), bn) for e in (1, -1)]
    for i in range(6): e = (-1)**i; u = 12+i*4.2; s.pole([(e*u, 36-i*1.4, -52), (e*(u+1), 29-i*1.5, -52)], prof((0, 2), (1, .8)), bn, up=(0, 0, 1))
    def columns(x, y, z):
        for i, j in ((0, 0), (4, 1), (-4, 1), (1, 4), (2, -4), (-3, -3)): h = 6+int(h2(x+i, z+j, 3)*14); s.bx(x+i, y-1, z+j, 4, h, 4, s.C(['#42293a', '#54364a', '#6a4c5a'][(i+j) % 3])); s.bx(x+i, y-1+h, z+j, 4, 1, 4, s.C('#7e626a')) if (i+j) % 2 else s.bx(x+i, y-1+h, z+j, 2, 1, 2, L1)
    def lavafall(sg, z): q = s.reg((sg*62, 0, z-6), (sg*78, 56, z+6), False); X = np.abs(q.rx); f = WALL-3+np.floor(h2(np.floor(q.z/2), sg, 3)*2); s.put(q, (X > f) & (X < 76) & (np.abs(q.z-z) < 4.6+np.sin(q.y*.3)) & (q.y > s.g(sg*66, z)-1) & (q.y < s.top(sg*72, z)+1), np.where(np.floor(q.z-z+np.floor(q.y/5)) % 3 == 0, L2, L1)); q = s.reg((sg*24, -8, z-8), (sg*70, 14, z+8), False); X = np.abs(q.rx); G = s.hm(np.floor(q.rx/3)*3+1.5, np.floor(q.z/3)*3+1.5); s.put(q, (X > 29) & (X < 70) & (np.abs(q.z-z-2*np.sin(X*.2)) < 3.4) & (q.y < G+1) & (q.y > G-2), np.where(h2(np.floor(q.rx/2), np.floor(q.z/2), 4) > .6, L2, L1)); s.used += [(sg*u, z, 7) for u in (36, 46, 56)]
    lavafall(1, -30); lavafall(-1, -62); lavafall(1, -128); lavafall(-1, -138)
    def fire(x, y, z): s.bx(x, y-1, z, 5, 3, 5, s.C('#26161f')); s.bx(x, y+1, z, 6, 2, 6, s.C('#7e626a')); s.pole([(x, y+2, z), (x+1, y+9, z)], prof((0, 2.6), (.4, 2.4), (1, .8)), lambda c: np.where(c.u > .5, L2, L1), up=(0, 0, 1))
    s.scatter(columns, 9, gap=13); s.scatter(lambda x, y, z: [spike(s, x+i*3, y, z+(i*5) % 4-2, 8+(i*7) % 10, '#2a1c3a', '#5a4478', '#ff8a1f') for i in (-1, 0, 1)], 11, gap=9); s.scatter(fire, 8, gap=8); s.scatter(lambda x, y, z: s.rock(x, y, z, ('#42293a', '#54364a', '#6a4c5a')), 8); s.scatter(columns, 8, gap=12, top=True); s.scatter(fire, 6, gap=9, top=True)
    for i, (x, z) in enumerate(((-19, -24), (18, -72), (-20, -90), (20, -112), (-16, -130), (15, -144))): s.blob(x, -4, z, (6, 5, 6), ['#33202c', '#4c3240'], 4); s.bx(x, 0, z, 6, 2, 5, s.C('#6a4c5a')); spike(s, x, 1, z, 9+i % 3*3, '#2a1c3a', '#5a4478', '#ffb52e')
    return s.finish()
# ------------------------------------------------------------------ 9
def sunken_atlantis():
    s = Zone('Zone9_SunkenAtlantis', 9, ['SUNKEN', 'ATLANTIS'], 99, ['#2a8a9a', '#3aa4b0', '#1f7086'], ['#e8dcc0', '#f6eed8', '#d4c49c', '#fff8e8'], ['#c0a878', '#a88e60', '#d4bc8c'], ['#1f7a9a', '#2a90b0', '#17637f', '#3fa8c4'], ['#f4f0e4', '#ffc400', '#5fd8d0'], ['#1fc49a', '#4aeec0', '#a8ffe0'], '#ffd84a', wall=46, sz=(-124, -34)); W, W2, W3, G, G2, N = s.C('#ffffff'), s.C('#e8e4f0'), s.C('#c8c4dc'), s.C('#ffc400'), s.C('#d08a00'), s.C('#2affe0', True)
    def col(x, y, z, h=20, r=2.6, broken=False):
        s.bx(x, y-1, z, 8, 2, 8, W2); q = s.reg((x-4, y, z-4), (x+4, y+h, z+4), False); d = np.hypot(q.rx-x, q.z-z); s.put(q, (d < r+.4) & (q.y < y+h-(h2(np.floor(q.rx/2), np.floor(q.z/2), 3)*4 if broken else 0)), np.where(np.floor(np.arctan2(q.z-z, q.rx-x)*3.8) % 2 == 0, W, W3))
        if not broken: s.bx(x, y+h-1, z, 7, 1, 7, G); s.bx(x, y+h, z, 8, 2, 8, W2)
    def temple(x, z):
        y = s.g(x, z); s.used += [(x, z+d, 17) for d in (-9, 0, 9)]; sg = 1 if x > 0 else -1
        for i in range(3): s.box((x-13+i, y-2+i*2, z-19+i), (x+13-i, y+i*2, z+19-i), W2 if i % 2 else W, m=False)
        for dz in (-14, -5, 5, 14):
            for dx in (-8, 8): col(x+dx, y+4, z+dz, 19)
        s.box((x-5, y+4, z-10), (x+7, y+23, z+10), W3, m=False); s.box((x-sg*4-2, y+4, z-3), (x-sg*4+2, y+15, z+3), s.C('#12455c'), m=False); s.box((x-sg*5-1.6, y+6, z-1.5), (x-sg*5+1.6, y+12, z+1.5), N, m=False); s.box((x-12, y+24, z-19), (x+12, y+27, z+19), W, m=False); s.box((x-12.5, y+27, z-19.5), (x+12.5, y+28.4, z+19.5), G, m=False)
        for i in range(8): s.box((x-12, y+28+i, z-18+i*2.3), (x+12, y+29+i, z+18-i*2.3), s.C('#1f8ac8') if i % 3 else s.C('#2fa8e0'), m=False)
        s.bx(x, y+36, z, 24, 2, 3, G); s.box((x-sg*13-1, y+29, z-2.5), (x-sg*13+1, y+34, z+2.5), N, m=False); [s.bx(x-sg*11, y+28, z+e, 3, 6, 3, G) for e in (-18, 18)]
    temple(48, -80); temple(-48, -98)
    def statue(x, z):
        y = s.g(x, z); s.used.append((x, z, 15)); d = -1 if x > 0 else 1; m_ = s.mixc(['#e8e4f0', '#ffffff', '#d4d0e4'], .2, 3); s.bx(x, y-1, z, 18, 5, 18, W3); s.bx(x, y+4, z, 15, 2, 15, G); s.pole([(x, y+5, z), (x, y+16, z), (x, y+26, z)], prof((0, 6), (.6, 5.4), (1, 6.6)), m_, up=(0, 0, 1)); s.ell((x, y+33, z), (5, 6, 5), m_, m=False); s.ell((x+d*3, y+29, z), (3.6, 6, 4), s.C('#a8e8d8'), m=False); [s.box((x+d*3.6-1.4, y+34, z+e-1), (x+d*3.6+1.4, y+36, z+e+1), N, m=False) for e in (-2, 2)]; s.bx(x, y+38, z, 9, 2, 9, G); [s.bx(x+i, y+40, z+j, 2, 3, 2, G) for i in (-3, 3) for j in (-3, 3)]
        s.pole([(x, y+25, z+5), (x+d*4, y+24, z+11), (x+d*7, y+26, z+13)], 2.4, m_); s.pole([(x, y+25, z-5), (x+d*3, y+18, z-9), (x+d*6, y+15, z-7)], 2.4, m_); s.box((x+d*8-1, y-1, z+12), (x+d*8+1, y+48, z+14), G, m=False); s.box((x+d*8-1, y+40, z+7), (x+d*8+1, y+42, z+19), G, m=False); [s.box((x+d*8-1, y+42, z+q), (x+d*8+1, y+(54 if q == 12 else 50), z+q+2), N if q != 12 else G, m=False) for q in (7, 12, 17)]
    statue(-48, -56)
    def broken_arch(x, y, z): col(x, y, z-7, 17); col(x, y, z+7, 17); s.pole([(x, y+18, z-7), (x, y+25, z), (x, y+18, z+7)], 2.2, W2); s.bx(x, y+24, z, 4, 4, 4, G); s.bx(x, y+20, z, 2, 3, 2, N)
    def dome(x, y, z): s.bx(x, y-1, z, 14, 7, 14, W); s.box((x-7.5, y+5, z-7.5), (x+7.5, y+7, z+7.5), G, m=False); s.ell((x, y+7, z), (7, 7, 7), lambda c: np.where(np.floor(np.arctan2(c.z-z, c.rx-x)*3) % 2 == 0, G, G2), m=False); s.bx(x, y+13, z, 1, 6, 1, G); [s.box((x+e*7-.8, y+1, z-2), (x+e*7+.8, y+5, z+2), N, m=False) for e in (1, -1)]; [s.box((x-2, y+1, z+e*7-.8), (x+2, y+5, z+e*7+.8), N, m=False) for e in (1, -1)]
    def urn(x, y, z): q = s.reg((x-4, y-1, z-4), (x+4, y+9, z+4), False); w = 1.6+2*np.sin(np.clip((q.y-y+1)/9, 0, 1)*pi*.85); s.put(q, np.hypot(q.rx-x, q.z-z) < w, np.where(np.floor(q.y-y) % 3 == 1, s.C('#1f8ac8'), s.C('#e8824a'))); s.bx(x, y+8, z, 3, 2, 3, G); s.bx(x, y+10, z, 2, 1, 2, N)
    def weed(x, y, z): h = s.r.randint(9, 17); [s.bx(x+i*2+(j//3 % 2), y-1+j, z+(i*3) % 4, 1, 1, 1, s.C('#1fc49a') if j < h-i*2-2 else s.C('#a8ffe0', True)) for i in range(3) for j in range(h-i*2)]
    s.scatter(broken_arch, 4, gap=16); s.scatter(dome, 5, gap=15); s.scatter(lambda x, y, z: col(x, y, z, s.r.randint(8, 16), broken=True), 7, gap=9); s.scatter(urn, 8, gap=7); s.scatter(weed, 9, gap=7); s.scatter(dome, 5, gap=16, top=True); s.scatter(lambda x, y, z: col(x, y, z, s.r.randint(9, 17), broken=bool(s.r.random() > .4)), 9, gap=10, top=True)
    for i, (x, z) in enumerate(((-20, -26), (20, -46), (-20, -70), (20, -104), (-19, -128), (19, -140))): s.blob(x, -7, z, (7, 3, 7), ['#2a8a9a', '#3aa4b0']); col(x, -5, z, 22-i % 3*5, broken=i % 2 == 1)
    return s.finish()
# ------------------------------------------------------------------ 10
def space_tide():
    s = Zone('Zone10_SpaceTide', 10, ['SPACE', 'TIDE'], 101, ['#1a1048', '#2a1a68', '#120a34'], ['#5a3bb8', '#7450d8', '#46309a', '#9470f0'], ['#2a1a5c', '#1f1248', '#3a2674'], ['#20144c', '#2c1c64', '#170e38', '#3c2880'], ['#ff5cf0', '#4a8aff', '#8a5ae8'], ['#8f6af0', '#b894ff', '#e0ccff'], '#7af4ff', wall=48, sz=(-30, -126)); N, P, Y, W = s.C('#7af4ff', True), s.C('#ff5cf0', True), s.C('#fff07a', True), s.C('#ffffff'); mt, mt2, mt3 = s.C('#c8d2ea'), s.C('#8f9ac0'), s.C('#5a6490')
    # portal ring over the lane
    z = -88; s.used += [(41, z, 13), (-41, z, 13)]; q = s.reg((-42, -8, z-5), (42, 74, z+5), False); r = np.hypot(q.rx, q.y-32); a = np.arctan2(q.y-32, q.rx); s.put(q, (r > 34) & (r < 40) & (np.abs(q.z-z) < 4), np.where((r < 35.6) | (np.abs(q.z-z) < 1), N, np.where(np.floor(a*7) % 3 == 0, P, np.where(np.floor(a*14) % 2 == 0, mt2, mt3)))); [s.box((sg*30, -8, z-7), (sg*46, 8, z+7), mt3, m=False) for sg in (1, -1)]; [s.box((sg*31, 8, z-6), (sg*45, 10, z+6), N, m=False) for sg in (1, -1)]
    def planet(x, y, z, r, c, ring=None, h=None):
        h = h or s.r.randint(16, 26); spike(s, x, y, z, h-r+2, '#5a3bb8', '#9470f0', '#7af4ff', 2.8, .0); s.ell((x, y+h, z), (r, r, r), (lambda q: np.where(np.floor((q.y+np.sin(q.rx*.5))/2.4) % 3 == 0, s.C(c[1]), np.where(np.floor((q.y+np.sin(q.rx*.5))/2.4) % 3 == 1, s.C(c[2]), s.C(c[0])))) if ring else s.mixc(c, .26, int(x) % 9), e=2.1, m=False)
        if ring: q = s.reg((x-r*2.1, y+h-r, z-r*2.1), (x+r*2.1, y+h+r, z+r*2.1), False); d = np.hypot(q.rx-x, q.z-z); s.put(q, (d > r-1) & (d < r*1.95) & (np.abs(q.y-y-h-(q.rx-x)*.25) < 1) & ~((d > r*1.4) & (d < r*1.55)), s.C(ring, True), under=True)
    s.used += [(47, -52, 19), (-48, -112, 19)]; planet(48, s.g(47, -52), -52, 11, ['#ffb04a', '#e0743a', '#ffd89a'], '#ffd8ff', 34); planet(-49, s.g(-48, -112), -112, 10, ['#4a8aff', '#2a5ad8', '#8ad0ff'], '#7af4ff', 32)
    def rocket(x, z):
        y = s.g(x, z); s.used.append((x, z, 15)); s.bx(x, y-1, z, 20, 2, 20, mt3); s.bx(x, y+1, z, 16, 1, 16, Y); s.pole([(x, y+5, z), (x, y+22, z), (x, y+38, z)], prof((0, 5), (.3, 7), (.7, 6), (1, 1.2)), lambda c: np.where(c.y > y+31, s.C('#ff3b4e'), np.where((np.floor(c.y-y) == 12) | (np.floor(c.y-y) == 28), s.C('#ff3b4e'), W)), up=(0, 0, 1)); [s.fin([(z+e*4, y+14), (z+e*12, y+7), (z+e*12, y), (z+e*4, y+6)], s.C('#ff3b4e'), at=x, thick=1.4, m=False) for e in (1, -1)]; [s.fin([(x+e*4, y+14), (x+e*12, y+7), (x+e*12, y), (x+e*4, y+6)], s.C('#ff3b4e'), at=z, thick=1.4, plane='z', m=False) for e in (1, -1)]; d = -1 if x > 0 else 1; s.ell((x+d*6, y+23, z), (2, 3.4, 3.4), mt2, m=False); s.ell((x+d*7, y+23, z), (2, 2.3, 2.3), N, m=False); s.bx(x, y+1, z, 6, 5, 6, s.C('#ff8a1f', True))
    rocket(-48, -58)
    def ufo(x, z):
        y = s.g(x, z); s.used.append((x, z, 16)); q = s.reg((x-13, y-1, z-13), (x+13, y+36, z+13), False); r = np.hypot(q.rx-x, q.z-z); s.put(q, (r < 7-(q.y-y)*.13) & (r > 5-(q.y-y)*.13) & (q.y < y+24) & (np.floor(np.arctan2(q.z-z, q.rx-x)*4.8) % 3 == 0), s.C('#8affb0', True)); s.put(q, (r < 13-np.abs(q.y-y-25)*2.2) & (np.abs(q.y-y-25) < 4), np.where((np.abs(q.y-y-25) < 1) & (np.floor(np.arctan2(q.z-z, q.rx-x)*5) % 2 == 0), Y, np.where(q.y > y+25, mt, mt2))); s.ell((x, y+28, z), (6, 6, 6), s.C('#8aeeff'), m=False, under=True); s.bx(x, y-1, z, 10, 2, 10, s.C('#8affb0', True)); s.bx(x, y+33, z, 1, 4, 1, mt); s.bx(x, y+36, z, 2, 2, 2, P)
    ufo(48, -118)
    def crys(x, y, z, S=1.0): [spike(s, x+i*3, y, z+(i*5) % 5-2, (8+(i*7) % 10)*S, *s.r.choice([('#5a3bff', '#8a7aff', '#7af4ff'), ('#c23bd8', '#ff8ae8', '#ff9af8')]), 2.2*S) for i in (-1, 0, 1)]
    def crater(x, y, z): q = s.reg((x-8, y-1, z-8), (x+8, y+4, z+8), False); r = np.hypot(q.rx-x, q.z-z); s.put(q, (r < 8-(q.y-y)*.8) & (r > 4+(q.y-y)*.5) & (q.y < y+3), s.mixc(['#7450d8', '#9470f0'], .3, 2)); s.bx(x, y-1, z, 7, 1, 7, P)
    def dish(x, y, z): d = -1 if x > 0 else 1; s.bx(x, y-1, z, 6, 3, 6, mt3); s.bx(x, y+2, z, 2, 8, 2, mt2); q = s.reg((x-9, y+6, z-9), (x+9, y+24, z+9), False); u = (q.rx-x)*d; r = np.hypot(q.y-y-14, q.z-z); s.put(q, (r < 7.6) & (np.abs(u-r*r*.07+1) < 1.1), np.where(r > 6.4, s.C('#ff5cf0'), W)); s.box((x-.5, y+13.5, z-.5), (x+d*6+.5, y+14.5, z+.5), mt2, m=False); s.bx(x+d*6, y+13, z, 2, 2, 2, P)
    def star(x, y, z): h = s.r.randint(9, 15); s.bx(x, y-1, z, 1, h+2, 1, mt3); s.bx(x, y+h, z, 1, 5, 3, Y); s.bx(x, y+h+1, z, 1, 3, 5, Y); s.bx(x, y+h+2, z, 1, 1, 7, Y)
    s.scatter(lambda x, y, z: planet(x, y, z, s.r.uniform(4, 6), s.r.choice([['#ff6a8a', '#d83b6a', '#ffb0c0'], ['#5fe08a', '#2fa86a', '#b8ffd0'], ['#e8e8ff', '#b0b0e0', '#ffffff'], ['#ff8a3c', '#c2501f', '#ffc08a']])), 6, gap=14); s.scatter(crys, 11, gap=10); s.scatter(crater, 6, gap=11); s.scatter(dish, 4, gap=12); s.scatter(star, 9, gap=7); s.scatter(lambda x, y, z: s.rock(x, y, z, ('#46309a', '#5a3bb8', '#7450d8')), 7); s.scatter(lambda x, y, z: crys(x, y, z, 1.4), 9, gap=12, top=True); s.scatter(star, 6, gap=9, top=True)
    for i, (x, z) in enumerate(((-20, -28), (20, -40), (-19, -68), (19, -108), (-20, -124), (16, -143))): s.blob(x, -3, z, (6, 4.6, 5), ['#46309a', '#5a3bb8', '#7450d8'], 3); crys(x, 0, z, .8)
    return s.finish()
ALL = zones.ALL+[frozen_sea, toxic_tide, lava_ocean, sunken_atlantis, space_tide]
