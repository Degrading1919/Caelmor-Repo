// Regional ground, road, river connector, ferry and location residency for the
// connected Whisperflow-Brookhollow trial. Landing-local metres throughout.
// The Whisperflow panel keeps its own terrain and art; everything outside the
// panel rectangle comes from the regional composite through ground().
import * as T from 'three';
import plan from './plan.js';
import {H} from './land.js';
import {verge} from './verge.js';
import {brookhollow} from './town.js';

const {sin, cos, abs, min, max, hypot, sqrt, floor, PI} = Math;
export const K = plan.frame.K;
const [TX, TZ] = plan.frame.town;
export const toTown = (x, z) => [(x - TX + z - TZ) * K, (z - TZ - x + TX) * K];
export const fromTown = (u, v) => [TX + (u - v) * K, TZ + (u + v) * K];
export const smooth = (a, b, x) => {const k = max(0, min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k)};
const mix = (a, b, t) => a + (b - a) * t;

// Seeded generator local to this trial. Never touch Whisperflow's shared R().
export function rng(seed) {
 let s = (seed * 2654435761) >>> 0 || 1;
 return (a = 0, b = 1) => {s = (Math.imul(1664525, s) + 1013904223) >>> 0; return a + (b - a) * s / 4294967296};
}

// ---- Regional heights ----------------------------------------------------
const G = plan.grid;
const heights = new Float32Array(await (await fetch('./vale.bin')).arrayBuffer());
function regional(x, z) {
 const e = 2342 + (x + z) * K, n = 282 + (x - z) * K;
 let c = e / G.step - G.col0, r = n / G.step - G.row0;
 c = max(0, min(c, G.cols - 1.001)); r = max(0, min(r, G.rows - 1.001));
 // Bicubic (Catmull-Rom) so the 8 m grid never shows as lit creases at 45 degrees.
 const i = c | 0, j = r | 0, s = c - i, t = r - j;
 const at = (a, b) => heights[max(0, min(G.cols - 1, a)) + max(0, min(G.rows - 1, b)) * G.cols];
 const cr = (p0, p1, p2, p3, x) => p1 + .5 * x * (p2 - p0 + x * (2 * p0 - 5 * p1 + 4 * p2 - p3 + x * (3 * (p1 - p2) + p3 - p0)));
 const row = b => cr(at(i - 1, b), at(i, b), at(i + 1, b), at(i + 2, b), s);
 return cr(row(j - 1), row(j), row(j + 1), row(j + 2), t) - G.datum;
}

// ---- Polylines with a coarse spatial hash --------------------------------
class Line {
 constructor(points, cell = 12) {
  this.p = points; this.cell = cell; this.s = [0]; this.map = new Map();
  for (let i = 1; i < points.length; i++) this.s.push(this.s[i - 1] + hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
  this.length = this.s.at(-1);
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
 // Nearest point within reach (metres). Returns distance, station and side.
 near(x, z, reach = 30) {
  let best = {d: Infinity, s: 0, side: 0, i: 0};
  const r = Math.ceil(reach / this.cell), cx = floor(x / this.cell), cz = floor(z / this.cell), seen = new Set();
  for (let ix = cx - r; ix <= cx + r; ix++) for (let iz = cz - r; iz <= cz + r; iz++) {
   const list = this.map.get(ix * 100003 + iz);
   if (!list) continue;
   for (const i of list) {
    if (seen.has(i)) continue; seen.add(i);
    const [a, b] = this.p[i - 1], [c, d] = this.p[i], u = c - a, v = d - b, L = u * u + v * v;
    const t = max(0, min(1, ((x - a) * u + (z - b) * v) / L)), dx = x - a - u * t, dz = z - b - v * t, dd = hypot(dx, dz);
    if (dd < best.d) best = {d: dd, s: this.s[i - 1] + t * sqrt(L), side: Math.sign(u * dz - v * dx), i};
   }
  }
  return best;
 }
 at(s) {
  let i = 1; while (i < this.s.length - 1 && this.s[i] < s) i++;
  const t = max(0, min(1, (s - this.s[i - 1]) / (this.s[i] - this.s[i - 1] || 1))), [a, b] = this.p[i - 1], [c, d] = this.p[i];
  const L = hypot(c - a, d - b) || 1;
  return {x: a + (c - a) * t, z: b + (d - b) * t, dx: (c - a) / L, dz: (d - b) / L};
 }
}
export const road = new Line(plan.road, 10);
const ferry = plan.ferry;
const riverDown = new Line(plan.river[0], 16), riverUp = new Line(plan.river[1], 16);
// Half width and water surface along each connector. Narrow art edge, wide lower reach.
const halfDown = s => mix(2.4, 13.5, smooth(0, 110, s));
const halfUp = s => mix(5.9, 8.5, smooth(0, 60, s));
const levelDown = s => -.05 * smooth(0, 460, s) - .08 * smooth(460, 700, s);
export function river(x, z) {
 const a = riverDown.near(x, z, 40), b = riverUp.near(x, z, 40);
 if (a.d - halfDown(a.s) <= b.d - halfUp(b.s)) return {d: a.d, s: a.s, half: halfDown(a.s), level: levelDown(a.s), side: a.side, down: true};
 return {d: b.d, s: b.s, half: halfUp(b.s), level: 0, side: b.side, down: false};
}

// ---- Panel rectangle -----------------------------------------------------
export const PANEL = {x: 123, z0: -98, z1: 98};
export function outside(x, z) {
 const dx = abs(x) - PANEL.x, dz = max(PANEL.z0 - z, z - PANEL.z1);
 if (dx <= 0 && dz <= 0) return 0;
 return hypot(max(0, dx), max(0, dz));
}

// ---- Brookhollow grading (town frame) -------------------------------------
export const STREET = 1.45, LANES = -.27, FLOOD = -.05;
function noise(x, z) {return .5 * sin(x * .37 + sin(z * .29)) * cos(z * .41 - x * .13) + .25 * sin(x * 1.3 + z * .9)}
export function townGrade(u, v, base) {
 const edge = max(abs(u) - 96, -74 - v, v - 96);
 const w = 1 - smooth(0, 14, edge);
 if (w <= 0) return base;
 let h;
 if (v < -6) h = max(STREET + (-6 - v) * .032, mix(STREET + (-6 - v) * .032, base, .35)) + .05 * noise(u, v);
 else if (v < 22) h = STREET + .03 * noise(u * .7, v);
 else if (v < 58.5) h = LANES + .05 * noise(u, v);
 else if (v < 61.5) h = mix(LANES + .05, -1.1, smooth(59, 62, v));
 else h = -1.25 - .45 * smooth(62, 76, v);
 // Central slip descends from the street into the flood.
 if (v > 4 && v < 30 && abs(u) < 13) {
  const t = smooth(6, 26, v), k = 1 - smooth(10.5, 13, abs(u));
  h = mix(h, mix(STREET, LANES - .03, t), k);
 }
 // Lane stairs through the revetment (presentation follows town.js).
 for (const c of [-50.5, -27.5, 23.75]) {
  if (abs(u - c) < 1.6 && v > 18 && v < 27) h = mix(h, mix(STREET, LANES, smooth(19.5, 25.5, v)), 1 - smooth(1.1, 1.6, abs(u - c)));
 }
 // Reed margin shallows and the far east bank.
 if (u > 17 && v > 54) h = mix(h, -.42 + .1 * noise(u, v) - .55 * smooth(66, 72, v), smooth(17, 22, u));
 return mix(base, h, w);
}

// ---- Continuous ground -----------------------------------------------------
function raw(x, z) {
 let base = regional(x, z);
 const r = river(x, z);
 if (r.d < r.half + 14) {
  if (r.d < r.half) base = min(base, r.level - .25 - 1.15 * (1 - (r.d / r.half) ** 2));
  else base = max(mix(r.level + .22, base, smooth(r.half, r.half + 12, r.d)), mix(r.level - .4, base, smooth(r.half, r.half + 4, r.d)));
 }
 const [u, v] = toTown(x, z);
 if (u > -120 && u < 120 && v > -100 && v < 120) base = townGrade(u, v, base);
 return base;
}
// Road profile: raw ground along the centreline, smoothed along the road.
const profile = (() => {
 const n = Math.ceil(road.length) + 1, h = new Float32Array(n), out = new Float32Array(n);
 for (let s = 0; s < n; s++) {const p = road.at(s); const o = outside(p.x, p.z); h[s] = o <= 0 ? H(p.x, p.z) : mix(H(p.x, p.z), raw(p.x, p.z), smooth(0, 24, o))}
 for (let s = 0; s < n; s++) {let a = 0, c = 0; for (let k = -9; k <= 9; k++) {const q = s + k; if (q < 0 || q >= n) continue; const w = 1 - abs(k) / 10; a += h[q] * w; c += w} out[s] = a / c}
 return out;
})();
export const roadY = s => profile[max(0, min(profile.length - 1, Math.round(s)))];
export function ground(x, z) {
 const o = outside(x, z);
 if (o <= 0) return H(x, z);
 let base = raw(x, z);
 const r = road.near(x, z, 8);
 if (r.d < 7) base = mix(roadY(r.s) - .04 * smooth(1.2, 2.2, r.d) * 0, base, smooth(2.4, 6.5, r.d));
 return o >= 24 ? base : mix(H(x, z), base, smooth(0, 24, o));
}
export function water(x, z) {
 const r = river(x, z);
 if (r.d < r.half + 2) return r.level;
 const [u, v] = toTown(x, z);
 if (abs(u) < 100 && v > 20 && v < 110) return FLOOD;
 return -Infinity;
}
// Ferry lane, for presentation. The host decides whether a player may use it.
export const onFerry = (x, z) => abs(x - ferry[0][0]) < 1.5 && z > ferry[0][1] - .3 && z < ferry[1][1] + .2;
export function project(x, z) {const [u, v] = toTown(x, z); return {u, v}}

// ---- Shared materials ------------------------------------------------------
function paint(n, fn) {
 const c = document.createElement('canvas'); c.width = c.height = n; fn(c.getContext('2d'), n);
 const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
}
let shared;
export function materials() {
 if (shared) return shared;
 const r = rng(77);
 const grit = paint(512, (c, n) => {
  c.fillStyle = '#dfdad0'; c.fillRect(0, 0, n, n);
  for (let i = 0; i < 30000; i++) {
   const x = r(0, n), y = r(0, n), w = i < 700 ? r(3, 16) : r(.5, 3);
   c.fillStyle = r() < .45 ? '#372c20' : '#fffef4'; c.globalAlpha = r(.04, i < 700 ? .095 : .33); c.fillRect(x, y, w, w * r(.3, 1));
  }
 });
 const ground = new T.MeshStandardMaterial({vertexColors: true, map: grit, roughness: .96});
 ground.name = 'Lowmark regional ground';
 const ruts = paint(512, (c, n) => {
  c.clearRect(0, 0, n, n);
  const g = c.createLinearGradient(0, 0, n, 0);
  for (const [s, a] of [[0, 0], [.13, .55], [.25, .9], [.5, .82], [.75, .9], [.87, .55], [1, 0]]) g.addColorStop(s, `rgba(116,92,66,${a})`);
  c.fillStyle = g; c.fillRect(0, 0, n, n);
  for (const x of [.33, .67]) for (let i = 0; i < 5; i++) {c.globalAlpha = .1 + i * .03; c.fillStyle = '#2f2016'; c.fillRect(n * x - (14 - i * 2.6), 0, 2 * (14 - i * 2.6), n)}
  c.globalAlpha = 1;
  for (let i = 0; i < 9000; i++) {
   const x = r(.06, .94) * n, y = r(0, n), s = r(.6, i < 500 ? 4.2 : 2.2);
   c.globalAlpha = r(.15, .7) * (1 - abs(x / n - .5) * 1.6);
   c.fillStyle = r() < .5 ? '#4a3726' : r() < .5 ? '#cbb898' : '#8f8064';
   c.beginPath(); c.ellipse(x, y, s, s * r(.4, .9), r(0, 3), 0, 6.3); c.fill();
  }
  // A few shallow puddles sitting in the ruts, dark rimmed with a dull sky sheen.
  for (let i = 0; i < 0; i++) {
   const x = (r() < .5 ? .33 : .67) * n + r(-6, 6), y = r(0, n), w = r(9, 20);
   c.globalAlpha = .45; c.fillStyle = '#2e261d'; c.beginPath(); c.ellipse(x, y, w * .55, w * 1.6, 0, 0, 6.3); c.fill();
   c.globalAlpha = .28; c.fillStyle = '#8c989a'; c.beginPath(); c.ellipse(x, y - 2, w * .35, w * 1.2, 0, 0, 6.3); c.fill();
  }
 });
 ruts.wrapS = T.ClampToEdgeWrapping;
 const track = new T.MeshStandardMaterial({map: ruts, transparent: true, depthWrite: false, roughness: .9, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
 track.name = 'Brookhollow road ruts';
 const clip = {value: 0};
 shared = {grit, ground, track, clip, rng};
 return shared;
}

// ---- Water ---------------------------------------------------------------
export function waterMaterial(time, silt = .3) {
 const m = new T.ShaderMaterial({transparent: true, depthWrite: false, fog: true,
  uniforms: T.UniformsUtils.merge([T.UniformsLib.fog, {time: {value: 0}, silt: {value: silt}, sky: {value: new T.Color(0xb9cdd2)}}]),
  vertexShader: `varying vec3 wp;varying float edge;
  #include <fog_pars_vertex>
  void main(){wp=(modelMatrix*vec4(position,1.)).xyz;edge=uv.x;vec4 mvPosition=viewMatrix*vec4(wp,1.);gl_Position=projectionMatrix*mvPosition;
  #include <fog_vertex>
  }`,
  fragmentShader: `varying vec3 wp;varying float edge;uniform float time;uniform float silt;uniform vec3 sky;
  #include <fog_pars_fragment>
  float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
  void main(){
   vec2 p=wp.xz;float t=time;
   vec2 a=p*vec2(1.1,1.6)+vec2(t*.35,t*.2);a+=n(p*.5+t*.1)*2.;
   float b=n(a)+.54*n(a*2.34+t*.23)+.34*n(a*4.7);
   float f=pow(1.-abs(normalize(cameraPosition-wp).y),3.);
   vec3 deep=mix(vec3(.075,.14,.142),vec3(.06,.118,.15),smoothstep(.4,3.,edge));
   vec3 mud=mix(vec3(.15,.125,.07),vec3(.05,.068,.047),smoothstep(.3,2.4,edge));
   deep=mix(deep,mud,silt);
   vec3 col=mix(deep,sky*.78,(.18+f*.5)*(1.-.62*silt))*(.66+b*.45*(1.-.4*silt));
   float flash=smoothstep(1.3+.18*silt,1.62+.1*silt,b)*(.35+.6*n(p*.8+t*.1));
   col+=vec3(.7,.8,.85)*flash*(.25+.5*smoothstep(.5,3.,edge))*(1.-.6*silt);
   gl_FragColor=vec4(col,smoothstep(0.,.45,edge)*(.34+.62*smoothstep(.2,2.2,edge))*(1.-.12*silt));
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   #include <fog_fragment>
  }`});
 m.uniforms.time = time; m.name = 'Lowmark river and flood water';
 return m;
}

// ---- Terrain tiles -------------------------------------------------------
const TILE = 41, X0 = -123, Z0 = 98;
const C = (k, s = 1) => new T.Color(k).multiplyScalar(s);
const grassA = C(0x7a8035), grassB = C(0xa9a14d), grassC = C(0x66733a), mud = C(0x7a6a55), dirt = C(0x9a8166), wet = C(0x4f5048), plough = C(0x6e5841), stubble = C(0xb9a466);
function shade(x, z, h, out) {
 const a = sin(.53 * x + .42 * z) * .38 + cos(.91 * z) * .3 + sin(x * 1.12 + z * .52) * .32, q = .5 + .25 * sin(x * .07 + sin(z * .05)) + .25 * sin(z * .11 - x * .043);
 out.copy(grassC).lerp(grassA, .5 + .4 * a).lerp(grassB, max(0, q - .45) * 1.2);
 // Strip fields on the inside of the bend, between the road and the river.
 const [u, v] = toTown(x, z);
 const rd = road.near(x, z, 30), rv = river(x, z);
 if (rd.d > 9 && rv.d > rv.half + 14 && u < -105 && u > -330 && rd.side < 0) {
  const strip = floor((u * .8 + v * .6) / 11), k = (strip * 7919 >>> 0) % 4;
  if (k === 0 || k === 2) {const f = .5 + .5 * sin((u * .6 - v * .8) * 2.6); out.lerp(plough, .55 + .2 * f)}
  else if (k === 1) out.lerp(stubble, .5);
 }
 if (rd.d < 6) out.lerp(dirt, (1 - smooth(1.6, 5.5, rd.d + .6 * a)) * .85);
 if (rv.d < rv.half + 5) out.lerp(mud, 1 - smooth(rv.half - 1, rv.half + 5, rv.d));
 if (h < rv.level + .1 && rv.d < rv.half + 3) out.lerp(wet, .6);
 out.multiplyScalar(.86 + a * .12);
 return out;
}
function* buildTile(i, j, near) {
 const n = near ? 28 : 10, step = TILE / n, x0 = X0 + i * TILE, z0 = Z0 + j * TILE;
 const pos = [], col = [], uv = [], idx = [], c = new T.Color();
 const inside = (x, z) => abs(x) < PANEL.x - .01 && z > PANEL.z0 + .01 && z < PANEL.z1 - .01;
 for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) {
  const x = x0 + a * step, z = z0 + b * step, h = ground(x, z);
  pos.push(x, h, z); shade(x, z, h, c); col.push(c.r, c.g, c.b); uv.push(x / 4, z / 4);
  if (a === n && b % 7 === 6) yield;
 }
 for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) {
  const k = a + b * (n + 1), cx = x0 + (a + .5) * step, cz = z0 + (b + .5) * step;
  if (inside(cx, cz)) continue;
  idx.push(k, k + n + 1, k + 1, k + 1, k + n + 1, k + n + 2);
 }
 if (!idx.length) return null;
 // Skirts hide LOD and panel-edge cracks.
 const ring = [];
 for (let a = 0; a <= n; a++) ring.push(a);
 for (let b = 1; b <= n; b++) ring.push(n + b * (n + 1));
 for (let a = n - 1; a >= 0; a--) ring.push(a + n * (n + 1));
 for (let b = n - 1; b >= 0; b--) ring.push(b * (n + 1));
 // Normals come from the surface alone (skirts would bend the edge normals),
 // using the full grid so neighbouring tiles agree along their shared edge.
 const nrm = [];
 for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) {
  const x = x0 + a * step, z = z0 + b * step, e = step * .5;
  const dx = ground(x + e, z) - ground(x - e, z), dz = ground(x, z + e) - ground(x, z - e), l = hypot(dx, 2 * e, dz);
  nrm.push(-dx / l, 2 * e / l, -dz / l);
  if (a === n && b % 9 === 8) yield;
 }
 const base = pos.length / 3;
 for (const k of ring) {pos.push(pos[k * 3], pos[k * 3 + 1] - .7, pos[k * 3 + 2]); col.push(col[k * 3] * .7, col[k * 3 + 1] * .7, col[k * 3 + 2] * .7); uv.push(uv[k * 2], uv[k * 2 + 1]); nrm.push(nrm[k * 3], nrm[k * 3 + 1], nrm[k * 3 + 2])}
 for (let q = 0; q < ring.length - 1; q++) idx.push(ring[q], base + q, ring[q + 1], ring[q + 1], base + q, base + q + 1);
 const g = new T.BufferGeometry();
 g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
 g.setAttribute('normal', new T.Float32BufferAttribute(nrm, 3)); g.setIndex(idx); g.computeBoundingSphere();
 const m = new T.Mesh(g, materials().ground); m.receiveShadow = true; m.name = `Lowmark tile ${i},${j}${near ? '' : ' far'}`;
 return m;
}

// ---- Road decal, water ribbons and ferry -----------------------------------
function track() {
 const pos = [], uv = [], idx = [], W = 2.3;
 const n = Math.ceil(road.length / .8);
 for (let k = 0; k <= n; k++) {
  const s = k * road.length / n, p = road.at(s), wob = .18 * sin(s * .07) + .08 * sin(s * .23);
  for (let a = 0; a <= 6; a++) {
   const t = a / 6 * 2 - 1, w = W * (1 + .12 * sin(s * .11 + a)), x = p.x - p.dz * (t * w + wob), z = p.z + p.dx * (t * w + wob);
   pos.push(x, ground(x, z) + .035, z); uv.push(a / 6, s / 5.2);
  }
 }
 for (let k = 0; k < n; k++) for (let a = 0; a < 6; a++) {const q = k * 7 + a; idx.push(q, q + 1, q + 7, q + 1, q + 8, q + 7)}
 const g = new T.BufferGeometry();
 g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
 const m = new T.Mesh(g, materials().track); m.receiveShadow = true; m.renderOrder = 2; m.name = 'Brookhollow road'; return m;
}
// Puddles: a few irregular pools in the ruts, more in hollows and near the town.
function puddles() {
 const r = rng(313), pos = [], uv = [], idx = [];
 const tex = paint(128, (c, n) => {c.clearRect(0, 0, n, n); for (let k = 0; k < 5; k++) {const g = c.createRadialGradient(64 + r(-18, 18), 64 + r(-10, 10), 4, 64, 64, 50); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.7, 'rgba(255,255,255,.85)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.beginPath(); c.ellipse(64 + r(-16, 16), 64 + r(-8, 8), r(26, 44), r(14, 26), r(-.3, .3), 0, 6.3); c.fill()}});
 tex.wrapS = tex.wrapT = T.ClampToEdgeWrapping;
 for (let s = 3; s < road.length - 2; s += r(4, 16)) {
  const p = road.at(s), y0 = roadY(s), hollow = y0 < (roadY(s - 12) + roadY(s + 12)) / 2 - .02;
  if (!hollow && r() > .35 + .4 * smooth(220, 290, s)) continue;
  const side = r() < .5 ? -.75 : .75, L = r(.35, 1.1), W = r(.28, .55), a = p.dx, b = p.dz, cx = p.x - b * side, cz = p.z + a * side;
  const k = pos.length / 3;
  for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {const x = cx + a * L * i - b * W * j, z = cz + b * L * i + a * W * j; pos.push(x, ground(x, z) + .05, z); uv.push((i + 1) / 2, (j + 1) / 2)}
  idx.push(k, k + 2, k + 1, k, k + 3, k + 2);
 }
 const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
 const m = new T.MeshStandardMaterial({color: 0x30302a, alphaMap: tex, transparent: true, opacity: .82, roughness: .12, metalness: .1, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3});
 const o = new T.Mesh(g, m); o.renderOrder = 3; o.name = 'Road puddles'; return o;
}
function ribbon(line, half, level, from, mat) {
 const pos = [], uv = [], idx = [];
 const n = Math.ceil((line.length - from) / 2);
 for (let k = 0; k <= n; k++) {
  const s = from + k * (line.length - from) / n, p = line.at(s), w = half(s) + 1.2;
  for (let a = 0; a <= 8; a++) {const t = a / 8 * 2 - 1; pos.push(p.x - p.dz * t * w, level(s), p.z + p.dx * t * w); uv.push(w * (1 - abs(t)), 0)}
 }
 for (let k = 0; k < n; k++) for (let a = 0; a < 8; a++) {const q = k * 9 + a; idx.push(q, q + 9, q + 1, q + 1, q + 9, q + 10)}
 const g = new T.BufferGeometry();
 g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
 const m = new T.Mesh(g, mat); m.renderOrder = 1; return m;
}
function ferryFlat(make) {
 const g = new T.Group(), wood = new T.MeshLambertMaterial({color: 0x7a5a3d}), dark = new T.MeshLambertMaterial({color: 0x3d2e22}), rope = new T.MeshLambertMaterial({color: 0xbfa070});
 const deck = new T.Mesh(new T.BoxGeometry(2.7, .16, 5.6), wood); deck.position.y = .46; g.add(deck);
 for (let i = -6; i <= 6; i++) {const b = new T.Mesh(new T.BoxGeometry(2.72, .025, .05), dark); b.position.set(0, .545, i * .43); g.add(b)}
 for (const s of [-1, 1]) {
  const side = new T.Mesh(new T.BoxGeometry(.18, .38, 5.8), dark); side.position.set(s * 1.36, .38, 0); g.add(side);
  for (const z of [-2.4, 0, 2.4]) {const p = new T.Mesh(new T.CylinderGeometry(.05, .05, .9, 6), wood); p.position.set(s * 1.28, .95, z); g.add(p)}
  const rail = new T.Mesh(new T.CylinderGeometry(.035, .035, 5, 6), rope); rail.rotation.x = PI / 2; rail.position.set(s * 1.28, 1.32, 0); g.add(rail);
 }
 const sheave = new T.Mesh(new T.CylinderGeometry(.22, .22, .12, 12), dark); sheave.rotation.z = PI / 2; sheave.position.set(1.36, 1.62, 0); g.add(sheave);
 g.traverse(o => {if (o.isMesh) {o.castShadow = true; o.receiveShadow = true}});
 g.name = "Maelin's ferry"; return g;
}

// ---- Residency ---------------------------------------------------------------
// Three tiers: resident (drawn), parked (CPU geometry retained, GPU buffers
// released) and cold (discarded). Work is time-sliced so a crossing never stalls.
export class Residency {
 constructor(renderer) {this.r = renderer; this.log = []; this.queue = []; this.busy = 0; this.stats = {built: 0, freed: 0, parked: 0, uploads: 0, buildMs: 0, worstSliceMs: 0}}
 // Parking releases vertex and index buffers only. Textures stay: they are few
 // and shared between locations.
 freeGPU(obj) {let bytes = 0; obj.traverse(o => {if (o.geometry) {for (const a of Object.values(o.geometry.attributes)) bytes += a.array.byteLength; if (o.geometry.index) bytes += o.geometry.index.array.byteLength; o.geometry.dispose()}}); this.stats.parked++; this.stats.parkedMB = +(bytes / 1048576).toFixed(1)}
 destroy(obj) {obj.traverse(o => {if (o.geometry) o.geometry.dispose(); if (o.material && o.userData.ownMaterial) for (const m of [].concat(o.material)) m.dispose()}); obj.removeFromParent(); this.stats.freed++}
 event(kind, name, ms = 0) {this.log.push({t: Math.round(performance.now()), kind, name, ms: +ms.toFixed(2)}); if (this.log.length > 4000) this.log.shift()}
 // Run queued generator jobs for up to budget ms this frame.
 pump(budget = 5) {
  const start = performance.now();
  while (this.queue.length && performance.now() - start < budget) {
   const job = this.queue[0], t0 = performance.now();
   const step = job.it.next();
   const dt = performance.now() - t0; job.ms += dt; this.stats.worstSliceMs = max(this.stats.worstSliceMs, dt);
   if (step.done) {this.queue.shift(); this.stats.built++; this.stats.buildMs += job.ms; this.event('built', job.name, job.ms); job.done?.(step.value)}
  }
  return performance.now() - start;
 }
 add(name, it, done) {this.queue.push({name, it, done, ms: 0})}
 cancel(name) {this.queue = this.queue.filter(j => j.name !== name)}
}

// ---- Places for the Explore menu and E key outside the panel ---------------
const SPOTS = [
 ['Ferry slip', 4.6, 26.4, 'Maelin\'s rope ferry lands here when the true post reads clear.'],
 ['Brookhollow road', -14, 52, 'Cart road over the inside of the bend. Hedges, strip fields and the river beyond the willows.'],
 ['Field gate', 18, 168, 'A tally-notched gate post. The low strips flooded last spring; the high ones are in stubble.'],
 ['Brookhollow gate', ...fromTown(-86, 9.5), 'The high street begins at a chalked wayside post. Smoke from the shelter kitchen.'],
 ['Flood shelter', ...fromTown(0, -1), 'The old grain warehouse. Chalked flood lines on the wall, oldest highest. Tonight\'s is lower.'],
 ['High street', ...fromTown(-36, 4), 'Jettied fronts, lime render, the glass shop\'s bowls in the window. NO RIVERGLASS FOR CELLARS.'],
 ['The slip', ...fromTown(0, 17), 'The river has climbed the slip. A chair floats upright in the lane below.'],
 ['Low lanes', ...fromTown(-4, 38), 'Chalked rings on every door: searched, empty, everyone out.'],
 ['Brookhollow quay', ...fromTown(0, 62), 'Hoist, lighter and Nan\'s worn step. The Drowned Lamb\'s river door is shut.'],
 ['Reed margin', ...fromTown(28, 60), 'Feeding traces in the mud. Rag stakes mark the closed nesting ground.']
];

export function trail(ctx) {
 const {scene, cam, player, panel, sun, go, live} = ctx;
 const renderer = ctx.renderer || window.lab?.r;
 const res = new Residency(renderer), mat = materials();
 const time = {value: 0};
 const waterMat = waterMaterial(time);
 const root = new T.Group(); root.name = 'Lowmark connected world'; scene.add(root);
 const floors = [];
 ctx.panelFloor && floors.push(ctx.panelFloor);
 // Static spine: road decal and both water connectors. Cheap and always resident.
 const spine = new T.Group(); spine.name = 'Road and river spine'; root.add(spine);
 spine.add(track());
 spine.add(puddles());
 const down = ribbon(riverDown, halfDown, levelDown, 0, waterMat); down.name = 'River connector downstream'; spine.add(down);
 const up = ribbon(riverUp, halfUp, () => 0, 0, waterMat); up.name = 'River connector upstream'; spine.add(up);
 // Ferry and its guide rope.
 const flats = [ferryFlat(), ferryFlat()]; for (const f of flats) {f.visible = false; root.add(f)}
 const flat = flats[0]; flat.visible = true; flat.position.set(4, 0, 22.6);
 const ropeMat = new T.MeshLambertMaterial({color: 0xb39463});
 const guide = new T.Mesh(new T.CylinderGeometry(.028, .028, 21.5, 5), ropeMat); guide.rotation.x = PI / 2; guide.position.set(5.36, 1.62, 15.85); root.add(guide);
 for (const z of [5.4, 26.3]) {
  const post = new T.Mesh(new T.CylinderGeometry(.13, .16, 2.4, 7), new T.MeshLambertMaterial({color: 0x5b4330})); post.position.set(5.4, ground(5.4, z) + .7, z); post.castShadow = true; root.add(post);
 }
 const slipY = ground(4, 25.4);
 for (let i = 0; i < 9; i++) {
  const b = new T.Mesh(new T.BoxGeometry(2.6, .09, .32), new T.MeshLambertMaterial({color: i % 3 ? 0x6f5139 : 0x8a6a48}));
  const z = 23.9 + i * .34; b.position.set(4, max(.42, ground(4, z)) + .05 - i * .004, z); b.receiveShadow = true; root.add(b);
 }
 void slipY;

 // Terrain and vegetation tiles.
 const tiles = new Map(), plants = new Map();
 const key = (i, j) => i + ',' + j;
 function tileCentre(i, j) {return [X0 + (i + .5) * TILE, Z0 + (j + .5) * TILE]}
 function wantTiles(px, pz) {
  const want = new Map(), R = 300, ci = floor((px - X0) / TILE), cj = floor((pz - Z0) / TILE), span = Math.ceil(R / TILE) + 1;
  for (let i = ci - span; i <= ci + span; i++) for (let j = cj - span; j <= cj + span; j++) {
   const [x, z] = tileCentre(i, j), d = hypot(x - px, z - pz);
   const fullyInside = abs(X0 + i * TILE) <= PANEL.x && abs(X0 + (i + 1) * TILE) <= PANEL.x && Z0 + j * TILE >= PANEL.z0 && Z0 + (j + 1) * TILE <= PANEL.z1;
   if (fullyInside) continue;
   if (d < R) want.set(key(i, j), {i, j, d, near: d < 125});
  }
  return want;
 }

 // Locations: Brookhollow is built on approach and parked or destroyed when left.
 const town = brookhollow({ground, water, fromTown, toTown, rng, materials, waterMat: waterMaterial(time, .85), time, make: ctx.make, river});
 const hearth = new T.PointLight(0xff8733, 0, 7); hearth.name = 'Brookhollow hearth light'; root.add(hearth);
 const places = {town: {state: 'cold', group: null, centre: fromTown(0, 20), build: 330, show: 245, park: 290, drop: 400}};
 let panelState = 'resident', panelTimer = 0, panelWarm = false;

 const stats = {frames: 0, tiles: 0, plants: 0, triangles: 0, townState: 'cold', panelState, streamMs: 0, stallFrames: 0};
 let lastPlace = '';

 // Shader programs are compiled off the critical path while a location is
 // parked; on reveal its meshes appear a few per frame so buffer uploads are
 // spread out instead of landing in one frame.
 const pending = [];
 function warm(g) {
  if (!renderer?.compileAsync) return;
  const t0 = performance.now();
  renderer.compileAsync(g, cam, scene).then(() => res.event('compiled', g.name || 'location', performance.now() - t0)).catch(() => {});
 }
 function reveal(g) {g.traverse(o => {if (o.isMesh || o.isPoints || o.isSprite) {if (o.visible) {o.visible = false; pending.push(o)}}})}
 function drip(budget) {
  const t0 = performance.now();
  let n = 0;
  while (pending.length && n < 16 && performance.now() - t0 < budget) {pending.shift().visible = true; n++}
 }
 function stream(px, pz) {
  // Tiles
  const want = wantTiles(px, pz);
  for (const [k, t] of tiles) {
   const w = want.get(k);
   if (!w || w.near !== t.near) {
    if (t.mesh) {res.destroy(t.mesh); const f = floors.indexOf(t.mesh); if (f >= 0) floors.splice(f, 1)}
    res.cancel('tile ' + k); tiles.delete(k); res.event('drop', 'tile ' + k);
   }
  }
  const order = [...want.entries()].filter(([k]) => !tiles.has(k)).sort((a, b) => a[1].d - b[1].d);
  for (const [k, w] of order.slice(0, 6)) {
   const rec = {near: w.near, mesh: null}; tiles.set(k, rec);
   res.add('tile ' + k, buildTile(w.i, w.j, w.near), m => {if (!tiles.has(k) || tiles.get(k) !== rec) {m && res.destroy(m); return} rec.mesh = m; if (m) {root.add(m); floors.push(m)}});
  }
  // Vegetation within 150 m
  for (const [k, p] of plants) {
   const [x, z] = tileCentre(p.i, p.j);
   if (hypot(x - px, z - pz) > 175) {if (p.group) res.destroy(p.group); res.cancel('plants ' + k); plants.delete(k); res.event('drop', 'plants ' + k)}
  }
  for (const [k, w] of order.length ? want : want) {
   if (plants.has(k) || w.d > 150) continue;
   const rec = {i: w.i, j: w.j, group: null}; plants.set(k, rec);
   res.add('plants ' + k, verge({i: w.i, j: w.j, x0: X0 + w.i * TILE, z0: Z0 + w.j * TILE, size: TILE, ground, water, road, river, outside, toTown, rng, materials, clip: mat.clip, time}),
    g => {if (plants.get(k) !== rec) {g && res.destroy(g); return} rec.group = g; if (g) root.add(g)});
  }
  // Brookhollow
  const P = places.town, d = hypot(px - P.centre[0], pz - P.centre[1]);
  if (P.state === 'cold' && d < P.build) {
   P.state = 'building'; res.event('request', 'Brookhollow');
   res.add('Brookhollow', town.build(), g => {P.group = g; P.state = 'parked'; root.add(g); warm(g); g.visible = false});
  }
  if (P.group) {
   if (d < P.show && P.state !== 'resident') {reveal(P.group); P.group.visible = true; hearth.position.set(town.hearth.x, town.hearth.z, town.hearth.y); hearth.intensity = 5; P.state = 'resident'; res.event('show', 'Brookhollow'); town.floors.forEach(f => floors.push(f))}
   else if (d > P.park && P.state === 'resident') {P.group.visible = false; hearth.intensity = 0; res.freeGPU(P.group); P.state = 'parked'; res.event('park', 'Brookhollow'); town.floors.forEach(f => {const i = floors.indexOf(f); if (i >= 0) floors.splice(i, 1)})}
   else if (d > P.drop && P.state === 'parked') {res.destroy(P.group); town.dispose(); P.group = null; P.state = 'cold'; res.event('drop', 'Brookhollow')}
  } else if (P.state === 'building' && d > P.drop) {res.cancel('Brookhollow'); P.state = 'cold'}
  // Whisperflow panel: visibility then GPU release. Its CPU arrays stay, so it returns unchanged.
  const pd = outside(px, pz);
  if (pd > 150 && panelState === 'resident') {if (!panelWarm) {panelWarm = true; warm(panel)} panel.visible = false; panelState = 'hidden'; panelTimer = performance.now(); res.event('hide', 'Whisperflow')}
  else if (pd > 200 && panelState === 'hidden' && performance.now() - panelTimer > 4000) {res.freeGPU(panel); panelState = 'parked'; res.event('park', 'Whisperflow')}
  else if (pd < 140 && panelState !== 'resident') {if (panelState === 'parked') reveal(panel); panel.visible = true; panelState = 'resident'; res.event('show', 'Whisperflow')}
  stats.tiles = [...tiles.values()].filter(t => t.mesh).length; stats.plants = [...plants.values()].filter(t => t.group).length;
  stats.townState = P.state; stats.panelState = panelState;
 }

 // Explore menu entries for the connected route.
 const list = document.getElementById('list');
 if (list) {
  const head = document.createElement('small'); head.textContent = 'Brookhollow road'; head.style.padding = '8px 16px 2px'; list.append(head);
  for (const [label, x, z] of SPOTS) {const b = document.createElement('button'); b.textContent = label; b.onclick = () => {list.hidden = true; go(x, z)}; list.append(b)}
 }

 let lastStream = 0;
 const sunTarget = new T.Vector3();
 return {
  floors, res, stats, town, root,
  get placesState() {return places},
  update(t, dt) {
   time.value = t; stats.frames++;
   const p = player.position, f = this.focus || p;
   const s0 = performance.now();
   if (t - lastStream > .25) {lastStream = t; stream(f.x, f.z)}
   const used = res.pump(window.lab?.streamBudget ?? 5);
   if (pending.length) drip(1.5);
   stats.streamMs = performance.now() - s0;
   // Ferry: rides under whoever is on the lane, otherwise waits at the nearer slip.
   const riders = [p, ...(live?.state?.packet?.peers || []).map(a => ({x: a.x, z: a.z}))].filter(q => onFerry(q.x, q.z) && q.z > 7.6 && q.z < 24.4);
   flats.forEach((f, i) => {
    const q = riders[i];
    if (q) {f.visible = true; f.position.set(4, .02 * sin(t * 1.3), max(9.6, min(22.4, q.z)))}
    else if (i === 0) {f.visible = true; f.position.set(4, .02 * sin(t * 1.3), p.z > 15 ? 22.4 : 9.6)}
    else f.visible = false;
   });
   town.update && places.town.state === 'resident' && town.update(t, dt, f, cam);
   // Shadows follow the walker beyond the panel.
   if (outside(f.x, f.z) > 0 || f.z > 22) {
    const sx = Math.round(f.x / 6) * 6, sz = Math.round(f.z / 6) * 6;
    sun.position.set(sx - 37, 49, sz + 22); sun.target.position.set(sx, 0, sz - 8); sun.target.updateMatrixWorld();
   }
   const name = outside(p.x, p.z) <= 0 && p.z < 22 ? 'Whisperflow Landing' : places.town.group && hypot(p.x - places.town.centre[0], p.z - places.town.centre[1]) < 120 ? 'Brookhollow' : 'Brookhollow road';
   if (name !== lastPlace) {lastPlace = name; const el = document.getElementById('place'); if (el) el.textContent = name}
   void used; void sunTarget;
  },
  inspect() {
   const p = player.position;
   let best = null, bd = 1e9;
   for (const pl of SPOTS) {const d = hypot(pl[1] - p.x, pl[2] - p.z); if (d < bd) {bd = d; best = pl}}
   const info = document.getElementById('info');
   if (!info || !best) return;
   info.innerHTML = '<small>' + best[0] + '</small>' + best[3]; info.hidden = !info.hidden;
  },
  clearLens(focus, plate) {
   mat.clip.value = plate ? 0 : cam.position.distanceTo(focus);
   if (!plate && places.town.state === 'resident') town.lens(focus, cam);
  }
 };
}
