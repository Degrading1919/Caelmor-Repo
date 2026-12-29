// Weapons in hand on both lab bodies, at the game's own cameras. From the Lowmark folder:
//   node research/asset_production/weapons/tools/hand.mjs out.jpg "wear|right|left|clip|time|yaw|camera" ...
// camera: game (7.5 m, 32 degrees), near (3.3 m), look (inspection). Pictures are cut from a 1600 x 900 screen at full size.
// right/left: a file name in weapons/glb, `old:<id>` for the existing model, or a path. --body ref5k|reff5k2|both, --gray
import {createServer} from 'node:http'; import {readFile, writeFile} from 'node:fs/promises'; import {existsSync} from 'node:fs'; import {extname, normalize} from 'node:path';
import {launch} from '../../../../tools/harness.mjs'; import {patch} from '../../../../tools/char/lab/body_patch.mjs';
const A = process.argv.slice(2), opt = (k, d) => {const i = A.indexOf(k); if (i < 0) return d; const v = A[i + 1]; A.splice(i, 2); return v}, flag = k => {const i = A.indexOf(k); if (i < 0) return false; A.splice(i, 1); return true};
const body = opt('--body', 'both'), cols = +opt('--cols', 6), cell = +opt('--cell', 360), expo = +opt('--exposure', 1), gray = flag('--gray'), BOD = body === 'both' ? ['ref5k', 'reff5k2'] : [body], out = A.shift();
const TY = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg'};
const srv = createServer(async (q, a) => {const p = '.' + normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/\\/g, '/'); try {let b = await readFile(p); if (p === './kit/body.js') b = patch(b.toString()); a.writeHead(200, {'content-type': TY[extname(p)] || 'application/octet-stream'}); a.end(b)} catch {a.writeHead(404); a.end()}}); await new Promise(r => srv.listen(0, '127.0.0.1', r));
const R = '/research/asset_production/', item = s => !s ? '' : 'glb:' + (s.startsWith('old:') ? R + 'models/glb/' + s.slice(4) : s.includes('/') ? '/' + s : R + 'weapons/glb/' + s) + '.glb', worn = (w, n) => !w || w === 'none' ? [] : ['head', 'torso', 'legs', 'feet', 'hands'].map(k => `${R}benchmarks/glb/${w}_${k}_${n.includes('reff') ? 'female' : 'male'}.glb`).filter(u => existsSync('.' + u));
const b = await launch({}); try {
 const p = await (await b.newContext({viewport: {width: 1600, height: 900}})).newPage(); p.setDefaultTimeout(0); p.on('pageerror', e => console.log('ERR', String(e)));
 await p.goto(`http://127.0.0.1:${srv.address().port}/tools/char/lab/lab.html?d=lab2&n=${BOD}`); await p.waitForFunction(() => window.ready); await p.evaluate(async () => {window.S = await import('/tools/char/lab/lab_suite.js'); const c = await fetch('/.work/char/suite/clip_copies.json'); if (c.ok) Object.assign(S.COPIES, await c.json())});
 const jobs = BOD.flatMap(n => A.map(x => {const [w, r, l, clip, t, yaw, cam] = x.split('|'); return {n, urls: worn(w, n), w, r: item(r), l: item(l), clip, t: +t, yaw: +yaw, cam: cam || 'game', cap: `${w || 'tunic'} ${r || l} ${clip} ${t}s ${cam || 'game'}`}}));
 const url = await p.evaluate(async ([jobs, cols, gray, Z, expo]) => {
  const CAM = {game: [1.17, 7.5, 32, 58, 360], near: [1.17, 3.3, 32, 58, 640], look: [.92, 5.4, 9, 34, 640]}, cv = document.createElement('canvas'); cv.width = Z * cols; cv.height = Z * Math.ceil(jobs.length / cols); const g = cv.getContext('2d'); L.r.setPixelRatio(1); L.r.setSize(1600, 900); L.cam.aspect = 1600 / 900; L.r.toneMappingExposure = expo; let h, key;
  for (const [i, j] of [...jobs.entries()].sort((a, b) => (a[1].n + a[1].w).localeCompare(b[1].n + b[1].w) || a[0] - b[0])) {      // dress each outfit once
   if (key !== j.n + j.w) {if (h) {for (const o of h.worn ?? []) o.removeFromParent(); h.removeFromParent()} h = S.body(j.n); await S.dress(h, j.urls); key = j.n + j.w; if (gray) h.traverse(m => {if (m.isMesh) m.material = new L.T.MeshStandardMaterial({color: 0x8a8a8a, roughness: .8, skinning: true})})}
   await L.equip(h, j.r, j.l); if (gray) for (const o of h.items) o.traverse(m => {if (m.isMesh) m.material = new L.T.MeshStandardMaterial({color: 0xb8b8b8, roughness: .6, flatShading: false})});
   S.setPose(h, j.clip, j.t); const [y, d, pi, f, cut] = CAM[j.cam], a = j.yaw * Math.PI / 180, e = pi * Math.PI / 180; view([Math.sin(a) * Math.cos(e) * d, y + Math.sin(e) * d, Math.cos(a) * Math.cos(e) * d], [0, y, 0], f); L.r.render(L.s, L.cam);
   const c = i % cols * Z, r = Math.floor(i / cols) * Z; g.drawImage(L.r.domElement, 800 - cut / 2, Math.max(0, 450 - cut / 2 - (j.cam === 'near' ? 40 : 20)), cut, cut, c, r, Z, Z); g.fillStyle = '#fff'; g.font = '11px sans-serif'; g.fillText(j.cap, c + 5, r + 13);
  } return cv.toDataURL('image/jpeg', .9)}, [jobs, cols, gray, cell, expo]);
 await writeFile(out, Buffer.from(url.split(',')[1], 'base64')); console.log('saved', out, jobs.length);
} finally {await b.close(); srv.close()}
