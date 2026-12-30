"""Five lane segments as stud voxels (1 block = 1 stud). They line up end to end, beach first.
x across the lane, z from 0 (nearest the beach) to -LEN. Water line is y=0. Everything is one connected piece."""
import random
from vox import *
LEN, LANE, BANK, WALL = 150, 27, 66, 70
G5 = {'0': '75557', '7': '71244', '8': '75757', '9': '75717', 'X': '55255', 'Z': '71247', 'A': '25755', 'B': '65656', 'C': '34443', 'D': '65556', 'E': '74647', 'F': '74644', 'G': '34553', 'H': '55755', 'I': '72227', 'K': '55655', 'L': '44447', 'N': '65555', 'O': '75557', 'P': '75744', 'R': '65655', 'S': '34216', 'U': '55557', 'V': '55552', 'W': '55775', 'T': '72222', 'M': '57755', 'Y': '55222', '6': '34757', '1': '26227', '2': '71747', '3': '71717', '4': '55711', '5': '74717', ' ': '00000'}

def h2(i, j, s=0): h = (np.asarray(i).astype(np.int64)*374761393+np.asarray(j).astype(np.int64)*668265263+s*987643) & 0xffffffff; h = ((h ^ (h >> 13))*1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff)/65535

class Zone(Vox):
    def __init__(s, name, n, title, seed, bed, top, soil, cliff, inlay, moss, drip, line='#ffffff', wall=42, sz=(-72, -60)):
        super().__init__(name, 1.0, (-90, 90), (-9, 80), (-LEN, 0)); s.parts = ['Ground', 'Cliffs']; s.rig = {p: dict(s.rig['Body']) for p in s.parts}; s.static = True; s.r = random.Random(seed); s.sz = sz; s.used = [(sg*50, z+q, 15) for sg, z in zip((1, -1), sz) for q in (-9, 9)]; s.seed = seed; r = s.r
        s.part = 'Ground'; c = s.reg((-90, -9, -LEN), (90, 80, 0), False); s.full = c; X, Y, Z = np.abs(c.rx), c.y, c.z; side = np.sign(c.rx); sx = X*side
        s.hm = lambda x, z: 2+np.maximum(0, np.floor((np.abs(x)-38)/9+(noise(x, 0*z, z, .07, seed)-.5)*3.4))*1.0
        x2, z2 = c.rx[:, :1], c.z[:, :1]; edge = LANE+np.floor((noise(x2, 0*z2, np.floor(z2/3)*3, .13, seed+1)-.5)*7)
        H = s.hm(np.floor(x2/3)*3+1.5, np.floor(z2/3)*3+1.5); bank = (X > edge) & (X < 76)
        s.put(c, (Y < -7) & (X < 76), s.mixc(bed, .12, seed)); s.put(c, (Y < -5) & (X > 20) & (X < edge+2) & (noise(x2, 0*z2, z2, .2, 3) > .45), s.mixc(bed, .3, seed+3))
        rows = s.mixc(soil, .2, seed+5); s.put(c, bank & (Y < H), rows)
        tp = s.mixc(top, .085, seed+2); under = 1+np.floor(h2(np.floor(sx/2), np.floor(Z/2), seed)*2.6); s.put(c, bank & (Y < H) & (Y > H-np.where(X < edge+2, under+1, 1.2)), tp)
        for sg in (1, -1):                                              # overhanging lip along the water
            s.put(c, (side == sg) & (X > edge-1.2) & (X <= edge) & (Y < 2) & (Y > 1-np.floor(h2(np.floor(Z/2), sg, seed)*3)), tp)
        # cliffs: big square columns at different depths, with inlaid patches
        s.part = 'Cliffs'; k = np.floor(Z/6); lv = np.floor((Y+20+np.floor(h2(k, side, 7)*8))/9); dep = np.floor(h2(k, lv+side*50, seed)*4)-np.floor(h2(np.floor(Z/2), np.floor(Y/6)+side*9, seed+1)*1.6); top_ = wall+np.floor((noise(np.sign(x2)*9, 0*z2, np.floor(z2/6)*6, .06, seed+4)-.5)*26); s.top = lambda x, z: int(wall+math.floor((float(noise(math.copysign(9, x), 0, math.floor(z/6)*6, .06, seed+4))-.5)*26))
        face = WALL+dep+np.floor(np.maximum(Y, 0)/16); body = (X > face) & (Y < top_)
        cl = s.mixc(cliff, .1, seed+6); shade = np.array([s.C(q) for q in cliff]); il = np.array([s.C(q) for q in inlay]); bi = np.floor(h2(np.floor((Z+np.floor(Y/5)*3)/7), np.floor(Y/5)+side*31, seed+8)*99).astype(int)
        s.put(c, body, cl); s.put(c, body & ((bi < 9) | (bi % 5 == 0)), np.where(bi < 9, il[bi % len(il)], shade[bi % len(shade)]))
        ms = s.mixc(moss, .14, seed+9); dl = 2+np.floor(h2(np.floor(Z/2), side, seed+10)*7)*(h2(np.floor(Z/5), side, 5) > .3)
        s.put(c, (X > face-2.2) & (Y < top_+2) & (Y > top_-1), ms); s.put(c, (X > face-2.2) & (X < face+1) & (Y < top_) & (Y > top_-dl), ms)
        for sg in (1, -1):                                              # ledges with dripping grass, at two heights
            for q in range(9):
                z0 = -r.randint(4, LEN-16); w = r.randint(8, 16); y0 = r.randint(8, wall-14); d2 = 1+np.floor(h2(np.floor(Z/2), 3+q, seed)*6); m_ = (side == sg) & (Z > z0-w) & (Z < z0) & (X > face-3.2) & (X < face+2); s.put(c, m_ & (Y > y0) & (Y < y0+1.9), ms); s.put(c, m_ & (X < face-1.2) & (Y < y0+1) & (Y > y0-d2), ms)
            for q in range(7):                                          # vines
                z0 = -r.randint(3, LEN-4); L = r.randint(10, 26); s.put(c, (side == sg) & (np.abs(Z-z0) < 1) & (X > face-1.1) & (X < face+1) & (Y < top_) & (Y > top_-L), ms); [s.put(c, (side == sg) & (np.abs(Z-z0-(-1)**j) < 1) & (X > face-2.1) & (X < face+1) & (np.abs(Y-top_+j*4) < 1.1), ms) for j in range(1, L//4)]
        dp = s.C(drip, True)
        for sg in (1, -1): s.put(c, (side == sg) & (h2(np.floor(Z/2), np.floor(Y/2)+sg, seed+12) > .9965) & (X > face-1) & (X < face+1) & (Y > 5) & (Y < top_-3), dp)
        s.part = 'Ground'
        # neon distance lines from bank to bank, resting on striped floats
        ln, a, b = s.C(line, True), s.C('#ff4636'), s.C('#ffffff')
        for z in (-30, -75, -120):
            s.box((-LANE-4, -1, z-1), (LANE+4, 0, z+1), lambda c: np.where(np.floor((c.rx+90)/4) % 2 == 0, a, b), m=False); s.box((-LANE-4, 0, z-1), (LANE+4, 1, z+1), ln, m=False)
            for sg in (1, -1): s.box((sg*(LANE+4), -4, z-2), (sg*(LANE+7), 7, z+2), a, m=False); s.box((sg*(LANE+4), 7, z-2), (sg*(LANE+7), 9, z+2), ln, m=False); s.box((sg*(LANE+4), 3, z-2), (sg*(LANE+7), 5, z+2), b, m=False)
        s.sign(n, title, s.C(moss[0]), ln)
    def g(s, x, z): return int(s.hm(math.floor(x/3)*3+1.5, math.floor(z/3)*3+1.5))
    def sign(s, n, title, frame, neon):
        s.part = 'Cliffs'; wd, bg, tx = s.C('#4a2616'), s.C('#7a4326'), s.C('#ffffff'); lines = [f'AREA {n}', *title]; W = max(len(l) for l in lines)*4+7; Hh = len(lines)*7+5; y0 = 14
        for sg in (1, -1):
            zc = s.sz[0] if sg > 0 else s.sz[1]; f = 66; B = lambda a, b, y1, y2, x1, x2, col: s.box((sg*x1, y1, a), (sg*x2, y2, b), col, m=False)
            B(zc-W/2-2, zc+W/2+2, y0-2, y0+Hh+2, f, 76, frame); B(zc-W/2, zc+W/2, y0, y0+Hh, f-1, 76, wd); B(zc-W/2+1, zc+W/2-1, y0+1, y0+Hh-1, f-1, f+1, bg); B(zc-W/2-2, zc+W/2+2, y0+Hh+2, y0+Hh+4, f-1, 76, neon)
            for q in (-W/2-2, W/2): B(zc+q, zc+q+2, y0+Hh+4, y0+Hh+6, f-1, f+1, frame)
            for li, l in enumerate(lines):
                w = len(l)*4-1; yt = y0+Hh-3-li*7
                for ci, ch in enumerate(l):
                    for ry, d in enumerate(G5[ch]):
                        for bx in range(3):
                            if int(d) >> (2-bx) & 1: u = -w/2+ci*4+bx; a = math.floor(zc+(u if sg > 0 else -u-1)); B(a, a+1, yt-ry-1, yt-ry, f-2, f, tx)
        s.part = 'Ground'
    def scatter(s, fn, n, x0=LANE+6, x1=62, gap=9, top=False):
        k = 0
        for _ in range(n*40):
            if k >= n: break
            x = s.r.choice((-1, 1))*s.r.uniform(*((78, 84) if top else (x0, x1))); z = -s.r.uniform(8, LEN-8)
            if all(math.hypot(x-a, z-b) > max(gap, c) for a, b, c in s.used) and not (not top and abs(x) > 56 and -95 < z < -20 and False): s.used.append((x, z, gap)); fn(round(x), s.top(x, z)+1 if top else s.g(x, z)-1, round(z)); k += 1
    def bx(s, x, y, z, w, h, d, col, **k): a, b, y = math.floor(x-w/2), math.floor(z-d/2), math.floor(y); s.box((a, y, b), (a+w, y+h, b+d), col, m=False, **k)
    def blob(s, x, y, z, r, cols, e=2.3, **k): s.ell((x, y, z), r, s.mixc(cols, .3, s.r.randint(0, 99)), e=e, m=False, **k)
    def pole(s, pts, r, col, **k): s.tube(pts, r, col, m=False, **k)
    def tree(s, x, y, z, h=14, tr=('#8a4a1c', '#b0672a'), lf=('#1fae32', '#3bdc4a', '#8cf23c'), fruit=None, R=6):
        s.pole([(x, y-1, z), (x+1, y+h*.5, z), (x, y+h, z)], prof((0, 2.4), (.3, 1.5), (1, 1.4)), s.mixc(tr, .4, 1))
        for a, b, c, q in ((0, h, 0, R), (R*.7, h-2, 1, R*.6), (-R*.6, h-1, -2, R*.65), (1, h+R*.6, 0, R*.65)): s.blob(x+a, y+b, z+c, (q, q*.62, q), lf)
        for q in range(5):
            a = q*1.26+x; px, pz = x+R*.72*cos(a), z+R*.72*sin(a); L = s.r.randint(3, 7); s.bx(round(px), y+h-L-1, round(pz), 1, L, 1, s.C(lf[1]))
            if fruit: s.bx(round(px), y+h-L-3, round(pz), 2, 2, 2, s.C(fruit, True))
    def rock(s, x, y, z, cols=('#8d97b5', '#aeb8d2', '#6c7598')): r = s.r; [s.blob(x+r.uniform(-2, 2), y+r.uniform(.5, 2), z+r.uniform(-2, 2), (r.uniform(2, 3.6), r.uniform(1.6, 3.4), r.uniform(2, 3.6)), cols, 4) for _ in range(3)]
    def lamp(s, x, y, z, glow='#ffc84a', wood='#7a4326', h=9): d = -1 if x > 0 else 1; w = s.C(wood); s.bx(x, y-1, z, 1, h+1, 1, w); s.box((min(x-1, x-1+d*4), y+h-1, z-1), (max(x, x+d*4), y+h, z), w, m=False); s.bx(x+d*3, y+h-5, z, 3, 3, 3, s.C(glow, True)); s.bx(x+d*3, y+h-2, z, 3, 1, 3, w); s.bx(x+d*3, y+h-6, z, 3, 1, 3, w)
    def crate(s, x, y, z, k=4): a, b = s.C('#c98a45'), s.C('#8a4f22'); s.box((x-k/2, y-1, z-k/2), (x+k/2, y+k, z+k/2), lambda c: np.where(((np.abs(c.rx-x) > k/2-1).astype(int)+(np.abs(c.z-z) > k/2-1)+(np.abs(c.y-y-k/2) > k/2-1)) >= 2, b, a), m=False)
    def shop(s, x, z, a, b, sign, icon, key):
        """open-fronted stall facing the lane"""
        sg = 1 if x > 0 else -1; y = s.g(x, z); s.used = s.used+[(x, z, 16)]; w1, w2, w3 = s.C('#c98a45'), s.C('#8a4f22'), s.C('#e0a860'); A, B = s.C(a), s.C(b)
        def P(d0, d1, y0, y1, z0, z1, col): s.box((x-sg*d0, y0, z+z0), (x-sg*d1, y1, z+z1), col, m=False)
        P(-7, 8, -3, y+1, -11, 11, lambda c: np.where(np.floor(c.z/2) % 3 == 0, w3, w1)); P(-7, -5, y, y+14, -10, 10, lambda c: np.where(np.floor(c.y/2) % 2 == 0, w1, w3))
        for q in (-10, 8): P(-7, 4, y, y+6, q, q+2, lambda c: np.where(np.floor(c.y/2) % 2 == 0, w1, w3)); P(3, 5, y, y+13, q, q+2, w2); P(-7, -5, y, y+16, q, q+2, w2)
        P(2, 5, y+1, y+5, -10, 10, lambda c: np.where(np.floor(c.z/2) % 2 == 0, w1, w2)); P(1, 6, y+5, y+6, -10, 10, w3)
        for t in range(16): P(-8+t, -7+t, y+16-t*.35//1, y+18-t*.35//1, -12, 12, lambda c: np.where(np.floor((c.z-z+12)/4) % 2 == 0, A, B))
        P(7, 8, y+9, y+12, -12, 12, lambda c: np.where((np.floor((c.z-z+12)/4) % 2 == 0), A, B)); P(7, 8, y+8, y+9, -12, 12, lambda c: np.where(np.floor(c.z-z+12) % 4 % 3 == 0, 0, np.where(np.floor((c.z-z+12)/4) % 2 == 0, A, B)))
        P(1, 3, y+14, y+30, -9, 9, w2); P(3, 4, y+16, y+29, -8, 8, s.C(sign)); P(1, 4, y+30, y+32, -9, 9, s.C('#ffffff', True))
        for j, row in enumerate(icon):
            for i, ch in enumerate(row):
                if ch != '.': q = i-len(row)/2; q = q if sg > 0 else -q-1; P(4, 5, y+27-j, y+28-j, math.floor(q), math.floor(q)+1, s.C(key[ch]))
        for i, c_ in enumerate(('#ff3d6e', '#29c4ff', '#8cf23c', '#ffd400')): P(3, 5, y+6, y+8, -8+i*4, -6+i*4, s.C(c_))
        for q in (-10, 8): P(5, 7, y+6, y+9, q, q+2, s.C('#ffc84a', True)); P(4, 7, y+9, y+10, q, q+2, w2)

ROD = ['.........bb', '........b.l', '.......b..l', '......b...l', '.....b....l', '....b..rr.l', '...b..rwr.l', '..bb..rrrrh', '.bbb...rr..', 'bb.........']
FISH = ['.....oo....', 'o...oooo...', 'oo.ooooooo.', 'ooooooookwo', '.ooyyyoooo.', 'oo.yyyyyo..', 'o...yyy....']

# ------------------------------------------------------------------ 1
def shallows():
    s = Zone('Zone1_Shallows', 1, ['SHALLOWS'], 11, ['#f2cf7a', '#ffe19a', '#e8b85c'], ['#ffc94a', '#ffd96b', '#ffb52e', '#ffe69a'], ['#d98a35', '#b9651f', '#e8a048'], ['#a8481c', '#c25a22', '#8a3816', '#d97a35'], ['#c9b4ff', '#ffd08a', '#e8a860'], ['#2fbf2a', '#58de2e', '#9cf53a'], '#ffe14a')
    a, b = s.C('#ff9a1f'), s.C('#ffd21f'); s.box((-LANE-2, -9, -16), (LANE+2, 2, 0), lambda c: np.where((np.floor(c.rx/6)+np.floor(c.z/5)) % 2 == 0, a, b), m=False); s.box((-LANE-2, 2, -16), (LANE+2, 3, -15), s.C('#ffffff', True), m=False)
    s.shop(46, -36, '#ff3b3b', '#ffffff', '#ffd21f', ROD, dict(b='#7a4326', l='#ffffff', r='#ff3b3b', w='#ffffff', h='#5b6684')); s.shop(-46, -30, '#1fa8ff', '#ffffff', '#ff8a2b', FISH, dict(o='#1f6fe8', y='#ffffff', k='#17131f', w='#ffffff')); s.used += [(0, 0, 0)]
    # lighthouse
    x, z = -50, -92; y = s.g(x, z); rd, wh = s.C('#ff3030'), s.C('#ffffff'); s.used.append((x, z, 14)); s.blob(x, y, z, (12, 5, 12), ['#8d97b5', '#aeb8d2', '#6c7598'], 4)
    s.pole([(x, y, z), (x, y+20, z), (x, y+40, z)], prof((0, 7.4), (.5, 5.6), (1, 4.6)), lambda c: np.where(np.floor(c.y/7) % 2 == 0, rd, wh), up=(0, 0, 1)); s.bx(x, y+40, z, 16, 2, 16, s.C('#3d4c7a')); s.bx(x, y+42, z, 8, 8, 8, s.C('#ffe14a', True)); [s.bx(x+i, y+42, z+j, 2, 8, 2, s.C('#3d4c7a')) for i in (-4, 4) for j in (-4, 4)]; [s.bx(x, y+50+i*2, z, 14-i*4, 2, 14-i*4, rd) for i in range(4)]
    [s.box((x+4.5, y+5+i*12, z-1), (x+8, y+9+i*12, z+2), s.C('#29c4ff', True), m=False, only=True) for i in range(3)]
    def palm(x, y, z):
        h = s.r.randint(15, 22); L = s.r.choice((-4, 4)); s.pole([(x, y-1, z), (x+L*.2, y+h*.5, z), (x+L, y+h, z)], prof((0, 2.3), (.2, 1.5), (1, 1.2)), lambda c: np.where(np.floor(c.y/2) % 2 == 0, s.C('#b0672a'), s.C('#d6893c')))
        for i in range(8):
            t = i*pi/4+.2; dx, dz = math.cos(t), math.sin(t); R = 9; s.pole([(x+L, y+h, z), (x+L+dx*R*.45, y+h+2.5, z+dz*R*.45), (x+L+dx*R*.85, y+h-.5, z+dz*R*.85), (x+L+dx*R, y+h-5, z+dz*R)], prof((0, 1), (.4, 2.0), (1, .8)), s.mixc(['#1fa82c', '#3fd63a', '#8cf23c'], .35, i))
        for i in (-1, 1): s.bx(x+L+i*2, y+h-3, z+i, 2, 2, 2, s.C('#7a3f1a'))
    s.scatter(palm, 11, gap=13)
    def umbrella(x, y, z):
        A, B = s.C(s.r.choice(['#ff3b6e', '#1fa8ff', '#ff8a1f'])), s.C('#ffffff'); s.bx(x, y-1, z, 1, 11, 1, B); [s.put(c, (np.hypot(c.rx-x, c.z-z) < 6.5-i*1.9) & (c.y > y+8+i) & (c.y < y+9+i), np.where(np.floor((np.arctan2(c.z-z, c.rx-x)+pi)/(pi/4)) % 2 == 0, A, B)) for i in range(4) for c in [s.reg((x-8, y+7, z-8), (x+8, y+14, z+8), False)]]; s.bx(x+4, y-1, z, 3, 2, 7, A); s.bx(x+4, y, z+3, 3, 3, 1, B)
    s.scatter(umbrella, 6, gap=12)
    def castle(x, y, z): c1, c2 = s.C('#ffb84a'), s.C('#f29a2a'); s.bx(x, y-1, z, 9, 4, 9, c1); [(s.bx(x+i, y-1, z+j, 3, 8, 3, c1), s.bx(x+i, y+7, z+j, 1, 2, 1, c2)) for i in (-4, 4) for j in (-4, 4)]; s.bx(x, y+3, z, 5, 5, 5, c1); s.bx(x, y+8, z, 1, 4, 1, c2); s.box((x+.5, y+10, z-.5), (x+3.5, y+12, z+.5), s.C('#ff3b3b'), m=False)
    s.scatter(castle, 3, gap=11); s.scatter(lambda x, y, z: s.rock(x, y, z), 7); s.scatter(lambda x, y, z: s.crate(x, y, z), 5, gap=6)
    def star(x, y, z): q = s.C('#ff5a3c'); s.bx(x, y-1, z, 5, 2, 1, q); s.bx(x, y-1, z, 1, 2, 5, q)
    s.scatter(star, 8, gap=5); s.scatter(lambda x, y, z: s.tree(x, y, z, 9, R=5), 13, gap=9, top=True)
    for z in (-60, -106):                                                       # docks
        for sg in (1, -1): s.box((sg*13, 1, z-3), (sg*34, 2, z+3), lambda c: np.where(np.floor((c.rx+90)/2) % 2 == 0, s.C('#c98a45'), s.C('#e0a860')), m=False); [s.bx(sg*q, -8, z+e, 2, 12, 2, s.C('#8a4f22')) for q in (14, 23) for e in (-3, 3)]; s.bx(sg*14, 4, z-3, 2, 2, 2, s.C('#ffc84a', True))
    return s.finish()

# ------------------------------------------------------------------ 2
def coral_reef():
    s = Zone('Zone2_CoralReef', 2, ['CORAL', 'REEF'], 22, ['#ffb3c8', '#ffd0d8', '#f58fb8'], ['#ff9ec4', '#ffb8d2', '#ff7fb4', '#ffd3a8'], ['#c2459a', '#a02f8a', '#dd62ac'], ['#8a2fb8', '#a23fd0', '#6e22a0', '#c052dc'], ['#ff8ac8', '#5fe0ff', '#ffb84a'], ['#10c9a4', '#2ff0c0', '#9cffd8'], '#ff5cf0', sz=(-46, -46))
    CC = [('#ff2f6e', '#ff5a9a', '#ff8ab8'), ('#ff8a1f', '#ffb52e', '#ffe14a'), ('#8f3bff', '#b56bff', '#ff5cf0'), ('#12b8e8', '#4adfff', '#2affe0')]
    def branch(x, y, z, S=1.0):
        a, b, g = s.r.choice(CC); h = s.r.randint(8, 14)*S; s.pole([(x, y-1, z), (x, y+h*.5, z), (x+1, y+h, z)], prof((0, 2.4*S), (1, 1.3)), s.mixc([a, b], .3, 2)); s.bx(round(x+1), int(y+h), round(z), 3, 2, 3, s.C(g, True))
        for i in range(5): t = i*1.26+x; r = (4+i % 3)*S; y0 = y+h*(.25+.12*i); e = (x+r*math.cos(t), y0+4*S, z+r*math.sin(t)*.9); s.pole([(x, y0, z), (e[0]*.75+x*.25, y0+1, e[2]*.75+z*.25), e], 1.25*S**.5, s.C(b)); s.bx(round(e[0]), int(e[1]), round(e[2]), 2, 3, 2, s.C(g, True) if i % 2 else s.C(a))
    def brain(x, y, z): a, b, _ = s.r.choice(CC); R = s.r.uniform(3.5, 6); s.ell((x, y+R*.3, z), (R, R*.8, R), lambda c: np.where(np.sin(c.rx*1.3+2*np.sin(c.z*.6))+np.sin(c.y*1.5) > 0, s.C(a), s.C(b)), m=False)
    def tubes(x, y, z): a, b, g = s.r.choice(CC); [(s.bx(x+i, y-1, z+j, 3, h, 3, s.C(a)), s.bx(x+i, y-1+h, z+j, 3, 1, 3, s.C(b)), s.box((x+i-.5, y-2+h, z+j-.5), (x+i+.5, y+h, z+j+.5), s.C(g, True), m=False)) for i, j, h in ((0, 0, 11), (4, 1, 7), (-3, 3, 8), (1, -4, 5))]
    def fan(x, y, z): a, b, g = s.r.choice(CC); c = s.reg((x-8, y-1, z-1), (x+8, y+15, z+1), False); d = np.hypot((c.rx-x), (c.y-y)*.9); t = np.arctan2(c.rx-x, c.y-y); s.put(c, (d < 11) & (np.abs(t) < 1.15) & (np.abs(c.z-z) < 1), np.where(d > 9.5, s.C(g, True), np.where((np.abs(np.sin(t*7)) < .35) | (np.floor(d) % 4 == 0), s.C(b), s.C(a))))
    def clam(x, y, z):
        a, b = s.C('#7a4be0'), s.C('#b08aff'); st = lambda c: np.where(np.floor(c.rx/2) % 2 == 0, a, b); s.ell((x, y+1, z), (8, 3.4, 6), st, m=False); s.ell((x, y+7, z+5), (8, 6.5, 2.4), st, m=False); s.ell((x, y+3.6, z-.5), (6.4, 1.6, 4.6), s.C('#ff8ac8'), m=False); s.ell((x, y+6, z-1), (2.8, 2.8, 2.8), s.C('#fff0ff', True), m=False)
    # coral arch over the lane
    s.used += [(41, -88, 12), (-41, -88, 12)]; pk = s.mixc(['#ff4f8e', '#ff7ab0', '#e02f8a', '#ff9a4a'], .13, 4); s.pole([(-42, -2, -88), (-36, 20, -88), (-15, 35, -88), (15, 36, -88), (36, 20, -88), (42, -2, -88)], prof((0, 7.5), (.3, 5), (.5, 4.2), (.7, 5), (1, 7.5)), pk, up=(0, 0, 1))
    for i in range(9): u = -28+i*7; yy = 33-(abs(u)/30)**2*15; L = 3+(i*5) % 7; s.bx(u, int(yy-L-1), -88, 2, L, 2, s.C('#10c9a4')); s.bx(u, int(yy-L-3), -88, 2, 2, 2, s.C(['#ff5cf0', '#ffe14a', '#4adfff'][i % 3], True)); s.bx(u+2, int(yy+3), -89+i % 3, 2, 4+i % 3, 2, s.C(CC[i % 4][0])); s.bx(u+2, int(yy+7+i % 3), -89+i % 3, 2, 2, 2, s.C(CC[i % 4][2], True))
    s.scatter(clam, 4, gap=16); s.scatter(lambda x, y, z: branch(x, y, z, 1.5), 6, gap=16); s.scatter(branch, 9, gap=11); s.scatter(tubes, 8, gap=9); s.scatter(brain, 8, gap=9); s.scatter(fan, 7, gap=10); s.scatter(lambda x, y, z: branch(x, y, z, 1.3), 9, gap=14, top=True)
    for i in range(8): x, z = s.r.uniform(-20, 20), -s.r.uniform(8, 142); s.blob(x, -6, z, (4, 3, 4), s.r.choice(CC)[:2]); s.bx(round(x), -5, round(z), 2, 8, 2, s.C(CC[i % 4][0])); s.bx(round(x), 3, round(z), 2, 2, 2, s.C(CC[i % 4][2], True))
    return s.finish()

# ------------------------------------------------------------------ 3
def kelp_forest():
    s = Zone('Zone3_KelpForest', 3, ['KELP', 'FOREST'], 33, ['#5a8f3a', '#74a845', '#3f7a35'], ['#2fbf2a', '#4ad62e', '#8cf23c', '#1fa035'], ['#7a4a22', '#5f3618', '#96602c'], ['#6b3f1d', '#83501f', '#532e14', '#a0692e'], ['#7fae3a', '#c9a45a', '#4a8f6a'], ['#17b54a', '#3bdc4a', '#b8ff3c'], '#c8ff3c', wall=46, sz=(-114, -48))
    kp = s.mixc(['#0f8f3a', '#1fbf4a', '#6fe03a'], .3, 1)
    def kelp(x, y, z, h=None):
        h = h or s.r.randint(20, 36); f = curve([(x, y-1, z), (x+3, y+h*.33, z+1), (x-2, y+h*.66, z-1), (x+1, y+h, z)]); s.pole(f, prof((0, 1.7), (1, 1)), s.C('#0f8f3a'))
        for i in range(2, int(h/3.4)): p = f(i*3.4/h); d = (-1)**i; q = (i//2 % 2)*2-1; s.pole([p, (p[0]+d*4, p[1]+2, p[2]+q*1.5), (p[0]+d*7, p[1]+4.5, p[2]+q*2)], prof((0, 1), (.5, 1.7), (1, .8)), kp); 
        p = f(1.0); s.bx(round(p[0]), int(p[1]), round(p[2]), 2, 3, 2, s.C('#c8ff3c', True))
    def big(x, z):
        y = s.g(x, z); s.used = s.used+[(x, z, 20)]; tr = s.mixc(['#7a4322', '#96582a', '#5f3318'], .25, 3); s.pole([(x, y-2, z), (x-2, y+15, z+2), (x+2, y+30, z)], prof((0, 7), (.25, 4.2), (1, 3.6)), tr, up=(0, 0, 1))
        for i in range(6): t = i*pi/3; s.pole([(x, y+5, z), (x+7*math.cos(t), y+2, z+7*math.sin(t)), (x+11*math.cos(t), y-1, z+11*math.sin(t))], prof((0, 3), (1, 1.4)), tr)
        lf = ['#12a03c', '#2fce3a', '#8cf23c']
        for i in range(6): t = i*pi/3+.4; X, Z = x+2+12*math.cos(t), z+12*math.sin(t); s.pole([(x+1, y+24, z), (x+7*math.cos(t), y+29, z+7*math.sin(t)), (X, y+31, Z)], 1.8, tr); s.blob(X, y+33, Z, (8, 5, 8), lf); L = 6+i % 3*3; s.bx(round(X), y+30-L, round(Z), 1, L, 1, s.C('#1fa035')); s.bx(round(X), y+27-L, round(Z), 3, 3, 3, s.C('#ffd23c', True))
        s.blob(x+2, y+37, z, (12, 7, 12), lf)
        # hut on a ring deck
        w1, w2 = s.C('#c98a45'), s.C('#8a4f22'); c = s.reg((x-11, y+14, z-11), (x+11, y+16, z+11), False); s.put(c, (np.hypot(c.rx-x, c.z-z) < 10) & (c.y > y+14) & (c.y < y+16), np.where(np.floor(c.rx/2) % 2 == 0, w1, w2)); s.box((x-7, y+16, z-7), (x+7, y+23, z+7), lambda c: np.where(np.floor(c.y) % 3 == 0, w2, w1), m=False); [s.box((x-9+i*2, y+23+i*2, z-9+i*2), (x+9-i*2, y+25+i*2, z+9-i*2), s.C('#ff8a1f') if i % 2 else s.C('#e0621a'), m=False) for i in range(3)]
        for sg in (1, -1): s.box((x+sg*6, y+18, z-2), (x+sg*7.5, y+21, z+2), s.C('#ffd23c', True), m=False)
    big(48, -66); big(-48, -96)
    def shroom(x, y, z): h = s.r.randint(5, 10); c1 = s.r.choice([('#ff3b3b', '#ff6a4a'), ('#b03bff', '#d07aff'), ('#12b8a0', '#3be8c8')]); s.pole([(x, y-1, z), (x, y+h, z)], prof((0, 2), (1, 1.4)), s.C('#ffe8c0')); s.ell((x, y+h, z), (5.4, 3.4, 5.4), lambda c: np.where(c.y < y+h-1, s.C('#ffe8c0'), np.where(h2(np.floor(c.rx/2), np.floor(c.z/2), 3) > .8, s.C('#ffffff'), s.C(c1[0]))), m=False); s.cut(lambda c: (c.y < y+h-2) & (np.hypot(c.rx-x, c.z-z) > 2.2) & (np.hypot(c.rx-x, c.z-z) < 6) & (c.y > y+h-4), False, (x-7, y, z-7), (x+7, y+h+5, z+7))
    s.scatter(kelp, 12, gap=12); s.scatter(shroom, 9, gap=9); s.scatter(lambda x, y, z: s.tree(x, y, z, 13, fruit='#ffd23c'), 6, gap=13); s.scatter(lambda x, y, z: s.rock(x, y, z, ('#5f8a4a', '#7fae5a', '#4a6f3c')), 7); s.scatter(lambda x, y, z: s.lamp(x, y, z, '#c8ff3c'), 6, gap=9); s.scatter(lambda x, y, z: s.tree(x, y, z, 11, R=7), 14, gap=9, top=True)
    for x, z in ((-21, -66), (20, -98), (-20, -112), (15, -136), (-16, -142)): kelp(x, -7, z, s.r.randint(22, 30))
    # plank bridge between the banks
    w1, w2 = s.C('#c98a45'), s.C('#8a4f22'); z = -84
    for i in range(-34, 34): y = int(14-6*math.cos(i/34*1.35)+0); y = 16-int(5*math.cos(i/34*1.5)); s.box((i, y, z-3), (i+1, y+1, z+3), w1 if i % 3 else w2, m=False); [(s.box((i, y+4, z+e), (i+1, y+6, z+e+1), w2, m=False), i % 6 == 0 and s.box((i, y, z+e), (i+1, y+5, z+e+1), w2, m=False)) for e in (-4, 3)]
    for sg in (1, -1): s.box((sg*33, -4, z-4), (sg*37, 22, z+4), lambda c: np.where(np.floor(c.y/2) % 2 == 0, w1, w2), m=False); s.box((sg*33, 22, z-4), (sg*37, 24, z+4), s.C('#ffd23c', True), m=False)
    return s.finish()

# ------------------------------------------------------------------ 4
def deep_blue():
    s = Zone('Zone4_DeepBlue', 4, ['DEEP', 'BLUE'], 44, ['#1c2f8f', '#2540b0', '#14226e'], ['#2f55e0', '#3f74ff', '#2440b8', '#4a9aff'], ['#1f2a80', '#161f66', '#2c3a9c'], ['#1c2470', '#28329a', '#141a56', '#3a46b8'], ['#6a3fe0', '#2f8fd0', '#4a5cff'], ['#12a8d8', '#2fd8f0', '#7affea'], '#2affe0', wall=48, sz=(-30, -128))
    def crystal(x, y, z, S=1.0):
        a, b = s.r.choice([('#19c8ff', '#7af4ff'), ('#a43bff', '#d88aff'), ('#2affc0', '#b0ffe8')]); gl = s.C(a, True); mid, lt = s.C(a), s.C(b); s.blob(x, y, z, (4*S, 2, 4*S), ['#28329a', '#3a46b8'], 3)
        for i in range(5): t = i*1.3+x; L = (6+s.r.random()*7)*S*(1.5 if i == 0 else 1); d = (.12 if i == 0 else .55); p = [(x+q*L*d*math.cos(t), y-1+q*L, z+q*L*d*math.sin(t)) for q in (0, .5, 1)]; s.pole(p, prof((0, 1.9*S), (.7, 1.7*S), (1, .8)), lambda c: np.where(c.u > .72, gl, np.where(np.floor((c.y+c.rx)/2) % 4 == 0, lt, mid)), e=3)
    def jelly(x, y, z):
        h = s.r.randint(14, 22); a, b = s.r.choice([('#ff5cf0', '#c23bff'), ('#2affe0', '#1f9fe8'), ('#5a7bff', '#3a3bf0')]); A, B = s.C(a, True), s.C(b); s.ell((x, y+h, z), (6, 5, 6), lambda c: np.where((c.y < y+h-1) | (h2(np.floor(c.rx/2), np.floor(c.z/2)+np.floor(c.y/2)*7, 4) > .8), A, B), m=False); s.cut(lambda c: (c.y < y+h-2) & (c.y > y+h-6) & (np.hypot(c.rx-x, c.z-z) < 7), False, (x-8, y, z-8), (x+8, y+h+6, z+8))
        for i in range(6): t = i*pi/3; X, Z = round(x+3.4*math.cos(t)), round(z+3.4*math.sin(t)); L = h-3 if i % 2 == 0 else s.r.randint(5, 9); s.pole([(X, y+h-2, Z), (X+1.4*math.cos(t), y+h-2-L*.5, Z+1.4*math.sin(t)), (X, y+h-1-L-(i % 2 == 0)*2, Z)], .9, B if i % 2 else A)
    def ribs():
        bn = s.mixc(['#ffffff', '#dfe8ff', '#b8c8f5'], .3, 1)
        for i, z in enumerate((-60, -70, -80, -90, -100)): W = 37-abs(i-1.5)*1.2; H = 38-abs(i-1.5)*3; s.pole([(-W, -2, z), (-W-1, H*.5, z), (-W*.6, H*.9, z), (0, H, z), (W*.6, H*.9, z), (W+1, H*.5, z), (W, -2, z)], prof((0, 3.2), (.5, 2), (1, 3.2)), bn, up=(0, 0, 1), N=140); s.bx(0, int(H)-1, z, 6, 5, 6, bn); s.bx(0, int(H)+4, z, 2, 4, 3, bn)
        s.pole([(0, 35, -52), (0, 38, -75), (0, 32, -108)], 2.2, bn)
        s.used += [(q, z, 9) for q in (37, -37) for z in (-60, -70, -80, -90, -100)]
    def skull():
        z = -124; bn = s.mixc(['#ffffff', '#dfe8ff', '#b8c8f5'], .2, 2); y = s.g(48, z); x = 48; s.used.append((x, z, 18)); s.ell((x, y+9, z), (11, 11, 12), bn, e=2.8, m=False); s.box((x-20, y+1, z-7), (x-8, y+9, z+7), bn, m=False); s.box((x-20, y-1, z-6), (x-6, y+1, z+6), s.C('#141a56'), m=False); s.box((x-19, y-4, z-7), (x-4, y-1, z+7), bn, m=False)
        for e in (1, -1): s.ell((x-8, y+12, z+e*8), (4.6, 4, 4.6), s.C('#0a0d2c'), m=False, only=True); s.ell((x-9, y+12, z+e*9), (3, 3, 3), s.C('#2affe0', True), m=False)
        for q in range(5): s.box((x-20+q*3, y-1, z-8), (x-18+q*3, y+3, z-6), s.C('#ffffff'), m=False); s.box((x-20+q*3, y-1, z+6), (x-18+q*3, y+3, z+8), s.C('#ffffff'), m=False)
    def vent(x, y, z): s.pole([(x, y-1, z), (x, y+5, z), (x, y+9, z)], prof((0, 5), (1, 2.4)), s.mixc(['#28329a', '#1c2470'], .4, 2), up=(0, 0, 1)); s.box((x-1, y+7, z-1), (x+1, y+12, z+1), s.C('#ff7a1f', True), m=False)
    ribs(); skull(); s.scatter(jelly, 9, gap=14); s.scatter(lambda x, y, z: crystal(x, y, z, 1.5), 6, gap=13); s.scatter(crystal, 13, gap=8); s.scatter(vent, 6, gap=9); s.scatter(lambda x, y, z: s.rock(x, y, z, ('#28329a', '#3a46b8', '#1c2470')), 8); s.scatter(lambda x, y, z: crystal(x, y, z, 1.7), 12, gap=11, top=True)
    for i, (x, z) in enumerate(((-21, -66), (20, -86), (-19, -98), (19, -112), (-19, -132), (12, -142))): crystal(x, -6, z, 1.5)
    return s.finish()

# ------------------------------------------------------------------ 5
def shipwreck():
    s = Zone('Zone5_ShipwreckGraveyard', 5, ['SHIPWRECK'], 55, ['#4a4f7a', '#5c6390', '#3a3e66'], ['#5fae7a', '#4a9a78', '#7ac98a', '#3f8478'], ['#54406e', '#443259', '#6a5288'], ['#4a3560', '#5c4478', '#3a284d', '#745696'], ['#ff8a5a', '#8a9ac0', '#a06ad0'], ['#2f9a7a', '#4ac99a', '#9affc8'], '#4dffb0', wall=44, sz=(-26, -76))
    w = ['#9a5a2c', '#b8743a', '#7a4320', '#5f3318']; pk = s.mixc(w, .2, 1); W = [s.C(q) for q in w]; plank = lambda c: np.where(np.floor(c.y+20) % 3 == 0, W[3], np.where(np.floor((c.z+200)/7+np.floor(c.y/3)*.5) % 3 == 0, W[1], np.where(np.floor((c.z+200)/5+np.floor(c.y/3)*.7) % 4 == 0, W[2], W[0])))
    def galleon(x, z, L=54, sg=1):
        y = s.g(x, z)-3; s.used.append((x, z-14, 17)); s.used.append((x, z+14, 17)); s.used.append((x, z, 17)); c = s.reg((x-13, y, z-L/2-2), (x+13, y+30, z+L/2+2), False); u = (c.z-z)/(L/2); hw = 11*np.sqrt(np.clip(1-np.clip(-u-.25, 0, 1)**2*1.75, 0, 1))*np.clip(.45+(c.y-y)/14, 0, 1); hh = y+15+np.where(u > .55, 9, 0)+np.where(u < -.6, 5, 0)+np.where(np.abs(u) < .55, 0, 0); X = np.abs(c.rx-x)
        ins = (X < hw) & (np.abs(u) < 1) & (c.y < hh) & (c.y > y); s.put(c, ins & ((X > hw-1.6) | (c.y < y+10) & (c.y > y+8) | (np.abs(u) > .95) | (c.y < y+2) | (c.y > hh-10) & (np.abs(u) > .55) & (c.y < hh-1.5)), plank); s.put(c, ins & (X > hw-1.6) & (np.floor(c.y) == np.floor(y+12)), s.C('#ffc400'))
        hole = ((c.z-z-3)/8)**2+((c.y-y-6)/5)**2+(noise(c.rx, c.y, c.z, .5, 2)-.5)*.8 < 1; G = s.G[c.sl]; G[hole & (np.sign(c.rx-x) == -np.sign(x)) & (X > 3) & (X > hw-1.7) & (c.y > y+3)] = 0
        for k in (-14, -6, 14): s.box((x-13, y+10, z+k), (x+13, y+12.9, z+k+3), s.C('#1a1026'), m=False, only=True)
        for k in (-10, 9): s.box((x-1.5, y, z+k), (x+1.5, y+44, z+k+3), W[2], m=False); s.box((x-12, y+38, z+k), (x+12, y+40, z+k+2), W[1], m=False); sl = s.reg((x-12, y+18, z+k), (x+12, y+39, z+k+4), False); rag = 20+h2(np.floor(sl.rx/2), 0, 3+k)*9; hol = h2(np.floor(sl.rx/3), np.floor(sl.y/3), 9+k) > .86; bul = np.floor(2.4*np.sin(np.clip((sl.y-y-18)/20, 0, 1)*pi)); s.put(sl, (np.abs(sl.z-z-k-.5-bul) < 1) & (sl.y > y+rag) & ~hol & (sl.y < y+38) & (np.abs(sl.rx-x) < 11), s.mixc(['#d8f0e0', '#b0d8c8', '#8ab8b0'], .2, 4))
        s.box((x-4, y+44, z-11), (x+4, y+47, z-6), W[1], m=False); s.box((x-8, y+18, z+L/2-1), (x+8, y+22, z+L/2+1), s.C('#4dffb0', True), m=False, only=True)
        for e in (1, -1): s.bx(x+e*7, y+24, z+L/2-2, 3, 4, 3, s.C('#4dffb0', True)); s.bx(x+e*7, y+28, z+L/2-2, 3, 1, 3, W[3])
        s.pole([(x, y+18, z-L/2+3), (x, y+25, z-L/2-8)], 1.3, W[1])
    galleon(47, -78); galleon(-47, -112, 46)
    def skull_rock(x, z):
        y = s.g(x, z); s.used.append((x, z, 18)); r = s.mixc(['#9aa6d0', '#b8c4e8', '#7a84b0'], .16, 3); sg = 1 if x > 0 else -1; s.ell((x, y+17, z), (13, 13, 14), r, e=2.8, m=False); s.box((x-sg*13, y-2, z-9), (x+sg*4, y+9, z+9), r, m=False)
        for e in (1, -1): s.box((x-sg*15, y+13, z+e*3), (x-sg*8, y+20, z+e*10), s.C('#1a1026'), m=False, only=True); s.box((x-sg*14, y+14, z+e*5), (x-sg*9, y+18, z+e*8), s.C('#4dffb0', True), m=False)
        s.box((x-sg*15, y+9, z-2), (x-sg*9, y+12, z+2), s.C('#1a1026'), m=False, only=True)
        for q in range(-8, 8, 3): s.box((x-sg*14, y, z+q), (x-sg*13, y+7, z+q+2), s.C('#ffffff'), m=False)
        s.box((x-sg*13, y+3, z-9), (x-sg*12, y+4, z+9), s.C('#1a1026'), m=False, only=True)
    skull_rock(-48, -44)
    def anchor(x, y, z): q = s.C('#7a86a8'); s.box((x-1, y-1, z-1), (x+1, y+17, z+1), q, m=False); s.box((x-1, y+12, z-5), (x+1, y+14, z+5), q, m=False); s.fin([(z-8, y+6), (z-6, y+1), (z, y-1), (z+6, y+1), (z+8, y+6), (z+5, y+4), (z, y+2), (z-5, y+4)], q, at=x, m=False, thick=1.1); s.box((x-1, y+17, z-2), (x+1, y+21, z+2), q, m=False); s.box((x-1, y+18, z-1), (x+1, y+20, z+1), 0, m=False)
    def loot(x, y, z): s.blob(x, y, z, (6, 3.4, 5), ['#ffc400', '#ffdf4a', '#e8a200']); s.bx(x, y+1, z, 7, 4, 5, W[0]); s.bx(x, y+3, z, 7, 1, 5, s.C('#ffc400')); s.bx(x, y+5, z, 5, 1, 3, s.C('#ffe14a', True)); s.bx(x, y+5, z+3, 7, 4, 2, W[2]); [s.bx(x+i, y+1, z-4, 2, 2, 2, s.C(q, True)) for i, q in ((-4, '#ff3b6e'), (4, '#4a8bff'))]
    def grave(x, y, z): q = s.mixc(['#8a94b8', '#a6b0d0'], .4, 1); s.bx(x, y-1, z, 6, 2, 4, q); s.bx(x, y+1, z, 5, 7, 2, q); s.bx(x, y+8, z, 3, 1, 2, q); s.bx(x, y+3, z, 1, 4, 2.2, s.C('#4dffb0', True)); s.bx(x, y+5, z, 3, 1, 2.2, s.C('#4dffb0', True))
    def dead(x, y, z): t = s.mixc(['#4a3a66', '#6a5288'], .3, 1); h = 17; s.pole([(x, y-1, z), (x+2, y+h*.5, z), (x, y+h, z)], prof((0, 2.6), (1, 1)), t); [s.pole([(x+1, y+h*q, z), (x+1+6*math.cos(a), y+h*q+3, z+6*math.sin(a)), (x+1+8*math.cos(a), y+h*q+8, z+8*math.sin(a))], prof((0, 1.4), (1, .8)), t) for q, a in ((.4, .3), (.55, 2.6), (.7, 4.4))]; s.bx(round(x+1+6*math.cos(.3)), int(y+h*.4)-1, round(z+6*math.sin(.3)), 1, 4, 1, t); s.bx(round(x+1+6*math.cos(.3)), int(y+h*.4)-4, round(z+6*math.sin(.3)), 3, 3, 3, s.C('#4dffb0', True))
    s.scatter(loot, 5, gap=11); s.scatter(anchor, 5, gap=11); s.scatter(dead, 7, gap=12); s.scatter(grave, 10, gap=8); s.scatter(lambda x, y, z: s.lamp(x, y, z, '#4dffb0', '#5f3318'), 6, gap=8); s.scatter(lambda x, y, z: s.crate(x, y, z), 6, gap=7); s.scatter(dead, 9, gap=12, top=True)
    for x, z, h in ((-19, -64, 26), (20, -70, 20), (-17, -86, 30), (18, -138, 24)):       # masts sticking out of the water
        s.pole([(x, -8, z), (x+3, h*.5, z), (x+5, h, z)], prof((0, 1.8), (1, 1.2)), pk); s.box((x-5, h-6, z-1), (x+13, h-4, z+1), W[1], m=False); c = s.reg((x-4, h-16, z-1), (x+12, h-6, z+1), False); s.put(c, (c.y > h-15+h2(np.floor(c.rx/2), 1, 5)*6) & (c.y < h-6) & (np.abs(c.z-z) < 1) & (c.rx > x-4) & (c.rx < x+12), s.C('#b0d8c8')); s.bx(x+5, h, z, 3, 3, 3, s.C('#4dffb0', True)); s.rock(x, -7, z, ('#4a4f7a', '#5c6390'))
    return s.finish()

ALL = [shallows, coral_reef, kelp_forest, deep_blue, shipwreck]
