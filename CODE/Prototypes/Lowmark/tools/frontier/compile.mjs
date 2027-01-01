// Offline authoring-side compiler. The renderer consumes only the resulting
// buffers and never imports Three.js, the town scripts, or GLTFLoader.
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {footprints, townBuildings} from '/locations/greyharrow/town.js';
import {finishes} from '/kit/finishes.js';

const TILE = 128, POSES = 16;
const WEAPONS = ['steel_spear', 'ashsteel_shield'];
const GEO = 'research/asset_production/models/glb/';
const BODIES = ['male', 'female'];
const CLIPS = ['idle', 'walk', 'chop'];
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

function textures() {
 const flat = new Uint8Array(TILE * TILE * 4).fill(255);
 const layers = [flat], ids = new Map();
 const canvas = document.createElement('canvas');
 canvas.width = canvas.height = TILE;
 const ctx = canvas.getContext('2d', {willReadFrequently: true});
 return {layers, layer(map) {
  if (!map?.image) return 0;
  if (ids.has(map)) return ids.get(map);
  const id = layers.length;
  ctx.clearRect(0, 0, TILE, TILE);
  ctx.drawImage(map.image, 0, 0, TILE, TILE);
  layers.push(new Uint8Array(ctx.getImageData(0, 0, TILE, TILE).data));
  ids.set(map, id);
  map.updateMatrix();
  return id;
 }};
}

function gather(root) {
 const result = [];
 root.updateMatrixWorld(true);
 root.traverseVisible(object => {
  if (!object.isMesh || !object.geometry.attributes.position) return;
  const {geometry: geo, material} = object;
  const groups = Array.isArray(material) ? geo.groups : [{start: 0, count: geo.index?.count ?? geo.attributes.position.count, materialIndex: 0}];
  for (const group of groups) {
   const mat = Array.isArray(material) ? material[group.materialIndex] : material;
   if (!mat || mat.transparent || mat.isShaderMaterial || !mat.visible || group.count < 3) continue;
   result.push({object, geo, mat, start: group.start, count: group.count});
  }
 });
 return result;
}

// Float data for the vertex stream and an integer reinterpretation for four
// palette indices. Each source primitive stays indexed in the compiled stream.
function geometry(groups, materialLayers, actor) {
 const stride = actor ? 18 : 12;
 const count = groups.reduce((sum, v) => sum + v.geo.attributes.position.count, 0);
 const vertices = new Float32Array(count * stride);
 const joints = new Uint16Array(vertices.buffer);
 const indices = new Uint32Array(groups.reduce((sum, g) => sum + g.count, 0));
 const pos = new T.Vector3(), normal = new T.Vector3(), tint = new T.Color(), uv = new T.Vector2();
 let offset = 0, index = 0;
 const bounds = new T.Box3();
 for (const group of groups) {
  const {object, geo, mat, start, count: n, jointMap, jointBase, rigid} = group;
  const {position, normal: asNormal, color, uv: asUV, skinIndex, skinWeight} = geo.attributes;
  const transform = actor && !rigid ? new T.Matrix4() : object.matrixWorld;
  const normalTransform = new T.Matrix3().getNormalMatrix(transform);
  const layer = materialLayers.layer(mat.map);
  const base = offset / stride;
  for (let p = 0; p < position.count; p++) {
   pos.fromBufferAttribute(position, p).applyMatrix4(transform);
   if (asNormal) normal.fromBufferAttribute(asNormal, p).applyNormalMatrix(normalTransform);
   else normal.set(0, 1, 0);
   tint.copy(mat.color || new T.Color(1, 1, 1));
   if (mat.vertexColors && color) {tint.r *= color.getX(p); tint.g *= color.getY(p); tint.b *= color.getZ(p)}
   uv.set(0, 0);
   if (asUV && mat.map) {
    uv.fromBufferAttribute(asUV, p).applyMatrix3(mat.map.matrix);
    if (mat.map.flipY) uv.y = 1 - uv.y;
   }
   vertices.set([pos.x, pos.y, pos.z, normal.x, normal.y, normal.z, tint.r, tint.g, tint.b, uv.x, uv.y, layer], offset);
   if (actor) {
    if (skinIndex && skinWeight && !rigid) {
     vertices.set([skinWeight.getX(p), skinWeight.getY(p), skinWeight.getZ(p), skinWeight.getW(p)], offset + 12);
     joints.set([jointMap[skinIndex.getX(p)], jointMap[skinIndex.getY(p)], jointMap[skinIndex.getZ(p)], jointMap[skinIndex.getW(p)]], offset * 2 + 32);
    } else {
     vertices[offset + 12] = 1;
     joints[offset * 2 + 32] = jointBase;
    }
   }
   bounds.expandByPoint(pos);
   offset += stride;
  }
  for (let i = start; i < start + n; i++) indices[index++] = base + (geo.index ? geo.index.getX(i) : i);
 }
 return {vertices, indices, bounds};
}

function compileTown(world, layers) {
 const root = new T.Group();
 const def = world.locations.find(l => l.id === 'greyharrow');
 const add = group => {root.add(group); return group};
 const Hg = () => 0, W = (x, z) => [x, z];
 for (const _ of townBuildings({add, Hg, W, boxes: [], lights: [], ticks: [], feet: footprints(def.client.buildings)})) {
  // Drain the authoring generator offline.
 }
 const slab = new T.Mesh(new T.PlaneGeometry(152, 152, 8, 8).rotateX(-Math.PI / 2),
  new T.MeshStandardMaterial({color: 0x7b7757, map: finishes().M.stone.map}));
 slab.name = 'District ground';
 slab.position.y = -.025;
 add(slab);
 const groups = gather(root), buckets = new Map(), at = new T.Vector3();
 for (const g of groups) {
  g.geo.computeBoundingBox();
  g.geo.boundingBox.getCenter(at).applyMatrix4(g.object.matrixWorld);
  const cell = g.object === slab ? 'ground' : `${Math.floor(at.x / 25)},${Math.floor(at.z / 25)}`;
  if (!buckets.has(cell)) buckets.set(cell, []);
  buckets.get(cell).push(g);
 }
 const builds = [...buckets.entries()].map(([cell, cluster]) => ({name: 'district ' + cell, ...geometry(cluster, layers, false)}));
 return {builds, buildingCount: def.client.buildings.length, sourcePrimitives: groups.length};
}

function positionProof(mesh, mat, jointMap, palette, stats) {
 const {position, skinWeight, skinIndex} = mesh.geometry.attributes;
 const expected = new T.Vector3(), src = new T.Vector3(), part = new T.Vector3(), got = new T.Vector3();
 const matrix = new T.Matrix4();
 for (const i of [0, Math.floor(position.count / 3), Math.floor(position.count * .71), position.count - 1]) {
  mesh.getVertexPosition(i, expected).applyMatrix4(mesh.matrixWorld);
  src.fromBufferAttribute(position, i);
  const joints = [skinIndex.getX(i), skinIndex.getY(i), skinIndex.getZ(i), skinIndex.getW(i)];
  const weights = [skinWeight.getX(i), skinWeight.getY(i), skinWeight.getZ(i), skinWeight.getW(i)];
  got.set(0, 0, 0);
  for (let j = 0; j < 4; j++) {
   matrix.fromArray(palette, (mat + jointMap[joints[j]]) * 16);
   got.addScaledVector(part.copy(src).applyMatrix4(matrix), weights[j]);
  }
  stats.samples++;
  stats.maxMetres = Math.max(stats.maxMetres, expected.distanceTo(got));
 }
}

async function compileActor(name, weapon, layers, allPoses) {
 const [rig, held] = await Promise.all([loader.loadAsync(`/kit/chars/${name}.glb`), loader.loadAsync(`/${GEO}${weapon}.glb`)]);
 const {scene, animations} = rig;
 const body = gather(scene).filter(item => item.object.isSkinnedMesh);
 if (!body.length) throw new Error(`${name} has no skinned primitives`);
 const grip = scene.getObjectByName('socket_hand_R') || scene.getObjectByName('socket_hand_L');
 if (!grip) throw new Error(`${name} has no matching weapon socket`);
 const attachment = gather(held.scene);
 if (!attachment.length) throw new Error(`${weapon} has no drawable primitives`);
 const base = allPoses.length / 16;
 const skinMaps = new Map(), sharedJoints = new Map();
 const entries = [];
 let joints = 0;
 for (const g of body) {
  const m = g.object;
  if (!skinMaps.has(m)) {
   const {skinIndex, skinWeight} = m.geometry.attributes;
   const used = new Set();
   for (let v = 0; v < skinIndex.count; v++) {
    for (let k = 0; k < 4; k++) if (skinWeight.getComponent(v, k)) used.add(skinIndex.getComponent(v, k));
   }
   const jointMap = new Uint16Array(m.skeleton.bones.length);
   for (const i of used) {
    const key = [m.skeleton.bones[i].uuid, m.matrixWorld.elements, m.bindMatrix.elements, m.bindMatrixInverse.elements,
     m.skeleton.boneInverses[i].elements].join('/');
    if (!sharedJoints.has(key)) {sharedJoints.set(key, joints++); entries.push({m, i})}
    jointMap[i] = sharedJoints.get(key);
   }
   skinMaps.set(m, jointMap);
  }
  g.jointMap = skinMaps.get(m);
 }
 for (const g of attachment) Object.assign(g, {jointBase: joints, rigid: true});
 entries.push({grip});
 joints++;
 if (joints > 65536) throw new Error(`Joint index for ${name} exceeds packed layout`);

 const mesh = geometry([...body, ...attachment], layers, true);
 const mixer = new T.AnimationMixer(scene);
 const t = new T.Matrix4(), tmp = new T.Matrix4(), v = new T.Vector3();
 const align = new T.Matrix4().makeBasis(new T.Vector3(0, 1, 0), new T.Vector3(0, 0, 1), new T.Vector3(1, 0, 0));
 const stats = {samples: 0, maxMetres: 0};
 let sphere = 0;
 for (const name of CLIPS) {
  const clip = animations.find(a => a.name === name);
  if (!clip) throw new Error(`${name} is missing from rig`);
  mixer.stopAllAction();
  mixer.clipAction(clip).reset().play();
  for (let f = 0; f < POSES; f++) {
   mixer.setTime(f * clip.duration / POSES);
   scene.updateMatrixWorld(true);
   const first = allPoses.length / 16;
   for (const entry of entries) {
    if (entry.grip) t.copy(entry.grip.matrixWorld).multiply(align);
    else {
     const {m, i} = entry;
     tmp.multiplyMatrices(m.skeleton.bones[i].matrixWorld, m.skeleton.boneInverses[i]);
     t.copy(m.matrixWorld).multiply(m.bindMatrixInverse).multiply(tmp).multiply(m.bindMatrix);
    }
    allPoses.push(...t.elements.map(Math.fround));
   }
   for (const [s, j] of skinMaps) {
    positionProof(s, first, j, allPoses, stats);
    const n = s.geometry.attributes.position.count;
    for (let p = 0; p < n; p++) {
     s.getVertexPosition(p, v).applyMatrix4(s.matrixWorld);
     sphere = Math.max(sphere, v.length());
    }
   }
   const item = tmp.fromArray(allPoses, (first + joints - 1) * 16);
   for (const g of attachment) {
    const p = g.geo.attributes.position;
    for (let i = 0; i < p.count; i++) sphere = Math.max(sphere, v.fromBufferAttribute(p, i).applyMatrix4(g.object.matrixWorld).applyMatrix4(item).length());
   }
  }
 }
 if (stats.maxMetres > .00003) throw new Error(`Skin projection parity failed at ${stats.maxMetres} m`);
 // A linearly interpolated palette stays inside the union of the two endpoint
 // spheres. The synthetic local movement extends each anchor by at most 5 m.
 return {name, weapon, ...mesh, pose: {base, joints, frames: POSES}, skinProof: stats, radius: sphere + 5.1};
}

function concatenate(array, Type) {
 const out = new Type(array.reduce((sum, b) => sum + b.length, 0));
 let p = 0;
 for (const b of array) {out.set(b, p); p += b.length}
 return out;
}

function weld(item) {
 const {vertices, indices} = item;
 const words = new Uint32Array(vertices.buffer), stride = item.pose ? 18 : 12;
 const n = words.length / stride;
 const compact = new Uint32Array(words.length), remap = new Uint32Array(n);
 const slots = new Uint32Array(2 ** Math.ceil(Math.log2(n * 2))), mask = slots.length - 1;
 let count = 0;
 for (let v = 0; v < n; v++) {
  const offset = v * stride;
  let hash = 2166136261;
  for (let i = 0; i < stride; i++) hash = Math.imul(hash ^ words[offset + i], 16777619);
  let place = (hash ^ (hash >>> 16)) & mask;
  while (slots[place]) {
   const id = slots[place] - 1;
   let i = 0;
   while (i < stride && compact[id * stride + i] === words[offset + i]) i++;
   if (i === stride) break;
   place = (place + 1) & mask;
  }
  if (!slots[place]) {
   compact.set(words.subarray(offset, offset + stride), count * stride);
   slots[place] = ++count;
  }
  remap[v] = slots[place] - 1;
 }
 for (let i = 0; i < indices.length; i++) {
  const old = indices[i], id = remap[old];
  for (let k = 0; k < stride; k++) if (words[old * stride + k] !== compact[id * stride + k]) throw new Error('Indexed vertex parity failed');
  indices[i] = id;
 }
 return {...item, vertices: new Float32Array(compact.buffer.slice(0, count * stride * 4))};
}

async function save(file, bytes) {
 const result = await fetch(`/artifact/${file}`, {method: 'PUT', body: bytes});
 if (!result.ok) throw new Error(`${file} output failed with HTTP ${result.status}`);
}

export async function compile(representation = 'raw') {
 if (!['raw', 'weld'].includes(representation)) throw new Error('Choose raw or weld');
 const started = performance.now();
 const world = await (await fetch('/world.json')).json();
 const layers = textures(), poseData = [];
 const {builds, sourcePrimitives, buildingCount} = compileTown(world, layers);
 const actors = [];
 for (let i = 0; i < BODIES.length; i++) actors.push(await compileActor(BODIES[i], WEAPONS[i], layers, poseData));
 const vertices = new Map([[false, []], [true, []]]), indices = [];
 const offsets = [0, 0];
 let first = 0;
 const meshes = [];
 for (const original of [...builds, ...actors]) {
  const item = representation === 'weld' ? weld(original) : original;
  const {name, pose, skinProof, weapon} = item;
  const rigged = Boolean(pose), kind = +rigged, stride = rigged ? 18 : 12;
  const vb = vertices.get(rigged), base = offsets[kind];
  const {center, radius} = item.bounds.getBoundingSphere(new T.Sphere());
  const description = {name, pose, weapon, skinProof, firstIndex: first, indexCount: item.indices.length,
   center: rigged ? [0, 0, 0] : center.toArray(), radius: rigged ? item.radius : radius};
  vb.push(item.vertices);
  offsets[kind] += item.vertices.length / stride;
  for (let i = 0; i < item.indices.length; i++) item.indices[i] += base;
  indices.push(item.indices);
  first += item.indices.length;
  meshes.push(description);
 }
 const files = {
  'static.bin': concatenate(vertices.get(false), Float32Array),
  'actors.bin': concatenate(vertices.get(true), Float32Array),
  'indices.bin': concatenate(indices, Uint32Array),
  'poses.bin': new Float32Array(poseData),
  'textures.bin': concatenate(layers.layers, Uint8Array),
 };
 const meta = {schema: 1, representation, meshes, layerCount: layers.layers.length, layerSize: TILE, sourcePrimitives, buildingCount,
  compilerMs: performance.now() - started, files: Object.fromEntries(Object.entries(files).map(([n, b]) => [n, b.byteLength]))};
 for (const [n, b] of Object.entries(files)) await save(n, b);
 await save('manifest.json', JSON.stringify(meta));
 return meta;
}
