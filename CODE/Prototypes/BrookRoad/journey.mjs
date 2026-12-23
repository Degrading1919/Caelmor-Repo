// Continuous traversal from Whisperflow Landing over Maelin's ferry to the
// Brookhollow quay with the gameplay camera, using only real move intents.
// Usage: node journey.mjs <outDir> [--gpu high-performance|low-power] [--size 1920x1080] [--shots] [--id <guid>]
import {launch, open, renderer, walk, sleep} from './harness.mjs';
import {mkdirSync, writeFileSync} from 'node:fs';
const argv = process.argv.slice(2), out = argv[0] || '.work/journey', flag = k => argv.includes(k), opt = (k, d) => {const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d};
const [width, height] = opt('--size', '1600x900').split('x').map(Number), gpu = opt('--gpu', 'high-performance'), id = opt('--id', '0000000000000000000000000000a001');
mkdirSync(out, {recursive: true});
const K = Math.SQRT1_2, T = (u, v) => [183.141 + (u - v) * K, 294.863 + (u + v) * K];
const plan = (await import('./.work/plan.js')).default;
// Waypoints follow the planned route; the server path-finds between them.
const legs = [['landing', 2, -4], ['slip', 4, 6.4], ['ferry', 4, 25.6], ...plan.road.filter((_, i) => i % 12 === 6).map((p, i) => ['road' + i, p[0], p[1]]),
 ['gate', ...T(-86, 9.5)], ['street', ...T(-36, 5)], ['shelter', ...T(0, 2)], ['slip-top', ...T(0, 8)], ['quay-street', ...T(30, 4)], ['back', ...T(-60, 4)]];
const browser = await launch({gpu});
const {page, errors, context} = await open(browser, {id, width, height});
const gpuInfo = await renderer(page);
console.log(JSON.stringify(gpuInfo));
await page.evaluate(() => {window.lab.road.focus = null; window.__f = []; let last = performance.now(); const tick = now => {window.__f.push(now - last); last = now; requestAnimationFrame(tick)}; requestAnimationFrame(tick)});
const report = {gpu: gpuInfo, width, height, legs: []};
const t0 = Date.now();
for (const [name, x, z] of legs) {
 const s = Date.now();
 let ok = true;
 try {await walk(page, x, z, 180000)} catch {ok = false}
 const st = await page.evaluate(() => {const p = window.lab.live.state.packet, f = window.__f.splice(0); f.sort((a, b) => a - b); const q = k => f[Math.min(f.length - 1, Math.floor(f.length * k))] || 0;
  return {x: p.x, z: p.z, notice: p.notice, frames: f.length, p50: q(.5), p95: q(.95), p99: q(.99), max: f.at(-1) || 0, over50: f.filter(v => v > 50).length, calls: window.lab.r.info.render.calls, tris: window.lab.r.info.render.triangles,
   geometries: window.lab.r.info.memory.geometries, textures: window.lab.r.info.memory.textures, heap: performance.memory?.usedJSHeapSize, ...window.lab.road.stats}});
 report.legs.push({name, ok, seconds: (Date.now() - s) / 1000, ...st});
 console.log(name, ok ? 'ok' : 'FAILED', JSON.stringify(st));
 if (flag('--shots')) {await sleep(600); await page.screenshot({path: `${out}/${name}.jpg`, quality: 86})}
 if (!ok) break;
}
report.seconds = (Date.now() - t0) / 1000;
report.residency = await page.evaluate(() => ({log: window.lab.road.res.log, stats: window.lab.road.res.stats}));
report.errors = errors;
writeFileSync(`${out}/journey.json`, JSON.stringify(report, null, 1));
console.log('total', report.seconds, 's errors', errors.slice(0, 5));
await context.close(); await browser.close();
