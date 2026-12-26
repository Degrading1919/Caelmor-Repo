// EXPERIMENT: node tools/char/lab/lab_run.mjs measure|grip|film|crowd   (from the Lowmark folder)
import {createServer} from 'node:http';
import {readFile, writeFile, mkdir} from 'node:fs/promises';
import {extname, normalize} from 'node:path';
import {launch} from '../../harness.mjs';
import {patch} from './body_patch.mjs';
let PATCH = !process.argv.includes('--shipped');      // serve kit/body.js with the A-pose change (body_patch.mjs)
const arg = (k, d) => {const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d};
const TYPES = {'.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.glb': 'model/gltf-binary', '.css': 'text/css'};
const srv = createServer(async (q, a) => {const p = '.' + normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/\\/g, '/'); try {let b = await readFile(p); if (PATCH && p === './kit/body.js') b = patch(b.toString()); a.writeHead(200, {'content-type': TYPES[extname(p)] || 'application/octet-stream'}); a.end(b)} catch {a.writeHead(404); a.end()}});
await new Promise(r => srv.listen(0, '127.0.0.1', r));
const BASE = `http://127.0.0.1:${srv.address().port}/tools/char/lab/lab.html`, DIR = arg('--dir', 'lab'), OUT = `.work/char/${DIR}/`, mode = process.argv[2];
const go = async (b, n, w = 1500, h = 800) => {const p = await (await b.newContext({viewport: {width: w, height: h}})).newPage(); p.on('pageerror', e => console.log('ERR', String(e))); p.on('console', m => m.type() !== 'log' && m.type() !== 'debug' && console.log('console', m.text().slice(0, 200))); for (let k = 0; ; k++) try {await p.goto(BASE + `?d=${DIR}&n=` + n); await p.waitForFunction(() => window.ready, null, {timeout: 20000}); return p} catch (e) {if (k === 2) throw e}}; // a local request sometimes times out on this PC
const ALL = arg('--bodies', 'own5k,own10k,tripo5k');

if (mode === 'measure') {
 const b = await launch(), p = await go(b, ALL + ',male');
 const res = await p.evaluate(() => {
  const {T, names, make, at, verts, restOf} = L, out = {};
  for (const n of names) {
   const h = make(n), c = h.userData.body, o = out[n] = {strides: {walk: c.meta.clips.walk.stride, run: c.meta.clips.run.stride}, slide: {}, sockets: {}}; h.updateMatrixWorld(true); restOf(h);
   // Sole vertices of the bind pose.
   const pos = c.body.geometry.attributes.position, all = [...Array(pos.count).keys()], V0 = verts(h, all), sole = all.filter(i => V0[i].y < .02);
   for (const [k, v] of [['walk at 3 m/s', 3], ['run at 5.5 m/s', 5.5]]) {
    const m = {v, strike: -9, hurt: -9, defeat: -1, steps: 0}; let t = 0, prev = null, slip = [], low = 9, sink = 0; const dt = 1 / 120;
    for (let i = 0; i < 240; i++) {t += dt; c.drive(m, v, t, dt)}
    for (let i = 0; i < 480; i++) {t += dt; c.drive(m, v, t, dt); h.updateMatrixWorld(true); const P = verts(h, sole);
     for (let j = 0; j < P.length; j++) {low = Math.min(low, P[j].y); if (prev && P[j].y < .012 && prev[j].y < .012) slip.push(Math.hypot((P[j].x - prev[j].x) / dt, (P[j].z - prev[j].z) / dt + v))} prev = P}
    slip.sort((x, y) => x - y); o.slide[k] = {medianSlip: +(slip[slip.length >> 1] || NaN).toFixed(3), pctOfSpeed: Math.round(100 * slip[slip.length >> 1] / v), lowest: +low.toFixed(3), contacts: slip.length};
   }
   // Idle: how far a planted sole wanders.
   const a = []; for (let i = 0; i < 40; i++) {at(h, 'idle', i / 40 * c.acts.idle.getClip().duration); a.push(verts(h, sole.filter((_, j) => j % 9 === 0)))} let w = 0; for (let j = 0; j < a[0].length; j++) for (const f of a) w = Math.max(w, Math.hypot(f[j].x - a[0][j].x, f[j].z - a[0][j].z)); o.idleWander = +w.toFixed(3);
   for (const k of ['idle', 'walk', 'run', 'chop', 'swing', 'slash', 'shoot', 'cast']) {const f = c.acts[k]; if (!f) continue; const S = o.sockets[k] = []; for (let i = 0; i < 30; i++) {at(h, k, i / 29 * f.getClip().duration); const g = id => {const w = c.socket(id), P = w.getWorldPosition(new T.Vector3()), Q = w.getWorldQuaternion(new T.Quaternion()); return [...P.toArray(), ...Q.toArray()]}; S.push({R: g('hand_R'), L: g('hand_L'), H: g('head'), B: g('back')})}}
   L.s.remove(h);
  }
  return out;
 });
 const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]), ang = (a, b) => 2 * Math.acos(Math.min(1, Math.abs(a[3] * b[3] + a[4] * b[4] + a[5] * b[5] + a[6] * b[6]))) * 57.3, avg = x => x.reduce((s, y) => s + y, 0) / x.length;
 const sock = {}; for (const n of ALL.split(',').filter(n => n !== 'own5k')) {sock[n] = {}; for (const s of ['R', 'L', 'H', 'B']) {const d = [], g = []; for (const k in res.own5k.sockets) if (res[n].sockets[k]) res.own5k.sockets[k].forEach((x, i) => {d.push(dist(x[s], res[n].sockets[k][i][s])); g.push(ang(x[s], res[n].sockets[k][i][s]))}); sock[n][s] = {cm: +(100 * avg(d)).toFixed(1), deg: +avg(g).toFixed(1)}}}
 const hands = {}; for (const n in res) {hands[n] = Object.fromEntries(['chop', 'shoot'].filter(k => res[n].sockets[k]).map(k => [k, res[n].sockets[k].filter((_, i) => i % 5 === 0).map(x => +dist(x.R, x.L).toFixed(2))])); delete res[n].sockets}
 const o = {bodies: res, socketDifferenceFrom5k: sock, handSeparation: hands}; await writeFile(OUT + 'measure.json', JSON.stringify(o, null, 1)); console.log(JSON.stringify(o)); await b.close();
}

if (mode === 'grip') {
 const b = await launch(), p = await go(b, ALL + ',male', 1600, 460);
 const res = await p.evaluate(async () => {
  const {T, names, make, at, verts, restOf, labGrip} = L, out = {};
  // The hand's shape round a line along the haft through point (x, y) of the grip frame.
  const probe = (tris, x, y) => {let hit = 0, near = 9; for (let k = 0; k < 36; k++) {const a = k / 36 * 6.2832, dx = Math.cos(a), dy = Math.sin(a); let best = 9; for (const [A, B] of tris) {const ex = B[0] - A[0], ey = B[1] - A[1], d = dx * ey - dy * ex; if (Math.abs(d) < 1e-9) continue; const u = ((A[0] - x) * ey - (A[1] - y) * ex) / d, w = ((A[0] - x) * dy - (A[1] - y) * dx) / d; if (u > 0 && w >= 0 && w <= 1 && u < best) best = u} if (best < .06) hit++; near = Math.min(near, best)} return {enclosed: hit / 36, radius: near}};
  for (const n of names) {
   const h = make(n), c = h.userData.body; h.updateMatrixWorld(true); restOf(h); out[n] = {}; const G = c.socket('hand_R');
   const idx = c.body.geometry.index.array, si = c.body.geometry.attributes.skinIndex, sw = c.body.geometry.attributes.skinWeight, bn = c.body.skeleton.bones.map(x => x.name), isH = i => {let s = 0; for (let k = 0; k < 4; k++) if (/hand_R|RightHand/.test(bn[si.getComponent(i, k)])) s += sw.getComponent(i, k); return s > .4};
   const T3 = []; for (let i = 0; i < idx.length; i += 3) if (isH(idx[i]) && isH(idx[i + 1]) && isH(idx[i + 2])) T3.push([idx[i], idx[i + 1], idx[i + 2]]);
   const uniq = [...new Set(T3.flat())];
   const slice = () => {at(h, 'idle', 0, 1); const P = new Map(verts(h, uniq).map((v, i) => [uniq[i], G.worldToLocal(v)])), segs = []; segs.mid = []; for (const z of [-.02, 0, .02]) for (const t of T3) {const q = t.map(i => P.get(i)), pts = []; for (let k = 0; k < 3; k++) {const A = q[k], B = q[(k + 1) % 3]; if ((A.z - z) * (B.z - z) < 0) {const u = (z - A.z) / (B.z - A.z); pts.push([A.x + (B.x - A.x) * u, A.y + (B.y - A.y) * u])}} if (pts.length === 2) {segs.push(pts); if (!z) segs.mid.push(pts)}} return segs};
   const best = S => {let b = null; for (let x = -.08; x <= .1; x += .004) for (let y = -.12; y <= .06; y += .004) {const r = probe(S, x, y); if (r.enclosed <= .6 || r.radius <= (b?.radius || .006)) continue; let cr = 0; for (const [A, B] of S.mid) if ((A[1] - y) * (B[1] - y) < 0 && A[0] + (B[0] - A[0]) * (y - A[1]) / (B[1] - A[1]) > x) cr++; if (cr % 2 === 0) b = {x: +x.toFixed(3), y: +y.toFixed(3), ...r}} return b};
   const orig = c.acts.grip_R.getClip().clone(); let S = slice(); out[n].shipped = {atSocket: probe(S, 0, 0), bestHole: best(S)};
   for (const f of [0, .15, .3, .45, .6]) {c.acts.grip_R.stop(); const a = c.mixer.clipAction(orig.clone()); c.acts.grip_R = a; labGrip(h, f); S = slice(); const bh = best(S); out[n]['curl ' + f] = {atSocket: probe(S, 0, 0), bestHole: bh}}
   L.s.remove(h);
  }
  return out;
 });
 await writeFile(OUT + 'grip.json', JSON.stringify(res, null, 1)); for (const n in res) for (const k in res[n]) console.log(n, k, JSON.stringify(res[n][k])); await b.close();
}
export {go, launch, BASE, OUT, mode, srv, ALL};
if (['measure', 'grip'].includes(mode)) srv.close();

// Bodies with the lab grip: the fist part closed, the haft moved to the hand's own opening.
const FIT = {own5k: [.3, .044, -.016], own10k: [.3, .04, -.02], tripo5k: [.15, .06, 0], male: null};
const stage = (p, fit) => p.evaluate(FIT => {
 const rnd = Math.random; Math.random = () => 0;   // every body starts its stride together
 L.bodies = L.names.map((n, i) => {const x = (i - (L.names.length - 1) / 2) * 1.75, h = L.make(n, x); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); if (FIT?.[n] && !h.userData.body.meta.labHaft && L.names.includes('own10k')) L.labGrip(h, FIT[n][0]); L.label(L.LAB[n], x); return h}); Math.random = rnd;
 L.holdAll = id => L.bodies.forEach((h, i) => {if (!L.names.includes('own10k')) return L.hold(h, id); L.wield(h, id); const o = h.userData.wield.obj, f = FIT?.[L.names[i]]; if (o && f) o.position.set(f[1], f[2], 0)});
}, fit);
if (mode === 'grip-shots') {
 const b = await launch(), {writeFile: w} = await import('node:fs/promises');
 for (const [tag, fit] of [['shipped', null], ['lab', FIT]]) {
  const p = await go(b, ALL, 1500, 500); await stage(p, fit); await p.evaluate(() => {L.holdAll('crew_hatchet')}); await p.waitForTimeout(500);
  for (const [k, clip, t] of [['idle', 'idle', .5], ['chop', 'chop', 1.15]]) {
   // One close view per body, composed side by side.
   const url = await p.evaluate(([clip, t]) => {const c = document.createElement('canvas'); c.width = 1500; c.height = 500; const g = c.getContext('2d'); L.r.setSize(500, 500); L.cam.aspect = 1; for (const h of L.bodies) L.at(h, clip, t, 1); L.bodies.forEach((h, i) => {const q = h.userData.body.socket('hand_R').getWorldPosition(new L.T.Vector3()); view([q.x - .55, q.y + .12, q.z + .75], [q.x, q.y, q.z], 24); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, i * 500, 0)}); return c.toDataURL('image/png')}, [clip, t]);
   await w(OUT + `grip_${tag}_${k}.png`, Buffer.from(url.split(',')[1], 'base64'));
  }
  await p.close();
 }
 await b.close(); srv.close();
}
if (mode === 'film') {
 const b = await launch(), p = await go(b, ALL, 1500, 800); await stage(p, FIT);
 const data = await p.evaluate(async () => {
  const cap = document.createElement('div'); const cv = document.createElement('canvas'); cv.width = 1500; cv.height = 800; const g = cv.getContext('2d');
  const type = ['video/mp4;codecs=avc1.640028', 'video/mp4', 'video/webm;codecs=vp9'].find(t => MediaRecorder.isTypeSupported(t));
  const rec = new MediaRecorder(cv.captureStream(30), {mimeType: type, videoBitsPerSecond: 2.2e6}), parts = []; rec.ondataavailable = e => parts.push(e.data); const done = new Promise(r => rec.onstop = r);
  // [title, seconds, clip or speed, item, camera side]
  const S = [['Idle', 3, 'idle'], ['Walk, 3 m/s (game speed)', 5, 3], ['Run, 5.5 m/s (game speed)', 5, 5.5], ['Run from the side', 4, 5.5, '', 1], ['Woodcutting', 8, 'chop', 'crew_hatchet'], ...(L.names.includes('own10k') ? [] : [['Two-handed tool', 6, 'chop', 'long']]), ['One-hand swing', 4, 'swing', 'crew_hatchet'], ['Slash', 6.5, 'slash', 'crew_hatchet'], ['Slash from the side', 6.5, 'slash', 'crew_hatchet', 1], ...(L.names.every(n => L.bodies[0].userData.body.acts.bow) ? [['Bow', 8, 'bow', ''], ['Bow from the side', 8, 'bow', '', 1]] : [['Bow', 9, 'shoot', '']]), ['Cast', 5.4, 'cast', ''], ['Hit and fall', 3.2, 'fall', '']];
  const ms = L.bodies.map(() => ({v: 0, strike: -9, hurt: -9, defeat: -1, steps: 0}));
  rec.start(); let T0 = performance.now(), i = 0, last = T0, off = 0; L.holdAll('');
  await new Promise(end => {const f = now => {
   let [title, sec, what, item, side] = S[i], t = (now - T0) / 1000; const dt = Math.min(.05, (now - last) / 1000); last = now;
   if (t > sec) {i++; if (i >= S.length) return end(); T0 = now; L.holdAll(S[i][3] || ''); return requestAnimationFrame(f)}
   L.bodies.forEach((h, k) => {const c = h.userData.body; if (typeof what === 'number') c.drive(Object.assign(ms[k], {v: what}), what, now / 1000, dt); else {const d = c.acts[what].getClip().duration; L.at(h, what, what === 'fall' ? t : t % d, item === 'long' && c.acts.grip_L ? ['grip_R', 'grip_L'] : item ? 1 : 0); if (item === 'long' && c.meta.labHaft) L.reach(h, h.longtool, .3)}; h.rotation.y = side ? Math.PI / 2 : 0; const B = c.bones.hips; h.position.set(0, 0, 0); h.updateMatrixWorld(true); const w = B.getWorldPosition(new L.T.Vector3()), x = (k - (L.bodies.length - 1) / 2) * 1.6; h.position.set(typeof what === 'number' ? x : x - w.x, 0, typeof what === 'number' ? 0 : -w.z); h.updateMatrixWorld(true); L.bowProps(h, t % 2, what === 'bow')});
   if (typeof what === 'number') {off += what * dt / .5; side ? L.tex.offset.set(off % 1, 0) : L.tex.offset.set(0, off % 1)}
   side ? view([0, 1.3, 6.8], [0, 1.0, 0], 26) : view([-1.3, 1.5, 6.6], [0, 1.0, 0], 27);
   L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, 0, 0); g.font = '30px Arial'; g.fillStyle = '#f2ead8'; g.fillText(title, 24, 776); requestAnimationFrame(f)}; requestAnimationFrame(f)});
  rec.stop(); await done; const buf = new Uint8Array(await new Blob(parts).arrayBuffer()); let s = ''; for (let k = 0; k < buf.length; k += 32768) s += String.fromCharCode(...buf.subarray(k, k + 32768)); return {type, b: btoa(s)};
 });
 const f = OUT + 'rig_comparison.' + (data.type.includes('mp4') ? 'mp4' : 'webm'); await writeFile(f, Buffer.from(data.b, 'base64')); console.log(f, data.type, Math.round(data.b.length * .75 / 1024), 'KB'); await b.close(); srv.close();
}
if (mode === 'stills') {
 const b = await launch(), p = await go(b, ALL, 1500, 800); await stage(p, FIT); await p.evaluate(() => L.holdAll('crew_hatchet')); await p.waitForTimeout(400);
 for (const [k, t] of [['chop', 1.15], ['swing', .6], ['idle', .5]]) {await p.evaluate(([k, t]) => {L.bodies.forEach(h => L.at(h, k, t, 1)); view([-2.2, 1.55, 6.3], [0, 1.0, 0], 26); L.r.render(L.s, L.cam)}, [k, t]); await p.screenshot({path: OUT + `three_${k}.png`})}
 await b.close(); srv.close();
}
if (mode === 'crowd') {
 const out = {};
 for (const gpu of ['high-performance', 'low-power']) {
  const b = await launch({gpu, extra: ['--disable-gpu-vsync', '--disable-frame-rate-limit']});
  for (const n of ['own5k', 'own10k', 'tripo5k', 'male']) {
   const p = await go(b, n, 1600, 900);
   const res = await p.evaluate(async n => {
    const gl = L.r.getContext(), e = gl.getExtension('WEBGL_debug_renderer_info'), o = {gpu: gl.getParameter(e.UNMASKED_RENDERER_WEBGL), n: {}}, hs = [], px = new Uint8Array(4); Object.assign(L.sun.shadow.camera, {left: -14, right: 14, top: 14, bottom: -14}); L.sun.shadow.camera.updateProjectionMatrix(); L.sun.position.set(6, 14, 10);
    view([0, 9, 17], [0, .6, 0], 50); let t = 0; const med = a => a.sort((x, y) => x - y)[a.length >> 1];
    for (const N of [0, 25, 50, 100]) {
     while (hs.length < N) {const i = hs.length, h = L.make(n, (i % 10 - 4.5) * 1.5, (Math.floor(i / 10) - 4.5) * 1.5); h.m = {v: 0, strike: -9, hurt: -9, defeat: -1, steps: 0}; h.v = [0, 3, 5.5][i % 3]; hs.push(h)}
     const A = [], R = [], F = [];
     for (let f = 0; f < 150; f++) {t += 1 / 60; const a = performance.now(); for (const h of hs) h.userData.body.drive(h.m, h.v, t, 1 / 60); const b = performance.now(); L.r.render(L.s, L.cam); const c = performance.now(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const d = performance.now(); if (f > 50) {A.push(b - a); R.push(c - b); F.push(d - a)} if (f % 10 === 0) await new Promise(r => setTimeout(r))}
     o.n[N] = {anim: +med(A).toFixed(2), submit: +med(R).toFixed(2), frame: +med(F).toFixed(2), p95: +F[Math.floor(F.length * .95)].toFixed(2), tris: L.r.info.render.triangles, calls: L.r.info.render.calls};
    }
    return o;
   }, n);
   (out[gpu] ??= {})[n] = res; console.log(gpu, n, JSON.stringify(res)); await p.close();
  }
  await b.close();
 }
 await writeFile(OUT + 'crowd.json', JSON.stringify(out, null, 1)); srv.close();
}
// A T-posed drop-in clip (kit/chars/clips) through the shipped load-time retarget, against
// the same take keyed by the lab importer.
if (mode === 'dropin') {
 const b = await launch(), ctx = await b.newContext({viewport: {width: 1500, height: 700}}), p = await ctx.newPage(); const M = {attack: {file: 'male_swing_1h.glb', clip: 'swing_1h'}};
 p.on('console', m => m.type() !== 'log' && console.log('console', m.text().slice(0, 200)));
 await p.route('**/clips.json', r => r.fulfill({json: Object.fromEntries(ALL.split(',').flatMap(n => [[n, M], [`../../.work/char/${DIR}/` + n, M]]))}));
 await p.goto(BASE + `?d=${DIR}&n=` + ALL); await p.waitForFunction(() => window.ready); await stage(p, null);
 const res = await p.evaluate(() => {const o = {}, dir = (h, a, b) => {const B = h.userData.body.bones, w = n => B[n].getWorldPosition(new L.T.Vector3()); return w(b).sub(w(a)).normalize()}; L.bodies.forEach((h, i) => {const c = h.userData.body; if (!c.acts.attack || !c.acts.swing) return o[L.names[i]] = Object.keys(c.acts); const D = c.acts.swing.getClip().duration, r = {}; for (const [k, a, b2] of [['upper arm', 'upperarm_R', 'forearm_R'], ['forearm', 'forearm_R', 'hand_R'], ['thigh', 'thigh_R', 'shin_R']]) {let s = 0; for (let f = 0; f < 30; f++) {const t = f / 30 * D; L.at(h, 'swing', t); const x = dir(h, a, b2); L.at(h, 'attack', t); s += x.angleTo(dir(h, a, b2)) * 57.3} r[k] = Math.round(s / 30)} o[L.names[i]] = r}); return o});
 console.log(JSON.stringify(res)); await writeFile(OUT + 'dropin.json', JSON.stringify(res));
 for (const k of ['swing', 'attack']) {await p.evaluate(k => {L.bodies.forEach(h => L.at(h, k, .6)); view([-2.2, 1.55, 6.3], [0, 1, 0], 26); L.r.render(L.s, L.cam)}, k); await p.screenshot({path: OUT + `dropin_${k}.png`})}
 await b.close(); srv.close();
}

// Hands: relaxed, fist, one-handed and two-handed, close up from two sides.
if (mode === 'hands') {
 const b = await launch(), p = await go(b, ALL, 1200, 800);
 const res = await p.evaluate(async () => {
  const {T, names, make, at, prep, hold, reach, r, s, cam} = L, S = 330, V = [[0, .1, .9], [.85, -.1, .3]], cases = [['relaxed', '', 0, 'rest', 0], ['fist', '', ['fist_R', 'fist_L'], 'rest', 0], ['one-handed', 'crew_hatchet', 1, 'rest', 0], ['two-handed', 'long', ['grip_R', 'grip_L'], 'chop', 1.0]];
  const c = document.createElement('canvas'); c.width = S * 9 + 130; c.height = S * names.length + 40; const g = c.getContext('2d'); g.fillStyle = '#18181b'; g.fillRect(0, 0, c.width, c.height); g.font = '22px Arial'; r.setSize(S, S); cam.aspect = 1; const out = {};
  for (const [i, n] of names.entries()) {
   const h = make(n); h.updateMatrixWorld(true); prep(h); g.fillStyle = '#eee'; (L.LAB[n] || n).split(', ').forEach((x, k) => g.fillText(x, 8, 40 + S * i + 150 + 28 * k)); let X = 130;
   for (const [lab, item, hd, clip, t] of cases) {
    const o = hold(h, item), k = hd && hd !== 1 && !h.userData.body.acts[hd[0]] ? 1 : hd; at(h, clip, t, k); let gap = null; if (item === 'long') {const e = L.haftOf(o), w = h.userData.body.bones.socket_hand_L.getWorldPosition(new T.Vector3()).sub(e.p), sl = w.dot(e.d); gap = {before: w.clone().addScaledVector(e.d, -sl).length(), along: sl}; if (h.userData.body.meta.labHaft) gap.after = reach(h, o, Math.sign(sl) * Math.min(.36, Math.max(.16, Math.abs(sl))))}
    const q = h.userData.body.socket('hand_R').getWorldPosition(new T.Vector3());
    for (const v of V) {view([q.x + v[0], q.y + v[1], q.z + v[2]], [q.x, q.y, q.z], 17); cam.near = item === 'long' ? .1 : .72; cam.updateProjectionMatrix(); r.render(s, cam); g.drawImage(r.domElement, X, 40 + S * i); if (!i) {g.fillStyle = '#eee'; g.fillText(lab, X + 6, 28)} X += S}
    if (item === 'long') {const m = h.userData.body.bones.hand_L.getWorldPosition(new T.Vector3()).add(q).multiplyScalar(.5); view([m.x + .5, m.y + .5, m.z + 1.9], [m.x, m.y, m.z], 30); cam.near = .1; cam.updateProjectionMatrix(); r.render(s, cam); g.drawImage(r.domElement, X, 40 + S * i); (out[n] ??= {}).leftHandToHaft = gap}
   }
   s.remove(h);
  }
  return {url: c.toDataURL('image/png'), out};
 });
 await writeFile(OUT + 'hands.png', Buffer.from(res.url.split(',')[1], 'base64')); console.log(JSON.stringify(res.out)); await b.close(); srv.close();
}

// Is a T-posed body's drop-in clip untouched by the change? Compares every key, shipped against patched.
if (mode === 'tpose') {
 const b = await launch(), got = {};
 for (const on of [false, true]) {PATCH = on; const p = await go(b, 'male,female'); got[on] = await p.evaluate(() => Object.fromEntries(L.names.map(n => {const a = L.make(n).userData.body.acts.attack?.getClip(); return [n, a ? a.tracks.map(t => [t.name, [...t.values]]) : null]}))); await p.close()}
 for (const n of ['male', 'female']) {const a = got[false][n], c = got[true][n]; let d = 0, k = 0; a?.forEach(([, v], i) => v.forEach((x, j) => {d = Math.max(d, Math.abs(x - c[i][1][j])); k++})); console.log(n, a ? `${a.length} tracks, ${k} values, largest difference ${d}` : 'no drop-in clip')}
 await b.close(); srv.close();
}
// A film strip of one clip: `strip --clip slash --item crew_hatchet --bodies ref5k`, with the
// left hand's distance to the haft at every step.
if (mode === 'strip') {
 const arg = k => {const i = process.argv.indexOf('--' + k); return i < 0 ? '' : process.argv[i + 1]}, b = await launch(), p = await go(b, ALL, 400, 520);
 const res = await p.evaluate(async ([clip, item, N]) => {
  const T = L.T, W = 300, H = 390, names = L.names, cv = document.createElement('canvas'); cv.width = W * N; cv.height = H * 2 * names.length; const g = cv.getContext('2d'), out = {}; L.r.setSize(W, H); L.cam.aspect = W / H; L.cam.updateProjectionMatrix();
  for (const [j, n] of names.entries()) {
   const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); const c = h.userData.body; if (!c.acts[clip]) {out[n] = 'no clip'; continue} const o = item ? L.hold(h, item) : null; await new Promise(r => setTimeout(r, 200)); const D = c.acts[clip].getClip().duration, rows = [];
   for (let i = 0; i < N; i++) {h.position.set(0, 0, 0); L.play ? L.play(h, clip, D * i / N, item, o) : L.at(h, clip, D * i / N, item ? 1 : 0); const w = c.bones.hips.getWorldPosition(new T.Vector3()); h.position.set(-w.x, 0, -w.z); h.updateMatrixWorld(true); L.bowProps(h, D * i / N, clip === 'bow'); const R = c.bones.socket_hand_R.getWorldPosition(new T.Vector3()), Q = c.bones.socket_hand_L.getWorldPosition(new T.Vector3()), row = {t: +(D * i / N).toFixed(2), hands: +(R.distanceTo(Q) * 100).toFixed(0)};
    if (o) {const e = L.haftOf(o), v = Q.clone().sub(e.p), s = v.dot(e.d); row.along = +(s * 100).toFixed(0); row.off = +(v.addScaledVector(e.d, -s).length() * 100).toFixed(1)} rows.push(row);
    for (const [k, eye] of [[0, [-1.2, 1.4, 4.6]], [1, [4.6, 1.4, .8]]]) {view(eye, [0, .95, 0], 26); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, i * W, (j * 2 + k) * H, W, H)} g.fillStyle = '#fff'; g.font = '18px Arial'; g.fillText(`${L.LAB[n] || n}  ${row.t}s`, i * W + 6, j * 2 * H + 20)}
   out[n] = rows; L.bowProps(h, 0, false); h.removeFromParent();
  }
  return {out, url: cv.toDataURL('image/jpeg', .85)};
 }, [arg('clip'), arg('item'), +(arg('n') || 10)]);
 await writeFile(OUT + `strip_${arg('clip')}.jpg`, Buffer.from(res.url.split(',')[1], 'base64')); for (const n in res.out) console.log(n, JSON.stringify(res.out[n])); await b.close(); srv.close();
}
// Close views of the hands at given moments of a clip: `near --clip slash --item crew_hatchet --at 1.5,2,2.6`.
if (mode === 'near') {
 const arg = k => {const i = process.argv.indexOf('--' + k); return i < 0 ? '' : process.argv[i + 1]}, b = await launch(), p = await go(b, ALL, 400, 520);
 const url = await p.evaluate(async ([clip, item, at]) => {
  const T = L.T, W = 420, ts = at.split(',').map(Number), cv = document.createElement('canvas'); cv.width = W * ts.length * 2; cv.height = W * L.names.length; const g = cv.getContext('2d'); L.r.setSize(W, W); L.cam.aspect = 1; L.cam.updateProjectionMatrix();
  for (const [j, n] of L.names.entries()) {
   const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); const c = h.userData.body; if (item) L.hold(h, item); await new Promise(r => setTimeout(r, 200)); let i = 0;
   for (const t of ts) {L.at(h, clip, t, item ? 1 : 0); L.bowProps(h, t, clip === 'bow'); const m = c.bones.socket_hand_R.getWorldPosition(new T.Vector3()).lerp(c.bones.socket_hand_L.getWorldPosition(new T.Vector3()), .5);
    for (const e of [[-.5, .25, 1.4], [1.5, .2, .3]]) {view([m.x + e[0], m.y + e[1], m.z + e[2]], [m.x, m.y, m.z], clip === 'bow' ? 34 : 19); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, i * W, j * W); g.fillStyle = '#fff'; g.font = '18px Arial'; g.fillText(`${L.LAB[n] || n}  ${t}s`, i * W + 6, j * W + 20); i++}}
   L.bowProps(h, 0, false); h.removeFromParent();
  }
  return cv.toDataURL('image/jpeg', .88);
 }, [arg('clip'), arg('item'), arg('at')]);
 await writeFile(OUT + `near_${arg('clip')}.jpg`, Buffer.from(url.split(',')[1], 'base64')); await b.close(); srv.close();
}
// Handling families: `moves --set slash_1h:sword,block:sword+shield,walk+carry_2h:axe --bodies ref5k --out name`.
// Two views of each clip, evenly spaced. `+` before the colon lays a carry pose over a walk; `glb:` items load models.
if (mode === 'moves') {
 const b = await launch(), p = await go(b, ALL, 400, 400), N = +arg('--n', 8);
 for (const n of arg('--bodies', 'ref5k').split(',')) {
  const url = await p.evaluate(async ([n, set, N]) => {
   const T = L.T, W = 250, H = 300, C = set.split(','), cv = document.createElement('canvas'); cv.width = W * N; cv.height = H * 2 * C.length; const g = cv.getContext('2d'); L.r.setSize(W, H); L.cam.aspect = W / H; const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); L.seats(h); const c = h.userData.body;
   for (const [j, e] of C.entries()) {
    const k = e.indexOf(':'), ns = e.slice(0, k).split('+'), [R, Lh] = e.slice(k + 1).split('+'); await L.equip(h, R === '-' ? '' : R, Lh); const D = c.acts[ns[0]].getClip().duration;
    for (let i = 0; i < N; i++) {const t = D * i / (N - 1) * .999; h.position.set(0, 0, 0); L.pose(h, ns.map(x => [x, t])); if (ns[0] === 'walk' || ns[0] === 'run') {const w = c.bones.hips.getWorldPosition(new T.Vector3()); h.position.set(-w.x, 0, -w.z); h.updateMatrixWorld(true)}
     for (const [q, eye] of [[0, [-2.6, 1.7, 4.2]], [1, [4.9, 1.4, .8]]]) {view(eye, [0, 1.0, .1], 28); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, i * W, (j * 2 + q) * H)} g.fillStyle = '#fff'; g.font = '15px Arial'; g.fillText(`${i ? '' : e + '  '}${t.toFixed(2)}s`, i * W + 6, j * 2 * H + 18)}
   }
   h.removeFromParent(); return cv.toDataURL('image/jpeg', .86);
  }, [n, arg('--set', ''), N]);
  await writeFile(OUT + `moves_${arg('--out', 'x')}_${n}.jpg`, Buffer.from(url.split(',')[1], 'base64')); console.log('wrote', n);
 }
 await b.close(); srv.close();
}
// Items in the hands, close: `fit --set ready_1h@0:item,block@.3:-+shield --bodies ref5k,reff5k2 --out name`.
// Four views per pose; also how deep the item goes into the body's skin away from the hands.
if (mode === 'fit') {
 const b = await launch(), p = await go(b, ALL, 400, 400);
 for (const n of arg('--bodies', 'ref5k').split(',')) {
  const res = await p.evaluate(async ([n, set]) => {
   const T = L.T, W = 420, C = set.split(','), cv = document.createElement('canvas'); cv.width = W * 4; cv.height = W * C.length; const g = cv.getContext('2d'); L.r.setSize(W, W); L.cam.aspect = 1; const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); L.seats(h); const c = h.userData.body, out = {}, V = () => new T.Vector3();
   for (const [j, e] of C.entries()) {
    const k = e.indexOf(':'), [clips, at] = e.slice(0, k).split('@'), [R, Lh] = e.slice(k + 1).split('+'); await L.equip(h, R === '-' ? '' : R, Lh); L.pose(h, clips.split('+').map(x => [x, +at])); const bowed = clips === 'bow' ? L.drawBow(h, +at) : null;
    const a = c.bones.socket_hand_R.getWorldPosition(V()), l = c.bones.socket_hand_L.getWorldPosition(V()), m = R === '-' ? l : Lh ? l : a.clone();
    // Body points inside the item's own volume, hands left out: cast from each skin point, odd crossings mean inside.
    const M = c.body, idx = [...Array(M.geometry.attributes.position.count).keys()], P = L.verts(h, idx), rc = new T.Raycaster(), items = h.items.flatMap(o => {const x = []; o.traverse(q => {if (q.isMesh) {q.material.side = T.DoubleSide; x.push(q)}}); return x}), bx = new T.Box3(); let inside = 0; for (const it of items) bx.expandByObject(it);
    const seen = new Set(); for (const v of P) {if (!bx.containsPoint(v) || v.distanceTo(a) < .13 || v.distanceTo(l) < .13) continue; const key = v.toArray().map(x => x.toFixed(4)).join(); if (seen.has(key)) continue; seen.add(key); let odd = 0; for (const d of [[1, .013, .021], [.017, 1, .011], [.019, .023, 1]]) {rc.set(v, new T.Vector3(...d).normalize()); for (const it of items) odd += rc.intersectObject(it, false).length % 2} if (odd >= 2) inside++}
    // And the other way round: item points inside the body, away from the gripping hands.
    let deep = 0; const mt = M.material; M.material = new T.MeshBasicMaterial({side: T.DoubleSide}); M.skeleton.update(); M.computeBoundingSphere(); M.computeBoundingBox();
    const pt = V(); for (const it of items) {const A = it.geometry.attributes.position, st = Math.max(1, Math.floor(A.count / 400)); for (let i = 0; i < A.count; i += st) {pt.fromBufferAttribute(A, i); it.localToWorld(pt); if (pt.distanceTo(a) < .1 || pt.distanceTo(l) < .1) continue; let odd = 0; for (const d of [[1, .013, .021], [.017, 1, .011], [.019, .023, 1]]) {rc.set(pt, new T.Vector3(...d).normalize()); odd += rc.intersectObject(M, false).length % 2} if (odd >= 2) deep++}} M.material = mt;
    // Where the forearm runs in the item's own axes, and how far the knuckles reach (shields).
    const loc = v => h.items[0].worldToLocal(v.clone()).toArray().map(x => +x.toFixed(3)), hz = Lh ? Math.max(...P.filter(v => v.distanceTo(l) < .11).map(v => h.items[0].worldToLocal(v.clone()).z)) : 0;
    out[clips + '@' + at + ' ' + e.slice(k + 1).replace(/glb:[^+]*[/]/g, '').replace(/[.]glb/g, '')] = {skinInItem: inside, itemInBody: deep, ...bowed, ...(Lh ? {elbow: loc(c.bones.forearm_L.getWorldPosition(V())), wrist: loc(c.bones.hand_L.getWorldPosition(V())), handFrontZ: +hz.toFixed(3)} : {})};
    for (const [q, d, f] of [[0, [-1, .3, 1.6], 17], [1, [1.7, .2, .5], 17], [2, [.2, .5, -1.8], 17], [3, [-.9, .4, 2.6], 38]]) {view([m.x + d[0], m.y + d[1], m.z + d[2]], [m.x, m.y, m.z], f); L.cam.near = .05; L.cam.updateProjectionMatrix(); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, q * W, j * W)} g.fillStyle = '#fff'; g.font = '16px Arial'; g.fillText(`${L.LAB[n]}  ${clips} ${at}s`, 8, j * W + 20);
   }
   h.removeFromParent(); return {url: cv.toDataURL('image/jpeg', .87), out};
  }, [n, arg('--set', '')]);
  await writeFile(OUT + `fit_${arg('--out', 'x')}_${n}.jpg`, Buffer.from(res.url.split(',')[1], 'base64')); console.log(n, JSON.stringify(res.out));
 }
 await b.close(); srv.close();
}
// Every delivered item of a kind through its own stance and strikes: `batch --kinds sword,hatchet --bodies ref5k --out name`.
// One row per item: the ready stance, the strike and the hand close up; overlaps [skin in item, item in body] per pose.
if (mode === 'batch') {
 const {readdirSync} = await import('node:fs'), dir = 'research/asset_production/models/glb/';
 const POSES = {sword: ['ready_1h@0', 'slash_1h@.33', 'slash_1h@.5', 'slash_1h@.7'], dagger: ['ready_dagger@0', 'stab@.2', 'stab@.36'], hatchet: ['ready_1h@0', 'impact_1h@.36', 'impact_1h@.56'], mace: ['ready_1h@0', 'impact_1h@.36', 'impact_1h@.56'], pickaxe: ['ready_pick@0', 'walk+carry_pick@.3', 'run+carry_pick@.1', 'mine@.46', 'mine@.72'], battleaxe: ['ready_2h@0', 'impact_2h@.48', 'impact_2h@.76'], warhammer: ['ready_2h@0', 'impact_2h@.48', 'impact_2h@.76'], greatsword: ['ready_great@0', 'slash_2h@.44', 'slash_2h@.66', 'slash_2h@.84'], polearm: ['ready_spear@0', 'thrust@.3', 'thrust@.52'], spear: ['ready_spear@0', 'thrust@.3', 'thrust@.52'], staff: ['ready_staff@0', 'cast_staff@.42', 'cast_staff@.72'], crossbow: ['ready_xbow@0', 'crossbow@.5'], bow: ['bow@.5', 'bow@1.15', 'bow@1.3'], shield: ['ready_shield@0', 'block@.2']};
 const kinds = arg('--kinds', '').split(','), files = readdirSync(dir).filter(f => f.endsWith('.glb') && new RegExp(arg('--only', '.')).test(f) && kinds.includes(f.replace('.glb', '').split('_').pop())), b = await launch(), p = await go(b, ALL, 300, 300);
 for (const n of arg('--bodies', 'ref5k').split(',')) {
  const res = await p.evaluate(async ([n, list]) => {
   const T = L.T, W = 250, cv = document.createElement('canvas'), cols = 3, per = Math.ceil(list.length / 2); cv.width = W * cols * 2; cv.height = W * per; const g = cv.getContext('2d'); L.r.setSize(W, W); L.cam.aspect = 1; const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); L.seats(h); const c = h.userData.body, out = {}, V = () => new T.Vector3();
   for (const [j, [id, url, kind, poses]] of list.entries()) {
    const left = kind === 'shield' || kind === 'bow', x0 = (j >= per ? cols : 0) * W, y0 = (j % per) * W; await L.equip(h, left ? '' : url, left ? url : ''); const row = [];
    let tris = 0; h.items[0].traverse(m => {if (m.isMesh) tris += (m.geometry.index?.count ?? m.geometry.attributes.position.count) / 3});
    for (const [k, e] of poses.entries()) {const [clip, at] = e.split('@'); L.pose(h, clip.split('+').map(x => [x, +at])); if (kind === 'bow') L.drawBow(h, +at); const a = c.bones.socket_hand_R.getWorldPosition(V()), l = c.bones.socket_hand_L.getWorldPosition(V()); row.push(L.overlap(h, a, l).join('/'));
     const shot = (cx, d, f, m) => {view([m.x + d[0], m.y + d[1], m.z + d[2]], [m.x, m.y, m.z], f); L.cam.near = .05; L.cam.updateProjectionMatrix(); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, x0 + cx * W, y0)};
     if (k === 0) shot(0, [-1.6, .5, 4.2], 27, new T.Vector3(0, .98, 0)); if (k === poses.length - 1 || (kind.includes('sword') && k === 2)) {shot(1, [-2.4, .5, 3.8], 30, new T.Vector3(0, .95, .15)); shot(2, left ? [1.5, .4, -.6] : [-1.0, .35, 1.4], 17, left ? l : a)}}
    out[id] = {tris, 'skin/item': row.join(' ')}; g.fillStyle = '#fff'; g.font = '14px Arial'; g.fillText(id, x0 + 6, y0 + 16);
   }
   h.removeFromParent(); return {url: cv.toDataURL('image/jpeg', .86), out};
  }, [n, files.map(f => {const k = f.replace('.glb', '').split('_').pop(); return [f.replace('.glb', ''), 'glb:/' + dir + f, k, POSES[k]]})]);
  await writeFile(OUT + `batch_${arg('--out', 'x')}_${n}.jpg`, Buffer.from(res.url.split(',')[1], 'base64')); for (const [k, v] of Object.entries(res.out)) console.log(n, k, JSON.stringify(v));
 }
 await b.close(); srv.close();
}
// Worn pieces: `worn --wear base_torso,base_legs,hair_tousled --set rest@0,run@.2,impact_2h@.48 --bodies ref5k --out name`. {sex} files are chosen by body.
if (mode === 'worn') {
 const b = await launch(), p = await go(b, ALL, 420, 420), G = '/research/asset_production/models/glb/';
 for (const n of arg('--bodies', 'ref5k').split(',')) {
  const sex = n.includes('reff') ? '_female' : '_male', urls = arg('--wear', '').split(',').map(x => G + x + sex + '.glb');
  const res = await p.evaluate(async ([n, urls, set, head, fwd, zoom, hold, light, look]) => {
   const T = L.T, W = 400, C = set.split(','), cv = document.createElement('canvas'); cv.width = W * 4; cv.height = W * C.length; const g = cv.getContext('2d'); L.r.setSize(W, W); L.cam.aspect = 1; const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); L.seats(h);
   h.headFwd = fwd; const out = {lost: await L.wear(h, urls)}; out.cover = L.cover(h, true); if (look === 'noshadow') L.sun.castShadow = false; if (look === 'flat') h.worn.forEach((o, i) => {o.material = new T.MeshNormalMaterial({side: T.DoubleSide}); if (o.name.includes('torso') || o.name.includes('legs')) o.material = new T.ShaderMaterial({side: T.DoubleSide, vertexShader: `#include <common>\n#include <skinning_pars_vertex>\nvoid main(){\n#include <beginnormal_vertex>\n#include <skinbase_vertex>\n#include <begin_vertex>\n#include <skinning_vertex>\ngl_Position = projectionMatrix * modelViewMatrix * vec4(transformed, 1.);}`, fragmentShader: `void main(){gl_FragColor = gl_FrontFacing ? vec4(.55,.6,.65,1.) : vec4(1.,.1,.1,1.);}`})}); out.boxes = h.worn.map(o => o.name + ' ' + new T.Box3().setFromObject(o, true).getSize(new T.Vector3()).toArray().map(x => x.toFixed(2)));
   for (const [j, e] of C.entries()) {const [clips, at] = e.split('@'); if (hold) {const [R, Lf] = (hold.split(',')[j] ?? hold.split(',')[0]).split('+'); await L.equip(h, R ? 'glb:/research/asset_production/models/glb/' + R + '.glb' : '', Lf ? 'glb:/research/asset_production/models/glb/' + Lf + '.glb' : '')} L.r.toneMappingExposure = light; if (clips === 'rest') {const c = h.userData.body; for (const [k, q] of Object.entries(c.bind)) c.bones[k].quaternion.copy(q); h.updateMatrixWorld(true)} else L.pose(h, clips.split('+').map(x => [x, +at])); out[e] = L.poke(h);
    const c = h.userData.body.bones, hd = c.head.getWorldPosition(new T.Vector3()), m = head ? hd.clone().add(new T.Vector3(0, .06, 0)) : new T.Vector3(hd.x * .6, .92, hd.z * .6), V = head ? [[-.9, .15, 1.6], [1.7, .1, .1], [.5, .3, -1.7], [0, 1.6, .9]] : [[-1.7, .5, 3.4], [3.6, .4, .5], [1.2, .6, -3.6], [-3, 1.4, 1.4]];
    if (zoom) {const [k, up] = {chest: ['chest', .1], hips: ['hips', -.12], feet: ['shin_L', -.15]}[zoom]; m.copy(c[k].getWorldPosition(new T.Vector3())); m.y += up; V.splice(0, 4, [-1.5, .5, 2], [1.7, .4, 1.8], [2.4, .3, -.5], [-1, .7, -2.2])}
    for (const [q, d] of V.entries()) {view([m.x + d[0], m.y + d[1], m.z + d[2]], [m.x, m.y, m.z], head ? 15 : zoom ? 19 : 30); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, q * W, j * W)} g.fillStyle = '#fff'; g.font = '16px Arial'; g.fillText(`${L.LAB[n]}  ${e}s`, 8, j * W + 20);
   }
   h.removeFromParent(); return {url: cv.toDataURL('image/jpeg', .87), out};
  }, [n, urls, arg('--set', 'rest@0'), process.argv.includes('--head'), +arg('--headfwd', 0), arg('--zoom', ''), arg('--hold', ''), +arg('--light', 1), arg('--look', '')]);
  await writeFile(OUT + `worn_${arg('--out', 'x')}_${n}.jpg`, Buffer.from(res.url.split(',')[1], 'base64')); console.log(n, JSON.stringify(res.out));
 }
 await b.close(); srv.close();
}
// Crowd cost of a full iron set and a sword: bare, five separate pieces, and the pieces merged into one mesh. `gear --gpu high-performance|low-power`.
if (mode === 'gear') {
 const gpu = arg('--gpu', 'high-performance'), b = await launch({gpu, extra: ['--disable-gpu-vsync', '--disable-frame-rate-limit']}), n = arg('--bodies', 'ref5k'), sex = n.includes('reff') ? '_female' : '_male', G = '/research/asset_production/models/glb/', urls = ['iron_head', 'iron_torso', 'iron_legs', 'iron_feet', 'iron_hands'].map(x => G + x + sex + '.glb');
 for (const kind of ['bare', 'pieces', 'merged']) {
  const p = await go(b, n, 1600, 900), res = await p.evaluate(async ([n, kind, urls, sword]) => {
   const T = L.T, gl = L.r.getContext(), e = gl.getExtension('WEBGL_debug_renderer_info'), o = {gpu: gl.getParameter(e.UNMASKED_RENDERER_WEBGL).slice(0, 60)}, hs = [], px = new Uint8Array(4), med = a => a.sort((x, y) => x - y)[a.length >> 1]; let t = 0, skinGeo, wornGeo;
   Object.assign(L.sun.shadow.camera, {left: -14, right: 14, top: 14, bottom: -14}); L.sun.shadow.camera.updateProjectionMatrix(); L.sun.position.set(6, 14, 10); view([0, 9, 17], [0, .6, 0], 50);
   for (const N of [1, 25, 50, 100]) {
    while (hs.length < N) {const i = hs.length, h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); L.seats(h);
     if (kind !== 'bare') {await L.wear(h, urls); const M = h.userData.body.body; if (!skinGeo) {L.cover(h, true); skinGeo = M.geometry} else M.geometry = skinGeo; if (kind === 'merged') wornGeo = L.mergeWorn(h, wornGeo); await L.equip(h, sword, '')}
     h.position.set((i % 10 - 4.5) * 1.5, 0, (Math.floor(i / 10) - 4.5) * 1.5); h.m = {v: 0, strike: -9, hurt: -9, defeat: -1, steps: 0}; h.v = [0, 3, 5.5][i % 3]; hs.push(h)}
    const A = [], R = [], F = []; for (let f = 0; f < 110; f++) {t += 1 / 60; const a = performance.now(); for (const h of hs) h.userData.body.drive(h.m, h.v, t, 1 / 60); const b = performance.now(); L.r.render(L.s, L.cam); const c = performance.now(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const d = performance.now(); if (f > 30) {A.push(b - a); R.push(c - b); F.push(d - a)} if (f % 10 === 0) await new Promise(r => setTimeout(r))}
    o[N] = {anim: +med(A).toFixed(2), submit: +med(R).toFixed(2), frame: +med(F).toFixed(2), p95: +F[Math.floor(F.length * .95)].toFixed(2), tris: L.r.info.render.triangles, calls: L.r.info.render.calls};
   }
   return {o, url: L.r.domElement.toDataURL('image/jpeg', .8)};
  }, [n, kind, urls, 'glb:' + G + 'iron_sword.glb']);
  console.log(kind, JSON.stringify(res.o)); await writeFile(OUT + `gear_${kind}.jpg`, Buffer.from(res.url.split(',')[1], 'base64')); await p.close();
 }
 await b.close(); srv.close();
}
// Both bodies in a full set at the game's own default camera (58 degree lens, 7.5 m, 32 degrees down) and a closer look: `duo`.
if (mode === 'duo') {
 const b = await launch(), p = await go(b, 'ref5k,reff5k2', 1600, 900), G = '/research/asset_production/models/glb/';
 const url = await p.evaluate(async G => {
  const T = L.T, set = ['head', 'torso', 'legs', 'feet', 'hands'], cv = document.createElement('canvas'); cv.width = 1600; cv.height = 1800; const g = cv.getContext('2d'); L.r.toneMappingExposure = 1.7; L.r.setSize(1600, 900); L.cam.aspect = 1600 / 900;
  for (const [i, [n, s]] of [['ref5k', 'male'], ['reff5k2', 'female']].entries()) {const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); L.seats(h); await L.wear(h, set.map(x => `${G}iron_${x}_${s}.glb`)); L.cover(h, true); await L.equip(h, `glb:${G}iron_sword.glb`, `glb:${G}iron_shield.glb`); L.pose(h, [['ready_shield', 0]]); h.position.set(i ? .75 : -.75, 0, 0); h.rotation.y = i ? -.25 : .2; h.updateMatrixWorld(true)}
  for (const [k, [d, deg, y]] of [[7.5, 32, 1.17], [3.6, 14, 1]].entries()) {const a = deg * Math.PI / 180, w = .25; view([Math.sin(w) * Math.cos(a) * d, y + Math.sin(a) * d, Math.cos(w) * Math.cos(a) * d], [0, y, 0], k ? 40 : 58); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, 0, k * 900)}
  return cv.toDataURL('image/jpeg', .9);
 }, G);
 await writeFile(OUT + 'duo.jpg', Buffer.from(url.split(',')[1], 'base64')); await b.close(); srv.close();
}
// Every hairstyle or beard on its head: `hair --bodies ref5k --only "^hair_" --out name`. Six views a style; `sunk` is the share of hair points inside the body
// at rest and in each move (roots are always sunk a little, so read the change), `through` the skin points outside the hair.
if (mode === 'hair') {
 const {readdirSync} = await import('node:fs'), dir = 'research/asset_production/models/glb/', b = await launch(), p = await go(b, ALL, 260, 260);
 for (const n of arg('--bodies', 'ref5k').split(',')) {
  const sex = n.includes('reff') ? '_female.glb' : '_male.glb', part = +arg('--part', 0), files = readdirSync(dir).filter(f => f.endsWith(sex) && new RegExp(arg('--only', '^(hair|beard)_')).test(f)).filter((f, i) => !arg('--of') || i % +arg('--of') === part);
  const res = await p.evaluate(async ([n, files, dir, also, turn, nod]) => {
   const T = L.T, W = 240, cv = document.createElement('canvas'), C = 6, per = Math.ceil(files.length / 2); cv.width = W * C * 2; cv.height = W * per; const g = cv.getContext('2d'), out = {}; L.r.setSize(W, W); L.cam.aspect = 1; L.r.toneMappingExposure = 1.8; const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); L.seats(h);
   // One frozen copy of the head and shoulders per pose: every style is measured against the same five.
   const hip0 = h.userData.body.bones.hips.position.clone(); const frozen = {}, dirs = [[1, .013, .021], [.017, 1, .011], [.019, .023, 1]].map(d => new T.Vector3(...d).normalize()), rc = new T.Raycaster(), freeze = key => {if (frozen[key]) return frozen[key]; const M = h.userData.body.body, I = M.geometry.index, m = h.userData.body.bones.head.getWorldPosition(new T.Vector3()), v = L.verts(h, [...Array(M.geometry.attributes.position.count).keys()]), pos = []; for (let f = 0; f < I.count; f += 3) {const t = [0, 1, 2].map(k => v[I.getX(f + k)]); if (t.some(q => q.distanceTo(m) < .45)) for (const q of t) pos.push(q.x, q.y, q.z)} const G = new T.BufferGeometry(); G.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); return frozen[key] = new T.Mesh(G, new T.MeshBasicMaterial({side: T.DoubleSide}))};
   const sunkOf = (o, key) => {const B = freeze(key), A = o.geometry.attributes.position, st = Math.max(1, Math.floor(A.count / 150)), q = new T.Vector3(); let k = 0, all = 0; for (let i = 0; i < A.count; i += st) {all++; o.localToWorld(q.fromBufferAttribute(A, i)); let odd = 0; for (const d of dirs) {rc.set(q, d); odd += new Set(rc.intersectObject(B, false).map(x => x.distance.toFixed(5))).size % 2} if (odd >= 2) k++} return Math.round(k / all * 100)};
   for (const [j, f] of files.entries()) {
    const c = h.userData.body, x0 = (j >= per ? C : 0) * W, y0 = (j % per) * W, bind = () => {for (const [k, q] of Object.entries(c.bind)) c.bones[k].quaternion.copy(q); for (const a of c.mixer._actions) a.setEffectiveWeight(0); c.bones.hips.position.copy(hip0); h.updateMatrixWorld(true)}; bind(); await L.wear(h, ['/' + dir + f, ...also.map(a => '/' + dir + a)]); if (also.some(a => /_torso_/.test(a))) L.cover(h, true); const o = h.worn[0], tris = (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3, row = [];
    const hd = () => c.bones.head.getWorldPosition(new T.Vector3()).add(new T.Vector3(0, .04, 0)), shot = (k, d, fov = 13) => {const m = hd(); view([m.x + d[0], m.y + d[1], m.z + d[2]], [m.x, m.y, m.z], fov); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, x0 + k * W, y0)};
    for (const [k, [clip, at]] of [['', 0], ['run', .2], ['bow', 1.1], ['impact_2h', .48], ['impact_2h', .76]].entries()) {if (clip) L.pose(h, [[clip, at]]); if ((turn || nod) && !k) {const q = new T.Quaternion().setFromEuler(new T.Euler(nod * Math.PI / 180, turn * Math.PI / 180, 0, 'YXZ')), P = c.bones.head.parent.getWorldQuaternion(new T.Quaternion()); c.bones.head.quaternion.premultiply(P.clone().invert().multiply(q).multiply(P)); h.updateMatrixWorld(true)} row.push(sunkOf(o, clip + at)); if (k === 0) {shot(0, [-1, .15, 1.9]); shot(1, [2.1, .1, .1]); shot(2, [.3, .3, -2.1], 15)} if (k === 1) shot(3, [1.7, .7, -1.2], 17); if (k === 2) shot(4, [1.2, .5, -1.7], 17); if (k === 3) shot(5, [-1.2, .5, -1.7], 17)}
    out[f.replace('.glb', '')] = {tris, sunk: row.join('/')}; g.fillStyle = '#fff'; g.font = '14px Arial'; g.fillText(f.replace(/_(fe)?male.glb/, ''), x0 + 5, y0 + 16);
   }
   return {url: cv.toDataURL('image/jpeg', .87), out};
  }, [n, files, dir, arg('--also', '').split(',').filter(Boolean), +arg('--turn', 0), +arg('--nod', 0)]);
  await writeFile(OUT + `hair_${arg('--out', 'x')}_${n}.jpg`, Buffer.from(res.url.split(',')[1], 'base64')); for (const [k, v] of Object.entries(res.out)) console.log(k, v.tris, v.sunk);
 }
 await b.close(); srv.close();
}
