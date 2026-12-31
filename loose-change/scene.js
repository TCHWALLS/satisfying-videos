// The street: people walk by and drop coins, you (and your finger, and your dog) pick them up.
const LOOK = [ // sky top, sky low, far skyline, near walls, near walls 2, window light, pavement, pavement line, road
  ['#1b1730', '#5a3550', '#33233f', '#4a2f38', '#5b3a3c', '#ffb65c', '#6a6070', '#514857', '#2a2632'],
  ['#1a2247', '#6d4a72', '#2f2f58', '#3d4168', '#5a4664', '#ffc873', '#757487', '#5b5a6e', '#2b2c3d'],
  ['#142a55', '#c8617a', '#4b3a6e', '#2f4a78', '#71405f', '#ffd98a', '#8b8596', '#6d6779', '#32324a'],
  ['#0d1f4a', '#3f6fae', '#25457d', '#1a3260', '#24427a', '#ffe7a3', '#8f99ac', '#6f798e', '#2a3245'],
  ['#0b2a40', '#e79a63', '#4f5d78', '#d6c3a5', '#bda88b', '#fff0b8', '#c9bda9', '#a39882', '#4a463f'],
  ['#2a2f7a', '#ff9c7a', '#7d5a97', '#f3ddd0', '#e8c5c0', '#fff2c4', '#ecd9b8', '#cbb48d', '#2c8fa8'],
  ['#03040c', '#0d1230', '#1b2140', '#aeb6c8', '#8790a8', '#9ff0ff', '#a9adba', '#858a9a', '#6d7282'],
];
const FIT = [ // coat, trousers, hat, extra
  ['#8a6a4d', '#4c5260', 'beanie', 'patch'], ['#4d79b8', '#3a4152', 'cap', ''], ['#3aa38b', '#38415a', '', 'bag'],
  ['#33508c', '#2a3a63', '', 'tie'], ['#23262f', '#1b1d24', 'top', 'tie'], ['#f4efe4', '#e6dfd0', 'crown', 'tie'], ['#eef1f6', '#d5dae4', 'helmet', ''],
];
const Scene = (() => {
  let cv, c, W = 0, H = 0, bg, stage = -1, dpr = 1, inc = 0, S, onPick, t = 0, spawn = 0;
  const coins = [], fx = [], folk = [], me = { x: 90, y: 0, dir: 1, ph: 0 }, dog = { x: 40, y: 0, dir: 1, ph: 0 };
  let finger = null, combo = 0, comboT = 0;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const rnd = (a, b) => a + Math.random() * (b - a);
  const top = () => H * .6, bot = () => H - 24, size = y => .72 + .5 * (y - top()) / (H - top());
  const rr = (g, x, y, w, h, r, f) => { g.fillStyle = f; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
  const seeded = n => () => (n = (n * 16807) % 2147483647) / 2147483647;

  function paint() {
    const L = LOOK[stage], R = seeded(77 + stage * 91), g = bg.getContext('2d'), hz = H * .56;
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    const sky = g.createLinearGradient(0, 0, 0, hz); sky.addColorStop(0, L[0]); sky.addColorStop(1, L[1]); g.fillStyle = sky; g.fillRect(0, 0, W, H);
    g.fillStyle = '#fff'; for (let i = 0; i < (stage === 6 ? 120 : 34); i++) { g.globalAlpha = R() * .7; g.fillRect(R() * W, R() * hz * .7, 1.6, 1.6); } g.globalAlpha = 1;
    if (stage === 6) { // Earth, seen from the moon
      const x = W * .74, y = H * .24, r = H * .13, e = g.createRadialGradient(x - r * .4, y - r * .4, r * .2, x, y, r); e.addColorStop(0, '#7cc8ff'); e.addColorStop(1, '#123f8f');
      g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); g.clip(); g.fillStyle = e; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.fillStyle = '#5fbf7a';
      [[-.4, -.3, .5, .3], [.3, .2, .35, .5], [-.3, .6, .4, .2]].forEach(([a, b, w, h]) => { g.beginPath(); g.ellipse(x + a * r, y + b * r, w * r, h * r, .5, 0, 7); g.fill(); });
      g.fillStyle = '#ffffff99'; g.beginPath(); g.ellipse(x, y - r * .1, r * .8, r * .1, -.3, 0, 7); g.fill(); g.restore();
    } else { const x = W * .8, y = H * .17; g.fillStyle = '#fff3d022'; g.beginPath(); g.arc(x, y, H * .1, 0, 7); g.fill(); g.fillStyle = stage > 3 ? '#ffdf9e' : '#f6ead0'; g.beginPath(); g.arc(x, y, H * .058, 0, 7); g.fill(); }
    g.fillStyle = L[2]; // far skyline
    for (let x = -10; x < W;) { const w = rnd2(R, 24, 54), h = stage === 6 ? rnd2(R, 8, 34) : hz * rnd2(R, .25, .4 + stage * .06); if (stage === 6) { g.beginPath(); g.ellipse(x + w / 2, hz, w, h, 0, 0, 7); g.fill(); } else { g.fillRect(x, hz - h, w + 1, h); if (R() > .6) g.fillRect(x + w / 2 - 1, hz - h - 14, 2, 14); } x += w; }
    if (stage === 5) { g.fillStyle = '#2f9fb8'; g.fillRect(0, hz - H * .1, W, H * .1); g.fillStyle = '#ffffff55'; for (let i = 0; i < 30; i++) g.fillRect(R() * W, hz - R() * H * .09, rnd2(R, 8, 26), 1.4); boat(g, W * .3, hz - H * .055, 1); boat(g, W * .7, hz - H * .075, .6); }
    let x = -8, n = 0; // near buildings
    while (x < W && stage !== 5) { const w = rnd2(R, 78, 122), h = hz * [.62, .6, .66, .95, .72, 0, .3][stage] * rnd2(R, .8, 1.12); building(g, R, x, hz + H * .04, w, h, n++, L); x += w + (stage === 6 ? 46 : stage === 0 ? 0 : 3); }
    if (stage === 5) for (let i = 0; i < 4; i++) palm(g, W * (.06 + i * .3), hz + H * .045, H * rnd2(R, .3, .42), R() - .5);
    // pavement in perspective
    const y0 = H * .59; g.fillStyle = L[6]; g.fillRect(0, y0, W, H - y0);
    const sh = g.createLinearGradient(0, y0, 0, y0 + H * .12); sh.addColorStop(0, '#0006'); sh.addColorStop(1, '#0000'); g.fillStyle = sh; g.fillRect(0, y0, W, H * .12);
    g.strokeStyle = L[7]; g.lineWidth = 1.4;
    if (stage === 6) for (let i = 0; i < 16; i++) { const y = rnd2(R, y0 + 12, H - 24), k = (y - y0) / (H - y0); g.fillStyle = L[7]; g.beginPath(); g.ellipse(R() * W, y, 8 + 22 * k, 3 + 7 * k, 0, 0, 7); g.fill(); }
    else { for (let i = 0; i < 6; i++) { const y = y0 + (H - y0) * (i / 6) ** 1.5; g.beginPath(); g.moveTo(0, y); g.lineTo(W, y); g.stroke(); } for (let i = -9; i < 19; i++) { const a = W / 2 + (i * W / 9 - W / 2) * .8; g.beginPath(); g.moveTo(a, y0); g.lineTo(W / 2 + (a - W / 2) * 1.9, H); g.stroke(); } }
    g.fillStyle = L[8]; g.fillRect(0, H - 14, W, 14); g.fillStyle = '#fff3'; g.fillRect(0, H - 16, W, 3);
    if (stage < 5) { lamp(g, W * .16, y0 + 8, H * .36, L[5]); lamp(g, W * .88, y0 + 8, H * .36, L[5]); }
    if (stage === 0) { rr(g, W * .52, y0 - 26, 44, 34, 4, '#3f6b58'); rr(g, W * .52 - 3, y0 - 32, 50, 9, 3, '#4f8570'); rr(g, W * .52 + 50, y0 - 12, 22, 20, 2, '#a97c4c'); g.fillStyle = '#8a6238'; g.fillRect(W * .52 + 59, y0 - 12, 4, 20); }
  }
  const rnd2 = (R, a, b) => a + R() * (b - a);
  function building(g, R, x, y, w, h, n, L) {
    const col = n % 2 ? L[3] : L[4];
    if (stage === 6) { g.fillStyle = col; g.beginPath(); g.arc(x + w / 2, y, w / 2, Math.PI, 0); g.fill(); g.fillStyle = '#0003'; g.beginPath(); g.arc(x + w / 2, y, w / 2, -Math.PI / 2, 0); g.lineTo(x + w / 2, y); g.fill(); for (let i = 0; i < 3; i++) { g.fillStyle = L[5]; g.beginPath(); g.arc(x + w * (.26 + i * .24), y - 15, 5, 0, 7); g.fill(); } return; }
    g.fillStyle = col; g.fillRect(x, y - h, w, h); g.fillStyle = '#0003'; g.fillRect(x + w * .86, y - h, w * .14, h); g.fillStyle = '#ffffff1c'; g.fillRect(x, y - h, w, 3);
    if (stage === 4) { g.fillStyle = col; g.beginPath(); g.moveTo(x - 4, y - h); g.lineTo(x + w / 2, y - h - 26); g.lineTo(x + w + 4, y - h); g.fill(); for (let i = 0; i < 5; i++) { rr(g, x + 7 + i * (w - 24) / 4, y - h + 8, 10, h, 2, '#fff5'); } rr(g, x + w / 2 - 11, y - 38, 22, 38, 2, '#5b4a36'); return; }
    const shop = stage > 0 && stage < 4 ? 46 : 12, cw = stage === 3 ? 11 : 17, ch = stage === 3 ? 13 : 24;
    for (let yy = y - h + 12; yy < y - shop - ch + 8; yy += ch) for (let xx = x + 9; xx < x + w * .84 - 6; xx += cw) { g.fillStyle = R() > .52 ? L[5] : '#0004'; g.globalAlpha = R() * .4 + .55; g.fillRect(xx, yy, cw * .55, ch * .56); } g.globalAlpha = 1;
    if (shop > 20) { rr(g, x + 7, y - 34, w - 18, 34, 2, L[5]); g.fillStyle = '#0003'; for (let i = 0; i < 4; i++) g.fillRect(x + 13 + i * (w - 30) / 4, y - 14 - (i % 2) * 6, (w - 50) / 5, 20); const a = ['#e2574c', '#2f9c8a', '#e6a52e', '#6a63d8'][n % 4], k = (w - 10) / 7; for (let i = 0; i < 7; i++) { g.fillStyle = i % 2 ? '#fff' : a; g.beginPath(); g.moveTo(x + 5 + i * k, y - 44); g.lineTo(x + 5 + i * k + k, y - 44); g.lineTo(x + 5 + i * k + k, y - 32); g.arc(x + 5 + i * k + k / 2, y - 32, k / 2, 0, Math.PI); g.fill(); } }
    if (stage === 0 && n % 2 === 0) { g.strokeStyle = '#1d1622'; g.lineWidth = 2; for (let i = 0; i < 3; i++) { const yy = y - 48 - i * 40; g.strokeRect(x + 8, yy, w * .5, 9); g.beginPath(); g.moveTo(x + 10, yy); g.lineTo(x + w * .45, yy - 30); g.stroke(); } }
  }
  function lamp(g, x, y, h, col) { const gl = g.createRadialGradient(x, y - h, 2, x, y - h, h * .75); gl.addColorStop(0, col + '88'); gl.addColorStop(1, col + '00'); g.fillStyle = gl; g.fillRect(x - h, y - h * 2, h * 2, h * 2); g.fillStyle = col + '18'; g.beginPath(); g.moveTo(x - 6, y - h); g.lineTo(x + 6, y - h); g.lineTo(x + h * .45, y + 14); g.lineTo(x - h * .45, y + 14); g.fill(); g.fillStyle = '#16141f'; g.fillRect(x - 2, y - h, 4, h); g.fillRect(x - 6, y - 5, 12, 5); g.fillStyle = '#fff6dc'; g.beginPath(); g.arc(x, y - h, 6, 0, 7); g.fill(); }
  function palm(g, x, y, h, k) { g.strokeStyle = '#6d4a3a'; g.lineWidth = 7; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + k * 10, y - h * .6, x + k * 50, y - h); g.stroke(); g.strokeStyle = '#2f7d63'; g.lineWidth = 6; g.lineCap = 'round'; for (let i = 0; i < 7; i++) { const a = Math.PI + i * Math.PI / 6, X = x + k * 50, Y = y - h; g.beginPath(); g.moveTo(X, Y); g.quadraticCurveTo(X + Math.cos(a) * 26, Y + Math.sin(a) * 26 - 8, X + Math.cos(a) * 46, Y + Math.sin(a) * 26 + 16); g.stroke(); } g.lineCap = 'butt'; }
  function boat(g, x, y, s) { g.fillStyle = '#fff'; g.beginPath(); g.moveTo(x - 40 * s, y); g.lineTo(x + 46 * s, y - 3 * s); g.lineTo(x + 32 * s, y + 11 * s); g.lineTo(x - 34 * s, y + 11 * s); g.fill(); g.fillRect(x - 26 * s, y - 10 * s, 44 * s, 10 * s); g.fillRect(x - 16 * s, y - 18 * s, 24 * s, 8 * s); g.fillStyle = '#24406b'; g.fillRect(x - 22 * s, y - 7 * s, 34 * s, 3 * s); }

  function person(x, y, dir, ph, fit, skin, shade, moving) {
    const k = size(y) * Math.min(1.25, H / 330), sw = moving ? Math.sin(ph) : 0, bob = moving ? Math.abs(Math.cos(ph)) * 2 : 0;
    c.save(); c.translate(x, y); c.fillStyle = '#0005'; c.beginPath(); c.ellipse(0, 0, 17 * k, 5 * k, 0, 0, 7); c.fill(); c.scale(k * dir, k); c.translate(0, -bob); c.lineCap = 'round';
    const limb = (x1, y1, x2, y2, w, col) => { c.strokeStyle = col; c.lineWidth = w; c.beginPath(); c.moveTo(x1, y1); c.lineTo(x2, y2); c.stroke(); };
    limb(-2, -46, -4 - sw * 11, -29, 7, fit[0]); limb(-3, -24, -3 - sw * 10, -3, 8, fit[1]); limb(3, -24, 3 + sw * 10, -3, 8, fit[1]);
    limb(-3 - sw * 10, -2, 2 - sw * 10, -2, 5, '#1d1a22'); limb(3 + sw * 10, -2, 8 + sw * 10, -2, 5, '#1d1a22');
    rr(c, -10, -52, 20, 31, 7, fit[0]); c.fillStyle = '#0002'; c.fillRect(-10, -46, 6, 22);
    if (fit[3] === 'tie') { c.fillStyle = '#fff'; c.beginPath(); c.moveTo(1, -52); c.lineTo(9, -52); c.lineTo(6, -38); c.fill(); c.fillStyle = '#d23c4b'; c.fillRect(5, -50, 3, 14); }
    if (fit[3] === 'patch') { rr(c, 0, -34, 7, 7, 1, '#c79a5b'); }
    if (fit[3] === 'bag') { c.strokeStyle = '#6b4a2f'; c.lineWidth = 2.5; c.beginPath(); c.moveTo(-6, -52); c.lineTo(8, -28); c.stroke(); rr(c, 3, -32, 11, 10, 2, '#8a5f3b'); }
    limb(2, -46, 5 + sw * 11, -30, 7, fit[0]); c.fillStyle = skin; c.beginPath(); c.arc(5 + sw * 11, -28, 3.6, 0, 7); c.fill();
    c.beginPath(); c.arc(1, -63, 11.5, 0, 7); c.fill();
    c.fillStyle = '#3a2620'; if (fit[2] !== 'helmet') { c.beginPath(); c.arc(-1, -65, 12, Math.PI * .85, Math.PI * 1.85); c.fill(); }
    c.fillStyle = '#1d1a22'; c.beginPath(); c.arc(6, -63, 1.6, 0, 7); c.arc(1, -63, 1.6, 0, 7); c.fill(); c.strokeStyle = '#7a3c35'; c.lineWidth = 1.5; c.beginPath(); c.arc(4, -60, 3.5, .2, 2.4); c.stroke();
    if (fit[2] === 'beanie') { c.fillStyle = '#c5503f'; c.beginPath(); c.arc(0, -66, 12.5, Math.PI, 0); c.fill(); rr(c, -13, -68, 26, 5, 2, '#9c3b2e'); }
    if (fit[2] === 'cap') { c.fillStyle = '#e6a52e'; c.beginPath(); c.arc(0, -66, 12.5, Math.PI, 0); c.fill(); rr(c, 4, -69, 17, 4, 2, '#c98c1d'); }
    if (fit[2] === 'top') { rr(c, -9, -96, 19, 24, 2, '#15161c'); rr(c, -15, -75, 31, 4, 2, '#15161c'); c.fillStyle = '#d23c4b'; c.fillRect(-9, -80, 19, 4); }
    if (fit[2] === 'crown') { c.fillStyle = '#ffcf4a'; c.beginPath(); c.moveTo(-11, -72); c.lineTo(-13, -87); c.lineTo(-5, -80); c.lineTo(0, -90); c.lineTo(6, -80); c.lineTo(13, -87); c.lineTo(11, -72); c.fill(); c.fillStyle = '#e0455a'; c.beginPath(); c.arc(0, -76, 2.2, 0, 7); c.fill(); }
    if (fit[2] === 'helmet') { c.strokeStyle = '#fff'; c.lineWidth = 3; c.fillStyle = '#9fe6ff44'; c.beginPath(); c.arc(1, -64, 16, 0, 7); c.fill(); c.stroke(); }
    c.restore();
  }
  function hound(d, moving) {
    const k = size(d.y) * Math.min(1.2, H / 340), s = moving ? Math.sin(d.ph) * 5 : 0; c.save(); c.translate(d.x, d.y); c.fillStyle = '#0005'; c.beginPath(); c.ellipse(0, 0, 18 * k, 4 * k, 0, 0, 7); c.fill(); c.scale(k * d.dir, k); c.lineCap = 'round'; c.strokeStyle = '#b3763d'; c.lineWidth = 5;
    [[-11, s], [-7, -s], [8, -s], [12, s]].forEach(([x, o]) => { c.beginPath(); c.moveTo(x, -12); c.lineTo(x + o, -2); c.stroke(); });
    c.beginPath(); c.moveTo(-14, -18); c.quadraticCurveTo(-22, -22, -21, -30 + Math.sin(t * 14) * 2); c.stroke(); rr(c, -15, -23, 30, 13, 6, '#d2924f'); c.fillStyle = '#d2924f'; c.beginPath(); c.arc(17, -26, 8, 0, 7); c.fill(); rr(c, 19, -27, 11, 7, 3, '#e6b277'); rr(c, 10, -32, 6, 13, 3, '#8d5626'); c.fillStyle = '#1d1a22'; c.beginPath(); c.arc(29, -26, 2, 0, 7); c.arc(20, -28, 1.4, 0, 7); c.fill(); rr(c, 9, -20, 5, 8, 2, '#d23c4b'); c.restore();
  }
  function coin(o) {
    const K = COINS[o.k], k = size(o.y) * 1.12, r = K.r * k, y = o.y - o.z; c.fillStyle = '#0005'; c.beginPath(); c.ellipse(o.x, o.y + 2, r, r * .45, 0, 0, 7); c.fill();
    c.save(); c.translate(o.x, y); if (o.z < 1) c.scale(1, .62); else c.scale(Math.cos(t * 16 + o.x) * .7 + .3 || .1, 1);
    if (K.bill) { c.rotate(o.a); rr(c, -r * 1.3, -r * .72, r * 2.6, r * 1.44, 2, K.c[0]); c.strokeStyle = K.c[1]; c.lineWidth = 1.6; c.strokeRect(-r * 1.08, -r * .5, r * 2.16, r); c.fillStyle = K.c[1]; c.beginPath(); c.arc(0, 0, r * .36, 0, 7); c.fill(); }
    else if (K.gem) { c.fillStyle = K.c[1]; c.beginPath(); c.moveTo(-r, -r * .3); c.lineTo(-r * .5, -r); c.lineTo(r * .5, -r); c.lineTo(r, -r * .3); c.lineTo(0, r); c.fill(); c.fillStyle = K.c[0]; c.beginPath(); c.moveTo(-r * .5, -r); c.lineTo(r * .4, -r); c.lineTo(0, r * .9); c.lineTo(-r * .9, -r * .3); c.fill(); }
    else { c.fillStyle = K.c[1]; c.beginPath(); c.arc(0, 2.5, r, 0, 7); c.fill(); c.fillStyle = K.c[0]; c.beginPath(); c.arc(0, 0, r, 0, 7); c.fill(); c.strokeStyle = K.c[1]; c.lineWidth = 1.3; c.beginPath(); c.arc(0, 0, r * .72, 0, 7); c.stroke(); c.fillStyle = K.c[1]; c.font = `800 ${r * 1.05}px Lexend,sans-serif`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(o.k === 5 ? '$' : '¢', 0, .5); }
    c.restore(); const tw = Math.sin(t * 3 + o.x); if (tw > .82 && o.z < 1) { c.fillStyle = '#fff'; const q = (tw - .82) * 34; c.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4, l = i % 2 ? q * .25 : q; c.lineTo(o.x + r * .5 + Math.cos(a) * l, y - r * .4 + Math.sin(a) * l); } c.fill(); }
  }
  const drop = (x, y) => { const w = STAGES[stage].w; let q = Math.random() * w.reduce((a, b) => a + b), k = 0; while ((q -= w[k]) > 0 && k < 6) k++; coins.push({ x, y, z: 34, vz: 60, k, a: rnd(-.6, .6) }); };
  function take(i, by) {
    const o = coins.splice(i, 1)[0]; let m = 1;
    if (by === 'finger') { combo++; comboT = 1.6; m = 1 + Math.min(2, combo * .05); }
    const v = coinWorth(S(), o.k, inc) * m; onPick(v, o.k, by, combo);
    fx.push({ x: o.x, y: o.y - 14, t: 0, s: '+' + money(v), k: o.k, m }); if (fx.length > 24) fx.shift();
  }
  function fetch(a, sp, dt) {
    let b = -1, bd = 1e9; coins.forEach((o, i) => { if (o.z < 1) { const d = Math.hypot(o.x - a.x, (o.y - a.y) * 1.6); if (d < bd) bd = d, b = i; } });
    if (b < 0) return false; const o = coins[b], dx = o.x - a.x, dy = o.y - a.y, d = Math.hypot(dx, dy); if (d < 9) { take(b, a === me ? 'you' : 'dog'); return true; }
    a.x += dx / d * sp * dt; a.y += dy / d * sp * dt; if (Math.abs(dx) > 3) a.dir = Math.sign(dx); a.ph += sp * dt / 7; return true;
  }
  function touch() { if (!finger) return; for (let i = coins.length - 1; i >= 0; i--) { const o = coins[i]; if (Math.hypot(o.x - finger.x, o.y - o.z - finger.y) < 34) take(i, 'finger'); } }
  let walking, dogging;
  function step(dt) {
    if (!W) return; const s = S(); t += dt; comboT -= dt; if (comboT < 0) combo = 0;
    const ns = stageOf(s); if (ns !== stage) { stage = ns; paint(); }
    spawn -= dt; const every = Math.max(.28, 1.25 / (1 + .13 * s.up.street));
    if (folk.length < 2 + s.up.street / 5 && Math.random() < dt * 1.2) { const d = Math.random() < .5 ? 1 : -1; folk.push({ x: d > 0 ? -30 : W + 30, y: top() + rnd(-2, 14), dir: d, ph: 0, sp: rnd(30, 62), f: [`hsl(${rnd(0, 360)} 38% 48%)`, `hsl(${rnd(0, 360)} 18% 28%)`, stage === 6 ? 'helmet' : ['', '', 'cap', 'beanie', 'top'][Math.random() * 5 | 0], ''], sk: ['#f0c4a0', '#c98f63', '#8d5a3b', '#e5af85'][Math.random() * 4 | 0] }); }
    for (let i = folk.length - 1; i >= 0; i--) { const f = folk[i]; f.x += f.dir * f.sp * dt; f.ph += f.sp * dt / 7; if (f.x < -40 || f.x > W + 40) folk.splice(i, 1); }
    if (spawn < 0 && coins.length < 18) { const on = folk.filter(f => f.x > 18 && f.x < W - 18), f = on[Math.random() * on.length | 0]; drop(f ? Math.max(18, Math.min(W - 18, f.x + rnd(-50, 50))) : rnd(20, W - 20), rnd(top() + 24, bot() - 4)); spawn = every * rnd(.6, 1.4); }
    for (const o of coins) if (o.z > 0 || o.vz) { o.vz -= 420 * dt; o.z += o.vz * dt; if (o.z <= 0) { o.z = 0; o.vz = o.vz < -70 ? -o.vz * .42 : 0; } }
    for (let i = fx.length - 1; i >= 0; i--) if ((fx[i].t += dt) > .9) fx.splice(i, 1);
    touch(); walking = fetch(me, 24 + 15 * s.up.shoes, dt); dogging = s.up.dog > 0 && fetch(dog, 48 + 26 * s.up.dog, dt);
  }
  function draw() {
    if (!W) return; c.setTransform(1, 0, 0, 1, 0, 0); c.drawImage(bg, 0, 0); c.setTransform(dpr, 0, 0, dpr, 0, 0);
    folk.forEach(f => person(f.x, f.y, f.dir, f.ph, f.f, f.sk, 1, 1)); [...coins].sort((a, b) => a.y - b.y).forEach(coin);
    const team = [[me.y, () => person(me.x, me.y, me.dir, me.ph, FIT[stage], '#e9b48c', 0, walking)]]; if (S().up.dog) team.push([dog.y, () => hound(dog, dogging)]); team.sort((a, b) => a[0] - b[0]).forEach(x => x[1]());
    c.textAlign = 'center'; c.textBaseline = 'alphabetic'; for (const f of fx) { const p = f.t / .9; c.globalAlpha = 1 - p * p; c.font = `800 ${f.m > 1.5 ? 21 : 17}px Lexend,sans-serif`; c.lineWidth = 4; c.strokeStyle = '#14101f'; c.strokeText(f.s, f.x, f.y - 40 * p); c.fillStyle = f.k > 4 ? '#ffe08a' : '#fff'; c.fillText(f.s, f.x, f.y - 40 * p); if (!calm) { c.fillStyle = COINS[f.k].c[0]; for (let i = 0; i < 6; i++) { const a = i * 1.05 + f.x; c.fillRect(f.x + Math.cos(a) * 32 * p - 2, f.y + 10 + Math.sin(a) * 22 * p, 3.5, 3.5); } } } c.globalAlpha = 1;
    if (combo > 3) { c.textAlign = 'left'; c.font = '800 20px Lexend,sans-serif'; const s = `${combo} in a row   x${(1 + Math.min(2, combo * .05)).toFixed(1)}`; c.lineWidth = 5; c.strokeStyle = '#14101f'; c.strokeText(s, 16, 34); c.fillStyle = '#ffd966'; c.fillText(s, 16, 34); }
  }
  function size_() { const r = cv.getBoundingClientRect(); if (!r.width || (r.width === W && r.height === H)) return; const kx = W ? r.width / W : 1, ky = H ? r.height / H : 1; W = r.width; H = r.height; dpr = Math.min(2, devicePixelRatio || 1); cv.width = bg.width = W * dpr; cv.height = bg.height = H * dpr; for (const o of coins) o.x *= kx, o.y *= ky; me.x *= kx; me.y = me.y ? me.y * ky : H * .8; dog.y = dog.y ? dog.y * ky : H * .86; dog.x *= kx; if (stage >= 0) paint(); }
  return {
    init(el, state, pick) {
      cv = el; c = cv.getContext('2d'); bg = document.createElement('canvas'); S = state; onPick = pick; const sizer = new ResizeObserver(size_); sizer.observe(cv); size_(); stage = stageOf(S()); paint();
      for (let i = 0; i < 7; i++) { drop(rnd(24, W - 24), rnd(top() + 26, bot() - 6)); coins.at(-1).z = 0; }
      const at = e => { const r = cv.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
      cv.addEventListener('pointerdown', e => { finger = at(e); try { cv.setPointerCapture(e.pointerId); } catch { } touch(); });
      cv.addEventListener('pointermove', e => { if (!finger) return; const n = at(e), o = finger, q = Math.ceil(Math.hypot(n.x - o.x, n.y - o.y) / 24); for (let i = 1; i <= q; i++) { finger = { x: o.x + (n.x - o.x) * i / q, y: o.y + (n.y - o.y) * i / q }; touch(); } });
      for (const x of ['pointerup', 'pointercancel']) cv.addEventListener(x, () => finger = null);
    }, step, draw, set inc(v) { inc = v; }, get coins() { return coins; },
  };
})();
