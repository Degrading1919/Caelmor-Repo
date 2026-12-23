// Character appearance on the existing traveller rig (whisperflow/caravan.js
// make('player')), without changing the rig. The rig bakes its palette into
// vertex colours, so the build runs with its palette swapped for sentinel
// colours (exact hex matches only, for the length of one synchronous make()
// call); each sentinel vertex is then repainted from the look, keeping the
// rig's own shading factor. Hair styles add a few vertex-coloured pieces on
// the same material, so no new shader program is ever compiled.
//
// look = [body, skin, hair, hairColour, top, legs, feet] (indices; host
// contract section 2). top dyes the mantle, collar and hood; legs the
// breeches; feet the boots and gaiter wraps.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {make} from '../../whisperflow/caravan.js';

// Used only until the host catalogue arrives (it replaces these).
export const LOOK = {
 body: ['a', 'b'],
 skin: ['#f1d3bc', '#dcb08f', '#bf8f6a', '#9c6b4a', '#77492f', '#4f3020'],
 hair: ['cropped', 'tied', 'long', 'braided', 'shaved', 'hooded'],
 hairColour: ['#2a1e17', '#4b3222', '#7a5233', '#a7794a', '#c9b08a', '#8d8a84'],
 cloth: ['#8a7a5e', '#5f5a4c', '#6d4b35', '#4f5f45', '#3f4d5a', '#7a3f32', '#a08a4f', '#2f2c29'],
 sizes: [2, 6, 6, 6, 8, 8, 8], default: [0, 2, 0, 1, 0, 1, 2]
};
export const HAIR_NAMES = {cropped: 'Cropped', tied: 'Tied back', long: 'Long', braided: 'Braided', shaved: 'Shaved', hooded: 'Hooded'};
export function catalogue(cat) {return cat?.look ? {...LOOK, ...cat.look} : LOOK}
export function valid(look, L = LOOK) {return Array.isArray(look) && look.length >= 7 && look.every((v, i) => i >= 7 || Number.isInteger(v) && v >= 0 && v < L.sizes[i])}

// The player rig (make('player', 3)) palette.
const SMOCK = 0x644533, COLLAR = 0x355761, FLESH = 0xa46949, HAIR = 0x533420, LEG = 0x42332e, DARK = 0x513326;
const ROLES = [['collar', COLLAR, 0x00ff00], ['flesh', FLESH, 0x0000ff], ['hair', HAIR, 0xffff00], ['leg', LEG, 0x00ffff], ['dark', DARK, 0xff00ff], ['smock', SMOCK, 0xff0000]];
const swap = new Map(ROLES.map(([, from, to]) => [from, to]));
const lin = hex => new T.Color(hex);
function role(r, g, b) {
 const R = r > 1e-6, G = g > 1e-6, B = b > 1e-6;
 const m = Math.max(r, g, b);
 const eq = (a, c) => Math.abs(a - c) < m * 1e-3;
 if (R && !G && !B) return 'smock';
 if (!R && G && !B) return 'collar';
 if (!R && !G && B) return 'flesh';
 if (R && G && !B && eq(r, g)) return 'hair';
 if (!R && G && B && eq(g, b)) return 'leg';
 if (R && !G && B && eq(r, b)) return 'dark';
 return null;
}
function buildRig() {
 const proto = T.Color.prototype, setHex = proto.setHex;
 proto.setHex = function (hex, cs) {const m = swap.get(hex); return setHex.call(this, m ?? hex, cs)};
 try {return make('player', 3)} finally {proto.setHex = setHex}
}
// Coloured pieces for hair styles, in the head's frame.
function piece(list, g, hex, shade = [.82, 1.04]) {
 const c = lin(hex), a = g.attributes.position, cols = [];
 g.computeBoundingBox(); const bb = g.boundingBox;
 for (let i = 0; i < a.count; i++) {const h = (a.getY(i) - bb.min.y) / (bb.max.y - bb.min.y || 1), q = shade[0] + (shade[1] - shade[0]) * h; cols.push(c.r * q, c.g * q, c.b * q)}
 g.setAttribute('color', new T.Float32BufferAttribute(cols, 3));
 for (const k of Object.keys(g.attributes)) if (k !== 'position' && k !== 'normal' && k !== 'color' && k !== 'uv') g.deleteAttribute(k);
 if (!g.attributes.uv) g.setAttribute('uv', new T.Float32BufferAttribute(new Float32Array(a.count * 2), 2));
 list.push(g.index ? g.toNonIndexed() : g);
}
function ball(list, hex, x, y, z, rx, ry, rz, n = 9) {piece(list, new T.SphereGeometry(1, n, Math.max(5, n >> 1)).scale(rx, ry, rz).translate(x, y, z), hex)}
function rod(list, hex, a, b, r0, r1 = r0, n = 7) {
 const A = new T.Vector3(...a), B = new T.Vector3(...b), L = A.distanceTo(B);
 const g = new T.CylinderGeometry(r1, r0, L, n), q = new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), B.clone().sub(A).normalize());
 g.applyQuaternion(q); const m = A.clone().add(B).multiplyScalar(.5); g.translate(m.x, m.y, m.z); piece(list, g, hex);
}
function hairPieces(style, hair, hood) {
 const list = [];
 if (style === 'tied') {
  ball(list, hair, 0, .2, -.15, .062, .058, .06);
  rod(list, hair, [0, .19, -.18], [0, .03, -.215], .036, .024);
  ball(list, hair, 0, .02, -.215, .026, .034, .026, 7);
 } else if (style === 'long') {
  rod(list, hair, [0, .2, -.07], [0, -.13, -.13], .128, .108, 12);
  for (const k of [-1, 1]) rod(list, hair, [k * .1, .15, .02], [k * .118, -.07, -.03], .038, .03);
 } else if (style === 'braided') {
  for (const k of [-1, 1]) {
   rod(list, hair, [k * .095, .14, -.06], [k * .115, -.16, -.03], .029, .022);
   for (let i = 0; i < 4; i++) ball(list, hair, k * (.099 + i * .005), .1 - i * .075, -.052 + i * .006, .032, .03, .032, 7);
  }
 } else if (style === 'hooded') {
  const g = new T.SphereGeometry(1, 14, 10, 0, Math.PI * 2, 0, Math.PI * .62).scale(.166, .19, .18).rotateX(-.42).translate(0, .16, -.035);
  piece(list, g, hood, [.7, 1]);
  rod(list, hood, [0, .1, -.14], [0, -.06, -.2], .1, .13, 10);
 }
 return list.length ? mergeGeometries(list) : null;
}

// A new traveller figure dressed by `look` (catalogue L). Returns the make() group.
export function figure(look, L = LOOK) {
 if (!valid(look, L)) look = L.default || LOOK.default;
 const p = buildRig();
 const pick = (list, i) => lin(list[i] ?? list[0]);
 const skin = pick(L.skin, look[1]), hair = pick(L.hairColour, look[3]), top = pick(L.cloth, look[4]), legs = pick(L.cloth, look[5]), feet = pick(L.cloth, look[6]);
 const style = L.hair[look[2]] || 'cropped', beard = look.length > 7 ? look[7] : 1;
 const orig = Object.fromEntries(ROLES.map(([name, hex]) => [name, lin(hex)]));
 const stubble = skin.clone().lerp(hair, .32);
 const c = new T.Color();
 p.traverse(o => {
  if (!o.isMesh || !o.geometry.attributes.color) return;
  const part = o.parent?.name || '', foot = part === 'Boot' || part === 'Gaiter', head = part === 'Head';
  const col = o.geometry.attributes.color, pos = o.geometry.attributes.position;
  let moved = false;
  for (let i = 0; i < col.count; i++) {
   const r = col.getX(i), g = col.getY(i), b = col.getZ(i), k = role(r, g, b);
   if (!k) continue;
   const q = Math.max(r, g, b);
   if (k === 'collar') c.copy(top);
   else if (k === 'flesh') c.copy(skin);
   else if (k === 'leg') c.copy(legs);
   else if (k === 'dark') c.copy(foot ? feet : orig.dark);
   else if (k === 'smock') c.copy(orig.smock);
   else if (k === 'hair') {
    c.copy(hair);
    if (head) {
     const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i), jaw = y < .1 && z > .03, brow = z > .1 && y > .13 && y < .16;
     if (jaw && !beard) {pos.setXYZ(i, x * .5, .09, .05); moved = true}
     else if (!jaw && !brow && (style === 'shaved' || style === 'hooded')) {
      if (style === 'shaved') c.copy(stubble);
      pos.setXYZ(i, x * .93, .126 + (y - .126) * .93, -.006 + (z + .006) * .93); moved = true;
     }
    }
   }
   col.setXYZ(i, c.r * q, c.g * q, c.b * q);
  }
  col.needsUpdate = true;
  if (moved) {pos.needsUpdate = true; o.geometry.computeVertexNormals(); o.geometry.computeBoundingSphere()}
 });
 let headGroup = null, mat = null;
 p.traverse(o => {if (o.name === 'Head') headGroup = o; if (!mat && o.isMesh && o.parent?.name === 'Head') mat = o.material});
 const extra = headGroup && mat && hairPieces(style, L.hairColour[look[3]] ?? '#4b3222', L.cloth[look[4]] ?? '#8a7a5e');
 if (extra) {const m = new T.Mesh(extra, mat); m.name = 'Hair style'; m.castShadow = m.receiveShadow = true; headGroup.add(m)}
 if (L.body[look[0]] === 'b') p.scale.set(1.08, .97, 1.1); else p.scale.set(.97, 1.01, .97);
 p.userData.look = look.join(',');
 return p;
}

// Re-dress an existing figure object in place (the player keeps its identity
// for net.js and anim.js; children flagged userData.keep stay attached).
export function dress(target, look, L = LOOK) {
 const fresh = figure(look, L);
 for (const ch of [...target.children]) {
  if (ch.userData.keep) continue;
  target.remove(ch); ch.traverse(m => {if (m.isMesh) m.geometry.dispose()});
 }
 for (const ch of [...fresh.children]) target.add(ch);
 target.userData.tick = fresh.userData.tick; target.userData.look = fresh.userData.look;
 target.scale.copy(fresh.scale);
 target.traverse(o => {if (o.isMesh) o.castShadow = o.receiveShadow = true});
 return target;
}

// The head group of any figure (players, peers, and the rig-built NPCs).
export function headOf(o) {let h = null; o?.traverse(c => {if (!h && c.name === 'Head') h = c}); return h}
