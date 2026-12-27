// Source of every creature animation. build_clips.js bakes this into Clips/<Creature>.lua.
// A pose is {Bone: [rx, ry, rz, px, py, pz]}: degrees (applied Y * X * Z) and studs, relative to the rest pose.
// +rx nods forward/down, a leg with +rx swings back, an arm with -rx reaches forward and up. +X is the creature's left.
(() => {
const TAU = Math.PI * 2, LR = [['Left', 1], ['Right', -1]];
const BIG = { OldMosshorn: 2.6, Glowmother: 3, StormcallerRoc: 2.1, ForgeTitan: 2.7, TheUnmaker: 2.8 };
const FLY = ['Bee', 'CloudRay', 'SparkWisp', 'StormHarpy', 'VoidEye', 'StormcallerRoc', 'TheUnmaker'];
const SLIME = ['Slime', 'MagmaSlime'];
const WALK = { Puffsheep: .9, Cluckle: .5, Mudsnout: .7, MossyCow: 1.1, Glowsnail: 1.6, CloudRay: 2.2, EmberFox: .6, Bee: .24, Slime: .9, MagmaSlime: 1.1, ThornSpitter: 2, Mossback: 1.3, CaveCrawler: .6, SporeShroom: .7, CrystalGolem: 1.4, SparkWisp: 1.2, StormHarpy: .8, ThunderRam: .9, AshImp: .6, ObsidianKnight: 1.1, Riftling: .65, VoidEye: 1.8, Mimic: .6, OldMosshorn: 1.4, Glowmother: 1.2, StormcallerRoc: 1.4, ForgeTitan: 2, TheUnmaker: 2.4 };

// ---- gait shared by everything, driven by bone names. amt scales the legs, 0 = standing still
function gait(n, t, B, amt, sway = 1) {
  const p = {}, w = Math.sin(t * TAU), v = Math.cos(t * TAU), K = BIG[n] || 1; let m;
  for (const b of B) {
    if (m = b.match(/^(Front|Back)(Left|Right)Leg(Lower)?$/)) { const g = (m[1] == 'Front') == (m[2] == 'Left') ? 1 : -1; p[b] = m[3] ? [Math.max(0, g * v) * 40 * amt] : [-26 * g * w * amt]; }
    else if (m = b.match(/^(Left|Right)Leg(Lower)?$/)) { const g = m[1] == 'Left' ? 1 : -1; p[b] = m[2] ? [Math.max(0, g * v) * 45 * amt] : [-30 * g * w * amt]; }
    else if (m = b.match(/^(Left|Right)Arm(Lower)?$/)) { const g = m[1] == 'Left' ? 1 : -1; p[b] = m[2] ? [-14 - 10 * g * w * amt] : [28 * g * w * amt, 0, g * (4 + 1.5 * w * sway)]; }
    else if (m = b.match(/^(Left|Right)Leg([1-4])(Lower)?$/)) { const L = m[1] == 'Left', g = L == (m[2] % 2 == 0) ? 1 : -1, u = Math.max(0, g * v) * amt; p[b] = m[3] ? [0, 0, (L ? -1 : 1) * u * 18] : [0, 20 * g * w * amt, (L ? 1 : -1) * u * 20]; }
    else if (m = b.match(/^Tail(\d)?$/)) p[b] = [0, 12 * sway * Math.sin(t * TAU - (m[1] || 0) * .7)];
    else if (m = b.match(/^(Left|Right)Ear$/)) p[b] = [0, 0, (m[1] == 'Left' ? 1 : -1) * 6 * v * sway];
    else if (m = b.match(/^Tentacle([A-F])(\d)$/)) { const a = (m[1].charCodeAt(0) - 65) * TAU / 6 + .52, q = 11 * Math.sin(t * TAU - m[2] * .8 + a); p[b] = [-Math.sin(a) * q, 0, Math.cos(a) * q]; }
    else if (m = b.match(/^Robe(\d)$/)) p[b] = [m[1] > 1 ? 5 * amt : 0, 0, 5 * Math.sin(t * TAU - m[1] * .8)];
    else if (m = b.match(/^(Upper|Lower)(Left|Right)Arm$/)) p[b] = [-8 + 5 * Math.sin(t * TAU + (m[1] == 'Upper' ? 0 : 1.6)), 0, (m[2] == 'Left' ? 1 : -1) * (4 + 4 * w)];
    else if (m = b.match(/^(Left|Right)Stalk(\d)$/)) p[b] = [6 * v, 0, (m[1] == 'Left' ? -1 : 1) * 5 * w];
    else if (m = b.match(/^(Left|Right)Antenna$/)) p[b] = [8 * w];
    else if (m = b.match(/^Leaf(\d)$/)) p[b] = [0, 5 * Math.sin(t * TAU + +m[1])];
  }
  const hub = B.includes('Hips') ? 'Hips' : 'Body';
  p[hub] = [0, 0, 1.6 * w * amt, 0, (amt ? .07 * Math.abs(v) : .035 * (1 + w)) * K, 0];
  p.Torso = [2.5 * amt + 1.2 * w * sway, 5 * w * amt]; p.Head = [2.5 * w * sway, 3 * v * sway]; p.Neck = [1.5 * v * sway];
  return p;
}
// ---- wing beats. span: how far the wings swing, mid: resting angle
function flap(p, B, t, span, mid = 0) {
  for (const b of B) { const m = b.match(/^(Left|Right)(Back)?Wing(\d|Lower|Tip)?$/); if (!m) continue; const g = m[1] == 'Left' ? 1 : -1, d = { Lower: .8, Tip: 1.6 }[m[3]] || (m[3] ? (m[3] - 1) * .8 : 0); p[b] = [0, 0, g * (mid * (m[3] ? .4 : 1) + span * (m[3] ? .65 : 1) * Math.sin(t * TAU - d))]; }
  return p;
}
const FOLD = { StormHarpy: 1, StormcallerRoc: 1 };
function idle(n, t, B) {
  const w = Math.sin(t * TAU), v = Math.cos(t * TAU); let p = gait(n, t, B, 0);
  if (SLIME.includes(n)) p = { Middle: [0, 0, 2 * w, 0, -.06 * (1 + w), 0], Top: [0, 0, 3 * v, 0, -.08 * (1 + w), 0], Sprout: [6 * v, 0, 8 * w], Flame: [4 * v, 0, 6 * w] };
  if (n == 'ThornSpitter') Object.assign(p, { Stem1: [-3 * v, 0, 2 * w], Stem2: [-4 * w, 0, 3 * w], Stem3: [4 * w], Stem4: [3 * v], Head: [3 * w, 7 * v], Jaw: [6 + 4 * w] });
  if (n == 'VoidEye') Object.assign(p, { UpperLid: [t > .8 && t < .95 ? 30 : 0], LowerLid: [t > .8 && t < .95 ? -30 : 0], Pupil: [4 * w, 12 * v] });
  if (n == 'Glowsnail') Object.assign(p, { Neck1: [3 * w], Neck2: [-3 * w] });
  if (n == 'Mimic') Object.assign(p, { Lid: [-6 - 5 * (1 + w)], Tongue1: [-4 * (1 + w)] });
  if (n == 'SparkWisp') Object.assign(p, { LeftArmLower: [0, 0, 12 * w], RightArmLower: [0, 0, -12 * w], Crest: [5 * v] });
  if (n == 'OldMosshorn') Object.assign(p, { NeckBend1: [2 * w], NeckBend2: [2 * v] });
  if (n == 'EmberFox') for (const k of [1, 2, 3, 4]) p['Tail' + k] = [3 * v, 7 * Math.sin(t * TAU - k * .7)];
  if (FLY.includes(n)) hover(n, p, B, t, 0);
  return p;
}
function hover(n, p, B, t, amt) {
  const K = BIG[n] || 1, hub = B.includes('Hips') ? 'Hips' : 'Body', v = Math.cos(t * TAU);
  p[hub] = [amt * ({ Bee: 8, StormHarpy: 24, StormcallerRoc: 6, TheUnmaker: 5, SparkWisp: 10, VoidEye: 6 }[n] || 0), 0, 0, 0, .16 * K * v, 0];
  if (n == 'Bee') flap(p, B, t, 38, 10); if (n == 'CloudRay') flap(p, B, t, amt ? 20 : 10, 3); if (FOLD[n]) flap(p, B, t, amt ? 34 : 26, 4);
  if (FOLD[n]) for (const [s] of LR) { p[s + 'Leg'] = [amt ? 38 : -18]; p[s + 'LegLower'] = [amt ? 18 : 24]; p[s + 'LegEnd'] = [amt ? 20 : 0]; }
  if (n == 'StormHarpy' && amt) p.Head = [-20]; if (n == 'Bee') for (const [s] of LR) for (const k of [1, 2, 3]) p[s + 'Leg' + k] = [14 + 4 * v];
}
function walk(n, t, B) {
  const w = Math.sin(t * TAU), v = Math.cos(t * TAU); let p = gait(n, t, B, 1);
  if (SLIME.includes(n)) { const a = Math.max(0, Math.sin((t - .2) / .6 * Math.PI)) * (t > .2 && t < .8), q = t < .2 ? Math.sin(t / .2 * Math.PI) : t > .8 ? Math.sin((t - .8) / .2 * Math.PI) : 0; return { Root: [0, 0, 0, 0, 1.3 * a, 0], Middle: [-6 * a, 0, 0, 0, .14 * a - .28 * q, 0], Top: [-8 * a, 0, 0, 0, .18 * a - .32 * q, 0], Sprout: [-22 * a + 22 * q], Flame: [-16 * a + 16 * q] }; }
  if (n == 'ThornSpitter') return idle(n, t, B); // rooted
  if (n == 'Glowsnail') Object.assign(p, { Neck1: [7 * w], Neck2: [-9 * w], Foot1: [0, 7 * w], Foot2: [0, 9 * v], Shell: [2 * v, 0, 3 * w] });
  if (n == 'Riftling') Object.assign(p, { Spine1: [6 + 3 * w], Spine2: [5] });
  if (n == 'CaveCrawler' || n == 'Glowmother') p.Abdomen = [-4 + 3 * Math.sin(t * 2 * TAU)];
  if (n == 'Mimic') Object.assign(p, { Lid: [-14 - 12 * Math.abs(v)], Tongue1: [-6], Tongue3: [10 * w], Tongue4: [16] });
  if (n == 'OldMosshorn') Object.assign(p, { NeckBend1: [3 * v], NeckBend2: [-3 * v] });
  if (n == 'ObsidianKnight') Object.assign(p, { LeftArm: [-14 + 5 * w], LeftArmLower: [-22] });
  if (n == 'ForgeTitan') { p.Hips = [0, 0, 3.5 * w, 0, .35 * Math.abs(v), 0]; p.Torso = [4, 8 * w]; }
  if (n == 'SparkWisp') for (const k of [1, 2, 3, 4]) p['Tail' + k] = [8, 0, 11 * Math.sin(t * TAU - k * .8)];
  if (n == 'CloudRay') for (const k of [1, 2, 3]) p['Tail' + k] = [7 * Math.sin(t * TAU - k * .8 - 1)];
  if (FLY.includes(n)) hover(n, p, B, t, 1);
  return p;
}
// ---- one-shot moves: wind (wind-up), hit (contact), end defaults to standing. time is when the hit lands (0..1)
const both = (b, a) => ({ ['Left' + b]: a, ['Right' + b]: a }), mir = (b, a) => ({ ['Left' + b]: a, ['Right' + b]: a.map((x, i) => [1, 2, 3].includes(i) ? -x : x) });
const rear = (a, hub = 'Body') => ({ [hub]: [-a, 0, 0, 0, a * .012, 0], FrontLeftLeg: [-a * 1.3], FrontRightLeg: [-a * 1.7], FrontLeftLegLower: [a * 2], FrontRightLegLower: [a * 2.3], BackLeftLeg: [a], BackRightLeg: [a] });
const slam = { dur: 1.0, at: .5, wind: { Root: [0, 0, 0, 0, 0, 0], Middle: [-8, 0, 0, 0, -.35, 0], Top: [-12, 0, 0, 0, -.45, 0] }, mid: { Root: [0, 0, 0, 0, 2.2, 1], Middle: [0, 0, 0, 0, .2, 0], Top: [0, 0, 0, 0, .25, 0] }, hit: { Root: [0, 0, 0, 0, 0, 2], Middle: [6, 0, 0, 0, -.42, 0], Top: [8, 0, 0, 0, -.55, 0] } };
const MOVES = {
  Puffsheep: { Eat: { dur: 2.4, at: .4, hold: .3, wind: { Head: [30] }, hit: { Head: [58, 0, 0, 0, -.35, .1], Body: [5] } } },
  Cluckle: { Eat: { dur: 1.2, at: .45, hold: .1, wind: { Body: [12], Head: [-10] }, hit: { Body: [38], Head: [34], Tail: [14] } } },
  Mudsnout: { Dig: { dur: 1.4, at: .5, hold: .15, wind: { Head: [28, 14] }, hit: { Head: [34, -16], Body: [7], FrontLeftLeg: [-30], FrontLeftLegLower: [35] } } },
  MossyCow: { Eat: { dur: 2.8, at: .4, hold: .3, wind: { Neck: [26], Head: [16] }, hit: { Neck: [44], Head: [30], Jaw: [12], Body: [3] } } },
  Glowsnail: { Hide: { dur: 2.4, at: .3, hold: .45, wind: { Neck1: [-10] }, hit: { Neck1: [-18, 0, 0, 0, -.12, -.75], Neck2: [36, 0, 0, 0, -.45, -.35], LeftStalk1: [-30, 0, 20], RightStalk1: [-30, 0, -20], LeftStalk2: [-40], RightStalk2: [-40], Shell: [0, 0, 0, 0, -.12, .1] } } },
  CloudRay: { Roll: { dur: 1.6, at: .5, roll: 'Body', wind: {}, hit: { LeftWing1: [0, 0, 25], RightWing1: [0, 0, -25] } } },
  EmberFox: { Flare: { dur: 1.4, at: .45, hold: .2, wind: { Body: [6], Head: [14], Tail1: [-10] }, hit: { Body: [-8], Head: [-24], FrontLeftLeg: [8], FrontRightLeg: [8], BackLeftLeg: [8], BackRightLeg: [8], Tail1: [22], Tail2: [14], Tail3: [10], LeftEar: [0, 0, 18], RightEar: [0, 0, -18] } } },
  Bee: { Pollinate: { dur: 1.4, at: .45, hold: .25, wind: { Body: [14] }, hit: { Body: [34, 0, 0, 0, -.5, .2], Head: [-10] } } },
  Slime: { Attack: slam }, MagmaSlime: { Attack: slam },
  ThornSpitter: { Attack: { dur: 1.0, at: .5, wind: { Stem1: [-10], Stem2: [-16], Stem3: [-18], Stem4: [-14], Head: [-14], Jaw: [4] }, hit: { Stem1: [12], Stem2: [12], Stem3: [18], Stem4: [10], Head: [-22], Jaw: [46] } } },
  Mossback: { Attack: { dur: 1.3, at: .55, wind: rear(16), hit: { Body: [7, 0, 0, 0, -.12, .3], Head: [16], Jaw: [20], FrontLeftLeg: [-10], FrontRightLeg: [-10] } } },
  CaveCrawler: { Attack: { dur: .8, at: .5, wind: { Body: [-12, 0, 0, 0, .1, -.4], ...mir('Leg1', [0, -14, 22]), ...both('Fang', [-24]) }, hit: { Body: [10, 0, 0, 0, -.15, 1], Head: [14], ...both('Fang', [18]), ...mir('Leg1', [0, 12, -6]) } } },
  SporeShroom: { Attack: { dur: 1.2, at: .55, wind: { Body: [0, 0, 0, 0, -.12, 0], Cap: [0, 0, 0, 0, -.3, 0], ...mir('Arm', [0, 0, -20]) }, hit: { Body: [0, 0, 0, 0, .1, 0], Cap: [-8, 0, 0, 0, .35, 0], ...mir('Arm', [-40, 0, 70]) } } },
  CrystalGolem: { Attack: { dur: 1.5, at: .55, hold: .1, wind: { Torso: [-16], ...both('Arm', [-158]), ...both('ArmLower', [-18]) }, hit: { Hips: [6, 0, 0, 0, -.2, .2], Torso: [38], ...both('Arm', [-62]), ...both('ArmLower', [-8]), Head: [-22], ...both('Leg', [-14]), ...both('LegLower', [16]) } } },
  SparkWisp: { Attack: { dur: .9, at: .5, wind: { Body: [-14], LeftArm: [0, 40], RightArm: [0, -40], Crest: [-14] }, hit: { Body: [16, 0, 0, 0, 0, .4], LeftArm: [0, -72], RightArm: [0, 72], Crest: [18] } } },
  StormHarpy: { Attack: { dur: 1.0, at: .5, wind: { Hips: [-22, 0, 0, 0, .7, -.4], LeftWing: [0, 0, 46], RightWing: [0, 0, -46], ...both('Leg', [-30]) }, hit: { Hips: [-26, 0, 0, 0, -.7, .9], LeftWing: [0, 0, -14], RightWing: [0, 0, 14], ...both('Leg', [-72]), ...both('LegLower', [6]), ...both('LegEnd', [-24]), Beak: [24], Head: [22] } } },
  ThunderRam: { Attack: { dur: .9, at: .5, wind: { ...rear(8), Neck: [-14], Head: [-10] }, hit: { Body: [6, 0, 0, 0, 0, .6], Neck: [32], Head: [26], BackLeftLeg: [22], BackRightLeg: [22], FrontLeftLeg: [-14], FrontRightLeg: [-14] } } },
  AshImp: { Attack: { dur: .9, at: .55, wind: { Torso: [-8, -28], RightArm: [-150, 0, -12], RightArmLower: [-46], LeftArm: [-40] }, hit: { Torso: [14, 26], RightArm: [-58], RightArmLower: [-4], LeftArm: [24], Head: [4, -14], Jaw: [10] } } },
  ObsidianKnight: { Attack: { dur: 1.0, at: .55, wind: { Torso: [-6, -26], RightArm: [-150, 0, -16], RightArmLower: [-30], LeftArm: [-20], LeftArmLower: [-26] }, hit: { Hips: [0, 0, 0, 0, -.1, .3], Torso: [18, 30], RightArm: [-46, 0, 20], RightArmLower: [-6], LeftArm: [16], LeftArmLower: [-26], LeftLeg: [-22], LeftLegLower: [14], RightLeg: [20], Head: [-8, -16] } } },
  Riftling: { Attack: { dur: .75, at: .5, wind: { Torso: [-10, -20], RightArm: [-120, 0, -34], RightArmLower: [-30], LeftArm: [-30] }, hit: { Torso: [20, 30], RightArm: [-52, 0, 34], RightArmLower: [-6], LeftArm: [22], Head: [-14, -16], Jaw: [28] } } },
  VoidEye: { Attack: { dur: 1.8, at: .4, hold: .4, wind: { UpperLid: [26], LowerLid: [-24], Body: [-6] }, hit: { UpperLid: [-22], LowerLid: [20], Body: [8, 0, 0, 0, 0, -.25] } } },
  Mimic: { Attack: { dur: .8, at: .55, wind: { Body: [-16, 0, 0, 0, .3, -.3], Lid: [-72], Tongue1: [-20], Tongue3: [20], Tongue4: [26] }, hit: { Body: [14, 0, 0, 0, .1, 1.1], Lid: [0] } } },
  OldMosshorn: {
    Attack: { dur: 1.6, at: .55, wind: { NeckBend1: [26], NeckBend2: [24], Head: [22], Body: [5] }, hit: { NeckBend1: [-22], NeckBend2: [-24], Head: [-18], ...rear(9) } },
    Stomp: { dur: 1.8, at: .6, wind: { ...rear(24), NeckBend1: [-6], Head: [12] }, hit: { Body: [5, 0, 0, 0, -.3, 0], NeckBend1: [18], Head: [12], FrontLeftLeg: [-6], FrontRightLeg: [-6] } } },
  Glowmother: {
    Attack: { dur: 1.4, at: .55, wind: { Body: [-16, 0, 0, 0, 1.6, -1], ...mir('Leg1', [-50, 0, 30]), ...both('Leg1Lower', [-24]), ...both('Fang', [-24]) }, hit: { Body: [9, 0, 0, 0, -.6, 1.6], ...mir('Leg1', [8, 10, -4]), ...both('Fang', [18]), Head: [12] } },
    Web: { dur: 1.5, at: .55, hold: .1, wind: { Body: [6], Abdomen: [10] }, hit: { Body: [12, 0, 0, 0, .5, 0], Abdomen: [-62, 0, 0, 0, .8, .5], Head: [-16] } } },
  StormcallerRoc: {
    Attack: { dur: 1.4, at: .55, wind: { Body: [-26, 0, 0, 0, 2, -1], LeftWing: [0, 0, 58], RightWing: [0, 0, -58], LeftWingLower: [0, 0, 24], RightWingLower: [0, 0, -24], ...both('Leg', [-40]), Beak: [8] }, hit: { Body: [6, 0, 0, 0, -1, 1.5], LeftWing: [0, -34, -34], RightWing: [0, 34, 34], LeftWingLower: [0, -20, -16], RightWingLower: [0, 20, 16], ...both('Leg', [-66]), Beak: [26] } },
    Screech: { dur: 1.8, at: .4, hold: .35, wind: { Neck1: [16], Neck2: [14] }, hit: { Neck1: [-18], Neck2: [-16], Head: [-20], Beak: [30], Crest: [-26], LeftWing: [0, 0, 30], RightWing: [0, 0, -30] } } },
  ForgeTitan: {
    Attack: { dur: 1.9, at: .58, hold: .08, wind: { Torso: [-14, -14], RightArm: [-162], RightArmLower: [-26], LeftArm: [16, 0, 8], Head: [-6] }, hit: { Hips: [5, 0, 0, 0, -.5, .6], Torso: [32, 14], RightArm: [-70], RightArmLower: [-4], LeftArm: [30, 0, 10], Head: [-20, -8], Jaw: [6], ...both('Leg', [-14]), ...both('LegLower', [18]) } },
    Sweep: { dur: 1.6, at: .55, wind: { Torso: [0, 38], LeftArm: [-40, 0, 62], LeftArmLower: [-14] }, hit: { Torso: [12, -44], LeftArm: [-74, 0, 8], LeftArmLower: [-10], LeftFinger1: [-20], LeftFinger2: [-20], LeftFinger3: [-20], Head: [0, 30] } } },
  TheUnmaker: {
    Attack: { dur: 1.6, at: .55, wind: { Body: [-10, 0, 0, 0, 1.2, 0], UpperLeftArm: [-70, 0, 40], UpperRightArm: [-70, 0, -40], LowerLeftArm: [-50, 0, 20], LowerRightArm: [-50, 0, -20], Head: [-14] }, hit: { Body: [18, 0, 0, 0, -.8, 1], UpperLeftArm: [18, 0, -30], UpperRightArm: [18, 0, 30], LowerLeftArm: [-20, 0, -26], LowerRightArm: [-20, 0, 26], Head: [-6], Robe2: [14], Robe3: [16] } },
    Cast: { dur: 2.2, at: .4, hold: .35, wind: { UpperLeftArm: [0, 0, -30], UpperRightArm: [0, 0, 30], Head: [16] }, hit: { UpperLeftArm: [-30, 0, 48], UpperRightArm: [-30, 0, -48], LowerLeftArm: [-30, 0, 40], LowerRightArm: [-30, 0, -40], Head: [-20], Body: [-6, 0, 0, 0, 1.6, 0], Crown: [0, 90, 0, 0, .6, 0] } } },
};
// ---- held or looping states that only some creatures have
const curlLegs = (up, x) => Object.fromEntries(['Front', 'Back'].flatMap(f => LR.map(([s, g]) => [f + s + 'Leg', [0, 0, 0, -g * x, up, f == 'Front' ? -.35 : .35]])));
const STATES = {
  Mossback: { Dormant: { dur: 1, f: () => ({ Body: [0, 0, 0, 0, -.62, 0], Head: [10, 0, 0, 0, .1, -1.25], Jaw: [-3], Tail: [0, 0, 0, 0, 0, .5], ...Object.fromEntries(['FrontLeft', 'FrontRight', 'BackLeft', 'BackRight'].map(k => [k + 'Leg', [0, 0, 0, k.endsWith('Left') ? -.35 : .35, .62, k.startsWith('Front') ? -.2 : .2]])) }) } },
  Mimic: { Closed: { dur: 1, f: () => ({ Body: [0, 0, 0, 0, -.73, 0], Lid: [0], ...curlLegs(.85, .95) }) } },
  ObsidianKnight: { Block: { dur: 1.6, f: t => ({ Hips: [0, 0, 0, 0, -.14, 0], Torso: [8 + Math.sin(t * TAU), -22], LeftArm: [-58, 0, -14], LeftArmLower: [-24], RightArm: [18], RightArmLower: [-34], Head: [4, 18], LeftLeg: [-20], LeftLegLower: [22], RightLeg: [12], RightLegLower: [10] }) } },
  ThunderRam: { Charge: { dur: .45, f: (t, B) => { const p = gait('ThunderRam', t, B, 1.45); return { ...p, Neck: [28], Head: [22], Body: [4 * Math.sin(t * TAU), 0, 0, 0, .18 * Math.abs(Math.cos(t * TAU)), 0] }; } }, Stunned: { dur: 1.4, f: t => ({ Body: [0, 0, 4 * Math.sin(t * TAU), 0, -.12, 0], Neck: [22], Head: [14, 0, 12 * Math.sin(t * TAU + 1)] }) } },
  OldMosshorn: { Charge: { dur: .75, f: (t, B) => ({ ...gait('OldMosshorn', t, B, 1.4), NeckBend1: [30], NeckBend2: [28], Head: [14], Body: [4 * Math.sin(t * TAU), 0, 0, 0, .5 * Math.abs(Math.cos(t * TAU)), 0] }) }, Stunned: { dur: 1.8, f: t => ({ NeckBend1: [32 + 2 * Math.sin(t * TAU)], NeckBend2: [30], Head: [16, 0, 8 * Math.sin(t * TAU)], Body: [2, 0, 2 * Math.sin(t * TAU + 1), 0, -.2, 0] }) } },
  StormcallerRoc: { Stunned: { dur: 2, f: t => ({ Body: [10, 0, 2 * Math.sin(t * TAU), 0, -4.2, 0], ...both('Leg', [-62]), ...both('LegLower', [96]), ...both('LegEnd', [-30]), LeftWing: [0, 12, -20], RightWing: [0, -12, 20], LeftWingLower: [0, 0, -8], RightWingLower: [0, 0, 8], Neck1: [22], Neck2: [18 + 4 * Math.sin(t * TAU)] }) } },
  ForgeTitan: { Stunned: { dur: 2.2, f: t => ({ Hips: [0, 0, 0, 0, -.5, 0], Torso: [26 + 2 * Math.sin(t * TAU)], Head: [18], ...both('Arm', [-26]), ...both('Leg', [-18]), ...both('LegLower', [24]) }) } },
};
const lerp = (a, b, k) => { const o = {}; for (const n of new Set([...Object.keys(a), ...Object.keys(b)])) { const x = a[n] || [], y = b[n] || []; o[n] = [0, 1, 2, 3, 4, 5].map(i => (x[i] || 0) + ((y[i] || 0) - (x[i] || 0)) * k); } return o; };
const add = (a, b, k = 1) => { const o = { ...a }; for (const n in b) o[n] = [0, 1, 2, 3, 4, 5].map(i => ((a[n] || [])[i] || 0) + (b[n][i] || 0) * k); return o; };
const ease = k => k * k * (3 - 2 * k), snap = k => k * k;
function oneShot(n, m, t, B) {
  const rest = FLY.includes(n) || SLIME.includes(n) ? idle(n, (t * Math.max(1, Math.round(m.dur / WALK[n]))) % 1, B) : {}, a = m.at * .62, b = m.at, c = Math.min(.97, m.at + (m.hold || .06)); let q;
  if (m.mid) q = t < .22 ? lerp({}, m.wind, ease(t / .22)) : t < (.22 + b) / 2 ? lerp(m.wind, m.mid, ease((t - .22) / ((b - .22) / 2))) : t < b ? lerp(m.mid, m.hit, snap((t - (.22 + b) / 2) / ((b - .22) / 2))) : t < c ? m.hit : lerp(m.hit, {}, ease((t - c) / (1 - c)));
  else q = t < a ? lerp({}, m.wind, ease(t / a)) : t < b ? lerp(m.wind, m.hit, snap((t - a) / (b - a))) : t < c ? m.hit : lerp(m.hit, {}, ease((t - c) / (1 - c)));
  const amt = Math.min(1, t / .15, (1 - t) / .15), keep = {}; for (const k in rest) keep[k] = q[k] && !/Wing/.test(k) ? [0, 0, 0, 0, 0, 0] : rest[k].map(x => x * (/Wing/.test(k) && q[k] ? 1 - amt : 1));
  const p = add(keep, q); if (m.roll) p[m.roll] = [0, 0, 360 * ease(t), 0, Math.sin(t * Math.PI) * .8, 0]; return p;
}
function hurt(n, t, B) {
  const k = Math.sin(Math.min(1, t / .3) * Math.PI / 2) * (t < .3 ? 1 : ease(1 - (t - .3) / .7)), hub = B.includes('Hips') ? 'Hips' : 'Body';
  if (SLIME.includes(n)) return lerp({}, { Middle: [-10, 0, 0, 0, -.3, 0], Top: [-16, 0, 8, 0, -.35, 0] }, k);
  if (n == 'ThornSpitter') return lerp({}, { Stem1: [-10], Stem2: [-14], Stem3: [-10], Head: [-16, 0, 14], Jaw: [20] }, k);
  const s = BIG[n] ? .45 : 1; return add(FLY.includes(n) ? idle(n, t, B) : {}, lerp({}, { [hub]: [-10 * s, 0, 5 * s, 0, 0, -.25], Torso: [-10 * s, 8 * s], Neck: [-10 * s], Neck1: [-8 * s], Head: [-14 * s, 0, 10 * s], Jaw: [16], Beak: [16], Lid: [-22], UpperLid: [24], LowerLid: [-20], LeftArm: [-16, 0, 14], RightArm: [-16, 0, -14], LeftEar: [0, 0, -14], RightEar: [0, 0, 14] }, k));
}
function death(n, t, B) {
  const k = snap(Math.min(1, t / .62)), b = t > .62 ? Math.sin((t - .62) / .38 * Math.PI) * 5 : 0;
  if (SLIME.includes(n)) { const e = ease(t); return { Middle: [0, 0, 6 * e, 0, -.72 * e, 0], Top: [4 * e, 0, 10 * e, 0, -.78 * e, 0], Sprout: [70 * e], Flame: [0, 0, 0, 0, -.9 * e, 0] }; }
  if (n == 'ThornSpitter') { const e = ease(t); return { Stem1: [14 * e], Stem2: [34 * e], Stem3: [36 * e], Stem4: [30 * e], Head: [22 * e, 0, 12 * e], Jaw: [24 * e], Leaf1: [18 * e], Leaf2: [18 * e] }; }
  const o = { Root: [0, 0, 0] }, g = ease(Math.min(1, t / .6));
  const biped = B.includes('LeftLeg') && n != 'Cluckle', spider = B.includes('LeftLeg4') || n == 'Mimic';
  if (n == 'TheUnmaker') { const e = ease(t); return { Body: [16 * e, 0, 0, 0, 0, 0], Torso: [22 * e], Head: [30 * e], Crown: [30 * e, 0, 20 * e, 0, -.6 * e, 1.6 * e], UpperLeftArm: [24 * e, 0, -36 * e], UpperRightArm: [24 * e, 0, 36 * e], LowerLeftArm: [18 * e, 0, -30 * e], LowerRightArm: [18 * e, 0, 30 * e], Robe1: [-14 * e], Robe2: [-34 * e], Robe3: [-40 * e], Robe4: [-30 * e] }; }
  if (biped) { o.Root = [-88 * k + b]; Object.assign(o, { LeftWing: [0, 0, 6 * g], RightWing: [0, 0, -10 * g], LeftWingLower: [0, 0, 10 * g], RightWingLower: [0, 0, -6 * g], LeftArm: [-20 * g, 0, 42 * g], RightArm: [-20 * g, 0, -42 * g], LeftLeg: [-14 * g], RightLeg: [6 * g], LeftLegLower: [18 * g], Head: [-12 * g] }); }
  else if (spider) { o.Root = [0, 0, 178 * k + b]; for (const [s, q] of LR) for (const i of [1, 2, 3, 4]) { o[s + 'Leg' + i] = [0, 0, q * 26 * g]; o[s + 'Leg' + i + 'Lower'] = [0, 0, -q * 46 * g]; } if (n == 'Mimic') { o.Root = [0, 0, 88 * k + b]; o.Lid = [-60 * g]; } }
  else if (FLY.includes(n)) { o.Root = n == 'VoidEye' || n == 'SparkWisp' ? [70 * k + b] : [16 * k, 0, 24 * k + b * .5]; if (n == 'VoidEye') { o.UpperLid = [40 * g]; o.LowerLid = [-30 * g]; } Object.assign(o, { LeftWing: [0, 0, 24 * g], RightWing: [0, 0, -44 * g], LeftWing1: [0, 0, -20 * g], RightWing1: [0, 0, -14 * g], LeftLeg: [-50 * g], RightLeg: [-40 * g], LeftLegLower: [70 * g], RightLegLower: [60 * g], Head: [22 * g] }); }
  else { o.Root = [0, 0, 88 * k + b]; Object.assign(o, { FrontLeftLeg: [-16 * g], BackLeftLeg: [14 * g], FrontRightLeg: [10 * g], BackRightLeg: [-10 * g], LeftLeg: [-20 * g], RightLeg: [16 * g], Head: [10 * g, 0, -8 * g], Neck: [6 * g], Neck1: [10 * g], NeckBend1: [12 * g] }); if (n == 'Glowsnail') o.Root = [0, 0, 80 * k + b]; }
  return o;
}
window.clipList = n => ({ Idle: { dur: n == 'Bee' ? .24 : n == 'StormHarpy' ? .9 : BIG[n] ? 3 : 2.2, loop: 1, keys: n == 'Bee' ? 6 : 16, f: (t, B) => idle(n, t, B) }, Walk: { dur: WALK[n], loop: 1, keys: n == 'Bee' ? 6 : 16, f: (t, B) => walk(n, t, B) },
  ...Object.fromEntries(Object.entries(MOVES[n] || {}).map(([k, m]) => [k, { dur: m.dur, hit: m.at, keys: 20, f: (t, B) => oneShot(n, m, t, B) }])),
  ...Object.fromEntries(Object.entries(STATES[n] || {}).map(([k, m]) => [k, { dur: m.dur, loop: 1, keys: k == 'Closed' || k == 'Dormant' ? 1 : 12, f: m.f }])),
  Hurt: { dur: .4, keys: 8, f: (t, B) => hurt(n, t, B) }, Death: { dur: BIG[n] ? 2.6 : 1.2, keys: 16, ground: 1, f: (t, B) => death(n, t, B) } });
})();
