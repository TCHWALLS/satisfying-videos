"""Stud-voxel icons for the buttons and the shop. The same models are used in Roblox (ViewportFrames, so nothing to upload) and as pictures in the viewer."""
from vox import *
pi = math.pi
def ico(name): s = Vox('Icon_'+name, .25, (-18, 18), (-4, 36), (-14, 14)); s.static = True; return s
def bx(s, x, y, z, w, h, d, col): a, b = math.floor(x-w/2), math.floor(z-d/2); s.box((a, y, b), (a+w, y+h, b+d), col if callable(col) else s.C(col), m=False)
def disc(s, x, y, z, r, d, face, rim, ax='z'):        # a round slab facing the player
    q = s.reg((x-r-1, y-r-1, z-d), (x+r+1, y+r+1, z+d), False); R = np.hypot(q.rx-x, q.y-y); s.put(q, (R < r) & (np.abs(q.z-z) < d/2), np.where(R > r-2, s.C(rim), s.C(face)))
def stack(s, x, z, n, r=6, y=0):
    for i in range(n): q = s.reg((x-r-1, y+i*3, z-r-1), (x+r+2, y+i*3+3, z+r+1), False); dx = (i % 2)*1; R = np.hypot(q.rx-x-dx, q.z-z); s.put(q, R < r, np.where((q.y > y+i*3+2) & (R > r-1.5) | (q.y < y+i*3+1), s.C('#d08a00'), s.C('#ffc81f')))
def cash(n=1):
    s = ico('Cash'+str(n)); G, D, L = '#2fc24a', '#1c8f34', '#a8ffb0'
    rows = {1: [(0, 0)], 2: [(-8, 2), (8, -2)], 3: [(-9, 3), (9, 3), (0, -5)]}[n]
    for i, (x, z) in enumerate(rows):
        H = 6+n*2
        for k in range(H//2): bx(s, x+(k % 2), k*2, z, 14, 2, 9, G if k % 2 else D)
        bx(s, x+.5, 0, z, 5, H, 10, '#fff3d0'); bx(s, x, H, z, 14, 1, 9, L); bx(s, x, H+1, z, 4, 1, 4, '#ffffff')
    if n > 1: stack(s, 0, -8 if n == 2 else 7, 5+n*2, 5)
    if n == 3: stack(s, -11, -7, 4, 5); stack(s, 12, -7, 6, 5)
    return s.finish()
def bolt(col='#ffd21f', rim='#ff8a1f', name='Power'):
    s = ico(name); P = [(3, 34), (-10, 16), (-2, 16), (-6, 0), (11, 20), (3, 20), (9, 34)]; s.fin([(x, y) for x, y in P], s.C(rim), at=0, thick=6, plane='z', m=False); q = s.reg((-14, 0, -6), (14, 35, 6), False); s.put(q, (s.G[q.sl] > 0) & (q.z < 1), s.C(col)); return s
def power(): return bolt().finish()
def two(s, col='#ffffff', x=8, y=0):                 # a chunky "x2" tag in front
    R = {'x': ['10001', '01010', '00100', '01010', '10001'], '2': ['11110', '00001', '01110', '10000', '11111']}; bx(s, x, y-1, -9, 26, 15, 4, '#ff3b7a'); bx(s, x, y-2, -8, 28, 17, 3, '#8a1040')
    for n, ch in enumerate('x2'):
        for r, row in enumerate(R[ch]):
            for c, v in enumerate(row):
                if v == '1': bx(s, x+11.5-n*12-c*2-(0), y+10-r*2, -12, 2, 2, 2, col)
def x2cash(): s = ico('DoubleCash'); stack(s, -8, 4, 9, 7); stack(s, 6, 5, 6, 7); two(s, x=0); return s.finish()
def x2power(): s = bolt(name='DoublePower'); two(s, x=0); return s.finish()
def auto():
    s = ico('AutoTrain'); disc(s, 0, 17, 0, 16, 8, '#2a90ff', '#0f4fb8'); disc(s, 0, 17, -4, 11, 3, '#e8f4ff', '#ffffff'); q = s.reg((-13, 4, -8), (13, 30, -4), False); s.put(q, (q.z < -5) & (4-q.rx > 0) & (np.abs(q.y-17) < 7.5-(4-q.rx)*.62), s.C('#ff8a1f'))
    for a in range(8): bx(s, 15.5*math.cos(a*pi/4), 17+15.5*math.sin(a*pi/4)-2, 0, 5, 5, 6, '#0f4fb8')
    return s.finish()
def crown():
    s = ico('VIP'); q = s.reg((-15, 4, -11), (15, 30, 11), False); R = np.hypot(q.rx, q.z*1.3); a = np.arctan2(q.z*1.3, q.rx); top = 15+9*np.abs(np.cos(a*2.5+pi/2*0)); s.put(q, (R < 14) & (R > 10) & (q.y > 6) & (q.y < top), np.where(q.y < 10, s.C('#d08a00'), s.C('#ffc81f'))); s.put(q, (R < 14.6) & (R > 9.5) & (q.y > 5) & (q.y < 8), s.C('#ffe88a'))
    for i in range(5): b = i*pi/2.5; x, z = 12.4*math.cos(b), 12.4*math.sin(b)/1.3; bx(s, x, 23, z, 4, 4, 4, lambda c, i=i: s.C(['#ff3b4e', '#2affe0', '#ff5cf0'][i % 3], True))
    bx(s, 0, 9, -10, 5, 5, 3, lambda c: s.C('#ff3b4e', True)); return s.finish()
def tank():
    s = ico('TankSpace'); bx(s, 0, 0, 0, 30, 4, 18, '#2b3a66'); bx(s, 0, 4, 0, 28, 16, 16, lambda c: s.mixc(['#2fb8f0', '#5fd4ff', '#8fe8ff'], .2, 2)(c)); bx(s, 0, 20, 0, 30, 3, 18, '#2b3a66')
    for x in (-14, 13): [bx(s, x+.5, 4, z, 2, 17, 2, '#2b3a66') for z in (-8, 7)]
    s.ell((0, 12, -9), (7, 5, 3), s.C('#ff8a1f'), m=False); bx(s, 8, 9, -9, 4, 7, 3, '#ff6a1f'); bx(s, -4, 12, -12, 2, 2, 2, '#17131f'); bx(s, 1, 8, -10, 2, 9, 4, '#ffffff')
    bx(s, 11, 22, -7, 4, 12, 4, '#4aff7a'); bx(s, 11, 26, -7, 12, 4, 4, '#4aff7a'); return s.finish()
def gift():
    s = ico('Starter'); bx(s, 0, 0, 0, 24, 16, 20, '#ff4fa0'); bx(s, 0, 15, 0, 27, 6, 23, '#ff7ac0'); bx(s, 0, 0, 0, 6, 22, 24, '#fff07a'); bx(s, 0, 0, 0, 28, 22, 6, '#fff07a')
    for e in (1, -1): s.tube([(0, 21, 0), (e*8, 28, 0), (e*10, 22, 0), (0, 21, 0)], 2, s.C('#ffd21f'), m=False)
    bx(s, 0, 20, 0, 6, 5, 6, '#ffb01f'); return s.finish()
def party():
    s = ico('Party'); s.tube([(-10, 0, 2), (4, 18, 0)], prof((0, 2), (1, 10)), lambda c: np.where(np.floor(c.u*8) % 2 == 0, s.C('#ff4fa0'), s.C('#ffd21f')), m=False, up=(0, 0, 1)); C = ['#2affe0', '#ff5cf0', '#4aff7a', '#ffffff', '#ff8a1f']
    for i in range(12): a = .1+i*.13; L = 14+(i*5) % 9; x, y = 3+math.cos(a*2)*L*.75, 17+math.sin(a)*L*.8; s.tube([(3, 17, 0), (x, y, (i*7) % 9-4)], .9, s.C(C[i % 5]), m=False); bx(s, x, y-1, (i*7) % 9-4, 3, 3, 3, lambda c, i=i: s.C(C[i % 5], i % 2 == 0))
    return s.finish()
def shop():
    s = ico('Shop'); bx(s, 0, 0, 0, 30, 4, 20, '#a4662f'); bx(s, 0, 4, 2, 26, 14, 14, '#ffe6b0'); bx(s, 0, 4, -5, 26, 8, 4, '#c58a4d'); [bx(s, -12.5+i*5, 18, -1, 5, 5, 22, '#ff3b4e' if i % 2 == 0 else '#ffffff') for i in range(6)]; [bx(s, -12.5+i*5, 15, -11, 5, 4, 3, '#ff3b4e' if i % 2 == 0 else '#ffffff') for i in range(6)]; bx(s, 0, 23, 0, 32, 2, 22, '#ff8a9a'); stack(s, 6, -7, 2, 3, 12); s.ell((-6, 14, -6), (5, 3, 2), s.C('#2a90ff'), m=False); bx(s, 0, 25, 0, 4, 5, 4, '#ffd21f'); return s.finish()
def book():
    s = ico('Index'); bx(s, 0, 0, 0, 26, 32, 10, '#1f6fe0'); bx(s, 1, 2, 0, 26, 28, 7, '#fff6e0'); bx(s, 12, 0, 0, 4, 32, 11, '#134aa0'); bx(s, -1, 6, -6, 18, 20, 2, '#5fb0ff'); s.ell((0, 16, -7), (6.4, 5, 2.4), s.C('#ff8a1f'), m=False); bx(s, 7, 12, -7, 3, 8, 3, '#ffb01f'); bx(s, -4, 16, -9, 2, 2, 2, '#17131f'); return s.finish()
def rebirth():
    s = ico('Rebirth'); q = s.reg((-17, 0, -5), (17, 35, 5), False); R = np.hypot(q.rx, q.y-17); a = np.degrees(np.arctan2(q.y-17, q.rx)) % 360
    for k, c in enumerate(('#b04aff', '#ff5cf0')): m = ((a-k*180) % 360 > 28) & ((a-k*180) % 360 < 172); s.put(q, (R > 9) & (R < 15) & (np.abs(q.z) < 4) & m, s.C(c))
    for k in (0, 1): e = 1-2*k; s.fin([(e*5, 17+e*2), (e*19, 17+e*2), (e*12, 17-e*9)], s.C(['#ff5cf0', '#b04aff'][k] if False else ['#b04aff', '#ff5cf0'][k]), at=0, thick=8, plane='z', m=False)
    s.ell((0, 17, 0), (5, 5, 4), s.C('#ffe8ff', True), m=False); s.tube([(-10, 17, 0), (10, 17, 0)], 1.4, s.C('#ffb0ff'), m=False); return s.finish()
def rod():
    s = ico('Rod'); s.tube([(-13, 0, 0), (-2, 16, 0), (13, 33, 0)], prof((0, 2.6), (1, 1.1)), lambda c: np.where(c.u < .24, s.C('#5a3014'), np.where(np.floor(c.u*14) % 4 == 0, s.C('#ffd21f'), s.C('#2a90ff'))), m=False, up=(0, 0, 1)); disc(s, -4, 9, -3, 5, 6, '#ff3b4e', '#c8d2ea'); bx(s, 12, 14, 0, 1, 19, 1, '#ffffff'); s.ell((12.5, 11, 0), (4, 4, 4), lambda c: np.where(c.y > 11, s.C('#ff3b4e'), s.C('#ffffff')), m=False); return s.finish()
def gym():
    s = ico('Train'); s.tube([(-15, 14, 0), (15, 14, 0)], 2.2, s.C('#c8d2ea'), m=False)
    for e in (1, -1):
        for x, r, c in ((9, 11, '#ff3b4e'), (13, 8, '#b01f3a')): q = s.reg((-18, 2, -13), (18, 27, 13), False); s.put(q, (np.abs(q.rx*e-x) < 2.2) & (np.hypot(q.y-14, q.z) < r), s.C(c))
    return s.finish()
def target(): s = ico('Cast'); [disc(s, 0, 16, -i*2, r, 4, c, c) for i, (r, c) in enumerate(((16, '#ff3b4e'), (12, '#ffffff'), (8, '#ff3b4e'), (4, '#ffd21f')))]; return s.finish()
ALL = [lambda n=n: cash(n) for n in (1, 2, 3)]+[power, x2cash, x2power, auto, crown, tank, gift, party, shop, book, rebirth, rod, gym, target]
