// Export what the client renders around a view to GLB for the matched Unity
// comparison: resident location groups, terrain tiles, verge and the road and
// river spine (no characters). Usage: node tools/export.mjs <view> <out.glb>
import {launch, open, settle} from './harness.mjs';
import {writeFileSync} from 'node:fs';
import {readFileSync} from 'node:fs';
const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
const F = Object.fromEntries(W.locations.map(l => [l.id, l.frame]));
const P = (id, u, v, y, d, yaw, pitch, fov = 50) => {const f = F[id], a = f.angle; return [f.origin[0] + u * Math.cos(a) - v * Math.sin(a), y, f.origin[1] + u * Math.sin(a) + v * Math.cos(a), d, yaw - a, pitch, fov]};
// Matched views: one per location, the same plates as tools/look.mjs.
export const views = {landing: [2, 2, -6, 31, -.24, 20, 41], street: P('brookhollow', -18, 4, 2.2, 17, 3.93 + Math.PI / 4, 19), square: P('greyharrow', 0, 22, 2, 22, .6, 24)};
const [name = 'street', out = '.work/matched/scene.glb'] = process.argv.slice(2);
const browser = await launch();
const {page, errors} = await open(browser, {id: process.env.ID, query: '?review', live: true});
const plate = views[name];
await page.evaluate(p => {window.lab.focus = {x: p[0], z: p[2]}; window.lab.shot(p)}, plate);
await settle(page, 3000);
const b64 = await page.evaluate(async () => {
 const {GLTFExporter} = await import('three/addons/exporters/GLTFExporter.js');
 const T = await import('three');
 const lab = window.lab, keep = new T.Group();
 // Only what is visible now; actors and the player are not part of the scene.
 const root = lab.scene.getObjectByName('Lowmark world');
 const parts = root.children.filter(o => o.visible);
 const glb = await new GLTFExporter().parseAsync(parts, {binary: true, onlyVisible: true, maxTextureSize: 2048});
 let s = ''; const u = new Uint8Array(glb);
 for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768));
 return btoa(s);
});
writeFileSync(out, Buffer.from(b64, 'base64'));
console.log(name, 'GLB', (b64.length * .75 / 1048576).toFixed(1), 'MB', JSON.stringify(plate), 'errors', errors.slice(0, 4));
await browser.close();
