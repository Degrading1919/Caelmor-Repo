// Character appearance on the shared human figure (kit/figure.js). The look
// array from the host picks the traveller's body, skin, hair style and colour,
// and the colours of the top (tunic, cape and hood), legs and boots, and, when
// the host catalogue lists facial hair, the beard; the figure is built from
// that spec on the one shared figure material, so no shader program is ever
// added for a new look.
//
// look = [body, skin, hair, hairColour, top, legs, feet, beard?] (indices; host
// contract section 2). The host lists decide what exists and in what order;
// the tables below only say what the client knows about each catalogue id
// (its label, who it suits). Body 'a' is the female figure and 'b' the male
// one (the old "lighter" and "heavier" frames drew exactly these, so stored
// looks keep their appearance). A seven-entry look has no beard slot: the male
// figure then wears the short beard it always had.
import * as T from 'three';
import {human, traveller} from '../../kit/figure.js';
import * as glb from '../../kit/body.js';

// Used only until the host catalogue arrives (it replaces these).
export const LOOK = {
 body: ['a', 'b'],
 skin: ['#f1d3bc', '#dcb08f', '#bf8f6a', '#9c6b4a', '#77492f', '#4f3020'],
 hair: ['cropped', 'tied', 'long', 'braided', 'shaved', 'hooded'],
 hairColour: ['#2a1e17', '#4b3222', '#7a5233', '#a7794a', '#c9b08a', '#8d8a84'],
 cloth: ['#8a7a5e', '#5f5a4c', '#6d4b35', '#4f5f45', '#3f4d5a', '#7a3f32', '#a08a4f', '#2f2c29'],
 sizes: [2, 6, 6, 6, 8, 8, 8], default: [0, 2, 0, 1, 0, 1, 2]
};
// Catalogue ids the client can draw. `suits`: 'm' or 'f' when a style is offered
// to one body only (both otherwise). New base bodies add ids here and in the host list.
export const BODY = {a: {label: 'Female', sex: 'f'}, b: {label: 'Male', sex: 'm'}};
export const HAIR = {
 cropped: {label: 'Cropped'}, tied: {label: 'Tied back'}, long: {label: 'Long'}, braided: {label: 'Braided'},
 shaved: {label: 'Shaved'}, hooded: {label: 'Hooded'}, bald: {label: 'Bald', suits: 'm'}, bun: {label: 'Bun'},
 swept: {label: 'Swept back'}, shaggy: {label: 'Shaggy'}, topknot: {label: 'Topknot'}, crown: {label: 'Braided crown'},
 loose: {label: 'Loose waves'}, plait: {label: 'Long plait'}
};
export const BEARD = {none: {label: 'Clean-shaven'}, stubble: {label: 'Stubble'}, moustache: {label: 'Moustache'}, goatee: {label: 'Goatee'}, short: {label: 'Short beard'}, full: {label: 'Full beard'}};
export const HAIR_NAMES = Object.fromEntries(Object.entries(HAIR).map(([k, v]) => [k, v.label]));
// What character creation offers, in order. `i` is the look index, `list` the
// catalogue list; a slot whose index the host does not size is not offered.
export const SLOTS = [
 {key: 'body', i: 0, kind: 'body', list: 'body', label: 'Body'},
 {key: 'hair', i: 2, kind: 'style', list: 'hair', names: HAIR, label: 'Hair', group: 'Head', view: 'head'},
 {key: 'beard', i: 7, kind: 'style', list: 'beard', names: BEARD, label: 'Facial hair', group: 'Head', view: 'head', suits: 'm'},
 {key: 'hairColour', i: 3, kind: 'colour', list: 'hairColour', label: 'Hair colour', group: 'Head', view: 'head'},
 {key: 'skin', i: 1, kind: 'colour', list: 'skin', label: 'Skin', group: 'Body', view: 'body'},
 {key: 'top', i: 4, kind: 'colour', list: 'cloth', label: 'Mantle and hood', group: 'Clothing', view: 'body'},
 {key: 'legs', i: 5, kind: 'colour', list: 'cloth', label: 'Breeches', group: 'Clothing', view: 'legs'},
 {key: 'feet', i: 6, kind: 'colour', list: 'cloth', label: 'Boots', group: 'Clothing', view: 'legs'}
];
export function catalogue(cat) {return cat?.look ? {...LOOK, ...cat.look} : LOOK}
export function valid(look, L = LOOK) {return Array.isArray(look) && look.length >= 7 && look.every((v, i) => i >= L.sizes.length || Number.isInteger(v) && v >= 0 && v < L.sizes[i])}
// The body's sex ('m' or 'f') for a look.
export const sexOf = (look, L = LOOK) => BODY[L.body[look[0]]]?.sex || (L.body[look[0]] === 'b' ? 'm' : 'f');
// Whether a catalogue entry suits this look's body (and the slot is offered at all).
export function suits(slot, id, look, L = LOOK) {
 const sex = sexOf(look, L);
 if (slot.suits && slot.suits !== sex) return false;
 const s = slot.names?.[id]?.suits; return !s || s === sex;
}
// The look the host stores: exactly as many entries as the catalogue sizes,
// with any missing slot filled (facial hair: the male figure's old short beard).
export function normal(look, L = LOOK) {
 const out = look.slice(0, L.sizes.length);
 while (out.length < L.sizes.length) {
  const i = out.length, beard = L.beard || [];
  out.push(i === 7 ? Math.max(0, sexOf(out, L) === 'm' ? beard.indexOf('short') : beard.indexOf('none')) : 0);
 }
 return out;
}

const hex = v => typeof v === 'number' ? v : new T.Color(v).getHex();
// The colours and ids of a look, as kit/body.js takes them.
function glbLook(look, L) {
 const at = (list, i) => hex(list[i] ?? list[0]);
 return {body: L.body[look[0]], skin: at(L.skin, look[1]), hair: L.hair[look[2]] || 'cropped', hairColour: at(L.hairColour, look[3]),
  top: at(L.cloth, look[4]), legs: at(L.cloth, look[5]), feet: new T.Color(at(L.cloth, look[6])).multiplyScalar(.7).getHex()};
}
// A GLB body for this look when the switch is on and its file has loaded (kit/body.js).
function glbFigure(look, L) {
 if (!glb.enabled()) return null;
 const lk = glbLook(look, L), o = glb.create(lk);
 if (!o) return null;
 o.userData.body.dress(lk); o.userData.look = look.join(',');
 return o;
}
// A new traveller figure dressed by `look` (catalogue L).
export function figure(look, L = LOOK) {
 if (!valid(look, L)) look = L.default || LOOK.default;
 const g = glbFigure(look, L); if (g) return g;
 const at = (list, i) => hex(list[i] ?? list[0]);
 const male = sexOf(look, L) === 'm';
 const beard = L.beard && look.length > 7 ? (male ? L.beard[look[7]] || 'none' : 'none') : undefined;
 const p = human(traveller({build: male ? 'b' : 'a', skin: at(L.skin, look[1]), hair: L.hair[look[2]] || 'cropped', hairColour: at(L.hairColour, look[3]),
  top: at(L.cloth, look[4]), legs: at(L.cloth, look[5]), feet: new T.Color(at(L.cloth, look[6])).multiplyScalar(.7).getHex(), beard}), 3, 'player');
 p.userData.look = look.join(',');
 return p;
}

// Re-dress an existing figure object in place (the player keeps its identity
// for net.js and anim.js; children flagged userData.keep stay attached).
export function dress(target, look, L = LOOK) {
 if (!valid(look, L)) look = L.default || LOOK.default;
 // A GLB body re-dresses in place when the body file stays the same.
 const B = target.userData.body;
 if (B && glb.enabled() && glb.fileFor(L.body[look[0]]) === B.name) {B.dress(glbLook(look, L)); target.userData.look = look.join(','); return target}
 const fresh = figure(look, L);
 for (const ch of [...target.children]) {
  if (ch.userData.keep) continue;
  target.remove(ch); ch.traverse(m => {if (m.isMesh && !m.userData.shared) m.geometry.dispose()});
 }
 B?.dispose(); target.userData.body = fresh.userData.body; target.userData.wield = null;
 for (const ch of [...fresh.children]) target.add(ch);
 target.userData.tick = fresh.userData.tick; target.userData.look = fresh.userData.look;
 if (fresh.userData.body) {target.userData.cloth = target.userData.settle = target.userData.rebind = undefined}
 fresh.userData.rebind?.(target);
 target.scale.copy(fresh.scale);
 target.traverse(o => {if (o.isMesh) o.castShadow = o.receiveShadow = true});
 return target;
}

// The head group of any figure (players, peers, and the rig-built NPCs).
export function headOf(o) {let h = null; o?.traverse(c => {if (!h && c.name === 'Head') h = c}); return h}
