"""Body kit for the creature catalogue: one builder per body type plus parts to bolt on. Same rules as creatures.py: -z is the nose, blocks are studs."""
import random
from vox import *
from creatures import swim as _swim, pick
def swim(v, *a, **k): v.go = _swim(v, *a, **k); return v.go
def h2(a, b, s=0): v = np.sin(np.asarray(a, float)*127.1+np.asarray(b, float)*311.7+s*74.7)*43758.5453; return v-np.floor(v)
K_, W_ = '#17131f', '#ffffff'
EYES = dict(round=['.kkkk.', 'kwwkkk', 'kwwkkk', 'kkkkkk', 'kkkkik', '.kkkk.'], angry=['kk....', 'kkkk..', 'kiikkk', 'kiwkik', '.kiiik', '..kkk.'], wide=['.kkkk.', 'kwwwwk', 'kwkkwk', 'kwkkwk', 'kwwwwk', '.kkkk.'], glow=['.kkkk.', 'kiiiik', 'kiwwik', 'kiwwik', 'kiiiik', '.kkkk.'], sleepy=['.kkkk.', 'kkkkkk', 'kkkkkk', 'kwkkwk', 'kiiiik', '.kkkk.'], small=['.kk.', 'kwkk', 'kkkk', '.kk.'], tiny=['kw', 'kk'],
            fierce=['kkk......', 'kkkkkk...', 'kiiikkkk.', 'kiiiikkkk', '.kiiwkkik', '..kiiiiik', '...kkkkk.'], big=['..kkkkk..', '.kwwwkkk.', 'kwwwwkkkk', 'kwwwkkkkk', 'kkkkkkkkk', 'kkkkkkwkk', '.kkkkkkk.', '..kiiik..'], x=['k....k', '.k..k.', '..kk..', '..kk..', '.k..k.', 'k....k'])
class KVox(Vox):
    def tube(v, pts, r, col, **k):
        if 'up' not in k:                                     # upright tubes need a sideways reference, or they come out flat
            f = pts if callable(pts) else curve(pts); a, b = f(0.0), f(1.0); d = np.abs(b-a)
            if d[1] > 4*max(d[0], d[2]): k['up'] = (0, 0, 1)
        return Vox.tube(v, pts, r, col, **k)
def new(name, size, r=(48, 60, 80)): return KVox(name, size, (-r[0], r[0]), (-r[1], r[1]), (-r[2], r[2]))
def crop(v):
    P = np.argwhere(v.G > 0); a, b = np.maximum(P.min(0)-2, 0), np.minimum(P.max(0)+3, v.n); a[0] = b0 = min(a[0], v.n[0]-b[0]); b[0] = v.n[0]-b0; sl = tuple(slice(i, j) for i, j in zip(a, b)); v.G, v.Pt = v.G[sl].copy(), v.Pt[sl].copy(); v.lo = v.lo+a; v.n = v.G.shape; return v
def done(v): getattr(v, 'go', lambda: None)(); crop(v); return v.finish()
def col(v, h): return v.C(h[1:], True) if h.startswith('*') else v.C(h)            # '*#rrggbb' glows
def skin(v, pal, pat='back', H=10, seed=1, f=4):
    """pal: main, dark, belly, accent. The accent may glow."""
    M, D, B, A = [col(v, h) for h in pal]
    def fn(c):
        z, y, x = c.z, c.y-getattr(v, 'mid', 0), c.x; base = pick(y < -H*.42, B, y > H*.55, D, M); n = lambda q, s=seed: noise(x, y, z, q, s)
        if pat == 'back': return base
        if pat == 'stripes': return pick((np.floor((z+y*.3)/f) % 3 == 0) & (y > -H*.6), A, base)
        if pat == 'bars': return pick((np.floor((z+100)/f) % 2 == 0) & (y > -H*.3), D, (np.floor((z+100)/f) % 4 == 1) & (y > -H*.3), A, base)
        if pat == 'line': return pick(np.abs(y-1-1.5*sin(z*.25)) < 1.3, A, base)
        if pat == 'spots': return pick((n(.32) > .66) & (y > -H*.5), A, base)
        if pat == 'patch': return pick(n(.16) > .62, A, n(.16, seed+3) > .66, D, base)
        if pat == 'scales': return pick((np.floor(z/3)+np.floor((y+60)/3)) % 2 == 0, pick(y < -H*.42, B, y > H*.55, D, A), base)
        if pat == 'checks': return pick((np.floor(z/f)+np.floor((y+60)/f)) % 2 == 0, A, M)
        if pat == 'ribs': return pick((np.floor((z+100)/2) % 3 == 0) & (np.abs(y) < H*.75), B, np.abs(y) < 1.4, B, M)
        if pat == 'cracks': return pick(np.abs(n(.17)-.5) < .035, A, n(.3, seed+2) > .62, D, base)
        if pat == 'rings': return pick((np.floor((z+100)/f) % 3 == 0), A, (np.floor((z+100)/f) % 3 == 1) & (y > 0), D, base)
        if pat == 'pixel': q = noise(np.floor(x/3)*3, np.floor(y/3)*3, np.floor(z/3)*3, .9, seed); return pick(q > .68, A, q < .3, D, base)
        if pat == 'half': return pick(z < -3+2*sin(y*.6), A, base)
        if pat == 'marble': return pick(np.abs(sin((x+y+z)*.22+n(.12)*7)) < .16, A, n(.2, seed+1) > .7, D, base)
        return base
    return fn
def finc(v, pal, axis='p', rim=None):
    M, D, B, A = [col(v, h) for h in pal]; R = col(v, rim) if rim else A; return lambda c: pick(c.e < 1.5, R, np.floor((c.p if axis == 'p' else c.q)/2) % 2 == 0, D, M)
TAILS = dict(fork=[(-1, -2), (-1, 2), (4, 8), (10, 13), (7, 0), (10, -13), (4, -8)], fan=[(-1, -2), (-1, 2), (4, 8), (9, 9), (10, 0), (9, -9), (4, -8)], moon=[(-1, -2), (-1, 2), (5, 11), (8, 16), (5, 0), (8, -16), (5, -11)], round=[(-1, -3), (-1, 3), (3, 6), (7, 6), (9, 3), (9, -3), (7, -6), (3, -6)], shark=[(-1, -2), (-1, 2), (6, 14), (12, 19), (8, 3), (9, -7), (4, -9)], flame=[(-1, -2), (-1, 2), (3, 7), (6, 5), (8, 12), (9, 4), (14, 6), (10, 0), (14, -6), (9, -4), (8, -12), (6, -5), (3, -7)], veil=[(-1, -2), (-1, 2), (5, 9), (14, 14), (12, 6), (17, 1), (12, -6), (14, -14), (5, -9)])
DORS = dict(spike=[(-7, 0), (-6, 6), (-4, 2), (-3, 9), (-1, 3), (0, 9), (2, 3), (4, 7), (8, 1), (8, -2)], sail=[(-8, -1), (-7, 10), (-3, 15), (2, 14), (6, 9), (9, 2), (9, -2)], low=[(-7, -1), (-4, 5), (2, 5), (8, 1), (8, -2)], shark=[(-4, -2), (3, 12), (7, 13), (5, 6), (6, -2)], long=[(-10, -1), (-9, 4), (0, 6), (10, 4), (13, -1)], none=None)
def fish(name, size, pal, L=40, H=9, W=7, pat='back', tail='fork', dor='spike', eye='round', iris='#4a86ff', mouth='lips', front=.25, fin=9, seed=1, f=4, T=1.0, eyey=.25, rim=None, jaw=.0, fins=None, amp=6, spd=1.1, angle=0, tone=None):
    """a fish: L long, H half height, W half width. front: how blunt the head is. mouth: lips, grin, jaw (opens, with teeth), none"""
    v = new(name, size); v.T = {}; z0, z1 = -L*.5, L*.36; v.joint('FinL', (W-1, -2, -L*.12), (0, .3, 1), 13, 1.2, mirror=True); go = swim(v, [L*.1, L*.26], amp, spd)
    if mouth == 'jaw': v.joint('Jaw', (0, -1, z0+L*.24), (1, 0, 0), 5, 1.0)
    sk = skin(v, tone or pal, pat, H, seed, f); fp = finc(v, fins or pal, 'p', rim); fq = finc(v, fins or pal, 'q', rim); A = col(v, pal[3])
    q = lambda a: prof((0, a*(.25+front)), (.12, a*(.62+front*.5)), (.36, a), (.62, a*.82), (.86, a*.42), (1, max(2, a*.28)))
    v.tube([(0, 0, z0+H*.3), (0, 0, 0), (0, 0, z1)], lambda u: (q(W)(u), q(H)(u)), sk, e=2.5)
    s = T*L/40; v.fin([(z1+a*s, b*s) for a, b in TAILS[tail]], fq, thick=1)
    if DORS[dor]: v.fin([(a*L/40-1, H*.8+b*L/44) for a, b in DORS[dor]], fp, thick=1)
    v.fin([(L*.08, -H*.75), (L*.14, -H-4*s), (L*.24, -H-3*s), (L*.22, -H*.4)], fp, thick=1); v.fin([(-L*.12, -H*.8), (-L*.06, -H-5*s), (L*.02, -H-4*s), (0, -H*.8)], fp, at=W*.3, thick=1)
    if fin: v.fin([(W-3, -L*.17), (W+fin*.7, -L*.1), (W+fin, L*.02), (W+fin*.5, L*.05), (W-3, -L*.03)], fq, at=-1+.3*W, slope=(-.4, 0), thick=1.2, plane='y', part='FinL')
    v.H, v.W, v.L, v.z0, v.z1, v.go, v.sk, v.cols = H, W, L, z0, z1, go, sk, pal
    if mouth == 'lips': v.box((-W*.35, -3, z0-1), (W*.35, 0, z0+4), A if A != 0 else 1); v.box((-W*.35, -1.99, z0-1.5), (W*.35, -1, z0+2), v.C(K_), only=True)
    if mouth == 'grin': v.paint(lambda c: (c.z < z0+L*.2) & (c.y > -H*.45-1) & (c.y < -H*.45+2) & (c.z < z0+L*.2), v.C(K_)); v.paint(lambda c: (c.z < z0+L*.19) & (np.floor(c.y) == math.floor(-H*.45+(0))) & (np.floor(c.z+c.x) % 2 == 0), v.C(W_))
    if mouth == 'jaw': maw(v, z0+L*.24, H, W)
    eyes(v, eye, iris, H*eyey, z0+L*.13+(3 if mouth == 'jaw' else 0)); return v
def eyes(v, kind, iris, y, z, part=None, side='x', x=2, out=1):
    r = EYES[kind]; v.stamp(r, dict(k=v.C(K_), w=v.C(W_), i=col(v, iris)), int(round(y+len(r)/2)), int(round(z)), side, x=x, out=out, part=part)
def maw(v, zh, H, W, up=.35, dn=.5, teeth=3, gum='#d81840', tooth=W_, part='Body', y0=0, step=4):
    """wedge mouth from the nose back to zh with a jaw that opens"""
    top = lambda z: np.floor(y0-H*.12+(zh-z)*up*.35); bot = lambda z: np.floor(y0-H*.2-1-(zh-z)*dn*.6); G = v.C(gum)
    v.cut(lambda c: (c.z < zh) & (c.y < top(c.z)) & (c.y > bot(c.z)) & (c.z > zh-60) & (np.abs(c.y-y0) < H*1.5)); v.repart(lambda c: (c.z < zh-1) & (c.y < bot(c.z)) & (c.y > y0-H*2.2), 'Jaw')
    v.paint(lambda c: (c.z < zh+1.2) & (c.y > bot(c.z)-1.1) & (c.y < top(c.z)+1.1) & (c.z > zh-60) & (c.x < W*.82), G)
    P = np.argwhere(v.G > 0); nose = P[:, 2].min()+v.lo[2]; zs = [z for z in np.arange(zh-4, nose+2, -step)]
    if zs: T = v.C(tooth); v.lip(top, -1, zs, teeth, T, G, part, 2, [1, 4], (1,)); v.lip(bot, 1, [z-1 for z in zs], teeth, T, G, 'Jaw', 2, [2], ())
# ---- other bodies
def eel(name, size, pal, L=70, R=5, pat='back', eye='angry', iris='*#ffe11a', wave=9, seed=1, f=4, crest=None, jawed=True, coil=0, head=1.35, amp=7, spd=.9, teeth=3):
    """long body in an S. crest: colour of the ridge along the back"""
    v = new(name, size, (48, 60, 84)); pts = [(0, coil*.9, -L*.5+6), (0, coil*.6, -L*.38), (0, -wave*.3-coil*.1, -L*.2), (0, wave*.25, 0), (0, -wave*.3, L*.2), (0, wave*.2, L*.36), (0, wave*.6, L*.5)]; P = curve(pts); par = 'Body'; U = [.32, .48, .64, .8]
    for i, u in enumerate(U): par = v.joint(f'Tail{i+1}', P(u), (0, 1, 0), amp*(.7+.2*i), spd, -.8*i, par)
    v.joint('Jaw', (0, coil*.9-1, -L*.5+7), (1, 0, 0), 5, .8); part = lambda u: np.array(['Body', 'Tail1', 'Tail2', 'Tail3', 'Tail4'])[np.searchsorted(U, u)]; M, D, B, A = [col(v, h) for h in pal]; s0 = skin(v, pal, pat, R*1.4, seed, f)
    def body(c):
        if not hasattr(c, 'u'): return s0(c)
        o = pick((c.a < -35) | (c.a > 215), B, np.abs(c.a-90) < 28, D, M); u = c.u*L
        if pat in ('stripes', 'rings', 'bars'): return pick(np.floor(u/f) % 3 == 0, A, o)
        if pat == 'line': return pick(np.abs(np.abs(c.a-90)-72) < 13, A, o)
        if pat == 'scales': return pick((np.floor(u/3)+np.floor(np.abs(c.a-90)/24)) % 2 == 0, A, o)
        return s0(c)
    rad = prof((0, R*1.1), (.1, R*1.15), (.4, R), (.75, R*.72), (1, max(1.6, R*.3))); v.tube(P, rad, body, part=part)
    y, z = coil*.9, -L*.5+3; h = R*head; v.ell((0, y+.5, z), (h, h*.9, h*1.25), lambda c: pick(c.y < y-h*.45, B, c.y > y+h*.5, D, M), e=2.8); v.box((-h*.7, y-h*.5, z-h*1.9), (h*.7, y+h*.4, z), lambda c: pick(c.y < y-h*.2, B, M))
    v.H, v.W, v.L, v.z0, v.P, v.R, v.part_, v.cols, v.hy, v.hz, v.hh, v.sk, v.rad = h, h, L, z-h*1.9, P, R, part, pal, y, z, h, body, rad; v.go = lambda: None
    if jawed: maw(v, z-h*.1, h, h, teeth=teeth, y0=y)
    eyes(v, eye, iris, y+h*.55, z-h*.75)
    if crest: ridge(v, crest)
    return v
def ridge(v, c, h=5, n=14, a=.12, b=.96):
    C1, C2 = col(v, c[0]), col(v, c[1])
    for i in range(n): u = a+(b-a)*i/(n-1); p = v.P(u); r = float(v.rad(u)); k = h*sin(pi*(.15+.75*i/n))+1.5; q = 1.4+v.L/n*.5; v.fin([(p[2]-q, p[1]+r-2), (p[2]+q*.6, p[1]+r+k), (p[2]+q, p[1]+r+k), (p[2]+q, p[1]+r-2)], C1 if i % 2 else C2, thick=1, part=str(v.part_(np.array(u))))
def crab(name, size, pal, W=15, H=8, D=11, claw=8, eye='round', iris='#4a86ff', legs=3, pat='spots', stalk=6, seed=1, big=None):
    """crab: shell, claws on arms, legs. big: scale of the left claw"""
    v = new(name, size, (60, 50, 40)); M, Dk, B, A = [col(v, h) for h in pal]; v.mid = 10; y = 10; v.joint('ArmL', (W*.75, y, -D*.5), (0, 1, .3), 6, .9, mirror=True); v.joint('EyeL', (3, y+H*.7, -D*.7), (0, 0, 1), 5, .8, mirror=True)
    for i in range(legs): v.joint(f'Leg{i}L', (W*.8, y-2, -D*.4+i*D*.45), (0, 0, 1), 5, 1.3, i*2, mirror=True)
    sk = skin(v, pal, pat, H, seed); v.ell((0, y, 0), (W, H, D), sk, e=2.7); v.box((-W*.5, y-H*.5, -D-1), (W*.5, y-1, -D+3), B); v.paint(lambda c: (c.z < -D+1) & (np.floor(c.y) == math.floor(y-H*.25)) & (c.x < W*.4), v.C(K_))
    v.tube([(3.5, y+H*.6, -D*.7), (4.5, y+H*.6+stalk, -D*.75)], 1.5, Dk, part='EyeL'); v.ell((4.8, y+H*.6+stalk+2, -D*.75), (3.4, 3.4, 3.2), A if pal[3][0] != '*' else M, part='EyeL'); eyes(v, 'small', iris, y+H*.6+stalk+2, 0, 'EyeL', 'z', 3)
    v.tube([(W*.7, y, -D*.5), (W*1.15, y+3, -D*.8), (W*1.2, y+5, -D*1.2)], prof((0, 3.2), (1, 3)), M, part='ArmL'); x, yy, z = W*1.2, y+7, -D*1.2-claw*.5
    v.ell((x, yy, z), (claw*.62, claw*.8, claw*.75), sk, e=2.6, part='ArmL'); v.tube([(x+1, yy+2, z-claw*.4), (x+2, yy+claw*.7, z-claw), (x-2, yy+claw*.5, z-claw*1.5)], prof((0, claw*.42), (1, 1.2)), lambda c: pick(c.u > .6, B, M), part='ArmL'); v.tube([(x-1, yy-2, z-claw*.4), (x+1, yy-claw*.5, z-claw), (x-2, yy-1, z-claw*1.45)], prof((0, claw*.38), (1, 1.2)), lambda c: pick(c.u > .6, B, M), part='ArmL')
    for i in range(legs): zz = -D*.4+i*D*.45; v.tube([(W*.75, y-2, zz), (W*1.2, y+2, zz*1.3), (W*1.5, y-4, zz*1.6), (W*1.55, 0, zz*1.7)], prof((0, 2.4), (.4, 2.2), (1, 1)), lambda c: pick(c.u > .8, B, (c.u > .4) & (c.u < .5), Dk, M), part=f'Leg{i}L')
    v.H, v.W, v.L, v.top, v.z0, v.cols, v.D, v.sk = H, W, D*2, y+H, -D, pal, D, sk; v.go = lambda: None; return v
def ray(name, size, pal, S=26, L=30, pat='spots', eye='small', iris='#4a86ff', tail=26, thick=4, seed=1, horns=False, tip=None, curl=.12):
    v = new(name, size, (60, 40, 80)); M, D, B, A = [col(v, h) for h in pal]; v.joint('WingL', (6, 0, 0), (0, 0, 1), 12, .7, mirror=True); par = v.joint('Tail1', (0, 0, L*.38), (0, 1, 0), 8, .8); v.joint('Tail2', (0, 0, L*.38+tail*.5), (0, 1, 0), 12, .8, -.8, par); sk = skin(v, (pal[0], pal[1], pal[0], pal[3]), pat, 99, seed)
    c = v.reg((-S, -thick-2, -L*.5), (S, thick+S*curl+3, L*.5)); u = c.x/S; lead = -L*.46+L*.42*u**1.3; back = L*.42-L*.36*np.clip(u, 0, 1)**.8+2*sin(u*9); th = thick*np.clip(1.05-u, .28, 1); yy = S*curl*u**2; ins = (c.z > lead) & (c.z < back) & (u < 1); top = pick(c.y < yy-.4, B, (u > .86) | (c.z < lead+2), A, sk(c)); v.put(c, ins & (np.abs(c.y-yy) < th), top); v.repart(lambda c: c.x > 7, 'WingL')
    v.ell((0, 1, -L*.12), (7, thick+2, L*.32), lambda c: pick(c.y < 0, B, sk(c)), e=2.5); v.tube([(0, 1, L*.34), (0, 2, L*.38+tail*.5), (0, 1, L*.38+tail)], prof((0, 2.6), (1, 1)), lambda c: pick(np.floor(c.u*8) % 2 == 0, A, D), part=lambda u: np.where(u < .5, 'Tail1', 'Tail2'))
    if horns: v.tube([(4, 0, -L*.4), (6, 0, -L*.52), (5, 1, -L*.64)], prof((0, 2.6), (1, 1.4)), M)
    eyes(v, eye, iris, 3, -L*.36); v.paint(lambda c: (c.y < -thick+1) & (c.x < 4) & (np.floor(c.z) == math.floor(-L*.3)), v.C(K_))
    if tip: v.fin([(L*.38+tail-5, 1), (L*.38+tail, 7), (L*.38+tail+7, 1), (L*.38+tail, -5)], col(v, tip), thick=1.2, part='Tail2')
    v.H, v.W, v.L, v.z0, v.cols, v.S, v.sk = thick+2, 7, L, -L*.5, pal, S, sk; v.go = lambda: None; return v
def jelly(name, size, pal, R=13, H=12, arms=7, A=34, pat='spots', eye='round', iris='#4a86ff', seed=1, frill=True, brain=None):
    v = new(name, size, (40, 70, 40)); M, D, B, G = [col(v, h) for h in pal]; v.mid = 22; y = 20; sk = skin(v, pal, pat, H, seed); v.ell((0, y, 0), (R, H, R), sk, e=2.3); v.cut(lambda c: (c.y < y-1)); v.box((-R*.8, y-3, -R*.8), (R*.8, y, R*.8), D)
    if frill: c = v.reg((-R-1, y-3, -R-1), (R+1, y+1, R+1)); r = np.hypot(c.x, c.z); v.put(c, (r < R+.6) & (r > R-3) & (c.y > y-3+np.floor(np.arctan2(c.z, c.x)*4) % 2) & (c.y < y+1), G)
    if brain: v.ell((0, y+H*.75, 0), (R*.55, H*.42, R*.55), col(v, brain))
    for i in range(arms):
        t = pi*(i+.5)/arms-pi/2; x, z = R*.62*cos(t), R*.62*sin(t); n = f'Arm{i}L'; v.joint(n, (x, y-2, z), (sin(t), 0, cos(t)), 7, .9, i*.9, mirror=True); l = A*(.65+.35*((i*5) % 3)/2); v.tube([(x, y, z), (x*1.25, y-l*.35, z*1.25), (x*.9, y-l*.7, z*.9), (x*1.3, y-l, z*1.3)], prof((0, 1.7), (1, .9)), lambda c, i=i: pick(np.floor(c.u*9) % 3 == 0, G, i % 2, M, B), part=n)
    eyes(v, eye, iris, y+H*.35, 0, None, 'z', 3); v.paint(lambda c: (c.z < 0) & (np.floor(c.y) == y+1) & (c.x < 2), v.C(K_)); v.H, v.W, v.L, v.top, v.z0, v.cols, v.sk = H, R, R*2, y+H, -R, pal, sk; v.go = lambda: None; return v
def octo(name, size, pal, R=13, H=17, arms=4, A=34, pat='spots', eye='angry', iris='*#ffe11a', seed=1, squid=False, sucker=None, lean=5):
    """arms curl out all around (arms per side). squid: tall pointed mantle with fins"""
    v = new(name, size, (66, 60, 66)); M, D, B, G = [col(v, h) for h in pal]; S = col(v, sucker or pal[2]); v.mid = 26; y = 16; sk = skin(v, pal, pat, H, seed); v.ell((0, y, 0), (R, 9, R*.95), sk, e=2.6); v.tube([(0, y+3, 0), (0, y+H*.9, lean*.4), (0, y+H*1.7, lean)], (lambda u: prof((0, R*1.0), (.5, R*.95), (1, R*.25))(u)) if squid else prof((0, R), (.55, R*1.12), (1, R*.6)), sk, up=(0, 0, -1), e=2.5)
    if squid: v.fin([(R*.4, y+H*1.5), (R*1.7, y+H*1.35), (R*.9, y+H*1.9), (0, y+H*2)], finc(v, pal), at=lean, thick=1.5, plane='z')
    for i in range(arms):
        t = -pi/2+pi*(i+.5)/arms; dx, dz = cos(t), sin(t); n = f'Arm{i}L'; v.joint(n, (R*.6*dx, y-4, R*.6*dz), (dz, 0, -dx), 5, .7, i*1.3, mirror=True); up = 7+(i*7) % 11; v.tube([(R*.5*dx, y-3, R*.5*dz), (R*1.2*dx, y-10, R*1.2*dz), (A*.8*dx, 3, A*.8*dz), (A*1.08*dx, up*.5+3, A*1.08*dz), (A*.98*dx, up+3, A*.98*dz)], prof((0, R*.36), (.5, R*.24), (1, 1.1)), lambda c: pick((c.a < -30) | (c.a > 210), S, np.floor(c.u*14) % 4 == 0, D, M), part=n)
    eyes(v, eye, iris, y+8, 0, None, 'z', 3, 2); v.paint(lambda c: (c.z < -R*.5) & (np.abs(c.y-y-1) < 1) & (c.x < 3), v.C(K_)); v.H, v.W, v.L, v.top, v.z0, v.cols, v.sk, v.A = H, R, R*2, y+H*1.6, -R, pal, sk, A; v.go = lambda: None; return v
def turtle(name, size, pal, W=16, H=10, L=22, shell=('#7a4a22', '#a8682e'), eye='round', iris='#4a86ff', beak='#ffd08a', spikes=None, jawed=False, neck=8, flip=15):
    v = new(name, size, (60, 50, 60)); M, D, B, A = [col(v, h) for h in pal]; S1, S2 = [col(v, h) for h in shell]; v.mid = 0; v.joint('FlipL', (W*.75, -2, -L*.35), (0, .3, 1), 12, .8, mirror=True); v.joint('HindL', (W*.6, -3, L*.6), (0, 1, 0), 10, .8, 1, mirror=True); v.joint('Head', (0, 0, -L*.75), (0, 1, 0), 5, .7)
    if jawed: v.joint('Jaw', (0, 0, -L-neck*.6), (1, 0, 0), 5, .8, 0, 'Head')
    v.ell((0, -2, 0), (W*.95, H*.55, L*.95), B, e=2.6); c = v.reg((-W, -1, -L), (W, H+2, L)); d = (c.x/W)**2.4+(np.clip(c.y+1, 0, 99)/(H+1))**2.2+(np.abs(c.z)/L)**2.4; hx = (np.floor((c.z+60)/7)+np.floor((c.x+2)/7)) % 2 == 0; ed = ((np.floor(c.z+60) % 7 == 0) | (np.floor(c.x+2) % 7 == 0)); v.put(c, (d <= 1) & (c.y > -1), pick(c.y < 1.5, D, ed, D, hx, S1, S2))
    v.tube([(0, 0, -L*.7), (0, 2, -L-neck*.4)], W*.3, M, part='Head'); h = W*.42; zz = -L-neck; v.ell((0, 3, zz), (h, h*.95, h*1.25), lambda c: pick(c.y > 3+h*.5, D, M), e=2.7, part='Head')
    if jawed: v.box((-h*.8, -1, zz-h*1.6), (h*.8, 5, zz), lambda c: pick(c.z < zz-h*1.2, col(v, beak), M), part='Head'); v.box((-h*.7, -4, zz-h*1.5), (h*.7, -1.9, zz+2), lambda c: pick(c.z < zz-h*1.2, col(v, beak), B), part='Jaw'); v.box((-h*.6, -2, zz-h*1.3), (h*.6, -1, zz), v.C('#d81840'), part='Head')
    else: v.box((-h*.6, 0, zz-h*1.45), (h*.6, 4, zz-h*.6), col(v, beak), part='Head')
    eyes(v, eye, iris, 5+h*.2, zz-h*.6, 'Head'); f = lambda c: pick(c.e < 1.5, D, (np.floor(c.p/3)+np.floor(c.q/3)) % 2 == 0, M, A)
    v.fin([(W*.6, -L*.55), (W+flip*.6, -L*.65), (W+flip, -L*.1), (W+flip*.7, L*.12), (W*.7, -L*.1)], f, at=-1, slope=(-.12, 0), thick=1.7, plane='y', part='FlipL'); v.fin([(W*.4, L*.5), (W*.9, L*.7), (W, L*1.15), (W*.5, L*1.05)], f, at=-3, thick=1.6, plane='y', part='HindL'); v.tube([(0, -1, L*.8), (0, -1, L*1.2)], prof((0, 2.4), (1, 1)), M)
    if spikes: [v.tube([(x, H*.75-x*.3, z), (x*1.25, H+5-x*.3, z+2)], prof((0, 2.6), (1, .9)), col(v, spikes)) for x in (0, W*.5) for z in (-L*.5, 0, L*.5)]
    v.H, v.W, v.L, v.top, v.z0, v.cols, v.hh, v.hz = H, W, L*2, H, zz-h*1.4, pal, h, zz; v.go = lambda: None; return v
def lobster(name, size, pal, L=46, R=7, claw=9, pat='rings', eye='small', iris='#4a86ff', fan=True, seed=1, horn=None, feel=True):
    v = new(name, size, (50, 50, 70)); M, D, B, A = [col(v, h) for h in pal]; v.joint('Tail1', (0, 0, 2), (1, 0, 0), 5, 1.1); v.joint('Tail2', (0, 0, L*.24), (1, 0, 0), 8, 1.1, -.7, 'Tail1'); v.joint('ArmL', (R*.7, 0, -L*.22), (0, 1, 0), 7, .9, mirror=True); v.joint('LegL', (R*.7, -R*.5, -2), (1, 0, 0), 9, 1.5, mirror=True); v.joint('AntL', (2, R*.6, -L*.34), (1, .2, 0), 7, .8, mirror=True)
    sk = lambda c: pick((c.a < -35) | (c.a > 215), B, (c.u > .42) & (np.floor(c.u*18) % 2 == 0), A if pat == 'rings' else D, c.a*0+np.abs(c.a-90) < 34, D, M); v.tube([(0, 0, -L*.4), (0, 1, -L*.1), (0, 1, L*.12), (0, -1, L*.36)], lambda u: (prof((0, R*.5), (.2, R), (.45, R), (1, R*.55))(u), prof((0, R*.5), (.2, R*.95), (.45, R*.95), (1, R*.5))(u)), sk, part=lambda u: np.where(u < .5, 'Body', np.where(u < .78, 'Tail1', 'Tail2')), e=2.6)
    if fan: v.fin([(0, L*.3), (R*1.2, L*.38), (R*1.6, L*.52), (R*.6, L*.6), (0, L*.58)], finc(v, pal), at=-1, thick=1.2, plane='y', part='Tail2')
    v.tube([(R*.6, -1, -L*.2), (R*1.7, -2, -L*.34), (R*1.6, 0, -L*.5)], prof((0, 2.4), (1, 2.8)), M, part='ArmL'); x, z = R*1.6, -L*.5-claw*.6; v.ell((x, 1, z), (claw*.6, claw*.5, claw*.85), M, e=2.6, part='ArmL'); v.tube([(x+2, 1, z-claw*.4), (x+3, 1, z-claw), (x+1, 1, z-claw*1.5)], prof((0, claw*.33), (1, 1.1)), lambda c: pick(c.u > .55, B, M), part='ArmL'); v.tube([(x-2.5, 1, z-claw*.4), (x-3.5, 1, z-claw), (x-1.5, 1, z-claw*1.4)], prof((0, claw*.26), (1, 1.1)), lambda c: pick(c.u > .55, B, M), part='ArmL')
    v.box((R*.5, -R*.7, -L*.18), (R*.95, -R*.3, L*.08), D, part='LegL')
    for i in range(4): zz = -L*.16+i*L*.065; v.tube([(R*.7, -R*.5, zz), (R*1.5, -R*.3, zz-1), (R*1.7, -R*1.5, zz-1)], prof((0, 1.4), (1, .8)), pick(True, D, M), part='LegL')
    if feel: v.tube([(2, R*.5, -L*.36), (5, R*1.4, -L*.52), (8, R*2.1, -L*.42), (12, R*2.2, -L*.1)], .9, lambda c: pick(np.floor(c.u*9) % 3 == 0, W_ and v.C(W_), A), part='AntL')
    v.box((2, R*.5, -L*.4), (5, R*.95, -L*.32), M); eyes(v, eye, iris, R*.8, -L*.42)
    if horn: v.tube([(0, R*.6, -L*.38), (0, R*.9, -L*.6)], prof((0, 2), (1, .8)), col(v, horn))
    v.H, v.W, v.L, v.top, v.z0, v.cols, v.sk = R, R, L, R, -L*.4, pal, sk; v.go = lambda: None; return v
def horse(name, size, pal, H=44, R=6, pat='rings', eye='round', iris='#4a86ff', crest=None, seed=1, leafy=None):
    v = new(name, size, (36, 60, 44)); M, D, B, A = [col(v, h) for h in pal]; P = curve([(0, H*.38, -3), (0, H*.2, 1), (0, 0, -1), (0, -H*.2, 3), (0, -H*.38, 4), (0, -H*.5, -1), (0, -H*.42, -6), (0, -H*.33, -3)]); v.joint('Tail1', P(.5), (1, 0, 0), 7, .8); v.joint('FinL', (R*.5, 4, 5), (0, 1, 0), 16, 2.2, mirror=True); v.joint('Head', (0, H*.36, -2), (1, 0, 0), 4, .7)
    sk = lambda c: pick(np.floor(c.u*24) % 3 == 0, A, (c.z < P(c.u)[..., 2]-R*.4), B, M); v.tube(P, prof((0, R*.75), (.25, R*1.15), (.45, R*.95), (.7, R*.5), (1, R*.25)), sk, up=(0, 0, 1), part=lambda u: np.where(u < .5, 'Body', 'Tail1')); y = H*.44; v.ell((0, y, -4), (R*.85, R*.9, R*1.05), M, e=2.7, part='Head'); v.box((-R*.38, y-4, -4-R*2.1), (R*.38, y, -4), lambda c: pick(c.z < -4-R*1.8, D, M), part='Head'); eyes(v, eye if eye != 'round' else 'small', iris, y+1, -8, 'Head')
    cr = crest or pal[3]; [v.box((-1, y+R*.6, -5+i*3), (1, y+R*.6+7-abs(i-1)*2, -3+i*3), col(v, cr), part='Head') for i in range(3)]; fc = finc(v, pal); v.fin([(3, 8), (11, 11), (13, 4), (10, -3), (3, -1)], fc, thick=1); v.fin([(R*.5, 6), (R+5, 8), (R+4, 1), (R*.5, 2)], fc, at=3, thick=1, plane='z', part='FinL')
    for i in range(5): p = P(.12+i*.12); v.box((-1, p[1]-1, p[2]+R*.6), (1, p[1]+1, p[2]+R*1.4), D)
    if leafy: L1 = col(v, leafy); [v.fin([(p[2]+2, p[1]-2), (p[2]+9, p[1]+5), (p[2]+15, p[1]+3), (p[2]+9, p[1]-1)], L1, thick=1, part='Body' if u < .5 else 'Tail1') for u in (.1, .28, .46, .66) for p in [P(u)]]; v.fin([(2, y+3), (8, y+11), (11, y+8), (6, y)], L1, at=-3, thick=1, plane='z', part='Head')
    v.H, v.W, v.L, v.top, v.z0, v.cols, v.hy = H*.5, R, 24, y+R, -4-R*2, pal, y; v.go = lambda: None; return v
def beast(name, size, pal, L=36, R=10, pat='back', eye='round', iris='#17131f', snout=(5, 4, 5), nose='#17131f', tail='flip', legs='flip', ears=None, stand=False, seed=1, belly=.5, headr=.8, tusk=None, whisk=False):
    """sea mammals and birds. stand: upright like a penguin"""
    v = new(name, size, (48, 60, 60)); M, D, B, A = [col(v, h) for h in pal]; v.joint('ArmL', (R*.8, 0, -L*.15), (0, 0, 1), 10, 1.0, mirror=True); v.joint('Head', (0, L*.3 if stand else R*.4, 0 if stand else -L*.32), (0, 1, 0) if stand else (1, 0, 0), 5, .7)
    if stand:
        v.ell((0, 0, 0), (R, L*.4, R*.95), lambda c: pick((c.z < -R*belly*.5) & (c.x < R*.75), B, M), e=2.5); y, z = L*.42, -R*.15; r = R*headr; v.ell((0, y, z), (r, r*.95, r), lambda c: pick((c.z < z-r*.3) & (c.y < y+r*.25) & (c.x < r*.8), B, M), e=2.6, part='Head'); v.box((-snout[0]*.5, y-snout[1]*.5, z-r-snout[2]), (snout[0]*.5, y+snout[1]*.3, z-r+2), col(v, nose), part='Head'); eyes(v, 'small' if eye == 'round' else eye, iris, y+r*.35, 0, 'Head', 'z', 2)
        v.fin([(R*.7, L*.2), (R+3, L*.12), (R+8, -L*.18), (R+4, -L*.22), (R*.8, -L*.02)], M, at=0, thick=1.6, plane='z', part='ArmL'); [v.box((R*.15, -L*.44, -R*1.1), (R*.75, -L*.36, R*.3), A) for _ in (0,)]; v.box((-3, -L*.36, R*.6), (3, -L*.28, R*1.4), M); v.hy, v.hz, v.hr = y, z, r
    else:
        v.joint('Tail1', (0, 0, L*.2), (1, 0, 0), 8, .9); v.tube([(0, R*.3, -L*.38), (0, 0, -L*.1), (0, -R*.1, L*.15), (0, -R*.35, L*.42)], prof((0, R*.75), (.35, R), (.65, R*.8), (1, R*.3)), skin(v, pal, pat, R, seed), part=lambda u: np.where(u < .68, 'Body', 'Tail1')); y, z, r = R*.55, -L*.46, R*headr; v.ell((0, y, z), (r, r*.92, r*1.05), lambda c: pick(c.y < y-r*.35, B, M), e=2.6, part='Head'); v.box((-snout[0], y-snout[1]*.9, z-r-snout[2]*.6), (snout[0], y+snout[1]*.2, z-r*.4), B, part='Head'); v.box((-2, y+snout[1]*.2-1, z-r-snout[2]*.6-1), (2, y+snout[1]*.2+1, z-r-1), col(v, nose), part='Head'); eyes(v, 'small' if eye == 'round' else eye, iris, y+r*.4, 0, 'Head', 'z', 3)
        v.fin([(R*.6, -L*.22), (R+7, -L*.16), (R+9, L*.02), (R+4, L*.04), (R*.6, -L*.08)], D, at=-R*.3, slope=(-.35, 0), thick=1.6, plane='y', part='ArmL'); v.fin([(0, L*.36), (R*.8, L*.44), (R*1.2, L*.62), (R*.4, L*.58), (0, L*.5)], D, at=-R*.35, thick=1.4, plane='y', part='Tail1'); v.hy, v.hz, v.hr = y, z, r
        if tusk: v.tube([(snout[0]*.6, y-snout[1]*.6, z-r-1), (snout[0]*.7, y-snout[1]-9, z-r-2)], prof((0, 1.7), (1, 1)), col(v, tusk), part='Head')
        if whisk: [v.box((snout[0], y-1-i*2, z-r), (snout[0]+6, y-i*2, z-r+1), v.C(W_), part='Head') for i in range(2)]
    if ears: v.box((v.hr*.5, v.hy+v.hr*.7, v.hz), (v.hr*.5+3, v.hy+v.hr*.7+3, v.hz+2), col(v, ears), part='Head')
    v.H, v.W, v.L, v.z0, v.cols, v.top = R, R, L, -L*.5, pal, v.hy+v.hr; v.go = lambda: None; return v
# ---- bolt-on parts. All take the model first
def horn(v, y, z, pts, r=2, c='#ffe2b0', part=None, x=0, rings=None): v.tube([(x+a, y+b, z+d) for a, b, d in [(0, 0, 0)]+pts], prof((0, r), (1, .8)), (lambda q: pick(np.floor(q.u*10) % 3 == 0, col(v, rings), col(v, c))) if rings else col(v, c), part=part)
def crown(v, y, z, r=5, c='#ffc400', gem='*#ff3b6e', part=None):
    G = col(v, c); q = v.reg((-r, y, z-r), (r, y+8, z+r)); d = np.maximum(q.x, np.abs(q.z-z)); v.put(q, (d < r) & (d > r-2) & (q.y > y) & (q.y < y+4), G, part=part); v.put(q, (d < r) & (d > r-2) & (q.y > y) & (q.y < y+8) & ((np.floor(q.x) % 4 < 2) & (np.floor(q.z-z+40) % 4 < 2)), G, part=part); v.box((-1, y+1, z-r-1), (1, y+3, z-r+1), col(v, gem), part=part)
def hat(v, y, z, r=6, c='#1a1026', band='#ffc400', h=6, part=None): v.box((-r-2, y, z-r-2), (r+2, y+1.9, z+r+2), col(v, c), part=part); v.box((-r+1, y+1, z-r+1), (r-1, y+h, z+r-1), lambda q: pick(q.y < y+3.5, col(v, band), col(v, c)), part=part)
def shades(v, y, z, w, c='#17131f', part=None): v.box((-w-1, y+1, z), (w+1, y+3, z+2), col(v, c), part=part); v.box((w-1, y-2, z), (w+1.5, y+3, z+7), col(v, c), part=part)
def crystals(v, pts, a='#19c8ff', b='*#8af6ff', part=None):
    for x, y, z, h in pts: v.tube([(x, y-2, z), (x*1.1, y+h*.6, z+1), (x*1.2, y+h, z+2)], prof((0, 2.4), (.6, 2.2), (1, .8)), lambda q: pick(q.u > .6, col(v, b), col(v, a)), part=part)
def flames(v, pts, a='#ff6a00', b='*#ffc21f', part=None):
    for x, y, z, h in pts: v.fin([(z-3, y-2), (z-1, y+h*.6), (z, y+h*.4), (z+2, y+h), (z+4, y+h*.5), (z+4, y-2)], lambda q: pick(q.e < 1.3, col(v, a), col(v, b)), at=x, thick=1.2, part=part)
def lure(v, y, z, L=14, c='#3a4668', g='*#fff07a'): v.tube([(0, y-2, z), (0, y+L*.6, z-L*.25), (0, y+L*.55, z-L*.8)], prof((0, 1.6), (1, .9)), col(v, c)); v.ell((0, y+L*.45, z-L*.85), (2.8, 2.8, 2.8), col(v, g))
def whiskers(v, y, z, w, c, n=2, L=10): [v.tube([(w*.5, y, z), (w+L*.5, y-2-i*3, z-2), (w+L, y-6-i*3, z+4)], .9, col(v, c)) for i in range(n)]
def plates(v, zs, y, w, c, d, h=2):
    for i, z in enumerate(zs): q = v.reg((-w, 0, z-3), (w, y+h+4, z+3)); F = v.G[q.sl] > 0; sh = np.zeros_like(F); sh[:, 2:] |= F[:, :-2]; sh[:, 1:] |= F[:, :-1]; v.put(q, sh & ~F & (np.abs(q.z-z) < 2.6) & (q.x < w) & (q.y > 1), pick((np.abs(q.z-z) > 1.6) | (q.x > w-1.2), col(v, d), col(v, c)))
def sword(v, y, L, c='#c8d2ea', e='#ffffff'): z = v.z0+3; v.tube([(0, y, z), (0, y+.4, z-L)], prof((0, 2.6), (1, .8)), lambda q: pick(q.y > y+.4, col(v, e), col(v, c)))
def bolts(v, pts, c='*#ffe11a', part=None): [v.fin([(z, y+9), (z+4, y+9), (z+2, y+5), (z+5, y+5), (z-2, y-4), (z, y+2), (z-3, y+2)], col(v, c), at=x, thick=1, part=part) for x, y, z in pts]
def barnacles(v, c, seed=3, cut=.72): v.paint(lambda q: (noise(q.x, q.y, q.z, .4, seed) > cut), col(v, c))
def band(v, z, w, c): v.paint(lambda q: np.abs(q.z-z) < w, col(v, c))
