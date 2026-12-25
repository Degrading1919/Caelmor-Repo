// Brookhollow as a location module: a flood-prone working river town on the
// inside of the bend, on the night of The Flood Kitchen. Built in the town
// frame (u east, v south) inside one rotated group from its layout
// (world.json): the curving high street and market place before the old grain
// warehouse (tonight's shelter), timber-framed houses on raised plinths with
// flood boards and tide marks, the revetment and lane stairs, the flooded low
// lanes and the quay. build() is a generator so residency can slice it.
// Shared libraries: kit/ (water, lights, props, crowd, mesher); the town's own
// construction idiom is buildings.js, its quay quay.js.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {house, lamplight} from './buildings.js';
import {waterfront} from './quay.js';
import {Acc} from '../../kit/geometry.js';
import {Mesher, col, Clusters} from '../../kit/mesher.js';
import {slatCrate, logPile, ragStake, sackPile, lyingSack} from '../../kit/props.js';
import {emit} from '../../core/audio.js';
import {barrel, barrelLying, crate, sack, basket, chair, table, chest, bedroll, bundle, sandbags, brazier, skiff, lanternPost, floodBoards, bench, firewood, bucket, hurdle, waterButt, washingLine, woods, cloths} from '../../kit/props.js';
import {glowPoints, flames, Smoke, contactShade, flicker} from '../../kit/lights.js';
import {stillWater, WaterFeed, tideBand, tideMesh, hullRings, wetness, contactFoam, wrack} from '../../kit/water.js';
import {pose, dress, bakeZones, walkable, Walker} from '../../kit/crowd.js';
import {figure as stride} from '../../core/anim.js';
import {lamps} from '../../kit/finishes.js';
import {creature} from '../../kit/creatures.js';
import {smooth, mix} from '../../core/world.js';

const {sin, cos, abs, min, max, hypot, PI, floor, atan2} = Math, tau = PI * 2;
const C = (k, s = 1) => new T.Color(k).multiplyScalar(s);
const plough = C(0x6e5841), stubble = C(0xb9a466), trackC = C(0x6a5a48), yardC = C(0x67584a), gardenC = C(0x5d6340), wetMud = C(0x3d3a33);
const size = {shelter: [14, 10], glass: [9, 8], lamb: [13, 10], mender: [9, 8], home: [8, 7], trade: [11, 8], narrow: [6, 7], wide: [12, 7]};
const SPECIAL = new Set(['shelter', 'glass', 'mender', 'lamb']);
const STATIC = new Set(['queue', 'door', 'sit', 'ground', 'stand', 'kneel', 'child', 'slip', 'bay', 'bayground']);
// The flood's storm cloud: a low, blue-grey overcast with the sun's last copper
// under its edge and lamps lit early. Location climate (Director ruling
// 2026-12-23): it belongs to the town, never to a quest phase or a clock.
// Lifted from the core 'floodcloud' preset so the dusk street keeps its values
// (cobbles, plaster, figures) readable from the gameplay camera. Under the low
// cloud the sun is a weak copper glow (about a quarter of the old value) and the
// sky carries the fill; town geometry casts no sun shadows (contact shade and the
// lamp pools carry the contrast instead).
// WS3 (Director, 23 Dec 2026: 'Brookhollow being dark was definitely not
// ideal'): same storm-cloud flood evening, lifted for comfortable reading at
// the gameplay camera. More sky fill and a brighter cloud underside, a warmer
// ground bounce, the copper sun doubled (still shadowless in town), a lighter
// sky and fog so the far street is not a wall of slate; lamps stay lit
// (night .8), so the lamp pools still carry the evening. sound names the
// ambience bed (rain, drips, gusts) in core/audio.js.
export const CLIMATE = {bg: 0x66707f, fog: 0x667181, density: .0033, sun: 0xffbb88, sunI: .75, sky: 0xc3cddc, ground: 0x8f7f69, hemiI: 2.55, dir: [-62, 24, 30], night: .8, water: .3, sound: 'floodcloud'};

function paint(n, fn, repeat = true) {
 const c = document.createElement('canvas'); c.width = c.height = n; fn(c.getContext('2d'), n);
 const t = new T.CanvasTexture(c); if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
}
function noise(x, z) {return .5 * sin(x * .37 + sin(z * .29)) * cos(z * .41 - x * .13) + .25 * sin(x * 1.3 + z * .9)}

export default function brookhollow(ctx) {
 const {world, frame: F, def, rng, make, atmosphere} = ctx;
 const {ground, river} = world;
 const cl = def.client;
 const plan = {buildings: cl.buildings, blocks: def.nav.blocks, people: cl.people};
 const {street: STREET, lanes: LANES, flood: FLOOD} = cl;
 const stairs = cl.stairs || [-50.5, -27.5, 23.75], SLIP = cl.slip || 12.6;
 // Street line samples every 2 m: [u, centre v, half width, revetment v].
 const LINE = cl.line, L0 = LINE[0][0];
 const samp = (u, i) => {const f = (u - L0) / 2, k = max(0, min(LINE.length - 2, floor(f))), t = max(0, min(1, f - k)); return LINE[k][i] + (LINE[k + 1][i] - LINE[k][i]) * t};
 const S = u => samp(u, 1), HALF = u => samp(u, 2), RV = u => samp(u, 3);
 const QV = u => 59.4 + .5 * sin(u * .35) + .3 * sin(u * .9 + 1);   // the drowned quay lip wanders
 const ALLEY = cl.alley || [];
 const alleyD = (u, v) => {let d = 1e9; for (let i = 1; i < ALLEY.length; i++) {const [a, b] = ALLEY[i - 1], [c, e] = ALLEY[i], L2 = (c - a) ** 2 + (e - b) ** 2, t = max(0, min(1, ((u - a) * (c - a) + (v - b) * (e - b)) / L2)); d = min(d, hypot(u - a - t * (c - a), v - b - t * (e - b)))} return d};
 const fromTown = (u, v) => F.world(u, v), toTown = (x, z) => F.local(x, z);
 const Hg = (u, v) => ground(...fromTown(u, v));
 const lowLane = (u, v) => v > RV(u) + .5 && v < 58;
 let waterMat = null, feed = null;
 const floors = [], boxes = [], ticks = [], people = [], hearth = new T.Vector3();
const sitters = [];   // pt3: posed townsfolk (baked into shared meshes), [u, v, role] for Examine and Talk-to
 const fire = {position: new T.Vector3(), color: 0xff8733, intensity: 1.4, distance: 7, flicker: flicker(.011, .0037)};
 const inside = {position: new T.Vector3(), color: 0xffa65c, intensity: 1.6, distance: 7.5, flicker: flicker(.004, .0071)};
 // Spill from the shelter's open bay onto the cobbles where the queue stands.
 const doorway = {position: new T.Vector3(), color: 0xffb47a, intensity: 1.5, distance: 9, flicker: flicker(.003, .0051)};
 const braziers = (cl.braziers || []).slice(0, 2).map((_, i) => ({position: new T.Vector3(), color: 0xff8a3d, intensity: 2.1, distance: 8, flicker: flicker(.013 + i * .002, .0043)}));
 let group = null, frameG = null, households = [], casters = [], own = [], lit = false, live = [], glow = null, fireM = null, hearthAt = -1;
 const smoke = new Smoke();
 // Polish 4 (playtest 3): roofs are merged per material in district clusters, so the one over
 // the player could not be hidden on its own. Pre-EoC RuneScape hides the roof of the
 // building you stand in (runescape.wiki/w/Options: "Remove roofs"; the default hides the roof
 // over the player). The shingle material discards its fragments inside one footprint, the
 // building the player is under, in town space (the clusters' geometry is in the town frame).
 // One uniform, no extra draw calls; xy = centre (u, v), zw = half extents, zw = 0 hides nothing.
 const roofHide = {value: new T.Vector4(0, 0, 0, 0)};
 function hideRoof(m) {
  if (m.userData.roofHide) return; m.userData.roofHide = roofHide;   // the uniform, for inspection
  const prior = m.onBeforeCompile, key = m.customProgramCacheKey();
  m.onBeforeCompile = function (sh, r) {
   prior?.call(this, sh, r);
   sh.uniforms.roofHide = roofHide;
   sh.vertexShader = 'varying vec2 vTownRoof;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvTownRoof = position.xz;');
   sh.fragmentShader = 'uniform vec4 roofHide;\nvarying vec2 vTownRoof;\n' + sh.fragmentShader.replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nif (roofHide.z > 0. && abs(vTownRoof.x - roofHide.x) < roofHide.z && abs(vTownRoof.y - roofHide.y) < roofHide.w) discard;');
  };
  m.customProgramCacheKey = () => key + '|roofHide';
  m.needsUpdate = true;
 }
 function underRoof(focus) {
  const [fu, fv] = toTown(focus.x, focus.z);
  let hit = null;
  for (const [u, v, w, d, top] of boxes) if (abs(fu - u) < w + .35 && abs(fv - v) < d + .35 && focus.y < top - 2.5) {hit = [u, v, w, d]; break}
  // The eaves overhang the walls; the hidden area takes them in.
  if (hit) roofHide.value.set(hit[0], hit[1], hit[2] + 1.2, hit[3] + 1.2); else roofHide.value.set(0, 0, 0, 0);
 }

 function* build() {
  const r = rng(1931);
  group = new T.Group(); group.name = 'Brookhollow';
  const frame = F.group('Brookhollow frame'); group.add(frame); frameG = frame;
  if (!waterMat) {waterMat = stillWater(ctx.time, {name: 'Brookhollow flood'}); atmosphere.waters.add(waterMat)}
  feed = new WaterFeed(waterMat, frame, FLOOD);
  const foam = [];   // contact foam footprints [u, v, hx, hz, yaw, y, round]
  const keep = (o, name) => {o.name = name; o.userData.ownMaterial = true; frame.add(o); own.push(o); return o};
  const plainM = new T.MeshLambertMaterial({vertexColors: true, side: T.DoubleSide});
  plainM.name = 'Brookhollow plain';
  yield;

  // ---- Street surface: setts along the curving street, the market, the
  // revetment walk, the slip and the alleys down to the lane stairs; the
  // yards between are trodden earth (shade()).
  const setts = paint(512, (c, n) => {
   c.fillStyle = '#9a8e7e'; c.fillRect(0, 0, n, n);
   for (let y = 0; y < n; y += 22) for (let x = -(y % 44) / 2; x < n; x += 30) {
    const w = 26 + r(-4, 3), h = 19 + r(-3, 2), g = ~~r(138, 182);
    c.fillStyle = 'rgba(40,32,24,.55)'; c.globalAlpha = 1; c.beginPath(); c.roundRect(x + r(0, 3) + 1, y + r(0, 2) + 2, w, h, 5); c.fill();
    c.fillStyle = `rgb(${g + 6},${g},${g - 12})`; c.globalAlpha = .95; c.beginPath(); c.roundRect(x + r(0, 3), y + r(0, 2), w, h, 5); c.fill();
    c.globalAlpha = .16; c.fillStyle = '#fff8e0'; c.fillRect(x + 4, y + 3, w * .6, 2);
   }
   for (let i = 0; i < 6000; i++) {c.globalAlpha = r(.04, .22); c.fillStyle = r() < .55 ? '#4a3c2e' : '#d9c9aa'; c.fillRect(r(0, n), r(0, n), r(.5, 3), r(.5, 3))}
   for (let i = 0; i < 36; i++) {c.globalAlpha = .12; c.fillStyle = '#5b4a36'; c.beginPath(); c.ellipse(r(0, n), r(0, n), r(20, 60), r(8, 24), r(0, 3), 0, tau); c.fill()}
  });
  {
   const pos = [], colA = [], uv = [], idx = [], du = 1, u0 = -100, u1 = 92, v0 = -22, v1 = 30;
   const nu = Math.round((u1 - u0) / du), nv = Math.round((v1 - v0) / du);
   const mask = (u, v) => {
    const s = S(u), h = HALF(u), R = RV(u), n = .6 * noise(u * .6, v * .6);
    let m = 1 - smooth(h - .4, h + 1.2 + n, abs(v - s));
    m = max(m, smooth(R - 4.4 + n, R - 3, v) * (1 - smooth(R - .45, R + .05, v)));
    if (abs(u) < 12.5) m = max(m, smooth(s, s + 2, v) * (1 - smooth(R + 1.6, R + 4.1, v)) * (1 - smooth(10 - 3 * smooth(s + 4, R + 3, v) + 1.2 * n, 12.5, abs(u))));
    for (const c of stairs) m = max(m, (1 - smooth(1.3, 2.4 + n, abs(u - c))) * smooth(s, s + 1, v) * (1 - smooth(R + .8, R + 2.6, v)));
    if (ALLEY.length) m = max(m, 1 - smooth(1.05, 1.6 + .4 * n, alleyD(u, v)));
    return m * smooth(-100, -86, u + 3 * sin(v * 1.7)) * (1 - smooth(78, 92, u + 3 * sin(v * 1.3))) * (.72 + .28 * smooth(-.3, .5, sin(u * .21) * cos(v * .33) + sin(u * .05)));
   };
   for (let b = 0; b <= nv; b++) for (let a = 0; a <= nu; a++) {
    const u = u0 + a * du, v = v0 + b * du, R = RV(u);
    pos.push(u, Hg(u, v) + .025, v); uv.push(u / 1.6, v / 1.6);
    // Wet setts along the revetment top and the slip, trodden mud by the shelter.
    // Down the slip the setts are silted and green-black where the water stood.
    const slip = abs(u) < 13 ? smooth(S(u) + 4, R + 3, v + 1.5 * noise(u * .4, v * .4)) * (1 - smooth(9, 13, abs(u) + 2 * noise(v, u))) : 0;
    // Silt fans where the water ran back down the stairs and the slip, and a damp gutter each side.
    let fan = 0;
    for (const c of stairs) fan = max(fan, (1 - smooth(0, 1.2 + (R - v) * .55, abs(u - c) + .6 * noise(u * .7, v * .7))) * smooth(R - 7, R - 1.2, v) * (1 - smooth(R - .2, R + .4, v)));
    fan = max(fan, abs(u) < 12 ? smooth(R - 9, R - 1, v + 2 * noise(u * .3, v * .5)) * (1 - smooth(6, 12, abs(u))) * .8 : 0);
    const gut = 1 - smooth(.3, 1.4, abs(abs(v - S(u)) - HALF(u) * .82) + .4 * noise(u * .9, v));
    const wet = 1 - .26 * smooth(R - 4, R, v) - .16 * (1 - smooth(1.5, 7, hypot(u - 3, v + 1))) - .34 * slip - .2 * gut;
    colA.push(wet * (1 - .1 * fan), wet * (1 - .2 * fan), wet * (1 - .36 * fan), mask(u, v));
   }
   for (let b = 0; b < nv; b++) for (let a = 0; a < nu; a++) {const k = a + b * (nu + 1); idx.push(k, k + nu + 1, k + 1, k + 1, k + nu + 1, k + nu + 2)}
   const g = new T.BufferGeometry();
   g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(colA, 4)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
   const m = new T.MeshStandardMaterial({map: setts, vertexColors: true, transparent: true, depthWrite: false, roughness: .58, metalness: .04, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
   const o = keep(new T.Mesh(g, m), 'High street setts'); o.receiveShadow = true; o.renderOrder = 2;
  }
  // Standing water: the street gutter down the crown's low side, the revetment walk and the slip.
  {
   const pud = paint(128, c => {c.fillStyle = '#000'; c.fillRect(0, 0, 128, 128); const g = c.createRadialGradient(64, 64, 6, 64, 64, 62); g.addColorStop(0, '#bbb'); g.addColorStop(.6, '#777'); g.addColorStop(1, '#000'); c.fillStyle = g; c.fillRect(0, 0, 128, 128)}, false);
   const geos = [], spots = [];
   for (let i = 0; i < 60; i++) {const u = r(-86, 76); spots.push([u, RV(u) - r(.8, 3.4), r(.6, 1.9)])}
   // Along both gutters, where the crown sheds the rain.
   for (let i = 0; i < 110; i++) {const u = r(-86, 76), sd = r() < .5 ? -1 : 1; spots.push([u, S(u) + sd * HALF(u) * r(.6, .95), r(.35, 1.3)])}
   for (let i = 0; i < 26; i++) spots.push([r(-11, 11), r(12, 21), r(.7, 2.4)]);
   for (const c of stairs) for (let i = 0; i < 4; i++) spots.push([c + r(-1.2, 1.2), RV(c) - r(3.2, 5.2), r(.5, 1.1)]);
   for (const [a, b] of ALLEY) spots.push([a + r(-.4, .4), b, r(.4, .8)]);
   for (const [u, v, s] of spots) {
    if (plan.blocks.some(b => abs(u - b[0]) < b[2] && abs(v - b[1]) < b[3])) continue;
    const g = new T.CircleGeometry(1, 12).rotateX(-PI / 2); g.scale(s, 1, s * r(.4, .8)); g.rotateY(r(0, PI)); g.translate(u, Hg(u, v) + .045, v); geos.push(g);
   }
   const m = new T.MeshStandardMaterial({color: 0x30363c, roughness: .28, metalness: .05, alphaMap: pud, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3});
   const o = keep(new T.Mesh(mergeGeometries(geos), m), 'Street puddles'); o.renderOrder = 3; o.receiveShadow = true;
  }
  yield;

  // ---- Flood water over the low lanes and margin. uv.x: depth; uv.y: fade
  // into the river channel; rv: nearness to the channel. The waterline is
  // wherever the graded ground rises out of it, so it follows the revetment's
  // curve, the drowned quay lip and the ground climbing out at the town's ends.
  {
   const g = new T.PlaneGeometry(200, 62, 100, 31).rotateX(-PI / 2); g.translate(-2, 0, 47);
   const uv = g.attributes.uv, p = g.attributes.position;
   const rvA = new Float32Array(p.count);
   for (let i = 0; i < p.count; i++) {const u = p.getX(i), v = p.getZ(i), [x, z] = fromTown(u, v), q = river(x, z); p.setY(i, FLOOD); rvA[i] = 1 - smooth(q.half, q.half + 9, q.d); uv.setXY(i, max(0, min(3, max((FLOOD - Hg(u, v)) * 5.5, 3 - 3 * smooth(q.half + .5, q.half + 4, q.d)))), smooth(q.half - 1.5, q.half + 1, q.d) * (1 - smooth(88, 99, abs(u + 2))))}
   const wet = (u, v) => {const [x, z] = fromTown(u, v), q = river(x, z); return q.d > q.half - 1.5 && Hg(u, v) < FLOOD + .3};
   const keepIdx = [], ix = g.index.array;
   for (let k = 0; k < ix.length; k += 3) {let u = 0, v = 0, any = false; for (let j = 0; j < 3; j++) {const a = ix[k + j]; u += p.getX(a) / 3; v += p.getZ(a) / 3; any ||= uv.getX(a) > 0} if (any && wet(u, v)) keepIdx.push(ix[k], ix[k + 1], ix[k + 2])}
   g.setIndex(keepIdx);
   g.setAttribute('rv', new T.BufferAttribute(rvA, 1));
   const o = new T.Mesh(g, waterMat); o.renderOrder = 1; o.name = 'Low lanes flood'; frame.add(o);
  }
  yield;

  // ---- Revetment along its curve, lane stairs, slip walls and the drowned quay lip.
  const stone = new Acc(r), stoneC = [0x8a8172, 0x7a7466, 0x9b907d, 0x6f685c];
  function block(u, y, v, w, h, d, k, s = 1) {
   const a = [u - w / 2, y, v - d / 2], b = [u + w / 2, y, v - d / 2], c = [u + w / 2, y, v + d / 2], e = [u - w / 2, y, v + d / 2];
   const top = a => [a[0], a[1] + h, a[2]], cc = C(k, r(.85, 1.12) * s);
   stone.quad(top(e), top(c), top(b), top(a), cc.clone().multiplyScalar(1.08));
   stone.quad(e, c, top(c), top(e), cc); stone.quad(b, a, top(a), top(b), cc.clone().multiplyScalar(.85));
   stone.quad(a, e, top(e), top(a), cc.clone().multiplyScalar(.92)); stone.quad(c, b, top(b), top(c), cc.clone().multiplyScalar(.92));
  }
  const runs = [];
  {let a = -94; for (const c of [...stairs, 0].sort((x, y) => x - y)) {runs.push([a, c - (c === 0 ? SLIP : 1.6)]); a = c + (c === 0 ? SLIP : 1.6)} runs.push([a, 94])}
  for (const [a, b] of runs) {
   for (let row = 0; row < 5; row++) {
    let u = a + (row % 2) * .35;
    // Lower courses are drowned and tide-stained; the course at the waterline is green-black.
    while (u < b - .05) {const w = min(b - u, r(.55, 1.15)), uc = u + w / 2, bat = (4 - row) * .14; block(uc, -.9 + row * .5, RV(uc) + .4 + bat + r(-.03, .03), w - .03, .47, 1.5, stoneC[(r() * 4) | 0], row < 2 ? .5 : row === 2 ? .66 : .9); u += w}
   }
   for (let u = a; u < b - .05; u += .9) block(u + .45, STREET - .02, RV(u + .45) + .05, .88, .16, .95, stoneC[(r() * 4) | 0], .92);
  }
  for (const c of stairs) {
   const R = RV(c);
   for (let s = 0; s < 8; s++) {const v = R - 2.8 + s * .78, y = STREET - (s + 1) * (STREET - LANES) / 8; block(c, y - .3, v + .39, 3, .32, .8, 0x8f8676, s > 5 ? .6 : 1)}
   for (const sd of [-1, 1]) for (let s = 0; s < 4; s++) block(c + sd * 1.65, -.7, R - 2.4 + s * 1.5, .32, 2.2 - s * .45, 1.5, 0x7a7466);
  }
  {const s0 = S(0) + 5, R = RV(0); for (const sd of [-1, 1]) for (let v = s0; v < R + 4.6; v += 1.1) {const y = Hg(sd * 12.8, v); block(sd * 12.9, y - .6, v + .55, .55, .85, 1.08, stoneC[(r() * 4) | 0])}}
  for (let u = -92; u < 92; u += 1.05) {if (abs(u) < 4.3 || u > 17 || r() < .1) continue; block(u + .5, -.85 + r(-.05, .05), QV(u + .5), 1.02, .7 + r(-.03, .03), 1.6, C(stoneC[(r() * 4) | 0], .7).getHex())}   // the quay lip, drowned a hand under tonight's water
  keep(stone.mesh(plainM, 'Revetment and quay stones'), 'Revetment and quay stones');
  // Where the revetment meets the flood: a wet band 30-60 cm up the face and foam along its foot.
  {
   const band = {p: [], c: []};
   for (const [a, b] of runs) {
    const ring = []; for (let u = a; u <= b + .01; u += min(1.5, b - a)) ring.push([u, RV(u) + 1.6]);
    if (ring.length > 1) tideBand(ring, (x, y, z) => [x, y, z + .01], FLOOD, {out: band, heights: [-.08, .3, .62], alpha: [.88, .5, 0]});
    for (let u = a; u < b - 1; u += 3) {const e = min(b, u + 3); foam.push([(u + e) / 2, RV((u + e) / 2) + 1.6, (e - u) / 2, .02, -atan2(RV(e) - RV(u), e - u), FLOOD, 0])}
   }
   for (const c of stairs) foam.push([c, RV(c) + 2.6, 1.5, .4, 0, FLOOD, 0]);
   keep(tideMesh(band, 'Revetment wet band'), 'Revetment wet band');
  }
  yield;

  // ---- Buildings: the town's timber-framed house idiom per parcel, merged per
  // material in 50 m clusters (street and lanes apart). Low-lane houses stand on raised plinths with the
  // threshold above the lane, flood boards in the doors and tide marks.
  const clusters = new Clusters(), pl = new Acc(r), tide = {p: [], c: []}, shades = [];
  const doors = [];   // [u, v, ang, low, kind, a, b, base, lift, seed]
  let n = 0;
  for (const [kind, u, v, rot, hw, hd, seed, lean = 0, turn = 0] of plan.buildings) {
   const [w0, d0] = size[kind], special = SPECIAL.has(kind), low = lowLane(u, v);
   const ang = -rot * PI / 2 + (special ? 0 : turn + (((seed * 7919) % 7) - 3) * .004), ca = cos(ang), sa = sin(ang);
   const R2 = (x, y, z) => [u + x * ca + z * sa, y, v - x * sa + z * ca];
   const corners = [[-w0 / 2, -d0 / 2], [w0 / 2, -d0 / 2], [w0 / 2, d0 / 2], [-w0 / 2, d0 / 2]].map(([x, z]) => {const [a, , b] = R2(x, 0, z); return Hg(a, b)});
   const lift = low ? .42 + .08 * (seed % 3) : 0;
   const base = low ? max(...corners) + lift : max(...corners) - .04;
   const g = house(kind, seed, {lean, flood: low || v > S(u), lift: low ? lift + .04 : 0});
   g.position.set(u, base, v); g.rotation.y = ang;
   const zone = v < S(u) - 14 ? 'back' : v < S(u) ? 'north' : v < RV(u) ? 'south' : 'lanes';
   clusters.add(g, (zone === 'lanes' ? 'lanes' : 'street') + ' ' + floor((u + 100) / 50)); void zone;
   doors.push([u, v, ang, low, kind, w0 / 2, d0 / 2, base, lift, seed]);
   // Plinth down to the lowest corner so slopes never show daylight; low plinths stay dark and wet.
   const drop = base - min(...corners) + .6, kk = low ? 0x4a463f : 0x7d7366;
   const P = [[-w0 / 2 - .06, -d0 / 2 - .06], [w0 / 2 + .06, -d0 / 2 - .06], [w0 / 2 + .06, d0 / 2 + .06], [-w0 / 2 - .06, d0 / 2 + .06]];
   for (let q = 0; q < 4; q++) {const [p0, p1] = [P[q], P[(q + 1) % 4]]; pl.quad(R2(p0[0], base - drop, p0[1]), R2(p1[0], base - drop, p1[1]), R2(p1[0], base + .12, p1[1]), R2(p0[0], base + .12, p0[1]), C(kk, r(.9, 1.05)))}
   if (!low) shades.push([u, Hg(u, v) + .04, v, w0 + 2.4, d0 + 2.4, ang]);
   const ex = abs(w0 / 2 * ca) + abs(d0 / 2 * sa), ez = abs(w0 / 2 * sa) + abs(d0 / 2 * ca);
   boxes.push([u, v, ex, ez, base + 6.5]);
   // Tide mark: dark wet band from the waterline up past old high water, softening upward.
   if (low) foam.push([u, v, w0 / 2 + .22, d0 / 2 + .22, ang, FLOOD, 0]);
   if (low) tideBand([...P, P[0]].map(([x, z]) => [x + Math.sign(x) * .16, z + Math.sign(z) * .16]), (x, y, z) => R2(x, base + y, z), FLOOD - base, {out: tide, heights: [-.1, .35, .95, 1.5], alpha: [.92, .7, .3, 0]});
   if (++n % 3 === 0) yield;
  }
  for (const o of clusters.build('Brookhollow')) {frame.add(o); own.push(o); o.castShadow = false; if (/split shingles/.test(o.material.name)) hideRoof(o.material)}
  keep(pl.mesh(plainM, 'Plinths'), 'Plinths');
  own.push(Object.assign(contactShade(shades, {strength: .7, name: 'Contact shade'}), {}));
  frame.add(own[own.length - 1]);
  keep(tideMesh(tide), 'Tide marks');
  yield;

  // ---- Quay, boats, drying racks and the reed margin.
  const quay = new T.Group(); quay.name = 'Brookhollow quay';
  waterfront(quay, (u, v) => Hg(u, v), ticks);
  quay.traverse(o => {if (o.isMesh) o.userData.ownMaterial = true});
  frame.add(quay); own.push(quay);
  {
   const lvl = (x, z) => {const [wx, wz] = fromTown(x, z), l = world.water(wx, wz); return (isFinite(l) ? l : FLOOD) + .015};
   keep(hullRings([[-6.48, 76.28, 6.09, 1.55, lvl(-6.48, 76.28)], [5.97, 78.7, 4.15, .99, lvl(5.97, 78.7)]]), 'Hull waterlines');
  }
  yield;

  // ---- Storytelling props: one Mesher on the shared kit finishes.
  const k = new Mesher(1931), kp = (x, y, z, a, fn) => {k.push(x, y, z, a); fn(); k.pop()};
  const glows = [], fireAt = [];
  const lamp = (x, y, z, s = 1) => glows.push(x, y, z);
  const mirror = (u, y, v, s = 1) => feed.mirror(u, y, v, s);
  const ripple = (u, v, rad = .5, s = .6, o = null) => feed.ripple(u, v, rad, s, o);
  const W = (u, v, ang, x, z) => [u + x * cos(ang) + z * sin(ang), v - x * sin(ang) + z * cos(ang)];
  // Doors: lanterns everywhere; in the low lanes flood boards slotted in the
  // frames, sandbags at the foot of the steps and the lamps mirrored in the water.
  for (const [u, v, ang, low, kind, a, b, base, lift, seed] of doors) {
   if (kind === 'shelter') continue;
   const dx = kind === 'home' || kind === 'narrow' ? -.73 : -a + 1.46;
   const [lu, lv] = W(u, v, ang, dx + 1.09, b + .48);
   if (low && kind !== 'lamb') {
    const [fu, fv] = W(u, v, ang, dx, b + .2); floodBoards(k, fu, base + .02, fv, ang, {w: 1.6, n: 2 + (seed % 3)});
    const [su, sv] = W(u, v, ang, dx, b + .55 + lift * 1.7); sandbags(k, su, Hg(su, sv), sv, ang, 5, 2 + (seed % 2));
    mirror(lu, base + 1.92, lv, 1.1);
    const [wu, wv] = W(u, v, ang, kind === 'home' || kind === 'narrow' ? 1.94 : .96, b + .1); mirror(wu, base + 1.55, wv, .75);
    ripple(su, sv, .6, .45);
    // What was left on the step: a pail, a bundle not worth carrying, a chalked search ring above (buildings.js).
    if (seed % 3 === 0) {const [pu, pv] = W(u, v, ang, dx + .9, b + .4); bucket(k, pu, base + .02, pv, ang)}
   } else if (!low && !SPECIAL.has(kind)) {
    // Thresholds bagged against the river coming up the street: every south house, some north.
    if (v > S(u) || seed % 2 === 0) {const [su, sv] = W(u, v, ang, dx, b + .45); sandbags(k, su, Hg(su, sv), sv, ang, 4, 1 + (seed % 2))}
    // Street fronts: no house stands bare.
    const pick = seed % 5, [pu, pv] = W(u, v, ang, dx + (pick % 2 ? 1.9 : -1.6), b + .35);
    if (pick === 0) bench(k, pu, Hg(pu, pv), pv, 1.4, ang);
    else if (pick === 1) {barrel(k, pu, Hg(pu, pv), pv, .9, ang); barrel(k, pu + .5 * cos(ang), Hg(pu, pv), pv - .5 * sin(ang), .8, ang + 1)}
    else if (pick === 2) firewood(k, pu, Hg(pu, pv), pv, 1.3, .8, ang);
    else if (pick === 3) {crate(k, pu, Hg(pu, pv), pv, .7, .5, .5, ang); sack(k, pu + .6 * cos(ang), Hg(pu, pv), pv - .6 * sin(ang), .9, ang)}
   }
   lamp(lu, base + 1.92, lv);
  }
  // Working yards behind and between the frontages: hurdles, butts, woodpiles, washing, a hen coop.
  for (const [u, v, a, kind] of cl.yards || []) {
   const y = Hg(u, v);
   if (kind === 'hurdle') {hurdle(k, u, y, v, 2.4, .95, a); hurdle(k, u + 1.3 * cos(a) + .3, y, v - 1.3 * sin(a) + .3, 1.2, .95, a + 1.3)}
   else if (kind === 'butt') {waterButt(k, u, y, v, a); bucket(k, u + .7, y, v + .2, a)}
   else if (kind === 'wood') firewood(k, u, y, v, 2, 1, a);
   else if (kind === 'line') {const dx = 1.25 * cos(a), dz = -1.25 * sin(a); washingLine(k, [u - dx, y + 1.75, v - dz], [u + dx, y + 1.75, v + dz], {n: 4})}
   else {kp(u, y, v, a, () => {k.box('oak', 0, .4, 0, 1.1, .5, .7, col(0x6f5338)); k.box('straw', 0, .75, 0, 1.25, .12, .85, col(0x9c8a5a)); for (const s of [-1, 1]) for (const z of [-1, 1]) k.span('oak', [s * .5, 0, z * .3], [s * .5, .2, z * .3], .04, .04, col(0x5a4433), 4)})}
  }
  // Floating wrack: single loose pieces ride half-sunk; most of it has fetched up
  // in tangles against posts, fences and house corners (below).
  const fk = new Mesher(77);
  const free = (u, v, m = .5) => !plan.blocks.some(b => abs(u - b[0]) < b[2] + m && abs(v - b[1]) < b[3] + m) && Hg(u, v) < FLOOD - .15;
  for (let i = 0; i < 46; i++) {
   const u = r(-80, 66), v = r(RV(u) + 1.5, 58), a = r(0, PI); if (!free(u, v)) continue;
   const pick = r();
   if (pick < .3) {const L = r(.6, 1.8); fk.box('oak', u, FLOOD - .015, v, L, .05, r(.12, .22), col(woods[i % 4], r(.65, .95)), {ry: a, a: r(-.05, .05)}); foam.push([u, v, L / 2, .1, a, FLOOD, .6])}
   else if (pick < .52) {barrelLying(fk, u, FLOOD - .36, v, r(.9, 1.1), a); foam.push([u, v, .42, .3, a, FLOOD, 1])}
   else if (pick < .7) {basket(fk, u, FLOOD - .2, v, .3, .3, a); foam.push([u, v, .3, .3, 0, FLOOD, 1])}
   else if (pick < .84) {crate(fk, u, FLOOD - .26, v, .6, .32, .45, a); foam.push([u, v, .3, .23, a, FLOOD, 0])}
   else {for (let q = 0; q < 8; q++) fk.box('straw', u + r(-.4, .4), FLOOD + .005, v + r(-.4, .4), r(.3, .9), .015, .04, col(0x9a8a5a, r(.8, 1.1)), {ry: a + r(-.6, .6)})}
  }
  // Caught wrack: against the guide-rope posts, drowned garden hurdles and the
  // upstream corners of the lane houses, each with foam along its face.
  const wk = new Mesher(91);
  {
   let n = 0;
   for (let v = RV(-4) + 1.6; v <= 56; v += 8) {const u = -4.1 + .2 * sin(v); foam.push(wrack(wk, u - .5, FLOOD, v, PI / 2 + r(-.3, .3), {r: r(.6, .9), seed: ++n, basket: n % 3 === 0}))}
   for (const [u, v, ang, low, kind, a, b] of doors) if (low && kind !== 'lamb' && (++n) % 2) {
    const [cu, cv] = W(u, v, ang, -a - .5, -b + .3); if (Hg(cu, cv) < FLOOD - .1) foam.push(wrack(wk, cu, FLOOD, cv, ang + PI / 2 + r(-.4, .4), {r: r(.7, 1.1), seed: n, basket: n % 4 === 1}));
   }
   // Drowned hurdles at the ends of lane gardens: the current packed them with straw.
   for (const [u, v, a] of [[-27, 40.5, .2], [17, 33.6, -.15], [36, 53, .35], [-52, 50, -.25], [4.5, 49.5, .1], [-36, 45, .5]]) {
    if (!free(u, v, .2)) continue;
    hurdle(wk, u, Hg(u, v), v, 2.4, 1, a); hurdle(wk, u + 2.4 * cos(a), Hg(u, v), v - 2.4 * sin(a), 2.2, .95, a + .12);
    const [fu, fv] = [u + 1.2 * cos(a) - .45 * sin(a), v - 1.2 * sin(a) - .45 * cos(a)];
    foam.push(wrack(wk, fu, FLOOD, fv, a + PI, {r: 1.6, seed: floor(u * 7), basket: u > 0}));
    foam.push([u + 1.2 * cos(a), v - 1.2 * sin(a), 2.4, .06, a, FLOOD, 0]);
   }
   for (let v = RV(-4) + 1.6; v <= 56; v += 4) foam.push([-4.1 + .2 * sin(v), v, .06, .06, 0, FLOOD, 1]);
  }
  {const o = wk.build('Caught wrack'); frame.add(o); own.push(o)}
  const drift = fk.build('Flood debris'); frame.add(drift); own.push(drift);
  ticks.push(t => {drift.position.y = .02 * sin(t * 1.1); drift.position.x = .05 * sin(t * .23)});
  {
   const ck = new Mesher(5); chair(ck, 0, 0, 0, 0, {tone: 0x7b5a3a});
   const o = ck.build('Floating chair'); o.position.set(-5.5, FLOOD - .36, 37.5); frame.add(o); own.push(o);
   ripple(-5.5, 37.5, .5, .5);
   ticks.push(t => {o.position.y = FLOOD - .36 + .02 * sin(t * 1.3); o.rotation.y = .4 + .08 * sin(t * .21); o.rotation.z = .03 * sin(t * .9)});
  }
  // Guide rope along the central lane for waders, on posts driven between the cobbles.
  {
   let prev = null;
   for (let v = RV(-4) + 1.6; v <= 56; v += 4) {
    const u = -4.1 + .2 * sin(v), y = Hg(u, v);
    k.span('oak', [u, y - .1, v], [u, FLOOD + 1.15, v], .05, .045, col(0x5b4330), 6); ripple(u, v, .4, .55);
    const top = [u, FLOOD + 1.05, v];
    if (prev) k.rope('plain', prev, top, .3, .018, col(0xc8a46e), 6, 4);
    prev = top;
   }
  }
  // The shelter's forecourt: Nan's stores, barrels, the pump; what the households carried up.
  for (const [u, v] of [[-8.6, -4.4], [-8.1, -3.5], [8.4, -4.2], [9.1, -3.6], [8.7, -2.7], [-3.4, RV(-3.4) - .6]]) barrel(k, u, Hg(u, v), v, 1, r(0, 3));
  for (let i = 0; i < 10; i++) crate(k, -10.6 + (i % 4) * .62, Hg(-10, -3.4) + floor(i / 4) * .32, -3.4 + (i % 2) * .1, .58, .3, .4, r(-.1, .1), 0xb59a6a);
  {
   // Nan's crate: barley sacks, a basket of roots, the salt crock.
   const u = 6.3, v = -2.9, y = Hg(u, v);
   crate(k, u, y, v, .9, .7, .7, .2); sack(k, u - .15, y + .7, v - .1, .8, 0, 0xb39a6c); sack(k, u + .22, y + .7, v + .12, .7, 1, 0xa48c62);
   basket(k, u + .85, y, v + .3, .3, .3, 0, kk => {for (let i = 0; i < 7; i++) kk.box('plain', r(-.12, .12), .3, r(-.12, .12), .12, .1, .1, col(0x8a5a3a))});
   barrel(k, u - .75, y, v + .45, .55);
   // WS3: a spare sack lying against the crate, tie toward the lane.
   kp(u + .1, y, v - .62, .15, () => lyingSack(k, {len: .7, w: .27, t: .22, tone: 0xb39a6c}));
  }
  // WS3 hero props at the Flood Kitchen targets. Loft crates (dry slat crates
  // of kindling, brought down from the loft) and the soaked woodpile by the hearth.
  slatCrate(k, -6.35, Hg(-6.35, -3.7), -3.7, .12); slatCrate(k, -5.7, Hg(-5.7, -3.55), -3.55, -.25, {fill: 0xcdb472});
  slatCrate(k, -6.05, Hg(-6.35, -3.7) + .45, -3.65, .5);
  logPile(k, 4.25, Hg(4.25, -4.25), -4.25, 0, {w: 1.05, h: .55, len: 1.1, wet: true});
  // Rag stakes closing the nesting ground at its north and south marks (the rag line in quay.js runs east-west).
  for (const [u, v, t] of [[48, 61, 0xb4533b], [48, 67, 0xe8dcc0]]) ragStake(k, u, max(Hg(u, v), FLOOD - .25), v, r(0, 3), {h: 1.45, rag: t});
  // Carried up from the lanes and stacked against the shelter wall: chairs on a
  // table, bedding, a dresser, a cradle, a roll of sacking, the families' chests.
  {
   const y = Hg(-5, -4.6);
   table(k, -5.2, y, -4.55, 0, {upside: true, len: 1.6});
   chair(k, -5.6, y + .1, -4.4, .3, {fallen: true}); chair(k, -4.8, y + .1, -4.6, 2.2, {tone: 0x8a6a48, fallen: true});
   chest(k, -3.1, y, -4.55, .05, 0x6f3d28); bedroll(k, -3.1, y + .7, -4.55, 0, {tone: cloths[0]}); bedroll(k, -3.3, y + 1.04, -4.5, .1, {tone: cloths[3]});
   k.box('oak', -6.75, y + .65, -4.75, .5, 1.3, .32, col(0x6f5139), {rx: -.16});
   for (const [x, z, a, t] of [[-7.2, -4.1, .4, 1], [-2.6, -3.9, 1.3, 5], [-4.2, -3.8, -.6, 2]]) bundle(k, x, y, z, a, {tone: cloths[t]});
   // A cradle on rockers, set where the bay's light reaches it.
   kp(-2.4, y, -4.2, .25, () => {k.box('oak', 0, .32, 0, .8, .3, .45, col(0x8a6a48)); for (const s of [-1, 1]) k.box('oak', s * .3, .08, 0, .06, .1, .62, col(0x6f5139)); k.box('plain', 0, .48, 0, .7, .04, .38, col(0xd8cdb2))});
  }
  // Inside the bay: straw pallets and bedding in rows, families' bundles, a bench.
  {
   const y = Hg(0, -7) + .19;
   for (let i = 0; i < 5; i++) {
    const x = -1.9 + i * .95, z = -8.6 + (i % 2) * .3;
    k.box('straw', x, y + .05, z, .8, .1, 1.7, col(0xb39a6c, r(.85, 1.05)), {ry: r(-.06, .06)});
    bedroll(k, x, y + .1, z - .55, PI / 2 + r(-.1, .1), {tone: cloths[(i * 3) % cloths.length], len: .7, r: .13});
   }
   bench(k, 1.9, y, -6.3, 1.6, .1); bench(k, -1.9, y, -6.5, 1.4, -.05);
   for (let i = 0; i < 4; i++) bundle(k, -2.2 + i * 1.4, y, -9.5, r(0, 3), {tone: cloths[(i + 2) % cloths.length], s: .8});
  }
  // Pump with its trough, the wayside post at the west gate, the tan-yard notice post.
  k.span('oak', [2.5, Hg(2.5, -4), -4], [2.5, Hg(2.5, -4) + 1.5, -4], .16, .13, col(0x5b4b3c), 7);
  k.span('iron', [2.5, Hg(2.5, -4) + 1.3, -4], [3.2, Hg(2.5, -4) + 1.55, -4], .04, .04, col(0x3a3634), 5);
  // WS3: the raised hearth as coursed fieldstones with a sooted flag top (was one textured box).
  {
   const y0 = Hg(2.5, -4);
   k.box('stone', 2.5, y0 + .2, -4, 1.72, .4, 1.72, col(0x6f685e));
   for (let side = 0; side < 4; side++) for (let i = 0; i < 5; i++) {
    const t = -.76 + i * .38 + k.j(.03), [dx, dz] = side < 2 ? [t, (side ? 1 : -1) * .9] : [(side === 2 ? 1 : -1) * .9, t];
    for (const c of [0, 1]) k.box('stone', 2.5 + dx, y0 + .1 + c * .22, -4 + dz, side < 2 ? .34 : .2, .2, side < 2 ? .2 : .34, col(0x958d80, .75 + k.r() * .35), {ry: k.j(.12)});
   }
   k.box('stone', 2.5, y0 + .43, -4, 1.86, .07, 1.86, col(0x7c766c), {ry: .02});
   k.box('plain', 2.45, y0 + .47, -4.2, 1.2, .01, 1, col(0x2a2622));
  }
  // The shelter bay's grain sacks: tied, slumped, leaning on one another (WS3; were lathe blobs in buildings.js).
  for (const [u, v, s, a, t] of [[-1.95, -5.25, 1, .3, 0xcdb17b], [-1.4, -5.5, 1.05, 1.8, 0xc4a874], [-.95, -5.15, .95, 3, 0xcdb17b], [-1.7, -5.85, .9, .9, 0xb9a06e], [-2.2, -5.75, 1, 2.2, 0xcdb17b], [-1.05, -5.8, 1, 4.1, 0xc4a874]]) sack(k, u, Hg(0, -7) + .17, v, s, a, t);
  kp(-1.5, Hg(0, -7) + .17 + .62, -5.5, .2, () => lyingSack(k, {len: .7, w: .26, t: .22, tone: 0xcdb17b}));
  {const u = -87.5, v = S(-87.5) - 3.6; k.span('oak', [u, Hg(u, v), v], [u, Hg(u, v) + 1.55, v], .11, .1, col(0x8f7f68), 6); for (let i = 0; i < 5; i++) k.box('plain', u, Hg(u, v) + .5 + i * .18, v + .1, .2, .02, .05, col(0xeae4d2))}
  const notice = [68, S(68) + 3.2];
  k.span('oak', [notice[0], Hg(...notice), notice[1]], [notice[0], Hg(...notice) + 2.2, notice[1]], .07, .07, col(0x5b4330), 5);
  k.box('oak', notice[0], Hg(...notice) + 1.78, notice[1] - .03, 1.4, .55, .05, col(0x5b4636));
  // The slip: a sandbag wall laid across where the water stopped, a skiff hauled up, oars.
  {
   const R = RV(0) - 3.8;
   for (const [u0, u1] of [[-11.8, -6.4], [5.2, 11.8]]) for (let u = u0; u < u1; u += 2.6) sandbags(k, u + 1.3, Hg(u + 1.3, R), R + .15 * sin(u), .03 * sin(u * 3), 5, 2);
   skiff(k, -8.6, Hg(-8.6, R - 4.4) + .16, R - 4.4, .6, {len: 3.4, tone: 0x5d4a37});
   for (const s of [-1, 1]) k.span('oak', [-7.2 + s * .3, Hg(-7.2, R - 6.6) + .05, R - 6.6], [-6.9 + s * .5, Hg(-7, R - 6.6) + .1, R - 4.2], .03, .03, col(0x8a6a48), 5);
   // Wrack line where the flood reached on the slip: reed straw and sticks.
   for (let i = 0; i < 220; i++) {
    const u = r(-12, 12), v = R + 1.6 + .5 * sin(u * .7) + r(-.45, .45), y = Hg(u, v) + .02, a = r(0, tau), l = r(.15, .7);
    k.quad('straw', [u, y, v], [u + cos(a) * l, y + .01, v + sin(a) * l], [u + cos(a) * l, y + .03, v + sin(a) * l + .03], [u, y + .02, v + .03], C(r() < .7 ? 0x9a8a5a : 0x4b3d2c, r(.8, 1.2)));
   }
  }
  yield;

  // Work on the slip: nets mended and hung, eel traps stacked, a skiff turned over on trestles.
  for (const [kind, u, v, a] of cl.slip_dress || []) {
   const y = Hg(u, v);
   kp(u, y, v, a, () => {
    if (kind === 'rack' || kind === 'nets') {
     for (const x of [-1.2, 1.2]) k.span('oak', [x, 0, 0], [x, 1.9, 0], .06, .05, col(0x5b4330), 5);
     k.span('oak', [-1.35, 1.85, 0], [1.35, 1.85, 0], .05, .05, col(0x6f5139), 5);
     const net = col(0x6b6a55), net2 = col(0x4f5244);
     for (let i = 0; i < 6; i++) {const x0 = -1.1 + i * .37, sag = .3 + .25 * sin(i * 1.7); k.quad('plain', [x0, 1.82, .02], [x0 + .37, 1.82, .02], [x0 + .37, .5 + sag, .05 + .04 * (i % 2)], [x0, .45 + sag, .05], net, net2)}
     if (kind === 'nets') for (let i = 0; i < 3; i++) k.box('plain', -.6 + i * .6, .06, .7, .55, .1, .45, col(0x5d5c4a, .9 + .1 * i), {ry: i});
    } else if (kind === 'traps') {
     for (let i = 0; i < 7; i++) {const row = i < 4 ? 0 : i < 6 ? 1 : 2, x = (i - (row === 0 ? 1.5 : row === 1 ? 4.5 : 6)) * .5; k.push(x, .2 + row * .36, 0, 0, 0, PI / 2); k.lathe('straw', 0, -.35, 0, [[.05, 0], [.17, .1], [.19, .4], [.16, .68], [.08, .72]], 9, col(0x8a7148, .85 + .05 * i)); k.pop()}
    } else {
     for (const x of [-1.1, 1.1]) {k.box('oak', x, .32, 0, .1, .64, .9, col(0x5b4330)); k.box('oak', x, .66, 0, .12, .06, 1, col(0x6f5139))}
     k.push(0, 1.05, 0, 0, 0, PI); skiff(k, 0, 0, 0, 0, {len: 3.4, beam: .6, tone: 0x5d4a37}); k.pop();
     k.box('tar', .4, .03, .6, .3, .06, .3, col(0x1f1a16));
    }
   });
  }
  // A drowned post-and-rail fence across the reed margin, straw and staves packed against it.
  {
   const F = cl.fence || [];
   for (let i = 1; i < F.length; i++) {
    const [a, b] = F[i - 1], [c, e] = F[i], L = hypot(c - a, e - b), n = Math.ceil(L / 2);
    for (let j = 0; j <= n; j++) {const t = j / n, u = a + (c - a) * t, v = b + (e - b) * t; k.span('oak', [u, Hg(u, v) - .2, v], [u + .04, FLOOD + .75 + .05 * sin(j * 3), v], .06, .05, col(0x4b3a2a), 5); foam.push([u, v, .07, .07, 0, FLOOD, 1])}
    for (const h of [.28, .62]) k.span('oak', [a, FLOOD + h, b], [c, FLOOD + h - .04, e], .04, .04, col(0x5b4330), 4);
    const ang = -atan2(e - b, c - a);
    foam.push(wrack(k, (a + c) / 2, FLOOD, (b + e) / 2 - .35, ang + PI, {r: min(1.5, L * .3), seed: 40 + i, basket: i === 1}));
    foam.push([(a + c) / 2, (b + e) / 2, L / 2, .04, ang, FLOOD, 0]);
   }
  }

  // ---- The displaced: household goods heaped on the street edges, handcarts, braziers.
  for (const [u, v, hw, hd] of cl.salvage || []) {
   const y = Hg(u, v), a = r(-.3, .3);
   chest(k, u - hw * .45, y, v - hd * .2, a);
   table(k, u + hw * .2, y, v, a + .1, {upside: true});
   chair(k, u + hw * .5, y + .05, v - .1, a + 1.2, {fallen: true});
   chair(k, u - hw * .1, y + .62, v + hd * .1, a + 2.6, {tone: 0x8a6a48});
   bedroll(k, u - hw * .6, y + .64, v - hd * .2, a + .1, {tone: cloths[(u * 7 >>> 0) % cloths.length]});
   bedroll(k, u + hw * .9, y, v + hd * .6, a + 1.5, {tone: cloths[(u * 3 >>> 0) % cloths.length]});
   sack(k, u + hw * 1.0, y, v - hd * .5); bundle(k, u - hw * 1.0, y, v + hd * .5, a + .5, {tone: cloths[2]});
   basket(k, u + hw * .1, y, v + hd * .9, .28, .3, a);
   k.box('oak', u - hw * .2, y + .65, v - hd * .9, .5, 1.3, .32, col(0x6f5139), {ry: a + .05, rx: -.18});  // a dresser propped against the pile
  }
  for (const [u, v, a] of cl.handcarts || []) {
   const y = Hg(u, v);
   kp(u, y, v, a, () => {
    k.box('oak', 0, .55, 0, .95, .08, 1.6, col(0x7a5a3c), {rx: .08});
    for (const s of [-1, 1]) {k.box('oak', s * .5, .7, 0, .05, .26, 1.6, col(0x6f5139)); k.push(s * .58, .42, -.1, 0, 0, PI / 2); k.lathe('oak', 0, -.04, 0, [[0, .42], [.07, .42], [.07, .36], [0, .36]], 12, col(0x4b3a2a)); k.pop()}
    for (const s of [-1, 1]) k.span('oak', [s * .4, .6, .8], [s * .35, .05, 1.9], .035, .03, col(0x6f5139), 5);
    bundle(k, .1, .6, -.2, .3, {tone: cloths[(u >>> 0) % 7]}); bedroll(k, -.15, .6, .35, PI / 2 + .2, {tone: cloths[3], len: 1}); chair(k, .1, .62, -.5, 2.4, {tone: 0x7b5a3a}); sack(k, -.2, .62, -.55);
   });
  }
  const brz = cl.braziers || [];
  for (const [u, v] of brz) {
   const p = brazier(k, u, Hg(u, v), v, r(0, tau)); fireAt.push([p[0], p[1] - .05, p[2], .75]);
   // Seats and belongings round the fire: stools, bundles, a bedroll.
   for (let i = 0; i < 3; i++) {const t = r(0, tau), d = r(1.7, 2.2); bundle(k, u + d * cos(t), Hg(u, v), v + d * sin(t), t, {tone: cloths[(i * 2 + floor(u)) & 7 % 7], s: r(.7, 1)})}
   bedroll(k, u + r(-1.5, 1.5), Hg(u, v), v + r(1.4, 1.8), r(0, 3), {tone: cloths[4]});
   firewood(k, u + 1.6, Hg(u, v), v - 1.3, .9, .5, r(0, 3));
  }
  // Street lanterns on posts: their glow and puddle reflections.
  for (const [u, v] of cl.lanterns || []) {const off = v > S(u) ? -1 : 1, p = lanternPost(k, u, Hg(u, v), v, off > 0 ? -PI / 2 : PI / 2, {h: 2.6, arm: .5}); lamp(...p)}
  // Shelter interior: Nan's trunk under the loft, Duchess, the pantry lanterns' glow.
  {
   const u = .1, v = -8.7, y = Hg(u, v) + .18;
   chest(k, u, y, v, 0, 0x84482e);
   const hen = creature('goose'); hen.scale.setScalar(.42); hen.position.set(u + .1, y + .62, v); hen.rotation.y = .6; hen.name = 'Duchess';
   hen.traverse(o => {if (o.isMesh) {o.castShadow = false; o.userData.ownMaterial = true}}); frame.add(hen); own.push(hen);
   ticks.push(t => {hen.rotation.y = .6 + .5 * sin(t * .4) * (sin(t * .13) > .6 ? 1 : 0)});
   for (const s of [-1, 1]) lamp(s * 2.42, Hg(0, -4.5) + 2.5, -4.41);
  }
  yield;

  // ---- The grain warehouse's hoist gable: the town's landmark, seen from the
  // approach roads and over the roofs. A tall weatherboarded cross-gable over
  // the bay with the loft door, hoist beam, rope and a sack on the hook, and a
  // lantern at the loft door.
  {
   const sh = doors.find(d => d[4] === 'shelter'), y0 = sh ? sh[7] : Hg(0, -10), V = -5.32;
   const board = col(0x7a583c), dark = col(0x4f3a2a), heart = col(0x5b4330), roofC = col(0x7f725f);
   const top = 8.3, ridge = 10.1, hw = 1.75;
   kp(0, y0, -10, 0, () => {
    const z = V + 10;   // local front face (shelter centre at v -10)
    k.box('oak', 0, (4.1 + top) / 2, z, hw * 2, top - 4.1, .14, board);                         // front face
    for (const sd of [-1, 1]) k.box('oak', sd * hw, (5.4 + top) / 2, z - 2.5, .14, top - 5.4, 5, board);   // cheeks back into the roof
    for (const sd of [-1, 1]) k.box('oak', sd * (hw + .02), (4.1 + top) / 2, z + .05, .2, top - 4.1, .2, heart);
    for (const yy of [4.15, 6.15, top - .05]) k.box('oak', 0, yy, z + .06, hw * 2 + .1, .16, .14, heart);
    // Gable triangles, front and back, and the bargeboards.
    for (const [zz, f] of [[z + .01, 1], [z - 5.1, -1]]) k.quad('oak', [-hw, top, zz], [hw, top, zz], [0, ridge - .1, zz], [0, ridge - .1, zz], board, board);
    for (const sd of [-1, 1]) k.span('oak', [sd * (hw + .3), top - .18, z + .22], [0, ridge + .08, z + .22], .07, .07, heart, 4);
    // Roof slopes.
    for (const sd of [-1, 1]) k.quad('slate', [sd * (hw + .32), top - .2, z + .3], [sd * (hw + .32), top - .2, z - 5.2], [0, ridge, z - 5.2], [0, ridge, z + .3], roofC, roofC.clone().multiplyScalar(.85));
    // Loft door, one leaf hooked open.
    k.box('oak', 0, 6.95, z + .09, 1.5, 1.6, .06, dark);
    k.box('oak', -.78 - .35, 6.95, z + .4, .06, 1.55, .72, board, {ry: .25});
    // Hoist beam out of the gable apex, block, rope and a sack on the hook.
    k.box('oak', 0, 9.05, z + .7, .2, .22, 1.7, heart);
    k.box('iron', 0, 8.82, z + 1.42, .14, .26, .12, col(0x3a3634));
    k.span('plain', [0, 8.7, z + 1.45], [0, 7.05, z + 1.45], .02, .02, col(0xc8a46e), 4);
    sack(k, 0, 6.35, z + 1.45, .9, .3, 0xb39a6c);
    k.box('oak', .95, 7.25, z + .18, .16, .24, .16, col(0x3a2c22));
   });
   glows.push(.95, y0 + 7.25, V + .2); glows.push(0, y0 + 6.95, V + .12);
   boxes.push([0, -7.6, hw + .4, 2.8, y0 + ridge + .3]);
  }

  // ---- The Drowned Lamb's river door, mooring on the quay lip, quay lanterns.
  {
   const ly = .14;
   for (let u = -19.4; u < -6.6; u += .26) k.box('oak', u, ly - .04, 51.95, .24, .08, 1.7, col([0x6f5139, 0x7a5a3c, 0x5b4330][(r() * 3) | 0]));
   for (const u of [-19.2, -15, -10.8, -6.8]) for (const v of [51.2, 52.7]) k.span('oak', [u, Hg(u, v) - .2, v], [u, ly - .02, v], .09, .085, col(0x3a2c22), 6);
   for (let s = 0; s < 3; s++) k.box('oak', -8.2, ly - .15 - s * .2, 53.1 + s * .32, 1.4, .1, .32, col(0x5b4330));
   // The river door is shut and barred.
   k.box('oak', -18.04, Hg(-18, 51) + .77, 51.22, 2.1, .14, .07, col(0x4b3a2a)); k.box('oak', -18.04, Hg(-18, 51) + 1.57, 51.22, 2.1, .14, .07, col(0x4b3a2a));
   k.span('oak', [-10.8, ly, 52.9], [-10.8, ly + 1.1, 52.9], .1, .09, col(0x4b3a2a), 6);
   const p = lanternPost(k, -16.2, ly, 52.6, -PI / 2, {h: 2.3, arm: .4}); lamp(...p); mirror(...p, 1.2); mirror(-16.3, 1.75, 51.25, .9); mirror(-9.2, 1.75, 51.25, 1.1); mirror(-12.6, 4.4, 51.4, .6);
   for (const u of [-19.2, -15, -10.8, -6.8]) {ripple(u, 52.7, .45, .5); foam.push([u, 52.7, .1, .1, 0, FLOOD, 1])}
   foam.push([-12.5, 54.4, 1.7, .5, .05, FLOOD, .9]);
   skiff(k, -12.5, FLOOD, 54.4, .05, {len: 3.4});
   k.rope('plain', [-10.8, ly + .8, 52.9], [-11, FLOOD + .25, 54.2], .1, .016, col(0xc8a46e), 4, 4);
  }
  for (const u of [-40, -33, -24, -12, 9.5]) {
   const v = QV(u) + .2;
   k.span('oak', [u, -.4, v], [u, .72, v], .13, .12, col(0x3a2c22), 7); ripple(u, v, .5, .5); foam.push([u, v, .13, .13, 0, FLOOD, 1]);
   k.span('iron', [u - .12, .55, v], [u + .12, .55, v], .15, .15, col(0x3b3530), 6);
  }
  skiff(k, -36.5, FLOOD - .02, 61.4, .08, {len: 3.8, beam: .66, tone: 0x5d4a37}); k.rope('plain', [-35, .6, QV(-35) + .2], [-35.2, FLOOD + .25, 61.1], .1, .016, col(0xc8a46e), 4, 4);
  skiff(k, -19.5, FLOOD - .02, 60.9, -.12, {len: 3.2, beam: .58}); k.rope('plain', [-24, .6, QV(-24) + .2], [-20.8, FLOOD + .25, 60.8], .1, .016, col(0xc8a46e), 4, 4);
  for (const [u, v] of [[4.3, 63.2], [-4.3, 62.8], [3.9, 84.6]]) {const p = lanternPost(k, u, .3, v, u > 0 ? 0 : PI, {h: 2.4, arm: .42}); lamp(...p); mirror(...p, 1.3)}
  lamp(-2.86, 4.3, 72.64);
  // Cargo set down at the pier head out of the wet: crates, casks, sacks, a basket.
  for (const [u, v, a, st] of [[-4.7, 60.3, .2, 1], [-5.3, 61.4, -.3, 0], [-3.9, 61.9, .5, 0], [4.9, 60.4, -.2, 1], [5.6, 61.6, .4, 0]]) {const y = Hg(u, v); crate(k, u, y, v, .72, .58, .54, a); if (st) crate(k, u + .05, y + .58, v - .05, .6, .48, .45, a + .4)}
  for (const [u, v] of [[4.2, 61.4], [3.7, 60.7], [-6.4, 62.1]]) barrel(k, u, Hg(u, v), v, .95);
  for (const [u, v, kk] of [[5.9, 59.9, 0xa48c62], [6.6, 60.4, 0x8f7a55], [-5.9, 59.8, 0xa48c62]]) sack(k, u, Hg(u, v) + .02, v, 1, 0, kk);
  basket(k, -3.3, Hg(-3.3, 60.6), 60.6, .3, .32);
  {const o = k.build('Brookhollow props'); frame.add(o); own.push(o); o.traverse(m => {if (m.isMesh) m.userData.ownMaterial = false})}
  {
   const board = paint(256, c => {c.fillStyle = '#4e3b2c'; c.fillRect(0, 0, 256, 256); c.fillStyle = '#efe2c4'; c.font = 'bold 44px Georgia'; c.textAlign = 'center'; c.fillText('NO HIDES', 128, 100); c.fillText('AFTER DARK', 128, 160)}, false);
   const o = new T.Mesh(new T.PlaneGeometry(1.3, .5), new T.MeshLambertMaterial({map: board})); o.position.set(notice[0], Hg(...notice) + 1.78, notice[1] + .01); o.rotation.y = 0; keep(o, 'Tan-yard notice');
  }
  // Chalked flood lines on the shelter's front, oldest highest; tonight's is the lowest.
  {
   const marks = [['SPRING', 2.95], ['WINTER', 2.55], ['THAW', 2.08], ['TONIGHT', 1.42]];
   const tex = paint(512, c => {
    c.clearRect(0, 0, 512, 512); c.strokeStyle = 'rgba(240,236,222,.92)'; c.fillStyle = 'rgba(240,236,222,.92)'; c.font = 'bold 30px Georgia'; c.textBaseline = 'middle'; c.lineCap = 'round';
    for (const [i, [word, h]] of marks.entries()) {
     const y = 512 - h / 3.3 * 512, x1 = 300 - i * 22;
     c.lineWidth = i === 3 ? 7 : 4.5; c.beginPath(); c.moveTo(14 + r(0, 6), y + r(-2, 2)); for (let x = 40; x <= x1; x += 30) c.lineTo(x, y + r(-3, 3)); c.stroke();
     for (let t = 0; t < 3 + i; t++) {c.beginPath(); c.moveTo(20 + t * 14, y - 10); c.lineTo(24 + t * 14, y + 10); c.stroke()}
     c.fillText(word, x1 + 16, y + r(-2, 2));
    }
    for (let i = 0; i < 2600; i++) {c.clearRect(r(0, 512), r(0, 512), r(1, 4), r(.5, 2))}
   }, false);
   const m = new T.MeshLambertMaterial({map: tex, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2});
   const o = new T.Mesh(new T.PlaneGeometry(3.3, 3.3), m); o.position.set(4.75, Hg(4.75, -5) + 1.65 + .12, -4.8); keep(o, 'Chalked flood lines'); o.renderOrder = 4;
  }
  yield;

  // ---- Carts the flood caught: sunk to the axles in the lanes.
  {
   const wc = new Clusters(), wk2 = new Mesher(13);
   for (const [u, v, a] of cl.wrecks || []) {
    ripple(u, v, 1.6, .55);
    // Axle-deep: the wheels' lower halves and the bed's underside are under the water.
    const o = make('cart', 3 + floor(abs(u))); o.rotation.set(.05, a + PI / 2, .14); o.updateMatrixWorld(true);
    const bb = new T.Box3().setFromObject(o), hgt = bb.max.y - bb.min.y;
    o.position.set(u, FLOOD - .68, v); void hgt;   // axle (about .7 m up) at the waterline, the bed just clear
    wc.add(o, 'wrecks');
    foam.push([u, v, .95, 1.6, a + PI / 2, FLOOD, .3]);
    foam.push(wrack(wk2, u - 1.4 * cos(a), FLOOD, v + 1.4 * sin(a), a, {r: .8, seed: 5 + floor(u)}));
   }
   for (const o of wc.build('Sunk carts')) {frame.add(o); own.push(o)}
   {const o = wk2.build('Cart wrack'); frame.add(o); own.push(o)}
  }

  // ---- Lamp glows, fire, smoke.
  for (const [u, v] of brz) glows.push(u, Hg(u, v) + 1.1, v);
  glows.push(2.4, Hg(2.4, -4.2) + .7, -4.2);
  glow = keep(glowPoints(glows), 'Lamp glows');
  hearthAt = fireAt.length; fireAt.push([2.4, Hg(2.4, -4.2) + .2, -4.21, .5]);
  fireM = keep(flames(fireAt, ctx.time), 'Brazier and hearth flames');
  smoke.add(2.4, Hg(2.4, -2.3) + 1.2, -4.3, 18, 9, 2.8, .26);
  for (const [u, v] of brz) smoke.add(u, Hg(u, v) + 1.4, v, 8, 4.5, 1.2, .16);
  for (const [kind, u, v, rot] of plan.buildings) if (r() < .34 && kind !== 'shelter' && !lowLane(u, v)) smoke.add(u + (rot % 2 ? 0 : 1.84), Hg(u, v) + 8.6, v - 1.5, 8, 5, 1.6, .2);
  keep(smoke.build('Smoke'), 'Smoke');
  keep(contactFoam(foam, {time: ctx.time, width: .32, opacity: .3}), 'Contact foam');
  const [hx, hz] = fromTown(2.4, -4.1); hearth.set(hx, Hg(2.4, -2.3) + 1, hz); fire.position.copy(hearth);
  {const [x, z] = fromTown(0, -7.3); inside.position.set(x, Hg(0, -7.3) + 2.6, z)}
  {const [x, z] = fromTown(-.6, -3.2); doorway.position.set(x, Hg(-.6, -3.2) + 2.3, z)}
  braziers.forEach((b, i) => {const [u, v] = brz[i], [x, z] = fromTown(u, v); b.position.set(x, Hg(u, v) + 1.4, z)});
  // Positional sound (WS3): the hearth, each brazier, the shelter crowd, the slip and quay water, work on the slip.
  {
   const E = (id, u, v, o) => {const [x, z] = fromTown(u, v); emit('brookhollow.' + id, {x, z, ...o})};
   E('hearth', 2.4, -4.2, {kind: 'fire', r: 14});
   brz.forEach(([u, v], i) => E('brazier' + i, u, v, {kind: 'fire', r: 12, level: .8}));
   E('crowd', 0, 2, {kind: 'crowd', r: 22});
   E('slip', 0, 17, {kind: 'water', r: 18, level: .8}); E('quay', 0, 58, {kind: 'water', r: 22}); E('lanes', -12, 36, {kind: 'water', r: 18, level: .7});
   const sd = (cl.slip_dress || [])[0]; if (sd) E('work', sd[1], sd[2], {kind: 'work', r: 18, level: .7});
  }
  yield;

  // ---- Residents. Households that wait, sit, kneel or queue are posed,
  // dressed apart and merged; walkers, waders, carriers and skiffs stay live.
  const statics = [], seats = new Mesher(9);
  const near = (u, v) => brz.reduce((b, p) => hypot(p[0] - u, p[1] - v) < hypot(b[0] - u, b[1] - v) ? p : b, brz[0] || [u, v + 1]);
  const carry = cl.carry || [];
  const okWalk = walkable(def, .35);
  let seed = 41, ci = 0, idx = 0;
  const queuePose = ['hold', 'fold', null, 'hold', 'slump', 'hold', 'fold', null];
  for (const [role, u, v, rad] of plan.people) {
   const s = (seed++ % 11) + 1; idx++;
   if (STATIC.has(role)) {
    const o = make('person', s);
    let face = 0, y = Hg(u, v), name = null, opt = {};
    if (role === 'queue') {face = atan2(2.4 - u, -3.6 - v) + r(-.25, .25); name = queuePose[rad % queuePose.length]}
    else if (role === 'door') {face = r(-.4, .4); name = idx % 2 ? 'lean' : 'fold'}
    else if (role === 'slip') {face = (v > 40 ? 0 : 0) + r(-.5, .5); name = ['fold', 'reach', null, 'slump'][idx % 4]}
    else if (role === 'bay' || role === 'bayground') {face = r(-.6, .6); y += .19; name = role === 'bay' ? 'sit' : 'ground'; opt = {seat: .42}}
    else {
     const [bu, bv] = near(u, v); face = atan2(bu - u, bv - v) + r(-.25, .25);
     name = {sit: 'sit', ground: 'ground', stand: 'warm', kneel: 'kneel', child: 'child'}[role];
     if (role === 'kneel') {const [hu, hv] = [u - 1.4, v + .6]; face = atan2(hu - u, hv - v)}
    }
    if (name === 'sit' && role !== 'bay') {seats.box('oak', u, y + .2, v, .42, .4, .38, col(0x6f5139), {ry: face})}
    if (name) pose(o, name, {t: r(0, 9), ...opt}); else o.userData.tick?.(r(0, 9), false);
    dress(o, s, idx * 31 + 7);
    o.position.set(u, y, v); o.rotation.y = face;
    statics.push(o); sitters.push([u, v, role]);
   } else {
    let o;
    if (role === 'pole') {
     o = new T.Group(); const sk = new Mesher(s + 3); skiff(sk, 0, 0, 0, 0, {len: 3.6, beam: .64});
     sk.span('oak', [-.95, 1.35, .25], [-2.3, -1.1, .55], .03, .03, col(0x8a6a48), 5); bundle(sk, .6, -.06, 0, .2, {tone: cloths[s % 7]}); bedroll(sk, 1.1, -.06, .1, 1.3, {tone: cloths[(s + 3) % 7]});
     o.add(sk.build('Skiff')); const man = make('person', s); man.position.set(-.8, -.1, 0); man.rotation.y = PI / 2 - .4; o.add(man); o.userData.man = man;
    } else {
     o = make('person', s);
     if (role === 'carry' || role === 'wader' && s % 2) {const b = new Mesher(s); bundle(b, 0, 0, 0, 0, {tone: cloths[s % cloths.length], s: .9}); const g = b.build('Carried bundle'); g.position.set(.18, 1.62, -.05); o.add(g); o.userData.load = true}
    }
    frame.add(o); own.push(o);
    const meshes = [], arms = []; o.traverse(m => {if (m.isMesh) {meshes.push(m); m.castShadow = false; m.receiveShadow = true} if (m.name === 'Sleeve' || m.name === 'Cuff') arms.push(m)});
    if (role === 'wader' || role === 'pole') ripple(u, v, role === 'pole' ? 1.1 : .55, role === 'pole' ? .7 : .8, o);
    // WS3: walkers wander a hidden box (or walk their carry route) on the
    // town's walkable ground, never through a house, stall or crate stack.
    const path = role === 'carry' ? carry[ci++ % max(1, carry.length)] : null;
    const half = {street: [rad, max(1.4, rad * .3)], wader: [rad, max(1.2, rad * .4)], back: [rad, rad * .5], dock: [rad, max(1, rad * .5)]}[role] || [1.5, 1.5];
    const w = role === 'pole' ? null : new Walker({home: [u, v], half, route: path, ok: okWalk, speed: role === 'wader' ? .7 : role === 'carry' ? 1.15 : 1.05, pause: role === 'wader' ? [4, 12] : role === 'dock' ? [5, 14] : [2.5, 9], seed: s * 131 + idx, yaw: r(0, tau)});
    live.push({o, role, u, v, rad, meshes, arms, w, phase: r(0, tau), speed: role === 'pole' ? .45 : 1, shown: true, shadow: true});
    people.push(o);
   }
   if ((statics.length + live.length) % 6 === 5) yield;
  }
  {const o = seats.build('Stools'); frame.add(o); own.push(o)}
  // Bake the posed households, one mesh per material per quarter.
  households = bakeZones(statics, o => o.position.x < -14 ? 'west' : o.position.x > 14 ? 'east' : o.position.z > 30 ? 'quay' : 'shelter', 'Households');
  for (const o of households) {frame.add(o); own.push(o)}
  ticks.push((t, dt) => {
   for (const p of live) {
    let u = p.u, v = p.v;
    if (p.w) {
     // Walkers keep walking while hidden (cheap) so they never jump when shown;
     // the legs follow the measured speed (core/anim.js).
     const st = p.w.step(dt); u = st.u; v = st.v;
     p.o.position.set(u, Hg(u, v), v); p.o.rotation.y = st.yaw;
     if (!p.shown) continue;
     stride(p.o, t, dt);
     if (p.o.userData.load && p.arms.length >= 4) {p.arms[2].rotation.x = -2.55; p.arms[2].rotation.z = .15; p.arms[3].rotation.x = -.6}
     continue;
    }
    if (!p.shown) continue;
    if (p.role === 'pole') {
     const a = t * p.speed / p.rad + p.phase; u = p.u + cos(a) * p.rad; v = p.v + sin(a) * 2;
     p.o.position.set(u, FLOOD + .02 * sin(t * 1.4), v); p.o.rotation.y = atan2(-cos(a) * 2, -sin(a) * p.rad); p.o.rotation.z = .02 * sin(t * 1.1);
     p.o.userData.man.userData.tick?.(t, false);
     continue;
    }
   }
  });
  // Under the storm cloud nothing in the town casts a sun shadow (location climate).
  group.traverse(o => {o.castShadow = false});
  return group;
 }

 const lensPoint = new T.Vector3();
 const view = new T.Matrix4(), frus = new T.Frustum(), ball = new T.Sphere();
 let tickN = 0;
 // Show the nearest walkers; shadows only close to the camera.
 function cull(cam) {
  const [cu, cv] = toTown(cam.position.x, cam.position.z);
  cam.updateMatrixWorld();
  const order = live.map(p => [hypot(p.o.position.x - cu, p.o.position.z - cv), p]).sort((a, b) => a[0] - b[0]);
  // Seated and queuing households drop out only from far overview distances.
  for (const o of households) {const c = o.geometry.boundingSphere.center; o.visible = hypot(c.x - cu, c.z - cv) < 88 + o.geometry.boundingSphere.radius * .5}
  // WS3: up to nine walkers within 44 m; a walker appears or goes only where
  // the camera cannot see it (or far off), with hysteresis, so nobody pops.
  view.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); frus.setFromProjectionMatrix(view);
  order.forEach(([d, p], i) => {
   const want = p.shown ? i < 11 && d < 50 : i < 9 && d < 44, shadow = false;
   let show = p.shown;
   if (want !== p.shown) {p.o.getWorldPosition(ball.center); ball.radius = 1.3; if (!frus.intersectsSphere(ball) || d > 46) show = want}
   if (show !== p.shown) {p.shown = show; p.o.visible = show}
   if (shadow !== p.shadow) {p.shadow = shadow; for (const m of p.meshes) m.castShadow = shadow}
  });
 }
 // Quest people stand in a faint warm pool of lamplight so they read from the
 // gameplay camera against the crowd (presentation only; the host owns them).
 let poolTex = null;
 function questActor(a) {
  const o = make('person', a.name.charCodeAt(0) % 11 + 1, a.name);
  poolTex ??= paint(64, c => {const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,196,120,.26)'); g.addColorStop(.6, 'rgba(255,170,90,.08)'); g.addColorStop(1, 'rgba(255,160,80,0)'); c.fillStyle = g; c.fillRect(0, 0, 64, 64)}, false);
  const d = new T.Mesh(new T.CircleGeometry(.8, 20).rotateX(-PI / 2), new T.MeshBasicMaterial({map: poolTex, transparent: true, depthWrite: false, blending: T.AdditiveBlending, fog: true}));
  d.position.y = .04; d.renderOrder = 4; d.name = 'Quest pool'; o.add(d);
  // No sun shadows in town (climate), and a pool of light never casts one, whatever the actor code sets.
  o.traverse(m => {if (m.isMesh) Object.defineProperty(m, 'castShadow', {get: () => false, set() {}})});
  return o;
 }
 return {
  floors, build, hearth,
  update(t, dt, focus, cam) {
   for (const f of ticks) f(t, dt);
   if (focus) underRoof(focus);
   const night = atmosphere.night;
   lamplight().emissiveIntensity = 1.25 * night; lamps(night);
   glow?.userData.set(night);
   if (waterMat) {waterMat.uniforms.night.value = night; if (cam && feed) feed.update(cam)}
   inside.intensity = .6 + 1.4 * night; doorway.intensity = .3 + 1.3 * night; for (const b of braziers) b.intensity = .8 + 1.6 * night;
   if (cam) {if (tickN++ % 12 === 0) cull(cam); smoke.update(t, cam, frameG)}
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
     // WS5: limited pull-in; pt3 (r1_126): but never left inside a house, where the near
     // cut tore the walls and roof apart round the lens.
     if (abs(x - u) < w + .75 && abs(z - v) < d + .75 && y < top + 1.5) {const inHouse = abs(cu - u) < w + .3 && abs(cv - v) < d + .3 && cam.position.y < top + .6; limit = min(limit, max(inHouse ? .18 : .55, k - .08)); break}
    }
   }
   if (limit < 1) {lensPoint.copy(focus); cam.position.lerp(lensPoint, 1 - limit)}
  },
  actor(a) {return a.kind === 'npc' ? questActor(a) : undefined},
  // pt3: the townsfolk who walk the streets can be examined and spoken to (pre-EoC
  // RuneScape's unnamed "Man" and "Woman" have Talk-to and Examine). They have no lines
  // of their own in the content yet, so they answer briefly and describe only what the
  // player can see them doing; no names or story are given them here.
  folk() {
   const out = [];
   for (const p of live) if (p.shown && p.role !== 'pole' && p.o.visible) out.push({o: p.o, role: p.role, load: !!p.o.userData.load});
   for (const [u, v, role] of sitters) {const [x, z] = fromTown(u, v); out.push({x, z, role})}
   return out;
  },
  dispose() {for (const o of own) o.traverse(m => {m.geometry?.dispose()}); own = []; boxes.length = 0; ticks.length = 0; people.length = 0; sitters.length = 0; live = []; households = []; casters = []; feed?.clear(); smoke.cols = []; smoke.n = 0; smoke.mesh = null; glow = fireM = null; group = null},
  lights: [fire, inside, doorway, ...braziers], spots: SPOTS.map(([label, u, v, text]) => [label, ...(u === null ? v : fromTown(u, v)), text]),
  climate: CLIMATE, reach: 80,
  grade(x, z, base) {const [u, v] = toTown(x, z); return townGrade(u, v, base)},
  water(x, z) {const [u, v] = toTown(x, z); return abs(u) < 100 && v > RV(u) - 2 && v < 110 ? FLOOD : -Infinity},
  // Art pass B3 (12/24 playthrough): the quay deck is a walk floor. Without it the
  // player walked on the drowned ground under the boards, and the camera clip cut a
  // hole through the deck to show them. Same plank top as quay.js (top .36, the
  // ramp down to the street from v 66 to 62); the host walk rect is u +-3.45.
  seat(x, z) {const [u, v] = toTown(x, z); if (abs(u) < 4.02 && v > 61.95 && v < 85.15) return .36 + (Hg(0, 62) - .36) * max(0, min(1, (66 - v) / 4))},
  wild(x, z) {const [u, v] = toTown(x, z); return !(u > -100 && u < 100 && v > -80 && v < 100)},
  shade(x, z, h, out, rd) {
   const [u, v] = toTown(x, z), rv = river(x, z);
   if (u > -98 && u < 96 && v > -44 && v < 64) {
    // Yards and plots between the houses: trodden earth; back gardens greener.
    const s = S(u);
    if (v < s + 30) out.lerp(v < s - 15 ? gardenC : yardC, (v < s - 15 ? .5 : .68) * (1 - smooth(86, 98, abs(u))));
    // The back lane: a trodden earth track bowing north between the back gardens (layout.py back_lane).
    if (u > -72 && u < 62 && v < -18 && v > -40) {const d = abs(v - (-28.5 + 4.2 * sin(u / 26 + .6))), k = 1 - smooth(1.2, 2.4, d + .5 * noise(u, v)); if (k > 0) out.lerp(trackC, k * .8 * (1 - smooth(54, 62, abs(u + 5))))}
    // Wet margins where the flood meets the land.
    const wt = wetness(h, FLOOD, .5); if (wt > 0) out.lerp(wetMud, wt * .7);
   }
   // Strip fields on the inside of the bend, between the Landing road and the river.
   if (rd.d > 9 && rv.d > rv.half + 14 && u < -105 && u > -330 && rd.side < 0 && rd.road?.id === 'brookhollow_to_landing') {
    const strip = floor((u * .8 + v * .6) / 11), kk = (strip * 7919 >>> 0) % 4;
    if (kk === 0 || kk === 2) {const f = .5 + .5 * sin((u * .6 - v * .8) * 2.6); out.lerp(plough, .55 + .2 * f)}
    else if (kk === 1) out.lerp(stubble, .5);
   }
  },
  present(flags) {
   lit = flags.has('FK_fire_lit') || flags.has('FK_done'); fire.on = true; fire.intensity = lit ? 5 : 1.4;
   // The hearth (a quest consequence, not the town's light): embers until it is lit.
   if (fireM && hearthAt >= 0) {const m = new T.Matrix4(), [x, y, z] = fireAt0(); const h = lit ? .95 : .32; m.makeScale(h, h, h).setPosition(x, y, z); fireM.setMatrixAt(hearthAt, m); fireM.instanceMatrix.needsUpdate = true}
  },
 };
 function fireAt0() {return [2.4, Hg(2.4, -4.2) + .2, -4.21]}
 // Town grading in the town frame: back gardens rising north, the dry street,
 // the revetment, the flooded low lanes, the drowned quay lip and the margin.
 function townGrade(u, v, base) {
  const edge = max(abs(u) - 96, -74 - v, v - 96);
  const w = 1 - smooth(0, 14, edge);
  if (w <= 0) return base;
  const s = S(u), R = RV(u), N = s - HALF(u) - 1.2, Q = QV(u);
  let h;
  if (v < N) h = max(STREET + (N - v) * .032, mix(STREET + (N - v) * .032, base, .35)) + .05 * noise(u, v);
  else if (v < R) h = STREET + .03 * noise(u * .7, v) - .05 * smooth(R - 3, R, v);
  else if (v < Q - .9) {
   h = LANES + .05 * noise(u, v);
   // The lanes climb out of the water toward the town's ends along a wandering line.
   h = mix(h, FLOOD + .45 + .1 * noise(u * .5, v * .5), smooth(62, 82, abs(u) + 9 * noise(u * .21, v * .27)));
  }
  else if (v < Q + 2.1) h = mix(LANES + .05, -1.1, smooth(Q - .4, Q + 2.6, v));
  else h = -1.25 - .45 * smooth(62, 76, v);
  if (v > s + 2 && v < R + 8 && abs(u) < 13) {const t = smooth(s + 3, R + 3.6, v), k = 1 - smooth(10.5, 13, abs(u)); h = mix(h, mix(STREET, LANES - .03, t), k)}
  for (const c of stairs) {const Rc = RV(c); if (abs(u - c) < 1.6 && v > Rc - 4.4 && v < Rc + 4.6) h = mix(h, mix(STREET, LANES, smooth(Rc - 2.9, Rc + 3.1, v)), 1 - smooth(1.1, 1.6, abs(u - c)))}
  if (u > 17 && v > 54) h = mix(h, -.42 + .1 * noise(u, v) - .55 * smooth(66, 72, v), smooth(17, 22, u));
  return mix(base, h, w);
 }
}

// [label, u, v, text] in the town frame; u null means v holds world [x, z].
const SPOTS = [
 ['Brookhollow road', null, [-14, 52], 'Cart road over the inside of the bend. Hedges, strip fields and the river beyond the willows.'],
 ['Field gate', null, [18, 168], 'A tally-notched gate post. The low strips flooded last spring; the high ones are in stubble.'],
 ['Brookhollow gate', -86, 9.5, 'The high street begins at a chalked wayside post. Smoke from the shelter kitchen.'],
 ['Flood shelter', 0, -1, 'The old grain warehouse. Chalked flood lines on the wall, oldest highest. Tonight\'s is the lowest.'],
 ['High street', -36, 4, 'Jettied fronts, lime render, the glass shop\'s bowls in the window. NO RIVERGLASS FOR CELLARS.'],
 ['The slip', 0, 17, 'The river has climbed the slip. A chair floats upright in the lane below.'],
 ['Low lanes', -4, 38, 'Chalked rings on every door: searched, empty, everyone out. Flood boards in the frames.'],
 ['Brookhollow quay', 0, 62, 'Hoist, lighter and Nan\'s worn step. The Drowned Lamb\'s river door is shut.'],
 ['Reed margin', 28, 60, 'Feeding traces in the mud. Rag stakes mark the closed nesting ground.']
];
