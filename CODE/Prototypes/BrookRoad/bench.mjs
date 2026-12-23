// Connected-world client benchmark: continuous traversal plus populated
// Brookhollow, per GPU and resolution, with uncapped frame pacing.
// Usage: node bench.mjs <outDir> [--gpus high-performance,low-power] [--sizes 1280x720,1920x1080,2560x1440] [--bots 40]
// Bots must be seeded first (see README: seed ...c1NN brook).
import {launch, open, renderer, walk, sleep, cookie} from './harness.mjs';
import {mkdirSync, writeFileSync, readFileSync} from 'node:fs';
const argv = process.argv.slice(2), out = argv[0] || '.work/bench', opt = (k, d) => {const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d};
const gpus = opt('--gpus', 'high-performance,low-power').split(','), sizes = opt('--sizes', '1280x720,1920x1080,2560x1440').split(','), botCount = +opt('--bots', 40);
mkdirSync(out, {recursive: true});
const K = Math.SQRT1_2, T = (u, v) => [183.141 + (u - v) * K, 294.863 + (u + v) * K];
const plan = (await import('./.work/plan.js')).default;
const toLanding = [['street', ...T(-36, 5)], ['gate', ...T(-86, 9.5)], ...plan.road.filter((_, i) => i % 18 === 9).reverse().map((p, i) => ['road' + i, p[0], p[1]]), ['ferry', 4, 25.6], ['slip', 4, 6.4], ['landing', 2, -4]];
const toTown = [...toLanding].reverse().slice(1).concat([['street', ...T(-36, 5)], ['square', ...T(-2, 4)]]);

// Server metrics come from the host's stdout log, one JSON line per 50 ticks.
const serverLog = '.work/server-test.log';
function server() {
 const lines = readFileSync(serverLog, 'utf16le').split(/\r?\n/).filter(l => l.startsWith('{'));
 const parse = s => {try {return JSON.parse(s)} catch {return null}};
 let last = parse(lines.at(-1));
 if (!last) {const u = readFileSync(serverLog, 'utf8').split(/\r?\n/).filter(l => l.startsWith('{')); last = parse(u.at(-1))}
 return last;
}
// Frame sampler injected into the page.
const START = () => {window.__f = []; window.__c = []; let last = performance.now(); window.__long = []; const tick = now => {if (now - last > 50) window.__long.push([Math.round(now), Math.round(now - last), window.lab.live.state.packet.x.toFixed(0) + ',' + window.lab.live.state.packet.z.toFixed(0)]); window.__f.push(now - last); window.__c.push(window.lab.r.info.render.calls); last = now; window.__raf = requestAnimationFrame(tick)}; window.__raf = requestAnimationFrame(tick)};
const TAKE = () => {
 const f = window.__f.splice(0), c = window.__c.splice(0), s = [...f].sort((a, b) => a - b), q = k => s[Math.min(s.length - 1, Math.floor(s.length * k))] || 0, cs = [...c].sort((a, b) => a - b);
 const m = window.lab.r.info.memory, st = window.lab.live.state;
 return {frames: f.length, seconds: f.reduce((a, b) => a + b, 0) / 1000, fps: f.length / (f.reduce((a, b) => a + b, 0) / 1000), p50: q(.5), p95: q(.95), p99: q(.99), max: s.at(-1) || 0,
  over33: f.filter(v => v > 33.4).length, over50: f.filter(v => v > 50).length, over100: f.filter(v => v > 100).length, callsMedian: cs[cs.length >> 1] || 0, callsMax: cs.at(-1) || 0,
  geometries: m.geometries, textures: m.textures, heapMB: (performance.memory?.usedJSHeapSize || 0) / 1048576, received: st.received, peers: st.packet.peers.length, res: {...window.lab.road.res.stats}, stats: {...window.lab.road.stats}};
};
const results = [];
for (const gpu of gpus) for (const size of sizes) {
 const [width, height] = size.split('x').map(Number);
 const browser = await launch({gpu, extra: ['--disable-gpu-vsync', '--disable-frame-rate-limit']});
 const {page, context, errors} = await open(browser, {id: '0000000000000000000000000000a001', width, height});
 const gpuInfo = await renderer(page);
 const cdp = await context.newCDPSession(page); await cdp.send('Performance.enable');
 const metrics = async () => Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(m => [m.name, m.value]));
 const row = {gpu, requested: gpu, renderer: gpuInfo.renderer, width, height};
 console.log('==', gpu, size, gpuInfo.renderer);
 await page.evaluate(START); await sleep(2500); await page.evaluate(TAKE);
 // Traversal in whichever direction the walker currently faces.
 const atTown = await page.evaluate(() => window.lab.live.state.packet.z > 120);
 const legs = atTown ? toLanding : toTown;
 const s0 = server(), recv0 = await page.evaluate(() => window.lab.live.state.received), m0 = await metrics(), t0 = Date.now();
 let ok = true, failed = '';
 for (const [name, x, z] of legs) {try {await walk(page, x, z, 120000)} catch {ok = false; failed = name; break}}
 const dt = (Date.now() - t0) / 1000, m1 = await metrics(), s1 = server();
 row.traversal = {direction: atTown ? 'Brookhollow to Landing' : 'Landing to Brookhollow', ok, failed, wallSeconds: dt, ...(await page.evaluate(TAKE)),
  downKBps: ((await page.evaluate(() => window.lab.live.state.received)) - recv0) / 1024 / dt, mainThreadBusy: m1.TaskDuration - m0.TaskDuration, jsHeapMB: m1.JSHeapUsedSize / 1048576,
  serverTickP95: s1?.p95, serverTickMax: s1?.max, serverDeadlines: (s1?.deadlines ?? 0) - (s0?.deadlines ?? 0), residency: await page.evaluate(() => window.lab.road.res.log.filter(e => !/^(tile|plants)/.test(e.name)).slice(-14)), long: await page.evaluate(() => window.__long.splice(0))};
 console.log(' traversal', JSON.stringify({ok, fps: row.traversal.fps.toFixed(0), p95: row.traversal.p95.toFixed(1), p99: row.traversal.p99.toFixed(1), max: row.traversal.max.toFixed(0), calls: row.traversal.callsMax}));
 // Populated: walk into the square, then bots wander the street around us.
 try {await walk(page, ...T(-2, 4), 240000)} catch {}
 const bots = [];
 for (let i = 0; i < botCount; i++) {
  const id = '00000000000000000000000000' + (0xc100 + i).toString(16).padStart(6, '0');
  const ws = new WebSocket('ws://127.0.0.1:4207/live', {headers: {Cookie: 'brookroad=' + cookie(id), Origin: 'http://127.0.0.1:4207'}});
  const bot = {ws, n: 0, down: 0}; ws.onmessage = e => {bot.down += e.data.length ?? e.data.byteLength}; ws.onerror = () => {}; bots.push(bot);
 }
 await sleep(1500);
 const wander = setInterval(() => {for (const b of bots) if (b.ws.readyState === 1 && Math.random() < .4) {const [x, z] = T(-30 + Math.random() * 60, -3 + Math.random() * 18); b.ws.send(JSON.stringify({n: ++b.n, op: 'move', key: '', x, z}))}}, 1000);
 await sleep(4000); await page.evaluate(TAKE);
 const p0 = await metrics(), r0 = await page.evaluate(() => window.lab.live.state.received), ps0 = server();
 await sleep(20000);
 const p1 = await metrics(), ps1 = server();
 row.populated = {bots: botCount, ...(await page.evaluate(TAKE)), downKBps: ((await page.evaluate(() => window.lab.live.state.received)) - r0) / 1024 / 20, botDownKBpsEach: bots.reduce((a, b) => a + b.down, 0) / 1024 / 25.5 / botCount,
  mainThreadBusy: p1.TaskDuration - p0.TaskDuration, serverClients: ps1?.clients, serverTickP50: ps1?.p50, serverTickP95: ps1?.p95, serverTickMax: ps1?.max, serverDeadlines: (ps1?.deadlines ?? 0) - (ps0?.deadlines ?? 0), serverOutKBps: ((ps1?.outbound ?? 0) - (ps0?.outbound ?? 0)) / 1024 / 20, serverWorkingSetMB: (ps1?.workingSet ?? 0) / 1048576};
 clearInterval(wander); for (const b of bots) b.ws.close();
 console.log(' populated', JSON.stringify({peers: row.populated.peers, fps: row.populated.fps.toFixed(0), p95: row.populated.p95.toFixed(1), calls: row.populated.callsMax, tick95: row.populated.serverTickP95}));
 await page.screenshot({path: `${out}/${gpu}-${size}.jpg`, quality: 84});
 row.errors = errors;
 results.push(row);
 writeFileSync(`${out}/bench.json`, JSON.stringify(results, null, 1));
 await context.close(); await browser.close(); await sleep(3000);
}
console.log('done');
