// Props kit: working-river and market furniture for any location. Every
// function writes into a Mesher at local (x, y, z) with a Y rotation a; sizes in
// metres. Colours are vertex tints over the shared finishes.
import {col} from './mesher.js';
import {C} from './masonry.js';

const {sin, cos, PI, abs, max, min, hypot, floor} = Math, tau = PI * 2, sides = [-1, 1];
const at = (k, x, y, z, a, fn) => {k.push(x, y, z, a); fn(); k.pop()};

export function barrel(k, x, y, z, s = 1, a = 0, tone = 0x7a5a3e) {
 at(k, x, y, z, a, () => {
  const prof = []; for (let i = 0; i <= 6; i++) {const t = i / 6; prof.push([t * .86 * s, (.25 + .05 * sin(t * PI)) * s])}
  prof.push([.86 * s, .2 * s], [.84 * s, 0]);
  k.lathe('oak', 0, 0, 0, prof, 12, col(tone), .1);
  for (const h of [.1, .32, .54, .76]) k.lathe('iron', 0, h * s, 0, [[0, (.26 + .045 * sin(h / .86 * PI)) * s], [.045 * s, (.262 + .045 * sin(h / .86 * PI)) * s]], 12, col(C.iron));
 });
}
export function crate(k, x, y, z, w = .6, h = .45, d = .45, a = 0, tone = 0x9a7a55) {
 at(k, x, y, z, a, () => {
  k.box('oak', 0, h / 2, 0, w, h, d, k.tone(tone, .12));
  for (const s of sides) {k.box('oak', 0, h / 2, s * (d / 2 + .01), w + .02, .07, .02, k.tone(tone, .1).multiplyScalar(.85)); k.box('oak', s * (w / 2 - .04), h / 2, d / 2 + .012, .06, h, .02, k.tone(tone, .1).multiplyScalar(.8))}
 });
}
export function sack(k, x, y, z, s = 1, a = 0, tone = 0xb8a27a) {
 at(k, x, y, z, a, () => {
  k.lathe('straw', 0, 0, 0, [[0, .2 * s], [.08 * s, .27 * s], [.3 * s, .26 * s], [.46 * s, .17 * s], [.54 * s, .07 * s], [.62 * s, .05 * s], [.64 * s, 0]], 9, col(tone), .08);
 });
}
// Woven basket; contents(k) may fill it.
export function basket(k, x, y, z, r = .32, h = .32, a = 0, fill = null) {
 at(k, x, y, z, a, () => {
  k.lathe('straw', 0, 0, 0, [[0, r * .8], [h * .5, r * .95], [h, r], [h, r * .92], [h * .1, r * .72], [h * .05, 0]], 14, col(0x9c7c4c), .14);
  k.lathe('straw', 0, h, 0, [[0, r], [.04, r + .02], [.06, r]], 14, col(0x7a5e38));
  fill?.(k, r, h);
 });
}
// Folded bunting heaped in a basket: triangles of three dyes.
export const dyes = [0xb4533b, 0xd6b25a, 0x4f6f78, 0xe8dcc0, 0x6e7a45];
export function buntingHeap(k, r, h, n = 26) {
 for (let i = 0; i < n; i++) {
  const t = k.r() * tau, d = k.r() * r * .8, x = cos(t) * d, z = sin(t) * d, y = h * .7 + k.r() * .16, c = col(dyes[i % dyes.length], .9 + k.r() * .2), aa = k.r() * tau, s = .16;
  k.tri('plain', [x, y, z], [x + cos(aa) * s, y + .03, z + sin(aa) * s], [x + cos(aa + 1) * s * .8, y + .06, z + sin(aa + 1) * s * .8], c);
 }
 k.rope('plain', [-r * .5, h + .08, 0], [r * 1.4, .02 - h * .2, r * .4], .05, .008, col(0xd8c9a2), 5, 3);
}
// Strung bunting between two local points.
export function bunting(k, a, b, sag = .4, n = 14) {
 k.rope('plain', a, b, sag, .008, col(0xd8c9a2), 10, 3);
 for (let i = 0; i < n; i++) {
  const t = (i + .5) / n, p = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t];
  const dx = (b[0] - a[0]) / n * .42, dz = (b[2] - a[2]) / n * .42, c = col(dyes[i % 3], .95 + k.r() * .1);
  k.tri('plain', [p[0] - dx, p[1], p[2] - dz], [p[0] + dx, p[1], p[2] + dz], [p[0] + k.j(.03), p[1] - .26, p[2] + k.j(.03)], c);
 }
}
// Trestle table: two A-frame legs and a board, or stacked flat (stacked = true).
export function trestle(k, x, y, z, a = 0, {len = 2.2, stacked = false} = {}) {
 at(k, x, y, z, a, () => {
  const t = k.tone(0x9b7b56, .1);
  if (stacked) {
   for (let i = 0; i < 3; i++) k.box('oak', k.j(.06), .05 + i * .07, k.j(.06), len, .045, .62, k.tone(0x9b7b56, .12), {ry: k.j(.05)});
   for (let i = 0; i < 4; i++) {k.push(k.j(.4), .25 + i * .09, .55, PI / 2 + k.j(.1)); for (const s of sides) k.beam('oak', s * .32, 0, s * .12, .8, 0, .06, .05, t, {rx: 1.5}); k.pop()}
   return;
  }
  k.box('oak', 0, .76, 0, len, .05, .7, t);
  for (const s of sides) {k.push(s * (len / 2 - .25), 0, 0, PI / 2); for (const q of sides) k.beam('oak', q * .3, 0, q * .05, .74, 0, .06, .05, t); k.box('oak', 0, .4, 0, .5, .05, .04, t); k.pop()}
 });
}
export function bucket(k, x, y, z, a = 0, {brush = false, wash = false} = {}) {
 at(k, x, y, z, a, () => {
  k.lathe('oak', 0, 0, 0, [[0, .14], [.3, .17], [.3, .155], [.02, .125], [.02, 0]], 10, col(0x7b5d40));
  for (const h of [.06, .24]) k.lathe('iron', 0, h, 0, [[0, .15 + h * .1], [.03, .152 + h * .1]], 10, col(C.iron));
  if (wash) k.lathe('lime', 0, .26, 0, [[0, .155], [.001, 0]], 10, col(0xf5f2ea));
  if (brush) {k.span('oak', [.02, .1, 0], [.12, .75, .04], .018, .018, col(0x8a6a48), 5); k.box('straw', .03, .18, 0, .14, .1, .06, col(0xe6e1d4))}
 });
}
export function ladder(k, x, y, z, len, a = 0, tilt = .25) {
 at(k, x, y, z, a, () => {
  k.push(0, 0, 0, 0, -tilt);
  for (const s of sides) k.box('oak', s * .2, len / 2, 0, .06, len, .06, k.tone(0x8e6c48, .1));
  for (let h = .3; h < len - .1; h += .32) k.box('oak', 0, h, 0, .42, .04, .04, k.tone(0x8e6c48, .1));
  k.pop();
 });
}
// Long poles leaning in a rack (ice poles, boom pins, boat hooks).
export function poleRack(k, x, y, z, a = 0, n = 6, len = 4.2, {hooks = true} = {}) {
 at(k, x, y, z, a, () => {
  for (const s of sides) k.box('oak', s * .9, .6, 0, .12, 1.2, .12, k.tone(0x5d4634, .1));
  k.box('oak', 0, 1.15, 0, 2, .1, .12, k.tone(0x5d4634, .1));
  for (let i = 0; i < n; i++) {
   const px = -.75 + i * 1.5 / max(1, n - 1), lean = .32 + k.j(.05);
   k.span('oak', [px, 0, .35], [px + k.j(.08), len * cos(lean), .35 - len * sin(lean)], .028, .022, col(0x9b7c56), 5);
   if (hooks) k.span('iron', [px, len * cos(lean) - .02, .35 - len * sin(lean)], [px, len * cos(lean) + .18, .35 - len * sin(lean) - .08], .015, .01, col(C.iron), 4);
  }
 });
}
// Clinker rowing boat. ry turns the bow; drawn up (dry) or afloat at y.
export function boat(k, x, y, z, a = 0, {len = 4.2, beam = 1.3, tone = 0x6c5440, oars = true, cargo = null} = {}) {
 at(k, x, y, z, a, () => {
  const half = len / 2, strakes = 4, n = 10;
  const hull = (t, s) => {const q = t / n * 2 - 1, w = beam / 2 * (1 - q * q) ** .7; return w * s};
  for (let st = 0; st < strakes; st++) {
   const h0 = .08 + st * .13, h1 = h0 + .14, f0 = .55 + st * .15, f1 = f0 + .15;
   for (let i = 0; i < n; i++) for (const s of sides) {
    const q0 = i / n * 2 - 1, q1 = (i + 1) / n * 2 - 1, c = col(st === strakes - 1 ? 0x3e3029 : tone, 1 + k.j(.08));
    const P = (q, f, h) => [hull((q + 1) / 2 * n, s) * min(1, f), h + .1 * q * q, q * half];
    k.quad('oak', P(q0, f0, h0), P(q1, f0, h0), P(q1, f1, h1), P(q0, f1, h1), c, c.clone().multiplyScalar(1.08));
   }
  }
  k.span('oak', [0, .02, -half], [0, .02, half], .06, .06, col(0x3e3029), 5);
  k.span('oak', [0, .02, half - .02], [0, .75, half + .12], .05, .04, col(0x3e3029), 5);
  for (const zz of [-.6, .5]) k.box('oak', 0, .45, zz * half, beam * .8 * (1 - zz * zz * .5), .05, .22, col(0x8a6c4e));
  k.quad('plain', [-beam * .35, .12, -half * .8], [beam * .35, .12, -half * .8], [beam * .35, .12, half * .8], [-beam * .35, .12, half * .8], col(0x2c241e), col(0x2c241e));
  if (oars) for (const s of sides) k.span('oak', [s * beam * .3, .5, -half * .5], [s * beam * .25, .52, half * .7], .025, .025, col(0x9b7c56), 4);
  cargo?.(k);
 });
}
export function stake(k, x, y, z, h = 1.1, a = 0, lean = 0, tone = 0x8a6a48) {
 at(k, x, y, z, a, () => {k.push(0, 0, 0, 0, lean); k.span('oak', [0, -.25, 0], [0, h, 0], .045, .035, col(tone), 6); k.lathe('oak', 0, h, 0, [[0, .036], [.05, 0]], 6, col(tone, .9)); k.pop()});
}
// Knotted measuring cord: hangs from a stake with a knot every span.
export function cord(k, a, b, sag, knots = 5, tone = 0xd9c79a) {
 k.rope('plain', a, b, sag, .009, col(tone), 10, 3);
 for (let i = 1; i <= knots; i++) {
  const t = i / (knots + 1), p = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t];
  k.lathe('plain', p[0], p[1] - .02, p[2], [[0, .016], [.02, .024], [.04, 0]], 5, col(tone, .85));
 }
}
// Chalk cross on a vertical face at local z (face +Z).
export function chalkCross(k, x, y, z, s = .16) {
 for (const t of [.78, -.78]) k.box('plain', x, y, z, s * 1.4, .022, .006, col(0xf2efe6), {a: t});
}
export function firewood(k, x, y, z, w = 1.6, h = .9, a = 0) {
 at(k, x, y, z, a, () => {
  const rows = Math.round(h / .14);
  for (let r = 0; r < rows; r++) for (let i = 0; i < Math.round(w / .14); i++) {
   const px = -w / 2 + (i + .5) * w / Math.round(w / .14) + (r % 2) * .03, py = .07 + r * .13;
   k.span('oak', [px, py, -.3], [px + k.j(.02), py + k.j(.02), .3], .065, .065, col(0x8d6a48, 1 + k.j(.15)), 5, false);
   k.box('plain', px, py, .301, .1, .1, .001, col(0xc9a57a, 1 + k.j(.1)), {a: k.r()});
  }
  k.box('slate', 0, h + .08, 0, w + .3, .04, .8, col(0x7f776c), {uv: 'unit'});
 });
}
export function bench(k, x, y, z, len = 1.6, a = 0) {
 at(k, x, y, z, a, () => {
  k.box('oak', 0, .44, 0, len, .07, .32, k.tone(0x8a6a4a, .1));
  for (const s of sides) {k.box('oak', s * (len / 2 - .15), .21, 0, .08, .42, .26, k.tone(0x6b5038, .1))}
 });
}
export function waterButt(k, x, y, z, a = 0) {
 at(k, x, y, z, a, () => {
  k.lathe('oak', 0, 0, 0, [[0, .34], [.9, .38], [.9, .35], [.05, .3], [.05, 0]], 12, col(0x6a5039), .1);
  for (const h of [.15, .5, .82]) k.lathe('iron', 0, h, 0, [[0, .36 + h * .02], [.04, .365 + h * .02]], 12, col(C.iron));
  k.lathe('plain', 0, .84, 0, [[0, .35], [.001, 0]], 12, col(0x252a28));
 });
}
// Wattle hurdle panel (fences, pens, the old repair face's rotted wattle).
export function hurdle(k, x, y, z, len = 1.8, h = 1, a = 0, {rot = 0} = {}) {
 at(k, x, y, z, a, () => {
  const n = Math.round(len / .3);
  for (let i = 0; i <= n; i++) k.span('oak', [-len / 2 + i * len / n, -.2, 0], [-len / 2 + i * len / n + k.j(.03), h, 0], .025, .02, col(0x6b5440), 4, false);
  for (let r = 0; r < Math.round(h / .07 * (1 - rot)); r++) {
   if (k.r() < rot) continue;
   const y0 = .05 + r * .07;
   for (let i = 0; i < n; i++) {const za = ((i + r) % 2 ? .03 : -.03), zb = -za; k.span('oak', [-len / 2 + i * len / n, y0, za], [-len / 2 + (i + 1) * len / n, y0 + .01, zb], .018, .018, col(rot ? 0x4f4233 : 0x8a6e4c, 1 + k.j(.12)), 3, false)}
  }
 });
}
// Fish/net drying rack: two trestles and a pole hung with net.
export function netRack(k, x, y, z, len = 3, a = 0) {
 at(k, x, y, z, a, () => {
  for (const s of sides) {k.push(s * len / 2, 0, 0); for (const q of sides) k.span('oak', [0, 0, q * .5], [0, 1.9, 0], .04, .035, col(0x6e5641), 5); k.pop()}
  k.span('oak', [-len / 2 - .2, 1.85, 0], [len / 2 + .2, 1.85, 0], .04, .04, col(0x8a6e4c), 5);
  for (let i = 0; i < 9; i++) {
   const x0 = -len / 2 + i * len / 9, x1 = x0 + len / 9, d0 = .75 + .35 * sin(i * 1.7), d1 = .75 + .35 * sin((i + 1) * 1.7);
   for (const q of sides) k.quad('plain', [x0, 1.85, 0], [x1, 1.85, 0], [x1, 1.85 - d1, q * .1], [x0, 1.85 - d0, q * .1], col(0x5a5446, .95), col(0x6d6656));
  }
 });
}
// Hanging lantern on a wall bracket at local (x, y, z) facing +Z.
export function lantern(k, x, y, z) {
 k.box('iron', x, y + .4, z + .22, .04, .04, .5, col(C.iron));
 k.span('iron', [x, y + .1, z], [x, y + .4, z + .4], .015, .015, col(C.iron), 3);
 k.lathe('iron', x, y + .15, z + .44, [[0, .1], [.04, .1], [.06, .06]], 6, col(C.iron));
 k.lathe('glow', x, y - .08, z + .44, [[0, .075], [.24, .08]], 6, col(0xffc070));
 k.lathe('iron', x, y - .12, z + .44, [[0, .09], [.04, .09], [.05, 0]], 6, col(C.iron));
}
// A board with lettering from an atlas strip (k.M[mat] must be the atlas material).
export function board(k, mat, strip, x, y, z, w, h, {frame = true, tone = 0x5a4232} = {}) {
 if (frame) k.box('oak', x, y, z - .03, w + .12, h + .12, .05, col(tone));
 const [v0, v1] = strip, c = col(0xffffff);
 k.quad(mat, [x - w / 2, y - h / 2, z], [x + w / 2, y - h / 2, z], [x + w / 2, y + h / 2, z], [x - w / 2, y + h / 2, z], c, c, [0, v0, 1, v0, 1, v1, 0, v1]);
}
// Rotten ice slab floating at y (water level): irregular, thick, honeycombed.
export function floe(k, x, y, z, r = .8, a = 0) {
 at(k, x, y, z, a, () => {
  const n = 7, pts = []; for (let i = 0; i < n; i++) {const t = i / n * tau; pts.push([cos(t) * r * (.6 + k.r() * .5), sin(t) * r * (.6 + k.r() * .5)])}
  const top = .12 + k.r() * .07, c = col(0xaebcc4, .9 + k.r() * .12), cs = col(0x6f8290);
  for (let i = 0; i < n; i++) {
   const [a0, b0] = pts[i], [a1, b1] = pts[(i + 1) % n];
   k.tri('ice', [0, top + .02, 0], [a1, top, b1], [a0, top, b0], c, c, c, [.5, .5, .5 + a1 / 2, .5 + b1 / 2, .5 + a0 / 2, .5 + b0 / 2]);
   k.quad('ice', [a0, -.22, b0], [a1, -.22, b1], [a1, top, b1], [a0, top, b0], cs, col(0x93a4ae), [0, 0, .3, 0, .3, .1, 0, .1]);
  }
 });
}
export function wheelbarrow(k, x, y, z, a = 0, fill = null) {
 at(k, x, y, z, a, () => {
  const t = col(0x7d6046);
  k.box('oak', 0, .45, 0, .62, .05, .9, t);
  for (const s of sides) {k.box('oak', s * .33, .58, 0, .04, .28, .92, t, {a: s * .25}); k.span('oak', [s * .25, .4, -.3], [s * .28, .5, -1.1], .025, .022, t, 4); k.span('oak', [s * .25, .44, -.25], [s * .25, 0, -.3], .025, .025, t, 4)}
  k.box('oak', 0, .58, .46, .62, .28, .04, t, {rx: -.3});
  k.push(0, .22, .58, 0, 0, PI / 2); k.lathe('oak', 0, -.05, 0, [[0, .22], [.1, .22], [.1, 0]], 10, col(0x5a4433)); k.pop();
  fill?.(k);
 });
}
export function well(k, x, y, z, a = 0) {
 at(k, x, y, z, a, () => {
  const n = 12;
  for (let i = 0; i < n; i++) {const t = i / n * tau, t1 = (i + 1) / n * tau, R = .85; k.push(0, 0, 0, -(t + t1) / 2); k.plane('stone', -R * PI / n - .02, 0, R * PI / n + .02, .75, R, k.tone(0x9d9587, .06), k.tone(0xb0a898, .05), 1.6, i * .5); k.pop()}
  k.lathe('ashlar', 0, .75, 0, [[0, .95], [.1, .95], [.1, .7], [0, .7]], n, col(0xbdb5a5));
  k.lathe('plain', 0, .5, 0, [[0, .7], [.001, 0]], n, col(0x15191a));
  for (const s of sides) k.box('oak', s * .8, 1.45, 0, .14, 1.5, .14, col(0x5a4433));
  k.span('oak', [-.9, 2.05, 0], [.9, 2.05, 0], .07, .07, col(0x6e5640), 6);
  k.push(0, 2.3, 0); for (const s of sides) k.box('slate', 0, .1, s * .45, 2.1, .04, 1, col(0x857d72), {rx: s * .5, uv: 'unit'}); k.pop();
  k.rope('plain', [0, 2.02, 0], [0, 1.1, 0], 0, .012, col(0xb39966), 2, 3);
  bucket(k, 0, .95, 0);
 });
}

// Market stall: four posts, a counter board, a striped cloth awning sloping to the front.
export function stall(k, x, y, z, a = 0, {w = 2.6, d = 1.4, cloth = [0xb4553a, 0xe2d4b0], goods = null} = {}) {
 k.push(x, y, z, a);
 for (const [px, pz, h] of [[-w / 2, -d / 2, 2.3], [w / 2, -d / 2, 2.3], [-w / 2, d / 2, 1.9], [w / 2, d / 2, 1.9]]) k.box('oak', px, h / 2, pz, .09, h, .09, col(0x6f5338, .9 + k.r() * .2), {uv: 'grain'});
 k.box('oak', 0, .86, d / 2 - .25, w + .1, .06, .62, col(0x9c7650), {uv: 'grain'});
 k.box('oak', 0, .45, d / 2 - .25, w - .1, .04, .5, col(0x7a5c3e), {uv: 'grain'});
 const n = 8;
 for (let i = 0; i < n; i++) {
  const x0 = -w / 2 - .1 + (w + .2) * i / n, x1 = -w / 2 - .1 + (w + .2) * (i + 1) / n, c = col(cloth[i % 2], .92 + k.r() * .1);
  k.quad('plain', [x0, 2.36, -d / 2 - .1], [x1, 2.36, -d / 2 - .1], [x1, 1.94, d / 2 + .25], [x0, 1.94, d / 2 + .25], c, c);
  k.quad('plain', [x0, 1.94, d / 2 + .25], [x1, 1.94, d / 2 + .25], [x1, 1.72, d / 2 + .27], [x0, 1.72, d / 2 + .27], c, c);
 }
 if (goods) goods(k, w, d);
 k.pop();
}

// Two-wheeled handcart with shafts resting on the ground.
export function cart(k, x, y, z, a = 0, {fill = null, tone = 0x8a6a48} = {}) {
 k.push(x, y, z, a);
 k.push(0, .62, 0, 0, -.12);
 k.box('oak', 0, 0, 0, 1.3, .08, 2, col(tone), {uv: 'grain'});
 for (const s of [-1, 1]) {k.box('oak', s * .65, .18, 0, .06, .32, 2, col(tone, .9), {uv: 'grain'}); k.span('oak', [s * .45, 0, 1], [s * .4, -.1, 2.6], .04, .035, col(tone, .85), 5)}
 if (fill) fill(k);
 k.pop();
 for (const s of [-1, 1]) {
  k.push(s * .78, .55, .1, 0, 0, PI / 2);
  k.lathe('oak', 0, -.04, 0, [[0, .55], [.08, .55], [.08, .48], [0, .48]], 12, col(0x5c4532));
  k.lathe('iron', 0, -.05, 0, [[0, .565], [.1, .565], [.1, .55], [0, .55]], 12, col(0x3a3532));
  for (let i = 0; i < 6; i++) {const b = i * PI / 3; k.span('oak', [0, 0, 0], [cos(b) * .5, 0, sin(b) * .5], .025, .02, col(0x6a5038), 4)}
  k.pop();
 }
 k.pop();
}

// Stone horse trough.
export function trough(k, x, y, z, a = 0, len = 2.2) {
 k.push(x, y, z, a);
 k.box('ashlar', 0, .3, -.36, len, .6, .12, col(0xa69e8f));
 k.box('ashlar', 0, .3, .36, len, .6, .12, col(0x9d9586));
 for (const s of [-1, 1]) k.box('ashlar', s * (len / 2 - .06), .3, 0, .12, .6, .6, col(0xa1998a));
 k.box('ashlar', 0, .05, 0, len, .1, .7, col(0x8d8577));
 k.quad('plain', [-len / 2 + .12, .5, -.3], [len / 2 - .12, .5, -.3], [len / 2 - .12, .5, .3], [-len / 2 + .12, .5, .3], col(0x3e5550), col(0x4a6260));
 k.pop();
}
