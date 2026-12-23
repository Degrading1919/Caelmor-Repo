// Brookhollow storytelling props for the flood night: household goods carried up
// from the low lanes, braziers, lanterns, sandbags, skiffs and floating wrack.
// Everything is written into a vertex-coloured accumulator in the town frame
// (u east, y up, v south) so a whole class of props is one draw call.
import * as T from 'three';

const {sin, cos, PI, abs} = Math, tau = PI * 2;
const C = (k, s = 1) => new T.Color(k).multiplyScalar(s);
export const wood = [0x6f5139, 0x8a6a48, 0x5b4330, 0x9d7a52];
export const cloth = [0xb7a585, 0x8f4d3a, 0x5d6d73, 0xd8cdb2, 0x7b6b49, 0x6c5a7a, 0x9a7b4f];

export function kit(acc, r) {
 // Oriented box: centre (u, v), base height y, yaw a.
 function box(u, y, v, w, h, d, k, a = 0, tilt = 0) {
  const ca = cos(a), sa = sin(a), ct = cos(tilt), st = sin(tilt);
  const P = (x, yy, z) => {const y2 = yy * ct - z * st, z2 = yy * st + z * ct; return [u + x * ca + z2 * sa, y + y2, v - x * sa + z2 * ca]};
  const p = [P(-w / 2, 0, -d / 2), P(w / 2, 0, -d / 2), P(w / 2, 0, d / 2), P(-w / 2, 0, d / 2)];
  const q = [P(-w / 2, h, -d / 2), P(w / 2, h, -d / 2), P(w / 2, h, d / 2), P(-w / 2, h, d / 2)], col = C(k, r(.85, 1.1));
  acc.quad(q[3], q[2], q[1], q[0], col.clone().multiplyScalar(1.1));
  acc.quad(p[0], p[1], p[2], p[3], col.clone().multiplyScalar(.6));
  for (let i = 0; i < 4; i++) {const j = (i + 1) % 4; acc.quad(p[i], p[j], q[j], q[i], col.clone().multiplyScalar([.95, .82, .9, .78][i]))}
 }
 const at = (u, v, a, x, z) => [u + x * cos(a) + z * sin(a), v - x * sin(a) + z * cos(a)];
 const rod = (a, b, w, k, n = 5) => acc.span(a, b, w, w, C(k), n);
 function chair(u, y, v, a = 0, k = 0x7b5a3a, fallen = 0) {
  if (fallen) {box(u, y, v, .46, .05, .46, k, a, PI / 2); for (const s of [-1, 1]) {const [x, z] = at(u, v, a, s * .2, .25); rod([x, y + .2, z], [x + .3 * sin(a), y + .2, z + .3 * cos(a)], .025, k)} return}
  for (const x of [-.2, .2]) for (const z of [-.2, .2]) {const [px, pz] = at(u, v, a, x, z); rod([px, y, pz], [px, y + .45, pz], .025, k)}
  box(u, y + .44, v, .48, .05, .48, k, a);
  for (const x of [-.2, .2]) {const [px, pz] = at(u, v, a, x, -.22); rod([px, y + .45, pz], [px, y + .98, pz], .024, k)}
  const [bx, bz] = at(u, v, a, 0, -.22); box(bx, y + .78, bz, .44, .16, .04, k, a);
 }
 function table(u, y, v, a = 0, upside = false, k = 0x6f5139) {
  const top = upside ? y : y + .72;
  box(u, top, v, 1.5, .06, .85, k, a);
  for (const x of [-.65, .65]) for (const z of [-.35, .35]) {const [px, pz] = at(u, v, a, x, z); rod([px, upside ? y + .06 : y, pz], [px, upside ? y + .76 : y + .72, pz], .035, k)}
 }
 function chest(u, y, v, a = 0, k = 0x84482e) {
  box(u, y, v, .95, .5, .56, k, a); box(u, y + .5, v, .97, .14, .58, C(k).multiplyScalar(1.1).getHex(), a);
  for (const x of [-.32, .32]) {const [px, pz] = at(u, v, a, x, 0); box(px, y - .01, pz, .06, .66, .6, 0x3b3530, a)}
 }
 function roll(u, y, v, a = 0, k = cloth[(r() * cloth.length) | 0], len = .9, rad = .17) {
  const [x0, z0] = at(u, v, a, -len / 2, 0), [x1, z1] = at(u, v, a, len / 2, 0);
  acc.span([x0, y + rad, z0], [x1, y + rad, z1], rad, rad, C(k), 8);
  for (const s of [-.3, .3]) {const [x, z] = at(u, v, a, s * len, 0); acc.span([x - .01, y + rad, z], [x + .01, y + rad, z], rad + .012, rad + .012, C(0x5a4632), 8)}
 }
 function sack(u, y, v, k = 0xa48c62, s = 1) {
  const n = 7, h = .55 * s, w = .24 * s, pt = (i, t) => {const a = tau * i / n, b = w * (.8 + .35 * sin(t * PI) - .25 * t * t); return [u + b * cos(a), y + t * h, v + b * sin(a)]};
  for (let i = 0; i < n; i++) for (const t of [0, .5]) acc.quad(pt(i, t), pt(i + 1, t), pt(i + 1, t + .5), pt(i, t + .5), C(k, r(.85, 1.08)));
  for (let i = 0; i < n; i++) acc.tri(pt(i, 1), pt(i + 1, 1), [u, y + h + .07 * s, v], C(k, .8));
 }
 function bundle(u, y, v, a = 0, k = cloth[(r() * cloth.length) | 0], s = 1) {
  box(u, y, v, .62 * s, .34 * s, .44 * s, k, a); box(u, y + .3 * s, v, .3 * s, .14 * s, .26 * s, k, a + .7);
 }
 function barrel(u, y, v, s = 1, lying = 0, a = 0) {
  const n = 10;
  if (lying) {
   const [x0, z0] = at(u, v, a, -.42 * s, 0), [x1, z1] = at(u, v, a, .42 * s, 0);
   acc.span([x0, y + .3 * s, z0], [u, y + .3 * s + 0, v], .27 * s, .31 * s, C(wood[(r() * 4) | 0]), n);
   acc.span([u, y + .3 * s, v], [x1, y + .3 * s, z1], .31 * s, .27 * s, C(wood[(r() * 4) | 0]), n);
   return;
  }
  const P = (i, t) => [u + .3 * s * cos(tau * i / n) * (.88 + .12 * sin(t * PI)), y + t * .82 * s, v + .3 * s * sin(tau * i / n) * (.88 + .12 * sin(t * PI))];
  for (let i = 0; i < n; i++) {const c = C(wood[i % 4]); acc.quad(P(i, 0), P(i + 1, 0), P(i + 1, .5), P(i, .5), c); acc.quad(P(i, .5), P(i + 1, .5), P(i + 1, 1), P(i, 1), c); acc.tri(P(i, 1), P(i + 1, 1), [u, y + .82 * s, v], C(0x6a5038))}
 }
 function crate(u, y, v, a = 0, s = .7) {box(u, y, v, s, s * .8, s * .75, 0x9d7a52, a); for (const z of [-1, 1]) {const [x, w] = at(u, v, a, 0, z * s * .38); box(x, y + s * .1, w, s * 1.02, .06, .04, 0x6f5139, a)}}
 function basket(u, y, v, k = 0xa98a55, s = 1) {
  const n = 9, P = (i, t) => [u + (.2 + .07 * t) * s * cos(tau * i / n), y + t * .32 * s, v + (.2 + .07 * t) * s * sin(tau * i / n)];
  for (let i = 0; i < n; i++) acc.quad(P(i, 0), P(i + 1, 0), P(i + 1, 1), P(i, 1), C(k, i % 2 ? .85 : 1.05));
 }
 function sandbags(u, y, v, a, n = 5, rows = 2) {
  for (let row = 0; row < rows; row++) for (let i = 0; i < n - row; i++) {const [x, z] = at(u, v, a, (i - (n - row - 1) / 2) * .52, 0); box(x, y + row * .19, z, .5, .2, .32, 0x9d8a62, a + r(-.08, .08))}
 }
 // Handcart heaped with what a household could carry.
 function handcart(u, y, v, a = 0, load = true) {
  box(u, y + .55, v, 1.6, .08, .95, 0x7a5a3c, a, -.08);
  for (const s of [-1, 1]) {const [x, z] = at(u, v, a, s * .78, 0); box(x, y + .55, z, .06, .32, .95, 0x6f5139, a)}
  for (const s of [-1, 1]) for (let i = 0; i < 10; i++) {
   const R = .42, W = (t, o) => {const [x, z] = at(u, v, a, .1 + R * cos(t), s * (.55 + o)); return [x, y + .42 + R * sin(t), z]}, t0 = tau * i / 10, t1 = tau * (i + 1) / 10;
   acc.quad(W(t0, 0), W(t1, 0), W(t1, .07), W(t0, .07), C(0x4b3a2a));
   const [hx, hz] = at(u, v, a, .1, s * .585);
   acc.tri(W(t0, .035), W(t1, .035), [hx, y + .42, hz], C(0x5b4636));
  }
  for (const s of [-1, 1]) {const [x0, z0] = at(u, v, a, -.8, s * .4), [x1, z1] = at(u, v, a, -1.9, s * .35); rod([x0, y + .6, z0], [x1, y + .05, z1], .035, 0x6f5139)}
  if (load) {bundle(u + .2 * cos(a), y + .62, v, a, undefined, 1); roll(u, y + .64, v, a + .2, undefined, 1.1, .16); chair(u - .3 * cos(a), y + .62, v + .3 * sin(a), a + 2, 0x7b5a3a); sack(u + .5 * cos(a), y + .62, v - .5 * sin(a))}
 }
 function brazier(u, y, v) {
  for (let i = 0; i < 3; i++) {const t = tau * i / 3; rod([u + .42 * cos(t), y, v + .42 * sin(t)], [u + .3 * cos(t), y + .62, v + .3 * sin(t)], .025, 0x2e2a28)}
  const n = 10, P = (i, t) => [u + (.24 + .14 * t) * cos(tau * i / n), y + .56 + t * .28, v + (.24 + .14 * t) * sin(tau * i / n)];
  for (let i = 0; i < n; i++) acc.quad(P(i, 0), P(i + 1, 0), P(i + 1, 1), P(i, 1), C(0x3a3330, r(.8, 1.1)));
  for (let i = 0; i < n; i++) acc.tri(P(i, 0), P(i + 1, 0), [u, y + .56, v], C(0x2a2624));
 }
 // Flat-bottomed skiff, bow along +x of yaw a, waterline at y.
 function skiff(u, y, v, a, L = 3.6, W = .62, k = 0x6b5640) {
  const pt = (i, s, t) => {const x = (i / 8 - .5) * L, taper = 1 - abs(i / 8 - .5) ** 2.2 * 1.6, e = W * taper * (.82 + .18 * t); const [px, pz] = at(u, v, a, x, s * e); return [px, y - .14 + t * .42 + .1 * (i / 8 - .5) ** 2 * 4, pz]};
  for (let i = 0; i < 8; i++) {
   for (const s of [-1, 1]) {acc.quad(pt(i, s, 0), pt(i + 1, s, 0), pt(i + 1, s, 1), pt(i, s, 1), C(i % 2 ? k : 0x5d4a37, r(.85, 1.1))); acc.span(pt(i, s, 1), pt(i + 1, s, 1), .035, .035, C(0x8a6a48), 4)}
   acc.quad(pt(i, -1, .05), pt(i, 1, .05), pt(i + 1, 1, .05), pt(i + 1, -1, .05), C(0x4b3a2a));
   if (i === 2 || i === 5) {const [p, q] = [pt(i, -1, .7), pt(i, 1, .7)]; acc.span(p, q, .05, .05, C(0x8a6a48), 4)}
  }
 }
 function lanternPost(u, y, v, h = 2.6, arm = .55, a = 0) {
  rod([u, y, v], [u, y + h, v], .07, 0x4b3a2a, 6);
  const [x, z] = at(u, v, a, arm, 0);
  rod([u, y + h - .08, v], [x, y + h - .08, z], .03, 0x2e2a28, 4);
  return [x, y + h - .38, z];
 }
 return {box, chair, table, chest, roll, sack, bundle, barrel, crate, basket, sandbags, handcart, brazier, skiff, lanternPost, rod, at};
}
