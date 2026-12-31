// All content and money maths. No DOM in here, so it can be tested in Node.
const G = 1.13; // each business level costs 13% more than the last
const STEPS = [10, 25, 50, 100, 150, 200, 250, 300, 350, 400, 450, 500]; // levels that double a business
const BIZ = [ // name, kind, emoji, tile colour, first cost, income per second per level
  ['Lemonade stand', 'Food', '🍋', '#f59e2c', 3, .06],
  ['Shoe shine', 'Shops', '👞', '#a5673f', 30, .45],
  ['Hot dog cart', 'Food', '🌭', '#e2553d', 220, 2.4],
  ['Bike couriers', 'Transport', '🚲', '#25a6bd', 1500, 13],
  ['Corner shop', 'Shops', '🏪', '#8b55e0', 9500, 62],
  ['Laundromat', 'Shops', '🧺', '#3f86e8', 60e3, 290],
  ['Food trucks', 'Food', '🚚', '#e88a25', 340e3, 1250],
  ['Gym chain', 'Shops', '🏋️', '#d8456b', 2e6, 5600],
  ['Taxi fleet', 'Transport', '🚕', '#d9ac16', 12e6, 25e3],
  ['Nightclub', 'Food', '🪩', '#a43fd0', 70e6, 11e4],
  ['Game studio', 'Tech', '🎮', '#4d63ee', 420e6, 5e5],
  ['Hotel chain', 'Property', '🏨', '#2a9f86', 2.6e9, 2.3e6],
  ['Airline', 'Transport', '✈️', '#3795d6', 16e9, 1.05e7],
  ['Robot factory', 'Tech', '🤖', '#6d7c96', 95e9, 4.8e7],
  ['Space company', 'Tech', '🚀', '#e0506a', 600e9, 2.3e8],
].map(([n, k, e, c, cost, inc], i) => ({ i, n, k, e, c, cost, inc: inc * .84 ** i }));

const JOBS = [ // name, emoji, pay per shift, training cost, shifts needed in the job before
  ['Can collector', '🥫', 1, 0, 0], ['Dishwasher', '🍽️', 5, 15, 3], ['Cashier', '🛒', 22, 120, 4],
  ['Bus driver', '🚌', 110, 900, 5], ['Electrician', '🔌', 600, 6e3, 6], ['Shop manager', '🗂️', 3500, 4e4, 7],
  ['Lawyer', '⚖️', 25e3, 3e5, 8], ['Surgeon', '🩺', 2e5, 2.5e6, 9], ['Bank director', '🏦', 1.6e6, 25e6, 10],
  ['CEO', '👑', 15e6, 3e8, 12], ['Chair of everything', '🌍', 2e8, 6e9, 15],
].map(([n, e, pay, cost, need], i) => ({ i, n, e, pay, cost, need }));
const SHIFT = 30;

const COINS = [ // face value, seconds of income it is also worth, colours
  { n: 'Penny', v: .01, s: .03, c: ['#f0a06a', '#b5602f'], r: 8 },
  { n: 'Nickel', v: .05, s: .07, c: ['#e8edf2', '#8c98a6'], r: 9 },
  { n: 'Dime', v: .10, s: .12, c: ['#f6fafd', '#9fadbb'], r: 7.5 },
  { n: 'Quarter', v: .25, s: .3, c: ['#fff', '#8794a3'], r: 10.5 },
  { n: 'Dollar', v: 1, s: .8, c: ['#8fd19a', '#3f8a55'], r: 12, bill: 1 },
  { n: 'Gold coin', v: 5, s: 2, c: ['#ffe58a', '#d1910f'], r: 12 },
  { n: 'Diamond', v: 25, s: 6, c: ['#d5f6ff', '#4fb4dd'], r: 11, gem: 1 },
];
const STAGES = [ // name, lifetime earnings to reach it, coin weights
  { n: 'Back alley', at: 0, w: [50, 26, 16, 8, 0, 0, 0] },
  { n: 'Side street', at: 400, w: [34, 28, 20, 15, 3, 0, 0] },
  { n: 'High street', at: 4e4, w: [18, 24, 24, 26, 7, 1, 0] },
  { n: 'Downtown', at: 4e6, w: [8, 16, 24, 34, 15, 3, 0] },
  { n: 'Bank district', at: 5e8, w: [0, 10, 20, 40, 23, 6.5, .5] },
  { n: 'Billionaires’ bay', at: 4e10, w: [0, 0, 16, 40, 31, 11.5, 1.5] },
  { n: 'The moon', at: 1e12, w: [0, 0, 6, 34, 36, 20, 4] },
];
const UPS = {
  eye: { n: 'Sharp eyes', e: '👁️', d: 'Every coin is worth 30% more', max: 60, cost: l => 1.2 * 1.6 ** l },
  street: { n: 'Busier street', e: '🚶', d: 'More people walk by and drop coins', max: 20, cost: l => 6 * 2.3 ** l },
  shoes: { n: 'Better shoes', e: '👟', d: 'You walk to coins faster', max: 12, cost: l => 12 * 2.8 ** l },
  dog: { n: 'Fetch dog', e: '🐕', d: 'A dog that brings you coins', max: 8, cost: l => 300 * 6 ** l },
};

const CITIES = [['Miami', .5], ['Paris', 1], ['Tokyo', 1.6], ['Dubai', 2.6], ['New York', 4]];
const HOMES = [['Studio flat', 4e4], ['Townhouse', 8e5], ['Villa', 16e6], ['Penthouse', 320e6], ['Palace', 6e9]];
const ASSETS = [];
CITIES.forEach(([c, f], ci) => HOMES.forEach(([n, p], ti) =>
  ASSETS.push({ id: `h${ci}${ti}`, k: 'Homes', n, city: c, ci, ti, cost: p * f, rent: p * f / 12000 })));
const lux = (k, l) => l.forEach(([n, cost, st], ti) => ASSETS.push({ id: k[0] + ti, k, n, ti, cost, st: st / 100 }));
lux('Cars', [['Rusty hatchback', 2500, 2], ['Family saloon', 3e4, 3], ['Big four-by-four', 25e4, 4], ['Open-top roadster', 2e6, 5], ['Supercar', 18e6, 7], ['One-of-one hypercar', 150e6, 9]]);
lux('Jets', [['Propeller plane', 40e6, 7], ['Light jet', 350e6, 9], ['Long-range jet', 3e9, 12], ['Private jumbo', 3e10, 16]]);
lux('Yachts', [['Speedboat', 15e6, 5], ['Sailing yacht', 2e8, 8], ['Superyacht', 2e9, 12], ['Gigayacht', 2.5e10, 16]]);
lux('Islands', [['Sandbar', 1e9, 12], ['Palm island', 1e10, 16], ['Volcano island', 8e10, 22], ['Your own country', 4e11, 35]]);

const MUSEUM = [['Bronze age jug', '🏺', 1e5, 2], ['Old master’s violin', '🎻', 5e5, 3], ['Knight’s swords', '⚔️', 25e5, 3], ['Lost painting', '🖼️', 12e6, 4], ['Royal egg', '🥚', 6e7, 4], ['Opera mask', '🎭', 3e8, 5], ['Marble giant', '🗿', 12e8, 6], ['Raptor skeleton', '🦖', 5e9, 7], ['Emperor’s crown', '👑', 2e10, 8], ['Sea king’s trident', '🔱', 7e10, 10], ['Heart-size diamond', '💎', 2e11, 12], ['A piece of Saturn', '🪐', 5e11, 16]]
  .map(([n, e, cost, p], i) => ({ i, n, e, cost, p: p / 100 }));

const MARKET = [ // symbol, name, kind, colour, fair price, wobble
  ['PLUM', 'Plum Computers', 'Tech', '#8a4fd6', 104, .006], ['ZAPP', 'Zapp Motors', 'Cars', '#e0484d', 88, .009],
  ['SOAR', 'Soar Aircraft', 'Travel', '#3a98d8', 31, .006], ['BUNN', 'Bunn Burgers', 'Food', '#ee8b22', 54, .005],
  ['NOVA', 'Nova Screens', 'Tech', '#3f62e0', 57, .006], ['MOOO', 'Happy Cow Dairy', 'Food', '#46a35c', 12, .004],
  ['DIGG', 'Digg Mining', 'Metals', '#8c7355', 23, .008], ['BEAM', 'Sunbeam Energy', 'Power', '#d8a916', 41, .007],
  ['PENI', 'PennyCoin', 'Coin', '#c9762f', .6, .014], ['WOOF', 'Woofcoin', 'Coin', '#cfa336', .19, .018],
  ['MOON', 'Mooncoin', 'Coin', '#7a6be6', 2600, .013], ['BRIK', 'Brikcoin', 'Coin', '#d2603a', 9e4, .010],
].map(([s, n, k, c, p, v]) => ({ s, n, k, c, p, v, coin: k === 'Coin' }));
const NEWS = {
  up: [['{n} can’t keep shelves full', 'Queues went round the block, and then round the next block too.'], ['Boss of {n} spotted smiling', 'Staff say it is the first time since spring. Experts are reaching for calculators.'], ['The chart for {n} needs taller paper', 'Analysts expect bigger profits and have asked for a stepladder.'], ['{n} strikes a giant deal', 'Nobody will say with whom, but the cake had three layers.'], ['Everyone’s grandma is buying {n}', 'Bingo halls are reported to be unusually quiet.'], ['{n} fixes the thing everyone hated', 'Customers are said to be confused by how well it works.']],
  down: [['{n} loses the keys to its warehouse', 'A locksmith has been called. So has a lawyer.'], ['Bad smell at {n} headquarters', 'Investors sniffed around and some have already left.'], ['{n} launch ends in a puddle', 'The demo began well. The sprinklers began shortly afterwards.'], ['{n} sends every customer the same sock', 'Only the left one. Returns are piling up.'], ['Boss of {n} sells their own shares', 'A spokesperson calls it “spring cleaning”. It is not spring.'], ['Rival copies {n}, but better', 'It is also cheaper, and comes in green.']],
};
const RIVALS = [['Pigeon Pete', 4], ['Dot Farrow', 40], ['Marv the Mop', 300], ['Lena Quill', 2500], ['Otis Bramble', 15e3], ['Suki Tamm', 8e4], ['Big Hal Rooker', 4e5], ['Priya Vantz', 1.5e6], ['Gus Orlando-Pike', 6e6], ['Fern Castellan', 2.5e7], ['Ivo Marchetti-Low', 9e7], ['Dame Tilda Crane', 3e8], ['Rex Holloway-Bond', 1e9], ['Yuki Steelgrave', 3.5e9], ['The Baroness Vole', 1.2e10], ['Caspian Drumm', 4e10], ['Zadie Lockhart-Oro', 1.1e11], ['King Aurelio IX', 2.8e11], ['Mortimer Goldwyn', 6e11], ['Augusta Vane', 1e12]]
  .map(([n, w]) => ({ n, w }));
const TITLES = [['Broke', 0], ['Coin finder', 5], ['Hustler', 500], ['Shopkeeper', 1e4], ['Boss', 1e5], ['Millionaire', 1e6], ['Multimillionaire', 1e7], ['Tycoon', 1e8], ['Billionaire', 1e9], ['Multibillionaire', 1e10], ['Mogul', 1e11], ['Richest person ever', 1e12]];
const VAULT = l => 1000 * 10 ** l, VAULTCOST = l => 250 * 10 ** l * 2;

const fresh = () => ({ v: 1, saved: 0, name: 'You', cash: 0, life: 0, all: 0, coins: 0, shifts: 0, biz: BIZ.map(() => 0), spent: BIZ.map(() => 0), up: { eye: 0, street: 0, shoes: 0, dog: 0 }, job: 0, exp: 0, shift: 0, own: {}, mus: {}, hold: {}, bank: 0, vault: 0, tax: { bill: 0, left: 600, late: 0, auto: 0 }, goal: 0, gift: 120, day: '', streak: 0, legacy: 0, boost: { x: 1, t: 0 }, calls: 0, right: 0, trade: 0, won: 0, mute: 0, px: {}, seen: 0, time: 0 });

const doubles = lv => { let k = 0; while (k < STEPS.length && lv >= STEPS[k]) k++; return k; };
const mult = S => {
  let m = 1; for (const a of ASSETS) if (a.st && S.own[a.id]) m += a.st;
  for (const p of MUSEUM) if (S.mus[p.i]) m += p.p;
  return m * (1 + .2 * S.legacy);
};
const bizBase = (S, i) => BIZ[i].inc * S.biz[i] * 2 ** doubles(S.biz[i]);
const taxed = S => S.life >= 5e3;
function income(S) { // steady income per second, before any temporary boost
  const m = mult(S); let b = 0, r = 0;
  BIZ.forEach((_, i) => b += bizBase(S, i));
  for (const a of ASSETS) if (a.rent && S.own[a.id]) r += a.rent;
  b *= m * (S.tax.late ? .5 : 1); r *= m;
  return { biz: b, rent: r, tot: b * (taxed(S) && S.tax.auto ? .88 : 1) + r, m };
}
const costN = (i, lv, n) => BIZ[i].cost * G ** lv * (G ** n - 1) / (G - 1);
const maxN = (i, lv, cash) => Math.max(0, Math.floor(Math.log(cash * (G - 1) / (BIZ[i].cost * G ** lv) + 1) / Math.log(G) + 1e-9));
const coinWorth = (S, k, inc) => COINS[k].v * 1.3 ** S.up.eye + COINS[k].s * inc;
const stageOf = S => { let i = 0; while (STAGES[i + 1] && S.life >= STAGES[i + 1].at) i++; return i; };
function worth(S) {
  const bz = S.spent.reduce((a, b) => a + b, 0) * .7; let as = 0, mu = 0, st = 0;
  for (const a of ASSETS) if (S.own[a.id]) as += a.cost * .9;
  for (const p of MUSEUM) if (S.mus[p.i]) mu += p.cost;
  for (const s in S.hold) st += S.hold[s].n * (S.px[s]?.p || 0);
  return { cash: S.cash, biz: bz, stocks: st, bank: S.bank, assets: as, museum: mu, tot: S.cash + bz + st + S.bank + as + mu };
}
const heirs = nw => nw < 1e9 ? 0 : Math.floor(2 * (nw / 1e9) ** .3);
function money(n, dec) {
  if (n < 0) return '-' + money(-n, dec);
  if (n < 1000) return '$' + (n >= 100 && !dec ? n.toFixed(0) : n.toFixed(2));
  if (n < 1e4) return '$' + Math.floor(n).toLocaleString('en-US');
  const u = ['K', 'M', 'B', 'T', 'Qa', 'Qi', 'Sx']; let k = -1; while (n >= 999.5 && k < u.length - 1) { n /= 1000; k++; }
  return '$' + (n >= 100 ? n.toFixed(0) : n >= 10 ? n.toFixed(1) : n.toFixed(2)) + u[k];
}
if (typeof module !== 'undefined') module.exports = { BIZ, JOBS, ASSETS, MUSEUM, UPS, STAGES, COINS, SHIFT, STEPS, RIVALS, fresh, income, mult, costN, maxN, coinWorth, stageOf, worth, bizBase, money, doubles, heirs, TITLES };
