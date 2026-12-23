// Crowd kit for presentation-only townsfolk built from the shared character
// kit (ctx.make). bake() merges idle figures into one mesh per material so a
// crowd costs a handful of draw calls; baked figures do not animate, so use them
// for people standing, sitting, queueing or working in place and keep walkers
// live. pose() and dress() give each baked figure its own posture and clothes
// so a crowd does not read as clones; route() drives a live walker.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

const {PI, abs, min, max, hypot, atan2} = Math;

export function bake(figures, name = 'Crowd') {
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
