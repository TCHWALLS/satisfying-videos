"""The other nine creatures of zones 1 to 5. Built from kit.py bodies, then dressed by hand."""
from kit import *
ALL = []
def c(zone, rarity, name):
    def add(fn): ALL.append((zone, rarity, name, fn)); return fn
    return add
Z1, Z2, Z3, Z4, Z5 = 'Shallows', 'Coral Reef', 'Kelp Forest', 'Deep Blue', 'Shipwreck Graveyard'
# ================================================================ 1 SHALLOWS
@c(Z1, 'Common', 'Sardine')
def sardine():
    v = fish('Sardine', .17, ('#5fc8f5', '#1f6fd8', '#f2fbff', '#ffd21f'), L=42, H=6, W=4.5, pat='line', tail='fork', dor='low', eye='round', front=.12, fin=6)
    v.paint(lambda q: (np.abs(q.y-3) < .9) & (np.floor(q.z) % 5 == 0) & (q.z > -8), v.C('#0f3f9e')); return done(v)
@c(Z1, 'Common', 'Hermit Crab')
def hermit_crab():
    v = crab('HermitCrab', .2, ('#ff7a3d', '#d94a1c', '#ffd9a8', '#ffb35c'), W=10, H=6, D=9, claw=8, legs=3, stalk=5, big=True); a, b, k = v.C('#ff8ac8'), v.C('#fff0d8'), v.C('#c23b8a')
    for i, (y, z, r) in enumerate(((17, 6, 11), (25, 11, 8), (31, 14, 5.4), (36, 15, 3.4), (39, 15, 2))): v.ell((0, y, z), (r, r*.72, r), lambda q, i=i: pick(np.floor((np.arctan2(q.z-z, q.x)+q.y*.35)*2.2) % 3 == 0, k, i % 2, b, a), e=2.5)
    v.ell((0, 14, -3), (6, 4, 3), k); return done(v)
@c(Z1, 'Uncommon', 'Pufferfish')
def pufferfish():
    v = fish('Pufferfish', .22, ('#ffd23c', '#e08a1f', '#fff8e0', '#a85a14'), L=30, H=14, W=14, pat='spots', tail='round', dor='low', eye='big', iris='#19c8ff', front=.72, fin=8, amp=8, T=1.1)
    sp = v.C('#fff0c0')
    for a in range(5):
        for b in range(-2, 3):
            t = a*pi/4-pi/2; ph = b*.52; d = (cos(t)*cos(ph), sin(t)*cos(ph), sin(ph))
            if d[2] < -.7 or d[0] < -.01: continue
            p = np.array([13*d[0], 13*d[1], -1+13*d[2]]); v.tube([p*.85, p*1.12, p*1.36], prof((0, 1.7), (1, .7)), sp)
    v.box((-4, -5, v.z0-2), (4, 0, v.z0+4), v.C('#ff8a6a')); v.box((-2, -3, v.z0-3), (2, -1.2, v.z0), v.C(K_)); return done(v)
@c(Z1, 'Uncommon', 'Seagull')
def seagull():
    v = new('Seagull', .2); W, G, D, O, P = v.C('#ffffff'), v.C('#aebbd0'), v.C('#2a2f45'), v.C('#ff9a1f'), v.C('#e8eef8'); v.joint('WingL', (6, 4, 0), (0, 0, 1), 20, 1.4, mirror=True); v.joint('Head', (0, 6, -10), (1, 0, 0), 6, .9); v.joint('LegL', (3, -7, 2), (1, 0, 0), 12, .9, mirror=True)
    v.tube([(0, 3, -11), (0, 0, 0), (0, 2, 14)], prof((0, 5.5), (.4, 8.4), (1, 3)), lambda q: pick(q.y > 5, G, W)); v.fin([(0, 12), (5, 15), (7, 23), (0, 24)], lambda q: pick(q.q > 20, D, W), at=2, thick=1.2, plane='y')
    v.ell((0, 11, -13), (6, 6, 6.6), W, part='Head'); v.tube([(0, 6, -10), (0, 10, -12)], 4.4, W, part='Head'); v.tube([(0, 10, -18), (0, 9.4, -25)], prof((0, 2.6), (1, 1.6)), lambda q: pick(q.z < -23, v.C('#ff3b3b'), O), part='Head'); v.box((-1.6, 6.5, -26), (1.6, 9, -23.4), v.C('#ff3b3b'), part='Head'); eyes(v, 'angry', '#ffe11a', 13, -17, 'Head')
    v.fin([(5, -7), (16, -10), (30, -4), (34, 2), (22, 3), (14, 7), (5, 7)], lambda q: pick(q.p > 26, D, q.q > 2, P, G), at=4, slope=(.12, 0), thick=1.4, plane='y', part='WingL')
    v.box((2, -14, 1), (4, -5, 3), O, part='LegL'); v.box((1, -15, -4), (6, -13.2, 3), O, part='LegL'); return done(v)
@c(Z1, 'Rare', 'Stingray')
def stingray():
    v = ray('Stingray', .24, ('#c98f4a', '#8f5a24', '#fff2d8', '#2fc8ff'), S=25, L=34, pat='spots', tail=30, tip='#ffffff'); v.fin([(6, 4), (9, 12), (12, 4)], v.C('#8f5a24'), thick=1); return done(v)
@c(Z1, 'Rare', 'Sea Turtle')
def sea_turtle():
    v = turtle('SeaTurtle', .24, ('#4ec95a', '#1f7a3a', '#fff0b8', '#b8f05c'), shell=('#a8682e', '#e09a4a'), W=17, H=10, L=20); b = v.C('#ff7ab0'); [v.box((x-1, 8, z-1), (x+1, 14-abs(z)*.2, z+1), b if x else v.C('#ffd21f')) for x, z in ((5, 4), (9, -4), (0, -8))]; return done(v)
@c(Z1, 'Epic', 'Barracuda')
def barracuda():
    v = fish('Barracuda', .26, ('#8fd0dc', '#2f6f8f', '#ffffff', '#1f4f7a'), L=74, H=8, W=6, pat='bars', f=5, tail='fork', dor='shark', eye='fierce', iris='*#ffe11a', mouth='jaw', front=.1, fin=8, T=.62, eyey=.45, spd=1.4, amp=7); return done(v)
@c(Z1, 'Epic', 'Sand Shark')
def sand_shark():
    v = fish('SandShark', .3, ('#e0b45c', '#b07a2c', '#fff4d8', '#c9963f'), L=62, H=12, W=11, pat='spots', tail='shark', dor='shark', eye='fierce', iris='#ff5a1f', mouth='jaw', front=.3, fin=17, T=.75, amp=5, spd=.9); s = v.C('#ffe19a')
    c_ = v.reg((-12, 2, -30), (12, 16, 20)); F = v.G[c_.sl] > 0; sh = np.zeros_like(F); sh[:, 1:] |= F[:, :-1]; v.put(c_, sh & ~F & (noise(c_.rx, 0*c_.y, c_.z, .24, 4) > .56) & (c_.y > 6) & (c_.x < 9), s)
    v.box((-1, 20, 4), (1, 26, 6), v.C('#ffffff')); v.box((0, 24, 4), (7, 30, 5.5), v.C('#ff3b3b'), m=False); return done(v)
@c(Z1, 'Secret', 'Sandcastle King')
def sandcastle_king():
    v = new('SandcastleKing', .42, (44, 60, 40)); sd = v.mixc(['#ffcf6a', '#ffb84a', '#f29a2a'], .16, 2); S, D, K, G, R, B = v.C('#ffe19a'), v.C('#c9782a'), v.C('#3a1c0a'), v.C('#ffc400'), v.C('#ff3b4e'), v.C('#19c8ff', True)
    v.joint('ArmL', (17, 8, 0), (0, 0, 1), 6, .6, mirror=True); v.joint('Jaw', (0, -4, -10), (1, 0, 0), 4, .6)
    v.box((-20, -30, -14), (20, -16, 16), sd); v.box((-17, -16, -12), (17, 12, 14), sd); v.box((-14, 12, -10), (14, 18, 12), sd)
    for x, z, h in ((17, -11, 24), (17, 12, 20)):
        v.tube([(x, -30, z), (x, h, z)], 6, sd, up=(0, 0, 1)); q = v.reg((x-8, h, z-8), (x+8, h+7, z+8)); r = np.maximum(np.abs(q.x-x), np.abs(q.z-z)); v.put(q, (r < 7) & (q.y > h) & (q.y < h+3), S); v.put(q, (r < 7) & (r > 5) & (q.y > h) & (q.y < h+6) & ((np.floor(q.x-x+20) % 5 < 3) & (np.floor(q.z-z+20) % 5 < 3)), S)
        v.box((x-1, h, z-1), (x+1, h+16, z+1), D); v.box((x+1, h+10, z-1), (x+9, h+16, z), R)
    for i in range(-12, 13, 6): v.box((i-2, 18, -10), (i+2, 22, -6), S, m=False)
    v.tube([(0, 14, 2), (0, 30, 2)], 9, sd, up=(0, 0, 1)); crown(v, 31, 2, 10, '#ffc400', '*#ff3b6e'); v.box((-9, 28, -7), (9, 31, 11), S)
    v.paint(lambda q: (np.floor(q.y+60) % 7 == 0) & (q.y < 18) | (np.floor(q.x+(np.floor((q.y+60)/7) % 2)*4) % 9 == 0) & (np.floor(q.y+60) % 7 > 0) & (q.y < 18) & (q.z < 14) & (noise(q.x, q.y, q.z, .2, 3) > .55), D)
    v.cut(lambda q: (q.z < -6) & (q.x < 11) & (q.y < -4) & (q.y > -15)); v.box((-12, -22, -17), (12, -13, -9), sd, part='Jaw'); v.box((-11, -15, -13), (11, -4, -4), K); [v.box((x, -8, -14), (x+3, -4, -11), v.C(W_)) for x in (1, 5, 9)]; [v.box((x, -13, -17), (x+3, -9, -14), v.C(W_), part='Jaw') for x in (3, 7.5)]
    v.box((4, 1, -15), (13, 9, -11), K); v.box((6, 2, -16), (11, 7, -13), B); v.fin([(2, 7), (15, 13), (15, 10), (2, 5)], S, at=-14, thick=2, plane='z')
    v.ell((23, 8, 0), (7, 7, 7), sd, part='ArmL'); v.tube([(24, 6, 0), (31, -4, -4), (31, -14, -12)], prof((0, 5.6), (1, 6.4)), sd, part='ArmL'); [v.box((26+i*4, -17, -22), (29+i*4, -11, -14), S, part='ArmL') for i in range(3)]
    v.box((30, -13, -20), (32, 14, -18), D, part='ArmL'); v.box((26, 14, -21), (36, 27, -17), v.C('#ff5a3c'), part='ArmL'); v.box((28, 27, -20), (34, 30, -18), v.C('#ff5a3c'), part='ArmL'); [v.ell((x, -26, -15), (3, 3, 2), v.C(k)) for x, k in ((5, '#ff8ac8'), (13, '#ffffff'))]; return done(v)
# ================================================================ 2 CORAL REEF
@c(Z2, 'Common', 'Seahorse')
def seahorse(): return done(horse('Seahorse', .2, ('#ffb21f', '#e0641f', '#fff0a8', '#ff7a3d'), crest='#ff3f9a'))
@c(Z2, 'Common', 'Starfish')
def starfish():
    v = new('Starfish', .22, (36, 36, 16)); A, B, D, P = v.C('#ff5a7a'), v.C('#ff8a5c'), v.C('#c22a5a'), v.C('#ffe0a8'); par = [('ArmL', 18), ('LegL', -54)]
    v.joint('Top', (0, 7, 0), (0, 0, 1), 5, .8); [v.joint(n, (8*cos(math.radians(a)), 8*sin(math.radians(a)), 0), (0, 0, 1), 9, .8, i*2, mirror=True) for i, (n, a) in enumerate(par)]
    f = lambda q: pick((np.floor(q.u*8) % 2 == 0) & (np.abs(q.a) > 60), P, np.floor(q.u*5) % 2 == 0, B, A)
    v.ell((0, 0, 0), (12, 12, 5.5), lambda q: pick(noise(q.x, q.y, q.z, .4, 2) > .68, P, A))
    for n, a in par+[('Top', 90)]: t = math.radians(a); v.tube([(6*cos(t), 6*sin(t), 0), (17*cos(t), 17*sin(t), 0), (29*cos(t), 29*sin(t), 2)], prof((0, 7.4), (.5, 5.6), (1, 2)), f, part=n, up=(0, 0, -1))
    eyes(v, 'wide', '#4a86ff', 3, 0, None, 'z', 1, 2); v.box((-3, -5, -7), (3, -3, -3), v.C(K_)); v.box((-2, -6, -7), (2, -4.9, -3), v.C('#ff3b5c')); return done(v)
@c(Z2, 'Uncommon', 'Parrotfish')
def parrotfish():
    v = fish('Parrotfish', .24, ('#12c9b0', '#0a7ad0', '#ffd21f', '#ff4fa0'), L=42, H=12, W=8, pat='scales', tail='fan', dor='long', eye='wide', front=.45, fin=9, mouth='none', fins=('#ff4fa0', '#8f3bff', '#ffd21f', '#ffe14a')); v.box((-3.5, -5, v.z0-3), (3.5, 2, v.z0+5), v.C('#fff6d8')); v.box((-3.6, -2, v.z0-3.5), (3.6, -.9, v.z0+3), v.C('#1a1026')); return done(v)
@c(Z2, 'Uncommon', 'Lionfish')
def lionfish():
    v = fish('Lionfish', .22, ('#f0432e', '#8f1f24', '#ffe8d0', '#fff6ea'), L=38, H=10, W=8, pat='bars', f=2, tail='round', dor='none', eye='angry', iris='*#ffe11a', front=.35, fin=0, seed=3); A, B = v.C('#f0432e'), v.C('#fff6ea')
    for i in range(8): z = -11+i*3; h = 17-abs(i-3)*1.4; v.tube([(0, 7, z), (0, 11+h*.5, z+1), (0, 9+h, z+4)], prof((0, 1.6), (1, .8)), lambda q: pick(np.floor(q.u*7) % 2 == 0, B, A))
    for i in range(6): t = (i-2.2)*.42; v.tube([(6, -1, -6), (6+9*cos(t), -1+9*sin(t), -2), (6+17*cos(t), -1+17*sin(t), 3)], prof((0, 1.6), (1, .8)), lambda q: pick(np.floor(q.u*7) % 2 == 0, B, A), part='FinL')
    v.fin([(6, -8), (20, -4), (18, 2), (6, 0)], v.C('#c22a2a'), at=0, plane='y', thick=1, part='FinL'); horn(v, 7, v.z0+7, [(1, 4, -2)], 1.4, '#fff6ea', x=3); return done(v)
@c(Z2, 'Rare', 'Moray Eel')
def moray(): return done(eel('MorayEel', .27, ('#2fae4a', '#12693f', '#d8f08a', '#ffe14a'), L=84, R=7, pat='spots', iris='*#ff5cf0', crest=('#12693f', '#5fd05a'), seed=5, wave=12))
@c(Z2, 'Rare', 'Octopus')
def octopus(): return done(octo('Octopus', .25, ('#ff5a8a', '#c22a7a', '#ffc0d8', '#ffb04a'), eye='sleepy', iris='#ffe14a', A=32))
@c(Z2, 'Epic', 'Reef Shark')
def reef_shark():
    v = fish('ReefShark', .32, ('#4a9ae0', '#1f4f9a', '#f4fbff', '#10264f'), L=68, H=11, W=10, pat='back', tail='shark', dor='shark', eye='fierce', iris='*#2affe0', mouth='jaw', front=.22, fin=17, T=.75, amp=5, spd=.95)
    B = v.C('#10182f'); v.paint(lambda q: (q.y > 15) | (q.z > v.z1+10) & (q.y > 10) | (q.x > 22), B); cs = (('#ff2f8e', '*#ff8ac8'), ('#ffb01f', '*#ffe14a'), ('#8f3bff', '*#c88aff'))
    for i, (x, z) in enumerate(((3, -14), (6, -4), (4, 12), (7, 6))): a, b = cs[i % 3]; h = 4+i % 3*2; v.box((x-1, 6, z-1), (x+1, 9+h, z+1), col(v, a)); v.box((x-1, 9+h, z-1), (x+1, 11+h, z+1), col(v, b))
    return done(v)
@c(Z2, 'Epic', 'Giant Clam')
def giant_clam():
    v = new('GiantClam', .32, (36, 40, 32)); a, b, m, m2, P, K = v.C('#7a4be0'), v.C('#b08aff'), v.C('#ff5cb8'), v.C('#19d8ff', True), v.C('#fff4ff', True), v.C(K_); v.joint('Lid', (0, 2, 15), (1, 0, 0), 9, .5)
    def sh(q): return pick(np.floor((np.arctan2(q.x, q.z*-1+22)*11)) % 2 == 0, a, b)
    wav = lambda q: 2.4*np.abs(sin(np.arctan2(q.rx, 20-q.z)*6.5))
    q = v.reg((-28, -18, -20), (28, 4, 18)); r = (q.x/27)**2.2+np.abs((q.z+1)/18)**2.2; v.put(q, (r < 1) & (q.y > -16+12*r) & (q.y < -4+wav(q)), sh); v.put(q, (r < .86) & (q.y > -5) & (q.y < 0+wav(q)), lambda c_: pick(r > .62, m2, m))
    q = v.reg((-28, 0, -20), (28, 26, 18)); r = (q.x/27)**2.2+np.abs((q.z+1)/18)**2.2; lo = 4-(q.z-14)*.36+wav(q); v.put(q, (r < 1) & (q.y > lo) & (q.y < lo+11-8*r), sh, part='Lid'); v.put(q, (r < .86) & (q.y > lo-2.5) & (q.y < lo+1), lambda c_: pick(r > .62, m2, m), part='Lid')
    v.box((-9, -5, 11), (9, 5, 16), a); v.ell((0, 1, -4), (5.5, 5.5, 5.5), P); [v.tube([(x, 0, -11), (x, 6, -14)], 1.5, m) for x in (7,)]; v.ell((7, 8, -14), (3.2, 3.2, 3), v.C(W_)); v.box((5.6, 6.6, -18), (8.4, 9.4, -15), K); return done(v)
@c(Z2, 'Secret', 'Living Reef')
def living_reef():
    v = turtle('LivingReef', .46, ('#1fb8a0', '#0a6a7a', '#ffe0b0', '#4affd0'), W=30, H=17, L=32, shell=('#ff6fa8', '#b03bd8'), eye='fierce', iris='*#ffe14a', jawed=True, neck=13, flip=18, beak='#ffb04a'); r = random.Random(4); cs = (('#ff2f8e', '*#ff8ac8'), ('#ff9a1f', '*#ffe14a'), ('#8f3bff', '*#c88aff'), ('#12c9a4', '*#8affe0'), ('#1f8aff', '*#7ad8ff'))
    for i in range(17):
        x, z = r.uniform(0, 23), r.uniform(-24, 24); y = 17*max(0, 1-(x/30)**2.4-(abs(z)/32)**2.4)**.45; a, b = cs[i % 5]; h = r.uniform(7, 17)*(1-x/50); k = i % 4
        if k < 2: v.tube([(x, y-2, z), (x+1, y+h*.6, z), (x, y+h, z+1)], prof((0, 2.8), (1, 1.6)), col(v, a)); v.box((x-1.5, y+h-1, z-.5), (x+1.5, y+h+2, z+2.5), col(v, b)); v.tube([(x, y+h*.4, z), (x+5, y+h*.5, z+2), (x+5, y+h*.85, z+2)], 1.5, col(v, a)); v.box((x+4, y+h*.85, z+1), (x+6, y+h*.85+2, z+3), col(v, b))
        elif k == 2: v.ell((x, y+1, z), (5.5, 5, 5.5), lambda q: pick(sin(q.x*1.3)+sin(q.z*1.4+q.y) > 0, col(v, a), col(v, cs[(i+2) % 5][0])))
        else: v.fin([(z-1, y-2), (z-7, y+h), (z, y+h*1.25), (z+7, y+h), (z+1, y-2)], lambda q: pick(q.e < 1.4, col(v, b), np.floor(q.p/2) % 2 == 0, col(v, a), v.C('#ffffff')), at=x, thick=1)
    v.box((-4, 24, 2), (4, 34, 9), v.C('#ff8ac8')); v.tube([(0, 14, 5), (0, 30, 5)], 5, v.C('#ff5a9a')); v.ell((0, 36, 5), (9, 4, 9), v.C('#ffb04a')); v.ell((0, 38.5, 5), (5, 2.4, 5), col(v, '*#ffe14a')); return done(v)
# ================================================================ 3 KELP FOREST
@c(Z3, 'Common', 'Sea Snail')
def sea_snail():
    v = new('SeaSnail', .2, (24, 40, 36)); G, G2, B, S, S2, K = v.C('#b8e05c'), v.C('#6fae2f'), v.C('#fff0b8'), v.C('#ff8a3c'), v.C('#ffd06a'), v.C('#c2501f'); v.joint('EyeL', (3, 4, -17), (0, 0, 1), 9, .8, mirror=True); v.joint('Tail1', (0, -8, 12), (1, 0, 0), 5, .9)
    v.tube([(0, -2, -17), (0, -7, -8), (0, -9, 8), (0, -10, 24)], lambda u: (prof((0, 5.5), (.4, 7.5), (1, 2.4))(u), prof((0, 6), (.4, 4), (1, 1.6))(u)), lambda q: pick(q.y < -10, B, noise(q.x, q.y, q.z, .4, 1) > .66, G2, G), part=lambda u: np.where(u < .72, 'Body', 'Tail1')); r = lambda q: np.hypot(q.y-5, q.z-3); v.put(q := v.reg((-9, -11, -14), (9, 21, 20)), (r(q) < 15.5) & (q.x < 9*np.sqrt(np.clip(1-(r(q)/16)**2, 0, 1))+1.5), lambda c_: pick(np.floor((r(c_)/1.7+np.arctan2(c_.y-5, c_.z-3)/(2*pi)*2)) % 3 == 0, K, np.floor((r(c_)/1.7+np.arctan2(c_.y-5, c_.z-3)/(2*pi)*2)) % 3 == 1, S2, S))
    v.tube([(3, 1, -17), (5, 8, -20)], 1.5, G, part='EyeL'); v.ell((5.4, 10, -20), (3, 3, 3), v.C(W_), part='EyeL'); v.box((4, 9, -24), (6.4, 11.4, -22), v.C(K_), part='EyeL'); v.box((-3, -4, -23), (3, -2.8, -20), v.C(K_), only=True); return done(v)
@c(Z3, 'Common', 'Urchin')
def urchin():
    v = new('Urchin', .22, (36, 36, 36)); A, B, T = v.C('#6a2fd8'), v.C('#3f1a9a'), v.C('#ff5cf0', True); v.ell((0, 0, 0), (11, 10, 11), lambda q: pick(noise(q.x, q.y, q.z, .4, 1) > .6, B, A)); v.joint('SpinL', (6, 0, 2), (0, 1, 0), 5, .9, mirror=True); v.joint('SpinT', (0, 7, 2), (1, 0, 0), 5, .9)
    v.ell((9, 0, 2), (4, 8, 9), B, part='SpinL'); v.ell((0, 9, 2), (6, 3.6, 8), B, part='SpinT')
    for i in range(6):
        for j in range(5):
            t = -pi/2+pi*(i+.5)/6; ph = -1.15+j*.6; d = np.array([cos(ph)*cos(t), sin(ph), cos(ph)*sin(t)])
            if d[2] < -.72: continue
            L = 21+(i*3+j*5) % 8; v.tube([d*7, d*16, d*L], prof((0, 2), (1, .8)), lambda q: pick(q.u > .8, T, np.floor(q.u*8) % 2 == 0, B, A), part='SpinT' if d[1] > .8 else 'SpinL' if d[0] > .45 else 'Body')
    eyes(v, 'wide', '#4a86ff', 2, 0, None, 'z', 2, 2); v.box((-2, -5, -13), (2, -3.4, -8), v.C(K_)); return done(v)
@c(Z3, 'Uncommon', 'Otter')
def otter():
    v = beast('Otter', .23, ('#a8622c', '#6f3a18', '#ffe0b0', '#d08a4a'), L=48, R=9, snout=(4, 4, 4), ears='#6f3a18', whisk=True, headr=.95); v.box((-5, -11, -20), (5, -8, -12), v.C('#6f3a18'), part='ArmL'); v.ell((0, -12, -17), (5, 3.4, 5), v.C('#ff9ac0')); v.ell((0, -10, -17), (3, 2, 3), v.C('#fff4ff', True)); v.tube([(0, 7, -18), (6, 3, -19), (9, -6, -14)], 1.5, v.C('#2fbf4a')); v.box((-1.5, 6, -22), (1.5, 10, -16), v.C('#8cf23c')); return done(v)
@c(Z3, 'Uncommon', 'Garibaldi')
def garibaldi(): return done(fish('Garibaldi', .22, ('#ff6a1f', '#e03a0f', '#ffb04a', '#19c8ff'), L=36, H=13, W=7, pat='spots', tail='veil', dor='sail', eye='angry', iris='#19c8ff', front=.4, fin=10, seed=8, rim='#19c8ff'))
@c(Z3, 'Rare', 'Leopard Shark')
def leopard_shark():
    v = fish('LeopardShark', .3, ('#d8b46a', '#8f6a2f', '#fff6dc', '#3f2a14'), L=70, H=9, W=8, pat='patch', tail='shark', dor='shark', eye='angry', iris='*#8cff3c', mouth='jaw', front=.18, fin=15, T=.65, seed=5, teeth=None) if False else fish('LeopardShark', .3, ('#d8b46a', '#8f6a2f', '#fff6dc', '#3f2a14'), L=70, H=9, W=8, pat='patch', tail='shark', dor='shark', eye='angry', iris='*#8cff3c', mouth='jaw', front=.18, fin=15, T=.65, seed=5); v.fin([(14, 5), (19, 14), (22, 13), (22, 4)], v.C('#8f6a2f'), thick=1); return done(v)
@c(Z3, 'Rare', 'Seal')
def seal():
    v = beast('Seal', .26, ('#8a9ac0', '#4a5a86', '#eef4ff', '#c0cce8'), L=50, R=12, pat='spots', snout=(4.5, 4, 5), whisk=True, headr=.85, eye='big', iris='#19c8ff'); v.ell((0, v.hy+v.hr+5, v.hz-1), (6, 6, 6), lambda q: pick(np.floor((np.arctan2(q.z-v.hz+1, q.x)+pi)/(pi/3)) % 2 == 0, v.C('#ff3b4e'), v.C('#ffffff')), part='Head'); return done(v)
@c(Z3, 'Epic', 'Sea Lion')
def sea_lion():
    v = beast('SeaLion', .32, ('#c9813a', '#7a4218', '#ffdf9a', '#ffb52e'), L=52, R=13, snout=(5, 5, 6), whisk=True, headr=.8, eye='fierce', iris='*#ffe11a', tusk='#ffffff'); M, M2 = v.C('#ff8a1f'), v.C('#c2501f')
    for i in range(11): t = i*pi/10-pi/2; X, Y = 13*cos(t), v.hy-1+13*sin(t); v.fin([(X*.45, v.hy+(Y-v.hy)*.45), (X*.9+2, v.hy+(Y-v.hy)*.9-2), (X*1.25, v.hy+(Y-v.hy)*1.3), (X*.9-2, v.hy+(Y-v.hy)*.9+2)], M if i % 2 else M2, at=v.hz+6-(i % 2)*2, thick=2.4, plane='z', part='Head')
    crown(v, v.hy+v.hr-1, v.hz, 5, '#ffc400', '*#ff3b6e', 'Head'); return done(v)
@c(Z3, 'Epic', 'Giant Sea Bass')
def giant_sea_bass():
    v = fish('GiantSeaBass', .36, ('#4f7a5a', '#23402f', '#c9dca0', '#8fae6a'), L=62, H=18, W=13, pat='patch', tail='fan', dor='spike', eye='sleepy', iris='*#c8ff3c', mouth='jaw', front=.42, fin=11, T=.75, amp=4, spd=.7, seed=9, eyey=.3); A = v.C('#17b54a'); [v.tube([(x, y, z), (x+2, y+7, z+2), (x, y+13, z+7), (x+1, y+17, z+12)], prof((0, 1.8), (1, .9)), A) for x, y, z in ((5, 14, -8), (3, 14, 12))]; barnacles(v, '#ffe8c0', 6, .78); return done(v)
@c(Z3, 'Legendary', 'Great White')
def great_white():
    v = fish('GreatWhite', .44, ('#6f86a8', '#3a4a6a', '#ffffff', '#93a8c8'), L=88, H=17, W=15, pat='back', tail='shark', dor='shark', eye='fierce', iris='*#ff3b4e', mouth='jaw', front=.24, fin=24, T=.8, amp=4.5, spd=.7, eyey=.4); K, S, S2 = v.C('#2a3450'), v.C('#d8e4f8'), v.C('#7a4320'); v.paint(lambda q: (q.x > 11) & (np.abs(q.y) < 7) & (np.floor(q.z) % 4 == 0) & (q.z > -20) & (q.z < -8), K); v.paint(lambda q: (np.abs(q.y-6-(q.z+4)*.5) < 1) & (np.abs(q.z+2) < 9) | (np.abs(q.y-8+(q.z-1)*.6) < 1) & (np.abs(q.z-1) < 6), v.C('#ffb0b8'))
    k = v.mixc(['#0f8f3a', '#1fbf4a', '#6fe03a'], .3, 1); v.tube([(0, 17, -16), (13, 9, -13), (16, -5, -11), (8, -17, -9)], 1.7, k); v.tube([(13, 8, -13), (20, 14, -8), (24, 10, 0)], prof((0, 1.6), (1, 1)), k); v.tube([(3, 16, 10), (5, 30, 12), (9, 38, 8)], 1.3, S2, m=False); v.fin([(4, 36), (9, 45), (12, 36)], S, at=9, thick=1, plane='z', m=False); return done(v)
# ================================================================ 4 DEEP BLUE
@c(Z4, 'Common', 'Squid')
def squid(): return done(octo('Squid', .2, ('#ff7a5c', '#d03a5a', '#ffe0d0', '#ffc8a0'), R=9, H=20, A=22, squid=True, eye='wide', arms=4, lean=2))
@c(Z4, 'Common', 'Mackerel')
def mackerel():
    v = fish('Mackerel', .2, ('#2fc0b0', '#0f4f9a', '#f0fbff', '#0a2f6a'), L=48, H=7, W=5.5, tail='moon', dor='spike', eye='round', front=.14, fin=6, T=.7); v.paint(lambda q: (q.y > .5) & (np.floor(q.z+3*sin(q.y*.9)) % 4 == 0) & (q.z > -14), v.C('#0a2f6a')); [v.box((-1, 5, z), (1, 8, z+1.6), v.C('#ffd21f')) for z in (12, 15)]; return done(v)
@c(Z4, 'Uncommon', 'Swordfish')
def swordfish():
    v = fish('Swordfish', .27, ('#4a7ae8', '#1a2f8a', '#e8f0ff', '#19e0ff'), L=62, H=10, W=8, pat='line', tail='moon', dor='shark', eye='big', iris='#19e0ff', front=.12, fin=11, T=.75, spd=1.3); sword(v, 1.4, 34, '#8fa8e0', '#ffffff'); return done(v)
@c(Z4, 'Uncommon', 'Dolphin')
def dolphin():
    v = fish('Dolphin', .28, ('#5fb0f0', '#2a6ac8', '#ffffff', '#a8dcff'), L=58, H=10, W=9, tail='none' if False else 'low' if False else 'round', dor='shark', eye='round', front=.3, fin=12, T=.35, mouth='none', eyey=.15); B, D = v.C('#5fb0f0'), v.C('#2a6ac8'); v.box((-3, -4, v.z0-7), (3, -1.2, v.z0+4), v.C('#ffffff')); v.box((-3, -1.8, v.z0-7), (3, 1, v.z0+4), B); v.paint(lambda q: (q.z < v.z0+8) & (np.floor(q.y) == -2) & (q.x < 9), v.C('#2a4a7a')); z = v.z1; v.fin([(0, z-2), (8, z+3), (15, z+11), (5, z+8), (0, z+10)], D, at=0, thick=1.5, plane='y', part='Tail2'); return done(v)
@c(Z4, 'Rare', 'Marlin')
def marlin():
    v = fish('Marlin', .3, ('#1f5fe0', '#101f6a', '#e8f4ff', '#3fd8ff'), L=74, H=11, W=8, pat='bars', f=3, tail='moon', dor='none', eye='fierce', iris='*#ffe11a', front=.14, fin=12, T=.8, spd=1.3); sword(v, 1.6, 30, '#101f6a', '#3fd8ff'); f = lambda q: pick(q.e < 1.6, v.C('#3fd8ff'), np.floor(q.p/3) % 2 == 0, v.C('#5a3bff'), v.C('#2f2fc0')); v.fin([(-24, 6), (-20, 24), (-12, 27), (0, 22), (12, 19), (18, 10), (18, 5)], f, thick=1); return done(v)
@c(Z4, 'Rare', 'Manta Ray')
def manta():
    v = ray('MantaRay', .32, ('#2a3a8a', '#141c52', '#f0f6ff', '#2affe0'), S=34, L=36, pat='none', tail=26, horns=True, eye='tiny', curl=.2); v.paint(lambda q: (q.y > 0) & ((np.abs(q.x-9-q.z*.3) < 1.3) & (np.abs(q.z) < 10) | (np.hypot(q.x-15, q.z+3) < 2.2) | (np.hypot(q.x-21, q.z+1) < 1.6)), col(v, '*#2affe0')); return done(v)
@c(Z4, 'Epic', 'Orca')
def orca():
    v = fish('Orca', .4, ('#1c2140', '#10142c', '#ffffff', '#2f3868'), L=80, H=16, W=14, tail='round', dor='none', eye='angry', iris='*#19c8ff', mouth='jaw', front=.38, fin=19, T=.3, amp=4, spd=.8, eyey=.1); W, D = v.C('#ffffff'), v.C('#1c2140'); v.paint(lambda q: (((q.z-v.z0-16)/8)**2+((q.y-7)/3.4)**2 < 1) & (q.x > 6) | (((q.z-20)/9)**2+((q.y+4)/5)**2 < 1) & (q.x > 4), W); v.fin([(-2, 12), (6, 36), (11, 38), (9, 24), (12, 11)], D, thick=1.6); v.paint(lambda q: (np.abs(q.z-6) < 4+q.x*.2) & (q.y > 11) & (q.y < 17), v.C('#8a96c0')); z = v.z1; v.fin([(0, z-3), (11, z+3), (21, z+14), (7, z+11), (0, z+13)], D, at=0, thick=1.7, plane='y', part='Tail2'); return done(v)
@c(Z4, 'Epic', 'Giant Squid')
def giant_squid():
    v = octo('GiantSquid', .36, ('#d8285a', '#8a1450', '#ffc0d0', '#ff8a5c'), R=13, H=23, A=36, squid=True, eye='fierce', iris='*#ffe11a', arms=4, lean=4, sucker='#ffd8e8'); [v.tube([(5, 12, -9), (9, 4, -24), (13, 12, -38), (15, 24, -42)], prof((0, 2.4), (1, 1.8)), v.C('#d8285a'), part='Arm0L')]; v.ell((15, 26, -42), (4, 7, 3), v.C('#ffd8e8'), part='Arm0L'); return done(v)
@c(Z4, 'Legendary', 'Blue Whale')
def blue_whale():
    v = fish('BlueWhale', .56, ('#2f7ae8', '#1a48b0', '#d8ecff', '#7ac8ff'), L=104, H=23, W=22, pat='spots', tail='none' if False else 'round', dor='low', eye='sleepy', iris='*#7af4ff', mouth='jaw', front=.42, fin=22, T=.22, amp=3, spd=.5, eyey=-.05, seed=6); v.paint(lambda q: (q.y < -9) & (np.floor(q.x) % 4 == 0) & (q.z < 6), v.C('#6fa8e8')); z = v.z1; f = v.C('#1a48b0'); v.fin([(0, z-3), (14, z+3), (29, z+15), (10, z+13), (0, z+16)], f, at=0, thick=2, plane='y', part='Tail2'); w, w2 = col(v, '*#a8f0ff'), v.C('#ffffff')
    v.box((-3, 21, -22), (3, 25, -16), v.C('#1a48b0')); v.box((-1.5, 24, -20), (1.5, 39, -18), w); [v.tube([(0, 37, -19), (x*.6, 43, -19), (x, 40, -19), (x*1.1, 34, -19)], 1.6, w if x < 9 else w2) for x in (7, 12)]; barnacles(v, '#e8f4ff', 9, .8); return done(v)
# ================================================================ 5 SHIPWRECK GRAVEYARD
@c(Z5, 'Common', 'Bonefish')
def bonefish():
    v = new('Bonefish', .22, (20, 28, 40)); B, B2, K, G = v.C('#fff6e0'), v.C('#d8c8a0'), v.C(K_), v.C('#4dffb0', True); v.joint('Jaw', (0, -3, -13), (1, 0, 0), 6, 1.2); swim(v, [2, 13], 9, 1.2)
    v.ell((0, 1, -17), (7, 9, 9), B, e=2.8); v.cut(lambda q: (q.z < -13) & (q.y < -1.5) & (q.y > -5)); v.box((-5, -8, -23), (5, -4.4, -12), B2, part='Jaw'); v.tube([(0, 1, -10), (0, 1, 22)], 1.8, B)
    go = [(z, h) for z, h in ((-6, 11), (-1, 12), (4, 10), (9, 8), (14, 5))]; [v.tube([(0, 1, z), (4, h*.6, z+1), (3, h, z+3)], prof((0, 1.6), (1, .9)), B) for z, h in go]; [v.tube([(0, 1, z), (4, -h*.6, z+1), (3, -h, z+3)], prof((0, 1.6), (1, .9)), B2) for z, h in go]
    v.fin([(20, 0), (20, 3), (26, 11), (30, 12), (27, 1), (30, -10), (26, -9)], lambda q: pick(np.floor(q.q/2) % 2 == 0, B2, B), thick=1); v.box((3, 1, -22), (9, 7, -16), K, only=True); v.box((5, 2, -21), (8, 5, -18), G); [v.box((x, -3.6, -25), (x+1, -1, -22), v.C(W_)) for x in (1, 3)]
    return done(v)
@c(Z5, 'Common', 'Barnacle Crab')
def barnacle_crab():
    v = crab('BarnacleCrab', .22, ('#5a8a9a', '#2f5568', '#c8dcd8', '#8fb8b0'), W=15, H=8, D=11, claw=8, eye='angry', iris='*#4dffb0'); W, D, k = v.C('#f0ecd8'), v.C('#b8b098'), v.C('#2a2436')
    for x, z, s in ((0, 0, 5), (8, 3, 4), (6, -5, 3), (3, 7, 3.4), (11, -2, 2.8)): y = 17-x*.35; v.tube([(x, y-2, z), (x*1.1, y+s*1.1, z)], prof((0, s), (1, s*.6)), lambda q: pick(np.floor(q.a/24) % 2 == 0, D, W), up=(0, 0, 1)); v.box((x*1.1-s*.3, y+s*1.2, z-s*.3), (x*1.1+s*.3, y+s*1.75, z+s*.3), k)
    return done(v)
@c(Z5, 'Uncommon', 'Anchor Eel')
def anchor_eel():
    v = eel('AnchorEel', .27, ('#5a6a90', '#343f62', '#c0cce0', '#ff9a4a'), L=80, R=6, pat='rings', iris='*#ff9a1f', seed=4); S, C2 = v.C('#8fa3c0'), v.C('#c2752e'); p = v.P(1.0); z = p[2]; y = p[1]; v.box((-1.6, y-2, z-3), (1.6, y+2, z+18), S, part='Tail4'); v.fin([(z+18, y), (z+15, y+9), (z+7, y+13), (z+9, y+7), (z+14, y+2), (z+14, y-2), (z+9, y-7), (z+7, y-13), (z+15, y-9)], S, thick=1.7, part='Tail4'); v.box((-1.5, y-6, z+1), (1.5, y+6, z+4), C2, part='Tail4'); return done(v)
@c(Z5, 'Uncommon', 'Cannon Crab')
def cannon_crab():
    v = crab('CannonCrab', .26, ('#c2432e', '#7a2418', '#f0c090', '#e8703a'), W=16, H=8, D=12, claw=9, eye='angry', iris='*#ffe11a'); I, I2, G, W, W2 = v.C('#3a4058'), v.C('#5c6688'), v.C('#ffb01f'), v.C('#9a5a2c'), v.C('#6a3a18'); v.box((-9, 16, -6), (9, 20, 11), W); v.box((7, 18, -4), (11, 24, 8), W2); v.tube([(0, 24, 10), (0, 26, -18)], prof((0, 6.4), (.3, 6), (1, 4.8)), lambda q: pick(np.abs(q.u-.35) < .04, G, np.abs(q.u-.7) < .03, G, I)); v.ell((0, 26, -19), (6, 6, 2.6), I2); v.ell((0, 26, -21), (3.4, 3.4, 2.4), col(v, '*#ff7a1f')); v.tube([(0, 29, 9), (0, 35, 11)], 1, v.C('#e8dcc0')); v.box((-1.5, 34, 10), (1.5, 37, 13), col(v, '*#ffd21f')); return done(v)
@c(Z5, 'Rare', 'Treasure Mimic')
def treasure_mimic():
    v = new('TreasureMimic', .3, (36, 44, 32)); W, W2, G, G2, K, T, R = v.C('#9a5a2c'), v.C('#6f3a18'), v.C('#ffc400'), v.C('#ffe566'), v.C('#2a1026'), v.C(W_), v.C('#d8285a'); wd = lambda q: pick(np.floor(q.y) % 4 == 0, W2, W); v.joint('Lid', (0, 0, 12), (1, 0, 0), 11, .7); v.joint('TongL', (0, -3, -10), (0, 1, 0), 0, 1); v.joint('LegL', (12, -15, 0), (1, 0, 0), 9, 1.1, mirror=True); del v.rig['TongL']; v.parts.remove('TongL')
    v.box((-19, -16, -13), (19, -2, 13), wd); [v.box((x-2, -17, -14), (x+2, -2, 14), G) for x in (17, 7)]; v.box((-17, -4, -11), (17, -1, 11), G2); v.box((-18, -5, -12), (18, -2.5, 12), K)
    q = v.reg((-20, 0, -16), (20, 24, 15)); lo = (12-q.z)*.42; h = q.y-lo; v.put(q, (q.x < 19) & (q.z > -13) & (q.z < 13) & (h > 0) & (h < 4+7*np.sqrt(np.clip(1-(q.z/13)**2, 0, 1))), lambda c_: pick((np.abs(c_.x-17) < 2) | (np.abs(c_.x-7) < 1.6), G, np.floor(c_.z) % 4 == 0, W2, W), part='Lid'); v.put(q, (q.x < 17) & (q.z > -11) & (q.z < 11) & (h > -1) & (h < 1), K, part='Lid'); v.box((-6, -4, 10), (6, 6, 13), W2)
    for x in (1, 6, 11, 15): v.box((x, -2, -14), (x+3, 3, -11), T); v.box((x-.5, 6.5, -14), (x+2.5, 12, -11), T, part='Lid')
    v.tube([(0, -2, -2), (0, 1, -14), (0, -9, -20), (0, -12, -26)], lambda u: (5-u, 0*u+1.8), R); [v.box((x-1.5, -2, z), (x+1.5, 1, z+3), G2) for x, z in ((5, 0), (10, -5), (12, 4))]; [v.box((x-1.5, 0, z), (x+1.5, 3, z+3), col(v, k)) for x, z, k in ((8, 5, '*#ff3b6e'), (4, 6, '*#19c8ff'))]; v.stamp(EYES['angry'], dict(k=K, w=T, i=col(v, '*#4dffb0')), 19, 0, 'z', x=5, out=1, part='Lid'); v.box((10, -22, -5), (15, -15, 5), W2, part='LegL'); v.box((9, -23, -10), (16, -20, 5), G, part='LegL'); return done(v)
@c(Z5, 'Rare', 'Ghost Shark')
def ghost_shark():
    v = fish('GhostShark', .32, ('#a8f0dc', '#5fc8b8', '#f0fffa', '#7affd8'), L=66, H=11, W=10, pat='marble', tail='flame', dor='shark', eye='glow', iris='*#19ffb0', mouth='jaw', front=.3, fin=16, T=.9, amp=8, spd=.6, seed=3, rim='*#4dffb0'); N = col(v, '*#4dffb0'); [v.tube([(x, -5, z), (x+3, -13, z+5), (x, -19, z+12)], prof((0, 2.4), (1, .8)), v.C('#5fc8b8')) for x, z in ((4, -4), (6, 6))]; v.tube([(7, 0, -20), (14, -3, -19), (17, -9, -15), (18, -16, -13)], 1.1, lambda q: pick(np.floor(q.u*9) % 2 == 0, v.C('#5f6a86'), v.C('#8f9ab8'))); v.box((15, -22, -16), (21, -16, -10), v.C('#5f6a86')); return done(v)
@c(Z5, 'Epic', 'Skeleton Whale')
def skeleton_whale():
    v = new('SkeletonWhale', .5, (36, 40, 60)); B, B2, K, G = v.C('#fff6e0'), v.C('#d0c09a'), v.C('#241a30'), col(v, '*#4dffb0'); bn = v.mixc(['#fff6e0', '#e8dcc0', '#d0c09a'], .2, 2); v.joint('Jaw', (0, -5, -14), (1, 0, 0), 5, .6); v.joint('FinL', (12, -6, 0), (0, 0, 1), 7, .7, mirror=True); v.joint('Tail1', (0, 4, 22), (1, 0, 0), 5, .6); v.joint('Tail2', (0, 4, 36), (1, 0, 0), 7, .6, -.7, 'Tail1')
    v.ell((0, 5, -26), (14, 12, 18), bn, e=2.8); v.cut(lambda q: (q.z < -14) & (q.y < 0) & (q.y > -8)); v.tube([(8, -8, -13), (12, -9, -26), (9, -8, -40), (0, -8, -46)], 2.6, B, part='Jaw'); v.box((-10, -9, -16), (10, -5, -11), B2, part='Jaw'); v.tube([(0, 6, -12), (0, 9, 6), (0, 5, 24), (0, 4, 46)], prof((0, 3.6), (1, 2)), lambda q: pick(np.floor(q.u*18) % 2 == 0, B2, B), part=lambda u: np.where(u < .58, 'Body', np.where(u < .82, 'Tail1', 'Tail2')))
    for i in range(6): z = -8+i*6; w = 15-abs(i-1.5)*1.8; v.tube([(0, 8, z), (w*.8, 5, z), (w, -4, z+1), (w*.5, -13+abs(i-1)*1.2, z+2)], prof((0, 2.2), (1, 1.3)), bn); v.box((-1, 9, z-1), (1, 14, z+1.5), B2)
    v.box((7, 3, -34), (14, 11, -25), K); v.box((10, 5, -32), (14.5, 9, -28), G); [v.box((x, -3, z), (x+2, 0, z+2), v.C(W_)) for z in (-40, -35, -30, -25) for x in (9,)]; v.ell((0, -1, 4), (5.5, 6, 7), G); v.fin([(10, -6), (22, 0), (30, 9), (22, 9), (10, 3)], lambda q: pick(np.floor(q.p/3) % 2 == 0, B, B2), at=-6, slope=(-.2, 0), thick=1.7, plane='y', part='FinL'); v.tube([(0, 2, 0), (8, -4, 0), (13, -6, 0)], 2, B); v.fin([(0, 42), (10, 46), (20, 56), (7, 53), (0, 53)], B, at=4, thick=1.6, plane='y', part='Tail2'); return done(v)
@c(Z5, 'Epic', 'Pirate Octopus')
def pirate_octopus():
    v = octo('PirateOctopus', .36, ('#8a4ae0', '#4f1f9a', '#e0c0ff', '#ff8a5c'), R=15, H=18, A=36, eye='angry', iris='*#ffe11a', arms=4); y = v.top-3; z = 5; K, G, R = v.C('#1a1026'), v.C('#ffc400'), v.C('#d8285a'); v.fin([(0, y-2), (20, y+2), (24, y+8), (14, y+15), (0, y+19)], lambda q: pick(q.e < 2, G, K), at=z-5, thick=2.6, plane='z'); v.box((-12, y-3, z-9), (12, y+12, z+9), K); v.stamp(['.wwww.', 'wkwwkw', 'wwwwww', '.wkkw.', '.wwww.'], dict(w=v.C(W_), k=K), int(y+11), 0, 'z', x=-3, m=False); v.box((2, 20, -18), (11, 29, -13), K, m=False); v.tube([(4, 27, -14), (15, 33, -4), (14, 36, 8)], 1.4, K, m=False)
    v.tube([(-29, 11, -20), (-29, 40, -20)], 1.2, v.C('#c8d2ea'), m=False, part='Arm1R'); v.box((-33, 14, -22), (-25, 16, -18), G, m=False, part='Arm1R'); v.box((26, 14, -24), (32, 17, -16), v.C('#7a4320'), m=False, part='Arm1L'); v.tube([(29, 17, -18), (29, 19, -33)], 1.8, v.C('#5c6688'), m=False, part='Arm1L'); return done(v)
@c(Z5, 'Secret', 'The Living Ship')
def living_ship():
    v = new('TheLivingShip', .6, (34, 66, 70)); pl = lambda q: pick(np.floor(q.y+60) % 4 == 0, v.C('#5f3318'), np.floor((q.z+200)/8+np.floor((q.y+60)/4)*.5) % 3 == 0, v.C('#b8743a'), v.C('#8f5226')); G, N, K, R, T, S = v.C('#ffc400'), col(v, '*#4dffb0'), v.C('#160c22'), v.C('#c22a4a'), v.C('#fff6e0'), v.mixc(['#c8f0e0', '#9fd0c4', '#7ab0b0'], .2, 4)
    v.joint('Jaw', (0, -12, -16), (1, 0, 0), 4, .5); v.joint('OarL', (18, -4, 12), (0, 0, 1), 9, .7, mirror=True); v.joint('Tail1', (0, -4, 40), (0, 1, 0), 6, .6)
    q = v.reg((-24, -30, -46), (24, 18, 44)); u = q.z/42; hw = 19*np.sqrt(np.clip(1-np.clip(-u-.15, 0, 1)**2*1.35, 0, 1))*np.clip(.5+(q.y+28)/34, 0, 1); top = 4+np.where(u > .5, 11, 0)+np.where(u < -.55, 6, 0); ins = (q.x < hw) & (np.abs(u) < 1) & (q.y > -26+np.clip(-u-.5, 0, 1)*20) & (q.y < top); v.put(q, ins, pl); v.put(q, ins & (q.x > hw-1.8) & (np.abs(q.y-1) < 1.2), G); v.cut(lambda q: (q.y > -3) & (q.y < 14) & (q.x < 15) & (np.abs(q.z-1) < 20) | (q.y > 9) & (q.x < 14) & (q.z > 25) & (q.z < 38))
    v.cut(lambda q: (q.z < -15) & (q.y < -7+(-15-q.z)*.05) & (q.y > -13-(-15-q.z)*.18)); v.repart(lambda q: (q.z < -16) & (q.y < -13), 'Jaw'); v.paint(lambda q: (q.z < -14) & (q.y < -5) & (q.y > -15) & (q.x < 14), R); [(v.box((x, -13, -15-i*5), (x+3, -7, -12-i*5), T), v.box((x-1, -15-i*.8, -17-i*5), (x+2, -10-i*.6, -14-i*5), T, part='Jaw')) for i in range(5) for x in (max(2, 15-i*2.4),)]
    v.ell((13, 0, -31), (6.5, 6.5, 6.5), K); v.ell((14.5, 0, -33), (4.4, 4.6, 5), N); v.box((15, -2, -39), (18, 3, -34), K); v.fin([(4, 5), (20, 11), (21, 7), (5, 1)], v.C('#5f3318'), at=-37, thick=3, plane='z')
    for z, h in ((-14, 50), (12, 58)):
        v.box((-2, -6, z-2), (2, h, z+2), v.C('#7a4320')); v.box((-22, h-8, z-1), (22, h-5, z+1.5), v.C('#b8743a')); c_ = v.reg((-21, 12, z-7), (21, h-7, z+4), False); bul = -5*sin(np.clip((c_.y-14)/(h-22), 0, 1)*pi); hole = noise(c_.rx, c_.y, 0*c_.z, .22, int(h)) > .77; v.put(c_, (np.abs(c_.z-z-bul) < 1.6) & (c_.y > 14+h2(np.floor(c_.rx/3), 1, 2)*8) & (c_.y < h-6) & (np.abs(c_.rx) < 20) & ~hole, S); v.box((-5, h-3, z-4), (5, h+3, z+4), pl)
    v.box((-20, 58, 11), (-2, 66, 13), K, m=False); v.stamp(['w..w', '.ww.', 'wwww', '.ww.'], dict(w=T), 64, 0, 'z', x=-12, m=False) if False else None; v.tube([(0, 6, -40), (0, 14, -54), (0, 17, -62)], prof((0, 2.6), (1, 1.2)), v.C('#b8743a')); v.box((-2, 10, -57), (2, 14, -53), G)
    for i in range(3): v.tube([(17, -5, 4+i*9), (27, -14, 6+i*10), (31, -24, 6+i*11)], prof((0, 1.7), (.6, 1.5), (1, 2.8)), v.C('#b8743a'), part='OarL')
    v.box((15, -7, 1), (19, -3, 26), v.C('#5f3318'), part='OarL'); v.fin([(38, -4), (40, 4), (52, 14), (62, 14), (55, 0), (62, -16), (50, -14)], lambda q: pick(q.e < 2, G, v.C('#5f3318')), thick=2, part='Tail1'); [v.box((x-2, 15, 40), (x+2, 20, 44), N) for x in (10,)]; [v.box((8+i*0, 5, 41), (13, 10, 43.6), N) for i in (0,)]; [v.box((15, -3, z), (20, 1, z+4), K, only=True) for z in (-8, 2, 12, 22)]; barnacles(v, '#4ac99a', 8, .8); return done(v)
