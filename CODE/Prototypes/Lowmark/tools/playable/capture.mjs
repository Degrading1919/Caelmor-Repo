// Run the production authoring code in a seeded test browser and export its
// shore and static town outputs. Market, doors, inhabitants and bank state
// stay live. Compiler instrumentation only exists in this browser context.
import {mkdir, writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {WebSocket} from 'ws';
import {PORT, URL, cookie, launch, open, settle} from '../harness.mjs';
import {workPath} from './pack.mjs';

export function replace(source, point, replacement) {
 if (source.split(point).length !== 2) throw new Error(`Expected one authoring hook for ${point}`);
 return source.replace(point, replacement);
}

async function catalogue(subject) {
 return new Promise((resolve, reject) => {
  const ws = new WebSocket(`ws://127.0.0.1:${PORT}/live`, {origin: URL.slice(0, -1), headers: {Cookie: 'lowmark=' + cookie(subject)}});
  const timer = setTimeout(() => {ws.terminate(); reject(new Error('Catalogue capture timed out'))}, 12000);
  ws.on('error', error => {clearTimeout(timer); reject(error)});
  ws.on('message', b => {
   if (!JSON.parse(b.toString()).cat) return;
   clearTimeout(timer);
   ws.close();
   resolve(Buffer.from(b));
  });
 });
}

async function instrument(context) {
 await context.route('**/locations/greyharrow/town.js', async route => {
  const response = await route.fetch();
  let body = await response.text();
  body = replace(body, 'export function* townBuildings(env)', 'function* capturedBuild(env)');
  body = replace(body, 'flicker: () => .9 + .1 * sin(performance.now() * .009 + s)', 'wave: [.9, .1, .009, s], flicker: () => .9 + .1 * sin(performance.now() * .009 + s)');
  body = replace(body, 'flicker: () => .92 + .08 * sin(performance.now() * .007)', 'wave: [.92, .08, .007, 0], flicker: () => .92 + .08 * sin(performance.now() * .007)');
  body += `\nexport function* townBuildings(env) {
   const nodes = [], b = env.boxes.length, l = env.lights.length, f = env.floors.length, t = env.ticks.length;
   yield* capturedBuild({...env, add(o, name) { const m = env.add(o, name); nodes.push(m); return m; }});
   if (f !== env.floors.length || t !== env.ticks.length) throw new Error('Town added an uncaptured live dependency');
   globalThis.captureTown = {nodes, boxes: env.boxes.slice(b), lights: env.lights.slice(l).map(({position, wave, flicker, ...o}) => {
    if (typeof flicker !== 'function' || !wave) throw new Error('Town light needs a matching waveform descriptor');
    return {...o, position: position.toArray(), wave};
   })};
  }`;
  await route.fulfill({response, body});
 });
}

function tree(selected) {
 const arrays = [];
 function visit(o) {
  if (!o.isGroup && !o.isMesh) throw new Error(`Unsupported static scene item ${o.type}`);
  const {geometry, material} = o;
  let g;
  if (geometry) {
   if (Array.isArray(material) || !material.name || geometry.groups.length) throw new Error(`Unexpected static material ${o.name}`);
   const prefix = a => {
    const {array, itemSize, normalized} = a;
    if (!array || !array.buffer || a.isInterleavedBufferAttribute) throw new Error('Unsupported geometry layout');
    return {part: arrays.push(array) - 1, type: array.constructor.name, itemSize, normalized};
   };
   const sphere = geometry.boundingSphere;
   g = {attributes: Object.fromEntries(Object.entries(geometry.attributes).map(([key, a]) => [key, prefix(a)])),
    index: geometry.index ? prefix(geometry.index) : undefined,
    sphere: sphere ? [...sphere.center.toArray(), sphere.radius] : null,
    material: material.name};
  }
  return {name: o.name, position: o.position.toArray(), rotation: o.quaternion.toArray(), scale: o.scale.toArray(),
   castShadow: o.castShadow, receiveShadow: o.receiveShadow, frustumCulled: o.frustumCulled, visible: o.visible,
   renderOrder: o.renderOrder, layers: o.layers.mask, userData: {...o.userData}, g, children: o.children.map(visit)};
 }
 const metadata = visit(selected);
 return Promise.all(arrays.map(array => new Promise((resolve, reject) => {
  const reader = new FileReader();
  reader.onload = () => resolve(reader.result.split(',')[1]);
  reader.onerror = reject;
  reader.readAsDataURL(new Blob([array]));
 }))).then(data => ({metadata, data}));
}

function binary({metadata, data}) {
 const buffers = [], ranges = [];
 let position = 0;
 for (const b64 of data) {
  const b = Buffer.from(b64, 'base64');
  ranges.push({start: position, size: b.length});
  const pad = (4 - b.length % 4) % 4;
  buffers.push(b);
  if (pad) buffers.push(Buffer.alloc(pad));
  position += b.length + pad;
 }
 const json = Buffer.from(JSON.stringify({metadata, ranges}));
 const padded = (json.length + 3) & ~3;
 const header = Buffer.alloc(4 + padded, 32);
 header.writeUInt32LE(padded);
 json.copy(header, 4);
 return Buffer.concat([header, ...buffers]);
}

export async function capture(out, subject) {
 const destination = workPath(out);
 await mkdir(destination, {recursive: true});
 await writeFile(join(destination, 'catalogue.json'), await catalogue(subject));
 const browser = await launch({gpu: 'high-performance'});
 try {
  const {page, errors} = await open(browser, {id: subject, configure: instrument});
  const park = await page.evaluate(() => {
   const {places, world} = window.lab;
   const d = places.list.find(r => r.loc.def.id === 'greyharrow').loc.def;
   const [x, z] = d.spawn || d.anchor;
   window.lab.ghost = {x, y: world.seat(x,z), z}; window.lab.focus = {x,z};
   return d.id;
  });
  await page.waitForFunction(id => window.lab.stats.places[id] === 'resident', park, {timeout: 75000});
  await settle(page);
  const shapes = await page.evaluate(() => {
   const {nodes, boxes, lights} = globalThis.captureTown;
   const shores = ['Shore skin', 'Shore water'].map(name => window.lab.scene.getObjectByName(name));
   if (!shores.every(Boolean) || !nodes.length) throw new Error('Missing authored outputs');
   globalThis.compilerNodes = [...shores, ...nodes];
   return {count: nodes.length + shores.length, boxes, lights};
  });
  const entries = [];
  for (let i = 0; i < shapes.count; i++) {
   // Chromium serializes one authored group per RPC to avoid a world-sized
   // intermediary string. The production scene is left intact.
   const packet = await page.evaluate(`(${tree.toString()})(globalThis.compilerNodes[${i}])`);
   const bytes = binary(packet), file = `greyharrow-${i}.bin`;
   entries.push({kind: i < 2 ? 'shore' : 'town', file, name: packet.metadata.name, bytes: bytes.length});
   await writeFile(join(destination, file), bytes);
  }
  if (errors.length) throw new Error(errors.join('\n'));
  const result = {id: 'greyharrow', entries, boxes: shapes.boxes, lights: shapes.lights};
  await writeFile(join(destination, 'scene.json'), JSON.stringify(result));
  return result;
 } finally {await browser.close()}
}
