// Review captures for the Gauntlet Loop. Usage: node look.mjs <outDir> [id] [views...]
// Views are named shots; each is a fixed camera plate or the live gameplay camera.
import {launch, open, renderer, sleep} from './harness.mjs';
import {mkdirSync} from 'node:fs';
const [out = '.work/look', id = '0000000000000000000000000000b001', ...pick] = process.argv.slice(2);
mkdirSync(out, {recursive: true});
const K = Math.SQRT1_2, T = (u, v) => [183.141 + (u - v) * K, 294.863 + (u + v) * K];
// plate: focus x,y,z, distance, yaw, pitch deg, fov
const views = {
 street: [...(([x, z]) => [x, 2.2, z])(T(-18, 4)), 17, 3.93, 19, 50],
 shelter: [...(([x, z]) => [x, 2.6, z])(T(0, -4)), 16, -.45, 17, 52],
 slip: [...(([x, z]) => [x, 1, z])(T(0, 20)), 16, 1.0, 28, 52],
 lanes: [...(([x, z]) => [x, .6, z])(T(-10, 38)), 18, 1.55, 30, 50],
 quay: [...(([x, z]) => [x, .8, z])(T(0, 66)), 22, 3.5, 22, 50],
 margin: [...(([x, z]) => [x, .5, z])(T(36, 63)), 16, 2.4, 25, 52],
 arrival: [...(([x, z]) => [x, 2, z])(T(-96, 12)), 18, -1.1, 18, 52],
 aerial: [...(([x, z]) => [x, 1, z])(T(-5, 20)), 95, 1.9, 42, 45],
 road1: [-12, 2, 55, 14, 2.6, 20, 52],
 road2: [24, 1.5, 170, 9, -.6, 30, 55],
 road3: [80, 1.5, 222, 9, -.9, 30, 55],
 ferry: [4, 1, 18, 22, -2.2, 24, 50],
 landing: [2, 2, -6, 31, -.24, 20, 41],
};
const browser = await launch({gpu: process.env.GPU || 'high-performance'});
const {page, errors} = await open(browser, {id, width: 1600, height: 900});
console.log(JSON.stringify(await renderer(page)));
await sleep(4000);
for (const [name, plate] of Object.entries(views)) {
 if (pick.length && !pick.includes(name)) continue;
 // Fixed shots: move the stream focus too so the location is resident.
 await page.evaluate(p => {window.lab.road.focus = {x: p[0], z: p[2]}; window.lab.shot(p)}, plate);
 await page.waitForFunction(() => window.lab.road.res.queue.length === 0, null, {timeout: 60000, polling: 200}).catch(() => {});
 await sleep(1800);
 await page.waitForFunction(() => window.lab.road.res.queue.length === 0, null, {timeout: 60000, polling: 200}).catch(() => {});
 await sleep(700);
 await page.screenshot({path: `${out}/${name}.jpg`, quality: 88});
 const s = await page.evaluate(() => ({calls: window.lab.r.info.render.calls, tris: window.lab.r.info.render.triangles, ...window.lab.road.stats}));
 console.log(name, JSON.stringify(s));
}
console.log('errors', errors.slice(0, 8));
await browser.close();
