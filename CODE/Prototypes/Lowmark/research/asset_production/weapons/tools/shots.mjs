// Weapon samples in the development build of the game: real places, light and camera. From the Lowmark folder:
//   node research/asset_production/weapons/tools/shots.mjs --light daylight|shade|low|dirt --port 4260 [--items weapons/glb|textures/weapons/out] [--bodies b,a] [--film] [--green] [--out .work/weapons/shots]
// Armor is the painted version where one exists, else the unpainted model. --green: homespun clothes for all. --plate: five greatswords of the high tiers side by side.
// One row for each sample, one column for each view. --film writes 30 pictures a second at full speed. --dark also turns emission off.
import {mkdir, writeFile, readFile} from 'node:fs/promises'; import {existsSync} from 'node:fs';
import {start} from '../../../../tools/char/lab/devgame.mjs';
import {launch} from '../../../../tools/harness.mjs';
const arg = (k, d) => {const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : d}, has = k => process.argv.includes(k);
const R = 'glb:/research/asset_production/', NEW = R + arg('--items', 'weapons/glb') + '/', OLD = R + 'textures/glb/', OUT = arg('--out', '.work/weapons/shots') + '/', light = arg('--light', 'daylight'), GREEN = has('--green');
const PLACE = {daylight: [8, -3, .5], shade: [871, 250, .4], low: [179, 299, .4], dirt: [5.6, -7.4, .5]}[light], AT = arg('--at', '') ? arg('--at', '').split(',').map(Number) : PLACE;
const JOBS = [['dawnmetal', NEW + 'dawnmetal_greatsword.glb', '', 'ready_great', 'run+carry_great', 'slash_2h'], ['deepwrought', NEW + 'deepwrought_greatsword.glb', '', 'ready_great', 'run+carry_great', 'slash_2h'],
 ['dawnmetal', OLD + 'dawnmetal_sword.glb', NEW + 'dawnmetal_shield.glb', 'block', 'run+carry_1h+carry_shield', 'block'], ['deepwrought', OLD + 'deepwrought_sword.glb', NEW + 'deepwrought_shield.glb', 'block', 'run+carry_1h+carry_shield', 'block'],
 ['firstlight', NEW + 'firstwood_staff.glb', '', 'ready_staff', 'run+carry_staff', 'cast_staff']].filter(() => !has('--plate')).concat(has('--plate') ? ['stillsilver', 'skirl', 'hollowglass', 'deepwrought', 'dawnmetal'].map(k => [k, (/d.*wrought|dawn/.test(k) ? NEW : OLD) + k + '_greatsword.glb', '', 'ready_great', '', '']) : []).filter(j => !arg('--only', '') || (j[1] + j[2]).includes(arg('--only', '')));
// name: height looked at, distance, tilt, lens, turn, size cut from the 1280 x 720 screen
const VIEWS = {default: [1.17, 7.5, 32, 58, -.5, 340], 'default, rear': [1.17, 7.5, 32, 58, Math.PI, 340], 'closest zoom': [1.17, 3.3, 32, 58, 0, 640], 'closest, three-quarter': [1.17, 3.3, 32, 58, -.8, 640], 'closest, rear': [1.17, 3.3, 32, 58, 2.6, 640], inspection: [.92, 5.4, 9, 34, -.4, 720]};
await mkdir(OUT, {recursive: true}); const g = await start({port: +arg('--port', 4260), from: 'painted', sets: 'homespun,dawnmetal,deepwrought,firstlight'}); let b;
try {
 b = await launch(); const p = await (await b.newContext({viewport: {width: 1280, height: 720}})).newPage(); p.setDefaultTimeout(0); p.on('pageerror', e => console.log('ERR', String(e.stack).slice(0, 400)));
 await p.route('**/textures/armor/out/*.glb', async q => {const f = q.request().url().split('/').pop(), a = 'research/asset_production/textures/armor/out/' + f; await q.fulfill({contentType: 'model/gltf-binary', body: await readFile(existsSync(a) ? a : 'research/asset_production/benchmarks/glb/' + f)})});
 await p.goto(g.url + '&auto'); await p.waitForFunction(() => window.dev?.ready, null, {timeout: 120000});
 await p.evaluate(a => {lab.streamBudget = 30; lab.focus = {x: a[0], z: a[1]}; dev.place = a}, AT); await p.waitForTimeout(3000); await p.waitForFunction(() => !lab.res.queue.length && !lab.places.pending.length, null, {timeout: 90000}); await p.waitForTimeout(1500);
 for (const body of arg('--bodies', 'b').split(',')) {const rows = [], who = body === 'b' ? 'male' : 'female';
  for (const [set, r, l, still, run, act] of JOBS) {
   await p.evaluate(async ([s, r, l, b]) => {lab.freeze = false; dev.pose = null; dev.ARMS[s] = [r, l]; dev.set = s; dev.arms = true; await dev.body(b); for (const o of lab.player.items || []) o.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true});
     // The character thread's mended greatsword swing in place of the original, which jumps between .8 and 1 s.
     const c = lab.player.userData.body, v = (await (await fetch('/.work/char/suite/clip_copies.json')).json())[c.name.split('/').pop()]?.slash_2h, K = c.acts.slash_2h?.getClip(), T = dev.T; if (!v || !K) throw new Error('no mended swing for ' + c.name);
     const clip = new T.AnimationClip('slash_2h', K.duration, K.tracks.map(x => {const q = x.name.replace(/\.quaternion$/, ''); return q !== x.name && v.bones[q] ? new T.QuaternionKeyframeTrack(x.name, v.times, v.bones[q]) : x.clone()})); c.acts.slash_2h = {getClip: () => clip, setEffectiveWeight() {}}}, [GREEN ? 'homespun' : set, r, l, body]); await p.waitForTimeout(700);
   if (has('--dark')) await p.evaluate(() => lab.player.traverse(o => {if (o.material?.emissive) o.material.emissiveIntensity = 0}));
   const name = (l || r).split('/').pop().replace('.glb', '');
   if (has('--film')) {for (const [k, clip, secs] of [['run', run, 2], ['act', act, 3]]) {const dir = `${OUT}film_${name}_${who}_${k}/`; await mkdir(dir, {recursive: true});
     const pics = await p.evaluate(async ([clip, secs, v]) => {lab.freeze = true; const [x, z, f] = dev.place, o = []; let t = lab.player.userData.body.now; for (let i = 0; i < secs * 30; i++) {dev.pose = clip.split('+').map(c => [c, i / 30]); lab.shot([x, lab.world.seat(x, z) + v[0], z, v[1], f - .5, v[2], v[3]]); lab.frame(t += 1 / 30, 1 / 30); o.push(lab.r.domElement.toDataURL('image/jpeg', .88))} dev.pose = null; lab.freeze = false; return o}, [clip, secs, VIEWS[arg('--view', 'default')]]);
     for (const [i, u] of pics.entries()) await writeFile(dir + String(i).padStart(4, '0') + '.jpg', Buffer.from(u.split(',')[1], 'base64'))} console.log('film', name, who); continue}
   rows.push([name, await p.evaluate(async ([clip, views]) => {lab.freeze = true; const [x, z, f] = dev.place, o = []; let t = lab.player.userData.body.now; dev.pose = clip.split('+').map(c => [c, .4]);
    for (const v of views) {lab.shot([x, lab.world.seat(x, z) + v[0], z, v[1], f + v[4], v[2], v[3]]); for (let k = 0; k < 4; k++) lab.frame(t += 1 / 60, 1 / 60); o.push(lab.r.domElement.toDataURL('image/jpeg', .93))} dev.pose = null; lab.freeze = false; return o}, [still, Object.values(VIEWS)])]); console.log(light, name, who)}
  if (!rows.length) continue;
  const pic = await p.evaluate(async ([rows, views]) => {const Q = 400, cv = document.createElement('canvas'); cv.width = Q * views.length; cv.height = Q * rows.length; const g = cv.getContext('2d'); g.font = '15px Arial'; for (const [j, [n, us]] of rows.entries()) for (const [i, u] of us.entries()) {const im = new Image(); im.src = u; await im.decode(); const s = views[i][1][5]; g.drawImage(im, 640 - s / 2, Math.max(0, 345 - s / 2), s, s, i * Q, j * Q, Q, Q); g.fillStyle = '#fff'; g.fillText(`${n}, ${views[i][0]}`, i * Q + 6, j * Q + 18)} return cv.toDataURL('image/jpeg', .9)}, [rows, Object.entries(VIEWS)]);
  await writeFile(`${OUT}${light}_${who}${has('--plate') ? '_plate' : ''}${GREEN ? '_green' : ''}${has('--dark') ? '_dark' : ''}.jpg`, Buffer.from(pic.split(',')[1], 'base64'))}
} finally {await b?.close(); g.stop()}
