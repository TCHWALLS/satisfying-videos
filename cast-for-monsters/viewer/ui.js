// The game's screen: cash and Power, upgrades, the catch card, shop, fish index and rebirth. roblox/scripts/GameUI.client.luau is the same layout.
export const short = n => { const u = ['', 'K', 'M', 'B', 'T', 'Qa', 'Qi', 'Sx', 'Sp', 'Oc']; let i = 0; while (n >= 999.95 && i < u.length - 1) { n /= 1000; i++; } return (n >= 100 || (!i && n >= 10) ? Math.floor(n + 1e-6).toString() : !i ? (Math.floor(n * 100 + 1e-6) / 100).toString() : n.toFixed(1).replace(/\.0$/, '')) + u[i]; };
export const RARCOL = ['#7f95a8', '#33c254', '#2a90ff', '#b04aff', '#ff9d1f', '#ff3b6e'];
let ICONS = []; export const icons = L => { ICONS = L; };
export const icon = n => { const i = Math.max(0, ICONS.indexOf(n)); return `<span class="i" style="background-position:${i % 6 * 20}% ${Math.floor(i / 6) * 50}%"></span>`; };
export const face = (c, dark) => `<span class="pt${dark ? ' dark' : ''}" style="background-position:${c.col * 10}% ${(c.zone - 1) / 9 * 100}%"></span>`;
const el = (tag, cls, html = '') => { const e = document.createElement(tag); e.className = cls; e.innerHTML = html; return e; };
export function hud(root, { D, C, S, roster, zoneName, on }) {
  root.innerHTML = `<div class="track"><h2 class="o" id="t-zone"></h2><div class="rail"><i id="t-bar"></i></div><p class="o" id="t-next"></p></div>
<div class="side">${[['shop', 'Shop', 'Shop', 'red'], ['index', 'Index', 'Fish', 'blue'], ['rebirth', 'Rebirth', 'Rebirth', 'purple']].map(([k, i, t, c]) => `<button class="b sq ${c}" id="open-${k}">${icon(i)}<span>${t}</span></button>`).join('')}</div>
<div class="ups">${[['gym', 'Train', 'teal'], ['rod', 'Rod', 'blue'], ['tank', 'TankSpace', 'pink']].map(([k, i, c]) => `<button class="b ${c}" id="up-${k}">${icon(i)}<b></b><small></small></button>`).join('')}</div>
<div class="money"><div class="pill">${icon('Cash1')}<span><b class="o" id="m-cash"></b><small id="m-inc"></small></span></div><div class="pill pow">${icon('Power')}<span><b class="o" id="m-pow"></b><small id="m-gain"></small></span></div></div>
<div class="act" id="act"><div id="bar" hidden><i id="needle"></i></div><div class="row"><button class="b teal" id="train"><span>Train</span><small></small></button><button class="b gold" id="cast">Cast</button></div></div>
<div class="big f o" id="big" role="status"></div><div class="card" id="card" hidden></div><div class="toast" id="toast" role="status" hidden></div>
<label class="prev"><span class="o">Skip ahead</span><select id="skip"></select></label>`;
  const $ = i => document.getElementById(i), win = el('div', 'win'); win.hidden = true; document.body.append(win); const bar = $('bar'); let toastT, back, open = null;
  { const c = ['#2affe0', '#3ddc4a', '#ffd21f', '#ff3b4e'], s = []; let q = 0; D.timing.forEach((t, i) => { const w = Math.min(1, t[1]) * 50; s.unshift([50 - w, 50 - q, c[i]]); q = w; }); bar.style.background = `linear-gradient(90deg,${[...s.map(([a, b, k]) => `${k} ${a}% ${b}%`), ...[...s].reverse().map(([a, b, k]) => `${k} ${100 - b}% ${100 - a}%`)]})`; }
  const close = () => { win.hidden = true; win.innerHTML = ''; open = null; back?.focus(); };
  function windowed(kind, title, ic, col, tabs, tab, body) { back = open ? back : document.activeElement; open = kind; win.hidden = false; const keep = win.querySelector('.tabs')?.scrollLeft || 0; win.innerHTML = `<div class="panel" role="dialog" aria-label="${title}" style="--h:${col}"><header>${icon(ic)}<h2 class="o">${title}</h2><button class="b red x" aria-label="Close">X</button></header>${tabs ? `<div class="tabs">${tabs.map((t, i) => `<button class="b blue" aria-pressed="${i === tab}">${t}</button>`).join('')}</div>` : ''}<div class="body">${body}</div></div>`; win.querySelector('.x').onclick = close; const T = win.querySelector('.tabs'); if (T) T.scrollLeft = keep; win.onclick = e => e.target === win && close(); return win; }
  addEventListener('keydown', e => e.key === 'Escape' && open && close());
  const card = (q, own, kind) => `<div class="item" style="--k:${kind === 0 ? '#7a3bd8' : kind === 1 ? '#e0543a' : q.cash ? '#1f9a48' : '#1f6fd0'}">${q.pet ? face(roster.by[q.pet[0]]).replace('class="pt', `data-m="${q.pet[1]}" class="pt`) : icon(q.icon)}<h3 class="o">${q.name}</h3><p>${q.text}${q.now ? `<br><b>${q.now}</b>` : ''}</p><button class="b green" data-buy="${q.key}" ${own ? 'disabled' : ''}>${own ? 'Owned' : `<i class="hex"></i>${q.robux}`}</button></div>`;
  function shop(tab = 0) {
    const L = tab === 2 ? S.products.map(q => ({ ...q, now: on.now(q) })) : S.passes.filter(q => !!q.pet === (tab === 1)), w = windowed('shop', 'Shop', 'Shop', '#ff4b55', ['Forever', 'Special fish', 'Boosts'], tab, `<div class="items">${L.map(q => card(q, on.owns(q.key), tab === 1 ? 1 : tab === 2 ? 2 : 0)).join('')}</div><p class="note">${tab === 2 ? 'Used as soon as you buy them.' : 'Buy once, keep forever.'} You can reach every zone without buying anything.</p>`);
    w.querySelectorAll('.tabs button').forEach((b, i) => b.onclick = () => shop(i)); w.querySelectorAll('[data-buy]').forEach(b => b.onclick = () => { on.buy(b.dataset.buy); shop(tab); });
    w.querySelectorAll('[data-m]').forEach(e => e.style.filter = e.dataset.m === '6' ? 'saturate(2.4) hue-rotate(95deg) brightness(1.15)' : 'sepia(1) saturate(4.5) hue-rotate(-8deg) brightness(1.1)');
  }
  function index(z = 0) {
    const seen = on.seen(), w = windowed('index', `Fish ${seen.size}/${roster.creatures.length}`, 'Index', '#2aa5ff', roster.zones.map((_, i) => zoneName(i + 1)), z, `<div class="dex">${roster.zones[z].map(c => { const y = seen.has(c.file), r = C.rarity[c.rarity - 1]; return `<div style="--k:${RARCOL[c.rarity - 1]}">${face(c, !y)}<b>${y ? c.name : '???'}</b><span>${r.name}, ${r.chance}%</span></div>`; }).join('')}</div>`);
    w.querySelectorAll('.tabs button').forEach((b, i) => b.onclick = () => index(i));
  }
  function rebirth() { const r = on.rebirthInfo(), w = windowed('rebirth', 'Rebirth', 'Rebirth', '#a45bff', null, 0, `<div class="reb">${icon('Rebirth')}<h2 class="o">Training x${r.now}${r.max ? '' : ` to x${r.now + 1}`}</h2><p>${r.max ? 'You have done every rebirth.' : 'Your Power goes back to 1. You keep your fish, cash, rod, tank and training zone.'}</p><button class="b purple" id="do-reb" ${r.ready ? '' : 'disabled'}>${r.max ? 'Max' : r.ready ? 'Rebirth' : 'Reach ' + r.zone}</button></div>`); w.querySelector('#do-reb').onclick = () => { on.rebirth(); close(); }; }
  $('open-shop').onclick = () => shop(); $('open-index').onclick = () => index(on.zone() - 1); $('open-rebirth').onclick = rebirth; for (const k of ['gym', 'rod', 'tank']) $('up-' + k).onclick = () => on.upgrade(k); $('cast').onclick = on.cast; $('train').onclick = () => on.tap();
  const set = (i, v) => { const e = typeof i === 'string' ? $(i) : i; if (e.textContent !== v) e.textContent = v; };
  return {
    needle: x => $('needle').style.left = x + '%', close, get open() { return open; },
    paint(s) {
      set('m-cash', '$' + short(s.cash)); set('m-inc', `$${short(s.income)} a second`); set('m-pow', short(s.power)); set('m-gain', s.gain); set('t-zone', s.zone); $('t-bar').style.width = s.progress * 100 + '%'; set('t-next', s.next);
      for (const [k, name, now, cost, get, ok] of s.ups) { const b = $('up-' + k); set(b.children[1], `${name} ${now}`); set(b.children[2], cost ? `$${short(cost)}, ${get}` : 'Max level'); b.disabled = !ok; }
      $('act').hidden = !['train', 'aim'].includes(s.phase); bar.hidden = s.phase !== 'aim'; root.classList.toggle('busy', s.phase !== 'train'); $('train').hidden = s.phase === 'aim'; set($('train').children[1], '+' + short(s.tap) + ' Power'); set('cast', s.phase === 'aim' ? 'Release' : 'Cast'); root.querySelector('.money').style.visibility = s.card && innerWidth < 900 ? 'hidden' : '';
    },
    big(t = '', sub = '', col = '#fff') { const e = $('big'); e.innerHTML = t ? `${t}${sub ? `<small>${sub}</small>` : ''}` : ''; e.style.color = col; e.classList.remove('pop'); if (t) { void e.offsetWidth; e.classList.add('pop'); } },
    toast(t) { const e = $('toast'); e.textContent = t; e.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => e.hidden = true, 3200); },
    float(x, y, t) { const e = el('span', 'float', t); e.style.left = (x ?? innerWidth / 2) + 'px'; e.style.top = (y ?? innerHeight * .45) + 'px'; document.body.append(e); setTimeout(() => e.remove(), 700); },
    card(f) { const e = $('card'); if (!f) { e.hidden = true; return; } e.hidden = false; const o = f.odds, p = v => (v >= 10 || v % 1 < .05 ? Math.round(v) : v.toFixed(1)) + '%';
      e.innerHTML = `<div><h2 class="o">${f.title}</h2><span class="f o rar" style="color:${f.light}">${f.rarity}</span> <span class="f o val">$${short(f.worth)}/s</span></div><div class="omen w${f.omen}">${f.sign}</div>${o ? `<div class="odds"><div style="color:#ffb0a8"><b>${p(o.loss)}</b>gets away</div><div><b>${p(o.grow)}</b>grows</div><div><b>${p(o.mutate)}</b>mutates</div><div><b>${p(o.eaten)}</b>bigger fish eats it</div></div>` : ''}<div class="two${o ? '' : ' one'}"><button class="b green" id="reel">Reel in<small>Keep it now</small></button>${o ? '<button class="b blue" id="swim">Let it swim<small>Risk it for more</small></button>' : ''}</div><div class="time"><i></i></div>`;
      $('reel').onclick = on.reel; if (o) $('swim').onclick = on.swim; },
    time(u) { const i = $('card').querySelector('.time i'); if (i) i.style.width = u * 100 + '%'; }, dispose() { win.remove(); } };
}
