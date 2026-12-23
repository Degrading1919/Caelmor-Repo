// Character appearance on the shared human figure (kit/figure.js). The look
// array from the host picks the traveller's frame, skin, hair style and colour,
// and the colours of the top (tunic, cape and hood), legs and boots; the figure
// is built from that spec on the one shared figure material, so no shader
// program is ever added for a new look.
//
// look = [body, skin, hair, hairColour, top, legs, feet] (indices; host
// contract section 2). A lighter frame is slimmer and clean-shaven, a heavier
// frame broader and bearded (the look array has no beard entry).
import * as T from 'three';
import {human, traveller} from '../../kit/figure.js';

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

const hex = v => typeof v === 'number' ? v : new T.Color(v).getHex();
// A new traveller figure dressed by `look` (catalogue L).
export function figure(look, L = LOOK) {
 if (!valid(look, L)) look = L.default || LOOK.default;
 const at = (list, i) => hex(list[i] ?? list[0]);
 const p = human(traveller({build: L.body[look[0]] === 'b' ? 'b' : 'a', skin: at(L.skin, look[1]), hair: L.hair[look[2]] || 'cropped', hairColour: at(L.hairColour, look[3]),
  top: at(L.cloth, look[4]), legs: at(L.cloth, look[5]), feet: new T.Color(at(L.cloth, look[6])).multiplyScalar(.7).getHex(), beard: look.length > 7 ? (look[7] ? 'short' : 'none') : undefined}), 3, 'player');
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
 fresh.userData.rebind?.(target);
 target.scale.copy(fresh.scale);
 target.traverse(o => {if (o.isMesh) o.castShadow = o.receiveShadow = true});
 return target;
}

// The head group of any figure (players, peers, and the rig-built NPCs).
export function headOf(o) {let h = null; o?.traverse(c => {if (!h && c.name === 'Head') h = c}); return h}
