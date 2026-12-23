// The Bank Walk (M04): the staked bank downstream of the docks, Tamsin's cord,
// the measuring marks, the old repair face, the wrack tree, the driftroot jam
// in the scour pool, the leaner, the holder, the old tree and the two
// households. Quest flags swap the persistent props in present(flags).
import * as T from 'three';
import {col} from '../../kit/mesher.js';
import {mesher} from '../../kit/glass.js';
import {building} from '../../kit/masonry.js';
import {stake, cord, chalkCross, wheelbarrow, hurdle, boat, basket, bucket, firewood, sack, barrel, waterButt, markerPost, markingStone, ragStake} from '../../kit/props.js';
import {emit} from '../../core/audio.js';
import {riverTree, roots, stump, crown} from '../../kit/trees.js';
import {contactFoam} from '../../kit/water.js';
import {plantKit} from '../../core/verge.js';

const {sin, cos, PI, abs, max, min, hypot, atan2, floor} = Math, sides = [-1, 1];

// A drift trunk without the kit log's side spikes: bark taper, a sawn or broken
// end, and optionally a root plate (a flat torn disc of root and earth with
// short stubs in its plane) at the butt.
function driftLog(k, a, b, r0, {tone = 0x9d937f, cut = 0xc9bfa9, plate = true, cutBoth = false} = {}) {
 k.span('bark', a, b, r0, r0 * .78, col(tone), 10, false);
 const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = hypot(dx, dy, dz), d = [dx / L, dy / L, dz / L];
 let e1 = [d[2], 0, -d[0]]; const l1 = hypot(...e1) || 1; e1 = e1.map(x => x / l1);
 const e2 = [d[1] * e1[2] - d[2] * e1[1], d[2] * e1[0] - d[0] * e1[2], d[0] * e1[1] - d[1] * e1[0]];
 const P = (c, r, t) => [c[0] + (e1[0] * cos(t) + e2[0] * sin(t)) * r, c[1] + (e1[1] * cos(t) + e2[1] * sin(t)) * r, c[2] + (e1[2] * cos(t) + e2[2] * sin(t)) * r];
 const disc = (c, r, tone2, rim, flip) => {for (let i = 0; i < 12; i++) {const t0 = i / 12 * PI * 2, t1 = (i + 1) / 12 * PI * 2, A = P(c, r, t0), B = P(c, r, t1); if (flip) k.tri('plain', c, B, A, col(tone2), col(rim), col(rim)); else k.tri('plain', c, A, B, col(tone2), col(rim), col(rim))}};
 disc(b, r0 * .78, cut, cut, false); disc(b, r0 * .78, cut, cut, true);
 if (cutBoth) {disc(a, r0, cut, cut, false); disc(a, r0, cut, cut, true)}
 if (!plate) return;
 // Root plate: a torn mass of earth clods round the butt with short thick
 // root ends splayed in the plate's plane and curling back, never a disc.
 const c = [a[0] - d[0] * .1, a[1] - d[1] * .1, a[2] - d[2] * .1];
 let h = (Math.round(r0 * 1000) * 2654435761) >>> 0; const rr = () => {h ^= h << 13; h ^= h >>> 17; h ^= h << 5; return (h >>> 0) / 4294967296};
 for (let i = 0; i < 7; i++) {
  const t = i / 7 * PI * 2 + rr() * .6, r = r0 * (.5 + rr() * 1.1), p = P(c, r, t), s = r0 * (.8 + rr() * .7);
  k.box('plain', p[0], p[1], p[2], s * 1.3, s, s * 1.1, col(i % 2 ? 0x4d3f30 : 0x5e4c39, .85 + rr() * .3), {ry: rr() * 3, rx: rr() - .5});
 }
 for (let i = 0; i < 9; i++) {
  const t = i / 9 * PI * 2 + rr() * .5, A = P(c, r0 * .6, t), back = .2 + rr() * .5, B = P([c[0] - d[0] * back, c[1] - d[1] * back, c[2] - d[2] * back], r0 * (1.9 + rr() * 1.1), t + rr() * .4 - .2);
  k.span('bark', A, B, r0 * .2, r0 * .06, col(tone, .7 + rr() * .2), 5, false);
 }
}

export function* bankWalk(env) {
 const {add, Hg, world, W, L, ticks, ctx, s0, townSide} = env;
 const kit = plantKit(ctx.time, ctx.clip, ctx.rng);
 const leafy = {leaf: kit.leaf, bark: kit.bark};
 const line = world.rivers.find(r => r.id === 'greyharrow_branch').line;
 // Point t metres downstream of the bank origin, h metres from the centreline towards the town.
 const at = (t, h) => {
  const p = line.at(s0 + t); let nx = p.dz, nz = -p.dx;
  const probe = world.river(p.x + nx * 9, p.z + nz * 9); if (probe.side !== townSide) {nx = -nx; nz = -nz}
  return L(p.x + nx * h, p.z + nz * h);
 };
 // Local bank frame at t: angle so +X runs downstream and +Z points to the water.
 const ang = t => {const a = at(t - 1, 10), b = at(t + 1, 10); return atan2(-(b[1] - a[1]), b[0] - a[0])};
 const level = world.river(...W(...at(30, 0))).level;
 const Y = (t, h) => {const [u, v] = at(t, h); return Hg(u, v)};
 const place = (k, t, h, fn, dy = 0) => {const [u, v] = at(t, h); k.push(u, Hg(u, v) + dy, v, ang(t)); fn(); k.pop()};
 const groups = {};
 const part = (name, k) => {const g = k.build('Bank Walk / ' + name); add(g); groups[name] = g; return g};

 // ---- Base dressing (always shown) ----------------------------------------
 {
  const k = mesher(1201, leafy);
  // Tamsin's stake: chalk cross, knotted cord tied off and coiled on the turf.
  place(k, 24, 10.6, () => {
   // WS3: a stout pale stake that reads from the gameplay camera, pointed, chalk-crossed.
   markerPost(k, 0, 0, 0, 0, {h: 1.55, r: .075, tone: 0xd8b884, band: false, cap: true, notches: [], sunk: .3});
   chalkCross(k, 0, 1.1, .08, .26);
   k.quad('plain', [0, 1.66, .05], [.8, 1.56, .32], [.74, 1.04, .38], [0, 1.18, .05], col(0xf6f2e8), col(0xe2dccd));
   cord(k, [0, .95, .04], [.7, .02, .6], .2, 4);
   for (let i = 0; i < 4; i++) k.lathe('plain', .9, .02 + i * .018, .7, [[0, .22 - i * .03], [.018, .23 - i * .03], [.02, 0]], 10, col(0xd2c093));
  });
  // A barrow of spring stakes waiting.
  place(k, 26.4, 13.4, () => wheelbarrow(k, 0, 0, 0, 1.9, kk => {for (let i = 0; i < 11; i++) kk.span('oak', [-.22 + (i % 4) * .14, .55 + (i >> 2) * .08, -.45], [-.22 + (i % 4) * .14 + kk.j(.05), .62 + (i >> 2) * .08, .62], .035, .025, col(0xb58e5e), 5)}));
  // Measuring marks: a chalked stone and a peg with a rag at each knot point.
  for (const t of [14, 30, 44]) place(k, t, 10.1, () => {
   // WS3: a chalked marking stone and a rag stake at each knot point.
   markingStone(k, 0, 0, 0, k.r() * 3, {r: .42, h: .22, sunk: .04, groove: false, mark: false, tone: 0xaaa294});
   k.box('plain', 0, .2, 0, .44, .012, .06, col(0xf2efe6), {ry: .78}); k.box('plain', 0, .2, 0, .44, .012, .06, col(0xf2efe6), {ry: -.78});
   ragStake(k, .45, 0, -.1, .2, {h: 1.55, rag: 0xc0462c, tone: 0xd2b07c});
   k.quad('plain', [.45, 1.5, -.1], [1.05, 1.4, .08], [.98, 1.02, .14], [.45, 1.1, -.1], col(0xc0462c), col(0x962f1e));
  });
  // Tamsin's knotted cord laid out along the bank top from mark to mark: one
  // pale line that says "this bank has been measured".
  for (let t = 14; t < 44; t += .8) {
   const [a, b] = at(t, 10.35), [c, d] = at(t + .82, 10.35);
   k.span('plain', [a, Hg(a, b) + .04, b], [c, Hg(c, d) + .04, d], .022, .022, col(0xeadfba), 4, false);
   if (floor(t / .8) % 4 === 0) k.lathe('plain', a, Hg(a, b) + .02, b, [[0, .05], [.03, .055], [.06, 0]], 6, col(0xd6c79a));
  }
  // The bank-top crack, a pace back from the edge.
  for (let t = 11; t < 47; t += .7) {
   const [a, b] = at(t, 11.4 + .35 * sin(t * .8)), [c, d] = at(t + .75, 11.4 + .35 * sin((t + .75) * .8));
   const y0 = Hg(a, b) + .025, y1 = Hg(c, d) + .025, w = .05 + .04 * sin(t * 1.7);
   k.quad('plain', [a - w, y0, b - w], [c - w, y1, d - w], [c + w, y1, d + w], [a + w, y0, b + w], col(0x17110b), col(0x17110b));
  }
  // The old repair face: weathered stakes with a crew cut-mark on each, rotted wattle.
  for (let t = 31; t <= 41.5; t += .85) place(k, t, 8.4, () => {
   // WS3: raised so the weathered stakes stand a forearm proud of the turf, each with its crew cut-mark.
   const h = .95 + k.j(.2);
   k.span('oak', [0, -.9, 0], [k.j(.04), h - .25, .08], .08, .065, col(0x5a4c3e, .8 + k.r() * .2), 6);
   k.lathe('oak', k.j(.02), h - .25, .08, [[0, .066], [.03, .04], [.05, 0]], 6, col(0x4a3e32));
   k.box('plain', 0, h - .5, .15, .1, .03, .03, col(0x221810), {a: .6});
   k.box('plain', 0, h - .46, .15, .1, .03, .03, col(0x221810), {a: -.6});
  }, -.05);
  place(k, 36.2, 8.55, () => hurdle(k, 0, -.3, 0, 9.6, .8, 0, {rot: .55}));
  // Wrack tree: an alder with reed and flood trash in its branches above head height.
  {
   const [u, v] = at(9, 16.5), y = Hg(u, v);
   const tree = riverTree(k, u, y, v, {h: 8.5, r0: .3, hue: 0x6f7f40, lean: .08, dir: ang(9) + PI / 2, boughs: 6});
   for (let i = 0; i < 22; i++) {
    const p = tree.tips[i % tree.tips.length], q = [u + (p[0] - u) * .45 + k.j(.6), y + 2.6 + k.r() * .8, v + (p[2] - v) * .45 + k.j(.6)];
    // WS3: hanks of reed straw draped over the branch, strands hanging (were flat boards).
    const a = k.r() * PI, l = .25 + k.r() * .35, tone = k.r() < .65 ? 0x9a8a5a : 0x5a4c36;
    k.span('plain', [q[0] - cos(a) * l, q[1], q[2] - sin(a) * l], [q[0] + cos(a) * l, q[1] + k.j(.08), q[2] + sin(a) * l], .06, .05, col(tone, .9), 5);
    for (let j = 0; j < 7; j++) {const f = j / 6 * 2 - 1, x0 = q[0] + cos(a) * l * f, z0 = q[2] + sin(a) * l * f, d = .35 + k.r() * .55, w = .025; k.quad('plain', [x0 - w * sin(a), q[1], z0 + w * cos(a)], [x0 + w * sin(a), q[1], z0 - w * cos(a)], [x0 + w * sin(a) + k.j(.08), q[1] - d, z0 - w * cos(a) + k.j(.08)], [x0 - w * sin(a) + k.j(.08), q[1] - d, z0 + w * cos(a) + k.j(.08)], col(tone, 1 + k.j(.15)), col(tone, .75))}
   }
  }
  // Wrack line along the bank top: reed straw, sticks and a lost oar blade.
  for (let i = 0; i < 260; i++) {
   const t = 4 + k.r() * 52, [u, v] = at(t, 12.6 + .8 * sin(t * .5) + k.j(.45)), y = Hg(u, v) + .02, a = k.r() * PI * 2, l = .15 + k.r() * .6;
   k.quad('plain', [u, y, v], [u + cos(a) * l, y + .01, v + sin(a) * l], [u + cos(a) * l, y + .03, v + sin(a) * l + .03], [u, y + .02, v + .03], col(k.r() < .7 ? 0x9a8a5a : 0x4b3d2c, .8 + k.r() * .4));
  }
  // The old tree: hollow, half its crown dead, full of nesting holes; nobody would cut it.
  {
   const [u, v] = at(73, 12.5);
   riverTree(k, u, Hg(u, v), v, {h: 10, r0: .62, hue: 0x6c7a3e, lean: .12, dir: -ang(73) - PI / 2, holes: 6, dead: .55, boughs: 7, rootOpts: {spread: 2.8, face: PI / 2 - ang(73), drop: 1.6}});
  }
  // Upper household: cottage, fence and field above the bank-top path.
  {
   const [u, v] = at(38, 29), b = building({w: 6.2, d: 5, floors: 1, style: 'render', seed: 41, lit: .7, door: -1.2, chimney: 1}, mesher(41 * 131 + 7));
   const g = b.k.build('Bank Walk / upper cottage'); g.position.set(u, Hg(u, v) - .03, v); g.rotation.y = ang(38); add(g);
   env.boxes.push([u, v, 3.1, 2.5, Hg(u, v) + 6, cos(g.rotation.y), sin(g.rotation.y)]);
   for (let t = 27; t < 52; t += 1.9) place(k, t, 16.4, () => hurdle(k, 0, 0, 0, 1.9, .95, 0));
   place(k, 33.5, 25.4, () => {waterButt(k, 0, 0, 0); firewood(k, 2.2, 0, .2, 1.4, .8)});
  }
  // Lower household: a poorer cottage on the low ground behind the holder, drying racks.
  {
   const [u, v] = at(62, 22.5), b = building({w: 5.4, d: 4.4, floors: 1, style: 'render', seed: 43, lit: .5, door: .8, chimney: -1, wash: 0xe3dccb, roofTone: 0x8f7b56}, mesher(43 * 131 + 7));
   const g = b.k.build('Bank Walk / lower cottage'); g.position.set(u, Hg(u, v) - .03, v); g.rotation.y = ang(62); add(g);
   env.boxes.push([u, v, 2.7, 2.2, Hg(u, v) + 5.5, cos(g.rotation.y), sin(g.rotation.y)]);
   // Their wood pile and a hurdle pen (the drying screens read as laundry).
   place(k, 67.5, 14.2, () => {firewood(k, 0, 0, 0, 2.2, 1, .1); hurdle(k, -1.6, 0, 1.4, 1.8, .9, PI / 2)});
   place(k, 64.4, 15.2, () => {barrel(k, 0, 0, 0, .9); basket(k, .7, 0, .3, .28, .3)});
   place(k, 60.2, 17.4, () => {basket(k, 0, 0, 0, .3, .3); bucket(k, .6, 0, .2); sack(k, -.6, 0, .1); sack(k, -.95, 0, -.3, .85, 1.2)});
  }
  part('base', k);
 }
 // Positional sound (WS3): water boiling under the jam, the upper household's chopping block.
 {const [u, v] = at(52, 6.9), [x, z] = W(u, v); emit('greyharrow.jam', {x, z, kind: 'water', r: 22})}
 {const [u, v] = at(35.6, 25.6), [x, z] = W(u, v); emit('greyharrow.upper', {x, z, kind: 'work', r: 18, level: .6})}
 yield;

 // ---- The jam, the key limb, the scour pool -----------------------------------
 {
  const k = mesher(1202, leafy), jt = 52, jamFoam = [];
  const [u, v] = at(jt, 6.9), a = ang(jt);
  k.push(u, level - .1, v, a);
  // The jam: five long drift trunks piled against a snag post, three still
  // carrying their root plates, the upper ones riding on the lower; a mat of
  // trapped wrack in the crotches. No loose sticks: it should read as logs.
  const J = [
   [[-4.4, .3, -2.2], [4.6, .05, 1.7], .62, true, 0xa49a88],
   [[3.9, .45, -2.5], [-2.6, .9, 2.4], .5, true, 0xb3a994],
   [[-4.9, .15, .7], [-.4, .5, -3.0], .44, true, 0x9d937f],
   [[-2.8, .7, 1.1], [3.2, .8, -1.1], .36, false, 0x8e8574],
   [[1.4, .1, 2.6], [5.9, .25, -.3], .32, false, 0xa9a08c]
  ];
  for (const [a0, b0, r0, plate, tone] of J) driftLog(k, a0, b0, r0, {plate, tone, cut: 0xc9bfa9});
  k.span('oak', [-.6, -1.2, -.1], [-.4, 1.3, .05], .2, .17, col(0x3e352b), 7);    // the snag post
  for (let i = 0; i < 7; i++) {const x = -3 + k.r() * 6, z = -1 + (x + 3) / 6 * 2 + k.j(.5), b = k.r() * PI, l = .8 + k.r(); k.span('bark', [x, .35, z], [x + cos(b) * l, .3, z + sin(b) * l], .05, .03, col(0x7d7363), 4, false)}
  for (let i = 0; i < 12; i++) {const x = -2.5 + k.r() * 5, z = -1 + (x + 2.5) / 5 * 2 + k.j(.6), s = .4 + k.r() * .5; k.quad('plain', [x - s, .14, z - s * .4], [x + s, .16, z - s * .3], [x + s * .8, .22, z + s * .5], [x - s * .7, .18, z + s * .4], col(0x6d5e3e, .8 + k.r() * .3), col(0x4d4230))}
  // Foam on the jam's upstream face and round each trunk where it meets the water.
  const yaw = a, ca = cos(a), sa = sin(a), toTown = (x, z) => [u + x * ca + z * sa, v - x * sa + z * ca];
  for (const [a0, b0, r0] of J) {const [mx, mz] = toTown((a0[0] + b0[0]) / 2, (a0[2] + b0[2]) / 2), dx = b0[0] - a0[0], dz = b0[2] - a0[2]; jamFoam.push([mx, mz, hypot(dx, dz) / 2, r0 * .8, yaw + atan2(-dz, dx), level, .9])}
  {const [fx, fz] = toTown(-4.6, -.6); jamFoam.push([fx, fz, .5, 2.6, yaw + .35, level, .7])}
  k.pop();
  const jam = part('jam', k);
  // The key limb: one heavy bough pinning the trunk to the bank; cut variant shows fresh faces.
  const limb = mesher(1203, leafy), limbCut = mesher(1204, leafy);
  for (const [kk, cut] of [[limb, false], [limbCut, true]]) {
   kk.push(u, level - .1, v, a);
   if (!cut) kk.span('bark', [.4, .3, .4], [-2.2, 1.9, -3.8], .3, .2, col(0x9a907e), 8);
   else {driftLog(kk, [.4, .3, .4], [-.4, .75, -.95], .2, {plate: false, tone: 0x9a907e, cut: 0xf0d6a0}); driftLog(kk, [-2.2, 1.6, -3.8], [-.9, 1.0, -1.8], .22, {plate: false, tone: 0x9a907e, cut: 0xf0d6a0})}
   if (cut) for (let i = 0; i < 40; i++) kk.box('plain', -.6 + kk.j(1.4), .55 + kk.r() * .1, -.7 + kk.j(1.2), .06, .01, .05, col(0xe8cf9c));
   kk.pop();
  }
  const limbG = part('limb', limb), limbCutG = part('limbCut', limbCut);
  // Contact foam round the jam (kit/water.js): soft shader foam only where
  // the trunks and the upstream face meet the water.
  const foamG = contactFoam(jamFoam, {width: .55, opacity: .34, time: ctx.time, name: 'Bank Walk / jam foam'});
  add(foamG); groups.foam = foamG;
  // Cleared: the trunks sawn and hauled up the slumped bank, cut ends showing,
  // a sawdust patch and chips where the saw stood, the butt left in the water.
  const cl = mesher(1216, leafy);
  {
   const [bu, bv] = at(52, 7.2); cl.push(bu, level - .1, bv, a);
   driftLog(cl, [-4.4, .1, -2.2], [-1.6, .2, -1.1], .62, {plate: true, tone: 0xa49a88, cut: 0xe8cf9c});
   cl.pop();
   for (const [t, h, len, r0, turn] of [[49.5, 11.5, 2.6, .5, .2], [51.6, 12.6, 2.2, .44, -.1], [53.4, 11.9, 2.4, .36, .4], [50.6, 13.6, 1.8, .3, 1.3]]) {
    const [p, q] = at(t, h), y = Hg(p, q) + r0 * .85, b = -ang(t) + turn;
    driftLog(cl, [p - cos(b) * len / 2, y, q - sin(b) * len / 2], [p + cos(b) * len / 2, y, q + sin(b) * len / 2], r0, {plate: false, tone: 0xa49a88, cut: 0xe8cf9c, cutBoth: true});
   }
   for (const [t, h, r0] of [[54.8, 13.4, .5], [55.6, 12.6, .42]]) {const [p, q] = at(t, h); cl.lathe('oak', p, Hg(p, q), q, [[0, r0], [.42, r0], [.44, 0]], 10, col(0xd9b47c))}
   const [su, sv] = at(52.4, 13); const sy = Hg(su, sv);
   for (let i = 0; i < 9; i++) {const r = .5 + i * .14, n = 9 + i; for (let j = 0; j < n; j++) {const t2 = j / n * PI * 2 + cl.r(), rr = r * (.6 + cl.r() * .5); cl.box('plain', su + cos(t2) * rr, Hg(su + cos(t2) * rr, sv + sin(t2) * rr) + .015, sv + sin(t2) * rr, .16 + cl.r() * .14, .012, .1, col(0xdcc08a, .9 + cl.r() * .15), {ry: cl.r() * 3})}}
   for (let i = 0; i < 30; i++) cl.box('plain', su + cl.j(2.6), sy + .02, sv + cl.j(2.6), .08, .015, .05, col(0xe8cf9c));
  }
  part('jamCleared', cl);
  // Old repair stake and the rotten knotted cord, uncovered when the jam goes.
  const old = mesher(1206, leafy);
  place(old, 48.5, 9.6, () => {
   old.span('oak', [0, -1.2, 0], [.05, .65, .1], .09, .07, col(0x3f3a2f), 6);
   old.box('plain', 0, .42, .18, .1, .03, .03, col(0x1f1812), {a: .6});
   cord(old, [.05, .5, .14], [.5, -.1, .7], .1, 4, 0x6f7a4e);
  }, -.15);
  {const [a1, b1] = at(53, 8.6), [a2, b2] = at(61, 9.4); driftLog(old, [a1, level + .25, b1], [a2, level + .35, b2], .6, {tone: 0xa49a88, cut: 0xe8cf9c, plate: false}); cord(old, [a2, level + .6, b2], [...(([p, q]) => [p, Hg(p, q) + .4, q])(at(61, 12.5))], .3, 3, 0xd9c79a)}
  part('oldCord', old);
  void jam; void limbG; void limbCutG;
 }
 yield;

 // ---- The leaner, standing and fallen ------------------------------------------
 {
  const k = mesher(1207, leafy), [u, v] = at(60, 11.6), y = Hg(u, v), a = ang(60);
  // Leans out over the water (+Z in the bank frame), root plate cracked on the landward side.
  riverTree(k, u, y, v, {h: 9.5, r0: .4, hue: 0x6b7b3c, lean: .78, dir: -a + PI / 2, boughs: 6, rootOpts: {spread: 2.3, face: -a + PI / 2, drop: 1.5, crack: true}});
  part('leaner', k);
  // Tamsin's chalk line on the bank top: the way it will fall.
  const chalk = mesher(1208);
  for (let i = 0; i < 12; i++) {const [cu, cv] = at(60 - .3 * i, 12.6 + i * .7); chalk.box('plain', cu, Hg(cu, cv) + .02, cv, .28, .02, .06, col(0xf1eee4), {ry: a + PI / 2})}
  place(chalk, 60, 20.6, () => stake(chalk, 0, 0, 0, .6, 0, .1, 0xb08a5c));
  part('chalk', chalk);
  // Fallen: trunk along the chalk line onto the bank top, stump with the torn plate.
  const f = mesher(1209, leafy), [u2, v2] = at(59.5, 13.2), [u3, v3] = at(57, 21.5);
  driftLog(f, [u2, Hg(u2, v2) + .35, v2], [u3, Hg(u3, v3) + .25, v3], .38, {tone: 0x5b4b3c, plate: false});
  for (let i = 0; i < 16; i++) {const [cu, cv] = at(56.6 + f.j(2.4), 20 + f.r() * 4.5); crown(f, [cu, Hg(cu, cv) + .5 + f.r() * 1.4, cv], 1.5, 0x6b7b3c, 7, Hg(cu, cv), 3)}
  stump(f, u, y, v, .38);
  roots(f, u, y, v, .55, {spread: 2, face: -a + PI / 2, drop: 1.2, crack: true});
  part('leanerFallen', f);
 }
 yield;

 // ---- The holder, its stump, and the lower landing ------------------------------
 {
  const k = mesher(1210, leafy), [u, v] = at(66.5, 10.4), y = Hg(u, v), a = ang(66.5);
  riverTree(k, u, y, v, {h: 11, r0: .55, hue: 0x5f7a38, lean: .06, dir: -a + PI / 2, boughs: 8, rootOpts: {spread: 3.4, face: -a + PI / 2, drop: 2, n: 12}});
  part('holder', k);
  const s = mesher(1211, leafy);
  stump(s, u, y, v, .55);
  for (let i = 0; i < 60; i++) s.box('plain', u + s.j(1.6), y + .02, v + s.j(1.6), .07, .01, .05, col(0xe6cd98));
  for (let i = 0; i < 6; i++) {const [ru, rv] = at(69 + (i % 3) * .9, 15 + floor(i / 3) * .9); s.lathe('oak', ru, Hg(ru, rv) + (i >= 3 ? 0 : 0), rv, [[0, .42], [.5, .42], [.5, 0]], 9, col(0xd9b47c))}
  roots(s, u, y, v, .75, {spread: 3.2, face: -a + PI / 2, drop: 1.8, n: 10});
  const [lu, lv] = at(67.5, 13.5); driftLog(s, [lu, Hg(lu, lv) + .45, lv], [lu + 4 * cos(-a), Hg(lu, lv) + .4, lv + 4 * sin(-a)], .5, {plate: false});
  part('holderStump', s);
  // The lower household's boat drawn up on the mud below the holder.
  const b = mesher(1212);
  place(b, 62.6, 10.6, () => boat(b, 0, .02, 0, PI / 2 + .3, {len: 3.8, tone: 0x5e4c3c}));
  b.rope('plain', ...(() => {const [p, q] = at(62.6, 12); const [r, s2] = at(65.6, 11.6); return [[p, Hg(p, q) + .4, q], [r, Hg(r, s2) + .9, s2]]})(), .25, .015, col(0xb39966), 6, 3);
  part('lowerBoat', b);
  // Landing stage: piles first, then the plank stage seated beside the holder.
  const p1 = mesher(1213), p2 = mesher(1214);
  place(p1, 63.5, 8.6, () => {for (const x of [-.9, .9]) for (const z of [-1, .6]) p1.span('oak', [x, -1.6, z], [x, .5, z], .1, .09, col(0xa47c52), 6)});
  place(p2, 63.5, 8.6, () => {
   for (let i = 0; i < 8; i++) p2.box('oak', -1.05 + i * .3, .48, -.2, .28, .07, 2.2, col(0xb08758, 1 + p2.j(.1)));
   for (const z of [-1, .6]) p2.box('oak', 0, .38, z, 2.3, .14, .16, col(0x8a6a48));
  });
  part('stage1', p1); part('stage', p2);
  // Re-staked repair face (the households keep the holder and re-stake the bank).
  const re = mesher(1215);
  for (let t = 31.4; t <= 41.5; t += .85) place(re, t, 8.9, () => {re.span('oak', [0, -.6, 0], [0, .85, .05], .07, .06, col(0xc29a66), 6); re.lathe('oak', 0, .85, .05, [[0, .06], [.07, 0]], 6, col(0xd8b07c))}, -.05);
  part('restaked', re);
 }
 yield;

 const show = (name, on) => {if (groups[name]) groups[name].visible = on};
 return {
  present(flags) {
   const swung = flags.has('BW_JAM_SWUNG'), cut = flags.has('BW_jam_cut') || swung;
   show('jam', !swung); show('foam', !swung); show('jamCleared', swung); show('limb', !cut); show('limbCut', cut && !swung); show('oldCord', swung);
   const fallen = flags.has('BW_LEANER_FALLEN');
   show('leaner', !fallen); show('leanerFallen', fallen); show('chalk', flags.has('BW_started') && !fallen);
   const holderCut = flags.has('BW_BANK_CUT');
   show('holder', !holderCut); show('holderStump', holderCut);
   const built = flags.has('BW_LANDING_BUILT');
   show('stage1', !built && (flags.has('BW_stage1_done') || flags.has('BW_wood_given'))); show('stage', built);
   show('restaked', flags.has('BW_BANK_KEPT'));
   show('lowerBoat', true);
  }
 };
}
