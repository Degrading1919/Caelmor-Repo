// EXPERIMENT: the equipment test for the benchmark armour sets (from the Lowmark folder).
//   node tools/char/lab/lab_suite.mjs limits            fitting limits from every movement, no armour needed
//   ... near --wear steel --spots "STRESS crouch@0:shin_L:20,run@.4:shin_R"   close views: movement, moment, bone, and degrees round the body
//   near --mark-skin   bare skin in flat pink, and nothing but green behind the figure, so holes show
//   near --no-shadow   the sun casts no shadow, to tell a cast shadow from a layer that breaks through
//   any mode also takes --rev <commit>: use the benchmark and painted pieces from that commit instead of the working files
//   painted sets: --from painted (or painted:steel_head), and --finish reflect|flat; cost takes --paint steel --kinds bare,pieces,p_flat,p_reflect,merged,m_flat,m_reflect
//   ... arms --clips cast,cast_clear   how far the arms stay in front of the bare body
//   ... armfix --clip cast --side L --margin .06   a corrected copy of a clip (cast_clear), kept in .work and usable by near
//   ... smooth --clips cast,cast_clear --bone hand_L   hand speed and jumps at 60 frames a second
//   ... shimmer --from painted --rev C --sets painted:NAME   flicker at the game's camera, painted against plain color
//   ... mix --sets models:steel,models:boarhide,models:ridgewool   nine outfits in which every neighbouring pair of pieces meets once
//   ... hair --heads models:steel_head,...   every hairstyle and beard under each head piece
//   ... board --sets models:steel,benchmarks:steel --out steel [--concept research/.../sheet.png] [--notes "line|line"]   matched before-and-after views and counts
//   ... cost --wear steel [--gpu low-power] [--rounds 5]  crowd speed: shuffled order, background load recorded, disturbed runs flagged
//   ... test --wear steel [--from benchmarks] [--sheet]  every movement and stress pose, both bodies: numbers, and pictures of the worst moments
import {createServer} from 'node:http';
import {readFile, writeFile, mkdir} from 'node:fs/promises';
import {existsSync, readFileSync, statSync, writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {extname, normalize} from 'node:path';
import {launch} from '../../harness.mjs';
import {patch} from './body_patch.mjs';
const arg = (k, d) => {const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d}, mode = process.argv[2], OUT = '.work/char/suite/'; await mkdir(OUT, {recursive: true});
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.css': 'text/css', '.png': 'image/png', '.jpg': 'image/jpeg'};
const srv = createServer(async (q, a) => {const p = '.' + normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/\\/g, '/'); try {let b = await readFile(p.replace(/^\.\/whisperflow\//, '../Whisperflow/')); if (p === './kit/body.js') b = patch(b.toString()); a.writeHead(200, {'content-type': TYPES[extname(p)] || 'application/octet-stream'}); a.end(b)} catch {a.writeHead(404); a.end()}});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const BODIES = arg('--bodies', 'ref5k,reff5k2').split(',');
const page = async (b, w = 400, h = 400) => {
 const p = await (await b.newContext({viewport: {width: w, height: h}})).newPage(); p.setDefaultTimeout(0); p.on('pageerror', e => console.log('ERR', String(e))); p.on('console', m => m.type() === 'error' && !/404/.test(m.text()) && console.log('console', m.text().slice(0, 200)));
 for (let k = 0; ; k++) try {await p.goto(`http://127.0.0.1:${srv.address().port}/tools/char/lab/lab.html?d=lab2&n=${BODIES}`, {timeout: 30000}); await p.waitForFunction(() => window.ready, null, {timeout: 30000}); break} catch (e) {if (k === 2) throw e}
 await p.evaluate(async () => {window.S = await import('/tools/char/lab/lab_suite.js')}); if (existsSync(OUT + 'clip_copies.json')) await p.evaluate(c => {Object.assign(S.COPIES, c); for (const [k, x] of Object.entries(Object.values(c)[0] ?? {})) if (x.from !== k) S.MOVES.magic[k] = [k]}, JSON.parse(readFileSync(OUT + 'clip_copies.json', 'utf8'))); return p;
};
const keep = async out => {const f = OUT + 'clip_copies.json', old = existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : {}; for (const [n, c] of Object.entries(out)) old[n] = {...old[n], ...c}; await writeFile(f, JSON.stringify(old))};
const MARK = 'caelmor-cost-' + Date.now(), GPU = arg('--gpu', 'high-performance'), b = await launch({gpu: GPU, extra: mode === 'cost' ? ['--disable-gpu-vsync', '--disable-frame-rate-limit', '--' + MARK] : []});
try {
 if (mode === 'limits') {
  const p = await page(b), res = {};
  for (const n of BODIES) res[n] = await p.evaluate(n => {
   const h = S.body(n), clips = [...new Set(Object.values(S.MOVES).flatMap(g => Object.values(g).map(e => e[0])))], poses = Object.keys(S.STRESS).filter(k => k !== 'rest0').map(k => 'STRESS ' + k);
   const o = {bendClips: S.bends(h, clips), bendStress: S.bends(h, poses), clips: S.limits(h, clips), stress: S.limits(h, poses)}; h.removeFromParent(); return o}, n);
  await writeFile(OUT + 'limits.json', JSON.stringify(res, null, 1));
  for (const n of BODIES) {console.log('\n' + n, '\nclips ', JSON.stringify(res[n].bendClips), '\nstress', JSON.stringify(res[n].bendStress)); for (const z of Object.keys(res[n].clips).sort()) {const a = res[n].clips[z], s = res[n].stress[z]; console.log(z.padEnd(38), `n${a.n}`.padEnd(6), `out ${a.out50}/${a.out95}`.padEnd(14), `slide ${a.slide95}`.padEnd(11), a.by.padEnd(22), `| STRESS out ${s.out50}/${s.out95} slide ${s.slide95} ${s.by}`)}}
 }
 // `--wear steel` is the whole set; `--wear steel_head,serpent_torso,...` any mix. Models come from models/glb, or benchmarks/glb with --from benchmarks.
 const SLOTS = ['head', 'torso', 'legs', 'feet', 'hands'], DIRS = {models: '/research/asset_production/models/glb/', benchmarks: '/research/asset_production/benchmarks/glb/', painted: '/research/asset_production/textures/armor/out/'}, sexOf = n => n.includes('reff') ? 'female' : 'male';
 // Which build was measured: a short hash and save time per piece, and a warning when a piece is saved again during the run.
 // --rev <commit>: test the benchmark pieces as committed there, copied out of git, so files saved meanwhile cannot get in.
const REV = arg('--rev', ''); if (REV) for (const k of ['benchmarks', 'painted']) {const src = DIRS[k].slice(1), d = `.work/char/suite/rev_${REV.replace(/\W/g, '')}_${k}/`, git = (...a) => execFileSync('git', a, {maxBuffer: 1 << 28}); await mkdir(d, {recursive: true}); for (const f of git('ls-tree', '--name-only', REV, src).toString().trim().split('\n').filter(f => f.endsWith('.glb'))) {const to = d + f.split('/').pop(), b = git('show', `${REV}:./${f}`); if (!existsSync(to) || !readFileSync(to).equals(b)) await writeFile(to, b)} DIRS[k] = '/' + d}
const FIN = arg('--finish', arg('--from', '') === 'painted' ? 'reflect' : '');
const dirOf = () => DIRS[arg('--from', 'models')];
const seen = {}, stamp = u => createHash('md5').update(readFileSync('.' + u)).digest('hex').slice(0, 8) + ' ' + statSync('.' + u).mtime.toLocaleTimeString('en-US', {timeZone: 'America/New_York'}), note = l => {for (const u of l) seen[u] ??= stamp(u); return l}; globalThis.build = () => ({pieces: seen, changedDuringRun: Object.keys(seen).filter(u => !existsSync('.' + u) || stamp(u) !== seen[u])});
 const urls = (wear, n, say = true) => note( (/[_,]/.test(wear) ? wear.split(',') : SLOTS.map(s => wear + '_' + s)).map(x => {const [d, k] = x.includes(':') ? x.split(':') : ['', x]; return `${DIRS[d] ?? dirOf()}${k}_${sexOf(n)}.glb`}).filter(u => existsSync('.' + u) || (say && console.log('no such piece:', u), false)));
 if (mode === 'test') {
  const p = await page(b, 300, 300), wear = arg('--wear', 'steel'), name = arg('--out', wear.split(',')[0]), only = arg('--only', ''), all = {};
  for (const n of BODIES) {
   const r = await p.evaluate(async ([n, urls, only, sheet, fin]) => {
    const h = S.body(n), t0 = performance.now(), cover = await S.dress(h, urls), _ = fin && S.finish(h, fin), out = {cover, shells: h.suite.shells.map(s => ({label: s.label, n: s.n, metal: s.metal, bones: s.bones})), moves: {}}, G = 'glb:/research/asset_production/models/glb/', jobs = [];
    for (const [g, ms] of Object.entries(S.MOVES)) for (const [k, e] of Object.entries(ms)) jobs.push([g, k, ...e]); for (const k of Object.keys(S.STRESS)) jobs.push(['stress', k, 'STRESS ' + k]);
    const list = jobs.filter(j => !only || new RegExp(only).test(j[0] + ' ' + j[1])), W = 230, cv = document.createElement('canvas'), half = Math.ceil(list.length / 2); cv.width = W * 8; cv.height = W * half; const g = cv.getContext('2d'); L.r.setSize(W, W); L.cam.aspect = 1; L.r.toneMappingExposure = 1.35;
    for (const [i, [grp, k, key, R, Lf]] of list.entries()) {await L.equip(h, R ? G + R + '.glb' : '', Lf ? G + Lf + '.glb' : ''); const s = out.moves[k] = S.scan(h, key); s.group = grp; if (sheet) {S.setPose(h, key, s.worst); g.save(); g.translate(i >= half ? W * 4 : 0, 0); S.shoot(h, g, (i % half) * W, W, `${grp === 'stress' ? 'STRESS POSE' : grp}: ${k} ${s.worst}s`); g.restore()} await new Promise(r => setTimeout(r))}
    const W2 = S.worst(out.moves); out.worst = W2; let close = ''; if (W2.length && sheet) {const c2 = document.createElement('canvas'), Z = 300; c2.width = Z * 4; c2.height = Z * Math.ceil(W2.length / 4); const g2 = c2.getContext('2d'); L.r.setSize(Z, Z); for (const [i, w] of W2.entries()) {const j = jobs.find(x => x[1] === w.move); await L.equip(h, j[3] ? G + j[3] + '.glb' : '', j[4] ? G + j[4] + '.glb' : ''); S.setPose(h, j[2], w.t); S.closeup(h, g2, (i % 4) * Z, Math.floor(i / 4) * Z, Z, w.at, [`${j[0] === 'stress' ? 'STRESS POSE ' : ''}${w.move} ${w.t}s, in ${w.moves} movements`, w.what, `${w.n} points${w.mm ? ', ' + w.mm + ' mm' : ''}`])} close = c2.toDataURL('image/jpeg', .87)}
    out.seconds = Math.round((performance.now() - t0) / 1000); const url = sheet ? cv.toDataURL('image/jpeg', .85) : ''; for (const o of h.worn) o.removeFromParent(); h.removeFromParent(); return {out, url, close}}, [n, urls(wear, n), only, process.argv.includes('--sheet'), FIN]);
   all[n] = r.out; if (r.url) await writeFile(OUT + `test_${name}_${n}.jpg`, Buffer.from(r.url.split(',')[1], 'base64'));
   if (r.close) await writeFile(OUT + `close_${name}_${n}.jpg`, Buffer.from(r.close.split(',')[1], 'base64'));
   console.log(`\n${wear} on ${n}: ${r.out.seconds}s, ${r.out.shells.length} shells`); for (const [k, m] of Object.entries(r.out.moves)) {const ly = Object.entries(m.layers).filter(([, l]) => l.n > 3 && l.mm > 4).sort((x, y) => y[1].n - x[1].n), st = Object.entries(m.stretch).sort((x, y) => x[1].lo - y[1].lo); console.log(`${m.group}/${k}`.padEnd(26), `skin ${m.skin.n}${m.skin.n ? ` (${m.skin.mm}mm ${m.skin.bone} through ${m.skin.through} ${m.skin.t}s)` : ''} | open ${m.open.n}${m.open.n > 5 ? ' ' + JSON.stringify(m.open.at) : ''} | layers ${ly.length}${ly[0] ? ` (${ly[0][0]} n${ly[0][1].n} ${ly[0][1].mm}mm ${ly[0][1].t}s)` : ''} | stretched ${st.length}${st[0] ? ` (${st[0][0]} ${st[0][1].lo}-${st[0][1].hi})` : ''} | item ${m.item.n}${m.item.n ? ' ' + JSON.stringify(m.item.on) : ''}`)}
  }
  for (const n of BODIES) {console.log('\nWorst on', n); for (const w of all[n].worst) console.log(` ${w.what} | ${w.n} points ${w.mm} mm | ${w.move} ${w.t}s | in ${w.moves} movements`)}
  await writeFile(OUT + `test_${name}.json`, JSON.stringify(all));
 }
 const save = (f, url) => writeFile(OUT + f, Buffer.from(url.split(',')[1], 'base64'));
 if (mode === 'near') {
  const p = await page(b, 400, 400), wear = arg('--wear', 'steel'), spots = arg('--spots', '').split(',');
  for (const n of BODIES) await save(`near_${arg('--out', 'x')}_${n}.jpg`, await p.evaluate(async ([n, urls, spots, fin, mark, held, flat, own]) => {if (flat) L.s.traverse(o => {if (o.isLight) o.castShadow = false}); const Z = 330, C = spots.length > 24 ? 12 : 4, cv = document.createElement('canvas'); cv.width = Z * C; cv.height = Z * Math.ceil(spots.length / C); const g = cv.getContext('2d'), h = S.body(n); L.r.setSize(Z, Z); L.cam.aspect = 1; L.r.toneMappingExposure = 1.5; await S.dress(h, urls); if (fin) S.finish(h, fin); if (mark) {h.userData.body.body.material = new L.T.MeshBasicMaterial({color: 0xff00ff, side: L.T.DoubleSide}); L.floor.visible = false; L.s.background = new L.T.Color(0x00ff00)}
   for (const [i, x] of spots.entries()) {const [m, r] = x.split('@'), [t, bone, deg = 0, zoom = 1] = r.split(':'); if (own) await L.equip(h, ...own); else if (held) {const e = Object.values(S.MOVES).flatMap(Object.values).find(e => e[0] === m) ?? [], G = 'glb:/research/asset_production/models/glb/'; await L.equip(h, e[1] ? G + e[1] + '.glb' : '', e[2] ? G + e[2] + '.glb' : '')} S.setPose(h, m, +t); if (held && m === 'bow') L.drawBow(h, +t); const c = h.userData.body.bones[bone].getWorldPosition(new L.T.Vector3()), a = deg * Math.PI / 180, d = 2.2 / zoom; view([c.x + Math.sin(a) * d, c.y + .35 * d, c.z + Math.cos(a) * d], c.toArray(), 17); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, (i % C) * Z, Math.floor(i / C) * Z); g.fillStyle = '#fff'; g.font = '13px Arial'; g.fillText(`${m.startsWith('STRESS') ? 'STRESS POSE ' + m.slice(7) : m} ${t}s, ${bone}`, (i % C) * Z + 5, Math.floor(i / C) * Z + 15)}
   for (const o of h.worn) o.removeFromParent(); h.removeFromParent(); return cv.toDataURL('image/jpeg', .88)}, [n, urls(wear, n), spots, FIN, process.argv.includes('--mark-skin'), process.argv.includes('--held'), process.argv.includes('--no-shadow'), arg('--right', '') || arg('--left', '') ? [arg('--right', ''), arg('--left', '')].map(f => f && 'glb:/' + f + '.glb') : null]));
 }
 // Every layer in its own flat color over a stretch of a clip, with the visible pixels of each counted, to say what a patch really is.
 // layers --wear steel --clip cast_clear --from-to 0,4.8,.1 --at chest:-40:2 [--shots 2.4,2.6]
 // `held --item <folder/file without .glb> [--left <file>] --moves ready_great,walk+carry_great --wears benchmarks:dawnmetal,models:base_torso+models:base_legs [--rev C]`: a held item through whole movements.
 // Per outfit and movement: item edges that cut worn pieces, item points inside the bare body, how far the left palm is from `grip_L`, and the lowest point of the item above the ground (mm).
 if (mode === 'held') {
  const p = await page(b, 300, 300), get = f => {if (!f) return ''; if (REV) {const to = `.work/char/suite/rev_${REV}_${f.split('/').pop()}.glb`; writeFileSync(to, execFileSync('git', ['show', `${REV}:./${f}.glb`], {maxBuffer: 1 << 28})); return 'glb:/' + to} return `glb:/${f}.glb`}, R = get(arg('--item', '')), Lf = get(arg('--left', '')), res = {};
  for (const n of BODIES) for (const w of arg('--wears', 'benchmarks:dawnmetal').split(',')) {
   const list = urls(/_/.test(w) ? w.split('+').join(',') + ',' : SLOTS.map(s => w + '_' + s).join(','), n, false).filter(u => /glb$/.test(u));
   const r = await p.evaluate(async ([n, list, R, Lf, moves]) => {
    const T = L.T, V = () => new T.Vector3(), h = S.body(n), B = h.userData.body.bones, out = {}; await S.dress(h, list); await L.equip(h, R, Lf); let g = null; h.items[0].traverse(o => {if (o.name === 'grip_L') g = o});
    for (const k of moves) {const D = S.length(h, k), o = out[k] = {cut: 0, cutAt: 0, on: {}, frames: 0, body: 0, bodyAt: 0, gripMax: 0, gripAt: 0, low: 9, lowAt: 0};
     for (let t = 0; t <= D + 1e-6; t += .06) {const at = +t.toFixed(2); S.setPose(h, k, t); const c = S.check(h).item; if (c.n) {o.frames++; for (const [q, x] of Object.entries(c.on)) o.on[q] = Math.max(o.on[q] || 0, x)} if (c.n > o.cut) Object.assign(o, {cut: c.n, cutAt: at, where: c.at, spots: c.spots});
      const a = B.socket_hand_R.getWorldPosition(V()), l = B.socket_hand_L.getWorldPosition(V()), v = L.overlap(h, a, l), d = Math.max(...[].concat(v).map(Number)); if (d > o.body) Object.assign(o, {body: d, bodyAt: at, raw: String(v)});
      if (g) {const m = Math.round(g.getWorldPosition(V()).distanceTo(l) * 1000); if (m > o.gripMax) Object.assign(o, {gripMax: m, gripAt: at})}
      const q = V(); let y = 9; for (const it of h.items) it.traverse(m => {if (m.isMesh) {const A = m.geometry.attributes.position; for (let i = 0; i < A.count; i += 2) y = Math.min(y, m.localToWorld(q.fromBufferAttribute(A, i)).y)}}); if (y < o.low) Object.assign(o, {low: +y.toFixed(3), lowAt: at})}
     o.of = Math.floor(D / .06) + 1; await new Promise(r => setTimeout(r))}
    for (const o of h.worn) o.removeFromParent(); h.removeFromParent(); return out}, [n, list, R, Lf, arg('--moves', 'ready_1h').split(',')]);
   res[`${n} ${w}`] = r; console.log(`\n${n} ${w} (${list.length} pieces)`); for (const [k, o] of Object.entries(r)) {console.log(k.padEnd(22), `cuts worn ${o.cut} at ${o.cutAt}s, in ${o.frames}/${o.of} frames ${JSON.stringify(o.on)} | in body ${o.body} at ${o.bodyAt}s | left palm to grip ${o.gripMax} mm at ${o.gripAt}s | lowest ${o.low} m at ${o.lowAt}s`); for (const [q, e] of Object.entries(o.spots || {})) console.log('    ', q, 'x', e.slice(0, 2).map(v => v.toFixed(3)).join('..'), 'y', e.slice(2).map(v => v.toFixed(3)).join('..'))}}
  await writeFile(OUT + `held_${arg('--out', 'x')}.json`, JSON.stringify(res));
 }
 // `mend --clip slash_2h --between .72,1.06`: an even passage between two good moments of a two-handed clip, kept in .work under the same name (the original becomes `_old`).
 if (mode === 'mend') {const p = await page(b), out = {}, k = arg('--clip', 'slash_2h'), [t0, t1] = arg('--between', '.72,1.06').split(',').map(Number); for (const n of BODIES) {const r = await p.evaluate(([n, k, t0, t1]) => S.mend(S.body(n), k, t0, t1), [n, k, t0, t1]); out[n] = {[k]: r.copy}; console.log(n, k, 'left hand off its place by at most', r.miss, 'mm')} await keep(out)}
 // `regrip --wear deepwrought --item <file> --keys ready_great@.6`: try other two-handed holds and list the ones that cut the armor least.
 if (mode === 'regrip') {const p = await page(b), list = a => arg(a[0], a[1]).split(',').map(Number), G = {x: list(['--x', '0,-.04']), y: list(['--y', '0']), z: list(['--z', '0,.05,.1']), roll: list(['--roll', '-60,-40,-20,0,20,40,60']), tip: list(['--tip', '0'])};
  for (const n of BODIES) {const r = await p.evaluate(async ([n, u, item, keys, G]) => {const h = S.body(n), out = []; await S.dress(h, u); await L.equip(h, 'glb:/' + item + '.glb', ''); for (const x of G.x) for (const y of G.y) for (const z of G.z) for (const roll of G.roll) for (const tip of G.tip) {let cut = 0, miss = 0, wr = 0, wl = 0, on = {}; for (const k of keys) {const [c, t] = k.split('@'); S.setPose(h, c, +t); const q = S.regrip(h, {by: [x, y, z], roll, tip}), i = S.check(h).item; cut += i.n; miss = Math.max(miss, q.miss); wr = Math.max(wr, q.wrist[0]); wl = Math.max(wl, q.wrist[1]); for (const [a, v] of Object.entries(i.on || {})) on[a] = (on[a] || 0) + v} out.push({x, y, z, roll, tip, cut, miss, wr, wl, on})} return out.sort((a, b) => a.cut - b.cut || a.wr + a.wl - b.wr - b.wl)}, [n, urls(arg('--wear', 'deepwrought'), n), arg('--item', ''), arg('--keys', 'ready_great@.6').split(','), G]); const now = r.find(q => !q.x && !q.y && !q.z && !q.roll && !q.tip); console.log('\n' + n, 'as it is', JSON.stringify(now)); for (const q of r.slice(0, +arg('--n', 12))) console.log(JSON.stringify(q))}
 }
 // `grip`: the greatsword held a little further out and turned, as whole clips. The swing keeps its strike: the new hold fades out before the impact (.66 s) and back in at the end.
 if (mode === 'grip') {const p = await page(b), out = {}; for (const n of BODIES) {const r = await p.evaluate(([n, item]) => (async () => {const h = S.body(n), o = {}; if (S.COPIES[n]?.ready_great?.grip) throw new Error('already regripped: put clip_copies_before_grip.json back first'); await L.equip(h, 'glb:/' + item + '.glb', ''); const s = x => {x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x)};
   o.ready_great = S.regripClip(h, 'ready_great', {by: [0, .03, .07], roll: 20}); o.carry_great = S.regripClip(h, 'carry_great', {by: [-.06, .04, .03], roll: 20}); o.slash_2h = S.regripClip(h, 'slash_2h', {by: [0, .03, .07], roll: 20}, t => Math.max(1 - s((t - .30) / .28), s((t - 1.08) / .37))); return o})(), [n, arg('--item', 'research/asset_production/weapons/glb/deepwrought_greatsword')]); out[n] = {}; for (const [k, x] of Object.entries(r)) {out[n][k] = x.copy; console.log(n, k, 'reach missing at most', x.miss, 'mm')}} await keep(out)}
 // `jumps`: every clip, both hands: frames where the hand turns more than 8 degrees and at once turns back, or more than `--most` degrees at once (30 a second).
 if (mode === 'jumps') {
  const p = await page(b); for (const n of BODIES) for (const l of await p.evaluate(([n, most, only]) => {const h = S.body(n), T = L.T, B = h.userData.body.bones, out = [], q = b => B[b].getWorldQuaternion(new T.Quaternion());
   for (const k of only ? only.split(',') : Object.keys(h.userData.body.acts)) {if (k === 'hit' || (/^carry_/.test(k) && !only)) continue; const D = S.length(h, k), found = []; for (const s of 'RL') {let a = null, v = null; for (let i = 0; i / 30 <= D + 1e-6; i++) {S.setPose(h, k, i / 30); const c = q('hand_' + s); if (a) {const d = c.clone().multiply(a.clone().invert()); if (d.w < 0) d.set(-d.x, -d.y, -d.z, -d.w); const w = 2 * Math.acos(Math.min(1, d.w)) * 57.3, u = new T.Vector3(d.x, d.y, d.z).normalize().multiplyScalar(w); if (w > most || (v && w > 8 && v.length() > 8 && u.angleTo(v) > 2)) found.push(`${s} ${(i / 30).toFixed(2)}s ${w.toFixed(0)}`); v = u} a = c}} if (found.length) out.push(`${n} ${k.padEnd(14)} ${found.join(', ')}`)} h.removeFromParent(); return out}, [n, +arg('--most', 45), arg('--clips', '')])) console.log(l);
 }
 if (mode === 'layers') {
  const p = await page(b, 400, 400), wear = arg('--wear', 'steel'), [t0, t1, dt] = arg('--from-to', '2,3.4,.1').split(',').map(Number), res = {};
  for (const n of BODIES) {const r = await p.evaluate(async ([n, urls, clip, t0, t1, dt, at, shots]) => {
    const Z = 420, h = S.body(n); L.r.setSize(Z, Z); L.r.setPixelRatio(1); L.cam.aspect = 1; await S.dress(h, urls); const list = S.layers(h), [bone, deg, zoom] = at.split(':'), cv = document.createElement('canvas'), one = document.createElement('canvas'); one.width = one.height = Z; cv.width = Z * Math.max(1, shots.length); cv.height = Z; const g = cv.getContext('2d'), g1 = one.getContext('2d', {willReadFrequently: true}), key = c => c[0] << 16 | c[1] << 8 | c[2], who = new Map(list.map((x, i) => [key(x.color), i])), rows = [];
    const draw = t => {S.setPose(h, clip, t); const c = h.userData.body.bones[bone].getWorldPosition(new L.T.Vector3()), a = +deg * Math.PI / 180, d = 2.2 / +zoom; view([c.x + Math.sin(a) * d, c.y + .35 * d, c.z + Math.cos(a) * d], c.toArray(), 17); L.r.render(L.s, L.cam); g1.drawImage(L.r.domElement, 0, 0)};
    for (let t = t0; t <= t1 + 1e-6; t += dt) {draw(t); const d = g1.getImageData(0, 0, Z, Z).data, px = {}; for (let i = 0; i < d.length; i += 4) {const k = key([d[i], d[i + 1], d[i + 2]]), w = k === 0 ? null : k === 0xffffff ? 'inside' : k === 0xff00ff ? 'skin' : who.has(k) ? list[who.get(k)].label : 'edge'; if (w) px[w] = (px[w] || 0) + 1} rows.push([+t.toFixed(3), px])}
    for (const [i, t] of shots.entries()) {draw(t); g.drawImage(one, i * Z, 0); g.fillStyle = '#fff'; g.font = '14px Arial'; g.fillText(`${clip} ${t}s`, i * Z + 6, 18)}
    for (const o of h.worn) o.removeFromParent(); h.removeFromParent(); return {list, rows, url: cv.toDataURL('image/png')}}, [n, urls(wear, n), arg('--clip', 'cast_clear'), t0, t1, dt, arg('--at', 'chest:-40:2'), arg('--shots', '2.4').split(',').map(Number)]);
   await writeFile(OUT + `layers_${arg('--out', wear)}_${n}.png`, Buffer.from(r.url.split(',')[1], 'base64')); res[n] = {list: r.list, rows: r.rows}}
  await writeFile(OUT + `layers_${arg('--out', wear)}.json`, JSON.stringify(res));
 }
 // Trial: turn an arm bone outward about the trunk's upright axis at one moment, to see what clears a plate. --cases bone:degrees[:x|y|z][+...],...
 if (mode === 'swing') {
  const p = await page(b, 330, 330), at = arg('--at', '2.3,2.45,3').split(',').map(Number), cases = arg('--cases', '').split(',');
  for (const n of BODIES) await save(`swing_${arg('--out', 'x')}_${n}.jpg`, await p.evaluate(async ([n, urls, at, cases, clip, zoom]) => {const Z = 300, cv = document.createElement('canvas'); cv.width = Z * at.length * 2; cv.height = Z * cases.length; const g = cv.getContext('2d'), h = S.body(n), B = h.userData.body.bones; L.r.setSize(Z, Z); L.cam.aspect = 1; L.r.toneMappingExposure = 1.5; await S.dress(h, urls);
   for (const [j, c] of cases.entries()) for (const [i, t] of at.entries()) {S.setPose(h, clip, t); S.setPose(h, clip, t); for (const e of c.split('+')) {const [bone, a, axis] = e.split(':'); S.swing(h, bone, +a, axis)}
    const c0 = B.chest.getWorldPosition(new L.T.Vector3()); for (const [k, deg] of [0, 40].entries()) {const a = deg * Math.PI / 180, d = 3; view([c0.x + Math.sin(a) * d, c0.y + .6, c0.z + Math.cos(a) * d], [c0.x, c0.y - .02, c0.z], zoom); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, (i * 2 + k) * Z, j * Z)} g.fillStyle = '#fff'; g.font = '13px Arial'; g.fillText(`${t}s ${c}`, i * 2 * Z + 5, j * Z + 15)}
   for (const o of h.worn) o.removeFromParent(); h.removeFromParent(); return cv.toDataURL('image/jpeg', .88)}, [n, urls(arg('--wear', 'steel'), n), at, cases, arg('--clip', 'cast_clear'), +arg('--zoom', 19)]));
 }
 // Smoothness at 60 frames a second: the hand's speed (m/s) and its largest change of speed from one frame to the next.
 if (mode === 'smooth') {
  const p = await page(b); for (const n of BODIES) for (const k of arg('--clips', 'cast,cast_clear').split(',')) {const r = await p.evaluate(([n, k, bone]) => {const h = globalThis[n] ??= S.body(n), D = S.length(h, k), P = [], v = []; for (let t = 0; t < D; t += 1 / 60) {S.setPose(h, k, t); P.push(h.userData.body.bones[bone].getWorldPosition(new L.T.Vector3()).sub(h.userData.body.bones.chest.getWorldPosition(new L.T.Vector3())))} for (let i = 1; i < P.length; i++) v.push(P[i].clone().sub(P[i - 1]).multiplyScalar(60)); const s = v.map((x, i) => ({t: +(i / 60).toFixed(2), v: +x.length().toFixed(2), j: i ? +x.distanceTo(v[i - 1]).toFixed(2) : 0})); return {fast: [...s].sort((a, b) => b.v - a.v).slice(0, 6), jump: [...s].sort((a, b) => b.j - a.j).slice(0, 6), near: s.filter(x => x.t >= 2.25 && x.t <= 2.56).map(x => x.v).join(' ')}}, [n, k, arg('--bone', 'hand_L')]); console.log(n, k, '\n fastest', r.fast.map(x => x.t + 's ' + x.v).join(', '), '\n largest frame-to-frame change', r.jump.map(x => x.t + 's ' + x.j).join(', '), '\n 2.25-2.56 s', r.near)}
 }
 // Flicker of the painting in motion at the game's camera, against the same shape in plain color. --sets painted:steel@67360e5,painted:stillwaterserpent
 if (mode === 'shimmer') {
  const p = await page(b, 1600, 900), views = {far: [12, 32, 1.17], default: [7.5, 32, 1.17], near: [3.6, 20, 1]}, tests = [['idle', 30], ['walk', 0], ['run', 0]];
  for (const n of BODIES) for (const x of arg('--sets', '').split(',')) {const wear = x.split(':')[1]; await p.evaluate(async ([n, u]) => {const h = globalThis[n] ??= S.body(n); for (const k of ['ref5k', 'reff5k2']) if (globalThis[k]) globalThis[k].visible = k === n; await S.dress(h, u)}, [n, urls(wear, n)]);
   for (const [v, c] of Object.entries(views)) for (const [m, turn] of tests) {const r = {}; for (const plain of [false, true]) {const q = r[plain] = await p.evaluate(([n, plain, m, c, turn]) => S.shimmer(globalThis[n], plain, m, ...c, turn), [n, plain, m, c, turn]); if (m === arg('--save', 'walk')) for (const k of ['first', 'heat']) await save(`shimmer_${wear}_${n}_${v}_${plain ? 'plain' : 'paint'}_${k}.png`, q[k])} console.log(n, wear, v, m + (turn ? ' turning' : ''), `painted ${r[false].mean} (${r[false].hot}% strong) | plain ${r[true].mean} (${r[true].hot}%)`)}}
 }
 // How far the forearms and hands stay in front of the bare body through a clip; `armfix` saves a corrected copy for the lab.
 if (mode === 'arms' || mode === 'armfix') {
  const p = await page(b), out = {}, from = arg('--clip', 'cast'), name = arg('--name', from + '_clear'), side = arg('--side', 'L');
  for (const n of BODIES) {
   if (mode === 'armfix') {const f = await p.evaluate(([n, from, side, m]) => S.clearArm(globalThis[n] ??= S.body(n), from, side, m), [n, from, side, +arg('--margin', .06)]); out[n] = {[name]: f.copy}; console.log(n, 'largest turn', f.most.toFixed(0), 'degrees; by frame', f.turn.join(' '))}
   else for (const k of arg('--clips', from).split(',')) console.log(n, k, 'mm in front of the skin, L/R:', (await p.evaluate(([n, k]) => {const h = globalThis[n] ??= S.body(n), D = S.length(h, k), o = []; for (let t = 0; t < D; t += .08) {S.setPose(h, k, t); const f = s => {const g = S.armGap(h, s).gap; return g > 1 ? '-' : Math.round(g * 1000)}; o.push(t.toFixed(2) + ':' + f('L') + '/' + f('R'))} return o}, [n, k])).join(' '))}
  if (mode === 'armfix') await keep(out);
 }
 if (mode === 'mix') {
  const p = await page(b, 300, 300), sets = arg('--sets', 'models:steel,models:boarhide,models:ridgewool').split(','), L9 = [[0, 0, 0, 0], [0, 1, 1, 1], [0, 2, 2, 2], [1, 0, 1, 2], [1, 1, 2, 0], [1, 2, 0, 1], [2, 0, 2, 1], [2, 1, 0, 2], [2, 2, 1, 0]], all = {};
  for (const n of BODIES) {
   const fits = L9.map(([t, l, hd, hn]) => [`${sets[t]}_torso`, `${sets[l]}_legs`, `${sets[hd]}_head`, `${sets[hn]}_hands`, `${sets[hd]}_feet`]).map(f => ({name: f.map(x => x.split(':').pop()).join(' + '), urls: urls(f.join(','), n)}));
   const r = await p.evaluate(async ([n, fits]) => {
    const W = 230, keys = ['walk', 'run', 'impact_2h', 'bow', 'cast', 'STRESS overhead', 'STRESS crouch', 'STRESS bend', 'STRESS twist', 'STRESS head_turn'], cv = document.createElement('canvas'); cv.width = W * 6; cv.height = W * fits.length; const g = cv.getContext('2d'), out = []; L.r.setSize(W, W); L.cam.aspect = 1; L.r.toneMappingExposure = 1.35; const h = S.body(n);
    for (const [i, f] of fits.entries()) {await S.dress(h, f.urls); S.finish(h); const moves = {}; for (const k of keys) moves[k] = S.scan(h, k, .12); const piece = x => x.split('#')[0], w = S.worst(moves, 30).filter(x => x.kind === 'skin' || (x.kind === 'layer' && new Set(x.what.split(' through ').map(piece)).size > 1)); out.push({name: f.name, open: Math.max(...Object.values(moves).map(m => m.open.n)), worst: w.slice(0, 6)});
     S.setPose(h, 'STRESS rest0', 0); S.shoot(h, g, i * W, W, f.name, [[-1.7, .5, 3.4], [1.2, .6, -3.6]]); for (const [j, [k, t]] of [['run', .55], ['bow', 1], ['STRESS overhead', 0], ['STRESS crouch', 0]].entries()) {S.setPose(h, k, t); g.save(); g.translate((j + 2) * W, 0); S.shoot(h, g, i * W, W, k, [[-1.9, .6, 3.3]]); g.restore()} await new Promise(r => setTimeout(r))}
    for (const o of h.worn) o.removeFromParent(); h.removeFromParent(); return {out, url: cv.toDataURL('image/jpeg', .85)}}, [n, fits]);
   all[n] = r.out; await save(`mix_${arg('--out', 'x')}_${n}.jpg`, r.url); console.log('\n' + n); for (const f of r.out) {console.log(f.name, '| open', f.open); for (const w of f.worst) console.log('   ', w.what, `${w.n} points ${w.mm} mm ${w.move} ${w.t}s`)}
  }
  await writeFile(OUT + `mix_${arg('--out', 'x')}.json`, JSON.stringify(all));
 }
 if (mode === 'hair') {
  const {readdirSync} = await import('node:fs'), p = await page(b, 200, 200), heads = arg('--heads', 'models:steel_head').split(','), only = new RegExp(arg('--only', '^(hair|beard)_'));
  for (const n of BODIES) {const hs = readdirSync('research/asset_production/models/glb').filter(f => only.test(f) && f.endsWith(`_${sexOf(n)}.glb`)).map(f => DIRS.models + f);
   for (const hd of heads) {const [u] = urls(hd + ',', n, false); if (!u) {console.log('no such piece:', hd, sexOf(n)); continue}
    const r = await p.evaluate(async ([n, u, hs]) => {const W = 170, C = 10, cv = document.createElement('canvas'); cv.width = W * C; cv.height = W * 2 * Math.ceil(hs.length / C); const g = cv.getContext('2d'), out = {}; L.r.setSize(W, W); L.cam.aspect = 1; L.r.toneMappingExposure = 1.35; const h = S.body(n);
     for (const [i, x] of hs.entries()) {S.setPose(h, 'STRESS rest0', 0); h.position.set(0, 0, 0); h.updateMatrixWorld(true); await L.wear(h, [u, x]); const k = x.split('/').pop().replace(/_(fe)?male.glb/, ''); out[k] = S.hairUnder(h); const c = h.userData.body.bones.head.getWorldPosition(new L.T.Vector3()); for (const [q, d] of [[0, [-.7, .15, 1.5]], [1, [.8, .3, -1.4]]]) {view([c.x + d[0], c.y + .06 + d[1], c.z + d[2]], [c.x, c.y + .06, c.z], 16); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, (i % C) * W, (Math.floor(i / C) * 2 + q) * W)} g.fillStyle = '#fff'; g.font = '11px Arial'; g.fillText(`${k} ${Math.round(out[k].out * 100)}% out`, (i % C) * W + 4, Math.floor(i / C) * 2 * W + 12)}
     for (const o of h.worn) o.removeFromParent(); h.removeFromParent(); return {out, url: cv.toDataURL('image/jpeg', .85)}}, [n, u, hs]);
    const k = hd.replace(':', '_'); await save(`hair_${k}_${n}.jpg`, r.url); console.log(n, hd, Object.entries(r.out).map(([a, x]) => `${a} ${x.out}/${x.open}`).join('  '))}}
 }
 if (mode === 'board') {
  const p = await page(b, 400, 500), sets = arg('--sets', 'models:steel').split(','); for (const n of BODIES) {const v = sets.map(s => {const [d, k] = s.split(':'), u = urls(SLOTS.map(x => `${s}_${x}`).join(','), n); return {name: `${k} (${{models: 'overnight', painted: 'revised'}[d] ?? 'revised, untextured'})`, urls: u, bare: [...u.filter(x => !/_head_/.test(x)), `${DIRS.models}${n.includes('reff') ? 'hair_low_bun_female' : 'hair_tousled_male'}.glb`]}}).filter(x => x.urls.length); const r = await p.evaluate(([n, v, c, t]) => S.board(n, v, 400, c, t), [n, v, arg('--concept', '') && '/' + arg('--concept').replace(/ /g, '%20'), arg('--notes', '') ? arg('--notes').split('|') : []]); for (const [i, u] of r.urls.entries()) await save(`board_${arg('--out', 'x')}_${n}_${i + 1}.jpg`, u); await writeFile(OUT + `board_${arg('--out', 'x')}_${n}.json`, JSON.stringify(r.out, null, 1)); for (const k in r.out) console.log(n, k, JSON.stringify({...r.out[k], pieces: undefined}))}
 }
 if (mode === 'cost') {
  const {spawn} = await import('node:child_process'), rows = [], w = spawn('powershell', ['-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', 'tools/char/lab/load_watch.ps1', '-Mark', MARK], {stdio: ['ignore', 'pipe', 'ignore']}); let buf = ''; w.stdout.on('data', d => {buf += d; const l = buf.split('\n'); buf = l.pop(); for (const x of l) try {rows.push(JSON.parse(x))} catch {}});
  try {
   const n = BODIES[0], wear = arg('--wear', 'steel'), kinds = arg('--kinds', 'bare,pieces,merged,x2,x4,noshadow').split(','), counts = arg('--counts', '1,25,50,100').split(',').map(Number), rounds = +arg('--rounds', 5), p = await page(b, 1600, 900), info = await p.evaluate(([n, u, k, m, pt]) => S.crowd(n, u, k, m, 'glb:/research/asset_production/models/glb/iron_sword.glb', pt), [n, urls(wear, n), kinds, Math.max(...counts), arg('--paint', '') ? urls(SLOTS.map(x => `painted:${arg('--paint')}_${x}`).join(','), n) : []]); console.log(JSON.stringify(info));
   const wait = ms => new Promise(r => setTimeout(r, ms)); while (rows.length < 3) await wait(300); const quiet0 = Date.now(); await wait(5000); const quiet = rows.filter(r => r.t > quiet0), T = [];
   const shuffle = a => {for (let i = a.length - 1; i > 0; i--) {const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]} return a};
   for (let r = 0; r < rounds; r++) {for (const [k, N] of shuffle(kinds.flatMap(k => counts.map(N => [k, N])))) T.push({round: r, order: T.length, ...await p.evaluate(([k, N]) => trial(k, N), [k, N])}); T.push({round: r, order: T.length, control: true, ...await p.evaluate(() => trial('bare', 50))})}
   await wait(1500); const mean = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : null, med = a => [...a].sort((x, y) => x - y)[a.length >> 1];
   // The card under test is the one the test browser loads most.
   const load = {}; for (const r of rows) for (const [k, v] of Object.entries(r.gpuMine || {})) load[k] = (load[k] || 0) + v; const card = Object.entries(load).sort((a, b) => b[1] - a[1])[0]?.[0], sum = r => r.gpuOther?.[card] || 0;
   for (const t of T) {const near = rows.filter(r => r.t > t.t0 && r.t - r.dt * 1000 < t.t1); t.cpuOther = +(mean(near.map(r => r.cpuOther)) ?? 0).toFixed(1); t.gpuOther = +(mean(near.map(sum)) ?? 0).toFixed(1); t.mhz = Math.round(mean(near.map(r => +r.nvMHz)) ?? 0); t.why = []; if (!near.length) t.why.push('no load reading'); if (t.cpuOther > 15) t.why.push('other CPU'); if (t.gpuOther > 8) t.why.push('other GPU')}
   for (const k of new Set(T.map(t => t.kind + t.N))) {const g = T.filter(t => t.kind + t.N === k), m = med(g.map(t => t.frame)); for (const t of g) if (t.frame > m * 1.25) t.why.push('slow against its own median')}
   const out = {when: new Date().toISOString(), wear, body: n, info, card, idleBefore: {readings: quiet.length, cpuOther: +(mean(quiet.map(r => r.cpuOther)) ?? 0).toFixed(1), gpuOther: +(mean(quiet.map(sum)) ?? 0).toFixed(1), top: quiet.at(-1)?.top, gpuTop: quiet.at(-1)?.gpuTop}, summary: {}, trials: T};
   for (const k of kinds) for (const N of counts) {const g = T.filter(t => t.kind === k && t.N === N), c = g.filter(t => !t.why.length), u = c.length ? c : g, f = q => u[0][q] === null ? null : med(u.map(t => t[q])), fr = u.map(t => t.frame); out.summary[`${k} ${N}`] = {clean: `${c.length}/${g.length}`, frame: f('frame'), range: [Math.min(...fr), Math.max(...fr)], gpu: f('gpu'), anim: f('anim'), submit: f('submit'), p95: f('p95'), tris: u[0].tris, calls: u[0].calls}}
   const flagged = T.filter(t => t.why.length); console.log('idle before', JSON.stringify(out.idleBefore), '| flagged', flagged.length, 'of', T.length, JSON.stringify(flagged.flatMap(t => t.why).reduce((a, x) => (a[x] = (a[x] || 0) + 1, a), {})), '| control', T.filter(t => t.control).map(t => t.frame).join(' ')); for (const [k, x] of Object.entries(out.summary)) console.log(k.padEnd(14), JSON.stringify(x));
   await writeFile(OUT + `cost_${arg('--out', wear)}_${GPU}.json`, JSON.stringify(out));
  } finally {w.kill()}
 }
 const bd = globalThis.build(); if (bd.changedDuringRun.length) console.log('\nWARNING: saved again during this run, so results mix two builds:', bd.changedDuringRun.map(x => x.split('/').pop()).join(', ')); if (Object.keys(bd.pieces).length) await writeFile(OUT + `build_${mode}_${arg('--out', arg('--wear', 'x').split(',')[0])}.json`, JSON.stringify(bd, null, 1));
} finally {await b.close(); srv.close()}
