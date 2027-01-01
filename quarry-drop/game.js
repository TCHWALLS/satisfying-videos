// Ties it together: input, HUD, shop, saving, main loop.
{
  const $ = id => document.getElementById(id), E = Econ, S = E.S, L = S.L, M = Plant, P = Physics, V = View, KEY = 'quarry-drop-1';
  $('wait').remove();
  const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
  const fmt = n => { if (n < 1000) return Math.floor(n).toLocaleString('en-US'); const u = ['K', 'M', 'B', 'T', 'Qa', 'Qi']; let i = -1; while (n >= 1000 && i < u.length - 1) { n /= 1000; i++; } return (n < 10 ? n.toFixed(2) : n < 100 ? n.toFixed(1) : Math.floor(n)) + u[i]; };
  const money = n => '$' + fmt(n);

  // --- save ---
  let wiped = false, perSec = 0, cool = 0;
  const pack = () => ({ ...S, L: { ...L }, perSec, at: Date.now() });
  const save = () => { if (!wiped) try { localStorage.setItem(KEY, JSON.stringify(pack())); } catch { } };
  let away = 0;
  try {
    const d = JSON.parse(localStorage.getItem(KEY) || 'null');
    if (d) { E.load(d); const s = Math.min(4 * 3600, (Date.now() - d.at) / 1000); if (s > 120 && d.perSec > 0 && L.auto) { away = s * d.perSec * .3; S.cash += away; S.total += away; } }
  } catch { }
  addEventListener('pagehide', save); document.addEventListener('visibilitychange', () => document.hidden && save()); setInterval(save, 5000);

  // --- floating numbers and the message strip ---
  const pop = (text, x, y, z, big) => { const q = V.project(x, y, z); if (!q[2] || $('pops').childElementCount > 14) return; const b = document.createElement('b'); b.textContent = text; if (big) b.className = 'big'; b.style.left = Math.max(60, Math.min($('scene').clientWidth - 60, q[0])) + 'px'; b.style.top = Math.max(110, q[1]) + 'px'; b.onanimationend = () => b.remove(); $('pops').append(b); };
  let hintT = 0; const hint = (t, s = 4) => { $('hint').textContent = t; hintT = s; };

  // --- what the plant tells us ---
  const col = t => TIERS[t].color, inView = names => names.includes(V.view) || V.view === 'plant';
  M.on.break = (x, y, z, r, t) => { V.puff(x, y, z, Math.ceil(r * 9), 2.4, r * 1.5, col(t)); if (r > .5 && !calm) V.jolt(.05); const near = Math.abs(y - V.now.y) < 9 ? 1 : .35; Sound.crunch(r, near); };
  M.on.free = (x, y, z) => { V.puff(x, y, z, 7, 3, .9, col(L.tier)); Sound.knock(); };
  M.on.hit = (x, y, z, r) => { V.puff(x, y, z, 3, 2, r, col(L.tier)); Sound.knock(); };
  const sales = []; let lastMix = null;
  M.on.sold = (pay, t, x) => {
    if (hintT > 900) hintT = .1;
    const r = E.sell(pay, t); sales.push([M.time, r.$]); pop('+' + money(r.$), inView(['site', 'plant']) ? x : 6, inView(['site', 'plant']) ? -2 : -4, 0); Sound.pour(); Sound.cash();
    V.puff(x - 2, -6, 0, 12, 4, 1.6, col(L.tier)); $('loadInfo').textContent = `${t.toFixed(1)} t sold for ${money(r.$)}`;
    lastMix = M.flow.slice(); M.flow.fill(0); mix();
    if (r.done) { pop(r.done.name + ' finished', x + 3, 1, -4, true); hint(`${r.done.name} finished: ${money(r.done.reward)} bonus`, 6); Sound.fanfare(); V.setSite(E.job().kind); }
  };
  const MIXC = ['#8d8371', '#b39a6b', '#d9b45f', '#c43720'];
  function mix() { const s = lastMix.reduce((a, b) => a + b, 0) || 1; $('mix').innerHTML = lastMix.map((v, i) => v / s < .01 ? '' : `<span style="width:${v / s * 100}%;background:${MIXC[i]};color:${i === 3 ? '#fff' : '#1f2326'}">${v / s > .2 ? GRADES[i].name + ' ' + Math.round(v / s * 100) + '%' : ''}</span>`).join(''); }

  // --- actions ---
  let taps = 0;
  function mine(s) {
    Sound.start();
    if (!M.canMine()) return hint(M.fill.feed >= 3.4 ? 'The feeder is full. Crush faster to clear it.' : 'The plant is full. Let it clear.', 2);
    const r = M.ready(); if (!s || s.grow < 1) s = r.sort((a, b) => a.y - b.y)[0];
    if (s && M.mine(s)) { taps++; if (taps === 1) hint('It lands on the feeder and drops into the jaw', 4); if (taps === 3) hint('Tap a loose rock to crack it yourself', 4); }
  }
  function blast() {
    Sound.start(); if (!L.blast || cool > 0) return; const n = M.blast(); if (!n) return hint('No room for a blast right now', 2);
    cool = E.cool(L.blast); Sound.boom(); if (!calm) V.jolt(.9);
    for (let i = 0; i < 6; i++) V.puff(-8.6, 24 + i * .95, (Math.random() - .5) * 2, 10, 9, 2, col(L.tier));
  }
  $('mine').onclick = () => mine(); $('blast').onclick = blast;
  $('mute').onclick = () => { Sound.start(); const on = Sound.toggle(); $('mute').textContent = on ? 'Sound on' : 'Sound off'; $('mute').setAttribute('aria-pressed', !on); };
  let sure = 0; $('reset').onclick = () => { if (Date.now() - sure < 4000) { wiped = true; try { localStorage.removeItem(KEY); } catch { } location.reload(); } else { sure = Date.now(); $('reset').textContent = 'Tap again to erase everything'; setTimeout(() => $('reset').textContent = 'Start over', 4000); } };

  // --- camera buttons ---
  const VN = { plant: 'Whole plant', quarry: 'Quarry', jaw: 'Jaw', rolls: 'Rolls', mill: 'Mill', screen: 'Screen', loading: 'Loading', site: 'Job site' };
  $('views').innerHTML = Object.entries(VN).map(([k, n]) => `<button type="button" data-v="${k}">${n}</button>`).join('');
  const look = (k, snap) => { V.go(k, snap); for (const b of $('views').children) { const c = b.dataset.v === k; b.setAttribute('aria-current', c); if (c && !snap) b.scrollIntoView({ block: 'nearest', inline: 'center', behavior: calm ? 'auto' : 'smooth' }); } };
  $('views').onclick = e => { const k = e.target.dataset.v; if (k) { Sound.start(); look(k); } };

  // --- touch: tap, drag to turn, two fingers to move and zoom ---
  const pts = new Map(); let moved = 0, gap = 0, mid = null; const el = $('scene');
  el.addEventListener('pointerdown', e => { Sound.start(); try { el.setPointerCapture(e.pointerId); } catch { } pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 1) moved = 0; else { moved = 99; gap = 0; } });
  el.addEventListener('pointermove', e => {
    const p = pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; p[0] = e.clientX; p[1] = e.clientY;
    if (pts.size === 1) { moved += Math.abs(dx) + Math.abs(dy); if (moved > 9) (e.shiftKey || e.buttons & 6) ? V.pan(dx, dy) : V.orbit(dx, dy); }
    else { const [a, b] = [...pts.values()], g = Math.hypot(a[0] - b[0], a[1] - b[1]), m = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; if (gap) { V.zoom(gap / g); V.pan(m[0] - mid[0], m[1] - mid[1]); } gap = g; mid = m; }
  });
  const up = e => { const had = pts.delete(e.pointerId); gap = 0; if (!had || e.type === 'pointercancel' || moved > 9 || pts.size) return; const h = V.pick(e.clientX, e.clientY); if (!h) return; if ('rock' in h) M.smash(h.rock); else if ('slot' in h) mine(M.slots[h.slot]); else if (h.face) mine(); else if (h.truck && !M.dispatch()) hint('The truck needs more stone before it can go', 2); };
  el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up); el.addEventListener('contextmenu', e => e.preventDefault());
  el.addEventListener('wheel', e => { e.preventDefault(); V.zoom(Math.exp(e.deltaY * .0012)); }, { passive: false });
  addEventListener('keydown', e => { if (e.repeat || e.ctrlKey || e.metaKey || e.altKey) return; if (e.key === ' ' && e.target.tagName !== 'BUTTON') { e.preventDefault(); mine(); } else if (e.key === 'b' || e.key === 'B') blast(); else if (e.key >= '1' && e.key <= '8') look(Object.keys(VN)[e.key - 1]); });

  // --- shop ---
  const TABS = { quarry: 'Quarry', crush: 'Crushers', haul: 'Trucks' }; let tab = 'quarry';
  $('tabs').innerHTML = Object.entries(TABS).map(([k, n]) => `<button type="button" role="tab" id="tab-${k}" data-t="${k}">${n}</button>`).join('');
  $('tabs').onclick = e => { const t = e.target.dataset.t; if (t) { tab = t; build(); } };
  const rows = {};
  function build() {
    for (const b of $('tabs').children) b.setAttribute('aria-selected', b.dataset.t === tab);
    $('shop').innerHTML = Object.keys(E.UP).filter(k => E.UP[k][0] === tab).map(k => `<div class="up" data-k="${k}"><h2></h2><p></p><button type="button" id="buy-${k}"></button></div>`).join(''); $('shop').scrollTop = 0;
    for (const k in rows) delete rows[k]; for (const r of $('shop').children) rows[r.dataset.k] = { h: r.children[0], p: r.children[1], b: r.children[2], sig: '' }; shop();
  }
  const SHOW = { rolls: 'rolls', mill: 'mill', screen: 'screen', tier: 'quarry', auto: 'quarry' };
  function shop() {
    for (const k in rows) {
      const r = rows[k], u = E.UP[k], mx = E.maxed(k), lk = E.locked(k), sig = [L[k], mx, lk, L.tier].join(), can = E.can(k);
      if (r.sig !== sig) {
        r.sig = sig; r.h.textContent = u[1]; const s = document.createElement('small'); s.textContent = k === 'tier' ? TIERS[L.tier].name : mx ? '' : L[k] ? 'level ' + L[k] : ''; r.h.append(s);
        r.p.textContent = mx ? (u[2] === 1 ? 'Installed and running' : 'Fully upgraded') : lk ? 'Needs the ' + E.UP[lk][1].toLowerCase() + ' first' : u[5](L[k]); r.b.textContent = mx ? 'Done' : lk ? 'Locked' : money(E.cost(k));
        r.b.setAttribute('aria-label', `${u[1]}: ${r.b.textContent}`);
      }
      if (r.b.disabled === can) r.b.disabled = !can;
    }
    for (const b of $('tabs').children) b.classList.toggle('can', b.dataset.t !== tab && Object.keys(E.UP).some(k => E.UP[k][0] === b.dataset.t && E.can(k)));
  }
  function purchase(k) {
    const first = !L[k]; if (!E.buy(k)) return false; Sound.start(); Sound.buy();
    if (SHOW[k] && (first || k === 'tier')) { look(SHOW[k]); hint(k === 'tier' ? `Now cutting ${TIERS[L.tier].name.toLowerCase()}` : E.UP[k][1] + ' installed', 4); }
    if (k === 'blast' && first) hint('Blasting ready: press Blast', 4);
    shop(); hud(); save(); return true;
  }
  let held = 0; const stop = () => { clearTimeout(held); held = 0; };    // hold a price to keep buying
  $('shop').addEventListener('click', e => { const b = e.target.closest('button'); if (b && e.detail !== -1) { if (b.dataset.skip) { delete b.dataset.skip; return; } purchase(b.parentNode.dataset.k); } });
  $('shop').addEventListener('pointerdown', e => { const b = e.target.closest('button'); if (!b) return; const k = b.parentNode.dataset.k; const go = () => { if (purchase(k)) { b.dataset.skip = 1; held = setTimeout(go, 130); } }; stop(); delete b.dataset.skip; held = setTimeout(go, 450); });
  for (const t of ['pointerup', 'pointercancel', 'scroll']) addEventListener(t, stop, true);

  // --- HUD ---
  const NAMES = { jaw: 'jaw crusher', rolls: 'roll crusher', mill: 'impact mill', bin: 'trucks' }, busy = { jaw: 0, rolls: 0, mill: 0, bin: 0 };
  let shownCash = S.cash;
  function hud() {
    const j = E.job(); $('jobName').textContent = j.name; $('jobBar').style.transform = `scaleX(${Math.min(1, S.jobT / j.need)})`; $('jobInfo').textContent = `${Math.floor(S.jobT)} of ${fmt(j.need)} t · pays ${money(j.reward)}`;
    while (sales.length && sales[0][0] < M.time - 60) sales.shift(); const span = Math.max(20, Math.min(60, M.time)); perSec = sales.reduce((a, s) => a + s[1], 0) / span; $('rate').textContent = money(perSec * 60) + ' a minute';
    const b = $('blast'), rdy = L.blast && cool <= 0; b.disabled = !rdy; b.lastChild.textContent = !L.blast ? 'Blast' : cool > 0 ? Math.ceil(cool) + 's' : 'Blast'; b.firstChild.style.transform = `scaleX(${L.blast ? cool / E.cool(L.blast) : 0})`; b.title = L.blast ? '' : 'Buy Blasting in the Quarry tab';
    const F = M.fill, lvl = { jaw: F.jaw / 1.7, rolls: L.rolls ? F.rolls / 1.15 : 0, mill: L.mill ? F.mill / .75 : 0, bin: F.bin / 2 }; let top = null;
    for (const k in busy) { busy[k] += ((lvl[k] > .68 ? 1 : 0) - busy[k]) * .05; if (busy[k] > .45 && (!top || busy[k] >= busy[top])) top = k; }
    $('block').textContent = top ? `Slowest stage: ${NAMES[top]}` : F.feed < .3 ? 'Waiting for rock from the quarry' : 'Everything is flowing'; shop();
  }

  const fit = () => { const a = $('stage').getBoundingClientRect(); V.inset(document.querySelector('header').getBoundingClientRect().bottom - a.top, a.bottom - $('views').getBoundingClientRect().top); };
  new ResizeObserver(fit).observe($('stage'));
  // --- loop ---
  build(); V.setSite(E.job().kind); look(innerWidth / innerHeight < .8 && S.total === 0 ? 'quarry' : S.total ? 'plant' : 'quarry', true);
  if (away) hint(`Your crew earned ${money(away)} while you were away`, 7); else if (!S.total) hint('Tap the rock face to break off a boulder', 999);
  let prev = performance.now(), acc = 0, ui = 0, slow = 0;
  function frame(t) {
    requestAnimationFrame(frame); const dt = Math.min(.1, Math.max(0, (t - prev) / 1000)); prev = t; acc = Math.min(acc + dt, P.DT * 5);
    while (acc >= P.DT) { M.step(); acc -= P.DT; }
    if (cool > 0) cool = Math.max(0, cool - dt); if (hintT > 0 && hintT < 900 && (hintT -= dt) <= 0) $('hint').textContent = '';
    shownCash += (S.cash - shownCash) * Math.min(1, dt * 9); if (Math.abs(S.cash - shownCash) < 1) shownCash = S.cash; $('cash').textContent = money(shownCash);
    if ((ui += dt) > .15) { ui = 0; hud(); const R = M.run; Sound.hum(.25 + (R.jaw ? .12 : 0) + (L.rolls && R.rolls ? .1 : 0) + (L.mill && R.mill ? .12 : 0)); }
    slow += ((dt > .03 ? 1 : 0) - slow) * .01; if (slow > .6) { slow = 0; V.lighten(); }
    V.draw(dt, S.jobT / E.job().need);
  }
  requestAnimationFrame(frame);
}
