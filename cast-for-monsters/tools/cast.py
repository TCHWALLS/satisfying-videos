"""Casting numbers, and a simulated player that checks how long they take. Run it to print the pacing.
Strength = Power x rod. Distance climbs with the logarithm of strength, so each zone needs many times more than the last."""
import math, random
LEN, ZONES = 150, 10
SHORE = 30                # studs from the lane start to open water: the shortest cast there is
# (name, power each second, cost). The training zone levels up exactly like the tank does.
GYMS = [('Practice Dock', 1, 0), ('Bungee Post', 4, 50), ('Barrel Hoist', 15, 25000.0), ('Anchor Swing', 60, 10000000.0), ('Neon Hoops', 250, 750000000.0), ('Giant Reel', 1000.0, 80000000000.0), ('Lava Forge', 4000.0, 8000000000000.0), ('Storm Tower', 15000.0, 600000000000000.0), ('Kraken Tug', 60000.0, 5e+16), ('Titan Shrine', 250000.0, 4e+18)]
# (name, strength multiplier, cost)
RODS = [('Driftwood Stick', 1, 0), ('Bamboo Rod', 1.5, 25), ('Fiberglass Rod', 2.5, 15000.0), ('Coral Rod', 4, 4000000.0), ('Steel Rod', 7, 300000000.0), ('Neon Rod', 12, 30000000000.0), ('Magma Rod', 20, 3000000000000.0), ('Storm Rod', 35, 250000000000000.0), ('Kraken Rod', 60, 2.5e+16), ('Titan Trident', 100, 2e+18)]
# strength needed to reach the start of each zone, then the end of the last one
REACH = [1, 450, 1.1e4, 3e5, 6e6, 1.2e8, 2e9, 3e10, 5e11, 6.5e12, 8e13]
TANKS = [0, 150, 7e4, 1.5e7, 1.5e9, 1.5e11, 1.3e13, 1e15, 1e17, 8e18]      # tank upgrade costs, priced against the same income
TAP = .25                 # each tap adds a quarter second of training, up to 4 taps a second, so tapping doubles the speed
CAST = [('Perfect', .06, 1.15), ('Great', .2, 1.05), ('Good', .55, 1), ('Weak', 1, .85)]      # timing bar: distance from the middle, distance multiplier
REBIRTH = dict(first=3, max=8, bonus=1)      # rebirth k needs strength to reach zone first+k-1; resets Power, each adds +100% training for good

def distance(strength):
    if strength <= 1: return float(SHORE)
    for z in range(ZONES):
        if strength < REACH[z+1]: a = LEN*z if z else SHORE; return a+(LEN*(z+1)-a)*math.log(strength/REACH[z])/math.log(REACH[z+1]/REACH[z])
    return float(LEN*ZONES)

TARGET = [0, 2, 8, 22, 50, 105, 210, 420, 840, 1600, 3000]                  # minutes of active play to reach each zone; the costs above were solved from this
def simulate(reach=REACH, active=True, seed=1, limit=6000, out=None, snap=()):
    """25 s training then one 15 s cast, over and over, always buying the cheapest upgrade it can afford."""
    r = random.Random(seed); T = reach; cash = t = 0; power = 1; gym = rod = tank = reb = 0; fish = []; z = 0; log = [(0, 0)]
    shots = []
    while t < limit*60 and z < ZONES:
        if len(shots) < len(snap) and t >= snap[len(shots)]*60: shots.append(dict(minutes=snap[len(shots)], power=power, cash=round(cash), gym=gym+1, rod=rod+1, tank=tank+1, rebirths=reb, fish=fish, best=z))
        t += 40; inc = sum(fish); cash += inc*40; power += GYMS[gym][1]*(2 if active else 1)*(1+reb*REBIRTH['bonus'])*25; s = power*RODS[rod][1]
        while True:
            if s < T[z+1]: break
            z += 1; log.append((z, t/60))
            if z == ZONES: break
        if z == ZONES: break
        q = r.random()*100; m = 1 if q < 60 else 4 if q < 85 else 20 if q < 95 else 75 if q < 99 else 300 if q < 99.9 else 2500
        h = max(0, sum(s >= x for x in T)-1); fish = sorted(fish+[25**min(h, 9)*m], reverse=True)[:tank+3]
        while True:
            opts = [(L[i+1], k) for k, L, i in (('gym', [g[2] for g in GYMS], gym), ('rod', [g[2] for g in RODS], rod), ('tank', TANKS, tank)) if i < 9]
            if not opts or min(opts)[0] > cash: break
            c, k = min(opts); cash -= c
            if k == 'gym': gym += 1
            elif k == 'rod': rod += 1
            else: tank += 1
            if out is not None: out.append((t/60, k, dict(gym=gym, rod=rod, tank=tank)[k]+1))
        if reb < REBIRTH['max'] and z >= REBIRTH['first']+reb-1: reb += 1; power = 1; out is not None and out.append((t/60, 'rebirth', reb))
    return shots if snap else log

if __name__ == '__main__':
    import statistics as st
    for act in (True, False):
        R = [dict(simulate(REACH, act, k)) for k in range(15)]; print('tapping' if act else 'idle   ', ' '.join(f'Z{z+1} {st.median(x.get(z, 6000) for x in R):.0f}m' for z in range(1, ZONES+1)))
    o = []; simulate(REACH, True, 3, out=o); print(' '.join(f'{k}{n}@{t:.0f}' for t, k, n in o))
