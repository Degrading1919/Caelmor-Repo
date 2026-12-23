// Bake idle figures (from ctx.make) into one mesh per material so a crowd costs
// a handful of draw calls. Baked figures do not animate: use for people standing,
// queueing or listening, and keep walkers as live residents.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

export function bake(figures, name = 'Crowd') {
 const sets = new Map();
 for (const f of figures) {
  f.updateMatrixWorld(true);
  f.traverse(o => {
   if (!o.isMesh || !o.visible) return;
   let g = o.geometry.index ? o.geometry.toNonIndexed() : o.geometry.clone();
   g.applyMatrix4(o.matrixWorld);
   if (!sets.has(o.material)) sets.set(o.material, []);
   sets.get(o.material).push(g);
  });
 }
 const group = new T.Group(); group.name = name;
 for (const [m, list] of sets) {
  // Keep only attributes every piece shares so the merge succeeds.
  const keys = Object.keys(list[0].attributes).filter(k => list.every(g => g.attributes[k]));
  for (const g of list) for (const k of Object.keys(g.attributes)) if (!keys.includes(k)) g.deleteAttribute(k);
  for (const g of list) g.morphAttributes = {};
  const merged = mergeGeometries(list, false); if (!merged) continue;
  const mesh = new T.Mesh(merged, m); mesh.castShadow = mesh.receiveShadow = true; mesh.name = name + ' / ' + (m.name || 'mat');
  group.add(mesh);
 }
 return group;
}
