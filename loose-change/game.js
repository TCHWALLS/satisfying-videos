{
const $ = id => document.getElementById(id), KEY = 'loose-change-1', now = () => Date.now();
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`), rnd = (a, b) => a + Math.random() * (b - a), clock = s => { s = Math.max(0, Math.ceil(s)); return s >= 3600 ? `${s / 3600 | 0}h ${(s % 3600) / 60 | 0}m` : `${s / 60 | 0}:${String(s % 60).padStart(2, '0')}`; };
const merge = o => { const f = fresh(), s = { ...f, ...o }; for (const k of ['up', 'tax', 'boost']) s[k] = { ...f[k], ...(o[k] || {}) }; for (const k of ['biz', 'spent']) s[k] = f[k].map((_, i) => +(o[k] || [])[i] || 0); return s; };
let S = fresh(), inc = income(S), tab = 'work', mode = 1, kind = 'All', view = 'mine', cat = 'Homes', city = 0, sheet = null, frac = .25, bankF = 1, news = [], newsT = 8, tickT = 0, deal = null, dealT = 70, dirty = true, bootSaved = 0, cloud = null, wiping = false;

/* saving: this browser straight away, the player's private cloud save when signed in */
const local = () => { try { return JSON.parse(localStorage.getItem(KEY)); } catch { return null; } };
let cloudBusy = false;
function save(up) {
  if (wiping) return; S.saved = now(); try { localStorage.setItem(KEY, JSON.stringify(S)); } catch { }
  if (up && cloud && !cloudBusy) { cloudBusy = true; cloud.set({ json: JSON.stringify(S), saved: S.saved }).catch(() => { }).finally(() => cloudBusy = false); }
}
async function linkCloud() {
  try {
    const c = window.claude; if (!c?.use) return; const [db, user] = await Promise.all([c.use('db'), c.use('user')]); if (!db || !user) return;
    const id = await user.id(); if (!id) return; const doc = db.doc(`data/users/${id}/save`), snap = await doc.get(); if (snap.metadata?.fromCache) return;
    if (snap.exists && snap.data().saved > bootSaved) { S = merge(JSON.parse(snap.data().json)); wake(); toast('Loaded your saved game'); }
    cloud = doc; save(1);
  } catch { }
}

/* sound */
let ac; const blip = (f, d = .09, type = 'triangle', v = .12, at = 0) => { if (S.mute) return; try { ac ??= new (window.AudioContext || webkitAudioContext)(); if (ac.state === 'suspended') ac.resume(); const o = ac.createOscillator(), g = ac.createGain(), t = ac.currentTime + at; o.type = type; o.frequency.value = f; g.gain.setValueAtTime(v, t); g.gain.exponentialRampToValueAtTime(.001, t + d); o.connect(g).connect(ac.destination); o.start(t); o.stop(t + d); } catch { } };
const chime = () => [523, 659, 784, 1047].forEach((f, i) => blip(f, .22, 'triangle', .1, i * .07)), nope = () => blip(150, .15, 'square', .05);
function toast(m) { const d = document.createElement('div'); d.textContent = m; $('toasts').append(d); while ($('toasts').children.length > 2) $('toasts').firstChild.remove(); setTimeout(() => d.remove(), 2800); }

/* money in and out */
const boost = () => S.boost.t > 0 ? S.boost.x : 1, gain = v => { S.cash += v; S.life += v; S.all += v; };
const pay = c => { if (S.cash + 1e-9 < c) { nope(); return false; } S.cash = Math.max(0, S.cash - c); blip(440, .08); blip(660, .12, 'triangle', .1, .06); dirty = true; return true; };
const treat = (secs, min) => Math.max(min, inc.tot * secs);

const GOALS = [
  ['Pick up 10 coins', s => [s.coins, 10], 1], ['Buy a lemonade stand', s => [s.biz[0], 1], 2], ['Finish 3 shifts', s => [s.shifts, 3], 5], ['Train as a dishwasher', s => [s.job, 1], 10], ['Lemonade stand to level 10', s => [s.biz[0], 10], 25],
  ['Open a shoe shine', s => [s.biz[1], 1], 40], ['Get sharp eyes to level 5', s => [s.up.eye, 5], 60], ['Open a hot dog cart', s => [s.biz[2], 1], 200], ['Get a fetch dog', s => [s.up.dog, 1], 400], ['Open 4 kinds of business', s => [s.biz.filter(x => x).length, 4], 1500], ['Buy your first car', s => [s.own.C0, 1], 3000],
  ['Make 3 market calls', s => [s.calls, 3], 5e3], ['Buy some shares', s => [s.trade, 1], 8e3], ['Buy a home', s => [ASSETS.filter(a => a.rent && s.own[a.id]).length, 1], 2e4], ['Any business at level 50', s => [Math.max(...s.biz), 50], 1e5], ['Put $100,000 in the bank', s => [s.bank, 1e5], 5e4],
  ['Be worth $1 million', s => [worth(s).tot, 1e6], 2e5], ['Find 2 museum pieces', s => [Object.keys(s.mus).length, 2], 4e5], ['Pick up 1,000 coins', s => [s.coins, 1000], 1e6], ['Own 5 homes', s => [ASSETS.filter(a => a.rent && s.own[a.id]).length, 5], 3e6], ['Buy a boat', s => [ASSETS.filter(a => a.k === 'Yachts' && s.own[a.id]).length, 1], 1e7],
  ['Be worth $100 million', s => [worth(s).tot, 1e8], 2e7], ['Buy a plane', s => [ASSETS.filter(a => a.k === 'Jets' && s.own[a.id]).length, 1], 5e7], ['Become a CEO', s => [s.job, 9], 1e8], ['Be a billionaire', s => [worth(s).tot, 1e9], 2e8], ['Buy an island', s => [ASSETS.filter(a => a.k === 'Islands' && s.own[a.id]).length, 1], 1e9], ['Open a space company', s => [s.biz[14], 1], 5e10], ['Become the richest person ever', s => [worth(s).tot, 1e12], 1e11],
];

/* market */
function initMarket() { for (const m of MARKET) { const q = S.px[m.s]; if (q && q.h?.length) continue; const h = []; let p = m.p * rnd(.8, 1.2); for (let i = 0; i < 48; i++) h.push(p *= 1 + rnd(-1, 1) * m.v * 1.6); S.px[m.s] = { p, f: m.p, h }; } }
function marketTick() {
  for (const m of MARKET) { const q = S.px[m.s]; q.f += (m.p - q.f) * .0012; q.p *= Math.exp(m.v * (Math.random() + Math.random() + Math.random() - 1.5)); q.p += (q.f - q.p) * .012; q.p = Math.min(m.p * 6, Math.max(m.p * .15, q.p)); q.h.push(q.p); if (q.h.length > 48) q.h.shift(); }
}
const change = s => { const q = S.px[s]; return q.p / q.h[0] - 1; }, pct = v => `${v < 0 ? '−' : '+'}${Math.abs(v * 100).toFixed(1)}%`;
function newStory() { const busy = news.filter(n => !n.done).map(n => n.s), pool = MARKET.filter(m => !busy.includes(m.s)), m = pool[Math.random() * pool.length | 0], up = Math.random() < .5, t = NEWS[up ? 'up' : 'down'][Math.random() * 6 | 0]; news.unshift({ id: now(), s: m.s, up, sure: Math.round(rnd(55, 88)), h: t[0].replace('{n}', m.n), b: t[1], left: rnd(50, 80), at: now(), call: 0, done: 0 }); news.length = Math.min(news.length, 8); S.seen = 0; }
function settle(n) {
  const right = Math.random() * 100 < n.sure, up = right ? n.up : !n.up, m = MARKET.find(x => x.s === n.s), q = S.px[n.s], k = rnd(.05, .17) * (m.coin ? 1.7 : 1), f = up ? 1 + k : 1 / (1 + k); q.p *= f; q.f *= f; n.done = up ? 1 : -1;
  if (n.call) { S.calls++; if ((n.call > 0) === up) { S.right++; const r = treat(40, 50); gain(r); toast(`Good call on ${m.n}: +${money(r)}`); chime(); } else toast(`${m.n} went ${up ? 'up' : 'down'}. Wrong call this time`); } else if (S.hold[n.s]) toast(`${m.n} ${up ? 'jumps' : 'drops'} ${(Math.abs(f - 1) * 100).toFixed(0)}%`);
}
const holdV = s => S.hold[s] ? S.hold[s].n * S.px[s].p : 0;
const room = s => Math.max(0, Math.min(S.cash / 1.01, worth(S).tot * .15 - holdV(s)));

/* offers from strangers */
const DEALS = [
  () => ({ e: '📣', h: 'A street band wants to play outside your shops', b: 'All your income is tripled for 60 seconds.', a: [['Let them play', '', () => { S.boost = { x: 3, t: 60 }; toast('Income x3 for a minute'); }]] }),
  () => { const v = treat(150, 5), w = treat(480, 16), l = Math.min(S.cash, treat(90, 3)); return { e: '👛', h: 'You find a fat wallet', b: `Hand it in for a sure reward, or open it. It’s an even chance: ${money(w)}, or a ${money(l)} fine.`, a: [['Hand it in', '+' + money(v), () => { gain(v); toast('The owner is thrilled: +' + money(v)); }], ['Open it', '50 / 50', () => { if (Math.random() < .5) { gain(w); toast('Jackpot: +' + money(w)); chime(); } else { S.cash = Math.max(0, S.cash - l); toast('Busted. Fined ' + money(l)); nope(); } }]] }; },
  () => { const c = treat(45, 2); return { e: '🕴️', h: 'An investor likes your style', b: 'Pay for the advert and earn double for 3 minutes.', a: [['Run the advert', money(c), () => { if (!pay(c)) return toast('Not enough cash'); S.boost = { x: 2, t: 180 }; toast('Income x2 for 3 minutes'); }]] }; },
];

/* one step of the game */
function step(dt) {
  S.time += dt; const b = boost(), t = S.tax; if (S.boost.t > 0) S.boost.t -= dt; inc = income(S); gain(inc.tot * b * dt); Scene.inc = inc.tot * b;
  if (taxed(S) && inc.biz && !t.auto) { t.bill += inc.biz * b * .08 * dt; if (!t.late) { t.left -= dt; if (t.left <= 0) { t.late = 1; t.bill *= 1.25; toast('Tax is late! Businesses pay half until you settle up'); nope(); } } }
  S.shift += dt; if (S.shift >= SHIFT) { S.shift -= SHIFT; S.shifts++; S.exp++; const v = JOBS[S.job].pay * inc.m; gain(v); if (tab === 'work') blip(880, .1); }
  S.gift = Math.max(0, S.gift - dt); if (S.bank) S.bank = Math.min(VAULT(S.vault), S.bank * (1 + .04 * dt / 3600));
  if ((tickT += dt) > 2) { tickT = 0; marketTick(); } if ((newsT -= dt) < 0) { newStory(); newsT = rnd(32, 50); }
  for (const n of news) if (!n.done && (n.left -= dt) < 0) settle(n);
  if (deal) { if ((deal.t -= dt) < 0) { if (sheet?.k === 'deal') close(); deal = null; } } else if (S.life > 20 && (dealT -= dt) < 0) { deal = { ...DEALS[Math.random() * 3 | 0](), t: 40 }; dealT = rnd(110, 200); }
}
function away(sec) { // earnings while the game was closed: half speed, up to 8 hours
  const s = Math.min(sec, 8 * 3600); if (s < 60) return; inc = income(S); const v = inc.tot * .5 * s, old = S.bank; S.bank = Math.min(Math.max(old, VAULT(S.vault)), S.bank * (1 + .04 * s / 3600)); S.gift = Math.max(0, S.gift - sec); if (v < .01) return; if (taxed(S) && !S.tax.auto) S.tax.bill += inc.biz * .5 * .08 * s; gain(v);
  open('away', { v, s, i: S.bank - old });
}

/* views */
const buy = (a, l, sub, ok, cls = '') => `<button class="buy ${ok ? '' : 'off'} ${cls}" data-a="${a}">${l}<span>${sub}</span></button>`, ico = (e, c) => `<div class="ico" style="background:linear-gradient(150deg,${c},${c}99)">${e}</div>`, bar = p => `<div class="bar"><i style="width:${Math.max(0, Math.min(100, p * 100)).toFixed(1)}%"></i></div>`, seg = (a, l, on) => l.map(([v, n]) => `<button class="${v == on ? 'on' : ''}" data-a="${a}:${v}">${n}</button>`).join('');
const line = (h, w, ht, area) => { const lo = Math.min(...h), hi = Math.max(...h), pts = h.map((v, i) => `${(i / (h.length - 1) * w).toFixed(1)},${(ht - 4 - (v - lo) / (hi - lo || 1) * (ht - 8)).toFixed(1)}`).join(' '), c = h.at(-1) >= h[0] ? '#35e0a1' : '#ff6680'; return `${area ? `<polygon points="0,${ht} ${pts} ${w},${ht}" fill="${c}" opacity=".16"/>` : ''}<polyline points="${pts}" fill="none" stroke="${c}" stroke-width="2.4" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>`; };
const rich = () => { const w = worth(S).tot, l = [...RIVALS.map(r => ({ ...r })), { n: S.name, w, you: 1 }].sort((a, b) => b.w - a.w || (b.you ? 1 : -1)); return { l, i: l.findIndex(x => x.you), w }; };

const V = {
  work() {
    const j = JOBS[S.job], n = JOBS[S.job + 1], g = GOALS[S.goal]; let o = '';
    if (g) { const [a, b] = g[1](S), done = (a || 0) >= b; o += `<div class="card goal"><div class="grow"><b>${g[0]}</b>${bar((a || 0) / b)}</div>${buy('goal', done ? 'Collect' : 'Reward', money(g[2]), done)}</div>`; }
    o += `<div class="card"><div class="row">${ico(j.e, '#2f9c6a')}<div class="grow"><b>${j.n}</b><small class="mint">${money(j.pay * inc.m)} a shift</small></div><button class="buy" data-a="shift">Work<span>${clock(SHIFT - S.shift)} left</span></button></div>${bar(S.shift / SHIFT)}`;
    if (n) { const r = S.exp >= n.need; o += `<div class="row" style="margin-top:12px;padding-top:12px;border-top:1px solid var(--line)"><div class="grow"><b>Next: ${n.n}</b><small>${r ? `Pays ${money(n.pay * inc.m)} a shift` : `Work ${n.need - S.exp} more shift${n.need - S.exp > 1 ? 's' : ''} first`}</small></div>${buy('job', 'Train', money(n.cost), r && S.cash >= n.cost)}</div>`; } else o += `<p class="mint" style="margin-top:10px">There is no job above this one.</p>`;
    return o + '</div>' + Object.entries(UPS).map(([k, u]) => { const l = S.up[k], m = l >= u.max, c = u.cost(l); return `<div class="card row">${ico(u.e, '#7b6233')}<div class="grow"><b>${u.n}${l ? ` · level ${l}` : ''}</b><small>${u.d}</small></div>${buy('up:' + k, m ? 'Full' : l ? 'Upgrade' : 'Buy', m ? 'top level' : money(c), !m && S.cash >= c)}</div>`; }).join('');
  },
  biz() {
    const t = S.tax; let o = `<div class="title"><div><h1>Business</h1><span class="mint"><b>+${money(inc.biz * boost())}</b> a second</span></div><div class="seg">${seg('mode', [[1, 'x1'], [10, 'x10'], ['MAX', 'Max']], mode)}</div></div><div class="chips">${seg('kind', ['All', 'Food', 'Shops', 'Transport', 'Tech', 'Property'].map(x => [x, x]), kind)}</div>`;
    if (taxed(S)) o += `<div class="card"><div class="row">${ico('🧾', '#a33a56')}<div class="grow"><b>Tax office</b>${t.auto ? '<small>Paid for you at 12%. Paying it yourself costs 8%.</small>' : `<small>You owe ${money(t.bill)}. ${t.late ? '<b class="red">Late! Businesses pay half</b>' : `Pay within <b style="display:inline" class="${t.left < 120 ? 'red' : ''}">${clock(t.left)}</b>`}</small>`}</div></div><div class="two"><button class="ghost" data-a="auto">${t.auto ? 'Pay it myself<span>8% tax</span>' : 'Auto-pay<span>12% tax</span>'}</button>${t.auto ? '' : buy('tax', 'Pay now', money(t.bill), S.cash >= t.bill, S.cash >= t.bill ? 'bad' : '')}</div></div>`;
    const top = S.biz.reduce((a, x, i) => x ? i : a, -1);
    return o + BIZ.filter(b => (kind === 'All' || b.k === kind)).map(b => {
      const l = S.biz[b.i]; if (b.i > top + 2) return `<div class="card row" style="opacity:.55">${ico('🔒', '#28315a')}<div class="grow"><b>${b.n}</b><small>Opens after ${BIZ[b.i - 2].n.toLowerCase()}</small></div></div>`;
      const n = mode === 'MAX' ? Math.max(1, maxN(b.i, l, S.cash)) : +mode, c = costN(b.i, l, n), d = doubles(l), nx = STEPS[d], pv = STEPS[d - 1] || 0;
      return `<div class="card row">${ico(b.e, b.c)}<div class="grow"><b>${b.n}</b><small>${l ? `<span class="mint">+${money(bizBase(S, b.i) * inc.m)}/s</span> · level ${l}` : `Earns ${money(b.inc * inc.m)}/s`}</small>${l && nx ? `<br><small>Doubles at level ${nx}</small>${bar((l - pv) / (nx - pv))}` : ''}</div>${buy('biz:' + b.i, l ? `+${n} level${n > 1 ? 's' : ''}` : 'Open', money(c), S.cash >= c)}</div>`;
    }).join('');
  },
  inv() {
    let o = `<div class="title"><h1>Invest</h1><span class="pill gold">${money(S.cash)}</span></div><div class="seg">${seg('view', [['mine', 'Mine'], ['stock', 'Stocks'], ['coin', 'Coins'], ['news', 'News'], ['bank', 'Bank']], view)}</div>`;
    const list = l => `<div class="card" style="padding:3px 13px">${l.map(m => { const q = S.px[m.s], c = change(m.s); return `<button class="stock" data-a="stock:${m.s}"><div class="ico" style="background:${m.c}">${m.s}</div><div class="grow"><b>${m.n}</b><small>${S.hold[m.s] ? `You own ${money(holdV(m.s))}` : m.k}</small></div><svg viewBox="0 0 66 32">${line(q.h, 66, 32)}</svg><div class="r"><b>${money(q.p, 1)}</b><span class="${c < 0 ? 'red' : 'mint'}">${pct(c)}</span></div></button>`; }).join('')}</div>`;
    if (view === 'bank') { const v = VAULT(S.vault), c = VAULTCOST(S.vault), dep = Math.min(S.cash * bankF, Math.max(0, v - S.bank)), wd = S.bank * bankF; return o + `<div class="card"><div class="row"><small class="grow">Your savings</small><span class="pill mint">4% an hour</span></div><div class="big">${money(S.bank)}</div><small>Vault holds up to ${money(v)}</small>${bar(S.bank / v)}<div class="seg" style="margin:13px 0 0">${seg('bf', [[.25, '25%'], [.5, '50%'], [1, 'All']], bankF)}</div><div class="two">${buy('dep', 'Put in', money(dep), dep > 0)}<button class="ghost" data-a="wd">Take out<span>${money(wd)}</span></button></div></div><div class="card row">${ico('🏛️', '#7d8aa8')}<div class="grow"><b>Vault level ${S.vault + 1}</b><small>Next one holds ${money(VAULT(S.vault + 1))}</small></div>${buy('vault', 'Expand', money(c), S.cash >= c)}</div><p class="dim">Savings keep growing while you’re away, for up to 8 hours.</p>`; }
    if (view === 'news') {
      const ch = MARKET.map(m => [m, change(m.s)]).sort((a, b) => b[1] - a[1]), md = Math.max(3, Math.min(97, 50 + ch.reduce((a, x) => a + x[1], 0) / ch.length * 420)); S.seen = 1;
      return o + `<div class="mast">The Daily Dime</div><div class="dates"><span>${new Date().toLocaleDateString('en-GB', { weekday: 'long', day: 'numeric', month: 'long' })}</span><span>Every story is made up</span></div><div class="card"><div class="row"><b class="grow">Market mood</b><b class="gold">${md < 25 ? 'Panic' : md < 45 ? 'Nervous' : md < 58 ? 'Calm' : md < 78 ? 'Cheerful' : 'Greedy'}</b></div><div class="mood"><i style="left:${md.toFixed(1)}%"></i></div><div class="kv" style="padding:0"><span>Best: ${ch[0][0].n} <b class="mint" style="display:inline">${pct(ch[0][1])}</b></span><span>Worst: ${ch.at(-1)[0].n} <b class="red" style="display:inline">${pct(ch.at(-1)[1])}</b></span></div></div>` + (news.length ? news.map(n => { const m = MARKET.find(x => x.s === n.s); return `<div class="card news"><div class="row"><div class="ico" style="background:${m.c};width:44px;height:44px;font-size:13px;font-weight:800">${m.s}</div><div class="grow"><small>${n.done ? 'Settled' : 'Price moves in ' + clock(n.left)}</small><b class="${(n.done || (n.up ? 1 : -1)) > 0 ? 'mint' : 'red'}">${n.done ? (n.done > 0 ? 'It went up' : 'It went down') : `${n.sure}% sure it goes ${n.up ? 'up' : 'down'}`}</b></div></div><h3>${n.h}</h3><p>${n.b}</p>${n.done ? (n.call ? `<p class="${n.call === n.done ? 'mint' : 'red'}">You called it ${n.call === n.done ? 'right' : 'wrong'}.</p>` : '') : n.call ? `<p class="gold">Your call: ${n.call > 0 ? 'up' : 'down'}</p>` : `<div class="two"><button class="ghost mint" data-a="call:${n.id}:1">Call it up</button><button class="ghost red" data-a="call:${n.id}:-1">Call it down</button><button class="buy" data-a="stock:${n.s}">Trade</button></div>`}</div>`; }).join('') : '<div class="card dim">The first story is being printed. Give it a few seconds.</div>');
    }
    const own = MARKET.filter(m => S.hold[m.s]), tv = own.reduce((a, m) => a + holdV(m.s), 0), tc = own.reduce((a, m) => a + S.hold[m.s].c, 0), n = news.find(x => !x.done);
    if (view === 'mine') o += `<div class="card"><small>Your shares and coins</small><div class="big">${money(tv)}</div><span class="${tv < tc ? 'red' : 'mint'}">${own.length ? `${tv < tc ? '−' : '+'}${money(Math.abs(tv - tc))} since you bought` : 'Buy low, sell high'}</span></div>`;
    if (n) o += `<button class="card" style="width:100%;text-align:left" data-a="view:news"><small>The Daily Dime</small><b style="display:block;font-size:16px;margin:2px 0">${n.h}</b><span class="${n.up ? 'mint' : 'red'}">${n.sure}% sure it goes ${n.up ? 'up' : 'down'}</span></button>`;
    return o + (view === 'mine' ? own.length ? list(own) : '<div class="card mid dim" style="padding:34px 24px">You don’t own any shares yet. Read the news, then pick something in Stocks or Coins.</div>' : list(MARKET.filter(m => m.coin === (view === 'coin'))));
  },
  own() {
    const st = inc.m / (1 + .2 * S.legacy) - 1, mu = Object.keys(S.mus).length; let o = `<div class="title"><div><h1>Assets</h1><span class="pill mint">+${money(inc.rent)}/s rent</span> <span class="pill">Status +${Math.round(st * 100)}%</span></div></div><div class="chips">${seg('cat', ['Homes', 'Cars', 'Jets', 'Yachts', 'Islands', 'Museum'].map(x => [x, x === 'Museum' ? `Museum ${mu}/12` : x]), cat)}</div>`;
    if (cat === 'Museum') return o + `<p class="dim" style="margin-bottom:10px">Every piece raises all your income for good, and keeps its full value.</p><div class="mus">${MUSEUM.map(p => { const h = S.mus[p.i]; return `<button data-a="mus:${p.i}"><span class="p ${h ? '' : 'no'}">${p.e}</span><b>${p.n}</b><span class="${h || S.cash >= p.cost ? 'mint' : 'dim'}">${h ? `+${p.p * 100 | 0}% income` : money(p.cost)}</span></button>`; }).join('')}</div>`;
    if (cat === 'Homes') o += `<div class="chips">${seg('city', CITIES.map(([n], i) => [i, `${n} ${HOMES.filter((_, t) => S.own[`h${i}${t}`]).length}/5`]), city)}</div>`;
    else o += '<p class="dim" style="margin-bottom:10px">Showing off pays. These raise all your income for as long as you own them.</p>';
    return o + ASSETS.filter(a => a.k === cat && (a.rent == null || a.ci == city)).map(a => { const h = S.own[a.id]; return `<div class="card"><div class="art" data-k="${a.id}">${Art(a)}<span class="pill">${a.rent ? `+${money(a.rent * inc.m)}/s` : `+${Math.round(a.st * 100)}% income`}</span></div><div class="row"><div class="grow"><b style="font-size:18px">${a.n}</b><small>${h ? '<span class="mint">Yours</span>' : a.rent ? `Pays for itself in ${clock(a.cost / a.rent / inc.m)}` : 'Not yours yet'}</small></div>${h ? `<button class="ghost" data-a="sell:${a.id}">Sell<span>${money(a.cost * .9)}</span></button>` : buy('own:' + a.id, 'Buy', money(a.cost), S.cash >= a.cost)}</div></div>`; }).join('');
  },
  rank() {
    const r = rich(), nx = r.l[r.i - 1]; return `<div class="title"><h1>Rich list</h1><span class="pill gold">You’re #${r.i + 1}</span></div><div class="card">${nx ? `<b>${money(nx.w - r.w)} to pass ${nx.n}</b>${bar(r.w / nx.w)}` : '<b class="gold">Nobody has ever been richer than you.</b>'}</div><div class="card" style="padding:6px 10px">${r.l.map((x, i) => `<div class="rank ${x.you ? 'you' : ''}"><span class="n">${i + 1}</span><span class="face" style="background:hsl(${x.you ? 262 : i * 47 % 360} 45% 40%)">${esc([...x.n][0] || '?')}</span><div class="grow"><b>${esc(x.n)}</b><small>${TITLES.filter(t => x.w >= t[1]).at(-1)[0]}</small></div><b>${money(x.w)}</b></div>`).join('')}</div>`;
  },
  me() {
    const w = worth(S), i = TITLES.findIndex(t => t[1] > w.tot), nt = TITLES[i], t = TITLES[(i < 0 ? TITLES.length : i) - 1], h = heirs(w.tot);
    return `<div class="card"><label for="nm"><small>Name on the rich list</small></label><input id="nm" maxlength="18" data-skip="1" value="${esc(S.name)}" autocomplete="off"></div><div class="card"><small>Net worth</small><div class="big">${money(w.tot)}</div><b class="gold">${t[0]}</b>${nt ? `<br><small>Next: ${nt[0].toLowerCase()} at ${money(nt[1])}</small>${bar(w.tot / nt[1])}` : ''}<div style="margin-top:9px">${[['Cash', w.cash], ['Businesses', w.biz], ['Shares and coins', w.stocks], ['Bank savings', w.bank], ['Homes and luxury', w.assets], ['Museum', w.museum]].map(([a, b]) => `<div class="kv"><span>${a}</span><b>${money(b)}</b></div>`).join('')}</div></div><div class="card">${[['Earned all time', money(S.all)], ['Coins picked up', S.coins.toLocaleString('en-US')], ['Shifts worked', S.shifts.toLocaleString('en-US')], ['Market calls', `${S.right} of ${S.calls} right`], ['Time played', clock(S.time)]].map(([a, b]) => `<div class="kv"><span>${a}</span><b>${b}</b></div>`).join('')}</div><div class="card"><b>Pass it on</b><p class="dim" style="margin:4px 0 11px">Give everything away and start again on the street. Each heirloom adds 20% to all income, for ever. ${S.legacy ? `You have ${S.legacy}.` : ''}</p>${buy('legacy', h ? `Start again with ${h} heirloom${h > 1 ? 's' : ''}` : 'Needs a net worth of $1B', h ? `+${h * 20}% income on top` : 'keep going', h > 0)}</div><button class="ghost red" data-a="wipe" style="width:100%">Erase my game</button><div data-skip="1" style="margin-top:12px"><claude-share></claude-share></div>`;
  },
};
const SH = {
  stock({ s }) { const m = MARKET.find(x => x.s === s), q = S.px[s], c = change(s), h = S.hold[s], r = room(s), b = Math.min(r, S.cash / 1.01 * frac); return `<div class="row"><div class="ico" style="background:${m.c};font-size:14px;font-weight:800">${s}</div><div class="grow"><h2>${m.n}</h2><small>${m.k}</small></div><div style="text-align:right"><b style="font-size:20px">${money(q.p, 1)}</b><span class="${c < 0 ? 'red' : 'mint'}">${pct(c)}</span></div></div><svg class="chart" viewBox="0 0 300 140" preserveAspectRatio="none">${line(q.h, 300, 140, 1)}</svg>${h ? `<div class="kv"><span>You own</span><b>${money(holdV(s))} <span class="${holdV(s) < h.c ? 'red' : 'mint'}">${pct(holdV(s) / h.c - 1)}</span></b></div>` : ''}<div class="seg" style="margin:8px 0 0">${seg('frac', [[.1, '10%'], [.25, '25%'], [.5, '50%'], [1, 'All']], frac)}</div><div class="two">${buy('sbuy', 'Buy', money(b), b > .01)}<button class="ghost" data-a="ssell">Sell<span>${money(holdV(s) * frac)}</span></button></div><p class="dim" style="margin-top:11px;font-size:13px">Buying costs a 1% fee. You can hold up to 15% of your net worth in one company.</p>`; },
  deal() { return deal ? `<div class="emoji">${deal.e}</div><h2 class="mid">${deal.h}</h2><p class="mid dim" style="margin:8px 0">${deal.b}</p><div class="two">${deal.a.map((a, i) => i ? `<button class="ghost" data-a="take:${i}">${a[0]}<span>${a[1]}</span></button>` : buy('take:0', a[0], a[1], 1)).join('')}</div>` : ''; },
  away(d) { return `<div class="emoji">🌙</div><h2 class="mid">While you were away</h2><p class="mid dim">You were gone ${clock(d.s)}${d.s >= 28800 ? ' or more' : ''}. Your empire ran at half speed.</p><div class="big mid mint" style="margin:12px 0">+${money(d.v)}</div>${d.i > .01 ? `<p class="mid dim">Plus ${money(d.i)} bank interest</p>` : ''}<button class="buy wide" data-a="close">Back to work</button>`; },
  daily() { const k = canDaily(), n = k ? nextStreak() : S.streak; return `<h2>Come back every day</h2><p class="dim">Day 7 is worth the most. Miss a day and you start over.</p><div class="days">${[1, 2, 3, 4, 5, 6, 7].map(i => `<div class="${i < n || (!k && i === n) ? 'got' : ''}">${i < n || (!k && i === n) ? '✓' : i}</div>`).join('')}</div>${buy('claim', k ? `Collect day ${n}` : 'Collected', k ? money(dailyV(n)) : 'come back tomorrow', k, 'wide')}`; },
  ask(d) { return `<h2>${d.h}</h2><p class="dim" style="margin-top:7px">${d.b}</p><div class="two"><button class="ghost" data-a="close">Not now</button><button class="buy ${d.bad ? 'bad' : ''}" data-a="yes">${d.y}</button></div>`; },
};
const dayStr = (d = new Date()) => `${d.getFullYear()}-${d.getMonth() + 1}-${d.getDate()}`, canDaily = () => S.day !== dayStr(), nextStreak = () => { const y = new Date(); y.setDate(y.getDate() - 1); return S.day === dayStr(y) ? S.streak % 7 + 1 : 1; }, dailyV = n => treat(180 * n, 2 * n);
function open(k, d = {}) { sheet = { k, ...d }; dirty = true; } function close() { sheet = null; dirty = true; }

/* draw: rebuild the html, then change only what differs, so taps and scrolling are never lost */
function morph(a, b) {
  if (a.nodeType !== b.nodeType || a.nodeName !== b.nodeName || a.dataset?.k !== b.dataset?.k) return a.replaceWith(b);
  if (a.nodeType === 3) { if (a.data !== b.data) a.data = b.data; return; } if (a.dataset?.skip) return;
  for (const t of [...a.attributes]) if (!b.hasAttribute(t.name)) a.removeAttribute(t.name); for (const t of b.attributes) if (a.getAttribute(t.name) !== t.value) a.setAttribute(t.name, t.value);
  if (a.nodeName === 'svg' && a.parentNode.dataset?.k) return; kids(a, b);
}
function kids(a, b) { const x = [...a.childNodes], y = [...b.childNodes]; y.forEach((n, i) => x[i] ? morph(x[i], n) : a.append(n)); for (let i = y.length; i < x.length; i++) x[i].remove(); }
const last = {}, where = {}; function put(el, html, key = '') { if (where[el.id] !== key) { where[el.id] = key; last[el.id] = ''; el.replaceChildren(); } if (last[el.id] === html) return; last[el.id] = html; const t = document.createElement('template'); t.innerHTML = html; kids(el, t.content); }
const set = (id, v) => { const e = $(id); if (e.textContent !== v) e.textContent = v; };
const NAV = [['work', 'Street', '<circle cx="12" cy="12" r="9"/><path d="M15 9a4 4 0 1 0 0 6M12 6v12"/>'], ['biz', 'Business', '<rect x="3" y="8" width="18" height="12" rx="2.5"/><path d="M9 8V5h6v3M3 13h18"/>'], ['inv', 'Invest', '<path d="M3 17l6-6 4 4 8-9M15 6h6v6"/>'], ['own', 'Assets', '<path d="M4 11l8-7 8 7v9H4zM10 20v-6h4v6"/>'], ['rank', 'Ranks', '<path d="M4 18L3 7l5 4 4-7 4 7 5-4-1 11z"/>'], ['me', 'Profile', '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-9 16-9 16 0"/>']];
function draw() {
  const r = rich(); set('cash', money(S.cash)); $('rate').innerHTML = `<span class="mint">+${money(inc.tot * boost())} a second</span>${S.boost.t > 0 ? ` <b class="gold">x${S.boost.x} for ${clock(S.boost.t)}</b>` : ''}`;
  set('giftT', S.gift > 0 ? clock(S.gift) : 'Open'); $('bGift').classList.toggle('on', S.gift <= 0); $('bDaily').classList.toggle('on', canDaily()); set('bMute', S.mute ? '🔇' : '🔊');
  set('place', STAGES[stageOf(S)].n); $('hint').hidden = S.coins > 0; $('deal').hidden = !deal; if (deal) set('dealT', clock(deal.t)); $('street').hidden = tab !== 'work'; $('app').dataset.tab = tab;
  put($('nav'), NAV.map(([k, n, p]) => `<button data-a="tab:${k}" class="${tab === k ? 'on' : ''}"><svg viewBox="0 0 24 24">${p}</svg>${n}${k === 'rank' ? `<i>#${r.i + 1}</i>` : k === 'biz' && taxed(S) && !S.tax.auto && (S.tax.late || S.tax.left < 120) ? '<i class="warn">!</i>' : ''}</button>`).join(''));
  put($('main'), V[tab](), tab); if (sheet) put($('sheet'), SH[sheet.k](sheet), sheet.k); $('shade').hidden = !sheet;
  if (!S.won && r.w >= 1e12) { S.won = 1; set('winText', `${S.name === 'You' ? 'You' : S.name + ', you'} started with nothing and a few coins on the pavement. After ${clock(S.time)} of work you’re worth ${money(r.w)}, more than anyone who has ever lived.`); $('win').hidden = false; chime(); save(1); }
  if (S.best && r.i + 1 < S.best) { toast(`You passed ${r.l[r.i + 1].n}. You’re #${r.i + 1}`); chime(); } S.best = Math.min(S.best || 21, r.i + 1);
}

const ACT = {
  tab(k) { tab = k; $('main').scrollTop = 0; blip(520, .05); }, mode(v) { mode = v; }, kind(v) { kind = v; }, view(v) { view = v; $('main').scrollTop = 0; }, cat(v) { cat = v; $('main').scrollTop = 0; }, city(v) { city = +v; $('main').scrollTop = 0; }, frac(v) { frac = +v; }, bf(v) { bankF = +v; }, close,
  mute() { S.mute = S.mute ? 0 : 1; blip(600); }, shift() { S.shift = Math.min(SHIFT, S.shift + 1); blip(300 + S.shift * 9, .05); },
  goal() { const g = GOALS[S.goal]; if (!g) return; const [a, b] = g[1](S); if (!((a || 0) >= b)) return toast('Not done yet: ' + g[0].toLowerCase()); S.goal++; gain(g[2]); toast('Goal done: +' + money(g[2])); chime(); },
  job() { const n = JOBS[S.job + 1]; if (!n) return; if (S.exp < n.need) return toast('Work a few more shifts first'); if (pay(n.cost)) { S.job++; S.exp = 0; S.shift = 0; toast('New job: ' + n.n); chime(); } },
  up(k) { const u = UPS[k]; if (S.up[k] < u.max && pay(u.cost(S.up[k]))) S.up[k]++; },
  biz(i) { i = +i; const n = mode === 'MAX' ? Math.max(1, maxN(i, S.biz[i], S.cash)) : +mode, c = costN(i, S.biz[i], n), d = doubles(S.biz[i]); if (!pay(c)) return; if (!S.biz[i]) toast(BIZ[i].n + ' is open'); S.biz[i] += n; S.spent[i] += c; if (doubles(S.biz[i]) > d) { toast(BIZ[i].n + ' now earns double'); chime(); } },
  tax() { if (pay(S.tax.bill)) { S.tax.bill = 0; S.tax.left = 600; S.tax.late = 0; toast('Tax paid'); } },
  auto() { const t = S.tax; if (!t.auto && !pay(t.bill)) return toast('Pay what you owe first'); t.auto = t.auto ? 0 : 1; t.bill = 0; t.left = 600; t.late = 0; },
  own(id) { const a = ASSETS.find(x => x.id === id); if (!S.own[id] && pay(a.cost)) { S.own[id] = 1; toast(`${a.n} is yours`); chime(); } },
  sell(id) { const a = ASSETS.find(x => x.id === id); open('ask', { h: `Sell the ${a.n.toLowerCase()}?`, b: `You get ${money(a.cost * .9)}, a bit less than you paid.`, y: 'Sell it', f() { if (S.own[id]) { delete S.own[id]; S.cash += a.cost * .9; blip(700); } } }); },
  mus(i) { const p = MUSEUM[i]; if (S.mus[i]) return toast(`${p.n}: +${p.p * 100 | 0}% income`); if (pay(p.cost)) { S.mus[i] = 1; toast(`${p.n} joins your museum`); chime(); } else toast(`You need ${money(p.cost - S.cash)} more`); },
  stock(s) { open('stock', { s }); },
  sbuy() { const s = sheet.s, r = room(s), v = Math.min(r, S.cash / 1.01 * frac); if (v < .01) { nope(); return toast(S.cash < 1 ? 'No cash to invest' : 'That’s the most you can hold here'); } if (pay(v * 1.01)) { const h = S.hold[s] ??= { n: 0, c: 0 }; h.n += v / S.px[s].p; h.c += v; S.trade++; } },
  ssell() { const s = sheet.s, h = S.hold[s]; if (!h) return nope(); const v = holdV(s) * frac, p = v - h.c * frac; S.cash += v; if (p > 0) { S.all += p; S.life += p; } h.n *= 1 - frac; h.c *= 1 - frac; if (frac === 1) delete S.hold[s]; toast(p >= 0 ? `Sold with ${money(p)} profit` : `Sold at a ${money(-p)} loss`); blip(p >= 0 ? 880 : 220, .15); },
  call(id, v) { const n = news.find(x => x.id == id); if (n && !n.done && !n.call) { n.call = +v; blip(600); } },
  dep() { const v = Math.min(S.cash * bankF, Math.max(0, VAULT(S.vault) - S.bank)); if (v > 0 && pay(v)) S.bank += v; else if (S.cash > 0) toast('The vault is full. Expand it first'); }, wd() { const v = S.bank * bankF; S.bank -= v; S.cash += v; blip(660); }, vault() { if (pay(VAULTCOST(S.vault))) S.vault++; },
  gift() { if (S.gift > 0) return toast(`Next gift in ${clock(S.gift)}`); const v = treat(90, 3); gain(v); S.gift = 300; toast('Gift: +' + money(v)); chime(); },
  daily() { open('daily'); }, claim() { if (!canDaily()) return; const n = nextStreak(), v = dailyV(n); S.streak = n; S.day = dayStr(); gain(v); toast(`Day ${n}: +${money(v)}`); chime(); close(); save(1); },
  deal() { if (deal) open('deal'); }, take(i) { const f = deal?.a[i]; deal = null; close(); f?.[2](); }, yes() { const f = sheet.f; close(); f(); },
  legacy() { const h = heirs(worth(S).tot); if (!h) return toast('Reach $1B first'); open('ask', { h: 'Give it all away?', b: `You go back to an empty pocket and the back alley. You keep ${S.legacy + h} heirlooms, worth +${(S.legacy + h) * 20}% income.`, y: 'Start again', f() { const o = S; S = { ...fresh(), name: o.name, legacy: o.legacy + h, all: o.all, coins: o.coins, shifts: o.shifts, calls: o.calls, right: o.right, day: o.day, streak: o.streak, mute: o.mute, time: o.time }; news = []; deal = null; initMarket(); tab = 'work'; toast('A new life begins'); save(1); } }); },
  wipe() { open('ask', { h: 'Erase everything?', b: 'Your whole game, heirlooms included, is gone for good.', y: 'Erase it', bad: 1, f() { S = fresh(); news = []; deal = null; initMarket(); tab = 'work'; save(1); } }); },
  winok() { $('win').hidden = true; },
};
$('app').addEventListener('click', e => { if (e.target.id === 'shade') { close(); return draw(); } const b = e.target.closest('[data-a]'); if (!b) return; const [a, ...x] = b.dataset.a.split(':'); ACT[a]?.(...x); inc = income(S); draw(); });
addEventListener('keydown', e => { if (e.key === 'Escape' && sheet) { close(); draw(); } });
$('main').addEventListener('input', e => { if (e.target.id === 'nm') S.name = e.target.value.trim().slice(0, 18) || 'You'; });

/* loop */
let prev = 0, hiddenAt = 0, drawT = 0, saveT = 0, upT = 0;
function wake() { initMarket(); inc = income(S); if (S.saved) away((now() - S.saved) / 1000); draw(); }
function frame(t) {
  const dt = Math.min(.25, (t - prev) / 1000 || 0); prev = t; step(dt); Scene.step(dt); if (tab === 'work') Scene.draw();
  if ((drawT += dt) > .2 || dirty) { drawT = 0; dirty = false; draw(); } if ((saveT += dt) > 5) { saveT = 0; upT += 5; save(upT >= 60); if (upT >= 60) upT = 0; } requestAnimationFrame(frame);
}
const leave = () => { hiddenAt = now(); save(1); };
document.addEventListener('visibilitychange', () => { if (document.hidden) leave(); else if (hiddenAt) { away((now() - hiddenAt) / 1000); hiddenAt = 0; dirty = true; } }); addEventListener('pagehide', leave);
function start(hot) {
  const l = local(), h = hot?.S, best = h && (!l || h.saved >= l.saved) ? h : l; if (best) S = merge(best); bootSaved = S.saved; wake();
  Scene.init($('cv'), () => S, (v, k, by, combo) => { gain(v); S.coins++; if (by === 'finger') blip(560 * 2 ** (Math.min(combo, 24) / 12), .12, 'sine', .14); else if (tab === 'work') blip(1200, .05, 'sine', .03); });
  requestAnimationFrame(t => { prev = t; frame(t); }); linkCloud();
}
const hot = window.claude?.hot; hot?.snapshot?.(() => ({ S: { ...S, saved: now() } }));
if (new URLSearchParams(location.search).has('test')) window.T = { get S() { return S; }, set S(v) { S = merge(v); }, ACT, draw, story: newStory, get news() { return news; }, step, Scene };
if (hot?.ready) hot.ready(start); else start(hot?.data);
}
