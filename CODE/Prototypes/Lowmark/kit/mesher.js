// Mesher: a transform-stack geometry accumulator with one vertex-coloured,
// UV-mapped buffer per material, merged into one mesh per material on build().
// Local axes: X along a wall, Y up, Z out of the face. Any location can use it.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {finishes, seeded} from './finishes.js';

const {sin, cos, PI, abs, hypot, max, min, atan2} = Math, tau = PI * 2;
const _v = new T.Vector3(), _c = new T.Color();
export const col = (k, s = 1) => (k && k.isColor ? k.clone() : new T.Color(k)).multiplyScalar(s);

export class Mesher {
 constructor(seed = 1, extra = {}) {
  this.r = seeded(seed); this.M = {...finishes().M, ...extra}; this.f = {};
  this.m = new T.Matrix4(); this.stack = [];
 }
 j(d) {return (this.r() - .5) * 2 * d}
 pick(a) {return a[Math.floor(this.r() * a.length)]}
 tone(k, d = .08) {return col(k, 1 + this.j(d))}
 buf(m) {return this.f[m] || (this.f[m] = {p: [], c: [], uv: []})}
 // Push a local frame: translate then rotate about Y (and optionally X, Z).
 push(x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0) {
  this.stack.push(this.m.clone());
  const t = new T.Matrix4().compose(new T.Vector3(x, y, z), new T.Quaternion().setFromEuler(new T.Euler(rx, ry, rz, 'YXZ')), new T.Vector3(1, 1, 1));
  this.m.multiply(t); return this;
 }
 pop() {this.m = this.stack.pop(); return this}
 within(x, y, z, ry, fn) {this.push(x, y, z, ry); fn(); this.pop()}
 P(x, y, z) {_v.set(x, y, z).applyMatrix4(this.m); return [_v.x, _v.y, _v.z]}
 // Raw triangle in already-local coordinates (transformed here).
 tri(m, a, b, c, k, l = k, n = k, uv = [0, 0, 1, 0, 1, 1]) {
  const B = this.buf(m);
  for (const p of [a, b, c]) {_v.set(p[0], p[1], p[2]).applyMatrix4(this.m); B.p.push(_v.x, _v.y, _v.z)}
  for (const q of [k, l, n]) B.c.push(q.r, q.g, q.b);
  B.uv.push(...uv);
 }
 // a, b take colour k; c, d take l. uv: 8 numbers for a, b, c, d.
 quad(m, a, b, c, d, k, l = k, uv = [0, 0, 1, 0, 1, 1, 0, 1]) {
  this.tri(m, a, b, c, k, k, l, [uv[0], uv[1], uv[2], uv[3], uv[4], uv[5]]);
  this.tri(m, a, c, d, k, l, l, [uv[0], uv[1], uv[4], uv[5], uv[6], uv[7]]);
 }
 // Rectangle in the local XY plane at depth z, facing +Z, metric UVs (scale s metres per tile).
 plane(m, x0, y0, x1, y1, z, k, l = k, s = 2, ou = 0, ov = 0) {
  this.quad(m, [x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], k, l, [(x0 + ou) / s, (y0 + ov) / s, (x1 + ou) / s, (y0 + ov) / s, (x1 + ou) / s, (y1 + ov) / s, (x0 + ou) / s, (y1 + ov) / s]);
 }
 // Oriented box centred at (x, y, z), size w (X), h (Y), d (Z); rotation about Z (a) then Y (ry).
 // uv: 'grain' (texture V along the longest edge, for timber), a number (metric scale) or 'unit'.
 box(m, x, y, z, w, h, d, k, {a = 0, ry = 0, rx = 0, uv = 'grain', top = null, faces = 63} = {}) {
  const ca = cos(a), sa = sin(a), cy = cos(ry), sy = sin(ry), cx = cos(rx), sx = sin(rx);
  const p = (u, v, t) => {
   let X = u * w / 2, Y = v * h / 2, Z = t * d / 2;
   let X1 = X * ca - Y * sa, Y1 = X * sa + Y * ca; X = X1; Y = Y1;
   Y1 = Y * cx - Z * sx; let Z1 = Y * sx + Z * cx; Y = Y1; Z = Z1;
   X1 = X * cy + Z * sy; Z1 = -X * sy + Z * cy;
   return [x + X1, y + Y, z + Z1];
  };
  const kk = k, tt = top || k;
  const F = [
   [[-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1], w, h, kk, kk],
   [[1, -1, -1], [-1, -1, -1], [-1, 1, -1], [1, 1, -1], w, h, kk, kk],
   [[-1, -1, -1], [-1, -1, 1], [-1, 1, 1], [-1, 1, -1], d, h, kk, kk],
   [[1, -1, 1], [1, -1, -1], [1, 1, -1], [1, 1, 1], d, h, kk, kk],
   [[-1, 1, 1], [1, 1, 1], [1, 1, -1], [-1, 1, -1], w, d, tt, tt],
   [[-1, -1, -1], [1, -1, -1], [1, -1, 1], [-1, -1, 1], w, d, kk, kk]];
  F.forEach(([A, B, C, D, fu, fv, c0, c1], i) => {
   if (!(faces & (1 << i))) return;
   let uv;
   if (uv === 'unit') uv = [0, 0, 1, 0, 1, 1, 0, 1];
   else if (typeof uv === 'number') uv = [0, 0, fu / uv, 0, fu / uv, fv / uv, 0, fv / uv];
   else {const o = this.r(); uv = fu > fv ? [o, 0, o, fu / 1.7, o + max(fv, .1) / .45, fu / 1.7, o + max(fv, .1) / .45, 0] : [o, 0, o + max(fu, .1) / .45, 0, o + max(fu, .1) / .45, fv / 1.7, o, fv / 1.7]}
   if (typeof this._uv === 'function') uv = this._uv(uv);
   this.quad(m, p(...A), p(...B), p(...C), p(...D), c0, c1, uv);
  });
 }
 // Beam between two local points with a square section of t x e (e: depth along Z).
 beam(m, x0, y0, x1, y1, z, t, e, k, opts = {}) {
  this.box(m, (x0 + x1) / 2, (y0 + y1) / 2, z, t, hypot(x1 - x0, y1 - y0), e, k, {a: atan2(x0 - x1, y1 - y0), ...opts});
 }
 // Tapered cylinder from a to b (local points), radii r0, r1, n sides.
 span(m, a, b, r0, r1, k, n = 7, cap = true) {
  const A = new T.Vector3(...a), B = new T.Vector3(...b), dir = B.clone().sub(A), L = dir.length(); dir.normalize();
  const u = new T.Vector3(0, 1, 0); if (abs(dir.y) > .9) u.set(1, 0, 0);
  u.cross(dir).normalize(); const v = dir.clone().cross(u);
  const pt = (i, P, w) => P.clone().addScaledVector(u, w * cos(i * tau / n)).addScaledVector(v, w * sin(i * tau / n)).toArray();
  for (let i = 0; i < n; i++) {const c = col(k, 1 + this.j(.12)); this.quad(m, pt(i, A, r0), pt(i + 1, A, r0), pt(i + 1, B, r1), pt(i, B, r1), c, c, [i / n, 0, (i + 1) / n, 0, (i + 1) / n, L / 1.6, i / n, L / 1.6])}
  if (cap && r1 > .02) for (let i = 0; i < n; i++) this.tri(m, pt(i, B, r1), pt(i + 1, B, r1), b, col(k, .9));
 }
 // Surface of revolution about local Y at (x, y, z): profile [[height, radius], ...].
 lathe(m, x, y, z, profile, n, k, rough = 0) {
  const p = (i, [h, r]) => [x + r * cos(tau * i / n), y + h, z + r * sin(tau * i / n)];
  for (let g = 1; g < profile.length; g++) for (let i = 0; i < n; i++) {
   const c = col(k, 1 + this.j(rough || .06)), a = profile[g - 1], b = profile[g];
   const uv = [i / n, a[0], (i + 1) / n, a[0], (i + 1) / n, b[0], i / n, b[0]];
   if (b[1] < 1e-4) this.tri(m, p(i, a), p(i + 1, a), p(i, b), c, c, c, uv.slice(0, 6));
   else this.quad(m, p(i, a), p(i + 1, a), p(i + 1, b), p(i, b), c, c, uv);
  }
 }
 // Catenary-ish sag between two local points (rope, chain, bunting line).
 rope(m, a, b, sag, r, k, n = 8, sides = 4) {
  let prev = a;
  for (let i = 1; i <= n; i++) {
   const t = i / n, q = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t];
   this.span(m, prev, q, r, r, k, sides, false); prev = q;
  }
 }
 get empty() {return Object.values(this.f).every(b => !b.p.length)}
 build(name, {shadow = true, receive = true} = {}) {
  const g = new T.Group(); g.name = name;
  for (const [k, B] of Object.entries(this.f)) {
   if (!B.p.length) continue;
   const geo = new T.BufferGeometry();
   geo.setAttribute('position', new T.Float32BufferAttribute(B.p, 3));
   geo.setAttribute('color', new T.Float32BufferAttribute(B.c, 3));
   geo.setAttribute('uv', new T.Float32BufferAttribute(B.uv, 2));
   geo.computeVertexNormals(); geo.computeBoundingSphere();
   const o = new T.Mesh(geo, this.M[k]); o.name = name + ' / ' + k; o.castShadow = shadow && k !== 'glow'; o.receiveShadow = receive; g.add(o);
  }
  this.f = {};
  return g;
 }
}

// Merge many separately built groups (one house each) into one mesh per
// material per cluster key, so a street of forty houses costs tens of draw
// calls. add() consumes the group's geometry (transforms it in place).
export class Clusters {
 constructor() {this.b = new Map()}
 add(group, key) {
  group.updateMatrixWorld(true);
  group.traverse(m => {
   if (!m.isMesh) return;
   const g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone(); g.applyMatrix4(m.matrixWorld);
   const k = key + '|' + m.material.uuid;
   let e = this.b.get(k); if (!e) this.b.set(k, e = {mat: m.material, list: [], key}); e.list.push(g);
  });
 }
 // Returns meshes; noShadow: material-name test for finishes that must not cast.
 build(name, {noShadow = /glass|firelight|glow|fire|paint/} = {}) {
  const out = [];
  for (const {mat, list, key} of this.b.values()) {
   const keys = Object.keys(list[0].attributes).filter(a => list.every(g => g.attributes[a]));
   for (const g of list) for (const a of Object.keys(g.attributes)) if (!keys.includes(a)) g.deleteAttribute(a);
   const geo = mergeGeometries(list); list.forEach(x => x.dispose()); if (!geo) continue; geo.computeBoundingSphere();
   const o = new T.Mesh(geo, mat); o.receiveShadow = true; o.castShadow = !noShadow.test(mat.name); o.name = name + ' ' + key + ' / ' + mat.name; out.push(o);
  }
  this.b.clear();
  return out;
 }
}
