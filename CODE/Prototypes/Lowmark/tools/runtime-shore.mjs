// Cold-arrival lab for Greyharrow's compiled shore and town geometry slicing.
// Usage: TRIAL_RUN=bench node tools/runtime-shore.mjs .work/shore [low-power]
//        [--square-slices | --verify-square <report.json> | --brookhollow-slices]
import {createHash} from 'node:crypto';
import {mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {gzipSync} from 'node:zlib';
import {launch, open, renderer, settle} from './harness.mjs';
import {distribution} from './runtime-probe.mjs';
import {routeBrookhollowSlices, routeSquareSlices} from './runtime-square.mjs';

const out = process.argv[2] || '.work/shore';
const gpuArgument = process.argv[3];
const gpu = gpuArgument && !gpuArgument.startsWith('--') ? gpuArgument : 'low-power';
const squareExperiment = process.argv.includes('--square-slices');
const brookhollowExperiment = process.argv.includes('--brookhollow-slices');
const referenceArg = process.argv.indexOf('--verify-square');
if (referenceArg >= 0 && !process.argv[referenceArg + 1]) throw new Error('Supply a reference report for --verify-square');
const squareReference = referenceArg < 0 ? null : JSON.parse(readFileSync(process.argv[referenceArg + 1], 'utf8'));
const referenceTrial = squareReference && (squareReference.trials || squareReference.squareSlices?.trials)?.[0];
if (squareReference && !referenceTrial?.rosterPngSha256) throw new Error('Reference report is missing the square geometry or roster trial');
if (Number(squareExperiment) + Number(brookhollowExperiment) + Number(Boolean(squareReference)) > 1) {
 throw new Error('Choose one geometry experiment or a reference verification');
}
mkdirSync(out, {recursive: true});
const world = JSON.parse(readFileSync('.work/world.json', 'utf8'));
const locationId = brookhollowExperiment ? 'brookhollow' : 'greyharrow';
const destination = world.locations.find(loc => loc.id === locationId);
const sha256 = data => createHash('sha256').update(data).digest('hex');

function compile(meshes) {
 const chunks = [];
 let offset = 0;
 const layout = meshes.map(({name, buffers}) => ({
  name,
  buffers: buffers.map(({base64, ...desc}) => {
   const data = Buffer.from(base64, 'base64');
   const start = offset;
   chunks.push(data);
   offset += data.length;
   const pad = (4 - offset % 4) % 4;
   if (pad) {chunks.push(Buffer.alloc(pad)); offset += pad}
   return {...desc, start, bytes: data.length};
  }),
 }));
 const header = Buffer.from(JSON.stringify(layout));
 const padded = (header.length + 3) & ~3;
 const prefix = Buffer.alloc(4 + padded, 32);
 prefix.writeUInt32LE(padded);
 header.copy(prefix, 4);
 return Buffer.concat([prefix, ...chunks]);
}

async function captureGeometry(mode) {
 const {scene} = window.lab;
 const meshes = [];
 let rosterHash = null;
 if (mode === 'square') {
  for (const name of ['Square gatherings', 'Greyharrow tower square']) {
   const group = scene.getObjectByName(name);
   if (!group) throw new Error('Expected ' + name + ' in the resident square');
   group.traverse(o => {
    if (!o.isMesh) return;
    meshes.push(o);
    const canvas = o.material.map?.image;
    if (o.material.name === 'Greyharrow roster' && canvas) rosterHash = canvas.toDataURL('image/png');
   });
  }
  if (!rosterHash) throw new Error('Expected the painted Greyharrow roster');
 } else if (mode === 'brookhollow') {
  scene.traverse(o => {if (o.isMesh && o.name.startsWith('Households ')) meshes.push(o)});
  if (!meshes.length) throw new Error('Expected the Brookhollow household meshes');
 } else {
  scene.traverse(o => {
   if (o.isMesh && ['Shore skin', 'Shore water'].includes(o.name)) meshes.push(o);
  });
  if (meshes.length !== 2 || new Set(meshes.map(o => o.name)).size !== 2) throw new Error('Expected one Greyharrow shore skin and one water mesh');
 }
 const payload = await Promise.all(meshes.map(async ({name, geometry: g}) => {
  const attributes = Object.entries(g.attributes);
  if (g.index) attributes.push(['index', g.index]);
  const buffers = await Promise.all(attributes.map(async ([key, {array, itemSize, normalized}]) => {
   const url = await new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(new Blob([array]));
   });
   return {key, itemSize, normalized, type: array.constructor.name, base64: url.split(',')[1]};
  }));
  return {name, buffers};
 }));
 return {payload, rosterHash};
}

// Executed against a copy of the production module served only to this context.
function hydrateShore(bytes, T, ground, waterM, floors) {
 const size = new DataView(bytes).getUint32(0, true);
 const layout = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 4, size)));
 const arrays = {Float32Array, Uint16Array, Uint32Array};
 return layout.map(({name, buffers}) => {
  const geometry = new T.BufferGeometry();
  for (const {key, type, start, bytes: n, itemSize, normalized} of buffers) {
   const A = arrays[type];
   const array = new A(bytes, size + 4 + start, n / A.BYTES_PER_ELEMENT);
   const attribute = new T.BufferAttribute(array, itemSize, normalized);
   if (key === 'index') geometry.setIndex(attribute);
   else geometry.setAttribute(key, attribute);
  }
  geometry.computeBoundingSphere();
  const skin = name === 'Shore skin';
  const mesh = new T.Mesh(geometry, skin ? ground : waterM);
  mesh.name = name;
  if (skin) {mesh.receiveShadow = true; mesh.userData.ownMaterial = true; floors?.push(mesh)}
  else mesh.renderOrder = 1;
  return mesh;
 });
}

async function configure(context, baked) {
 if (baked) await context.route('**/runtime-shore.bin', route =>
  route.fulfill({contentType: 'application/octet-stream', body: baked}));
 // Route both alternatives through Playwright to match the transport setup.
 await context.route('**/kit/shore.js', async route => {
  const response = await route.fetch();
  if (!baked) {await route.fulfill({response}); return}
  const original = await response.text();
  const point = 'const waterM = toned(ctx.water(opts.silt ?? .3), opts.tone ?? 1, opts.hue);';
  if (original.split(point).length !== 2) {await route.abort(); return}
  const source = `const bakedShore = await fetch('/runtime-shore.bin').then(r => r.arrayBuffer());\n` +
   original.replace(point, point + `
   if (ctx.def.id === 'greyharrow') {
    const [skin, water] = (${hydrateShore.toString()})(bakedShore, T, ground, waterM, floors);
    add(skin); yield; add(water); return skin;
   }`);
  await route.fulfill({response, body: source});
 });
}

async function trial(label, baked, geometrySlices = false) {
 const browser = await launch({gpu, extra: ['--disable-gpu-vsync', '--disable-frame-rate-limit', '--disable-gpu-shader-disk-cache']});
 try {
  const {page, errors} = await open(browser, {id: process.env.ID || '0000000000000000000000000000b003',
   width: 1920, height: 1080, async configure(context) {
    if (!brookhollowExperiment) await configure(context, baked);
    if (geometrySlices) await (brookhollowExperiment ? routeBrookhollowSlices : routeSquareSlices)(context);
   }});
  const info = await renderer(page);
  await settle(page);
  const position = destination.spawn || destination.anchor;
  const times = await page.evaluate(([position, locationId]) => new Promise(resolve => {
   const L = window.lab, start = performance.now();
   const [x, z] = position;
   const record = L.places.list.find(p => p.loc.def.id === locationId);
   L.trace = [];
   L.res.log.length = 0;
   L.ghost = {x, y: L.world.seat(x, z), z};
   L.focus = {x, z};
   const check = () => {
    if (record.state === 'resident' || performance.now() - start > 45000) {
     const trace = L.trace;
     L.trace = null;
     const asset = performance.getEntriesByName(location.origin + '/runtime-shore.bin')[0];
     resolve({toResidentMs: performance.now() - start, state: record.state, trace, events: [...L.res.log],
      assetMs: asset?.duration ?? null});
    } else requestAnimationFrame(check);
   };
   requestAnimationFrame(check);
  }), [position, locationId]);
  if (times.state !== 'resident' || errors.length) throw new Error(JSON.stringify({state: times.state, errors}));
  const artifact = compile((await page.evaluate(captureGeometry, brookhollowExperiment ? 'brookhollow' : 'shore')).payload);
  const square = squareExperiment || squareReference ? await page.evaluate(captureGeometry, 'square') : null;
  const {trace, events, ...other} = times;
  const rosterPng = square ? Buffer.from(square.rosterHash.split(',')[1], 'base64') : null;
  const row = {label, geometrySlices, ...info, browser: browser.version(), ...other,
   frameMs: distribution(trace.slice(1).map((f, i) => f[0] - trace[i][0])),
   pumpMs: distribution(trace.map(f => f[2])),
   events: events.filter(e => e.name.toLowerCase().includes(locationId)),
   geometrySha256: sha256(artifact),
   squareGeometrySha256: square ? sha256(compile(square.payload)) : undefined,
   rosterPngSha256: rosterPng ? sha256(rosterPng) : undefined,
  };
  if (baked && !artifact.equals(baked)) throw new Error('Shore buffer round trip changed generated bytes');
  if (rosterPng) writeFileSync(`${out}/${label}-roster.png`, rosterPng);
  await page.screenshot({path: `${out}/${label}.png`});
  console.log(JSON.stringify(row));
  return {row, artifact};
 } finally {
  await browser.close();
 }
}

const first = await trial(squareReference ? 'integrated' : 'procedural-1');
const baked = first.artifact;
const report = {gpu, location: locationId, width: 1920, height: 1080,
 inputHashes: Object.fromEntries(['.work/world.json', '.work/world.bin', 'kit/shore.js', 'kit/crowd.js', 'locations/greyharrow/square.js'].map(f => [f, sha256(readFileSync(f))])),
 bytes: baked.length, gzipBytes: gzipSync(baked).length, trials: [first.row]};
const write = () => writeFileSync(`${out}/shore.json`, JSON.stringify(report, null, 1));
write();
if (!squareReference && !brookhollowExperiment) writeFileSync(`${out}/greyharrow-shore.bin`, baked);
if (referenceTrial && ['geometrySha256', 'squareGeometrySha256', 'rosterPngSha256'].some(k => first.row[k] !== referenceTrial[k])) {
 throw new Error('Integrated square geometry or roster texture differed from the reference');
}
const scenarios = squareReference ? [] : brookhollowExperiment
 ? [['household-slices-1', null, true], ['household-slices-2', null, true], ['procedural-2', null, false]]
 : squareExperiment
 ? [['square-slices-1', null, true], ['square-and-shore', baked, true], ['square-slices-2', null, true], ['procedural-2', null, false]]
 : [['compiled-1', baked, false], ['compiled-2', baked, false], ['procedural-2', null, false]];
for (const [label, buffer, slices] of scenarios) {
 const result = await trial(label, buffer, slices);
 report.trials.push(result.row);
 write();
 if (!result.artifact.equals(baked)) throw new Error('Control geometry differed across fresh sessions');
 if (squareExperiment && ['squareGeometrySha256', 'rosterPngSha256'].some(k => result.row[k] !== first.row[k])) {
  throw new Error('Square geometry or roster texture changed in ' + label);
 }
}
