// Architecture kit: fieldstone and rendered walls with real openings and
// reveals, quoins, timber framing, windows, doors, arches, stone slate, thatch
// and board roofs, chimneys and outside stairs, plus a whole-building composer.
// Everything writes into a Mesher in local metres: X along the facade, Y up,
// +Z out of the street face, floor at y = 0. No location names here.
import * as T from 'three';
import {Mesher, col} from './mesher.js';

const {sin, cos, PI, abs, max, min, hypot, floor, ceil, atan2} = Math, sides = [-1, 1];
export const C = {
 oak: 0x5a3f2c, darkOak: 0x3b2a20, tar: 0x2f2723, newOak: 0x9a7350, stone: 0xb8b0a2, mortarStone: 0xa79f90,
 ashlar: 0xcfc6b4, lime: 0xf1ece2, iron: 0x3a3836, void: 0x1d1a18, glass: 0x3e4546, slate: 0x9a9286, thatch: 0xb8a172
};
// Limewash tints kept to earth and chalk: white, cream, buff, oatmeal, pale grey.
export const washes = [0xf4f0e6, 0xf0e6cf, 0xe8dcc0, 0xeee3d0, 0xe4e1da, 0xeadbc6];
// Muted joinery paints for shutters and doors.
export const paints = [0x4f6358, 0x5a6670, 0x6d3b2f, 0x4e4a3d, 0x726a52, 0x3f4f55];

const smooth = (a, b, x) => {const t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)};

// A wall face along local X from -len/2 to len/2, front at z = 0, with
// rectangular (or arched) openings that get reveals of the given depth.
// opts: {mat, k (base colour), y0, y1, s (texture metres), ou, grime, openings:[{x, w, y0, y1, depth, arch, fill(k, o)}]}
export function wall(k, len, o) {
 const {mat = 'stone', y0 = 0, y1 = 3, s = 2.4, ou = 0, grime = .78, openings = []} = o;
 const base = col(o.k ?? C.stone), dark = base.clone().multiplyScalar(grime);
 const band = y0 < .05 ? .9 : 0;
 const cy = y => band ? dark.clone().lerp(base, smooth(0, band, y - y0)) : base;
 const piece = (x0, x1, a, b) => {
  if (x1 - x0 < .005 || b - a < .005) return;
  if (band && a < y0 + band && b > y0 + band) {piece(x0, x1, a, y0 + band); piece(x0, x1, y0 + band, b); return}
  k.plane(mat, x0, a, x1, b, 0, cy(a), cy(b), s, ou, 0);
 };
 const L = -len / 2, R = len / 2, list = openings.slice().sort((a, b) => a.x - b.x);
 let x = L;
 for (const op of list) {
  const a = op.x - op.w / 2, b = op.x + op.w / 2, top = op.arch ? op.y1 - op.w / 2 * op.arch : op.y1;
  piece(x, a, y0, y1);
  piece(a, b, y0, op.y0);
  if (op.arch) archHead(k, op, top, y1, mat, cy, s, ou); else piece(a, b, op.y1, y1);
  reveal(k, op, mat, top, cy);
  x = b;
 }
 piece(x, R, y0, y1);
 for (const op of list) op.fill?.(k, op);
}
function reveal(k, op, mat, top, cy) {
 const a = op.x - op.w / 2, b = op.x + op.w / 2, d = op.depth ?? .38, sh = .82;
 for (const [x, f] of [[a, 1], [b, -1]]) {
  const c0 = cy(op.y0).clone().multiplyScalar(sh), c1 = cy(top).clone().multiplyScalar(sh);
  k.quad(mat, f > 0 ? [x, op.y0, -d] : [x, op.y0, 0], f > 0 ? [x, op.y0, 0] : [x, op.y0, -d], f > 0 ? [x, top, 0] : [x, top, -d], f > 0 ? [x, top, -d] : [x, top, 0], c0, c1, [0, op.y0 / 2.4, d / 2.4, op.y0 / 2.4, d / 2.4, top / 2.4, 0, top / 2.4]);
 }
 if (op.y0 > .02) k.quad(mat, [a, op.y0, 0], [b, op.y0, 0], [b, op.y0, -d], [a, op.y0, -d], cy(op.y0).clone().multiplyScalar(.9), cy(op.y0).clone().multiplyScalar(.9), [a / 2.4, 0, b / 2.4, 0, b / 2.4, d / 2.4, a / 2.4, d / 2.4]);
 if (!op.arch) k.quad(mat, [a, op.y1, -d], [b, op.y1, -d], [b, op.y1, 0], [a, op.y1, 0], cy(op.y1).clone().multiplyScalar(.6), cy(op.y1).clone().multiplyScalar(.6));
}
// Semicircular/segmental head: spandrels to the wall top, soffit and voussoirs.
function archHead(k, op, spring, y1, mat, cy, s, ou) {
 const n = 12, r = op.w / 2, rise = r * op.arch, d = op.depth ?? .4, cx = op.x;
 const pt = i => {const t = PI - PI * i / n; return [cx + r * cos(t), spring + rise * sin(t)]};
 for (let i = 0; i < n; i++) {
  const [x0, y0] = pt(i), [x1, yb] = pt(i + 1), c = cy(y1);
  k.quad(mat, [x0, y0, 0], [x1, yb, 0], [x1, y1, 0], [x0, y1, 0], cy(y0), c, [(x0 + ou) / s, y0 / s, (x1 + ou) / s, yb / s, (x1 + ou) / s, y1 / s, (x0 + ou) / s, y1 / s]);
  k.quad(mat, [x1, yb, 0], [x0, y0, 0], [x0, y0, -d], [x1, yb, -d], cy(y0).clone().multiplyScalar(.55), cy(y0).clone().multiplyScalar(.55));

 }
 const vous = (i, w) => {
  const t = PI - PI * (i + .5) / n, x = cx + (r + .17) * cos(t), y = spring + (rise + .17) * sin(t);
  k.box('ashlar', x, y, .02, w, .38, d + .06, k.tone(C.ashlar, .1), {a: t - PI / 2, uv: 'unit'});
 };
 for (let i = 0; i < n; i++) vous(i, PI * r / n * 1.05);
}
// Long-and-short dressed corner stones at x = 0, growing along +x and -z.
export function quoins(k, x0, y0, y1, dir = 1, tone = C.ashlar) {
 let y = y0, i = 0;
 while (y < y1 - .1) {
  const h = min(.34 + k.j(.04), y1 - y), long = i % 2 ? .62 : .36;
  k.box('ashlar', x0 + dir * (long / 2 - .03), y + h / 2, .025, long, h - .02, .1, k.tone(tone, .08), {uv: 'unit'});
  k.box('ashlar', x0 + dir * .025, y + h / 2, -(i % 2 ? .36 : .62) / 2 + .03, .1, h - .02, i % 2 ? .36 : .62, k.tone(tone, .08), {uv: 'unit'});
  y += h; i++;
 }
}
// Window set into an opening: glass (lit or dark), timber frame, mullion and
// transom, stone lintel and sill (stone) or timber surround (render), shutters.
export function windowFill(k, o, {lit = false, stone = true, shutter = null, leaded = false} = {}) {
 const {x, w, y0, y1} = o, h = y1 - y0, d = (o.depth ?? .38) - .06, gl = lit ? 'glow' : 'plain';
 const gc = lit ? col(0xffc88a) : k.tone(C.glass, .15), gc2 = lit ? col(0xd9884a) : col(C.glass, .7);
 k.quad(gl, [x - w / 2, y0, -d], [x + w / 2, y0, -d], [x + w / 2, y1, -d], [x - w / 2, y1, -d], gc2, gc);
 const fr = k.tone(C.darkOak, .1);
 k.box('oak', x, y0 + .04, -d + .03, w, .08, .08, fr); k.box('oak', x, y1 - .04, -d + .03, w, .08, .08, fr);
 k.box('oak', x - w / 2 + .04, (y0 + y1) / 2, -d + .03, .08, h, .08, fr); k.box('oak', x + w / 2 - .04, (y0 + y1) / 2, -d + .03, .08, h, .08, fr);
 k.box('oak', x, (y0 + y1) / 2, -d + .04, .06, h, .06, fr);
 k.box('oak', x, y0 + h * .62, -d + .04, w, .05, .06, fr);
 if (leaded) for (let i = 1; i < 4; i++) for (const s of sides) k.box('iron', x + s * w / 4, y0 + h * i / 4, -d + .05, w / 2 - .06, .012, .01, col(C.iron));
 if (stone) {
  k.box('ashlar', x, y1 + .14, .03, w + .42, .28, .12 + (o.depth ?? .38), k.tone(C.ashlar, .06), {uv: 'unit', faces: 0b111101});
  k.box('ashlar', x, y0 - .06, .06, w + .26, .12, .18, k.tone(C.ashlar, .06), {uv: 'unit'});
 } else {
  const t = k.tone(C.oak, .1);
  k.box('oak', x, y1 + .06, .05, w + .3, .12, .1, t); k.box('oak', x, y0 - .05, .07, w + .32, .1, .16, t);
  for (const s of sides) k.box('oak', x + s * (w / 2 + .06), (y0 + y1) / 2, .05, .1, h + .2, .1, t);
 }
 if (shutter !== null) {
  const pc = k.tone(shutter, .1);
  for (const s of sides) {
   const sx = x + s * (w * .75 + .08), open = k.r() < .75;
   if (open) {for (let i = 0; i < 3; i++) k.box('oak', sx - s * w / 4 + s * (i + .5) * w / 6, (y0 + y1) / 2, .07, w / 6 - .015, h, .04, pc.clone().multiplyScalar(1 + k.j(.05)));
    for (const t of [.25, .75]) k.box('oak', sx, y0 + h * t, .1, w / 2 - .04, .06, .02, pc.clone().multiplyScalar(.8));
    k.box('iron', sx - s * (w / 4 - .02), y0 + h * .25, .1, .04, .04, .03, col(C.iron));}
  }
 }
}
// Plank door set into an opening with strap hinges, latch, stone step.
export function doorFill(k, o, {paint = C.oak, step = true, stone = true, hood = false, open = 0} = {}) {
 const {x, w, y0, y1} = o, d = (o.depth ?? .38) - .05, h = y1 - y0, n = max(3, Math.round(w / .16));
 k.quad('plain', [x - w / 2, y0, -d - .02], [x + w / 2, y0, -d - .02], [x + w / 2, y1, -d - .02], [x - w / 2, y1, -d - .02], col(C.void), col(C.void));
 const leaf = () => {
  for (let i = 0; i < n; i++) k.box('oak', -w / 2 + (i + .5) * w / n, h / 2, 0, w / n - .012, h - .02, .05, col(paint, 1 + k.j(.1)));
  for (const t of [.18, .78]) {k.box('oak', 0, h * t, .035, w - .06, .11, .03, col(paint, .8)); k.box('iron', -w * .12, h * t, .055, w * .72, .045, .012, col(C.iron))}
  k.box('iron', w * .36, h * .48, .06, .05, .14, .03, col(C.iron));
 };
 if (open) {k.push(x - w / 2, y0, -d, -open); k.push(w / 2, 0, 0); leaf(); k.pop(); k.pop()} else {k.push(x, y0, -d); leaf(); k.pop()}
 if (stone) {
  k.box('ashlar', x, y1 + .17, .03, w + .5, .34, .1 + (o.depth ?? .38), k.tone(C.ashlar, .05), {uv: 'unit', faces: 0b111101});
  for (const s of sides) for (let yy = y0; yy < y1 - .1; yy += .42) {const lh = min(.4, y1 - yy); k.box('ashlar', x + s * (w / 2 + .12), yy + lh / 2, .03, .26 + (floor(yy / .42) % 2) * .12, lh - .02, .08, k.tone(C.ashlar, .07), {uv: 'unit'})}
 } else {
  for (const s of sides) k.box('oak', x + s * (w / 2 + .07), (y0 + y1) / 2 + .05, .05, .14, h + .1, .12, k.tone(C.oak, .1));
  k.box('oak', x, y1 + .08, .05, w + .4, .14, .12, k.tone(C.oak, .1));
 }
 if (step) k.box('ashlar', x, y0 - .08, .32, w + .4, .16, .62, k.tone(0xb9b1a2, .08), {uv: 'unit'});
 if (hood) {
  for (const s of sides) k.beam('oak', x + s * (w / 2 + .25), y1 + .1, x + s * (w / 2 + .25), y1 + .55, .45, .09, .09, col(C.darkOak), {rx: -.9});
  k.push(x, y1 + .58, .02, 0, -.5); k.box('slate', 0, 0, .35, w + .9, .05, .72, k.tone(C.slate, .1), {uv: 'unit'}); k.pop();
 }
}
// Timber frame over a face: sill, posts, rail, wall plate and braces (dark oak).
export function frame(k, len, y0, y1, {studs = 1.05, braces = true, rail = true, z = .04, tone = C.darkOak, skip = []} = {}) {
 const n = max(1, Math.round(len / studs)), step = len / n, t = col(tone);
 k.box('oak', 0, y0 + .08, z, len + .1, .16, .14, t.clone().multiplyScalar(1 + k.j(.06)));
 k.box('oak', 0, y1 - .09, z, len + .14, .18, .16, t.clone().multiplyScalar(1 + k.j(.06)));
 if (rail) k.box('oak', 0, y0 + (y1 - y0) * .42, z - .005, len, .12, .1, t.clone().multiplyScalar(1 + k.j(.06)));
 for (let i = 0; i <= n; i++) {
  const x = -len / 2 + i * step;
  if (skip.some(([a, b]) => x > a && x < b)) continue;
  k.box('oak', x, (y0 + y1) / 2, z, i === 0 || i === n ? .2 : .14, y1 - y0, .12, t.clone().multiplyScalar(1 + k.j(.08)));
 }
 if (braces) for (const s of sides) {
  const x = s * (len / 2 - .1), dx = -s * min(1.1, step * 1.2);
  k.beam('oak', x, y0 + .16, x + dx, y0 + (y1 - y0) * .42, z - .01, .12, .09, t);
 }
}
// Gable triangle infill for a face of width w from y0 up to apex.
export function gable(k, w, y0, rise, mat, kc, s = 2.4) {
 const c = col(kc);
 k.tri(mat, [-w / 2, y0, 0], [w / 2, y0, 0], [0, y0 + rise, 0], c, c, c, [-w / 2 / s, y0 / s, w / 2 / s, y0 / s, 0, (y0 + rise) / s]);
}
// Pitched roof with the ridge along X. type: 'slate' | 'thatch' | 'boards'.
// run: ridge length, span: depth, eaves: height at the wall plate, rise: to the ridge.
export function roof(k, type, run, span, eaves, rise, {over = .45, tone = null, hip = false} = {}) {
 const half = span / 2 + over, slope = rise / (span / 2), L = run / 2 + over * .7;
 const yAt = q => eaves + rise - q * slope;          // q: horizontal distance from ridge
 if (type === 'thatch') return thatchRoof(k, run, span, eaves, rise, over, tone);
 for (const s of sides) {
  if (type === 'slate') {
   // Diminishing courses: large slates at the eaves, small at the ridge.
   let q = half; const rows = [];
   while (q > .06) {const h = .2 + .22 * (q / half); rows.push([q, max(0, q - h)]); q -= h * .62}
   rows.forEach(([qa, qb], i) => {
    const sz = .26 + .2 * (qa / half), n = ceil(2 * L / sz), st = 2 * L / n, off = (i % 2) * st / 2;
    for (let j = -1; j < n; j++) {
     const xa = max(-L, -L + j * st + off), xb = min(L, -L + (j + 1) * st + off - .012);
     if (xb - xa < .05) continue;
     const lift = .03 + k.j(.008), c = col(tone ?? C.slate, 1 + k.j(.16)), c2 = c.clone().multiplyScalar(.72);
     const ya = yAt(qa) - .01 * i * 0, yb = yAt(qb);
     const A = [xa, ya + lift, s * qa], B = [xb, ya + lift + k.j(.01), s * qa], Cc = [xb, yb + .01, s * qb], D = [xa, yb + .01, s * qb];
     if (s < 0) k.quad('slate', B, A, D, Cc, c2, c, [0, 0, 1, 0, 1, 1, 0, 1]); else k.quad('slate', A, B, Cc, D, c2, c, [0, 0, 1, 0, 1, 1, 0, 1]);
     k.quad('plain', [xa, ya - .02, s * qa], [xb, ya - .02, s * qa], [xb, ya + lift, s * qa], [xa, ya + lift, s * qa], col(tone ?? C.slate, .4), col(tone ?? C.slate, .5));
    }
   });
   // Underlay so no daylight shows between courses.
   k.quad('plain', [-L, yAt(half) - .02, s * half], [L, yAt(half) - .02, s * half], [L, yAt(0) - .02, 0], [-L, yAt(0) - .02, 0], col(0x2c2622), col(0x2c2622));
  } else {
   const n = ceil(2 * L / .24), st = 2 * L / n;
   for (let j = 0; j < n; j++) {
    const xa = -L + j * st, xb = xa + st - .015, c = col(tone ?? 0x6b5a4a, 1 + k.j(.18));
    k.quad('tar', [xa, yAt(half), s * half], [xb, yAt(half), s * half], [xb, yAt(0) + .02, 0], [xa, yAt(0) + .02, 0], c, c.clone().multiplyScalar(1.1), s > 0 ? [0, 0, .5, 0, .5, 1.4, 0, 1.4] : [.5, 0, 0, 0, 0, 1.4, .5, 1.4]);
   }
   for (const q of [half * .3, half * .75]) k.box('oak', 0, yAt(q) + .05, s * q, 2 * L, .06, .1, col(C.darkOak), {a: 0});
  }
  // Fascia and barge boards.
  k.box('oak', 0, yAt(half) - .06, s * half, 2 * L + .06, .16, .05, col(C.darkOak));
 }
 // Barge boards along each verge.
 for (const e of sides) {
  k.push(e * (L + .02), 0, 0, PI / 2);
  for (const t of sides) k.beam('oak', t * half, yAt(half) - .06, 0, yAt(0) + .04, 0, .24, .06, col(C.darkOak));
  k.pop();
 }
 // Ridge.
 if (type === 'slate') {
  const n = ceil(2 * L / .45);
  for (let i = 0; i < n; i++) {const x = -L + (i + .5) * 2 * L / n; k.span('ashlar', [x - .23, eaves + rise + .04, 0], [x + .23, eaves + rise + .04, 0], .12, .12, k.tone(0xa49c8e, .07), 6, false)}
 } else k.box('tar', 0, eaves + rise + .02, 0, 2 * L, .1, .3, col(0x4b3f35));
}
function thatchRoof(k, run, span, eaves, rise, over, tone) {
 const half = span / 2 + over + .15, slope = rise / (span / 2), L = run / 2 + over + .1, th = .42;
 const yAt = q => eaves + rise + .12 - q * slope;
 const t0 = col(tone ?? C.thatch), seg = 8;
 // Two thick sloped slabs with rounded eaves; soft wave along the eave line.
 for (const s of sides) {
  for (let i = 0; i < seg; i++) {
   const xa = -L + 2 * L * i / seg, xb = -L + 2 * L * (i + 1) / seg;
   const wave = x => .05 * sin(x * 2.1 + s);
   const A = [xa, yAt(half) + wave(xa), s * half], B = [xb, yAt(half) + wave(xb), s * half], Cc = [xb, yAt(0) + th * .4, 0], D = [xa, yAt(0) + th * .4, 0];
   const uv = [xa / 2.2, 0, xb / 2.2, 0, xb / 2.2, half * 1.15 / 2.2, xa / 2.2, half * 1.15 / 2.2];
   const cE = t0.clone().multiplyScalar(.7 + k.j(.04)), cR = t0.clone().multiplyScalar(1.02 + k.j(.04));
   if (s > 0) k.quad('thatch', A, B, Cc, D, cE, cR, uv); else k.quad('thatch', B, A, D, Cc, cE, cR, [uv[2], uv[3], uv[0], uv[1], uv[6], uv[7], uv[4], uv[5]]);
   // Eave lip: thickness and underside.
   const a2 = [A[0], A[1] - th, A[2] - s * .1], b2 = [B[0], B[1] - th, B[2] - s * .1];
   if (s > 0) k.quad('thatch', a2, b2, B, A, t0.clone().multiplyScalar(.45), t0.clone().multiplyScalar(.62), [xa / 1.4, 0, xb / 1.4, 0, xb / 1.4, .25, xa / 1.4, .25]);
   else k.quad('thatch', b2, a2, A, B, t0.clone().multiplyScalar(.45), t0.clone().multiplyScalar(.62), [xa / 1.4, 0, xb / 1.4, 0, xb / 1.4, .25, xa / 1.4, .25]);
   const ua = [A[0], A[1] - th, s * (span / 2 - .05)], ub = [B[0], B[1] - th, s * (span / 2 - .05)];
   k.quad('plain', s > 0 ? ub : ua, s > 0 ? ua : ub, s > 0 ? a2 : b2, s > 0 ? b2 : a2, col(0x2e271d), col(0x3b3022));
  }
 }
 // Gable verges: thatch wraps over the gable edge as a thick rolled band.
 for (const e of sides) {
  const x = e * L;
  for (const s of sides) {
   const a = [x, yAt(half), s * half], b = [x, yAt(0) + th * .4, 0], a2 = [x - e * .02, yAt(half) - th, s * half], b2 = [x - e * .02, yAt(0) - th * .6, 0];
   k.quad('thatch', e * s > 0 ? a2 : b2, e * s > 0 ? b2 : a2, e * s > 0 ? b : a, e * s > 0 ? a : b, t0.clone().multiplyScalar(.6), t0.clone().multiplyScalar(.75), [0, 0, 1.4, 0, 1.4, .3, 0, .3]);
  }
  k.tri('plain', [x - e * .03, yAt(half) - th, half], [x - e * .03, yAt(half) - th, -half], [x - e * .03, yAt(0) - th * .6, 0], col(0x2e271d));
 }
 // Block-cut ridge with a scalloped lower edge and crossed hazel liggers.
 const ry = yAt(0) + th * .4, rc = t0.clone().multiplyScalar(.82);
 for (const s of sides) {
  const n = ceil(2 * L / .5);
  for (let i = 0; i < n; i++) {
   const xa = -L + 2 * L * i / n, xb = xa + 2 * L / n, q = .62;
   const A = [xa, ry - q * slope + .1, s * q], B = [xb, ry - q * slope + .1, s * q], M = [(xa + xb) / 2, ry - (q + .16) * slope + .1, s * (q + .16)];
   const T1 = [xa, ry + .2, s * .05], T2 = [xb, ry + .2, s * .05];
   if (s > 0) {k.quad('thatch', A, B, T2, T1, rc, rc.clone().multiplyScalar(1.1), [0, 0, .3, 0, .3, .3, 0, .3]); k.tri('thatch', A, M, B, rc.clone().multiplyScalar(.85), rc, rc)}
   else {k.quad('thatch', B, A, T1, T2, rc, rc.clone().multiplyScalar(1.1), [0, 0, .3, 0, .3, .3, 0, .3]); k.tri('thatch', B, M, A, rc.clone().multiplyScalar(.85), rc, rc)}
   // liggers: a long rod and crossing spars
   const hz = col(0x6e5a3c);
   k.span('oak', [xa, ry - .5 * slope + .14, s * .5], [xb, ry - .5 * slope + .14, s * .5], .022, .022, hz, 4, false);
   k.span('oak', [xa, ry - .3 * slope + .17, s * .3], [xb, ry - .5 * slope + .14, s * .5], .015, .015, hz, 3, false);
   k.span('oak', [xb, ry - .3 * slope + .17, s * .3], [xa, ry - .5 * slope + .14, s * .5], .015, .015, hz, 3, false);
  }
 }
 k.quad('thatch', [-L, ry + .2, .05], [L, ry + .2, .05], [L, ry + .2, -.05], [-L, ry + .2, -.05], rc, rc);
}
// Stone chimney stack on a gable end at local x, from the ground to above the ridge.
export function chimney(k, x, z, top, {w = .9, d = .7, out = .35} = {}) {
 const c = k.tone(0xb0a898, .06);
 k.push(x, 0, z);
 for (const [px, pz, ry, ww] of [[0, d / 2, 0, w], [0, -d / 2, PI, w], [w / 2, 0, PI / 2, d], [-w / 2, 0, -PI / 2, d]]) {
  k.push(px, 0, pz, ry); k.plane('stone', -ww / 2, 0, ww / 2, top, 0, c.clone().multiplyScalar(.8), c, 2.4, x * 1.3); k.pop();
 }
 k.box('ashlar', 0, top + .08, 0, w + .14, .16, d + .14, k.tone(C.ashlar, .05), {uv: 'unit'});
 k.box('stone', 0, top - 1.2, 0, w + .1, .1, d + .1, c.clone().multiplyScalar(.9), {uv: 2.4});
 k.lathe('plain', -w * .2, top + .16, 0, [[0, .13], [.32, .11], [.36, .14], [.4, .13], [.42, 0]], 8, col(0x9a5a3c));
 k.lathe('plain', -w * .2, top + .57, 0, [[0, .09], [.01, 0]], 8, col(0x1c1713));
 k.pop();
}
// External stone stair rising along local +X against a wall at z = 0.
export function stair(k, x0, y0, run, rise, width, {steps = null, rail = true} = {}) {
 const n = steps || Math.round(rise / .19), sx = run / n, sy = rise / n;
 for (let i = 0; i < n; i++) {
  const x = x0 + (i + .5) * sx, y = y0 + (i + 1) * sy;
  k.box('ashlar', x, y - sy / 2 - .02, width / 2, sx + .02, sy + .02, width, k.tone(0xbab2a2, .07), {uv: 'unit'});
  k.box('stone', x, (y0 + y - sy) / 2, width / 2, sx + .01, max(.02, y - sy - y0), width - .06, k.tone(C.stone, .05), {uv: 2.4});
 }
 if (rail) {
  const iron = col(C.iron);
  for (let i = 0; i <= n; i += 3) k.span('iron', [x0 + i * sx, y0 + i * sy, width - .05], [x0 + i * sx, y0 + i * sy + .9, width - .05], .02, .02, iron, 4);
  k.span('iron', [x0, y0 + .9, width - .05], [x0 + run, y0 + rise + .9, width - .05], .025, .025, iron, 4);
 }
}

// Whole building. spec: {w, d, floors, style: 'stone'|'render'|'store', seed, roof?,
// wash?, paint?, lit?: 0..1, door?: x, chimney?: -1|0|1, jetty?, signs?: fn(k)}.
// Returns {k (Mesher, unbuilt), eaves, ridge, front: z of facade}.
export function building(spec, k = new Mesher(spec.seed * 131 + 7)) {
 const {w, d, style = 'render'} = spec, seed = spec.seed || 1;
 const floors = max(1, spec.floors || 1), store = style === 'store';
 const G = store ? 3.3 : 2.85, U = 2.55;
 const plinth = .32;
 const wash = spec.wash ?? washes[seed % washes.length], paint = spec.paint ?? paints[(seed * 7) % paints.length];
 const lit = spec.lit ?? .8, isLit = () => k.r() < lit;
 const jetty = spec.jetty ?? (style === 'stone' && floors > 1 ? .28 : 0);
 const top = store ? G : G + (floors - 1) * U;
 const roofType = spec.roof || (style === 'render' ? 'thatch' : style === 'store' ? 'boards' : 'slate');
 const rise = spec.rise ?? (roofType === 'thatch' ? d * .62 : roofType === 'slate' ? d * .5 : d * .34);
 const door = spec.door ?? (k.r() < .5 ? -w * .22 : w * .22);
 const faceW = [w, d, w, d];
 // Plinth course.
 for (let f = 0; f < 4; f++) {
  const L = faceW[f] + .12, a = f * PI / 2;
  k.push(f === 1 ? w / 2 + .06 : f === 3 ? -w / 2 - .06 : 0, 0, f === 0 ? d / 2 + .06 : f === 2 ? -d / 2 - .06 : 0, [0, PI / 2, PI, -PI / 2][f]);
  k.plane('stone', -L / 2, -.6, L / 2, plinth, 0, col(0x8f877a), col(0xa39b8c), 2.4, f * 3.1);
  k.quad('ashlar', [-L / 2, plinth, 0], [L / 2, plinth, 0], [L / 2, plinth, -.08], [-L / 2, plinth, -.08], col(0xb8b0a0), col(0xb8b0a0), [0, 0, L / 1.2, 0, L / 1.2, .1, 0, .1]);
  k.pop(); void a;
 }
 // Each face: index 0 front (+Z), 1 right (+X), 2 back (-Z), 3 left (-X).
 const at = (f, z = 0) => [[0, d / 2 + z, 0], [w / 2 + z, 0, PI / 2], [0, -d / 2 - z, PI], [-w / 2 - z, 0, -PI / 2]][f];
 const face = (f, z, fn) => {const [x, zz, ry] = at(f, z); k.push(x, 0, zz, ry); fn(faceW[f]); k.pop()};
 const opening = (x, wd, y0, y1, extra = {}) => ({x, w: wd, y0, y1, depth: extra.depth ?? (extra.stone === false ? .16 : .36), ...extra});
 // Ground storey.
 for (let f = 0; f < 4; f++) face(f, 0, len => {
  const ops = [];
  const stoneG = style === 'stone' || store;
  const yb = plinth;
  if (f === 0) {
   if (store) {ops.push(opening(spec.door ?? 0, min(2.6, w * .36), yb, 2.65, {fill: (kk, o) => doorFill(kk, o, {paint: C.tar, step: false, stone: true, open: spec.open ?? 1.2})}))}
   else ops.push(opening(door, .98, yb, 2.15, {stone: stoneG, depth: stoneG ? .36 : .16, fill: (kk, o) => doorFill(kk, o, {paint: k.r() < .6 ? paint : C.oak, stone: stoneG, hood: spec.hood ?? (seed % 3 === 0)})}));
   const n = Math.round((len - 1.6) / 2.1);
   for (let i = 0; i < n; i++) {
    const x = -len / 2 + (i + .5) * len / n;
    if (abs(x - (ops[0].x)) < (ops[0].w / 2 + .75)) continue;
    if (store) {if (abs(x) > len / 2 - .8) continue; ops.push(opening(x, .5, 1.6, 2.2, {fill: (kk, o) => windowFill(kk, o, {lit: false, stone: true})})); continue}
    ops.push(opening(x, stoneG ? .82 : 1.0, 1.0, stoneG ? 2.0 : 2.05, {stone: stoneG, depth: stoneG ? .36 : .16, fill: (kk, o) => windowFill(kk, o, {lit: isLit(), stone: stoneG, shutter: stoneG ? null : paint})}));
   }
  } else if (!store && (f === 2 || len > 6.4) && k.r() < .8) {
   const x = k.j(len * .2);
   ops.push(opening(x, .7, 1.1, 1.9, {stone: stoneG, depth: stoneG ? .36 : .16, fill: (kk, o) => windowFill(kk, o, {lit: isLit(), stone: stoneG, shutter: stoneG ? null : paint})}));
  }
  if (stoneG) {
   wall(k, len, {mat: 'stone', k: spec.stone ?? 0xc1b9aa, y0: yb, y1: G, ou: f * 4.3, openings: ops});
   quoins(k, -len / 2, yb, store ? 1.5 : G, 1); quoins(k, len / 2, yb, store ? 1.5 : G, -1);
   if (store) {
    // Board cladding above the stone half-wall.
    const by = 1.5; k.box('oak', 0, by, .05, len + .1, .16, .2, col(C.darkOak));
    const nb = ceil(len / .26);
    for (let i = 0; i < nb; i++) {
     const x = -len / 2 + (i + .5) * len / nb;
     if (ops.some(o => abs(x - o.x) < o.w / 2 + .05 && G > o.y0)) {
      for (const o of ops) if (abs(x - o.x) < o.w / 2 + .05) {if (o.y1 < G - .05) k.box('tar', x, (o.y1 + G) / 2, .1, len / nb - .015, G - o.y1, .04, col(0x6a5c4e, 1 + k.j(.15)))}
      continue;
     }
     k.box('tar', x, (by + G) / 2, .1, len / nb - .015, G - by, .04, col(0x6a5c4e, 1 + k.j(.15)));
     k.box('tar', x + len / nb / 2, (by + G) / 2, .13, .07, G - by, .03, col(0x3a302a));
    }
   }
  } else {
   wall(k, len, {mat: 'lime', k: wash, y0: yb, y1: G, ou: f * 4.3, s: 3, grime: .72, openings: ops});
   frame(k, len, yb, G, {studs: 1.6, braces: f > 0, rail: false, skip: ops.map(o => [o.x - o.w / 2 - .02, o.x + o.w / 2 + .02])});
  }
 });
 // Upper storeys: rendered timber frame, jettied at the front.
 for (let fl = 1; fl < (store ? 1 : floors); fl++) {
  const y0 = G + (fl - 1) * U, y1 = y0 + U;
  if (jetty) {
   const n = Math.round(w / .5);
   for (let i = 0; i <= n; i++) k.box('oak', -w / 2 + i * w / n, y0 - .02, d / 2 + jetty / 2 - .05, .13, .15, jetty + .3, col(C.darkOak, 1 + k.j(.1)));
   k.box('oak', 0, y0 + .02, d / 2 + jetty, w + .1, .18, .16, col(C.darkOak));
   k.quad('plain', [-w / 2, y0 - .09, d / 2], [w / 2, y0 - .09, d / 2], [w / 2, y0 - .09, d / 2 + jetty], [-w / 2, y0 - .09, d / 2 + jetty], col(0x3a2e25), col(0x3a2e25));
  }
  for (let f = 0; f < 4; f++) face(f, f === 0 ? jetty : 0, len => {
   const L = f === 1 || f === 3 ? len + jetty : len, ops = [], off = f === 1 ? jetty / 2 : f === 3 ? -jetty / 2 : 0;
   k.push(off, 0, 0);
   const nw = f === 0 ? max(1, Math.round((L - 1) / 2.3)) : (L > 6 && k.r() < .7 ? 1 : 0);
   for (let i = 0; i < nw; i++) {
    const x = nw === 1 && f !== 0 ? k.j(.6) : -L / 2 + (i + .5) * L / nw;
    ops.push(opening(x, .92, y0 + .75, y0 + 1.85, {stone: false, depth: .14, fill: (kk, o) => windowFill(kk, o, {lit: isLit(), stone: false, shutter: style === 'stone' ? null : paint, leaded: style === 'stone'})}));
   }
   wall(k, L, {mat: 'lime', k: style === 'stone' ? 0xf3efe6 : wash, y0, y1, ou: f * 3.3 + fl, s: 3, grime: .95, openings: ops});
   frame(k, L, y0, y1, {studs: style === 'stone' ? .62 : 1.3, braces: true, rail: style === 'stone', skip: ops.map(o => [o.x - o.w / 2 - .02, o.x + o.w / 2 + .02])});
   k.pop();
  });
 }
 // Gables (on the X ends: ridge runs along X) and roof.
 const gm = style === 'stone' && floors === 1 ? 'stone' : store ? 'tar' : 'lime';
 const gk = gm === 'stone' ? 0xc1b9aa : gm === 'tar' ? 0x6a5c4e : (style === 'stone' ? 0xf3efe6 : wash);
 for (const s of sides) {
  k.push(s * w / 2, 0, jetty / 2, s * PI / 2);
  gable(k, d + jetty, top, rise, gm, gk, gm === 'lime' ? 3 : 2.4);
  if (gm === 'lime') {
   k.box('oak', 0, top + rise * .45, .05, .14, rise * .9, .1, col(C.darkOak));
   for (const t of sides) k.beam('oak', t * (d + jetty) / 2 * .92, top + .05, 0, top + rise - .05, .045, .14, .1, col(C.darkOak));
   k.box('oak', 0, top + rise * .32, .04, (d + jetty) * .68, .12, .1, col(C.darkOak));
  }
  if (store && s > 0 && spec.loft !== false) {
   k.box('plain', 0, top + rise * .32, .02, .9, 1, .04, col(C.void));
   k.box('oak', 0, top + rise * .32, .06, 1.05, 1.12, .06, col(C.darkOak), {faces: 0b110000});
   k.box('oak', 0, top + rise * .75, .7, .18, .18, 1.6, col(C.oak));
   k.rope('plain', [0, top + rise * .75, 1.4], [0, top - .2, 1.42], 0, .015, col(0xb39966), 3, 4);
  }
  k.pop();
 }
 roof(k, roofType, w, d + jetty, top, rise, {over: roofType === 'thatch' ? .5 : .42, tone: spec.roofTone});
 // Chimney on one gable.
 if (!store || spec.chimney) {
  const cs = spec.chimney ?? (seed % 2 ? 1 : -1);
  if (cs) {k.push(cs * (w / 2 + .35), 0, k.j(.5), cs > 0 ? PI / 2 : -PI / 2); chimney(k, 0, 0, top + rise + .9 + k.j(.2), {w: 1.0, d: .7}); k.pop()}
 }
 spec.signs?.(k, {w, d, top, rise, door, plinth});
 return {k, eaves: top, ridge: top + rise, jetty};
}
