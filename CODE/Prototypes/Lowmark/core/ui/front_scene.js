// Live scenes behind the front screens, each with its own small renderer so
// nothing here touches the game's renderer, scene, light count or residency.
//
// vista(): the title backdrop. A river vale at the end of the day, built from
// the game's own kit (masonry houses and a stone bridge, riverside trees, the
// regional ground texture, kit smoke and lamplit glass) under a painted sky,
// with a slow camera drift (RS3's living login scene; research/front_end_art.md).
// It runs while the title waits for a name, holds its last frame behind the
// loading screen and is disposed once the game is shown.
//
// studio(): character creation. The traveller's own figure (core/ui/look.js)
// on a stone dais in front of a soft backdrop, with key, rim and fill light,
// drag to turn and wheel or buttons to zoom from the whole figure to the face.
import * as T from 'three';
import {Mesher, col} from '../../kit/mesher.js';
import {riverTree, crown} from '../../kit/trees.js';
import {building} from '../../kit/masonry.js';
import {finishes} from '../../kit/finishes.js';
import {Smoke} from '../../kit/lights.js';
import {skiff, cart, barrel, crate, sack, hurdle, firewood, bench} from '../../kit/props.js';
import {materials as groundMaterials} from '../terrain.js';
import {focus as clothFocus} from '../../kit/figure.js';
import {figure as animate} from '../anim.js';
import {figure as dressed} from './look.js';

const {sin, cos, abs, min, max, hypot, sqrt, floor, exp, PI, atan2} = Math, TAU = PI * 2;
const smooth = (a, b, x) => {const t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)};
const lerp = (a, b, t) => a + (b - a) * t;
function hash2(i, j) {let h = Math.imul(i | 0, 374761393) + Math.imul(j | 0, 668265263) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296}
function vnoise(x, z) {
 const i = floor(x), j = floor(z), fx = x - i, fz = z - j, u = fx * fx * (3 - 2 * fx), v = fz * fz * (3 - 2 * fz);
 const a = hash2(i, j), b = hash2(i + 1, j), c = hash2(i, j + 1), d = hash2(i + 1, j + 1);
 return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
const fbm = (x, z, o = 4) => {let s = 0, a = .5, f = 1, n = 0; for (let k = 0; k < o; k++) {s += a * vnoise(x * f + k * 17.3, z * f - k * 9.1); n += a; f *= 2.03; a *= .5} return s / n};
function seeded(n) {let s = n >>> 0 || 1; return (a = 0, b = 1) => {s = (Math.imul(1664525, s) + 1013904223) >>> 0; return a + (b - a) * s / 4294967296}}
function canvas(n, fn, repeat = true) {
 const c = document.createElement('canvas'); c.width = c.height = n; fn(c.getContext('2d'), n);
 const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping; return t;
}
const tick = () => new Promise(r => setTimeout(r, 0));

// ---- Shared pieces ----------------------------------------------------------
// The finishing pass: a gentle grade and vignette in the game's own manner
// (whisperflow/finish.js), without its depth-based contact shading, whose
// constants belong to the game camera.
function grader(r, {warm = [1.03, 1, .95], vignette = .34, lift = [.008, .007, .012]} = {}) {
 let size = r.getDrawingBufferSize(new T.Vector2());
 const target = new T.WebGLRenderTarget(size.x, size.y, {samples: 4});
 const screen = new T.Scene(), cam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
 const fx = new T.ShaderMaterial({uniforms: {image: {value: target.texture}, time: {value: 0}, warm: {value: new T.Vector3(...warm)}, lift: {value: new T.Vector3(...lift)}, vig: {value: vignette}, fade: {value: 1}},
  vertexShader: 'varying vec2 coord;void main(){coord=uv;gl_Position=vec4(position.xy,0.,1.);}',
  fragmentShader: `uniform sampler2D image;uniform float time,vig,fade;uniform vec3 warm,lift;varying vec2 coord;
  float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
  void main(){vec3 c=texture2D(image,coord).rgb;
   c=mix(vec3(dot(c,vec3(.24,.66,.1))),c,1.1);
   c=pow(max(vec3(0.),c),vec3(1.06,1.075,1.1))*1.14*warm+lift;
   c*=1.-vig*smoothstep(.18,.8,length((coord-.5)*vec2(1.12,1.)));
   c+=(h(coord*911.+fract(time))-.5)*.018;
   gl_FragColor=vec4(c*fade,1.);
   #include <colorspace_fragment>
  }`, depthTest: false, depthWrite: false});
 screen.add(new T.Mesh(new T.PlaneGeometry(2, 2), fx));
 const draw = (scene, camera, t) => {
  const s = r.getDrawingBufferSize(new T.Vector2()); if (!s.equals(size)) {size.copy(s); target.setSize(s.x, s.y)}
  fx.uniforms.time.value = t; r.setRenderTarget(target); r.render(scene, camera); r.setRenderTarget(null); r.render(screen, cam);
 };
 draw.fx = fx; draw.dispose = () => {target.dispose(); fx.dispose()};
 return draw;
}
function renderer(host, {alpha = false} = {}) {
 let r;
 try {r = new T.WebGLRenderer({antialias: false, alpha, powerPreference: 'high-performance'})} catch (e) {console.warn('front scene: no WebGL', e); return null}
 r.setPixelRatio(min(1.25, devicePixelRatio)); r.setSize(innerWidth, innerHeight);
 r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap;
 r.domElement.className = 'scene3d'; host.prepend(r.domElement);
 return r;
}
// Leaves and bark in the manner of the game's verge (core/verge.js plantKit),
// with their own clock: plantKit is a singleton bound to the game's time.
function plants(time) {
 const r = seeded(4242);
 const leaves = canvas(256, (ctx) => {
  for (let i = 0; i < 360; i++) {
   const a = r(0, TAU), d = sqrt(r()) * 113, x = 126 + cos(a) * d, y = 127 + sin(a) * d;
   ctx.save(); ctx.translate(x, y); ctx.rotate(a + r(-1, 1)); const l = r(6, 19), v = ~~r(142, 255);
   ctx.fillStyle = `rgb(${v},${v},${~~(v * .92)})`; ctx.beginPath(); ctx.moveTo(-l * .5, 0); ctx.quadraticCurveTo(0, -l * .72, l, 0); ctx.quadraticCurveTo(l * .2, l * .54, -l * .5, 0); ctx.fill(); ctx.restore();
  }
 }, false);
 const bark = canvas(256, (c, n) => {
  c.fillStyle = '#dcd6cc'; c.fillRect(0, 0, n, n);
  for (let i = 0; i < 2600; i++) {c.fillStyle = r() < .5 ? '#3a2e24' : '#fffaf0'; c.globalAlpha = r(.05, .3); c.fillRect(r(0, n), r(0, n), r(.8, 3), r(4, 30))}
 });
 const leaf = new T.MeshLambertMaterial({map: leaves, alphaTest: .32, vertexColors: true, side: T.DoubleSide});
 leaf.onBeforeCompile = s => {
  s.uniforms.time = time;
  s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(mix(normal,mat3(viewMatrix)*vec3(0.,1.,0.), 0.52));');
  s.vertexShader = 'uniform float time;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.x += .07*uv.y*(sin(time*1.7+position.z*.54+position.x*.6)+.35*sin(time*3.+position.x*2.));');
 };
 leaf.customProgramCacheKey = () => 'front-leaf';
 const blades = canvas(256, c => {
  for (let i = 0; i < 80; i++) {
   const x = r(40, 216), p = x + r(-50, 50), y = r(8, 120), w = r(1.2, 3.6), v = ~~r(178, 255);
   c.fillStyle = `rgb(${v},${v},${~~(v * .92)})`; c.beginPath(); c.moveTo(x - w, 256); c.quadraticCurveTo(x, (256 + y) * .5, p, y); c.quadraticCurveTo(x + w * 1.5, (256 + y) * .5, x + w, 256); c.fill();
  }
 }, false);
 const reed = new T.MeshLambertMaterial({map: blades, alphaTest: .4, vertexColors: true, side: T.DoubleSide});
 reed.onBeforeCompile = s => {
  s.uniforms.time = time;
  s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(mix(normal,mat3(viewMatrix)*vec3(0.,1.,0.), 0.8));');
  s.vertexShader = 'uniform float time;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed.x += .12*uv.y*uv.y*(sin(time*1.3+position.z*.4+position.x*.3)+.4*sin(time*2.7+position.x));');
 };
 reed.customProgramCacheKey = () => 'front-reed';
 const trunk = new T.MeshLambertMaterial({vertexColors: true, side: T.DoubleSide, map: bark});
 const plain = new T.MeshLambertMaterial({vertexColors: true, side: T.DoubleSide});
 return {leaf, bark: trunk, plain, reed, own: [leaf, trunk, plain, reed, leaves, bark, blades]};
}

// ---- The vale ---------------------------------------------------------------
// World layout (metres): the view looks down the river to the south-west sun
// (-z). A hamlet stands at a stone bridge, fields and hedges fill the
// floodplain, woods climb the hills and a walled hill town holds the far rise.
const RIVER = [[70, 300], [40, 180], [14, 96], [-2, 40], [4, -12], [22, -62], [16, -120], [-14, -190], [-26, -270], [2, -360], [44, -450], [64, -580], [34, -740], [-40, -940], [-80, -1200], [-60, -1600]];
const TOWN = [-190, -470];
const ROAD = [[-260, 12], [-150, -6], [-70, -26], [-24, -36], [6, -40], [40, -44], [86, -58], [150, -46], [270, -16]];
function riverModel() {
 const curve = new T.CatmullRomCurve3(RIVER.map(([x, z]) => new T.Vector3(x, 0, z)), false, 'centripetal');
 const S = curve.getSpacedPoints(1400).map(v => [v.x, v.z]);
 const half = S.map(([, z], i) => 6.2 + 1.6 * sin(i * .021) + 6 * smooth(-150, -900, z) + 3 * smooth(-900, -1500, z));
 // Index search over samples sorted by z (the river runs from +z to -z).
 const find = z => {let lo = 0, hi = S.length - 1; while (lo < hi) {const m = (lo + hi) >> 1; if (S[m][1] > z) lo = m + 1; else hi = m} return lo};
 function at(x, z) {
  const c = find(z); let best = 1e9, bi = c, bt = 0;
  for (let i = max(0, c - 160); i < min(S.length - 1, c + 160); i++) {
   const [ax, az] = S[i], [bx, bz] = S[i + 1], dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz;
   const t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / L)), px = ax + dx * t - x, pz = az + dz * t - z, d = px * px + pz * pz;
   if (d < best) {best = d; bi = i; bt = t}
  }
  return {d: sqrt(best), i: bi, half: lerp(half[bi], half[min(half.length - 1, bi + 1)], bt)};
 }
 return {S, half, at};
}
function lineDistance(P, x, z) {
 let best = 1e9;
 for (let i = 0; i < P.length - 1; i++) {
  const [ax, az] = P[i], [bx, bz] = P[i + 1], dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz;
  const t = max(0, min(1, ((x - ax) * dx + (z - az) * dz) / L)), px = ax + dx * t - x, pz = az + dz * t - z;
  best = min(best, px * px + pz * pz);
 }
 return sqrt(best);
}
function landModel(R) {
 function ground(x, z) {
  const {d, half} = R.at(x, z), e = d - half;
  let h = e < 0 ? -1.9 * (1 - (d / half) ** 2) - .25 : 1.15 * smooth(0, 6, e) + .014 * min(e, 120);
  const n = fbm(x * .011 + 7, z * .011 - 3), m = fbm(x * .0035 + 40, z * .0035);
  h += smooth(36, 240, e) * (5 + 38 * n) * (.55 + .6 * m);
  h += (fbm(x * .06, z * .06, 3) - .5) * 1.1 * smooth(3, 14, e);
  // The hill town's rise: a broad hill with a flattened crown.
  const tr = hypot(x - TOWN[0], z - TOWN[1]);
  h += 42 * smooth(170, 46, tr);
  // Far mountains beyond the vale.
  const ridge = 1 - abs(2 * fbm(x * .0014 + 3, z * .0021 - 8, 5) - 1);
  h += smooth(-800, -1700, z) * (50 + 150 * ridge * ridge) + smooth(600, 1500, abs(x)) * (30 + 90 * ridge);
  // The road keeps to a gentle grade.
  const rd = lineDistance(ROAD, x, z);
  if (rd < 9 && e > 4) h = lerp(h, 1.25 + .014 * min(e, 120) + .3 * smooth(36, 240, e) * 10, smooth(9, 3, rd) * .6);
  return h;
 }
 return {ground};
}
const FIELDS = [0xc5a457, 0xb49655, 0x80903f, 0x6a7a36, 0x8a6a46, 0xa7a04e, 0x748a40, 0xc9b06a];
const FA = .32, FU = 46, FV = 34;
function fieldAt(x, z) {
 const u = x * cos(FA) + z * sin(FA), v = -x * sin(FA) + z * cos(FA);
 const i = floor(u / FU), j = floor(v / FV), fu = u / FU - i, fv = v / FV - j;
 return {id: hash2(i * 7 + 3, j * 13 + 1), edge: min(fu, 1 - fu, fv, 1 - fv), stripe: (u * .9 + hash2(i, j) * 40) % 4 < 2};
}
const fieldXZ = (u, v) => [u * cos(FA) - v * sin(FA), u * sin(FA) + v * cos(FA)];
function shadeLand(R, L, x, z, h, out, slope) {
 const {d, half} = R.at(x, z), e = d - half;
 const a = sin(.53 * x + .42 * z) * .38 + cos(.91 * z) * .3 + sin(x * 1.12 + z * .52) * .32, q = fbm(x * .02, z * .02, 3);
 out.set(0x66733a).lerp(new T.Color(0x7a8035), .5 + .4 * a).lerp(new T.Color(0xa9a14d), max(0, q - .45) * 1.4);
 // Fields on the floodplain and the lower slopes, edged by hedges.
 if (e > 16 && h < 38) {
  const f = fieldAt(x, z), k = smooth(16, 30, e) * smooth(38, 26, h) * smooth(.0, .06, f.edge);
  const fc = new T.Color(FIELDS[floor(f.id * FIELDS.length)]);
  if (f.id > .55) fc.multiplyScalar(f.stripe ? 1.05 : .92);
  out.lerp(fc, .85 * k);
 }
 // Woods darken the higher ground.
 out.lerp(new T.Color(0x56702e), .35 * smooth(.45, .7, fbm(x * .045 + 3, z * .045 - 7, 3)) * smooth(4, 12, e));
 const w = woodAt(x, z, h, e); if (w > 0) out.lerp(new T.Color(0x3f4a26), .55 * w);
 if (slope > .45) out.lerp(new T.Color(0x857a68), smooth(.45, .9, slope) * .7);
 if (e < 6) out.lerp(new T.Color(0x7a6a55), 1 - smooth(-1, 6, e));
 if (h < .2 && e < 3) out.lerp(new T.Color(0x4f5048), .65);
 const rd = lineDistance(ROAD, x, z);
 if (rd < 4.5) out.lerp(new T.Color(0x9a8166), (1 - smooth(1.8, 4.2, rd + .6 * a)) * .9);
 const tr = hypot(x - TOWN[0], z - TOWN[1]); if (tr < 60) out.lerp(new T.Color(0x9a8e72), smooth(60, 30, tr) * .45);
 // Snow and bare rock on the far peaks.
 if (h > 150) out.lerp(new T.Color(0x8c8a84), smooth(150, 230, h)).lerp(new T.Color(0xe8e4dc), smooth(250, 320, h) * smooth(.75, .3, slope));
 out.multiplyScalar(.86 + a * .1);
 // Distance: the far land cools and pales toward the haze.
 out.lerp(new T.Color(0x8a9496), smooth(-450, -1500, z) * .7);
 return out;
}
function woodAt(x, z, h, e) {
 if (e < 30) return 0;
 const n = fbm(x * .008 - 11, z * .008 + 5, 4);
 return smooth(.5, .62, n) * smooth(30, 60, e) * smooth(160, 120, h) * (hypot(x - TOWN[0], z - TOWN[1]) > 90 ? 1 : 0);
}
// Terrain mesh over [x0,x1]x[z0,z1] with `step` metres; `hole` skips cells inside a rectangle.
function* terrain(R, L, M, x0, x1, z0, z1, step, {hole = null, skirt = 0, name = 'Vale ground'} = {}) {
 const nx = Math.ceil((x1 - x0) / step), nz = Math.ceil((z1 - z0) / step);
 const pos = new Float32Array((nx + 1) * (nz + 1) * 3), clr = new Float32Array(pos.length), uv = new Float32Array((nx + 1) * (nz + 1) * 2), H = new Float32Array((nx + 1) * (nz + 1));
 for (let j = 0; j <= nz; j++) {
  for (let i = 0; i <= nx; i++) {const k = i + j * (nx + 1), x = x0 + i * step, z = z0 + j * step; H[k] = L.ground(x, z); pos[k * 3] = x; pos[k * 3 + 1] = H[k]; pos[k * 3 + 2] = z; uv[k * 2] = x / 4; uv[k * 2 + 1] = z / 4}
  if (j % 24 === 23) yield;
 }
 const c = new T.Color();
 for (let j = 0; j <= nz; j++) {
  for (let i = 0; i <= nx; i++) {
   const k = i + j * (nx + 1), x = pos[k * 3], z = pos[k * 3 + 2];
   const hx = H[min(nx, i + 1) + j * (nx + 1)] - H[max(0, i - 1) + j * (nx + 1)], hz = H[i + min(nz, j + 1) * (nx + 1)] - H[i + max(0, j - 1) * (nx + 1)];
   const slope = hypot(hx, hz) / (2 * step);
   shadeLand(R, L, x, z, H[k], c, slope); clr[k * 3] = c.r; clr[k * 3 + 1] = c.g; clr[k * 3 + 2] = c.b;
  }
  if (j % 24 === 23) yield;
 }
 const idx = [];
 for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
  if (hole) {const cx = x0 + (i + .5) * step, cz = z0 + (j + .5) * step; if (cx > hole[0] && cx < hole[1] && cz > hole[2] && cz < hole[3]) continue}
  const k = i + j * (nx + 1); idx.push(k, k + nx + 1, k + 1, k + 1, k + nx + 1, k + nx + 2);
 }
 const g = new T.BufferGeometry();
 g.setAttribute('position', new T.BufferAttribute(pos, 3)); g.setAttribute('color', new T.BufferAttribute(clr, 3)); g.setAttribute('uv', new T.BufferAttribute(uv, 2));
 g.setIndex(idx); g.computeVertexNormals();
 if (skirt) {
  // A curtain round the edge so the coarse land never shows a gap.
  const P = [...pos], C2 = [...clr], U = [...uv], N = [...g.attributes.normal.array], I = [...idx], ring = [];
  for (let i = 0; i <= nx; i++) ring.push(i); for (let j = 1; j <= nz; j++) ring.push(nx + j * (nx + 1));
  for (let i = nx - 1; i >= 0; i--) ring.push(i + nz * (nx + 1)); for (let j = nz - 1; j >= 0; j--) ring.push(j * (nx + 1));
  const base = P.length / 3;
  for (const k of ring) {P.push(P[k * 3], P[k * 3 + 1] - skirt, P[k * 3 + 2]); C2.push(C2[k * 3] * .7, C2[k * 3 + 1] * .7, C2[k * 3 + 2] * .7); U.push(U[k * 2], U[k * 2 + 1]); N.push(N[k * 3], N[k * 3 + 1], N[k * 3 + 2])}
  for (let q = 0; q < ring.length - 1; q++) I.push(ring[q], base + q, ring[q + 1], ring[q + 1], base + q, base + q + 1);
  g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('color', new T.Float32BufferAttribute(C2, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(U, 2)); g.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); g.setIndex(I);
 }
 g.computeBoundingSphere();
 const m = new T.Mesh(g, M); m.receiveShadow = true; m.name = name;
 return m;
}
// River water: a strip across the channel with uv.x the distance from the bank,
// lit by the sky and with a glitter path toward the sun.
function riverMesh(R, sun, sky, time) {
 const {S, half} = R, pos = [], uv = [], idx = [], cols = 9, step = 2;
 let row = 0;
 for (let i = 0; i < S.length - step; i += step) {
  const [x, z] = S[i], [x2, z2] = S[i + step], tx = x2 - x, tz = z2 - z, l = hypot(tx, tz), nx = -tz / l, nz = tx / l, w = half[i] + 1.2;
  for (let c = 0; c < cols; c++) {const s = c / (cols - 1) * 2 - 1; pos.push(x + nx * s * w, 0, z + nz * s * w); uv.push((1 - abs(s)) * w, i * .01)}
  if (row) for (let c = 0; c < cols - 1; c++) {const a = (row - 1) * cols + c, b = a + cols; idx.push(a, b, a + 1, a + 1, b, b + 1)}
  row++;
 }
 const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeBoundingSphere();
 const m = new T.ShaderMaterial({transparent: true, depthWrite: false, fog: true, side: T.DoubleSide,
  uniforms: T.UniformsUtils.merge([T.UniformsLib.fog, {time: {value: 0}, sunDir: {value: sun.clone()}, sky: {value: sky.clone()}, zen: {value: new T.Color(0x5a7c98)}, sunC: {value: new T.Color(0xffd7a0)}}]),
  vertexShader: `varying vec3 wp;varying float edge;
  #include <fog_pars_vertex>
  void main(){wp=(modelMatrix*vec4(position,1.)).xyz;edge=uv.x;vec4 mvPosition=viewMatrix*vec4(wp,1.);gl_Position=projectionMatrix*mvPosition;
  #include <fog_vertex>
  }`,
  fragmentShader: `varying vec3 wp;varying float edge;uniform float time;uniform vec3 sunDir,sky,sunC,zen;
  #include <fog_pars_fragment>
  float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
  void main(){
   vec2 p=wp.xz;float t=time;
   float e=.35;
   p*=vec2(.6,.35);
   float h0=n(p*.7+vec2(t*.3,t*.5))+.5*n(p*1.9-vec2(t*.4,t*.2))+.25*n(p*5.1+t*.6);
   float hx=n((p+vec2(e,0.))*.7+vec2(t*.3,t*.5))+.5*n((p+vec2(e,0.))*1.9-vec2(t*.4,t*.2))+.25*n((p+vec2(e,0.))*5.1+t*.6);
   float hz=n((p+vec2(0.,e))*.7+vec2(t*.3,t*.5))+.5*n((p+vec2(0.,e))*1.9-vec2(t*.4,t*.2))+.25*n((p+vec2(0.,e))*5.1+t*.6);
   vec3 nrm=normalize(vec3((h0-hx)*.55,1.,(h0-hz)*.55));
   vec3 v=normalize(cameraPosition-wp);
   float fr=.03+.97*pow(1.-max(dot(nrm,v),0.),4.);
   vec3 deep=mix(vec3(.12,.15,.12),vec3(.035,.07,.08),smoothstep(.5,4.,edge));
   vec3 r=reflect(-v,nrm);float s=max(dot(r,sunDir),0.);
   vec3 refl=mix(sky,zen,smoothstep(.02,.45,r.y))+sunC*pow(s,6.)*.35;
   vec3 col=mix(deep,refl*.92,clamp(.06+fr*.9,0.,1.));
   col+=sunC*(pow(s,220.)*4.+pow(s,30.)*.3)*(.6+.8*h0);
   gl_FragColor=vec4(col,smoothstep(0.,1.1,edge)*.94);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   #include <fog_fragment>
  }`});
 m.uniforms.time = time; m.name = 'Vale river';
 const o = new T.Mesh(g, m); o.position.y = -.05; o.renderOrder = 2; o.name = 'Vale river';
 return o;
}
function skyDome(sun, {zenith, horizon, glow}, time) {
 const m = new T.ShaderMaterial({side: T.BackSide, depthWrite: false, fog: false,
  uniforms: {sunDir: {value: sun.clone()}, zenith: {value: new T.Color(zenith)}, horizon: {value: new T.Color(horizon)}, glow: {value: new T.Color(glow)}, time},
  vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);gl_Position=p.xyww;}',
  fragmentShader: `varying vec3 d;uniform vec3 sunDir,zenith,horizon,glow;uniform float time;
  float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
  float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.07+vec2(1.7,9.2);a*=.5;}return s;}
  void main(){vec3 v=normalize(d);float y=v.y;
   vec3 c=mix(horizon,zenith,pow(smoothstep(-.02,.62,y),.62));
   float s=max(dot(v,sunDir),0.);
   c+=glow*(pow(s,5.)*.5+pow(s,40.)*.6);
   c=mix(c,horizon*1.02,smoothstep(.06,-.04,y));
   // Cloud banks: long streaks lit warm toward the sun, darker away from it.
   vec2 p=v.xz/max(y+.08,.05)*vec2(.55,1.25)+vec2(time*.006,0.);
   float k=fbm(p*.9);k=smoothstep(.6,.86,k)*smoothstep(-.01,.16,y)*(1.-smoothstep(.45,.9,y));
   vec3 lit=mix(vec3(.62,.5,.52),vec3(1.,.86,.66),pow(s,2.));
   vec3 rim=vec3(1.,.82,.55)*pow(s,10.)*1.2;
   c=mix(c,lit+rim,k*.62);
   c+=vec3(1.,.93,.78)*smoothstep(.99978,.99992,s)*1.5+vec3(1.,.8,.55)*pow(s,400.)*.5;
   gl_FragColor=vec4(c,1.);
   #include <colorspace_fragment>
  }`});
 const o = new T.Mesh(new T.SphereGeometry(3000, 48, 24), m); o.name = 'Vale sky'; o.frustumCulled = false; o.renderOrder = -10;
 return o;
}
// A rounded broadleaf (oak, ash): a short trunk, limbs and stacked leaf
// clouds, so the vale reads as hedged lowland rather than open parkland.
function broadleaf(k, x, y, z, h, hue, r) {
 const s = h / 10;
 k.span('bark', [x, y - .3, z], [x, y + 4.2 * s, z], .42 * s, .3 * s, col(0x4e4034), 7, false);
 const tops = [[0, 7.4, 0, 3.4]];
 for (let i = 0; i < 5; i++) {const a = i * 2.4 + r() * .8, d = (1.7 + r() * 1.2) * s; tops.push([cos(a) * d, (5.2 + r() * 1.8), sin(a) * d, 2.3 + r() * .8])}
 for (const [dx, dy, dz, w] of tops) {
  k.span('bark', [x, y + 3.6 * s, z], [x + dx * .8, y + dy * s - .6, z + dz * .8], .2 * s, .07 * s, col(0x4e4034), 5, false);
  crown(k, [x + dx, y + dy * s, z + dz], w * s, hue, 11, y, h);
 }
}
// A three-arch fieldstone bridge across the channel at river sample i.
function bridge(k, R, L, i) {
 const [x, z] = R.S[i], [x2, z2] = R.S[i + 4], a = atan2(z2 - z, x2 - x), span = R.half[i] * 2 + 7, deck = 1.95;
 k.push(x, 0, z, -a, 0, 0);
 // Local frame: X along the river, Z across it (the bridge runs along Z).
 const W = 4.2, arches = [[-span * .33, span * .2], [0, span * .25], [span * .33, span * .2]];
 const top = deck + 1.2;
 const arch = zc => {let y = -1; for (const [c, r] of arches) {const d = abs(zc - c); if (d < r) y = max(y, sqrt(r * r - d * d) * .95 + .2)} return y};
 const n = Math.ceil(span / .35);
 for (let q = 0; q < n; q++) {
  const z0 = -span / 2 + q * span / n, zc = z0 + span / n / 2, y0 = arch(zc) > 0 ? arch(zc) : -2.2;
  const ramp = top - .9 * smooth(span * .3, span * .5, abs(zc));
  k.box('stone', 0, (y0 + ramp) / 2, zc, W, ramp - y0, span / n + .02, col(0xa89f8e, .92 + k.j(.06)), {uv: 1.4});
  // Voussoirs: a dressed ring round each arch face.
  if (arch(zc) > 0) for (const s of [-1, 1]) k.box('ashlar', s * (W / 2 + .03), arch(zc) + .16, zc, .1, .34, span / n + .02, col(0xcfc6b4, .95 + k.j(.05)), {uv: 1});
  // Parapets.
  for (const s of [-1, 1]) k.box('stone', s * (W / 2 - .2), ramp + .45, zc, .38, .9, span / n + .02, col(0x9f9686, .95 + k.j(.06)), {uv: 1.4});
  k.box('ashlar', 0, ramp + .02, zc, W - .8, .06, span / n + .02, col(0x9a8166, .9), {uv: 2});
 }
 // Cutwaters on the piers.
 for (const c of [-span * .165, span * .165]) for (const s of [-1, 1]) k.box('stone', s * (W / 2 + .5), -.4, c, 1.2, 3, 1.1, col(0x9a9184), {ry: PI / 4, uv: 1.4});
 k.pop();
 return {x, z, a, span};
}
function* buildVale(scene, time, report) {
 const R = riverModel(), L = landModel(R), F = finishes(), P = plants(time);
 const sunDir = new T.Vector3(.37, .16, -.916).normalize();
 const palette = {zenith: 0x3d6488, horizon: 0xf0d2a4, glow: 0xffc27a};
 scene.fog = new T.FogExp2(0xe6caa0, .00105);
 scene.background = new T.Color(palette.horizon);
 scene.add(skyDome(sunDir, palette, time));
 report(.1);
 yield;
 const ground = groundMaterials().ground;
 const near = yield* terrain(R, L, ground, -300, 300, -560, 190, 2.4, {skirt: 6, name: 'Vale ground near'});
 scene.add(near); report(.35); yield;
 const far = yield* terrain(R, L, ground, -2600, 2600, -2600, 700, 34, {hole: [-300 + 40, 300 - 40, -560 + 40, 190 - 40], name: 'Vale ground far'});
 far.position.y = -.4; far.receiveShadow = false; scene.add(far); report(.5); yield;
 scene.add(riverMesh(R, sunDir, new T.Color(0xd7c2a0), time));
 // ---- The hamlet and the bridge ----
 const k = new Mesher(31, {leaf: P.leaf, bark: P.bark, plain: P.plain, reed: P.reed});
 const bi = R.S.findIndex(([, z]) => z < -40);
 const br = bridge(k, R, L, bi);
 const smoke = new Smoke();
 const houses = [
  [-30, -18, .3, {w: 7.2, d: 5, floors: 2, style: 'render', roof: 'thatch', seed: 3}], [-44, -34, -.2, {w: 6, d: 4.6, style: 'render', roof: 'thatch', seed: 5}],
  [-22, -52, .5, {w: 8, d: 5.4, floors: 2, style: 'stone', roof: 'slate', seed: 8}], [-52, -14, .1, {w: 5.4, d: 4.4, style: 'render', roof: 'thatch', seed: 12}],
  [-62, -42, -.4, {w: 9, d: 6, style: 'store', roof: 'boards', seed: 14}], [-36, -66, .2, {w: 6.4, d: 4.6, style: 'render', roof: 'thatch', seed: 17}],
  [36, -26, -.5, {w: 7, d: 5, floors: 2, style: 'render', roof: 'thatch', seed: 21}], [52, -40, -.2, {w: 6.2, d: 4.8, style: 'stone', roof: 'slate', seed: 24}],
  [44, -66, .1, {w: 5.6, d: 4.4, style: 'render', roof: 'thatch', seed: 27}], [70, -30, .4, {w: 6.6, d: 5.2, floors: 2, style: 'render', roof: 'slate', seed: 30}],
  [-80, -26, .0, {w: 5.8, d: 4.4, style: 'render', roof: 'thatch', seed: 33}], [88, -56, -.3, {w: 6.2, d: 4.8, style: 'render', roof: 'thatch', seed: 36}]
 ];
 const chim = [];
 for (const [x, z, ry, spec] of houses) {
  const y = min(L.ground(x - spec.w / 2, z), L.ground(x + spec.w / 2, z), L.ground(x, z - spec.d / 2), L.ground(x, z + spec.d / 2)) + .05;
  const b = building({...spec, lit: .9}, new Mesher(spec.seed * 131 + 7));
  const g = b.k.build('Vale house');
  g.position.set(x, y, z); g.rotation.y = ry; scene.add(g);
  const cs = spec.chimney ?? (spec.seed % 2 ? 1 : -1);
  if (spec.style !== 'store') {const cx = cs * (spec.w / 2 + .35), top = b.ridge + 1.1; chim.push([x + cx * cos(ry), y + top, z - cx * sin(ry)])}
 }
 for (const [x, y, z] of chim) smoke.add(x, y, z, 9, 7, 2.2, .26);
 // Village life: skiffs drawn up on the banks, a cart on the road, goods by the doors, wattle hurdles.
 for (const [i, sd, a] of [[bi - 40, 1, .3], [bi - 52, -1, -.2], [bi + 30, 1, .1]]) {
  const [x, z] = R.S[i], [x2, z2] = R.S[i + 3], l = hypot(x2 - x, z2 - z), nx = -(z2 - z) / l, nz = (x2 - x) / l, off = R.half[i] - .4;
  const sx = x + nx * sd * off, sz = z + nz * sd * off;
  skiff(k, sx, .05, sz, -atan2(z2 - z, x2 - x) + a, {len: 3.8});
 }
 cart(k, -66, L.ground(-66, -24) + .02, -24, 1.3, {fill: kk => {for (let i = 0; i < 4; i++) sack(kk, (i % 2 - .5) * .5, .05, (i >> 1) * .6 - .3, .9, i)}});
 for (const [x, z, ry] of [[-28, -24, .3], [34, -32, -.5], [-46, -40, -.2], [50, -46, -.2]]) {
  const y = L.ground(x, z);
  barrel(k, x + 1.2, y, z, .9, ry); barrel(k, x + 1.9, y, z + .3, .9, ry + 1); crate(k, x - 1.4, y + .22, z + .2, .6, .45, .45, ry); sack(k, x - .6, y, z + .5, 1, ry);
 }
 for (let i = 0; i < 14; i++) {const x = -96 + i * 1.8, z = -4 - i * .32; hurdle(k, x, L.ground(x, z), z, 1.8, .9, -.17)}
 firewood(k, 62, L.ground(62, -26), -26, 1.6, .9, .4); bench(k, -32, L.ground(-32, -14), -14, 1.6, .3);
 report(.62); yield;
 // ---- The hill town: stone houses and a keep inside a wall ----
 const town = new Mesher(77);
 const ty = L.ground(TOWN[0], TOWN[1]);
 for (let i = 0; i < 26; i++) {
  const a = i * 2.399, d = 8 + sqrt(i) * 7.5, x = TOWN[0] + cos(a) * d, z = TOWN[1] + sin(a) * d * .8;
  const b = building({w: 6 + (i % 3), d: 5, floors: 1 + (i % 3 ? 1 : 0), style: i % 4 ? 'stone' : 'render', roof: 'slate', seed: 100 + i, lit: .7}, new Mesher(900 + i));
  const g = b.k.build('Town house'); g.position.set(x, L.ground(x, z) - .1, z); g.rotation.y = -a + PI / 2; scene.add(g);
  if (i % 3 === 0) smoke.add(x, L.ground(x, z) + b.ridge + 1, z, 6, 9, 3, .16);
 }
 // Curtain wall with towers, and the keep.
 for (let i = 0; i < 40; i++) {
  const a = i / 40 * TAU, x = TOWN[0] + cos(a) * 54, z = TOWN[1] + sin(a) * 44, y = L.ground(x, z);
  town.box('stone', x, y + 2.4, z, 8.8, 6.4, 1.6, col(0xb3aa98, .9 + town.j(.08)), {ry: -a + PI / 2, uv: 2});
  if (i % 5 === 0) {town.box('stone', x, y + 4, z, 4, 9.5, 4, col(0xaaa190), {ry: -a, uv: 2}); town.box('slate', x, y + 9.8, z, 4.6, .6, 4.6, col(0x6a645c), {ry: -a})}
 }
 town.box('stone', TOWN[0] + 4, ty + 9, TOWN[1] - 6, 9, 22, 9, col(0xb8ae9c), {uv: 2.4});
 town.box('stone', TOWN[0] + 4, ty + 21.5, TOWN[1] - 6, 10, 2, 10, col(0xa89e8c), {uv: 2.4});
 for (const [dx, dz] of [[-4, -4], [4, -4], [4, 4], [-4, 4]]) town.box('stone', TOWN[0] + 4 + dx, ty + 23.4, TOWN[1] - 6 + dz, 2.2, 2.4, 2.2, col(0xa89e8c));
 scene.add(town.build('Hill town walls'));
 report(.72); yield;
 // ---- Trees: riverside willows and alders, field trees and hedges, hill woods ----
 const r = seeded(9001);
 const clear = (x, z) => hypot(x - br.x, z - br.z) < 12 || (z > 60 && abs(x - 10) < 70) || houses.some(([hx, hz, , s]) => hypot(x - hx, z - hz) < max(s.w, s.d) * .8 + 2.5) || lineDistance(ROAD, x, z) < 4.5;
 for (let i = 0; i < R.S.length - 6; i += 5) {
  const [x, z] = R.S[i]; if (z < -620 || z > 220) continue;
  const [x2, z2] = R.S[i + 5], l = hypot(x2 - x, z2 - z), nx = -(z2 - z) / l, nz = (x2 - x) / l;
  for (const s of [-1, 1]) {
   if (r() < .45) continue;
   const off = R.half[i] + 1.5 + r() * 4, tx = x + nx * s * off, tz = z + nz * s * off;
   if (clear(tx, tz)) continue;
   const big = z > -260, h = (big ? 8 : 9) + r() * 5;
   if (r() < .6) {broadleaf(k, tx, L.ground(tx, tz), tz, h + 2, [0x6f8240, 0x7a8a46, 0x5f7436, 0x8a9150][floor(r() * 4)], r); continue}
   riverTree(k, tx, L.ground(tx, tz), tz, {h, r0: .3 + r() * .2, hue: [0x7a8a46, 0x6f8240, 0x8a9150, 0x6a7a3a][floor(r() * 4)], lean: .08 + r() * .16, dir: atan2(-nz * s, -nx * s), boughs: 5 + floor(r() * 3), roots: false});
  }
 }
 // Reeds and tall grass along both banks near the view.
 const tuft = (x, z, h, w, lean) => {
  const y = L.ground(x, z) - .15, lo = col(0x4a5a2a), hi = col([0xb8a66a, 0x9aa050, 0xc8b878][floor(r() * 3)]);
  for (let q = 0; q < 3; q++) {const a = q * PI / 3 + r(0, 1), dx = cos(a) * w, dz = sin(a) * w, tx = lean * cos(a + 1), tz = lean * sin(a + 1); k.quad('reed', [x - dx, y, z - dz], [x + dx, y, z + dz], [x + dx + tx, y + h, z + dz + tz], [x - dx + tx, y + h, z - dz + tz], lo, hi, [0, 0, 1, 0, 1, 1, 0, 1])}
 };
 for (let i = 0; i < R.S.length - 2; i++) {
  const [x, z] = R.S[i]; if (z < -260 || z > 260) continue;
  const [x2, z2] = R.S[i + 1], l = hypot(x2 - x, z2 - z), nx = -(z2 - z) / l, nz = (x2 - x) / l;
  for (const sd of [-1, 1]) for (let q = 0; q < 2; q++) {
   if (r() < .35) continue;
   const off = R.half[i] - .6 + r() * 3.2, tx = x + nx * sd * off + r(-.5, .5), tz = z + nz * sd * off + r(-.5, .5);
   if (hypot(tx - br.x, tz - br.z) < 7) continue;
   tuft(tx, tz, 1 + r() * 1.3, .45 + r() * .3, r(-.2, .2));
  }
 }
 for (let i = 0; i < 7000; i++) {
  const x = r(-170, 210), z = r(-120, 195), {d, half} = R.at(x, z); if (d - half < 3 || clear(x, z) && !(z > 60)) continue;
  if (fieldAt(x, z).edge > .05 && d - half > 22) continue;
  tuft(x, z, .5 + r() * .6, .35 + r() * .25, r(-.15, .15));
 }
 report(.8); yield;
 // Hedgerows along the field edges (some gaps), and lone field trees.
 const hedge = (x, z, sc) => {const y = L.ground(x, z); crown(k, [x, y + .9 * sc, z], 1.5 * sc, [0x5f7034, 0x667838, 0x56662e][floor(r() * 3)], 4, y - 1, 2.6 * sc)};
 const okHedge = (x, z) => {if (abs(x) > 300 || z < -560 || z > 190) return false; const {d, half} = R.at(x, z); return d - half > 18 && L.ground(x, z) < 38 && !clear(x, z) && hypot(x, z - 60) < 560};
 for (let a = -16; a <= 16; a++) for (const along of [0, 1]) {
  for (let b = -900; b < 900; b += 2.3) {
   const seg = floor(b / (along ? FV : FU)); if (hash2(a * 31 + along, seg) < .28) continue;
   const [x, z] = along ? fieldXZ(a * FU, b) : fieldXZ(b, a * FV);
   if (okHedge(x, z)) hedge(x + r(-.6, .6), z + r(-.6, .6), .85 + r() * .45);
  }
 }
 for (let i = 0; i < 70; i++) {
  const x = r(-280, 280), z = r(-540, 170), {d, half} = R.at(x, z), h = L.ground(x, z);
  if (d - half > 22 && h < 36 && !clear(x, z) && fieldAt(x, z).edge > .15) broadleaf(k, x, h, z, 8 + r() * 5, [0x6f8240, 0x7a8a46, 0x5f7436][floor(r() * 3)], r);
 }
 report(.88); yield;
 // Woods on the hills: cheap trees, a trunk and a few leaf clouds each.
 for (let x = -620; x < 620; x += 7.5) {
  for (let z = -1100; z < 220; z += 7.5) {
   const jx = x + (hash2(x * 3, z) - .5) * 6, jz = z + (hash2(x, z * 3) - .5) * 6;
   const {d, half} = R.at(jx, jz), h = L.ground(jx, jz), w = woodAt(jx, jz, h, d - half);
   if (w < .25 || hash2(jx * 7, jz * 5) > w * .9) continue;
   const far = hypot(jx, jz - 60) > 420, s = (far ? 1.5 : 1) * (.8 + hash2(jx, jz) * .5), hue = [0x4f6430, 0x5b6e34, 0x667a3a, 0x48582c][floor(hash2(jz, jx) * 4)];
   if (!far && hash2(jz * 3, jx) < .35) {broadleaf(k, jx, h, jz, 9 * s, hue, r); continue}
   k.span('bark', [jx, h - .3, jz], [jx, h + 4 * s, jz], .28 * s, .16 * s, col(0x4a3c30), 5, false);
   crown(k, [jx, h + 5.6 * s, jz], 3.4 * s, hue, far ? 6 : 10, h, 9 * s);
   if (!far) crown(k, [jx, h + 7.6 * s, jz], 2.4 * s, hue, 6, h, 9 * s);
  }
  if (x % 75 < 7.5) yield;
 }
 const kit = k.build('Vale kit');
 kit.traverse(o => {if (o.isMesh) o.castShadow = o.receiveShadow = true});
 scene.add(kit);
 const sm = smoke.build('Vale smoke', 0xd8cfc0); scene.add(sm);
 report(.95); yield;
 // Low mist over the river and the meadows.
 const mistTex = canvas(256, (c, n) => {
  const rr = seeded(55); c.clearRect(0, 0, n, n);
  for (let i = 0; i < 70; i++) {const x = rr(0, n), y = rr(n * .3, n * .7), s = rr(20, 70), g = c.createRadialGradient(x, y, 0, x, y, s); g.addColorStop(0, 'rgba(255,240,220,.22)'); g.addColorStop(1, 'rgba(255,240,220,0)'); c.fillStyle = g; c.fillRect(0, 0, n, n)}
 });
 const mistM = new T.MeshBasicMaterial({map: mistTex, transparent: true, depthWrite: false, color: 0xfbe6c8, opacity: .32, fog: true});
 const mists = [];
 for (let i = 0; i < 7; i++) {
  const s = R.S[floor(330 + i * 80)], m = new T.Mesh(new T.PlaneGeometry(160, 26), mistM);
  m.position.set(s[0], 1.4 + i * .5, s[1]); m.rotation.x = -PI / 2 + .12; m.rotation.z = i * .7; m.renderOrder = 3; scene.add(m); mists.push(m);
 }
 // Birds crossing the evening sky.
 const birdM = new T.MeshBasicMaterial({color: 0x2a221c, side: T.DoubleSide, fog: true});
 const wingG = new T.BufferGeometry(); wingG.setAttribute('position', new T.Float32BufferAttribute([0, 0, 0, .9, .05, -.18, .2, 0, -.3], 3)); wingG.computeVertexNormals();
 const birds = [];
 for (let i = 0; i < 9; i++) {
  const b = new T.Group(); for (const s of [-1, 1]) {const w = new T.Mesh(wingG, birdM); w.scale.x = s; b.add(w)}
  b.userData = {ph: i * 1.7, o: new T.Vector3(-60 + i * 9 + (i % 3) * 4, 46 + (i % 4) * 3, -150 - (i % 3) * 14)}; b.scale.setScalar(1.6); scene.add(b); birds.push(b);
 }
 // Light: low gold sun from the south-west, cool sky fill.
 const sun = new T.DirectionalLight(0xffcf98, 2.6); sun.castShadow = true;
 sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, {left: -170, right: 170, top: 170, bottom: -170, near: 10, far: 900}); sun.shadow.bias = -.0004; sun.shadow.normalBias = .4;
 sun.position.copy(sunDir).multiplyScalar(400).add(new T.Vector3(0, 0, -40)); sun.target.position.set(0, 0, -40);
 const hemi = new T.HemisphereLight(0xc4d2e0, 0x6b5a40, 1.25);
 scene.add(sun, sun.target, hemi);
 report(1);
 return {smoke, sm, mists, birds, own: [...P.own, mistM, mistTex, birdM, wingG]};
}

// The camera's slow drift: a long lateral glide over the near bank, eased at
// both ends, with the look point sliding along the river toward the bridge.
const PATH = {from: [8, 16, 150], to: [30, 13, 124], lookA: [-6, -3, -50], lookB: [6, -4, -56], period: 95};
export function vista(host) {
 const r = renderer(host); if (!r) return null;
 const scene = new T.Scene(), cam = new T.PerspectiveCamera(40, innerWidth / innerHeight, .5, 6000), time = {value: 0};
 const draw = grader(r, {warm: [1.04, 1, .93], vignette: .38});
 const F = finishes(), glow0 = F.M.glow.emissiveIntensity;
 let parts = null, live = false, raf = 0, t0 = performance.now(), last = t0, hold = false, built = 0;
 const ready = new Promise(done => {
  const gen = buildVale(scene, time, f => {built = f});
  const step = async () => {
   for (;;) {
    const t = performance.now();
    let res;
    while (performance.now() - t < 14) {res = gen.next(); if (res.done) break}
    if (res?.done) {parts = res.value; break}
    await tick();
   }
   F.M.glow.emissiveIntensity = 1.35;
   done();
  };
  step().catch(e => {console.error('vista', e); done()});
 });
 const v = new T.Vector3(), la = new T.Vector3();
 function place(t) {
  const u = (t / PATH.period) % 2, k = u < 1 ? u : 2 - u, e = k * k * (3 - 2 * k);
  v.fromArray(PATH.from).lerp(la.fromArray(PATH.to), e); v.y += .8 * sin(t * .21);
  cam.position.copy(v);
  la.fromArray(PATH.lookA).lerp(new T.Vector3().fromArray(PATH.lookB), e);
  cam.lookAt(la);
 }
 function frame(now) {
  raf = requestAnimationFrame(frame);
  const dt = min(.05, (now - last) / 1000); last = now;
  if (hold) return;
  const t = (now - t0) / 1000 + 20; time.value = t;
  place(t);
  if (parts) {
   parts.smoke.update(t, cam, scene);
   parts.mists.forEach((m, i) => {m.position.x += sin(t * .05 + i) * dt * .4; m.material.map.offset.x = t * .004});
   parts.birds.forEach((b, i) => {
    const p = b.userData, s = (t * .035 + i * .11) % 1;
    b.position.copy(p.o).add(v.set(-220 + s * 440, 8 * sin(t * .3 + p.ph), -40 * sin(s * 3 + i)));
    b.rotation.y = -PI / 2 + .1 * sin(t * .2 + i);
    const f = sin(t * 6.5 + p.ph) * .5; b.children[0].rotation.z = f; b.children[1].rotation.z = -f;
   });
  }
  draw(scene, cam, t);
 }
 const onResize = () => {r.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix()};
 addEventListener('resize', onResize);
 const api = {
  canvas: r.domElement, ready, get progress() {return built},
  start() {if (live) return; live = true; hold = false; last = performance.now(); raf = requestAnimationFrame(frame)},
  // Keep the last frame on screen and stop drawing (the loading screen).
  hold() {hold = true},
  stop() {live = false; cancelAnimationFrame(raf)},
  dispose() {
   api.stop(); removeEventListener('resize', onResize);
   F.M.glow.emissiveIntensity = glow0;
   const shared = new Set([...Object.values(F.M), groundMaterials().ground]);
   scene.traverse(o => {
    if (o.geometry) o.geometry.dispose();
    const m = o.material; if (m && !shared.has(m) && !(parts?.own || []).includes(m)) {m.dispose?.()}
   });
   for (const x of parts?.own || []) x.dispose?.();
   draw.dispose(); r.dispose(); r.forceContextLoss?.(); r.domElement.remove();
  }
 };
 return api;
}

// ---- Character studio -------------------------------------------------------
export function studio(host, {look, L}) {
 const r = renderer(host); if (!r) return null;
 const scene = new T.Scene(), cam = new T.PerspectiveCamera(30, innerWidth / innerHeight, .05, 200), time = {value: 0};
 const draw = grader(r, {warm: [1.02, 1, .97], vignette: .46, lift: [.004, .004, .006]});
 const root = new T.Group(); root.name = 'Studio'; scene.add(root);
 // The cloth on a figure only steps near the game's focus (kit/figure.js):
 // stand the studio there.
 root.position.set(clothFocus.x, 0, clothFocus.z);
 scene.fog = new T.Fog(0x1a1712, 7, 26);
 // Backdrop: a deep curved wall, warm behind the figure, falling to shadow.
 const backM = new T.ShaderMaterial({side: T.BackSide, depthWrite: false, fog: false, uniforms: {time},
  vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: `varying vec3 p;uniform float time;
  float hash(vec2 q){vec3 r=fract(vec3(q.xyx)*.1031);r+=dot(r,r.yzx+33.33);return fract((r.x+r.y)*r.z);}
  float n(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
  void main(){vec3 d=normalize(p);
   float a=atan(d.x,-d.z), y=d.y;
   float spot=exp(-pow(a/.62,2.)-pow((y-.1)/.3,2.));
   vec3 c=mix(vec3(.035,.032,.03),vec3(.075,.068,.062),smoothstep(-.2,.6,y));
   c+=vec3(.36,.25,.15)*spot*.36+vec3(.1,.12,.14)*exp(-pow((a-1.2)/.5,2.)-pow((y-.3)/.4,2.))*.4;
   float m=n(vec2(a*3.,y*5.)+vec2(time*.02,0.))*.5+n(vec2(a*9.,y*14.))*.25;
   c*=.82+.36*m;
   c=mix(c,vec3(.03,.028,.025),smoothstep(-.05,-.35,y));
   gl_FragColor=vec4(c,1.);
   #include <colorspace_fragment>
  }`});
 const back = new T.Mesh(new T.SphereGeometry(30, 48, 24), backM); back.renderOrder = -10; root.add(back);
 // Floor: worn flagstones fading into the dark, and a dais with a bronze ring.
 const F = finishes();
 const floorTex = canvas(512, (c, n) => {
  const g = c.createRadialGradient(n / 2, n / 2, 0, n / 2, n / 2, n / 2);
  g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.3, 'rgba(255,255,255,.7)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  c.fillStyle = g; c.fillRect(0, 0, n, n);
 }, false);
 const floorM = new T.MeshStandardMaterial({color: 0x4a443c, map: F.tex.fieldstone, alphaMap: floorTex, transparent: true, roughness: .95, depthWrite: false});
 const floorG = new T.CircleGeometry(4.2, 64); floorG.rotateX(-PI / 2);
 const floor = new T.Mesh(floorG, floorM); floor.receiveShadow = true; root.add(floor);
 const dk = new Mesher(5);
 dk.lathe('stone', 0, 0, 0, [[0, 1.05], [.1, 1.05], [.14, 1.0], [.16, 0]], 48, col(0x9d9384));
 dk.lathe('iron', 0, .162, 0, [[0, .9], [.004, .9], [.006, .86], [0, .86]], 64, col(0xb08a4a));
 const dais = dk.build('Studio dais'); dais.traverse(o => {if (o.isMesh) {o.castShadow = false; o.receiveShadow = true}}); root.add(dais);
 // Light: warm key from the front left, cool rim from behind, soft fill.
 const key = new T.DirectionalLight(0xfff0dc, 2.35); key.position.set(-2.4, 4.2, 3.4); key.target.position.set(0, .9, 0);
 key.castShadow = true; key.shadow.mapSize.set(1024, 1024); Object.assign(key.shadow.camera, {left: -1.6, right: 1.6, top: 2.4, bottom: -.4, near: .5, far: 12}); key.shadow.bias = -.0006; key.shadow.normalBias = .02;
 const rim = new T.DirectionalLight(0xa9c4e6, 2.1); rim.position.set(2.6, 2.8, -3.2); rim.target.position.set(0, 1, 0);
 const rim2 = new T.DirectionalLight(0xffb070, .9); rim2.position.set(-3, 1.6, -2.4); rim2.target.position.set(0, 1, 0);
 const fill = new T.HemisphereLight(0xdcd6cc, 0x2a2018, 1.0);
 root.add(key, key.target, rim, rim.target, rim2, rim2.target, fill);
 // Dust drifting through the key light.
 const dustTex = canvas(64, (c, n) => {const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,240,210,1)'); g.addColorStop(1, 'rgba(255,240,210,0)'); c.fillStyle = g; c.fillRect(0, 0, n, n)}, false);
 const dn = 140, dp = new Float32Array(dn * 3), rnd = seeded(77);
 for (let i = 0; i < dn; i++) {dp[i * 3] = rnd(-2.2, 2.2); dp[i * 3 + 1] = rnd(0, 3); dp[i * 3 + 2] = rnd(-1.6, 1.8)}
 const dustG = new T.BufferGeometry(); dustG.setAttribute('position', new T.BufferAttribute(dp, 3));
 const dustM = new T.PointsMaterial({map: dustTex, size: .018, transparent: true, depthWrite: false, opacity: .5, color: 0xffe2b8, blending: T.AdditiveBlending});
 const dust = new T.Points(dustG, dustM); root.add(dust);
 // The figure.
 let fig = null, yaw = .35, spin = 0, zoom = 0, zoomTo = 0, drag = null, idle = 0;
 const holder = new T.Group(); holder.position.y = .162; root.add(holder);
 function dress(lk) {
  if (fig) {holder.remove(fig); fig.traverse(o => {if (o.isMesh && !o.userData.shared) o.geometry.dispose()}); fig.userData.body?.dispose()}
  fig = dressed(lk, L); fig.traverse(o => {if (o.isMesh) o.castShadow = o.receiveShadow = true});
  holder.add(fig); fig.userData.settle?.(20);
 }
 dress(look);
 // Camera: zoom 0 frames the whole figure, 1 the face. The figure stands at
 // `cx` of the screen width (the panel takes the left).
 let cx = .62;
 const tgt = new T.Vector3();
 function place() {
  const e = zoom * zoom * (3 - 2 * zoom), dist = lerp(4.6, 1.15, e), ty = lerp(1.0, 1.62, e), pitch = lerp(.1, .02, e);
  tgt.set(0, ty, 0).add(root.position);
  cam.position.set(root.position.x, ty + dist * sin(pitch) + .08, root.position.z + dist * cos(pitch));
  cam.lookAt(tgt);
  const w = innerWidth, h = innerHeight, off = (cx - .5) * w;
  cam.setViewOffset(w, h, -off, 0, w, h);
 }
 let raf = 0, last = performance.now(), t0 = last;
 function frame(now) {
  raf = requestAnimationFrame(frame);
  const dt = min(.05, (now - last) / 1000); last = now; const t = (now - t0) / 1000; time.value = t;
  // Inertia after a drag; a slow sway back toward the front when left alone.
  if (!drag) {yaw += spin * dt; spin *= exp(-dt * 3.2); idle += dt; if (idle > 6 && abs(spin) < .05) yaw += (sin(t * .25) * .45 - yaw) * min(1, dt * .25)}
  holder.rotation.y = yaw;
  zoom += (zoomTo - zoom) * min(1, dt * 4.5);
  if (fig) animate(fig, t, dt, {});
  for (let i = 0; i < dn; i++) {dp[i * 3 + 1] += dt * .05; dp[i * 3] += sin(t * .3 + i) * dt * .02; if (dp[i * 3 + 1] > 3) dp[i * 3 + 1] = 0}
  dustG.attributes.position.needsUpdate = true;
  place(); draw(scene, cam, t);
 }
 const el = r.domElement;
 el.style.cursor = 'grab';
 el.addEventListener('pointerdown', e => {drag = {x: e.clientX, t: performance.now()}; el.setPointerCapture(e.pointerId); el.style.cursor = 'grabbing'; idle = 0});
 el.addEventListener('pointermove', e => {if (!drag) return; const now = performance.now(), dx = e.clientX - drag.x; yaw += dx * .011; spin = dx * .011 / max(.008, (now - drag.t) / 1000); drag = {x: e.clientX, t: now}});
 const up = () => {if (!drag) return; if (performance.now() - drag.t > 80) spin = 0; drag = null; el.style.cursor = 'grab'};
 el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
 el.addEventListener('wheel', e => {e.preventDefault(); zoomTo = max(0, min(1, zoomTo - e.deltaY * .0012)); idle = 0}, {passive: false});
 el.addEventListener('dblclick', () => {yaw = 0; spin = 0; zoomTo = 0});
 const onResize = () => {r.setSize(innerWidth, innerHeight); cam.aspect = innerWidth / innerHeight; cam.updateProjectionMatrix()};
 addEventListener('resize', onResize);
 raf = requestAnimationFrame(frame);
 return {
  canvas: el, dress,
  get zoom() {return zoomTo}, set zoom(v) {zoomTo = max(0, min(1, v))},
  set centre(v) {cx = v},
  turn(d) {spin = 0; yaw += d; idle = 0},
  view(kind) {zoomTo = kind === 'head' ? .7 : kind === 'legs' ? 0 : kind === 'body' ? .18 : zoomTo; idle = 0},
  dispose() {
   cancelAnimationFrame(raf); removeEventListener('resize', onResize);
   if (fig) {fig.traverse(o => {if (o.isMesh && !o.userData.shared) o.geometry.dispose()}); fig.userData.body?.dispose()}
   for (const x of [backM, floorM, floorTex, dustTex, dustM, dustG, floorG, back.geometry]) x.dispose();
   dais.traverse(o => o.geometry?.dispose());
   draw.dispose(); r.dispose(); r.forceContextLoss?.(); el.remove();
  }
 };
}
