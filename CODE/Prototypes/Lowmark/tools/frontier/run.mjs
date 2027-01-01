// Run this from Lowmark with a built world and the locked npm dependencies.
import {createServer} from 'node:http';
import {createReadStream, createWriteStream, existsSync, mkdirSync, readFileSync, statSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {pipeline} from 'node:stream/promises';
import {gzipSync} from 'node:zlib';
import {resolve, sep} from 'node:path';
import {chromium} from 'playwright-core';
import {distribution, readBrowserMemory} from '../runtime-probe.mjs';

const root = process.cwd();
const lab = new URL('.', import.meta.url);
const [mode = 'bench', destination = '.work/frontier', ...args] = process.argv.slice(2);
const option = (flag, value) => {const i = args.indexOf(flag); return i >= 0 ? args[i + 1] : value};
const out = resolve(destination);
if (!out.startsWith(resolve('.work') + sep)) throw new Error('Keep the experimental fixture under Lowmark .work');
const fileNames = new Set(['manifest.json', 'static.bin', 'actors.bin', 'indices.bin', 'poses.bin', 'textures.bin']);
const artifact = resolve(out, 'fixture');
mkdirSync(artifact, {recursive: true});
const type = path => path.endsWith('.json') ? 'application/json' : /\.m?js$/.test(path) ? 'text/javascript' : 'application/octet-stream';
const html = `<!doctype html><meta charset=utf-8><link rel=icon href="data:,"><title>Caelmor runtime experiment</title>
<style>html,body{margin:0;background:#373e44}canvas{display:block}</style>
<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>
<canvas id="main"></canvas>`;

const server = createServer(async (req, res) => {
 try {
  const path = new URL(req.url, 'http://127.0.0.1').pathname;
  if (req.method === 'GET' && path === '/') {
   res.writeHead(200, {'Content-Type': 'text/html'}).end(html);
   return;
  }
  const key = path.startsWith('/artifact/') ? path.slice('/artifact/'.length) : '';
  if (mode === 'compile' && req.method === 'PUT' && fileNames.has(key)) {
   await pipeline(req, createWriteStream(resolve(artifact, key)));
   res.writeHead(201).end();
   return;
  }
  let file;
  if (req.method === 'GET') {
   if (fileNames.has(key)) file = resolve(artifact, key);
   else if (path === '/world.json') file = resolve(root, '.work/world.json');
   else if (/^\/experiment\/(math|compile|shaders|runtime)\.mjs$/.test(path)) file = new URL(path.slice(12), lab);
   else if (mode === 'compile' && /^\/(?:core|kit|locations|node_modules\/three|research\/asset_production\/models\/glb)\/[a-z0-9/_\-.]+\.(?:m?js|glb)$/i.test(path)) {
    file = resolve(root, path.slice(1));
    if (!file.startsWith(root + sep)) file = null;
   }
  }
  if (!file || !existsSync(file) || !statSync(file).isFile()) {res.writeHead(404).end(); return}
  res.writeHead(200, {'Content-Type': type(path), 'Cache-Control': 'no-store'});
  await pipeline(createReadStream(file), res);
 } catch (error) {
  if (!res.headersSent) res.writeHead(500);
  res.end(String(error));
 }
});
await new Promise((ok, fail) => server.listen(0, '127.0.0.1', ok).once('error', fail));
const url = `http://127.0.0.1:${server.address().port}`;

async function browser(preference = 'high-performance', api = 'd3d11') {
 return chromium.launch({channel: 'msedge', headless: true, args: ['--enable-gpu', '--ignore-gpu-blocklist',
  `--force-${preference}-gpu`, `--use-angle=${api}`, '--disable-gpu-vsync', '--disable-frame-rate-limit',
  '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows']});
}

const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const json = file => JSON.parse(readFileSync(file, 'utf8'));

try {
 if (mode === 'compile') {
  const edge = await browser();
  try {
   const page = await edge.newPage();
   page.on('console', m => {if (m.type() === 'error' || m.type() === 'warning') console.error(m.text())});
   await page.goto(url);
   const meta = await page.evaluate(async repr => (await import('/experiment/compile.mjs')).compile(repr), option('--representation', 'raw'));
   const files = {};
   for (const key of fileNames) {
    const bytes = readFileSync(resolve(artifact, key));
    files[key] = {bytes: bytes.length, gzipBytes: gzipSync(bytes, {level: 6}).length, sha256: digest(bytes)};
   }
   writeFileSync(resolve(out, 'compiler-evidence.json'), JSON.stringify({...meta, files}, null, 2));
   console.log(JSON.stringify({compilerMs: meta.compilerMs, buildingCount: meta.buildingCount, meshes: meta.meshes.length, files}));
  } finally { await edge.close() }
 } else if (mode === 'adapters') {
  for (const backend of option('--angle', 'd3d11,d3d12,vulkan').split(',')) {
   for (const pref of ['low-power', 'high-performance']) {
    const edge = await browser(pref, backend);
    try {
     const page = await edge.newPage();
     await page.goto(url);
     const actual = await page.evaluate(async pp => {
      const adapter = await navigator.gpu?.requestAdapter({powerPreference: pp});
      const gl = document.createElement('canvas').getContext('webgl2');
      const ext = gl?.getExtension('WEBGL_debug_renderer_info');
      if (!adapter) return {webgpu: null, webgl: ext && gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)};
      const {description, architecture, device, vendor, isFallbackAdapter} = adapter.info;
      const features = [...adapter.features];
      const gpu = await adapter.requestDevice();
      gpu.destroy();
      return {webgpu: {description, architecture, device, vendor, isFallbackAdapter, features}, webgl: ext && gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)};
     }, pref);
     console.log(JSON.stringify({backend, pref, ...actual}));
    } finally {await edge.close()}
   }
  }
 } else if (mode === 'bench' || mode === 'proof') {
  const scenes = option('--scenes', '9x128,25x512,49x1536').split(',').map(key => key.split('x').map(Number));
  const size = option('--size', '1920x1080').split('x').map(Number);
  const prefs = option('--gpus', 'high-performance').split(',');
  const modes = option('--modes', 'objects,cpu,cells,gpu,gpu-bundle').split(',');
  const profile = args.includes('--memory');
  const repeats = Number(option('--repeats', 2));
  const frames = Number(option('--frames', 300));
  const inFlightLimit = Number(option('--in-flight', 2));
  if (!Number.isInteger(inFlightLimit) || inFlightLimit < 1 || inFlightLimit > 12) throw new Error('Use an in-flight limit from 1 to 12');
  const route = option('--route', 'sweep');
  const trials = [];
  const name = option('--name', mode);
  for (const pref of prefs) for (const [districts, residents] of scenes) {
   const edge = await browser(pref, option('--angle', 'd3d11'));
   try {
    const page = await edge.newPage({viewport: {width: size[0], height: size[1]}, deviceScaleFactor: 1});
    page.on('console', m => {if (m.type() === 'error' || m.type() === 'warning') console.error(m.text())});
    await page.goto(url);
    const row = {pref, districts, residents, size, route, browser: edge.version()};
    const cmd = await page.evaluate(async config => {
     window.experiment = await (await import('/experiment/runtime.mjs')).prepare(document.querySelector('canvas'), config);
     return window.experiment.info;
    }, {pref, districts, residents, size, route, resolvePoses: modes.includes('gpu-pose')});
    Object.assign(row, cmd);
    const memory = profile ? await edge.newBrowserCDPSession() : null;
    if (memory) row.initialProcess = await readBrowserMemory(memory);
    if (mode === 'proof') {
     row.proof = await page.evaluate(m => window.experiment.proof(m), modes);
     await page.screenshot({path: resolve(out, `${name}-${pref}-${districts}-${residents}.png`)});
    } else {
     row.trials = [];
     for (let round = 0; round < repeats; round++) {
      const order = round % 2 ? [...modes].reverse() : modes;
      for (const kind of order) {
       const samples = await page.evaluate(options => window.experiment.run(options), {kind, frames, inFlightLimit});
       const formatted = Object.fromEntries(Object.entries(samples.series).map(([k, v]) => [k, distribution(v)]));
       const {series, ...summary} = samples;
       const item = {round, kind, ...summary, ...formatted};
       row.trials.push(item);
       console.log(JSON.stringify({pref, districts, residents, ...item}));
      }
     }
    }
    if (memory) row.finalProcess = await readBrowserMemory(memory);
    trials.push(row);
    writeFileSync(resolve(out, `${name}.json`), JSON.stringify(trials, null, 2));
    if (mode === 'proof') console.log(JSON.stringify(row));
   } finally {await edge.close()}
  }
 } else {
  throw new Error('Use compile, adapters, proof or bench');
 }
} finally {
 server.closeAllConnections();
 server.close();
}
