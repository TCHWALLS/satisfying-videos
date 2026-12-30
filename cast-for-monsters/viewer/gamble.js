// The catch: reel in or let it swim. Same rules as roblox/scripts/CatchRules.luau; the numbers come from tools/catch.py
export function odds(C, round, omen) { const ch = C.omen[omen].change, loss = Math.min(95, C.loss[round] + (ch.loss || 0)), k = (100 - loss) / 100, o = { loss }; for (const q of ['grow', 'mutate', 'eaten']) o[q] = k * (ch[q] ?? C.swim[q]); return o; }
export function pick(list, key, rng) { const all = list.reduce((a, b) => a + b[key], 0); let q = rng() * all; for (let i = 0; i < list.length; i++) if ((q -= list[i][key]) < 0) return i; return list.length - 1; }
const some = (L, rng) => L[Math.floor(rng() * L.length)];
export function hook(C, roster, zone, rng = Math.random) { const rarity = pick(C.rarity, 'chance', rng); return { c: some(roster.zones[zone - 1].filter(c => c.rarity === rarity + 1), rng), zone, rarity, size: 0, mut: 0, round: 0, omen: pick(C.omen, 'chance', rng) }; }
export const worth = (C, f) => 25 ** (f.zone - 1) * C.rarity[f.rarity].income * C.size[f.size].income * C.mutation[f.mut].income;
export const last = (C, f) => f.round >= C.loss.length;
// what can still happen to this fish, in %, exactly as it will be rolled
export function chances(C, f) { const o = odds(C, f.round, f.omen); if (f.size >= C.size.length - 1) o.grow = 0; if (f.mut) o.mutate = 0; if (f.rarity >= C.rarity.length - 1) o.eaten = 0; return o; }
// a sign that cannot help or hurt this fish is shown as calm water, so signs never mislead
export function sign(C, f) { const o = chances(C, f), k = Object.keys(C.omen[f.omen].change); return k.length && k.every(q => !o[q]) ? 0 : f.omen; }
export function swim(C, roster, f, rng = Math.random) {
  const o = chances(C, f); let q = rng() * 100; if ((q -= o.loss) < 0) return 'lost'; f.round++; f.omen = pick(C.omen, 'chance', rng);
  if ((q -= o.grow) < 0) { f.size++; return 'grow'; } if ((q -= o.mutate) < 0) { f.mut = pick(C.mutation, 'chance', rng); return 'mutate'; }
  if ((q -= o.eaten) < 0) { f.rarity++; f.size = 0; f.c = some(roster.zones[f.zone - 1].filter(c => c.rarity === f.rarity + 1), rng); return 'eaten'; } return 'nothing';
}
export const title = (C, f) => [f.size && C.size[f.size].name, f.mut && C.mutation[f.mut].name, f.c.name].filter(Boolean).join(' ');
