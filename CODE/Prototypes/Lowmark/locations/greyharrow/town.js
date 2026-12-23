// Greyharrow's buildings from layout.py, the gatehouse at the road bridge, the
// silent bell tower (P25) with its outside stair and lookout gallery, and the
// north palisade. Generic pieces come from kit/masonry.js.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {col} from '../../kit/mesher.js';
import {mesher} from '../../kit/glass.js';
import {building, wall, quoins, frame, roof, windowFill, doorFill, stair, chimney, gable, C} from '../../kit/masonry.js';
import {lantern, barrel, crate, firewood, bench, waterButt, sack, poleRack, ladder, stake, cart} from '../../kit/props.js';
import {PALISADE, NORTH_GATE, CIRCUIT, POSTERN, LOWV, streetDist} from './plan.js';

const {sin, cos, PI, abs, max, min, floor, hypot, atan2} = Math, sides = [-1, 1];

export function footprints(list) {
 return list.map(([kind, u, v, a, w, d, floors, style, seed]) => {const r = a * PI / 180; return {kind, u, v, a: r, w, d, floors, style, seed, c: cos(r), s: sin(r)}})
  .map(f => f.kind === 'gatehouse' ? {...f, w: 14.4, d: 5.2} : f);
}
let shadowTex = null;
function contact() {
 if (!shadowTex) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 10, 64, 64, 64); gr.addColorStop(0, 'rgba(22,16,10,.75)'); gr.addColorStop(.55, 'rgba(26,18,10,.45)'); gr.addColorStop(1, 'rgba(26,18,10,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128); shadowTex = new T.CanvasTexture(c);
 }
 const m = new T.MeshBasicMaterial({map: shadowTex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3}); m.name = 'Greyharrow contact shade'; return m;
}

export function* townBuildings(env) {
 const {add, Hg, boxes, lights, feet, ticks} = env;
 const shade = contact(), clusters = new Map(), shades = [];
 // Buildings merge into a few area clusters, one mesh per finish per cluster.
 const cluster = (u, v) => {const key = (u < -15 ? 0 : u < 15 ? 1 : 2) + ',' + (v < 15 ? 0 : 1); if (!clusters.has(key)) clusters.set(key, mesher(31 + clusters.size * 17)); return clusters.get(key)};
 for (const f of feet) {
  const {kind, u, v, a, w, d, floors, style, seed} = f;
  const corners = [[-w / 2, -d / 2], [w / 2, -d / 2], [w / 2, d / 2], [-w / 2, d / 2]].map(([x, z]) => Hg(u + x * f.c + z * f.s, v - x * f.s + z * f.c));
  const base = max(...corners) - .03;
  const k = cluster(u, v);
  k.push(u, base, v, a);
  let top;
  if (kind === 'gatehouse') top = gatehouse(k, seed, lights, env, base);
  else if (kind === 'tower') top = tower(k, seed, env, base);
  else {
   const spec = greyharrowIdiom({w, d, floors, style, seed, u, v});
   if (kind === 'barracks') Object.assign(spec, {door: -3.6, hood: true, lit: .7, chimney: -1, signs: k2 => militia(k2, w, d)});
   if (seed === 4) Object.assign(spec, {door: 2.6, lit: .8, wash: 0xf2ecdf, signs: (k2, o) => tallyHouse(k2, o)});
   if (seed === 6) Object.assign(spec, {door: -2.2, lit: .9, hood: true});
   if (seed === 14) Object.assign(spec, {roof: 'thatch', rise: 3.4, door: 1.6, open: .3, chimney: 0, loft: false, stone: 0xb3ab9c, signs: (k2, o) => iceHouse(k2, o)});
   if (seed === 28) Object.assign(spec, {roof: 'slate', open: 1.4, signs: (k2, o) => {crate(k2, 2.7, 0, 3.8, .7, .5, .5, .3); crate(k2, 3.1, .5, 3.7, .6, .45, .45, -.2); sack(k2, -2.9, 0, 3.6); sack(k2, -3.4, 0, 3.9, .9, 1)}});
   const b = building(spec, k);
   top = b.ridge + (spec.roof === 'slate' ? .3 : 0);
   if (spec.roof === 'slate') copedGables(k, spec, b);
   if (spec.type === 'range') dormers(k, spec, b);
   if (spec.type === 'towerhouse') top = max(top, stairTurret(k, spec, b));
   dressHouse(k, spec, b);
  }
  k.pop();
  // Contact shade on the ground, rotated with the house.
  shades.push(new T.PlaneGeometry(w + 3, d + 3).rotateX(-PI / 2).rotateY(a).translate(u, Hg(u, v) + .05, v));
  boxes.push([u, v, w / 2, d / 2, base + top, f.c, f.s]);
  yield;
 }
 for (const [key, k] of clusters) {add(k.build('Greyharrow buildings ' + key)); yield}
 const sh = new T.Mesh(mergeGeometries(shades), shade); sh.renderOrder = 3; sh.userData.ownMaterial = true; add(sh, 'Greyharrow contact shade');
 palisade(env);
 yield;
 lowWall(env);
 dockYard(env);
 yards(env);
 yield;
}

// Retaining wall between the upper town and the low dock quarter, open where
// the dock lane runs down its cutting. Faces the low side; coped, with a low
// breastwork on the upper edge.
export const LOWWALL = [[7.5, 61], [7.5, 39], [33, 39], [35, 36.5], [57, 36.5]];
function lowWall(env) {
 const {add, Hg} = env, k = mesher(921);
 let ou = 0;
 for (let i = 1; i < LOWWALL.length; i++) {
  const [a, b] = LOWWALL[i - 1], [c, d] = LOWWALL[i], L = hypot(c - a, d - b), n = Math.ceil(L / 1.2);
  // Normal toward the low side.
  let nx = (d - b) / L, nz = -(c - a) / L;
  if (i === 1) {nx = 1; nz = 0}
  if (nx * 1 + nz * 1 < 0) {nx = -nx; nz = -nz}
  for (let j = 0; j < n; j++) {
   const t0 = j / n, t1 = (j + 1) / n, p = [a + (c - a) * t0 + nx * .5, b + (d - b) * t0 + nz * .5], q = [a + (c - a) * t1 + nx * .5, b + (d - b) * t1 + nz * .5];
   const mu = (p[0] + q[0]) / 2, mv = (p[1] + q[1]) / 2;
   if (i === 2 && mu > 22.4 && mu < 29.6) {ou += L / n; continue}
   const top = Hg(mu - nx * 1.4, mv - nz * 1.4) + .1, foot = Hg(mu + nx * 1.2, mv + nz * 1.2) - .4, len = hypot(q[0] - p[0], q[1] - p[1]), ang = atan2(q[1] - p[1], q[0] - p[0]);
   if (top - foot < .5) {ou += len; continue}
   k.push(p[0], 0, p[1], -ang);
   // The plane faces local +Z; flip so it faces the low side.
   const fz = nx * -Math.sin(ang) + nz * Math.cos(ang) > 0 ? 1 : -1;
   k.push(len / 2, 0, 0, fz > 0 ? 0 : PI);
   k.plane('stone', -len / 2 - .01, foot, len / 2 + .01, top, 0, col(0x8a8274), col(0xb2aa9b), 2.4, ou);
   k.box('ashlar', 0, top + .08, -.25, len + .04, .16, .62, col(0xb7af9f, 1 + k.j(.05)), {uv: 'unit'});
   k.box('stone', 0, top + .55, -.42, len + .03, .8, .42, col(0xaaa294, 1 + k.j(.05)), {uv: 2.4});
   k.pop(); k.pop();
   ou += len;
  }
 }
 add(k.build('Greyharrow dock quarter wall'));
}

// The low dock quarter's working yard between the lane and the quay: sawn
// timber stacked on bearers, barrels and sacks waiting for the carts, a cart
// with its shafts down, and a sledge for the ice house.
function dockYard(env) {
 const {add, Hg} = env, k = mesher(778);
 const stack = (u, v, a, len, rows) => {
  k.push(u, Hg(u, v), v, a);
  for (const x of [-len / 2 + .4, 0, len / 2 - .4]) k.box('oak', x, .08, 0, .16, .16, 1.5, col(0x4a3a2c));
  for (let r = 0; r < rows; r++) for (let i = 0; i < 5 - r; i++) k.box('oak', 0, .24 + r * .19, -.52 + i * .26 + r * .13, len, .17, .23, col(0x9d7a52, .85 + k.r() * .25));
  k.pop();
 };
 stack(14.2, 45.6, .1, 4.2, 4); stack(15.4, 48.4, .05, 3.6, 3); stack(21.6, 47.8, -.15, 3.2, 2);
 for (const [u, v, s, a] of [[25.2, 46.2, 1, 0], [25.9, 46.6, .95, 1], [25.4, 47.1, .9, 2], [33.4, 51.3, 1, .4], [34.1, 51.6, .9, 1]]) barrel(k, u, Hg(u, v), v, s, a);
 for (const [u, v] of [[27, 46.9], [27.4, 47.6], [34.9, 51.1]]) sack(k, u, Hg(u, v), v, 1, k.r() * 3);
 cart(k, 11.6, Hg(11.6, 42.2), 42.2, 1.75, {fill: kk => {for (let i = 0; i < 4; i++) kk.box('oak', 0, .15 + i * .12, 0, .3, .1, 2.2, col(0x9d7a52))}});
 add(k.build('Greyharrow dock yard'));
}

// Back yards: kitchen beds, washing lines and stacks behind the houses, so the
// plateau between the lanes is worked ground rather than lawn. Everything is
// walkable or slim (no new walls across the navigation).
function yards(env) {
 const {add, Hg, feet} = env, k = mesher(777);
 const inside = (u, v, pad) => feet.some(f => {const du = u - f.u, dv = v - f.v, lx = du * f.c - dv * f.s, lz = du * f.s + dv * f.c; return abs(lx) < f.w / 2 + pad && abs(lz) < f.d / 2 + pad});
 const clear = (u, v) => !inside(u, v, .6) && streetDist(u, v).d > 1.2;
 const to = (f, x, z) => [f.u + x * f.c + z * f.s, f.v - x * f.s + z * f.c];
 const soil = col(0x4a3b2c), greens = [0x5d7a34, 0x6f8a3c, 0x4f6a30, 0x86913f];
 for (const f of feet) {
  if (f.kind !== 'house' && f.kind !== 'barracks') continue;
  const kind = f.seed % 4, zb = -f.d / 2 - 1.2;
  if (kind === 0 || kind === 2) {
   // Kitchen beds: dug strips with rows of greens, a path between.
   const n = kind === 0 ? 3 : 2;
   for (let i = 0; i < n; i++) {
    const x = -f.w / 2 + 1 + i * 1.7, z = zb - 1.6, [u, v] = to(f, x, z);
    if (!clear(u, v) || !clear(...to(f, x, z - 1.4)) || !clear(...to(f, x, z + 1.4))) continue;
    const y = Hg(u, v);
    k.box('plain', u, y + .05, v, 1.1, .16, 3, soil.clone().multiplyScalar(.9 + .2 * k.r()), {ry: f.a});
    for (let j = 0; j < 7; j++) for (const s of sides) {
     const [pu, pv] = to(f, x + s * .28, z - 1.25 + j * .42);
     k.lathe('plain', pu, Hg(pu, pv) + .12, pv, [[0, .12], [.12, .15], [.26, 0]], 5, col(greens[(f.seed + j) % 4], .9 + .2 * k.r()));
    }
   }
  }
  if (kind === 1 || kind === 2) {
   // Washing line between two posts, linen and wool hung out in the wind.
   const x0 = -f.w / 2 + .6, x1 = f.w / 2 - .6, z = zb - (kind === 2 ? 5 : 1.8), A = to(f, x0, z), B = to(f, x1, z);
   if (clear(...A) && clear(...B)) {
    const ya = Hg(...A), yb = Hg(...B);
    k.span('oak', [A[0], ya, A[1]], [A[0], ya + 2.1, A[1]], .05, .045, col(0x5a4636), 5);
    k.span('oak', [B[0], yb, B[1]], [B[0], yb + 2.1, B[1]], .05, .045, col(0x5a4636), 5);
    k.rope('plain', [A[0], ya + 2.05, A[1]], [B[0], yb + 2.05, B[1]], .18, .01, col(0xc9b98f), 6, 3);
    const n = 3 + f.seed % 3;
    for (let i = 0; i < n; i++) {
     const t = (i + .7) / (n + .4), u = A[0] + (B[0] - A[0]) * t, v = A[1] + (B[1] - A[1]) * t, y = ya + (yb - ya) * t + 2.05 - .18 * 4 * t * (1 - t);
     const w = .5 + .35 * k.r(), h = .55 + .4 * k.r(), dx = (B[0] - A[0]) / Math.hypot(B[0] - A[0], B[1] - A[1]), dz = (B[1] - A[1]) / Math.hypot(B[0] - A[0], B[1] - A[1]);
     const c = col([0xeee8da, 0xd9cdb0, 0x9aa3a6, 0xb6764e, 0xe6e0d0][(f.seed + i) % 5]), sway = .08 * k.j(1);
     k.quad('plain', [u - dx * w / 2, y - h, v - dz * w / 2 + sway], [u + dx * w / 2, y - h, v + dz * w / 2 + sway], [u + dx * w / 2, y, v + dz * w / 2], [u - dx * w / 2, y, v - dz * w / 2], c.clone().multiplyScalar(.86), c);
    }
   }
  }
  if (kind === 3) {
   // A turf-capped stack of cut peat and kindling against the yard's end.
   const [u, v] = to(f, f.w / 2 - 1.2, zb - 1.3);
   if (clear(u, v)) {
    const y = Hg(u, v);
    for (let i = 0; i < 4; i++) k.box('plain', u, y + .17 + i * .3, v, 1.9 - i * .25, .3, 1.1 - i * .12, col(0x3c2f24, .9 + .2 * k.r()), {ry: f.a + k.j(.05)});
    k.box('plain', u, y + 1.33, v, 1.2, .1, .7, col(0x5b6a30), {ry: f.a});
   }
  }
 }
 add(k.build('Greyharrow yards'));
}

// Greyharrow's house idiom, distinct from Brookhollow's shake-roofed timber:
// fieldstone ground storeys, limewashed and close-studded upper floors, steep
// stone-slate roofs between coped stone gables, and taller frontages where the
// town is most built up (Gate Street and the square). Footprints never change.
// Four authored house types, assigned by lot (seed) rather than at random:
//  merchant   - Gate Street and square frontages: three storeys, a deep jetty,
//               steep slate roof; the tallest ridges in town.
//  towerhouse - the better families' stone houses: three plain storeys, a low
//               roof and a round stair turret with a conical cap at one corner.
//  range      - long low working ranges: one storey and a loft lit by dormers.
//  cottage    - the outer lanes: one low storey, shallow roof, small windows.
// Footprints never change (they are the host's nav blocks).
const TYPES = {merchant: [5, 7, 8, 9, 10, 11, 12], towerhouse: [6, 16, 21, 24], range: [15, 18, 20, 23, 26], cottage: [13, 17, 19, 22, 25, 27]};
const typeOf = seed => Object.keys(TYPES).find(t => TYPES[t].includes(seed));
function greyharrowIdiom(spec) {
 const {seed} = spec, out = {...spec};
 if (spec.style === 'store') return out;
 const type = typeOf(seed);
 out.type = type; out.roof = 'slate';
 out.roofTone = [0x8f8a82, 0x9a9286, 0x857f78, 0xa09888][seed % 4];
 const stone = [0xbab2a3, 0xb1aa9c, 0xc3b9a6, 0xaaa496][seed % 4];
 if (type === 'merchant') Object.assign(out, {style: seed % 2 ? 'stone' : 'render', floors: 3, jetty: .5, rise: spec.d * .92, stone});
 else if (type === 'towerhouse') Object.assign(out, {style: 'stone', floors: 3, jetty: 0, rise: spec.d * .46, stone, chimney: seed % 2 ? 1 : -1});
 else if (type === 'range') Object.assign(out, {style: seed % 3 ? 'stone' : 'render', floors: 1, jetty: 0, rise: spec.d * .66, stone, loft: true});
 else if (type === 'cottage') Object.assign(out, {style: seed % 2 ? 'render' : 'stone', floors: 1, jetty: 0, rise: spec.d * .5, stone, lit: .5});
 else Object.assign(out, {style: spec.style === 'render' && seed % 3 ? 'stone' : spec.style, floors: max(2, spec.floors), rise: spec.d * .8, stone});
 return out;
}
// Dormers on a range's front slope: cheeks, a dark glazed light and a small
// slate gable, sitting on the slope line.
function dormers(k, spec, b) {
 const {w, d} = spec, rise = b.ridge - b.eaves, n = w > 8 ? 3 : 2;
 for (let i = 0; i < n; i++) {
  const x = -w / 2 + w * (i + .5) / n, zc = d * .3, yb = b.eaves + rise * (1 - zc / (d / 2)) - .5, dep = d * .42, h = 1.25;
  const zf = zc + dep / 2, tone = col(0xe6dfcf);
  k.box('lime', x, yb + h / 2, zc, 1.3, h, dep, tone, {uv: 'unit'});
  k.box('oak', x, yb + .55 + .02, zf + .02, .8, .7, .06, col(0x3b2c20));
  k.box('glow', x, yb + .57, zf + .055, .64, .56, .02, col(0xffffff));
  const ry = yb + h, peak = ry + .55;
  for (const s2 of sides) k.quad('slate', [x + s2 * .82, ry - .05, zf + .18], [x + s2 * .82, ry - .05, zc - dep / 2], [x, peak, zc - dep / 2], [x, peak, zf + .18], col(spec.roofTone ?? 0x8f8a82, .9), col(spec.roofTone ?? 0x8f8a82));
  k.tri('lime', [x - .65, ry, zf + .01], [x + .65, ry, zf + .01], [x, peak - .08, zf + .01], tone, tone, tone);
 }
}
// A round stair turret at the front corner of a tower house, a storey above
// the eaves, with slit lights up its stair and a conical slate cap.
function stairTurret(k, spec, b) {
 const {w, d, seed} = spec, s2 = seed % 2 ? 1 : -1, x = s2 * (w / 2 - .15), z = d / 2 - .15, r = 1.05, top = b.eaves + 2.2;
 k.lathe('stone', x, 0, z, [[0, r + .08], [.35, r + .08], [.36, r], [top, r], [top + .001, 0]], 12, col(spec.stone ?? 0xb1aa9c));
 k.lathe('ashlar', x, top - .05, z, [[0, r + .14], [.22, r + .14], [.23, 0]], 12, col(0xb8b0a1));
 k.lathe('slate', x, top + .17, z, [[0, r + .3], [2.3, 0]], 12, col(spec.roofTone ?? 0x8f8a82, .92));
 k.span('iron', [x, top + 2.4, z], [x, top + 3, z], .03, .02, col(0x2e2b29), 4);
 for (let i = 0; i < 4; i++) {const t = .4 + i * .9, y = 1.2 + i * (top - 2) / 3.2; k.box('glow', x + cos(t) * (r + .01) * s2, y, z + sin(t) * (r + .01), .16, .62, .16, col(0xffffff), {ry: -t * s2})}
 return top + 2.6;
}
// Stone coping up each gable rake, kneelers at the eaves and a ball finial:
// the gables stand a hand's breadth proud of the slates.
function copedGables(k, spec, b) {
 const {w, d} = spec, j = b.jetty || 0, half = (d + j) / 2 + .3, top = b.eaves, rise = b.ridge - b.eaves, x0 = w / 2 + .32;
 const tone = col(0xb8b0a1), ang = Math.atan2(rise, half - .3);
 for (const s of sides) {
  const x = s * x0;
  for (const t of sides) {
   const z0 = j / 2 + t * half, len = Math.hypot(half, rise + .3 * rise / (half - .3));
   const zm = j / 2 + t * half / 2, ym = top + rise / 2 + .2;
   k.box('ashlar', x, ym, zm, .44, .22, len, tone, {rx: t * ang, uv: 'unit'});
   k.box('ashlar', x, top + .12, z0 - t * .12, .5, .42, .5, col(0xaea697), {uv: 'unit'});
  }
  k.lathe('ashlar', x, b.ridge + .24, j / 2, [[0, .16], [.12, .2], [.3, .17], [.42, 0]], 8, col(0xb5ad9e));
 }
}

// Small working clutter at doors so no house stands bare.
function dressHouse(k, spec, b) {
 const {w, d, seed, style} = spec, r = k.r;
 if (style === 'store' || spec.signs) return;
 const fz = d / 2 + (b.jetty || 0) * 0;
 const side = spec.door ?? 0;
 const pick = seed % 5;
 if (pick === 0) waterButt(k, w / 2 - .5, 0, fz + .45);
 if (pick === 1) {firewood(k, -w / 2 + 1.2, 0, fz + .5, 1.6, .8); }
 if (pick === 2) bench(k, side > 0 ? -w / 4 : w / 4, 0, fz + .45, 1.5);
 if (pick === 3) {barrel(k, w / 2 - .6, 0, fz + .45, .9); barrel(k, w / 2 - 1.2, 0, fz + .55, .85, 1.1)}
 if (pick === 4) {sack(k, -w / 2 + .7, 0, fz + .45); crate(k, -w / 2 + 1.4, 0, fz + .5, .6, .45, .45, .4)}
 if (seed % 3 === 0) lantern(k, side + .9, 2.1, fz);
 // Back yard: woodpile against the rear wall.
 k.push(0, 0, -d / 2, PI); firewood(k, k.j(w * .2), 0, .5, min(2.4, w * .35), .9); k.pop();
 void r;
}

function militia(k, w, d) {
 // Spear and pole rack, a bench under the windows, the lookout lantern.
 poleRack(k, w / 2 - 1.6, 0, d / 2 + .4, 0, 5, 3.2, {hooks: false});
 bench(k, 0, 0, d / 2 + .45, 2);
 lantern(k, -2.4, 2.25, d / 2);
 barrel(k, -w / 2 + .7, 0, d / 2 + .5, .95);
 crate(k, -w / 2 + 1.5, 0, d / 2 + .45, .7, .5, .5, .2);
}
// The tally house: a rack of notched tally sticks and a chalked slate by the door.
function tallyHouse(k, o) {
 const {w, d, plinth} = o, z = d / 2 + .06;
 k.box('oak', -1.2, 1.55, z + .03, 1.7, 1.1, .06, col(0x4a3828));
 k.box('slate', -1.2, 1.55, z + .065, 1.5, .9, .01, col(0x3c3f3e), {uv: 'unit'});
 for (let c = 0; c < 6; c++) for (let i = 0; i < 7; i++) {
  const x = -1.85 + c * .25, y = 1.88 - i * .11;
  for (let s = 0; s < 4; s++) k.box('plain', x + s * .03, y, z + .072, .008, .07, .004, col(0xe8e4da));
  k.box('plain', x + .045, y, z + .072, .14, .008, .004, col(0xe8e4da), {a: .5});
 }
 // Tally sticks hung on pegs.
 k.box('oak', -3, 2.15, z + .06, 1.3, .08, .08, col(0x4a3828));
 for (let i = 0; i < 9; i++) {
  const x = -3.55 + i * .14, L = .45 + .2 * sin(i * 2.3);
  k.box('oak', x, 2.1 - L / 2, z + .1, .035, L, .03, col(0xb59468, 1 + k.j(.1)));
  for (let n = 0; n < 6; n++) k.box('plain', x + .018, 2.06 - n * .065, z + .1, .01, .012, .032, col(0x3a2a1c));
 }
 bench(k, 1.2 - w / 2 + 6, 0, d / 2 + .45, 1.4);
 crate(k, -w / 2 + 1, 0, d / 2 + .5, .6, .45, .45, .3); crate(k, -w / 2 + 1.05, .45, d / 2 + .5, .55, .4, .4, -.1);
 void plinth;
}
// Coombe ice house: straw-packed doorway, ice poles racked, a sled.
function iceHouse(k, o) {
 const {w, d} = o, z = d / 2;
 poleRack(k, -w / 2 + 1.6, 0, z + .5, 0, 6, 4.4);
 for (let i = 0; i < 4; i++) k.box('straw', 1.6 + k.j(.4), .18 + i * .3, z + .7 + k.j(.2), 1.0, .32, .6, col(0xc9b07a, 1 + k.j(.12)), {ry: k.j(.3), uv: 'unit'});
 k.box('straw', 1.6, .05, z + 1.2, 2.2, .1, 1.4, col(0xb59b66), {uv: 'unit'});
 // Sled with runners for hauling ice up from the jetty.
 k.push(w / 2 - 1.3, 0, z + 1.1, .2);
 for (const s of sides) k.box('oak', s * .4, .08, 0, .07, .12, 1.8, col(0x6b5038));
 for (let i = 0; i < 5; i++) k.box('oak', 0, .18, -.8 + i * .4, .95, .05, .22, col(0x8a6c4e));
 k.pop();
}

function gatehouse(k, seed, lights, env, base) {
 const PW = 3.2, PD = 5.2, gap = 8, H1 = 6.4, H2 = 9.1, W = gap + PW * 2;
 const stoneK = 0xbcb4a5;
 // Piers: four stone faces each, quoined, arrow slits on the outer faces.
 for (const s of sides) {
  const cx = s * (gap / 2 + PW / 2);
  k.push(cx, 0, 0);
  const faces = [[0, PD / 2, 0, PW], [0, -PD / 2, PI, PW], [PW / 2, 0, PI / 2, PD], [-PW / 2, 0, -PI / 2, PD]];
  faces.forEach(([x, z, ry, len], i) => {
   k.push(x, 0, z, ry);
   const outer = (s < 0 && i === 3) || (s > 0 && i === 2);
   const ops = outer || i < 2 ? [{x: 0, w: .22, y0: 3.4, y1: 4.5, depth: .5, fill: (kk, o) => kk.quad('plain', [o.x - .11, o.y0, -.45], [o.x + .11, o.y0, -.45], [o.x + .11, o.y1, -.45], [o.x - .11, o.y1, -.45], col(0x141210), col(0x141210))}] : [];
   wall(k, len, {mat: 'stone', k: stoneK, y0: 0, y1: H1, ou: i * 3 + s * 7, openings: ops});
   quoins(k, -len / 2, 0, H1, 1); quoins(k, len / 2, 0, H1, -1);
   k.box('ashlar', 0, .35, .08, len + .2, .7, .16, col(0xaaa292), {uv: 'unit'});
   k.pop();
  });
  k.pop();
 }
 // The arch over the passage, both faces, with a soffit.
 const spring = 3.6, rise = 2.1;
 for (const fz of [PD / 2, -PD / 2]) {
  k.push(0, 0, fz, fz > 0 ? 0 : PI);
  wall(k, gap, {mat: 'stone', k: stoneK, y0: 0, y1: H1, ou: 11, openings: [{x: 0, w: gap, y0: 0, y1: spring + rise, arch: rise / (gap / 2), depth: PD}]});
  k.pop();
 }
 // Passage walls inside (plain fieldstone) and a cobbled threshold.
 for (const s of sides) {k.push(s * gap / 2, 0, 0, -s * PI / 2); k.plane('stone', -PD / 2, 0, PD / 2, spring + .2, 0, col(0x8c8476), col(0xa69e8f), 2.4); k.pop()}
 // Gate leaves standing open against the passage walls.
 for (const s of sides) {
  k.push(s * (gap / 2 - .18), 0, -PD / 2 + .3, -s * PI / 2);
  const gw = 3.6, gh = spring + .6;
  for (let i = 0; i < 12; i++) k.box('oak', .15 + (i + .5) * gw / 12, gh / 2 + .02, 0, gw / 12 - .01, gh - (i > 8 ? (i - 8) * .25 : 0), .09, col(0x5b4330, 1 + k.j(.12)));
  for (const y of [.6, gh * .5, gh - .7]) {k.box('oak', .15 + gw / 2, y, .07, gw, .16, .06, col(0x3f2f22)); k.box('iron', .15 + gw * .35, y, .105, gw * .66, .07, .02, col(C.iron))}
  k.beam('oak', .3, .7, .15 + gw - .2, gh - .8, .08, .14, .06, col(0x3f2f22));
  k.pop();
 }
 // Upper chamber: jettied timber frame spanning both piers, hipped slate roof.
 const cz = PD / 2 + .35;
 for (const fz of sides) {
  k.push(0, 0, fz * cz, fz > 0 ? 0 : PI);
  const ops = [-4.6, -1.5, 1.5, 4.6].map(x => ({x, w: .9, y0: H1 + .7, y1: H1 + 1.75, depth: .14, fill: (kk, o) => windowFill(kk, o, {lit: kk.r() < .6, stone: false, leaded: true})}));
  wall(k, W + .3, {mat: 'lime', k: 0xf2eee5, y0: H1, y1: H2, ou: 3, s: 3, grime: 1, openings: ops});
  frame(k, W + .3, H1, H2, {studs: .6, rail: true, braces: true, skip: ops.map(o => [o.x - .5, o.x + .5])});
  for (let i = 0; i <= 18; i++) k.box('oak', -W / 2 + i * W / 18, H1 - .05, -.15, .14, .16, .55, col(C.darkOak));
  k.pop();
 }
 for (const s of sides) {k.push(s * (W / 2 + .15), 0, 0, s * PI / 2); wall(k, PD + .7, {mat: 'lime', k: 0xf2eee5, y0: H1, y1: H2, s: 3, grime: 1}); frame(k, PD + .7, H1, H2, {studs: .6}); k.pop()}
 k.box('oak', 0, H1 - .12, 0, W + .5, .2, PD + .9, col(C.darkOak), {faces: 0b100000});
 roof(k, 'slate', W + .3, PD + .7, H2, 3.4, {over: .5});
 pennant(k, -W / 2 + .4, H2 + .6, 0, 3.2, 2.4, .8);
 chimney(k, W / 2 - .9, -.6, H2 + 4.1, {w: .8, d: .6});
 // Lanterns on the pier faces at the bridge end and in the passage.
 for (const s of sides) lantern(k, s * (gap / 2 + .3), 3.2, PD / 2 + .02);
 for (const s of sides) {
  const [x, z] = env.W(-50 + s * 4.6, 43.5 + 3.1);
  lights.push({position: new T.Vector3(x, base + 3, z), color: 0xffa04c, intensity: 2.2, distance: 9, night: true, flicker: () => .9 + .1 * sin(performance.now() * .009 + s)});
 }
 // Stone mounting block and a militia bench inside the town face.
 k.box('ashlar', -gap / 2 - PW - .6, .3, -PD / 2 - .6, .9, .6, .9, col(0xb6ae9f), {uv: 'unit'});
 bench(k, gap / 2 + PW / 2, 0, -PD / 2 - .5, 2, PI);
 barrel(k, gap / 2 + PW + .1, 0, -PD / 2 - .7, .9);
 return H2 + 3.4;
}

function tower(k, seed, env, base) {
 const S = 5.4, H = 15.4, B0 = H, B1 = H + 3.3, stoneK = 0xb9b1a2;
 // Stone shaft with a slight batter at the foot; doorway on the square (north, -Z).
 for (let f = 0; f < 4; f++) {
  k.push(...[[0, 0, S / 2, 0], [S / 2, 0, 0, PI / 2], [0, 0, -S / 2, PI], [-S / 2, 0, 0, -PI / 2]][f]);
  const ops = [];
  if (f === 3) ops.push({x: 0, w: 1.6, y0: .05, y1: 3.1, arch: 1, depth: .7});
  for (let lv = 1; lv < 5; lv++) ops.push({x: f % 2 ? .6 : -.5, w: .26, y0: lv * 3.2 + .4, y1: lv * 3.2 + 1.5, depth: .6, fill: (kk, o) => kk.quad('plain', [o.x - .13, o.y0, -.55], [o.x + .13, o.y0, -.55], [o.x + .13, o.y1, -.55], [o.x - .13, o.y1, -.55], col(0x121010), col(0x121010))});
  if (f === 1) ops.push({x: -1.2, w: .95, y0: 6.6, y1: 8.6, depth: .55, fill: (kk, o) => doorFill(kk, o, {paint: 0x4f4a3e, step: false, stone: true})});
  if (f === 0) ops.push({x: .6, w: .9, y0: 6.6, y1: 8.6, depth: .55, fill: (kk, o) => doorFill(kk, o, {paint: 0x4f4a3e, step: false, stone: true, open: 1.3})});
  wall(k, S, {mat: 'stone', k: stoneK, y0: 0, y1: H, ou: f * 3.1, openings: ops});
  quoins(k, -S / 2, 0, H, 1); quoins(k, S / 2, 0, H, -1);
  k.box('stone', 0, .45, .18, S + .5, .9, .36, col(0xa39b8c), {uv: 2.4});
  k.box('ashlar', 0, .92, .2, S + .54, .1, .42, col(0xb8b0a0), {uv: 'unit'});
  for (const y of [3.2, 6.4, 9.6, 12.8]) k.box('ashlar', 0, y, .05, S + .1, .14, .14, col(0xbdb5a5), {uv: 'unit'});
  k.box('ashlar', 0, H - .1, .14, S + .3, .22, .3, col(0xc2baa9), {uv: 'unit'});
  k.pop();
 }
 // Inside the doorway: dark floor, ceiling with a rope hole, the three-colour rope.
 k.quad('plain', [-S / 2 + .5, .02, -S / 2 + .5], [S / 2 - .5, .02, -S / 2 + .5], [S / 2 - .5, .02, S / 2 - .5], [-S / 2 + .5, .02, S / 2 - .5], col(0x2a2520), col(0x2a2520));
 k.quad('plain', [-S / 2 + .5, 3.2, S / 2 - .5], [S / 2 - .5, 3.2, S / 2 - .5], [S / 2 - .5, 3.2, -S / 2 + .5], [-S / 2 + .5, 3.2, -S / 2 + .5], col(0x1d1916), col(0x1d1916));
 for (const [x, z, ry] of [[0, S / 2 - .5, PI], [S / 2 - .5, 0, -PI / 2], [0, -S / 2 + .5, 0]]) {k.push(x, 0, z, ry); k.plane('stone', -S / 2 + .5, 0, S / 2 - .5, 3.2, 0, col(0x3c3630), col(0x4c453d), 2.4); k.pop()}
 k.lathe('plain', 0, 3.19, .2, [[0, .22], [.001, 0]], 10, col(0x050404));
 const dyes = [0xb04a33, 0x2f5e74, 0xd8b04c];
 for (let i = 0; i < 26; i++) {
  const y0 = 3.2 - i * .1, y1 = y0 - .1, a0 = i * .9;
  for (let s = 0; s < 3; s++) {const a = a0 + s * 2.09; k.span('plain', [.025 * cos(a), y0, .2 + .025 * sin(a)], [.025 * cos(a + .9), y1, .2 + .025 * sin(a + .9)], .019, .019, col(dyes[s]), 4, false)}
 }
 k.lathe('plain', 0, .62, .2, [[0, .03], [.12, .06], [.18, .02]], 6, col(0xd8b04c));
 // Outside stone stair up the east face to the militia gallery door.
 k.push(S / 2, 0, 0, PI / 2);
 stair(k, S / 2 + 2.4, 0, -6.3, 6.5, 1.05);
 k.box('ashlar', -1.75, 6.48, .55, 1.5, .14, 1.1, col(0xb7af9f), {uv: 'unit'});
 k.box('stone', -1.75, 3.2, .55, 1.5, 6.4, 1.05, col(0xa8a091), {uv: 2.4});
 k.pop();
 // Lookout gallery: timber balcony round the south (water) and west faces.
 const gy = 6.55;
 for (const [x, z, ry, len] of [[0, S / 2, 0, S + 2], [-S / 2, 0, -PI / 2, S + 2]]) {
  k.push(x, 0, z, ry);
  k.box('oak', 0, gy, .55, len, .1, 1.1, col(0x7a5c42), {uv: 'grain'});
  for (let i = 0; i <= 6; i++) {const bx = -len / 2 + i * len / 6; k.beam('oak', bx, gy - 1.2, bx, gy - .05, .1, .12, .12, col(C.darkOak), {rx: -.7}); k.box('oak', bx, gy + .5, 1.05, .09, 1, .09, col(C.darkOak))}
  k.box('oak', 0, gy + 1.02, 1.05, len, .1, .12, col(0x6b4f39));
  k.box('oak', 0, gy + .55, 1.05, len, .06, .06, col(0x6b4f39));
  k.pop();
 }
 lantern(k, .6 + 1.1, 7.9, -S / 2 - .02);
 // Belfry: a timber louvred stage above the stone, louvres on all four sides.
 const bs = S + .3;
 k.box('oak', 0, B0 + .1, 0, bs + .4, .2, bs + .4, col(C.darkOak));
 for (let f = 0; f < 4; f++) {
  k.push(...[[0, 0, bs / 2, 0], [bs / 2, 0, 0, PI / 2], [0, 0, -bs / 2, PI], [-bs / 2, 0, 0, -PI / 2]][f]);
  for (const x of [-bs / 2 + .12, -bs / 6, bs / 6, bs / 2 - .12]) k.box('oak', x, (B0 + B1) / 2, 0, .22, B1 - B0, .22, col(C.darkOak, 1 + k.j(.08)));
  k.box('oak', 0, B1 - .1, 0, bs + .2, .22, .24, col(C.darkOak));
  for (let bay = 0; bay < 3; bay++) {
   const cx = -bs / 3 + bay * bs / 3;
   for (let i = 0; i < 9; i++) k.box('oak', cx, B0 + .45 + i * .3, -.02, bs / 3 - .22, .05, .34, col(0x6e5844, 1 + k.j(.1)), {rx: -.62});
   k.quad('plain', [cx - bs / 6 + .1, B0 + .3, -.3], [cx + bs / 6 - .1, B0 + .3, -.3], [cx + bs / 6 - .1, B1 - .3, -.3], [cx - bs / 6 + .1, B1 - .3, -.3], col(0x0f0d0c), col(0x0f0d0c));
  }
  k.pop();
 }
 // Pyramid roof of stone slate, with a weathered finial.
 const rh = 3.6, half = bs / 2 + .55;
 for (let f = 0; f < 4; f++) {
  k.push(0, 0, 0, f * PI / 2);
  const rows = 13;
  for (let i = 0; i < rows; i++) {
   const q0 = i / rows, q1 = (i + 1.25) / rows, w0 = half * (1 - q0), w1 = half * (1 - min(1, q1));
   const n = max(2, Math.round(w0 * 2 / .32));
   for (let j = 0; j < n; j++) {
    const x0 = -w0 + j * 2 * w0 / n + (i % 2) * .08, x1 = x0 + 2 * w0 / n - .015, t = (x => x / w0);
    const c = col(C.slate, 1 + k.j(.16)), c2 = c.clone().multiplyScalar(.72);
    k.quad('slate', [x0, B1 + q0 * rh + .03, w0], [min(x1, w0), B1 + q0 * rh + .03, w0], [min(x1, w0) * w1 / w0, B1 + min(1, q1) * rh, w1], [x0 * w1 / w0, B1 + min(1, q1) * rh, w1], c2, c);
    void t;
   }
  }
  k.quad('plain', [-half, B1 - .01, half], [half, B1 - .01, half], [0, B1 + rh - .02, 0], [0, B1 + rh - .02, 0], col(0x2a2420), col(0x2a2420));
  k.span('ashlar', [half, B1 + .05, half], [0, B1 + rh, 0], .08, .06, col(0xa49c8e), 5, false);
  k.pop();
 }
 k.span('iron', [0, B1 + rh - .1, 0], [0, B1 + rh + 1.3, 0], .035, .02, col(C.iron), 5);
 k.box('iron', .18, B1 + rh + 1.05, 0, .5, .03, .03, col(C.iron));
 // The watch's pennant off the gallery corner, streaming downwind.
 pennant(k, -S / 2 - .9, gy + 1.1, S / 2 + .9, 3.4, 2.2, .8);
 const [lx, lz] = env.W(1.7, 45 - S / 2 - .5);
 env.lights.push({position: new T.Vector3(lx, base + 7.6, lz), color: 0xffa04c, intensity: 1.6, distance: 8, night: true, flicker: () => .92 + .08 * sin(performance.now() * .007)});
 return B1 + rh;
}

// A pole with a long tapered streamer. Muted dyed wool, no device: the
// watch's colours are not canon, only that the watch flies them.
function pennant(k, x, y, z, pole, len, ry) {
 k.span('oak', [x, y, z], [x, y + pole, z], .05, .04, col(0x4a3a2c), 6);
 k.lathe('oak', x, y + pole, z, [[0, .07], [.08, .06], [.12, 0]], 6, col(0x4a3a2c));
 const n = 7, top = y + pole - .12;
 for (let i = 0; i < n; i++) {
  const t0 = i / n, t1 = (i + 1) / n, h0 = .62 * (1 - t0 * .82), h1 = .62 * (1 - t1 * .82);
  const p = t => [x + cos(ry) * len * t, top - .35 * t * t + .12 * sin(t * 7), z - sin(ry) * len * t];
  const a = p(t0), b = p(t1), c0 = i % 2 ? 0x8e3a2c : 0x9a4232;
  k.quad('plain', [a[0], a[1] - h0, a[2] + .06 * sin(i)], [b[0], b[1] - h1, b[2] + .06 * sin(i + 1)], [b[0], b[1], b[2]], [a[0], a[1], a[2]], col(c0, .8), col(c0));
  k.quad('plain', [a[0], a[1] - h0 * .52, a[2] + .07 * sin(i)], [b[0], b[1] - h1 * .52, b[2] + .07 * sin(i + 1)], [b[0], b[1] - h1 * .38, b[2] + .065], [a[0], a[1] - h0 * .38, a[2] + .065], col(0xd8cfb8), col(0xe4dcc6));
 }
}
// Unroofed timber watch platform behind the palisade: four posts, a deck at
// fighting height, a rail and a ladder.
function watchStage(k, x, y, z, a, h = 3.1) {
 k.push(x, y, z, a);
 for (const sx of sides) for (const sz of sides) k.span('oak', [sx * 1.15, -.4, sz * 1.15], [sx * 1.15, h + 1.1, sz * 1.15], .12, .11, col(0x5a4636, 1 + k.j(.1)), 6);
 for (const sz of sides) k.box('oak', 0, h - .16, sz * 1.15, 2.6, .2, .18, col(0x4a382b));
 for (let i = 0; i < 9; i++) k.box('oak', -1.2 + i * .3, h, 0, .28, .07, 2.6, col(0x8a6c4e, 1 + k.j(.12)));
 for (const sz of [-1, 1]) {k.box('oak', 0, h + 1.02, sz * 1.15, 2.4, .1, .1, col(0x5b4535)); k.box('oak', 0, h + .55, sz * 1.15, 2.4, .07, .07, col(0x5b4535))}
 k.box('oak', -1.15, h + 1.02, 0, .1, .1, 2.4, col(0x5b4535));
 for (const sx of sides) k.span('oak', [sx * 1.15, .2, -1.15], [-sx * 1.15, h - .2, -1.15], .05, .05, col(0x4a382b), 5);
 ladder(k, 1.5, 0, .4, h + .8, PI / 2, .22);
 k.pop();
}

function palisade(env) {
 const {add, Hg} = env, k = mesher(919);
 const {v} = PALISADE, g = NORTH_GATE, pg = POSTERN;
 // The full circuit (plan.js CIRCUIT): stakes every 0.32 m, rails and raking
 // shores on the town side, gaps at the north gate and the bank postern.
 const gap = (u, w) => (abs(w - v) < .2 && abs(u - g.u) < g.gap) || hypot(u - pg.u, w - pg.v) < pg.gap;
 const runs = [];
 for (const run of CIRCUIT) for (let i = 1; i < run.pts.length; i++) runs.push([run.pts[i - 1], run.pts[i]]);
 for (const [[a, b], [c, d]] of runs) {
  const L = hypot(c - a, d - b), n = floor(L / .32);
  // Unit normal pointing into the town.
  let nx = -(d - b) / L, nz = (c - a) / L;
  if (nx * (0 - a) + nz * (10 - b) < 0) {nx = -nx; nz = -nz}
  for (let i = 0; i <= n; i++) {
   const t = i / n, u = a + (c - a) * t, w = b + (d - b) * t;
   if (gap(u, w)) continue;
   const y = Hg(u, w), h = 3.1 + .35 * sin(i * 3.7) + k.j(.15), lean = k.j(.03), r = .15 + k.j(.03);
   k.span('oak', [u, y - .6, w], [u + lean, y + h, w + lean], r, r * .95, col(0x6b5440, 1 + k.j(.12)), 6, false);
   k.span('oak', [u + lean, y + h, w + lean], [u + lean, y + h + .45, w + lean], r * .95, .02, col(0x5a4636), 6, false);
  }
  for (let i = 0; i < floor(L / 2.6); i++) {
   const t0 = i * 2.6 / L, t1 = min(1, (i + 1) * 2.6 / L), p = [a + (c - a) * t0, b + (d - b) * t0], q = [a + (c - a) * t1, b + (d - b) * t1], m = [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2];
   if (gap(...m) || gap(...p) || gap(...q)) continue;
   const y = Hg(...m);
   for (const h of [1, 2.3]) k.box('oak', m[0] + nx * .25, y + h, m[1] + nz * .25, 2.65, .14, .12, col(0x5b4535), {ry: -atan2(q[1] - p[1], q[0] - p[0])});
   k.span('oak', [m[0] + nx * 2, Hg(m[0] + nx * 2, m[1] + nz * 2) - .1, m[1] + nz * 2], [m[0] + nx * .3, y + 2.1, m[1] + nz * .3], .07, .06, col(0x5b4535), 5);
  }
 }
 // Bank postern: two posts, a lintel and a single leaf standing open inwards.
 {
  const [a, b] = CIRCUIT[3].pts[1], [c, d] = CIRCUIT[3].pts[2], dx = (c - a) / hypot(c - a, d - b), dz = (d - b) / hypot(c - a, d - b), y = Hg(pg.u, pg.v);
  for (const s2 of sides) {const x = pg.u + dx * pg.gap * s2, z = pg.v + dz * pg.gap * s2; k.span('oak', [x, y - .5, z], [x, y + 3.9, z], .22, .2, col(0x5a4636), 7)}
  k.box('oak', pg.u, y + 3.7, pg.v, pg.gap * 2 + .6, .26, .3, col(0x4a382b), {ry: -atan2(dz, dx)});
  k.push(pg.u - dx * pg.gap, y, pg.v - dz * pg.gap, -atan2(dz, dx) + 1.9);
  for (let i = 0; i < 6; i++) k.box('oak', .2 + i * .42, 1.3, 0, .4, 2.5, .09, col(0x6b5440, 1 + k.j(.1)));
  for (const h of [.5, 2.1]) k.box('oak', 1.3, h, .1, 2.6, .14, .07, col(0x4a382b));
  k.pop();
 }
 // North gate posts, lintel and the two leaves opened outwards.
 const y0 = Hg(g.u, v);
 for (const s of sides) {
  k.span('oak', [s * g.gap, y0 - .5, v], [s * g.gap, y0 + 4.2, v], .24, .22, col(0x5a4636), 7);
  k.push(s * g.gap, y0, v, s * -1.15);
  for (let i = 0; i < 8; i++) k.box('oak', -s * (.25 + i * .44), 1.4, -.1, .4, 2.6, .1, col(0x6b5440, 1 + k.j(.1)));
  for (const h of [.6, 2.2]) k.box('oak', -s * 1.8, h, -.18, 3.5, .14, .08, col(0x4a382b));
  k.pop();
 }
 k.box('oak', 0, y0 + 4, v, g.gap * 2 + .8, .3, .32, col(0x4a382b));
 // Watch stages at the corners and flanking the north gate; pennants on the corners.
 for (const [u, w, a, flag] of [[-61.6, -42.6, 0, 1], [54.6, -42.6, PI / 2, 1], [-7.2, -43.2, 0, 0], [7.2, -43.2, PI, 0]]) {
  const y = Hg(u, w); watchStage(k, u, y, w, a);
  if (flag) pennant(k, u + 1.15 * (a ? -1 : 1), y + 4.2, w - 1.15, 3, 2.2, .8);
 }
 const o = k.build('Greyharrow palisade'); add(o);
}
