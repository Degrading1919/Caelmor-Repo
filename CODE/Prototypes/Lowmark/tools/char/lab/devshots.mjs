// Pictures and tests in the development build (devgame.mjs).
//   node tools/char/lab/devshots.mjs spots                      sunlit and shaded places with a clear view
//   node tools/char/lab/devshots.mjs scenes --rev C [--only daylight] [--out name]   each set in three lights at the game's three distances, and with its weapon
//   node tools/char/lab/devshots.mjs cast --rev C [--sets a,b]  the corrected cast at 60 frames a second, front and side: frames, clearance, smoothness
//   node tools/char/lab/devshots.mjs gamecast --rev C [--from benchmarks] --sets a,b [--video] [--times 1.2,2.4]   the cast from the cameras a player can reach
import {mkdir, writeFile, rm} from 'node:fs/promises';
import {start} from './devgame.mjs';
import {launch} from '../../harness.mjs';
const arg = (k, d) => {const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d}, mode = process.argv[2], OUT = '.work/char/suite/', REV = arg('--rev', '');
const SETS = arg('--sets', 'steel,stillwaterserpent,echohewn').split(','), BODIES = arg('--bodies', 'b,a').split(','), NAME = {a: 'female', b: 'male'};
const g = await start({port: +arg('--port', 4232), rev: REV, from: arg('--from', 'painted'), sets: arg('--sets', ''), right: arg('--right', ''), left: arg('--left', ''), heldRev: arg('--held-rev', '')}); let b;
const open = async (w, h) => {const p = await (await b.newContext({viewport: {width: w, height: h}})).newPage(); p.setDefaultTimeout(0); p.on('pageerror', e => console.log('ERR', String(e.stack).slice(0, 500))); await p.goto(g.url + '&auto'); await p.waitForFunction(() => window.dev?.ready, null, {timeout: 120000}); await settle(p, 3000); return p};
const settle = async (p, ms = 800) => {await p.waitForTimeout(400); await p.waitForFunction(() => !lab.res.queue.length && !lab.places.pending.length, null, {timeout: 90000}); await p.waitForTimeout(ms)};
try {
 b = await launch();
 if (mode === 'spots') {
  // A sheet of the figure at a grid of spots in each town, from the default camera, to choose places by eye.
  const p = await open(480, 270); await p.evaluate(() => {lab.streamBudget = 30});
  for (const [name, cx, cz] of [['whisperflow', 0, 0], ['brookhollow', 169, 309], ['greyharrow', 877.5, 242.5]].filter(q => arg('--town', q[0]) === q[0])) {
   await p.evaluate(([x, z]) => {lab.focus = {x, z}; dev.place = [x, z, 0]}, [cx, cz]); await p.waitForTimeout(3000); await settle(p, 1500);
   const pic = await p.evaluate(async ([cx, cz, st]) => {const cv = document.createElement('canvas'); cv.width = 480 * 7; cv.height = 270 * 7; const g = cv.getContext('2d'); g.font = '20px Arial'; lab.freeze = true; let t = 1e3; for (let j = 0; j < 7; j++) for (let i = 0; i < 7; i++) {const x = cx + (i - 3) * st, z = cz + (j - 3) * st; dev.place = [x, z, lab.yaw]; for (let k = 0; k < 4; k++) lab.frame(t += 1 / 30, 1 / 30); lab.follow(); for (let k = 0; k < 3; k++) lab.frame(t += 1 / 30, 1 / 30); g.drawImage(lab.r.domElement, i * 480, j * 270); g.fillStyle = '#fff'; g.fillText(`${x.toFixed(0)}, ${z.toFixed(0)}`, i * 480 + 8, j * 270 + 24)} lab.freeze = false; return cv.toDataURL('image/jpeg', .85)}, [cx, cz, +arg('--step', 6)]);
   await writeFile(`${OUT}spots_${name}.jpg`, Buffer.from(pic.split(',')[1], 'base64')); console.log(name);
  }
 }
 if (mode === 'scenes') {
  // Cameras: the game's default (7.5 m, 32 degrees, lens 58), its closest zoom (3.3 m) and the close character view of the creation screen (5.4 m, 9 degrees, lens 34).
  const CAM = {default: [1.17, 7.5, 32, 58], 'closest zoom': [1.17, 3.3, 32, 58], inspection: [.92, 5.4, 9, 34]}, POSE = {steel: [['ready_1h', .3], ['carry_shield', 0]], stillwaterserpent: [['bow', 1]], echohewn: [['ready_staff', .3]]};
  const LIGHT = {daylight: ['Whisperflow Landing', 8, -3, .5], shade: ['Greyharrow square', 871, 250, .4], 'low light': ['Brookhollow', 179, 299, .4]}, only = arg('--only', ''), name = arg('--out', 'game'), Q = 720, shots = {};
  for (const [light, [place, x, z, yaw]] of Object.entries(LIGHT)) {if (only && only !== light) continue;
   const p = await open(1280, Q); await p.evaluate(a => {lab.streamBudget = 30; lab.focus = {x: a[0], z: a[1]}; dev.place = a}, [x, z, yaw + .35]); await p.waitForTimeout(3500); await settle(p, 2500);
   for (const body of BODIES) for (const set of SETS) {const row = shots[set + '_' + NAME[body]] ??= [];
    for (const [cam, [y, d, pitch, lens]] of [...Object.entries(CAM), ['with weapon', CAM.inspection]]) {const armed = cam === 'with weapon';
     await p.evaluate(async ([s, b, armed, pose, x, z, f]) => {if (!dev.now || dev.now !== s + b + armed) {dev.set = s; dev.arms = armed; dev.pose = null; await dev.body(b); dev.now = s + b + armed} dev.pose = armed ? pose : null; dev.place = [x, z, f]}, [set, body, armed, POSE[set], x, z, yaw + (armed && set === 'steel' ? .8 : .35)]); await p.waitForTimeout(700);
     if (armed && set === 'stillwaterserpent') await p.evaluate(() => {lab.freeze = true; dev.L.drawBow(lab.player, 1)});
     // Wait until nobody walks between the camera and the figure or close beside it.
     await p.waitForFunction(([x, z, yaw, d]) => {const V = new dev.T.Vector3(), near = (px, pz) => {const dx = px - x, dz = pz - z, a = dx * Math.sin(yaw) + dz * Math.cos(yaw), side = Math.abs(dx * Math.cos(yaw) - dz * Math.sin(yaw)); return a > -2.5 && a < d + 1 && side < 1.7}; let hit = false;
      for (const l of lab.places.list) if (l.state === 'resident') for (const f of l.loc.folk?.() || []) {const w = f.o ? f.o.getWorldPosition(V) : f; hit ||= near(w.x, w.z)}
      lab.scene.traverse(o => {if (o !== lab.player && o.userData.motion) {o.getWorldPosition(V); hit ||= near(V.x, V.z)}}); return !hit}, [x, z, yaw, d], {timeout: 60000}).catch(() => console.log('someone stayed near', light, cam));
     const pic = await p.evaluate(([y, d, pitch, lens, yaw, x, z]) => {lab.freeze = true; lab.shot([x, lab.world.seat(x, z) + y, z, d, yaw, pitch, lens]); let t = lab.player.userData.body.now; for (let i = 0; i < 4; i++) lab.frame(t += 1 / 60, 1 / 60); const u = lab.r.domElement.toDataURL('image/jpeg', .93); lab.freeze = false; return u}, [y, d, pitch, lens, yaw, x, z]);
     row.push([`${light}, ${cam}`, pic, place])}
    console.log(light, set, NAME[body])}
   await p.context().close()}
  const p = await (await b.newContext()).newPage();
  for (const [k, row] of Object.entries(shots)) {const pic = await p.evaluate(async ([row, Q]) => {const im = await Promise.all(row.map(async r => {const i = new Image(); i.src = r[1]; await i.decode(); return i})), n = row.length / 4, cv = document.createElement('canvas'); cv.width = 1280 + 3 * Q; cv.height = n * Q; const g = cv.getContext('2d'); g.font = '20px Arial'; row.forEach((r, i) => {const c = i % 4, y = (i >> 2) * Q, x = c ? 1280 + (c - 1) * Q : 0; c ? g.drawImage(im[i], 640 - Q / 2, 0, Q, Q, x, y, Q, Q) : g.drawImage(im[i], x, y); g.fillStyle = '#000a'; const t = r[0] + (c ? '' : ' (' + r[2] + ', whole screen)'); g.fillRect(x, y, g.measureText(t).width + 16, 30); g.fillStyle = '#fff'; g.fillText(t, x + 8, y + 22)}); return cv.toDataURL('image/jpeg', .9)}, [row, Q]); await writeFile(`${OUT}${name}_${k}.jpg`, Buffer.from(pic.split(',')[1], 'base64'))}
 }
 // Forearms and hands inside the bare trunk: every frame of the cast as the build plays it, blends included, and of the original clip.
 if (mode === 'inside') {
  const p = await open(400, 400), [x, z, f] = arg('--at', '11,-5,0.4').split(',').map(Number); await p.evaluate(a => {dev.place = a}, [x, z, f]);
  for (const body of BODIES) {await p.evaluate(b => {dev.set = ''; return dev.body(b)}, body); await p.waitForTimeout(800);
   const r = await p.evaluate(() => {lab.freeze = true; const h = lab.player, S = dev.S, out = {}; let t = h.userData.body.now; const see = (k, s) => {h.updateMatrixWorld(true); for (const d of 'LR') {const m = S.armIn(h, d), o = (out[k + ' ' + d] ??= {frames: 0, most: 0, mm: 0, at: [], tris: m.tris, pts: m.pts}); if (m.n) {o.frames++; o.most = Math.max(o.most, m.n); o.mm = Math.max(o.mm, m.mm); o.at.push(+s.toFixed(2))}}};
    for (let k = 0; k < 386; k++) {if (k === 30) dev.cast(); lab.frame(t += 1 / 60, 1 / 60); see('played', (k - 30) / 60)}
    for (let s = 0; s < 5.35; s += 1 / 30) {S.setPose(h, 'cast_old', s); see('original', s)} lab.freeze = false; return out});
   for (const [k, o] of Object.entries(r)) console.log(NAME[body], k, 'frames', o.frames, 'points', o.most, '/', o.pts, 'depth mm', o.mm, 'at', o.at.slice(0, 1).join(), '-', o.at.slice(-1).join(), o.at.join(' ').slice(0, 220), 'tris', o.tris)}
 }
 // The cast as a player can see it: default camera, closest zoom, and closest zoom at the lowest tilt (12 degrees), from the front and from the side the arm opening faces.
 if (mode === 'gamecast') {
  const VIEWS = {'default': [7.5, 32, 0], 'default, from the right': [7.5, 32, -.8], 'closest zoom': [3.3, 32, 0], 'closest, low tilt': [3.3, 12, 0], 'closest, from the right': [3.3, 32, -.8]}, times = arg('--times', '0,1.2,2.4,2.8,3.4,3.8,4.3').split(',').map(Number), video = process.argv.includes('--video'), name = arg('--out', 'gamecast');
  const [X, Z, F] = arg('--at', '8,-3,.5').split(',').map(Number), p = await open(1280, 720); await p.evaluate(a => {lab.streamBudget = 30; dev.place = a; lab.focus = {x: a[0], z: a[1]}}, [X, Z, F]); await p.waitForTimeout(3000); await settle(p, 2000);
  for (const body of BODIES) for (const set of SETS) {
   await p.evaluate(async ([s, b]) => {lab.freeze = false; dev.set = s; dev.arms = false; await dev.body(b)}, [set, body]); await p.waitForTimeout(900); await p.evaluate(() => {lab.freeze = true; dev.t = lab.player.userData.body.now}); await p.waitForTimeout(80);
   const rows = [];
   for (const [k, v] of Object.entries(VIEWS)) {const film = video && /^(default|closest zoom)$/.test(k), dir = `${OUT}gamecast_${set}_${NAME[body]}_${k.replace(/\W+/g, '_')}/`; if (film) {await rm(dir, {recursive: true, force: true}); await mkdir(dir, {recursive: true})}
    const n = 30 + 60 * 5 + 45, row = []; for (let i = 0; i < n; i += 30) {const out = await p.evaluate(([i, n, [d, tilt, turn], film, times]) => {const o = [], [x, z, f] = dev.place; for (let j = i; j < Math.min(n, i + 30); j++) {const keep = times.some(q => Math.round(q * 60) + 30 === j); if (film || keep) lab.shot([x, lab.world.seat(x, z) + 1.17, z, d, f + turn, tilt, 58]); if (j === 30) dev.cast(); dev.t += 1 / 60; lab.frame(dev.t, 1 / 60); o.push([film || keep ? lab.r.domElement.toDataURL('image/jpeg', .92) : null, keep])} return o}, [i, n, v, film, times]);
     for (const [j, [u, keep]] of out.entries()) {if (film) await writeFile(dir + String(i + j).padStart(4, '0') + '.jpg', Buffer.from(u.split(',')[1], 'base64')); if (keep) row.push(u)}}
    rows.push([k, v[0], row]); await p.evaluate(() => {lab.player.userData.motion.cast = -99})}
   const pic = await p.evaluate(async ([rows, times]) => {const Q = 330, cv = document.createElement('canvas'); cv.width = Q * times.length; cv.height = Q * rows.length; const g = cv.getContext('2d'); g.font = '15px Arial'; for (const [r, [k, d, row]] of rows.entries()) for (const [c, u] of row.entries()) {const im = new Image(); im.src = u; await im.decode(); const s = d > 5 ? 330 : 600; g.drawImage(im, 640 - s / 2, d > 5 ? 170 : 50, s, s, c * Q, r * Q, Q, Q); g.fillStyle = '#fff'; g.fillText(`${k}, ${times[c]} s`, c * Q + 6, r * Q + 18)} return cv.toDataURL('image/jpeg', .9)}, [rows, times]);
   await writeFile(`${OUT}${name}_${set}_${NAME[body]}.jpg`, Buffer.from(pic.split(',')[1], 'base64')); console.log(set, NAME[body], 'done')}
 }
 // One movement at 60 frames a second, at the default camera and the closest zoom: film --clip slash_2h --deg -50 [--loops 2] [--right file]. Frames go to film_<set>_<sex>_<default|closest>/.
 if (mode === 'film') {
  const clip = arg('--clip', 'slash_2h'), deg = +arg('--deg', -50), loops = +arg('--loops', 2), held = !!(arg('--right', '') || arg('--left', '')), [X, Z, F] = arg('--at', '8,-3,.5').split(',').map(Number), p = await open(1280, 720); await p.evaluate(a => {lab.streamBudget = 30; dev.place = a; lab.focus = {x: a[0], z: a[1]}}, [X, Z, F]); await p.waitForTimeout(3000); await settle(p, 2000);
  for (const body of BODIES) for (const set of SETS) {
   await p.evaluate(async ([s, b, held]) => {lab.freeze = false; dev.pose = null; dev.set = s; dev.arms = held; await dev.body(b)}, [set, body, held]); await p.waitForTimeout(900); const D = await p.evaluate(c => {lab.freeze = true; dev.t = lab.player.userData.body.now; return lab.player.userData.body.acts[c.split('+')[0]].getClip().duration}, clip), N = Math.round(D * 60 * loops);
   for (const [v, dist] of [['default', 7.5], ['closest', 3.3]]) {const dir = `${OUT}${arg('--out', 'film')}_${set}_${NAME[body]}_${v}/`; await rm(dir, {recursive: true, force: true}); await mkdir(dir, {recursive: true});
    for (let i = 0; i < N; i++) {const u = await p.evaluate(([clip, t, dist, deg]) => {const [x, z, f] = dev.place; dev.pose = clip.split('+').map(c => [c, t % lab.player.userData.body.acts[c].getClip().duration]); lab.shot([x, lab.world.seat(x, z) + 1, z, dist, f + deg * Math.PI / 180, 32, 58]); lab.frame(dev.t += 1 / 60, 1 / 60); return lab.r.domElement.toDataURL('image/jpeg', .93)}, [clip, i / 60, dist, deg]); await writeFile(`${dir}${String(i).padStart(4, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64'))}}
   await p.evaluate(() => {dev.pose = null; lab.freeze = false}); console.log(set, NAME[body], N, 'frames')}
 }
 // Running round a circle at the game's speed, the camera following as in play: round --sets stillsilver,steel --speed 5.4 [--radius 2.6] [--seconds 6]. Native pixels from a 1920 x 1080 screen, cut to 960 x 540 round the figure.
 if (mode === 'round') {
  const v = +arg('--speed', 5.5), R = +arg('--radius', 2.6), n = Math.round(+arg('--seconds', 6) * 60), dist = +arg('--dist', 7.5), [X, Z, F] = arg('--at', '8,-3,.5').split(',').map(Number), p = await open(1920, 1080);
  await p.evaluate(a => {lab.streamBudget = 30; dev.place = a; lab.focus = {x: a[0], z: a[1]}}, [X, Z, F]); await p.waitForTimeout(3000); await settle(p, 2000);
  for (const body of BODIES) for (const set of SETS) {const dir = `${OUT}${arg('--out', 'round')}_${set}_${NAME[body]}/`; await rm(dir, {recursive: true, force: true}); await mkdir(dir, {recursive: true});
   await p.evaluate(async ([s, b]) => {lab.freeze = false; dev.pose = null; dev.set = s; dev.arms = false; await dev.body(b)}, [set, body]); await p.waitForTimeout(900); await p.evaluate(() => {lab.freeze = true; dev.t = lab.player.userData.body.now; dev.cut = Object.assign(document.createElement('canvas'), {width: 960, height: 540})});
   for (let i = 0; i < n; i++) {const u = await p.evaluate(([i, v, R, X, Z, F, dist]) => {const t = i / 60, a = v * t / R, stride = lab.player.userData.body.meta.clips.run.stride, x = X + R * Math.cos(a), z = Z + R * Math.sin(a), f = Math.atan2(-Math.sin(a), Math.cos(a)), D = lab.player.userData.body.acts.run.getClip().duration; dev.place = [x, z, f]; dev.pose = [['run', v * t / stride % 1 * D]]; lab.shot([x, lab.world.seat(x, z) + 1, z, dist, F, 32, 58]); lab.frame(dev.t += 1 / 60, 1 / 60); dev.cut.getContext('2d').drawImage(lab.r.domElement, 480, 270, 960, 540, 0, 0, 960, 540); return dev.cut.toDataURL('image/jpeg', .96)}, [i, v, R, X, Z, F, dist]); await writeFile(`${dir}${String(i).padStart(4, '0')}.jpg`, Buffer.from(u.split(',')[1], 'base64'))}
   console.log(set, NAME[body], n)}
 }
 // Any movement held at given moments, from the closest zoom a player can reach (and the default camera with --far): --poses "walk@.3,run@.5:180,chop@.8:-60" (degrees round the figure).
 if (mode === 'moves') {
  const poses = arg('--poses', 'idle@0,idle@0:180,walk@.3:60,walk@.8:-60,run@.2:30,run@.5:0,run@.5:180,chop@.7:-60,chop@.8:0,bow@1:0,slash_1h@.5:0,cast@2.4:0').split(','), name = arg('--out', 'moves'), D = process.argv.includes('--far') ? 7.5 : 3.3;
  const [X, Z, F] = arg('--at', '8,-3,.5').split(',').map(Number), p = await open(1280, 720); await p.evaluate(a => {lab.streamBudget = 30; dev.place = a; lab.focus = {x: a[0], z: a[1]}}, [X, Z, F]); await p.waitForTimeout(3000); await settle(p, 2000);
  for (const body of BODIES) for (const set of SETS) {
   await p.evaluate(async ([s, b, held]) => {lab.freeze = false; dev.pose = null; dev.set = s; dev.arms = held; await dev.body(b)}, [set, body, !!(arg('--right', '') || arg('--left', ''))]); await p.waitForTimeout(900);
   const pic = await p.evaluate(async ([poses, D]) => {const Q = 330, C = 6, cv = document.createElement('canvas'), [x, z, f] = dev.place; cv.width = Q * C; cv.height = Q * Math.ceil(poses.length / C); const g = cv.getContext('2d'); g.font = '15px Arial'; lab.freeze = true; let t = lab.player.userData.body.now;
    for (const [i, q] of poses.entries()) {const [clip, r] = q.split('@'), [at, deg = 0] = r.split(':'); dev.pose = clip.split('+').map(c => [c, +at]); lab.shot([x, lab.world.seat(x, z) + 1, z, D, f + deg * Math.PI / 180, 32, 58]); for (let k = 0; k < 4; k++) lab.frame(t += 1 / 60, 1 / 60); const s = D > 5 ? 200 : 400; g.drawImage(lab.r.domElement, 640 - s / 2, 360 - s / 2, s, s, (i % C) * Q, Math.floor(i / C) * Q, Q, Q); g.fillStyle = '#fff'; g.fillText(`${clip} ${at} s, ${deg}`, (i % C) * Q + 6, Math.floor(i / C) * Q + 18)}
    dev.pose = null; lab.freeze = false; return cv.toDataURL('image/jpeg', .92)}, [poses, D]);
   await writeFile(`${OUT}${name}_${set}_${NAME[body]}.jpg`, Buffer.from(pic.split(',')[1], 'base64')); console.log(set, NAME[body], 'done')}
 }
 if (mode === 'cast') {
  const [X, Z, F] = arg('--at', '0,0,0').split(',').map(Number), W = 480, H = 560, p = await open(W, H), res = {}; await p.evaluate(a => {dev.place = a; lab.focus = {x: a[0], z: a[1]}}, [X, Z, F]); await settle(p, 2500);
  for (const body of BODIES) for (const set of SETS) {
   await p.evaluate(async ([s, b]) => {lab.freeze = false; dev.set = s; dev.arms = false; await dev.body(b)}, [set, body]); await p.waitForTimeout(1200); await p.evaluate(() => {lab.freeze = true; dev.t = p0().now; function p0() {return lab.player.userData.body}}); await p.waitForTimeout(100);
   for (const [view, turn] of [['front', 0], ['side', Math.PI / 2]]) {
    const dir = `${OUT}cast_${set}_${NAME[body]}_${view}/`; await rm(dir, {recursive: true, force: true}); await mkdir(dir, {recursive: true});
    const n = 30 + Math.ceil(60 * await p.evaluate(() => lab.player.userData.body.acts.cast.getClip().duration)) + 30;
    for (let i = 0; i < n; i += 15) {
     const out = await p.evaluate(([i, n, turn, measure]) => {const h = lab.player, c = h.userData.body, o = []; for (let k = i; k < Math.min(n, i + 15); k++) {
      const at = dev.place; lab.shot([at[0], lab.world.seat(at[0], at[1]) + .98, at[1], 4.6, at[2] + turn, 8, 30]); if (k === 30) dev.cast(); dev.t += 1 / 60; lab.frame(dev.t, 1 / 60); const pic = lab.r.domElement.toDataURL('image/jpeg', .9); let m = null;
      if (measure) {h.updateMatrixWorld(true); const v = b => c.bones[b].getWorldPosition(new dev.T.Vector3()).toArray(), r = dev.S.check(h, false), L = dev.S.armGap(h, 'L'), R = dev.S.armGap(h, 'R'); m = {t: (k - 30) / 60, hand_L: v('hand_L'), hand_R: v('hand_R'), foot_L: v('foot_L'), foot_R: v('foot_R'), hips: v('hips'), gapL: L.gap, gapR: R.gap, skin: r.skin, layers: r.layers, stretch: r.stretch}}
      o.push([pic, m])} return o}, [i, n, turn, view === 'front']);
     for (const [k, [pic, m]] of out.entries()) {await writeFile(dir + String(i + k).padStart(4, '0') + '.jpg', Buffer.from(pic.split(',')[1], 'base64')); if (m) (res[set + ' ' + NAME[body]] ??= []).push(m)}
    }
    await p.evaluate(() => {lab.player.userData.motion.cast = -99});
   }
   console.log(set, NAME[body], 'done');
  }
  await writeFile(OUT + 'cast_fullspeed.json', JSON.stringify(res));
 }
} finally {await b?.close(); g.stop()}
