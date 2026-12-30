"""All eleven creatures of zones 6 to 10. Built from kit.py bodies, then dressed by hand."""
from kit import *
ALL = []
def c(zone, rarity, name):
    def add(fn): ALL.append((zone, rarity, name, fn)); return fn
    return add
Z6, Z7, Z8, Z9, Z10 = 'Frozen Sea', 'Toxic Tide', 'Lava Ocean', 'Sunken Atlantis', 'Space Tide'
def fluke(v, k, s=1.0, part='Tail2'): z = v.z1; v.fin([(0, z-3), (11*s, z+3), (21*s, z+13*s), (8*s, z+10*s), (0, z+12*s)], col(v, k), at=0, thick=1.8, plane='y', part=part)
def fur(v, y0, z0, w, h, a, b, part=None):
    for i, x in enumerate(range(0, w, 3)): v.box((x, y0-h-(i*5) % 4, z0), (x+3, y0, z0+3), col(v, a if i % 2 else b), part=part)
# ================================================================ 6 FROZEN SEA
@c(Z6, 'Common', 'Ice Cod')
def ice_cod():
    v = fish('IceCod', .22, ('#8fd8ff', '#3f8fe0', '#ffffff', '#d8f6ff'), L=42, H=10, W=7, pat='spots', tail='fan', dor='none', eye='round', front=.3, fin=8); crystals(v, [(0, 9, -6, 11), (0, 9, 1, 8), (3, 8, -2, 6)]); v.tube([(0, -7, v.z0+3), (0, -13, v.z0+5)], prof((0, 1.5), (1, .8)), v.C('#d8f6ff')); return done(v)
@c(Z6, 'Common', 'Penguin')
def penguin():
    v = beast('Penguin', .22, ('#2a3358', '#161c38', '#ffffff', '#ff9a1f'), L=36, R=11, stand=True, snout=(4, 4, 5), nose='#ff9a1f'); R, R2 = v.C('#ff3b4e'), v.C('#c2182e'); y = v.hy-v.hr+1; q = v.reg((-11, y-2, -12), (11, y+3, 12)); r = np.hypot(q.x, q.z+1); v.put(q, (r < 10.6) & (r > 6) & (np.abs(q.y-y) < 2), lambda c_: pick(np.floor((np.arctan2(c_.z, c_.x))*4) % 2 == 0, R2, R)); v.box((4, y-13, -12), (8, y, -9.5), R); v.box((4, y-15, -12), (8, y-13, -9.5), v.C('#ffffff')); return done(v)
@c(Z6, 'Common', 'Snow Crab')
def snow_crab():
    v = crab('SnowCrab', .22, ('#e8f4ff', '#8fb8e8', '#ffffff', '#5fc8ff'), W=13, H=7, D=10, claw=8, iris='#19a8ff', seed=4); v.ell((0, 16, 1), (11, 4, 8), v.C('#ffffff')); [v.box((x-1, 11-h, -9), (x+1, 14, -7), v.C('#a8e4ff')) for x, h in ((3, 3), (7, 2))]; crystals(v, [(0, 18, 3, 8), (5, 17, 4, 6)]); return done(v)
@c(Z6, 'Uncommon', 'Narwhal')
def narwhal():
    v = fish('Narwhal', .28, ('#8fb0e0', '#4f6fb8', '#ffffff', '#c8dcff'), L=54, H=13, W=12, pat='spots', tail='none' if False else 'round', dor='low', eye='round', iris='#19c8ff', front=.5, fin=11, T=.3, eyey=.1); v.tube([(0, 5, v.z0+4), (0, 9, v.z0-16), (0, 13, v.z0-36)], prof((0, 3.4), (1, .8)), lambda q: pick(np.floor(q.u*18+q.a/180) % 2 == 0, v.C('#ffd86a'), v.C('#fff6d8'))); fluke(v, '#4f6fb8', .7); return done(v)
@c(Z6, 'Uncommon', 'Walrus')
def walrus():
    v = beast('Walrus', .28, ('#a8705a', '#6f4030', '#ffd8c0', '#c98a70'), L=50, R=14, pat='patch', snout=(7, 6, 6), headr=.8, tusk='#ffffff', whisk=True); v.ell((0, 13, 2), (9, 3, 12), v.C('#ffffff')); return done(v)
@c(Z6, 'Rare', 'Polar Bear')
def polar_bear():
    v = new('PolarBear', .3); W, W2, B, K, P = v.C('#ffffff'), v.C('#dcebff'), v.C('#b8d4f8'), v.C(K_), v.C('#ff9ab8'); fu = v.mixc(['#ffffff', '#eaf4ff', '#d0e4fc'], .2, 3)
    for n, z in (('LegL', -13), ('HindL', 13)): v.joint(n, (8, -4, z), (1, 0, 0), 15, 1.0, 0 if n == 'LegL' else 2.6, mirror=True)
    v.joint('Head', (0, 7, -17), (1, 0, 0), 5, .8); v.tube([(0, 4, -17), (0, 4, 0), (0, 3, 19)], prof((0, 11), (.5, 13), (1, 10)), fu, e=2.6)
    for n, z in (('LegL', -13), ('HindL', 13)): v.tube([(8, 0, z), (9, -10, z), (9, -20, z-1)], prof((0, 6), (1, 5)), fu, part=n); v.box((4, -23, z-8), (14, -18, z+4), W2, part=n); [v.box((5+i*3, -23, z-10), (7+i*3, -20, z-7), K, part=n) for i in range(3)]
    v.ell((0, 11, -25), (9, 9, 9), fu, part='Head'); v.box((-5, 5, -38), (5, 11, -28), W2, part='Head'); v.box((-3, 9, -39.5), (3, 12, -35), K, part='Head'); v.box((-4, 5, -37), (4, 6, -30), P, part='Head'); eyes(v, 'angry', '#19c8ff', 14, 0, 'Head', 'z', 2); [(v.box((5, 18, -25), (9, 22, -22), W, part='Head'), v.box((6, 19, -26), (8, 21, -24), P, part='Head')) for _ in (0,)]; v.ell((0, 5, 21), (3.4, 3.4, 3.4), W); v.tube([(0, 6, -19), (11, 4, -19), (0, -7, -19)], 1.4, v.C('#19a8ff')); return done(v)
@c(Z6, 'Rare', 'Icicle Shark')
def icicle_shark():
    v = fish('IcicleShark', .32, ('#7ad0f8', '#2f78d8', '#f4fdff', '#c0f0ff'), L=66, H=12, W=10, pat='pixel', tail='shark', dor='none', eye='fierce', iris='*#ffffff', mouth='jaw', front=.25, fin=16, T=.75, seed=4); crystals(v, [(0, 10, -8, 13), (0, 10, 1, 21), (0, 9, 10, 13), (5, 8, -3, 9), (5, 8, 6, 9)]); [v.tube([(x, -8, z), (x, -16+abs(z)*.2, z+1)], prof((0, 2.2), (1, .8)), v.C('#d8f6ff')) for x, z in ((4, -4), (5, 4), (3, 12))]; return done(v)
@c(Z6, 'Epic', 'Yeti Crab')
def yeti_crab():
    v = crab('YetiCrab', .36, ('#f4faff', '#9fc4ec', '#5fb8ff', '#d0e6fc'), W=18, H=11, D=13, claw=12, eye='fierce', iris='*#19e0ff', stalk=4, pat='patch', seed=2); a, b = v.C('#ffffff'), v.C('#cfe2f8'); r = random.Random(2)
    for i in range(7):
        for j in range(5): x = i*2.8; z = -10+j*5; y = 10+11*max(0, 1-(x/18)**2.7-(abs(z)/13)**2.7)**.37; v.box((x-1.5, y-3, z-1.5), (x+1.5, y+r.choice((1, 2, 4)), z+1.5), b if (i+j) % 3 == 0 else a)
    [v.tube([(21, 8+i*2, -14-i*4), (27, 4+i*2, -14-i*4), (28, -1+i*2, -13-i*4)], prof((0, 2.4), (1, 1)), a if i % 2 else b, part='ArmL') for i in range(4)]; horn(v, 17, -2, [(6, 4, 0), (9, 11, -2)], 3, '#4a78b8', x=9, rings='#8fb8e8'); v.box((-6, 4, -15), (6, 8, -11), v.C('#16203f')); [v.box((x, 6, -16), (x+2, 9, -13), v.C(W_)) for x in (1, 4)]; return done(v)
@c(Z6, 'Epic', 'Frost Orca')
def frost_orca():
    v = fish('FrostOrca', .42, ('#1f3f8a', '#14265c', '#dff6ff', '#5fd8ff'), L=80, H=16, W=14, tail='round', dor='none', eye='fierce', iris='*#7af4ff', mouth='jaw', front=.38, fin=19, T=.3, amp=4, spd=.8, eyey=.05, pat='cracks', seed=2); v.paint(lambda q: (((q.z-v.z0-17)/9)**2+((q.y-8)/3.4)**2 < 1) & (q.x > 6), v.C('#dff6ff')); crystals(v, [(0, 14, -4, 14), (0, 14, 6, 25), (0, 12, 16, 14), (6, 12, 1, 13), (7, 11, 11, 10)]); fluke(v, '#14265c'); return done(v)
@c(Z6, 'Legendary', 'Mammoth Whale')
def mammoth_whale():
    v = fish('MammothWhale', .56, ('#8a5230', '#5a3018', '#c98a5a', '#a8683e'), L=94, H=23, W=20, pat='patch', tail='round', dor='none', eye='fierce', iris='*#7af4ff', mouth='none', front=.5, fin=20, T=.25, amp=3, spd=.5, eyey=.15, seed=3); v.joint('Trunk', (0, -2, v.z0+4), (1, 0, 0), 8, .6); v.joint('EarL', (18, 8, -24), (0, 1, 0), 10, .5, mirror=True); f1, f2, I, I2 = '#6f3c20', '#a8683e', v.C('#f4fbff'), v.C('#b8e4ff')
    v.tube([(0, 0, v.z0+6), (0, -8, v.z0-8), (0, -23, v.z0-13), (0, -31, v.z0-23), (0, -25, v.z0-30)], prof((0, 8), (.5, 5.4), (1, 3.4)), lambda q: pick(np.floor(q.u*16) % 3 == 0, v.C('#5a3018'), v.C('#8a5230')), part='Trunk'); v.tube([(10, -8, v.z0+8), (14, -20, v.z0-8), (15, -22, v.z0-26), (12, -10, v.z0-39)], prof((0, 4), (1, 1.2)), lambda q: pick(q.u > .7, I2, I)); v.ell((0, 23, -20), (13, 9, 14), v.mixc([f1, '#5a3018'], .3, 2)); v.ell((0, 31, -19), (8, 3, 9), v.C('#ffffff'))
    v.fin([(17, 14), (28, 17), (33, 6), (28, -7), (18, -4)], lambda q: pick(q.e < 2, v.C('#5a3018'), v.C('#a8683e')), at=-23, thick=2, plane='z', part='EarL')
    for i in range(16): z = -34+i*4; h = 5+(i*7) % 5; v.box((14, -13-h, z), (18, -5, z+4), col(v, f1 if i % 2 else f2), only=False)
    crystals(v, [(0, 21, 4, 14), (6, 19, 12, 12), (0, 18, 20, 10)]); fluke(v, '#5a3018', 1.3); return done(v)
@c(Z6, 'Secret', 'Iceberg Titan')
def iceberg_titan():
    v = new('IcebergTitan', .62, (56, 62, 44)); ic = v.mixc(['#3f9ae8', '#7ac8fa', '#b8e8ff', '#e8faff'], .13, 3, [.25, .5, .78]); W, N, K, D = v.C('#ffffff'), col(v, '*#7af4ff'), v.C('#0f2a5c'), v.C('#2f78d8'); v.joint('ArmL', (22, 14, 0), (0, 0, 1), 5, .5, mirror=True); v.joint('Jaw', (0, -2, -14), (1, 0, 0), 4, .5)
    for x, y, z, r, h in ((0, -26, 0, 24, 30), (0, 2, 0, 21, 24), (0, 22, 3, 14, 20), (9, 24, 6, 7, 26), (3, 38, 2, 7, 18)): v.tube([(x, y, z), (x*1.1, y+h, z)], prof((0, r), (1, r*.6)), ic, e=4, up=(0, 0, 1))
    for x, y, z, r in ((0, 26, -6, 11), (17, 24, 2, 7), (0, 57, 2, 6), (12, 50, 6, 5)): v.ell((x, y, z), (r, 3.4, r), W)
    v.cut(lambda q: (q.z < -9) & (q.x < 13) & (q.y > -9) & (q.y < 0)); v.box((-13, -10, -14), (13, 1, -7), K); v.box((-15, -17, -23), (15, -8, -10), ic, part='Jaw'); [v.tube([(x, 1, -17), (x, -6, -18)], prof((0, 2.4), (1, .9)), W) for x in (2.5, 8, 12.5)]; [v.tube([(x, -9, -20), (x, -4, -21)], prof((0, 2.2), (1, .9)), W, part='Jaw') for x in (5, 10.5)]
    v.box((5, 6, -23), (16, 15, -14), K); v.box((7, 7, -24), (14, 13, -17), N); v.fin([(2, 13), (19, 21), (19, 16), (2, 10)], W, at=-22, thick=3, plane='z')
    v.ell((28, 15, 0), (11, 11, 11), ic, e=3.4, part='ArmL'); v.tube([(31, 12, 0), (39, -2, -6), (39, -15, -14)], prof((0, 8), (1, 10)), ic, e=3.6, part='ArmL'); [v.box((31+i*6, -26, -27), (35+i*6, -14, -20), W, part='ArmL') for i in range(3)]; [v.tube([(28+i*4, 22-i, -4+i*4), (31+i*6, 36-i*3, -4+i*4)], prof((0, 3), (.6, 2.6), (1, .9)), lambda q: pick(q.u > .6, N, D), part='ArmL') for i in range(3)]
    v.box((-3, 24, -16), (3, 31, -9), v.C('#ff9a1f'), m=False) if False else None; [v.box((x-1, -33, -21), (x+1, -24, -18), W) for x in (4, 11, 17)]; return done(v)
# ================================================================ 7 TOXIC TIDE
SL, SL2 = '#7ae01f', '*#b8ff3c'
def drips(v, pts, a=SL, b=SL2): [(v.box((x-1, y-L, z-1), (x+1, y+1, z+1), col(v, a)), v.box((x-1, y-L-2, z-1), (x+1, y-L, z+1), col(v, b))) for x, y, z, L in pts]
def barrel(v, x, y, z, r, L, up=True, m=False, part=None):
    Y, D, S = v.C('#ffc81f'), v.C('#c98a0a'), v.C('#3a4058'); q = v.reg((x-r-1, y-(L/2 if up else r)-1, z-(r if up else L/2)-1), (x+r+1, y+(L/2 if up else r)+1, z+(r if up else L/2)+1), m); d = np.hypot(q.x-x, (q.z-z) if up else (q.y-y)); t = (q.y-y) if up else (q.z-z); ring = np.abs(np.abs(t)-L*.22) < .9
    v.put(q, (d < r+ring*.8) & (np.abs(t) < L/2), pick(np.abs(t) > L/2-1.6, S, ring, D, (np.abs(t) < L*.12) & (np.floor((q.x+q.y+q.z+60)/3) % 2 == 0), v.C('#1a1a26'), Y), part=part)
@c(Z7, 'Common', 'Three-Eyed Fish')
def three_eyed():
    v = fish('ThreeEyedFish', .23, ('#ff9a2f', '#e0641f', '#ffe08a', '#b8ff3c'), L=38, H=12, W=8, pat='spots', tail='fork', dor='spike', eye='wide', iris='#4a86ff', front=.4, fin=9, seed=7); v.ell((0, 11, v.z0+9), (5.5, 5.5, 5.5), v.C('#ffffff')); v.box((-2.5, 10, v.z0+2.4), (2.5, 14, v.z0+6), v.C(K_)); v.box((-1, 12, v.z0+1.6), (1, 14, v.z0+5), v.C('#ffffff')); v.box((-6, 14, v.z0+6), (6, 17, v.z0+15), v.C('#e0641f')); return done(v)
@c(Z7, 'Common', 'Sludge Eel')
def sludge_eel():
    v = eel('SludgeEel', .25, ('#5a7a2a', '#33481a', '#a8d84a', '#b8ff3c'), L=74, R=6.5, pat='spots', eye='sleepy', iris='*#ff5cf0', seed=6, wave=11); drips(v, [(4, -6, -24, 5), (3, -7, -12, 7), (4, -4, 4, 6), (3, -5, 17, 5)], '#5a7a2a'); [v.ell((x, y, z), 2.6, col(v, SL2)) for x, y, z in ((3, 9, -28), (4, 7, -6), (2, 7, 12))]; return done(v)
@c(Z7, 'Common', 'Barrel Crab')
def barrel_crab():
    v = crab('BarrelCrab', .23, ('#8a5ac8', '#54308a', '#d8b8f8', '#b8ff3c'), W=13, H=7, D=10, claw=8, eye='sleepy', iris='*#b8ff3c'); barrel(v, 0, 21, 4, 9, 16); v.box((-5, 27, -3), (3, 30, 10), col(v, SL2), m=False); drips(v, [(6, 26, -5, 5), (3, 27, -6, 8)]); return done(v)
@c(Z7, 'Uncommon', 'Glow Jelly')
def glow_jelly(): return done(jelly('GlowJelly', .25, ('#5fd01f', '#2f7a1a', '#c8ff7a', '*#b8ff3c'), R=13, H=13, arms=6, A=34, eye='wide', seed=3, brain='*#ff5cf0'))
@c(Z7, 'Uncommon', 'Mutant Frog')
def mutant_frog():
    v = new('MutantFrog', .24, (34, 34, 36)); G, G2, B, N, K = v.C('#4fc83a'), v.C('#1f7a3a'), v.C('#d8f8a0'), col(v, '*#ff5cf0'), v.C(K_); sk = v.mixc(['#1f7a3a', '#4fc83a', '#8cf04a'], .22, 4); v.joint('ArmL', (10, -5, -9), (1, 0, 0), 8, 1.0, mirror=True); v.joint('LegL', (10, -4, 8), (0, 1, 0), 7, .8, mirror=True); v.joint('Jaw', (0, 1, -4), (1, 0, 0), 5, .9)
    v.ell((0, 0, 3), (14, 11, 14), lambda q: pick(q.y < -4, B, sk(q)), e=2.6); v.ell((0, 5, -8), (13.5, 7, 11), sk, e=2.8); v.box((-12, 0, -18), (12, 2, -4), v.C('#d81868')); v.box((-12, -4, -19), (12, 0, -3), B, part='Jaw')
    v.ell((8, 14, -8), (5.4, 5.4, 5.4), G); v.ell((8, 14.5, -11), (4, 4, 3.4), v.C('#ffffff')); v.box((6.5, 13, -16), (9.5, 17, -13), K); v.ell((0, 15, -4), (4.4, 4.4, 4.4), G2); v.ell((0, 15.5, -7), (3, 3, 2.4), N)
    v.tube([(11, -4, -9), (17, -8, -13), (16, -16, -14)], prof((0, 3.6), (1, 2.4)), sk, part='ArmL'); v.box((11, -19, -21), (21, -16, -11), v.C('#ff9a1f'), part='ArmL'); v.tube([(11, -2, 9), (22, 5, 10), (20, -6, 18), (17, -16, 11)], prof((0, 5.4), (1, 2.6)), sk, part='LegL'); v.box((12, -19, -1), (24, -16, 12), v.C('#ff9a1f'), part='LegL'); [v.ell((x, y, z), 2.4, N) for x, y, z in ((9, 8, 8), (4, 11, 7), (12, 3, 2))]; return done(v)
@c(Z7, 'Rare', 'Two-Headed Shark')
def two_headed():
    v = new('TwoHeadedShark', .34, (50, 44, 60)); M, D, B, N = v.C('#7a8a5a'), v.C('#46562f'), v.C('#e4f0c0'), col(v, '*#b8ff3c'); H, W = 12, 10; swim(v, [10, 22], 5, .8); v.joint('HeadL', (4, 0, -8), (0, 1, 0), 6, .7, mirror=True); v.joint('JawL', (13, -2, -20), (1, 0, 0), 5, .9, 0, 'HeadL', mirror=True); v.joint('FinL', (9, -3, 2), (0, .3, 1), 9, 1, mirror=True)
    sk = lambda q: pick(q.y < -4, B, noise(q.x, q.y, q.z, .2, 3) > .66, N, q.y > 6, D, M); v.tube([(0, 0, -8), (0, 0, 6), (0, 0, 32)], lambda u: (prof((0, 12), (.3, 11), (1, 2.4))(u), prof((0, 10), (.3, 11.5), (1, 3))(u)), sk); v.fin([(30, -2), (30, 2), (38, 16), (45, 20), (40, 3), (41, -8), (36, -10)], lambda q: pick(q.e < 1.5, N, D), thick=1.2); v.fin([(-2, 8), (6, 24), (10, 25), (8, 16), (10, 7)], lambda q: pick(q.e < 1.5, N, D), thick=1.2); v.fin([(7, -2), (20, 4), (26, 13), (17, 11), (7, 8)], D, at=0, slope=(-.4, 0), thick=1.3, plane='y', part='FinL')
    v.tube([(5, 0, -8), (10, 1, -18), (14, 1, -32), (14.5, 2, -39)], lambda u: (prof((0, 8), (.5, 8.4), (1, 4.4))(u), prof((0, 9), (.5, 9), (1, 4.4))(u)), sk, part='HeadL'); v.cut(lambda q: (q.z < -21) & (q.y < -1-(q.z+21)*-.03) & (q.y > -4+(q.z+21)*.2)); v.repart(lambda q: (q.z < -21) & (q.y < -4) & (q.x > 4), 'JawL'); G, T = v.C('#d81868'), v.C(W_); v.paint(lambda q: (q.z < -20) & (q.z > -38) & (np.abs(q.y+2) < 2.6+(-20-q.z)*.1) & (np.abs(q.x-13) < 6), G)
    [(v.box((x-1, -4, z), (x+1, 0, z+2), T, part='HeadL'), v.box((x-1, -8+(z+36)*.1, z-1), (x+1, -4, z+1), T, part='JawL')) for x in (7.5, 19) for z in (-36, -32, -28, -24)]; [v.stamp(EYES['fierce'], dict(k=v.C(K_), i=N, w=v.C(W_)), 8, -35, 'x', part='HeadL') for _ in (0,)]; return done(v)
@c(Z7, 'Rare', 'Acid Ray')
def acid_ray():
    v = ray('AcidRay', .3, ('#3f8a2a', '#1f4a1f', '#d8f8a0', '*#b8ff3c'), S=30, L=36, pat='cracks', tail=30, tip='*#ff5cf0', curl=.05); [v.ell((x, 5+x*.05, z), r, col(v, '*#b8ff3c')) for x, z, r in ((0, 4, 3.4), (9, -2, 2.6), (15, 2, 2.2), (20, 3, 2))]; drips(v, [(12, -3, 1, 4), (20, -1, 1, 5), (6, -4, 8, 5)], '#3f8a2a'); return done(v)
@c(Z7, 'Epic', 'Slime Whale')
def slime_whale():
    v = fish('SlimeWhale', .46, ('#6fd82f', '#3a9a1f', '#d0ff8a', '#a8f04a'), L=80, H=20, W=19, pat='marble', tail='round', dor='low', eye='sleepy', iris='*#ff5cf0', mouth='jaw', front=.55, fin=17, T=.25, amp=5, spd=.6, eyey=.05, seed=5); fluke(v, '#3a9a1f', 1.05); drips(v, [(15, -8, -14, 8), (13, -12, -4, 10), (15, -7, 6, 9), (9, -15, 0, 7), (10, -9, 18, 8), (6, -16, -12, 6)], '#6fd82f'); [v.ell((x, y, z), r, col(v, k)) for x, y, z, r, k in ((0, 21, -10, 5, '*#b8ff3c'), (8, 18, 2, 4, '#a8f04a'), (4, 19, 9, 5.4, '#a8f04a'), (13, 12, -16, 3.4, '*#b8ff3c'))]; v.tube([(3, 20, 3), (6, 30, 4)], 1.4, v.C('#ffc81f')) if False else None; barrel(v, 0, 25, 14, 6, 14, False); return done(v)
@c(Z7, 'Epic', 'Reactor Turtle')
def reactor_turtle():
    v = turtle('ReactorTurtle', .38, ('#6a7a8a', '#3a4658', '#c8d4dc', '#b8ff3c'), W=24, H=12, L=27, shell=('#4a5668', '#6a7a90'), eye='fierce', iris='*#b8ff3c', jawed=True, neck=11, flip=17, beak='#ffc81f'); C1, C2, N, R = v.C('#d8dce4'), v.C('#a8b0c0'), col(v, '*#b8ff3c'), v.C('#ff3b3b')
    for x, z, h in ((9, 8, 21), (0, -10, 15)): q = v.reg((x-9, 8, z-9), (x+9, 12+h, z+9)); r = np.hypot(q.x-x, q.z-z); w = 7.6-2.2*sin(np.clip((q.y-10)/h, 0, 1)*pi*.8); v.put(q, (r < w) & (q.y < 11+h) & ~((r < w-2) & (q.y > 9+h)), pick(np.floor((q.y-10)/h*5) == 3, R, np.floor(np.arctan2(q.z-z, q.x-x)*4) % 2 == 0, C2, C1)); v.ell((x, 10+h, z), (w.min()+1, 2.4, w.min()+1), N)
    v.paint(lambda q: (np.abs(q.y-2) < 1) & (q.z > -27) & (q.z < 27) & (q.x > 14), N); [v.box((17, 5, z), (22, 8, z+3), v.C('#ffc81f')) for z in (-12, 0, 12)]; return done(v)
@c(Z7, 'Legendary', 'Hydra Shark')
def hydra_shark():
    v = new('HydraShark', .46, (56, 70, 76)); M, D, B, N, P = v.C('#3f7a5a'), v.C('#1f4a3f'), v.C('#d0f0b0'), col(v, '*#b8ff3c'), v.C('#8a3bd8'); swim(v, [18, 34], 5, .6); v.joint('FinL', (15, -6, 4), (0, .3, 1), 8, .8, mirror=True); sk = lambda q: pick(q.y < -8, B, (np.floor(q.z/4) % 3 == 0) & (q.y > 0), P, noise(q.x, q.y, q.z, .2, 3) > .7, N, q.y > 10, D, M)
    v.tube([(0, 0, -14), (0, 0, 8), (0, 0, 48)], prof((0, 16), (.35, 16), (1, 3)), sk); v.fin([(45, -3), (45, 3), (56, 22), (66, 27), (59, 4), (61, -12), (53, -15)], lambda q: pick(q.e < 1.8, N, D), thick=1.7); [v.fin([(z-5, 12-abs(z)*.1), (z+3, 27-abs(z)*.3), (z+8, 26-abs(z)*.3), (z+7, 10-abs(z)*.1)], lambda q: pick(q.e < 1.8, N, P), thick=1.4) for z in (0, 12, 24)]; v.fin([(12, -2), (30, 5), (39, 18), (25, 15), (12, 12)], D, at=-3, slope=(-.35, 0), thick=1.8, plane='y', part='FinL')
    def head(nm, jw, pts, r, x):
        P_ = curve(pts); e = P_(1.0); v.tube(P_, lambda u: (prof((0, r*1.05), (.6, r*.8), (1, r*.8))(u), prof((0, r), (.6, r*.8), (1, r*.8))(u)), lambda q: pick(np.floor(q.u*12) % 3 == 0, D, (q.a < -40) | (q.a > 220), B, M), part=nm, m=x > 0); hx, hy, hz = e; k = r/8; mm = x > 0; bx = lambda a, b, c_, **kw: v.box((hx+a[0]*k, hy+a[1]*k, hz+a[2]*k), (hx+b[0]*k, hy+b[1]*k, hz+b[2]*k), c_, m=mm, **kw)
        v.ell((hx, hy+1*k, hz-2*k), (9*k, 8*k, 10*k), lambda q: pick(q.y > hy+5*k, D, M), e=2.8, part=nm, m=mm); bx((-6.5, 0, -22), (6.5, 6, -6), M, part=nm); bx((-6, -1.6, -21), (6, .5, -4), v.C('#d81868'), part=nm); bx((-6, -8, -20), (6, -4.6, -2), B, part=jw); bx((-6, -8, -4), (6, -1, 2), B, part=jw)
        for i in range(5): [bx((s-1, -4, -21+i*3.4), (s+1, .4, -19.2+i*3.4), v.C(W_), part=nm) for s in (-6, 6)]; [bx((s-1, -5.4, -19.5+i*3.4), (s+1, -2.2, -17.8+i*3.4), v.C(W_), part=jw) for s in (-5.4, 5.4)]
        [bx((s*6.5-2.4, 3.5, -10), (s*6.5+2.4, 8, -5), N, part=nm) for s in (1, -1)]; [bx((s*6.5-3, 7, -12), (s*6.5+3, 9.6, -4), D, part=nm) for s in (1, -1)]; bx((-1.6, 8, -4), (1.6, 15, 3), P, part=nm)
    v.joint('HeadL', (9, 4, -12), (0, 1, 0), 6, .6, 1, mirror=True); v.joint('JawL', (24, 5, -39), (1, 0, 0), 6, .8, 0, 'HeadL', mirror=True); v.joint('Neck', (0, 8, -12), (1, 0, 0), 4, .5); v.joint('Jaw', (0, 34, -28), (1, 0, 0), 6, .7, 0, 'Neck'); head('Neck', 'Jaw', [(0, 4, -10), (0, 20, -18), (0, 34, -20), (0, 37, -28)], 10, 0); head('HeadL', 'JawL', [(8, 2, -12), (18, 0, -22), (24, 4, -31), (24, 7, -39)], 9, 1); return done(v)
@c(Z7, 'Secret', 'Patient Zero')
def patient_zero():
    v = new('PatientZero', .54, (62, 70, 56)); S, S2, N, P, K, W = v.C('#7ac83a'), v.C('#3f7a2a'), col(v, '*#b8ff3c'), col(v, '*#ff5cf0'), v.C('#140c22'), v.C(W_); sk = v.mixc(['#3f7a2a', '#6ab834', '#9ae04a'], .15, 5); F = v.C('#ff8ac8')
    for i in range(3): v.joint(f'Arm{i}L', (14, -8-i*3, -8+i*9), (0, .3, 1), 6, .6, i*1.7, mirror=True)
    v.joint('Jaw', (0, -4, -12), (1, 0, 0), 5, .5); v.joint('StalkL', (9, 24, -4), (0, 0, 1), 7, .6, mirror=True); v.ell((0, 4, 0), (24, 27, 20), sk, e=2.5); v.ell((13, 20, 4), (12, 11, 12), sk); v.ell((0, -20, 3), (20, 10, 17), S2)
    q = v.reg((-17, 8, -20), (17, 36, 18)); d = (q.x/17)**2+((q.y-22)/12.5)**2+((q.z)/16)**2; br = sin(q.x*.9+2*sin(q.z*.5))+sin(q.y*.8+q.z*.6); v.put(q, (d < 1) & (q.y > 23), pick(br > .5, v.C('#d83b9a'), F))
    v.cut(lambda q: (q.z < -10) & (q.x < 15) & (q.y > -13) & (q.y < -2)); v.box((-16, -14, -12), (16, 0, -6), K); v.box((-17, -21, -23), (17, -12, -8), sk, part='Jaw'); [v.box((x, -7, -19), (x+3, 0, -15), W) for x in (0.5, 5, 9.5, 13)]; [v.box((x, -13, -22), (x+3, -7, -19), W, part='Jaw') for x in (3, 8, 12.5)]; v.box((-15, -14.5, -20), (15, -11.8, -9), col(v, '*#b8ff3c'), part='Jaw')
    v.ell((0, 9, -17), (8, 8, 5), W); v.ell((0, 9, -21), (4.4, 4.4, 3), P); v.box((-1.6, 7, -25), (1.6, 11, -22), K); v.ell((14, 4, -14), (5, 5, 4), W); v.box((12.6, 2.6, -20), (16, 6, -16), K); v.tube([(9, 24, -4), (17, 38, -8), (22, 45, -10)], 2.6, sk, part='StalkL'); v.ell((22, 47, -11), (6, 6, 6), W, part='StalkL'); v.ell((22, 47, -15), (3.4, 3.4, 3), P, part='StalkL')
    for i, (a, b) in enumerate((((30, -22, -20), (42, -10, -30)), ((36, -26, 2), (50, -12, 0)), ((30, -26, 20), (42, -14, 30)))): v.tube([(12, -10-i*2, -6+i*7), ((a[0]+12)/2+4, -20, (a[2]-6+i*7)/2), a, b, (b[0]-4, b[1]+9, b[2])], prof((0, 8), (.5, 5.6), (1, 1.8)), lambda q: pick((q.a < -30) | (q.a > 210), F, np.floor(q.u*12) % 4 == 0, N, sk(q)), part=f'Arm{i}L')
    [v.ell((x, y, z), r, N) for x, y, z, r in ((19, 12, 10, 4), (9, -2, 18, 5), (21, -6, -8, 3.4), (4, 15, 17, 4))]; barrel(v, -20, 25, 8, 6, 17); v.tube([(20, 27, 6), (24, 36, 8)], 2, v.C('#c8d2ea'), m=False); v.box((21, 35, 5), (28, 38, 12), v.C('#c8d2ea'), m=False); return done(v)
# ================================================================ 8 LAVA OCEAN
LV, LV2 = '*#ff6a1f', '*#ffd23c'
@c(Z8, 'Common', 'Ember Fish')
def ember_fish():
    v = fish('EmberFish', .22, ('#e0371f', '#8a1a1a', '#ffb52e', '*#ff8a1f'), L=38, H=11, W=7, pat='spots', tail='flame', dor='none', eye='angry', iris='*#ffe11a', front=.35, fin=9, seed=2); flames(v, [(0, 9, -9, 9), (0, 10, -2, 14), (0, 9, 5, 9)]); return done(v)
@c(Z8, 'Common', 'Coal Crab')
def coal_crab():
    v = crab('CoalCrab', .23, ('#3a3340', '#1f1a26', '#ff7a1f', '*#ff6a1f'), W=14, H=8, D=11, claw=8, eye='angry', iris='*#ffd23c', pat='cracks', seed=3); ck = v.mixc(['#1f1a26', '#3a3340', '#54485c'], .5, 2); [v.box((x-r, 13, z-r), (x+r, 17+h, z+r), ck) for x, z, r, h in ((0, 0, 4, 4), (6, 3, 3.4, 2), (5, -5, 3, 1))]; v.box((-1.5, 20, -1.5), (1.5, 23, 1.5), col(v, LV2)); return done(v)
@c(Z8, 'Common', 'Ash Eel')
def ash_eel():
    v = eel('AshEel', .25, ('#6f6a78', '#3f3a48', '#c8c0cc', '*#ff6a1f'), L=76, R=6, pat='rings', iris='*#ff8a1f', seed=3, f=5, crest=('#3f3a48', '#ff6a1f')); return done(v)
@c(Z8, 'Uncommon', 'Lava Jelly')
def lava_jelly(): v = jelly('LavaJelly', .26, ('#ff5a1f', '#8a1f1a', '#ffb52e', '*#ffd23c'), R=14, H=13, arms=6, A=32, pat='cracks', eye='angry', iris='*#ffe11a', seed=2); flames(v, [(0, v.top-2, 0, 11), (6, v.top-3, 2, 8)]); return done(v)
@c(Z8, 'Uncommon', 'Magma Ray')
def magma_ray(): v = ray('MagmaRay', .29, ('#4a2a30', '#2a161c', '#ff9a3c', '*#ff6a1f'), S=30, L=34, pat='cracks', tail=26, tip='*#ffd23c', eye='small', iris='*#ffd23c', curl=.16, seed=4); flames(v, [(0, 5, 2, 9), (0, 5, 8, 7)]); return done(v)
@c(Z8, 'Rare', 'Obsidian Turtle')
def obsidian_turtle():
    v = turtle('ObsidianTurtle', .3, ('#3a2f4a', '#1c1628', '#ff8a3c', '#5a4a70'), W=19, H=11, L=23, shell=('#2a2038', '#4a3a66'), eye='fierce', iris='*#ff6a1f', jawed=True, beak='#8a7aa8'); v.paint(lambda q: (q.y > 1) & (q.y < 12) & (np.abs(q.z) < 23) & ((np.floor(q.z+60) % 7 == 0) | (np.floor(q.x+2) % 7 == 0)) & (q.x < 19), col(v, LV)); [v.tube([(x, 7-x*.2, z), (x*1.3, 17-x*.4, z+3)], prof((0, 3), (.6, 2.6), (1, .8)), lambda q: pick(q.u > .75, v.C('#a890d8'), np.floor(q.a/50) % 2 == 0, v.C('#4a3a66'), v.C('#1c1628'))) for x, z in ((0, -12), (0, 0), (0, 12), (8, -6), (8, 6))]; return done(v)
@c(Z8, 'Rare', 'Flame Shark')
def flame_shark():
    v = fish('FlameShark', .33, ('#d82a1f', '#7a1220', '#ffc04a', '#ff6a1f'), L=66, H=12, W=10, pat='stripes', tail='flame', dor='none', eye='fierce', iris='*#ffe11a', mouth='jaw', front=.26, fin=16, T=1.0, rim=LV2); flames(v, [(0, 10, -14, 11), (0, 11, -6, 17), (0, 11, 3, 23), (0, 9, 11, 15), (0, 7, 18, 10)]); return done(v)
@c(Z8, 'Epic', 'Volcano Crab')
def volcano_crab():
    v = crab('VolcanoCrab', .38, ('#5a3038', '#331a22', '#ff8a3c', '#7a4a4a'), W=20, H=10, D=15, claw=12, eye='fierce', iris='*#ffd23c', stalk=5, pat='patch'); rk = v.mixc(['#331a22', '#54303a', '#74484c'], .25, 3); q = v.reg((-17, 12, -12), (17, 44, 20)); r = np.hypot(q.x, q.z-3)+(noise(q.x, q.y, q.z, .3, 2)-.5)*4; w = 16-(q.y-14)*.38; v.put(q, (r < w) & (q.y < 39) & ~((r < w-2.6) & (q.y > 36)), rk); q = v.reg((-7, 34, -5), (7, 40, 11)); v.put(q, (np.hypot(q.x, q.z-3) < 5) & (q.y < 38), col(v, LV2))
    for x, z, L in ((0, -5, 18), (5, -3, 12), (7, 4, 15), (3, 11, 13)): v.tube([(x*.8, 37, 3+(z-3)*.7), (x*1.1, 37-L*.5, 3+(z-3)*1.5), (x*1.5, 37-L, 3+(z-3)*1.9)], prof((0, 2), (1, 1.6)), col(v, LV))
    [v.box((x-1.6, 40+h, z-1.6), (x+1.6, 43+h, z+1.6), col(v, k)) for x, z, h, k in ((0, 3, 0, LV2),)]; v.tube([(0, 37, 3), (0, 44, 3)], 2, col(v, LV)); return done(v)
@c(Z8, 'Epic', 'Inferno Whale')
def inferno_whale():
    v = fish('InfernoWhale', .46, ('#4a1f2a', '#2a1018', '#ff7a1f', '*#ff6a1f'), L=84, H=20, W=18, pat='cracks', tail='round', dor='none', eye='fierce', iris='*#ffd23c', mouth='jaw', front=.45, fin=19, T=.25, amp=3.5, spd=.6, eyey=.05, seed=7); v.paint(lambda q: (q.y < -9) & (np.floor(q.x) % 4 == 0) & (q.z < 8), col(v, LV2)); fluke(v, '#2a1018', 1.2); flames(v, [(0, 17, -8, 14), (0, 18, 2, 20), (0, 16, 12, 15), (6, 16, -3, 11), (6, 15, 8, 11)]); return done(v)
@c(Z8, 'Legendary', 'Magma Leviathan')
def magma_leviathan():
    v = eel('MagmaLeviathan', .56, ('#4a2030', '#26101a', '#ff8a2f', '*#ff6a1f'), L=118, R=12, pat='line', eye='fierce', iris='*#ffd23c', wave=22, coil=22, seed=3, head=1.5, amp=4, spd=.5, teeth=4); ridge(v, (LV, LV2), 14, 12); y, z, h = v.hy, v.hz, v.hh; horn(v, y+h*.5, z+4, [(6, 5, 6), (9, 14, 14), (7, 21, 24)], 4, '#ffb04a', x=8, rings='#c2501f'); horn(v, y, z+8, [(8, 0, 8), (12, 3, 18)], 3, '#ffb04a', x=12, rings='#c2501f'); [v.fin([(h*.7, y-h*.5+i*7), (h*1.5, y-h*.8+i*8), (h*1.9, y-h*.3+i*9), (h*.8, y+i*7)], lambda q: pick(q.e < 1.6, col(v, LV2), v.C('#8a1f1a')), at=z+9, thick=1.4, plane='z') for i in range(3)]; e = v.P(1.0); flames(v, [(0, e[1], e[2]-2, 15), (0, e[1]-2, e[2]+3, 20)], part='Tail4'); v.tube([(4, y-h*.6, z-h*1.6), (9, y-h*1.1, z-h*1.7), (13, y-h*1.7, z-h*1.2)], 1.3, col(v, LV2), part='Jaw'); return done(v)
@c(Z8, 'Secret', 'Core Eater')
def core_eater():
    v = new('CoreEater', .6, (60, 60, 64)); rk = v.mixc(['#26121c', '#42202c', '#64323a'], .15, 4); L1, L2, W, K = col(v, LV), col(v, LV2), v.C('#fff0c8'), v.C('#160810'); v.joint('Jaw', (0, -6, 8), (1, 0, 0), 4, .4); v.joint('ArmL', (24, -8, -4), (0, 0, 1), 6, .5, mirror=True); v.joint('Tail1', (0, 4, 26), (0, 1, 0), 7, .5)
    sk = lambda q: pick(np.abs(noise(q.x, q.y, q.z, .13, 6)-.5) < .032, L1, rk(q)); v.ell((0, 4, 2), (27, 27, 28), sk, e=2.7); hz = 8; top = lambda q: 0-(hz-q.z)*.02; bot = lambda q: -5-(hz-q.z)*.42; v.cut(lambda q: (q.z < hz) & (q.y < top(q)+4) & (q.y > bot(q)) & (q.x < 60)); v.repart(lambda q: (q.z < hz-1) & (q.y < bot(q)+.5), 'Jaw'); v.box((-24, -8, 5), (24, 6, 12), v.C('#8a1220')); v.ell((0, -3, 0), (10, 9, 9), L2); v.ell((0, -3, 0), (12, 3, 11), L1); v.box((-3, -6, 3), (3, 2, 10), L1)
    for i in range(7): t = -.05+i*.26; x, z = 22*sin(t), 2-24*cos(t); (z < 6) and (v.tube([(x, 5, z), (x, -3, z)], prof((0, 3.6), (1, 1)), W), v.tube([(x*.94, bot(type('Q', (), dict(z=z)))-2, z*.96), (x*.94, bot(type('Q', (), dict(z=z)))+7, z*.96)], prof((0, 3.4), (1, 1)), W, part='Jaw'))
    v.stamp(EYES['fierce'], dict(k=K, i=L2, w=v.C(W_)), 20, 0, 'z', x=5, out=2); v.box((12, 17, -26), (20, 21, -17), L2) if False else None; v.fin([(3, 17), (20, 27), (20, 21), (3, 12)], v.C('#26121c'), at=-21, thick=3.4, plane='z')
    for x, z, h in ((0, -10, 17), (0, 4, 23), (0, 17, 16), (12, -2, 15), (13, 12, 13)): y = 4+27*max(0, 1-(x/27)**2.7-(abs(z)/28)**2.7)**.37; v.tube([(x, y-4, z), (x*1.2, y+h*.5, z+2), (x*1.35, y+h, z+5)], prof((0, 5), (1, 1)), lambda q: pick(q.u > .62, L2, q.u > .45, L1, rk(q)))
    v.tube([(23, -8, -2), (38, -12, -10), (40, -24, -24)], prof((0, 9), (1, 8)), sk, part='ArmL'); [v.tube([(35+i*5, -27, -28), (34+i*5.4, -33, -38)], prof((0, 3), (1, 1)), W, part='ArmL') for i in range(3)]; v.tube([(0, 4, 24), (0, 0, 40), (0, 8, 56)], prof((0, 13), (.5, 8), (1, 4)), sk, part='Tail1'); [v.tube([(0, 3+i*3, 34+i*8), (0, 15+i*3, 38+i*8)], prof((0, 3), (1, 1)), L2, part='Tail1') for i in range(3)]; return done(v)
# ================================================================ 9 SUNKEN ATLANTIS
MB, MB2, MB3, AU, AU2, TL = '#f4f0e4', '#d0cce0', '#a8a8c8', '#ffc400', '#d08a00', '*#2affe0'
def greek(v, z0, z1, y, a, b, x0=0): v.paint(lambda q: (q.z > z0) & (q.z < z1) & (np.abs(q.y-y) < 2) & (q.x > x0), col(v, a)); v.paint(lambda q: (q.z > z0) & (q.z < z1) & (q.x > x0) & (((np.floor(q.z) % 4 == 0) & (np.abs(q.y-y) < 2)) | ((np.floor(q.z/4) % 2 == 0) & (np.floor(q.y-y) == 0))), col(v, b))
def helmet(v, y, z, r, part=None, plume='#ff3b4e'): v.ell((0, y+r*.35, z+1), (r*1.12, r*.95, r*1.15), lambda q: pick(q.y < y-r*.05, 0, np.abs(q.y-y-r*.12) < 1, col(v, AU2), col(v, AU)), part=part); [v.box((-1.6, y+r*1.1, z-r+i*r*.36), (1.6, y+r*1.1+5+3*sin(i*.6), z-r+(i+1)*r*.36), col(v, plume if i % 2 else '#c2182e'), part=part) for i in range(6)]
@c(Z9, 'Common', 'Marble Fish')
def marble_fish():
    v = fish('MarbleFish', .23, (MB, MB2, '#ffffff', MB3), L=40, H=11, W=8, pat='marble', tail='fan', dor='sail', eye='glow', iris=TL, front=.4, fin=9, rim=AU, seed=3); v.paint(lambda q: (np.abs(q.z+3) < 1.4) | (np.abs(q.z-7) < 1.2), col(v, AU)); return done(v)
@c(Z9, 'Common', 'Coin Crab')
def coin_crab():
    v = crab('CoinCrab', .23, (AU, AU2, '#fff0a0', '#ffe566'), W=13, H=6, D=10, claw=8, iris='#19c8ff'); q = v.reg((-15, 13, -3), (15, 44, 9)); r = np.hypot(q.x, q.y-28); v.put(q, (r < 14.5) & (np.abs(q.z-4) < 3), pick(r > 12, v.C(AU2), (r > 10) & (r < 11), v.C('#ffe566'), v.C(AU))); cn = ['..kk..', '.kkkk.', 'k.kk.k', '..kk..', '..kk..', '.kkkk.', 'kk..kk']; v.stamp(['...k...', 'k..k..k', 'k..k..k', 'kk.k.kk', '.kkkkk.', '...k...', '...k...', '...k...', '...k...'], dict(k=v.C('#fff6c8')), 33, 0, 'z', x=-3, m=False, out=1); v.box((-6, 14, -1), (6, 18, 9), v.C(AU2)); return done(v)
@c(Z9, 'Common', 'Temple Eel')
def temple_eel():
    v = eel('TempleEel', .26, ('#2f8ac8', '#1a4f8a', '#f4f0e4', AU), L=78, R=6, pat='rings', iris=TL, seed=2, f=5); helmet(v, v.hy+1, v.hz, v.hh, plume='#19c8ff'); e = v.P(1.0); v.fin([(e[2]-3, e[1]), (e[2]+3, e[1]+7), (e[2]+10, e[1]), (e[2]+3, e[1]-6)], v.C(AU), thick=1.2, part='Tail4'); return done(v)
@c(Z9, 'Uncommon', 'Trident Fish')
def trident_fish():
    v = fish('TridentFish', .26, ('#19b8c8', '#0f5f9a', '#e8fff4', AU), L=48, H=10, W=8, pat='line', tail='moon', dor='spike', eye='angry', iris=TL, front=.3, fin=10, T=.8, rim=AU); z = v.z0; G = lambda q: pick(np.floor(q.z) % 5 == 0, v.C(AU2), v.C(AU)); v.tube([(0, 2, z+4), (0, 2, z-13)], 1.8, G); v.box((-8, .5, z-14), (8, 3.5, z-11), v.C(AU)); [v.tube([(x, 2, z-12), (x, 2, z-27+x*.6)], prof((0, 1.5), (.75, 1.5), (.8, 2.4), (1, .8)), G) for x in (0, 7)]; return done(v)
@c(Z9, 'Uncommon', 'Royal Seahorse')
def royal_seahorse():
    v = horse('RoyalSeahorse', .25, ('#8a4ae8', '#4f1fa8', '#e8d0ff', AU), H=50, R=7, crest=AU, iris=TL); crown(v, v.hy+5, -4, 5.4, AU, '*#19e0ff', 'Head'); v.box((-7, 8, -8), (7, 11, 8), v.C(AU), only=True); C1, C2 = v.C('#d8285a'), v.C('#ffffff'); v.fin([(2, 13), (11, 12), (13, -22), (6, -24), (3, -4)], lambda q: pick((q.q < -19) | (q.q > 10), C2, np.floor(q.q/5) % 3 == 0, v.C('#a8184a'), C1), at=9, thick=1.4, plane='z'); return done(v)
@c(Z9, 'Rare', 'Statue Shark')
def statue_shark():
    v = fish('StatueShark', .34, ('#c8c8dc', '#8f8fb0', '#f4f4ff', '#a8a8c4'), L=68, H=12, W=11, pat='marble', tail='shark', dor='shark', eye='glow', iris=TL, mouth='jaw', front=.28, fin=17, T=.75, amp=3.5, spd=.6, seed=6); v.paint(lambda q: (np.abs(noise(q.x, q.y, q.z, .14, 8)-.5) < .02), col(v, TL)); m = v.mixc(['#2f9a5a', '#4ac97a'], .4, 1); q = v.reg((-12, 3, -20), (12, 16, 20)); F = v.G[q.sl] > 0; s = np.zeros_like(F); s[:, 1:] |= F[:, :-1]; v.put(q, s & ~F & (noise(q.x, 0*q.y, q.z, .25, 5) > .6) & (q.y > 7), m); helmet(v, 7, v.z0+15, 9); return done(v)
@c(Z9, 'Rare', 'Golden Turtle')
def golden_turtle():
    v = turtle('GoldenTurtle', .32, ('#ffc400', '#c98a00', '#fff0a0', '#ffe566'), W=19, H=12, L=23, shell=('#ffb01f', '#ffd84a'), eye='glow', iris=TL, beak='#ffffff'); [v.box((x-1.6, y, z-1.6), (x+1.6, y+3.4, z+1.6), col(v, k)) for x, y, z, k in ((0, 12, 0, '*#ff3b6e'), (7, 10, -7, '*#19c8ff'), (7, 10, 7, '*#5fff6a'), (0, 11, -12, '*#c05cff'), (0, 11, 12, '*#ff8a1f'))]; crown(v, v.hh+2, v.hz, 4.5, '#ffe566', '*#ff3b6e', 'Head'); return done(v)
@c(Z9, 'Epic', 'Siren')
def siren():
    v = new('Siren', .36, (36, 56, 44)); S, H1, H2, T1, T2, G, K = v.C('#8fd8d0'), v.C('#ff5ca8'), v.C('#c22a8a'), v.C('#12a8b8'), v.C('#4aeed0'), v.C(AU), v.C(K_); P = curve([(0, 0, 0), (0, -10, 0), (0, -21, 5), (0, -28, 16), (0, -24, 28)]); v.joint('Tail1', P(.45), (1, 0, 0), 6, .8); v.joint('Tail2', P(.8), (1, 0, 0), 10, .8, -.7, 'Tail1'); v.joint('ArmL', (7, 11, 0), (0, 0, 1), 7, .7, mirror=True); v.joint('HairL', (8, 24, 5), (1, 0, 0), 6, .6, mirror=True)
    v.tube(P, prof((0, 7.4), (.3, 8.6), (.7, 5), (1, 2.4)), lambda q: pick((np.floor(q.u*22)+np.floor(q.a/28)) % 2 == 0, T1, T2), part=lambda u: np.where(u < .45, 'Body', np.where(u < .8, 'Tail1', 'Tail2'))); v.fin([(0, 25), (8, 28), (19, 40), (9, 39), (0, 34)], lambda q: pick(q.e < 1.6, G, np.floor(q.p/3) % 2 == 0, T1, T2), at=-24, thick=1.4, plane='y', part='Tail2'); v.box((-7, 0, -5), (7, 14, 5), v.C('#1f7ac8')); v.box((-7.5, -1, -5.5), (7.5, 2, 5.5), G); v.box((-7.5, 11, -5.5), (7.5, 14, 5.5), G); v.box((-2, 6, -7), (2, 10, -5), col(v, '*#ff3b6e'))
    v.box((-3, 13, -3), (3, 17, 3), S); v.box((-8, 16, -7), (8, 30, 7), S); v.stamp(EYES['glow'], dict(k=K, w=v.C(W_), i=col(v, TL)), 26, 0, 'z', x=2); v.box((-2, 18, -8), (2, 20, -7), v.C('#c2184a')); v.ell((0, 28, 1), (11, 7, 10), H1); v.box((-7, 25, -9), (7, 28, -6), H1); v.tube([(9, 26, 3), (13, 16, 6), (12, 4, 9), (15, -8, 11)], prof((0, 5), (.6, 4), (1, 1.4)), lambda q: pick(np.floor(q.a/45) % 2 == 0, H2, H1), part='HairL'); v.box((-9, 14, 5), (9, 30, 11), H2); crown(v, 34, 1, 6, AU, TL)
    v.tube([(7, 11, 0), (15, 7, -5), (15, 12, -13)], 2.6, S, part='ArmL'); v.box((12, 7, -11), (18, 10, -7), G, part='ArmL'); q = v.reg((-18, 9, -21), (18, 32, -14), False); a = np.abs(q.rx-15); v.put(q, (np.abs(q.z+16) < 1.6) & ((np.abs(a-5.5+np.abs(q.y-20)*.12) < 1.6) & (q.y > 13) | (np.abs(q.y-13) < 1.6) & (a < 6)) & (q.y < 28), G, part='ArmL'); v.put(q, (np.abs(q.z+16) < .8) & (a < 5) & (np.floor(q.rx-15) % 2 == 0) & (q.y > 13) & (q.y < 25), col(v, TL), part='ArmL'); v.box((10, 25, -17.5), (20, 27.4, -14.5), G, m=False, part='ArmL'); return done(v)
@c(Z9, 'Epic', 'Minotaur Crab')
def minotaur_crab():
    v = crab('MinotaurCrab', .4, ('#8a4a2a', '#54281a', '#e8b888', '#a8623a'), W=19, H=10, D=14, claw=12, eye='small', stalk=1, pat='patch'); B, D, N, G = v.C('#8a4a2a'), v.C('#54281a'), v.C('#e8b888'), v.C(AU); v.box((-14, 14, -7), (14, 27, 9), lambda q: pick((np.abs(q.y-20) < 1.6) | (np.abs(q.x-7) < 1.4), G, v.C('#c22a3a'))); v.ell((0, 32, -5), (10, 9, 9), v.mixc(['#54281a', '#8a4a2a'], .3, 2)); v.box((-6, 25, -19), (6, 32, -11), N); v.box((2, 28, -20), (5, 31, -18), v.C(K_)); q = v.reg((-5, 21, -23), (5, 29, -17)); r = np.hypot(q.x, q.y-25.5); v.put(q, (np.abs(r-3.4) < 1.1) & (np.abs(q.z+20) < 1.1), G); eyes(v, 'fierce', '*#ff3b4e', 36, 0, None, 'z', 2, 2)
    horn(v, 37, -4, [(11, 3, 0), (15, 13, -4)], 4, '#fff0d0', x=7, rings='#d8b078'); [v.box((-1.5, 38, -10+i*4), (1.5, 44-abs(i-2)*1.5, -6+i*4), v.C('#c22a3a')) for i in range(5)]; v.box((24, 5, -24), (27, 48, -21), v.C('#6a3a18'), part='ArmL', m=False); v.fin([(27, 46), (38, 49), (41, 40), (38, 31), (27, 34)], lambda q: pick(q.e < 2, v.C('#ffffff'), v.C('#a8b4d0')), at=-22, thick=1.4, plane='z', part='ArmL', m=False); v.fin([(24, 46), (13, 49), (10, 40), (13, 31), (24, 34)], lambda q: pick(q.e < 2, v.C('#ffffff'), v.C('#a8b4d0')), at=-22, thick=1.4, plane='z', part='ArmL', m=False); v.box((23.5, 33, -23.5), (27.5, 47, -20), G, part='ArmL', m=False); return done(v)
@c(Z9, 'Legendary', 'Temple Colossus')
def temple_colossus():
    v = new('TempleColossus', .56, (56, 66, 48)); m = v.mixc([MB2, MB, '#ffffff'], .14, 3); W, S, G, G2, N, K, B = v.C(MB), v.C(MB2), v.C(AU), v.C(AU2), col(v, TL), v.C('#2a2a4a'), v.C('#1f7ac8'); v.joint('ArmL', (23, 14, 0), (0, 0, 1), 5, .5, mirror=True); v.joint('LegL', (11, -18, 0), (1, 0, 0), 6, .5, mirror=True); v.joint('Head', (0, 22, -4), (0, 1, 0), 5, .5)
    v.box((-24, 8, -14), (24, 14, 14), m); v.box((-22, 14, -12), (22, 19, 12), G); v.box((-23, -20, -13), (23, -14, 13), m); v.box((-15, -14, -7), (15, 8, 10), K); v.box((-6, -10, -10), (6, 4, -4), N)
    for x in (4 if False else 9, 19): v.tube([(x, -14, -9), (x, 8, -9)], 3.8, lambda q: pick(np.floor(q.a/30) % 2 == 0, S, W), up=(0, 0, 1)); v.box((x-4.6, 5, -14), (x+4.6, 8, -4), G); v.box((x-4.6, -14, -14), (x+4.6, -12, -4), G); v.tube([(x, -14, 9), (x, 8, 9)], 3.8, W, up=(0, 0, 1))
    v.box((-10, 19, -11), (10, 39, 9), m, part='Head'); v.fin([(0, 54), (15, 41), (15, 38), (0, 38)], lambda q: pick(q.e < 2, G, B), at=-2, thick=10.5, plane='z', part='Head'); v.box((-15, 36, -13), (15, 39, 10), G, part='Head'); v.box((2.4, 28, -13), (8.4, 34, -9), K, part='Head'); v.box((3.4, 29, -14), (7.6, 33, -10), N, part='Head'); v.box((-1.6, 24, -14), (1.6, 32, -10), W, part='Head'); [v.box((x, 14-abs(x)*.5, -13), (x+2.4, 24, -9), v.C(MB3 if x % 4 else MB2), part='Head') for x in (0, 2.4, 4.8, 7.2)]
    v.ell((30, 16, 0), (9, 9, 10), lambda q: pick(q.y > 21, G, m(q)), e=3, part='ArmL'); v.tube([(32, 12, 0), (36, -4, -3), (36, -18, -10)], prof((0, 6), (1, 7)), lambda q: pick(np.abs(q.u-.6) < .06, G, m(q)), e=3, part='ArmL'); v.box((29, -28, -20), (43, -17, -6), m, part='ArmL'); v.tube([(36, -34, -13), (36, 56, -13)], 1.8, G, part='ArmL', m=False); v.box((27, 46, -15), (45, 49, -11), G, part='ArmL', m=False); [v.tube([(x, 47, -13), (x, 63-abs(x-36)*.3, -13)], prof((0, 1.7), (.7, 1.7), (.78, 2.8), (1, .9)), G if x == 36 else N, part='ArmL', m=False) for x in (28, 36, 44)]; q = v.reg((-48, -30, -26), (-26, -2, -18), False); r = np.hypot(q.rx+37, q.y+16); v.put(q, (r < 13) & (np.abs(q.z+21.5) < 2), pick(r > 11, G, r < 4, N, (np.floor(np.arctan2(q.y+16, q.rx+37)*4) % 2 == 0) & (r < 8), G2, B), part='ArmR')
    v.box((6, -34, -7), (17, -18, 7), m, part='LegL'); v.box((4, -40, -13), (19, -33, 9), G, part='LegL'); v.box((5, -26, -8.5), (18, -23, 8), G, part='LegL'); return done(v)
@c(Z9, 'Secret', 'The Drowned God')
def drowned_god():
    v = octo('TheDrownedGod', .6, ('#1f8a8a', '#0f4a66', '#a8f0d8', '#2ac8a8'), R=19, H=24, A=50, eye='fierce', iris=TL, arms=4, pat='patch', seed=6, sucker=AU, lean=3); G, W, N = v.C(AU), v.C('#e8fff8'), col(v, TL); y = 14; v.joint('GodL', (18, 20, 0), (0, 0, 1), 5, .5, mirror=True)
    for i, x in enumerate((0, 3.4, 6.8, 10.2, 13.6)): L = 26-i*3.6; v.tube([(x, y+1, -17+i*.9), (x*1.15, y-L*.4, -22+i), (x*1.05+(i % 2)*2, y-L, -20+i)], prof((0, 2.8), (1, 1)), W if i % 2 else v.C('#a8e8d8')); v.box((x*1.05-1.5+(i % 2)*2, y-L*.6, -23+i), (x*1.05+1.5+(i % 2)*2, y-L*.6+2, -19+i), G)
    t = v.top-7; crown(v, t, 2, 14, AU, '*#ff3b6e'); [v.tube([(x, t+3, z), (x*1.15, t+16-abs(z)*.2, z)], prof((0, 2.4), (.7, 2), (.78, 3), (1, 1)), lambda q: pick(q.u > .76, N, G)) for x, z in ((0, -11), (11, -4), (8, 9))]
    sk = v.mixc(['#0f4a66', '#1f8a8a', '#2ac8a8'], .2, 3); v.ell((21, 19, 0), (9, 9, 9), sk, part='GodL'); v.ell((22, 25, 0), (9, 5, 9.4), G, part='GodL'); v.tube([(24, 18, 0), (37, 16, -7), (39, 24, -20)], prof((0, 7), (1, 6)), lambda q: pick(np.abs(q.u-.55) < .08, G, sk(q)), part='GodL'); v.ell((39, 26, -22), (6.4, 6.4, 6.4), sk, part='GodL'); v.tube([(39, -18, -23), (39, 58, -23)], 1.9, G, part='GodL', m=False); v.box((28, 48, -25), (50, 51.4, -21), G, part='GodL', m=False); [v.tube([(x, 49, -23), (x, 68-abs(x-39)*.35, -23)], prof((0, 1.8), (.7, 1.8), (.78, 3.2), (1, 1)), N, part='GodL', m=False) for x in (29, 39, 49)]
    v.ell((-39, 36, -22), (6.4, 6.4, 6.4), N, part='GodR', m=False); q = v.reg((-50, 34, -34), (-28, 39, -11), False); r = np.hypot(q.rx+39, q.z+22); v.put(q, (np.abs(r-9) < 1.3) & (np.abs(q.y-36) < 1.2), G, part='GodR'); v.tube([(-39, 36, -22), (-30, 36, -22)], 1.3, G, part='GodR', m=False); v.tube([(-39, 30, -22), (-39, 34, -22)], 2, G, part='GodR', m=False); return done(v)
# ================================================================ 10 SPACE TIDE
SP, SP2 = '#3a1f8a', '#1a0f4a'
def stars(v, th=.985, seed=2, k='*#ffffff'): v.paint(lambda q: (h2(np.floor(q.x)+np.floor(q.y)*37, np.floor(q.z), seed) > th), col(v, k))
@c(Z10, 'Common', 'Star Fry')
def star_fry():
    v = new('StarFry', .2, (22, 26, 34)); Y, O, N, T = v.C('#ffd21f'), v.C('#ff9a1f'), col(v, '*#fff07a'), v.C('#fff6c0'); swim(v, [4, 14], 9, 1.4); v.joint('FinL', (5, -3, 2), (0, .3, 1), 15, 1.5, mirror=True); pts = [((17 if i % 2 == 0 else 8.6)*cos(math.radians(90+36*i)), (17 if i % 2 == 0 else 8.6)*sin(math.radians(90+36*i))) for i in range(10)]
    v.fin([(p*.8, q*.8) for p, q in pts], O, at=-5, thick=4, plane='z'); v.fin(pts, lambda q: pick(q.e < 1.7, T, Y), at=-5, thick=2.4, plane='z'); v.tube([(0, 0, -4), (0, 0, 8), (0, 0, 18)], prof((0, 7), (.5, 5), (1, 2)), lambda q: pick(np.floor(q.z/3) % 2 == 0, O, Y))
    v.fin([(16, -1), (16, 1), (22, 9), (25, 3), (32, 0), (25, -3), (22, -9)], lambda q: pick(q.e < 1.7, N, Y), thick=1.2); v.fin([(4, 1), (12, 4), (14, 9), (4, 8)], T, at=-3, plane='y', thick=1, part='FinL'); eyes(v, 'round', '#4a86ff', 1, 0, None, 'z', 1, 2); v.box((-2, -5, -10), (2, -3.8, -6), v.C(K_)); v.box((5, -4, -9), (8, -2, -7), v.C('#ff8a6a')); return done(v)
@c(Z10, 'Common', 'Moon Crab')
def moon_crab():
    v = crab('MoonCrab', .23, ('#c8cce0', '#8a90b0', '#ffffff', '#a0a6c4'), W=13, H=7, D=10, claw=8, iris='*#7af4ff', seed=5); q = v.reg((-14, 12, -10), (14, 40, 18)); r = np.sqrt(q.x**2+(q.y-26)**2+(q.z-4)**2); cr = 0*r > 1
    for a, b, s in ((.3, .5, 5), (1.4, .1, 4), (-.5, .9, 4), (.9, -.5, 3.4), (-1.3, .3, 4)): p = np.array([13*cos(a)*cos(b), 26+13*sin(b), 4-13*sin(a)*cos(b)]); cr |= np.sqrt((q.x-abs(p[0]))**2+(q.y-p[1])**2+(q.z-p[2])**2) < s
    v.put(q, r < 13, pick(cr, v.C('#9a9fbe'), v.C('#eef0fa'))); v.cut(lambda c_: (np.sqrt(c_.x**2+(c_.y-26)**2+(c_.z-4)**2) > 12) & (c_.y > 20) & (h2(np.floor(c_.x/3), np.floor(c_.y/3), 3) > .8)); return done(v)
@c(Z10, 'Common', 'Comet Eel')
def comet_eel():
    v = eel('CometEel', .26, ('#4a5af0', '#2a2a9a', '#c8e8ff', '*#7af4ff'), L=76, R=6, pat='line', iris='*#ffffff', seed=2, crest=('#7af4ff', '#4a5af0')); e = v.P(1.0); [v.tube([(x, e[1]+y, e[2]-3), (x*1.6, e[1]+y*2, e[2]+8), (x*1.2, e[1]+y*3, e[2]+16-abs(y))], prof((0, 2.4), (1, .8)), col(v, '*#7af4ff' if i % 2 else '*#ffd23c'), part='Tail4') for i, (x, y) in enumerate(((0, 0), (0, 3), (3, 1), (0, -3), (3, -2)))]; return done(v)
@c(Z10, 'Uncommon', 'UFO Jelly')
def ufo_jelly():
    v = jelly('UFOJelly', .27, ('#8f9ac0', '#5a6490', '#5fff8a', '*#5fff8a'), R=11, H=12, arms=5, A=30, frill=False, pat='none', eye='wide'); q = v.reg((-24, 12, -24), (24, 24, 24)); r = np.hypot(q.x, q.z); v.put(q, (r < 22-np.abs(q.y-18)*2.6) & (np.abs(q.y-18) < 5) & ((r > 8) | (q.y < 20)), pick((np.abs(q.y-18) < 1.1) & (np.floor(np.arctan2(q.z, q.x)*4.8) % 2 == 0), col(v, '*#ffd23c'), q.y > 18, v.C('#c8d2ea'), v.C('#7a86ac'))); v.paint(lambda q: (q.y > 24) & (np.hypot(q.x, q.z) < 11), v.C('#8aeeff')); eyes(v, 'wide', '#4a86ff', 27, 0, None, 'z', 2, 2); v.tube([(0, 31, 0), (0, 39, 0)], 1.1, v.C('#c8d2ea')); v.ell((0, 40, 0), 2.4, col(v, '*#ff3b6e')); return done(v)
@c(Z10, 'Uncommon', 'Astro Seal')
def astro_seal():
    v = beast('AstroSeal', .27, ('#f0f4ff', '#b0bcd8', '#ffffff', '#ff8a1f'), L=48, R=12, snout=(4, 4, 4), headr=.72, eye='round', whisk=True); y, z, r = v.hy, v.hz, v.hr; v.paint(lambda q: (np.abs(q.z-6) < 1.6) | (np.abs(q.z+12) < 1.4), v.C('#ff8a1f')); v.ell((0, y, z), (r, r*.92, r*1.05), lambda q: pick(q.y < y-r*.35, v.C('#ffffff'), v.C('#8a9ac0')), e=2.6, part='Head', only=True); q = v.reg((-14, y-12, z-16), (14, y+14, z+12)); d = np.maximum(q.x/12.5, np.maximum(np.abs(q.y-y-1)/11.5, np.abs(q.z-z+1)/12)); e = (q.x > 10.8).astype(int)+(np.abs(q.y-y-1) > 9.8)+(np.abs(q.z-z+1) > 10.3); v.put(q, (d < 1) & (e >= 2), v.C('#c8d2ea'), part='Head'); v.box((-12.5, y-10.4, z-13), (12.5, y-8, z+11), v.C('#c8d2ea'), part='Head'); v.box((-8, 9, -4), (8, 18, 9), v.C('#c8d2ea')); v.box((3, 11, 8), (7, 16, 13), v.C('#7a86ac')); v.box((3.6, 12, 12), (6.4, 15, 17), col(v, '*#ffb01f')); v.box((-5, 17.5, -1), (5, 19, 5), col(v, '*#19c8ff')); return done(v)
@c(Z10, 'Rare', 'Nebula Ray')
def nebula_ray(): v = ray('NebulaRay', .34, ('#5a2fd8', '#2a1470', '#ff8ae0', '*#ff5cf0'), S=36, L=38, pat='none', tail=30, tip='*#7af4ff', curl=.2, eye='tiny', horns=True); nb = v.mixc(['#2a1470', '#5a2fd8', '#c23bd8', '#ff7ac8'], .1, 5, [.3, .55, .75]); v.paint(lambda q: (q.y > -1) & (q.z < 13) & (q.x < 31) & (noise(q.x, q.y, q.z, .1, 2) > .3), nb); stars(v, .972); return done(v)
@c(Z10, 'Rare', 'Meteor Shark')
def meteor_shark():
    v = fish('MeteorShark', .35, ('#6a5a7a', '#3f3250', '#c8b8d8', '#8a7a9a'), L=66, H=13, W=12, pat='patch', tail='flame', dor='none', eye='fierce', iris='*#ff8a1f', mouth='jaw', front=.35, fin=16, T=1.1, seed=4, fins=('*#ff6a1f', '#ff3b1f', '#ffd23c', '*#ffd23c')); rk = v.mixc(['#3f3250', '#6a5a7a', '#8a7a9a'], .3, 2); [v.ell((x, y, z), (r, r*.8, r), rk, e=4) for x, y, z, r in ((0, 12, -10, 6), (5, 11, 0, 6), (0, 12, 8, 7), (9, 4, 4, 5))]; v.paint(lambda q: (np.abs(noise(q.x, q.y, q.z, .16, 7)-.5) < .03) & (q.z > -24), col(v, '*#ff6a1f')); flames(v, [(0, 16, 6, 12), (0, 12, 15, 12), (5, 12, 10, 9)]); return done(v)
@c(Z10, 'Epic', 'Saturn Whale')
def saturn_whale():
    v = fish('SaturnWhale', .48, ('#e8b86a', '#b87a3a', '#fff0c8', '#ffd89a'), L=80, H=20, W=19, pat='none', tail='round', dor='none', eye='glow', iris='*#c05cff', mouth='jaw', front=.55, fin=0, T=.25, amp=3, spd=.5, eyey=.05); bd = [v.C(k) for k in ('#e8b86a', '#ffd89a', '#c98a4a', '#fff0c8', '#d89a5a')]; v.paint(lambda q: (q.z > v.z0+20) & (q.y > -12), lambda q: np.array(bd)[(np.floor((q.y+40+1.5*sin(q.z*.12))/4).astype(int)) % 5]); fluke(v, '#b87a3a', 1.1); q = v.reg((-40, -40, -14), (40, 40, 28)); r = np.hypot(q.x, q.y); pl = 7+q.y*.3; v.put(q, (r > 24) & (r < 37) & (np.abs(q.z-pl) < 1.5), pick(r < 28, v.C('#c05cff'), (r > 31) & (r < 32.6), 0, r > 36, col(v, '*#e0a8ff'), np.floor(r) % 3 == 0, v.C('#ffe8b0'), v.C('#ffc06a')), under=True); v.tube([(12, 0, 7), (27, 0, 7)], 1.8, v.C('#c98a4a')); [v.ell((x, y, z), s, v.C(k), m=False) for x, y, z, s, k in ((34, 7, 7, 4, '#8aeeff'), (-32, -14, 3, 3.4, '#ff8ac8'))]; return done(v)
@c(Z10, 'Epic', 'Black Hole Angler')
def black_hole_angler():
    v = fish('BlackHoleAngler', .42, ('#241a4a', '#120a2a', '#4a3a8a', '*#c05cff'), L=56, H=20, W=17, pat='cracks', tail='fan', dor='spike', eye='fierce', iris='*#ff8a1f', mouth='jaw', front=.6, fin=12, T=.8, amp=5, spd=.7, eyey=.4, seed=4, rim='*#c05cff'); z = v.z0; v.tube([(0, 17, z+16), (0, 33, z+12), (0, 38, z-3), (0, 31, z-13)], prof((0, 2.4), (1, 1.4)), v.C('#4a3a8a')); q = v.reg((-15, 10, z-30), (15, 40, z+2)); d = np.sqrt(q.x**2+(q.y-25)**2+(q.z-z+14)**2); rr = np.hypot(q.x, (q.z-z+14)); v.put(q, d < 6.4, v.C('#07040f')); v.put(q, (rr > 7) & (rr < 13) & (np.abs(q.y-25-q.x*0-(q.z-z+14)*.25) < 1.1), pick(rr < 9, col(v, '*#fff0c8'), rr < 11, col(v, '*#ff9a1f'), col(v, '*#ff3b8e')), under=True); v.box((-9, 24, z-15), (9, 26, z-13), col(v, '*#fff0c8'), only=False); v.ell((0, 25, z-14), 6.4, v.C('#07040f')); stars(v, .985); return done(v)
@c(Z10, 'Legendary', 'Galaxy Kraken')
def galaxy_kraken():
    v = octo('GalaxyKraken', .56, ('#4a2ac8', '#1f1266', '#ff7ad8', '*#7af4ff'), R=18, H=25, A=50, eye='fierce', iris='*#ffffff', arms=5, pat='none', sucker='*#ff5cf0', lean=6); nb = v.mixc(['#1a0f4a', '#3a22a8', '#7a3bd8', '#e05cc8'], .11, 4, [.33, .6, .82]); v.paint(lambda q: (q.y > 10) & (np.hypot(q.x, q.z) < 24), nb); stars(v, .975, 5); eyes(v, 'fierce', '*#fff07a', 24, 0, None, 'z', 3, 2); v.box((-4, 15, -21), (4, 17, -15), v.C('#0a0626')); t = v.top; q = v.reg((-34, t-26, -28), (34, t-6, 40)); r = np.hypot(q.x, q.z-6); th = np.arctan2(q.z-6, q.rx); arm = np.abs(((th*1.0+np.log(np.maximum(r, 1))*2.4)/pi) % 1-.5) < .27; v.put(q, (r > 17) & (r < 33) & (np.abs(q.y-(t-16)-(q.z-6)*.2) < 1.3) & (arm | (r < 21)), pick(r < 21, col(v, '*#fff0c8'), r < 27, col(v, '*#ff7ad8'), col(v, '*#7ab8ff')), under=True); [v.tube([(x, t-3, z), (x*1.1, t+7, z)], prof((0, 2), (1, .8)), col(v, '*#ffd23c')) for x, z in ((0, 0), (7, 5), (6, 13))]; crown(v, t-4, 7, 9, '#ffd23c', '*#ff3b6e'); return done(v)
@c(Z10, 'Secret', 'Planet Eater')
def planet_eater():
    v = new('PlanetEater', .66, (60, 56, 74)); sk = v.mixc(['#120a33', '#2a1770', '#4a2ab0', '#8a3bd0'], .12, 5, [.34, .64, .87]); N, G, W, K, M = col(v, '*#ff5cf0'), col(v, '*#7af4ff'), v.C('#f4f0ff'), v.C('#07040f'), v.C('#c2185a'); swim(v, [22, 40], 4, .4); v.joint('Jaw', (0, -6, 2), (1, 0, 0), 4, .4); v.joint('FinL', (22, -6, 10), (0, .3, 1), 6, .5, mirror=True)
    v.tube([(0, 3, -44), (0, 3, -24), (0, 2, 4), (0, 2, 30), (0, 5, 56)], lambda u: (prof((0, 17), (.25, 26), (.5, 26), (.75, 13), (1, 4))(u), prof((0, 14), (.25, 24), (.5, 26), (.75, 14), (1, 5))(u)), lambda q: pick((q.a < -50) | (q.a > 230), v.C('#6a4ae0'), sk(q)), e=2.5); hz = 2; top = lambda z: 5+(hz-z)*.06; bot = lambda z: -4-(hz-z)*.2; v.cut(lambda q: (q.z < hz) & (q.y < top(q.z)) & (q.y > bot(q.z))); v.repart(lambda q: (q.z < hz-1) & (q.y < bot(q.z)+.5), 'Jaw'); v.box((-22, -8, -1), (22, 8, 6), M)
    c_ = v.reg((-28, -34, -52), (28, 12, 2)); F = v.G[c_.sl]; e = (F == 0) & (c_.z < hz) & (c_.y < top(c_.z)) & (c_.y > bot(c_.z)) & (c_.x < 24); nr = np.roll(e, 1, 1) | np.roll(e, -1, 1); v.put(c_, nr & (F > 0), M, only=True)
    for i in range(6):
        z = -6-i*7.4
        for x in (max(4, (23.5, 24, 24, 22, 18, 12)[i]),): v.tube([(x, top(z)+2, z), (x, top(z)-8-(i % 2)*3, z)], prof((0, 3.4), (1, 1)), W); v.tube([(x*.95, bot(z)-3, z-2), (x*.95, bot(z)+6+(i % 2)*2, z-2)], prof((0, 3.2), (1, 1)), W, part='Jaw')
    [v.tube([(x, 7, -47), (x, -4, -48)], prof((0, 3), (1, 1)), W) for x in (4,)]
    v.ell((0, -4, -26), (11, 10, 11), lambda q: pick(noise(q.rx, q.y, q.z, .16, 3) > .54, v.C('#4ac94a'), noise(q.rx, q.y, q.z, .3, 8) > .74, v.C('#ffffff'), v.C('#1f8af0')), m=False); v.tube([(0, -8, -4), (0, -7, -14), (0, -8, -20)], 4.4, M)
    v.stamp(['kkkk........', 'kkkkkkk.....', 'kiiiikkkkk..', 'kiiiiiiikkkk', '.kiiiwwiiikk', '..kiiwwiiiik', '...kkiiiiik.', '.....kkkkk..'], dict(k=K, i=G, w=W), 19, -34, out=2); v.stamp(EYES['glow'], dict(k=K, i=N, w=W), 17, -18); stars(v, .984, 3)
    for z, h in ((-26, 14), (-12, 20), (2, 26), (17, 20), (31, 13)): y = 24-abs(z+4)*.22; v.fin([(z-6, y-3), (z+2, y+h), (z+7, y+h), (z+7, y-4)], lambda q: pick(q.e < 2, G, np.floor(q.q/5) % 2 == 0, N, v.C('#4a2ab0')), thick=2)
    v.fin([(20, 2), (40, 12), (54, 32), (34, 27), (20, 20)], lambda q: pick(q.e < 2, G, (np.floor(q.p/6) % 2 == 0), v.C('#4a2ab0'), v.C('#2a1770')), at=-6, slope=(-.25, 0), thick=2.2, plane='y', part='FinL'); v.fin([(52, 1), (52, 9), (60, 28), (71, 36), (65, 8), (71, -22), (60, -16)], lambda q: pick(q.e < 2.2, N, v.C('#4a2ab0')), thick=2, part='Tail2')
    q = v.reg((-46, -46, -4), (46, 46, 44)); r = np.hypot(q.x, q.y-2); v.put(q, (r > 28) & (r < 37) & (np.abs(q.z-20-(q.y-2)*.32) < 1.5) & (h2(np.floor(np.arctan2(q.y-2, q.x)*9), np.floor(r/3), 4) > .3), pick(np.floor(r) % 3 == 0, G, v.C('#8a7ac8')), under=True); v.tube([(16, 2, 20), (31, 2, 20)], 1.8, v.C('#4a2ab0')); return done(v)
