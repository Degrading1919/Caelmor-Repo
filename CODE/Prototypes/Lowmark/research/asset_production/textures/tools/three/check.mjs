// EXPERIMENT: node research/asset_production/textures/tools/three/check.mjs <output folder> ["id,id,id" [folder with glb/, relative to asset_production]]   (from the Lowmark folder)
// With a list of items it shows those side by side: close, close in storm light, and at play distance on grass and road. Without one it repeats the first review set.
import {createServer} from 'node:http';
import {readFile, mkdir} from 'node:fs/promises';
import {extname, normalize} from 'node:path';
import {launch} from '../../../../../tools/harness.mjs';
const OUT = process.argv[2] || '.work/tex/three', ROWS = process.argv[3], DIR = process.argv[4] || 'textures', TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary'};
const srv = createServer(async (q, a) => {try {const p = '..' + normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/\\/g, '/'); const b = await readFile(p); a.writeHead(200, {'content-type': TYPES[extname(p)] || 'application/octet-stream'}); a.end(b)} catch {a.writeHead(404); a.end()}});
await new Promise(r => srv.listen(0, '127.0.0.1', r)); await mkdir(OUT, {recursive: true});
const b = await launch(), p = await (await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1})).newPage(); p.on('pageerror', e => console.log('ERR', String(e))); p.on('requestfailed', q => console.log('FAIL', q.url(), q.failure()?.errorText)); p.on('console', m => m.type() === 'error' && console.log('console', m.text().slice(0, 300)));
await p.goto(`http://127.0.0.1:${srv.address().port}/Lowmark/research/asset_production/textures/tools/three/check.html`); await p.waitForFunction(() => window.ready, null, {timeout: 30000});
if (ROWS) {
 const L = ROWS.split(','), n = L.length, gap = Math.min(.62, 6 / n), row = (z, y) => L.map((id, i) => ({id, dir: DIR, x: (i - (n - 1) / 2) * gap, y, z, rest: true, turn: .45, roll: /crossbow/.test(id) ? -Math.PI / 2 : 0}));      // crossbows stand on their butt
 const go = async (name, list, cam, climate = 'landing', ground = 0x747a37) => {await p.evaluate(async ([l, c, k, g]) => {C.climate(k); C.floor(g); await C.show(l); await C.shot(...c)}, [list, cam, climate, ground]); await p.screenshot({path: `${OUT}/${name}.png`})};
 const w = n * gap, d = Math.max(2.6, w * 9 / 16 / (2 * Math.tan(17 * Math.PI / 180)) * 1.06), tall = /spear|polearm|staff|bow/.test(ROWS), near = tall ? [0, 1.15, Math.max(d, 4), 0, .95, 0, 34] : [0, .95, d, 0, .56, 0, 34], P = 32 * Math.PI / 180, play = [0, .6 + 7.5 * Math.sin(P), 7.5 * Math.cos(P), 0, .6, 0];
 if (/^wear:/.test(ROWS)) {      // wear:iron shows a whole set on both bodies' rest pose, painted and as delivered, front and back
  const f = ROWS.slice(5), body = (sx, dir, x, turn) => ['torso', 'legs', 'hands', 'feet', 'head'].map(p => {const h = p === 'head' ? (sx === 'male' ? [1.612, .004] : [1.568, .027]) : [0, 0]; return {id: `${f}_${p}_${sx}`, dir, x: x + h[1] * Math.sin(turn), y: h[0] + .02, z: h[1] * Math.cos(turn), turn}});
  const all = [['male', 'models', 0], ['male', DIR, 0], ['male', DIR, .7], ['male', DIR, Math.PI], ['female', 'models', 0], ['female', DIR, 0], ['female', DIR, .7], ['female', DIR, Math.PI]].flatMap(([s, d, t], i) => body(s, d, (i - 3.5) * .98, t));
  const W = [0, 1.3, 7.4, 0, .95, 0, 34]; await go('wear_close', all, W); await go('wear_storm', all, W, 'floodcloud'); await go('wear_play', all, play); await go('wear_play_road', all, play, 'landing', 0x9a8166); await b.close(); srv.close(); process.exit(0);
 }
 await go('row_close', row(0, .02), near); await go('row_storm', row(0, .02), near, 'floodcloud'); await go('row_play', row(0, .02), play); await go('row_play_road', row(0, .02), play, 'landing', 0x9a8166); await go('row_play_storm', row(0, .02), play, 'floodcloud');
 await b.close(); srv.close(); process.exit(0);
}
const IDS = ['iron_shield', 'iron_sword', 'steel_greatsword', 'skirl_warhammer', 'timber_bow', 'iron_head_male'];
const row = (dir, z, y) => IDS.map((id, i) => ({id, dir, x: (i - 2.5) * .62, y, z, rest: true, turn: .45}));
const snap = async (n, list, cam, climate = 'landing') => {await p.evaluate(async ([l, c, k]) => {C.climate(k); await C.show(l); await C.shot(...c)}, [list, cam, climate]); await p.screenshot({path: `${OUT}/${n}.png`})};
const P = 32 * Math.PI / 180, play = [0, .6 + 7.5 * Math.sin(P), 7.5 * Math.cos(P), 0, .6, 0];
const both = [...row('models', -1.3, .02), ...row('textures', .5, .02)];
await snap('play_landing', both, play); await snap('play_flood', both, play, 'floodcloud'); await snap('play_plateau', both, play, 'plateau');
const near = [0, 1.15, 4.4, 0, .66, 0, 34]; await snap('close_model', row('models', 0, .02), near); await snap('close_painted', row('textures', 0, .02), near); await snap('close_flood', row('textures', 0, .02), near, 'floodcloud');
const Z = (m, w, g, a) => [m, w, g, a, m], S = Z('iron', 'timber', 'brownleather', 'iron'), sets = [null, Z('steel', null, 'navyleather', null), Z('skirl', 'stormwood', 'wool', null)];
await snap('recolour', ['iron_sword', 'iron_shield', 'iron_head_male'].flatMap((id, i) => sets.map((to, k) => ({id, dir: 'textures', x: (i - 1) * 1.55 + (k - 1) * .5, y: .02, rest: true, turn: .4, tint: to && {from: S, to}}))), [0, 1.0, 4.9, 0, .5, 0, 34]);
console.log(JSON.stringify(await p.evaluate(() => C.info()))); await b.close(); srv.close();
