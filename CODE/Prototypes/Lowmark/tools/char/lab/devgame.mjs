// Development build: the real game (its host, land, light, camera and interface) with the new characters, the benchmark armor and the corrected
// casting clip laid over it. Nothing the live game ships is edited; the changes are made to the served text.
//   node tools/char/lab/devgame.mjs [--port 4232] [--rev <commit>] [--from benchmarks] [--sets iron,copper]    then open the address it prints
//   Keys: F6 armor set, F7 weapon, F8 body, F9 cast.   Needs the bodies in .work/char/lab2 (not in git).
import {createServer, request} from 'node:http';
import {connect} from 'node:net';
import {readFile, writeFile, mkdir} from 'node:fs/promises';
import {readFileSync, writeFileSync} from 'node:fs';
import {execFileSync, spawn} from 'node:child_process';
import {extname, normalize} from 'node:path';
import {pathToFileURL} from 'node:url';
import {patch} from './body_patch.mjs';
const swap = (s, a, b) => {if (s.split(a).length !== 2) throw new Error('source changed: ' + a.slice(0, 70)); return s.replace(a, () => b)};
const COPIES = '.work/char/suite/clip_copies.json', PAINT = 'research/asset_production/textures/armor/out/', PLAIN = 'research/asset_production/benchmarks/glb/';
// kit/body.js: the new bodies, the corrected cast in place of the original, and a cast in the driver (standing only, eased in and out).
export function body(s) {
 s = patch(s);
 s = swap(s, "{a: 'female', b: 'male'};", "{a: '../../.work/char/lab2/reff5k2', b: '../../.work/char/lab2/ref5k'};");
 s = swap(s, ' entry.gltf = g; entry.meta = meta; entry.clips = clips;', '\x20'.repeat(0) + '  await castFix(name, clips);\n  entry.gltf = g; entry.meta = meta; entry.clips = clips;');
 s = swap(s, 'let manifest = null;', `const castFix = async (name, clips) => {
 const every = (await (await fetch('/${COPIES}')).json())[name.split('/').pop()], all = every ?? {}, c = all.cast_clear;
 // The mended greatsword swing and the greatsword hold that clears the breastplate (lab_suite.mjs mend, grip).
 for (const [n, g] of Object.entries(all)) if (g.bones && g.from === n && clips[n]) clips[n] = new T.AnimationClip(n, clips[n].duration, clips[n].tracks.map(k => {const v = g.bones[k.name.replace(/\\.quaternion$/, '')]; return v && k.name.endsWith('.quaternion') ? new T.QuaternionKeyframeTrack(k.name, g.times, v) : k}));
 if (!c || !clips.cast) throw new Error('the corrected cast is missing for ' + name + ': rebuild it with lab_suite.mjs armfix');
 clips.cast_old = clips.cast.clone(); clips.cast_old.name = 'cast_old'; clips.cast = new T.AnimationClip('cast', clips.cast.duration, clips.cast.tracks.map(k => k.name === c.bone + '.quaternion' ? new T.QuaternionKeyframeTrack(k.name, c.times, c.values) : k));
};
let manifest = null;`);
 s = swap(s, ' // Strike: the attack clip', ` // Cast: the whole clip once at its own speed; walking off ends it.
   const ce = t - (m.cast ?? -99), cd = dur('cast'); if (g > .5) m.cast = -99;
   const cw = A.cast && ce >= 0 && ce < cd ? ease(ce / .4) * (1 - ease((ce - cd + .45) / .45)) * (1 - g) : 0;
   set('cast', cw, cw ? ce : 0);
   if (cw) {set('guard', still * guarded * (1 - cw)); set('idle', still * (1 - guarded) * (1 - cw))}
   // Strike: the attack clip`);
 return s;
}
// lab.html's functions as a module inside the game: the game's renderer, a scene of its own that is never drawn.
function core(html) {
 let s = html.match(/<script type=module>([\s\S]*)<\/script>/)[1];
 s = swap(s, 'new URLSearchParams(location.search)', "new URLSearchParams('d=lab2&n=ref5k,reff5k2')");
 const a = s.indexOf('const r = new T.WebGLRenderer'), b = s.indexOf('document.body.append(r.domElement);'); if (a < 0 || b < a) throw new Error('lab.html changed'); s = s.slice(0, a) + 'const r = window.lab.r;' + s.slice(b + 35);
 return swap(swap(s, 'const cam = new T.PerspectiveCamera(28, innerWidth / innerHeight, .1, 200);', 'const cam = new T.PerspectiveCamera(28, 1, .1, 200);'), 'window.ready = true;', '');
}
const TYPES = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.json': 'application/json', '.glb': 'model/gltf-binary', '.png': 'image/png', '.jpg': 'image/jpeg'};
export async function start({port = 4232, rev = '', from = 'painted', sets = '', right = '', left = '', heldRev = ''} = {}) {
 if (!JSON.parse(readFileSync(COPIES, 'utf8')).ref5k?.cast_clear) throw new Error('no corrected cast in ' + COPIES);
 const SRC = from === 'benchmarks' ? PLAIN : PAINT;
 // Painted pieces as committed at `rev`, so files saved meanwhile cannot get in.
 let paint = '/' + SRC; if (rev) {const d = `.work/char/suite/rev_${rev.replace(/\W/g, '')}_${from}/`, git = (...a) => execFileSync('git', a, {maxBuffer: 1 << 28}); await mkdir(d, {recursive: true}); for (const f of git('ls-tree', '--name-only', rev, SRC).toString().trim().split('\n').filter(f => f.endsWith('.glb'))) await writeFile(d + f.split('/').pop(), git('show', `${rev}:./${f}`)); paint = '/' + d}
 // `--right` / `--left`: one item for every set, a file under this folder without .glb, taken from `heldRev` (else from `rev`) when given.
 const held = f => {if (!f) return ''; const r = heldRev || rev; if (!r) return `glb:/${f}.glb`; const to = `.work/char/suite/rev_${r.replace(/\W/g, '')}_${f.split('/').pop()}.glb`; writeFileSync(to, execFileSync('git', ['show', `${r}:./${f}.glb`], {maxBuffer: 1 << 28})); return 'glb:/' + to}, arms = right || left ? [held(right), held(left)] : null;
 const up = port + 1, url = `http://127.0.0.1:${port}`, sdk = 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk';
 const host = spawn(sdk + '/dotnet.exe', [(process.env.LOWMARK_BIN || '.work/bin') + '/LowmarkHost.dll'], {env: {...process.env, DOTNET_ROOT: sdk, TRIAL_RUN: 'test', LOWMARK_PORT: String(up), LOWMARK_ORIGIN: url}, stdio: ['ignore', 'pipe', 'pipe']});
 let log = ''; host.stderr.on('data', d => {log += d}); await new Promise((ok, no) => {host.stdout.on('data', d => {log += d; if (/http:/.test(log)) ok()}); host.on('exit', c => no(new Error('the host stopped: ' + c + '\n' + log.slice(-900)))); setTimeout(() => no(new Error('no host after 60 s\n' + log.slice(-900))), 60000).unref()});
 // Its own cookie name: cookies are shared between ports, and the live game's identity must not be replaced.
 const inn = h => {const o = {...h, host: '127.0.0.1:' + up}, c = /(?:^|;\s*)caelmor_dev=([^;]+)/.exec(h.cookie || ''); o.cookie = c ? 'lowmark=' + c[1] : ''; return o};
 const srv = createServer(async (q, a) => {
  const p = '.' + normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/\\/g, '/'), send = (b, t) => {a.writeHead(200, {'content-type': t, 'cache-control': 'no-cache'}); a.end(b)};
  try {
   if (p === './kit/body.js') return send(body(readFileSync(p, 'utf8')), TYPES['.js']);
   if (p === './dev/core.js') return send(core(readFileSync('tools/char/lab/lab.html', 'utf8')), TYPES['.js']);
   if (p === './dev/set.json') return send(JSON.stringify({paint, rev: rev || 'working files', sets: sets ? sets.split(',') : null, arms}), TYPES['.json']);
   if (/^\.\/(tools\/char\/lab|research\/asset_production|\.work\/char\/(lab2|suite))\/[\w./ -]+$/.test(p) && TYPES[extname(p)]) return send(await readFile(p), TYPES[extname(p)]);
  } catch (e) {a.writeHead(e.code === 'ENOENT' ? 404 : 500); return a.end(String(e))}
  const u = request({host: '127.0.0.1', port: up, path: q.url, method: q.method, headers: inn(q.headers)}, x => {
   const h = {...x.headers}; if (h['set-cookie']) h['set-cookie'] = h['set-cookie'].map(c => c.replace(/^lowmark=/, 'caelmor_dev='));
   if (p !== './' && p !== '.') {a.writeHead(x.statusCode, h); return x.pipe(a)}
   let b = ''; x.setEncoding('utf8'); x.on('data', d => {b += d}); x.on('end', () => {delete h['content-length']; a.writeHead(x.statusCode, h); a.end(b.replace('<title>', '<title>DEV · ').replace('</body>', '<script type=module src="/tools/char/lab/devgame.js"></script></body>'))});
  }); u.on('error', () => {a.writeHead(502); a.end()}); q.pipe(u);
 });
 srv.on('upgrade', (q, sock, head) => {const c = connect(up, '127.0.0.1', () => {const h = inn(q.headers); c.write(`GET ${q.url} HTTP/1.1\r\n` + Object.entries(h).map(([k, v]) => `${k}: ${v}\r\n`).join('') + '\r\n'); c.write(head); c.pipe(sock); sock.pipe(c)}); c.on('error', () => sock.destroy()); sock.on('error', () => c.destroy())});
 await new Promise((ok, no) => {srv.on('error', no); srv.listen(port, '127.0.0.1', ok)});
 return {url: url + '/?body=glb', stop() {srv.close(); srv.closeAllConnections(); host.removeAllListeners('exit'); host.kill()}};
}
if (import.meta.url === pathToFileURL(process.argv[1]).href) {
 const arg = (k, d) => {const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d}, g = await start({port: +arg('--port', 4232), rev: arg('--rev', ''), from: arg('--from', 'painted'), sets: arg('--sets', ''), right: arg('--right', ''), left: arg('--left', ''), heldRev: arg('--held-rev', '')});
 console.log('Development build: ' + g.url + '\nKeys: F6 armor set, F7 weapon, F8 body, F9 cast. Ctrl+C stops it.'); process.on('SIGINT', () => {g.stop(); process.exit()});
}
