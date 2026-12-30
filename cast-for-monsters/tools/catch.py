"""The catch: something bites, then the player reels it in or lets it swim. All odds live here and are shown to the player.
Letting it swim ends one way each round: it gets away, it grows a size, it mutates, a bigger fish eats it (one rarity up), or nothing happens.
What the player sees in the water before choosing (the omen) changes the odds for that round, so the choice is a real one."""
import functools
RARITY = [('Common', 60, 1), ('Uncommon', 25, 4), ('Rare', 10, 20), ('Epic', 4, 75), ('Legendary', .9, 300), ('Secret', .1, 2500)]      # name, chance %, income multiplier
SIZE = [('Normal', 1, 1), ('Big', 2, 1.35), ('Huge', 5, 1.8), ('Massive', 15, 2.5), ('Colossal', 50, 3.6)]      # name, income multiplier, model scale
MUTATION = [('None', 1, 0), ('Golden', 2, 60), ('Neon', 4, 25), ('Frozen', 8, 11), ('Radioactive', 20, 3.5), ('Prismatic', 100, .5)]      # name, income multiplier, chance % when a fish mutates
LOSS = [10, 20, 30, 40, 50, 60]                    # % chance it gets away in rounds 1 to 6; after that it has to be reeled in
SWIM = dict(grow=16, mutate=4, eaten=2.5)          # % of the time when it does not get away; the rest of the time nothing happens
OMEN = [('Calm water', 60, dict()), ('A big shadow is circling', 22, dict(eaten=14)), ('It is feeding', 12, dict(grow=45)), ('The line is fraying', 6, dict(loss=20))]      # text, chance %, what it changes
SECONDS = 12                                      # time to choose; no choice means reel in
MM = sum(m*c for _, m, c in MUTATION)/100

def odds(rnd, omen):
    o = OMEN[omen][2]; loss = min(95, LOSS[rnd]+o.get('loss', 0)); k = 100-loss; s = {q: o.get(q, SWIM[q]) for q in SWIM}; return dict(loss=loss, **{q: k*v/100 for q, v in s.items()})
@functools.lru_cache(None)
def best(rar, size, mut, rnd):
    """income of a fish played perfectly from here, before the omen is known"""
    now = RARITY[rar][2]*SIZE[size][1]*MUTATION[mut][1]
    if rnd >= len(LOSS): return now
    e = 0
    for i, (_, c, _) in enumerate(OMEN): e += c/100*max(now, swim_value(rar, size, mut, rnd, i))
    return e
def swim_value(rar, size, mut, rnd, omen):
    o = odds(rnd, omen); stay = 100-o['loss']; v = 0
    g = o['grow'] if size < 4 else 0; m = o['mutate'] if mut == 0 else 0; x = o['eaten'] if rar < 5 else 0
    if g: v += g*best(rar, size+1, mut, rnd+1)
    if m: v += m/100*sum(c*best(rar, size, i, rnd+1) for i, (_, _, c) in enumerate(MUTATION) if c)
    if x: v += x*best(rar+1, 0, mut, rnd+1)
    return (v+(stay-g-m-x)*best(rar, size, mut, rnd+1))/100
def play(r, careful=1.0):
    """one simulated catch; careful > 1 reels in earlier than perfect play. Returns income multiplier or 0"""
    pick = lambda L, k: r.choices(range(len(L)), [q[k] for q in L])[0]; rar, size, mut = pick(RARITY, 1), 0, 0
    for rnd in range(len(LOSS)):
        om = pick(OMEN, 1); now = RARITY[rar][2]*SIZE[size][1]*MUTATION[mut][1]
        if swim_value(rar, size, mut, rnd, om) < now*careful: return now
        o = odds(rnd, om); q = r.random()*100
        if q < o['loss']: return 0
        q -= o['loss']
        if q < o['grow']: size = min(4, size+1)
        elif q < o['grow']+o['mutate']: mut = mut or pick(MUTATION, 2)
        elif q < o['grow']+o['mutate']+o['eaten'] and rar < 5: rar, size = rar+1, 0
    return RARITY[rar][2]*SIZE[size][1]*MUTATION[mut][1]
if __name__ == '__main__':
    import random
    b0 = sum(c*m for _, c, m in RARITY)/100; b1 = sum(c*best(i, 0, 0, 0) for i, (_, c, _) in enumerate(RARITY))/100; print(f'always reel {b0:.2f}, perfect play {b1:.2f} ({b1/b0:.2f}x)')
    for i, (n, _, m) in enumerate(RARITY): print(n, 'swim is worth', ' '.join(f'{swim_value(i, 0, 0, k, 0)/m:.2f}' for k in range(6)), '| shadow', ' '.join(f'{swim_value(i, 0, 0, k, 1)/m:.2f}' for k in range(6)), '| big one', ' '.join(f'{swim_value(i, 2, 1, k, 0)/m/10:.2f}' for k in range(6)))
    r = random.Random(1); R = [play(r, 1.1) for _ in range(20000)]; print('got away', sum(q == 0 for q in R)/200, '% of catches; middle fish', sorted(q for q in R if q)[len([q for q in R if q])//2])
