// Rock physics. Every rock is a sphere for collision (drawn as a jagged stone),
// every machine part is an oriented box or a cylinder lying along z.
// The plant is a 2.8 m deep slot, so colliders only ever rotate about z.
const Physics = (() => {
  const MAX = 720, GRAV = -15, DT = 1 / 120, HALF_Z = 1.4;
  const f = () => new Float32Array(MAX);
  const P = {
    MAX, DT, HALF_Z, n: 0,
    x: f(), y: f(), z: f(), vx: f(), vy: f(), vz: f(), r: f(),
    hp: f(), hp0: f(), dust: f(), age: f(), worth: f(),
    qx: f(), qy: f(), qz: f(), qw: f(), wx: f(), wy: f(), wz: f(),
    tone: f(), die: f(),
    tier: new Uint8Array(MAX), lift: new Uint8Array(MAX), touch: new Uint8Array(MAX),
    boxes: [], rolls: [],
    siteX: 20, groundY: -7,
  };
  const cols = Object.values(P).filter(a => a && a.length === MAX && a.BYTES_PER_ELEMENT);

  P.add = (x, y, z, r, tier) => {
    if (P.n >= MAX) return -1;
    const i = P.n++;
    for (const c of cols) c[i] = 0;
    P.x[i] = x; P.y[i] = y; P.z[i] = z; P.r[i] = r; P.tier[i] = tier; P.tone[i] = Math.random();
    let a = Math.random() - .5, b = Math.random() - .5, c = Math.random() - .5, d = Math.random() - .5;
    const l = Math.hypot(a, b, c, d) || 1;
    P.qx[i] = a / l; P.qy[i] = b / l; P.qz[i] = c / l; P.qw[i] = d / l;
    return i;
  };
  P.remove = i => { const j = --P.n; if (i !== j) for (const c of cols) c[i] = c[j]; };

  // Surface running A -> B; the solid lies to the right of that direction.
  // opt: t thickness, sv belt speed along A->B, mu friction, pass: rocks smaller than this fall through
  P.plate = (ax, ay, bx, by, opt = {}) => {
    const b = { t: .3, sv: 0, mu: .5, pass: 0, on: true, vx: 0, vy: 0, id: 0, ...opt };
    P.setPlate(b, ax, ay, bx, by); P.boxes.push(b); return b;
  };
  P.setPlate = (b, ax, ay, bx, by) => {
    const dx = bx - ax, dy = by - ay, L = Math.hypot(dx, dy);
    b.ax = ax; b.ay = ay; b.bx = bx; b.by = by; b.L = L;
    b.ux = dx / L; b.uy = dy / L; b.nx = -b.uy; b.ny = b.ux;
    b.cx = (ax + bx) / 2 - b.nx * b.t / 2; b.cy = (ay + by) / 2 - b.ny * b.t / 2;
    b.hx = L / 2; b.hy = b.t / 2; b.rad = Math.hypot(b.hx, b.hy);
  };
  P.roll = (x, y, R, opt = {}) => { const o = { x, y, R, w: 0, mu: .7, on: true, ...opt }; P.rolls.push(o); return o; };

  // resolve body i against a surface with normal n, depth d, surface velocity s
  function hit(i, nx, ny, nz, d, sx, sy, mu) {
    const push = Math.min(d * .5, .035);
    P.x[i] += nx * push; P.y[i] += ny * push; P.z[i] += nz * push;
    let rx = P.vx[i] - sx, ry = P.vy[i] - sy, rz = P.vz[i];
    const vn = rx * nx + ry * ny + rz * nz;
    if (vn < 0) {
      const j = -vn * (vn < -3 ? 1.22 : 1);
      P.vx[i] += nx * j; P.vy[i] += ny * j; P.vz[i] += nz * j;
      rx -= nx * vn; ry -= ny * vn; rz -= nz * vn;
      const vt = Math.hypot(rx, ry, rz);
      if (vt > 1e-4) {
        const k = Math.min(1, mu * (-vn + .01) / vt);
        P.vx[i] -= rx * k; P.vy[i] -= ry * k; P.vz[i] -= rz * k;
        spin(i, nx, ny, nz, rx, ry, rz);
      }
    }
  }
  function spin(i, nx, ny, nz, rx, ry, rz) {
    const k = .12, s = .8 / P.r[i];
    P.wx[i] += ((ny * rz - nz * ry) * s - P.wx[i]) * k;
    P.wy[i] += ((nz * rx - nx * rz) * s - P.wy[i]) * k;
    P.wz[i] += ((nx * ry - ny * rx) * s - P.wz[i]) * k;
  }

  const HS = 4096, CELL = .7;
  const head = new Int32Array(HS), next = new Int32Array(MAX);
  const pa = new Int16Array(MAX * 14), pb = new Int16Array(MAX * 14);
  const hash = (a, b, c) => ((a * 73856093) ^ (b * 19349663) ^ (c * 83492791)) & (HS - 1);
  const fl = Math.floor;
  let np = 0;

  function broad() {
    head.fill(-1); np = 0;
    const { x, y, z, r, n } = P;
    for (let i = 0; i < n; i++) {
      if (P.lift[i]) continue;
      const h = hash(fl(x[i] / CELL), fl(y[i] / CELL), fl(z[i] / CELL));
      next[i] = head[h]; head[h] = i;
    }
    // the larger rock of a pair searches for the smaller one
    for (let i = 0; i < n; i++) {
      if (P.lift[i]) continue;
      const R = r[i] * 2 + .03;
      const x0 = fl((x[i] - R) / CELL), x1 = fl((x[i] + R) / CELL), y0 = fl((y[i] - R) / CELL),
        y1 = fl((y[i] + R) / CELL), z0 = fl((z[i] - R) / CELL), z1 = fl((z[i] + R) / CELL);
      for (let a = x0; a <= x1; a++) for (let b = y0; b <= y1; b++) for (let c = z0; c <= z1; c++)
        for (let j = head[hash(a, b, c)]; j >= 0; j = next[j]) {
          if (j === i || r[j] > r[i] || (r[j] === r[i] && j > i)) continue;
          const dx = x[i] - x[j], dy = y[i] - y[j], dz = z[i] - z[j], s = r[i] + r[j] + .03;
          if (fl(x[j] / CELL) !== a || fl(y[j] / CELL) !== b || fl(z[j] / CELL) !== c) continue;
          if (dx * dx + dy * dy + dz * dz < s * s && np < pa.length) { pa[np] = i; pb[np++] = j; }
        }
    }
  }

  function pairs() {
    const { x, y, z, vx, vy, vz, r } = P;
    for (let k = 0; k < np; k++) {
      const i = pa[k], j = pb[k];
      let dx = x[i] - x[j], dy = y[i] - y[j], dz = z[i] - z[j];
      const s = r[i] + r[j], d2 = dx * dx + dy * dy + dz * dz;
      if (d2 >= s * s || d2 < 1e-9) continue;
      const d = Math.sqrt(d2); dx /= d; dy /= d; dz /= d;
      const mi = r[i] ** 3, mj = r[j] ** 3, wi = mj / (mi + mj), wj = 1 - wi;
      const p = Math.min((s - d) * .4, .03);
      x[i] += dx * p * wi; y[i] += dy * p * wi; z[i] += dz * p * wi;
      x[j] -= dx * p * wj; y[j] -= dy * p * wj; z[j] -= dz * p * wj;
      let rx = vx[i] - vx[j], ry = vy[i] - vy[j], rz = vz[i] - vz[j];
      const vn = rx * dx + ry * dy + rz * dz;
      if (vn >= 0) continue;
      rx -= dx * vn; ry -= dy * vn; rz -= dz * vn;
      const vt = Math.hypot(rx, ry, rz), kf = vt > 1e-4 ? Math.min(.5, .5 * (-vn + .01) / vt) : 0;
      const jx = -dx * vn - rx * kf, jy = -dy * vn - ry * kf, jz = -dz * vn - rz * kf;
      vx[i] += jx * wi; vy[i] += jy * wi; vz[i] += jz * wi;
      vx[j] -= jx * wj; vy[j] -= jy * wj; vz[j] -= jz * wj;
      if (kf > 0) { spin(i, dx, dy, dz, rx, ry, rz); spin(j, -dx, -dy, -dz, -rx, -ry, -rz); }
    }
  }

  function statics() {
    const { x, y, z, r } = P;
    for (let i = 0; i < P.n; i++) {
      if (P.lift[i]) continue;
      const ri = r[i];
      for (const b of P.boxes) {
        if (!b.on || ri < b.pass) continue;
        const ex = x[i] - b.cx, ey = y[i] - b.cy, m = b.rad + ri;
        if (ex > m || ex < -m || ey > m || ey < -m) continue;
        const u = ex * b.ux + ey * b.uy, v = ex * b.nx + ey * b.ny;
        if (Math.abs(u) > b.hx + ri || Math.abs(v) > b.hy + ri) continue;
        const cu = u < -b.hx ? -b.hx : u > b.hx ? b.hx : u, cv = v < -b.hy ? -b.hy : v > b.hy ? b.hy : v;
        let nu = u - cu, nv = v - cv, d;
        if (nu === 0 && nv === 0) { nv = 1; d = b.hy - v + ri; }        // buried: out through the working face
        else { const l = Math.hypot(nu, nv); if (l >= ri) continue; nu /= l; nv /= l; d = ri - l; }
        const top = nv > .5 ? b.sv : 0;
        hit(i, nu * b.ux + nv * b.nx, nu * b.uy + nv * b.ny, 0, d, b.ux * top + b.vx, b.uy * top + b.vy, b.mu);
        P.touch[i] = b.id || P.touch[i];
      }
      for (const o of P.rolls) {
        if (!o.on) continue;
        const ex = x[i] - o.x, ey = y[i] - o.y, s = o.R + ri, d2 = ex * ex + ey * ey;
        if (d2 >= s * s || d2 < 1e-6) continue;
        const d = Math.sqrt(d2), nx = ex / d, ny = ey / d, sp = o.w * o.R;
        hit(i, nx, ny, 0, s - d, -ny * sp, nx * sp, o.mu);
        if (o.onHit) o.onHit(i, nx, ny);
      }
      const far = x[i] > P.siteX, zl = (far ? 5 : HALF_Z) - ri;
      if (z[i] > zl) { z[i] = zl; if (P.vz[i] > 0) P.vz[i] *= -.2; }
      else if (z[i] < -zl) { z[i] = -zl; if (P.vz[i] < 0) P.vz[i] *= -.2; }
      if (y[i] < P.groundY + ri) hit(i, 0, 1, 0, P.groundY + ri - y[i], 0, 0, .8);
    }
  }

  P.step = () => {
    const h = DT;
    P.touch.fill(0, 0, P.n);
    for (let i = 0; i < P.n; i++) {
      P.age[i] += h; if (P.dust[i] > 0) P.dust[i] -= h * .25;
      if (P.lift[i]) continue;
      P.vy[i] += GRAV * h;
      const v = Math.hypot(P.vx[i], P.vy[i], P.vz[i]);
      if (v > 17) { const k = 17 / v; P.vx[i] *= k; P.vy[i] *= k; P.vz[i] *= k; }
      P.wx[i] *= .995; P.wy[i] *= .995; P.wz[i] *= .995;
    }
    broad();
    for (let k = 0; k < 3; k++) { pairs(); statics(); }
    for (let i = 0; i < P.n; i++) {
      if (!P.lift[i]) { P.x[i] += P.vx[i] * h; P.y[i] += P.vy[i] * h; P.z[i] += P.vz[i] * h; }
      const k = h * .5, a = P.wx[i] * k, b = P.wy[i] * k, c = P.wz[i] * k, x = P.qx[i], y = P.qy[i], z = P.qz[i], w = P.qw[i];
      const nx = x + a * w + b * z - c * y, ny = y + b * w + c * x - a * z, nz = z + c * w + a * y - b * x, nw = w - a * x - b * y - c * z;
      const l = 1 / Math.hypot(nx, ny, nz, nw);
      P.qx[i] = nx * l; P.qy[i] = ny * l; P.qz[i] = nz * l; P.qw[i] = nw * l;
    }
  };
  return P;
})();
