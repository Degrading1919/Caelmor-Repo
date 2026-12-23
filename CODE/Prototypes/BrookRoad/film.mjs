// Record real gameplay tabs (Playwright screencast of the live page; no
// generated frames). 1: continuous walk Whisperflow Landing -> ferry -> road ->
// Brookhollow. 2: the opening of The Flood Kitchen in Brookhollow with other
// connected players about. Encoded to MP4 with film.py.
// Usage: node film.mjs [journey|kitchen] (needs the test host on 4207)
import {launch, cookie, walk, sleep} from './harness.mjs';
import {mkdirSync, renameSync} from 'node:fs';
const which = process.argv[2] || 'journey', dir = '.work/film';
mkdirSync(dir, {recursive: true});
const K = Math.SQRT1_2, T = (u, v) => [183.141 + (u - v) * K, 294.863 + (u + v) * K];
const plan = (await import('./.work/plan.js')).default;
const browser = await launch();
const context = await browser.newContext({viewport: {width: 1280, height: 720}, recordVideo: {dir, size: {width: 1280, height: 720}}});
const id = which === 'journey' ? '0000000000000000000000000000a001' : '0000000000000000000000000000b001';
await context.addCookies([{name: 'brookroad', value: cookie(id), domain: '127.0.0.1', path: '/', httpOnly: true, sameSite: 'Strict'}]);
const page = await context.newPage();
await page.goto('http://127.0.0.1:4207/');
await page.waitForFunction(() => window.ready && window.lab?.live?.state?.packet, null, {timeout: 120000});
await sleep(2500);
const op = (o, key) => page.evaluate(([o, key]) => window.lab.live.send(o, key, 0, 0), [o, key]);
const idle = () => page.waitForFunction(() => {const p = window.lab.live.state.packet; return !p.moving && !(p.wait > 0)}, null, {timeout: 120000, polling: 200});
if (which === 'journey') {
 const atTown = await page.evaluate(() => window.lab.live.state.packet.z > 120);
 if (atTown) throw new Error('walker is in Brookhollow; run the benchmark or walk back first');
 const legs = [[2, -4], [4, 6.4], [4, 25.6], ...plan.road.filter((_, i) => i % 9 === 4).map(p => [p[0], p[1]]), T(-86, 9.5), T(-50, 5), T(-6, 4), T(0, 10)];
 for (const [x, z] of legs) await walk(page, x, z);
 await sleep(3000);
} else {
 // Other players wander the street so the shelter reads as busy and shared.
 const bots = [];
 for (let i = 0; i < 24; i++) {const b = '00000000000000000000000000' + (0xc100 + i).toString(16).padStart(6, '0'); bots.push({ws: new WebSocket('ws://127.0.0.1:4207/live', {headers: {Cookie: 'brookroad=' + cookie(b), Origin: 'http://127.0.0.1:4207'}}), n: 0})}
 const wander = setInterval(() => {for (const b of bots) if (b.ws.readyState === 1 && Math.random() < .3) {const [x, z] = T(-30 + Math.random() * 60, -2 + Math.random() * 16); b.ws.send(JSON.stringify({n: ++b.n, op: 'move', key: '', x, z}))}}, 1000);
 for (const step of ['@fk_shelter', 'FK_start', 'FK_flood_lines', 'FK_lift1', 'FK_deposit1', 'FK_lift2', 'FK_deposit2', 'FK_light_fire', '@fk_cover']) {
  if (step.startsWith('@')) await op('visit', step.slice(1)); else await op('act', step);
  await sleep(700); await idle(); await sleep(1600);
 }
 await sleep(2500);
 clearInterval(wander); for (const b of bots) b.ws.close();
}
const video = page.video();
await context.close(); await browser.close();
renameSync(await video.path(), `${dir}/${which}.webm`);
console.log('recorded', which);
