// Riverside trees for any location: bank-binding driftroots with exposed root
// plates, leaners, hollow old trees with nesting holes, felled logs and stumps.
// Crowns use the shared verge leaf material so they sit with the roadside
// trees. Writes into a Mesher whose extra materials include leaf and bark.
import {col} from './mesher.js';

const {sin, cos, PI, abs, max, min, hypot, sqrt} = Math, tau = PI * 2;

// Leaf cloud of crossed quads around p with radius w.
export function crown(k, p, w, hue, n = 12, y0 = 0, h = 8) {
 for (let i = 0; i < n; i++) {
  const a = k.r() * tau, e = -.5 + k.r() * 1.2, l = (.57 + k.r() * .65) * w, b = k.r() * tau, d = w * (.18 + k.r() * .7);
  const X = p[0] + cos(b) * d, Y = p[1] + (k.r() - .5) * 1.2 * w, Z = p[2] + sin(b) * d;
  const c = col(hue, (.7 + k.r() * .6) * (.5 + .65 * (Y - y0) / h)), D = c.clone().multiplyScalar(1.22);
  const pt = (i, j) => [X + l * (i * cos(a) - j * sin(a) * cos(e)), Y + j * l * (sin(e) + .49), Z + l * (i * sin(a) + j * cos(a) * cos(e))];
  k.quad('leaf', pt(-1, -.62), pt(1, -.62), pt(1, .62), pt(-1, .62), c, D, [0, 0, 1, 0, 1, 1, 0, 1]);
 }
}
// Root plate: thick roots splaying from the trunk foot, some running down a bank
// face towards -Z (the water) and into the ground.
export function roots(k, x, y, z, r0, {spread = 2.2, face = 0, drop = 1.4, n = 9, tone = 0x5a4a3c, crack = false} = {}) {
 for (let i = 0; i < n; i++) {
  const a = i / n * tau + k.j(.3), toWater = face && cos(a - face) > .3;
  const L = spread * (.6 + k.r() * .6) * (toWater ? 1.25 : 1), mid = [x + cos(a) * L * .45, y + .1 - (toWater ? drop * .3 : .05), z + sin(a) * L * .45];
  const end = [x + cos(a) * L, y - (toWater ? drop : .35), z + sin(a) * L];
  k.span('bark', [x + cos(a) * r0 * .5, y + .5, z + sin(a) * r0 * .5], mid, r0 * .38, r0 * .22, col(tone, .9 + k.r() * .2), 6, false);
  k.span('bark', mid, end, r0 * .22, r0 * .05, col(tone, .85 + k.r() * .2), 5, false);
  if (toWater) for (let j = 0; j < 3; j++) {const e2 = [end[0] + k.j(.5), end[1] - .2 - k.r() * .5, end[2] + k.j(.5)]; k.span('bark', mid, e2, r0 * .09, .01, col(tone, .8), 4, false)}
 }
 if (crack) for (let i = 0; i < 6; i++) {const a = face + PI + k.j(.9), d = r0 + .4 + i * .18; k.box('plain', x + cos(a) * d, y + .03, z + sin(a) * d, .5, .04, .07, col(0x1c1610), {ry: -a + PI / 2 + k.j(.5)})}
}
// A riparian tree: trunk from (x, y, z) leaning by (lx, lz) per metre, crown of
// boughs. opts: {h, r0, hue, lean, dir, hollow, holes, dead, roots}
export function riverTree(k, x, y, z, opts = {}) {
 const {h = 9, r0 = .38, hue = 0x7a8a46, lean = 0, dir = 0, holes = 0, dead = 0, boughs = 6, tone = 0x5e4e3e} = opts;
 const dx = sin(lean) * cos(dir), dz = sin(lean) * sin(dir), up = cos(lean);
 const at = t => [x + dx * h * t, y + up * h * t, z + dz * h * t];
 const p0 = [x, y - .3, z], p1 = at(.28), p2 = at(.5);
 k.span('bark', p0, p1, r0 * 1.1, r0 * .9, col(tone), 9); k.span('bark', p1, p2, r0 * .9, r0 * .72, col(tone), 8);
 if (opts.roots !== false) roots(k, x, y, z, r0 * 1.4, opts.rootOpts || {});
 for (let i = 0; i < holes; i++) {
  const t = .15 + i * .1, p = at(t), a = dir + PI + k.j(1.2), rr = r0 * .9;
  k.push(p[0] + cos(a) * rr * .96, p[1], p[2] + sin(a) * rr * .96, -a + PI / 2, 0, 0);
  k.box('plain', 0, 0, 0, .14 + k.r() * .08, .2 + k.r() * .1, .06, col(0x120d09));
  k.pop();
 }
 const tips = [];
 for (let j = 0; j < boughs; j++) {
  const a = j * 2.39 + k.r(), u = cos(a), v = sin(a), from = j % 2 ? p2 : at(.42 + k.r() * .1), d = h * (.22 + k.r() * .16), e = h * (.15 + k.r() * .15);
  const b = [from[0] + u * d * .55 + dx * e, from[1] + e, from[2] + v * d * .55 + dz * e], c = [b[0] + u * d * .5, b[1] + e * .7, b[2] + v * d * .5];
  k.span('bark', from, b, r0 * .5, r0 * .32, col(tone), 6); k.span('bark', b, c, r0 * .32, r0 * .1, col(tone), 5);
  tips.push(c);
  for (let q = 0; q < 2; q++) {const t2 = [c[0] + k.j(1.4), c[1] + .6 + k.r() * 1.3, c[2] + k.j(1.4)]; k.span('bark', c, t2, r0 * .1, .02, col(tone), 4); tips.push(t2)}
 }
 if (dead < 1) for (const t of tips) if (k.r() > dead) crown(k, t, h * (.12 + k.r() * .08), hue, 9, y, h);
 return {top: at(1), tips};
}
// Felled log with a fresh cut face and the root plate torn up (or sawn off).
export function log(k, a, b, r0, {tone = 0x5e4e3e, cut = 0xc9a77a, rootPlate = true} = {}) {
 k.span('bark', a, b, r0, r0 * .72, col(tone), 9, false);
 const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = hypot(dx, dy, dz);
 // Cut face as a disc at b.
 const n = 9, ux = dx / L, uz = dz / L;
 for (let i = 0; i < n; i++) {
  const t0 = i / n * tau, t1 = (i + 1) / n * tau, rr = r0 * .72;
  const P = t => [b[0] - uz * cos(t) * rr, b[1] + sin(t) * rr, b[2] + ux * cos(t) * rr];
  k.tri('plain', b, P(t0), P(t1), col(cut), col(cut, .85), col(cut, .85));
 }
 if (rootPlate) for (let i = 0; i < 8; i++) {
  const t = i / 8 * tau, e = [a[0] - ux * .3 - uz * cos(t) * r0 * 3, a[1] + sin(t) * r0 * 2.6 + .2, a[2] - uz * .3 + ux * cos(t) * r0 * 3];
  k.span('bark', a, e, r0 * .3, .03, col(tone, .85), 5, false);
 }
 for (let i = 0; i < 4; i++) {const t = .3 + i * .17, p = [a[0] + dx * t, a[1] + dy * t, a[2] + dz * t], q = [p[0] + k.j(1.2), p[1] + .6 + k.r() * .6, p[2] + k.j(1.2)]; k.span('bark', p, q, r0 * .25, .03, col(tone), 5)}
}
export function stump(k, x, y, z, r0, {tone = 0x5e4e3e, cut = 0xcfae80, h = .55} = {}) {
 k.lathe('bark', x, y - .2, z, [[0, r0 * 1.25], [.25, r0 * 1.05], [h, r0]], 10, col(tone));
 k.lathe('plain', x, y + h - .2, z, [[0, r0], [.03, r0 * .6], [.05, 0]], 10, col(cut));
 for (let i = 0; i < 4; i++) k.box('plain', x + k.j(r0 * .5), y + h - .14, z + k.j(r0 * .5), r0 * 1.2, .012, .02, col(0x8a6a48), {ry: k.r() * 3});
}
