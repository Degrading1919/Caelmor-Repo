// The tower square: the watch roster on the bell tower's ground-floor wall,
// Rope Day being got ready (trestles stacked, bunting in a basket, the
// whitewash bucket with its brush standing in it), the public well and the
// day-to-day clutter of a market square between market days.
import * as T from 'three';
import {col} from '../../kit/mesher.js';
import {mesher} from '../../kit/glass.js';
import {riverTree} from '../../kit/trees.js';
import {bake, pose, dress} from '../../kit/crowd.js';
import {plantKit} from '../../core/verge.js';
import {canvasTexture, seeded} from '../../kit/finishes.js';
import {trestle, basket, buntingHeap, bucket, barrel, crate, sack, well, bench, wheelbarrow, ladder, board, stall, cart, trough, lantern, firewood} from '../../kit/props.js';

const {sin, cos, PI, abs, max, min, floor} = Math;

// Watch clerk's roster: names down the side (illegible hand), nights across the
// top, ticks for rang, a late column of black crosses headed ABSENT, and two
// names scrubbed at with a thumb.
function rosterTexture() {
 const r = seeded(4401);
 return canvasTexture(1024, (c, n) => {
  c.fillStyle = '#d9ccad'; c.fillRect(0, 0, n, n);
  for (let i = 0; i < 26000; i++) {c.fillStyle = r() < .5 ? '#6b5a40' : '#fff8e6'; c.globalAlpha = r(.03, .18); c.fillRect(r(0, n), r(0, n), r(.6, 3), r(.6, 3))}
  for (let i = 0; i < 40; i++) {c.globalAlpha = r(.04, .1); c.fillStyle = '#5a4a30'; c.beginPath(); c.ellipse(r(0, n), r(0, n), r(20, 120), r(10, 60), r(0, 3), 0, 6.3); c.fill()}
  c.globalAlpha = 1; c.strokeStyle = '#3b2c1f'; c.lineWidth = 6; c.strokeRect(14, 14, n - 28, n - 28);
  const ink = '#241a12', left = 250, top = 150, rows = 14, cols = 22, cw = (n - left - 170) / cols, rh = (n - top - 60) / rows;
  // Header: a line of night numbers in a tidy hand.
  c.fillStyle = ink; c.font = 'bold 54px Georgia'; c.textAlign = 'left'; c.fillText('WATCH', 40, 92);
  c.font = '22px Georgia'; c.textAlign = 'center';
  for (let j = 0; j < cols; j++) c.fillText(String(j + 1), left + (j + .5) * cw, top - 18);
  c.font = 'bold 30px Georgia'; c.fillText('ABSENT', n - 95, top - 18);
  c.strokeStyle = '#4a3828'; c.lineWidth = 2;
  for (let i = 0; i <= rows; i++) {c.beginPath(); c.moveTo(30, top + i * rh); c.lineTo(n - 30, top + i * rh); c.stroke()}
  c.beginPath(); c.moveTo(left, top - 40); c.lineTo(left, n - 50); c.moveTo(n - 170, top - 40); c.lineTo(n - 170, n - 50); c.stroke();
  for (let i = 0; i < rows; i++) {
   const y = top + (i + .62) * rh;
   // A name as a clerk's scrawl: loops and strokes, never legible words.
   c.strokeStyle = ink; c.lineWidth = 2.4; c.beginPath(); let x = 44; c.moveTo(x, y);
   const L = r(120, 180);
   while (x < 44 + L) {const s = r(6, 14); c.bezierCurveTo(x + s * .3, y - r(8, 20), x + s * .7, y + r(0, 6), x + s, y + r(-3, 3)); x += s}
   c.stroke();
   const scrubbed = i === 4 || i === 9;
   for (let j = 0; j < cols; j++) {
    const cx = left + (j + .5) * cw;
    if (j < 15 || r() < .04) {c.strokeStyle = ink; c.lineWidth = 3; c.beginPath(); c.moveTo(cx - 8, y - 4); c.lineTo(cx - 2, y + 4); c.lineTo(cx + 10, y - 12); c.stroke()}
   }
   // The crosses all begin on the same night for every ringer.
   c.strokeStyle = '#0d0907'; c.lineWidth = 6;
   for (let j = 15; j < cols; j++) {const cx = left + (j + .5) * cw; c.beginPath(); c.moveTo(cx - 9, y - 12); c.lineTo(cx + 9, y + 6); c.moveTo(cx + 9, y - 12); c.lineTo(cx - 9, y + 6); c.stroke()}
   c.beginPath(); c.moveTo(n - 125, y - 14); c.lineTo(n - 65, y + 8); c.moveTo(n - 65, y - 14); c.lineTo(n - 125, y + 8); c.stroke();
   if (scrubbed) {
    for (let k = 0; k < 60; k++) {c.globalAlpha = r(.08, .22); c.fillStyle = r() < .5 ? '#7a6a50' : '#efe4c9'; c.beginPath(); c.ellipse(40 + r(0, 190), y - 6 + r(-10, 10), r(8, 22), r(5, 12), r(0, 3), 0, 6.3); c.fill()}
    c.globalAlpha = 1;
   }
  }
 }, {repeat: false, name: 'Greyharrow roster'});
}

export function* square(env) {
 const {add, Hg} = env;
 const rosterM = new T.MeshStandardMaterial({vertexColors: true, map: rosterTexture(), roughness: .9, side: T.DoubleSide}); rosterM.name = 'Greyharrow roster';
 const k = mesher(808, {roster: rosterM});
 const y = u => Hg(u, 41);
 // The roster board on the tower's north face, facing the square.
 const tv = 45 - 2.7 - .08;
 k.push(0, Hg(0, 41.5), tv, PI);
 k.box('oak', 0, 1.85, -.06, 2.5, 1.9, .08, col(0x4b3a2a));
 for (const s of [-1, 1]) k.box('oak', s * 1.27, 1.85, -.02, .1, 2, .1, col(0x3b2c20));
 k.box('oak', 0, 2.85, .02, 2.7, .12, .2, col(0x3b2c20));
 board(k, 'roster', [0, 1], 0, 1.85, 0, 2.3, 1.7, {frame: false});
 k.pop();
 // Whitewash bucket with the brush standing in it; a ladder against the wall.
 bucket(k, 1.6, Hg(1.6, 41.3), 41.3, .4, {brush: true, wash: true});
 k.box('lime', 1.5, Hg(1.5, 41.2) + .005, 41.6, .9, .01, .5, col(0xf2efe8), {uv: 'unit'});
 // Rope Day: trestles stacked, one being set up, bunting in a basket.
 trestle(k, -4.6, Hg(-4.6, 37.5), 37.5, .35, {stacked: true});
 trestle(k, -4.4, Hg(-4.4, 37.5) + .26, 37.6, .28, {stacked: true});
 trestle(k, 5.2, Hg(5.2, 37.2), 37.2, -.4, {stacked: true});
 trestle(k, 6.4, Hg(6.4, 33.2), 33.2, .1);
 basket(k, -2.6, Hg(-2.6, 38.2), 38.2, .38, .36, 0, (kk, r, h) => buntingHeap(kk, r, h));
 basket(k, -1.9, Hg(-1.9, 38.9), 38.9, .3, .3, .5, (kk, r, h) => buntingHeap(kk, r, h, 14));
 // A trestle board leant against the tower and a coil of rope.
 k.push(3.4, Hg(3.4, 42), 41.9, 0, -.2); k.box('oak', 0, 1.1, 0, 2.2, .05, .7, col(0x9b7b56), {rx: PI / 2 - .25}); k.pop();
 // The well at the top of the square.
 well(k, 5.4, Hg(5.4, 12.5), 12.5, .4);
 // Everyday: a cart wheel against the militia house, barrels by the tally house, a barrow.
 wheelbarrow(k, -12.5, Hg(-12.5, 26), 26, 1.2, kk => {for (let i = 0; i < 4; i++) sack(kk, k.j(.15), .5, k.j(.2), .7, k.r())});
 for (const [u, v, s] of [[-14.6, 4.3, 1], [-14.1, 5.1, .9], [11.4, 6.8, .95]]) barrel(k, u, Hg(u, v), v, s, k.r());
 for (const [u, v] of [[13.2, 30.2], [13.9, 30.8]]) crate(k, u, Hg(u, v), v, .7, .5, .5, k.r());
 bench(k, -6.5, Hg(-6.5, 41.3), 41.3, 1.8, PI);
 bench(k, 14.6, Hg(14.6, 17), 17, 1.6, PI / 2);
 // Carriage-stone posts at the gate street mouth.
 for (const [u, v] of [[-19.2, 21.2], [-15.6, 28.5]]) k.lathe('ashlar', u, Hg(u, v), v, [[0, .2], [.6, .17], [.7, .19], [.78, 0]], 8, col(0xb2aa9a));
 // The square's old lime tree with a stone ring seat round its foot.
 {
  const pk = plantKit(env.ctx.time, env.ctx.clip, env.ctx.rng), t = mesher(4402, {leaf: pk.leaf, bark: pk.bark}), tu = -5, tv2 = 17.5, ty = Hg(tu, tv2);
  riverTree(t, tu, ty, tv2, {h: 10.5, r0: .5, hue: 0x6f8a3e, lean: .04, dir: 1, boughs: 8});
  for (let i = 0; i < 14; i++) {const b = i / 14 * PI * 2; t.box('ashlar', tu + cos(b) * 1.75, ty + .22, tv2 + sin(b) * 1.75, .82, .44, .5, col(0xa8a090, .9 + t.r() * .15), {ry: -b + PI / 2})}
  add(t.build('Square lime tree'));
 }
 // Between market days: a few standing stalls, a handcart, the trough by the well.
 const goods = kind => (kk, w, d) => {
  for (let i = 0; i < 4; i++) {
   const x = -w / 2 + .45 + i * (w - .9) / 3, z = d / 2 - .25;
   if (kind === 0) basket(kk, x, .9, z, .2, .16, kk.r(), kk2 => {for (let j = 0; j < 7; j++) kk2.lathe('plain', kk2.j(.1), .12, kk2.j(.1), [[0, .045], [.05, .05], [.09, 0]], 6, col([0xb8462e, 0x9caa3e, 0xd8a24a][j % 3]))});
   else if (kind === 1) sack(kk, x, .9, z, .55, kk.r());
   else crate(kk, x, .9, z, .4, .22, .34, kk.r() * .3, 0xa98458);
  }
  basket(kk, -w / 2 + .3, 0, -.1, .28, .3, 0); sack(kk, w / 2 - .3, 0, -.2, .8, 1);
 };
 stall(k, -12.2, Hg(-12.2, 9.2), 9.2, 0, {goods: goods(0)});
 stall(k, -8.6, Hg(-8.6, 9.2), 9.2, 0, {cloth: [0x3c5f74, 0xd9ccaa], goods: goods(1)});
 stall(k, -16.4, Hg(-16.4, 15.5), 15.5, PI / 2, {cloth: [0x7d8a3c, 0xe0d2ae], goods: goods(2)});
 // The market cross in the middle of the square: three octagonal steps, a
 // tapered shaft and a small gabled head, the steps worn where people sit.
 {
  const cu = 3, cv = 25.5, cy = Hg(cu, cv) - .05;
  [[1.55, .3], [1.15, .3], [.78, .3]].forEach(([r, h], i) => k.lathe('ashlar', cu, cy + i * h, cv, [[0, r], [h, r], [h + .001, 0]], 8, col(0xb4ac9c, .94 + .05 * i)));
  k.span('ashlar', [cu, cy + .9, cv], [cu, cy + 4.1, cv], .2, .13, col(0xbab2a2), 8);
  k.box('ashlar', cu, cy + 4.25, cv, .5, .34, .5, col(0xb7af9f));
  for (const s2 of [-1, 1]) k.quad('slate', [cu - .34, cy + 4.42, cv + s2 * .34], [cu + .34, cy + 4.42, cv + s2 * .34], [cu + .34, cy + 4.68, cv], [cu - .34, cy + 4.68, cv], col(0x6a6e70), col(0x7a7e80));
  k.box('ashlar', cu, cy + 4.78, cv, .08, .2, .08, col(0xb7af9f));
  // A notice nailed to the shaft and a basket left on the steps.
  k.box('plain', cu, cy + 1.9, cv + .17, .34, .46, .01, col(0xe2d8bd));
  basket(k, cu + .9, cy + .6, cv - .5, .24, .24, .3);
 }
 // Two stalls brought into the middle of the square between the tree and the well.
 stall(k, -1.4, Hg(-1.4, 20.6), 20.6, .3, {w: 2.4, cloth: [0x8f4d3a, 0xe2d4b0], goods: goods(1)});
 stall(k, 9, Hg(9, 21.2), 21.2, -PI / 2 + .15, {w: 2.4, cloth: [0x4f6f78, 0xd9ccaa], goods: goods(0)});
 // The lower square: a cart rank by the gate street mouth (two carts in,
 // shafts down, a tethering rail) and the ice house's fish stall.
 cart(k, -10.4, Hg(-10.4, 31.6), 31.6, .45, {fill: kk => {for (let i = 0; i < 3; i++) barrel(kk, kk.j(.2), .1, -.5 + i * .5, .8, kk.r())}});
 cart(k, -13.2, Hg(-13.2, 33.4), 33.4, .35, {tone: 0x6f5139});
 {const y0 = Hg(-12, 36.6); for (const du of [-1.6, 1.6]) k.span('oak', [-12 + du, y0 - .2, 36.6], [-12 + du, y0 + 1.05, 36.6], .07, .06, col(0x4b3a2a), 5); k.span('oak', [-13.8, y0 + 1, 36.6], [-10.2, y0 + 1, 36.6], .06, .06, col(0x5b4535), 5)}
 for (let i = 0; i < 40; i++) {const u = -13 + k.r() * 5, v = 30.5 + k.r() * 5, b = k.r() * PI, l = .1 + k.r() * .3, y2 = Hg(u, v) + .035; k.quad('plain', [u, y2, v], [u + cos(b) * l, y2, v + sin(b) * l], [u + cos(b) * l, y2, v + sin(b) * l + .025], [u, y2, v + .025], col(0xc8b070, .8 + k.r() * .3))}
 stall(k, 6.6, Hg(6.6, 29.4), 29.4, -PI / 2 - .1, {w: 2.4, cloth: [0x5d6d73, 0xd8cdb2], goods: goods(2)});
 cart(k, 12.4, Hg(12.4, 24.5), 24.5, 2.3, {fill: kk => {for (let i = 0; i < 5; i++) sack(kk, kk.j(.35), .05, -.6 + i * .3, .75, kk.r())}});
 trough(k, 8.4, Hg(8.4, 13.4), 13.4, .4);
 // Straw and dung trodden into the setts where carts stand, and a central gutter.
 for (let i = 0; i < 160; i++) {
  const u = 9 + k.r() * 6, v = 20 + k.r() * 8, y = Hg(u, v) + .03, b = k.r() * PI, l = .1 + k.r() * .3;
  k.quad('plain', [u, y, v], [u + cos(b) * l, y, v + sin(b) * l], [u + cos(b) * l, y, v + sin(b) * l + .025], [u, y, v + .025], col(0xc8b070, .8 + k.r() * .3));
 }
 for (let u = -18; u < 16; u += .6) {
  const v0 = 24 + .3 * sin(u * .2), v1 = 24 + .3 * sin((u + .6) * .2);
  k.quad('plain', [u, Hg(u, v0 - .22) + .025, v0 - .22], [u + .6, Hg(u + .6, v1 - .22) + .025, v1 - .22], [u + .6, Hg(u + .6, v1 + .22) + .025, v1 + .22], [u, Hg(u, v0 + .22) + .025, v0 + .22], col(0x4f4a40), col(0x5a5447));
 }
 // ---- Gatherings: each cluster has a reason to be where it is. -------------
 const people = [], fig = (kind, seed, u, v, face, s = 1) => {const o = env.ctx.make(kind, seed); o.position.set(u, Hg(u, v), v); o.rotation.y = face; if (s !== 1) o.scale.setScalar(s); people.push(o); return o};
 // Militia muster at the roster: a file of the watch facing the board, the sergeant reading names.
 for (let i = 0; i < 6; i++) fig('person', 20 + i, -3 + (i % 3) * 1.25, 37.6 - floor(i / 3) * 1.3, 0);
 fig('person', 31, 2.1, 40.6, -PI / 2 - .3);
 for (let i = 0; i < 4; i++) k.span('oak', [-3.35 + (i % 3) * 1.25, Hg(0, 38), 37.9 - floor(i / 3) * 1.3], [-3.3 + (i % 3) * 1.25, Hg(0, 38) + 2.4, 37.95 - floor(i / 3) * 1.3], .025, .02, col(0x7a6044), 5);
 // Brazier by the muster: iron basket on a tripod, coals.
 {
  const bu = 4.2, bv = 38.2, by = Hg(bu, bv);
  for (let i = 0; i < 3; i++) {const b = i * PI * 2 / 3; k.span('iron', [bu + cos(b) * .45, by, bv + sin(b) * .45], [bu + cos(b) * .2, by + .85, bv + sin(b) * .2], .03, .025, col(0x2e2b29), 4)}
  k.lathe('iron', bu, by + .8, bv, [[0, .12], [.1, .3], [.32, .38]], 9, col(0x34302c));
  k.lathe('fire', bu, by + .95, bv, [[0, .3], [.08, .25], [.14, 0]], 8, col(0xff8a3a));
  env.lights.push({position: new T.Vector3(...env.F.world(bu, bv).flatMap((x, i) => i ? [by + 1.5, x] : [x])), color: 0xff8a3a, intensity: 2.4, distance: 11, night: true, flicker: () => .8 + .2 * sin(performance.now() * .013) * sin(performance.now() * .0071)});
 }
 // Rope Day preparation: two lifting a trestle off the stack, one opening the bunting basket, a clerk with a tally.
 fig('person', 41, -5.8, 36.6, .9); fig('person', 42, -3.4, 36.2, -2.2);
 fig('person', 43, -2.2, 39.4, PI + .3, .95);
 fig('person', 44, 7.6, 33.6, -PI / 2);
 fig('person', 45, 5.6, 34.4, PI / 2 + .4, .72);
 // Crowd at the well: buckets down, talking.
 for (const [u, v, a, sd, sc] of [[4.1, 11.2, .9, 51, 1], [6.9, 11.4, -.8, 52, 1], [6.6, 14.1, -2.5, 53, .96], [3.6, 13.9, 2.4, 54, 1], [2.2, 12.6, 1.6, 55, .72]]) {fig('person', sd, u, v, a, sc); bucket(k, u + .35 * sin(a + 1), Hg(u, v), v + .35 * cos(a + 1), a)}
 // Market traffic at the stalls: keepers behind counters, buyers in front.
 fig('person', 61, -12.2, 8.7, 0); fig('person', 62, -8.6, 8.7, 0); fig('person', 63, -16.9, 15.5, PI / 2);
 for (const [u, v, a, sd] of [[-12.5, 11.2, PI, 64], [-11.4, 11.4, PI + .5, 65], [-8.2, 11.6, PI - .4, 66], [-14.6, 15.8, -PI / 2, 67], [-14.2, 14.6, -PI / 2 - .5, 68]]) fig('person', sd, u, v, a);
 // At the market cross: two sitting on the steps, one reading the notice, a child.
 dress(pose(fig('person', 71, 4.3, 26.4, 2.2), 'sit', {seat: .62}), 71, 171);
 dress(pose(fig('person', 72, 1.8, 26.6, -2.4), 'sit', {seat: .32}), 72, 172);
 dress(pose(fig('person', 73, 3, 27.3, PI), 'fold'), 73, 173);
 dress(pose(fig('person', 74, 1.4, 24.3, -.8), 'child'), 74, 174);
 // Keepers and buyers at the two middle stalls.
 dress(fig('person', 75, -1.6, 20.1, .3), 75, 175);
 dress(pose(fig('person', 76, -.8, 22.1, PI + .3), 'hold'), 76, 176);
 dress(pose(fig('person', 77, -2.4, 22, PI + .6), 'reach'), 77, 177);
 dress(fig('person', 78, 8.5, 21.2, -PI / 2 + .15), 78, 178);
 dress(pose(fig('person', 79, 10.6, 21.8, PI / 2), 'fold'), 79, 179);
 dress(pose(fig('person', 80, 10.4, 20.3, PI / 2 + .5), 'shoulder'), 80, 180);
 // Two talking by the tree's ring seat, one sat on it.
 dress(pose(fig('person', 81, -6.9, 18.6, -2.1), 'sit', {seat: .44}), 81, 181);
 dress(fig('person', 82, -7.6, 20.2, -2.9), 82, 182);
 // The carters at the rank, and a buyer at the fish stall.
 dress(pose(fig('person', 83, -9.2, 33.2, 2.6), 'lean'), 83, 183);
 dress(pose(fig('person', 84, -11.6, 35.6, .2), 'hold'), 84, 184);
 dress(fig('person', 85, 6.2, 29.4, -PI / 2 - .1), 85, 185);
 dress(pose(fig('person', 86, 4.6, 29.9, PI / 2), 'reach'), 86, 186);
 // Carter resting by his handcart.
 fig('sit', 69, 11.2, 23.2, 1.6);
 const crowd = add(bake(people, 'Square gatherings'));
 // Presentation LOD: the baked crowd (about 3k triangles a figure) is not
 // drawn once the camera is far above or beyond the square (overview shots);
 // the gameplay camera never gets that far. No camera change.
 {const [cx, cz] = env.F.world(0, 24), far2 = 85 * 85; env.ticks.push((t, dt, focus, cam) => {if (!cam) return; const dx = cam.position.x - cx, dz = cam.position.z - cz; crowd.visible = dx * dx + dz * dz + (cam.position.y - Hg(0, 24)) ** 2 < far2})}
 // Square lanterns on posts (lit at dusk), each asking the pool for a light.
 for (const [u, v] of [[-16.5, 22], [14.8, 9], [14.8, 36], [-9, 40.4], [-3.5, 8]]) {
  const y0 = Hg(u, v);
  k.span('oak', [u, y0, v], [u, y0 + 2.9, v], .08, .07, col(0x4b3a2a), 6);
  k.box('oak', u + .25, y0 + 2.85, v, .6, .08, .08, col(0x4b3a2a));
  lantern(k, u + .5, y0 + 2.55, v);
  env.lights.push({position: new T.Vector3(...env.F.world(u + .5, v).flatMap((x, i) => i ? [y0 + 2.4, x] : [x])), color: 0xffa04c, intensity: 1.8, distance: 10, night: true, flicker: () => .92 + .08 * sin(performance.now() * .006 + u)});
 }
 firewood(k, 6.8, Hg(6.8, 40.6), 40.6, 1.4, .7, PI);

 add(k.build('Greyharrow tower square'));
 yield;
}
