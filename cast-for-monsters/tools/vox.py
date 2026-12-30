"""Stud-voxel sculpting kit.

A model is one 3D grid of cubes. Shapes are carved, painted and merged on that grid, so
neighbouring parts always share whole block faces. finish() proves it: every model must be a
single connected piece, and every animated part must be solid and joined to its parent.

Coordinates are voxels. Creatures face -Z, +Y is up. Shapes are mirrored across X by default.
"""
import math
import numpy as np
sin, cos, pi = np.sin, np.cos, math.pi
DIRS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]

def curve(pts):
    P = np.array(pts, float); n = len(P)-1; Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    def f(u):
        x = np.clip(np.asarray(u, float), 0, 1)*n; i = np.minimum(x.astype(int), n-1); t = (x-i)[..., None]; a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[i+3]
        return .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)
    return f
def prof(*pairs):
    xs, ys = zip(*pairs)
    def f(u):
        u = np.asarray(u, float); i = np.clip(np.searchsorted(xs, u, 'right')-1, 0, len(xs)-2); X, Y = np.array(xs), np.array(ys, float); t = np.clip((u-X[i])/(X[i+1]-X[i]), 0, 1); t = t*t*(3-2*t)*.6+t*.4
        return Y[i]+(Y[i+1]-Y[i])*t
    return f
def noise(x, y, z, f=.2, seed=0):
    """smooth value noise 0..1"""
    p = [np.atleast_1d(np.asarray(q, float))*f+seed*17.3+k*5.1 for k, q in enumerate((x, y, z))]; i = [np.floor(q).astype(np.int64) for q in p]; t = [q-j for q, j in zip(p, i)]; t = [q*q*(3-2*q) for q in t]; o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                h = ((i[0]+a)*73856093 ^ (i[1]+b)*19349663 ^ (i[2]+c)*83492791) & 0xffffff; h = (h*(h*h*15731+789221)+1376312589) & 0x7fffffff
                o = o+(h/0x7fffffff)*(t[0] if a else 1-t[0])*(t[1] if b else 1-t[1])*(t[2] if c else 1-t[2])
    return o if np.ndim(x)+np.ndim(y)+np.ndim(z) else float(o[0])
class Ctx: pass

class Vox:
    def __init__(s, name, size, X, Y, Z):
        """size: studs per voxel. X/Y/Z: (low, high) voxel bounds."""
        s.name, s.size, s.lo = name, size, np.array([X[0], Y[0], Z[0]]); s.n = (X[1]-X[0], Y[1]-Y[0], Z[1]-Z[0])
        s.G = np.zeros(s.n, np.int16); s.Pt = np.zeros(s.n, np.int16); s.pal = [None]; s.ids = {}; s.part = 'Body'; s.parts = ['Body']; s.static = False
        s.rig = {'Body': dict(parent=None, pivot=[0, 0, 0], axis=[0, 1, 0], amp=0, freq=1, phase=0)}; s.log = []
    def C(s, hexv, glow=False):
        k = (hexv.lower(), glow)
        if k not in s.ids: s.ids[k] = len(s.pal); s.pal.append((tuple(int(hexv[i:i+2], 16) for i in (1, 3, 5)), glow))
        return s.ids[k]
    def joint(s, name, pivot, axis=(0, 1, 0), amp=6, freq=1, phase=0, parent='Body', mirror=False):
        for sd in ((1, -1) if mirror else (1,)):
            nm = name if sd > 0 else name.replace('L', 'R', 1); pa = parent if sd > 0 or parent == 'Body' or 'L' not in parent else parent.replace('L', 'R', 1)
            a = np.array(axis, float); a /= np.linalg.norm(a)
            s.rig[nm] = dict(parent=pa, pivot=[float(pivot[0])*sd, float(pivot[1]), float(pivot[2])], axis=[float(a[0]), float(a[1])*sd, float(a[2])*sd], amp=amp, freq=freq, phase=phase)
            if nm not in s.parts: s.parts.append(nm)
        return name
    # ---- sampling ------------------------------------------------------------------
    def reg(s, lo, hi, m=True):
        lo, hi = np.floor(np.asarray(lo, float))-1, np.ceil(np.asarray(hi, float))+1
        if m: r = max(abs(lo[0]), abs(hi[0])); lo[0], hi[0] = -r, r
        a = np.clip(lo-s.lo, 0, s.n).astype(int); b = np.clip(hi-s.lo, 0, s.n).astype(int); sl = tuple(slice(i, j) for i, j in zip(a, b))
        g = np.meshgrid(*[np.arange(i, j)+.5+o for i, j, o in zip(a, b, s.lo)], indexing='ij'); c = Ctx(); c.sl = sl; c.rx, c.y, c.z = g; c.x = np.abs(g[0]) if m else g[0]; return c
    def put(s, c, mask, col, part=None, only=False, under=False):
        G, P = s.G[c.sl], s.Pt[c.sl]
        if only: mask = mask & (G > 0)
        if under: mask = mask & (G == 0)
        if getattr(col, 'local', False):                     # evaluate only where needed
            q = Ctx(); q.x, q.y, q.z = c.x[mask], c.y[mask], c.z[mask]; v = np.zeros(G.shape, np.int64); v[mask] = col(q)
        else: v = col(c) if callable(col) else col
        v = np.broadcast_to(np.asarray(v), G.shape); mask = mask & (v != 0); G[mask] = v[mask]
        if part is None and only: return
        pn = part or s.part
        for sd in (1, -1):
            q = pn if sd > 0 or 'L' not in pn or pn.replace('L', 'R', 1) not in s.rig else pn.replace('L', 'R', 1)
            if q not in s.parts: s.parts.append(q)
            P[mask & ((c.rx > 0) if sd > 0 else (c.rx < 0))] = s.parts.index(q)
    def mixc(s, cols, f=.22, seed=0, th=None):
        """colour picker: big clean patches chosen by smooth noise"""
        ids = np.array([s.C(*c) if isinstance(c, tuple) else s.C(c) for c in cols]); th = th or [i/len(ids) for i in range(1, len(ids))]
        fn = lambda c: ids[np.searchsorted(th, (noise(c.x, c.y, c.z, f, seed)-.5)*1.7+.5)]; fn.local = True; return fn
    # ---- shapes ----------------------------------------------------------------------
    def box(s, lo, hi, col, m=True, **k):
        lo, hi = np.minimum(lo, hi), np.maximum(lo, hi); c = s.reg(lo, hi, m); s.put(c, (c.x > lo[0]) & (c.x < hi[0]) & (c.y > lo[1]) & (c.y < hi[1]) & (c.z > lo[2]) & (c.z < hi[2]), col, **k)
    def ell(s, p, r, col, e=2.4, m=True, **k):
        p = np.array(p, float); r = np.broadcast_to(np.array(r, float), 3); c = s.reg(p-r, p+r, m); q = [(c.x-p[0])/r[0], (c.y-p[1])/r[1], (c.z-p[2])/r[2]]; c.d = sum(np.abs(v)**e for v in q); c.nx, c.ny, c.nz = q; s.put(c, c.d <= 1, col, **k)
    def tube(s, pts, r, col, e=2.3, m=True, up=(0, 1, 0), N=None, part=None, **k):
        """solid along a curve. r(u) -> radius or (half width, half height). ctx: u, a (deg, 90 = top)"""
        f = pts if callable(pts) else curve(pts); N = N or 90; U = np.linspace(0, 1, N+1); Q = f(U); R = r(U) if callable(r) else np.full(N+1, float(r)); W, H = R if isinstance(R, tuple) else (R, R); W, H = np.broadcast_to(W, N+1), np.broadcast_to(H, N+1)
        T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9; up = np.array(up, float); Up = np.empty_like(T); last = up
        for i in range(N+1):
            w = up-T[i]*(up@T[i]); 
            if np.linalg.norm(w) < .25: w = last-T[i]*(last@T[i])
            last = w/(np.linalg.norm(w)+1e-9); Up[i] = last
        S = np.cross(Up, T); rm = max(W.max(), H.max()); c = s.reg(Q.min(0)-rm, Q.max(0)+rm, m); P = np.stack([c.x, c.y, c.z], -1).reshape(-1, 3); best = np.full(len(P), 1e9); u = np.zeros(len(P)); a = np.zeros(len(P))
        for i in range(N+1):
            d = P-Q[i]; near = np.abs(d).max(1) <= rm+1; idx = np.nonzero(near)[0]
            if not len(idx): continue
            d = d[idx]; w, h, t = d@S[i]/max(W[i], .5), d@Up[i]/max(H[i], .5), d@T[i]/max(min(W[i], H[i]), .5); v = np.abs(w)**e+np.abs(h)**e+np.abs(t)**e; b = v < best[idx]; j = idx[b]; best[j] = v[b]; u[j] = U[i]; a[j] = np.degrees(np.arctan2(h[b], w[b]))
        c.u, c.a, c.d = u.reshape(c.x.shape), a.reshape(c.x.shape), best.reshape(c.x.shape); mask = c.d <= 1
        if callable(part):
            nm = part(c.u)
            for q in np.unique(nm): s.put(c, mask & (nm == q), col, part=str(q), **k)
        else: s.put(c, mask, col, part=part, **k)
        return f
    def fin(s, poly, col, at=0, thick=1, slope=(0, 0), plane='x', m=True, **k):
        """flat plate. plane 'x': poly in (z, y). 'y': poly in (x, z), height at + slope*x + slope2*z. 'z': poly in (x, y). ctx: e = distance to edge"""
        A = np.array(poly, float); lo, hi = A.min(0), A.max(0)
        if plane == 'x': c = s.reg((at-thick, lo[1], lo[0]), (at+thick, hi[1], hi[0]), m); a, b, o = c.z, c.y, np.abs(c.x-at) <= thick
        elif plane == 'z': c = s.reg((lo[0], lo[1], at-thick), (hi[0], hi[1], at+thick), m); a, b, o = c.x, c.y, np.abs(c.z-at-slope[0]*c.x) <= thick
        else: ys = [at+slope[0]*p[0]+slope[1]*p[1] for p in poly]; c = s.reg((lo[0], min(ys)-thick, lo[1]), (hi[0], max(ys)+thick, hi[1]), m); a, b, o = c.x, c.z, np.abs(c.y-(at+slope[0]*c.x+slope[1]*c.z)) <= thick
        ins = np.zeros(a.shape, bool); c.e = np.full(a.shape, 1e9)
        for (x0, y0), (x1, y1) in zip(A, np.roll(A, -1, 0)):
            cr = (y0 > b) != (y1 > b); ins ^= cr & (a < (x1-x0)*(b-y0)/((y1-y0) or 1e-9)+x0); L = (x1-x0)**2+(y1-y0)**2 or 1e-9; t = np.clip(((a-x0)*(x1-x0)+(b-y0)*(y1-y0))/L, 0, 1); c.e = np.minimum(c.e, np.hypot(a-x0-t*(x1-x0), b-y0-t*(y1-y0)))
        c.p, c.q = a, b; s.put(c, ins & o, col, **k)
    def paint(s, fn, col, m=True): c = s.reg(s.lo+1, s.lo+np.array(s.n)-1, m); s.put(c, fn(c), col, only=True)
    def cut(s, fn, m=True, lo=None, hi=None): c = s.reg(s.lo+1 if lo is None else lo, s.lo+np.array(s.n)-1 if hi is None else hi, m); G = s.G[c.sl]; G[fn(c)] = 0
    def repart(s, fn, part, m=True): c = s.reg(s.lo+1, s.lo+np.array(s.n)-1, m); s.put(c, fn(c) & (s.G[c.sl] > 0), lambda c: s.G[c.sl].copy(), part=part)
    # ---- details -----------------------------------------------------------------------
    def stamp(s, rows, key, y, z, side='x', x=0, out=1, part=None, m=True):
        """pixel-art plate pressed onto the surface. rows top to bottom; '.' = skip.
        side 'x': columns run front to back from z, on the outer side. 'z': columns run outward from x, on the front."""
        G = s.G; cells = [(j, i, key[ch]) for j, r in enumerate(rows) for i, ch in enumerate(r) if ch != '.']; ox, oy, oz = s.lo
        for sd in ((1, -1) if m else (1,)):
            hit = []
            for j, i, v in cells:
                Y = y-j-oy
                if side == 'x':
                    L = G[:, Y, z+i-oz]; k = np.nonzero(L)[0]; k = k[(k+ox >= 0)] if sd > 0 else k[(k+ox < 0)]; hit.append((k.max() if sd > 0 else k.min()) if len(k) else None)
                else: X = (x+i if sd > 0 else -x-i-1)-ox; k = np.nonzero(G[X, Y, :])[0]; hit.append(k.min() if len(k) else None)
            h = [q for q in hit if q is not None]
            if not h: continue
            md = int(np.median(h)); pl = md+out if (side == 'x' and sd > 0) else md-out
            pn = part or s.part; pn = pn if sd > 0 or pn.replace('L', 'R', 1) not in s.rig else pn.replace('L', 'R', 1); pi_ = s.parts.index(pn)
            for (j, i, v), q in zip(cells, hit):
                Y = y-j-oy
                if q is None: q = pl-(2 if side == 'x' and sd > 0 else -2)
                if side == 'x': r = range(q+1, pl+1) if sd > 0 else range(pl, q)
                else: r = range(pl, q)
                if len(r) > 5: r = [pl]
                for t in (r if len(r) else [q]):
                    w = (t, Y, z+i-oz) if side == 'x' else ((x+i if sd > 0 else -x-i-1)-ox, Y, t); G[w] = v; s.Pt[w] = pi_
    def lip(s, yf, dirn, zs, L, col, gum, part, w=2, front=None, big=()):
        """gum line plus a row of stepped teeth along an open mouth. yf(z): lip height, dirn -1 = upper teeth, +1 = lower.
        zs: tooth positions from the hinge forward. front: (z, [x...]) teeth across the front"""
        G, ox, oy, oz = s.G, *s.lo; pi_ = s.parts.index(part)
        def tooth(i0, i1, k0, k1, y, l):
            for t in range(-1, l):
                n = 0 if t < l-2 else 1
                a, b = (i0, i1) if i1-i0 < 2 or not n else (i0+(i0+ox >= 0), i1-(i0+ox < 0)); Y = y+dirn*t-oy-(dirn < 0)
                sl = (slice(a, b), Y, slice(k0, k1-(n if k1-k0 > 1 else 0))); G[sl] = gum if t < 0 else col; s.Pt[sl] = pi_
        for n, z in enumerate(zs):
            y = int(yf(z)); k = int(math.floor(z))-oz; row = np.nonzero(G[:, y-oy-(dirn > 0), k])[0]
            if not len(row): continue
            l = L+(2 if n in big else 0)
            tooth(row.max()-w+1, row.max()+1, k, k+w, y, l); tooth(row.min(), row.min()+w, k, k+w, y, l)
        if front:
            for n, x in enumerate(front):
                y = int(yf(zs[-1]-w)); i = int(x)-ox; col_ = np.nonzero(G[i, y-oy-(dirn > 0), :])[0]
                if len(col_): k = col_.min(); l = L-(n % 2); tooth(i, i+w, k, k+w, y, l); j = -int(x)-w-ox; tooth(j, j+w, k, k+w, y, l)
    # ---- checks ---------------------------------------------------------------------------
    def comps(s, M):
        """6-connected components: list of index arrays, biggest first"""
        idx = np.full(M.shape, -1, np.int64); pts = np.argwhere(M); idx[M] = np.arange(len(pts)); lab = np.arange(len(pts)); E = []
        for ax in range(3):
            a = [slice(None)]*3; b = [slice(None)]*3; a[ax] = slice(None, -1); b[ax] = slice(1, None); A, B = idx[tuple(a)], idx[tuple(b)]; k = (A >= 0) & (B >= 0); E.append(np.stack([A[k], B[k]]))
        E = np.concatenate(E, 1)
        while E.shape[1]:                                    # hook larger roots onto smaller ones, then flatten
            a, b = lab[E[0]], lab[E[1]]; k = a != b; E = E[:, k]; a, b = a[k], b[k]
            if not len(a): break
            lab[np.maximum(a, b)] = np.minimum(a, b)
            while True:
                n = lab[lab]
                if (n == lab).all(): break
                lab = n
        o = np.argsort(lab, kind='stable'); cuts = np.nonzero(np.diff(lab[o]))[0]+1; return sorted((pts[q] for q in np.split(o, cuts)), key=len, reverse=True) if len(pts) else []
    def weld(s, M, part=None, small=3):
        """join floating pieces of mask M to its main piece with a short run of blocks"""
        cs = s.comps(M)
        if len(cs) < 2: return 0
        main = cs[0]; k = 0
        for c in cs[1:]:
            if len(c) <= small: s.G[tuple(c.T)] = 0; continue
            a = c if len(c) < 1500 else c[::len(c)//1500+1]; b = main if len(main) < 9000 else main[::len(main)//9000+1]; D = ((a[:, None]-b[None])**2).sum(-1); i, j = np.unravel_index(D.argmin(), D.shape); p, q = a[i].copy(), b[j]; v, pt = s.G[tuple(p)], s.Pt[tuple(p)]; k += 1; s.log.append((len(c), int(round(D.min()**.5)), s.parts[pt], (c.min(0)+s.lo).tolist(), (c.max(0)+s.lo).tolist()))
            while (p != q).any():
                ax = np.argmax(np.abs(q-p)); p[ax] += np.sign(q-p)[ax]
                if s.G[tuple(p)] == 0: s.G[tuple(p)] = v; s.Pt[tuple(p)] = pt
            main = np.concatenate([main, c])
        return k
    def finish(s):
        s.weld(s.G > 0)
        for i, n in enumerate(s.parts if not s.static else []):                      # stray bits of an animated part go to whatever they touch
            if i == 0: continue
            cs = s.comps((s.Pt == i) & (s.G > 0))
            for c in cs[1:]:
                nb = {}
                for d in DIRS:
                    q = c+d; ok = ((q >= 0) & (q < s.n)).all(1); q = q[ok]; g = s.G[tuple(q.T)] > 0
                    for t in s.Pt[tuple(q[g].T)]: 
                        if t != i: nb[t] = nb.get(t, 0)+1
                s.Pt[tuple(c.T)] = max(nb, key=nb.get) if nb else 0
        s.check(); return s
    def check(s):
        n = len(s.comps(s.G > 0)); assert n == 1, f'{s.name}: {n} separate pieces'
        for i, nm in enumerate(s.parts if not s.static else []):
            M = (s.Pt == i) & (s.G > 0)
            if not M.any() or i == 0: continue
            assert len(s.comps(M)) == 1, f'{s.name}.{nm}: part in pieces'; par = s.parts.index(s.rig[nm]['parent']); Q = (s.Pt == par) & (s.G > 0); t = 0
            for ax in range(3): t += (np.roll(Q, 1, ax) & M).sum()+(np.roll(Q, -1, ax) & M).sum()
            assert t > 0, f'{s.name}.{nm} does not touch {s.rig[nm]["parent"]}'
    # ---- meshing --------------------------------------------------------------------------
    def quads(s, merge=False, closed=False):
        """[(x, y, z, dir, size, ao, colour, part)]. Hidden overlap is added at joints so bends never open a gap."""
        F = np.pad(s.G > 0, 1); out = []
        if closed: F[:, 0] = True
        if closed and closed != 'floor': F[0], F[-1] = True, True   # never seen: outer walls and underside
        solid = s.G > 0; Fi = np.pad(solid, 1); inner = solid.copy()
        for d in DIRS: inner &= np.roll(Fi, d, (0, 1, 2))[1:-1, 1:-1, 1:-1]
        used = [i for i in range(len(s.parts)) if ((s.Pt == i) & solid).any()]
        for i in used:
            M = (s.Pt == i) & solid
            if len(used) > 1 and not s.static:                                # grow into the parent's hidden core
                par = s.rig[s.parts[i]]['parent']; near = (s.Pt == s.parts.index(par)) & inner if par else np.zeros_like(M)
                kids = [j for j in used if s.rig[s.parts[j]]['parent'] == s.parts[i]]; near = near | (np.isin(s.Pt, kids) & inner); grow = M.copy()
                for _ in range(4):
                    g = grow.copy()
                    for d in DIRS: g |= np.roll(grow, d, (0, 1, 2)) & near
                    grow = g
                M = grow
            Q = np.pad(M, 1) if len(used) > 1 and not s.static else F
            for di, d in enumerate(DIRS):
                e = M & ~np.roll(Q, [-v for v in d], (0, 1, 2))[1:-1, 1:-1, 1:-1]
                p = np.argwhere(e)
                if not len(p): continue
                ax = [k for k in range(3) if d[k] == 0]; q = p+1+np.array(d); ao = np.zeros(len(p), int)
                for b, (sa, sb) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                    da = np.zeros(3, int); da[ax[0]] = sa; db = np.zeros(3, int); db[ax[1]] = sb
                    ao |= (F[tuple((q+da).T)] | F[tuple((q+db).T)] | F[tuple((q+da+db).T)]).astype(int) << b
                col = s.G[tuple(p.T)]; arr = np.column_stack([p, np.full(len(p), di), np.ones(len(p), int), ao, col, np.full(len(p), i)])
                if merge:                                    # 2x2 same-colour unshaded blocks become one quad
                    key = np.zeros(s.n, np.int32); key[tuple(p.T)] = np.where(ao == 0, col+1, 0); base = (p[:, ax[0]] % 2 == 0) & (p[:, ax[1]] % 2 == 0) & (ao == 0); ok = base.copy()
                    for a_, b_ in ((1, 0), (0, 1), (1, 1)): t = p.copy(); t[:, ax[0]] += a_; t[:, ax[1]] += b_; inb = (t < s.n).all(1); t = np.minimum(t, np.array(s.n)-1); ok &= inb & (key[tuple(t.T)] == col+1)
                    done = np.zeros(s.n, bool)
                    for a_ in (0, 1):
                        for b_ in (0, 1): t = p[ok].copy(); t[:, ax[0]] += a_; t[:, ax[1]] += b_; done[tuple(t.T)] = True
                    big = arr[ok].copy(); big[:, 4] = 2; arr = np.concatenate([arr[~done[tuple(p.T)]], big])
                out.append(arr)
        return np.concatenate(out)
