// Greyharrow's residents: presentation-only townsfolk with roles and simple
// routines (walk a route and pause, stand a post, work at a spot). Quest NPCs
// stay with the host; these only give the town its life.
//
// WS3: walkers follow their route on the town's walkable ground (kit/crowd.js
// Walker: blocked segments are rerouted round the obstacle or dropped), ease in
// and out of each stop and pause with varied idles; the legs follow the
// measured speed (core/anim.js figure). Three stay put on purpose: the gate
// watch at his post, the ice poler on his deck and the sitter on her bench.
import * as T from 'three';
import {col} from '../../kit/mesher.js';
import {mesher} from '../../kit/glass.js';
import {walkable, Walker} from '../../kit/crowd.js';
import {figure as stride} from '../../core/anim.js';

const {sin, cos, PI, abs, max, min, hypot, atan2, floor} = Math;

// [role, seed, route (u, v points), speed m/s, pause s, pole?]
const PEOPLE = [
 ['gate watch', 3, [[-47.6, 47.2]], 0, 0],
 ['gate watch', 9, [[-52.6, 39.4], [-47.2, 39.4]], .5, 6],
 ['carter', 5, [[-50, 75], [-50, 47], [-49, 39.5], [-41, 35], [-29, 29.6], [-17, 24.5], [-6, 22]], 1.05, 4],
 ['baker', 2, [[-31, 32.6], [-21, 27.7], [-12, 24.2]], .8, 9],
 ['water carrier', 8, [[5.4, 14.2], [2.2, 4], [2.4, -10], [6.8, -11.2]], .85, 7],
 ['trestle hand', 1, [[-4, 36.4], [6, 34]], .75, 5],
 ['militia', 4, [[1.6, 39.6], [-1.6, 39.6]], .4, 8],
 ['child', 11, [[-3, 31], [3, 29], [1, 34], [-4, 33]], 1.5, 1.5],
 ['dock hand', 6, [[31.5, 51], [26, 51.6], [26, 62.5]], .9, 5],
 ['dock hand', 10, [[14.5, 52.6], [22, 52.6], [31.8, 47.8], [31, 44], [24, 39]], .9, 6],
 ['ice poler', 7, [[36.2, 62.4]], 0, 0, true],
 ['villager', 12, [[2, -3], [2.2, -14], [1.2, -30], [0, -43]], .95, 6],
 ['villager', 13, [[16, 23.6], [30, 23.2], [30.5, 8], [27, 1]], .9, 7],
 ['bank walker', 14, [[31, 44], [40, 49.5], [47, 55], [52, 62]], .8, 10],
 ['sitter', 8, [[-11.1, 5.4]], 0, 0],
 // The watch walks the rampart behind the palisade, in pairs, a little apart.
 ['militia', 15, [[-58, -40.8], [-36, -41], [-15, -41.4]], .7, 12],
 ['militia', 16, [[15, -41.4], [34, -41], [51, -40.7]], .7, 12],
 // A buyer between the stalls and the well with her basket; a porter to the docks.
 ['villager', 17, [[-11.6, 11.6], [-6, 13.4], [3.2, 12.6]], .8, 8],
 ['porter', 18, [[-4, 24], [10, 34], [18, 36.5], [26, 39], [31, 44], [30.5, 49.8]], .95, 9],
 ['villager', 19, [[-17, 24.5], [-29, 29.6], [-29.8, 18], [-30.5, 6]], .85, 10]
];

export function* residents(env) {
 const {add, ticks, ctx, world, W} = env, list = [];
 const Hg = (u, v) => world.seat(...W(u, v)), ok = walkable(ctx.def, .3);
 for (const [role, seed, route, speed, pause, pole] of PEOPLE) {
  const o = ctx.make(role === 'sitter' ? 'sit' : 'person', seed);
  o.traverse(m => {if (m.isMesh) {m.castShadow = true; m.receiveShadow = true}});
  if (role === 'child') o.scale.setScalar(.72);
  if (pole) {
   const k = mesher(seed * 7);
   k.span('oak', [0, 0, 0], [0, 0, 4.2], .028, .024, col(0x9b7c56), 5);
   k.span('iron', [0, 0, 4.2], [0, .12, 4.45], .02, .012, col(0x3a3836), 4);
   const p = k.build('Ice pole'); p.position.set(.22, 1.05, .15); o.add(p); o.userData.pole = p;
  }
  // Route lengths for ping-pong travel.
  const seg = []; let total = 0;
  for (let i = 1; i < route.length; i++) {const l = hypot(route[i][0] - route[i - 1][0], route[i][1] - route[i - 1][1]); seg.push(l); total += l}
  const w = total && speed ? new Walker({route, ok, speed: role === 'child' ? 1.1 : max(.9, min(1.25, speed * 1.15)), pause: [pause * .7, pause * 1.3], seed: seed * 53 + list.length}) : null;
  list.push({o, role, route, speed, pause, seg, total, w, phase: (seed * 1.37) % 1});
  add(o, 'Resident ' + role);
  if (list.length % 4 === 0) yield;
 }
 const where = (p, d) => {
  let i = 0; while (i < p.seg.length - 1 && d > p.seg[i]) {d -= p.seg[i]; i++}
  const a = p.route[i], b = p.route[i + 1], t = min(1, d / p.seg[i]);
  return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, atan2(b[0] - a[0], b[1] - a[1])];
 };
 const near = new T.Vector3(), eye = new T.Vector3();
 ticks.push((t, dt, focus, cam) => {
  if (cam) cam.getWorldPosition(eye);
  for (const p of list) {
   const {o} = p;
   // Residents far from the camera are not drawn (saves a dozen draw calls each).
   if (p.w) {
    const st = p.w.step(dt); o.position.set(st.u, Hg(st.u, st.v), st.v); o.rotation.y = st.yaw;
    if (cam) {o.getWorldPosition(near); o.visible = near.distanceToSquared(eye) < 75 * 75}
    if (o.visible) stride(o, t, dt);
    continue;
   }
   if (cam) {o.getWorldPosition(near); o.visible = near.distanceToSquared(eye) < 75 * 75; if (!o.visible && p.total) continue}
   if (!p.total || !p.speed) {
    const [u, v] = p.route[0]; o.position.set(u, Hg(u, v), v);
    if (p.role === 'ice poler') {o.rotation.y = 2.6; const k = (t * .45 + p.phase) % 1; o.userData.pole.rotation.x = .55 + .35 * sin(k * PI * 2); o.userData.pole.position.z = .15 + .25 * sin(k * PI * 2)}
    else if (p.role === 'sitter') o.rotation.y = 0;
    else o.rotation.y = .1 + .4 * sin(t * .13 + p.phase * 9);
    o.userData.tick?.(t, false);
    continue;
   }
   // Walk out, pause, walk back, pause.
   const leg = p.total / p.speed, cycle = 2 * (leg + p.pause), c = ((t + p.phase * cycle) % cycle);
   let d, walking = true, back = false;
   if (c < leg) d = c * p.speed;
   else if (c < leg + p.pause) {d = p.total; walking = false}
   else if (c < 2 * leg + p.pause) {d = p.total - (c - leg - p.pause) * p.speed; back = true}
   else {d = 0; walking = false; back = true}
   const [u, v, a] = where(p, max(0, min(p.total - 1e-3, d)));
   o.position.set(u, Hg(u, v), v);
   if (walking) o.rotation.y = back ? a + PI : a;
   o.userData.tick?.(t, walking);
  }
 });
}
