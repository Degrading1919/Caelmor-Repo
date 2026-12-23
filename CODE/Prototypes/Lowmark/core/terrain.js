// Regional ground tiles, road ribbons, puddles and river water for the whole
// world. Everything reads the composed world (ground, water, roads, rivers);
// locations colour or shape it through their hooks.
import * as T from 'three';
import {smooth, rng} from './world.js';

const {sin, cos, abs, min, max, hypot, floor} = Math;

export function paint(n, fn, repeat = true) {
 const c = document.createElement('canvas'); c.width = c.height = n; fn(c.getContext('2d'), n);
 const t = new T.CanvasTexture(c); if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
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
 });
 ruts.wrapS = T.ClampToEdgeWrapping;
 const track = new T.MeshStandardMaterial({map: ruts, transparent: true, depthWrite: false, roughness: .9, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
 track.name = 'Lowmark road ruts';
 const clip = {value: 0};
 shared = {grit, ground, track, clip, rng};
 return shared;
}

export function waterMaterial(time, silt = .3) {
 const m = new T.ShaderMaterial({transparent: true, depthWrite: false, fog: true,
  uniforms: T.UniformsUtils.merge([T.UniformsLib.fog, {time: {value: 0}, silt: {value: silt}, sky: {value: new T.Color(0xb9cdd2)}, dusk: {value: 0}}]),
  vertexShader: `varying vec3 wp;varying float edge;
  #include <fog_pars_vertex>
  void main(){wp=(modelMatrix*vec4(position,1.)).xyz;edge=uv.x;vec4 mvPosition=viewMatrix*vec4(wp,1.);gl_Position=projectionMatrix*mvPosition;
  #include <fog_vertex>
  }`,
  fragmentShader: `varying vec3 wp;varying float edge;uniform float time;uniform float silt;uniform vec3 sky;uniform float dusk;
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
   col*=1.-.55*dusk;
   gl_FragColor=vec4(col,smoothstep(0.,.45,edge)*(.34+.62*smoothstep(.2,2.2,edge))*(1.-.12*silt));
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   #include <fog_fragment>
  }`});
 m.uniforms.time = time; m.name = 'Lowmark water';
 return m;
}

// ---- Terrain tiles -------------------------------------------------------
export const TILE = 41, X0 = -123, Z0 = 98;
const C = (k, s = 1) => new T.Color(k).multiplyScalar(s);
const grassA = C(0x7a8035), grassB = C(0xa9a14d), grassC = C(0x66733a), mud = C(0x7a6a55), dirt = C(0x9a8166), wet = C(0x4f5048);
export function makeShade(world) {
 return function shade(x, z, h, out) {
  const a = sin(.53 * x + .42 * z) * .38 + cos(.91 * z) * .3 + sin(x * 1.12 + z * .52) * .32, q = .5 + .25 * sin(x * .07 + sin(z * .05)) + .25 * sin(z * .11 - x * .043);
  out.copy(grassC).lerp(grassA, .5 + .4 * a).lerp(grassB, max(0, q - .45) * 1.2);
  const rd = world.nearRoad(x, z, 30), rv = world.river(x, z);
  for (const loc of world.locations) loc.shade?.(x, z, h, out, rd, rv);
  if (rd.d < 6) out.lerp(dirt, (1 - smooth(1.6, 5.5, rd.d + .6 * a)) * .85);
  if (rv.d < rv.half + 5) out.lerp(mud, 1 - smooth(rv.half - 1, rv.half + 5, rv.d));
  if (h < rv.level + .1 && rv.d < rv.half + 3) out.lerp(wet, .6);
  out.multiplyScalar(.86 + a * .12);
  return out;
 };
}
export function* buildTile(world, shade, i, j, near) {
 const {ground} = world;
 const n = near ? 28 : 10, step = TILE / n, x0 = X0 + i * TILE, z0 = Z0 + j * TILE;
 const pos = [], col = [], uv = [], idx = [], c = new T.Color();
 for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) {
  const x = x0 + a * step, z = z0 + b * step, h = ground(x, z);
  pos.push(x, h, z); shade(x, z, h, c); col.push(c.r, c.g, c.b); uv.push(x / 4, z / 4);
  if (a === n && b % 7 === 6) yield;
 }
 for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) {
  const k = a + b * (n + 1), cx = x0 + (a + .5) * step, cz = z0 + (b + .5) * step;
  if (world.solid(cx, cz)) continue;
  idx.push(k, k + n + 1, k + 1, k + 1, k + n + 1, k + n + 2);
 }
 if (!idx.length) return null;
 const ring = [];
 for (let a = 0; a <= n; a++) ring.push(a);
 for (let b = 1; b <= n; b++) ring.push(n + b * (n + 1));
 for (let a = n - 1; a >= 0; a--) ring.push(a + n * (n + 1));
 for (let b = n - 1; b >= 0; b--) ring.push(b * (n + 1));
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

// ---- Road ribbons, puddles and river water ---------------------------------
export function track(world, road) {
 const line = road.line, pos = [], uv = [], idx = [], W = road.half * .55;
 const n = Math.ceil(line.length / .8);
 for (let k = 0; k <= n; k++) {
  const s = k * line.length / n, p = line.at(s), wob = .18 * sin(s * .07) + .08 * sin(s * .23);
  // Fade the ruts out where a road meets a location's own paving.
  for (let a = 0; a <= 6; a++) {
   const t = a / 6 * 2 - 1, w = W * (1 + .12 * sin(s * .11 + a)), x = p.x - p.dz * (t * w + wob), z = p.z + p.dx * (t * w + wob);
   pos.push(x, world.ground(x, z) + .035, z); uv.push(a / 6, s / 5.2);
  }
 }
 for (let k = 0; k < n; k++) for (let a = 0; a < 6; a++) {const q = k * 7 + a; idx.push(q, q + 1, q + 7, q + 1, q + 8, q + 7)}
 const g = new T.BufferGeometry();
 g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
 const m = new T.Mesh(g, materials().track); m.receiveShadow = true; m.renderOrder = 2; m.name = 'Road ' + road.id; return m;
}
export function puddles(world, road, seed) {
 const r = rng(seed), pos = [], uv = [], idx = [], line = road.line;
 const tex = paint(128, (c, n) => {c.clearRect(0, 0, n, n); for (let k = 0; k < 5; k++) {const g = c.createRadialGradient(64 + r(-18, 18), 64 + r(-10, 10), 4, 64, 64, 50); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.7, 'rgba(255,255,255,.85)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.beginPath(); c.ellipse(64 + r(-16, 16), 64 + r(-8, 8), r(26, 44), r(14, 26), r(-.3, .3), 0, 6.3); c.fill()}}, false);
 tex.wrapS = tex.wrapT = T.ClampToEdgeWrapping;
 for (let s = 3; s < line.length - 2; s += r(4, 16)) {
  const p = line.at(s), y0 = world.roadY(road, s), hollow = y0 < (world.roadY(road, s - 12) + world.roadY(road, s + 12)) / 2 - .02;
  if (!hollow && r() > .35) continue;
  const side = r() < .5 ? -.75 : .75, L = r(.35, 1.1), W = r(.28, .55), a = p.dx, b = p.dz, cx = p.x - b * side, cz = p.z + a * side;
  const k = pos.length / 3;
  for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {const x = cx + a * L * i - b * W * j, z = cz + b * L * i + a * W * j; pos.push(x, world.ground(x, z) + .05, z); uv.push((i + 1) / 2, (j + 1) / 2)}
  idx.push(k, k + 2, k + 1, k, k + 3, k + 2);
 }
 const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
 const m = new T.MeshStandardMaterial({color: 0x30302a, alphaMap: tex, transparent: true, opacity: .82, roughness: .12, metalness: .1, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3});
 const o = new T.Mesh(g, m); o.renderOrder = 3; o.name = 'Puddles ' + road.id; return o;
}
// Water ribbon along a river, optionally clipped where a location draws its own.
export function ribbon(world, river, mat, skip = () => false) {
 const line = river.line, pos = [], uv = [], idx = [];
 const n = Math.ceil(line.length / 2);
 for (let k = 0; k <= n; k++) {
  const s = k * line.length / n, p = line.at(s), w = river.half(s) + 1.2;
  for (let a = 0; a <= 8; a++) {const t = a / 8 * 2 - 1; pos.push(p.x - p.dz * t * w, river.level(s), p.z + p.dx * t * w); uv.push(w * (1 - abs(t)), 0)}
 }
 for (let k = 0; k < n; k++) {
  const p = line.at((k + .5) * line.length / n);
  if (skip(p.x, p.z)) continue;
  for (let a = 0; a < 8; a++) {const q = k * 9 + a; idx.push(q, q + 9, q + 1, q + 1, q + 9, q + 10)}
 }
 const g = new T.BufferGeometry();
 g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
 g.computeBoundingSphere();
 const m = new T.Mesh(g, mat); m.renderOrder = 1; m.name = 'River ' + river.id; return m;
}
