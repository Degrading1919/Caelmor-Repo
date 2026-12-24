// The item in a figure's main hand, drawn in the right fist (art pass B5, 12/24
// playthrough: "when the hatchet is equipped you do not see it on the character").
// RuneScape reference: a wielded weapon always shows in the character's hand
// (oldschool.runescape.wiki/w/Worn_Equipment, the weapon slot). Models are
// Caelmor's own, built from the shared finishes (no new shader programs), one
// small mesh per attach. Presentation only: the host's gear decides what is held.
import * as T from 'three';
import {Mesher, col} from '../kit/mesher.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';

// Modelled items (kit/items/<id>.glb from tools/char/import_item.py): origin at
// the grip, haft along +Y, edge toward -X. They replace the built shape once
// loaded, in the figure's fist and a GLB body's grip alike.
const MODELS = {crew_hatchet: 'crew_hatchet'};
const models = new Map(), loads = new Map();
let gltf = null;
// The loaded model of an item, or null (none, or not loaded yet; this starts the load).
function modelled(id) {
 const file = MODELS[id]; if (!file) return null;
 if (!loads.has(file)) {
  models.set(file, null);
  gltf ??= new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  loads.set(file, gltf.loadAsync(new URL('../kit/items/' + file + '.glb', import.meta.url).href).then(g => {
   g.scene.traverse(m => {if (m.isMesh) {m.castShadow = true; m.receiveShadow = false; m.userData.shared = true}});
   models.set(file, g.scene); return g.scene;
  }).catch(e => {console.warn('item model', file, String(e)); return null}));
 }
 return models.get(file);
}
// The item's model once loaded (null when it has none or the load fails), for
// core/ui/iconsmith.js. Its axes: origin at the grip, haft +Y, edge -X.
export function itemModel(id) {modelled(id); const f = MODELS[id]; return f ? loads.get(f) : Promise.resolve(null)}
// Item axes into the hand frame used by model(): +Y (haft) to +z, -X (edge) to -y.
const ITEM_TO_HAND = new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(new T.Vector3(0, 1, 0), new T.Vector3(0, 0, 1), new T.Vector3(1, 0, 0)));

const {PI} = Math;
// Shapes by item family, in the fist's frame (Cuff group: the hand at y -.31,
// z .05, +z forward, +y up the arm). The grip sits in the fist.
// `grip`: the model is built in a GLB body's grip frame (kit/body.js), whose
// origin is already the fist.
function model(id, grip) {
 const src = modelled(id);
 if (src) {
  const g = new T.Group(); g.name = 'Wielded'; g.userData.modelled = true;
  const tip = new T.Group(); tip.position.set(0, grip ? 0 : -.31, grip ? 0 : .05); tip.rotation.x = -.35; g.add(tip);
  const m = src.clone(); m.quaternion.copy(ITEM_TO_HAND); tip.add(m);
  return g;
 }
 const k = new Mesher(id.length * 13 + 7), haft = col(0x7a5a3a), dark = col(0x4a3524), iron = col(0x6d6a66), steel = col(0x9aa0a4), edge = col(0xc9ccca);
 k.push(0, grip ? 0 : -.31, grip ? 0 : .05, 0, -.35, 0);   // tip the haft forward and a little down, as a tool carried at the side
 if (/bow/.test(id)) {
  // A short hunting bow held upright by the grip: two limbs and a string.
  k.span('oak', [0, -.02, 0], [0, .5, -.06], .016, .011, haft, 6); k.span('oak', [0, -.02, 0], [0, -.52, -.06], .016, .011, haft, 6);
  k.span('oak', [0, .05, .012], [0, -.07, .012], .022, .022, dark, 6);
  k.span('plain', [0, .5, -.06], [0, -.52, -.06], .003, .003, col(0xd8cfb2), 3);
 } else if (/knife/.test(id)) {
  k.span('oak', [0, 0, -.05], [0, 0, .06], .017, .015, dark, 6);
  k.box('iron', 0, 0, .065, .05, .012, .012, iron);
  k.box('iron', 0, -.006, .15, .006, .03, .16, steel);
  k.box('iron', 0, -.02, .15, .004, .008, .15, edge);
 } else {
  // Hatchets and axes: an ash haft out of the fist, an iron head at the far end.
  const big = /steel|iron_axe/.test(id), L = big ? .62 : .5, metal = /steel/.test(id) ? steel : iron;
  k.span('oak', [0, 0, -.1], [0, 0, L], .019, .017, haft, 6);
  k.span('oak', [0, 0, -.12], [0, 0, -.09], .022, .022, dark, 6);
  k.push(0, 0, L - .04);
  k.box('iron', 0, .01, 0, .034, .06, .07, metal);                 // eye around the haft
  k.box('iron', 0, -.075, .005, .02, .11, .1, metal);             // cheek tapering to the bit
  k.box('iron', 0, -.14, .005, .012, .03, big ? .17 : .14, edge); // the bit, bright where it is honed
  k.box('iron', 0, .055, 0, .03, .03, .05, metal);                // poll
  k.pop();
 }
 k.pop();
 const g = k.build('Wielded ' + id);
 g.name = 'Wielded'; g.traverse(m => {if (m.isMesh) {m.castShadow = true; m.receiveShadow = false}});
 return g;
}
// The right fist: of the two Cuff groups, the one on the figure's right (-x, the
// figure facing +z).
function fist(o) {
 let best = null;
 o.traverse(c => {if (c.name === 'Cuff' && c.parent?.name === 'Sleeve' && c.parent.position.x < 0 && !best) best = c});
 return best;
}
const inside = (c, o) => {for (let p = c; p; p = p.parent) if (p === o) return true; return false};
// Idempotent, cheap per frame: (re)attach when the item changes or the rig was re-dressed.
export function wield(o, id) {
 if (!o) return;
 const w = o.userData.wield;
 id = id || '';
 if (w && w.id === id && (!w.obj || inside(w.obj, o)) && (w.obj?.userData.modelled || !modelled(id))) return;
 if (w?.obj) {w.obj.parent?.remove(w.obj); w.obj.traverse(m => {if (!m.userData.shared) m.geometry?.dispose()})}
 o.userData.wield = {id, obj: null};
 o.userData.body?.hold(!!id);
 if (!id) return;
 // A GLB body holds it on its socket_hand_R grip frame (kit/body.js).
 const grip = o.userData.body?.socket('hand_R'), hand = grip || fist(o); if (!hand) return;
 const g = model(id, !!grip); hand.add(g); o.userData.wield.obj = g;
}
