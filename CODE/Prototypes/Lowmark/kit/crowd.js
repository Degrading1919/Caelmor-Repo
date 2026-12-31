// Crowd kit for presentation-only townsfolk built from the shared character
// kit (ctx.make, kit/figure.js). bake() merges idle figures into one mesh per material so a
// crowd costs a handful of draw calls; baked figures do not animate, so use them
// for people standing, sitting, queueing or working in place and keep walkers
// live. pose() and dress() give each baked figure its own posture and clothes
// so a crowd does not read as clones; route() drives a simple ping-pong walker.
//
// WS3: walkable(def) answers the location's own navigation record (walk
// rectangles minus blocks) in the location frame, and Walker moves a live
// person smoothly on that ground: it wanders a hidden box or walks a route,
// only along straight segments it has checked clear (a blocked route segment
// is rerouted round the obstacle or skipped), eases in and out, turns before
// it sets off, and pauses with varied idles. It never jumps: a walker is only
// ever placed by walking. Drive the legs with core/anim.js figure(), whose gait
// follows the measured speed.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

const {PI, abs, min, max, hypot, atan2} = Math;

export function bake(figures, name = 'Crowd') {
 const work = bakeSlices(figures, name);
 let step = work.next();
 while (!step.done) step = work.next();
 return step.value;
}

// A streamed location can hand control back between figures and material batches.
export function* bakeSlices(figures, name = 'Crowd') {
 const sets = new Map();
 for (const f of figures) {
  f.updateMatrixWorld(true);
  f.traverse(o => {
   if (!o.isMesh || !o.visible) return;
   let g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
   g.applyMatrix4(o.matrixWorld);
   if (!sets.has(o.material)) sets.set(o.material, []);
   sets.get(o.material).push(g);
  });
  yield;
 }
 const group = new T.Group(); group.name = name;
 for (const [m, list] of sets) {
  // Keep only attributes every piece shares so the merge succeeds.
  const keys = Object.keys(list[0].attributes).filter(k => list.every(g => g.attributes[k]));
  for (const g of list) for (const k of Object.keys(g.attributes)) if (!keys.includes(k)) g.deleteAttribute(k);
  for (const g of list) g.morphAttributes = {};
  const merged = mergeGeometries(list, false); if (!merged) continue;
  const mesh = new T.Mesh(merged, m); mesh.castShadow = mesh.receiveShadow = true; mesh.name = name + ' / ' + (m.name || 'mat');
  group.add(mesh);
  yield;
 }
 return group;
}

// The character kit's per-seed colours (Whisperflow caravan.js figure()).
const KIT = {
 smock: [0x778067, 0x744037, 0x527073, 0x8d654b, 0x886c3e, 0x5d5740, 0x685441, 0x405564],
 collar: [0x938059, 0xa19474, 0x525044, 0x975541, 0xccac71, 0x584039, 0x657069],
 flesh: [0xc89165, 0xbc8460, 0xd39e77, 0xa46949, 0xe4b990, 0xa96c46, 0x90593f],
 hair: [0x433028, 0x322522, 0x83472c, 0x533420, 0x97866b, 0x563020]
};
// Wider homespun palettes the dress() pass draws from.
export const WEAR = {
 smock: [0x744037, 0x527073, 0x8d654b, 0x886c3e, 0x5d5740, 0x685441, 0x405564, 0x6b5a7a, 0x7c6a48, 0x4f6a52, 0x8a4a3c, 0x5f5f66, 0xa08a62, 0x3f4a5a],
 collar: [0x938059, 0x525044, 0x975541, 0xccac71, 0x584039, 0x657069, 0xb7a585, 0x6f5139, 0xd8cdb2, 0x7b6b49],
 flesh: [0xc89165, 0xd39e77, 0xa46949, 0xe4b990, 0x90593f, 0xb07a55, 0xdcae88],
 hair: [0x433028, 0x322522, 0x83472c, 0x533420, 0x97866b, 0x563020, 0xb9b1a4, 0x6b6560, 0x2a2220]
};
// Give a figure of kit seed `s` its own clothes, skin and hair, keyed by `n`.
// Applied when baked (bake() and bakeZones() read userData.recolor).
export function dress(fig, s, n = s) {
 const h = i => ((n * 2654435761 + i * 40503) >>> 0) % 997;
 const pal = fig.userData.palette;
 if (pal) {
  // kit/figure.js figures carry their own palette: top, layer, legs, skin, hair.
  fig.userData.recolor = [['top', 'smock'], ['alt', 'collar'], ['legs', 'collar'], ['skin', 'flesh'], ['hair', 'hair']]
   .map(([k, w], j) => [new T.Color(pal[k]), new T.Color(WEAR[w][h(j) % WEAR[w].length])]);
  return fig;
 }
 fig.userData.recolor = [['smock', s % 8], ['collar', s % 7], ['flesh', s % 7], ['hair', s % 6]]
  .map(([k, i], j) => [new T.Color(KIT[k][i]), new T.Color(WEAR[k][h(j) % WEAR[k].length])]);
 return fig;
}
function recolor(g, rc) {
 const ca = g.attributes.color; if (!rc || !ca) return;
 for (let i = 0; i < ca.count; i++) {
  const R0 = ca.getX(i), G0 = ca.getY(i), B0 = ca.getZ(i);
  for (const [from, to] of rc) {const q = R0 / (from.r || 1e-3); if (abs(G0 - from.g * q) < .004 && abs(B0 - from.b * q) < .004) {ca.setXYZ(i, to.r * q, to.g * q, to.b * q); break}}
 }
}
// Bake figures into one mesh per material per zone, honouring dress().
// zoneOf(figure) -> string. Returns meshes (each with a bounding sphere for culling).
export function bakeZones(figures, zoneOf = () => 'all', name = 'Crowd') {
 const bk = new Map();
 for (const o of figures) {
  o.updateMatrixWorld(true);
  const zone = zoneOf(o);
  o.traverse(m => {
   if (!m.isMesh || !m.visible) return;
   const g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone();
   g.applyMatrix4(m.matrixWorld); recolor(g, o.userData.recolor);
   for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) g.deleteAttribute(k);
   g.morphAttributes = {};
   const sig = zone + '|' + m.material.uuid + '|' + Object.keys(g.attributes).sort().map(k => k + g.attributes[k].itemSize).join();
   let b = bk.get(sig); if (!b) bk.set(sig, b = {mat: m.material, list: [], zone}); b.list.push(g);
  });
 }
 const out = [];
 for (const {mat, list, zone} of bk.values()) {const g = mergeGeometries(list); if (!g) continue; g.computeBoundingSphere(); const o = new T.Mesh(g, mat); o.castShadow = false; o.receiveShadow = true; o.name = name + ' ' + zone + ' / ' + mat.name; out.push(o)}
 return out;
}

// Postures for a standing kit figure ('person'), applied after its idle tick:
// sit (on a seat `seat` m high), ground (on the ground, knees up), kneel, crouch,
// warm (hands to a fire), fold (arms folded), hold (an armful in front),
// shoulder (a load on the right shoulder), reach (one arm out), lean (back
// against a wall), slump (tired, head down), child (scaled small).
export function pose(fig, name, {seat = .42, t = 0, side = 1} = {}) {
 fig.userData.tick?.(t, false);
 const parts = {}; fig.traverse(o => {if (!o.isMesh && o.name) (parts[o.name] ||= []).push(o)});
 const body = parts.Doublet?.[0], head = parts.Head?.[0], up = parts.Sleeve || [], arm = parts.Cuff || [], thigh = parts.Breeches || [], shin = parts.Gaiter || [], foot = parts.Boot || [];
 if (!body) return fig;
 const legs = (hip, th, sh, i) => {thigh[i].position.y = hip; thigh[i].rotation.x = th; shin[i].rotation.x = sh; foot[i].rotation.x = -th - sh};
 const arms = (i, ux, uz, ax, az) => {up[i].rotation.set(ux, 0, uz); arm[i].rotation.set(ax, 0, az)};
 const K = [-1, 1];
 const R = side > 0 ? 1 : 0, L = 1 - R;
 switch (name) {
  case 'sit': {const hip = seat + .06; body.position.y = hip; body.rotation.x = .22; for (const i of [0, 1]) {legs(hip, -1.5 + i * .12, 1.42 - i * .1, i); arms(i, -.75, K[i] * .05, -.85, -K[i] * .45)} head.rotation.x = .25; break}
  case 'ground': {const hip = .17; body.position.y = hip; body.rotation.x = .12; for (const i of [0, 1]) {legs(hip, -1.05 - i * .1, 2.05, i); arms(i, -.85, K[i] * .1, -1.05, -K[i] * .55)} head.rotation.x = .18; break}
  case 'kneel': {const hip = .54; body.position.y = hip; body.rotation.x = .42; legs(hip, -.12, 1.55, 0); legs(hip, -1.35, 1.45, 1); for (const i of [0, 1]) arms(i, -.85, K[i] * .12, -.45, 0); head.rotation.x = .4; break}
  case 'crouch': {const hip = .42; body.position.y = hip; body.rotation.x = .5; for (const i of [0, 1]) {legs(hip, -1.75 + i * .2, 2.4 - i * .2, i); arms(i, -1.0, K[i] * .1, -.6, 0)} head.rotation.x = .3; break}
  case 'warm': for (const i of [0, 1]) arms(i, -1.05, K[i] * .08, -.55, -K[i] * .18); body.rotation.x = .1; head.rotation.x = .22; break;
  case 'fold': for (const i of [0, 1]) arms(i, -.28, K[i] * .1, -1.75, -K[i] * 1.12); body.rotation.x = -.02; break;
  case 'hold': for (const i of [0, 1]) arms(i, -.7, K[i] * .22, -.9, -K[i] * .55); body.rotation.x = -.05; break;
  case 'shoulder': arms(R, -2.65, K[R] * .15, -.55, 0); arms(L, .05, K[L] * .1, -.2, 0); body.rotation.z = K[L] * .06; break;
  case 'reach': arms(R, -1.45, K[R] * .35, -.1, 0); head.rotation.y = side * .3; break;
  case 'lean': body.rotation.x = -.1; body.rotation.z = .06 * side; for (const i of [0, 1]) arms(i, .18, K[i] * .12, -.35, 0); legs(.84, -.25, .3, 1); break;
  case 'slump': body.rotation.x = .3; head.rotation.x = .55; for (const i of [0, 1]) arms(i, .05, K[i] * .05, -.12, 0); break;
  case 'child': fig.scale.multiplyScalar(.66); break;
 }
 fig.updateMatrixWorld(true);
 // Cloth (capes, skirts, aprons) settles over the new posture.
 fig.userData.settle?.(40);
 return fig;
}

// Ping-pong walker along a route of [u, v] points at `speed` m/s, pausing
// `pause` s at each end. Returns f(t) -> [u, v, yaw, walking].
export function route(points, speed = .9, pause = 4, phase = 0) {
 const seg = []; let total = 0;
 for (let i = 1; i < points.length; i++) {const l = hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]); seg.push(l); total += l}
 const where = d => {
  let i = 0; while (i < seg.length - 1 && d > seg[i]) {d -= seg[i]; i++}
  const a = points[i], b = points[i + 1] || a, t = seg[i] ? min(1, d / seg[i]) : 0;
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, atan2(b[0] - a[0], b[1] - a[1])];
 };
 if (!total || !speed) return () => [points[0][0], points[0][1], 0, false];
 const leg = total / speed, cycle = 2 * (leg + pause);
 return t => {
  const c = ((t + phase * cycle) % cycle + cycle) % cycle;
  let d, walking = true, back = false;
  if (c < leg) d = c * speed;
  else if (c < leg + pause) {d = total; walking = false}
  else if (c < 2 * leg + pause) {d = total - (c - leg - pause) * speed; back = true}
  else {d = 0; walking = false; back = true}
  const [u, v, a] = where(max(0, min(total - 1e-3, d)));
  return [u, v, back ? a + PI : a, walking];
 };
}

// ---- WS3: walkable ground and smooth walkers ---------------------------------
// The location's own navigation record (FRAMEWORK.md: `areas` with walk
// rectangles [u, v, half u, half v] and blocks), in the location frame. A mask
// location answers true (it supplies its own test).
export function walkable(def, margin = .3) {
 const n = def?.nav; if (!n || n.kind !== 'areas') return () => true;
 const walk = n.walk || [], blocks = n.blocks || [], C = 4, grid = new Map();
 for (const b of blocks) {
  for (let i = Math.floor((b[0] - b[2] - margin) / C); i <= Math.floor((b[0] + b[2] + margin) / C); i++)
   for (let j = Math.floor((b[1] - b[3] - margin) / C); j <= Math.floor((b[1] + b[3] + margin) / C); j++) {const k = i + ',' + j; if (!grid.has(k)) grid.set(k, []); grid.get(k).push(b)}
 }
 return (u, v) => {
  let ok = false; for (const r of walk) if (abs(u - r[0]) <= r[2] - margin && abs(v - r[1]) <= r[3] - margin) {ok = true; break}
  if (!ok) return false;
  const l = grid.get(Math.floor(u / C) + ',' + Math.floor(v / C));
  if (l) for (const b of l) if (abs(u - b[0]) <= b[2] + margin && abs(v - b[1]) <= b[3] + margin) return false;
  return true;
 };
}
// A straight segment is clear when every sample on it (every `step` metres) is walkable.
export function clearLine(ok, u0, v0, u1, v1, step = .2) {
 const n = Math.max(1, Math.ceil(hypot(u1 - u0, v1 - v0) / step));
 for (let i = 0; i <= n; i++) if (!ok(u0 + (u1 - u0) * i / n, v0 + (v1 - v0) * i / n)) return false;
 return true;
}
// Make a route walkable: keep its walkable points; a blocked segment gets a
// detour point beside its middle, or the route ends before it.
export function cleanRoute(ok, pts) {
 const out = [];
 for (const p of pts) {
  if (!ok(p[0], p[1])) continue;
  const a = out[out.length - 1];
  if (!a || clearLine(ok, a[0], a[1], p[0], p[1])) {out.push(p); continue}
  const mu = (a[0] + p[0]) / 2, mv = (a[1] + p[1]) / 2, L = hypot(p[0] - a[0], p[1] - a[1]) || 1, nu = -(p[1] - a[1]) / L, nv = (p[0] - a[0]) / L;
  let fixed = false;
  for (const d of [.6, -.6, 1.2, -1.2, 2, -2, 3, -3]) {
   const m = [mu + nu * d, mv + nv * d];
   if (ok(m[0], m[1]) && clearLine(ok, a[0], a[1], m[0], m[1]) && clearLine(ok, m[0], m[1], p[0], p[1])) {out.push(m, p); fixed = true; break}
  }
  if (!fixed) break;
 }
 return out;
}
const rnd = seed => () => ((seed = Math.imul(1664525, seed) + 1013904223 >>> 0) / 4294967296);
// A live person: wanders a box (home [u, v], half [hu, hv]) or walks a route
// (ping-pong) on walkable ground `ok`. step(dt) -> {u, v, yaw, moving}.
export class Walker {
 constructor({home, half = [2, 2], route = null, ok = () => true, speed = 1.1, pause = [3, 9], seed = 1, yaw = 0}) {
  this.ok = ok; this.r = rnd(seed * 977 + 3); this.speed = speed * (.9 + .2 * this.r()); this.pause = pause;
  this.route = route ? cleanRoute(ok, route) : null; this.home = home || this.route?.[0] || [0, 0]; this.half = half;
  this.u = this.home[0]; this.v = this.home[1]; this.yaw = yaw; this.v0 = 0; this.goal = null; this.wait = this.r() * pause[1]; this.leg = 0; this.dirn = 1;
  if (!ok(this.u, this.v)) {const f = this.find(6); if (f) [this.u, this.v] = f}
 }
 find(tries = 10) {
  const [hu, hv] = this.half;
  for (let i = 0; i < tries; i++) {
   const u = this.home[0] + (this.r() * 2 - 1) * hu, v = this.home[1] + (this.r() * 2 - 1) * hv;
   if (hypot(u - this.u, v - this.v) < .8) continue;
   if (this.ok(u, v) && clearLine(this.ok, this.u, this.v, u, v)) return [u, v];
  }
  return null;
 }
 next() {
  if (this.route && this.route.length > 1) {
   const n = this.route.length;
   if (this.leg + this.dirn < 0 || this.leg + this.dirn >= n) {this.dirn = -this.dirn; this.wait = this.pause[0] + this.r() * (this.pause[1] - this.pause[0])}
   this.leg += this.dirn; return this.route[this.leg];
  }
  return this.find();
 }
 step(dt) {
  dt = Math.min(dt, .1);
  if (!this.goal) {
   this.wait -= dt;
   if (this.wait <= 0) {this.goal = this.next(); if (!this.goal) this.wait = 1 + this.r() * 2}
   this.v0 = Math.max(0, this.v0 - dt * 2.5);
  }
  if (this.goal) {
   const du = this.goal[0] - this.u, dv = this.goal[1] - this.v, d = hypot(du, dv);
   const want = Math.atan2(du, dv); let turn = want - this.yaw; turn = Math.atan2(Math.sin(turn), Math.cos(turn));
   this.yaw += turn * Math.min(1, dt * 5);
   // Set off once roughly facing the way; slow into the stop.
   const facing = Math.abs(turn) < 1, top = this.speed * Math.min(1, d / .7 + .25);
   this.v0 += ((facing ? top : 0) - this.v0) * Math.min(1, dt * 3);
   const s = Math.min(d, this.v0 * dt);
   if (d > 1e-4) {this.u += du / d * s; this.v += dv / d * s}
   if (d < .03) {
    const route = this.route && this.route.length > 1;
    this.goal = null; if (!route || this.wait <= 0) this.wait = route ? (this.r() < .3 ? 1 + this.r() * 2 : 0) : this.pause[0] + this.r() * (this.pause[1] - this.pause[0]);
    if (route) {const g = this.next(); if (g && this.wait <= 0) this.goal = g}
   }
  }
  return {u: this.u, v: this.v, yaw: this.yaw, moving: this.v0 > .15};
 }
}
