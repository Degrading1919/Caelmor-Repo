// First-light check: load the client against a host, report errors and a still,
// then visit every registered location with the gameplay camera (a camera
// "ghost" at the location's respawn point; the authoritative player stays put)
// and report errors, draw calls and residency for each.
// Usage: TRIAL_RUN=test LOWMARK_PORT=4303 ID=<guid> node tools/smoke.mjs [out.jpg] [--size 1920x1080] [--towns]
// QUERY='?body=glb' adds client switches (the GLB character bodies, FRAMEWORK.md Character pipeline).
import {launch, open, renderer, settle, sleep} from './harness.mjs';
import {readFileSync} from 'node:fs';
const argv = process.argv.slice(2), out = argv.find(a => !a.startsWith('--') && /\.(jpe?g|png)$/.test(a)) || '.work/smoke.jpg';
const opt = (k, d) => {const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d};
const [width, height] = opt('--size', '1600x900').split('x').map(Number), towns = argv.includes('--towns');
const browser = await launch();
const {page, errors} = await open(browser, {id: process.env.ID, width, height, live: process.env.LIVE !== '0', query: process.env.QUERY || ''}).catch(async e => {console.log('open failed', String(e)); return {page: null, errors: []}});
if (page) {
 console.log(JSON.stringify(await renderer(page)));
 await settle(page, 2500);
 await page.screenshot({path: out, quality: 85});
 console.log(JSON.stringify(await page.evaluate(() => ({stats: window.lab.stats, calls: window.lab.r.info.render.calls, tris: window.lab.r.info.render.triangles, me: window.lab.live.state.me, title: window.lab.live.journal?.title}))));
 if (towns) {
  const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
  for (const l of W.locations) {
   const [x, z] = l.spawn || Object.values(l.respawn || {})[0] || l.anchor;
   await page.evaluate(([x, z]) => {const L = window.lab; L.ghost = {x, y: L.world.seat(x, z), z}; L.focus = {x, z}}, [x, z]);
   await sleep(1500); await settle(page, 2500);
   const file = out.replace(/(\.\w+)$/, '-' + l.id + '$1');
   await page.screenshot({path: file, quality: 85});
   console.log(l.id, file, JSON.stringify(await page.evaluate(() => ({places: window.lab.stats.places, calls: window.lab.r.info.render.calls, tris: window.lab.r.info.render.triangles, textures: window.lab.r.info.memory.textures, geometries: window.lab.r.info.memory.geometries, programs: window.lab.r.info.programs.length}))));
  }
  await page.evaluate(() => {window.lab.ghost = null; window.lab.focus = null});
 }
}
console.log('errors', JSON.stringify(errors.slice(0, 12), null, 1));
await browser.close();
