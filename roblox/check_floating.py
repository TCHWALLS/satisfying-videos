"""Finds pieces that are not physically attached to the rest of a model.
Usage: python3 check_floating.py   (needs trimesh, python-fcl, scipy, rtree)"""
import importlib.util, os, sys
import numpy as np, trimesh, fcl
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import kit
from kit import Kit
PALETTE = dict(kit.P)  # some generators swap in their own colours
GAP = .03  # studs; anything further apart than this counts as not touching

def check(kit, ground=True):
    sol = {}
    for part, ts in kit.parts.items():
        for t in ts: sol.setdefault(t[6], [part, t[7], []])[2].append(t[:3])
    ids = list(sol); P = [np.array(sol[i][2]) for i in ids]; lo = np.array([p.min((0, 1)) for p in P]); hi = np.array([p.max((0, 1)) for p in P])
    obj = []
    for p in P:
        v = p.reshape(-1, 3); m = fcl.BVHModel(); m.beginModel(len(v), len(p)); m.addSubModel(v, np.arange(len(v)).reshape(-1, 3)); m.endModel(); obj.append(fcl.CollisionObject(m))
    n = len(ids); par = list(range(n))
    def find(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(n):
        for j in np.nonzero(((lo[i] - GAP <= hi) & (hi[i] + GAP >= lo)).all(1))[0]:
            if j <= i or find(i) == find(j): continue
            d = fcl.distance(obj[i], obj[j], fcl.DistanceRequest(), fcl.DistanceResult())
            inside = ((lo[i] >= lo[j]) & (hi[i] <= hi[j])).all() or ((lo[j] >= lo[i]) & (hi[j] <= hi[i])).all()
            if d <= GAP: par[find(i)] = find(j)
            elif inside:  # buried completely inside another piece
                a, b = (i, j) if (lo[i] >= lo[j]).all() else (j, i)
                h = trimesh.PointCloud(P[b].reshape(-1, 3)).convex_hull
                if h.contains([P[a].reshape(-1, 3).mean(0)])[0]: par[find(i)] = find(j)
    g0 = [i for i in range(n) if ground and abs(lo[i][1]) < .06]  # standing on the ground counts as attached
    for i in g0: par[find(i)] = find(g0[0])
    groups = {}
    for i in range(n): groups.setdefault(find(i), []).append(i)
    main = max(groups.values(), key=lambda g: (sum(np.prod(hi[i] - lo[i]) for i in g)))
    return [(sol[ids[g[0]]][0], len(g), sorted({sol[ids[i]][1] for i in g}), lo[g].min(0).round(1).tolist(), hi[g].max(0).round(1).tolist()) for g in groups.values() if g is not main], lo.min(0), hi.max(0)

if __name__ == "__main__":
    bad = 0
    for d, m in (("machines", "generate_machines"), ("stations", "generate_stations"), ("deposits", "generate_deposits"), ("tools", "generate_advanced_tools"), ("armor", "generate_armor"), ("accessories", "generate_accessories"), ("creatures", "generate_creatures")):
        kit.P.clear(); kit.P.update(PALETTE); kit.ROWS[:] = list(PALETTE)
        sp = importlib.util.spec_from_file_location(m, f"{HERE}/{d}/{m}.py"); mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
        for g in mod.GROUPS.values():
            for name, f in g.items():
                k = getattr(mod, 'Rig', Kit)(1); f(k); getattr(mod, 'fuse', lambda k: k)(k); fl = []
                for sub in ([{p: t} for p, t in k.parts.items()] if d == "armor" else [k.parts]):  # armor parts sit on separate limbs
                    k.parts = sub; fl += check(k, d not in ("tools", "armor", "accessories", "creatures"))[0]
                bad += len(fl)
                if fl: print(f"{name}: {len(fl)} loose"); [print("    ", *x) for x in fl[:9]]
    print("loose pieces:", bad); sys.exit(bool(bad))
