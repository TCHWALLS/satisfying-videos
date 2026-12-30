"""Five lane segments that line up end to end, beach first.
Local space: x across the lane, z from 0 (nearest the beach) to -LEN. Water line is y=0."""
from kit import *
sin, cos, pi = math.sin, math.cos, math.pi
LEN, LANE, BANK, WALL = 150, 27, 66, 78

def place(m, fn, pos, yaw=0, s=1.0, **k):
    a = len(m.B); fn(m, **k); R = euler(yaw); o = V(*pos)
    for i in range(a, len(m.B)): b = m.B[i]; m.B[i] = (o+R@b[0]*s, R@b[1], tuple(x*s for x in b[2]), *b[3:])

def noise(x, z, s=0): return .5*sin(x*.13+s)+.5*sin(z*.11+s*2.1)+.35*sin((x+z)*.21+s*.7)

def terrain(m, bed, ground, trim, dirt, cliff, moss, drip, seed, wall=(26, 44), slab=6.5):
    r = m.rnd; m.joint('Ground', (0, 0, 0), amp=0); m.joint('Cliffs', (0, 0, 0), amp=0); m.part = 'Ground'
    for i in range(6):                                      # sea floor under the lane
        for k in range(16): m.box(((i-2.5)*9.6, -9+r.uniform(-.5, .5)+abs(i-2.5)*.9, -(k+.5)*LEN/16), (9.7, 2, LEN/16+.1), r.choice(bed), style=PLATE, j=.05)
    def height(x, z): return 1.4+max(0, round((x-36)/11+noise(x, z, seed)*.9))*1.5 if x > 36 else 1.4
    m.height = lambda x, z: height(abs(x), z)
    nz = round(LEN/slab); dz = LEN/nz
    for sx in (-1, 1):
        m.part = 'Ground'
        for k in range(nz):
            z = -(k+.5)*dz; e = LANE+2.2*noise(sx*9, z, seed)+r.uniform(-.8, .8); x = e; first = True
            while x < BANK+4:
                w = r.uniform(5, 8.5); h = height(x+w/2, z)
                m.box((sx*(x+w/2), h-.7, z), (w+.05, 1.4, dz+.05), r.choice(ground), style=PLATE, j=.05)
                m.box((sx*(x+w/2+.25), h-3.6, z), (w-.5, 4.6, dz-.1), r.choice(dirt))
                if first:                                   # crumbly bank edge
                    for q in range(3):
                        zz = z+(q-1)*dz/3; m.box((sx*(e-.25), h-.45+r.uniform(-.1, .2), zz), (1.6+r.random(), 1.1, dz/3+.05), r.choice(trim)); m.box((sx*(e+.3), h-2.4-r.random(), zz), (1.5, 3+2*r.random(), dz/3*r.uniform(.7, 1)), r.choice(dirt))
                        if r.random() < .5: m.box((sx*(e-1.6-r.random()*2), -5+r.random()*3, zz), (r.uniform(2, 4), r.uniform(4, 8), r.uniform(2, 3.5)), r.choice(dirt), yaw=r.uniform(-15, 15))
                first = False; x += w
            for q in range(2):                              # loose flagstones
                if r.random() < .5: xx = r.uniform(LANE+5, BANK-6); zz = z+r.uniform(-2, 2); m.box((sx*xx, height(xx, zz)+.2, zz), (r.uniform(1.6, 3), .5, r.uniform(1.4, 2.4)), r.choice(trim), yaw=r.uniform(-12, 12))
        # cliffs: staggered blocks in stepped tiers, mossy caps, hanging drips
        z = 0; m.part = 'Cliffs'
        while z > -LEN+1:
            w = min(r.uniform(5.5, 9), LEN+z); zc = z-w/2; H = r.uniform(*wall)*(1+.25*noise(3, zc, seed)); y = 0; step = 0
            while y < H:
                h = r.uniform(5, 9.5); d = r.uniform(-1.8, 1.8)+step
                m.box((sx*(WALL+d), y+h/2, zc+r.uniform(-.4, .4)), (17, h+.1, w+.25), r.choice(cliff))
                for q in range(2):
                    if r.random() < .55: m.box((sx*(WALL+d-8.6), y+r.uniform(1, h-1), zc+r.uniform(-w/3, w/3)), (r.uniform(.8, 2.2), r.uniform(1.5, 4), r.uniform(1.5, 4)), r.choice(cliff))
                if r.random() < .22:                        # ledge with greenery
                    m.box((sx*(WALL+d-9.4), y+h, zc), (4.4, .9, w*.8), r.choice(moss)); [m.box((sx*(WALL+d-11.3), y+h-.6-q*.0-r.random(), zc+(q-1)*w*.24), (.8, r.uniform(1, 3), w*.18), r.choice(moss)) for q in range(3)]
                y += h; step += r.uniform(.2, 1.3)
            m.box((sx*(WALL+step-.6), H+1.6+max(0, y-H), zc), (19.5, 2.4, w+.3), r.choice(moss), style=PLATE)
            for q in range(4):
                l = r.uniform(1.5, 6.5); m.box((sx*(WALL+step-10.2), y+1.4-l/2, zc+(q-1.5)*w/4), (1.1, l, w/4.4), r.choice(drip))
            z -= w
    m.part = 'Body'

def scatter(m, fn, n, x0=LANE+5, x1=BANK-7, avoid=(), s=(.8, 1.3), **k):
    for _ in range(n):
        for _ in range(30):
            sx = m.rnd.choice((-1, 1)); x = sx*m.rnd.uniform(x0, x1); z = -m.rnd.uniform(5, LEN-5)
            if all(math.hypot(x-a, z-b) > c for a, b, c in avoid): break
        else: continue
        avoid = list(avoid)+[(x, z, 5)]; place(m, fn, (x, m.height(x, z), z), m.rnd.uniform(0, 360), m.rnd.uniform(*s), **k)

# ---- shared props --------------------------------------------------------------
def rock(m, cols=('#9aa0a8', '#7d848e')):
    for i in range(5): m.box((m.rnd.uniform(-1.2, 1.2), .6+m.rnd.random()*.6, m.rnd.uniform(-1.2, 1.2)), (m.rnd.uniform(1.2, 2.6), m.rnd.uniform(1, 2.2), m.rnd.uniform(1.2, 2.6)), m.rnd.choice(cols), yaw=m.rnd.uniform(0, 60), roll=m.rnd.uniform(-12, 12))
def tuft(m, cols=('#5fbf3f', '#86dc52')):
    for i in range(8): a = i*.8; m.spike((.5*cos(a), 0, .5*sin(a)), (cos(a)*.5, 1, sin(a)*.5), m.rnd.uniform(1.2, 2.4), .55, .2, m.rnd.choice(cols))
def crate(m, c='#b57a3e'):
    m.box((0, 1.1, 0), (2.1, 2.1, 2.1), c)
    for x in (-1, 1):
        for z in (-1, 1): m.box((x, 1.1, z), (.35, 2.4, .35), '#7e4f26')
    for y in (.1, 2.1):
        for x in (-1, 1): m.box((x, y, 0), (.4, .35, 2.2), '#7e4f26'); m.box((0, y, x), (2.2, .35, .4), '#7e4f26')
def barrel(m, c='#a4662f'):
    m.loft(Loft([(0, 0, 0), (0, 1.5, 0), (0, 3, 0)], [(0, .95), (.5, 1.25), (1, .95)]), .6, lambda u, a, p: '#59616e' if abs(u-.2) < .07 or abs(u-.8) < .07 else c, aspect=.75)
def lantern(m, h=5, glow='#ffd36b', wood='#6f4526'):
    m.box((0, h/2, 0), (.5, h, .5), wood); m.box((.8, h-.2, 0), (2, .35, .35), wood); m.box((1.5, h-1.4, 0), (.8, 1.1, .8), (glow, True)); m.box((1.5, h-.75, 0), (1.2, .3, 1.2), '#3b3540'); m.box((1.5, h-2.05, 0), (1.1, .25, 1.1), '#3b3540')
def buoy(m, c='#ff4a3d'):
    m.loft(Loft([(0, -.8, 0), (0, .3, 0), (0, 1.6, 0)], [(0, 1.0), (.5, 1.5), (1, .7)]), .55, lambda u, a, p: '#ffffff' if .4 < u < .68 else c); m.box((0, 2.5, 0), (.35, 2.2, .35), '#4a5260'); m.box((0, 3.8, 0), (.8, .8, .8), ('#ffe27a', True))
def lane_buoys(m, c):
    for k in range(5):
        for sx in (-1, 1): place(m, buoy, (sx*23.5, .3, -15-k*30), 0, .9, c=c)

# ---- 1. SHALLOWS ----------------------------------------------------------------
def palm(m, h=17, lean=4):
    P = curve([(0, -.5, 0), (lean*.25, h*.4, 0), (lean, h, 0)])
    m.loft(Loft(P, [(0, 1.15), (.15, .85), (1, .6)], transport=True), .75, lambda u, a, p: '#8a5a2e' if (u*13) % 1 < .3 else m.rnd.choice(['#b97f45', '#c98f52']), aspect=1.1)
    t = P(1)
    for i in range(9):
        a = i*2*pi/9+m.rnd.uniform(-.15, .15); d = V(cos(a), 0, sin(a)); L = m.rnd.uniform(7, 9); f = curve([t, t+d*L*.4+V(0, 2, 0), t+d*L*.8+V(0, .4, 0), t+d*L-V(0, 3, 0)]); q = np.cross(d, [0, 1, 0])
        m.rod(f, .25, .12, 7, '#4f9d34')
        for k in range(9):
            u = .1+k*.1
            for s in (-1, 1): m.spike(f(u), q*s+d*.7-V(0, .35, 0), 3.2*sin(pi*(.25+u*.65)), 1.1, .2, m.rnd.choice(['#46b03a', '#6fd048', '#359a3c']), up=(0, 1, 0))
    for i in range(3): m.ball(t+V(.9*cos(i*2.1), -.9, .9*sin(i*2.1)), .75, .45, '#6b4120')
def shop(m, a='#ff5147', b='#ffffff', sign='#ffc928', icon=None):
    W = ['#c58a4d', '#b3773c', '#d49b5c']
    for i in range(7): m.box((-6+i*2, .3, 0), (1.95, .7, 9), m.rnd.choice(W), style=PLATE)
    for i in range(7): [m.box((-6+i*2, y+.9, 3.6), (1.9, 1.75, .7), m.rnd.choice(W)) for y in np.arange(.6, 8, 1.8)]
    for x in (-6.3, 6.3):
        for z in (-3.6, 3.6): m.box((x, 4.8, z), (.9, 9.6, .9), '#7e4f26')
        for q in range(4): m.box((x, 1.3+q*1.1, 0), (.6, 1.0, 6.6), m.rnd.choice(W))
    for i in range(6): m.box((-5+i*2, 1.7, -3.4), (1.9, 2.6, .7), m.rnd.choice(W))
    m.box((0, 3.2, -3.6), (13, .5, 2.2), '#e8b878')
    for i in range(9):                                        # striped awning
        for q in range(6):
            m.box((-6.4+i*1.6, 11.1-abs(q-2)*.62-(q > 2)*(q-2)*.12, 3.4-q*2.0), (1.62, .45, 2.2), a if i % 2 else b, pitch=-17 if q > 2 else 17 if q < 2 else 0)
        m.box((-6.4+i*1.6, 8.75, -7.4), (1.5, 1.3, .35), a if i % 2 else b); m.box((-6.4+i*1.6, 7.95, -7.4), (.9, .5, .35), a if i % 2 else b)
    m.box((0, 13, -2.6), (8.4, 3.2, .7), '#7e4f26'); m.box((0, 13, -2.95), (7.6, 2.5, .4), sign)
    if icon: icon(m)
    for i in range(5): m.box((-5+i*2.4, 3.9, -3.6), (1.1, .9, 1.1), m.rnd.choice(['#27b4e8', '#ff7a4d', '#7be04f', '#ffd21f', '#c96bff']))
def rod_icon(m):
    m.rod([(-3, 12.2, -3.3), (0, 13.4, -3.3), (2.8, 14, -3.3)], .18, .1, 7, '#5a3014'); m.rod([(2.8, 14, -3.3), (3.1, 13, -3.3), (2.7, 12.3, -3.3), (2.3, 12.8, -3.3)], .1, .1, 6, '#2b3a55')
def fish_icon(m):
    for i in range(7):
        for q in range(5):
            x, y = (i-3)*.5, (q-2)*.45
            if (x/1.7)**2+(y/1.0)**2 < 1: m.box((x-.3, 13+y, -3.25), (.5, .46, .35), '#2568c4')
    for q in range(3): m.box((1.7+q*.35, 13, -3.25), (.36, .5+q*.6, .35), '#2568c4')
    m.box((-1.4, 13.2, -3.45), (.3, .3, .2), '#ffffff')
def lighthouse(m):
    m.loft(Loft([(0, 0, 0), (0, 14, 0), (0, 30, 0)], [(0, 5.4), (.5, 4.0), (1, 3.2)]), 1.5, lambda u, a, p: '#e83a34' if int(u*6) % 2 else '#fff8ec', thick=1.0)
    for i in range(20): a = i/20*2*pi; m.box((6.2*cos(a), .8, 6.2*sin(a)), (2.1, 1.8, 1.6), m.rnd.choice(['#9aa0a8', '#7d848e']), yaw=90-math.degrees(a)); m.box((4.4*cos(a), 30.4, 4.4*sin(a)), (1.5, .8, 1.8), '#3a4354', yaw=90-math.degrees(a)); m.box((4.9*cos(a), 31.6, 4.9*sin(a)), (.25, 1.8, .25), '#3a4354'); m.box((4.9*cos(a), 32.5, 4.9*sin(a)), (1.6, .25, .3), '#ffc928', yaw=90-math.degrees(a))
    m.loft(Loft([(0, 30.8, 0), (0, 35, 0)], [(0, 2.4), (1, 2.4)]), 1.2, lambda u, a, p: ('#ffe98a', True))
    for i in range(8): a = i*pi/4; m.box((2.7*cos(a), 33, 2.7*sin(a)), (.4, 4.6, .4), '#3a4354')
    m.loft(Loft([(0, 35, 0), (0, 37, 0), (0, 40, 0)], [(0, 3.9), (.5, 2.2), (1, .3)]), .9, '#d8302f'); m.box((0, 40.8, 0), (.6, 2, .6), '#ffc928')
    m.box((0, 2.6, -5.2), (2.8, 5, .8), '#7e4f26'); m.box((0, 5.4, -5.1), (3.4, .7, 1.1), '#ffc928')
    for y in (12, 20): m.box((0, y, -4.6+y*.03), (1.6, 2.2, .8), '#2b5fa8'); m.box((0, y-1.4, -4.8+y*.03), (2.2, .4, 1), '#ffc928')
def umbrella(m, a='#27b4e8', b='#ffffff'):
    m.bar((0, 0, 0), (.6, 7.6, 0), .3, .3, '#f3e6c8'); 
    for i in range(12):
        t = i/12*2*pi; d = V(cos(t), 0, sin(t))
        for k in range(3): r = .8+k*1.25; m.add(V(.6, 7.7-.22*(k+.3)**2, 0)+d*r, np.column_stack([np.cross([0, 1, 0], d), norm(V(0, 1, 0)+d*.25*k), np.cross(np.cross([0, 1, 0], d), norm(V(0, 1, 0)+d*.25*k))]), (.55*r+.25, .28, 1.4), a if i % 2 else b)
    for i in range(5): m.box((-2.6, .75, 2.4-i*1.05), (2.3, .35, .95), a if i % 2 else b); 
    for i in range(3): m.box((-2.6, 1.2+i*.75, 2.9+i*.55), (2.3, .3, .95), a if i % 2 else b, pitch=-55)
    for x in (-3.6, -1.6): m.box((x, .4, 2), (.25, .8, .25), '#b3773c'); m.box((x, .4, -1.8), (.25, .8, .25), '#b3773c')
def sandcastle(m):
    S = ['#f3cf7a', '#e8bd5e', '#ffdf95']
    for x in (-4, 4):
        for z in (-4, 4):
            m.loft(Loft([(x, 0, z), (x, 7, z)], [(0, 2.0), (1, 1.6)]), .8, lambda u, a, p: m.rnd.choice(S))
            for i in range(8): a = i*pi/4; m.box((x+1.6*cos(a), 7.4, z+1.6*sin(a)), (.8, 1.1, .8), S[i % 2], yaw=-math.degrees(a)) if i % 2 else None
            m.loft(Loft([(x, 7, z), (x, 10, z)], [(0, 1.6), (1, .1)]), .6, '#ff7a4d' if x*z > 0 else '#27b4e8'); m.box((x, 10.8, z), (.2, 2, .2), '#7e4f26'); m.box((x+.7, 11.4, z), (1.3, .8, .15), '#ffd21f')
    for s in (-1, 1):
        for i in range(6): 
            for y in range(4): m.box((-2.5+i, .6+y*1.15, s*4), (1.02, 1.17, 1.3), m.rnd.choice(S)); m.box((s*4, .6+y*1.15, -2.5+i), (1.3, 1.17, 1.02), m.rnd.choice(S))
            if i % 2: m.box((-2.5+i, 5, s*4), (.9, .8, 1.3), S[2]); m.box((s*4, 5, -2.5+i), (1.3, .8, .9), S[2])
    for y in range(9): r = 2.5-y*.17; m.box((0, .7+y*1.25, 0), (2*r, 1.27, 2*r), S[y % 3]);
    m.loft(Loft([(0, 11.5, 0), (0, 15.5, 0)], [(0, 2.1), (1, .1)]), .65, '#ff5f8f'); m.box((0, 1.5, -4.7), (2.2, 3, .5), '#6b4120')
def pier(m):
    for i in range(24):
        m.box((0, 2.4, -i*1.55), (6, .5, 1.45), m.rnd.choice(['#b3773c', '#c58a4d', '#a4662f']), roll=m.rnd.uniform(-1, 1))
        if i % 5 == 0:
            for s in (-1, 1): m.box((s*3, -1.5, -i*1.55), (.9, 10.5, .9), '#7e4f26'); m.box((s*3, 3.9, -i*1.55), (1.1, .4, 1.1), '#ffffff')
        if i % 5 and i < 21: 
            for s in (-1, 1): m.box((s*3, 3.1-.25*sin((i % 5)/5*pi), -i*1.55), (.25, .25, 1.6), '#e2c48c')
def shallows():
    m = Model('Zone1_Shallows', 101); S = ['#ffd267', '#f8c552', '#ffdb80']
    terrain(m, ['#f0dc9a', '#e6cf86', '#f7e7b0'], S, ['#fff0bd', '#ffe39a', '#f3cf7a'], ['#d9a349', '#c98f3c', '#e0b05a'], ['#d8a15e', '#c98d4b', '#e4b273', '#bd7f42'], ['#5fc043', '#7fd84f', '#49a83c'], ['#5fc043', '#8be05a', '#d8a15e'], 1, wall=(20, 34))
    place(m, lighthouse, (-50, 4, -112), 60); place(m, shop, (44, 3.4, -34), 62, 1.15, icon=rod_icon); place(m, shop, (-46, 3.4, -36), -62, 1.15, a='#27b4e8', sign='#fff1c9', icon=fish_icon)
    place(m, sandcastle, (47, 3.6, -84), 20, 1.15); place(m, pier, (-30, 0, -78), -90, .8)
    av = [(-50, -112, 13), (44, -34, 14), (-46, -36, 14), (47, -84, 12), (-33, -78, 6)]
    for x, z in ((34, -8), (-35, -10), (37, -62), (-41, -66), (57, -104), (36, -124), (-35, -138), (56, -58), (-58, -84), (58, -140), (-58, -14)): place(m, palm, (x, m.height(x, z), z), m.rnd.uniform(0, 360), m.rnd.uniform(.85, 1.2)); av.append((x, z, 5))
    for i, (x, z) in enumerate(((35, -98), (-36, -96), (38, -138), (36, -110))): place(m, umbrella, (x, m.height(x, z), z), i*50, 1, a=['#27b4e8', '#ff5f8f', '#ffb52e', '#46c464'][i]); av.append((x, z, 6))
    scatter(m, crate, 7, avoid=av); scatter(m, tuft, 24, avoid=av); scatter(m, rock, 12, avoid=av, cols=('#e4b273', '#c98d4b')); lane_buoys(m, '#ff4a3d'); return m

# ---- 2. CORAL REEF ----------------------------------------------------------------
CORAL = ['#ff5f8f', '#ff8a4d', '#ffc23d', '#b26bff', '#46e0c0', '#ff9ad5', '#ff4f6d']
def branch(m, c=None, h=7):
    c = c or m.rnd.choice(CORAL)
    def grow(p, d, l, r, n):
        q = p+d*l; m.bar(p-d*r*.5, q, r*2, r*2, mix(c, '#ffffff', .12*(3-n)), up=(.2, .1, 1))
        if n == 0: m.box(q, np.ones(3)*r*2.6, mix(c, '#ffffff', .55)); return
        for _ in range(3 if n > 1 else 2): grow(q, norm(d+V(m.rnd.uniform(-.8, .8), .25, m.rnd.uniform(-.8, .8))), l*.72, r*.74, n-1)
    grow(V(0, 0, 0), V(0, 1, 0), h*.32, .8, 3)
def table(m, c=None):
    c = c or m.rnd.choice(CORAL); m.loft(Loft([(0, 0, 0), (0, 4, 0)], [(0, 1.1), (1, .8)]), .7, mix(c, '#5a2a6a', .4))
    for y, r in ((4.2, 5), (5.9, 3.4), (7.2, 2)): 
        n = int(r*4.4)
        for i in range(n): a = i/n*2*pi; [m.box((q*cos(a), y+.35*(q/r), q*sin(a)), (2*pi*q/n*1.15+.1, .7, r/3.1), mix(c, '#ffffff', .5 if q > r*.8 else .1), yaw=90-math.degrees(a)) for q in (r*.35, r*.65, r*.93)]
def tubes(m, c=None):
    c = c or m.rnd.choice(CORAL)
    for i in range(6): a = i*1.1; h = m.rnd.uniform(3, 8); b = V(1.2*cos(a), 0, 1.2*sin(a)); m.loft(Loft([b, b+V(cos(a)*h*.15, h, sin(a)*h*.15)], [(0, .6), (.8, .85), (1, 1.0)]), .6, lambda u, an, p: '#3a1030' if u >= 1 else mix(c, '#ffffff', u*.35), aspect=1.4)
def brain(m, c=None):
    c = c or m.rnd.choice(CORAL); m.ball((0, 1, 0), (3.2, 2.6, 3.2), .75, lambda u, a, p: None if p[1] < 0 else mix(c, '#4a1a4a', .45) if (int(p[0]*1.3+20)+int(sin(p[2]*1.4)*1.6+20)) % 3 == 0 else c)
def anemone(m, c=None):
    c = c or m.rnd.choice(CORAL); m.ball((0, .5, 0), (1.7, .9, 1.7), .6, mix(c, '#4a1a4a', .3))
    for i in range(22): a = i*2.4; r = .33*math.sqrt(i); b = V(r*cos(a), .9, r*sin(a)); t = b+V(cos(a)*r*.7, 2.8, sin(a)*r*.7); m.rod([b, (b+t)/2+V(.2*sin(a), 0, .2), t], .26, .18, 3, c); m.box(t, np.ones(3)*.6, mix(c, '#ffffff', .6))
def clam(m):
    for up in (0, 1):
        for i in range(11):
            t = (i-5)/5; a = t*1.15; d = V(sin(a), 0, -cos(a)); R = 7.5*(1-.06*(i % 2))
            f = curve([(0, .6+up*.8, 3), V(0, .3+up*4.2, 3)+d*R*.55, V(0, 1.6+up*7.6, 3)+d*R*(.98 if not up else .72)])
            for k in range(7): u = (k+.5)/7; q = f(u); w = 1.0+u*1.15; m.add(q, frame(f(u+.07)-f(u-.07), (0, 1, 0)), (w, R/7*1.35, .9), mix('#7a4fd0' if i % 2 else '#9a70f0', '#e9dcff', u*u))
    for i in range(9): a = (i-4)*.27; m.box((5*sin(a), 1.6+.3*(i % 2), 3-5*cos(a)), (1.7, 1.2, 1.6), '#ff7ab8', yaw=-math.degrees(a))
    m.ball((0, 3.1, -.5), 1.8, .55, lambda u, a, p: ('#fff6e8', True) if m.rnd.random() < .85 else ('#ffd9ec', True))
def arch(m):
    P = curve([(-46, 0, 0), (-41, 20, 1), (-25, 33, -1), (0, 38, 0), (25, 33, 1), (41, 20, -1), (46, 0, 0)]); L = Loft(P, [(0, 7), (.25, 4.6), (.5, 3.6), (.75, 4.6), (1, 7)], up=(0, 0, 1))
    m.loft(L, 2.0, lambda u, a, p: m.rnd.choice(['#e8739a', '#d65f8c', '#f08fb0', '#c9548a']), thick=1.6, lift=.35)
    for i in range(48):
        u = .05+.9*i/48; p, n, *_ = L.at(u, m.rnd.uniform(0, 360)); c = m.rnd.choice(CORAL)
        if n[1] > .2: 
            for q in range(4): d = norm(n+V(m.rnd.uniform(-.6, .6), .3, m.rnd.uniform(-.6, .6))); m.rod([p-n*.3, p+d*1.6, p+d*2.6+V(0, .8, 0)], .45, .28, 3, c); m.box(p+d*2.6+V(0, 1, 0), np.ones(3)*.8, mix(c, '#ffffff', .5))
        else: l = m.rnd.uniform(3, 8); [m.box(p-V(0, .8+k*1.1, 0), (.8, 1.05, .8), '#46e0c0' if k % 2 else '#27b09a') for k in range(int(l))]; m.box(p-V(0, 1+int(l)*1.1, 0), (1.2, 1.2, 1.2), ('#ffd9f2', True))
def coral_reef():
    m = Model('Zone2_CoralReef', 102)
    terrain(m, ['#8fe0d2', '#79d2c6', '#a8ecdc'], ['#ffb7a3', '#ffa892', '#ffc6b3'], ['#ffe0d2', '#ffd0bd', '#ff8fa8'], ['#d9728c', '#c95f80', '#e88a9c'], ['#5b7fd6', '#4a6cc4', '#6f94e6', '#4460ae'], ['#ff7ab0', '#ff97c4', '#f0619c'], ['#ff7ab0', '#b26bff', '#46e0c0', '#ffb0d4'], 2, wall=(22, 38))
    place(m, arch, (0, 0, -92)); place(m, clam, (-43, 3, -44), -70, 1.35); av = [(-43, -44, 14), (-44, -92, 12), (44, -92, 12)]
    for x, z, y in ((43, -40, 25), (-47, -128, 80)): place(m, table, (x, m.height(x, z)-.3, z), y, 2.1); av.append((x, z, 12))
    for f, n, s in ((branch, 16, (1, 1.9)), (tubes, 10, (.9, 1.5)), (brain, 9, (.8, 1.4)), (table, 6, (.8, 1.2)), (anemone, 12, (.8, 1.3))): scatter(m, f, n, avoid=av, s=s)
    scatter(m, tuft, 16, avoid=av, cols=('#46e0c0', '#ff9ad5')); lane_buoys(m, '#ff5f8f'); return m

# ---- 3. KELP FOREST ----------------------------------------------------------------
def kelp(m, h=34, lean=3):
    f = curve([(0, -1, 0), (m.rnd.uniform(-lean, lean), h*.35, m.rnd.uniform(-lean, lean)), (m.rnd.uniform(-lean, lean), h*.7, m.rnd.uniform(-lean, lean)), (m.rnd.uniform(-lean, lean)*2, h, m.rnd.uniform(-lean, lean))])
    m.rod(f, .8, .3, int(h/2.2), lambda t: '#6d8f2c' if int(t*30) % 2 else '#7fa437'); n = int(h/1.9)
    for i in range(n):
        t = (i+1)/n; a = i*2.2; d = V(cos(a), .25-.5*(1-t), sin(a)); c = m.rnd.choice(['#3fa04a', '#5cc254', '#2f8a4a', '#8fd05a']); L = 6.5*(1.05-.45*t); p = f(t)
        m.box(p+V(cos(a), 0, sin(a))*.8, np.ones(3)*1.0, '#c9c04a'); q = V(-sin(a), .9, cos(a)); [m.spike(p+V(0, o*.7, 0), V(cos(a+o), .55-.75*o, sin(a+o)), L*(1.15-.2*o), 2.5, .35, mix(c, '#d8f07a', .22*o), up=(-sin(a+o), .8, cos(a+o))) for o in (0, 1.1, 2.4)]
def shroom(m, c='#37d6a8'):
    m.loft(Loft([(0, 0, 0), (.3, 3, 0)], [(0, .7), (1, .5)]), .6, '#e6e2c0')
    for y, r in ((3.0, 2.6), (3.8, 1.9), (4.5, 1.0)): n = int(r*5); [m.box((.3+r*.6*cos(i/n*2*pi), y, r*.6*sin(i/n*2*pi)), (2*pi*r*.6/n*1.7, .9, r*.85), (c, True) if i % 3 == 0 else mix(c, '#0f5a3f', .35), yaw=90-i/n*360) for i in range(n)]
def bigtree(m, h=46):
    m.loft(Loft([(0, -1, 0), (1.5, h*.45, 1), (0, h, 0)], [(0, 6), (.12, 3.8), (.7, 2.8), (1, 2.2)]), 1.7, lambda u, a, p: '#3fa04a' if m.rnd.random() < .16 else m.rnd.choice(['#6b5a34', '#5a4a2b', '#7a6a3e']), thick=1.3, aspect=1.6)
    for i in range(6): a = i*pi/3; m.loft(Loft([(3*cos(a), 3, 3*sin(a)), (7*cos(a), 1.2, 7*sin(a)), (10*cos(a), -1, 10*sin(a))], [(0, 1.8), (1, .5)]), 1.2, '#5a4a2b')
    for k in range(7):
        a = k*.9; c = V(9*cos(a), h-3+3*sin(k*2.3), 9*sin(a)) if k < 6 else V(0, h+4, 0)
        for i in range(26): b = i*2.4; r = 1.25*math.sqrt(i); m.box(c+V(r*cos(b), 1.6-(r/6.4)**2*3.4+m.rnd.random(), r*sin(b)), (3, 1.7, 3), m.rnd.choice(['#2f8a4a', '#3fa04a', '#5cc254', '#267a45']), yaw=m.rnd.uniform(0, 90))
        for i in range(6): b = i*1.05; l = m.rnd.uniform(4, 11); m.spike(c+V(5.4*cos(b), -.4, 5.4*sin(b)), (0, -1, 0), l, 1.3, .35, m.rnd.choice(['#5cc254', '#8fd05a']))
def hut(m):
    W = ['#9a6a3a', '#8a5a2e', '#ae7c48']
    for i in range(9): m.box((-8+i*2, 0, 0), (1.95, .7, 15), m.rnd.choice(W))
    for x in (-8, 8):
        for z in (-6.5, 6.5): m.box((x, -5, z), (.9, 11, .9), '#5a3a1e'); m.box((x, 1.8, z), (.7, 3.4, .7), '#5a3a1e')
    for i in range(9): m.box((-8+i*2, 2.2, -7), (.3, 2, .3), '#5a3a1e')
    m.box((0, 3.1, -7), (17, .35, .5), W[2])
    for y in range(6):
        for i in range(5): 
            if not (1 <= i <= 1 and y < 4): m.box((-4+i*2, .9+y*1.2, -2.5), (2, 1.18, .7), m.rnd.choice(W))
            m.box((-4+i*2, .9+y*1.2, 5), (2, 1.18, .7), m.rnd.choice(W)); m.box((5, .9+y*1.2, -1.75+i*1.5), (.7, 1.18, 1.5), m.rnd.choice(W)); m.box((-5, .9+y*1.2, -1.75+i*1.5), (.7, 1.18, 1.5), m.rnd.choice(W))
    m.box((2, 4.4, -2.9), (2.4, 2, .4), ('#ffd36b', True)); m.box((2, 3.2, -3), (3, .4, .7), '#5a3a1e')
    for s in (-1, 1):
        for r in range(6):
            for i in range(8): m.box((s*(.9+r*1.15), 12-r*.95, -5+i*1.75), (1.6, .5, 1.85), m.rnd.choice(['#3fa04a', '#2f8a4a', '#5cc254']), roll=-s*39)
    m.box((0, 12.4, 1), (1.1, .8, 14.6), '#5a3a1e')
def bridge(m, w=88):
    n = 46
    for i in range(n+1):
        t = i/n; x = (t-.5)*w; y = -6*sin(pi*t); m.box((x, y, 0), (1.5, .4, 4.4), m.rnd.choice(['#9a6a3a', '#8a5a2e', '#ae7c48']), roll=math.degrees(math.atan(-6*pi*cos(pi*t)/w)))
        for s in (-1, 1): m.box((x, y+2.6, s*2.2), (w/n*1.05, .28, .28), '#d9c07a', roll=math.degrees(math.atan(-6*pi*cos(pi*t)/w)));  m.box((x, y+1.3, s*2.2), (.2, 2.6, .2), '#d9c07a') if i % 3 == 0 else None
        if i % 8 == 4: m.box((x, y-1.2, 2.2), (.9, 1.2, .9), ('#ffd36b', True)); m.box((x, y-.5, 2.2), (1.2, .3, 1.2), '#3b3540')
def kelp_forest():
    m = Model('Zone3_KelpForest', 103)
    terrain(m, ['#2f7a5a', '#286b50', '#3a8a66'], ['#4fa84a', '#5cb852', '#439a46'], ['#a6b86a', '#8fd05a', '#92a65a'], ['#5a5a3a', '#6b6a42', '#4c4e34'], ['#3f6e62', '#356055', '#4c7f70', '#2d5249'], ['#4fb84a', '#66cc55', '#3a9a44'], ['#4fb84a', '#8fe05a', '#2f8a4a'], 3, wall=(30, 50))
    place(m, bigtree, (-48, 3, -62), 0, 1.0); place(m, bigtree, (50, 3, -70), 90, .95); place(m, bridge, (0, 24, -66), 2); place(m, hut, (43, 11, -36), 70, 1.0)
    av = [(-48, -62, 13), (50, -70, 13), (43, -36, 15)]
    for i in range(24):
        sx = -1 if i % 2 else 1; x = sx*m.rnd.uniform(29, 60); z = -5-i*5.4; 
        if all(math.hypot(x-a, z-b) > c for a, b, c in av): place(m, kelp, (x, m.height(x, z), z), 0, m.rnd.uniform(.8, 1.15), h=m.rnd.uniform(24, 40)); av.append((x, z, 4))
    for z in (-56,): [place(m, kelp, (sx*m.rnd.uniform(15, 20), -8, z+sx*5), 0, .8, h=26) for sx in (-1, 1)]
    scatter(m, shroom, 14, avoid=av, s=(.8, 1.7)); scatter(m, rock, 14, avoid=av, cols=('#5a7a5a', '#4a6a50', '#5cb852')); scatter(m, tuft, 26, avoid=av); scatter(m, lantern, 8, avoid=av, s=(1.1, 1.4)); lane_buoys(m, '#ffb52e'); return m

# ---- 4. DEEP BLUE ------------------------------------------------------------------
def crystal(m, c=None, n=6):
    c = c or m.rnd.choice(['#35d8ff', '#6a7bff', '#c05cff', '#4affd8'])
    for i in range(n):
        a = i*2.3; d = norm(V(cos(a)*.45*(i > 0), 1, sin(a)*.45*(i > 0))); h = (8 if i == 0 else m.rnd.uniform(3, 6)); w = 1.7 if i == 0 else m.rnd.uniform(.8, 1.3); b = V(cos(a), 0, sin(a))*(i > 0)*1.3; cc = mix(c, '#ffffff', m.rnd.random()*.35)
        m.bar(b, b+d*h*.75, w, w, (cc, True) if i % 2 == 0 else cc, up=(1, 0, 1)); m.spike(b+d*h*.74, d, h*.3, w, w, (mix(cc, '#ffffff', .4), True), up=(1, 0, 1), shape=TAPER)
def jelly(m, c='#c07bff'):
    for y, r in ((0, 3), (1, 2.7), (1.9, 1.9), (2.5, .9)): n = max(5, int(r*4.5)); [m.box((r*.62*cos(i/n*2*pi), y, r*.62*sin(i/n*2*pi)), (2*pi*r*.62/n*1.6, 1.05, r*.8), (mix(c, '#ffffff', .15*(i % 3)), True), yaw=90-i/n*360) for i in range(n)]
    for i in range(8): a = i*pi/4; f = curve([(2*cos(a), 0, 2*sin(a)), (2.4*cos(a+.3), -3, 2.4*sin(a+.3)), (1.6*cos(a), -6-(i % 3), 1.6*sin(a))]); m.rod(f, .28, .12, 6, (mix(c, '#7df0ff', .5), True))
def ribs(m):
    B = ['#e9e4d2', '#d8d1ba', '#f6f2e4']; S = lambda t: V(3*sin(t*5), 37-7*(2*t-1)**2, 40-80*t)
    m.loft(Loft(S, [(0, 1.6), (.5, 2.4), (1, 1.3)]), 1.6, lambda u, a, p: m.rnd.choice(B))
    for i in range(16): p = S((i+.5)/16); m.box(p+V(0, 2.6, 0), (1.0, 3.0, 1.6), B[2], pitch=-20); m.box(p, (4.6, 3.4, 2.4), B[0])
    for i in range(8):
        t = .1+i*.105; p = S(t); w = 44*(1-.35*(2*t-1)**2)
        for s in (-1, 1): m.loft(Loft([p, p+V(s*w*.62, -1.5, -2), V(s*w, p[1]*.55, p[2]-3), V(s*w*.86, 1, p[2]-2)], [(0, 1.5), (.5, 1.4), (1, .7)], up=(0, 0, 1)), 1.45, lambda u, a, p: m.rnd.choice(B), aspect=1.5)
def skullw(m):
    B = ['#e9e4d2', '#d8d1ba', '#f6f2e4']
    L = Loft([(0, 5, 8), (0, 7, 0), (0, 4.6, -10), (0, 2.4, -19)], [(0, 4), (.3, 6.6), (.6, 3.6), (1, .9)], [(0, 3), (.3, 5.2), (.6, 2.4), (1, .7)]); m.loft(L, 1.4, lambda u, a, p: None if .22 < u < .4 and (-8 < a < 42 or 138 < a < 188) else m.rnd.choice(B))
    m.ball((0, 6.5, 0), (5, 3.8, 5), 1.6, lambda u, a, p: ('#35d8ff', True) if abs(p[0]) > 3 else '#151a3a')
    for s in (-1, 1): m.loft(Loft([(s*5.6, 3, 4), (s*6, .6, -5), (s*2, .2, -17)], [(0, 1.5), (1, .7)]), 1.1, lambda u, a, p: m.rnd.choice(B)); [m.spike((s*(4.9-k*.42), 3.9-k*.28, -3-k*1.7), (0, -1, 0), 2.2, .9, .8, B[2]) for k in range(8)]
def bell(m):
    m.loft(Loft([(0, 1.5, 0), (0, 6, 0), (0, 10.5, 0), (0, 12.6, 0)], [(0, 4.6), (.35, 4.9), (.75, 3.9), (1, 1.4)]), 1.15, lambda u, a, p: '#c98a1c' if int(u*7) % 3 == 0 else m.rnd.choice(['#ffc928', '#f2b51c']))
    for a in range(0, 360, 90):
        d = V(cos(math.radians(a)), 0, sin(math.radians(a))); c = d*4.8+V(0, 6.2, 0); q = np.cross(d, [0, 1, 0])
        for i in range(12): t = i*pi/6; m.add(c+d*.3+q*2*cos(t)+V(0, 2*sin(t), 0), frame(d, (0, 1, 0)), (1.0, 1.0, 1.0), '#8a5a14')
        m.add(c, frame(d, (0, 1, 0)), (3, .8, 3), ('#8df3ff', True))
    for i in range(14): m.box((0, 13.6+i*1.5, 0), (.5+.5*(i % 2), 1.7, 1-.5*(i % 2)), '#8f9aa8')
    for a in range(45, 360, 90): m.box((4.6*cos(math.radians(a)), .8, 4.6*sin(math.radians(a))), (1.3, 3, 1.3), '#59616e')
def deep_blue():
    m = Model('Zone4_DeepBlue', 104)
    terrain(m, ['#16245c', '#1b2c6c', '#121d4c'], ['#2c3f94', '#3449a6', '#263784'], ['#4a7cf0', '#35b8ff', '#5a6fd8'], ['#1d2760', '#17204f', '#253175'], ['#232f7a', '#1b2563', '#2d3b92', '#3a2c86'], ['#3f58d0', '#4a7cf0', '#5a48c8'], ['#35b8ff', '#5a48c8', '#4a5fd8', '#7a5cf0'], 4, wall=(32, 52))
    place(m, ribs, (0, 0, -70)); place(m, skullw, (-44, 3, -22), 118, 1.15); place(m, bell, (44, 4, -128), 20, 1.25)
    av = [(-44, -22, 15), (44, -128, 11)]+[(s*38, -30-i*9, 6) for i in range(9) for s in (-1, 1)]
    for x, z, s in ((46, -18, 2.4), (-52, -130, 2.6), (55, -72, 2.2), (-56, -66, 2.0)): place(m, crystal, (x, m.height(x, z)-.4, z), 0, s, n=9); av.append((x, z, 9))
    scatter(m, crystal, 30, avoid=av, s=(.7, 1.5)); scatter(m, rock, 16, avoid=av, cols=('#2c3f94', '#3a2c86', '#1d2760')); scatter(m, tuft, 18, avoid=av, cols=('#35d8ff', '#7a5cf0'))
    for i in range(26): sx = m.rnd.choice((-1, 1)); place(m, crystal, (sx*68.5, m.rnd.uniform(8, 34), -m.rnd.uniform(4, 146)), 0, m.rnd.uniform(.7, 1.3), n=4)
    for i in range(9): place(m, jelly, (m.rnd.choice((-1, 1))*m.rnd.uniform(18, 56), m.rnd.uniform(16, 32), -10-i*16), 0, m.rnd.uniform(.8, 1.5), c=m.rnd.choice(['#c07bff', '#5ab8ff', '#ff7ad8']))
    lane_buoys(m, '#35b8ff'); return m

# ---- 5. SHIPWRECK GRAVEYARD ----------------------------------------------------------
WD = ['#6e4a36', '#5c3c2c', '#80583f', '#4e3326']
def hull(m, L=46, cut=.62, holes=5):
    H = Loft([(0, 4, -L*.55), (0, .5, -L*.3), (0, 0, L*.1), (0, 1.5, L*.45)], [(0, .5), (.25, 6), (.6, 7.4), (1, 5.6)], [(0, 5), (.25, 7.5), (.6, 8), (1, 8.6)], e=2.5); hs = [(m.rnd.uniform(.2, .8), m.rnd.uniform(-60, 20), m.rnd.uniform(.05, .09)) for _ in range(holes)]
    def c(u, a, p):
        aa = a if a < 90 else 180-a
        if aa > 14 or u > cut+m.rnd.random()*.05: return None
        for hu, ha, r in hs:
            if math.hypot(u-hu, (aa-ha)/300) < r*.75: return None
        return '#c9a24a' if 6 < aa <= 14 else ('#3fae8f' if m.rnd.random() < .06 else WD[(int(p[1]*.9+30)) % 4])
    m.loft(H, 1.7, c, thick=1.0, aspect=2.4, cap=False)
    for i in range(10): u = .06+i*cut/10; w = H.W(u); [m.loft(Loft([H.P(u)+V(s*w*.92, 2, 0), H.P(u)+V(s*w*.86, -H.H(u)*.6, 0), H.P(u)+V(0, -H.H(u)*.96, 0)], [(0, .5), (1, .6)], up=(0, 0, 1)), .9, WD[3], aspect=2) for s in (-1, 1)]
    for i in range(int(L*cut/1.5)): z = -L*.5+i*1.5; u = (z/L+.55); m.box((0, H.P(u)[1]+1, z), (2*H.W(u)*.85, .5, 1.4), m.rnd.choice(WD)) if m.rnd.random() > .15 else None
    return H
def mast(m, h=34, sail=True, torn=.5):
    m.loft(Loft([(0, 0, 0), (0, h, 0)], [(0, 1.0), (1, .55)]), .9, lambda u, a, p: WD[int(u*20) % 4], aspect=2)
    for y, w in ((h*.45, 13), (h*.8, 10)): m.bar((-w, y+.5, -.9), (w, y-.5, -.9), .7, .7, WD[1])
    if sail: m.sheet([(-9.4, h*.79, -1.2), (9.4, h*.77, -1.2)], [(-12, h*.46, -1.2), (12, h*.44, -1.2)], 17, 9, .35, lambda u, v: None if (v > .55 and m.rnd.random() < torn) or math.hypot(u-.75, v-.4) < .13 else ('#3b3550' if math.hypot((u-.42)*1.6, (v-.4)) < .16 or (abs(v-.62) < .06 and abs(u-.42) < .16) else m.rnd.choice(['#c9c2dc', '#b8b0ce', '#d8d2e8'])), bow=lambda u, v: V(0, 0, -3*sin(pi*v)*sin(pi*u)))
    m.sheet([(-1.6, h+.5, 0), (1.6, h+.5, 0)], [(-1.9, h+2.6, 0), (1.9, h+2.6, 0)], 4, 2, .4, WD[0]); m.box((0, h+.4, 0), (3.6, .5, 3.6), WD[2])
    for s in (-1, 1):
        for k in range(3): m.bar((0, h*.95, 0), (s*(5+k*1.6), 0, 1+k*2), .16, .16, '#a89a78')
def treasure(m):
    for i in range(120): r = 3.4*math.sqrt(m.rnd.random()); a = m.rnd.random()*7; m.box((r*cos(a), .3+max(0, 2.6-r*.8)*m.rnd.uniform(.6, 1), r*sin(a)), (.95, .28, .95), m.rnd.choice(['#ffc928', '#ffe27a', '#e8a51c', '#ffd84a']), yaw=m.rnd.uniform(0, 90), roll=m.rnd.uniform(-25, 25), pitch=m.rnd.uniform(-25, 25))
    for i, c in enumerate(['#ff3b5f', '#35d8ff', '#5dff8a', '#c05cff']): m.box((1.9*cos(i*1.7), 2.1, 1.9*sin(i*1.7)), (.9, .9, .9), (c, True), yaw=45, roll=45)
def chest(m):
    for y in range(3): m.box((0, .6+y*.95, 0), (5.2, .93, 3.4), WD[y]); 
    for x in (-2.5, 0, 2.5): m.box((x, 1.5, 0), (.5, 3.1, 3.7), '#c9a24a')
    for i in range(5): a = i*pi/5+.3; m.box((0, 3.6+1.6*sin(a)*.9, 1.9+1.5*cos(a)), (5.3, .9, 1.1), WD[i % 3], pitch=math.degrees(a)-90)
    for i in range(26): m.box((m.rnd.uniform(-2.2, 2.2), 3.1+m.rnd.random()*.7, m.rnd.uniform(-1.4, 1.2)), (.9, .3, .9), m.rnd.choice(['#ffc928', '#ffe27a', '#e8a51c']), yaw=m.rnd.uniform(0, 90), roll=m.rnd.uniform(-20, 20))
def anchor(m):
    I = ['#59616e', '#4a515e', '#6b7482', '#8a5a3a']; c = lambda u, a, p: m.rnd.choice(I)
    m.loft(Loft([(0, 0, 0), (0, 20, 0)], [(0, 1.3), (1, 1.0)]), 1.0, c, aspect=1.4); m.loft(Loft([(-6, 16.5, 0), (6, 16.5, 0)], [(0, .9), (1, .9)]), 1.0, WD[0])
    for s in (-1, 1): m.loft(Loft([(0, .5, 0), (s*5, 1.5, 0), (s*8.6, 7, 0)], [(0, 1.4), (1, .9)], up=(0, 0, 1)), 1.0, c); m.spike((s*8, 5.8, 0), (s*.35, 1, 0), 5, 4, 1.8, I[2])
    for i in range(14): a = i*2*pi/14; m.box((2*cos(a), 22+2*sin(a), 0), (1.1, 1.1, .9), I[2], roll=math.degrees(a))
def skull_rock(m):
    C = ['#8a84a8', '#7a7498', '#9b95b8', '#6c668a']
    def c(u, a, p):
        for s in (-1, 1):
            if math.hypot(p[0]-s*6, (p[1]-17)*1.05) < 4.3 and p[2] < 0: return None
        if math.hypot(p[0]*1.6, p[1]-11) < 2.6 and p[2] < 0: return None
        return '#4fae6a' if p[1] > 25 and m.rnd.random() < .5 else m.rnd.choice(C)
    m.ball((0, 16, 0), (14, 13, 12), 2.2, c, thick=2.2, lift=.35); m.ball((0, 16, 1), (12, 11, 9), 3, '#1b1630')
    for s in (-1, 1): m.ball((s*6, 17, -7.4), 1.9, .9, ('#5dffb0', True)); m.box((s*6, 22, -10.4), (8.6, 2.2, 3), C[3], roll=s*14)
    for i in range(7): m.box(((i-3)*2.9, 4.4+abs(i-3)*.25, -10+abs(i-3)*.9), (2.5, 5, 2.6), '#d8d2e8' if i % 2 else '#c4bddb'); m.box(((i-3)*2.9, -.6+abs(i-3)*.5, -9.4+abs(i-3)*.9), (2.5, 3.2, 2.6), '#c4bddb')
    m.loft(Loft([(-12, 0, -3), (0, -1, -8), (12, 0, -3)], [(0, 3), (1, 3)]), 2.2, lambda u, a, p: m.rnd.choice(C))
def wisp(m):
    for i in range(6): m.box((.5*sin(i*1.3), i*1.0, .5*cos(i*1.7)), np.ones(3)*(1.6-i*.22), ('#5dffb0' if i % 2 else '#a8ffd8', True), yaw=i*30, roll=i*17)
def shipwreck():
    m = Model('Zone5_ShipwreckGraveyard', 105)
    terrain(m, ['#3a4a5c', '#33414f', '#445668'], ['#7a6f8e', '#6e6382', '#86799c'], ['#b0a4c4', '#9a8db0', '#c9a24a'], ['#4c4460', '#403953', '#584f6e'], ['#5a5078', '#4e4569', '#6a5e8a', '#453d5e'], ['#4f8f6a', '#5fa57a', '#437a5c'], ['#4f8f6a', '#6fc08a', '#5a5078'], 5, wall=(28, 46))
    def galleon(m):
        a = len(m.B); hull(m, 60, .95, 6); 
        for z, h in ((-14, 40), (8, 34)): place(m, mast, (0, 1, z), 0, 1, h=h)
        m.box((0, 8.6, 22), (11, 6, 10), WD[0]); m.box((0, 12, 22), (12.6, .9, 11.5), '#c9a24a')
        for x in (-3.4, 0, 3.4): m.box((x, 8.6, 27.2), (2, 2.6, .5), ('#5dffb0', True))
        m.bar((0, 5, -31), (0, 11, -45), .9, .9, WD[1]); R = euler(0, 7, -15)
        for i in range(a, len(m.B)): b = m.B[i]; m.B[i] = (R@b[0]+V(0, 7, 0), R@b[1], *b[2:])
    place(m, galleon, (-46, 2, -52), 14, 1.0)
    def bow(m):
        a = len(m.B); hull(m, 50, .5, 3); place(m, mast, (0, 1, -8), 0, .7, h=26, sail=False); R = euler(0, 58, 0)
        for i in range(a, len(m.B)): b = m.B[i]; m.B[i] = (R@b[0], R@b[1], *b[2:])
    place(m, bow, (10, 0, -124), 40, .95); place(m, skull_rock, (54, 5, -84), 90, 1.15); place(m, anchor, (38, 1, -36), 55, 1.0); place(m, chest, (-36, 2.4, -112), 100, 1.5); place(m, treasure, (-43, 2.8, -118), 0, 1.7); place(m, treasure, (37, 1.6, -72), 0, 1.2)
    av = [(-46, -30, 16), (-46, -52, 18), (-46, -75, 16), (54, -84, 19), (38, -36, 10), (-38, -114, 12), (37, -72, 7)]
    for x, z in ((48, -14), (-54, -138), (50, -126)): place(m, mast, (x, m.height(x, z)-1, z), m.rnd.uniform(-40, 40), .85); av.append((x, z, 9))
    scatter(m, barrel, 14, avoid=av, s=(.9, 1.3)); scatter(m, crate, 9, avoid=av, c='#80583f'); scatter(m, rock, 16, avoid=av, cols=('#6a5e8a', '#5a5078', '#86799c')); scatter(m, lantern, 12, avoid=av, s=(1.1, 1.6), glow='#5dffb0', wood='#4e3326'); scatter(m, tuft, 16, avoid=av, cols=('#4f8f6a', '#6fc08a'))
    for i in range(12): place(m, wisp, (m.rnd.choice((-1, 1))*m.rnd.uniform(16, 58), m.rnd.uniform(6, 24), -8-i*12), 0, m.rnd.uniform(.6, 1.2))
    lane_buoys(m, '#5dffb0'); return m
ALL = [shallows, coral_reef, kelp_forest, deep_blue, shipwreck]
