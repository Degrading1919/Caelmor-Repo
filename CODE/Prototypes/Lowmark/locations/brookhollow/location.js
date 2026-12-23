// Brookhollow as a location module. Built in the town frame (u east, v south)
// inside one rotated group, from its layout (world.json) and Astra's building
// kit and quay. build() is a generator so residency can slice it.
// Flood-night pass (2026-12): merged building clusters, displaced households on
// the dry street, flood dressing in the low lanes, lamplight and braziers.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {house, lamplight} from './buildings.js';
import {waterfront} from './quay.js';
import {kit, wood, cloth} from './props.js';
import {floodMaterial, LAMPS, RINGS} from './water.js';
import {Acc} from '../../kit/geometry.js';
import {creature} from '../../kit/creatures.js';
import {smooth, mix} from '../../core/world.js';

const {sin, cos, abs, min, max, hypot, PI, floor, atan2} = Math, tau = PI * 2;
const C = (k, s = 1) => new T.Color(k).multiplyScalar(s);
const plough = C(0x6e5841), stubble = C(0xb9a466);
const size = {shelter: [14, 10], glass: [9, 8], lamb: [13, 10], mender: [9, 8], home: [8, 7], trade: [11, 8], narrow: [6, 7], wide: [12, 7]};
const STATIC = new Set(['queue', 'door', 'sit', 'stand', 'slip', 'bay']);

function paint(n, fn, repeat = true) {
 const c = document.createElement('canvas'); c.width = c.height = n; fn(c.getContext('2d'), n);
 const t = new T.CanvasTexture(c); if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
}

export default function brookhollow(ctx) {
 const {world, frame: F, def, rng, make, atmosphere} = ctx;
 const {ground, river} = world;
 const cl = def.client;
 const plan = {buildings: cl.buildings, blocks: def.nav.blocks, people: cl.people};
 const {street: STREET, lanes: LANES, flood: FLOOD} = cl;
 const fromTown = (u, v) => F.world(u, v), toTown = (x, z) => F.local(x, z);
 const Hg = (u, v) => ground(...fromTown(u, v));
 const trackC = new T.Color(0x5e5040);
 const lowLane = v => v > 22.5 && v < 58;
 let waterMat = null;
 const floors = [], boxes = [], ticks = [], people = [], hearth = new T.Vector3();
 const flick = (a, b) => () => .86 + .14 * sin(performance.now() * a) * sin(performance.now() * b);
 const fire = {position: new T.Vector3(), color: 0xff8733, intensity: 1.4, distance: 7, flicker: flick(.011, .0037)};
 const inside = {position: new T.Vector3(), color: 0xffa65c, intensity: 1.6, distance: 7.5, flicker: flick(.004, .0071)};
 // Spill from the shelter's open bay onto the cobbles where the queue stands.
 const doorway = {position: new T.Vector3(), color: 0xffb47a, intensity: 1.5, distance: 9, flicker: flick(.003, .0051)};
 const braziers = (cl.braziers || []).slice(0, 2).map((_, i) => ({position: new T.Vector3(), color: 0xff8a3d, intensity: 2.1, distance: 8, flicker: flick(.013 + i * .002, .0043)}));
 let group = null, frameG = null, households = [], casters = [], own = [], lit = false, live = [], glowM = null, flames = [], mirrors = [], ringSrc = [];
 const smoke = {mesh: null, cols: [], n: 0};

 function* build() {
  const r = rng(1931);
  group = new T.Group(); group.name = 'Brookhollow';
  const frame = F.group('Brookhollow frame'); group.add(frame); frameG = frame;
  if (!waterMat) {waterMat = floodMaterial(ctx.time); atmosphere.waters.add(waterMat)}
  const keep = (o, name) => {o.name = name; o.userData.ownMaterial = true; frame.add(o); own.push(o); return o};
  const plainM = new T.MeshLambertMaterial({vertexColors: true, side: T.DoubleSide});
  plainM.name = 'Brookhollow plain';
  yield;

  // ---- Street surface: packed earth and setts, alpha-faded at the edges.
  const setts = paint(512, (c, n) => {
   c.fillStyle = '#8d8172'; c.fillRect(0, 0, n, n);
   for (let y = 0; y < n; y += 22) for (let x = -(y % 44) / 2; x < n; x += 30) {
    const w = 26 + r(-4, 3), h = 19 + r(-3, 2), g = ~~r(112, 152);
    c.fillStyle = `rgb(${g + 6},${g},${g - 12})`; c.globalAlpha = .9; c.beginPath(); c.roundRect(x + r(0, 3), y + r(0, 2), w, h, 5); c.fill();
    c.globalAlpha = .1; c.fillStyle = '#fff8e0'; c.fillRect(x + 4, y + 3, w * .6, 2);
   }
   for (let i = 0; i < 7000; i++) {c.globalAlpha = r(.05, .35); c.fillStyle = r() < .6 ? '#3a2c20' : '#c9b89a'; c.fillRect(r(0, n), r(0, n), r(.5, 3), r(.5, 3))}
   for (let i = 0; i < 40; i++) {c.globalAlpha = .18; c.fillStyle = '#4b3a28'; c.beginPath(); c.ellipse(r(0, n), r(0, n), r(20, 60), r(8, 24), r(0, 3), 0, tau); c.fill()}
  });
  {
   const pos = [], col = [], uv = [], idx = [], du = 1, u0 = -96, u1 = 64, v0 = -8, v1 = 27;
   const nu = Math.round((u1 - u0) / du), nv = Math.round((v1 - v0) / du);
   const mask = (u, v) => {
    let m = smooth(-7.5, -5.2, v) * (1 - smooth(19.5, 21.8, v));
    if (abs(u) < 12.5) m = max(m, smooth(-7.5, -5.2, v) * (1 - smooth(24, 26.5, v)) * (1 - smooth(10, 12.5, abs(u))));
    return m * smooth(u0 + 2, u0 + 15 + 5 * sin(v * .9), u + 3 * sin(v * 1.7 + u * .4)) * (1 - smooth(u1 - 8, u1, u)) * (.62 + .38 * smooth(-.3, .5, sin(u * .21) * cos(v * .33) + sin(u * .05)));
   };
   for (let b = 0; b <= nv; b++) for (let a = 0; a <= nu; a++) {
    const u = u0 + a * du, v = v0 + b * du;
    pos.push(u, Hg(u, v) + .025, v); uv.push(u / 3.2, v / 3.2);
    // Wet setts: dark where the flood licks the revetment top and the slip, and trodden mud by the shelter.
    const wet = 1 - .38 * smooth(15.5, 20.5, v) - .22 * (1 - smooth(1.5, 7, hypot(u - 3, v + 1)));
    col.push(wet, wet * .98, wet * .95, mask(u, v));
   }
   for (let b = 0; b < nv; b++) for (let a = 0; a < nu; a++) {const k = a + b * (nu + 1); idx.push(k, k + nu + 1, k + 1, k + 1, k + nu + 1, k + nu + 2)}
   const g = new T.BufferGeometry();
   g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 4)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
   const m = new T.MeshStandardMaterial({map: setts, vertexColors: true, transparent: true, depthWrite: false, roughness: .9, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
   const o = keep(new T.Mesh(g, m), 'High street setts'); o.receiveShadow = true; o.renderOrder = 2;
  }
  // Standing water on the setts: glossy puddles along the revetment top and the slip catch the lamps.
  {
   const pud = paint(128, c => {c.fillStyle = '#000'; c.fillRect(0, 0, 128, 128); const g = c.createRadialGradient(64, 64, 6, 64, 64, 62); g.addColorStop(0, '#bbb'); g.addColorStop(.6, '#777'); g.addColorStop(1, '#000'); c.fillStyle = g; c.fillRect(0, 0, 128, 128)}, false);
   const geos = [];
   const spots = [];
   for (let i = 0; i < 40; i++) spots.push([r(-90, 60), r(17.5, 21.6), r(.6, 1.9)]);
   for (let i = 0; i < 22; i++) spots.push([r(-11, 11), r(12, 21), r(.7, 2.2)]);
   for (let i = 0; i < 6; i++) spots.push([r(-6, 12), r(-3, 6), r(.4, 1)]);
   for (const [u, v, s] of spots) {
    if (plan.blocks.some(b => abs(u - b[0]) < b[2] && abs(v - b[1]) < b[3])) continue;
    const g = new T.CircleGeometry(1, 12).rotateX(-PI / 2); g.scale(s, 1, s * r(.4, .8)); g.rotateY(r(0, PI)); g.translate(u, Hg(u, v) + .045, v); geos.push(g);
   }
   const m = new T.MeshStandardMaterial({color: 0x3c3f42, roughness: .22, metalness: .1, alphaMap: pud, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3});
   const o = keep(new T.Mesh(mergeGeometries(geos), m), 'Street puddles'); o.renderOrder = 3; o.receiveShadow = true;
  }
  yield;

  // ---- Flood water over the low lanes and margin.
  {
   const g = new T.PlaneGeometry(196, 58, 98, 29).rotateX(-PI / 2); g.translate(-2, 0, 47);
   const uv = g.attributes.uv, p = g.attributes.position;
   const rvA = new Float32Array(p.count);
   // uv.x: depth; uv.y: fade into the river channel, so the still flood meets the moving river softly.
   // rv: nearness to the channel (the flood takes the river's tone there); both ends fade softly up and down the bank.
   for (let i = 0; i < p.count; i++) {const u = p.getX(i), v = p.getZ(i), [x, z] = fromTown(u, v), q = river(x, z); p.setY(i, FLOOD); rvA[i] = 1 - smooth(q.half, q.half + 9, q.d); uv.setXY(i, max(0, min(3, max((FLOOD - Hg(u, v)) * 5.5, 3 - 3 * smooth(q.half + .5, q.half + 4, q.d)))), smooth(q.half - 1.5, q.half + 1, q.d) * (1 - smooth(84, 97, abs(u + 2))))}
   const wet = (u, v) => {const [x, z] = fromTown(u, v), q = river(x, z); return q.d > q.half - 1.5};
   const keepIdx = [], ix = g.index.array;
   for (let k = 0; k < ix.length; k += 3) {let u = 0, v = 0; for (let j = 0; j < 3; j++) {u += p.getX(ix[k + j]) / 3; v += p.getZ(ix[k + j]) / 3} if (wet(u, v)) keepIdx.push(ix[k], ix[k + 1], ix[k + 2])}
   g.setIndex(keepIdx);
   g.setAttribute('rv', new T.BufferAttribute(rvA, 1));
   const o = new T.Mesh(g, waterMat); o.renderOrder = 1; o.name = 'Low lanes flood'; frame.add(o);
  }
  yield;

  // ---- Revetment, lane stairs and slip walls.
  const stone = new Acc(r), stoneC = [0x8a8172, 0x7a7466, 0x9b907d, 0x6f685c];
  function block(u, y, v, w, h, d, k) {
   const a = [u - w / 2, y, v - d / 2], b = [u + w / 2, y, v - d / 2], c = [u + w / 2, y, v + d / 2], e = [u - w / 2, y, v + d / 2];
   const top = a => [a[0], a[1] + h, a[2]], col = C(k, r(.85, 1.12));
   stone.quad(top(e), top(c), top(b), top(a), col.clone().multiplyScalar(1.08));
   stone.quad(e, c, top(c), top(e), col); stone.quad(b, a, top(a), top(b), col.clone().multiplyScalar(.85));
   stone.quad(a, e, top(e), top(a), col.clone().multiplyScalar(.92)); stone.quad(c, b, top(b), top(c), col.clone().multiplyScalar(.92));
  }
  const walls = cl.revetment || [[-92, -52], [-49, -29], [-26, -12.6], [12.6, 22.1], [25.4, 92]];
  for (const [a, b] of walls) {
   for (let row = 0; row < 5; row++) {
    let u = a + (row % 2) * .35;
    while (u < b - .05) {const w = min(b - u, r(.55, 1.15)); block(u + w / 2, -.9 + row * .5, 22.4 + r(-.03, .03), w - .03, .47, .7, stoneC[(r() * 4) | 0]); u += w}
   }
   for (let u = a; u < b - .05; u += .9) block(u + .45, STREET - .02, 22.3, .88, .16, .82, 0x9c9384);
  }
  for (const c of [-50.5, -27.5, 23.75]) {
   for (let s = 0; s < 8; s++) {const v = 19.6 + s * .78, y = 1.45 - (s + 1) * (STREET - LANES) / 8; block(c, y - .3, v + .39, 3, .3 + .02, .8, 0x8f8676)}
   for (const sd of [-1, 1]) for (let s = 0; s < 4; s++) block(c + sd * 1.65, -.7, 20 + s * 1.5, .32, 2.2 - s * .45, 1.5, 0x7a7466);
  }
  for (const sd of [-1, 1]) for (let v = 8; v < 27; v += 1.1) {const y = Hg(sd * 12.8, v); block(sd * 12.9, y - .6, v + .55, .55, .85, 1.08, stoneC[(r() * 4) | 0])}
  for (let u = -92; u < 92; u += 1.05) {if (abs(u) < 4.3 || u > 17) continue; block(u + .5, -.85, 59.4, 1.02, .7 + r(-.03, .03), 1.6, C(stoneC[(r() * 4) | 0], .7).getHex())}   // quay lip drowned a hand under tonight's water
  keep(stone.mesh(plainM, 'Revetment and quay stones'), 'Revetment and quay stones');
  yield;

  // ---- Buildings: Astra's kit per parcel, then merged per material in 32 m
  // street clusters so forty houses cost tens of draw calls, not hundreds.
  const shadowTex = paint(128, c => {const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, '#1d140dcc'); g.addColorStop(.6, '#24180666'); g.addColorStop(1, '#271c0e00'); c.fillStyle = g; c.fillRect(0, 0, 128, 128)}, false);
  const contact = new T.MeshBasicMaterial({map: shadowTex, transparent: true, depthWrite: false});
  const tide = new T.MeshLambertMaterial({vertexColors: true, transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1});
  const buckets = new Map(), contacts = [], pl = new Acc(r), tideP = [], tideC = [], M = new T.Matrix4(), M2 = new T.Matrix4();
  const doors = [];   // [u, v, yaw, low, kind, a, b] for dressing
  let n = 0;
  for (const [kind, u, v, rot, hw, hd, seed, lean = 0, turn = 0] of plan.buildings) {
   const g = house(kind, seed, {lean});
   const corners = [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]].map(([a, b]) => Hg(u + a, v + b));
   const low = lowLane(v), special = ['shelter', 'glass', 'mender', 'lamb'].includes(kind);
   const base = low ? max(...corners) - .02 : max(...corners) - .04;
   // A few degrees off square, so the rows read as built over time, not stamped.
   const yaw = special ? 0 : turn + (((seed * 7919) % 7) - 3) * .004;
   const ang = -rot * PI / 2 + yaw;
   g.position.set(u, base, v); g.rotation.y = ang; g.updateMatrix();
   const cluster = (v < -18 ? 'back' : v < 0 ? 'north' : v < 22.4 ? 'south' : 'lanes') + ' ' + floor((u + 100) / 32);
   for (const m of [...g.children]) {
    m.updateMatrix(); m.geometry.applyMatrix4(M.multiplyMatrices(g.matrix, m.matrix));
    const key = cluster + '|' + m.material.uuid;
    let bk = buckets.get(key); if (!bk) buckets.set(key, bk = {mat: m.material, list: [], cluster});
    bk.list.push(m.geometry);
   }
   const [w0, d0] = size[kind], [w, d] = rot % 2 ? [hd * 2, hw * 2] : [hw * 2, hd * 2];
   doors.push([u, v, ang, low, kind, w0 / 2, d0 / 2, base]);
   // Plinth down to the lowest corner so slopes never show daylight.
   const drop = base - min(...corners) + .6, ca = cos(yaw), sa = sin(yaw);
   const R2 = (x, y, z) => [u + x * ca + z * sa, base + y, v - x * sa + z * ca];
   const A = [-w / 2 - .06, -d / 2 - .06], B = [w / 2 + .06, -d / 2 - .06], Cc = [w / 2 + .06, d / 2 + .06], D = [-w / 2 - .06, d / 2 + .06];
   const kk = low ? 0x3b3934 : 0x766c60;   // low plinths stay dark and wet
   for (const [p, q] of [[A, B], [B, Cc], [Cc, D], [D, A]]) pl.quad(R2(p[0], -drop, p[1]), R2(q[0], -drop, q[1]), R2(q[0], .12, q[1]), R2(p[0], .12, p[1]), C(kk, r(.9, 1.05)));
   contacts.push(new T.PlaneGeometry(w + 2.4, d + 2.4).rotateX(-PI / 2).rotateY(yaw).translate(u, Hg(u, v) + .04, v));
   boxes.push([u, v, w / 2, d / 2, base + 6.5]);
   if (low) {
    // Tide mark: dark wet band to well above tonight's water, softening upward.
    const o = .07, ys = [-.1, .5, 1.25];
    const ring = [[-w / 2 - o, -d / 2 - o], [w / 2 + o, -d / 2 - o], [w / 2 + o, d / 2 + o], [-w / 2 - o, d / 2 + o], [-w / 2 - o, -d / 2 - o]];
    for (let q = 0; q < 4; q++) for (let s = 0; s < 2; s++) {
     const [a0, b0] = ring[q], [a1, b1] = ring[q + 1], y0 = FLOOD - base + ys[s], y1 = FLOOD - base + ys[s + 1], al0 = s ? .62 : .92, al1 = s ? 0 : .62;
     for (const [x, y, z] of [[a0, y0, b0], [a1, y0, b1], [a1, y1, b1], [a0, y0, b0], [a1, y1, b1], [a0, y1, b0]]) tideP.push(...R2(x, y, z));
     for (const al of [al0, al0, al1, al0, al1, al1]) tideC.push(.075, .062, .045, al);
    }
   }
   if (++n % 3 === 0) yield;
  }
  for (const {mat, list, cluster} of buckets.values()) {
   const geo = mergeGeometries(list); list.forEach(x => x.dispose()); geo.computeBoundingSphere();
   const o = new T.Mesh(geo, mat); o.receiveShadow = true; o.castShadow = !/glass|firelight|paint/.test(mat.name); o.name = 'Brookhollow ' + cluster + ' / ' + mat.name; frame.add(o); own.push(o); if (o.castShadow) casters.push(o);
  }
  keep(pl.mesh(plainM, 'Plinths'), 'Plinths');
  {const o = new T.Mesh(mergeGeometries(contacts), contact); o.name = 'Contact shadows'; o.renderOrder = 2; frame.add(o); own.push(o); o.userData.ownMaterial = true}
  {
   const bg = new T.BufferGeometry(); bg.setAttribute('position', new T.Float32BufferAttribute(tideP, 3)); bg.setAttribute('color', new T.Float32BufferAttribute(tideC, 4)); bg.computeVertexNormals();
   const band = keep(new T.Mesh(bg, tide), 'Tide marks'); band.renderOrder = 3;
  }
  yield;

  // ---- Quay, boats, drying racks and the reed margin (Astra).
  const quay = new T.Group(); quay.name = 'Brookhollow quay';
  waterfront(quay, (u, v) => Hg(u, v), ticks);
  quay.traverse(o => {if (o.isMesh) o.userData.ownMaterial = true});
  frame.add(quay); own.push(quay);
  {
   const g = [];
   for (const [x, z, L, w] of [[-6.48, 76.28, 6.09, 1.55], [5.97, 78.7, 4.15, .99]]) {
    const [wx, wz] = fromTown(x, z), lvl = world.water(wx, wz), y = (isFinite(lvl) ? lvl : FLOOD) + .015;
    const ring = new T.RingGeometry(.86, 1.22, 40, 1).rotateX(-PI / 2), p = ring.attributes.position, c = [];
    for (let i = 0; i < p.count; i++) {const px = p.getX(i), pz = p.getZ(i), rr = hypot(px, pz); p.setXYZ(i, x + px * (w + .2), y, z + pz * (L + .25)); c.push(.04, .05, .05, rr < 1 ? .85 : 0)}
    ring.setAttribute('color', new T.Float32BufferAttribute(c, 4)); ring.deleteAttribute('uv'); ring.deleteAttribute('normal'); g.push(ring);
   }
   const o = new T.Mesh(mergeGeometries(g), new T.MeshBasicMaterial({vertexColors: true, transparent: true, depthWrite: false, fog: true}));
   o.name = 'Hull waterlines'; o.renderOrder = 3; frame.add(o); own.push(o);
  }
  yield;

  // ---- Storytelling props.
  const props = new Acc(r), P = kit(props, r);
  const {box} = P;
  const glows = [];                       // lantern glows
  const glow = (u, y, v, s = 1) => glows.push(u, y, v, s);
  // Lights the flood mirrors, and things standing in it that throw ripple rings (town u, y, v).
  const mirror = (u, y, v, k = 1) => mirrors.push([u, y, v, k]);
  const ripple = (u, v, rad = .5, k = .6, o = null) => ringSrc.push({u, v, rad, k, o});

  // Low-lane doors: sandbag walls, a board across the doorway, lantern reflections.
  for (const [u, v, ang, low, kind, a, b, base] of doors) {
   const dx = kind === 'home' || kind === 'narrow' ? -.73 : -a + 1.46;
   const W = (x, z) => [u + x * cos(ang) + z * sin(ang), v - x * sin(ang) + z * cos(ang)];
   const [lu, lv] = W(dx + 1.09, b + .48);
   if (low) {
    const [su, sv] = W(dx, b + .62);
    if (kind !== 'lamb') {P.sandbags(su, Hg(su, sv), sv, ang, 5, 3); const [bu, bv] = W(dx, b + .2); box(bu, base + .55, bv, 1.85, .16, .05, 0x5b4330, ang)}
    mirror(lu, base + 1.92, lv, 1.1);
    const [wu, wv] = W(kind === 'home' || kind === 'narrow' ? 1.94 : .96, b + .1); mirror(wu, base + 1.55, wv, .75);
    const [pu, pv] = W(dx - 1.1, b + .7); ripple(pu, pv, .45, .45);
   }
   glow(lu, base + 1.92, lv, .9);
  }
  // Floating wrack: planks, straw mats, a basket, barrels on their sides, a door.
  const floaters = new Acc(r), F2 = kit(floaters, r);
  const free = (u, v, m = .5) => !plan.blocks.some(b => abs(u - b[0]) < b[2] + m && abs(v - b[1]) < b[3] + m) && Hg(u, v) < FLOOD - .15;
  for (let i = 0; i < 70; i++) {
   const u = r(-80, 64), v = r(24, 58), a = r(0, PI); if (!free(u, v)) continue;
   const pick = r();
   if (pick < .5) {const l = r(.6, 2.4); F2.box(u, FLOOD - .03, v, l, .06, r(.14, .26), wood[i % 4], a)}
   else if (pick < .65) F2.barrel(u, FLOOD - .4, v, r(.9, 1.1), 1, a);
   else if (pick < .78) {for (let k = 0; k < 6; k++) {const b = a + r(-.4, .4), l = r(.4, 1); F2.box(u + r(-.4, .4), FLOOD - .02, v + r(-.4, .4), l, .02, .05, 0x9a8a5a, b)}}
   else if (pick < .86) F2.basket(u, FLOOD - .2, v, 0xa98a55, 1);
   else if (pick < .93) F2.box(u, FLOOD - .25, v, .6, .32, .45, 0x9d7a52, a, .2);
   else F2.box(u, FLOOD - .02, v, .9, .05, 1.9, 0x5d4a37, a);
  }
  const drift = keep(floaters.mesh(plainM, 'Flood debris'), 'Flood debris');
  ticks.push(t => {drift.position.y = .02 * sin(t * 1.1); drift.position.x = .05 * sin(t * .23)});
  {
   const chair = new Acc(r), k = C(0x7b5a3a);
   const leg = (x, z) => chair.span([x, -.25, z], [x, .2, z], .025, .025, k, 5);
   for (const x of [-.2, .2]) for (const z of [-.2, .2]) leg(x, z);
   chair.span([-.22, .2, -.22], [.22, .2, -.22], .03, .03, k, 4); chair.span([-.22, .2, .22], [.22, .2, .22], .03, .03, k, 4);
   for (let i = 0; i < 5; i++) chair.span([-.22 + i * .11, .21, -.22], [-.22 + i * .11, .21, .22], .028, .028, C(0x9a7650), 4);
   for (const x of [-.2, .2]) chair.span([x, .2, -.22], [x * .95, .75, -.26], .025, .022, k, 5);
   for (const y of [.45, .62, .74]) chair.span([-.2, y, -.24], [.2, y, -.25], .02, .02, k, 4);
   const o = keep(chair.mesh(plainM, 'Floating chair'), 'Floating chair'); o.position.set(-5.5, -.12, 37.5); o.scale.setScalar(1.3);
   ticks.push(t => {o.position.y = -.12 + .02 * sin(t * 1.3); o.rotation.y = .4 + .08 * sin(t * .21); o.rotation.z = .03 * sin(t * .9)});
  }
  // Guide rope along the central lane for waders, on posts driven between the cobbles.
  {
   let prev = null;
   for (let v = 24; v <= 56; v += 4) {
    const u = -4.1 + .2 * sin(v), y = Hg(u, v);
    P.rod([u, y - .1, v], [u, FLOOD + 1.15, v], .05, 0x5b4330); ripple(u, v, .4, .55);
    const top = [u, FLOOD + 1.05, v];
    if (prev) {let p = prev; for (let i = 1; i <= 5; i++) {const t = i / 5, q = [prev[0] + (top[0] - prev[0]) * t, prev[1] + (top[1] - prev[1]) * t - .9 * .35 * t * (1 - t), prev[2] + (top[2] - prev[2]) * t]; props.span(p, q, .018, .018, C(0xc8a46e), 4); p = q}}
    prev = top;
   }
  }
  // Barrels by the shelter, Nan's stores, the pump, the gate post and the tan-yard notice.
  for (const [u, v] of [[-8.6, -4.4], [-8.1, -3.5], [8.4, -4.2], [9.1, -3.6], [8.7, -2.7], [-3.4, 21.8]]) P.barrel(u, Hg(u, v), v);
  for (let i = 0; i < 10; i++) box(-10.6 + (i % 4) * .62, Hg(-10, -3.4) + floor(i / 4) * .32, -3.4 + (i % 2) * .1, .58, .3, .4, 0xb59a6a, r(-.1, .1));
  {
   // Nan's crate: barley sacks, a basket of roots, the salt crock.
   const u = 6.3, v = -2.9, y = Hg(u, v);
   P.crate(u, y, v, .2, .9); P.sack(u - .15, y + .72, v - .1, 0xb39a6c, .8); P.sack(u + .22, y + .72, v + .12, 0xa48c62, .7);
   P.basket(u + .85, y, v + .3, 0xa98a55, 1.1); for (let i = 0; i < 7; i++) box(u + .85 + r(-.12, .12), y + .3, v + .3 + r(-.12, .12), .12, .1, .1, 0x8a5a3a, r(0, 3));
   P.barrel(u - .75, y, v + .45, .55);
  }
  for (const [kind, u, v, rot] of plan.buildings) {
   if (rot !== 0 || v > -3 || v < -12 || kind === 'shelter' || r() < .25) continue;
   const fv = v + size[kind][1] / 2 + .45, y = Hg(u, fv) + 3.1;
   for (let i = 0; i < 3; i++) {const x = u - 2.5 + i * 1.6 + r(-.2, .2), c = C(cloth[(r() * 5) | 0]), w = r(.55, .8), h = r(.7, 1.15); props.quad([x - w, y, fv], [x + w, y, fv], [x + w * .95, y - h, fv + .05], [x - w * .95, y - h * 1.03, fv + .05], c)}
  }
  props.span([2.5, Hg(2.5, -4), -4], [2.5, Hg(2.5, -4) + 1.5, -4], .16, .13, C(0x5b4b3c), 7);
  props.span([2.5, Hg(2.5, -4) + 1.3, -4], [3.2, Hg(2.5, -4) + 1.55, -4], .04, .04, C(0x3a3634), 5);
  box(2.5, Hg(2.5, -4) - .1, -4, 1.9, .5, 1.9, 0x7f776a);
  props.span([-87.5, Hg(-87.5, 6), 6], [-87.5, Hg(-87.5, 6) + 1.55, 6], .11, .1, C(0x8f7f68), 6);
  for (let i = 0; i < 5; i++) box(-87.5, Hg(-87.5, 6) + .5 + i * .18, 6.1, .2, .02, .05, 0xeae4d2);
  props.span([68, Hg(68, 8), 8], [68, Hg(68, 8) + 2.2, 8], .07, .07, C(0x5b4330), 5);
  box(68, Hg(68, 8) + 1.5, 8, 1.4, .55, .05, 0x5b4636);
  // The slip: a sandbag wall laid across where the water stopped, a skiff hauled up, oars.
  for (const [u0, u1] of [[-11.8, -6.4], [5.2, 11.8]]) for (let u = u0; u < u1; u += 2.6) P.sandbags(u + 1.3, Hg(u + 1.3, 18.6), 18.6 + .15 * sin(u), .03 * sin(u * 3), 5, 2);
  P.skiff(-8.6, Hg(-8.6, 14.2) + .16, 14.2, 1.4, 3.4, .6, 0x5d4a37);
  for (const s of [-1, 1]) P.rod([-7.2 + s * .3, Hg(-7.2, 12) + .05, 12], [-6.9 + s * .5, Hg(-7, 12) + .1, 14.4], .03, 0x8a6a48);
  // Wrack line where the flood reached on the slip: reed straw and sticks.
  for (let i = 0; i < 260; i++) {
   const u = r(-12, 12), v = 20.2 + .5 * sin(u * .7) + r(-.45, .45), y = Hg(u, v) + .02, a = r(0, tau), l = r(.15, .7);
   props.quad([u, y, v], [u + cos(a) * l, y + .01, v + sin(a) * l], [u + cos(a) * l, y + .03, v + sin(a) * l + .03], [u, y + .02, v + .03], C(r() < .7 ? 0x9a8a5a : 0x4b3d2c, r(.8, 1.2)));
  }
  yield;

  // ---- The displaced: household goods heaped on the dry street, handcarts, braziers.
  for (const [u, v, hw, hd] of cl.salvage || []) {
   const y = Hg(u, v), a = r(-.3, .3);
   P.chest(u - hw * .45, y, v - hd * .2, a);
   P.table(u + hw * .2, y, v, a + .1, true);
   P.chair(u + hw * .5, y + .76, v - .1, a + 1.2, 0x7b5a3a);
   P.chair(u - hw * .1, y + .64, v + hd * .1, a + 2.6, 0x8a6a48, 1);
   P.roll(u - hw * .6, y + .64, v - hd * .2, a + .1, undefined, .9);
   P.roll(u + hw * .9, y, v + hd * .6, a + 1.5);
   P.sack(u + hw * 1.0, y, v - hd * .5); P.bundle(u - hw * 1.0, y, v + hd * .5, a + .5);
   P.basket(u + hw * .1, y, v + hd * .9, 0xa98a55, .9);
   box(u - hw * .2, y, v - hd * .9, .5, 1.3, .32, 0x6f5139, a + .05, -.18);  // a dresser propped against the pile
  }
  for (const [u, v, a] of cl.handcarts || []) P.handcart(u, Hg(u, v), v, a, true);
  const brz = cl.braziers || [];
  for (const [u, v] of brz) {
   P.brazier(u, Hg(u, v), v);
   // Seats and belongings round the fire: stools, a bench plank, bundles.
   for (let i = 0; i < 3; i++) {const t = r(0, tau), d = r(1.6, 2.1); P.bundle(u + d * cos(t), Hg(u, v), v + d * sin(t), t, undefined, r(.7, 1))}
   P.roll(u + r(-1.5, 1.5), Hg(u, v), v + r(1.2, 1.6), r(0, 3));
  }
  // Street lanterns on posts; their glow and puddle reflections.
  for (const [u, v] of cl.lanterns || []) {const y = Hg(u, v), [x, yy, z] = P.lanternPost(u, y, v, 2.6, .5, v < 5 ? PI / 2 : -PI / 2); glow(x, yy, z, 1.1)}
  // Shelter interior: Nan's trunk under the loft, and the pantry lanterns' glow.
  {
   const u = .1, v = -8.7, y = Hg(u, v) + .18;
   P.chest(u, y, v, 0, 0x84482e);
   const hen = creature('goose'); hen.scale.setScalar(.42); hen.position.set(u + .1, y + .62, v); hen.rotation.y = .6; hen.name = 'Duchess';
   hen.traverse(o => {if (o.isMesh) {o.castShadow = false; o.userData.ownMaterial = true}}); frame.add(hen); own.push(hen);
   ticks.push(t => {hen.rotation.y = .6 + .5 * sin(t * .4) * (sin(t * .13) > .6 ? 1 : 0)});
   for (const s of [-1, 1]) glow(s * 2.42, Hg(0, -4.5) + 2.5, -4.41, .9);
  }
  yield;

  // ---- The Drowned Lamb's river door, mooring on the quay lip, quay lanterns.
  {
   const ly = .14;
   for (let u = -19.4; u < -6.6; u += .26) box(u, ly - .08, 51.95, .24, .08, 1.7, [0x6f5139, 0x7a5a3c, 0x5b4330][(r() * 3) | 0], 0);
   for (const u of [-19.2, -15, -10.8, -6.8]) for (const v of [51.2, 52.7]) P.rod([u, Hg(u, v) - .2, v], [u, ly - .02, v], .09, 0x3a2c22, 6);
   for (let s = 0; s < 3; s++) box(-8.2, ly - .2 - s * .2, 53.1 + s * .32, 1.4, .1, .32, 0x5b4330, 0);
   // The river door is shut and barred.
   box(-18.04, Hg(-18, 51) + .7, 51.22, 2.1, .14, .07, 0x4b3a2a, 0); box(-18.04, Hg(-18, 51) + 1.5, 51.22, 2.1, .14, .07, 0x4b3a2a, 0);
   P.rod([-10.8, ly, 52.9], [-10.8, ly + 1.1, 52.9], .1, 0x4b3a2a, 6);
   const [lx, lyy, lz] = P.lanternPost(-16.2, ly, 52.6, 2.3, .4, -PI / 2); glow(lx, lyy, lz, 1); mirror(lx, lyy, lz, 1.2); mirror(-16.3, 1.75, 51.25, .9); mirror(-9.2, 1.75, 51.25, 1.1); mirror(-12.6, 4.4, 51.4, .6);
   for (const u of [-19.2, -15, -10.8, -6.8]) ripple(u, 52.7, .45, .5);
   P.skiff(-12.5, FLOOD, 54.4, .05, 3.4, .6);
   const [ru, rv] = [-10.8, 52.9]; props.span([ru, ly + .8, rv], [-11, FLOOD + .25, 54.2], .016, .016, C(0xc8a46e), 4);
  }
  for (const u of [-40, -33, -24, -12, 9.5]) {
   P.rod([u, -.4, 59.6], [u, .72, 59.6], .13, 0x3a2c22, 7); ripple(u, 59.6, .5, .5);
   props.span([u - .12, .55, 59.6], [u + .12, .55, 59.6], .15, .15, C(0x3b3530), 6);
  }
  P.skiff(-36.5, FLOOD - .02, 61.4, .08, 3.8, .66, 0x5d4a37); props.span([-35, .6, 59.6], [-35.2, FLOOD + .25, 61.1], .016, .016, C(0xc8a46e), 4);
  P.skiff(-19.5, FLOOD - .02, 60.9, -.12, 3.2, .58); props.span([-24, .6, 59.6], [-20.8, FLOOD + .25, 60.8], .016, .016, C(0xc8a46e), 4);
  for (const [u, v] of [[4.3, 63.2], [-4.3, 62.8], [3.9, 84.6]]) {const [x, y, z] = P.lanternPost(u, .3, v, 2.4, .42, u > 0 ? 0 : PI); glow(x, y, z, 1.1); mirror(x, y, z, 1.3)}
  {const [x, y, z] = [-3.16, 4.3, 72.64]; glow(x + .3, y, z, .8)}
  // Cargo set down at the pier head out of the wet: crates, casks, sacks, a basket.
  for (const [u, v, a, st] of [[-4.7, 60.3, .2, 1], [-5.3, 61.4, -.3, 0], [-3.9, 61.9, .5, 0], [4.9, 60.4, -.2, 1], [5.6, 61.6, .4, 0]]) {const y = Hg(u, v); P.crate(u, y, v, a, .72); if (st) P.crate(u + .05, y + .58, v - .05, a + .4, .6)}
  for (const [u, v] of [[4.2, 61.4], [3.7, 60.7], [-6.4, 62.1]]) P.barrel(u, Hg(u, v), v, .95);
  for (const [u, v, k] of [[5.9, 59.9, 0xa48c62], [6.6, 60.4, 0x8f7a55], [-5.9, 59.8, 0xa48c62]]) P.sack(u, Hg(u, v) + .02, v, k);
  P.basket(-3.3, Hg(-3.3, 60.6), 60.6, 0xa98a55, 1);
  keep(props.mesh(plainM, 'Brookhollow props'), 'Brookhollow props');
  {
   const board = paint(256, c => {c.fillStyle = '#4e3b2c'; c.fillRect(0, 0, 256, 256); c.fillStyle = '#efe2c4'; c.font = 'bold 44px Georgia'; c.textAlign = 'center'; c.fillText('NO HIDES', 128, 100); c.fillText('AFTER DARK', 128, 160)}, false);
   const o = new T.Mesh(new T.PlaneGeometry(1.3, .5), new T.MeshLambertMaterial({map: board})); o.position.set(68, Hg(68, 8) + 1.78, 8.04); keep(o, 'Tan-yard notice');
  }
  yield;

  // ---- Carts the flood caught: sunk to the axles in the lanes.
  for (const [u, v, a] of cl.wrecks || []) {
   ripple(u, v, 1.4, .5);
   const o = make('cart', 3 + floor(abs(u))); o.position.set(u, Hg(u, v) - .42, v); o.rotation.set(.05, a + PI / 2, .14);
   o.traverse(m => {if (m.isMesh) {m.castShadow = true; m.receiveShadow = true}}); frame.add(o); own.push(o);
  }

  // ---- Lamp glows (one Points draw), lamp reflections on the flood (one mesh), brazier flames.
  {
   const tex = paint(64, c => {const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff2d0'); g.addColorStop(.18, '#ffc06acc'); g.addColorStop(.5, '#ff8a3033'); g.addColorStop(1, '#ff6a2000'); c.fillStyle = g; c.fillRect(0, 0, 64, 64)}, false);
   const pos = []; for (let i = 0; i < glows.length; i += 4) pos.push(glows[i], glows[i + 1], glows[i + 2]);
   for (const [u, v] of brz) pos.push(u, Hg(u, v) + 1.1, v);
   pos.push(2.4, Hg(2.4, -4.2) + .7, -4.2);
   const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(pos, 3));
   glowM = new T.PointsMaterial({map: tex, size: 2.6, sizeAttenuation: true, transparent: true, depthWrite: false, blending: T.AdditiveBlending, color: 0xffb070, opacity: 0, fog: true});
   const o = new T.Points(g, glowM); o.name = 'Lamp glows'; o.renderOrder = 6; o.frustumCulled = false; keep(o, 'Lamp glows');
  }
  {
   const tex = paint(64, c => {const g = c.createRadialGradient(32, 46, 2, 32, 40, 30); g.addColorStop(0, '#fff4c0'); g.addColorStop(.35, '#ffb040'); g.addColorStop(.7, '#e0501855'); g.addColorStop(1, '#a0200000'); c.fillStyle = g; c.beginPath(); c.moveTo(32, 2); c.quadraticCurveTo(58, 40, 32, 62); c.quadraticCurveTo(6, 40, 32, 2); c.fill()}, false);
   const fm = new T.MeshBasicMaterial({map: tex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide});
   for (const [u, v] of brz) {
    const g = mergeGeometries([0, 1, 2].map(i => new T.PlaneGeometry(.7, 1).rotateY(i * PI / 3).translate(0, .5, 0)));
    const o = new T.Mesh(g, fm); o.position.set(u, Hg(u, v) + .74, v); o.name = 'Brazier flame'; frame.add(o); own.push(o); flames.push(o);
    const coals = new T.Mesh(new T.CircleGeometry(.3, 10).rotateX(-PI / 2), new T.MeshBasicMaterial({color: 0xff6a20})); coals.position.set(u, Hg(u, v) + .75, v); coals.userData.ownMaterial = true; frame.add(coals); own.push(coals);
   }
   ticks.push(t => flames.forEach((o, i) => {o.scale.set(1 + .08 * sin(t * 9 + i), .85 + .2 * sin(t * 7.3 + i * 2) * sin(t * 3.1 + i), 1); o.rotation.y = t * .6 + i}));
  }
  yield;

  // ---- Kitchen, brazier and chimney smoke: one instanced billboard draw.
  const puff = paint(128, c => {const p = c.createRadialGradient(64, 64, 0, 64, 64, 64); p.addColorStop(0, 'white'); p.addColorStop(.36, '#ffffffb0'); p.addColorStop(1, '#ffffff00'); c.fillStyle = p; c.fillRect(0, 0, 128, 128)}, false);
  const col = (u, y, v, n, rise, spread, op = .22) => {smoke.cols.push({u, y, v, n, rise, spread, op, at: smoke.n}); smoke.n += n};
  col(2.4, Hg(2.4, -2.3) + 1.2, -4.3, 18, 9, 2.8, .26);
  for (const [u, v] of brz) col(u, Hg(u, v) + 1.3, v, 8, 4.5, 1.2, .16);
  for (const [kind, u, v, rot] of plan.buildings) if (r() < .34 && kind !== 'shelter' && !lowLane(v)) col(u + (rot % 2 ? 0 : 1.84), Hg(u, v) + 8.6, v - 1.5, 8, 5, 1.6, .2);
  {
   const m = new T.MeshBasicMaterial({map: puff, transparent: true, depthWrite: false, color: 0xd6d0c4});
   m.onBeforeCompile = s => {s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.a *= vColor.r;')};
   m.customProgramCacheKey = () => 'brookhollow-smoke';
   const o = new T.InstancedMesh(new T.PlaneGeometry(1, 1), m, smoke.n);
   o.instanceColor = new T.InstancedBufferAttribute(new Float32Array(smoke.n * 3), 3);
   o.frustumCulled = false; o.renderOrder = 7; smoke.mesh = keep(o, 'Smoke');
  }
  const [hx, hz] = fromTown(2.4, -4.1); hearth.set(hx, Hg(2.4, -2.3) + 1, hz); fire.position.copy(hearth);
  {const [x, z] = fromTown(0, -7.3); inside.position.set(x, Hg(0, -7.3) + 2.6, z)}
  {const [x, z] = fromTown(-.6, -3.2); doorway.position.set(x, Hg(-.6, -3.2) + 2.3, z)}
  braziers.forEach((b, i) => {const [u, v] = brz[i], [x, z] = fromTown(u, v); b.position.set(x, Hg(u, v) + 1.4, z)});
  yield;

  // ---- Residents. Households that wait, sit or queue are posed once and
  // merged; walkers, waders, carriers and the skiffs stay live.
  const statics = [], seats = new Acc(r), S = kit(seats, r);
  const near = (u, v) => brz.reduce((b, p) => hypot(p[0] - u, p[1] - v) < hypot(b[0] - u, b[1] - v) ? p : b, brz[0] || [u, v + 1]);
  const carry = [[[-27.5, 25], [-27.5, 21], [-25.5, 17], [-25.5, 7], [-6, -.5]], [[23.75, 25], [23.75, 21], [24, 16], [24, 6], [8.5, 2]], [[-50.5, 25], [-50.5, 21.3], [-56, 21.3], [-56, 9], [-30, 3.5]], [[0, 31], [0, 18], [0, 6], [3.5, .5]]];
  let seed = 41, ci = 0;
  for (const [role, u, v, rad] of plan.people) {
   const s = (seed++ % 11) + 1;
   if (STATIC.has(role)) {
    const sit = role === 'sit' || role === 'bay';
    const o = make(sit ? 'sit' : 'person', s);
    let face = 0, y = Hg(u, v);
    if (role === 'queue') face = atan2(2.4 - u, -3.6 - v) + r(-.3, .3);
    else if (role === 'door') face = v < 2 ? r(-.4, .4) : PI + r(-.4, .4);
    else if (role === 'slip') face = r(-.5, .5);
    else if (role === 'bay') {face = r(-.6, .6); y += .14}
    else {const [bu, bv] = near(u, v); face = atan2(bu - u, bv - v) + r(-.25, .25)}
    if (role === 'sit') S.box(u, y, v, .42, .4, .38, 0x6f5139, face);
    o.position.set(u, y, v); o.rotation.y = face; o.userData.tick?.(r(0, 9), false);
    // The kit's seated figure is always the same household: give each sitter their own smock, collar and hair.
    if (sit) o.userData.recolor = [[0x778067, [0x744037, 0x527073, 0x8d654b, 0x886c3e, 0x5d5740, 0x685441, 0x405564][s % 7]], [0xa19474, [0x938059, 0x525044, 0x975541, 0xccac71, 0x584039, 0x657069][s % 6]], [0x83472c, [0x433028, 0x322522, 0x533420, 0x97866b, 0x563020][s % 5]], [0xbc8460, [0xc89165, 0xd39e77, 0xa46949, 0xe4b990, 0x90593f][s % 5]]].map(([a, b]) => [C(a), C(b)]);
    statics.push(o);
   } else {
    let o;
    if (role === 'pole') {
     o = new T.Group(); const sk = new Acc(r), K = kit(sk, r); K.skiff(0, 0, 0, 0, 3.6, .64);
     K.rod([-.95, 1.35, .25], [-2.3, -1.1, .55], .03, 0x8a6a48); K.bundle(.6, -.06, 0, .2); K.roll(1.1, -.06, .1, 1.3);
     o.add(sk.mesh(plainM, 'Skiff')); const man = make('person', s); man.position.set(-.8, -.1, 0); man.rotation.y = PI / 2 - .4; o.add(man); o.userData.man = man;
    } else {
     o = make('person', s);
     if (role === 'carry' || role === 'wader' && s % 2) {const b = new Acc(r), K = kit(b, r); K.bundle(0, 1.15, -.22, 0, cloth[s % cloth.length], .9); o.add(b.mesh(plainM, 'Carried bundle'))}
    }
    frame.add(o); own.push(o);
    const meshes = []; o.traverse(m => {if (m.isMesh) {meshes.push(m); m.castShadow = true; m.receiveShadow = true}});
    if (role === 'wader' || role === 'pole') ripple(u, v, role === 'pole' ? 1.1 : .55, role === 'pole' ? .7 : .8, o);
    live.push({o, role, u, v, rad, meshes, path: role === 'carry' ? carry[ci++ % carry.length] : null, phase: r(0, tau), speed: role === 'wader' ? .35 : role === 'street' ? .55 : role === 'carry' ? .8 : role === 'pole' ? .45 : .25, shown: true, shadow: true});
    people.push(o);
   }
   if ((statics.length + live.length) % 6 === 5) yield;
  }
  keep(seats.mesh(plainM, 'Stools'), 'Stools');
  // Bake the posed households, one mesh per material.
  {
   const bk = new Map();
   for (const o of statics) {
    o.updateMatrixWorld(true);
    const zone = o.position.x < -14 ? 'west' : o.position.x > 14 ? 'east' : 'shelter';
    o.traverse(m => {
     if (!m.isMesh) return;
     let g = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone();
     g.applyMatrix4(m.matrixWorld);
     const rc = o.userData.recolor, ca = g.attributes.color;
     if (rc && ca) for (let i = 0; i < ca.count; i++) {
      const R0 = ca.getX(i), G0 = ca.getY(i), B0 = ca.getZ(i);
      for (const [from, to] of rc) {const q = R0 / from.r; if (abs(G0 - from.g * q) < .004 && abs(B0 - from.b * q) < .004) {ca.setXYZ(i, to.r * q, to.g * q, to.b * q); break}}
     }
     const sig = zone + '|' + m.material.uuid + '|' + Object.keys(g.attributes).sort().map(k => k + g.attributes[k].itemSize).join();
     for (const k of Object.keys(g.attributes)) if (!['position', 'normal', 'uv', 'color'].includes(k)) g.deleteAttribute(k);
     let b = bk.get(sig); if (!b) bk.set(sig, b = {mat: m.material, list: [], zone}); b.list.push(g);
    });
   }
   for (const {mat, list, zone} of bk.values()) {const g = mergeGeometries(list); if (!g) continue; g.computeBoundingSphere(); const o = new T.Mesh(g, mat); o.castShadow = false; o.receiveShadow = true; o.name = 'Households ' + zone + ' / ' + mat.name; frame.add(o); own.push(o); households.push(o)}
  }
  const pathLen = p => p.reduce((s, q, i) => i ? s + hypot(q[0] - p[i - 1][0], q[1] - p[i - 1][1]) : 0, 0);
  for (const p of live) if (p.path) p.len = pathLen(p.path);
  ticks.push((t, dt) => {
   for (const p of live) {
    if (!p.shown) continue;
    let u = p.u, v = p.v, walk = false;
    if (p.path) {
     // Ping-pong along the carry path, resting a moment at each end.
     const cyc = p.len * 2 / p.speed + 8, k = ((t + p.phase * 20) % cyc), out = k < cyc / 2;
     let d = min(p.len, max(0, ((out ? k : k - cyc / 2) - 2) * p.speed)); if (!out) d = p.len - d;
     walk = d > 0 && d < p.len; let du = 0, dv = 1;
     for (let i = 1; i < p.path.length; i++) {const [a0, b0] = p.path[i - 1], [a1, b1] = p.path[i], l = hypot(a1 - a0, b1 - b0); if (d <= l || i === p.path.length - 1) {const f = min(1, d / l); u = a0 + (a1 - a0) * f; v = b0 + (b1 - b0) * f; du = (a1 - a0) * (out ? 1 : -1); dv = (b1 - b0) * (out ? 1 : -1); break} d -= l}
     p.o.rotation.y = atan2(du, dv);
    } else if (p.role === 'pole') {
     const a = t * p.speed / p.rad + p.phase; u = p.u + cos(a) * p.rad; v = p.v + sin(a) * 2;
     p.o.position.set(u, FLOOD + .02 * sin(t * 1.4), v); p.o.rotation.y = atan2(-cos(a) * 2, -sin(a) * p.rad); p.o.rotation.z = .02 * sin(t * 1.1);
     p.o.userData.man.userData.tick?.(t, false);
     continue;
    } else if (p.role === 'street' || p.role === 'wader' || p.role === 'back') {
     const a = t * p.speed / max(1, p.rad) + p.phase, w = (sin(t * .21 + p.phase) + 1) * .5 > .3;
     u = p.u + cos(a) * p.rad; v = p.v + sin(a * .7) * p.rad * .35; walk = w;
     if (!w) {u = p.u + cos(p.phase) * p.rad; v = p.v}
     p.o.rotation.y = atan2(-p.rad * sin(a), p.rad * .35 * .7 * cos(a * .7));
    } else p.o.rotation.y = p.phase + .3 * sin(t * .3 + p.phase);
    p.o.position.set(u, Hg(u, v), v);
    p.o.userData.tick?.(t, walk);
   }
  });
  return group;
 }

 const lensPoint = new T.Vector3(), camQ = new T.Quaternion(), frameQ = new T.Quaternion(), mtx = new T.Matrix4(), pv = new T.Vector3(), sv = new T.Vector3();
 let tickN = 0;
 // Show the nearest walkers; shadows only close to the camera.
 function cull(cam) {
  const [cu, cv] = toTown(cam.position.x, cam.position.z);
  const order = live.map(p => [hypot(p.o.position.x - cu, p.o.position.z - cv), p]).sort((a, b) => a[0] - b[0]);
  // Seated and queuing households drop out only from far overview distances.
  for (const o of households) {const c = o.geometry.boundingSphere.center; o.visible = hypot(c.x - cu, c.z - cv) < 88 + o.geometry.boundingSphere.radius * .5}
  order.forEach(([d, p], i) => {
   const show = i < 18 && d < 80, shadow = i < 8 && d < 30;
   if (show !== p.shown) {p.shown = show; p.o.visible = show}
   if (shadow !== p.shadow) {p.shadow = shadow; for (const m of p.meshes) m.castShadow = shadow}
  });
 }
 function puffs(t, cam) {
  if (!smoke.mesh) return;
  frameG.getWorldQuaternion(frameQ); camQ.copy(frameQ).invert().multiply(cam.quaternion);
  const col = smoke.mesh.instanceColor.array;
  for (const c of smoke.cols) for (let i = 0; i < c.n; i++) {
   const a = (t * .11 + i / c.n) % 1, s = .3 + 2 * a * (c.spread / 2.4 * .6 + .4);
   pv.set(c.u - c.spread * a * a + .25 * sin(i * 321 + t) * a, c.y + c.rise * a, c.v + .4 * a * cos(i * 4 + t));
   mtx.compose(pv, camQ, sv.set(s, s, s)); smoke.mesh.setMatrixAt(c.at + i, mtx);
   col[(c.at + i) * 3] = c.op * sin(a * PI) ** .62;
  }
  smoke.mesh.instanceMatrix.needsUpdate = true; smoke.mesh.instanceColor.needsUpdate = true;
 }
 // Feed the flood shader the lights and ripple sources nearest the camera (world space).
 const wv3 = new T.Vector3(), camL = new T.Vector3();
 let feedN = 0, nearL = [], nearR = [];
 function waterFeed(cam) {
  camL.copy(cam.position); frameG.worldToLocal(camL);
  if (feedN++ % 8 === 0) {
   const d2 = (u, v) => (u - camL.x) ** 2 + (v - camL.z) ** 2;
   nearL = mirrors.filter(m => d2(m[0], m[2]) < 75 * 75).sort((a, b) => d2(a[0], a[2]) - d2(b[0], b[2])).slice(0, LAMPS);
   for (const s of ringSrc) {const q = s.o ? s.o.position : null; s.d = d2(q ? q.x : s.u, q ? q.z : s.v)}
   nearR = ringSrc.filter(s => s.d < 50 * 50).sort((a, b) => a.d - b.d).slice(0, RINGS);
  }
  const L = waterMat.uniforms.lamps.value, R = waterMat.uniforms.rings.value;
  for (let i = 0; i < LAMPS; i++) {const m = nearL[i]; if (!m) {L[i].w = 0; continue} wv3.set(m[0], m[1], m[2]); frameG.localToWorld(wv3); L[i].set(wv3.x, wv3.y, wv3.z, m[3])}
  for (let i = 0; i < RINGS; i++) {
   const s = nearR[i]; if (!s) {R[i].w = 0; continue}
   const q = s.o ? s.o.position : null, u = q ? q.x : s.u, v = q ? q.z : s.v;
   // Waders only ring while they are actually standing in the water.
   const wet = !q || q.y < FLOOD + .1 ? 1 : 0;
   wv3.set(u, FLOOD, v); frameG.localToWorld(wv3); R[i].set(wv3.x, wv3.z, s.rad, s.k * wet);
  }
 }
 return {
  floors, build, hearth,
  update(t, dt, focus, cam) {
   for (const f of ticks) f(t, dt);
   const night = atmosphere.night;
   lamplight().emissiveIntensity = 1.25 * night;
   if (glowM) glowM.opacity = .1 + .55 * night;
   if (waterMat) {waterMat.uniforms.night.value = night; if (cam && frameG) waterFeed(cam)}
   inside.intensity = .6 + 1.4 * night; doorway.intensity = .3 + 1.3 * night; for (const b of braziers) b.intensity = .8 + 1.6 * night;
   if (cam) {if (tickN++ % 12 === 0) cull(cam); puffs(t, cam)}
   // Only house clusters near the walker cast into the (72 m) sun shadow map; far roofs at dusk barely show it.
   if (focus && tickN % 12 === 1) {const [fu, fv] = toTown(focus.x, focus.z); for (const o of casters) {const b = o.geometry.boundingSphere; o.castShadow = hypot(b.center.x - fu, b.center.z - fv) < 30 + b.radius}}
  },
  // Pull the camera in front of any house wall between it and the walker.
  lens(focus, cam) {
   if (!group) return;
   const [fu, fv] = toTown(focus.x, focus.z), [cu, cv] = toTown(cam.position.x, cam.position.z);
   let limit = 1;
   for (const [u, v, w, d, top] of boxes) {
    if (abs(u - fu) > w + 16 || abs(v - fv) > d + 16) continue;
    for (let n = 1; n <= 25; n++) {
     const k = n * .04, x = fu + (cu - fu) * k, z = fv + (cv - fv) * k, y = focus.y + (cam.position.y - focus.y) * k;
     if (abs(x - u) < w + .75 && abs(z - v) < d + .75 && y < top + 1.5) {limit = min(limit, max(.2, k - .08)); break}
    }
   }
   if (limit < 1) {lensPoint.copy(focus); cam.position.lerp(lensPoint, 1 - limit)}
  },
  dispose() {for (const o of own) o.traverse(m => {m.geometry?.dispose()}); own = []; boxes.length = 0; ticks.length = 0; people.length = 0; live = []; households = []; casters = []; flames = []; smoke.mesh = null; smoke.cols = []; smoke.n = 0; group = null},
  lights: [fire, inside, doorway, ...braziers], spots: SPOTS.map(([label, u, v, text]) => [label, ...(u === null ? v : fromTown(u, v)), text]),
  // Tonight's air: a deeper, darker blue over the town so the lamps carry and
  // distant roofs stay legible instead of greying out.
  tint(phase) {return phase === 'dusk' ? {color: 0x263040, amount: .62, density: .0042} : {density: .0045}},
  grade(x, z, base) {const [u, v] = toTown(x, z); return townGrade(u, v, base)},
  water(x, z) {const [u, v] = toTown(x, z); return abs(u) < 100 && v > 20 && v < 110 ? FLOOD : -Infinity},
  wild(x, z) {const [u, v] = toTown(x, z); return !(u > -100 && u < 100 && v > -80 && v < 100)},
  shade(x, z, h, out, rd) {
   // Strip fields on the inside of the bend, between the Landing road and the river.
   const [u, v] = toTown(x, z), rv = river(x, z);
   // The back lane: a trodden earth track bowing north between the back gardens (layout.py back_lane).
   if (u > -72 && u < 62 && v < -18 && v > -40) {const d = abs(v - (-28.5 + 4.2 * sin(u / 26 + .6))), k = 1 - smooth(1.2, 2.4, d + .5 * noise(u, v)); if (k > 0) out.lerp(trackC, k * .8 * (1 - smooth(54, 62, abs(u + 5))))}
   if (rd.d > 9 && rv.d > rv.half + 14 && u < -105 && u > -330 && rd.side < 0 && rd.road?.id === 'brookhollow_to_landing') {
    const strip = floor((u * .8 + v * .6) / 11), k = (strip * 7919 >>> 0) % 4;
    if (k === 0 || k === 2) {const f = .5 + .5 * sin((u * .6 - v * .8) * 2.6); out.lerp(plough, .55 + .2 * f)}
    else if (k === 1) out.lerp(stubble, .5);
   }
  },
  present(flags) {lit = flags.has('FK_fire_lit') || flags.has('FK_done'); fire.on = true; fire.intensity = lit ? 5 : 1.4},
 };
 // Town grading in the town frame: dry high street, flooded low lanes, quay and margin.
 function noise(x, z) {return .5 * sin(x * .37 + sin(z * .29)) * cos(z * .41 - x * .13) + .25 * sin(x * 1.3 + z * .9)}
 function townGrade(u, v, base) {
  const edge = max(abs(u) - 96, -74 - v, v - 96);
  const w = 1 - smooth(0, 14, edge);
  if (w <= 0) return base;
  let h;
  if (v < -6) h = max(STREET + (-6 - v) * .032, mix(STREET + (-6 - v) * .032, base, .35)) + .05 * noise(u, v);
  else if (v < 22) h = STREET + .03 * noise(u * .7, v);
  else if (v < 58.5) h = LANES + .05 * noise(u, v);
  else if (v < 61.5) h = mix(LANES + .05, -1.1, smooth(59, 62, v));
  else h = -1.25 - .45 * smooth(62, 76, v);
  if (v > 4 && v < 30 && abs(u) < 13) {const t = smooth(6, 26, v), k = 1 - smooth(10.5, 13, abs(u)); h = mix(h, mix(STREET, LANES - .03, t), k)}
  for (const c of [-50.5, -27.5, 23.75]) if (abs(u - c) < 1.6 && v > 18 && v < 27) h = mix(h, mix(STREET, LANES, smooth(19.5, 25.5, v)), 1 - smooth(1.1, 1.6, abs(u - c)));
  if (u > 17 && v > 54) h = mix(h, -.42 + .1 * noise(u, v) - .55 * smooth(66, 72, v), smooth(17, 22, u));
  return mix(base, h, w);
 }
}

// [label, u, v, text] in the town frame; u null means v holds world [x, z].
const SPOTS = [
 ['Brookhollow road', null, [-14, 52], 'Cart road over the inside of the bend. Hedges, strip fields and the river beyond the willows.'],
 ['Field gate', null, [18, 168], 'A tally-notched gate post. The low strips flooded last spring; the high ones are in stubble.'],
 ['Brookhollow gate', -86, 9.5, 'The high street begins at a chalked wayside post. Smoke from the shelter kitchen.'],
 ['Flood shelter', 0, -1, 'The old grain warehouse. Chalked flood lines on the wall, oldest highest. Tonight\'s is lower.'],
 ['High street', -36, 4, 'Jettied fronts, lime render, the glass shop\'s bowls in the window. NO RIVERGLASS FOR CELLARS.'],
 ['The slip', 0, 17, 'The river has climbed the slip. A chair floats upright in the lane below.'],
 ['Low lanes', -4, 38, 'Chalked rings on every door: searched, empty, everyone out.'],
 ['Brookhollow quay', 0, 62, 'Hoist, lighter and Nan\'s worn step. The Drowned Lamb\'s river door is shut.'],
 ['Reed margin', 28, 60, 'Feeding traces in the mud. Rag stakes mark the closed nesting ground.']
];
