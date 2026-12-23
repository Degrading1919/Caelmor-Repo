// The Bank Walk (M04): the staked bank downstream of the docks, Tamsin's cord,
// the measuring marks, the old repair face, the wrack tree, the driftroot jam
// in the scour pool, the leaner, the holder, the old tree and the two
// households. Quest flags swap the persistent props in present(flags).
import * as T from 'three';
import {Mesher, col} from '../../kit/mesher.js';
import {building} from '../../kit/masonry.js';
import {stake, cord, chalkCross, wheelbarrow, hurdle, boat, netRack, basket, bucket, firewood, sack, barrel, waterButt} from '../../kit/props.js';
import {riverTree, roots, log, stump, crown} from '../../kit/trees.js';
import {plantKit} from '../../core/verge.js';

const {sin, cos, PI, abs, max, min, hypot, atan2, floor} = Math, sides = [-1, 1];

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
  const k = new Mesher(1201, leafy);
  // Tamsin's stake: chalk cross, knotted cord tied off and coiled on the turf.
  place(k, 24, 10.6, () => {
   stake(k, 0, 0, 0, 1.7, 0, .05, 0xd8b884);
   chalkCross(k, 0, 1.1, .07, .26);
   k.quad('plain', [0, 1.62, .05], [.55, 1.55, .25], [.5, 1.2, .3], [0, 1.3, .05], col(0xf4f0e6), col(0xe2dccd));
   cord(k, [0, .95, .04], [.7, .02, .6], .2, 4);
   for (let i = 0; i < 4; i++) k.lathe('plain', .9, .02 + i * .018, .7, [[0, .22 - i * .03], [.018, .23 - i * .03], [.02, 0]], 10, col(0xd2c093));
  });
  // A barrow of spring stakes waiting.
  place(k, 26.4, 13.4, () => wheelbarrow(k, 0, 0, 0, 1.9, kk => {for (let i = 0; i < 11; i++) kk.span('oak', [-.22 + (i % 4) * .14, .55 + (i >> 2) * .08, -.45], [-.22 + (i % 4) * .14 + kk.j(.05), .62 + (i >> 2) * .08, .62], .035, .025, col(0xb58e5e), 5)}));
  // Measuring marks: a chalked stone and a peg with a rag at each knot point.
  for (const t of [14, 30, 44]) place(k, t, 10.1, () => {
   k.lathe('ashlar', 0, -.05, 0, [[0, .2], [.12, .18], [.18, .1], [.2, 0]], 7, col(0x9e968a));
   chalkCross(k, 0, .14, .19, .07);
   stake(k, .35, 0, -.1, 1.25, 0, .06, 0xd2b07c);
   k.quad('plain', [.35, 1.2, -.1], [.85, 1.12, .05], [.8, .82, .1], [.35, .9, -.1], col(0xb8412a), col(0x8e2f1e));
  });
  // The bank-top crack, a pace back from the edge.
  for (let t = 11; t < 47; t += .7) {
   const [a, b] = at(t, 11.4 + .35 * sin(t * .8)), [c, d] = at(t + .75, 11.4 + .35 * sin((t + .75) * .8));
   const y0 = Hg(a, b) + .025, y1 = Hg(c, d) + .025, w = .05 + .04 * sin(t * 1.7);
   k.quad('plain', [a - w, y0, b - w], [c - w, y1, d - w], [c + w, y1, d + w], [a + w, y0, b + w], col(0x17110b), col(0x17110b));
  }
  // The old repair face: weathered stakes with a crew cut-mark on each, rotted wattle.
  for (let t = 31; t <= 41.5; t += .85) place(k, t, 8.4, () => {
   const h = .9 + k.j(.2);
   k.span('oak', [0, -.9, 0], [k.j(.04), h - .5, .12], .07, .055, col(0x5a4c3e, .8 + k.r() * .2), 6);
   k.box('plain', 0, h - .8, .17, .08, .025, .03, col(0x2a1f16), {a: .6});
   k.box('plain', 0, h - .76, .17, .08, .025, .03, col(0x2a1f16), {a: -.6});
  }, -.5);
  place(k, 36.2, 8.55, () => hurdle(k, 0, -.6, 0, 9.6, .75, 0, {rot: .55}));
  // Wrack tree: an alder with reed and flood trash in its branches above head height.
  {
   const [u, v] = at(9, 16.5), y = Hg(u, v);
   const tree = riverTree(k, u, y, v, {h: 8.5, r0: .3, hue: 0x6f7f40, lean: .08, dir: ang(9) + PI / 2, boughs: 6});
   for (let i = 0; i < 22; i++) {
    const p = tree.tips[i % tree.tips.length], q = [u + (p[0] - u) * .45 + k.j(.6), y + 2.6 + k.r() * .8, v + (p[2] - v) * .45 + k.j(.6)];
    const a = k.r() * PI, l = .4 + k.r() * .7;
    k.quad('plain', [q[0] - cos(a) * l, q[1], q[2] - sin(a) * l], [q[0] + cos(a) * l, q[1] + k.j(.1), q[2] + sin(a) * l], [q[0] + cos(a) * l, q[1] - .25 - k.r() * .3, q[2] + sin(a) * l], [q[0] - cos(a) * l, q[1] - .3, q[2] - sin(a) * l], col(k.r() < .6 ? 0x8f7e55 : 0x4c4030), col(0x6e6044));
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
   const [u, v] = at(38, 29), b = building({w: 6.2, d: 5, floors: 1, style: 'render', seed: 41, lit: .7, door: -1.2, chimney: 1});
   const g = b.k.build('Bank Walk / upper cottage'); g.position.set(u, Hg(u, v) - .03, v); g.rotation.y = ang(38); add(g);
   env.boxes.push([u, v, 3.1, 2.5, Hg(u, v) + 6, cos(g.rotation.y), sin(g.rotation.y)]);
   for (let t = 27; t < 52; t += 1.9) place(k, t, 16.4, () => hurdle(k, 0, 0, 0, 1.9, .95, 0));
   place(k, 33.5, 25.4, () => {waterButt(k, 0, 0, 0); firewood(k, 2.2, 0, .2, 1.4, .8)});
  }
  // Lower household: a poorer cottage on the low ground behind the holder, drying racks.
  {
   const [u, v] = at(62, 22.5), b = building({w: 5.4, d: 4.4, floors: 1, style: 'render', seed: 43, lit: .5, door: .8, chimney: -1, wash: 0xe3dccb, roofTone: 0x8f7b56});
   const g = b.k.build('Bank Walk / lower cottage'); g.position.set(u, Hg(u, v) - .03, v); g.rotation.y = ang(62); add(g);
   env.boxes.push([u, v, 2.7, 2.2, Hg(u, v) + 5.5, cos(g.rotation.y), sin(g.rotation.y)]);
   place(k, 67.5, 13.6, () => netRack(k, 0, 0, 0, 2.6, .15));
   place(k, 64.6, 14.6, () => netRack(k, 0, 0, 0, 2.2, -.2));
   place(k, 60.2, 17.4, () => {basket(k, 0, 0, 0, .3, .3); bucket(k, .6, 0, .2); sack(k, -.6, 0, .1)});
  }
  part('base', k);
 }
 yield;

 // ---- The jam, the key limb, the scour pool -----------------------------------
 {
  const k = new Mesher(1202, leafy), jt = 52;
  const [u, v] = at(jt, 6.9), a = ang(jt);
  k.push(u, level - .1, v, a);
  // Toppled driftroot trunk wedged diagonally, root ball against the bank.
  log(k, [-4.4, .45, -2.2], [4.6, .1, 1.7], .62, {tone: 0xa49a88, cut: 0xc9bfa9});
  log(k, [-2.6, .3, .9], [2.8, .25, -1.3], .34, {rootPlate: false, tone: 0x8e8574});
  for (let i = 0; i < 30; i++) {
   const x = -3 + k.r() * 6, z = -1.4 + (x + 3) / 6 * 2.4 + k.j(.8), l = .6 + k.r() * 1.6, b = k.r() * PI;
   k.span('bark', [x, .1 + k.r() * .4, z], [x + cos(b) * l, .1 + k.r() * .5, z + sin(b) * l], .04 + k.r() * .06, .02, col(k.r() < .5 ? 0xa89d89 : 0x7d7363), 4, false);
  }
  for (let i = 0; i < 18; i++) {const x = -2.5 + k.r() * 5, z = -1 + (x + 2.5) / 5 * 2 + k.j(.6), s = .5 + k.r() * .6; k.quad('plain', [x - s, .12, z - s * .4], [x + s, .14, z - s * .3], [x + s * .8, .2, z + s * .5], [x - s * .7, .16, z + s * .4], col(0x7d6e4a, .8 + k.r() * .3), col(0x5d5038))}
  k.pop();
  const jam = part('jam', k);
  // The key limb: one heavy bough pinning the trunk to the bank; cut variant shows fresh faces.
  const limb = new Mesher(1203, leafy), limbCut = new Mesher(1204, leafy);
  for (const [kk, cut] of [[limb, false], [limbCut, true]]) {
   kk.push(u, level - .1, v, a);
   if (!cut) kk.span('bark', [.4, .3, .4], [-2.2, 1.9, -3.8], .3, .2, col(0x9a907e), 8);
   else {log(kk, [.4, .3, .4], [-.4, .75, -.95], .2, {rootPlate: false, tone: 0x9a907e, cut: 0xf0d6a0}); log(kk, [-2.2, 1.6, -3.8], [-.9, 1.0, -1.8], .22, {rootPlate: false, tone: 0x9a907e, cut: 0xf0d6a0})}
   if (cut) for (let i = 0; i < 40; i++) kk.box('plain', -.6 + kk.j(1.4), .55 + kk.r() * .1, -.7 + kk.j(1.2), .06, .01, .05, col(0xe8cf9c));
   kk.pop();
  }
  const limbG = part('limb', limb), limbCutG = part('limbCut', limbCut);
  // Water boiling under the jam into the bank: foam flecks that churn.
  const foam = new Mesher(1205);
  for (let i = 0; i < 40; i++) {
   const [fu, fv] = at(jt - 3 + foam.r() * 6, 7.6 + foam.r() * 1.8), s = .1 + foam.r() * .25, b = foam.r() * PI;
   foam.quad('plain', [fu - cos(b) * s, level + .03, fv - sin(b) * s], [fu + sin(b) * s * .5, level + .03, fv - cos(b) * s * .5], [fu + cos(b) * s, level + .03, fv + sin(b) * s], [fu - sin(b) * s * .5, level + .03, fv + cos(b) * s * .5], col(0xe8ece6), col(0xcfd8d2));
  }
  const foamG = part('foam', foam);
  foamG.traverse(o => {if (o.isMesh) {o.material = o.material.clone(); o.material.transparent = true; o.material.opacity = .55; o.material.depthWrite = false; o.userData.ownMaterial = true; o.castShadow = false}});
  ticks.push(t => {if (foamG.visible) {foamG.position.y = .01 * sin(t * 6); foamG.rotation.y = 0; foamG.children.forEach(o => o.material.opacity = .4 + .2 * sin(t * 3.1))}});
  // Old repair stake and the rotten knotted cord, uncovered when the jam goes.
  const old = new Mesher(1206, leafy);
  place(old, 48.5, 9.6, () => {
   old.span('oak', [0, -1.2, 0], [.05, .45, .1], .08, .06, col(0x3f3a2f), 6);
   old.box('plain', 0, .2, .17, .09, .025, .03, col(0x1f1812), {a: .6});
   cord(old, [.05, .32, .14], [.5, -.35, .7], .1, 4, 0x6f7a4e);
  }, -.6);
  {const [a1, b1] = at(53, 8.6), [a2, b2] = at(61, 9.4); log(old, [a1, level + .25, b1], [a2, level + .35, b2], .6, {tone: 0xa49a88, cut: 0xc9bfa9}); cord(old, [a2, level + .6, b2], [...(([p, q]) => [p, Hg(p, q) + .4, q])(at(61, 12.5))], .3, 3, 0xd9c79a)}
  part('oldCord', old);
  void jam; void limbG; void limbCutG;
 }
 yield;

 // ---- The leaner, standing and fallen ------------------------------------------
 {
  const k = new Mesher(1207, leafy), [u, v] = at(60, 11.6), y = Hg(u, v), a = ang(60);
  // Leans out over the water (+Z in the bank frame), root plate cracked on the landward side.
  riverTree(k, u, y, v, {h: 9.5, r0: .4, hue: 0x6b7b3c, lean: .55, dir: -a + PI / 2, boughs: 6, rootOpts: {spread: 2.3, face: -a + PI / 2, drop: 1.5, crack: true}});
  part('leaner', k);
  // Tamsin's chalk line on the bank top: the way it will fall.
  const chalk = new Mesher(1208);
  for (let i = 0; i < 12; i++) {const [cu, cv] = at(60 - .3 * i, 12.6 + i * .7); chalk.box('plain', cu, Hg(cu, cv) + .02, cv, .28, .02, .06, col(0xf1eee4), {ry: a + PI / 2})}
  place(chalk, 60, 20.6, () => stake(chalk, 0, 0, 0, .6, 0, .1, 0xb08a5c));
  part('chalk', chalk);
  // Fallen: trunk along the chalk line onto the bank top, stump with the torn plate.
  const f = new Mesher(1209, leafy), [u2, v2] = at(59.5, 13.2), [u3, v3] = at(57, 21.5);
  log(f, [u2, Hg(u2, v2) + .35, v2], [u3, Hg(u3, v3) + .25, v3], .38, {tone: 0x5b4b3c});
  for (let i = 0; i < 16; i++) {const [cu, cv] = at(56.6 + f.j(2.4), 20 + f.r() * 4.5); crown(f, [cu, Hg(cu, cv) + .5 + f.r() * 1.4, cv], 1.5, 0x6b7b3c, 7, Hg(cu, cv), 3)}
  stump(f, u, y, v, .38);
  roots(f, u, y, v, .55, {spread: 2, face: -a + PI / 2, drop: 1.2, crack: true});
  part('leanerFallen', f);
 }
 yield;

 // ---- The holder, its stump, and the lower landing ------------------------------
 {
  const k = new Mesher(1210, leafy), [u, v] = at(66.5, 10.4), y = Hg(u, v), a = ang(66.5);
  riverTree(k, u, y, v, {h: 11, r0: .55, hue: 0x5f7a38, lean: .06, dir: -a + PI / 2, boughs: 8, rootOpts: {spread: 3.4, face: -a + PI / 2, drop: 2, n: 12}});
  part('holder', k);
  const s = new Mesher(1211, leafy);
  stump(s, u, y, v, .55);
  for (let i = 0; i < 60; i++) s.box('plain', u + s.j(1.6), y + .02, v + s.j(1.6), .07, .01, .05, col(0xe6cd98));
  for (let i = 0; i < 6; i++) {const [ru, rv] = at(69 + (i % 3) * .9, 15 + floor(i / 3) * .9); s.lathe('oak', ru, Hg(ru, rv) + (i >= 3 ? 0 : 0), rv, [[0, .42], [.5, .42], [.5, 0]], 9, col(0xd9b47c))}
  roots(s, u, y, v, .75, {spread: 3.2, face: -a + PI / 2, drop: 1.8, n: 10});
  const [lu, lv] = at(67.5, 13.5); log(s, [lu, Hg(lu, lv) + .45, lv], [lu + 4 * cos(-a), Hg(lu, lv) + .4, lv + 4 * sin(-a)], .5, {rootPlate: false});
  part('holderStump', s);
  // The lower household's boat drawn up on the mud below the holder.
  const b = new Mesher(1212);
  place(b, 62.6, 10.6, () => boat(b, 0, .02, 0, PI / 2 + .3, {len: 3.8, tone: 0x5e4c3c}));
  b.rope('plain', ...(() => {const [p, q] = at(62.6, 12); const [r, s2] = at(65.6, 11.6); return [[p, Hg(p, q) + .4, q], [r, Hg(r, s2) + .9, s2]]})(), .25, .015, col(0xb39966), 6, 3);
  part('lowerBoat', b);
  // Landing stage: piles first, then the plank stage seated beside the holder.
  const p1 = new Mesher(1213), p2 = new Mesher(1214);
  place(p1, 63.5, 8.6, () => {for (const x of [-.9, .9]) for (const z of [-1, .6]) p1.span('oak', [x, -1.6, z], [x, .5, z], .1, .09, col(0xa47c52), 6)});
  place(p2, 63.5, 8.6, () => {
   for (let i = 0; i < 8; i++) p2.box('oak', -1.05 + i * .3, .48, -.2, .28, .07, 2.2, col(0xb08758, 1 + p2.j(.1)));
   for (const z of [-1, .6]) p2.box('oak', 0, .38, z, 2.3, .14, .16, col(0x8a6a48));
  });
  part('stage1', p1); part('stage', p2);
  // Re-staked repair face (the households keep the holder and re-stake the bank).
  const re = new Mesher(1215);
  for (let t = 31.4; t <= 41.5; t += .85) place(re, t, 8.9, () => re.span('oak', [0, -.6, 0], [0, .55, .05], .06, .05, col(0xc29a66), 6), -.3);
  part('restaked', re);
 }
 yield;

 const show = (name, on) => {if (groups[name]) groups[name].visible = on};
 return {
  present(flags) {
   const swung = flags.has('BW_JAM_SWUNG'), cut = flags.has('BW_jam_cut') || swung;
   show('jam', !swung); show('foam', !swung); show('limb', !cut); show('limbCut', cut && !swung); show('oldCord', swung);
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
