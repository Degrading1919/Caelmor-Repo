// Iconsmith: item icons rendered from 3D models, as the pre-EoC client made its
// inventory sprites from each item's own model (oldschool.runescape.wiki/w/Items,
// "Characteristics": the icon "is generated from the 3-dimensional model").
// Each model is built here from the shared kit (Mesher, props, finishes), so an
// icon matches the thing in the world; nothing is copied from RuneScape.
//
// Pipeline: one small offscreen WebGLRenderer of its own (its own context, so the
// game renderer's programs, state and light count are never touched), an
// orthographic camera fitted to the model's bounds, a warm key light, a cool
// rim and a room environment for the metal. The 192 px render is outlined in
// dark umber, given a soft drop shadow down and to the right, and reduced to a
// 96 px sprite. Sprites are made one per idle slot, cached by item id for the
// session, and the renderer is released once the queue has been empty a while.
// Nothing renders per frame.
import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {ConvexGeometry} from 'three/addons/geometries/ConvexGeometry.js';
import {Mesher, col} from '../../kit/mesher.js';
import {markerPost, sack} from '../../kit/props.js';
import {seeded} from '../../kit/finishes.js';
import {itemModel} from '../wield.js';
// Items with a modelled GLB (core/wield.js MODELS) use it, loaded before rendering.
const held = new Map();

const {PI, sin, cos, abs} = Math, tau = PI * 2;
const N = 192, OUT = 96;

// ---- Model families. Each returns {g: Group, rx, ry, rz} in metres. ----
const V2 = (x, y) => new T.Vector2(x, y);
// A flat polygon in local XY extruded along Z; depth and colour may vary per vertex
// (a blade thins to its edge and brightens where it is honed).
function slab(k, m, pts, depth, color) {
 const d = i => typeof depth === 'function' ? depth(i) : depth, c = i => typeof color === 'function' ? color(i) : color;
 const tris = T.ShapeUtils.triangulateShape(pts.map(p => V2(p[0], p[1])), []);
 const F = i => [pts[i][0], pts[i][1], d(i) / 2], B = i => [pts[i][0], pts[i][1], -d(i) / 2];
 for (const [a, b, e] of tris) {k.tri(m, F(a), F(b), F(e), c(a), c(b), c(e)); k.tri(m, B(a), B(e), B(b), c(a), c(e), c(b))}
 for (let i = 0; i < pts.length; i++) {const j = (i + 1) % pts.length, s = col(c(i), .78); k.quad(m, F(i), F(j), B(j), B(i), s, s)}
}
// A curved strip (bark, a bent slice of meat): width w around an arc of radius r, length len.
function curl(k, m, w, len, r, outer, inner, n = 6) {
 const a0 = -w / r / 2, P = (i, y, rr) => {const a = a0 + (w / r) * i / n; return [sin(a) * rr, y, cos(a) * rr - r]};
 for (let i = 0; i < n; i++) {
  const jo = col(outer, 1 + k.j(.12)), ji = col(inner, 1 + k.j(.1));
  k.quad(m, P(i, 0, r), P(i + 1, 0, r), P(i + 1, len, r), P(i, len, r), jo, jo);
  k.quad(m, P(i + 1, 0, r - .012), P(i, 0, r - .012), P(i, len, r - .012), P(i + 1, len, r - .012), ji, ji);
 }
 for (const y of [0, len]) for (let i = 0; i < n; i++) {const e = col(inner, .8); k.quad(m, P(i, y, r), P(i + 1, y, r), P(i + 1, y, r - .012), P(i, y, r - .012), e, e)}
}
const metal = {metal: Object.assign(new T.MeshStandardMaterial({vertexColors: true, metalness: .72, roughness: .38}), {name: 'Icon / metal'}),
 brass: Object.assign(new T.MeshStandardMaterial({vertexColors: true, metalness: .8, roughness: .32}), {name: 'Icon / brass'}),
 hide: Object.assign(new T.MeshStandardMaterial({vertexColors: true, roughness: .8, metalness: 0}), {name: 'Icon / hide'})};
const mesher = (id, seedOff = 0) => new Mesher([...id].reduce((a, c) => a * 31 + c.charCodeAt(0) >>> 0, 7 + seedOff), metal);

const MODELS = {
 hatchet(id) {
  if (held.get(id)) {const g = new T.Group(); g.add(held.get(id).clone()); return {g, rx: .25, ry: .55, rz: -PI / 4 + .05}}
  const k = mesher(id), steel = /steel/.test(id), big = /axe/.test(id) && !/hatchet/.test(id);
  const L = big ? .62 : .5, haft = col(/crew/.test(id) ? 0x8f6844 : 0x7a5434), grip = col(0x3e2a1a);
  k.span('oak', [0, -L / 2, 0], [0, L / 2, 0], .024, .02, haft, 7);
  k.lathe('oak', 0, -L / 2 - .015, 0, [[0, 0], [.004, .03], [.03, .028], [.034, 0]], 7, col(0x5a3d26));       // swelled butt
  for (let i = 0; i < 5; i++) k.lathe('hide', 0, -L / 2 + .04 + i * .028, 0, [[0, .027], [.024, .027]], 7, col(i % 2 ? grip : col(0x5a3b22)));   // grip wrap
  const ir = steel ? 0xb2bcc4 : 0x5c5852, edge = steel ? 0xf2f6f8 : 0xb8b4ac, rust = 0x7e4626;
  k.push(0, L / 2 - .06, 0);
  const s = big ? 1.15 : 1;
  const head = [[.04, .035], [.04, -.035], [-.025, -.038], [-.08, -.06], [-.125, -.09], [-.14, -.03], [-.138, .03], [-.125, .08], [-.08, .045], [-.025, .036]].map(([x, y]) => [x * s, y * s]);
  slab(k, 'metal', head, i => [.05, .05, .044, .03, .012, .008, .008, .012, .03, .044][i] * s, i => col([4, 5, 6, 7].includes(i) ? edge : k.r() < .4 && !steel ? rust : ir, 1 + k.j(.06)));
  k.box('metal', .046 * s, 0, 0, .012, .062 * s, .05 * s, col(ir, .8));                                         // struck poll
  k.box('oak', 0, .045 * s, 0, .016, .014, .016, col(0x4a3220));                                                   // wedge
  k.pop();
  return {g: k.build('hatchet'), rx: .25, ry: .55, rz: -PI / 4 + .05};
 },
 knife(id) {
  const k = mesher(id);
  k.span('oak', [0, -.13, 0], [0, -.01, 0], .016, .018, col(0x4e3320), 7);
  for (const y of [-.1, -.07, -.04]) k.lathe('brass', 0, y, 0, [[0, .0195], [.006, .0195]], 7, col(0xb08a4a));
  k.lathe('brass', 0, -.142, 0, [[0, 0], [.004, .02], [.014, .019], [.018, 0]], 7, col(0xc09a58));
  k.box('metal', 0, 0, 0, .07, .012, .026, col(0x6e6a64));
  slab(k, 'metal', [[-.016, .005], [.017, .005], [.016, .12], [.004, .175], [-.012, .14]], i => [.009, .004, .003, .002, .008][i], i => col([1, 2, 3].includes(i) ? 0xd4d6d4 : 0x8d8f8e, 1 + k.j(.05)));
  return {g: k.build('knife'), rx: .2, ry: .5, rz: -PI / 4};
 },
 bow(id) {
  const k = mesher(id), wood = col(0x9a6838), n = 9, pts = [];
  for (let i = 0; i <= n * 2; i++) {const t = i / (n * 2) * 2 - 1, y = t * .55; pts.push([.11 * (1 - t * t) - .04 * t * t * t * t * 0, y, 0])}
  for (let i = 0; i < pts.length - 1; i++) {const t = Math.abs(i / (pts.length - 1) * 2 - 1); k.span('oak', pts[i], pts[i + 1], .021 - .01 * t, .021 - .01 * Math.abs((i + 1) / (pts.length - 1) * 2 - 1), wood, 6, false)}
  for (const e of [pts[0], pts[pts.length - 1]]) k.lathe('oak', e[0], e[1] - .01, 0, [[0, .011], [.02, 0]], 6, col(0xe9dcbc));   // horn nocks
  for (let i = 0; i < 4; i++) k.lathe('hide', .11, -.05 + i * .025, 0, [[0, .02], [.022, .02]], 7, col(i % 2 ? 0x5a3a20 : 0x6e4a2a));
  k.span('plain', pts[0], pts[pts.length - 1], .005, .005, col(0xf2ead2), 4, false);
  return {g: k.build('bow'), rx: .15, ry: .35, rz: -PI / 4};
 },
 arrows(id) {
  const k = mesher(id);
  for (const [dx, a] of [[-.035, .14], [0, 0], [.035, -.14]]) {
   k.push(dx, 0, 0, 0, 0, a);
   k.span('oak', [0, -.32, 0], [0, .27, 0], .006, .006, col(0xc8a06a), 5, false);
   slab(k, 'metal', [[-.013, .27], [.013, .27], [.0, .34]], i => [.006, .006, .002][i], i => col(i === 2 ? 0xd6d8d8 : 0x7a7670));
   for (let f = 0; f < 3; f++) {
    const a2 = f * tau / 3, cx = cos(a2), cz = sin(a2), feather = col(f === 0 ? 0xa8442c : 0xe6ddc8, 1 + k.j(.08));
    k.tri('plain', [cx * .006, -.29, cz * .006], [cx * .03, -.27, cz * .03], [cx * .006, -.2, cz * .006], feather);
    k.tri('plain', [cx * .006, -.29, cz * .006], [cx * .026, -.31, cz * .026], [cx * .03, -.27, cz * .03], feather);
   }
   k.box('oak', 0, -.325, 0, .014, .012, .014, col(0x3a2a1c));
   k.pop();
  }
  return {g: k.build('arrows'), rx: .3, ry: .3, rz: -PI / 4};
 },
 jerkin(id) {
  const k = mesher(id), hide = col(0x9a6a3e), dark = col(0x5a361c);
  // A flattened lathe for the body (scaled below), open at the neck; shoulder
  // pieces, straps with bronze buckles, laces and a stitched hem.
  k.lathe('hide', 0, 0, 0, [[0, .2], [.04, .21], [.16, .19], [.27, .19], [.34, .175], [.39, .12], [.4, .075]], 12, hide, .12);
  k.lathe('hide', 0, .01, 0, [[.39, .1], [.3, .14]], 12, col(0x3a2414));
  k.lathe('hide', 0, -.012, 0, [[0, .205], [.026, .213]], 12, dark);
  const g = k.build('jerkin body'); g.scale.set(1, 1, .5);
  const s = mesher(id, 3);
  for (const x of [-1, 1]) {
   s.push(x * .16, .33, 0, 0, 0, x * -.62);
   slab(s, 'hide', [[-.085, -.03], [.075, -.03], [.07, .025], [-.06, .03]], .14, col(0x8a5a30, 1 + s.j(.08)));
   s.pop();
   s.box('hide', x * .06, .18, .102, .026, .32, .008, dark, {a: x * .06});
   s.box('brass', x * .062, .25, .108, .034, .026, .006, col(0xd0a456));
   s.box('hide', x * .065, .25, .112, .012, .006, .004, col(0x2a1a0e));
  }
  for (let i = 0; i < 4; i++) s.box('plain', 0, .3 - i * .05, .098, .05, .007, .006, col(0xe6d4a4), {a: i % 2 ? .4 : -.4});
  for (let i = 0; i < 9; i++) {const x = -.16 + i * .04; s.box('plain', x, .022, .1 - x * x * .9, .014, .005, .004, col(0xe0cc9e))}
  const out = new T.Group(); out.add(g, s.build('jerkin parts'));
  return {g: out, rx: .18, ry: -.3, rz: 0};
 },
 shard(id) {
  // Two fused crystals of emberstone, faceted, lit from within.
  const r = seeded(77), g = new T.Group();
  const m = new T.MeshStandardMaterial({color: 0xe06a26, emissive: 0xa02a04, emissiveIntensity: .35, roughness: .22, metalness: .15, flatShading: true});
  for (const [len, w, ox, oy, rot] of [[.78, .11, 0, 0, 0], [.42, .075, .1, -.14, -.55], [.3, .06, -.08, -.18, .5]]) {
   const p = [];
   for (let i = 0; i < 7; i++) {const a = i / 7 * tau + r(-.2, .2); for (const y of [-.25, .2]) p.push(new T.Vector3(cos(a) * w * r(.75, 1), y * len * r(.9, 1.1), sin(a) * w * .8 * r(.75, 1)))}
   p.push(new T.Vector3(r(-.02, .02), len * .5, 0), new T.Vector3(0, -len * .45, 0));
   const mesh = new T.Mesh(new ConvexGeometry(p), m); mesh.position.set(ox, oy, 0); mesh.rotation.z = rot; g.add(mesh);
  }
  return {g, rx: .35, ry: .7, rz: -.45};
 },
 bark(id) {
  const k = mesher(id);
  for (const [x, z, a, len, w] of [[-.06, .03, PI + .35, .42, .17], [.07, -.03, .2, .38, .15]]) {
   k.push(x, -len / 2, z, a, 0, (a > 3 ? -.12 : .18) * .4);
   curl(k, 'tar', w, len, .085, col(0x6e5038), col(0xc87a48));
   for (let i = 0; i < 6; i++) k.box('tar', (k.r() - .5) * w * .8, k.r() * len, .004, .006, .04 + k.r() * .06, .006, col(0x2a1c12));   // fissures
   k.pop();
  }
  return {g: k.build('bark'), rx: .5, ry: .2, rz: -PI / 5};
 },
 logs(id) {
  const k = mesher(id), bark = 0x6a5038;
  for (const [x, y, r] of [[-.075, 0, .07], [.075, 0, .068], [0, .12, .066]]) {
   k.span('oak', [x, y, -.26], [x + k.j(.01), y, .26], r, r * .94, col(bark, .9 + k.r() * .2), 8, false);
   for (const z of [-.26, .26]) {
    k.push(x, y, z, 0, z > 0 ? -PI / 2 : PI / 2);
    k.lathe('plain', 0, 0, 0, [[0, r * .94], [.003, r * .7], [.004, r * .35], [.005, 0]], 8, col(0xd6b27a));
    k.lathe('plain', 0, .0015, 0, [[0, r * .5], [.0035, r * .44]], 8, col(0xa47a48));
    k.pop();
   }
  }
  for (const z of [-.12, .12]) {
   const pts = []; for (let i = 0; i <= 12; i++) {const a = i / 12 * tau; pts.push([cos(a) * .16, .045 + sin(a) * .135, z])}
   for (let i = 0; i < 12; i++) k.span('plain', pts[i], pts[i + 1], .007, .007, col(0xcdb27a), 4, false);
  }
  return {g: k.build('logs'), rx: .35, ry: -.75, rz: 0};
 },
 strips(id) {
  const k = mesher(id);
  for (let i = 0; i < 4; i++) {
   k.push(-.06 + i * .04, 0, i * .004, 0, 0, -.15 + i * .1);
   const pts = []; for (let j = 0; j <= 6; j++) {const y = -.2 + j * .067, w = .016 + .004 * sin(j * 2.1 + i); pts.push([w + .01 * sin(j + i), y])}
   for (let j = 6; j >= 0; j--) {const y = -.2 + j * .067; pts.push([-.016 + .006 * cos(j * 1.7 + i) + .01 * sin(j + i), y])}
   slab(k, 'hide', pts, .01, j => col(j % 3 ? 0x7a3a1e : 0x9a5a2e, 1 + k.j(.1)));
   k.pop();
  }
  k.box('plain', 0, -.02, .02, .2, .018, .012, col(0xc8ad78));
  return {g: k.build('strips'), rx: .3, ry: .2, rz: -PI / 4};
 },
 meat(id, cooked) {
  const k = mesher(id), m = cooked ? 0x8e4a26 : 0xb0483c, fat = cooked ? 0xc99050 : 0xead2c0;
  // pt3: a haunch (it read as a lollipop): the meat tapers into a short, thick bone with a
  // knuckle, like RuneScape's cooked-meat icon, instead of a round disc on a thin stick.
  k.lathe('hide', 0, 0, 0, [[0, .04], [.04, .065], [.1, .11], [.17, .145], [.24, .15], [.3, .12], [.34, .06], [.355, 0]], 12, col(m), .14);
  k.lathe('hide', 0, .27, 0, [[0, .128], [.014, .13]], 12, col(fat));
  k.span('plain', [0, -.075, 0], [0, .03, 0], .036, .042, col(0xece2cc), 7);
  k.lathe('plain', 0, -.115, 0, [[0, 0], [.006, .045], [.03, .056], [.05, .03], [.056, 0]], 8, col(0xf2eadb));
  const g = k.build('meat'); g.children.forEach(c => c.scale.set(1, 1, .72));
  return {g, rx: .35, ry: .3, rz: -PI / 3};
 },
 fowl(id) {
  // A plucked bird on its back, legs up: the body along Z, drumsticks to the sides.
  const k = mesher(id), skin = col(0xe8b494);
  k.push(0, 0, 0, 0, PI / 2);
  k.lathe('hide', 0, -.17, 0, [[0, .03], [.04, .1], [.12, .14], [.22, .13], [.3, .08], [.34, .03]], 12, skin, .05);
  k.pop();
  for (const x of [-1, 1]) {
   k.span('hide', [x * .09, .06, -.02], [x * .13, .17, -.1], .055, .036, col(0xdca484), 8);
   k.span('plain', [x * .13, .17, -.1], [x * .14, .22, -.13], .016, .013, col(0xf3ead8), 5);
   k.lathe('plain', x * .14, .215, -.13, [[0, .02], [.012, .022], [.02, 0]], 6, col(0xf6efe2));
   k.span('hide', [x * .12, .02, .07], [x * .17, -.01, .13], .04, .02, col(0xd49a7a), 6);         // wing tips
  }
  for (let i = 0; i < 14; i++) {const a = k.r() * PI, z = (k.r() - .5) * .3; k.box('plain', cos(a) * .13, sin(a) * .12 + .02, z, .006, .006, .006, col(0xb87a60))}   // pores
  return {g: k.build('fowl'), rx: .75, ry: .55, rz: 0};
 },
 bowl(id, full) {
  const k = mesher(id);
  k.lathe('oak', 0, 0, 0, [[0, 0], [.005, .09], [.03, .15], [.09, .2], [.13, .215], [.135, .2]], 14, col(0x8a5c34), .05);
  k.lathe('oak', 0, .002, 0, [[.13, .2], [.09, .185], [.04, .13], [.02, 0]], 14, col(0x6a4426), .05);
  if (full) {
   k.lathe('hide', 0, .1, 0, [[0, .19], [.003, 0]], 14, col(0x9a5426), .1);
   for (let i = 0; i < 10; i++) {const a = k.r() * tau, r = k.r() * .13; k.box('hide', cos(a) * r, .108, sin(a) * r, .03, .02, .028, col(k.pick([0xd2a06a, 0xe8c88a, 0x6a8a3a, 0x8e3a22])), {ry: k.r() * 3, a: k.r()})}
   k.span('oak', [.04, .1, -.03], [.26, .25, -.12], .012, .01, col(0xb08a5c), 5);      // spoon
   k.lathe('oak', .04, .09, -.03, [[0, 0], [.012, .03], [.02, 0]], 6, col(0xb08a5c));
  }
  return {g: k.build('bowl'), rx: .55, ry: .3, rz: 0};
 },
 coins(id) {
  const k = mesher(id), tones = [0xc8a24c, 0xb5b5ad, 0xc8a24c, 0xa8783a];
  const at = [[0, 0, 0, 0], [0, .018, 0, 1], [.004, .036, .002, 2], [.13, 0, .06, 3], [-.12, 0, .07, 0], [-.02, .009, .15, 1]];
  for (const [x, y, z, t] of at) {
   k.push(x, y, z, k.r() * 3);
   k.lathe('brass', 0, 0, 0, [[0, 0], [0, .07], [.016, .07], [.016, 0]], 14, col(tones[t], 1 + k.j(.06)));
   k.lathe('brass', 0, .0165, 0, [[0, .05], [.002, .045], [.002, 0]], 10, col(tones[t], .82));
   k.pop();
  }
  k.push(.05, .07, -.06, .4, -.9); k.lathe('brass', 0, 0, 0, [[0, 0], [0, .07], [.016, .07], [.016, 0]], 14, col(tones[0], 1.05)); k.pop();
  return {g: k.build('coins'), rx: .6, ry: .3, rz: 0};
 },
 paper(id) {
  const k = mesher(id), sheet = col(0xe8dab4);
  k.push(0, 0, 0, 0, 0, .06);
  slab(k, 'lime', [[-.17, -.12], [.17, -.12], [.175, .115], [-.165, .12]], .006, i => col(sheet, 1 + k.j(.05)));
  slab(k, 'lime', [[-.17, .02], [.175, .02], [0, -.1]], .008, col(0xd8c69c));   // folded flap
  for (let i = 0; i < 4; i++) k.box('plain', -.08 + (i % 2) * .02, .08 - i * .022, .006, .16 - i * .02, .006, .002, col(0x6a5638));
  k.push(0, -.035, .008, 0, PI / 2);
  k.lathe('plain', 0, 0, 0, [[0, 0], [0, .045], [.006, .05], [.014, .04], [.016, 0]], 11, col(0xa82818));
  k.lathe('plain', 0, .0165, 0, [[0, .022], [.003, 0]], 8, col(0x7a1a10));
  k.pop();
  k.box('plain', .04, -.06, .006, .012, .09, .003, col(0x8a2a1a), {a: .5});
  k.box('plain', -.03, -.065, .006, .012, .08, .003, col(0x8a2a1a), {a: -.45});
  k.pop();
  return {g: k.build('paper'), rx: -.45, ry: .15, rz: -.2};
 },
 post(id) {
  const k = mesher(id);
  markerPost(k, 0, 0, 0, 0, {h: .62, r: .1, tone: 0x8f8a7d, notches: [.34, .42, .5], snapped: true, cap: true, band: true});
  return {g: k.build('post'), rx: .2, ry: .5, rz: -PI / 4};
 },
 stem(id) {
  const k = mesher(id), bark = 0x6a5a3e;
  k.span('oak', [0, -.42, 0], [0, .42, 0], .036, .028, col(bark), 7, false);
  for (const [y, s] of [[-.42, 1], [.42, -1]]) {k.push(0, y, 0, 0, s > 0 ? PI : 0); k.lathe('plain', 0, 0, 0, [[0, s > 0 ? .03 : .024], [.002, 0]], 7, col(0xd8c08a)); k.pop()}
  for (const [y, a] of [[.1, .8], [-.18, -.9], [.28, -.7]]) k.span('oak', [0, y, 0], [sin(a) * .05, y + .035, cos(a) * .03], .008, .005, col(bark, 1.1), 5);
  k.push(0, .22, 0); k.lathe('plain', 0, 0, 0, [[0, .033], [.03, .033]], 8, col(0xb4533b));
  k.push(.03, -.02, 0, 0, 0, -.4); slab(k, 'plain', [[0, 0], [.08, -.02], [.075, -.05], [0, -.03]], .004, col(0xb4533b)); k.pop(); k.pop();
  return {g: k.build('stem'), rx: .2, ry: .5, rz: -PI / 4};
 },
 // Interface glyphs (tab stones, skills), made the same way as the items.
 crossed(id) {
  const a = MODELS.hatchet('crew_hatchet'), b = MODELS.knife('iron_knife'), g = new T.Group();
  a.g.rotation.set(0, .5, -PI / 4, 'ZXY'); b.g.rotation.set(0, .5, PI / 4, 'ZXY'); b.g.scale.setScalar(1.9); b.g.position.set(0, -.02, .05);
  g.add(a.g, b.g); return {g, rx: .15, ry: 0, rz: 0};
 },
 tally(id) {
  const k = mesher(id);
  k.box('oak', 0, -.02, 0, .5, .05, .16, col(0x6a4a2e));
  [.16, .3, .22, .44].forEach((h, i) => {const x = -.18 + i * .12; k.box('oak', x, h / 2, 0, .075, h, .075, col([0x9a7a4a, 0xa8864e, 0x8f6c40, 0xc09a58][i])); k.box('oak', x, h + .004, 0, .07, .01, .07, col(0xd8c08a))});
  return {g: k.build('tally'), rx: .35, ry: .5, rz: 0};
 },
 scroll(id) {
  const k = mesher(id);
  k.box('lime', 0, 0, 0, .3, .36, .006, col(0xe6d6ae));
  for (let i = 0; i < 5; i++) k.box('plain', -.03 + (i % 2) * .02, .1 - i * .05, .006, .2 - (i % 3) * .03, .008, .002, col(0x6a5638));
  for (const y of [.19, -.19]) {k.span('lime', [-.17, y, .02], [.17, y, .02], .035, .035, col(0xdccaa0), 9); for (const x of [-.19, .19]) k.span('oak', [x * .9, y, .02], [x * 1.12, y, .02], .022, .026, col(0x6a4426), 7)}
  k.box('plain', .06, -.12, .03, .03, .14, .004, col(0xa82818), {a: .3});
  return {g: k.build('scroll'), rx: .2, ry: .35, rz: -.2};
 },
 satchel(id) {
  const k = mesher(id), hide = col(0x8a5a32);
  k.lathe('hide', 0, 0, 0, [[0, .16], [.03, .2], [.2, .2], [.27, .16], [.29, 0]], 10, hide, .1);
  const g = k.build('satchel body'); g.scale.set(1.1, 1, .55);
  const s = mesher(id, 2);
  s.push(0, .26, .07, 0, -.25); slab(s, 'hide', [[-.19, 0], [.19, 0], [.17, -.16], [0, -.2], [-.17, -.16]], .02, col(0x7a4c28)); s.pop();
  s.box('brass', 0, .1, .135, .05, .04, .01, col(0xd0a456)); s.box('hide', 0, .17, .125, .025, .12, .008, col(0x4e3018));
  s.rope('hide', [-.2, .22, 0], [.2, .22, 0], -.22, .014, col(0x5a361c), 10, 4);
  const out = new T.Group(); out.add(g, s.build('satchel parts'));
  return {g: out, rx: .15, ry: -.3, rz: 0};
 },
 helm(id) {
  // A riveted iron cap on a leather lining, with a nose guard.
  const k = mesher(id), iron = 0x8c8c86;
  k.lathe('metal', 0, 0, 0, [[0, .2], [.05, .198], [.1, .185], [.15, .155], [.2, .105], [.23, .05], [.24, 0]], 16, col(iron), .05);
  k.lathe('metal', 0, -.005, 0, [[0, .212], [.045, .212], [.05, .2]], 16, col(0x6e6c66));
  k.lathe('hide', 0, -.03, 0, [[0, .2], [.03, .205]], 16, col(0x5a3820));
  for (let i = 0; i < 8; i++) {const a = i / 8 * tau; k.lathe('brass', cos(a) * .214, .02, sin(a) * .214, [[0, .012], [.008, 0]], 6, col(0xd0a456))}
  k.box('metal', 0, -.04, .21, .04, .15, .02, col(0x9a9a94));
  return {g: k.build('helm'), rx: .12, ry: .6, rz: 0};
 },
 cog(id) {
  const k = mesher(id), pts = [];
  for (let i = 0; i < 10; i++) {const a = i / 10 * tau; for (const [da, r] of [[-.12, .17], [-.08, .23], [.08, .23], [.12, .17]]) pts.push([cos(a + da) * r, sin(a + da) * r])}
  slab(k, 'brass', pts, .06, i => col(0xc0904a, 1 + k.j(.06)));
  k.push(0, 0, .031, 0, PI / 2); k.lathe('metal', 0, 0, 0, [[0, .07], [.012, .055], [.014, 0]], 12, col(0x5a3a20)); k.pop();
  return {g: k.build('cog'), rx: .35, ry: .45, rz: .2};
 },
 shield(id) {
  // A round board shield: planks, an iron rim and a bronze boss.
  const k = mesher(id);
  k.push(0, 0, 0, 0, PI / 2);
  k.lathe('oak', 0, 0, 0, [[0, 0], [0, .3], [.03, .3], [.03, 0]], 18, col(0x9a7040), .1);
  k.lathe('metal', 0, .028, 0, [[0, .31], [.012, .31], [.02, .28], [.016, .27]], 18, col(0x6e6a64));
  k.lathe('brass', 0, .03, 0, [[0, .1], [.02, .095], [.05, .07], [.075, .03], [.08, 0]], 12, col(0xd8aa5a));
  k.pop();
  for (const x of [-.2, -.1, 0, .1, .2]) k.box('oak', x, 0, .031, .006, .54 - abs(x) * 1.1, .004, col(0x3a2414));
  return {g: k.build('shield'), rx: .2, ry: .5, rz: 0};
 },
 heart(id) {
  const k = mesher(id), red = col(0xc0281c);
  for (const x of [-1, 1]) {k.push(x * .075, .05, 0, 0, 0, x * -.5); k.lathe('hide', 0, -.12, 0, [[0, 0], [.03, .07], [.1, .1], [.17, .085], [.22, .04], [.24, 0]], 12, red, .03); k.pop()}
  k.push(0, -.03, 0, 0, PI); k.lathe('hide', 0, 0, 0, [[0, .13], [.08, .09], [.17, .02], [.2, 0]], 12, red, .03); k.pop();
  const g = k.build('heart'); g.children.forEach(c => c.scale.set(1, 1, .6));
  return {g, rx: .1, ry: .3, rz: 0};
 },
 bundle(id) {
  const k = mesher(id);
  sack(k, 0, 0, 0, .6, .3);
  return {g: k.build('bundle'), rx: .3, ry: .3, rz: 0};
 }
};
// Item ids and names to a model family (the same words as the drawn fallbacks).
const GLYPH = {'tab:combat': ['crossed'], 'tab:skills': ['tally'], 'tab:quests': ['scroll'], 'tab:inventory': ['satchel'], 'tab:equipment': ['helm'], 'tab:settings': ['cog'],
 'skill:woodcutting': ['hatchet'], 'skill:hunting': ['bow'], 'skill:cooking': ['bowl', true], 'skill:melee': ['knife'], 'skill:ranged': ['arrows'], 'skill:magic': ['shard'], 'skill:defence': ['shield'], 'skill:vitality': ['heart']};
function family(id, name = '') {
 if (GLYPH[id]) return GLYPH[id];
 if (/^(tab|skill):/.test(id)) return null;
 const s = (id + ' ' + name).toLowerCase();
 if (/stem|stake/.test(s)) return ['stem'];
 if (/post|marker/.test(s)) return ['post'];
 if (/order|letter|note|dispatch|paper/.test(s)) return ['paper'];
 if (/knife/.test(s)) return ['knife'];
 if (/hatchet|axe/.test(s)) return ['hatchet'];
 if (/arrow|bolt/.test(s)) return ['arrows'];
 if (/bow/.test(s)) return ['bow'];
 if (/jerkin|leathers|hide/.test(s)) return ['jerkin'];
 if (/shard|ember/.test(s)) return ['shard'];
 if (/bark/.test(s)) return ['bark'];
 if (/timber|log|wood/.test(s)) return ['logs'];
 if (/strip/.test(s)) return ['strips'];
 if (/stew|soup/.test(s)) return ['bowl', true];
 if (/fowl|bird|goose/.test(s)) return ['fowl'];
 if (/meat|game/.test(s)) return ['meat', /cook|roast/.test(s)];
 if (/pay|coin|silver/.test(s)) return ['coins'];
 if (/bowl/.test(s)) return ['bowl', false];
 return null;
}

// ---- Renderer, made on first use and released when idle ----
let R = null, scene = null, cam = null, idleTimer = 0;
function rig() {
 if (R) return;
 const canvas = document.createElement('canvas');
 R = new T.WebGLRenderer({canvas, antialias: true, alpha: true, preserveDrawingBuffer: true, powerPreference: 'low-power'});
 R.setPixelRatio(1); R.setSize(N, N, false); R.setClearColor(0x000000, 0);
 R.outputColorSpace = T.SRGBColorSpace; R.toneMapping = T.ACESFilmicToneMapping; R.toneMappingExposure = 1.18;
 scene = new T.Scene();
 const pm = new T.PMREMGenerator(R); scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; scene.environmentIntensity = .55; pm.dispose();
 const key = new T.DirectionalLight(0xfff0d6, 2.6); key.position.set(-1.2, 1.6, 1.4);
 const rim = new T.DirectionalLight(0xbfd6ff, 1.3); rim.position.set(1.4, .6, -1.2);
 const fill = new T.HemisphereLight(0xfff4e0, 0x3a2a1a, .7);
 scene.add(key, rim, fill);
 cam = new T.OrthographicCamera(-1, 1, 1, -1, .01, 50); cam.position.set(0, 0, 10); cam.lookAt(0, 0, 0);
}
function release() {
 if (!R) return;
 scene.environment?.dispose(); R.dispose(); R.forceContextLoss(); R = scene = cam = null;
}
const box = new T.Box3(), ctr = new T.Vector3(), size = new T.Vector3();
function render(fam, id) {
 rig();
 const m = MODELS[fam[0]](id, fam[1]);
 const holder = new T.Group(); holder.add(m.g);
 // Turn about Y, tilt toward the camera, then lay the item diagonal in the picture.
 m.g.rotation.set(m.rx, m.ry, m.rz, 'ZXY');
 holder.updateMatrixWorld(true);
 box.setFromObject(holder, true); box.getCenter(ctr); box.getSize(size);
 m.g.position.sub(ctr);
 const half = Math.max(size.x, size.y) * .5 * 1.1;
 cam.left = -half; cam.right = half; cam.top = half; cam.bottom = -half; cam.updateProjectionMatrix();
 scene.add(holder);
 R.render(scene, cam);
 scene.remove(holder);
 holder.traverse(o => {if (o.isMesh && !o.userData.shared) {o.geometry.dispose(); if (!o.material.name?.startsWith('Kit') && !o.material.name?.startsWith('Icon')) o.material.dispose()}});
 return finish(R.domElement);
}
// The RS-style finish: a dark outline round the silhouette, a soft shadow below
// and to the right, then reduced to the sprite size.
function finish(src) {
 const mk = n => {const c = document.createElement('canvas'); c.width = c.height = n; return [c, c.getContext('2d')]};
 const [sil, sg] = mk(N); sg.drawImage(src, 0, 0); sg.globalCompositeOperation = 'source-in'; sg.fillStyle = '#140b05'; sg.fillRect(0, 0, N, N);
 const [big, bg] = mk(N);
 bg.save(); bg.filter = 'blur(3px)'; bg.globalAlpha = .55; bg.drawImage(sil, 5, 6); bg.restore();
 for (let a = 0; a < 12; a++) bg.drawImage(sil, cos(a / 12 * tau) * 2.6, sin(a / 12 * tau) * 2.6);
 bg.drawImage(src, 0, 0);
 const [out, og] = mk(OUT); og.imageSmoothingQuality = 'high'; og.drawImage(big, 0, 0, OUT, OUT);
 return out;
}

// ---- Queue and cache ----
const cache = new Map(), waiting = new Map();
let busy = false;
const idle = window.requestIdleCallback ? fn => requestIdleCallback(fn, {timeout: 400}) : fn => setTimeout(fn, 30);
function pump() {
 if (busy) return;
 const next = waiting.keys().next();
 if (next.done) {clearTimeout(idleTimer); idleTimer = setTimeout(release, 4000); return}
 busy = true; clearTimeout(idleTimer);
 idle(async () => {
  const id = next.value, job = waiting.get(id); waiting.delete(id);
  if (!held.has(id)) held.set(id, await Promise.race([itemModel(id), new Promise(r => setTimeout(() => r(null), 8000))]));
  let sprite = null;
  try {sprite = render(job.fam, id)} catch (e) {console.warn('iconsmith: ' + id, e)}
  cache.set(id, sprite);
  if (sprite) for (const cb of job.cbs) cb(sprite);
  busy = false; pump();
 });
}
// Whether an item has a model here.
export const modelled = (id, name) => !!family(id, name);
// A finished sprite, or null (not modelled, or not made yet).
export const sprite = id => cache.get(id) || null;
// Ask for a sprite; cb(canvas) runs once it is made (at once if cached).
export function want(id, name, cb) {
 if (cache.has(id)) {const s = cache.get(id); if (s) cb(s); return}
 const fam = family(id, name); if (!fam) return;
 const job = waiting.get(id); if (job) job.cbs.push(cb); else waiting.set(id, {fam, cbs: [cb]});
 pump();
}
export const SPRITE = OUT;
// A finished sprite as an image URL (for HTML strings), cached.
const urls = new Map();
export function spriteUrl(id) {
 const s = cache.get(id); if (!s) return null;
 let u = urls.get(id); if (!u) urls.set(id, u = s.toDataURL('image/png'));
 return u;
}
