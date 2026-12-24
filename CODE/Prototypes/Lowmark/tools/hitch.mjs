// Transition-hitch probe. Moves a camera "ghost" along the journey route
// (Landing → ferry → road → Brookhollow → road → Greyharrow and back) at a set
// speed without moving the authoritative player, so residency, uploads and
// disposal run exactly as on a walk but in a fraction of the time. Records every
// frame's phases (stream, pump, drip, update, render) and the residency events
// around each long frame. The real walk is `bench.mjs journey`.
// Usage: TRIAL_RUN=test LOWMARK_PORT=4303 node tools/hitch.mjs <outDir> [--speed 6] [--gpu high-performance]
//        [--size 1920x1080] [--laps 1] [--trace]
import {launch, open, renderer, settle, sleep} from './harness.mjs';
import {mkdirSync, writeFileSync, readFileSync} from 'node:fs';
const argv = process.argv.slice(2), out = argv[0] || '.work/hitch';
const opt = (k, d) => {const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d};
const speed = +opt('--speed', 6), gpu = opt('--gpu', 'high-performance'), [width, height] = opt('--size', '1920x1080').split('x').map(Number), laps = +opt('--laps', 1);
mkdirSync(out, {recursive: true});
const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
const F = Object.fromEntries(W.locations.map(l => [l.id, l.frame]));
const at = (id, u, v) => {const f = F[id], a = f.angle; return [f.origin[0] + u * Math.cos(a) - v * Math.sin(a), f.origin[1] + u * Math.sin(a) + v * Math.cos(a)]};
const route = id => W.routes.find(r => r.id === id).line;
const gate = (id, g) => W.locations.find(l => l.id === id).gates[g];
// The camera glides the ferry lane (the crossing scene's path): this drive is a
// client-side ghost for streaming, not a host walk, so the shut lane does not apply.
const PATH = [[2, -4], [4, 6.4], [4, 25.6], ...route('brookhollow_to_landing').slice().reverse(),
 gate('brookhollow', 'west'), at('brookhollow', 0, 3), gate('brookhollow', 'east'), ...route('brookhollow_to_greyharrow'),
 gate('greyharrow', 'road'), at('greyharrow', 0, 22)];

const browser = await launch({gpu, extra: ['--disable-gpu-vsync', '--disable-frame-rate-limit']});
const {page, errors} = await open(browser, {id: process.env.ID || '0000000000000000000000000000b003', width, height});
const info = await renderer(page);
console.log('==', gpu, width + 'x' + height, info.renderer);
await settle(page, 2000);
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
   window.__progress = [i, pts.length, Math.round(x), Math.round(z)];
   if (i >= pts.length - 1) done(); else requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
 });
});
const result = {gpu, renderer: info.renderer, width, height, speed, legs: []};
for (let lap = 0; lap < laps * 2; lap++) {
 const pts = lap % 2 ? PATH.slice().reverse() : PATH;
 await page.evaluate(() => {window.lab.trace = []; window.lab.res.log.length = 0});
 const t0 = Date.now();
 const driving = page.evaluate(([p, s]) => window.__drive(p, s).then(() => 'done'), [pts, speed]);
 for (;;) {
  const r = await Promise.race([driving, sleep(20000).then(() => null)]);
  if (r) break;
  console.log('   at', JSON.stringify(await page.evaluate(() => [window.__progress, window.lab.stats.places, window.lab.places.jobs.length])));
  if (Date.now() - t0 > 900000) throw new Error('drive timed out');
 }
 await sleep(1500);
 const leg = await page.evaluate(() => {
  const tr = window.lab.trace.splice(0), log = window.lab.res.log.splice(0), m = window.lab.r.info.memory;
  const frames = [];
  for (let k = 1; k < tr.length; k++) frames.push({t: tr[k][0], dt: tr[k][0] - tr[k - 1][0], prev: tr[k - 1]});
  const s = frames.map(f => f.dt).sort((a, b) => a - b), q = k => s[Math.min(s.length - 1, Math.floor(s.length * k))] || 0;
  const long = frames.filter(f => f.dt > 50).map(f => ({at: Math.round(f.t), dt: +f.dt.toFixed(1),
   // the frame that ran just before the gap: [stream, pump, drip, update, render] ms and calls
   phases: f.prev.slice(1, 6).map(v => +v.toFixed(1)), calls: f.prev[6],
   events: log.filter(e => e.t > f.prev[0] - 400 && e.t < f.t + 50).map(e => e.kind + ' ' + e.name + (e.ms ? ' ' + e.ms : ''))}));
  return {frames: frames.length, p50: +q(.5).toFixed(1), p99: +q(.99).toFixed(1), max: +(s.at(-1) || 0).toFixed(1), over50: frames.filter(f => f.dt > 50).length,
   over100: frames.filter(f => f.dt > 100).length, over250: frames.filter(f => f.dt > 250).length, geometries: m.geometries, textures: m.textures,
   heapMB: +((performance.memory?.usedJSHeapSize || 0) / 1048576).toFixed(1), worstSliceMs: +window.lab.res.stats.worstSliceMs.toFixed(1), worstSlice: window.lab.res.stats.worstSlice, programs: window.lab.r.info.programs.length, programNames: Object.entries(window.lab.r.info.programs.reduce((a, p) => (a[p.name] = (a[p.name] || 0) + 1, a), {})).map(([k, v]) => k + '×' + v).join(' '), long};
 });
 leg.direction = lap % 2 ? 'back' : 'out'; leg.seconds = (Date.now() - t0) / 1000;
 result.legs.push(leg);
 console.log(' leg', lap, leg.direction, JSON.stringify({s: leg.seconds, p99: leg.p99, max: leg.max, over50: leg.over50, over100: leg.over100, geo: leg.geometries, tex: leg.textures, heap: leg.heapMB, slice: leg.worstSliceMs, sliceName: leg.worstSlice, programs: leg.programs}));
 for (const l of leg.long.filter(l => l.dt > 100)) console.log('   ', l.dt, JSON.stringify(l.phases), l.calls, l.events.slice(0, 8).join(' | '));
}
result.errors = errors.slice(0, 10);
writeFileSync(`${out}/hitch-${gpu}.json`, JSON.stringify(result, null, 1));
await browser.close();
console.log('errors', JSON.stringify(result.errors));
