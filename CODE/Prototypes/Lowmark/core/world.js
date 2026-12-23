// The shared world description on the client: regional heights, roads, rivers
// and the location registry. Every height, water level and floor the client
// draws or walks on is composed here from world.json plus location hooks, so no
// core file names a location.
import * as T from 'three';

const {sin, cos, abs, min, max, hypot, sqrt, floor} = Math;
export const smooth = (a, b, x) => {const k = max(0, min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k)};
export const mix = (a, b, t) => a + (b - a) * t;

// Seeded generator for core and location art. Never touches Whisperflow's R().
export function rng(seed) {
 let s = (seed * 2654435761) >>> 0 || 1;
 return (a = 0, b = 1) => {s = (Math.imul(1664525, s) + 1013904223) >>> 0; return a + (b - a) * s / 4294967296};
}

// Piecewise smoothstep knots [[station, value], ...].
export function knots(list) {
 if (list.length === 1) return () => list[0][1];
 return s => {
  if (s <= list[0][0]) return list[0][1];
  for (let i = 1; i < list.length; i++) if (s <= list[i][0]) return mix(list[i - 1][1], list[i][1], smooth(list[i - 1][0], list[i][0], s));
  return list.at(-1)[1];
 };
}

// Polyline with a coarse spatial hash.
export class Line {
 constructor(points, cell = 12) {
  this.p = points; this.cell = cell; this.s = [0]; this.map = new Map(); this.stamp = 0;
  for (let i = 1; i < points.length; i++) this.s.push(this.s[i - 1] + hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
  this.length = this.s.at(-1);
  this.cells = [Infinity, Infinity, -Infinity, -Infinity];   // occupied cell bounds
  for (const [a, b] of points) {const B = this.cells; B[0] = min(B[0], floor(a / cell) - 1); B[1] = min(B[1], floor(b / cell) - 1); B[2] = max(B[2], floor(a / cell) + 1); B[3] = max(B[3], floor(b / cell) + 1)}
  for (let i = 1; i < points.length; i++) {
   const [a, b] = points[i - 1], [c, d] = points[i];
   for (let x = floor(min(a, c) / cell) - 1; x <= floor(max(a, c) / cell) + 1; x++)
    for (let z = floor(min(b, d) / cell) - 1; z <= floor(max(b, d) / cell) + 1; z++) {
     const key = x * 100003 + z;
     if (!this.map.has(key)) this.map.set(key, []);
     this.map.get(key).push(i);
    }
  }
 }
 // Nearest point within `reach` (by cells). Cells are searched in rings out
 // from the query and the search stops once no unvisited segment can be
 // closer, so ground queries near a road or river cost a few cells, not 49.
 // Equal distances keep the lower segment index.
 near(x, z, reach = 30) {
  const r = Math.ceil(reach / this.cell), cx = floor(x / this.cell), cz = floor(z / this.cell), B = this.cells;
  if (cx + r < B[0] || cx - r > B[2] || cz + r < B[1] || cz - r > B[3]) return {d: Infinity, s: 0, side: 0, i: 0};
  const mark = this.mark ||= new Uint32Array(this.p.length), stamp = this.stamp = (this.stamp + 1) >>> 0 || 1;
  let bd = Infinity, bi = 0, bt = 0, bdx = 0, bdz = 0;
  for (let k = 0; k <= r; k++) {
   for (let ix = cx - k; ix <= cx + k; ix++) {
    const edge = ix === cx - k || ix === cx + k;
    for (let iz = cz - k; iz <= cz + k; iz += edge ? 1 : 2 * k) {
     const list = this.map.get(ix * 100003 + iz);
     if (list) for (const i of list) {
      if (mark[i] === stamp) continue; mark[i] = stamp;
      const [a, b] = this.p[i - 1], [c, d] = this.p[i], u = c - a, v = d - b, L = u * u + v * v;
      const t = max(0, min(1, ((x - a) * u + (z - b) * v) / L)), dx = x - a - u * t, dz = z - b - v * t, dd = hypot(dx, dz);
      if (dd < bd || dd === bd && i < bi) {bd = dd; bi = i; bt = t; bdx = dx; bdz = dz}
     }
     if (k === 0) break;
    }
   }
   if (bd <= k * this.cell) break;
  }
  if (bd === Infinity) return {d: Infinity, s: 0, side: 0, i: 0};
  const [a, b] = this.p[bi - 1], [c, d] = this.p[bi], u = c - a, v = d - b;
  return {d: bd, s: this.s[bi - 1] + bt * sqrt(u * u + v * v), side: Math.sign(u * bdz - v * bdx), i: bi};
 }
 at(s) {
  let lo = 1, hi = this.s.length - 1;
  while (lo < hi) {const m = (lo + hi) >> 1; if (this.s[m] < s) lo = m + 1; else hi = m}
  const i = lo, t = max(0, min(1, (s - this.s[i - 1]) / (this.s[i] - this.s[i - 1] || 1))), [a, b] = this.p[i - 1], [c, d] = this.p[i];
  const L = hypot(c - a, d - b) || 1;
  return {x: a + (c - a) * t, z: b + (d - b) * t, dx: (c - a) / L, dz: (d - b) / L};
 }
}

// Location-local frame: u, v metres; angle as in layout/build.py.
export class Frame {
 constructor({origin, angle}) {this.ox = origin[0]; this.oz = origin[1]; this.a = angle; this.c = cos(angle); this.s = sin(angle)}
 world(u, v) {return [this.ox + u * this.c - v * this.s, this.oz + u * this.s + v * this.c]}
 local(x, z) {const dx = x - this.ox, dz = z - this.oz; return [dx * this.c + dz * this.s, -dx * this.s + dz * this.c]}
 // A group whose children are placed in (u, y, v).
 group(name) {const g = new T.Group(); g.name = name; g.position.set(this.ox, 0, this.oz); g.rotation.y = -this.a; return g}
}

export async function loadWorld(base = '') {
 const json = await (await fetch(base + '/world.json')).json();
 const heights = new Float32Array(await (await fetch(base + '/world.bin')).arrayBuffer());
 const G = json.grid, K = json.frame.K;
 // Regional heights, bicubic so the 8 m grid never shows as creases.
 function regional(x, z) {
  const e = 2342 + (x + z) * K, n = 282 + (x - z) * K;
  let c = e / G.step - G.col0, r = n / G.step - G.row0;
  c = max(0, min(c, G.cols - 1.001)); r = max(0, min(r, G.rows - 1.001));
  const i = c | 0, j = r | 0, s = c - i, t = r - j;
  const at = (a, b) => heights[max(0, min(G.cols - 1, a)) + max(0, min(G.rows - 1, b)) * G.cols];
  const cr = (p0, p1, p2, p3, x) => p1 + .5 * x * (p2 - p0 + x * (2 * p0 - 5 * p1 + 4 * p2 - p3 + x * (3 * (p1 - p2) + p3 - p0)));
  const row = b => cr(at(i - 1, b), at(i, b), at(i + 1, b), at(i + 2, b), s);
  return cr(row(j - 1), row(j), row(j + 1), row(j + 2), t) - G.datum;
 }
 const rivers = json.rivers.map(r => ({id: r.id, line: new Line(r.line, 16), half: knots(r.half), level: knots(r.level), silt: r.silt}));
 const routes = json.routes.map(r => ({...r, line: new Line(r.line, 10)}));
 const roads = routes.filter(r => r.kind === 'road');
 const defs = json.locations;
 return {json, K, regional, rivers, routes, roads, defs};
}

// Composition of ground, water and floors from the world plus location hooks.
// Hooks (all optional) on a location instance:
//   surface(x,z) -> {h, w}   own terrain with blend weight (w = 1: draws its own ground)
//   grade(x,z,base) -> h      shaping inside its area
//   water(x,z) -> level | -Infinity
//   seat(x,z) -> y | undefined   walk floors (decks, ferries, sheds)
//   shade(x,z,h,color)        ground colour
//   wild(x,z) -> false        no wild vegetation here
export function compose(W) {
 const L = [];             // location instances in registry order
 const inArea = (loc, x, z, pad = 0) => {const [u, v] = loc.frame.local(x, z), a = loc.def.area; return u > a[0] - pad && u < a[2] + pad && v > a[1] - pad && v < a[3] + pad};
 // Ground, shade, grade and location hooks ask the river about the same point
 // several times over; a small exact-match cache answers the repeats.
 const RC = 4096, rcX = new Float64Array(RC).fill(NaN), rcZ = new Float64Array(RC), rcV = new Array(RC);
 function river(x, z) {
  const h = (Math.imul((x * 4096) | 0, 73856093) ^ Math.imul((z * 4096) | 0, 19349663)) & (RC - 1);
  if (rcX[h] === x && rcZ[h] === z) return rcV[h];
  const out = riverAt(x, z); rcX[h] = x; rcZ[h] = z; rcV[h] = out; return out;
 }
 function riverAt(x, z) {
  let best = null, key = Infinity;
  for (const r of W.rivers) {
   const n = r.line.near(x, z, 40);
   if (n.d === Infinity) continue;
   const h = r.half(n.s), k = n.d - h;
   if (k < key) {key = k; best = {d: n.d, s: n.s, half: h, level: r.level(n.s), side: n.side, id: r.id, silt: r.silt}}
  }
  return best || {d: Infinity, s: 0, half: 0, level: -Infinity, side: 0, id: ''};
 }
 function raw(x, z) {
  let base = W.regional(x, z);
  const r = river(x, z);
  if (r.d < r.half + 14) {
   if (r.d < r.half) base = min(base, r.level - .25 - 1.15 * (1 - (r.d / r.half) ** 2));
   else base = max(mix(r.level + .22, base, smooth(r.half, r.half + 12, r.d)), mix(r.level - .4, base, smooth(r.half, r.half + 4, r.d)));
  }
  for (const loc of L) if (loc.grade && inArea(loc, x, z, 16)) base = loc.grade(x, z, base);
  return base;
 }
 function surfaced(x, z, base) {
  for (const loc of L) if (loc.surface) {const s = loc.surface(x, z); if (s && s.w > 0) base = mix(base, s.h, s.w)}
  return base;
 }
 // Road profiles: the surfaced ground along the centreline, smoothed along the road.
 const profiles = new Map();
 function profile(road) {
  let out = profiles.get(road.id);
  if (out) return out;
  const n = Math.ceil(road.line.length) + 1, h = new Float32Array(n); out = new Float32Array(n);
  for (let s = 0; s < n; s++) {const p = road.line.at(s); h[s] = surfaced(p.x, p.z, raw(p.x, p.z))}
  for (let s = 0; s < n; s++) {let a = 0, c = 0; for (let k = -9; k <= 9; k++) {const q = s + k; if (q < 0 || q >= n) continue; const w = 1 - abs(k) / 10; a += h[q] * w; c += w} out[s] = a / c}
  profiles.set(road.id, out); return out;
 }
 const roadY = (road, s) => {const p = profile(road); return p[max(0, min(p.length - 1, Math.round(s)))]};
 function nearRoad(x, z, reach = 8) {
  let best = {d: Infinity, s: 0, side: 0, road: null};
  for (const road of W.roads) {const n = road.line.near(x, z, reach); if (n.d < best.d) best = {...n, road}}
  return best;
 }
 function solid(x, z) {for (const loc of L) if (loc.surface) {const s = loc.surface(x, z); if (s && s.w >= 1) return true} return false}
 function ground(x, z) {
  let own = 0, ownH = 0;
  for (const loc of L) if (loc.surface) {const s = loc.surface(x, z); if (s && s.w > 0) {own = s.w; ownH = s.h; if (own >= 1) return ownH}}
  let base = raw(x, z);
  const r = nearRoad(x, z, 8);
  if (r.d < 7) base = mix(roadY(r.road, r.s), base, smooth(2.4, 6.5, r.d));
  return own > 0 ? mix(base, ownH, own) : base;
 }
 function water(x, z) {
  let w = -Infinity;
  const r = river(x, z);
  if (r.d < r.half + 2) w = r.level;
  for (const loc of L) if (loc.water && inArea(loc, x, z)) w = max(w, loc.water(x, z));
  return w;
 }
 function seat(x, z) {
  for (const loc of L) if (loc.seat) {const y = loc.seat(x, z); if (y !== undefined) return y}
  return ground(x, z);
 }
 function wild(x, z) {
  for (const loc of L) if (loc.wild && inArea(loc, x, z, 4) && loc.wild(x, z) === false) return false;
  return true;
 }
 function at(x, z) {for (const loc of L) if (inArea(loc, x, z)) return loc; return null}
 const owner = new Map();
 for (const def of W.defs) for (const id of Object.keys(def.points || {})) owner.set(id, def.id);
 return {locations: L, river, raw, ground, water, seat, solid, wild, nearRoad, roadY, at, inArea, owner, regional: W.regional, rivers: W.rivers, routes: W.routes, roads: W.roads};
}
