// Review captures for the Gauntlet Loop. Usage: node tools/look.mjs <outDir> [views...]
// Views are fixed camera plates expressed in each location's own frame.
import {launch, open, renderer, settle} from './harness.mjs';
import {mkdirSync, readFileSync} from 'node:fs';
const [out = '.work/look', ...pick] = process.argv.slice(2);
mkdirSync(out, {recursive: true});
const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
const frames = Object.fromEntries(W.locations.map(l => [l.id, l.frame]));
const at = (id, u, v) => {const f = frames[id], a = f.angle; return [f.origin[0] + u * Math.cos(a) - v * Math.sin(a), f.origin[1] + u * Math.sin(a) + v * Math.cos(a)]};
const P = (id, u, v, y, d, yaw, pitch, fov = 50) => {const [x, z] = at(id, u, v); return [x, y, z, d, yaw - frames[id].angle, pitch, fov]};
// plate: focus x,y,z, distance, yaw (world), pitch deg, fov. Yaw in each frame keeps the reviewed compositions.
export const views = {
 landing: [2, 2, -6, 31, -.24, 20, 41],
 crossing: [1.35, 2, -7.2, 3.7 * 3, .26, 14, 40],
 ferry: [4, 1, 18, 22, -2.2, 24, 50],
 road1: [-12, 2, 55, 14, 2.6, 20, 52],
 road2: [24, 1.5, 170, 9, -.6, 30, 55],
 street: P('brookhollow', -18, 4, 2.2, 17, 3.93 + Math.PI / 4, 19),
 shelter: P('brookhollow', 0, -4, 2.6, 16, -.45 + Math.PI / 4, 17, 52),
 slip: P('brookhollow', 0, 20, 1, 16, 1.0 + Math.PI / 4, 28, 52),
 lanes: P('brookhollow', -10, 38, .6, 18, 1.55 + Math.PI / 4, 30),
 quay: P('brookhollow', 0, 66, .8, 22, 3.5 + Math.PI / 4, 22),
 bhaerial: P('brookhollow', -5, 20, 1, 95, 1.9 + Math.PI / 4, 42, 45),
 gate: P('greyharrow', -50, 60, 2, 20, 0, 18),
 square: P('greyharrow', 0, 22, 2, 22, .6, 24),
 bank: P('greyharrow', 20, 30, 1, 22, 1.2, 26),
 ghaerial: P('greyharrow', -5, 10, 1, 110, .8, 42, 45),
};
const browser = await launch({gpu: process.env.GPU || 'high-performance'});
const {page, errors} = await open(browser, {width: +(process.env.W || 1600), height: +(process.env.H || 900), query: '?review', live: process.env.LIVE !== '0'});
console.log(JSON.stringify(await renderer(page)));
await settle(page, 3000);
for (const [name, plate] of Object.entries(views)) {
 if (pick.length && !pick.includes(name)) continue;
 await page.evaluate(p => {window.lab.focus = {x: p[0], z: p[2]}; window.lab.shot(p)}, plate);
 await settle(page, 2200);
 await page.screenshot({path: `${out}/${name}.jpg`, quality: 88});
 const s = await page.evaluate(() => ({calls: window.lab.r.info.render.calls, tris: window.lab.r.info.render.triangles, ...window.lab.stats}));
 console.log(name, JSON.stringify(s));
}
console.log('errors', JSON.stringify(errors.slice(0, 8), null, 1));
await browser.close();
