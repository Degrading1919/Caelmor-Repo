// EXPERIMENT: node research/asset_production/textures/samples/view.mjs <output folder> <job.json>   (from the Lowmark folder)
// job: [{name, climate, list: [...], cam: [...], w, h}]
import {createServer} from 'node:http';
import {readFile, mkdir} from 'node:fs/promises';
import {extname, normalize} from 'node:path';
import {launch} from '../../../../tools/harness.mjs';
const [, , OUT, JOB] = process.argv, TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.glb': 'model/gltf-binary'};
const srv = createServer(async (q, a) => {try {const p = '..' + normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/\\/g, '/'); const b = await readFile(p); a.writeHead(200, {'content-type': TYPES[extname(p)] || 'application/octet-stream'}); a.end(b)} catch {a.writeHead(404); a.end()}});
await new Promise(r => srv.listen(0, '127.0.0.1', r)); await mkdir(OUT, {recursive: true}); const jobs = JSON.parse(await readFile(JOB));
const b = await launch(), p = await (await b.newContext({viewport: {width: 1920, height: 1080}, deviceScaleFactor: 1})).newPage(); p.on('pageerror', e => console.log('ERR', String(e))); p.on('console', m => m.type() === 'error' && console.log('console', m.text().slice(0, 300)));
await p.goto(`http://127.0.0.1:${srv.address().port}/Lowmark/research/asset_production/textures/samples/view.html`); await p.waitForFunction(() => window.ready, null, {timeout: 30000});
for (const j of jobs) {const t = await p.evaluate(async j => {C.climate(j.climate); await C.show(j.list); await C.shot(...j.cam); return j.cost ? [C.cost(60), C.envSize()] : 0}, j); if (t) console.log(j.name, JSON.stringify(t)); await p.screenshot({path: `${OUT}/${j.name}.png`})}
await b.close(); srv.close();
