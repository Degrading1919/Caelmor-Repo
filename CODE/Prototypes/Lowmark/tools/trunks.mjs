// Lists every verge tree trunk the client draws ([x, z, radius] in metres,
// world frame) by running core/verge.js in trunks-only mode for every terrain
// tile within 320 m of a road or river. Same draws as the client, so the same
// trees. Usage: TRIAL_RUN=test LOWMARK_PORT=4322 ID=<guid> node tools/trunks.mjs [out.json]  (default layout/verge_trunks.json; then py layout/build.py)
import {launch, open} from './harness.mjs';
import {writeFileSync} from 'node:fs';
const outFile = process.argv[2] || 'layout/verge_trunks.json';
const browser = await launch();
const {page, errors} = await open(browser, {id: process.env.ID, width: 640, height: 400, live: true});
const res = await page.evaluate(async () => {
 const {verge} = await import('/core/verge.js'), {TILE, X0, Z0} = await import('/core/terrain.js');
 const L = window.lab, w = L.world, pts = [];
 for (const rd of w.roads) for (let s = 0; s < rd.line.length; s += 20) pts.push(rd.line.at(s));
 for (const rv of w.rivers) for (const p of rv.points || rv.line?.points || []) pts.push({x: p[0] ?? p.x, z: p[1] ?? p.z});
 const tiles = new Set();
 for (const p of pts) for (let dx = -320; dx <= 320; dx += TILE) for (let dz = -320; dz <= 320; dz += TILE) {const i = Math.floor((p.x + dx - X0) / TILE), j = Math.floor((p.z + dz - Z0) / TILE); tiles.add(i + ',' + j)}
 const trunks = [], t0 = performance.now();
 for (const k of tiles) {
  const [i, j] = k.split(',').map(Number);
  const g = verge({i, j, x0: X0 + i * TILE, z0: Z0 + j * TILE, size: TILE, world: w, time: {value: 0}, clip: {value: 0}, trunksOnly: true});
  let r; do r = g.next(); while (!r.done);
  for (const [x, z, rad] of r.value || []) trunks.push([Math.round(x * 100) / 100, Math.round(z * 100) / 100, Math.round(rad * 100) / 100]);
 }
 return {tile: TILE, tiles: tiles.size, ms: Math.round(performance.now() - t0), trunks};
});
writeFileSync(outFile, JSON.stringify({source: 'core/verge.js trunksOnly', frame: 'world metres', tile: res.tile, tiles: res.tiles, count: res.trunks.length, trunks: res.trunks}));
console.log(outFile, res.tiles, 'tiles', res.trunks.length, 'trunks', res.ms, 'ms', errors);
await browser.close();
