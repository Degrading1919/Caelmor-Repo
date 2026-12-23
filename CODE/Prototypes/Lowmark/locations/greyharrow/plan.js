// Greyharrow's presentation plan in the town frame (u east, v south): streets,
// the tower square, quay, dock basin, bridge and the Bank Walk bank profile.
// Pure geometry shared by the terrain hooks and the art modules.
const {abs, min, max, hypot, sin, cos} = Math;
export const smooth = (a, b, x) => {const t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)};
export const mix = (a, b, t) => a + (b - a) * t;

// [points, half width, surface] — 'setts' are paved, 'earth' are trodden lanes.
export const STREETS = [
 {id: 'gate', pts: [[-50, 47], [-50, 39.5], [-41, 35], [-29, 29.6], [-17, 24.5], [-6, 22]], half: 2.9, surface: 'setts'},
 {id: 'north', pts: [[2, 8], [2.4, -2], [2, -14], [1.2, -30], [0, -44], [0, -58]], half: 2.4, surface: 'earth'},
 {id: 'dock', pts: [[10, 34], [18, 36.5], [26, 39], [31, 44], [32, 50.5]], half: 2.1, surface: 'earth'},
 {id: 'back', pts: [[-29.5, 29], [-29.8, 18], [-30.5, 6], [-37, 2.5], [-43, -3], [-50, -6]], half: 1.7, surface: 'earth'},
 {id: 'east', pts: [[15, 23.6], [30, 23.2], [30.5, 8], [27, 1], [18, -2.6], [6, -3]], half: 1.9, surface: 'earth'},
 {id: 'bankpath', pts: [[31, 44], [40, 49.5], [47, 55], [52, 62], [56, 70]], half: 1.4, surface: 'earth'},
 {id: 'tower', pts: [[0, 36], [0, 41.6]], half: 1.6, surface: 'setts'}
];
export const SQUARE = {u0: -18.5, u1: 16.5, v0: 6.5, v1: 40.5, r: 7};
export const QUAY = {u0: 7, u1: 42.5, v0: 50, v1: 55.6};
// Dock basin outline; the last two points reach into the river.
export const BASIN = [[14, 55.6], [38.3, 55.6], [38.3, 63.6], [33.7, 64.2], [31.6, 74.5], [12.5, 69.5]];
export const JETTIES = [{u: 26, v0: 54, v1: 64, half: .9}, {u: 36, v0: 54, v1: 63, half: .9}];
// The town pad. The upper town stands RISE metres above layout.py's datum
// (about 5 m above the branch): a scarp and stone revetment all round. Gate
// Street climbs to it from the gatehouse, which keeps the bridge's level, and
// the dock quarter is a lower terrace at the datum behind its own retaining
// wall, reached down the dock lane. Quest points and the quay keep their levels.
export const RISE = 3.5;
// Boundary of the low dock quarter: u > 7.5 and v beyond LOWV(u).
export const LOWV = u => u < 33 ? 39 : u < 35 ? mix(39, 36.5, (u - 33) / 2) : 36.5;
export const lowDist = (u, v) => min(u - 7.5, v - LOWV(u));   // > 0 inside the low quarter
const DOCKLANE = [[10, 34], [18, 36.5], [26, 39], [31, 44], [32, 50.5]];
export function upperAt(u, v) {
 const gate = smooth(5, 44, hypot(u + 50, (v - 44) * 1.1));
 let dock = 1 - smooth(-.45, .45, lowDist(u, v));
 const q = segDist(u, v, DOCKLANE);
 if (q.d < 3.8) dock = max(dock, (1 - smooth(3, 25, q.s)) * (1 - smooth(2.4, 3.8, q.d)));
 return gate * dock;
}
export const plateauAt = (u, v, datum) => datum + RISE * upperAt(u, v);
export const BRIDGE = {u: -50, v0: 45.6, v1: 76.6, half: 1.5, yN: 4.45, yS: 4.12};
export const NORTH_GATE = {u: 0, v: -46, gap: 4};
export const PALISADE = {v: -46, u0: -64, u1: 58};
// The full circuit. Runs with ramp: true stand on the earthen rampart with a
// ditch outside; the south face is the river revetment and its breastwork
// (water.js), the dock mouth the winter boom.
export const CIRCUIT = [
 {pts: [[-65.5, 48], [-65, 27], [-65, -46]], ramp: true},
 {pts: [[-64, -46], [58, -46]], ramp: true, gate: NORTH_GATE},
 {pts: [[58, -46], [57, 36.5]], ramp: true},
 {pts: [[57, 36.5], [50, 47], [42, 54.5], [38.6, 55.4]], ramp: false, postern: [44, 52.6]}
];
export const POSTERN = {u: 44, v: 52.6, gap: 1.7};
const CENTRE = [0, 10];
// Signed distance to the nearest rampart run (positive inside the town) and how
// much rampart and ditch apply there (faded at the ends and the north gate).
export function rampart(u, v) {
 let best = {d: 1e9, f: 0};
 for (const run of CIRCUIT) {
  if (!run.ramp) continue;
  for (let i = 1; i < run.pts.length; i++) {
   const [a, b] = run.pts[i - 1], [c, d] = run.pts[i];
   const x = c - a, y = d - b, L = hypot(x, y), t = ((u - a) * x + (v - b) * y) / (L * L);
   if (t < -.1 || t > 1.1) continue;
   const nx = -y / L, ny = x / L, side = Math.sign(nx * (CENTRE[0] - a) + ny * (CENTRE[1] - b));
   const dd = ((u - a) * nx + (v - b) * ny) * side;
   if (abs(dd) < abs(best.d)) {
    let f = 1;
    if (run.gate) f *= smooth(4.5, 7.5, abs(u - run.gate.u));
    best = {d: dd, f};
   }
  }
 }
 return best;
}
export function segDist(u, v, pts) {
 let best = 1e9, s = 0, bestS = 0;
 for (let i = 1; i < pts.length; i++) {
  const [a, b] = pts[i - 1], [c, d] = pts[i], x = c - a, y = d - b, L = x * x + y * y, t = max(0, min(1, ((u - a) * x + (v - b) * y) / L)), dd = hypot(u - a - x * t, v - b - y * t);
  if (dd < best) {best = dd; bestS = s + t * Math.sqrt(L)}
  s += Math.sqrt(L);
 }
 return {d: best, s: bestS};
}
// Signed distance to the rounded square (negative inside).
export function squareDist(u, v) {
 const {u0, u1, v0, v1, r} = SQUARE, cx = (u0 + u1) / 2, cy = (v0 + v1) / 2, hx = (u1 - u0) / 2 - r, hy = (v1 - v0) / 2 - r;
 const qx = abs(u - cx) - hx, qy = abs(v - cy) - hy;
 return hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - r;
}
// Street field: {d, street} distance outside the nearest street edge (negative inside).
export function streetDist(u, v) {
 let best = {d: squareDist(u, v), street: null, s: 0, surface: 'setts'};
 for (const st of STREETS) {const q = segDist(u, v, st.pts), d = q.d - st.half; if (d < best.d) best = {d, street: st, s: q.s, surface: st.surface}}
 return best;
}
export function inPoly(u, v, poly) {
 let inside = false;
 for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {const [a, b] = poly[i], [c, d] = poly[j]; if ((b > v) !== (d > v) && u < (c - a) * (v - b) / (d - b) + a) inside = !inside}
 return inside;
}
export function polyDist(u, v, poly) {
 let d = 1e9;
 for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) d = min(d, segDist(u, v, [poly[j], poly[i]]).d);
 return inPoly(u, v, poly) ? -d : d;
}
export const noise = (u, v) => .5 * sin(u * .37 + sin(v * .29)) * cos(v * .41 - u * .13) + .25 * sin(u * 1.3 + v * .9);
// Bridge deck height along v (town frame); a slight hump over the water.
export const deckY = v => mix(BRIDGE.yN, BRIDGE.yS, smooth(BRIDGE.v0 + 4, BRIDGE.v1 - 2, v)) + .22 * smooth(50, 60, v) * (1 - smooth(64, 74, v));
