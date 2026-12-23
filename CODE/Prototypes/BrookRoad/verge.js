// Hedgerows, field trees, riverside willows, reeds and verge grass for one
// streamed 41 m tile. Deterministic from the tile index; a generator so the
// residency pump can slice the work across frames.
import * as T from 'three';

const {sin, cos, abs, min, max, hypot, sqrt, floor, PI} = Math, tau = PI * 2;
const C = (k, s = 1) => new T.Color(k).multiplyScalar(s);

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

let kit;
function atlas(n, r, fn) {
 const c = document.createElement('canvas'); c.width = c.height = n; fn(c.getContext('2d'), n);
 const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
}
export function plantKit(time, clip, rng) {
 if (kit) return kit;
 const r = rng(4242);
 const leaves = atlas(256, r, (ctx, n) => {
  for (let i = 0; i < 330; i++) {
   const a = r(0, tau), d = sqrt(r()) * 113, x = 126 + cos(a) * d, y = 127 + sin(a) * d;
   ctx.save(); ctx.translate(x, y); ctx.rotate(a + r(-1, 1)); const l = r(6, 19), v = ~~r(142, 255);
   ctx.fillStyle = `rgb(${v},${v},${~~(v * .92)})`; ctx.beginPath(); ctx.moveTo(-l * .5, 0); ctx.quadraticCurveTo(0, -l * .72, l, 0); ctx.quadraticCurveTo(l * .2, l * .54, -l * .5, 0); ctx.fill(); ctx.restore();
  }
 });
 const slender = atlas(256, r, (ctx, n) => {
  for (let i = 0; i < 420; i++) {
   const x = r(20, 236), y = r(10, 246), v = ~~r(150, 255);
   ctx.save(); ctx.translate(x, y); ctx.rotate(PI / 2 + r(-.35, .35)); ctx.fillStyle = `rgb(${v},${v},${~~(v * .9)})`;
   ctx.beginPath(); ctx.ellipse(0, 0, r(7, 15), r(1.3, 2.4), 0, 0, tau); ctx.fill(); ctx.restore();
  }
 });
 const blades = atlas(256, r, c => {
  for (let i = 0; i < 70; i++) {
   const x = r(45, 210), p = x + r(-77, 77), y = r(13, 237), w = r(1, 4.3), v = ~~r(178, 255);
   c.fillStyle = `rgb(${v},${v},${~~(v * .92)})`; c.beginPath(); c.moveTo(x - w, 256); c.quadraticCurveTo(x, (256 + y) * .5, p, y); c.quadraticCurveTo(x + w * 1.5, (256 + y) * .5, x + w, 256); c.fill();
  }
 });
 const bark = atlas(256, r, (c, n) => {
  c.fillStyle = '#dcd6cc'; c.fillRect(0, 0, n, n);
  for (let i = 0; i < 2600; i++) {c.fillStyle = r() < .5 ? '#3a2e24' : '#fffaf0'; c.globalAlpha = r(.05, .3); c.fillRect(r(0, n), r(0, n), r(.8, 3), r(4, 30))}
 });
 bark.wrapS = bark.wrapT = T.RepeatWrapping;
 function wind(map, amount, canopy) {
  const m = new T.MeshLambertMaterial({map, alphaTest: .32, vertexColors: true, side: T.DoubleSide});
  m.onBeforeCompile = s => {
   s.uniforms.time = time; s.uniforms.clipDistance = clip;
   s.fragmentShader = 'uniform float clipDistance;\n' + s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(mix(normal,mat3(viewMatrix)*vec3(0.,1.,0.), ' + (amount < .05 ? '0.91' : '0.52') + '));');
   if (canopy) s.fragmentShader = s.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
    if(clipDistance>0. && (vViewPosition.z<clipDistance*.61 || (length(vViewPosition.xy)<1.65 && vViewPosition.z<clipDistance-.42)))discard;`);
   s.vertexShader = 'uniform float time;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.x += ' + amount + '*uv.y*(sin(time*1.7+position.z*.54+position.x*.6)+.35*sin(time*3.+position.x*2.));');
  };
  m.customProgramCacheKey = () => 'brook-' + amount + canopy;
  return m;
 }
 const trunk = new T.MeshLambertMaterial({vertexColors: true, side: T.DoubleSide, map: bark});
 trunk.onBeforeCompile = s => {
  s.uniforms.clipDistance = clip;
  s.fragmentShader = 'uniform float clipDistance;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
   if(clipDistance>0. && length(vViewPosition.xy)<1.2 && vViewPosition.z<clipDistance-.6)discard;`);
 };
 trunk.customProgramCacheKey = () => 'brook-trunk';
 kit = {leaf: wind(leaves, .065, true), willow: wind(slender, .09, true), grass: wind(blades, .046, false),
  bark: trunk, plain: new T.MeshLambertMaterial({vertexColors: true, side: T.DoubleSide})};
 for (const [k, m] of Object.entries(kit)) m.name = 'Lowmark verge ' + k;
 return kit;
}

// ---- Plant builders -------------------------------------------------------
function broadTree(A, x, y, z, h, r, hue) {
 const {wood, crown} = A, s = h / 9, rad = .315 * s, at = (u, v, w) => [x + u * s, y + v * s, z + w * s];
 const brown = C(r() > .5 ? 0x69523d : 0x594736);
 function cloud(p, w) {
  for (let i = 0; i < 12; i++) {
   const a = r(0, tau), e = r(-.5, .72), l = r(.57, 1.22) * w, b = r(0, tau), d = w * r(.18, .89);
   const X = p[0] + cos(b) * d, Y = p[1] + r(-.62, .62) * w, Z = p[2] + sin(b) * d;
   const c = C(hue, r(.7, 1.29) * (.43 + .73 * (Y - y) / h)), D = c.clone().multiplyScalar(1.22);
   const pt = (i, j) => [X + l * (i * cos(a) - j * sin(a) * cos(e)), Y + j * l * (sin(e) + .49), Z + l * (i * sin(a) + j * cos(a) * cos(e))];
   crown.quad(pt(-1, -.62), pt(1, -.62), pt(1, .62), pt(-1, .62), c, D);
  }
 }
 const p = at(0, -.1, 0), q = at(r(-.33, .33), 2.17, r(-.27, .27)), t = at(.1, 3.7, -.1);
 wood.span(p, q, rad * 1.35, rad, brown, 8); wood.span(q, t, rad, rad * .79, brown, 8);
 for (let j = 0; j < 5; j++) {const a = j * 1.26 + r(0, .4), U = cos(a), V = sin(a); wood.span(at(U * .3, 1.2, V * .3), at(U * 1.5, -.1, V * 1.5), .14 * s, .03 * s, brown, 5)}
 const phase = r(0, 2);
 for (let j = 0; j < 6; j++) {
  const a = phase + j * 2.4, u = cos(a), v = sin(a), d = r(1.7, 3.44), e = r(3.65, 5.21), b = at(u * d * .6, e, v * d * .6), c = at(u * d, e + 1, v * d), rr = r(.135, .237) * s;
  wood.span(j % 3 ? t : q, b, rr * 1.43, rr, brown, 6); wood.span(b, c, rr, .104 * s, brown, 5);
  for (let k = 0; k < 2; k++) {const rot = a + r(-1.48, 1.48), E = at(u * d + cos(rot) * 1.21, e + r(1.58, 3.35), v * d + sin(rot) * 1.21); wood.span(c, E, .081 * s, .024 * s, brown, 4); cloud(E, s * r(1.04, 1.92))}
 }
 cloud(at(0, 8.4, .3), 2 * s);
}
// Pollard willow: squat trunk, swollen head, a fan of straight rods and narrow leaves.
function willow(A, x, y, z, h, r) {
 const {wood, soft} = A, lean = r(-.25, .25), head = [x + lean, y + h * .32, z + lean * .4], bark = C(0x6a5d4c), hue = r() < .5 ? 0x8f9c6a : 0x7d8e5c;
 wood.span([x, y - .1, z], head, .36 * h / 6, .42 * h / 6, bark, 9);
 wood.span(head, [head[0], head[1] + .35, head[2]], .45 * h / 6, .3 * h / 6, bark, 9);
 for (let i = 0; i < 22; i++) {
  const a = r(0, tau), tilt = r(.05, .5), l = h * r(.45, .72), top = [head[0] + cos(a) * tilt * l, head[1] + .3 + l * (1 - tilt * .3), head[2] + sin(a) * tilt * l];
  wood.span([head[0] + cos(a) * .2, head[1] + .3, head[2] + sin(a) * .2], top, .045, .015, C(0x7d6040), 4);
  for (let k = 0; k < 4; k++) {
   const f = .35 + k * .18, X = head[0] + (top[0] - head[0]) * f, Y = head[1] + .3 + (top[1] - head[1] - .3) * f, Z = head[2] + (top[2] - head[2]) * f;
   const w = r(.5, .95), droop = r(.4, .9), b = r(0, tau), c = C(hue, r(.75, 1.25) * (.6 + .5 * f)), d = c.clone().multiplyScalar(1.18);
   soft.quad([X - cos(b) * w, Y, Z - sin(b) * w], [X + cos(b) * w, Y, Z + sin(b) * w], [X + cos(b) * w, Y - droop, Z + sin(b) * w], [X - cos(b) * w, Y - droop, Z - sin(b) * w], c, d);
  }
 }
}
function shrub(A, x, y, z, h, w, r, hue = 0x5f6e34) {
 for (let i = 0; i < 7; i++) {
  const a = r(0, tau), l = w * r(.55, 1), X = x + r(-w, w) * .6, Y = y + h * r(.25, .95), Z = z + r(-w, w) * .4, e = r(-.3, .6);
  const c = C(hue, r(.65, 1.2) * (.55 + .55 * (Y - y) / h)), d = c.clone().multiplyScalar(1.2);
  const pt = (i, j) => [X + l * (i * cos(a) - j * sin(a) * cos(e)), Y + j * l * (sin(e) + .45), Z + l * (i * sin(a) + j * cos(a) * cos(e))];
  A.crown.quad(pt(-1, -.62), pt(1, -.62), pt(1, .62), pt(-1, .62), c, d);
 }
 if (r() < .5) A.wood.span([x, y - .05, z], [x + r(-.2, .2), y + h * .6, z], .05, .03, C(0x4f3f30), 4);
}
function clump(A, x, y, z, h, w, c) {
 for (let j = 0; j < 2; j++) {const a = A.r(0, PI), u = w * cos(a), v = w * sin(a); A.floor.quad([x - u, y, z - v], [x + u, y, z + v], [x + u + .07, y + h, z + v], [x - u + .07, y + h, z - v], c.clone().multiplyScalar(.52), c)}
}
function reeds(A, x, y, z, n, r) {
 for (let k = 0; k < n; k++) {
  const a = r(0, tau), u = cos(a), v = sin(a), l = r(.6, 1.9), w = r(.019, .05), d = r(.17, .8), X = x + r(-.3, .3), Z = z + r(-.3, .3);
  const at = (t, i) => [X + u * t * t * d + w * v * i, y + l * (t * 1.62 - t * t * .75), Z + v * t * t * d - w * u * i], c = C(r() > .57 ? 0xaf9d43 : 0x89914a, r(.66, 1.41));
  A.stems.quad(at(0, -1), at(0, 1), at(.58, .71), at(.58, -.71), c.clone().multiplyScalar(.35), c); A.stems.tri(at(.58, -.71), at(.58, .71), at(1, 0), c, c, c.clone().multiplyScalar(1.47));
  if (k === 0 && r() < .5) {A.stems.span([x, y, z], [x + .05, y + l * 1.05, z], .02, .016, C(0x855335), 4); A.stems.span([x + .05, y + l * 1.05, z], [x + .06, y + l * 1.05 + .16, z], .032, .026, C(0x6b3d22), 5)}
 }
}
function fence(A, a, b, y0, y1, r) {
 const n = Math.max(1, Math.round(hypot(b[0] - a[0], b[1] - a[1]) / 2.4)), post = C(0x6b5440), rail = C(0x8a6d4f);
 const P = i => [a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n], Y = i => y0 + (y1 - y0) * i / n;
 for (let i = 0; i <= n; i++) {const [x, z] = P(i); A.wood.span([x, Y(i) - .1, z], [x + r(-.03, .03), Y(i) + 1.1, z], .07, .06, post, 5)}
 for (let i = 0; i < n; i++) for (const h of [.45, .9]) {if (r() < .08) continue; const [x, z] = P(i), [X, Z] = P(i + 1); A.wood.span([x, Y(i) + h + r(-.04, .04), z], [X, Y(i + 1) + h + r(-.04, .04), Z], .04, .04, rail, 4)}
}

// ---- Tile generator ---------------------------------------------------------
export function* verge(t) {
 const {i, j, x0, z0, size, ground, water, road, river, outside, toTown, rng, materials, clip, time} = t;
 const r = rng(9001 + i * 7919 + j * 104729);
 const kitM = plantKit(time, clip, rng);
 const A = {r, wood: new (Acc)(r), crown: new Acc(r), soft: new Acc(r), floor: new Acc(r), stems: new Acc(r), flower: new Acc(r)};
 const inTown = (x, z) => {const [u, v] = toTown(x, z); return u > -100 && u < 100 && v > -80 && v < 100};
 const blocked = (x, z) => outside(x, z) <= 0 || inTown(x, z);
 const meadow = (x, z) => .5 + .25 * sin(x * .7 + sin(z * 1.1)) + .25 * sin(z * 1.45 - x * .34);
 yield;
 // Hedgerows a few metres off the road, with gates and gaps.
 // Walk the road and keep stations whose offset point falls in this tile, so
 // hedges stay continuous across tile edges. Gaps come from station noise.
 for (let s = 0; s < road.length; s += .95) {
  const p = road.at(s);
  for (const side of [-1, 1]) {
   const off = 6.1 + .9 * sin(s * .13 + side) + r(-.35, .35), x = p.x - p.dz * side * off, z = p.z + p.dx * side * off;
   if (x < x0 || x >= x0 + size || z < z0 || z >= z0 + size || blocked(x, z)) continue;
   const gate = sin(s * .045 + side * 1.7) > .86 || sin(s * .31 + side * 4) > .97;
   const rv = river(x, z);
   if (gate || rv.d < rv.half + 4 || road.near(x, z, 8).d < 5) continue;
   const y = ground(x, z), tall = .5 + .5 * sin(s * .05 + side * 2.3);
   shrub(A, x, y, z, r(1.3, 2.1) + tall * 1.1, r(.9, 1.5), r, r() < .25 ? 0x6b7233 : r() < .5 ? 0x4f6236 : 0x5c6b3a);
   if (r() < .25) shrub(A, x + r(-.6, .6), y, z + r(-.6, .6), r(.6, 1.1), r(.6, 1), r, 0x77803e);
   if (r() < .022 + .03 * tall) broadTree(A, x, y - .1, z, r(8, 12.5), r, r() < .5 ? 0x7a7d35 : 0x667534);
  }
 }
 yield;
 // Riverside willows and alders, reeds along the water's edge.
 for (let k = 0; k < 90; k++) {
  const x = x0 + r(0, size), z = z0 + r(0, size);
  if (blocked(x, z)) continue;
  const rv = river(x, z);
  if (rv.d > rv.half + 9) continue;
  const y = ground(x, z);
  if (rv.d > rv.half + 1.5 && rv.d < rv.half + 6.5 && r() < .16 && road.near(x, z, 9).d > 7) {willow(A, x, y, z, r(4.5, 7.5), r); if (k % 3 === 0) yield}
  else if (rv.d > rv.half - 2.2 && rv.d < rv.half + 1.8) reeds(A, x, max(y, rv.level - .3) - .05, z, 14, r);
 }
 yield;
 // Field trees and distant copses.
 for (let k = 0; k < 14; k++) {
  const x = x0 + r(0, size), z = z0 + r(0, size);
  if (blocked(x, z)) continue;
  const rd = road.near(x, z, 30), rv = river(x, z);
  if (rd.d < 9 || rv.d < rv.half + 6) continue;
  const copse = sin(x * .021 + 1.3) * cos(z * .017) > .35;
  if (!copse && r() > .28) continue;
  broadTree(A, x, ground(x, z) - .1, z, r(7, 13), r, r() > .8 ? 0xb29839 : r() > .4 ? 0x868637 : 0x617134);
  yield;
 }
 // Fences and a gate post where the hedge breaks.
 for (let s = 0; s < 3; s++) {
  const x = x0 + r(0, size), z = z0 + r(0, size), rd = road.near(x, z, 10);
  if (rd.d < 5 || rd.d > 7 || blocked(x, z)) continue;
  const p = road.at(rd.s), side = rd.side || 1, ox = -p.dz * side * 6, oz = p.dx * side * 6;
  const a = [p.x + ox - p.dx * 4, p.z + oz - p.dz * 4], b = [p.x + ox + p.dx * 4, p.z + oz + p.dz * 4];
  if (blocked(...a) || blocked(...b)) continue;
  fence(A, a, b, ground(...a), ground(...b), r);
 }
 yield;
 // Verge grass and flowers.
 const count = 1500;
 for (let k = 0; k < count; k++) {
  const x = x0 + r(0, size), z = z0 + r(0, size);
  if (blocked(x, z)) continue;
  const y = ground(x, z), w = water(x, z);
  if (y < w + .02) continue;
  const rd = road.near(x, z, 8), q = meadow(x, z);
  if (rd.d < r(2.2, 3.1) || q < .18) continue;
  const near = 1 - smooth(4, 26, rd.d);
  if (r() > .35 + .65 * near) continue;
  const al = r(.17, .5) * (.53 + q) * min(1, (rd.d - 2) * .5), tone = C(q > .73 ? 0xc6ae53 : q > .4 ? 0x96a042 : 0x71813d, r(.75, 1.3));
  clump(A, x, y - .04, z, al, r(.21, .57), tone);
  if (k % 31 === 0 && near > .3 && q > .45) {
   const col = C(r() > .35 ? 0xffefb2 : r() > .3 ? 0xedb549 : 0xaf91db, 1.32);
   for (let n = 0; n < 9; n++) {const X = x + r(-.42, .42), Z = z + r(-.33, .33), Y = y + r(.12, .36), ww = r(.02, .045); A.flower.tri([X - .009, y, Z], [X + .009, y, Z], [X + .018, Y, Z], C(0x586236)); for (let l = 0; l < 5; l++) {const a = l * tau / 5; A.flower.tri([X + .018, Y, Z], [X + .018 + ww * cos(a) - ww * .35 * sin(a), Y + .012, Z + ww * sin(a) + ww * .35 * cos(a)], [X + .018 + ww * cos(a) + ww * .35 * sin(a), Y + .018, Z + ww * sin(a) - ww * .35 * cos(a)], C(0xe29239), col, col)}}
  }
  if (k % 400 === 399) yield;
 }
 const g = new T.Group(); g.name = `Verge ${i},${j}`;
 const add = (acc, m, name, shadow = true) => {if (acc.empty) return; const o = acc.mesh(m, name); o.castShadow = shadow; g.add(o)};
 add(A.wood, kitM.bark, 'trunks'); add(A.crown, kitM.leaf, 'crowns'); add(A.soft, kitM.willow, 'willow leaves');
 add(A.floor, kitM.grass, 'grass', false); add(A.stems, kitM.plain, 'reeds'); add(A.flower, kitM.plain, 'flowers', false);
 return g.children.length ? g : null;
}
const smooth = (a, b, x) => {const k = max(0, min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k)};
