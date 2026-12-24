// Record real gameplay (Playwright video of the live page; no generated frames).
//   journey: one player walks Landing → ferry → road → Brookhollow → road →
//            Greyharrow with real intents (bench host, identity ...b003)
//   bankwalk: The Bank Walk at Greyharrow with a second real player on a socket
//            doing the same steps, so the jam fight is shared (test host,
//            identities ...b002 filmed and ...b004 on the socket)
// Usage: TRIAL_RUN=bench node tools/film.mjs journey | TRIAL_RUN=test node tools/film.mjs bankwalk
import {launch, cookie, walk, cross, sleep, URL, PORT} from './harness.mjs';
import {mkdirSync, renameSync, readFileSync} from 'node:fs';
const which = process.argv[2] || 'journey', dir = '.work/film';
mkdirSync(dir, {recursive: true});
const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
const F = Object.fromEntries(W.locations.map(l => [l.id, l.frame]));
const at = (id, u, v) => {const f = F[id], a = f.angle; return [f.origin[0] + u * Math.cos(a) - v * Math.sin(a), f.origin[1] + u * Math.sin(a) + v * Math.cos(a)]};
const line = id => W.routes.find(r => r.id === id).line, every = (l, s) => l.filter((_, i) => i % s === s - 1);
const gate = (id, g) => W.locations.find(l => l.id === id).gates[g];
const browser = await launch();
const context = await browser.newContext({viewport: {width: 1280, height: 720}, recordVideo: {dir, size: {width: 1280, height: 720}}});
const id = which === 'journey' ? '0000000000000000000000000000b003' : '0000000000000000000000000000b002';
await context.addCookies([{name: 'lowmark', value: cookie(id), domain: '127.0.0.1', path: '/', httpOnly: true, sameSite: 'Strict'}]);
const page = await context.newPage();
const errors = []; page.on('pageerror', e => errors.push(String(e)));
await page.goto(URL + '?auto');
await page.waitForFunction(() => window.ready && window.lab?.live?.state?.me?.ready, null, {timeout: 180000});
await sleep(3000);
const idle = () => page.waitForFunction(() => {const p = window.lab.live.state.me; return !p.moving && !(p.wait > 0)}, null, {timeout: 180000, polling: 200});
if (which === 'journey') {
 // The ferry lane is shut to walking (WS4): the crossing is played with the cross op.
 for (const [x, z] of [[2, -4], [4, 6.4]]) await walk(page, x, z, 300000);
 await cross(page);
 const legs = [...every(line('brookhollow_to_landing').slice().reverse(), 10),
  gate('brookhollow', 'west'), at('brookhollow', -40, 4), at('brookhollow', 0, 3), gate('brookhollow', 'east'),
  ...every(line('brookhollow_to_greyharrow'), 20), gate('greyharrow', 'road'), at('greyharrow', -40, 35), at('greyharrow', 0, 22)];
 for (const [x, z] of legs) await walk(page, x, z, 300000);
 await sleep(4000);
} else {
 const STEPS = '@bw_tamsin BW_start BW_measure1 BW_measure2 BW_measure3 BW_wrack @bw_jam !BW_skitter1 !BW_skitter2 !BW_skitter3 !BW_skitter4 !BW_skitter5 BW_cut_jam BW_cord BW_repair BW_leaner_read BW_holder_read BW_old_read BW_leaner_notch BW_leaner_back BW_build BW_give_wood BW_stage1 BW_stage2 BW_finish'.split(' ');
 const peerId = '0000000000000000000000000000b004';
 const ws = new WebSocket(`ws://127.0.0.1:${PORT}/live`, {headers: {Cookie: 'lowmark=' + cookie(peerId), Origin: `http://127.0.0.1:${PORT}`}});
 let n = 0; ws.onerror = () => {};
 await new Promise(r => ws.onopen = r); await sleep(1500);
 const op = key => {const o = key[0] === '!' ? 'attack' : key[0] === '@' ? 'visit' : 'act', k = key.replace(/^[!@]/, ''); return [o, k]};
 for (const step of STEPS) {
  const [o, k] = op(step);
  // The peer acts a moment before the filmed player, so both stand at the jam for the fight.
  ws.send(JSON.stringify({n: ++n, op: o, key: k, x: 0, z: 0}));
  await sleep(300);
  if (o === 'attack') {
   // Repeat the attack while the shared enemy is still up (either player may land the kill).
   for (let i = 0; i < 40; i++) {
    await page.evaluate(([o, k]) => window.lab.live.send(o, k, 0, 0), [o, k]);
    await sleep(900);
    const up = await page.evaluate(k => window.lab.live.state.near?.some(a => a.id === k), k);
    if (!up) break;
    ws.send(JSON.stringify({n: ++n, op: o, key: k, x: 0, z: 0}));
   }
  } else {
   await page.evaluate(([o, k]) => window.lab.live.send(o, k, 0, 0), [o, k]);
   await sleep(600); await idle().catch(() => {}); await sleep(1200);
  }
 }
 await sleep(3000);
 ws.close();
 console.log('journal', await page.evaluate(() => JSON.stringify({title: window.lab.live.journal?.title, done: window.lab.live.journal?.done})));
}
const video = page.video();
await context.close(); await browser.close();
renameSync(await video.path(), `${dir}/${which}.webm`);
console.log('recorded', which, 'errors', errors.slice(0, 5));
