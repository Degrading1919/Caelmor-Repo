import {createHash} from 'node:crypto';
import {readFile, writeFile} from 'node:fs/promises';
import {dirname, join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {capture, replace} from './capture.mjs';
import {buildPack, declaredInputs, workPath} from './pack.mjs';
import {indexPacket} from './weld.mjs';

const [mode = 'install', ...args] = process.argv.slice(2);
const opt = (flag, value) => {const i = args.indexOf(flag); return i >= 0 ? args[i + 1] : value};
const artifacts = workPath(opt('--capture', '.work/installed-capture'));
const subject = process.env.ID || '0000000000000000000000000000b047';
const local = dirname(fileURLToPath(import.meta.url));

if (mode === 'capture') {
 const result = await capture(artifacts, subject);
 console.log(JSON.stringify({chunks: result.entries, boxes: result.boxes.length, lights: result.lights.length}));
 const files = await declaredInputs('.work/deploy');
 const dependencies = ['/world.json','/world.bin','/locations/greyharrow/town.js','/locations/greyharrow/location.js',
  '/kit/shore.js','/kit/mesher.js','/kit/masonry.js','/kit/props.js','/kit/finishes.js','/kit/glass.js','/locations/greyharrow/plan.js','/core/terrain.js','/core/world.js'];
 const hashes = Object.fromEntries(await Promise.all(dependencies.map(async name => [name, createHash('sha256').update(await readFile(files.get(name))).digest('hex')])));
 await writeFile(join(artifacts, 'dependencies.json'), JSON.stringify(hashes));
} else if (mode === 'install') {
 const variant = opt('--variant', 'compiled');
 if (!['procedural', 'shore', 'compiled', 'compiled-indexed'].includes(variant)) throw new Error('Choose procedural, shore, compiled or compiled-indexed');
 const input = await declaredInputs('.work/deploy');
 const index = opt('--index', `.work/installed/${variant}.json`);
 const read = key => readFile(input.get(key), 'utf8');
 const put = (key, text) => input.set(key, Buffer.from(text));
 input.set('/installed/catalogue.json', join(artifacts, 'catalogue.json'));
 input.set('/installed/wire.mjs', join(local, 'wire.mjs'));
 let net = await read('/core/net.js');
 net = 'import {decoder as installedDecoder, installKnowledge} from "/installed/wire.mjs";\nconst knownCatalogue = await installKnowledge();\n' + net;
 const socket = "const socket = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/live');";
 net = replace(net, socket, socket.replace("'/live'", "'/live?known=' + (knownCatalogue?.hash || '')") + '\n const decode = installedDecoder(knownCatalogue);');
 net = replace(net, 'const f = JSON.parse(e.data);', 'const f = decode(e.data);');
 put('/core/net.js', net);

 if (variant !== 'procedural') {
  const hashes = JSON.parse(await readFile(join(artifacts, 'dependencies.json'), 'utf8'));
  for (const [key, wanted] of Object.entries(hashes)) {
   if (createHash('sha256').update(await readFile(input.get(key))).digest('hex') !== wanted) throw new Error(`Recompile the changed authoring input ${key}`);
  }
  const scene = JSON.parse(await readFile(join(artifacts, 'scene.json'), 'utf8'));
  if (variant === 'shore') scene.entries = scene.entries.filter(e => e.kind === 'shore');
  const welded = {oldCount:0,newCount:0,indexed:0};
  for (const part of scene.entries) {
   const source=join(artifacts,part.file);
   if (variant === 'compiled-indexed' && part.kind === 'town') {
    const packet=indexPacket(await readFile(source));
    for(const k of Object.keys(welded))welded[k]+=packet[k];
    part.bytes=packet.bytes.length;
    input.set('/installed/'+part.file,packet.bytes);
   } else input.set('/installed/' + part.file, source);
  }
  if (welded.indexed) console.log(JSON.stringify({welded}));
  put('/installed/scene.json', JSON.stringify(scene));
  input.set('/installed/packed.mjs', join(local, 'packed.mjs'));
  const residencyPoint = 'if (P.state === \'cold\' && d < cfg.build) {';
  let residency = await read('/core/residency.js');
  residency = 'import {prepare as prepareInstalled, cancel as releaseInstalled, canBuild} from "/installed/packed.mjs";\n' + replace(residency, residencyPoint, `if (loc.def.id === 'greyharrow') {
    if (P.state === 'cold' && d < cfg.build + 125) prepareInstalled();
    else if (d > cfg.drop) releaseInstalled();
   }
   if (P.state === 'cold' && d < cfg.build && (loc.def.id !== 'greyharrow' || canBuild())) {`);
  put('/core/residency.js', residency);
  let shore = await read('/kit/shore.js');
  const water = 'const waterM = toned(ctx.water(opts.silt ?? .3), opts.tone ?? 1, opts.hue);';
  shore = 'import {take, restoreTree} from "/installed/packed.mjs";\n' + replace(shore, water, `${water}
   const loaded = ctx.def.id === 'greyharrow' && take('shore');
   if (loaded) {
    const materials = (_, name) => name === 'Shore skin' ? ground : waterM;
    const skin = yield* restoreTree(loaded.blobs[0], T, materials);
    const water = yield* restoreTree(loaded.blobs[1], T, materials);
    floors?.push(skin); add(skin); add(water); return skin;
   }`);
  put('/kit/shore.js', shore);
  if (variant.startsWith('compiled')) {
   let town = await read('/locations/greyharrow/town.js');
   const point = 'export function* townBuildings(env) {';
   town = `import {take, restoreTree} from '/installed/packed.mjs';\nimport {finishes} from '../../kit/finishes.js';\nimport {windowGlass} from '../../kit/glass.js';\n` + replace(town, point, `${point}
 const loaded = take('town');
 if (loaded) {
  const shared = new Map(Object.values(finishes().M).map(m => [m.name, m]));
  const materialFor = name => {
   if (name === 'Greyharrow window glass') return windowGlass();
   if (name === 'Greyharrow contact shade') return contact();
   const m = shared.get(name);
   if (!m) throw new Error('Unknown authored material ' + name);
   return m;
  };
  for (const bytes of loaded.blobs) env.add(yield* restoreTree(bytes, T, materialFor));
  env.boxes.push(...loaded.scene.boxes);
  for (const {position, wave: [bias, amplitude, speed, phase], ...o} of loaded.scene.lights) {
   env.lights.push({...o, position: new T.Vector3(...position), flicker: () => bias + amplitude * Math.sin(performance.now() * speed + phase)});
  }
  return;
 }`);
   put('/locations/greyharrow/town.js', town);
  }
 }
 if (args.includes('--patch-rehearsal')) {
  const key = '/locations/greyharrow/town.js';
  // Changes one ordinary packaged source entry without changing gameplay.
  const existing = input.get(key);
  put(key, (Buffer.isBuffer(existing) ? existing.toString('utf8') : await read(key)) + '\n// Launcher patch rehearsal.\n');
 }
 const built = await buildPack(index, input, {gzip: !args.includes('--raw'), previous: opt('--previous', null), metadata: {variant}});
 console.log(JSON.stringify({index, variant, ...built.totals}));
} else throw new Error('Use capture or install');
