// Palette recolouring for painted items: the base colour map stays one shared texture. Each pixel's lightness is
// looked up in a small table, one row per _PART zone, that maps the painted palette onto another material's palette.
// tint: {from: [zone 0..4 material names], to: [...]}; null keeps a zone as painted.
import * as T from 'three';
let lib = null; const tables = new Map();
const lin = c => c > .04045 ? ((c + .055) / 1.055) ** 2.4 : c / 12.92;
const lab = h => {const [r, g, b] = [1, 3, 5].map(i => lin(parseInt(h.slice(i, i + 2), 16) / 255)), l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b); return [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s]};
const interp = (x, X, Y) => {if (x <= X[0]) return Y[0]; for (let i = 1; i < X.length; i++) if (x <= X[i]) {const t = (x - X[i - 1]) / (X[i] - X[i - 1]); return Y[i - 1] + (Y[i] - Y[i - 1]) * t} return Y.at(-1)};
export async function recolour(tint) {
 lib ??= await (await fetch('/Lowmark/research/asset_production/textures/materials/library.json')).json();
 const key = JSON.stringify(tint); let tex = tables.get(key);
 if (!tex) {
  const N = 128, d = new Float32Array(N * 5 * 4);      // OKLab: new lightness, new a, new b, and 1 where the zone is recoloured
  for (let z = 0; z < 5; z++) {const f = lib[tint.from[z]], t = lib[tint.to[z]]; if (!f || !t) continue; const F = f.ramp.map(lab), G = t.ramp.map(lab);
   for (let i = 0; i < N; i++) {const v = interp((i + .5) / N, F.map(q => q[0]), f.pos); for (let k = 0; k < 3; k++) d[(z * N + i) * 4 + k] = interp(v, t.pos, G.map(q => q[k])); d[(z * N + i) * 4 + 3] = 1}}
  tex = new T.DataTexture(d, N, 5, T.RGBAFormat, T.FloatType); tex.needsUpdate = true; tables.set(key, tex);
 }
 return src => {const m = src.clone(); m.onBeforeCompile = p => {p.uniforms.tintTable = {value: tex};
  p.vertexShader = p.vertexShader.replace('#include <common>', '#include <common>\nattribute float _part; varying float vZone;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvZone = _part;');
  p.fragmentShader = p.fragmentShader.replace('#include <common>', `#include <common>
uniform sampler2D tintTable; varying float vZone;
vec3 tinted(vec3 c) {
 vec3 q = pow(max(vec3(dot(c, vec3(.4122214708, .5363325363, .0514459929)), dot(c, vec3(.2119034982, .6806995451, .1073969566)), dot(c, vec3(.0883024619, .2817188376, .6299787005))), 0.), vec3(1. / 3.));
 float L = dot(q, vec3(.2104542553, .793617785, -.0040720468)) * 128. - .5, y = clamp(floor(vZone + .5), 0., 4.); int i = int(clamp(floor(L), 0., 126.));
 vec4 t = mix(texelFetch(tintTable, ivec2(i, int(y)), 0), texelFetch(tintTable, ivec2(i + 1, int(y)), 0), clamp(L - float(i), 0., 1.)); if (t.a < .5) return c;
 vec3 r = vec3(t.x + .3963377774 * t.y + .2158037573 * t.z, t.x - .1055613458 * t.y - .0638541728 * t.z, t.x - .0894841775 * t.y - 1.291485548 * t.z); r = r * r * r;
 return max(vec3(dot(r, vec3(4.0767416621, -3.3077115913, .2309699292)), dot(r, vec3(-1.2684380046, 2.6097574011, -.3413193965)), dot(r, vec3(-.0041960863, -.7034186147, 1.707614701))), 0.);
}`).replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = tinted(diffuseColor.rgb);')}; m.customProgramCacheKey = () => 'caelmor-tint'; return m};
}
