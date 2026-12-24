// Client benchmark and soak against the bench host (port 4218).
//   views:   fixed review plates in all three towns, per GPU and resolution
//   journey: the player walks Landing → ferry → road → Brookhollow → road →
//            Greyharrow (or back) with real intents, sampling frame pacing,
//            residency and memory per leg
//   soak:    journeys back and forth for N minutes with socket bots wandering,
//            recording memory per lap
// Usage: node tools/bench.mjs <outDir> views|journey|soak [--gpus high-performance,low-power]
//        [--sizes 1280x720,1920x1080,2560x1440] [--minutes 30] [--bots 30] [--simple]
// The player is test identity ...b003 (The True Line done), seeded on the bench run.
import {launch, open, renderer, walk, cross, settle, sleep, cookie, PORT} from './harness.mjs';
import {mkdirSync, writeFileSync, readFileSync, existsSync} from 'node:fs';
const argv = process.argv.slice(2), out = argv[0] || '.work/bench', mode = argv[1] || 'views';
const opt = (k, d) => {const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d};
const gpus = opt('--gpus', 'high-performance,low-power').split(','), sizes = opt('--sizes', '1280x720,1920x1080,2560x1440').split(',');
const minutes = +opt('--minutes', 30), botCount = +opt('--bots', 30), simple = argv.includes('--simple');
mkdirSync(out, {recursive: true});
const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
const F = Object.fromEntries(W.locations.map(l => [l.id, l.frame]));
const at = (id, u, v) => {const f = F[id], a = f.angle; return [f.origin[0] + u * Math.cos(a) - v * Math.sin(a), f.origin[1] + u * Math.sin(a) + v * Math.cos(a)]};
const P = (id, u, v, y, d, yaw, pitch, fov = 50) => {const [x, z] = at(id, u, v); return [x, y, z, d, yaw - F[id].angle, pitch, fov]};
const VIEWS = {landing: [2, 2, -6, 31, -.24, 20, 41], street: P('brookhollow', -18, 4, 2.2, 17, 3.93 + Math.PI / 4, 19), square: P('greyharrow', 0, 22, 2, 22, .6, 24)};
const route = id => W.routes.find(r => r.id === id).line;
const every = (line, step) => line.filter((_, i) => i % step === step - 1);
const gate = (id, g) => W.locations.find(l => l.id === id).gates[g];
// Journey legs toward Greyharrow; the return is the reverse.
const LEGS = [['landing', 2, -4], ['slip', 4, 6.4], ['ferry', 'cross'],   // the crossing is played (cross op), not walked
 ...every(route('brookhollow_to_landing').slice().reverse(), 14).map((p, i) => ['road A' + i, ...p]),
 ['brookhollow west', ...gate('brookhollow', 'west')], ['high street', ...at('brookhollow', 0, 3)], ['brookhollow east', ...gate('brookhollow', 'east')],
 ...every(route('brookhollow_to_greyharrow'), 30).map((p, i) => ['road B' + i, ...p]),
 ['greyharrow bridge', ...gate('greyharrow', 'road')], ['greyharrow square', ...at('greyharrow', 0, 22)]];

const START = () => {window.lab.trace = []; window.lab.res.log.length = 0; window.__f = []; window.__c = []; let last = performance.now(); const tick = now => {window.__f.push(now - last); window.__c.push(window.lab.r.info.render.calls); last = now; requestAnimationFrame(tick)}; requestAnimationFrame(tick)};
const TAKE = () => {
 const f = window.__f.splice(0), c = window.__c.splice(0), s = [...f].sort((a, b) => a - b), q = k => s[Math.min(s.length - 1, Math.floor(s.length * k))] || 0, cs = [...c].sort((a, b) => a - b);
 const m = window.lab.r.info.memory, sum = f.reduce((a, b) => a + b, 0);
 // Long frames with the phases of the frame before the gap ([stream, pump, stage, update, render] ms) and residency events.
 const tr = window.lab.trace.splice(0), log = window.lab.res.log.splice(0), long = [];
 for (let k = 1; k < tr.length; k++) {const dt = tr[k][0] - tr[k - 1][0]; if (dt > 100) long.push({dt: +dt.toFixed(1), phases: tr[k - 1].slice(1, 6).map(v => +v.toFixed(1)), events: log.filter(e => e.t > tr[k - 1][0] - 400 && e.t < tr[k][0] + 50).map(e => e.kind + ' ' + e.name + (e.ms ? ' ' + e.ms : '')).slice(0, 10)})}
 return {frames: f.length, fps: +(f.length / (sum / 1000)).toFixed(1), p50: +q(.5).toFixed(2), p95: +q(.95).toFixed(2), p99: +q(.99).toFixed(2), max: +(s.at(-1) || 0).toFixed(1),
  over33: f.filter(v => v > 33.4).length, over100: f.filter(v => v > 100).length, over250: f.filter(v => v > 250).length, long, calls: cs[cs.length >> 1] || 0, tris: window.lab.r.info.render.triangles,
  geometries: m.geometries, textures: m.textures, programs: window.lab.r.info.programs?.length, heapMB: +((performance.memory?.usedJSHeapSize || 0) / 1048576).toFixed(1),
  places: {...window.lab.stats.places}, tiles: window.lab.stats.tiles, plants: window.lab.stats.plants};
};
function serverLast() {
 const f = '.work/bench-host.log'; if (!existsSync(f)) return null;
 const lines = readFileSync(f, 'utf8').replace(/\0/g, '').split(/\r?\n/).filter(l => l.startsWith('{"tick"'));
 try {return JSON.parse(lines.at(-1))} catch {return null}
}
function bots(n) {
 const list = [];
 for (let i = 0; i < n; i++) {
  const id = (0xc000 + i).toString(16).padStart(32, '0');
  const ws = new WebSocket(`ws://127.0.0.1:${PORT}/live`, {headers: {Cookie: 'lowmark=' + cookie(id), Origin: `http://127.0.0.1:${PORT}`}});
  const b = {ws, n: 0}; ws.onerror = () => {}; list.push(b);
 }
 const pts = W.locations.flatMap(l => Object.values(l.points));
 const timer = setInterval(() => {for (const b of list) if (b.ws.readyState === 1 && Math.random() < .05) {const p = pts[Math.floor(Math.random() * pts.length)]; b.ws.send(JSON.stringify({n: ++b.n, op: 'move', key: '', x: p[0], z: p[1]}))}}, 1000);
 return {close() {clearInterval(timer); for (const b of list) b.ws.close()}};
}
async function journey(page, label) {
 const here = await page.evaluate(() => window.lab.live.state.me);
 const back = here.x > 400;
 const legs = back ? LEGS.slice().reverse() : LEGS;
 const rows = [], t0 = Date.now();
 await page.evaluate(START); await sleep(500); await page.evaluate(TAKE);
 for (const [name, x, z] of legs) {
  const s = Date.now();
  try {if (x === 'cross') await cross(page); else await walk(page, x, z, 240000)} catch (e) {rows.push({leg: name, failed: String(e).slice(0, 120)}); break}
  rows.push({leg: name, seconds: (Date.now() - s) / 1000, ...(await page.evaluate(TAKE))});
 }
 const all = rows.filter(r => r.frames);
 const frames = all.reduce((a, r) => a + r.frames, 0);
 return {label, direction: back ? 'Greyharrow → Landing' : 'Landing → Greyharrow', seconds: (Date.now() - t0) / 1000, ok: !rows.some(r => r.failed), frames,
  worstP99: Math.max(...all.map(r => r.p99)), worstMax: Math.max(...all.map(r => r.max)), minFps: Math.min(...all.map(r => r.fps)), over100: all.reduce((a, r) => a + r.over100, 0), over250: all.reduce((a, r) => a + r.over250, 0),
  worstSlice: await page.evaluate(() => [window.lab.res.stats.worstSlice, +window.lab.res.stats.worstSliceMs.toFixed(1)]),
  peakGeometries: Math.max(...all.map(r => r.geometries)), peakTextures: Math.max(...all.map(r => r.textures)), peakHeapMB: Math.max(...all.map(r => r.heapMB)), legs: rows};
}
const results = [];
const save = () => writeFileSync(`${out}/${mode}.json`, JSON.stringify(results, null, 1));
for (const gpu of gpus) for (const size of (mode === 'views' ? sizes : [sizes[0]])) {
 const [width, height] = size.split('x').map(Number);
 const browser = await launch({gpu, extra: ['--disable-gpu-vsync', '--disable-frame-rate-limit']});
 const {page, errors} = await open(browser, {id: '0000000000000000000000000000b003', width, height, query: simple ? '?simple' : ''});
 if (simple) await page.evaluate(() => {window.lab.noReflect = true});
 const info = await renderer(page);
 console.log('==', gpu, size, info.renderer);
 const row = {gpu, renderer: info.renderer, width, height, simple};
 if (mode === 'views') {
  row.views = {};
  for (const [name, plate] of Object.entries(VIEWS)) {
   await page.evaluate(p => {window.lab.focus = {x: p[0], z: p[2]}; window.lab.shot(p)}, plate);
   await settle(page, 2500);
   await page.evaluate(START); await sleep(6000);
   row.views[name] = await page.evaluate(TAKE);
   if (gpu === gpus[0]) await page.screenshot({path: `${out}/${name}-${size}${simple ? '-simple' : ''}.jpg`, quality: 85});
   console.log(' ', name, JSON.stringify({fps: row.views[name].fps, p95: row.views[name].p95, calls: row.views[name].calls, tris: row.views[name].tris}));
  }
  await page.evaluate(() => {window.lab.focus = null; window.lab.follow()});
 } else if (mode === 'journey') {
  const crowd = bots(botCount);
  row.journey = await journey(page, 'single');
  crowd.close();
  console.log(' journey', JSON.stringify({ok: row.journey.ok, s: row.journey.seconds, minFps: row.journey.minFps, worstP99: row.journey.worstP99, max: row.journey.worstMax, over100: row.journey.over100, over250: row.journey.over250, slice: row.journey.worstSlice}));
  for (const l of row.journey.legs) for (const g of l.long || []) console.log('   ', l.leg, g.dt, JSON.stringify(g.phases), g.events.join(' | '));
 } else if (mode === 'soak') {
  const crowd = bots(botCount), end = Date.now() + minutes * 60000;
  row.laps = [];
  while (Date.now() < end) {
   const lap = await journey(page, 'lap ' + (row.laps.length + 1));
   const s = serverLast();
   row.laps.push({...lap, legs: undefined, server: s && {clients: s.clients, p95: s.p95, max: s.max, deadlines: s.deadlines, workingSetMB: +(s.workingSet / 1048576).toFixed(0)}});
   console.log(' lap', row.laps.length, JSON.stringify({ok: lap.ok, s: lap.seconds, minFps: lap.minFps, worstMax: lap.worstMax, geo: lap.peakGeometries, tex: lap.peakTextures, heap: lap.peakHeapMB}));
   results[0] = row; save();
   if (!lap.ok) break;
  }
  crowd.close();
 }
 row.errors = errors.slice(0, 10);
 if (mode !== 'soak') results.push(row);
 save();
 await browser.close(); await sleep(2000);
}
console.log('done');
