"""The ten launch creatures as stud voxels: one common and one headliner for zones 1-5."""
from vox import *

def swim(v, cuts, amp=5, freq=1.0, y=0):
    """chain of tail joints at the given z positions; returns a z -> part painter"""
    par = 'Body'
    for i, z in enumerate(cuts): par = v.joint(f'Tail{i+1}', (0, y, z), (0, 1, 0), amp*(1+.35*i), freq, -.75*i, par)
    def go():
        for i, z in enumerate(cuts):
            hi = cuts[i+1] if i+1 < len(cuts) else 1e9; keep = v.parts.index('Body')
            v.repart(lambda c: (c.z > z) & (c.z <= hi) & (v.Pt[c.sl] == keep), f'Tail{i+1}')
    return go
def pick(*r):
    """nested where: pick(cond, col, cond, col, ..., default)"""
    o = r[-1]
    for i in range(len(r)-3, -1, -2): o = np.where(r[i], r[i+1], o)
    return o
EYE = ['.kkkk.', 'kwwiik', 'kwwppk', 'kiippk', 'kiiiik', '.kkkk.']

# ---------------------------------------------------------------- 1 SHALLOWS
def shrimp():
    v = Vox('Shrimp', .2, (-16, 16), (-16, 24), (-26, 24)); C = v.C
    O, O2, W, K, CR, B = C('#ff5a1f'), C('#ff8a2b'), C('#ffffff'), C('#17131f'), C('#ffe2b0'), C('#d92a1c')
    v.joint('Tail1', (0, 4, 8), (1, 0, 0), 6, 1.3); v.joint('Tail2', (0, -2, 15), (1, 0, 0), 9, 1.3, -.7, 'Tail1'); v.joint('AntL', (2, 6, -13), (1, .2, 0), 6, .8, mirror=True); v.joint('LegL', (4, -2, -4), (1, 0, 0), 8, 1.6, mirror=True)
    P = [(0, 2, -14), (0, 4, -7), (0, 6, 1), (0, 4, 9), (0, -3, 15), (0, -10, 13), (0, -12, 8)]
    seg = lambda u: (u*8) % 1
    def col(c): return pick((c.a < -28) | (c.a > 208), CR, (c.u > .36) & (seg(c.u) < .42), W, (c.u > .36) & (seg(c.u) > .86), B, c.a > 62+0*c.a, O2, O)
    base = prof((0, 4.6), (.12, 7.2), (.34, 8.2), (.6, 6.6), (.85, 4.4), (1, 3.2)); r = lambda u: (base(u)*.92, base(u))
    v.tube(P, r, col, part=lambda u: np.where(u < .5, 'Body', np.where(u < .78, 'Tail1', 'Tail2')))
    v.tube([(0, 8, -13), (0, 10, -18), (0, 11, -22)], prof((0, 2), (1, .8)), B)                    # horn
    for z in (-19, -16, -13): v.box((0, 11, z), (1, 13, z+1.6), W)
    v.ell((0, 2, -16), (3, 2.6, 2.4), O2)
    v.box((4, 6, -14), (8, 10, -10), O)                                                               # eye stalks
    v.ell((8.5, 9.5, -12), (3.6, 4.6, 4.6), K); v.stamp(['.kkkkk.', 'kkwwkkk', 'kkwwkkk', 'kkkkkkk', 'kkkkkwk', '.kkkkk.'], dict(k=K, w=W), 12, -16)
    v.tube([(2, 5, -14), (4, 12, -21), (8, 19, -16), (11, 19, -4), (13, 15, 8)], .9, lambda c: pick((c.u*9) % 1 < .3, W, O), part='AntL')
    v.tube([(2, 1, -16), (5, 3, -22), (9, 0, -24)], .8, B)
    for i, z in enumerate((-9, -5, -1, 3)): v.tube([(4, -1, z), (7, -4, z-1), (6, -11, z-2)], prof((0, 1.4), (1, .8)), lambda c: pick(c.u > .75, W, O2), part='LegL')
    v.box((3, -4, -10), (5, -1, 4), O, part='LegL')
    v.fin([(0, 11), (3, 4), (12, 1), (13, 6), (7, 11), (3, 13)], lambda c: pick(c.e < 1.6, W, (np.floor(c.x/2) % 2) == 0, O, O2), at=-12, thick=1, plane='y', slope=(0, 0), part='Tail2')
    v.fin([(0, 12), (2, 5), (5, 0), (0, -2)], O2, at=-11, thick=1, plane='y', part='Tail2')
    return v.finish()

def buff_crab():
    v = Vox('BuffCrab', .34, (-46, 46), (0, 62), (-20, 20)); C = v.C
    R, R2, R3, CR, CR2, K, W, G, G2, Y = C('#f01b2d'), C('#c30f2c'), C('#ff4a35'), C('#ffd08a'), C('#f5a85a'), C('#17131f'), C('#ffffff'), C('#ffc400'), C('#ffe566'), C('#ffe11a', True)
    st, st2, st3, mo, wd, wd2 = C('#8d97b5'), C('#6c7598'), C('#aeb8d2'), C('#38d13c'), C('#b0672a'), C('#8a4a1c'); HB, HW = C('#19b5ff'), C('#0a86e0')
    red = v.mixc(['#d8142f', '#ff2636', '#ff5a3c'], .16, 3, [.26, .7])
    v.joint('ArmL', (15, 30, 0), (0, 0, 1), 2.5, .7, mirror=True); v.joint('EyeL', (5, 38, -5), (0, 0, 1), 5, .8, mirror=True)
    for i in range(3): v.joint(f'Leg{i}L', (9, 9, -5+5*i), (0, 0, 1), 3, 1.0, i*2, mirror=True)
    # shell and torso
    v.ell((0, 25, 4), (19, 14, 11), red, e=2.6); v.ell((0, 18, 0), (12, 12, 9), red, e=3)
    v.paint(lambda c: (c.z > 5) & (np.hypot(c.x-8, c.y-28) < 4.2) | (c.z > 5) & (np.hypot(c.x, c.y-20) < 3.4) | (c.z > 5) & (np.hypot(c.x-15, c.y-21) < 2.6), R3)
    for x, y in ((0, 39), (8, 37.5), (15, 33)): v.tube([(x, y-3, 5), (x*1.12, y+2, 6), (x*1.22, y+6, 7)], prof((0, 2.8), (1, .9)), CR)
    # chest: pecs, six-pack
    v.ell((5.6, 24, -8.5), (5.6, 4.8, 4), lambda c: pick(c.y > 26, C('#ffe2a8'), CR), e=3.2)
    for r in range(3): v.ell((3.2, 17.5-r*4.2, -7.6+r*.7), (3, 2, 3.4), lambda c: pick(c.y > 17.8-r*4.2, C('#ffe2a8'), CR), e=3.6)
    v.paint(lambda c: (c.x < .99) & (c.z < -6) & (c.y < 28) & (c.y > 7), CR2)
    # head / mouth
    v.ell((0, 34, -4), (11, 6, 9), red, e=2.8); v.box((-7, 30, -14), (7, 36, -8), R2)
    v.box((-6, 31, -15), (6, 35, -9), K); v.box((-6, 33, -15.5), (6, 35, -11), W); v.box((-6, 31, -15.5), (6, 33, -11), W)
    v.paint(lambda c: (c.z < -13) & (c.x < 6) & (c.y > 31) & (c.y < 35) & ((np.floor(c.x) % 3 == 2) | (np.floor(c.y) == 33) & False), C('#c9d2e6')); v.box((0, 29, -15), (8, 31, -8), R3); v.box((0, 35, -16), (8, 37, -8), R3)
    # gold chain
    v.tube([(10, 31, -9), (6, 24, -14), (0, 20, -14)], 1.3, lambda c: pick((c.u*9) % 1 < .5, G, G2)); v.ell((0, 18, -13.5), (3.6, 3.6, 2), G); v.paint(lambda c: (np.abs(c.x) < 1) & (np.abs(c.y-18) < 3) & (c.z < -13) | (c.x < 3) & (np.abs(c.y-18) < 1) & (c.z < -13), C('#fff3a0'))
    # eyes on stalks
    v.tube([(5, 37, -5), (6, 42, -6), (6.5, 46, -6)], 2.2, R2, part='EyeL'); v.ell((7, 47, -6), (5, 4.6, 4.4), R, part='EyeL')
    v.stamp(['kkkkkk.', 'wwkkkkk', 'wyykwwk', 'wykkwwk', 'wyyyywk', '.wwwwk.'], dict(k=K, w=W, y=Y), 49, 0, 'z', x=3, part='EyeL'); v.fin([(1, 48), (12, 53), (13, 51), (2, 45)], R2, at=-11, thick=1.5, plane='z', part='EyeL')
    # arms
    v.ell((18, 31, 0), (7, 7, 6.6), red, part='ArmL'); v.ell((27, 31, 0), (8.6, 8, 7), lambda c: pick(c.y > 35, R3, red(c)), part='ArmL'); v.ell((36, 37, 0), (6.2, 8.5, 6), red, part='ArmL')
    v.box((30, 43, -6), (42, 46, 6), lambda c: pick(np.floor(c.y) == 44, HB, W), part='ArmL')
    for i in range(3): v.tube([(39, 31+i*5, 0), (45, 33+i*5, 0)], prof((0, 2), (1, .8)), CR, part='ArmL')
    v.ell((35, 50, 0), (7, 5, 5.4), red, part='ArmL')
    v.tube([(40, 50, 0), (44, 55, 0), (41, 61, 0), (37, 61, 0)], prof((0, 3.6), (.6, 3), (1, 1)), lambda c: pick(c.u > .62, CR, R), part='ArmL'); v.tube([(30, 51, 0), (28, 55, 0), (30, 60, 0), (34, 61, 0)], prof((0, 3), (.6, 2.6), (1, 1)), lambda c: pick(c.u > .62, CR, R), part='ArmL')
    # legs
    for i in range(3):
        z = -7+7*i; v.tube([(8, 10, z*.7), (17, 15, z), (23, 9, z*1.4), (24, 0, z*1.6)], prof((0, 3.6), (.35, 3.6), (.7, 2.8), (1, 1.2)), lambda c: pick(c.u > .8, CR, (c.u > .42) & (c.u < .5), R2, R), part=f'Leg{i}L')
    # barbell held through both claws (rides on the body so it never splits)
    v.joint('Bar', (0, 56, 0), (0, 0, 1), 0); v.box((-40, 54, -2), (40, 58, 2), lambda c: pick(np.floor(c.x/3) % 3 == 0, wd2, wd), part='Bar'); 
    rk = v.mixc(['#6c7598', '#8d97b5', '#aeb8d2'], .25, 5)
    v.G[:, :, :][(v.Pt == v.parts.index('Bar')) & False] = 0
    return v
def buff_crab_done():
    v = buff_crab(); rk = v.mixc(['#6c7598', '#8d97b5', '#aeb8d2'], .22, 5); mo = v.C('#38d13c')
    c = v.reg((-46, 44, -13), (46, 62, 13)); r = np.hypot(c.y-51, c.z)                       # boulder plates outside the claws
    v.put(c, (c.x > 39.9) & (c.x < 45.9) & (np.maximum(r, (np.abs(c.y-51)+np.abs(c.z))*.76) < 10.6), lambda c: pick((c.y > 57+2*noise(c.x, c.y*0, c.z, .3, 2)), mo, rk(c)), part='Bar')
    v.rig['ArmL']['amp'] = v.rig['ArmR']['amp'] = 0; v.rig['Bar']['parent'] = 'ArmL'
    return v.finish()

# ---------------------------------------------------------------- 2 CORAL REEF
def clownfish():
    v = Vox('Clownfish', .24, (-17, 17), (-17, 21), (-19, 24)); C = v.C
    O, O2, Y, W, K, P, P2 = C('#ff6a00'), C('#ff8f1f'), C('#ffc02e'), C('#ffffff'), C('#17131f'), C('#b03bff'), C('#ff5cf0', True)
    v.joint('FinL', (8, -2, -4), (0, .3, 1), 14, 1.3, mirror=True); go = swim(v, [6, 13], 7, 1.2)
    def body(c):
        z = c.z+.14*c.y*np.sign(c.y)*(c.z < 0); b = [(-7.5, 2.6), (3.5, 2.6), (12, 1.6)]; o = pick(c.y < -7, Y, c.y > 6.5, O, O2)
        for q, w in b: o = pick(np.abs(z-q) < w, W, np.abs(z-q) < w+1.3, K, o)
        return o
    v.ell((0, 0, -3), (9, 11.5, 14.5), body, e=2.5); v.tube([(0, 0, 6), (0, 0, 15)], prof((0, 7), (1, 3.4)), body)
    ray = lambda c: pick(c.e < 1.7, K, np.floor(c.q/2) % 2 == 0, O, O2); rz = lambda c: pick(c.e < 1.7, K, np.floor(c.p/2) % 2 == 0, O, O2)
    v.fin([(13, -3), (13, 3), (18, 9), (23, 10), (23.5, 0), (23, -10), (18, -9)], ray); v.fin([(-9, 9), (-6, 15), (0, 17), (4, 13), (7, 15), (12, 12), (11, 4), (0, 8)], rz); v.fin([(1, -8), (4, -15), (9, -15), (12, -9), (10, -4)], rz)
    v.fin([(-8, -9), (-6, -17), (-1, -16), (-2, -9)], rz, at=4, thick=1); v.fin([(7, -6), (15, -4), (16.5, 1), (15, 5), (7, 1)], lambda c: pick(c.e < 1.6, K, np.floor(c.q/2) % 2 == 0, O, O2), at=-1, slope=(-.35, 0), thick=1.3, plane='y', part='FinL')
    v.stamp(['.kkkkkk.', 'kkkkkkkk', 'kwwkkkkk', 'kwwkkkkk', 'kkkkkook', 'kkkkkook', '.kkkkkk.'], dict(k=K, w=W, o=C('#4a86ff')), 5, -15); v.stamp(['....k', 'kkkk.', 'rrr..'], dict(k=K, r=C('#c22a12')), -2, 0, 'z', out=1)
    for x, z, h in ((1, -8, 5), (4, -6, 4), (1, -4, 6), (4, -10, 4)): v.box((x-1, 8, z), (x+1, 11+h, z+2), P); v.box((x-1.01, 11+h, z-.01), (x+1.01, 13+h, z+2.01), P2)
    go(); return v.finish()

def shark_mouth(v, z0, zh, yh, up, dn, col, tooth, zc, L, half=99, step=22, big=()):
    """cut a wedge mouth from z0 (nose) back to the hinge zh, give the lower half to Jaw, add teeth"""
    top = lambda c: np.floor(yh+(zh-c.z)*up)+.0; bot = lambda c: np.floor(yh-(zh-c.z)*dn)+.0
    v.cut(lambda c: (c.z < zh) & (c.y < top(c)) & (c.y > bot(c)) & (c.x < half))
    v.repart(lambda c: (c.z < zh-1) & (c.y <= bot(c)), 'Jaw')
    v.paint(lambda c: (c.z < zh+2.5) & (c.z > zh-1) & (c.y < yh+9) & (c.y > yh-9) & (c.x < half-3.5), col)

def hammerhead():
    v = Vox('Hammerhead', .4, (-38, 38), (-18, 36), (-34, 40)); C = v.C
    B, B2, B3, W, W2, K, T, RD, Y = C('#0f8fe0'), C('#0a63bd'), C('#25c3f5'), C('#f2fbff'), C('#bfe3f2'), C('#0d1530'), C('#ffffff'), C('#e0143c'), C('#ffe11a', True)
    v.joint('Jaw', (0, -5, -8), (1, 0, 0), 4, .9); v.joint('FinL', (8, -3, -4), (0, 0, 1), 6, .8, mirror=True); go = swim(v, [9, 19, 28], 4.5, .8)
    hide = v.mixc(['#0a63bd', '#0f8fe0', '#25a8f0'], .14, 4, [.3, .8])
    def body(c): k = c.a if hasattr(c, 'a') else 0*c.x; return pick((k < -8+5*sin(c.z*.45)) | (k > 188-5*sin(c.z*.45)), W, (c.y > 7) & (np.floor(c.z/3) % 3 == 0), B2, hide(c))
    v.tube([(0, 1, -30), (0, 1, -20), (0, 2, -4), (0, 1, 14), (0, 2, 32)], lambda u: (prof((0, 6), (.2, 8), (.45, 9.8), (.75, 5), (1, 2.2))(u), prof((0, 5.5), (.2, 8), (.45, 10.5), (.75, 5.6), (1, 2.6))(u)), body, e=2.5)
    v.tube([(0, 3, -29), (14, 3, -29), (26, 3.4, -25), (29, 3.6, -24)], lambda u: (prof((0, 6), (.6, 5), (1, 5.4))(u), prof((0, 4.6), (.6, 3.8), (1, 4.6))(u)), lambda c: pick(c.y < 1, W, hide(c)), e=3)
    for i in range(6): v.box((1+i*4, 2, -35+i*.85), (3.6+i*4, 5, -28), B3)
    v.box((27, 0, -29), (32, 8, -19), B2); v.stamp(['.kkkkkkk.', 'kkkkkkkkk', 'kyykkyyyk', 'kyyykyyyk', '.kyykyyk.', '..kkkkk..'], dict(k=K, y=Y), 7, -28); v.fin([(-31, 11), (-17, 7), (-17, 9), (-31, 14)], B2, at=30, thick=2.6)
    # mouth under the hammer
    v.box((-7, -13, -27), (7, -2, -8), W); v.ell((0, -9, -17), (8, 6, 11), W, e=3)
    v.cut(lambda c: (c.x < 6) & (c.y < -3-(c.z+27)*.0) & (c.y > -9+(c.z+27)*.2) & (c.z < -9)); v.cut(lambda c: (c.y < -3) & (c.y > -9+(c.z+27)*.2) & (c.z < -11)); v.paint(lambda c: (c.y < -1) & (c.y > -11) & (c.z > -28) & (c.z < -6) & (c.x < 6), RD)
    v.repart(lambda c: (c.y < -9+(c.z+27)*.2) & (c.z < -9) & (c.z > -30), 'Jaw')
    for x in (1.5, 4.5, 7): [v.box((x-1.4, -7, z), (x+.6, -3, z+1.7), T) for z in ((-26, -23) if x < 6 else (-25, -21.5, -18, -14.5))]; [v.box((x-1.4, -9.5, z+1), (x+.6, -6.4, z+2.7), T, part='Jaw') for z in ((-26,) if x < 6 else (-25, -21.5, -18))]
    v.paint(lambda c: (c.x > 5) & (np.abs(c.y-1) < 5) & (np.floor(c.z) % 3 == 0) & (c.z > -14) & (c.z < -5), K)
    f = lambda c: pick(c.e < 2, B2, np.floor((c.p+c.q)/5) % 2 == 0, B, C('#0d7ad0'))
    v.fin([(-6, 9), (2, 26), (7, 28), (7, 20), (9, 8)], f, thick=2); v.fin([(28, 2), (34, 20), (39, 22), (37, 8), (34, 1)], f, thick=1.6); v.fin([(29, 3), (33, -10), (38, -11), (35, 1)], f, thick=1.6); v.fin([(18, 4), (22, 11), (25, 11), (25, 4)], f, thick=1); v.fin([(16, -2), (20, -8), (24, -8), (23, -1)], f, thick=1)
    v.fin([(6, -10), (24, 0), (30, 5), (22, 5), (7, 3)], lambda c: pick(c.e < 2, B2, B), at=1, slope=(-.42, 0), thick=1.8, plane='y', part='FinL')
    # neon reef on its back
    cs = [('#ff2f8e', '#ff3f9a'), ('#ff9a00', '#ffb52e'), ('#8f2bff', '#a44bff'), ('#12c79a', '#2affc4')]
    for i, (x, z) in enumerate(((3, -16), (7, -12), (1, -10), (6, -7), (3, 9), (4, 13), (1, 15), (8, -16))):
        a, b = C(cs[i % 4][0]), C(cs[i % 4][1], True); h = [6, 3, 11, 2, 5, 2, 8, 3][i]; y = 8 if z < 9 else 5; v.box((x-1, y-4, z-1), (x+1, y+h, z+1), a); v.box((x-1, y+h, z-1), (x+1, y+h+2, z+1), b)
        if i % 2 == 0: v.box((x+1, y+h-4, z-1), (x+3, y+h-2, z+1), a); v.box((x+3, y+h-4, z-1), (x+5, y+h, z+1), a); v.box((x+3, y+h, z-1), (x+5, y+h+1, z+1), b)
    go(); return v.finish()

# ---------------------------------------------------------------- 3 KELP FOREST
def kelp_bass():
    v = Vox('KelpBass', .25, (-16, 16), (-16, 22), (-22, 26)); C = v.C
    G, G2, L, CR, K, W, O, A = C('#5fae1e'), C('#3c8420'), C('#b6f03c'), C('#fff0a0'), C('#17131f'), C('#ffffff'), C('#ff9d00'), C('#17c45a')
    v.joint('FinL', (8, -2, -5), (0, .3, 1), 14, 1.2, mirror=True); v.joint('Jaw', (0, -4, -12), (1, 0, 0), 6, 1.1); go = swim(v, [6, 14], 7, 1.1)
    body = lambda c: pick(c.y < -4, CR, (c.y > 1) & (np.floor(c.z/4) % 2 == 0) & (noise(c.x, c.y, c.z, .3, 2) > .4), G2, (c.y > 7), G2, np.abs(c.y+2.5) < 1.2, L, G)
    v.ell((0, 0, -4), (8.6, 11, 15), body, e=2.5); v.tube([(0, 0, 6), (0, 0, 17)], prof((0, 7.4), (1, 3.4)), body)
    v.ell((0, -6, -13), (7.4, 4.4, 9.5), CR, e=2.8); v.cut(lambda c: (c.z < -12) & (c.y < -3) & (c.y > -6)); v.paint(lambda c: (c.z < -11) & (c.y < -1) & (c.y > -8) & (c.x < 5) & (c.z > -20), C('#c8203a')); v.repart(lambda c: (c.y < -5.9) & (c.z < -11), 'Jaw')
    r = lambda c: pick(c.e < 1.5, L, np.floor(c.p/2) % 2 == 0, G2, G); r2 = lambda c: pick(c.e < 1.5, L, np.floor(c.q/2) % 2 == 0, G2, G)
    v.fin([(-9, 8), (-9, 13), (-7, 11), (-6, 17), (-4, 13), (-3, 19), (-1, 14), (0, 19), (2, 13), (3, 17), (6, 12), (12, 14), (12, 4)], r); v.fin([(15, -3), (15, 3), (20, 9), (25, 10), (22, 0), (25, -10), (20, -9)], r2); v.fin([(2, -8), (5, -14), (10, -14), (12, -5)], r)
    v.fin([(7, -7), (14, -4), (15.5, 2), (7, 0)], r2, at=0, slope=(-.35, 0), thick=1.3, plane='y', part='FinL')
    v.stamp(['.kkkkk.', 'koooook', 'kowwkok', 'kowwkok', 'kokkkok', 'koooook', '.kkkkk.'], dict(k=K, w=W, o=O), 7, -14)
    for z, h in ((-2, -12), (4, -8)):                                                                 # kelp wrapped around it
        c = v.reg((-16, h, z), (16, 14, z+3)); sh = np.zeros_like(c.y, bool); F = v.G[c.sl] > 0
        for a in (0, 1, 2):
            q = np.zeros_like(F); 
            if a == 0: q[1:] |= F[:-1]; q[:-1] |= F[1:]
            if a == 1: q[:, 1:] |= F[:, :-1]
            sh |= q
        v.put(c, sh & ~F & (c.y > h) & (c.z > z) & (c.z < z+3) & (c.y < 13), lambda c: pick(np.floor(c.y/2) % 2 == 0, A, C('#0fa048')))
        for y in (6, -1, -6): v.fin([(z, y), (z+5, y+1), (z+9, y-3), (z+3, y-3)], A, at=8.4 if abs(y) < 5 else 7, thick=1.2)
    go(); return v.finish()

def kelp_dragon():
    v = Vox('KelpDragon', .4, (-30, 30), (0, 78), (-46, 66)); C = v.C
    G, G2, G3, L, A, A2, K, W, RD, N = C('#0fb04a'), C('#0a7a3f'), C('#3bdc4a'), C('#b8ff3c'), C('#ffb800'), C('#ffe04a'), C('#0c1f1c'), C('#ffffff'), C('#d81840'), C('#5dffc8', True); Y = C('#fff02a', True)
    P = curve([(0, 48, -31), (0, 41, -24), (0, 28, -17), (0, 22, -5), (0, 27, 10), (0, 28, 24), (0, 19, 36), (0, 18, 48), (0, 27, 60)]); U = [.42, .55, .68, .80]
    par = 'Body'
    for i, u in enumerate(U): par = v.joint(f'Seg{i+1}', P(u), (0, 1, 0), 3.5+i, .5, -.8*i, par)
    v.joint('Head', P(.03), (1, 0, 0), 3, .5); v.joint('Jaw', (0, 47, -31), (1, 0, 0), 4, .5, .5, 'Head')
    part = lambda u: np.array(['Body', 'Seg1', 'Seg2', 'Seg3', 'Seg4'])[np.searchsorted(U, u)]
    rad = prof((0, 6), (.15, 7), (.32, 10), (.55, 8.6), (.78, 5.4), (1, 2))
    sc = lambda c: (np.floor(c.u*34+np.floor(np.abs(c.a-90)/26)*.5) % 2 == 0)
    body = lambda c: pick((c.a < -42) | (c.a > 222), pick(np.floor(c.u*44) % 2 == 0, A, A2), np.abs(c.a-90) < 24, G2, (np.abs(np.abs(c.a-90)-78) < 9) & (np.floor(c.u*40) % 3 != 0), N, sc(c), G, G3)
    v.tube(P, rad, body, e=2.4, part=part)
    leaf = lambda c: pick(c.e < 1.5, L, G3)
    for i in range(15):                                                                               # leaf sail along the spine
        u = .1+i*.062; p = P(u); r = float(rad(u)); h = 11*math.sin(pi*(.22+.7*i/15))+2; z, y = p[2], p[1]+r-2; v.fin([(z-3, y-1), (z+.5, y+h*.55), (z+5, y+h), (z+5, y+h*.4), (z+4, y-1)], leaf if i % 2 else (lambda c: pick(c.e < 1.5, G3, G)), thick=1, part=str(part(np.array(u))))
    for i in range(6):                                                                                # side fronds
        u = .3+i*.1; p = P(u); r = float(rad(u)); x = r-2; w = 14-i*1.4; v.fin([(x, p[2]-3), (x+w*.6, p[2]), (x+w, p[2]+7), (x+w*.45, p[2]+6), (x, p[2]+3)], leaf, at=p[1]+1-.12*x, slope=(.2, 0), thick=1, plane='y', part=str(part(np.array(u))))
    for u, nm, z1 in ((.3, 'LegL', -15), (.6, 'HindL', 24)):                                                # legs, claws
        p = P(u); v.joint(nm, (7, p[1]-3, p[2]), (1, 0, 0), 3, .5, 0 if nm == 'LegL' else 2, str(part(np.array(u))), mirror=True); v.tube([(6, p[1]-1, p[2]), (12, p[1]-7, p[2]+1), (13, 9, p[2]-3), (13, 3, p[2]-5)], prof((0, 6.4), (.4, 5), (.75, 3.4), (1, 3.6)), lambda c: pick((c.u > .2) & (c.u < .55) & (np.floor(c.y/3) % 2 == 0), G3, G), part=nm)
        for x in (9.5, 13, 16.5): v.box((x-1.5, 0, p[2]-10), (x+1.5, 4, p[2]-3), G2, part=nm); v.box((x-1, 0, p[2]-13), (x+1, 2, p[2]-9), A2, part=nm)
        v.fin([(p[2]-1, 12), (p[2]+9, 19), (p[2]+5, 9)], leaf, at=13, thick=1, part=nm)
    # head
    H = 'Head'; v.ell((0, 52, -34), (10, 8.6, 9), lambda c: pick(c.y > 57, G2, G), e=2.9, part=H); v.box((-7, 48, -46), (7, 55, -36), G, part=H); v.box((-5, 55, -45), (5, 57, -36), G2, part=H); v.box((3, 54, -46), (7, 57, -42), G3, part=H); v.box((4, 54, -47), (6, 56, -45), K, part=H)
    v.box((-7, 46, -46), (7, 48.5, -30), RD, part=H); v.box((-6, 40, -45), (6, 44, -29), A, part='Jaw'); v.box((-5, 43, -44), (5, 44.9, -29), RD, part='Jaw'); v.box((-7, 40, -34), (7, 47, -28), G2, part='Jaw')
    for i in range(5): z = -45.5+i*3; v.box((5, 43 if i in (0, 2) else 44, z), (7, 48, z+2), W, part=H); v.box((4, 44, z+1.2), (6, 46.4, z+2.8), W, part='Jaw')
    for x in (1, 3.6): v.box((x-1, 44, -46), (x+.8, 48, -44), W, part=H)
    v.stamp(['kkkkk...', 'kyykkkkk', 'kyyykyyk', '.kyykyyk', '..kkkkk.'], dict(k=K, y=Y), 56, -41, part=H); v.fin([(-44, 56), (-30, 63), (-28, 60), (-43, 54)], A, at=9, thick=2, part=H)
    v.tube([(5, 58, -32), (8, 66, -28), (13, 71, -26), (13, 78, -30)], prof((0, 2.2), (1, 1.3)), lambda c: pick(np.floor(c.u*10) % 3 == 0, A2, A), part=H); v.tube([(8, 66, -28), (5, 71, -32), (5, 75, -34)], 1.3, A2, part=H); v.tube([(12, 70, -26), (19, 73, -23), (20, 77, -22)], 1.3, A2, part=H)
    for i, (y, z, w, l) in enumerate(((59, -30, 6, 12), (55, -29, 9, 15), (50, -28, 9.5, 14), (45, -26, 8, 10))): v.fin([(w-4, z-2), (w+l*.55, z+5), (w+l*.8, z+l), (w+2, z+l*.8), (w-4, z+7)], leaf if i % 2 else (lambda c: pick(c.e < 1.5, L, G)), at=y, slope=(.25, 0), thick=1.2, plane='y', part=H)
    v.tube([(6, 50, -45), (13, 52, -46), (19, 46, -41), (23, 36, -36)], .9, A2, part=H); v.box((-2, 59, -41), (2, 64, -37), N, part=H); v.box((-1, 64, -40), (1, 67, -38), N, part=H)
    e = P(1); [v.fin([(e[2]-3, e[1]-1), (e[2]+a, e[1]+b), (e[2]+2, e[1]+2)], leaf, thick=1.4, part='Seg4') for a, b in ((-5, 14), (3, 16), (6, 9))]
    return v.finish()

# ---------------------------------------------------------------- 4 DEEP BLUE
def tuna():
    v = Vox('Tuna', .27, (-15, 15), (-18, 20), (-24, 30)); C = v.C
    N, B, S, S2, Y, K, W, CY = C('#1238b8'), C('#0f5cf0'), C('#e6f2ff'), C('#b4cdee'), C('#ffd400'), C('#17131f'), C('#ffffff'), C('#19e0ff', True)
    v.joint('FinL', (8, -1, -4), (0, .3, 1), 8, 1.4, mirror=True); go = swim(v, [6, 14, 21], 5, 1.5)
    body = lambda c: pick((np.floor(c.y) == 1) & (c.z > -8), CY, c.y > 5.5, N, c.y > 1, B, c.y > -5, S, S2)
    v.tube([(0, 0, -21), (0, 0, -12), (0, 0, 0), (0, 0, 14), (0, 0, 25)], lambda u: (prof((0, 3.2), (.16, 6.6), (.42, 8.8), (.75, 4.6), (1, 1.8))(u), prof((0, 3.6), (.16, 8), (.42, 11), (.75, 5.6), (1, 2))(u)), body, e=2.4)
    f = lambda c: pick(c.e < 1.4, C('#0c2688'), N); y = lambda c: pick(c.e < 1.2, C('#ffef6a'), Y)
    v.fin([(-8, 8), (-5, 18), (-1, 14), (3, 13), (3, 7)], f); v.fin([(4, 7), (12, 18), (14, 17), (10, 5)], y); v.fin([(4, -7), (12, -17), (14, -16), (10, -4)], y)
    v.fin([(22, 0), (28, 14), (30, 15), (28, 0), (30, -15), (28, -14)], f, thick=1.2); v.box((0, -1, 20), (4, 1, 27), N)
    for z, h in ((14, 6), (17, 5), (20, 4)): v.box((-1, h-3, z), (1, h+1, z+2), Y); v.box((-1, -h-1, z), (1, -h+3, z+2), Y)
    v.fin([(7, -7), (15, 6), (14, 9), (7, -1)], f, at=-1, slope=(-.25, 0), thick=1.3, plane='y', part='FinL')
    v.stamp(['.kkkkk.', 'kwwwwwk', 'kwkkkkk', 'kwkwwkk', 'kwkwwkk', 'kwkkkkk', '.kkkkk.'], dict(k=K, w=W), 5, -18); v.paint(lambda c: (c.z < -16) & (np.floor(c.y) == -3), K)
    go(); return v.finish()

def megalodon():
    v = Vox('Megalodon', .52, (-40, 40), (-26, 44), (-46, 60)); C = v.C
    D, D2, D3, W, W2, K, CY, CY2, RD, RD2, ST, ST2, WD, WD2 = C('#2a3566'), C('#1b2348'), C('#3d4c8c'), C('#eaf1ff'), C('#b3c2e6'), C('#0a0d1c'), C('#19f0ff', True), C('#0a7fd0'), C('#e01040'), C('#8c0a34'), C('#7d8bb8'), C('#5c6997'), C('#c2752e'), C('#8f4f1c')
    v.joint('Jaw', (0, -5, -14), (1, 0, 0), 3.5, .5); v.joint('FinL', (13, -7, -6), (0, 0, 1), 5, .5, mirror=True); go = swim(v, [14, 28, 41], 4, .5)
    hide = v.mixc(['#1b2348', '#2a3566', '#3d4c8c'], .1, 6, [.3, .78]); arm = v.mixc(['#5c6997', '#7d8bb8', '#97a5d0'], .3, 2)
    def body(c):
        aa = np.abs(c.a-90); w = 7*sin(c.z*.33)+4*sin(c.z*.77); vein = (np.abs(aa-66-w) < 4) & (c.z > -6) & (c.z < 38) | (np.abs(aa-74+w*.8) < 3.4) & (c.z > 4) & (c.z < 26)
        return pick(vein, CY, (aa > 98+4*sin(c.z*.5)), pick(noise(c.x, c.y, c.z, .15, 1) > .66, W2, W), hide(c))
    v.tube([(0, 6, -43), (0, 4, -34), (0, 2, -14), (0, 2, 12), (0, 3, 34), (0, 5, 48)], lambda u: (prof((0, 5), (.1, 11), (.3, 15.5), (.5, 15), (.78, 7), (1, 3))(u), prof((0, 5), (.1, 10), (.3, 15.5), (.5, 16), (.78, 7.6), (1, 3.4))(u)), body, e=2.6)
    v.ell((0, -9, -25), (13.6, 13.5, 17), lambda c: pick(c.y < -4, W, hide(c)), e=2.9); v.ell((0, 6, -32), (12.5, 8, 14), lambda c: pick(c.y < 2, W, hide(c)), e=2.9)
    # armour plates on the back
    c = v.reg((-14, 8, -40), (14, 22, 34)); F = v.G[c.sl] > 0; sh = np.zeros_like(F); sh[:, 1:] |= F[:, :-1]; sh[1:] |= F[:-1]; sh[:-1] |= F[1:]; pl = (np.floor(c.z/7) % 2 == 0) & (c.x < 10-np.abs(np.floor(c.z/7))*.35) & (c.y > 9); v.put(c, sh & ~F & pl, arm)
    # mouth
    ty = lambda z: np.floor(-4+np.clip(-12-z, 0, 99)*.2); by = lambda z: np.floor(-7-np.clip(-12-z, 0, 99)*.34)
    v.cut(lambda c: (c.z < -11) & (c.y < ty(c.z)) & (c.y > by(c.z))); v.repart(lambda c: (c.z < -13) & (c.y < by(c.z)), 'Jaw')
    c = v.reg(v.lo+1, v.lo+np.array(v.n)-1); G = v.G[c.sl]; near = np.zeros_like(G, bool); e = (G == 0) & (c.z < -11) & (c.y < ty(c.z)) & (c.y > by(c.z)) & (c.x < 10.5)
    for q in (1, -1): near |= np.roll(e, q, 1) | np.roll(e, q, 2)
    v.put(c, near & (G > 0) & (c.z > -41), lambda c: pick(c.z > -16, RD2, c.x < 5, RD, C('#b80d3a')), only=True)
    zs = [-15-i*4 for i in range(6)]; v.lip(ty, -1, zs, 5, C('#ffffff'), RD, 'Body', 3, [1, 5], (2, 5)); v.lip(by, 1, [z-2 for z in zs], 4, C('#fffbe0'), RD, 'Jaw', 3, [1, 5], (1, 4))
    v.box((3, 7, -46.5), (5, 9, -42), K)
    # eyes
    v.stamp(['kkkkk.....', 'kkkkkkkkk.', 'kcckkkcckk', 'kccckkccck', '.kccckccck', '..kccccck.', '...kkkkk..'], dict(k=K, c=CY), 9, -32); v.fin([(-36, 10), (-19, 15), (-18, 11), (-35, 7)], ST2, at=12.6, thick=2.6)
    v.paint(lambda c: (c.x > 11) & (c.y > -4) & (c.y < 5) & (np.floor(c.z/2) % 2 == 0) & (c.z > -12) & (c.z < -2), K)
    f = lambda c: pick((np.abs(c.e-5) < .8) & (np.floor((c.p-c.q)/4) % 3 != 0), CY2, c.e < 2.4, D2, D)
    v.fin([(-12, 14), (2, 37), (10, 42), (9, 30), (13, 12)], f, thick=2.6); v.fin([(44, 4), (52, 26), (60, 34), (57, 16), (53, 3)], f, thick=2.2); v.fin([(45, 6), (50, -14), (58, -18), (54, 4)], f, thick=2.2); v.fin([(28, 8), (34, 17), (38, 17), (38, 6)], f, thick=1.5); v.fin([(26, -3), (32, -12), (37, -12), (36, 0)], f, thick=1.5)
    v.fin([(11, -16), (30, 0), (39, 10), (28, 9), (11, 5)], f, at=-1, slope=(-.4, 0), thick=2.4, plane='y', part='FinL')
    # broken harpoons
    v.tube([(6, 14, -4), (9, 24, 1), (12, 34, 6)], 1.2, WD, m=False); v.box((8, 22, -1), (12, 25, 3), C('#ffcf5a'), m=False); v.tube([(-7, 14, 12), (-10, 22, 16), (-13, 29, 20)], 1.2, WD, m=False); v.box((-12, 21, 14), (-8, 24, 18), C('#ffcf5a'), m=False)
    go(); return v.finish()

# ---------------------------------------------------------------- 5 SHIPWRECK
def rusty_piranha():
    v = Vox('RustyPiranha', .25, (-17, 17), (-18, 26), (-23, 24)); C = v.C
    R, R2, O, M, M2, K, T, G, GR, CU = C('#e0521a'), C('#a5300f'), C('#ff8a1f'), C('#8fa3c0'), C('#66789a'), C('#1a1018'), C('#fff6d8'), C('#ff1f1f', True), C('#4dffb0', True), C('#1fc9a0')
    v.joint('FinL', (9, -3, -3), (0, .3, 1), 14, 1.8, mirror=True); v.joint('Jaw', (0, -6, -8), (1, 0, 0), 7, 1.8); go = swim(v, [7, 14], 8, 1.8)
    pan = lambda c: (np.floor((c.z+30)/7)*7+np.floor((c.y+30)/7)*3) % 5; seam = lambda c: (np.floor(c.z+30) % 7 == 0) | (np.floor(c.y+30) % 7 == 0)
    body = lambda c: pick(seam(c), R2, pan(c) == 0, M, pan(c) == 2, O, pan(c) == 3, pick(noise(c.x, c.y, c.z, .3, 4) > .55, CU, R), R)
    v.ell((0, 1, -4), (10, 13.5, 14), body, e=2.6); v.tube([(0, 0, 6), (0, 0, 15)], prof((0, 8.4), (1, 3.4)), body)
    v.ell((0, -8, -11), (10, 6, 10.5), lambda c: pick(np.floor(c.z) % 4 == 0, M2, M), e=3); v.cut(lambda c: (c.z < -8) & (c.y > -7) & (c.y < -1)); v.paint(lambda c: (c.z > -10) & (c.z < -5) & (c.y > -10) & (c.y < 1) & (c.x < 8), K); v.repart(lambda c: (c.y < -6.9) & (c.z < -7), 'Jaw')
    for i in range(5):
        z = -18.6+i*2.6; w = [6.4, 8.2, 9.2, 9.6, 9.8][i]; v.box((w-2, -8, z), (w, -3 if i % 2 else -1, z+1.8), T if i != 2 else C('#ffc400'), part='Jaw'); v.box((w-2.4, -4, z+1), (w-.6, 0, z+2.6), T)
    for x in (1.4, 4.4): v.box((x-1.3, -8, -21), (x+.7, -2, -19), T, part='Jaw'); v.box((x-1.3, -4, -18), (x+.7, 0, -16), T)
    v.stamp(['kkkk...', 'kkkkkkk', 'kgkkkkk', 'kggkggk', 'kgggggk', '.kgggk.', '..kkk..'], dict(k=K, g=G), 9, -15); v.fin([(-18, 7), (-6, 12), (-5, 9), (-17, 4)], M2, at=9, thick=2)
    r = lambda c: pick(np.floor(c.p/2) % 3 == 0, M2, c.e < 1.5, O, R2); r2 = lambda c: pick(np.floor(c.q/2) % 3 == 0, M2, c.e < 1.5, O, R2)
    v.fin([(-3, 11), (0, 20), (4, 17), (6, 19), (9, 13), (10, 5)], r); v.fin([(13, -3), (13, 3), (19, 11), (23, 12), (20, 4), (23, 1), (20, -4), (23, -11), (19, -11)], r2); v.fin([(1, -10), (5, -17), (10, -16), (10, -5)], r); v.fin([(8, -6), (15, -2), (16, 4), (8, 1)], r2, at=1, slope=(-.4, 0), thick=1.3, plane='y', part='FinL')
    v.box((9, -4, 0), (11.5, 4, 6), M); [v.box((11, y, z), (12.5, y+1.4, z+1.4), O) for y in (-3, 2) for z in (.6, 4)]
    v.box((-2, 12, -8), (2, 19, -4), M2); v.box((-3, 18, -9), (3, 21, -3), M); v.box((-2, 21, -8), (2, 22, -4), GR); v.box((-1, 22, -6), (1, 24, -4), GR)
    go(); return v.finish()

def ghost_kraken():
    v = Vox('GhostKraken', .46, (-46, 46), (0, 92), (-40, 34)); C = v.C
    P, P2, P3, PK, CY, CY2, K, W, T = C('#5a1fe0'), C('#3a0fa8'), C('#8a3cff'), C('#ff7ae0'), C('#2affe0', True), C('#12b8c8'), C('#120826'), C('#ffffff'), C('#fff6d8'); OR = C('#ffb01f', True)
    skin = v.mixc(['#3a0fa8', '#5a1fe0', '#8a3cff'], .11, 3, [.3, .76])
    # arms first, so the head sits on top of them
    def arm(k, pts, r=5.4, amp=3, m=True, cut=(.34, .66)):
        f = curve(pts); par = 'Body'; nm = []
        for i, u in enumerate((.1, *cut)):
            par0 = par; par = f'A{k}{i}L'; v.joint(par, f(u), (0, 1, .3), amp*(.6+.4*i), .45, k*.9-i*.8, par0, mirror=True) if m else None; nm.append(par)
        def col(c): under = (c.a < -48) | (c.a > 228); s = (c.u*13) % 1; return pick(under & (s < .5) & (np.abs(np.abs(c.a-90)-180) < 34), CY, under, CY2, (c.u*7) % 1 < .16, PK, np.abs(c.a-90) < 26, P2, skin(c))
        v.tube(f, prof((0, r), (.45, r*.72), (1, 1.7)), col, part=lambda u: np.where(u < cut[0], nm[0], np.where(u < cut[1], nm[1], nm[2])), N=130); return nm[2]
    arm(0, [(5, 16, -6), (12, 7, -18), (20, 4, -29), (30, 7, -32), (33, 15, -27), (27, 17, -24)]); arm(1, [(9, 16, 0), (22, 7, -3), (36, 4, 2), (43, 9, -4), (39, 17, -8), (34, 14, -7)]); arm(2, [(7, 16, 8), (18, 6, 17), (31, 4, 25), (41, 8, 23), (41, 16, 18)])
    a3 = arm(3, [(10, 20, -3), (24, 16, -8), (34, 26, -10), (31, 41, -11), (35, 54, -12), (42, 58, -12)], 5.2, 2.5)
    # head
    v.ell((0, 22, 0), (15, 11, 13), skin, e=2.6); v.tube([(0, 24, 0), (0, 38, 2), (0, 52, 5), (0, 63, 9)], lambda u: (prof((0, 14), (.35, 17), (.75, 14), (1, 8))(u), prof((0, 12.5), (.35, 14.5), (.75, 12.5), (1, 8))(u)), skin, e=2.6, up=(0, 0, -1))
    v.paint(lambda c: (c.z < -4) & (c.y > 40) & (c.y < 58) & ((c.x < 1) | (np.abs(c.y-46-c.x*1.1) < 1) & (c.x < 8) | (np.abs(c.y-52-c.x*1.1) < 1) & (c.x < 5) | (np.abs(c.y-41-c.x*1.1) < 1) & (c.x < 8)), CY)
    v.paint(lambda c: (c.y > 28) & (c.z > 4) & (noise(c.x, c.y, c.z, .28, 5) > .68), PK)
    v.fin([(9, 50), (24, 54), (31, 63), (20, 61), (8, 60)], lambda c: pick(c.e < 1.6, PK, P3), at=6, thick=1.5, plane='z')
    # face: angry neon eyes, brow, round maw
    v.box((3, 24, -16), (13, 34, -8), P2); v.stamp(['kkkk........', 'koookkkk....', 'kooooooookkk', 'koooookkoook', '.kooookkoook', '..kkoooooook', '....kkkkkkk.'], dict(k=K, o=OR), 34, 0, 'z', x=2, out=2); v.fin([(0, 33), (6, 35), (18, 42), (19, 38), (6, 32), (0, 30)], P2, at=-15, thick=2.4, plane='z')
    c = v.reg((-9, 12, -20), (9, 26, -8)); r = np.maximum(c.x, np.abs(c.y-19)); d = np.hypot(c.x, c.y-19); v.put(c, (d < 8.4) & (c.z > -17) & (c.z < -8), P3); v.put(c, (d < 6.4) & (c.z > -17) & (c.z < -8), K); ang = np.degrees(np.arctan2(c.y-19, c.x))/30; v.put(c, (d < 6.6) & (d > 2.4+4.2*np.abs(ang % 1-.5)*1.6) & (c.z > -18) & (c.z < -14), T)
    # anchor on the right arm, ghost lantern on the left
    S, S2, GD, GD2 = C('#8fa3c0'), C('#5f7196'), C('#ffc400'), C('#d18a00'); A, B = a3, a3.replace('L', 'R')
    v.tube([(41, 57, -12), (41, 50, -12)], 1.3, S2, m=False, part=A); v.box((39.5, 26, -13.5), (42.5, 50, -10.5), S, m=False, part=A); v.box((35, 44, -13), (46, 47, -11), C('#c2752e'), m=False, part=A); v.fin([(34, 34), (36, 26), (41, 23), (46, 27), (46, 34), (43, 30), (39, 30)], S, at=-12, thick=1.6, plane='z', m=False, part=A)
    v.tube([(-41, 57, -12), (-41, 51, -12)], 1.3, S2, m=False, part=B); v.box((-45, 49, -16), (-37, 51, -8), GD, m=False, part=B); v.box((-44, 41, -15), (-38, 49, -9), CY, m=False, part=B); v.box((-45, 39, -16), (-37, 41, -8), GD, m=False, part=B); [v.box((x, 41, z), (x+1, 49, z+1), GD2, m=False, part=B) for x in (-45, -38) for z in (-16, -9)]; v.box((-42, 37, -13), (-40, 39, -11), GD2, m=False, part=B)
    # the pirate ship it wears as a crown
    w1, w2, w3 = C('#b0602a'), C('#8a4418'), C('#d68038'); pl = lambda c: pick(np.floor(c.y) % 3 == 0, w2, np.floor(c.z/6+c.y) % 3 == 0, w3, w1)
    c = v.reg((-11, 58, -16), (11, 76, 26)); hw = 9.5*np.sqrt(np.clip((c.z+16)/14, 0, 1))-np.clip(66-c.y, 0, 9)*.7; inside = (c.x < hw) & (c.y > 58) & (c.y < 71+np.clip(c.z-14, 0, 1)*4+(c.z < -8)*2) & (c.z < 25); deck = (c.y > 68) & (c.x < hw-1.6) & (c.z < 14.5) & (c.z > -12); v.put(c, inside & ~deck, pl); v.put(c, inside & ~deck & (c.x > hw-1.4) & (np.floor(c.y) == 69), GD)
    [v.box((0, 63, z), (12, 66, z+3), K) for z in (-2, 5, 12)]; v.box((-6, 71, 25), (6, 74, 26), CY); v.box((-10, 75, 14), (10, 76.5, 26), GD)
    v.box((-1.5, 66, 0), (1.5, 91, 3), w2, m=False); v.box((-11, 87, 0), (11, 89, 2), w1); v.box((-9, 74, 0), (9, 75.5, 2), w1)
    sail = ['ssssssssssssssssssss', 'ssssssssssssssssssss', 'ssssskkkkkkkkkksssss', 'sssskkkkkkkkkkkkssss', 'sssskcckkkkkkcckssss', 'sssskccckkkkccckssss', 'sssskkkkkkkkkkkkssss', 'ssssskkkkcckkkksssss', 'ssssssskkkkkksssssss', 'sssssskkskkskkssssss', '.sssssssssssssssss..', '..ss.sssssss.ssss...']
    for j, row in enumerate(sail): [v.box((-10+i, 86-j, -1), (-9+i, 87-j, 1), C('#efe6ff') if q == 's' else (CY if q == 'c' else K), m=False) for i, q in enumerate(row) if q != '.']
    v.tube([(0, 70, -13), (0, 76, -22)], 1.2, w2)
    return v.finish()

ALL = [('Shallows', 'Common', shrimp), ('Shallows', 'Legendary', buff_crab_done), ('Coral Reef', 'Common', clownfish), ('Coral Reef', 'Legendary', hammerhead),
       ('Kelp Forest', 'Common', kelp_bass), ('Kelp Forest', 'Secret', kelp_dragon), ('Deep Blue', 'Common', tuna), ('Deep Blue', 'Secret', megalodon),
       ('Shipwreck Graveyard', 'Common', rusty_piranha), ('Shipwreck Graveyard', 'Legendary', ghost_kraken)]
