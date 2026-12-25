// Shared human figure for the player, peers, quest NPCs and townsfolk (WS3).
// One builder, one material (vertex colours over a homespun weave, with flat
// texels for skin, leather and metal and a strand block for hair), so every
// figure shares the existing figure shader program. The rig keeps the part
// names and leg lengths core/anim.js and kit/crowd.js drive (Doublet, Head,
// Sleeve > Cuff, Breeches > Gaiter > Boot; hip 0.882, thigh 0.408, shin 0.378,
// sole 0.099), so the speed-matched gait and the crowd poses work unchanged.
//
// Faces are built for two distances: shapes that read from the gameplay camera
// (brows, beard, hair silhouette, eye whites, nose) and detail for the dialogue
// portrait (iris, lids, lips, ears, mouth line). Clothing is layered for
// silhouette: tunic, smock, jerkin, coat, apron, dress, shawl, hood, cap.
// Capes, coat tails, skirts and aprons are cloth: small verlet sheets that hang
// from the body, trail with motion and wind, and push off the torso and legs
// (Drape below). They step from core/anim.js while a figure is near the focus.
//
// make(kind, seed, name) is a drop-in for the Whisperflow caravan make():
// 'person', 'player' and 'sit' build a human; any other kind (cart, horse,
// trunk) is the caravan piece.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {make as caravan} from '../whisperflow/caravan.js';

const {PI, sin, cos, abs, min, max, sqrt, exp, floor} = Math, TAU = PI * 2;
const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
function die(n) {return () => ((n = Math.imul(1664525, n) + 1013904223 >>> 0) / 4294967296)}
const hash = (a, b = 0) => (((a * 2654435761) ^ (b * 40503 + 0x9e37)) >>> 0) % 100003;

// ---- Material: one for every figure -----------------------------------------
// Canvas regions (v is flipped by the texture): x 0-30, y 0-30 flat white
// (skin, leather, metal); x 0-30, y 34-256 hair strands; x >= 34 woven cloth.
const FLAT = [14 / 256, 1 - 14 / 256];
let MAT = null;
export function material() {
 if (MAT) return MAT;
 const c = document.createElement('canvas'); c.width = c.height = 256;
 const g = c.getContext('2d'), r = die(77);
 g.fillStyle = '#e8e8e8'; g.fillRect(0, 0, 256, 256);
 for (let i = 0; i < 256; i += 2) {
  g.fillStyle = `rgba(66,52,38,${.05 + .05 * r()})`; g.fillRect(i, 0, 1, 256);
  g.fillStyle = `rgba(66,52,38,${.035 + .04 * r()})`; g.fillRect(0, i, 256, 1);
 }
 for (let i = 0; i < 4200; i++) {g.fillStyle = r() < .55 ? 'rgba(58,44,30,.08)' : 'rgba(255,250,240,.14)'; g.fillRect(r() * 256, r() * 256, 1 + r() * 4, 1)}
 g.fillStyle = '#ffffff'; g.fillRect(0, 0, 32, 32);
 g.fillStyle = '#e2e2e2'; g.fillRect(0, 33, 32, 223);
 for (let i = 0; i < 150; i++) {const x = r() * 32; g.fillStyle = r() < .5 ? 'rgba(30,22,14,.26)' : 'rgba(255,255,255,.28)'; g.fillRect(x, 33, .6 + r() * .9, 223)}
 const tex = new T.CanvasTexture(c); tex.colorSpace = T.SRGBColorSpace; tex.anisotropy = 4;
 MAT = new T.MeshStandardMaterial({vertexColors: true, roughness: .86, metalness: 0, side: T.DoubleSide, map: tex});
 MAT.name = 'Figure / homespun';
 return MAT;
}

// ---- Geometry helpers --------------------------------------------------------
const _c = new T.Color(), _v = new T.Vector3(), _w = new T.Vector3();
// Bake colour (with a height gradient and an optional tint) and region UVs.
function finish(g, hex, mode = 'cloth', grad = [.84, 1.03], tint) {
 const a = g.attributes.position, n = a.count, col = new Float32Array(n * 3), uv = new Float32Array(n * 2), src = g.attributes.uv;
 g.computeBoundingBox(); const b = g.boundingBox, h = (b.max.y - b.min.y) || 1, base = new T.Color(hex);
 for (let i = 0; i < n; i++) {
  const q = grad[0] + (grad[1] - grad[0]) * (a.getY(i) - b.min.y) / h;
  _c.copy(base); if (tint) tint(_c, a.getX(i), a.getY(i), a.getZ(i), i);
  col[i * 3] = _c.r * q; col[i * 3 + 1] = _c.g * q; col[i * 3 + 2] = _c.b * q;
  let u = src ? src.getX(i) : 0, v = src ? src.getY(i) : 0;
  if (mode === 'hair') {u = .012 + .1 * (((u % 1) + 1) % 1); v = .01 + .84 * v}
  else if (mode === 'cloth') {u = .14 + .85 * u; v = .01 + .98 * v}
  else {u = FLAT[0]; v = FLAT[1]}
  uv[i * 2] = u; uv[i * 2 + 1] = v;
 }
 for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal') g.deleteAttribute(k);
 if (!g.attributes.normal) g.computeVertexNormals();
 g.setAttribute('color', new T.BufferAttribute(col, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2));
 return g;
}
// Vertex normals averaged over vertices that share a position, so the seams of
// spheres and lathes (and their poles) shade as one surface.
function weld(g) {
 g.computeVertexNormals();
 const p = g.attributes.position, n = g.attributes.normal, by = new Map();
 for (let i = 0; i < p.count; i++) {
  const k = ((Math.round(p.getX(i) * 2e4) + 5e4) * 1e5 + Math.round(p.getY(i) * 2e4) + 5e4) * 1e5 + Math.round(p.getZ(i) * 2e4) + 5e4;
  const l = by.get(k); if (l) l.push(i); else by.set(k, [i]);
 }
 for (const l of by.values()) {
  if (l.length < 2) continue;
  let x = 0, y = 0, z = 0; for (const i of l) {x += n.getX(i); y += n.getY(i); z += n.getZ(i)}
  const d = Math.hypot(x, y, z) || 1; for (const i of l) n.setXYZ(i, x / d, y / d, z / d);
 }
 return g;
}
// Catmull-Rom refinement of lathe rows (each value of a row is interpolated),
// so a few authored rings give a smooth silhouette.
function refine(rows, k = 2) {
 const out = [], n = rows.length, w = max(...rows.map(r => r.length));
 const at = (i, c) => {const r = rows[max(0, min(n - 1, i))]; return r[c] ?? 0};
 for (let i = 0; i < n - 1; i++) for (let j = 0; j < k; j++) {
  const t = j / k, t2 = t * t, t3 = t2 * t, row = [];
  for (let c = 0; c < w; c++) {
   const p0 = at(i - 1, c), p1 = at(i, c), p2 = at(i + 1, c), p3 = at(i + 2, c);
   row.push(.5 * (2 * p1 + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3));
  }
  out.push(row);
 }
 out.push(rows[n - 1].slice());
 return out;
}
const rot = (g, r) => r ? g.applyMatrix4(new T.Matrix4().makeRotationFromEuler(new T.Euler(r[0] || 0, r[1] || 0, r[2] || 0))) : g;
const ballG = (x, y, z, rx, ry, rz, n = 10, r) => weld(rot(new T.SphereGeometry(1, n, max(5, n >> 1)).scale(rx, ry, rz), r).translate(x, y, z));
const boxG = (x, y, z, w, h, d, r) => rot(new T.BoxGeometry(w, h, d), r).translate(x, y, z);
function rodG(a, b, r0, r1 = r0, n = 8) {
 const A = new T.Vector3(...a), B = new T.Vector3(...b), L = A.distanceTo(B) || 1e-4;
 const g = new T.CylinderGeometry(r1, r0, L, n, 1); weld(g);
 g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), B.clone().sub(A).normalize()));
 const m = A.add(B).multiplyScalar(.5); return g.translate(m.x, m.y, m.z);
}
// Lathe rings: rows [y, rx, rz, z0, x0]; angle from +z (front) towards +x.
function latheG(rows, n = 16, opt) {
 const {arc = [0, TAU], f} = opt || {};
 const pos = [], uv = [], ix = [], m = n + 1;
 rows.forEach(([y, rx, rz, z0 = 0, x0 = 0], j) => {
  for (let i = 0; i <= n; i++) {
   const a = arc[0] + (arc[1] - arc[0]) * i / n, q = f ? f(a, j, y) : 0;
   pos.push(x0 + (rx + q) * sin(a), y, z0 + (rz + q) * cos(a)); uv.push(i / n, j / (rows.length - 1));
   if (j && i) ix.push((j - 1) * m + i - 1, (j - 1) * m + i, j * m + i, (j - 1) * m + i - 1, j * m + i, j * m + i - 1);
  }
 });
 const g = new T.BufferGeometry();
 g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
 g.setIndex(ix); weld(g); return g;
}
class Part {
 constructor() {this.list = []}
 add(g, hex, mode, grad, tint) {this.list.push(finish(g, hex, mode, grad, tint)); return this}
 ball(hex, x, y, z, rx, ry, rz, n, r, mode = 'flat', grad) {return this.add(ballG(x, y, z, rx, ry, rz, n, r), hex, mode, grad)}
 rod(hex, a, b, r0, r1, n, mode = 'cloth', grad) {return this.add(rodG(a, b, r0, r1, n), hex, mode, grad)}
 box(hex, x, y, z, w, h, d, r, mode = 'flat', grad) {return this.add(boxG(x, y, z, w, h, d, r), hex, mode, grad)}
 lathe(hex, rows, n, opt, mode = 'cloth', grad, tint) {return this.add(latheG(rows, n, opt), hex, mode, grad, tint)}
 mesh(name) {
  if (!this.list.length) return null;
  // Every builder makes indexed geometry; anything else is merged unindexed.
  const list = this.list.every(g => g.index) ? this.list : this.list.map(g => g.index ? g.toNonIndexed() : g);
  const m = new T.Mesh(mergeGeometries(list), material()); m.name = name; m.castShadow = m.receiveShadow = true; this.list = [];
  return m;
 }
}

// ---- Palettes ------------------------------------------------------------------
export const PALETTE = {
 skin: [0xf0cfb4, 0xe2b691, 0xcf9e76, 0xb6825c, 0x956345, 0x744a32, 0x553424],
 hair: [0x2a1e17, 0x3b2a1e, 0x4b3222, 0x6a4528, 0x7a5233, 0x9a7448, 0xb8956a, 0x8d8a84, 0xbab5ab, 0x83472c],
 cloth: [0xc9b996, 0xb3a27c, 0x8a4a32, 0x7c3a30, 0x3f5566, 0x34475a, 0x5b6346, 0xa38448, 0x6b4e36, 0x6a6660, 0x37332f, 0x6b5a6a, 0x9a5a3a, 0x7d8566, 0x52606a, 0x8d7a5a],
 legs: [0x4e4238, 0x5a4c3e, 0x3e3a35, 0x6b5c48, 0x4a4e48, 0x5c5247],
 boots: [0x3a2a20, 0x4a3424, 0x2e2622, 0x5a4030],
 eyes: [0x3a2a1e, 0x4f3a22, 0x5a5232, 0x46586a, 0x4a5a3a, 0x2e2420],
 linen: [0xd8ccae, 0xcfc2a2, 0xe2d8c0, 0xc4b48e]
};
const LEATHER = 0x4a3020, BRASS = 0xa8854a, IRON = 0x45423f;

// ---- Specs -----------------------------------------------------------------------
// A spec says what a person wears and looks like:
// {fem, build 'a'|'b', age 0-1, skin, hair style, hairColour, beard, eyes, brow (tilt),
//  top, alt, trim, legs, feet, outfit tunic|smock|jerkin|coat|apron|dress,
//  apron, cape, capeLen, hood (up), hat none|cap|straw|kerchief, shawl, satchel,
//  rolled, gloves, prop rope|sheets|book|bundle, bandage, height, idles}
const pick = (r, list) => list[floor(r() * list.length) % list.length];
export function specFor(seed, kind = 'person') {
 const r = die(seed * 7919 + 17), fem = r() < .45, age = r() < .2 ? .65 + r() * .3 : r() * .5;
 const outfits = fem ? ['dress', 'dress', 'apron', 'tunic', 'smock', 'coat'] : ['tunic', 'smock', 'jerkin', 'apron', 'coat', 'tunic'];
 const outfit = pick(r, outfits), hairs = fem ? ['tied', 'long', 'braided', 'bun', 'kerchief', 'tied'] : ['cropped', 'cropped', 'tied', 'bald', 'shaved', 'long'];
 const top = pick(r, PALETTE.cloth);
 let alt = pick(r, PALETTE.cloth); if (alt === top) alt = PALETTE.cloth[(PALETTE.cloth.indexOf(top) + 5) % PALETTE.cloth.length];
 const s = {
  fem, build: r() < .4 ? 'b' : 'a', age, skin: pick(r, PALETTE.skin),
  hair: pick(r, hairs), hairColour: age > .6 ? pick(r, [0x8d8a84, 0xbab5ab, 0x9a948a, 0x6f6a64]) : pick(r, PALETTE.hair),
  beard: fem ? 'none' : pick(r, ['none', 'stubble', 'short', 'full', 'moustache', 'short']), eyes: pick(r, PALETTE.eyes), brow: (r() - .5) * .12,
  top, alt, trim: pick(r, PALETTE.linen), legs: pick(r, PALETTE.legs), feet: pick(r, PALETTE.boots),
  outfit, apron: outfit === 'apron' ? (r() < .6 ? pick(r, PALETTE.linen) : 0x6b4a30) : r() < .5 ? pick(r, PALETTE.linen) : null, cape: r() < .14 ? pick(r, PALETTE.cloth) : null, capeLen: .72 + r() * .16,
  hood: false, hat: r() < .22 ? pick(r, fem ? ['kerchief', 'straw'] : ['cap', 'straw', 'cap']) : 'none',
  shawl: fem && r() < .3 ? pick(r, PALETTE.cloth) : null, satchel: r() < .2, rolled: r() < .35, gloves: null, prop: null,
  height: .95 + r() * .09, idles: pick(r, [['rest', 'look', 'fold'], ['rest', 'hips', 'look'], ['rest', 'shift', 'talk'], ['fold', 'look', 'shift'], ['rest', 'hold', 'look']])
 };
 if (s.hat === 'kerchief') s.hair = 'bun';
 if (kind === 'sit') s.sit = true;
 return s;
}
// Quest people (by first name): each has a distinct, readable silhouette.
export const NAMED = {
 maelin: {fem: true, build: 'a', age: .5, skin: 0xc99a72, hair: 'tied', hairColour: 0x5f5044, beard: 'none', eyes: 0x46586a, brow: -.04,
  outfit: 'coat', top: 0x34475a, alt: 0x4e4238, trim: 0x8d7a5a, legs: 0x3e3a35, feet: 0x2e2622, gloves: 0x4a3424, prop: 'rope', hat: 'none',
  cape: null, height: 1.0, idles: ['fold', 'look', 'rest', 'fold']},
 hollis: {fem: false, build: 'b', age: .35, skin: 0xe2b691, hair: 'cropped', hairColour: 0x7a5233, beard: 'short', eyes: 0x4f3a22, brow: .05,
  outfit: 'tunic', top: 0x3f5566, alt: 0x6b4e36, trim: 0xb08a48, legs: 0x4e4238, feet: 0x3a2a20, cape: 0x2c3a48, capeLen: .82, satchel: true, prop: 'sheets',
  height: 1.02, idles: ['hold', 'look', 'rest', 'hold']},
 wynn: {fem: false, build: 'b', age: .45, skin: 0xcf9e76, hair: 'cropped', hairColour: 0x83472c, beard: 'full', eyes: 0x5a5232, brow: -.06,
  outfit: 'jerkin', top: 0xb3a27c, alt: 0x6b4e36, trim: 0xc9b996, legs: 0x5a4c3e, feet: 0x4a3424, rolled: true, hat: 'cap', capColour: 0x5c5247,
  height: 1.0, idles: ['hips', 'talk', 'look', 'hips']},
 nan: {fem: true, build: 'a', age: .78, skin: 0xe2b691, hair: 'bun', hairColour: 0xbab5ab, beard: 'none', eyes: 0x4a5a3a, brow: .08,
  outfit: 'dress', top: 0x7c3a30, alt: 0x5b6346, trim: 0xd8ccae, legs: 0x4e4238, feet: 0x3a2a20, apron: 0xd5c8a8, shawl: 0x5b6346, hat: 'kerchief', hatColour: 0xc9b996,
  height: .94, idles: ['hips', 'fold', 'look', 'talk']},
 tovin: {fem: false, build: 'a', age: .2, skin: 0xb6825c, hair: 'cropped', hairColour: 0x2a1e17, beard: 'stubble', eyes: 0x3a2a1e, brow: .07,
  outfit: 'smock', top: 0x6a6660, alt: 0x8d7a5a, trim: 0xc9b996, legs: 0x4a4e48, feet: 0x3a2a20, rolled: true, satchel: true, prop: 'sheets',
  height: .99, idles: ['hold', 'look', 'shift', 'hold']},
 dace: {fem: false, build: 'a', age: .15, skin: 0xcf9e76, hair: 'tied', hairColour: 0x3b2a1e, beard: 'none', eyes: 0x4f3a22, brow: .04,
  outfit: 'tunic', top: 0x9a5a3a, alt: 0x5a4c3e, trim: 0xc9b996, legs: 0x3e3a35, feet: 0x2e2622, rolled: true, bandage: true, sit: true,
  height: .98, idles: ['rest']},
 ansel: {fem: false, build: 'a', age: .55, skin: 0xe2b691, hair: 'cropped', hairColour: 0x8d8a84, beard: 'moustache', eyes: 0x46586a, brow: .1,
  outfit: 'coat', top: 0x37332f, alt: 0x52606a, trim: 0x8d7a5a, legs: 0x3e3a35, feet: 0x2e2622, hood: true, hoodColour: 0x37332f, prop: 'book',
  height: 1.01, idles: ['hold', 'look', 'rest']},
 tamsin: {fem: true, build: 'a', age: 0, skin: 0xe2b691, hair: 'braided', hairColour: 0x7a5233, beard: 'none', eyes: 0x4a5a3a, brow: .06,
  outfit: 'dress', top: 0x6b5a6a, alt: 0x8a4a32, trim: 0xd8ccae, legs: 0x4e4238, feet: 0x4a3424, apron: 0xd8ccae, height: 1, idles: ['look', 'shift', 'rest']}
};
export function named(name) {
 const k = String(name || '').trim().split(' ')[0].toLowerCase();
 const plain = {satchel: false, shawl: null, cape: null, hat: 'none', prop: null, rolled: false, gloves: null, hood: false, bandage: false, sit: false, apron: null};
 return NAMED[k] ? {...specFor(hash(k.length, k.charCodeAt(0))), ...plain, ...NAMED[k]} : null;
}
// The traveller (player and peers): look = [frame, skin, hair, hairColour, top, legs, feet].
export function traveller({build = 'a', skin = 0xb6825c, hair = 'cropped', hairColour = 0x4b3222, top = 0x8a7a5e, legs = 0x5f5a4c, feet = 0x6d4b35, beard} = {}) {
 const t = new T.Color(top), dark = t.clone().multiplyScalar(.62).getHex(), lift = t.clone().lerp(new T.Color(0xd8ccae), .45).getHex();
 // Polish 5 (blind playtest 4, r1_04): the default female traveller's face read as a man's
 // (heavy level brows over a hard mouth line). Her brows now lift a little at the inner end.
 return {fem: build === 'a', build, age: .3, skin, hair, hairColour, beard: beard ?? (build === 'b' ? 'short' : 'none'), eyes: 0x4f3a22, brow: build === 'a' ? -.07 : 0,
  outfit: build === 'a' ? 'coat' : 'tunic', top, alt: dark, trim: lift, legs, feet, cape: dark, capeLen: .9, hood: hair === 'hooded', hoodColour: top, satchel: true,
  belt: true, height: 1, idles: ['rest', 'look', 'shift'], player: true};
}

// ---- The head ------------------------------------------------------------------
// Shaped from a unit sphere: positions in head space come from directions, so
// features are placed by direction and sit on the surface.
const HC = .142;
function headShape(s) {
 const RX = (s.fem ? .104 : .11) * (s.build === 'b' ? 1.03 : 1), RY = .136, RZ = .122, jaw = s.fem ? .32 : .2, chin = s.fem ? .02 : .045, NS = s.fem ? .82 : 1;
 return (ux, uy, uz, out) => {
  let x = ux, y = uy, z = uz;
  if (y < 0) {const t = -y; x *= 1 - jaw * t * t; if (z > 0) z *= 1 - .1 * t * t}
  if (z > 0) z *= .9; else z *= 1.07;
  const cheek = exp(-(((y + .05) / .28) ** 2)) * max(0, z); x *= 1 + .07 * cheek;
  if (y < -.62 && z > .25) z += chin * (-.62 - y) * 3;
  if (z > .5 && y > .1 && y < .44) z += .035 * sin((y - .1) / .34 * PI) * max(0, 1 - abs(x) * 1.5);
  if (y > .6) x *= 1 - .12 * (y - .6);
  // The nose grows out of the face (12/24 review: it read as a separate piece):
  // a ridge from the brow to the tip, a rounded tip and the wings either side.
  return out.set(x * RX, HC + y * RY, z * RZ + nose(ux, uy, uz) * NS);
 };
}
function nose(x, y, z) {
 if (z <= .3) return 0;
 const ax = abs(x), g = ease((z - .3) / .4), t = min(1, max(0, (.36 - y) / .44));
 const below = y < -.08 ? exp(-(((y + .08) / .05) ** 2)) : 1;
 const ridge = (.004 + .021 * t ** 1.5) * below * exp(-((ax / (.08 + .1 * t)) ** 2));
 const wing = .009 * exp(-(((ax - .13) / .065) ** 2) - (((y + .085) / .055) ** 2));
 const bulb = .006 * exp(-((ax / .1) ** 2) - (((y + .045) / .055) ** 2));
 return (ridge + wing + bulb) * g;
}
// Sphere directions packed towards the face (azimuth) and the eye line
// (elevation), so the head's vertices go where the features are.
function faceDir(x, y, z) {
 const r = Math.hypot(x, z), a = Math.atan2(x, z), e = Math.atan2(y, r);
 const a2 = a - .42 * sin(a), e2 = e - .15 * sin(2 * e);
 return [cos(e2) * sin(a2), sin(e2), cos(e2) * cos(a2)];
}
const dir = (x, y, z) => _w.set(x, y, z).normalize();
function at(H, x, y, z, push = 0) {const d = dir(x, y, z); const p = H(d.x, d.y, d.z, new T.Vector3()); return p.addScaledVector(d, push)}
// A shell over the head: each direction is clamped by `limit` (lower edge) and
// pushed out by `scale`.
// 12/24: the rows are spread between the edge and the crown (no rows piled on
// the edge), and the shell tapers onto the scalp at its edge (`edge` of the
// stand-off remains there), so hair, kerchiefs and hoods sit on the head.
function shell(H, {scale = 1.07, limit, n = 18, drop, clamp = false, taper = .2, edge = .25}) {
 const g = new T.SphereGeometry(1, n + 6, n, -PI / 2), a = g.attributes.position, p = new T.Vector3(), c = new T.Vector3(0, HC, 0), off = new Float32Array(a.count);
 for (let i = 0; i < a.count; i++) {
  let x = a.getX(i), y = a.getY(i), z = a.getZ(i);
  // The edge follows the direction round the head, not the ring's radius.
  const rr = Math.hypot(x, z) || 1, lim = limit(x / rr, y, z / rr);
  const y1 = clamp ? max(y, lim) : lim + (y + 1) / 2 * (1 - lim);
  if (y1 !== y) {y = y1; const k = sqrt(max(0, 1 - y * y) / max(1e-6, x * x + z * z)); x *= k; z *= k}
  off[i] = y - lim;
  H(x, y, z, p);
  const sc = 1 + (scale - 1) * (taper > 0 ? edge + (1 - edge) * ease(off[i] / taper) : 1);
  p.sub(c).multiplyScalar(sc).add(c);
  if (drop) drop(p, x, y, z, off[i]);
  a.setXYZ(i, p.x, p.y, p.z);
 }
 weld(g); g.userData.edge = off;
 return g;
}
function face(s, P) {
 const H = headShape(s), skin = new T.Color(s.skin), hairC = new T.Color(s.hairColour);
 // Skin: cheeks warmer, a darker jaw where a beard would grow.
 // One skin surface (38 x 26, packed towards the face): the nose, brow, cheeks
 // and chin are shapes of the head itself, not pieces set against it.
 const g = new T.SphereGeometry(1, 38, 26, -PI / 2), a = g.attributes.position, p = new T.Vector3(), dirs = [];
 for (let i = 0; i < a.count; i++) {const [x, y, z] = faceDir(a.getX(i), a.getY(i), a.getZ(i)); dirs.push([x, y, z]); H(x, y, z, p); a.setXYZ(i, p.x, p.y, p.z)}
 weld(g);
 const blush = new T.Color(0xc4604a), stub = skin.clone().lerp(hairC, .3), bristle = skin.clone().lerp(hairC, .62).multiplyScalar(.8), shadeC = skin.clone().multiplyScalar(.62);
 P.add(g, s.skin, 'flat', [.9, 1.03], (c, x, y, z, i) => {
  const [ux, uy, uz] = dirs[i], ax = abs(ux);
  const ck = exp(-(((ax - .55) / .22) ** 2) - (((uy + .12) / .2) ** 2)) * max(0, uz);
  c.lerp(blush, .16 * ck + .14 * exp(-((ax / .1) ** 2) - (((uy + .05) / .07) ** 2)) * max(0, uz));
  // Nostrils and the shadow under the tip.
  c.lerp(shadeC, .55 * exp(-(((ax - .075) / .045) ** 2) - (((uy + .125) / .03) ** 2)) * max(0, uz));
  // Polish 6 (blind playtest 5: "stubble barely visible"): stubble is a darker shadow over the jaw,
  // chin and upper lip that reads from the gameplay camera, not the faint jaw tint every man has.
  if (!s.fem && s.beard === 'stubble' && uz > -.15) c.lerp(bristle, .78 * max(ease((-.14 - uy) / .2) * ease((ax - .02) / .05 + .4), exp(-((ax / .16) ** 2) - (((uy + .27) / .05) ** 2)) * max(0, uz)));
  else if (!s.fem && s.beard !== 'none' && uy < -.2 && uz > -.1) c.lerp(stub, .5 * ease((-.2 - uy) / .3));
  if (uz < -.2 && uy > -.3) c.multiplyScalar(.96);
 });
 const lip = skin.clone().lerp(new T.Color(0x8a3a30), s.fem ? .42 : .3).getHex(), lid = skin.clone().multiplyScalar(.8).getHex(), dark = hairC.clone().multiplyScalar(.55).getHex();
 // Polish 5: women's brows are softened towards the skin so they frame the eyes, not glower.
 const brow = (s.fem ? hairC.clone().lerp(skin, .3) : hairC.clone()).multiplyScalar(s.age > .6 ? 1 : .92).getHex();
 // Eyes: white, iris, lid shadow and lash line, facing out of the head.
 for (const k of [-1, 1]) {
  const d = dir(k * .35, .17, .92).clone(), e = at(H, d.x, d.y, d.z, -.004), yaw = Math.atan2(d.x, d.z);
  P.ball(0xe9e2d4, e.x, e.y, e.z, .02, .0125, .012, 8, [0, yaw, 0]);
  const ir = at(H, d.x * .97, d.y, d.z, .006); P.ball(s.eyes, ir.x, ir.y, ir.z, .0095, .0098, .005, 8, [0, yaw, 0]);
  const pu = at(H, d.x * .97, d.y, d.z, .0095); P.ball(0x120c0a, pu.x, pu.y, pu.z, .004, .0042, .002, 6, [0, yaw, 0]);
  P.ball(lid, e.x, e.y + .0115, e.z + .001, .023, .0065, .0125, 8, [0, yaw, 0]);
  P.ball(dark, e.x, e.y + .0088, e.z + .004, .022, s.fem ? .0034 : .0024, .0105, 8, [0, yaw, 0]);
  // Polish 5: a lash flick at the outer corner for women.
  if (s.fem) P.rod(dark, [e.x + k * .016, e.y + .009, e.z + .003], [e.x + k * .026, e.y + .0135, e.z + .0005], .0022, .0012, 4, 'hair');
  // Brows: thick enough to read from the gameplay camera.
  // Inner, middle and outer points: level by default, `brow` lifts or lowers the inner end
  // a little (character), women's brows thinner and arched.
  const b0 = at(H, k * .1, .4 - s.brow * .4, .97, -.001), bm = at(H, k * .3, .43 + (s.fem ? .035 : .012), .93, -.001), b1 = at(H, k * .52, .4 + (s.fem ? .01 : 0), .84, -.002);
  const r0 = s.fem ? .006 : .0115, r1 = s.fem ? .0038 : .0085;
  P.rod(brow, [b0.x, b0.y, b0.z], [bm.x, bm.y, bm.z], r0, (r0 + r1) / 2, 6, 'hair');
  P.rod(brow, [bm.x, bm.y, bm.z], [b1.x, b1.y, b1.z], (r0 + r1) / 2, r1, 6, 'hair');
  // Ears.
  // Ears: a flat rim set into the side of the head, tilted back, with a
  // shadowed bowl; they stand off the skull by a centimetre, not as a disc.
  const ear = at(H, k, .05, -.13, -.007), earC = skin.clone().multiplyScalar(.95).getHex();
  P.ball(earC, ear.x, ear.y, ear.z, .0135, .033, .022, 10, [-.18, k * .2, k * .1]);
  P.ball(skin.clone().multiplyScalar(.74).getHex(), ear.x + k * .0095, ear.y - .003, ear.z + .002, (.0055), .018, .011, 8, [-.18, k * .2, k * .1]);
 }
 // Mouth: lips and a dark line between them (the talking mouth opens behind it).
 const m = at(H, 0, -.37, .93, .004);
 P.ball(lip, m.x, m.y + .006, m.z, .027, .0068, .011, 9);
 P.ball(lip, m.x, m.y - .008, m.z - .001, .023, .0088, .011, 9);
 P.rod(s.fem ? 0x5a2620 : 0x3a1712, [m.x - .026, m.y - .001, m.z + .006], [m.x + .026, m.y - .001, m.z + .006], s.fem ? .0018 : .0028, s.fem ? .0018 : .0028, 5, 'flat');
 hair(s, H, P);
 beard(s, H, P, m);
 return m;
}
function hair(s, H, P) {
 const c = s.hairColour, st = s.hair;
 if (st === 'bald') {
  // A fringe of hair around the back only.
  // Keep only the faces of the back-and-sides band (clamping the rest to a
  // pole used to leave a spike above the head).
  const g = shell(H, {scale: 1.03, limit: () => -.3, n: 18, clamp: true, taper: 0}), u = new T.SphereGeometry(1, 24, 18, -PI / 2).attributes.position, ix = g.index.array, keep = [];
  const ok = v => {const x = u.getX(v), y = u.getY(v), z = u.getZ(v), rr = Math.hypot(x, z) || 1; return z / rr < .25 && y < .2 && y > -.32};
  for (let i = 0; i < ix.length; i += 3) if (ok(ix[i]) && ok(ix[i + 1]) && ok(ix[i + 2])) keep.push(ix[i], ix[i + 1], ix[i + 2]);
  g.setIndex(keep); weld(g);
  P.add(g, c, 'hair', [.85, 1]);
  return;
 }
 // Shell per style: hairline height at the front, how low it reaches at the
 // nape, how far it stands off the scalp, and whether it is close-shaved.
 const SH = {swept: [.7, -.42, 1.075], shaggy: [.58, -.74, 1.08], topknot: [.66, -.38, 1.012, 1], crown: [.62, -.5, 1.06], loose: [.6, -.98, 1.085], plait: [.62, -.5, 1.06]}[st];
 const front = SH ? SH[0] : st === 'long' || st === 'braided' ? .6 : st === 'shaved' ? .66 : .62;
 const nape = SH ? SH[1] : st === 'long' ? -.98 : st === 'tied' || st === 'bun' ? -.5 : -.38;
 const limit = (x, y, z) => {
  const side = abs(x) > .8 ? .05 : .05;
  if (z > 0) return side + (front - .28 * x * x - side) * ease(z * 1.4);
  return side + (nape - side) * ease(-z * 1.3);
 };
 const col = st === 'shaved' || SH?.[3] ? new T.Color(s.skin).lerp(new T.Color(c), .5).getHex() : c;
 const scale = SH ? SH[2] : st === 'shaved' ? 1.012 : st === 'cropped' ? 1.05 : 1.07;
 const drop = st === 'long' || st === 'loose' ? (p, x, y, z) => {if (z < .2 && y < -.2) {p.y -= (-.2 - y) * .12; p.z -= .01}} : null;
 P.add(shell(H, {scale, limit, drop}), col, 'hair', [.82, 1.02]);
 // A short fringe lying on the brow line (hidden under a cap or hood).
 if (st === 'cropped' && !s.fem && s.hat === 'none' && !s.hood) for (let i = 0; i < 5; i++) {const x = -.4 + i * .2, p = at(H, x, .63 - .2 * x * x, .78, -.001); P.ball(c, p.x, p.y, p.z, .028, .011, .02, 10, [.75, 0, 0], 'hair')}
 if (st === 'tied') {P.ball(c, 0, .19, -.135, .05, .046, .05, 9, null, 'hair'); P.rod(c, [0, .18, -.16], [0, .02, -.19], .032, .02, 7, 'hair')}
 if (st === 'bun') P.ball(c, 0, .23, -.12, .062, .055, .058, 10, null, 'hair');
 // Loose locks in front of the ears frame a woman's face when her hair is up.
 if (s.fem && (st === 'tied' || st === 'bun')) for (const k of [-1, 1]) {const a = at(H, k * .9, .45, .35, .004), b = at(H, k * .93, -.05, .3, .008); P.rod(c, [a.x, a.y, a.z], [b.x, b.y, b.z], .016, .009, 6, 'hair')}
 // Polish 6 (blind playtest 5: "Long hair is flat slabs"): long hair falls in separate locks, two
 // shades, over the ears to the shoulders and in a fan down the back, so it has volume and edges
 // from every side instead of one sheet behind and two plain rods in front.
 if (st === 'long') {
  const dk = new T.Color(c).multiplyScalar(.8).getHex();
  for (const k of [-1, 1]) {
   const a = at(H, k * .93, .32, .25, .012), b = at(H, k * .98, .05, -.12, .016);
   P.rod(c, [a.x, a.y, a.z], [k * .112, -.1, .035], .03, .016, 7, 'hair');
   P.rod(dk, [b.x, b.y, b.z], [k * .13, -.15, -.035], .036, .018, 7, 'hair');
  }
  for (let i = 0; i < 6; i++) {
   const b = PI + (i / 5 - .5) * 2.3, a = at(H, sin(b) * .92, .12, cos(b) * .92, .014);
   P.rod(i % 2 ? dk : c, [a.x, a.y, a.z], [a.x * 1.12, -.17 - .025 * (i % 3), a.z * 1.05 - .025], .036, .017, 7, 'hair');
  }
 }
 hairMore(s, H, P, st, c);
 if (st === 'braided') for (const k of [-1, 1]) {
  for (let i = 0; i < 5; i++) P.ball(c, k * (.1 + i * .006), .08 - i * .055, -.02 + i * .012, .027, .03, .027, 7, null, 'hair');
  P.ball(s.trim || 0xc9b996, k * .132, -.2, .04, .016, .014, .016, 6);
 }
}
// Styles added for character creation (12/24 review): swept back, shaggy,
// topknot over shaved sides, braided crown, loose waves, a single back plait.
// Each piece sits on the head shell (at() places it on the surface).
function hairMore(s, H, P, st, c) {
 const dk = new T.Color(c).multiplyScalar(.82).getHex();
 if (st === 'swept') for (let i = 0; i < 6; i++) {
  const t = i / 5, p = at(H, 0, .62 + .3 * sin(t * PI), .78 - 1.5 * t, .018 - .008 * t);
  for (const k of [-1, 0, 1]) P.ball(k ? dk : c, p.x + k * .036, p.y - abs(k) * .006, p.z, .034, .022, .05, 8, [.25 - .9 * t, 0, k * .2], 'hair');
 }
 if (st === 'shaggy') for (let i = 0; i < 11; i++) {
  const b = PI + (i / 10 - .5) * 4.2, a = at(H, sin(b) * .95, .25, cos(b) * .95, .01), e = at(H, sin(b) * 1.05, -.42 - .08 * (i % 2), cos(b) * 1.05, .028);
  P.rod(i % 3 ? c : dk, [a.x, a.y, a.z], [e.x, e.y, e.z], .03, .012, 6, 'hair');
 }
 if (st === 'shaggy') for (let i = 0; i < 5; i++) {const x = -.36 + i * .18, p = at(H, x, .58 - .15 * x * x, .8, .01); P.ball(c, p.x, p.y - .01, p.z, .026, .02, .018, 7, [.9, 0, x], 'hair')}
 if (st === 'topknot') {
  const p = at(H, 0, .96, -.2, .004);
  P.ball(c, p.x, p.y + .03, p.z, .048, .044, .048, 10, null, 'hair');
  P.lathe(s.trim || 0x6b4e36, [[p.y - .005, .03, .03, p.z], [p.y + .012, .032, .032, p.z]].map(([y, r]) => [y, r, r, p.z]), 10, null, 'flat');
  for (let i = 0; i < 7; i++) {const b = i / 7 * TAU, q = at(H, sin(b) * .35, .86, cos(b) * .35 - .2, .012); P.ball(c, q.x, q.y, q.z, .03, .018, .03, 7, null, 'hair')}
 }
 if (st === 'crown') for (let i = 0; i < 18; i++) {
  const b = i / 18 * TAU, up = .42 + .2 * max(0, cos(b)), p = at(H, sin(b) * .9, up, cos(b) * .9, .016);
  P.ball(i % 2 ? c : dk, p.x, p.y, p.z, .026, .022, .026, 7, [0, b, .5], 'hair');
 }
 if (st === 'loose') for (const k of [-1, 1]) {
  for (let i = 0; i < 4; i++) P.ball(i % 2 ? dk : c, k * (.104 + i * .008), .1 - i * .07, .02 - i * .012, .034, .044, .036, 8, null, 'hair');
  for (let i = 0; i < 3; i++) P.ball(c, k * (.06 - i * .02), -.08 - i * .04, -.1 - i * .01, .045, .05, .035, 8, null, 'hair');
 }
 if (st === 'plait') {
  P.ball(c, 0, .16, -.14, .05, .045, .045, 9, null, 'hair');
  for (let i = 0; i < 8; i++) P.ball(i % 2 ? dk : c, (i % 2 ? .006 : -.006), .1 - i * .048, -.165 - i * .004, .028 - i * .0012, .032, .026, 7, [0, 0, i % 2 ? .4 : -.4], 'hair');
  P.ball(s.trim || 0xc9b996, 0, -.28, -.2, .016, .014, .016, 6);
  P.rod(c, [0, -.29, -.2], [0, -.34, -.205], .018, .006, 6, 'hair');
 }
}
function beard(s, H, P, m) {
 if (s.fem || s.beard === 'none' || s.beard === 'stubble') return;
 const c = s.hairColour;
 if (s.beard === 'goatee') {
  P.ball(c, m.x, m.y - .05, m.z - .006, .03, .036, .024, 9, null, 'hair');
  for (const k of [-1, 1]) P.rod(c, [m.x, m.y + .016, m.z + .008], [m.x + k * .036, m.y - .012, m.z - .006], .01, .007, 6, 'hair');
  return;
 }
 if (s.beard === 'moustache') {for (const k of [-1, 1]) P.rod(c, [m.x, m.y + .016, m.z + .008], [m.x + k * .04, m.y - .008, m.z - .006], .011, .007, 6, 'hair'); return}
 const full = s.beard === 'full', top = (x, y, z) => {
  if (z < -.25) return 2;
  const ax = abs(x), mouth = -.47 + (.51 + max(0, ax - .34) * .1) * ease((ax - .24) / .2);
  return min(.1, mouth);
 };
 // Beard: everything below `top` and to the front, pushed out; a full beard falls lower.
 // Rows spread from the chin up to the beard line, which lies on the skin.
 const g = new T.SphereGeometry(1, 26, 16, -PI / 2), a = g.attributes.position, p = new T.Vector3(), cc = new T.Vector3(0, HC, 0);
 for (let i = 0; i < a.count; i++) {
  let x = a.getX(i), y = a.getY(i), z = a.getZ(i);
  const lim = min(1, top(x, y, z)), y1 = -1 + (y + 1) / 2 * (lim + 1);
  if (y1 !== y) {y = y1; const k = sqrt(max(0, 1 - y * y) / max(1e-6, x * x + z * z)); x *= k; z *= k}
  if (z < -.25) z = -.25;
  H(x, y, z, p); p.sub(cc).multiplyScalar(1 + (full ? .1 : .05) * (.4 + .6 * ease((lim - y) / .2))).add(cc);
  if (full && y < -.55) {p.y -= (-.55 - y) * .09; p.z += (-.55 - y) * .05}
  a.setXYZ(i, p.x, p.y, p.z);
 }
 weld(g);
 P.add(g, c, 'hair', [.8, 1.02]);
 for (const k of [-1, 1]) P.rod(c, [m.x, m.y + .016, m.z + .009], [m.x + k * .042, m.y - .01, m.z - .004], .012, .009, 6, 'hair');
}
function hat(s, P, H) {
 if (s.hood) {
  // The hood is cloth over the head (12/24: it stood off as a cone): a shell
  // that frames the face from the brow to the jaw, closes behind, and falls
  // from the nape and cheeks into the cowl on the shoulders (body, below).
  const hc = s.hoodColour || s.top, rim = new T.Color(hc).multiplyScalar(.62);
  const lim = (x, y, z) => -.72 + 1.22 * ease((z - .2) / .8) ** 2.2;
  const g = shell(H, {scale: 1.17, limit: lim, n: 20, taper: .25, edge: .4, drop(p, x, y, z, off) {
   const k = max(0, 1 - off / .45) ** 2, r = Math.hypot(p.x, p.z) || 1, out = 1 + .42 * k;
   p.x *= out; p.z *= z > 0 ? 1 + .12 * k : out; p.y -= .072 * k;
   if (y > .45 && z < 0) p.z -= .03 * (y - .45) * -z;   // a soft point at the back of the crown
   void r;
  }});
  const e = g.userData.edge;
  P.add(g, hc, 'cloth', [.72, 1.02], (c, x, y, z, i) => c.lerp(rim, .55 * exp(-e[i] / .045)));
  return;
 }
 if (s.hat === 'cap') {
  // A felt cap fitted over the crown, its band on the brow, and a short peak.
  const cc = s.capColour || s.alt;
  const g = shell(H, {scale: 1.1, n: 20, taper: .18, edge: .55, limit: (x, y, z) => .4 - .1 * max(0, -z)});
  P.add(g, cc, 'cloth', [.8, 1.02], (c, x, y, z, i) => c.multiplyScalar(g.userData.edge[i] < .05 ? .82 : 1));
  // The peak springs from the band (the shell's edge, 1.055 out from the head).
  const v = at(H, 0, .4, .92, 0).sub(new T.Vector3(0, HC, 0)).multiplyScalar(1.055).add(new T.Vector3(0, HC, 0));
  P.box(new T.Color(cc).multiplyScalar(.8).getHex(), v.x, v.y - .004, v.z + .024, .15, .013, .058, [.04, 0, 0], 'cloth');
 } else if (s.hat === 'straw') {
  // Straw crown fitted to the head, a band and a wide brim at the band.
  const g = shell(H, {scale: 1.12, n: 20, taper: .15, edge: .6, limit: () => .44});
  P.add(g, 0xcdb27a, 'cloth', [.82, 1.05]);
  const by = HC + .44 * .136;
  P.lathe(0xcdb27a, [[by - .012, .25, .25, -.005], [by - .002, .24, .24, -.005], [by + .004, .13, .135, -.008]], 28, null, 'cloth', [.82, 1.05]);
  P.lathe(0x6b4e36, [[by, .124, .132, -.008], [by + .024, .122, .13, -.01]], 24);
 } else if (s.hat === 'kerchief') {
  const kc = s.hatColour || s.trim;
  P.add(shell(H, {scale: 1.1, taper: .16, edge: .35, limit: (x, y, z) => z > 0 ? .1 + (.56 - .1) * ease(z * 1.3) : .1 + (-.42 - .1) * ease(-z * 1.3)}), kc, 'cloth', [.85, 1.03]);
  P.ball(kc, 0, .17, -.15, .04, .03, .03, 12, null, 'cloth');
  P.rod(kc, [0, .16, -.16], [.02, .07, -.18], .022, .01, 8);
 }
}

// A hand on the forearm (Cuff frame: the arm runs down -y, +z forward, the
// palm towards the body, -k x). 12/24: the old hand was three loose balls
// below the cuff. Now a wrist runs up into the sleeve, the palm is one piece,
// four fingers curl from its edge and the thumb wraps in front, so the fist the
// wielded item sits in (y -.31, z .05) is a closed hand.
function hand(F, k, hex, bandaged) {
 const mode = bandaged ? 'cloth' : 'flat', palmC = bandaged ? 0xd8ccae : hex;
 // The wrist flattens from round to the palm's oval as it leaves the sleeve.
 F.lathe(hex, refine([[-.17, .031, .031, .017], [-.215, .028, .032, .021], [-.25, .021, .036, .026]], 1), 12, null, 'flat');
 F.ball(palmC, 0, -.276, .026, .022, .044, .038, 12, [.14, 0, 0], mode);
 const tone = new T.Color(hex).multiplyScalar(.95).getHex();
 for (let i = 0; i < 4; i++) {
  const z = .054 - i * .0165, len = [1, 1.07, 1.02, .86][i], y0 = -.308 + abs(i - 1.3) * .004;
  const a = [-k * .002, y0, z], b = [-k * .01, y0 - .028 * len, z - .002], c = [-k * .024, y0 - .046 * len, z - .004];
  const r = .0088 - i * .0005;
  F.rod(tone, a, b, r, r * .93, 6, 'flat');
  F.rod(tone, b, c, r * .95, r * .78, 6, 'flat'); F.ball(tone, ...c, r * .78, r * .78, r * .78, 6);
 }
 // Thumb: from the heel of the palm, forward and across.
 F.rod(hex, [-k * .01, -.258, .052], [-k * .018, -.288, .07], .0115, .0095, 6, 'flat');
 F.rod(hex, [-k * .018, -.288, .07], [-k * .026, -.307, .064], .0098, .008, 6, 'flat');
 F.ball(hex, -k * .026, -.307, .064, .008, .008, .008, 6);
}

// ---- Cloth -------------------------------------------------------------------------
// A verlet sheet: the first row is pinned to the body, the rest hang under
// gravity, trail with air drag and wind, keep their lengths and push off the
// torso (an ellipse in the body frame) and the legs (capsules). Positions are
// written into a mesh in the figure's own frame.
export const wind = {x: .55, z: .2, gust: .55};
const _p = new T.Vector3(), _q = new T.Vector3(), _a = new T.Vector3(), _b = new T.Vector3();
class Drape {
 constructor(name, rows, cols, local, {wrap = false, hex, hem, drag = 1.6, torso = [.205, .16, -.4, .5], leg = .1, mass = 1}) {
  Object.assign(this, {name, R: rows, C: cols, local, wrap, drag, torso, leg});
  this.n = rows * cols; this.P = new Float32Array(this.n * 3); this.Q = new Float32Array(this.n * 3); this.ready = false;
  const W = cols + (wrap ? 1 : 0), pos = new Float32Array(rows * W * 3), uv = new Float32Array(rows * W * 2), col = new Float32Array(rows * W * 3), ix = [];
  const base = new T.Color(hex), band = new T.Color(hem ?? hex);
  for (let r = 0; r < rows; r++) for (let c = 0; c < W; c++) {
   const i = r * W + c, f = r / (rows - 1);
   uv[i * 2] = .14 + .85 * c / (W - 1); uv[i * 2 + 1] = .01 + .98 * (1 - f);
   _c.copy(r === rows - 1 ? band : base).multiplyScalar(1.02 - .2 * f);
   col[i * 3] = _c.r; col[i * 3 + 1] = _c.g; col[i * 3 + 2] = _c.b;
   if (r && c) ix.push((r - 1) * W + c - 1, (r - 1) * W + c, r * W + c, (r - 1) * W + c - 1, r * W + c, r * W + c - 1);
  }
  this.W = W;
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2)); g.setAttribute('color', new T.BufferAttribute(col, 3)); g.setIndex(ix);
  g.boundingSphere = new T.Sphere(new T.Vector3(0, .9, 0), 1.6);
  this.mesh = new T.Mesh(g, material()); this.mesh.name = name; this.mesh.castShadow = this.mesh.receiveShadow = true;
 }
 links() {
  const {C, R, wrap, P} = this, A = [], B = [], L = [], S = [];
  const link = (i, j, s) => {A.push(i); B.push(j); L.push(Math.hypot(P[i * 3] - P[j * 3], P[i * 3 + 1] - P[j * 3 + 1], P[i * 3 + 2] - P[j * 3 + 2])); S.push(s)};
  for (let r = 0; r < R; r++) for (let c = 0; c < C; c++) {
   const i = r * C + c;
   if (r + 1 < R) link(i, i + C, 1);
   if (c + 1 < C) link(i, i + 1, 1); else if (wrap) link(i, r * C, 1);
   if (r + 2 < R) link(i, i + 2 * C, .35);
   if (c + 2 < C) link(i, i + 2, .25);
   if (r + 1 < R && c + 1 < C) link(i, i + C + 1, .5);
  }
  this.A = Int32Array.from(A); this.B = Int32Array.from(B); this.L = Float32Array.from(L); this.S = Float32Array.from(S);
 }
 reset(M) {
  const {P, Q, local, n} = this;
  for (let i = 0; i < n; i++) {_p.fromArray(local, i * 3).applyMatrix4(M); _p.toArray(P, i * 3); _p.toArray(Q, i * 3)}
  if (!this.A) this.links();
  this.ready = true;
 }
 step(dt, t, M, inv, legs, calm) {
  const {P, Q, C, n, A, B, L, S} = this;
  _p.fromArray(this.local, 0).applyMatrix4(M);
  if (_p.distanceToSquared(_q.fromArray(P, 0)) > 1) {this.reset(M); return}
  for (let c = 0; c < C; c++) {_p.fromArray(this.local, c * 3).applyMatrix4(M); _p.toArray(P, c * 3); _p.toArray(Q, c * 3)}
  const k = min(.6, this.drag * dt), d2 = dt * dt, gust = calm ? 0 : 1 + wind.gust * sin(t * 1.1) * sin(t * .37 + 1);
  for (let i = C; i < n; i++) {
   const j = i * 3, fl = calm ? 0 : 1 + .45 * sin(t * 3.3 + i * .9), wx = wind.x * gust * fl, wz = wind.z * gust * fl;
   for (let e = 0; e < 3; e++) {
    const x = P[j + e], v = x - Q[j + e]; Q[j + e] = x;
    P[j + e] = x + v * (1 - k) + (e === 1 ? -9.8 * d2 : (e === 0 ? wx : wz) * k * dt);
   }
  }
  for (let it = 0; it < 4; it++) {
   for (let q = 0; q < A.length; q++) {
    const a = A[q], b = B[q], ja = a * 3, jb = b * 3;
    const dx = P[jb] - P[ja], dy = P[jb + 1] - P[ja + 1], dz = P[jb + 2] - P[ja + 2], d = sqrt(dx * dx + dy * dy + dz * dz);
    if (d < 1e-6) continue;
    const pa = a < C, pb = b < C; if (pa && pb) continue;
    const f = (d - L[q]) / d * S[q], wa = pa ? 0 : pb ? 1 : .5, wb = pb ? 0 : pa ? 1 : .5;
    P[ja] += dx * f * wa; P[ja + 1] += dy * f * wa; P[ja + 2] += dz * f * wa;
    P[jb] -= dx * f * wb; P[jb + 1] -= dy * f * wb; P[jb + 2] -= dz * f * wb;
   }
   if (it % 2) this.collide(M, inv, legs);
  }
 }
 collide(M, inv, legs) {
  const {P, C, n, torso: [rx, rz, y0, y1], leg} = this;
  for (let i = C; i < n; i++) {
   const j = i * 3;
   _p.fromArray(P, j).applyMatrix4(inv);
   let moved = false;
   if (_p.y > y0 && _p.y < y1) {
    const e = (_p.x / rx) ** 2 + (_p.z / rz) ** 2;
    if (e < 1) {const s = 1 / sqrt(max(e, 1e-4)); _p.x *= s; _p.z *= s; moved = true}
   }
   if (moved) {_p.applyMatrix4(M); _p.toArray(P, j)}
   if (legs) for (const [a, b, r] of legs) {
    _q.fromArray(P, j); _a.subVectors(b, a); const L2 = _a.lengthSq(); if (!L2) continue;
    const t = Math.max(0, Math.min(1, _b.subVectors(_q, a).dot(_a) / L2));
    _b.copy(a).addScaledVector(_a, t); const d = _q.distanceTo(_b), R = r + leg;
    if (d < R && d > 1e-5) {_q.sub(_b).multiplyScalar(R / d).add(_b); _q.toArray(P, j)}
   }
  }
 }
 write(ri) {
  const pos = this.mesh.geometry.attributes.position, {R, C, W, P} = this;
  for (let r = 0; r < R; r++) for (let c = 0; c < W; c++) {
   const i = r * C + (c % C);
   _p.fromArray(P, i * 3).applyMatrix4(ri); pos.setXYZ(r * W + c, _p.x, _p.y, _p.z);
  }
  pos.needsUpdate = true; this.mesh.geometry.computeVertexNormals();
 }
}
// Rest shapes, in the body frame (hip at y 0, front +z).
function capeLocal(rows, cols, len, wide = 1) {
 const L = new Float32Array(rows * cols * 3);
 for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
  const f = r / (rows - 1), th = (c / (cols - 1) - .5) * 2.7, i = (r * cols + c) * 3;
  L[i] = (.226 + .05 * f) * wide * sin(th); L[i + 1] = .405 - .02 * (1 - cos(th)) - f * len; L[i + 2] = -(.15 + .07 * f) * cos(th) - .04 * f - .01;
 }
 return L;
}
function skirtLocal(rows, cols, top, len, rx, rz, flare, arc = [0, TAU]) {
 const L = new Float32Array(rows * cols * 3), ring = arc[1] - arc[0] >= TAU - 1e-3;
 for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
  const f = r / (rows - 1), a = arc[0] + (arc[1] - arc[0]) * c / (ring ? cols : cols - 1), i = (r * cols + c) * 3;
  L[i] = (rx + flare * f) * sin(a); L[i + 1] = top - f * len; L[i + 2] = (rz + flare * .85 * f) * cos(a);
 }
 return L;
}
function apronLocal(rows, cols, top, len, w, z) {
 const L = new Float32Array(rows * cols * 3);
 for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
  const f = r / (rows - 1), x = (c / (cols - 1) - .5) * w * (1 + .15 * f), i = (r * cols + c) * 3;
  L[i] = x; L[i + 1] = top - f * len; L[i + 2] = z + .03 * f - 1.6 * x * x;
 }
 return L;
}

// Cloth stepping is skipped beyond this distance from the focus (the player).
export const focus = new T.Vector3(); let hasFocus = false;
export function setFocus(v) {focus.copy(v); hasFocus = true}
const CLOTH_RANGE = 28;
export const clothStats = {steps: 0, ms: 0};

// ---- Idle poses ---------------------------------------------------------------
// [body rx, body rz, head rx, head ry, (upper x, upper z, arm x, arm z) left, right, hip x]
const POSES = {
 rest: [.03, 0, .05, 0, .06, -.1, -.24, 0, .06, .1, -.24, 0, 0],
 fold: [-.02, 0, .02, 0, -.3, -.14, -1.72, 1.08, -.3, .14, -1.72, -1.08, 0],
 hips: [-.03, .02, .0, 0, .28, -.62, -1.25, .95, .28, .62, -1.25, -.95, .02],
 hold: [.08, 0, .26, 0, -.62, -.18, -.95, .5, -.62, .18, -.95, -.5, 0],
 talk: [.0, 0, .02, 0, .05, -.1, -.3, 0, -.5, .16, -1.05, -.2, 0],
 look: [.02, 0, -.02, 0, .08, -.08, -.22, 0, .08, .08, -.22, 0, 0],
 shift: [.02, .05, .04, 0, .05, -.12, -.2, 0, .1, .08, -.3, 0, .035],
 warm: [.1, 0, .2, 0, -1.0, -.08, -.55, .18, -1.0, .08, -.55, -.18, 0]
};
const _pose = new Float32Array(13);

// ---- Build ------------------------------------------------------------------------
export function human(spec, seed = 1, kind = 'person') {
 const s = {...specFor(seed, kind), ...spec}, r = die(seed * 31 + 7);
 if (kind === 'sit') s.sit = true;
 const p = new T.Group(); p.name = (s.sit ? 'sit' : kind) + '_' + seed;
 const heavy = s.build === 'b', fem = s.fem;
 const body = new T.Group(); body.name = 'Doublet'; body.position.set(0, .882, 0); p.add(body);
 const B = new Part();
 // Torso and top layer.
 const sh = heavy ? 1.04 : fem ? .94 : 1, hp = fem ? 1.04 : 1;
 const torsoRows = [[-.13, .2 * hp, .152], [-.05, .19 * hp, .146], [.04, (fem ? .165 : .18) * sh, .132], [.13, .178 * sh, .134, .006], [.22, .19 * sh, fem ? .156 : .142, fem ? .018 : .01], [.31, .208 * sh, fem ? .158 : .146, fem ? .016 : .008], [.38, .214 * sh, .138], [.43, .19 * sh, .118], [.47, .13, .088], [.5, .075, .065]];
 const longTop = s.outfit === 'coat' || s.outfit === 'dress';
 B.lathe(s.top, refine(torsoRows, 2), 28, {f: (a, j) => .004 * sin(a * 7 + j / 2)}, 'cloth', [.8, 1.04]);
 // Hem: a short flared skirt to the tunic or smock (coats and dresses use cloth).
 const hemLen = s.outfit === 'smock' ? .34 : .27;
 if (!longTop) {
  B.lathe(s.top, refine([[-.11, .2 * hp, .154], [-.2, .216 * hp, .17], [-hemLen, .23 * hp, .184]], 2), 32, {f: (a, j) => .004 * j * sin(a * 6)}, 'cloth', [.78, .95]);
  B.lathe(s.trim, [[-hemLen + .012, .232 * hp, .186], [-hemLen - .006, .234 * hp, .188]], 32, null, 'cloth');
 }
 if (s.outfit === 'jerkin') {
  B.lathe(s.alt, [[-.16, .214 * hp, .168], [-.05, .2 * hp, .156], [.1, .19 * sh, .148, .006], [.3, .218 * sh, .154, .008], [.39, .222 * sh, .146], [.44, .196 * sh, .126]], 28, {arc: [.42, TAU - .42]}, 'cloth', [.78, 1]);
  for (let i = 0; i < 4; i++) B.ball(LEATHER, (i % 2 ? 1 : -1) * .05, .06 + i * .085, .158, .008, .008, .006, 6);
 }
 if (s.outfit === 'coat') {
  for (const k of [-1, 1]) B.add(boxG(k * .055, .34, .135, .08, .2, .016, [-.2, k * .25, k * .35]), s.alt, 'cloth');
  for (let i = 0; i < 4; i++) B.ball(BRASS, .03, .05 + i * .08, .14, .011, .011, .008, 6);
 }
 if (s.outfit === 'dress') B.lathe(s.trim, [[.4, .18 * sh, .13, .012], [.43, .17 * sh, .12, .012]], 18, {arc: [-.9, .9]}, 'cloth');
 // Belt and buckle.
 B.lathe(s.outfit === 'dress' ? s.alt : LEATHER, [[-.02, .192 * hp, .147], [.035, .187 * hp, .142]], 32, null, s.outfit === 'dress' ? 'cloth' : 'flat');
 if (s.outfit !== 'dress') {B.box(BRASS, 0, .008, .148, .045, .036, .012); B.box(LEATHER, 0, .008, .153, .028, .02, .008)}
 // Neckline, collar and neck.
 B.lathe(s.trim, [[.43, .135, .1, .006], [.47, .11, .085, .004]], 24, null, 'cloth');
 // The neck runs up into the skull (the head's underside closes over it).
 B.rod(s.skin, [0, .44, 0], [0, .64, .02], fem ? .06 : .07, fem ? .052 : .062, 14, 'flat');
 if (!s.hood && !s.shawl) B.lathe(s.trim, [[.455, .088, .08, .006], [.505, .078, .072, .008]], 20, null, 'cloth', [.85, 1]);
 if (s.shawl) B.lathe(s.shawl, [[.26, .26 * sh, .19, -.01], [.33, .25 * sh, .175], [.4, .228 * sh, .152], [.46, .16, .11]], 28, {f: (a, j) => j === 0 ? .03 * max(0, -cos(a)) : 0}, 'cloth', [.8, 1]);
 // The hood's cowl: lies on the shoulders and rises round the neck into the
 // hood (which falls from the head to meet it), closed under the chin.
 if (s.hood) B.lathe(s.hoodColour || s.top, refine([[.33, .232 * sh, .168, -.012], [.39, .218 * sh, .162, -.02], [.45, .17, .145, -.03], [.5, .135, .132, -.034], [.55, .118, .118, -.034]], 2), 28, {f: (a, j) => .004 * sin(a * 5 + j)}, 'cloth', [.72, .98]);
 if (s.cape) {
  // The mantle's yoke over the shoulders: the cape hangs from it, so cape,
  // shoulders and collar read as one garment.
  const mc = s.hood ? s.hoodColour || s.top : s.cape;
  B.lathe(mc, refine([[.335, .262 * sh, .19, -.016], [.39, .248 * sh, .176, -.016], [.44, .2 * sh, .148, -.012], [.475, .13, .108, -.008]], 2), 30, {arc: [.62, TAU - .62]}, 'cloth', [.8, 1]);
  B.lathe(new T.Color(mc).multiplyScalar(.74).getHex(), [[.326, .264 * sh, .192, -.016], [.338, .263 * sh, .191, -.016]], 30, {arc: [.62, TAU - .62]}, 'cloth');
  B.ball(BRASS, -.085, .44, .118, .02, .02, .011, 12);
 }
 if (s.satchel) {
  B.rod(LEATHER, [-.17, .43, .04], [-.04, .3, .155], .014, .014, 5, 'flat');
  B.rod(LEATHER, [-.04, .3, .155], [.17, .02, .14], .014, .014, 5, 'flat');
  B.box(0x6b4a30, .215, -.04, .03, .07, .16, .2, [0, 0, .05], 'flat', [.75, 1]);
  B.box(0x5a3c26, .232, .0, .03, .05, .08, .205, [0, 0, .05], 'flat');
 }
 if (s.prop === 'rope') {
  const t = new T.TorusGeometry(.13, .026, 6, 16); t.rotateY(PI / 2); t.rotateZ(.55); t.translate(-.12, .32, .02);
  B.add(t, 0xb39463, 'cloth', [.8, 1]);
 }
 if (s.prop === 'book') B.box(0x5a3020, -.19, -.05, .09, .04, .15, .11, [0, 0, -.1], 'flat');
 const bodyMesh = B.mesh('Body'); body.add(bodyMesh);
 // Head.
 const head = new T.Group(); head.name = 'Head'; head.position.set(0, .545, .014); body.add(head);
 const Hp = new Part(); const mouthAt = face(s, Hp); hat(s, Hp, headShape(s));
 head.add(Hp.mesh('Face'));
 {
  const g = finish(boxG(0, 0, 0, .034, .012, .01), 0x2a0f0c, 'flat', [1, 1]);
  const mouth = new T.Mesh(g, material()); mouth.position.set(mouthAt.x, mouthAt.y - .002, mouthAt.z + .002); mouth.name = 'Talking mouth'; mouth.visible = false;
  head.add(mouth); head.userData.mouth = mouth;
 }
 const scaleHead = fem ? .97 : 1; head.scale.setScalar(scaleHead * (s.age < .05 ? 1.12 : 1));
 // Arms.
 const sides = [-1, 1].map(k => {
  const upper = new T.Group(); upper.name = 'Sleeve'; upper.position.set(k * .2 * sh, .375, 0); body.add(upper);
  const arm = new T.Group(); arm.name = 'Cuff'; arm.position.set(0, -.29, .012); upper.add(arm);
  const U = new Part(), F = new Part(), sleeve = s.outfit === 'jerkin' ? s.top : s.top;
  // Shoulder, a deltoid tapering into the arm, and a sleeve that narrows to the elbow.
  U.ball(sleeve, 0, -.012, 0, .077 * sh, .084, .08, 12, null, 'cloth');
  U.lathe(sleeve, refine([[-.02, .07 * sh, .074], [-.1, .068 * sh, .07, .002], [-.2, .06, .062, .006], [-.29, .053, .055, .01]], 2), 14, null, 'cloth', [.84, 1.02]);
  if (s.outfit === 'coat') U.rod(s.alt, [0, -.02, 0], [0, -.06, 0], .08 * sh, .078, 16, 'cloth');
  F.ball(s.rolled ? s.skin : sleeve, 0, 0, 0, .055, .057, .055, 12, null, s.rolled ? 'flat' : 'cloth');
  F.lathe(s.rolled ? s.skin : sleeve, refine([[0, .052, .054], [-.07, .05, .05, .006], [-.15, .044, .042, .014], [-.21, .039, .036, .02]], 2), 14, null, s.rolled ? 'flat' : 'cloth', [.84, 1.02]);
  if (s.rolled) F.rod(sleeve, [0, .01, 0], [0, -.04, .003], .059, .059, 14, 'cloth');
  else F.rod(s.trim, [0, -.19, .018], [0, -.215, .021], .046, .045, 14, 'cloth');
  const bandaged = s.bandage && k > 0;
  hand(F, k, s.gloves || s.skin, bandaged);
  if (s.gloves) F.rod(s.gloves, [0, -.19, .019], [0, -.235, .026], .047, .043, 14, 'flat');
  if (s.prop === 'sheets' && k < 0) F.box(0xe2d8c0, .0, -.31, .09, .13, .16, .008, [.3, .2, 0], 'cloth', [.92, 1]);
  upper.add(U.mesh('Upper arm')); arm.add(F.mesh('Forearm'));
  // Legs.
  const thigh = new T.Group(); thigh.name = 'Breeches'; thigh.position.set(k * .106, .882, 0); p.add(thigh);
  const shin = new T.Group(); shin.name = 'Gaiter'; shin.position.set(0, -.408, 0); thigh.add(shin);
  const foot = new T.Group(); foot.name = 'Boot'; foot.position.set(0, -.378, 0); shin.add(foot);
  const Th = new Part(), Sh = new Part(), Ft = new Part();
  // Thigh: full at the hip, tapering to the knee; calf swelling under it.
  Th.ball(s.legs, 0, -.03, 0, .095 * hp, .1, .095, 12, null, 'cloth');
  Th.lathe(s.legs, refine([[0, .09 * hp, .09], [-.14, .084 * hp, .086, .004], [-.3, .07, .072, .006], [-.41, .062, .062, .004]], 2), 14, null, 'cloth', [.84, 1.02]);
  Sh.ball(s.legs, 0, 0, 0, .064, .068, .066, 12, null, 'cloth');
  Sh.lathe(s.legs, refine([[0, .06, .062], [-.09, .062, .066, -.008], [-.2, .05, .052, -.004]], 2), 14, null, 'cloth', [.78, .96]);
  Sh.lathe(s.feet, refine([[-.19, .057, .058, -.004], [-.28, .055, .056, -.004], [-.375, .051, .052]], 1), 14, null, 'flat', [.75, 1]);
  Sh.rod(new T.Color(s.feet).multiplyScalar(1.15).getHex(), [0, -.18, -.004], [0, -.205, -.004], .062, .061, 16, 'flat');
  if (!longTop) for (let i = 0; i < 3; i++) Sh.rod(new T.Color(s.legs).multiplyScalar(.72).getHex(), [k * .05, -.05 - i * .04, .035], [-k * .05, -.08 - i * .04, .04], .007, .007, 4, 'flat');
  Ft.ball(s.feet, 0, -.02, 0, .054, .05, .06, 10, null, 'flat');
  Ft.ball(s.feet, 0, -.056, .056, .055, .043, .116, 12, null, 'flat', [.7, 1]);
  Ft.ball(s.feet, 0, -.064, .135, .048, .036, .05, 10, null, 'flat', [.7, 1]);
  Ft.box(0x221a16, 0, -.09, .05, .1, .02, .25, null, 'flat', [1, 1]);
  thigh.add(Th.mesh('Thigh')); shin.add(Sh.mesh('Shin')); foot.add(Ft.mesh('Foot'));
  return {upper, arm, thigh, shin, foot, k};
 });
 // Cloth.
 const drapes = [];
 if (s.cape) {
  const d = new Drape('Cape cloth', 8, 7, capeLocal(8, 7, s.capeLen || .8, sh), {hex: s.cape, hem: new T.Color(s.cape).multiplyScalar(.75).getHex(), drag: 1.5, torso: [.215 * sh, .175, -.32, .5]});
  drapes.push(d);
 }
 if (s.outfit === 'dress') drapes.push(new Drape('Skirt cloth', 6, 16, skirtLocal(6, 16, -.01, s.sit ? .4 : .76, .195 * hp, .152, .13), {wrap: true, hex: s.top, hem: s.trim, drag: 1.1, torso: [.19 * hp, .148, -.25, .2], leg: .035}));
 if (s.outfit === 'coat') drapes.push(new Drape('Coat tails', 5, 13, skirtLocal(5, 13, -.04, s.sit ? .3 : .52, .2 * hp, .156, .08, [.38, TAU - .38]), {hex: s.top, hem: new T.Color(s.top).multiplyScalar(.7).getHex(), drag: 1.3, torso: [.195 * hp, .152, -.25, .2], leg: .03}));
 if (s.outfit === 'apron' || (s.outfit === 'dress' && s.apron)) drapes.push(new Drape('Apron cloth', 5, 5, apronLocal(5, 5, .02, s.outfit === 'dress' ? .62 : .5, .3, s.outfit === 'dress' ? .2 : .165), {hex: s.apron, hem: new T.Color(s.apron).multiplyScalar(.82).getHex(), drag: 1.2, torso: [.2, .16, -.25, .2], leg: .04}));
 if (s.outfit === 'apron') {const A = new Part(); A.rod(s.apron, [-.16, .03, .14], [0, .4, .12], .008, .008, 4, 'cloth'); A.rod(s.apron, [.16, .03, .14], [0, .4, .12], .008, .008, 4, 'cloth'); body.add(A.mesh('Apron ties'))}
 for (const d of drapes) p.add(d.mesh);
 // Overall build and height.
 const H = (s.height || 1) * (s.age < .05 ? 1 : 1);
 if (heavy) p.scale.set(1.06 * H, .99 * H, 1.08 * H); else if (fem) p.scale.set(.95 * H, .975 * H, .95 * H); else p.scale.set(.98 * H, H, .98 * H);
 // Palette for crowd re-dressing (kit/crowd.js dress()).
 p.userData.palette = {top: s.top, alt: s.alt, legs: s.legs, skin: s.skin, hair: s.hairColour};
 p.userData.spec = s;
 // ---- Behaviour --------------------------------------------------------------
 const st = {root: p, idleAt: -99, idleA: 'rest', idleB: s.idles?.[0] || 'rest', look: r() * 9};
 const idles = s.idles?.length ? s.idles : ['rest'];
 p.userData.rebind = o => {st.root = o; o.userData.rebind = p.userData.rebind; o.userData.cloth = p.userData.cloth; o.userData.settle = p.userData.settle; o.userData.palette = p.userData.palette; o.userData.spec = s; o.userData.drapes = drapes};
 p.userData.drapes = drapes;
 p.userData.tick = (t, walking) => {
  const u = t * TAU / .557, b = t * 1.89 + seed * 3;
  if (s.sit) {
   const hip = .44;
   body.position.set(0, hip + .004 * sin(b), 0); body.rotation.set(.18 + .02 * sin(b), 0, 0);
   head.rotation.set(.16 + .06 * sin(t * .9 + seed), .3 * sin(t * .31 + seed), 0);
   for (const {upper, arm, thigh, shin, foot, k} of sides) {
    thigh.position.set(k * .109, hip, 0); thigh.rotation.set(-1.5 + (k > 0 ? .06 : 0), 0, k * .06); shin.rotation.set(1.45, 0, 0); foot.rotation.set(.05, 0, 0);
    upper.rotation.set(-.7 + .03 * sin(b), 0, k * .06); arm.rotation.set(-.85, 0, -k * .42);
   }
   return;
  }
  const hip = walking ? .788 + .032 * cos(2 * u) : .861;
  // Idle: a pose for a while, then another, blended over a second and a half.
  const win = 7 + (seed % 5), w0 = floor((t + seed * 3.1) / win);
  if (w0 !== st.idleAt) {st.idleA = st.idleB; st.idleB = idles[hash(seed, w0) % idles.length]; st.idleAt = w0}
  const blend = ease(((t + seed * 3.1) - w0 * win) / 1.5), A = POSES[st.idleA] || POSES.rest, Bp = POSES[st.idleB] || POSES.rest;
  for (let i = 0; i < 13; i++) _pose[i] = A[i] + (Bp[i] - A[i]) * blend;
  const looking = st.idleB === 'look' ? 1 : .45;
  body.position.set(walking ? .024 * sin(u) : _pose[12] + .01 * sin(.43 * b), hip + .004 * sin(b), 0);
  body.rotation.set(walking ? .09 : _pose[0] + .012 * sin(b), walking ? .11 * sin(u) : .05 * sin(.42 * b), walking ? 0 : _pose[1]);
  head.rotation.set(walking ? .05 : _pose[2] + .04 * cos(.741 * b), walking ? -.08 * sin(u) : looking * .5 * sin(t * .37 + st.look) * sin(t * .13 + seed), 0);
  if (st.idleB === 'talk' && !walking) {const g = .5 + .5 * sin(t * 2.3 + seed); _pose[8] -= .25 * g; _pose[10] -= .3 * g}
  for (const {upper, arm, k} of sides) {
   const o = k < 0 ? 4 : 8;
   upper.rotation.set(_pose[o] + .02 * cos(b + k), 0, _pose[o + 1]);
   arm.rotation.set(_pose[o + 2], 0, _pose[o + 3]);
  }
 };
 const legsW = [[new T.Vector3(), new T.Vector3(), .095], [new T.Vector3(), new T.Vector3(), .06], [new T.Vector3(), new T.Vector3(), .095], [new T.Vector3(), new T.Vector3(), .06]];
 const _inv = new T.Matrix4(), _ri = new T.Matrix4();
 const legsNow = () => {
  sides.forEach(({thigh, shin, foot}, i) => {
   // Matrices were just updated from the root (stepAll): read them directly.
   legsW[i * 2][0].setFromMatrixPosition(thigh.matrixWorld); legsW[i * 2][1].setFromMatrixPosition(shin.matrixWorld);
   legsW[i * 2 + 1][0].copy(legsW[i * 2][1]); legsW[i * 2 + 1][1].setFromMatrixPosition(foot.matrixWorld);
  });
  return legsW;
 };
 function stepAll(dt, t, calm) {
  const R = st.root; R.updateMatrixWorld(true);
  const M = body.matrixWorld; _inv.copy(M).invert(); _ri.copy(R.matrixWorld).invert();
  const L = legsNow();
  for (const d of drapes) {if (!d.ready) d.reset(M); d.step(dt, t, M, _inv, L, calm); d.write(_ri)}
 }
 let acc = 0, parity = 0;
 p.userData.cloth = (t, dt) => {
  if (!drapes.length) return;
  const R = st.root; if (!R.visible) return;
  const e = R.matrixWorld.elements;
  const d2 = hasFocus ? (e[12] - focus.x) ** 2 + (e[14] - focus.z) ** 2 : 0;
  if (drapes[0].ready && d2 > CLOTH_RANGE * CLOTH_RANGE) return;
  // Beyond 12 m the cloth steps every other frame with the frames' time together.
  acc += dt; if (drapes[0].ready && d2 > 144 && (++parity & 1)) return;
  dt = acc; acc = 0;
  const t0 = performance.now();
  const h = min(dt, 1 / 30); stepAll(h, t, false);
  if (dt > 1 / 24) stepAll(min(dt - h, 1 / 30), t, false);
  clothStats.steps++; clothStats.ms += performance.now() - t0;
 };
 // Let the cloth hang for a posed or baked figure.
 p.userData.settle = (n = 45) => {if (!drapes.length) return; for (const d of drapes) d.ready = false; for (let i = 0; i < n; i++) stepAll(1 / 30, i / 30, true)};
 p.userData.tick(0, false);
 p.userData.settle(30);
 return p;
}

// Drop-in for the caravan kit: people come from here, carts, horses and trunks from caravan.js.
export function make(kind, seed = 1, name) {
 if (kind === 'person' || kind === 'player' || kind === 'sit') {
  const spec = name ? named(name) : kind === 'player' ? traveller() : null;
  return human(spec || {}, seed, kind === 'sit' || spec?.sit ? 'sit' : kind);
 }
 return caravan(kind, seed);
}
