// Every boss and its attacks. run(S, t) is called each frame: S.p() poses a part, S.at() fires once, S.k() is a keyframe curve.
import * as THREE from 'three';
const V = (x, y, z) => new THREE.Vector3(x, y, z), sin = Math.sin, cos = Math.cos, PI = Math.PI;
const LR = [['L', -1], ['R', 1]];
const DUST = ['#8a7a6c', '#6f6272', '#a59a90'], LAVA = ['#ff5a1e', '#ff9a2e', '#ffd95a'], WATER = ['#3d9bff', '#9fd8ff', '#ffffff'], ICE = ['#8fe6ff', '#ffffff', '#4fc3e8'];

export const BOSSES = [
  {
    id: 'LanternMole', name: 'The Lantern Mole', floor: 'Stone', sky: '#59506e', light: 1.6, about: 'Digs under the arena. Its lantern shows where it will come up.', cam: { d: 54, at: [0, 4, -9] },
    idle(S, t) { S.p('Body', { y: sin(t * 2) * .12 }); S.p('Head', { rx: sin(t * 2 + 1) * .04 }); S.p('Lantern', { rx: sin(t * 2.6) * .12, rz: cos(t * 2) * .08 }); S.p('Tail', { ry: sin(t * 3) * .2 }); },
    attacks: [
      {
        name: 'Claw Shockwave', tip: 'Slams both claws and sends two rock waves across the floor. Stand between them.', len: 3.5, run(S, t) {
          const up = S.k(.3, 0, 1.2, 1, 1.45, 1, 1.62, -.25, 2.5, -.25, 3.2, 0); S.p('Body', { rx: up * .42, y: Math.max(0, up) * 1.6 }); S.p('Head', { rx: up * .2 });
          for (const [n] of LR) S.p('Arm' + n, { rx: up * 1.15 });
          S.at(.7, () => { S.lane(-5, -8, -9, -34, 5, 1); S.lane(5, -8, 9, -34, 5, 1); });
          S.at(1.62, () => { S.shake(1.1); for (const x of [-5, 5]) { S.burst(x, .5, -9, 34, DUST, 13, 12, 1.1); S.shoot('ClawShockwave', V(x, .2, -10), V(x * 1.8, .2, -34), 1, { scale: 1.5, trail: '#8a7a6c' }); } });
          S.me({ x: S.k(.8, 5, 1.4, 0), z: -21 });
        }
      },
      {
        name: 'Burrow Ambush', tip: 'Dives underground, then the glow stops where it will burst out. Keep moving.', len: 5.4, run(S, t) {
          const px = S.k(1.7, 0, 3.2, 8), pz = S.k(1.7, 0, 3.2, -20), down = S.k(.4, 0, .8, 1.2, 1.5, -11, 3.75, -11, 4.05, 3.2, 4.6, 0); S.p('root', { x: px, z: pz, y: down }); S.p('Body', { rx: S.k(.4, 0, .8, .35, 1.2, -.7, 3.6, -.7, 3.75, .7, 4.6, 0) });
          for (const [n] of LR) S.p('Arm' + n, { rx: S.k(.4, 0, .8, 1, 1.2, -.4, 3.7, 1.2, 4.05, 1.3, 4.5, 0) + (t > .9 && t < 1.6 ? sin(t * 40) * .4 : 0) });
          S.every(.9, 1.6, .1, () => { S.burst(S.rnd(-4, 4), .4, -4, 9, ['#7b8092', '#5b6072', '#85593d'], 11, 13, 1); S.shake(.35); });
          S.every(1.7, 3.5, .07, () => S.burst(px + S.rnd(-1.5, 1.5), .3, pz + S.rnd(-1.5, 1.5), 3, ['#ffe36b', '#7b8092', '#ffb52e'], 4, 6, .8, .6));
          S.at(2.9, () => S.mark(8, -20, 7.5, 1.05, '#ffc21a')); S.at(3.95, () => { S.shake(1.6); S.burst(8, .5, -20, 90, [...DUST, '#ffe36b'], 18, 19, 1.4, 1.3); S.ring(8, -20, 13, .6, '#a59a90', 2, 4); });
          S.me({ x: S.k(2, 0, 2.8, 8, 3.1, 8, 3.8, -5), z: S.k(2, -21, 2.8, -20, 3.1, -20, 3.8, -25) });
        }
      },
      {
        name: 'Cave-In', tip: 'Roars and shakes the ceiling loose. Rocks land on the red circles.', len: 4.4, run(S, t) {
          const u = S.k(.2, 0, .8, 1, 2.6, 1, 3.3, 0), j = u * sin(t * 38) * .05; S.p('Body', { rx: u * .6 + j, y: u * 2.4 }); S.p('Head', { rx: u * .25, rz: j * 2 }); for (const [n, s] of LR) S.p('Arm' + n, { rx: u * .9, rz: s * u * .7 }); S.p('Lantern', { rz: u * sin(t * 24) * .5 });
          S.every(.8, 2.4, .2, () => S.shake(.45)); const A = [[-3, -20], [7, -25], [-11, -16], [2, -30], [12, -14], [-8, -28], [4, -17], [-1, -24]];
          A.forEach(([x, z], i) => { const a = .9 + i * .24; S.at(a, () => { S.mark(x, z, 3.2, 1.05); S.shoot('FallingRubble', V(x, 46, z), V(x, .8, z), 1.05, { scale: 2.1, face: false, spin: 4, hit: p => { S.shake(.7); S.burst(x, .6, z, 20, DUST, 11, 10, .9); } }); }); });
          S.me({ x: S.k(1, -3, 1.6, -7, 2.2, -7, 2.7, -15, 3.4, -15), z: S.k(1, -20, 1.6, -21, 2.2, -21, 2.7, -22) });
        }
      }]
  },
  {
    id: 'Wreckback', name: 'Wreckback', floor: 'Sand', sky: '#7cc7ee', light: 1.4, sun: 1.7, about: 'A giant crab wearing a shipwreck. Break the hull to expose it.', cam: { d: 62, at: [0, 6, -8] },
    idle(S, t) { S.p('Body', { y: sin(t * 2.2) * .15 }); S.p('Mast', { rz: sin(t * 1.3) * .04 }); for (const [n, s] of LR) { S.p('Arm' + n, { rx: sin(t * 2 + s) * .05 }); S.p('Pincer' + n, { ry: Math.max(0, sin(t * 3 + s)) * .12 * s }); S.p('Mouth' + n, { ry: sin(t * 9) * .15 * s }); } legs(S, 0, 0); },
    attacks: [
      {
        name: 'Pincer Crush', tip: 'Winds one claw back, then lunges and snaps. Dodge to the other side.', len: 3.8, run(S, t) {
          const w = S.k(.2, 0, 1.1, 1, 1.4, 1, 1.6, -.6, 2.2, -.6, 3, 0); S.p('root', { z: S.k(1.35, 0, 1.6, -9, 2.4, -9, 3.6, 0) }); S.p('Body', { ry: w * -.45, rx: S.k(1.3, 0, 1.6, -.12, 2.4, 0) }); S.p('ArmR', { ry: w * -.55, rx: Math.max(0, w) * .5 }); S.p('PincerR', { ry: S.k(.3, 0, 1.1, -.75, 1.58, -.75, 1.68, .1, 2.2, .1, 2.8, 0) }); legs(S, t > 1.3 && t < 1.7 || t > 2.4 && t < 3.6 ? 1 : 0, 22);
          S.at(.6, () => S.mark(3, -21, 6, 1.02)); S.at(1.64, () => { S.shake(1.2); S.burst(3, 1, -20, 45, ['#e6cd8a', '#f4e2ae', '#ff6a50'], 15, 11, 1.1); }); S.me({ x: S.k(1, 3, 1.5, -10), z: S.k(1, -21, 1.5, -22) });
        }
      },
      {
        name: 'Broadside', tip: 'The hull cracks open and fires cannonballs in an arc. Watch the circles.', len: 4.6, run(S, t) {
          const o = S.k(.2, 0, .9, 1, 3.3, 1, 4.1, 0); S.p('HullL', { rz: o * .22, x: -o * .9 }); S.p('HullR', { rz: -o * .22, x: o * .9 }); S.p('Body', { rx: o * .16 }); S.p('Mast', { rx: o * .1 }); for (const [n] of LR) S.p('Arm' + n, { rx: o * .45 });
          [[-4, -21], [8, -18], [-12, -25], [3, -28], [14, -24], [-8, -15], [0, -20]].forEach(([x, z], i) => {
            const a = 1 + i * .32; S.at(a, () => { const p = S.wp('Body', x > 0 ? 3 : -3, 7, 0); S.mark(x, z, 3.6, 1.2); S.burst(p.x, p.y, p.z, 14, ['#fff', '#c9c4cf', '#ff9a2e'], 7, 6, 1.1, .7); S.shake(.35); S.shoot('CannonballShot', p, V(x, .8, z), 1.2, { arc: 12, scale: 1.9, trail: '#c9c4cf', hit: () => { S.shake(.7); S.burst(x, .6, z, 26, ['#e6cd8a', ...LAVA], 13, 12, 1); } }); });
            const k = (t - a) / .25; if (k > 0 && k < 1) S.p('Body', { y: -.5 * sin(k * PI) });
          });
          S.me({ x: S.k(1.2, -4, 2, 4, 3, 4, 3.5, 10), z: S.k(1.2, -21, 2, -23, 3, -22, 3.5, -30) });
        }
      },
      {
        name: 'Anchor Whirl', tip: 'Spins on the spot and slings anchors in every direction. Slip through the gaps.', len: 4.5, run(S, t) {
          S.p('root', { ry: S.k(.3, 0, .9, -.5, 3.4, PI * 6, 4, PI * 6) }); const o = S.k(.3, 0, .9, 1, 3.4, 1, 4, 0); S.p('Body', { y: -o * .8 }); for (const [n, s] of LR) { S.p('Arm' + n, { ry: -s * o * .9, rx: o * .25 }); S.p('Pincer' + n, { ry: -s * o * .5 }); } legs(S, o, 30);
          S.at(.3, () => S.mark(0, 0, 14, .9)); for (let v = 0; v < 3; v++) S.at(1.2 + v * .75, () => { S.shake(.5); for (let i = 0; i < 10; i++) { const a = i / 10 * 2 * PI + v * .31; S.shoot('AnchorShot', V(cos(a) * 7, 2, sin(a) * 7), V(cos(a) * 34, 2, sin(a) * 34), 1.3, { scale: 2, spin: 12 }); } });
          S.every(1, 3.4, .12, () => S.burst(S.rnd(-9, 9), .3, S.rnd(-9, 9), 4, ['#e6cd8a', '#f4e2ae'], 9, 5, .8)); S.me({ x: S.k(1.4, 0, 1.9, 3.5, 2.3, 3.5, 2.6, -3, 3.1, -3, 3.5, 2), z: -23 });
        }
      }]
  },
  {
    id: 'Rotwright', name: 'The Rotwright', floor: 'BlightGrass', sky: '#8f9560', about: 'A Blight puppeteer. Cut the strings to its puppets.', cam: { d: 54, at: [0, 6, -9] },
    idle(S, t) { S.p('Torso', { rz: sin(t * 1.4) * .04, y: sin(t * 1.8) * .1 }); S.p('Head', { rz: sin(t * 1.9) * .09 }); for (const [n, s] of LR) { S.p('Arm1' + n, { rx: sin(t * 2 + s) * .07 }); S.p('Puppet' + n, { rz: sin(t * 2.4 + s) * .14, rx: cos(t * 2 + s) * .08 }); S.p('Arm2' + n, { rx: sin(t * 2.3 - s) * .12 }); } },
    attacks: [
      {
        name: 'Needle Volley', tip: 'Points and fires sewing needles in fans. Strafe through the spread.', len: 4.3, run(S, t) {
          const u = S.k(.2, 0, .8, 1, 3.4, 1, 4, 0); for (const [n, s] of LR) S.p('Arm2' + n, { rx: u * (.9 + .25 * sin(t * 9 + s)), ry: s * u * .3 }); S.p('Torso', { rx: u * .1 }); S.p('Head', { rx: -u * .1 });
          S.at(.5, () => S.lane(0, -6, 0, -32, 9, .6)); for (let v = 0; v < 4; v++) S.at(1.1 + v * .6, () => { const p = S.wp('Torso', v % 2 ? 3 : -3, 2.4, -5); S.burst(p.x, p.y, p.z, 8, '#d7a6ff', 5, 4, .6, .5); for (let i = -3; i <= 3; i++) { const a = i * .17 + (v % 2 ? .08 : -.08); S.shoot('PuppetNeedle', p, V(p.x + sin(a) * 32, 1.6, p.z - cos(a) * 32), .95, { scale: 1.5, trail: '#a673ff' }); } });
          S.me({ x: S.k(1.2, 0, 1.5, 2.95, 1.95, 2.95, 2.15, 0, 2.5, 0, 2.75, -2.9, 3.1, -2.9, 3.35, 0), z: -23 });
        }
      },
      {
        name: 'Puppet Slam', tip: 'Drops its puppets like hammers, one after the other, then both.', len: 4.8, run(S, t) {
          const f = (a) => S.k(a, 0, a + .55, 1, a + .7, 1, a + .84, -.75, a + 1.15, -.75, a + 1.5, 0), L = f(.2) + f(2.9), R = f(1.35) + f(2.9);
          for (const [n, s, k] of [['L', -1, L], ['R', 1, R]]) { S.p('Arm1' + n, { rx: k * .75, ry: -s * Math.min(0, k) * .1 }); S.p('Puppet' + n, { rx: -k * .75 + (k > 0 ? sin(t * 20) * .1 : 0), y: Math.min(0, k) * 1.2, z: Math.min(0, k) * 9 }); } S.p('Torso', { rx: (L + R) * .07, ry: (L - R) * .12 }); S.p('Head', { rx: (L + R) * -.08 });
          for (const [a, xs] of [[.2, [-5]], [1.35, [5]], [2.9, [-5, 5]]]) { S.at(a, () => xs.forEach(x => S.mark(x, -13, 5, .84))); S.at(a + .84, () => xs.forEach(x => { S.shake(1); S.burst(x, .5, -13, 36, ['#8d9a3a', '#6a5a48', '#c4f04a'], 14, 11, 1.1); S.ring(x, -13, 13, .55, '#c4f04a', 1.3, 3); })); }
          S.me({ x: S.k(.4, -5, .9, 5, 1.5, 5, 2, -5, 3.1, -5, 3.6, 0), z: S.k(.4, -16, 3.1, -16, 3.6, -25) }); S.hop(3.75, 5); S.hop(1.1, 5); S.hop(2.25, 5);
        }
      },
      {
        name: 'Rot Rain', tip: 'Throws its arms up and lobs rot that leaves poison pools behind.', len: 5.4, run(S, t) {
          const u = S.k(.2, 0, .9, 1, 3, 1, 3.7, 0); for (const [n, s] of LR) { S.p('Arm1' + n, { rx: u * .7, rz: s * u * .25 }); S.p('Arm2' + n, { rx: u * 1.9, rz: s * u * .3 }); S.p('Puppet' + n, { rz: u * sin(t * 14 + s) * .5 }); } S.p('Head', { rx: u * .4, rz: u * sin(t * 20) * .1 }); S.p('Torso', { y: u * .7 });
          S.every(.5, 1.1, .05, () => S.gather(S.wp('Head', 0, 5, 0), '#c4f04a', 5)); [[0, -20], [-9, -23], [9, -19], [-4, -29], [6, -27], [13, -26], [-14, -17], [1, -14]].forEach(([x, z], i) => S.at(1.1 + i * .24, () => { S.mark(x, z, 3.4, 1.15, '#a8d820'); S.shoot('PoisonGlob', S.wp('Head', 0, 4, 0), V(x, .5, z), 1.15, { arc: 11, scale: 2.4, spin: 5, trail: '#c4f04a', hit: () => { S.burst(x, .5, z, 14, ['#c4f04a', '#8d9a3a'], 9, 8, .8); S.pool(x, z, 3.6, 2.4, '#a8d820', '#e8ff8a'); } }); }));
          S.me({ x: S.k(1.4, 0, 2.1, -5, 4.6, -5), z: S.k(1.4, -20, 2.1, -18.5) });
        }
      }]
  },
  {
    id: 'Bellkeeper', name: 'The Bellkeeper', floor: 'CryptBrick', sky: '#38485f', light: 1.6, about: 'A haunted crypt bell. Its shockwaves are meant to be jumped.', cam: { d: 58, at: [0, 6, -7] },
    idle(S, t) { S.p('Bell', { y: sin(t * 1.7) * .35, rz: sin(t * 1.5) * .05 }); S.p('Clapper', { rz: sin(t * 1.5 + 1) * -.2 }); S.p('Shroud', { rz: sin(t * 2) * .06, y: sin(t * 2.6) * .15 }); for (const [n, s] of LR) { S.p('Chain' + n, { rx: sin(t * 1.6 + s) * .08 }); S.p('Hand' + n, { rz: sin(t * 2 + s) * .12 }); } },
    attacks: [
      {
        name: 'Death Toll', tip: 'Swings hard and rings out three shockwaves. Jump each one.', len: 4.7, run(S, t) {
          const a = S.k(.2, 0, .8, .5, 1.1, -.42, 1.5, 0, 1.75, .5, 2.05, -.42, 2.5, 0, 2.7, .55, 3, -.45, 3.7, 0); S.p('Bell', { rz: a }); S.p('Clapper', { rz: -a * 1.6 }); for (const [n] of LR) S.p('Chain' + n, { rz: -a * .7 });
          for (const T of [1.1, 2.05, 3]) { S.at(T, () => { S.shake(.9); S.ring(0, 0, 36, 1.5, '#7fdcff', 2.4, 5); S.burst(0, 3, 0, 24, ICE, 13, 6, .8, .6); for (const y of [7, 9]) S.prop('BellShockwave', .5, (o, u) => { o.position.set(0, y, -5 - u * 4); o.scale.setScalar(1 + u * 2.2); }); }); S.hop(T + .5, 6.5, .75); }
          S.me({ x: 0, z: -19 });
        }
      },
      {
        name: 'Ghost Clap', tip: 'Spreads its chained hands wide, then claps them shut. Back out in time.', len: 3.3, run(S, t) {
          const o = S.k(.2, 0, 1, 1, 1.35, 1, 1.55, -1, 2.1, -1, 2.9, 0); for (const [n, s] of LR) { S.p('Chain' + n, { ry: o > 0 ? -s * o * .55 : -s * o * .42, rx: o < 0 ? -o * .35 : 0, z: o < 0 ? o * 3 : 0 }); S.p('Hand' + n, { x: s * (o > 0 ? o * 3 : o * 2.2), z: o < 0 ? o * 6 : 0, s: 1 + Math.abs(o) * .5, ry: s * (o < 0 ? -o * .7 : 0) }); } S.p('Bell', { rx: S.k(.2, 0, 1, .15, 1.35, .15, 1.55, -.2, 2.9, 0) });
          S.at(.5, () => S.mark(0, -15, 6.5, 1.05)); S.at(1.55, () => { S.shake(1.3); S.burst(0, 6, -13, 60, ICE, 20, 9, 1.1); S.ring(0, -13, 11, .4, '#cfeaf2', 1.5, 2, 5); }); S.me({ x: 0, z: S.k(1, -16, 1.45, -27) });
        }
      },
      {
        name: 'Grave Drop', tip: 'Floats above you and falls. Follow the shadow, get clear, then jump.', len: 4.8, run(S, t) {
          const y = S.k(.2, 0, 1.1, 17, 2.5, 17, 2.72, -1.6, 3.5, -1.6, 4.4, 0); S.p('root', { x: S.k(1.1, 0, 2, 5, 3.6, 5, 4.6, 0), z: S.k(1.1, 0, 2, -19, 3.6, -19, 4.6, 0), y }); S.p('Clapper', { rz: sin(t * 16) * .3 * (y > 9 ? 1 : 0) }); for (const [n, s] of LR) S.p('Chain' + n, { rz: s * S.k(1.1, 0, 1.5, .5, 2.5, .5, 2.7, .9, 3.4, .1) });
          S.at(1.5, () => S.mark(5, -19, 7.5, 1.22)); S.at(2.7, () => { S.shake(1.8); S.burst(5, .5, -19, 80, ['#4d6a7a', '#89d0c0', '#fff'], 20, 15, 1.4, 1.2); S.ring(5, -19, 30, 1.1, '#7fdcff', 2.4, 6); });
          S.me({ x: S.k(1.7, 5, 2.4, -9), z: S.k(1.7, -19, 2.4, -20) }); S.hop(2.82, 7, .75);
        }
      }]
  },
  {
    id: 'Slagfather', name: 'The Slagfather', floor: 'BasaltTile', sky: '#8a4a44', about: 'A walking foundry. Beating it starts the late game.', cam: { d: 62, at: [0, 6, -8] },
    idle(S, t) { S.p('Body', { y: sin(t * 2) * .18 }); S.p('Head', { ry: sin(t * 1.1) * .15 }); S.p('Jaw', { rx: -Math.max(0, sin(t * 2)) * .1 }); S.p('ArmL', { rx: sin(t * 2) * .05 }); S.p('ArmR', { rx: -sin(t * 2) * .05 }); S.p('Ladle', { rz: sin(t * 2.4) * .08 }); if (S.t > S.prev && Math.floor(t * 5) !== Math.floor(S.prev * 5)) S.burst(S.rnd(-3, 3), 16, 3, 1, ['#6b6570', '#ff9a2e'], 1, 9, 1, .8); },
    attacks: [
      {
        name: 'Ladle Splash', tip: 'Scoops molten metal and flings it. The puddles stay hot for a while.', len: 5.2, run(S, t) {
          for (const a of [.3, 2.1]) { const k = S.k(a, 0, a + .7, -.5, a + 1, 1.3, a + 1.6, 0); S.p('ArmR', { rx: k, ry: S.k(a, 0, a + .7, -.5, a + 1, .35, a + 1.6, 0) }); S.p('Ladle', { rx: -k * .4 }); S.p('Body', { ry: S.k(a, 0, a + .7, -.22, a + 1, .15, a + 1.6, 0) }); }
          [[.3, [[-9, -22], [0, -19], [9, -23]]], [2.1, [[-4, -27], [5, -15], [13, -19]]]].forEach(([a, L]) => S.at(a + .92, () => { const p = S.wp('Ladle', 0, 0, 0); L.forEach(([x, z], i) => { S.mark(x, z, 3.8, 1 + i * .08, '#ff7a1a'); S.shoot('MoltenLadleSplash', p, V(x, .6, z), 1 + i * .08, { arc: 8, scale: 2.1, spin: 6, trail: '#ff9a2e', hit: () => { S.shake(.5); S.burst(x, .6, z, 26, LAVA, 12, 11, .9); S.pool(x, z, 4.2, 2.6, '#ff5a1e', '#ffd95a'); } }); }); }));
          S.me({ x: S.k(1.4, 0, 1.95, 4.5, 3, 4.5, 3.6, -3), z: S.k(1.4, -19, 1.95, -26, 3, -26, 3.6, -17) });
        }
      },
      {
        name: 'Furnace Breath', tip: 'Opens its belly grate and sweeps a stream of fire. Run ahead of it.', len: 4.6, run(S, t) {
          const o = S.k(.2, 0, .8, 1, 3.7, 1, 4.3, 0); S.p('Grate', { ry: o * 2 }); const a = S.k(1.2, -.55, 3.5, .55, 4.3, 0) * o; S.p('Body', { ry: -a, rx: o * .08 }); S.p('Head', { rx: o * .2 }); S.p('Jaw', { rx: -o * .4 }); for (const [n, s] of LR) S.p('Arm' + n, { rz: s * o * .25 });
          S.every(.5, 1.2, .04, () => S.gather(V(0, 5, -7), '#ff9a2e', 6)); S.at(.4, () => [-.55, .55].forEach(q => S.lane(0, -5, sin(q) * 30, -5 - cos(q) * 26, 6, .8, '#ff7a1a')));
          S.every(1.2, 3.5, .06, i => { const d = S.k(1.2, -.55, 3.5, .55), j = S.rnd(-.07, .07), p = V(sin(d) * 6, 4.6, -cos(d) * 6); if (i % 2 === 0) S.shoot('Fireball', p, V(sin(d + j) * 33, 1.4, -cos(d + j) * 33), .75, { scale: 2.4, hit: q => S.burst(q.x, 1, q.z, 5, LAVA, 7, 6, .8, .5) }); S.burst(p.x + sin(d) * 8, 3, p.z - cos(d) * 8, 3, LAVA, 5, 4, 1.2, .45); S.shake(.18); });
          const m = S.k(1.3, -.15, 3.6, 1.05); S.me({ x: sin(m) * 21, z: -cos(m) * 21 });
        }
      },
      {
        name: 'Hammer Quake', tip: 'Rears up and drops its hammer arm. A ring of embers races out: jump it.', len: 3.7, run(S, t) {
          const u = S.k(.2, 0, 1.1, 1, 1.5, 1, 1.68, -.55, 2.5, -.55, 3.4, 0); S.p('ArmL', { rx: u * 1.7, ry: Math.min(0, u) * .3 }); S.p('Body', { rx: u * .2, y: Math.max(0, u) * 1.4 }); S.p('LegFL', { rx: Math.max(0, u) * .5 }); S.p('LegFR', { rx: Math.max(0, u) * .5 }); S.p('Head', { rx: u * .15 }); S.p('Jaw', { rx: -Math.max(0, u) * .5 });
          S.at(.6, () => S.mark(-7, -11, 6, 1.07)); S.at(1.67, () => { S.shake(1.8); S.burst(-7, .6, -11, 70, [...LAVA, '#45414a'], 18, 16, 1.3, 1.1); S.ring(-7, -11, 34, 1.4, '#ff7a1a', 2.6, 4); }); S.hop(2.02, 6.5, .75);
          for (let i = 0; i < 6; i++) S.at(1.9 + i * .1, () => { const a = -.9 + i * .36; S.burst(-7 + sin(a) * 13, .4, -11 - cos(a) * 13, 14, LAVA, 5, 16, 1.1); }); S.me({ x: S.k(.8, -6, 1.5, 3), z: S.k(.8, -14, 1.5, -21) });
        }
      }]
  },
  {
    id: 'Skysunder', name: 'Skysunder', floor: 'Cloud', sky: '#5b74a8', light: 1.25, sun: 1.45, about: 'A storm ray you chase with grapples and wings.', cam: { d: 72, at: [0, 6.5, -11], pitch: .24 },
    idle(S, t) { const f = S.flap ?? 1; S.p('root', { y: 6 + sin(t * 1.6) * .8 }); for (const [n, s] of LR) { S.p('Wing' + n, { rz: s * (.12 + sin(t * 2.6) * .22 * f) }); S.p('Tip' + n, { rz: s * (.1 + sin(t * 2.6 - .8) * .32 * f) }); } for (let i = 1; i < 5; i++) S.p('Tail' + i, { ry: sin(t * 2 - i * .6) * .13, rx: cos(t * 1.7 - i * .5) * .05 }); },
    attacks: [
      {
        name: 'Thunder Swoop', tip: 'Climbs, folds its wings and dives straight through the arena. Roll sideways.', len: 4.5, run(S, t) {
          S.p('root', { z: S.k(.2, 0, 1.3, 12, 1.7, 10, 2.6, -44, 2.61, 44, 4.2, 0), y: S.k(.2, 0, 1.3, 11, 1.7, 11, 2.05, -5.2, 2.3, -4, 2.6, 9, 4.2, 0), rx: S.k(1.2, .3, 1.75, -.55, 2.1, 0, 2.5, .5, 3, 0) * (t < .2 ? 0 : 1) }); const f = S.k(1.3, 0, 1.7, 1, 2.3, 1, 2.8, 0); for (const [n, s] of LR) { S.p('Wing' + n, { rz: s * f * .35, ry: s * f * -.5 }); S.p('Tip' + n, { ry: s * f * -.4 }); }
          S.at(1, () => S.lane(0, 4, 0, -36, 13, 1, '#ffd02e')); S.every(1.75, 2.5, .04, () => { const p = S.boss.root.position; S.burst(p.x + S.rnd(-8, 8), Math.max(.4, p.y + 5), p.z + 3, 4, ICE, 4, 4, 1, .6); }); S.at(2.05, () => { S.shake(1.5); S.burst(0, .5, -14, 60, ['#fff', '#dfe8f2', '#8fe6ff'], 19, 12, 1.3); }); S.me({ x: S.k(1.4, 0, 1.95, 13), z: -20 });
        }
      },
      {
        name: 'Lightning Storm', tip: 'Spreads its wings and calls bolts down. Each one flashes on the ground first.', len: 4.8, run(S, t) {
          const u = S.k(.2, 0, .9, 1, 3.8, 1, 4.6, 0); S.p('root', { y: u * 5, rx: u * .45 }); for (const [n, s] of LR) S.p('Wing' + n, { rz: s * u * .3 + sin(t * 30) * .02 * u }); S.every(.5, 3.6, .06, () => S.gather(S.wp('Body', 0, 1, 0), '#8fe6ff', 9));
          [[0, -21], [-8, -18], [7, -26], [12, -15], [-13, -26], [3, -14], [-4, -30], [9, -20], [-7, -23]].forEach(([x, z], i) => { const a = 1 + i * .29; S.at(a, () => S.mark(x, z, 3, .85, '#ffd02e')); S.at(a + .85, () => { S.shake(.7); S.prop('LightningStrike', .28, (o, q, g) => { o.position.set(x, .2, z); o.scale.set(3, 3.4, 3); o.rotation.y = .6 + (Math.floor(g * 20) % 2) * 2.2; }); S.burst(x, .5, z, 24, ICE, 13, 13, .9, .7); }); });
          S.me({ x: S.k(1.2, 0, 1.7, 5, 3.2, 5, 3.6, 0), z: S.k(1.2, -21, 1.7, -20, 3.2, -20, 3.6, -26) });
        }
      },
      {
        name: 'Tail Spark', tip: 'Flicks its tail overhead and rains storm bolts in a line. Keep strafing.', len: 4.4, run(S, t) {
          const u = S.k(.2, 0, .8, 1, 3.4, 1, 4.1, 0), w = u * sin((t - .8) * 7.4); for (let i = 1; i < 5; i++) S.p('Tail' + i, { rx: u * .62, ry: w * .16 }); S.p('Body', { rx: -u * .2 }); S.every(.4, .95, .05, () => S.gather(S.wp('Tail4', 0, 0, 2), '#8fe6ff', 4));
          S.every(1, 3.3, .17, i => { const p = S.wp('Tail4', 0, 0, 2), x = sin(i * .55) * 13; S.shoot('StormBolt', p, V(x, .6, -21 - (i % 3) * 3), .7, { scale: 2, trail: '#8fe6ff', hit: q => S.burst(q.x, .5, q.z, 9, ICE, 8, 7, .7, .5) }); }); S.at(.5, () => S.lane(-15, -23, 15, -23, 8, .6, '#ffd02e'));
          const m = 13 * sin(((t - 1) / .17) * .55 - 1.5); S.me({ x: t < 1 ? S.k(.4, 0, 1, -12.9) : S.k(3.2, m, 3.6, 0), z: -22 });
        }
      }]
  },
  {
    id: 'GlassChoir', name: 'The Glass Choir', floor: 'RadiantStoneTile', sky: '#f3b9c6', about: 'Three singing masks that throw your own shots back at you.', cam: { d: 54, at: [0, 6, -9] },
    idle(S, t) { S.p('Halo', { y: 1 + sin(t * 1.5) * .3 }); ['Low', 'Mid', 'High'].forEach((n, i) => { S.p('Mask' + n, { y: sin(t * 2 + i * 2) * .3, rz: sin(t * 1.6 + i) * .06 }); S.p('Hand' + n, { y: sin(t * 2.4 + i) * .2 }); }); },
    attacks: [
      {
        name: 'Three-Part Song', tip: 'Each mask sings in turn and sends notes on its own beat.', len: 5.1, run(S, t) {
          ['High', 'Mid', 'Low'].forEach((n, i) => { for (const r of [0, 1]) { const a = .7 + i * .6 + r * 1.9, u = S.k(a - .35, 0, a, 1, a + .35, 1, a + .6, 0); S.p('Mask' + n, { z: -u * 2, rx: u * .25, s: 1 + u * .22, rz: u * sin(t * 26) * .05 }); S.p('Hand' + n, { rx: u * .5, y: u * .8 }); S.every(a, a + .3, .15, q => { const p = S.wp('Mask' + n, 0, -.5, -2); S.burst(p.x, p.y, p.z, 5, ['#ffc3dd', '#bfeef5'], 4, 3, .6, .5); for (let k = -1; k <= 1; k++) { const b = k * .3 + (q - 1) * .1; S.shoot('SungNote', p, V(p.x * .5 + sin(b) * 30, 2.2, p.z - 30), 1.25, { scale: 2.3, face: false, trail: '#ffc3dd' }); } }); } });
          S.me({ x: S.k(.7, 0, 1.2, 4, 2.15, 4, 2.45, 2.5, 2.95, 2.5, 3.25, 4, 4.05, 4, 4.35, 2.5), z: -22 });
        }
      },
      {
        name: 'Halo Spears', tip: 'The halo spins, spears line up, then fly one by one along the lanes.', len: 4.6, run(S, t) {
          S.p('Halo', { rz: S.k(.2, 0, 3.6, 0) }); const g = S.k(.2, 0, .9, 1, 3.6, 1, 4.3, 0);['Low', 'Mid', 'High'].forEach((n, i) => { const a = i * 2.094 + S.k(.3, 0, 3.8, 2 * PI), b = i * 2.094; void a; void b; S.p('Mask' + n, { ry: S.k(.3, 0, 3.8, 2 * PI), z: g * .8 }); });
          for (let i = 0; i < 9; i++) { const a = .6 + i * .1, go = 1.9 + i * .22, q = PI * (.08 + .84 * i / 8), h = V(cos(q) * 10.5, 4 + sin(q) * 10, -1), x = -14 + ((i * 4) % 9) * 3.5; S.at(a, () => S.prop('GlassSpear', go - a, (o, u, s) => { o.position.copy(h); o.lookAt(x, .6, -24); o.children[0].rotation.y = PI; o.children[0].rotation.z = s * 5; o.scale.setScalar(2.2 * Math.min(1, s * 5)); })); S.at(go - .6, () => S.lane(h.x, -4, x, -27, 2.4, .85, '#ff5f9a')); S.at(go, () => S.shoot('GlassSpear', h, V(x, .8, -24), .33, { scale: 2.2, hit: () => { S.shake(.6); S.burst(x, .8, -24, 18, ['#bfeef5', '#fff', '#ffc3dd'], 12, 10, .8); } })); }
          S.me({ x: S.k(1.6, 0, 2, 1.8, 2.7, 1.8, 3, -1.8, 3.5, -1.8), z: -22 });
        }
      },
      {
        name: 'Mirror Verse', tip: 'The masks turn to mirrors. Arrows bounce straight back, so hold your fire.', len: 4.6, run(S, t) {
          const u = S.k(.2, 0, .8, 1, 3.7, 1, 4.4, 0);['Low', 'Mid', 'High'].forEach((n, i) => { S.p('Mask' + n, { ry: S.k(.2 + i * .1, 0, .9 + i * .1, 2 * PI), x: (i - 1) * -u * 1.2 * (i === 1 ? 0 : 1), z: -u * 2, s: 1 + u * .18 }); S.p('Hand' + n, { y: u * 1.6, z: -u * 1 }); }); S.every(.6, 3.6, .09, i => S.gather(S.wp('Mask' + ['Low', 'Mid', 'High'][i % 3], 0, 0, -1), '#fff', 3.4));
          const M = ['Mid', 'Low', 'High', 'Mid', 'Low'], X = [0, 3, -3, 1, 4]; for (let i = 0; i < 5; i++) S.at(1.1 + i * .5, () => { const a = V(S.me_.x, 3.2, -19.5), b = S.wp('Mask' + M[i], 0, 0, -2.2); S.shoot('WoodenArrow', a, b, .32, { safe: true, scale: 1.8, hit: () => { S.shake(.35); S.burst(b.x, b.y, b.z, 12, ['#fff', '#bfeef5', '#ffc3dd'], 9, 5, .7, .5); S.shoot('WoodenArrow', b, V(X[i] - 1, .6, -23), .55, { scale: 1.8, trail: '#ff5f9a', hit: q => S.burst(q.x, .5, q.z, 6, '#ff5f9a', 6, 5, .6, .5) }); } }); });
          S.me({ aim: true, x: S.k(1.5, 0, 1.85, 4, 2.1, 3, 2.4, -2, 2.6, -2, 2.9, 3, 3.1, 1, 3.5, -4), z: -22 });
        }
      }]
  },
  {
    id: 'DrownedIdol', name: 'The Drowned Idol', floor: 'SunkenTempleBrick', sky: '#4f9c9a', about: 'A four-armed temple statue that floods the arena.', cam: { d: 58, at: [0, 6, -8] },
    idle(S, t) { S.p('Torso', { y: sin(t * 1.4) * .12 }); S.p('Head', { ry: sin(t * .9) * .12 }); for (const [n, s] of LR) { S.p('Arm1' + n, { rx: sin(t * 1.5 + s) * .05 }); S.p('Arm2' + n, { rx: sin(t * 1.8 - s) * .07 }); } },
    attacks: [
      {
        name: 'Idol Gaze', tip: 'Its eyes charge, then sweep a beam along the floor. Jump as it passes.', len: 4.2, run(S, t) {
          const sw = S.k(1.3, .62, 3.2, -.62, 3.9, 0) * S.k(.3, 0, 1, 1), u = S.k(.2, 0, 1, 1, 3.3, 1, 4, 0); S.p('Head', { ry: -sw * .9, rx: -u * .22 }); S.p('Torso', { ry: -sw * .25 }); for (const [n, s] of LR) { S.p('Arm1' + n, { rz: s * u * .25 }); S.p('Arm2' + n, { rz: s * u * .3 }); }
          S.every(.4, 1.2, .04, () => S.gather(S.wp('Head', 0, 2, -2), '#7dffc4', 5)); S.at(.4, () => S.lane(-19, -20, 19, -20, 3, .9, '#2fd6a0')); const hit = () => { const a = S.k(1.3, .62, 3.2, -.62); return V(sin(a) * 30, .3, -20 + Math.abs(a) * 3); };
          S.at(1.3, () => S.beam(1.9, '#7dffc4', q => [S.wp('Head', 0, 2, -2.4), hit(), 1.7 * Math.min(1, q * 12, (1 - q) * 12)])); S.every(1.32, 3.18, .04, () => { const p = hit(); S.burst(p.x, .4, p.z, 5, ['#7dffc4', '#fff', '#3f8a78'], 7, 9, .9, .6); S.shake(.2); }); S.me({ x: 0, z: -20 }); S.hop(1.88, 7.5, .8);
        }
      },
      {
        name: 'Tidal Wall', tip: 'Tips its bowl and a wave rolls over the floor. Find the gap.', len: 4.3, run(S, t) {
          const u = S.k(.2, 0, .9, 1, 1.3, 1, 1.7, -.3, 2.6, 0); S.p('Arm1L', { rx: u * .5, rz: -Math.max(0, u) * .2 }); S.p('Torso', { rx: u * .12, y: Math.max(0, u) * .4 }); S.p('Head', { rx: u * .2 }); S.at(.8, () => { [-15, -10, -5, 5, 10, 15].forEach(x => S.lane(x, -8, x, -36, 4.8, .9, '#3d9bff')); });
          S.every(1.3, 1.8, .05, () => { const p = S.wp('Arm1L', -3, 4, -3); S.burst(p.x, p.y, p.z, 5, WATER, 6, 3, .9); });[-15, -10, -5, 5, 10, 15].forEach((x, i) => S.at(1.7, () => S.prop('TidalWall', 2.3, (o, q, a) => { o.position.set(x, .2 - 5 * Math.max(0, 1 - a * 4, (q - .88) * 8), -7 - q * 31); o.scale.set(1.02, 1.7 + .15 * sin(a * 9 + i), 1.6); })));
          S.every(1.75, 3.8, .06, () => { const z = -9 - (S.t - 1.7) / 2.3 * 31, x = S.rnd(-17, 17); if (Math.abs(x) > 3) S.burst(x, 4.5, z, 3, WATER, 4, 5, .8, .6); }); S.at(1.7, () => S.shake(.9)); S.me({ x: S.k(1.2, 9, 2.1, 0), z: -22 });
        }
      },
      {
        name: 'Trident Quake', tip: 'Drives its trident down and water spouts burst up under your feet.', len: 4.9, run(S, t) {
          for (const a of [.2, 2]) { const u = S.k(a, 0, a + .6, 1, a + .8, 1, a + .94, -.3, a + 1.3, -.3, a + 1.7, 0); S.p('Arm1R', { rx: u * .35, y: u * 2.4 }); S.p('Torso', { y: u * .5, rx: u * .1 }); S.p('Arm2L', { rx: u * .3 }); S.p('Arm2R', { rx: u * .3 }); S.at(a + .94, () => { S.shake(1.2); S.burst(6, .5, -7, 30, ['#3f8a78', '#e0b050', '#fff'], 13, 11, 1); S.ring(6, -7, 9, .4, '#7dffc4', 1.2, 2); }); }
          [[1.14, [[0, -21], [-8, -17], [8, -24], [-11, -27]]], [2.94, [[4, -18], [-4, -24], [12, -19], [2, -29], [-13, -20]]]].forEach(([a, L]) => L.forEach(([x, z], i) => { const b = a + i * .08; S.at(b, () => S.mark(x, z, 3.2, .75, '#3d9bff')); S.at(b + .75, () => { S.shake(.7); S.burst(x, .5, z, 40, WATER, 5, 26, 1.3, 1.2); S.prop('TideOrb', .8, (o, q) => { o.position.set(x, 13 * sin(q * PI), z); o.scale.setScalar(2.4); o.rotation.y = q * 8; }); }); }));
          S.me({ x: S.k(1.3, 0, 1.7, 3.8, 3, 4, 3.5, 7), z: S.k(1.3, -21, 1.7, -19, 3, -18, 3.5, -24) });
        }
      }]
  },
  {
    id: 'HollowCartographer', name: 'The Hollow Cartographer', floor: 'MarbleTile', sky: '#6b5a8c', light: 1.2, sun: 1.4, about: 'The final boss. It erases pieces of the arena as you fight.', cam: { d: 62, at: [0, 7, -8] },
    idle(S, t) { S.p('Torso', { y: .8 + sin(t * 1.5) * .35 }); S.p('Cape', { rx: sin(t * 1.8) * .06 }); S.p('Head', { ry: sin(t * .8) * .12, rz: sin(t * 1.2) * .05 }); S.p('ArmL', { rx: sin(t * 1.6) * .06 }); S.p('ArmR', { rx: -sin(t * 1.6) * .06 }); S.p('Quill', { rz: sin(t * 2) * .06 }); for (let i = 1; i < 7; i++) S.p('Tendril' + i, { rx: sin(t * 2.4 + i) * .18, rz: cos(t * 2 + i * 1.4) * .18 }); },
    attacks: [
      {
        name: 'Ink Comets', tip: 'Flicks its quill and throws comets that curve in from both sides.', len: 4.5, run(S, t) {
          [.4, 1.5, 2.6].forEach((a, v) => {
            const u = S.k(a, 0, a + .4, 1, a + .6, -.5, a + 1, 0); S.p('ArmR', { rx: u * .8, ry: -u * .5 }); S.p('Quill', { rx: u * .4 }); S.p('Torso', { ry: -u * .15 }); S.at(a, () => [-9, 0, 9].forEach(x => S.mark(x + (v - 1) * 3, -22, 3.4, 1.45, '#b05cff')));
            S.at(a + .52, () => [-9, 0, 9].forEach((x, i) => { const p = S.wp('Quill', 0, 5, 0), q = V(x + (v - 1) * 3, .8, -22), side = (i - 1) * 16; S.prop('InkComet', .95, (o, w) => { const f = k => V(p.x + (q.x - p.x) * k + side * 4 * k * (1 - k) * .5, p.y + (q.y - p.y) * k + 14 * k * (1 - k), p.z + (q.z - p.z) * k), c = f(w); o.position.copy(c); o.lookAt(f(Math.min(1.02, w + .03))); o.children[0].rotation.y = PI; o.scale.setScalar(1.7); if (w > 0) S.burst(c.x, c.y, c.z, 2, ['#3a2c55', '#b05cff'], 2, 1, .9, .6); }, () => { S.shake(.6); S.burst(q.x, .6, q.z, 24, ['#3a2c55', '#d59bff', '#241a38'], 12, 10, 1); }); }));
          });
          S.me({ x: S.k(1.2, -3, 1.7, 1.6, 2.3, 1.6, 2.8, 4.5, 3.4, 4.5, 3.9, -2), z: S.k(1.2, -22, 1.7, -23, 3.4, -22) });
        }
      },
      {
        name: 'Erase the Map', tip: 'Strikes a line across its scroll and those floor tiles vanish. Get off them.', len: 6.1, run(S, t) {
          const u = S.k(.2, 0, .8, 1, 3.9, 1, 4.6, 0); S.p('ArmL', { rx: u * .35, ry: -u * .35 }); S.p('ArmR', { rx: u * .5, ry: u * (.55 + .4 * sin(t * 5)) }); S.p('Quill', { rz: u * .5 }); S.p('Head', { ry: u * .3, rx: -u * .15 }); S.p('Scroll', { s: 1 + u * .3 });
          const A = []; for (let i = -4; i <= 4; i++) A.push([i, -5], [i, -6]); const B = []; for (let j = -9; j <= -3; j++) B.push([-2, j], [2, j], [3, j]); const warn = L => L.forEach(([i, j]) => { const m = S.flat(S.mats.bar, '#b05cff', .5); m.position.set(i * 4, .08, j * 4); m.scale.setScalar(3.7); const g = new THREE.Group(); g.add(m); S.scene.add(g); S.live.push({ o: g, dur: .95, age: 0, fn: (o, q) => { m.material.opacity = .35 + .35 * sin(q * 22); } }); });
          S.at(.9, () => warn(A)); S.at(1.85, () => { S.shake(.9); S.erase(A, 1.5); A.forEach(([i, j]) => S.burst(i * 4, 0, j * 4, 5, ['#d59bff', '#fff', '#3a2c55'], 5, 11, .8)); }); S.at(2.9, () => warn(B)); S.at(3.85, () => { S.shake(.9); S.erase(B, 1.3); B.forEach(([i, j]) => S.burst(i * 4, 0, j * 4, 5, ['#d59bff', '#fff', '#3a2c55'], 5, 11, .8)); });
          S.me({ x: S.k(3, 7.5, 3.6, 1), z: S.k(1.1, -22, 1.7, -29, 3, -29, 3.6, -30) });
        }
      },
      {
        name: 'Compass Rose', tip: 'Drops a spinning compass that sweeps four beams. Jump every spoke.', len: 5.3, run(S, t) {
          const u = S.k(.2, 0, .9, 1, 4.3, 1, 5, 0); S.p('ArmL', { rx: u * 1, rz: -u * .25 }); S.p('ArmR', { rx: u * 1, rz: u * .25 }); S.p('Torso', { y: u * 3, rx: u * .08 }); S.p('Head', { rx: u * .15 }); S.p('Cape', { rx: u * .35 }); const C = V(0, 1.1, -15), ang = () => S.k(1.3, 0, 4.2, 3.7);
          S.at(.4, () => S.mark(0, -15, 4.5, .9, '#ff5fb0')); S.at(.8, () => S.prop('CompassRay', 3.7, (o, q, a) => { o.position.set(0, 1 + 16 * Math.max(0, 1 - a * 2) ** 2, -15); o.rotation.y = -ang(); o.scale.setScalar(3 * Math.min(1, (1 - q) * 9)); })); S.at(1.3, () => { S.shake(1); S.ring(0, -15, 8, .4, '#d59bff', 1.4, 2); for (let i = 0; i < 4; i++) S.beam(2.9, i % 2 ? '#ff5fb0' : '#b05cff', q => { const a = ang() + i * PI / 2 + .5, r = 23 * Math.min(1, q * 7, (1 - q) * 9); return [C, V(C.x + cos(a) * r, C.y, C.z + sin(a) * r), 1.5]; }); });
          S.every(1.4, 4.1, .07, i => { const a = ang() + (i % 4) * PI / 2 + .5, r = S.rnd(5, 22); S.burst(cos(a) * r, 1, -15 + sin(a) * r, 2, ['#ffb0dc', '#d59bff'], 3, 5, .7, .5); });
          S.me({ x: 0, z: -23.5 }); for (let i = 0; i < 4; i++) { const want = 3 * PI / 2 - .5 - i * PI / 2; if (want > 0 && want < 3.7) { let lo = 0, hi = 1; for (let k = 0; k < 24; k++) { const m = (lo + hi) / 2; m * m * (3 - 2 * m) < want / 3.7 ? lo = m : hi = m; } S.hop(1.3 + lo * 2.9 - .36, 6.5, .72); } }
        }
      }]
  }];
function legs(S, amt, sp) { for (const [n, s] of LR) for (let i = 1; i < 4; i++) S.p('Leg' + n + i, { ry: sin(S.t * sp + i * 2 + (s > 0 ? PI : 0)) * .3 * amt, rz: Math.max(0, cos(S.t * sp + i * 2 + (s > 0 ? PI : 0))) * .2 * amt * s }); }
