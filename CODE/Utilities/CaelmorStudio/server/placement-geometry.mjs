import * as T from 'three';
import { Mesher } from './kit/mesher.js';
import { plantKit } from './core/verge.js';
import { rng } from './core/world.js';
import { riverTree, stump } from './kit/trees.js';
import { barrel, crate, sack, bench, hurdle, basket, slatCrate, bucket, trestle, wheelbarrow, logPile, chair, table } from './kit/props.js';
import { H } from './whisperflow/land.js';

const draftScene = location.pathname.includes('/editor/');
const endpoint = draftScene ? '/api/world-placement' : '/api/world-placement/fixture';
const response = await fetch(endpoint);
if (!response.ok) throw Error((await response.json()).error || 'Placement source unavailable');
export const placement = await response.json();
const baseline = placement.original.transform;
const baseY = H(baseline.x, baseline.z);
export const library = new Map();
const factories = { barrel, crate, sack, bench, hurdle, basket, bucket, trestle, wheelbarrow, chair, table,
  'slat-crate': slatCrate, 'log-pile': logPile, 'river-tree': riverTree,
  stump: (k, x, y, z) => stump(k, x, y, z, .34) };

export function isolateTimber(mesher, draw) {
  const original = mesher.f;
  mesher.f = {};
  try {
    draw();
    const mesh = mesher.build('Camp spare timber stack');
    const transform = new T.Matrix4().makeRotationY(baseline.yaw * Math.PI / 180);
    transform.setPosition(baseline.x, baseY, baseline.z).invert();
    mesh.traverse(node => { if (node.isMesh) node.geometry.applyMatrix4(transform); });
    return mesh;
  } finally { mesher.f = original; }
}
export function setTransform(group, transform) {
  group.position.set(transform.x, H(transform.x, transform.z) + transform.offset, transform.z);
  group.rotation.y = transform.yaw * Math.PI / 180;
}
export function makeInstance(asset) {
  if (!library.has(asset)) {
    const plant = asset === 'river-tree' || asset === 'stump' ? plantKit({ value: 0 }, { value: 0 }, rng) : undefined;
    const mesher = new Mesher(9041, plant ? { bark: plant.bark, leaf: plant.leaf } : {});
    factories[asset](mesher, 0, 0, 0);
    library.set(asset, Object.freeze(mesher.build(asset)));
  }
  return library.get(asset).clone(true);
}
export function mountPlacements(parent, timber) {
  library.set('camp-timber', timber);
  for (const row of placement.state.placements) {
    const group = makeInstance(row.asset);
    group.name = row.id;
    group.userData.studioPlacement = row.id;
    setTransform(group, row.transform);
    parent.add(group);
  }
}
