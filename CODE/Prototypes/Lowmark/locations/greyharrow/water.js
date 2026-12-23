// Greyharrow's water edge: the timber town bridge on the gate road, the south
// revetment under the town, the quay, the dock basin with its two jetties and
// slip, and the winter boom across the dock mouth holding rotten ice.
import * as T from 'three';
import {col} from '../../kit/mesher.js';
import {mesher} from '../../kit/glass.js';
import {C} from '../../kit/masonry.js';
import {barrel, crate, sack, boat, poleRack, ladder, netRack, lantern, stake} from '../../kit/props.js';
import {toned} from '../../kit/shore.js';
import {contactFoam, wrack} from '../../kit/water.js';
import {BRIDGE, QUAY, BASIN, JETTIES, RISE, deckY, polyDist, inPoly, segDist, smooth, noise} from './plan.js';

const {sin, cos, PI, abs, max, min, hypot, floor, atan2} = Math, sides = [-1, 1];
export const REVET = {u0: -66, u1: 7.5, k: 2.15};

export function* waterworks(env) {
 const {add, Hg, world, W, floors, ticks, lights, quay, plateau} = env;
 const riverK = (u, v) => {const r = world.river(...W(u, v)); return {k: r.d - r.half, level: r.level, side: r.side}};
 const level = riverK(-50, 63).level;

 // ---- Bridge ---------------------------------------------------------------
 {
  const k = mesher(71), {u, v0, v1, half} = BRIDGE, wood = 0x6d5440, dark = 0x45362a;
  const bed = vv => min(Hg(u, vv), level - .5);
  // Stone abutments with wing walls.
  for (const [a, b, end] of [[v0 - .2, 53, 'n'], [71.5, v1 + .4, 's']]) {
   const top = deckY(end === 'n' ? a : b) - .3, foot = level - 1.4;
   for (const s of sides) {k.push(u + s * (half + .55), 0, (a + b) / 2, s * PI / 2); k.plane('stone', -(b - a) / 2, foot, (b - a) / 2, top, 0, col(0x6f685d), col(0xb3ab9c), 2.4, a); k.pop()}
   const face = end === 'n' ? b : a;
   k.push(u, 0, face, end === 'n' ? 0 : PI); k.plane('stone', -half - .55, foot, half + .55, top, 0, col(0x6a6358), col(0xa9a192), 2.4); k.pop();
   for (const s of sides) k.box('ashlar', u + s * (half + .45), top + .12, (a + b) / 2, .5, .24, b - a, col(0xbdb5a5), {uv: 'unit'});
   // Wing walls splaying out along the bank.
   for (const s of sides) {
    const ang = s * (end === 'n' ? .55 : -.55) + (end === 'n' ? 0 : PI);
    k.push(u + s * (half + .55), 0, face, 0);
    k.push(0, 0, 0, s * PI / 2 + (end === 'n' ? -s * .5 : s * .5));
    k.plane('stone', 0, foot, 4.5, top - .25, 0, col(0x6a6358), col(0xa9a192), 2.4);
    k.box('ashlar', 2.25, top - .15, -.25, 4.6, .2, .55, col(0xb5ad9d), {uv: 'unit'});
    k.pop(); k.pop(); void ang;
   }
  }
  // Timber bents on the river bed with upstream cutwaters (the branch runs east).
  const bents = [55.5, 59.8, 64.1, 68.4];
  for (const bv of bents) {
   const top = deckY(bv) - .36, b0 = bed(bv) - .3;
   for (const du of [-1.35, 0, 1.35]) k.span('oak', [u + du, b0, bv], [u + du * 1.05, top, bv], .17, .15, col(dark), 7);
   k.box('oak', u, top + .1, bv, 3.9, .26, .34, col(wood));
   for (const s of sides) k.span('oak', [u + s * 1.35, top - 1.6, bv], [u + s * .2, top, bv], .07, .07, col(dark), 5);
   k.span('oak', [u - 1.35, top - .6, bv], [u + 1.35, top - .6, bv], .09, .09, col(dark), 5);
   // Raked cutwater upstream: planked wedge.
   for (let i = 0; i < 6; i++) {const y = b0 + .3 + i * .42; k.box("oak", u - 2.3 + i * .12, y, bv, 1.9 - i * .24, .43, .3, col(0x55442f, 1 + k.j(.1)))}
   k.span('oak', [u - 3.4, b0 + .2, bv], [u - 1.4, top - .2, bv], .12, .11, col(dark), 6);
   // Wet line on the piles.
   for (const du of [-1.35, 0, 1.35]) k.lathe('plain', u + du, level - .25, bv, [[0, .175], [.35, .17]], 7, col(0x2b2620));
  }
  // Stringers and deck planks across the road.
  for (const du of [-1.15, 0, 1.15]) for (let vv = 52.5; vv < 72.5; vv += 4.3) {
   const a = vv, b = min(72.5, vv + 4.4);
   k.beam('oak', a, deckY(a) - .2, b, deckY(b) - .2, 0, .2, .26, col(wood), {ry: PI / 2}); void du;
  }
  for (const du of [-1.15, 0, 1.15]) {k.push(u + du, 0, 0, -PI / 2); for (let vv = 52.5; vv < 72.5; vv += 2.15) {const b = vv + 2.2; k.beam('oak', vv, deckY(vv) - .2, b, deckY(b) - .2, 0, .22, .24, col(wood))} k.pop()}
  for (let vv = v0; vv < v1; vv += .3) {
   const y = deckY(vv + .15);
   k.box('oak', u + k.j(.03), y - .04, vv + .15, half * 2 + .16 + k.j(.05), .08, .28, col(0x86684b, 1 + k.j(.13)));
  }
  // Handrails on both sides with braced posts.
  for (const s of sides) {
   for (let vv = 52.5; vv <= 72.6; vv += 2.2) {
    const y = deckY(vv);
    k.box('oak', u + s * (half + .02), y + .55, vv, .14, 1.15, .14, col(dark));
    k.span('oak', [u + s * (half + .4), y - .25, vv], [u + s * (half + .02), y + .55, vv], .045, .045, col(dark), 5);
   }
   for (let vv = 52.5; vv < 72.5; vv += 2.2) {
    const a = vv, b = vv + 2.2;
    k.push(u + s * (half + .02), 0, 0, -PI / 2);
    k.beam('oak', a, deckY(a) + 1.08, b, deckY(b) + 1.08, 0, .11, .13, col(0x7a5f47));
    k.beam('oak', a, deckY(a) + .55, b, deckY(b) + .55, 0, .07, .08, col(0x6a5240));
    k.pop();
   }
  }
  lantern(k, u + half + .12, deckY(72.6) + 1.1, 72.6);
  const [lx, lz] = W(u + half + .5, 72.6);
  lights.push({position: new T.Vector3(lx, deckY(72.6) + 1.1, lz), color: 0xffa04c, intensity: 1.5, distance: 8, night: true});
  const g = k.build('Greyharrow bridge'); add(g);
  // Walkable deck for clicks.
  const deck = new T.Mesh(new T.PlaneGeometry(half * 2 + .3, v1 - v0, 1, 24).rotateX(-PI / 2), new T.MeshBasicMaterial({visible: false}));
  const p = deck.geometry.attributes.position;
  for (let i = 0; i < p.count; i++) {const vv = p.getZ(i) + (v0 + v1) / 2; p.setY(i, deckY(vv) + .01)}
  deck.position.set(u, 0, (v0 + v1) / 2); deck.updateMatrix(); deck.name = 'Bridge deck floor'; add(deck); floors.push(deck);
 }
 yield;

 // ---- Revetment under the town's south face ------------------------------------
 {
  const k = mesher(72), pts = [];
  for (let u = REVET.u0; u <= REVET.u1; u += .8) {
   if (abs(u - BRIDGE.u) < BRIDGE.half + 1.2) {pts.push(null); continue}
   // Walk south from the town until the bank is within REVET.k of the water.
   let hi = null;
   for (let vv = 30; vv < 92; vv += 1) if (riverK(u, vv).k < REVET.k) {hi = vv; break}
   if (hi === null) {pts.push(null); continue}
   let lo = hi - 1;
   for (let i = 0; i < 22; i++) {const m = (lo + hi) / 2; if (riverK(u, m).k > REVET.k) lo = m; else hi = m}
   pts.push([u, lo]);
  }
  let ou = 0;
  for (let i = 1; i < pts.length; i++) {
   const a = pts[i - 1], b = pts[i]; if (!a || !b) continue;
   const L = hypot(b[0] - a[0], b[1] - a[1]), ang = atan2(b[1] - a[1], b[0] - a[0]);
   const top = Math.max(Hg(a[0], a[1] - .6), Hg(b[0], b[1] - .6)) + .12, foot = level - 1.2;
   k.push(a[0], 0, a[1], -ang);
   k.plane('stone', 0, foot, L + .02, top, 0, col(0x56514a), col(0xaaa293), 2.4, ou);
   k.box('ashlar', L / 2, top + .1, -.25, L + .04, .2, .6, col(0xb1a999, 1 + k.j(.05)), {uv: 'unit'});
   // Crenellated breastwork on the river face: the town's wall where the
   // plateau meets the branch. Merlons every other 0.8 m bay, an ashlar cap.
   const merlon = floor(ou / .8 + .5) % 3 !== 2, pt = top + .2, ph = .78 + (merlon ? .62 : 0), stairGap = abs(a[0] + L / 2 + 5.2) < 1.3;
   if (!stairGap) k.box('stone', L / 2, pt + ph / 2, -.32, L + .03, ph, .46, col(0xaea697, 1 + k.j(.05)), {uv: 2.4});
   if (!stairGap) k.box('ashlar', L / 2, pt + ph + .05, -.32, L + .05, .1, .54, col(0xbcb4a4, 1 + k.j(.04)), {uv: 'unit'});
   k.quad('plain', [0, level - .02, .01], [L + .02, level - .02, .01], [L + .02, level + .55, .01], [0, level + .55, .01], col(0x231f19), col(0x3a352d));
   k.pop(); ou += L;
   if (i % 11 === 0) {const [x, z] = b; k.span('iron', [x, top - .5, z + .05], [x, top - .2, z + .25], .03, .03, col(C.iron), 4); k.lathe('iron', x, top - .62, z + .3, [[0, .09], [.03, .1], [.05, .08], [.06, 0]], 8, col(C.iron))}
  }
  // Water stair: from a landing in the breastwork's gap below the tower, down
  // the face of the revetment to the water, one flight along the wall.
  {
   const topY = Hg(-4.8, 57.2), n = Math.max(4, Math.ceil((topY - level - .15) / .2));
   for (let i = 0; i < n; i++) {
    const u = -4.8 - i * .34, v = 59.75 + (u + 4.8) * .165, y = topY - .1 - i * (topY - level - .1) / n;
    k.box('ashlar', u, y - .3, v, .36, .6, 1.3, col(0xb2aa9a, 1 + k.j(.05)), {uv: 'unit'});
   }
   k.box('ashlar', -4.8, topY - .12, 58.9, 1.8, .24, 1.6, col(0xb7af9f), {uv: 'unit'});
  }
  add(k.build('Greyharrow revetment'));
 }
 yield;

 // ---- Quay, basin walls, slip and steps ---------------------------------------
 {
  const k = mesher(73);
  // Flagstones.
  for (let v = QUAY.v0 + 1.25; v < QUAY.v1 - .05; v += .74) for (let u = QUAY.u0; u < QUAY.u1; u += 1.02) {
   const o = floor((v - QUAY.v0 - 1.2) / .74) % 2 ? .5 : 0, a = u + o * .9, w = min(.98, QUAY.u1 - a), d = min(.7, QUAY.v1 - v);
   if (w < .2 || d < .2) continue;
   const y = quay + .03 + k.j(.012), c = col(0xa69e8f, 1 + k.j(.12));
   k.quad('ashlar', [a, y, v + d], [a + w, y, v + d], [a + w, y, v], [a, y, v], c, c.clone().multiplyScalar(1.05), [0, 0, 1, 0, 1, 1, 0, 1]);
  }
  k.quad('plain', [QUAY.u0, quay + .01, QUAY.v1], [QUAY.u1, quay + .01, QUAY.v1], [QUAY.u1, quay + .01, QUAY.v0 + 1.2], [QUAY.u0, quay + .01, QUAY.v0 + 1.2], col(0x3a342c), col(0x3a342c));
  // Retaining wall up to the plateau along the quay's back, with two flights of steps.
  // Set 1.2 m inside the terrace edge so the terrain's coarse slope stays behind the wall.
  const back = QUAY.v0 + 1.2, steps = [[1.6, 31.8], [1.6, 9.4]];
  let u = QUAY.u0;
  const cut = steps.map(([w, c]) => [c - w / 2, c + w / 2]).sort((a, b) => a[0] - b[0]);
  for (const [a, b] of [...cut, [QUAY.u1, QUAY.u1]]) {
   if (a > u) {k.push(u, 0, back, 0); k.plane('stone', 0, quay - .05, a - u, Hg((u + a) / 2, back - 1.4) + .3, 0, col(0x8f877a), col(0xb0a899), 2.4, u); k.pop(); k.box('ashlar', (u + a) / 2, Hg((u + a) / 2, back - 1.4) + .28, back - .2, a - u, .16, .44, col(0xb7af9f), {uv: 'unit'})}
   u = b;
  }
  for (const [w, c] of steps) for (let i = 0; i < 4; i++) k.box('ashlar', c, quay + (i + 1) * .175 - .09, back - .2 - i * .32, w, .18, .36 + i * 0, col(0xb3ab9b, 1 + k.j(.05)), {uv: 'unit'});
  // Basin walls from the quay down to the bed (not on the river side).
  const edges = [];
  for (let i = 0; i < BASIN.length - 2; i++) edges.push([BASIN[i], BASIN[i + 1]]);
  edges.push([BASIN[BASIN.length - 1], BASIN[0]]);
  let ou = 0;
  for (const [[a, b], [c, d]] of edges) {
   const L = hypot(c - a, d - b), ang = atan2(d - b, c - a);
   const top = (u2, v2) => max(Hg(u2, v2), 2.6);
   const n = max(1, Math.ceil(L / 1.2));
   for (let i = 0; i < n; i++) {
    const t0 = i / n, t1 = (i + 1) / n, p0 = [a + (c - a) * t0, b + (d - b) * t0], p1 = [a + (c - a) * t1, b + (d - b) * t1];
    const y0 = top(p0[0] + .4 * sin(ang), p0[1] - .4 * cos(ang)), y1 = top(p1[0] + .4 * sin(ang), p1[1] - .4 * cos(ang));
    const A = [p0[0], 1.3, p0[1]], B = [p1[0], 1.3, p1[1]], Cc = [p1[0], y1 + .08, p1[1]], D = [p0[0], y0 + .08, p0[1]];
    const s = 2.4, U0 = (ou + L * t0) / s, U1 = (ou + L * t1) / s;
    k.quad('stone', A, B, Cc, D, col(0x4f4a43), col(0xa59d8e), [U0, 1.3 / s, U1, 1.3 / s, U1, (y1 + .08) / s, U0, (y0 + .08) / s]);
    k.quad('plain', [A[0], level - .03, A[2]], [B[0], level - .03, B[2]], [B[0], level + .45, B[2]], [A[0], level + .45, A[2]], col(0x221e18), col(0x3c372e));
    const mx = (p0[0] + p1[0]) / 2, mz = (p0[1] + p1[1]) / 2;
    k.box('ashlar', mx - .2 * sin(ang), (y0 + y1) / 2 + .14, mz + .2 * cos(ang), L / n + .02, .16, .5, col(0xb4ac9c, 1 + k.j(.05)), {ry: -ang, uv: 'unit'});
   }
   ou += L;
  }
  // Mooring rings and bollards on the quay edge.
  for (const u of [16, 20.5, 30.5, 33]) {
   k.lathe('ashlar', u, quay, 55.1, [[0, .17], [.35, .14], [.42, .19], [.5, .17], [.52, 0]], 9, col(0x9d9586));
  }
  // The slip: dressed setts falling into the branch, with timber edge-rails.
  for (let v = 55.8; v < 70; v += .5) {
   const y = Hg(10.5, v) + .04;
   for (let i = 0; i < 6; i++) k.box('ashlar', 8.9 + i * .64, y, v, .6, .08, .46, col(0x9a9284, 1 + k.j(.12)), {uv: 'unit'});
  }
  for (const s of sides) for (let v = 55.8; v < 69.5; v += 2.3) {const a = v, b = v + 2.3; k.push(10.5 + s * 2.05, 0, 0, -PI / 2); k.beam('oak', a, Hg(10.5, a) + .1, b, Hg(10.5, b) + .1, 0, .16, .2, col(0x4b3b2d)); k.pop()}
  add(k.build('Greyharrow quay'));
 }
 yield;

 // ---- Basin water ------------------------------------------------------------
 {
  const pos = [], uv = [], idx = [], step = .5;
  const [u0, u1, v0, v1] = [10, 40, 54, 77];
  const nu = Math.ceil((u1 - u0) / step), nv = Math.ceil((v1 - v0) / step), id = new Map();
  const vert = (a, b) => {
   const key = a + ',' + b; if (id.has(key)) return id.get(key);
   // Edge from real depth, as along the branch, so the basin's shore is soft.
   const u = u0 + a * step, v = v0 + b * step;
   pos.push(u, level, v); uv.push(max(0, min(3, (level - Hg(u, v)) * 2.4)), 0);
   id.set(key, pos.length / 3 - 1); return pos.length / 3 - 1;
  };
  for (let b = 0; b < nv; b++) for (let a = 0; a < nu; a++) {
   const u = u0 + (a + .5) * step, v = v0 + (b + .5) * step;
   if (polyDist(u, v, BASIN) > .5 || riverK(u, v).k < 3.3) continue;
   const p = vert(a, b), q = vert(a + 1, b), r = vert(a + 1, b + 1), s = vert(a, b + 1);
   idx.push(p, s, q, q, s, r);
  }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeBoundingSphere();
  const o = new T.Mesh(g, toned(env.ctx.water(.62), .64, [.92, 1, .96])); o.renderOrder = 1; add(o, 'Greyharrow dock basin water');
 }
 yield;

 // ---- Jetties, boats, boom and foam --------------------------------------------
 {
  const foamAt = [];
  const k = mesher(74), dark = 0x4a3a2c;
  for (const [n, j] of JETTIES.entries()) {
   const {u, v0, v1, half} = j, y = quay + .06;
   for (let v = v0 + 1.5; v <= v1; v += 2.1) for (const s of sides) {
    k.span('oak', [u + s * (half - .05), 1.2, v], [u + s * (half - .05), y + (v > v1 - .5 ? .9 : .02), v], .13, .12, col(dark), 7);
    k.lathe('plain', u + s * (half - .05), level - .25, v, [[0, .14], [.32, .135]], 7, col(0x25211b));
   }
   for (let v = v0 + 1.5; v <= v1; v += 2.1) k.box('oak', u, y - .25, v, half * 2 + .3, .2, .24, col(0x5b4836));
   for (const s of sides) k.box('oak', u + s * (half - .2), y - .14, (v0 + v1) / 2 + .2, .16, .2, v1 - v0 + .5, col(0x5b4836));
   for (let v = v0; v < v1 + .2; v += .27) k.box('oak', u + k.j(.02), y, v + .13, half * 2 + k.j(.06), .07, .25, col(0x8a6b4c, 1 + k.j(.14)));
   // Bollards and a ladder down at the end.
   for (const s of sides) k.lathe('oak', u + s * (half - .1), y + .02, v1 - .25, [[0, .12], [.45, .11], [.5, .14], [.56, 0]], 8, col(0x5b4836));
   ladder(k, u + half + .05, level - .6, v1 - 1.2, 1.8, PI / 2, .05);
   // Rope coil and fenders.
   k.lathe('plain', u - .3, y + .03, v1 - 1.1, [[0, .2], [.06, .24], [.1, .2], [.12, .1], [.12, 0]], 10, col(0xb39a6a));
   for (let v = v0 + 2; v < v1; v += 3) k.lathe('plain', u - half - .08, y - .5, v, [[0, .07], [.3, .09], [.6, .07]], 6, col(0x3b3128));
   if (n === 1) {poleRack(k, u + .3, y + .02, v0 + 2.8, -PI / 2, 4, 3.8, {hooks: true}); for (let i = 0; i < 3; i++) k.span('oak', [u - .5 + i * .2, y + .05, v1 - .4 - i * .3], [u - .3 + i * .3, y + .1, v1 - 4.4 - i * .3], .025, .02, col(0x9b7c56), 5)}
  }
  lantern(k, JETTIES[0].u + .95, quay + 1.7, JETTIES[0].v1 - .25);
  k.span('oak', [JETTIES[0].u + .82, quay, JETTIES[0].v1 - .25], [JETTIES[0].u + .82, quay + 2.4, JETTIES[0].v1 - .25], .07, .06, col(0x4a3a2c), 6);
  const [lx, lz] = W(JETTIES[0].u + 1.3, JETTIES[0].v1);
  lights.push({position: new T.Vector3(lx, quay + 1.6, lz), color: 0xffa04c, intensity: 1.5, distance: 8, night: true});
  // Boats: two moored in the basin, one drawn up on the slip, a punt at the Coombe jetty.
  const bob = [];
  const moor = (u, v, a, opts) => {const b = mesher(Math.round(u * 13 + v)); boat(b, 0, 0, 0, 0, opts); const g = b.build('Greyharrow boat'); g.position.set(u, level - .32, v); g.rotation.y = a; add(g); bob.push([g, u + v]); return g};
  moor(23.4, 60.2, .06, {len: 4.4, cargo: kk => {barrel(kk, 0, .15, .6, .8); crate(kk, 0, .15, -.6, .6, .4, .45)}});
  moor(28.7, 61.5, -.08, {len: 3.9, tone: 0x5d6a6a});
  moor(33.4, 58.4, .02, {len: 3.2, beam: 1.05, tone: 0x5a4a3c, oars: false});
  boat(k, 10.6, Hg(10.6, 64) + .05, 64, .05, {len: 4.6, tone: 0x6f4b3a});
  ticks.push(t => {for (const [g, ph] of bob) {g.position.y = level - .32 + .025 * sin(t * 1.3 + ph); g.rotation.z = .02 * sin(t * .9 + ph)}});
  // Mooring lines from the boats to the jetty bollards.
  k.rope('plain', [23.4 + .5, quay - .45, 62.2], [JETTIES[0].u - .8, quay + .4, 62.2], .25, .015, col(0xb39966), 6, 3);
  k.rope('plain', [28.7 - .4, quay - .5, 63.2], [JETTIES[0].u + .8, quay + .4, 63.2], .25, .015, col(0xb39966), 6, 3);
  // The winter boom: pin-posts on each side of the mouth, logs chained between.
  const A = [13.6, 68.6], B = [31.8, 73.9];
  for (const [x, z] of [A, B]) {
   const y = Hg(x, z);
   k.span('oak', [x, y - .8, z], [x, y + 1.5, z], .26, .22, col(0x3e3127), 8);
   k.lathe('iron', x, y + .9, z, [[0, .27], [.12, .27]], 8, col(C.iron));
   k.span('iron', [x - .35, y + 1.25, z], [x + .35, y + 1.25, z], .04, .04, col(C.iron), 4);
  }
  const n = 7, logs = [];
  for (let i = 0; i < n; i++) {
   const t0 = (i + .08) / n, t1 = (i + .92) / n, p0 = [A[0] + (B[0] - A[0]) * t0, A[1] + (B[1] - A[1]) * t0], p1 = [A[0] + (B[0] - A[0]) * t1, A[1] + (B[1] - A[1]) * t1];
   const bow = .9 * sin(PI * (i + .5) / n);
   p0[1] -= bow * .9; p1[1] -= bow * .9; p0[0] += bow * .2; p1[0] += bow * .2;
   logs.push([p0, p1]);
   k.span('oak', [p0[0], level - .05, p0[1]], [p1[0], level - .05, p1[1]], .25, .22, col(0x4a3b2e, 1 + k.j(.1)), 8);
   for (const p of [p0, p1]) k.lathe('iron', p[0], level + .1, p[1], [[0, .08], [.05, .1], [.08, .06]], 6, col(C.iron));
  }
  for (let i = 1; i < logs.length; i++) k.rope('iron', [logs[i - 1][1][0], level + .12, logs[i - 1][1][1]], [logs[i][0][0], level + .12, logs[i][0][1]], .06, .025, col(C.iron), 3, 4);
  k.rope('iron', [A[0], Hg(...A) + .9, A[1]], [logs[0][0][0], level + .12, logs[0][0][1]], .1, .03, col(C.iron), 4, 4);
  k.rope('iron', [B[0], Hg(...B) + .9, B[1]], [logs[n - 1][1][0], level + .12, logs[n - 1][1][1]], .1, .03, col(C.iron), 4, 4);
  // Contact foam only where water meets something: boom logs, wrack caught on
  // the basin side of the boom, jetty piles, moored hulls, the quay toe and the
  // bridge bents (kit/water.js contactFoam; soft shader noise, no sheets).
  const wr = mesher(75);
  for (const [t, sd] of [[.22, 3], [.5, 7], [.78, 11]]) {
   const bx = A[0] + (B[0] - A[0]) * t, bz = A[1] + (B[1] - A[1]) * t - .9 * .9 * sin(PI * t) - .55;
   foamAt.push(wrack(wr, bx, level, bz, Math.atan2(B[1] - A[1], B[0] - A[0]) * -1 + PI, {r: .8 + .3 * (sd % 3) / 2, seed: sd, basket: sd === 7}));
  }
  for (const [p0, p1] of logs) {const dx = p1[0] - p0[0], dz = p1[1] - p0[1]; foamAt.push([(p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, hypot(dx, dz) / 2, .24, Math.atan2(-dz, dx), level, .85])}
  for (const j of JETTIES) for (let v = j.v0 + 1.5; v <= j.v1; v += 2.1) for (const s2 of sides) if (polyDist(j.u, v, BASIN) < -.3) foamAt.push([j.u + s2 * (j.half - .05), v, .14, .14, 0, level, 1]);
  for (const [u, v, a, len] of [[23.4, 60.2, .06, 4.4], [28.7, 61.5, -.08, 3.9], [33.4, 58.4, .02, 3.2]]) foamAt.push([u, v, .55, len * .46, -a, level, 1]);
  foamAt.push([26.15, QUAY.v1 + .02, 12.1, .02, 0, level, 0]);
  for (const bv of [55.5, 59.8, 64.1, 68.4]) foamAt.push([BRIDGE.u - .6, bv, 2.2, .2, 0, level, .3]);
  const wrG = wr.build('Greyharrow boom wrack'); add(wrG);
  add(contactFoam(foamAt, {width: .38, opacity: .36, time: env.ctx.time, name: 'Greyharrow contact foam'}));
  // Pole rack for the boom pins by the west pin-post, net rack on the quay.
  poleRack(k, 9.2, quay, 57.2, PI * .5, 5, 4.6);
  netRack(k, 39.6, quay, 52.3, PI / 2, 3);
  // Quay stores: barrels, sacks and crates awaiting carts.
  for (const [u, v, s, a] of [[13.5, 51.2, 1, 0], [14.3, 51.4, .95, .5], [13.9, 52.2, .9, 1], [19.2, 51.1, 1, 0]]) barrel(k, u, quay, v, s, a);
  for (const [u, v] of [[20.4, 51.3], [21.1, 51.4], [20.7, 52.1]]) sack(k, u, quay, v, 1, k.r() * 3);
  for (const [u, v, a] of [[37.8, 51], [38.5, 51.6]]) crate(k, u, quay, v, .7, .5, .5, a);
  crate(k, 37.9, quay + .5, 51.2, .6, .45, .45, .3);
  // A timber dock crane on the quay over the basin.
  {
   const cu = 18.2, cv = 54.6;
   k.span('oak', [cu, quay, cv], [cu, quay + 4.4, cv], .2, .18, col(0x4b3b2d), 8);
   for (const a of [0, 2.1, 4.2]) k.span('oak', [cu + 1.3 * cos(a), quay, cv + 1.3 * sin(a)], [cu, quay + 2, cv], .07, .07, col(0x4b3b2d), 5);
   k.span('oak', [cu - .8, quay + 3.6, cv - .6], [cu + 2.2, quay + 4.2, cv + 2.6], .12, .09, col(0x5b4836), 6);
   k.span('oak', [cu, quay + 1.6, cv], [cu + 1.6, quay + 3.9, cv + 1.9], .07, .07, col(0x5b4836), 5);
   k.rope('plain', [cu + 2.15, quay + 4.15, cv + 2.55], [cu + 2.15, quay + 1.1, cv + 2.55], 0, .02, col(0xb39966), 3, 4);
   k.lathe('iron', cu + 2.15, quay + .95, cv + 2.55, [[0, .05], [.12, .1], [.18, 0]], 6, col(C.iron));
   k.push(cu - .5, quay + 1, cv); k.push(0, 0, 0, 0, 0, PI / 2); k.lathe('oak', 0, -.3, 0, [[0, .35], [.6, .35], [.6, 0]], 10, col(0x6b5038)); k.pop(); k.pop();
  }
  add(k.build('Greyharrow docks'));
  const jf = new T.Group(); jf.name = 'Jetty floors';
  for (const j of JETTIES) {const m = new T.Mesh(new T.PlaneGeometry(j.half * 2, j.v1 - j.v0).rotateX(-PI / 2), new T.MeshBasicMaterial({visible: false})); m.position.set(j.u, quay + .1, (j.v0 + j.v1) / 2); jf.add(m); floors.push(m)}
  add(jf);
 }
 yield;
}
