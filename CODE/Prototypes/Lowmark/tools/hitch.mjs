// Transition-hitch probe. Moves a camera "ghost" along the journey route
// (Landing → ferry → road → Brookhollow → road → Greyharrow and back) at a set
// speed without moving the authoritative player, so residency, uploads and
// disposal run exactly as on a walk but in a fraction of the time. Records every
// frame's phases (stream, pump, drip, update, render) and the residency events
// around each long frame. The real walk is `bench.mjs journey`.
// Usage: TRIAL_RUN=test LOWMARK_PORT=4303 node tools/hitch.mjs <outDir> [--speed 6] [--gpu high-performance]
//        [--size 1920x1080] [--laps 1] [--policy control|shared|small|combined]
//        [--gpu-timing] [--no-shader-disk-cache] [--screenshots] [--body glb] [--process-memory] [--shore-slices]
//        [--square-slices | --brookhollow-slices] [--packed-line] [--cpu-profile] [--gc-trace] [--legacy-route]
import {launch, open, orientRoute, renderer, settle, sleep} from './harness.mjs';
import {mkdirSync, writeFileSync, readFileSync} from 'node:fs';
import {setTimeout as delay} from 'node:timers/promises';
import {distribution, installTraversalProbe, readBrowserMemory, routeBuildProfile, routeShoreSlices} from './runtime-probe.mjs';
import {routeBrookhollowSlices, routeSquareSlices} from './runtime-square.mjs';
import {routePackedLine} from './runtime-query.mjs';
const argv = process.argv.slice(2), out = argv[0] || '.work/hitch';
const opt = (k, d) => {const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d};
const speed = +opt('--speed', 6), gpu = opt('--gpu', 'high-performance'), [width, height] = opt('--size', '1920x1080').split('x').map(Number), laps = +opt('--laps', 1);
const policy = opt('--policy', 'control'), gpuTiming = argv.includes('--gpu-timing');
const shaderDiskCache = !argv.includes('--no-shader-disk-cache'), screenshots = argv.includes('--screenshots');
const processMemory = argv.includes('--process-memory');
const shoreSlices = argv.includes('--shore-slices');
const squareSlices = argv.includes('--square-slices');
const brookhollowSlices = argv.includes('--brookhollow-slices');
const packedLine = argv.includes('--packed-line');
const legacyRoute = argv.includes('--legacy-route');
const cpuProfile = argv.includes('--cpu-profile'), gcTrace = argv.includes('--gc-trace');
const body = opt('--body', 'default');
if (!['control', 'shared', 'small', 'combined'].includes(policy)) throw new Error('Unknown traversal policy: ' + policy);
if (!['default', 'glb'].includes(body)) throw new Error('Unknown body selection: ' + body);
if (squareSlices && brookhollowSlices) throw new Error('Test Brookhollow slices against the integrated square build');
if (!(Number.isFinite(speed) && speed > 0 && Number.isInteger(laps) && laps > 0)) throw new Error('Speed and lap count must be positive');
mkdirSync(out, {recursive: true});
const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
const F = Object.fromEntries(W.locations.map(l => [l.id, l.frame]));
const at = (id, u, v) => {const f = F[id], a = f.angle; return [f.origin[0] + u * Math.cos(a) - v * Math.sin(a), f.origin[1] + u * Math.sin(a) + v * Math.cos(a)]};
const route = id => W.routes.find(r => r.id === id).line;
const gate = (id, g) => W.locations.find(l => l.id === id).gates[g];
// The camera glides the ferry lane (the crossing scene's path): this drive is a
// client-side ghost for streaming, not a host walk, so the shut lane does not apply.
const roadA = route('brookhollow_to_landing'), roadB = route('brookhollow_to_greyharrow');
const PATH = [[2, -4], [4, 6.4], [4, 25.6], ...(legacyRoute ? [...roadA].reverse() : orientRoute(roadA, [4, 25.6])),
 gate('brookhollow', 'west'), at('brookhollow', 0, 3), gate('brookhollow', 'east'),
 ...(legacyRoute ? roadB : orientRoute(roadB, gate('brookhollow', 'east'))),
 gate('greyharrow', 'road'), at('greyharrow', 0, 22)];

const extra = ['--disable-gpu-vsync', '--disable-frame-rate-limit'];
if (!shaderDiskCache) extra.push('--disable-gpu-shader-disk-cache');
const browser = await launch({gpu, extra});
try {
const browserCDP = gcTrace || processMemory && process.platform === 'win32' ? await browser.newBrowserCDPSession() : null;
const {page, errors} = await open(browser, {
 id: process.env.ID || '0000000000000000000000000000b003', width, height,
 query: body === 'glb' ? '?body=glb' : '',
 async configure(context) {
  if (shoreSlices) await routeShoreSlices(context);
  if (squareSlices) await routeSquareSlices(context);
  if (brookhollowSlices) await routeBrookhollowSlices(context);
  if (packedLine) await routePackedLine(context);
  if (cpuProfile) await routeBuildProfile(context);
 },
});
const info = await renderer(page);
console.log('==', gpu, width + 'x' + height, info.renderer);
await settle(page, 2000);
await page.evaluate(installTraversalProbe, {policy, gpuTiming, buildProfile: cpuProfile});
const profiler = cpuProfile ? await page.context().newCDPSession(page) : null;
if (profiler) {
 await profiler.send('Profiler.enable');
 await profiler.send('Profiler.setSamplingInterval', {interval: 1000});
 await profiler.send('Profiler.start');
}
const collections = {MinorGC: [], MajorGC: []};
if (gcTrace) {
 browserCDP.on('Tracing.dataCollected', ({value}) => {
  for (const e of value) if (e.ph === 'X' && Object.hasOwn(collections, e.name) && Number.isFinite(e.dur)) {
   collections[e.name].push(e.dur / 1000);
  }
 });
 await browserCDP.send('Tracing.start', {categories: 'devtools.timeline,v8,disabled-by-default-v8.gc'});
}
await page.evaluate(() => {
 window.__drive = (pts, speed) => new Promise(done => {
  const L = window.lab; let i = 0, x = pts[0][0], z = pts[0][1], last = performance.now(), yaw = L.yaw;
  const step = now => {
   const dt = Math.min(.1, (now - last) / 1000); last = now; let left = speed * dt, dx = 0, dz = 0;
   while (left > 0 && i < pts.length - 1) {
    const [tx, tz] = pts[i + 1], d = Math.hypot(tx - x, tz - z);
    if (d < 1e-6) {i++; continue}
    dx = (tx - x) / d; dz = (tz - z) / d;
    if (d <= left) {x = tx; z = tz; left -= d; i++} else {x += dx * left; z += dz * left; left = 0}
   }
   if (dx || dz) {const want = Math.atan2(-dx, -dz); let e = want - yaw; e = Math.atan2(Math.sin(e), Math.cos(e)); yaw += e * Math.min(1, dt * 2)}
   L.yaw = yaw; L.ghost = {x, y: L.world.seat(x, z), z}; L.focus = {x, z};
   window.__sampleTraversalProbe();
   window.__progress = [i, pts.length, Math.round(x), Math.round(z)];
   if (i >= pts.length - 1) done(); else requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
 });
});
const dpr = await page.evaluate(() => devicePixelRatio);
const result = {gpu, ...info, browser: browser.version(), width, height, dpr, speed, laps, policy, shoreSlices, squareSlices, brookhollowSlices, packedLine, legacyRoute, body, gpuTiming, shaderDiskCache, processMemory, legs: []};
const write = () => writeFileSync(`${out}/hitch-${gpu}.json`, JSON.stringify(result, null, 1));
for (let lap = 0; lap < laps * 2; lap++) {
 const pts = lap % 2 ? PATH.slice().reverse() : PATH;
 await page.evaluate(() => {
  window.lab.trace = []; window.lab.res.log.length = 0;
  Object.assign(window.lab.res.stats, {worstSliceMs: 0, worstSlice: ''});
  window.__resetTraversalProbe();
 });
 const t0 = Date.now();
 const driving = page.evaluate(([p, s]) => window.__drive(p, s).then(() => 'done'), [pts, speed]);
 for (;;) {
  const r = await Promise.race([driving, delay(20000, null, {ref: false})]);
  if (r) break;
  console.log('   at', JSON.stringify(await page.evaluate(() => [window.__progress, window.lab.stats.places, window.lab.places.jobs.length])));
  if (Date.now() - t0 > 900000) throw new Error('drive timed out');
 }
 await sleep(1500);
 const raw = await page.evaluate(() => {
  const tr = window.lab.trace.splice(0), log = window.lab.res.log.splice(0), m = window.lab.r.info.memory;
  window.lab.trace = null;
  const frames = [];
  for (let k = 1; k < tr.length; k++) frames.push({t: tr[k][0], dt: tr[k][0] - tr[k - 1][0], prev: tr[k - 1]});
  const long = frames.filter(f => f.dt > 50).map(f => ({at: Math.round(f.t), dt: +f.dt.toFixed(1),
   // the frame that ran just before the gap: [stream, pump, drip, update, render] ms and calls
   phases: f.prev.slice(1, 6).map(v => +v.toFixed(1)), calls: f.prev[6],
   events: log.filter(e => e.t > f.prev[0] - 400 && e.t < f.t + 50).map(e => e.kind + ' ' + e.name + (e.ms ? ' ' + e.ms : ''))}));
  return {intervals: frames.map(f => f.dt), phases: tr.map(f => f.slice(1, 6)), long,
   geometries: m.geometries, textures: m.textures, programs: window.lab.r.info.programs.length,
   heapMB: performance.memory ? +(performance.memory.usedJSHeapSize / 1048576).toFixed(1) : null,
   residency: window.lab.places.list.map(p => ({id: p.loc.def.id, state: p.state})),
   events: log.filter(e => ['request', 'built', 'compiled', 'stage', 'staged', 'show', 'park', 'drop'].includes(e.kind)),
   queueAtEnd: {build: window.lab.res.queue.length, residency: window.lab.places.jobs.length},
   worstSliceMs: +window.lab.res.stats.worstSliceMs.toFixed(1), worstSlice: window.lab.res.stats.worstSlice,
   probe: window.__readTraversalProbe()};
 });
 const {intervals, phases, probe, ...leg} = raw;
 if (!intervals.length || intervals.length >= 19999) throw new Error('Traversal trace was empty or reached its 20,000-frame limit');
 const {samples, ...percentiles} = distribution(intervals);
 const sum = intervals.reduce((total, ms) => total + ms, 0);
 const over = ms => intervals.filter(dt => dt > ms).length;
 Object.assign(leg, percentiles, {frames: samples, fps: +(1000 * samples / sum).toFixed(1),
  over16: over(1000 / 60), over33: over(1000 / 30), over50: over(50), over100: over(100), over250: over(250),
  cpuFrameMs: distribution(phases.map(f => f.reduce((total, ms) => total + ms, 0))),
  phaseMs: Object.fromEntries(['stream', 'pump', 'stage', 'update', 'renderSubmit'].map((name, i) => [name, distribution(phases.map(f => f[i]))])),
  gpuFrameMs: distribution(probe.gpu), gpuTimerSupported: probe.gpuTimerSupported,
  gpuDropped: probe.gpuDropped, gpuUnresolved: probe.gpuUnresolved,
  drawCalls: distribution(probe.frames.map(f => f[0])), triangles: distribution(probe.frames.map(f => f[1])),
  submittedRenderCalls: probe.submittedRenderCalls, reveals: probe.reveals, slowBuildSteps: probe.slowBuildSteps,
  peakBuildQueue: probe.peakBuildQueue, peakResidencyQueue: probe.peakResidencyQueue,
  stageSubmitMs: distribution(probe.stageCalls), compileSubmitMs: distribution(probe.compileCalls), releaseMs: distribution(probe.releaseCalls),
  resourceTimingSinceNavigation: {...probe.resourceTimingSinceNavigation, durationsMs: distribution(probe.resourceTimingSinceNavigation.durationsMs)},
 });
 leg.direction = lap % 2 ? 'back' : 'out'; leg.seconds = (Date.now() - t0) / 1000;
 if (processMemory && process.platform === 'win32') {
  Object.assign(leg, await readBrowserMemory(browserCDP));
 }
 result.legs.push(leg);
 result.errors = errors.slice(0, 10);
 write();
 if (screenshots) await page.screenshot({path: `${out}/${gpu}-leg-${lap + 1}.png`, timeout: 15000});
 console.log(' leg', lap, leg.direction, JSON.stringify({s: leg.seconds, p99: leg.p99, max: leg.max, over50: leg.over50, over100: leg.over100, geo: leg.geometries, tex: leg.textures, heap: leg.heapMB, slice: leg.worstSliceMs, sliceName: leg.worstSlice, programs: leg.programs}));
 for (const l of leg.long.filter(l => l.dt > 100)) console.log('   ', l.dt, JSON.stringify(l.phases), l.calls, l.events.slice(0, 8).join(' | '));
}
result.errors = errors.slice(0, 10);
if (profiler) {
 const {profile} = await profiler.send('Profiler.stop');
 writeFileSync(`${out}/hitch-${gpu}.cpuprofile`, JSON.stringify(profile));
}
if (gcTrace) {
 const traceComplete = new Promise(resolve => browserCDP.once('Tracing.tracingComplete', resolve));
 await browserCDP.send('Tracing.end');
 await traceComplete;
 result.browserGcTrace = Object.fromEntries(Object.entries(collections).map(([kind, ms]) => [kind, {
  count: ms.length, totalPauseMs: +ms.reduce((total, time) => total + time, 0).toFixed(2), pauseMs: distribution(ms),
 }]));
}
write();
console.log('errors', JSON.stringify(result.errors));
} finally {
 await browser.close();
}
