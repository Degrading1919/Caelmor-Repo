// Shared geometry helpers for every location and the verge. Vertex-coloured
// triangle accumulator with its own random source; one draw call per material.
import * as T from 'three';

const {cos, sin, abs, PI} = Math, tau = PI * 2;
// Vertex-coloured geometry accumulator with its own random source.
export class Acc {
 constructor(r) {this.r = r; this.p = []; this.c = []; this.uv = []}
 tri(a, b, c, k, l = k, m = k, uv = [0, 0, 1, 0, 1, 1]) {this.p.push(...a, ...b, ...c); for (const v of [k, l, m]) this.c.push(v.r, v.g, v.b); this.uv.push(...uv)}
 quad(a, b, c, d, k, l = k) {this.tri(a, b, c, k, k, l); this.tri(a, c, d, k, l, l, [0, 0, 1, 1, 0, 1])}
 span(a, b, r, s, col, n = 6) {
  const ax = new T.Vector3(...a), end = new T.Vector3(...b), dir = end.clone().sub(ax).normalize(), u = new T.Vector3(0, 1, 0);
  if (abs(dir.y) > .91) u.set(1, 0, 0);
  u.cross(dir).normalize(); const v = dir.clone().cross(u);
  const pt = (i, p, w) => p.clone().addScaledVector(u, w * cos(i * tau / n)).addScaledVector(v, w * sin(i * tau / n)).toArray();
  for (let i = 0; i < n; i++) {const d = col.clone().multiplyScalar(this.r(.79, 1.15)); this.quad(pt(i, ax, r), pt(i + 1, ax, r), pt(i + 1, end, s), pt(i, end, s), d); if (s > .04) this.tri(pt(i, end, s), pt(i + 1, end, s), b, col)}
 }
 get empty() {return this.p.length === 0}
 mesh(mat, name) {
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(this.p, 3)); g.setAttribute('color', new T.Float32BufferAttribute(this.c, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(this.uv, 2));
  g.computeVertexNormals(); g.computeBoundingSphere(); this.p = this.c = this.uv = null;
  const o = new T.Mesh(g, mat); o.castShadow = o.receiveShadow = true; o.name = name; return o;
 }
}
