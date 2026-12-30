"""Brick-sculpt modelling kit.

Everything is made from small oriented blocks laid along curved surfaces, which
is what gives the "thousands of tilted bricks" look (not a Minecraft grid).
Units are Roblox studs. Creatures face -Z (Roblox forward), +Y is up.
"""
import math, random
import numpy as np

BOX, SPIKE, TAPER, SKIN = 0, 1, 2, 3   # block shapes (SKIN = box with no hidden back face)
BRICK, PLATE = 0, 1              # texture styles: bevelled brick / studded plate
V = lambda *a: np.array(a, float)

def norm(v):
    v = np.asarray(v, float); n = np.linalg.norm(v)
    return v / n if n > 1e-9 else np.array([0., 1., 0.])

def rgb(h):
    if isinstance(h, str):
        h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
    return tuple(h)

def mix(a, b, t):
    a, b = rgb(a), rgb(b); t = min(1, max(0, t))
    return tuple(int(round(x + (y - x) * t)) for x, y in zip(a, b))

def curve(pts):
    """Catmull-Rom through points; returns f(u), u in 0..1."""
    P = np.array(pts, float); n = len(P) - 1
    Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    def f(u):
        x = min(max(u, 0), 1) * n; i = min(int(x), n-1); t = x - i
        a, b, c, d = Q[i:i+4]
        return .5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
    return f

def prof(pairs):
    """Smooth monotone interpolation of (u, value) pairs."""
    x = np.array([p[0] for p in pairs], float); y = np.array([p[1] for p in pairs], float)
    h = np.diff(x); d = np.diff(y)/h; m = np.zeros(len(x)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(x)-1):
        m[i] = 0 if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    def f(u):
        u = min(max(u, x[0]), x[-1]); i = min(int(np.searchsorted(x, u, 'right'))-1, len(h)-1)
        t = (u-x[i])/h[i]
        return float((2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(3*t*t-2*t**3)*y[i+1]+(t**3-t*t)*h[i]*m[i+1])
    return f

class Loft:
    """Closed tube: centre path P(u), half-width W(u), half-height H(u)."""
    def __init__(s, P, W, H=None, e=2.0, up=None, transport=False):
        s.P = P if callable(P) else curve(P)
        if up is None:                              # vertical tubes need a sideways reference
            d = norm(s.P(1)-s.P(0)); up = (0, 0, -1) if abs(d[1]) > .75 else (0, 1, 0)
        s.W = W if callable(W) else prof(W)
        s.H = s.W if H is None else (H if callable(H) else prof(H))
        s.e = e; N = s.N = 240
        T = [norm(s.P(min(1, (i+.5)/N)) - s.P(max(0, (i-.5)/N))) for i in range(N+1)]
        U = []; u = norm(up)
        for t in T:
            ref = u if transport and U else (norm(up) if not U or not transport else u)
            w = ref - t*np.dot(ref, t)
            if np.linalg.norm(w) < 1e-3: w = np.cross(t, [1, 0, .01])
            u = norm(w); U.append(u)
        s.T, s.U = np.array(T), np.array(U)
        s.L = sum(np.linalg.norm(s.P((i+1)/N)-s.P(i/N)) for i in range(N))
    def fr(s, u):
        x = min(max(u, 0), 1)*s.N; i = min(int(x), s.N-1); f = x-i
        T = norm(s.T[i]*(1-f)+s.T[i+1]*f); U = norm(s.U[i]*(1-f)+s.U[i+1]*f)
        return T, U, np.cross(U, T)
    def pt(s, u, a):
        T, U, S = s.fr(u); c, d = math.cos(a), math.sin(a); k = 2/s.e
        return s.P(u) + S*s.W(u)*math.copysign(abs(c)**k, c) + U*s.H(u)*math.copysign(abs(d)**k, d)
    def at(s, u, deg):
        """surface point, outward normal, along-body dir, around-body dir"""
        a = math.radians(deg); h = .004
        u0, u1 = max(0, u-h), min(1, u+h)
        p = s.pt(u, a); du = norm(s.pt(u1, a)-s.pt(u0, a)); da = norm(s.pt(u, a+.02)-s.pt(u, a-.02))
        n = norm(np.cross(du, da)); r = p - s.P(u)
        if np.dot(n, r) < 0: n = -n
        return p, n, du, da

class Model:
    def __init__(s, name, seed=1):
        s.name = name; s.B = []; s.rnd = random.Random(seed); s.part = 'Body'
        s.rig = {'Body': dict(parent=None, pivot=[0, 0, 0], axis=[0, 1, 0], amp=0, freq=1, phase=0)}
    # --- rig -------------------------------------------------------------
    def joint(s, name, pivot, axis=(0, 1, 0), amp=10, freq=1, phase=0, parent='Body'):
        s.rig[name] = dict(parent=parent, pivot=[float(x) for x in pivot], axis=[float(x) for x in norm(axis)],
                           amp=amp, freq=freq, phase=phase)
        return name
    # --- primitives ------------------------------------------------------
    def shade(s, c, j):
        f = 1 + j*s.rnd.choice((-1, -.35, 0, .35, 1))
        return tuple(int(min(255, max(0, round(x*f/3)*3))) for x in rgb(c))
    def add(s, p, R, size, col, shape=BOX, style=BRICK, glow=False, part=None, j=.09):
        if col is None: return
        if isinstance(col, tuple) and len(col) == 2: col, glow = col
        s.B.append((np.asarray(p, float), np.asarray(R, float), tuple(max(.02, float(x)) for x in size),
                    s.shade(col, j), shape, style, bool(glow), part or s.part))
    def box(s, p, size, col, yaw=0, pitch=0, roll=0, **k):
        s.add(p, euler(yaw, pitch, roll), size, col, **k)
    def bar(s, p, q, w, d, col, up=(0, 1, 0), **k):
        """box stretched from p to q (length on local Y)"""
        p, q = np.asarray(p, float), np.asarray(q, float)
        s.add((p+q)/2, frame(q-p, up), (w, np.linalg.norm(q-p), d), col, **k)
    def spike(s, p, dirn, length, w, d, col, up=(0, 0, 1), **k):
        k.setdefault('shape', SPIKE); dirn = norm(dirn)
        s.add(np.asarray(p)+dirn*length*.5, frame(dirn, up), (w, length, d), col, **k)
    def rod(s, pts, r0, r1, n, col, **k):
        """thin curved rod, one block per segment"""
        f = curve(pts) if not callable(pts) else pts
        for i in range(n):
            t = i/n; r = r0+(r1-r0)*t; c = col(t) if callable(col) else col
            a, b = f(t), f((i+1)/n)
            s.bar(a, b+(b-a)*.12, r*2, r*2, c, up=(.3, .1, 1), **k)
    # --- surfaces --------------------------------------------------------
    def loft(s, L, size, col, thick=None, u0=0, u1=1, part=None, j=.09, lift=.12, aspect=1.0, cap=True, **k):
        """tile a Loft with bricks. col(u, deg, p) -> colour | None | (colour, glow)"""
        rows = max(2, round(L.L*(u1-u0)/(size*aspect))); du = (u1-u0)/rows
        thick = thick or size*.55
        for i in range(rows):
            u = u0+(i+.5)*du
            A = np.linspace(0, 2*math.pi, 73); ring = np.array([L.pt(u, a) for a in A])
            cum = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(ring, axis=0), axis=1))])
            n = max(4, round(cum[-1]/size)); arc = cum[-1]/n; off = .5*(i % 2)
            for q in range(n):
                a = np.interp((q+off+.25) % n*arc, cum, A); deg = (math.degrees(a)+90) % 360-90
                p, nn, t, _ = L.at(u, math.degrees(a))
                c = col(u, deg, p) if callable(col) else col
                if c is None: continue
                X = norm(np.cross(nn, t)); R = np.column_stack([X, nn, np.cross(X, nn)])
                ln = np.linalg.norm(L.pt(min(1, u+du/2), a)-L.pt(max(0, u-du/2), a))
                pr = part(u) if callable(part) else part
                k.setdefault('shape', SKIN); s.add(p-nn*(thick/2-s.rnd.random()*lift*size), R, (arc*1.1, thick, max(ln*1.12, size*.5)), c, part=pr, j=j, **k)
        for u, on in ((u0, u0 == 0), (u1, u1 == 1)):         # close the ends
            if not (cap and on): continue
            w, h = L.W(u), L.H(u); T, U, S = L.fr(u); T = -T if u == 0 else T; c0 = L.P(u)
            if min(w, h) < size*.3: continue
            a, b = max(1, round(2*w/size)), max(1, round(2*h/size)); R = np.column_stack([S, T, np.cross(S, T)])
            for i in range(a):
                for q in range(b):
                    x, y = ((i+.5)/a*2-1), ((q+.5)/b*2-1)
                    if x*x+y*y > 1.05: continue
                    p = c0+S*x*w+U*y*h; c = col(u, math.degrees(math.atan2(y, x)) if y > -abs(x)*9 else -90, p) if callable(col) else col
                    s.add(p-T*(thick*.5-s.rnd.random()*lift*size), R, (2*w/a*1.05, thick, 2*h/b*1.05), c, part=part(u) if callable(part) else part, j=j, **k)
    def scales(s, L, u0, u1, rows, a0, a1, step, length, col, lift=.35, flow=1, w=1.25, d=.35, part=None, droop=0, j=.12, **k):
        """overlapping shards (fur / leaves / scales) laid along a Loft"""
        for i in range(rows):
            u = u0+(u1-u0)*(i+.5)/rows
            span = abs(a1-a0)/360*math.pi*(L.W(u)+L.H(u)); n = max(1, round(span/step))
            for q in range(n):
                a = a0+(a1-a0)*(q+.5*(i % 2)+.25+s.rnd.uniform(-.15, .15))/n
                p, nn, t, _ = L.at(u, a)
                c = col(u, a, p) if callable(col) else col
                if c is None: continue
                ln = (length(u) if callable(length) else length)*s.rnd.uniform(.8, 1.2)
                dr = norm(t*flow+nn*(lift+s.rnd.uniform(-.1, .1))+V(0, -droop, 0))
                pr = part(u) if callable(part) else part
                s.spike(p-nn*step*.12-dr*ln*.1, dr, ln, step*w, step*d, c, up=nn, part=pr, j=j, **k)
    def sheet(s, root, tip, nu, nv, thick, col, bow=None, part=None, gap=1.06, taper=0, **k):
        """fin / sail / leaf: blocks between a root curve and a tip curve"""
        f = root if callable(root) else curve(root); g = tip if callable(tip) else curve(tip)
        S = lambda u, v: f(u)*(1-v)+g(u)*v+(bow(u, v) if bow else 0)
        for i in range(nu):
            for q in range(nv):
                u, v = (i+.5)/nu, (q+.5)/nv; c = col(u, v) if callable(col) else col
                if c is None: continue
                a = S(u-.5/nu, v); b = S(u+.5/nu, v); lo = S(u, v-.5/nv); hi = S(u, v+.5/nv)
                Y = norm(hi-lo); X = b-a; X = norm(X-Y*np.dot(X, Y)); Z = np.cross(X, Y)
                s.add((lo+hi)/2+Z*s.rnd.uniform(-.12, .12)*thick, np.column_stack([X, Y, Z]),
                      (max(np.linalg.norm(b-a)*gap, thick*.6), np.linalg.norm(hi-lo)*1.06, thick*(1-taper*v)), c, part=part, **k)
    def ball(s, c, r, size, col, **k):
        c = np.asarray(c, float); r = np.broadcast_to(np.asarray(r, float), 3)
        f = lambda u: math.sqrt(max(1e-4, 1-(2*u-1)**2))
        s.loft(Loft([c-V(0, 0, r[2]), c, c+V(0, 0, r[2])], lambda u: r[0]*f(u), lambda u: r[1]*f(u)), size, col, **k)
    # --- details ---------------------------------------------------------
    def eye(s, p, n, r, iris, glow=False, k=7, up=(0, 1, 0), white='#f7f7f2', rim='#15151c', look=(0, 0), pupil=.42, ring=.24, slit=False, brow=None, angry=25, part=None):
        n = norm(n); X = norm(np.cross(up, n)); Y = np.cross(n, X); c = 2*r/k; R = np.column_stack([X, Y, n])
        for i in range(k):
            for q in range(k):
                x, y = (i-(k-1)/2)*c, (q-(k-1)/2)*c; d = math.hypot(x, y)/r
                if d > 1.0: continue
                e = math.hypot((x-look[0]*r)*(2.1 if slit else 1), (y-look[1]*r)*(.75 if slit else 1))/r
                h = r*.34*(1-d*d)
                if d > .84: cc, g = rim, False
                elif x*np.sign(X[2] or 1)/r > -.5 and math.hypot(x/r+.22, y/r-.34) < .2: cc, g, h = '#ffffff', True, h+c*.2
                elif e < pupil: cc, g = '#0b0b12', False
                elif e < pupil+ring or white is None: cc, g = iris, glow
                else: cc, g = white, False
                s.add(np.asarray(p)+X*x+Y*y+n*h*.5, R, (c*1.04, c*1.04, r*.35+h), cc, glow=g, part=part, j=.03)
        if brow:
            sgn = 1 if np.dot(X, [0, 0, -1]) > 0 else -1
            if abs(n[2]) > .8: sgn = 1 if p[0]*X[0] < 0 else -1
            b = math.radians(-angry*sgn); D = X*math.cos(b)+Y*math.sin(b)
            Q = np.column_stack([D, np.cross(n, D), n])
            s.add(np.asarray(p)+Y*r*.86+n*r*.3, Q, (r*2.3, r*.55, r*.75), brow, part=part)
    def mirror(s, fn):
        """run fn, then add its blocks reflected across X=0 ('L' parts become 'R')"""
        a = len(s.B); rig0 = set(s.rig); fn(); M = np.diag([-1., 1, 1])
        for nm in [r for r in s.rig if r not in rig0]:
            r = dict(s.rig[nm]); r['pivot'] = [-r['pivot'][0], *r['pivot'][1:]]
            ax = r['axis']; r['axis'] = [ax[0], -ax[1], -ax[2]]
            if r['parent'] not in rig0: r['parent'] = r['parent'].replace('L', 'R', 1)
            s.rig[nm.replace('L', 'R', 1)] = r
        for p, R, sz, c, sh, st, g, pt in s.B[a:]:
            s.B.append((M@p, M@R@M, sz, c, sh, st, g, pt if pt in rig0 else pt.replace('L', 'R', 1)))

def euler(yaw=0, pitch=0, roll=0):
    y, p, r = map(math.radians, (yaw, pitch, roll)); c, s = math.cos, math.sin
    Ry = np.array([[c(y), 0, s(y)], [0, 1, 0], [-s(y), 0, c(y)]])
    Rx = np.array([[1, 0, 0], [0, c(p), -s(p)], [0, s(p), c(p)]])
    Rz = np.array([[c(r), -s(r), 0], [s(r), c(r), 0], [0, 0, 1]])
    return Ry@Rx@Rz

def frame(y, up):
    """rotation whose local Y is y and local Z leans toward up"""
    Y = norm(y); up = np.asarray(up, float); Z = up-Y*np.dot(up, Y)
    if np.linalg.norm(Z) < 1e-4: Z = np.cross(Y, [1, .1, 0])
    Z = norm(Z); return np.column_stack([np.cross(Y, Z), Y, Z])
