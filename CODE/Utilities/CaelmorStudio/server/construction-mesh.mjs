import * as T from 'three';
import { Mesher, col } from './kit/mesher.js';
import { roof } from './kit/masonry.js';

const templates = new Map();
export function prototype(part, cover = 'thatch') {
  const key = [part.kind, ...part.size, part.kind === 'roof' ? cover : ''].join('/');
  if (templates.has(key)) return templates.get(key);
  const [w, h, d] = part.size, k = new Mesher(42381);
  const timber = 0x866749;
  const box = (material, x, y, z, width, height, depth, tone = timber) =>
    k.box(material, x, y, z, width, height, depth, k.tone(tone, .095));
  switch (part.kind) {
    case 'post':
      box('oak', 0, h / 2, 0, w, h, d);
      box('stone', 0, .045, 0, w + .17, .09, d + .17, 0x817768);
      break;
    case 'beam': box('oak', 0, 0, 0, w, h, d); break;
    case 'brace':
    case 'brace-braced':
      k.span('oak', [-w / 2, 0, 0], [w / 2, h, 0], d / 2, d * .44, col(timber), 4);
      if (part.kind === 'brace-braced') {
        k.span('oak', [-w / 2, 0, .07], [w / 2, h, .07], d * .38, d * .35, col(0x68533a), 4);
        box('iron', w * .18, h * .67, .105, .055, .14, .025, 0x54524b);
      }
      break;
    case 'floor': {
      const count = Math.ceil(d / .23);
      for (let i = 0; i < count; i++) box('oak', 0, h / 2, -d / 2 + d * (i + .5) / count, w, h, d / count - .008, 0x9b7d58);
      break;
    }
    case 'wall': {
      const count = Math.ceil(w / .27);
      for (let i = 0; i < count; i++) box('oak', -w / 2 + w * (i + .5) / count, h / 2, 0, w / count - .014, h, d, 0x846346);
      box('oak', 0, h * .77, .065, w, .11, .12);
      break;
    }
    case 'roof': roof(k, cover, w - .35, d, 0, h, { over: .25 }); break;
  }
  const mesh = k.build(key);
  templates.set(key, mesh);
  return mesh;
}

export function compile(root) {
  root.updateWorldMatrix(true, true);
  const bins = new Map(), matrix = new T.Matrix4();
  root.traverse(child => {
    if (!child.isMesh || Array.isArray(child.material)) return;
    const key = child.geometry.uuid + '/' + child.material.uuid;
    const bucket = bins.get(key) || { geometry: child.geometry, material: child.material, matrices: [], ids: [] };
    bucket.matrices.push(child.matrixWorld.clone()); bucket.ids.push(child.parent.userData.component);
    bins.set(key, bucket);
  });
  const output = new T.Group();
  for (const { geometry, material, matrices, ids } of bins.values()) {
    const mesh = new T.InstancedMesh(geometry, material, matrices.length);
    for (let i = 0; i < matrices.length; i++) mesh.setMatrixAt(i, matrix.copy(matrices[i]));
    mesh.userData.componentOrdinals = ids;
    mesh.castShadow = mesh.receiveShadow = true;
    output.add(mesh);
  }
  return output;
}

export function metrics(root) {
  const geometry = new Set(), materials = new Set(), textures = new Set();
  let draws = 0, triangles = 0;
  root.traverse(node => {
    if (!node.isMesh) return;
    geometry.add(node.geometry);
    const list = Array.isArray(node.material) ? node.material : [node.material];
    for (const mat of list) {
      materials.add(mat);
      for (const v of Object.values(mat)) if (v?.isTexture) textures.add(v);
    }
    draws += list.length;
    triangles += (node.geometry.index?.count || node.geometry.attributes.position.count) / 3 * (node.isInstancedMesh ? node.count : 1);
  });
  return { geometry: geometry.size, triangles, draws, materials: materials.size, textures: textures.size };
}
