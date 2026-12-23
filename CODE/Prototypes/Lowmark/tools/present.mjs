// Presentation-pipeline evidence with the gameplay camera and real intents:
// walk (destination ring, gait), sprint (indicator, gait), hover a person
// (ring, cursor, tag), a channelled action (progress ring, work pose), combat
// with the nearest enemy (reach ring, windup telegraph, numbers, strike,
// recoil), the Escape controls panel, and the HUD at 720p and 1440p. Also
// checks that sound starts only after a gesture.
// Usage: TRIAL_RUN=test LOWMARK_PORT=4303 ID=<guid> node tools/present.mjs <outDir> [--fight]
import {launch, open, settle, sleep} from './harness.mjs';
import {mkdirSync, writeFileSync} from 'node:fs';
const argv = process.argv.slice(2), out = argv[0] || '.work/present', fight = argv.includes('--fight');
mkdirSync(out, {recursive: true});
const log = {};
const browser = await launch();
const {page, errors} = await open(browser, {id: process.env.ID, width: 1600, height: 900});
await settle(page, 2000);
const shot = async name => {await page.screenshot({path: `${out}/${name}.jpg`, quality: 85}); console.log(' ', name)};
const state = () => page.evaluate(() => {const L = window.lab, s = L.live.state; return {me: s.me, menu: s.j?.menu, near: s.near, hp: s.j?.hp, activity: s.j?.activity}});
log.soundBeforeGesture = await page.evaluate(() => window.lab.audio.started);
await shot('01-idle');
// Walk six metres ahead of the camera.
const ahead = await page.evaluate(() => {const L = window.lab, p = L.player.position, y = L.yaw; return [p.x - Math.sin(y) * 7, p.z - Math.cos(y) * 7]});
const target = await page.evaluate(([x, z]) => {const L = window.lab, v = new L.player.position.constructor(x, L.world.seat(x, z), z).project(L.cam); return [(v.x + 1) * innerWidth / 2, (1 - v.y) * innerHeight / 2]}, ahead);
await page.mouse.click(target[0], target[1]);
log.soundAfterGesture = await page.evaluate(() => window.lab.audio.started);
await sleep(700); await shot('02-walk');
await page.waitForFunction(() => !window.lab.live.state.me.moving, null, {timeout: 30000}).catch(() => {});
await sleep(400); await shot('03-arrived');
// Sprint back.
await page.keyboard.down('Shift');
const back = await page.evaluate(() => {const L = window.lab, p = L.player.position, y = L.yaw; return [p.x + Math.sin(y) * 2 - Math.cos(y) * 9, p.z + Math.cos(y) * 2 + Math.sin(y) * 9]});
await page.evaluate(([x, z]) => window.lab.go(x, z), back);
await sleep(900); log.sprintSpeed = await page.evaluate(() => window.lab.player.userData.motion?.v); await shot('04-sprint');
await page.waitForFunction(() => !window.lab.live.state.me.moving, null, {timeout: 30000}).catch(() => {});
await page.keyboard.up('Shift');
// Hover the nearest offered person or prop.
const pick = await page.evaluate(() => {
 const L = window.lab, p = L.player.position;
 const list = L.live.pickables().filter(h => !h.enemy).map(h => {const v = new p.constructor(h.x, L.world.seat(h.x, h.z) + h.height * .55, h.z).project(L.cam); return {h, x: (v.x + 1) * innerWidth / 2, y: (1 - v.y) * innerHeight / 2, z: v.z}})
  .filter(q => q.z < 1 && q.x > 380 && q.x < innerWidth - 60 && q.y > 140 && q.y < innerHeight - 120);
 list.sort((a, b) => Math.hypot(a.h.x - p.x, a.h.z - p.z) - Math.hypot(b.h.x - p.x, b.h.z - p.z));
 const q = list[0]; return q ? {name: q.h.a.name, x: q.x, y: q.y} : null;
});
if (pick) {await page.mouse.move(pick.x, pick.y); await sleep(400); log.hover = {name: pick.name, hovered: await page.evaluate(() => window.lab.fx.hovered?.a.name), cursor: await page.evaluate(() => window.lab.r.domElement.style.cursor)}; await shot('05-hover')}
await page.mouse.move(5, 450);
// A channelled action from the journal, if one is offered here.
let s = await state();
const act = s.menu?.find(m => m.op === 'act' && !/\?$/.test(m.label)) || s.menu?.find(m => m.op === 'act');
if (act) {
 await page.evaluate(a => window.lab.live.send(a.op, a.key), act);
 await page.waitForFunction(() => window.lab.live.state.me.wait > 0, null, {timeout: 25000}).catch(() => {});
 await sleep(600); log.channel = {action: act.label, ring: await page.evaluate(() => window.lab.live.channel)}; await shot('06-channel');
 await page.waitForFunction(() => !window.lab.live.state.me.wait, null, {timeout: 40000}).catch(() => {});
}
// Combat with the nearest enemy.
if (fight) {
 s = await state();
 const foe = s.near?.filter(a => a.kind === 'enemy').sort((a, b) => Math.hypot(a.x - s.me.x, a.z - s.me.z) - Math.hypot(b.x - s.me.x, b.z - s.me.z))[0];
 if (foe) {
  await page.evaluate(id => window.lab.live.send('attack', id), foe.id);
  const t0 = Date.now(); let wound = false, hit = false;
  log.fight = {enemy: foe.name, frames: []};
  while (Date.now() - t0 < 40000) {
   const f = await page.evaluate(id => {const L = window.lab, a = L.live.state.near.find(n => n.id === id); return {a, threat: L.live.threat && {wind: L.live.threat.wind, frac: L.live.threat.frac, close: L.live.threat.close}, hp: L.live.journal.hp, numbers: [...document.querySelectorAll('.fxn')].filter(e => +e.style.opacity > .1).map(e => e.textContent)}}, foe.id);
   log.fight.frames.push(f);
   if (f.threat?.wind && !wound) {wound = true; await shot('07-windup')}
   if (f.numbers.length && !hit) {hit = true; await shot('08-hit')}
   if (!f.a) {await sleep(300); await shot('09-defeat'); break}
   if (wound && hit && log.fight.frames.length > 30) break;
   await sleep(120);
  }
  await page.evaluate(() => window.lab.live.send('cancel'));
 }
}
await page.keyboard.press('Escape'); await sleep(300); await shot('10-help');
log.help = await page.evaluate(() => !document.getElementById('help-panel').hidden && document.getElementById('help-panel').innerText);
await page.keyboard.press('Escape');
for (const [w, h] of [[1280, 720], [2560, 1440]]) {await page.setViewportSize({width: w, height: h}); await sleep(800); await shot(`11-hud-${w}x${h}`)}
log.errors = errors.slice(0, 10);
writeFileSync(`${out}/present.json`, JSON.stringify(log, null, 1));
console.log(JSON.stringify({...log, fight: log.fight && {enemy: log.fight.enemy, frames: log.fight.frames.length, wound: log.fight.frames.some(f => f.threat?.wind), numbers: [...new Set(log.fight.frames.flatMap(f => f.numbers))]}, help: !!log.help}, null, 1));
await browser.close();
