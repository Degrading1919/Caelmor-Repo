// Whisperflow Landing as a location module. The authored Whisperflow renderer
// modules build the panel in their original order, so the Landing's random
// sequence, art and lighting are exactly the reviewed study's. This module
// supplies the location contract around them: own terrain, floors, camera
// cutaways, reflections, actors, the ferry and the places to explore.
import * as T from 'three';
import {traces} from '../../whisperflow/traces.js';
import {soil, details} from '../../whisperflow/surface.js';
import {H, lots, terrain, bank, smooth} from '../../whisperflow/land.js';
import {grove, breeze} from './grove.js';
import {run} from '../../whisperflow/river.js';
import {fill} from '../../whisperflow/yard.js';
import {landingProps, heroPost} from './props.js';
import {Walker} from '../../kit/crowd.js';
import {figure as stride} from '../../core/anim.js';
import {Mesher} from '../../kit/mesher.js';
import {sight, SIGHT} from '../../core/sight.js';
// pt3 signpost: base (x, z) and a point up the road it points along (world road brookhollow_to_landing).
const SIGN = [4.1, 31.2, -8, 41];   // beside the road, not on it
import {bedroll, bundle, sackPile} from '../../kit/props.js';

const {abs, max, min, hypot, sin, cos, PI, atan2} = Math;
const PANEL = {x: 123, z0: -98, z1: 98, blend: 24};
const outside = (x, z) => {const dx = abs(x) - PANEL.x, dz = max(PANEL.z0 - z, z - PANEL.z1); return dx <= 0 && dz <= 0 ? 0 : hypot(max(0, dx), max(0, dz))};
const onFerry = (x, z) => abs(x - 4) < 1.5 && z > 5.7 && z < 24.8;

// [label, x, z, text, inspect plate]
const SPOTS = [
 ['The crossing', -3.7, -2, 'A pin cuts through the chalk. The clean paper claims the crossing is open.', [1.35, 2, -7.2, 3.7, .26, 7, 36]],
 ['The waiting carts', -9.92, -3.94, 'Crestbridge grain. A long wait in the mud.', [-8, 1.7, -8, 8, -.57, 14, 42]],
 ['Crew fire', 11.9, -7.5, 'A broken oar, a wet sounding line and one man with a fresh bandage.', [12.62, 1.95, -11.4, 8, -.21, 14, 42]],
 ['The marker bank', -2.64, bank(-2.64) - 2.6, 'Water over the notch means shut. Five submerged cuts. One clean cut a hand higher.', [-2.8, .53, -.48, 4.8, 2.18, 14, 36]],
 ['Ferry steps', 4, 3.4, 'The loading rope hangs idle.', [5, .71, 4, 10, .86, 26, 40]],
 ['The drowned pier', -15.4, bank(-15.4) - 2.05, 'A skiff lies against the stumps of the old crossing.', [-18.8, .15, 4.4, 7.8, 2.78, 19, 33]],
 ['Grain holding shed', -20, -11.86, 'Dry straw above the flood soil.'],
 ['High landing', -24, -26, 'Old fire rings mark a refuge above the river.'],
 ['Reed walk', 31.35, bank(31.35) - 3.08, 'Follow the disturbed mud towards the old footing.', [33, .65, bank(33) - 1, 4.4, 2.75, 17, 39]],
 ['The old footing', 46.4, bank(46.4) - 2.4, 'A torn post hole. Pale stone under the silt.', [47, .05, bank(47), 3, 2.1, 35, 39]],
 ['Brookhollow road', -12.8, -34, 'The line of carts has stopped. Smoke drifts up through the trees.'],
 ['Renewal coppice', -33, -19.1, 'Last year’s stools are throwing up new rods beside the cut ones.'],
 ['Ferry slip', 4.6, 26.4, 'Maelin\'s rope ferry lands here when the true post reads clear.']
];
// Landing NPCs were authored poses in the yard. WS3: the quest people are now
// their own kit/figure.js figures, placed and roamed by the host (Host/Wander.cs);
// the yard's poses for them are hidden. The yard's other people are client
// walkers (BYSTANDERS) that wander a box round their spot on open ground.
const SACKS = [[-22.9, -22.3, .4], [-22.7, -23.3, 1.3], [-22.1, -23.9, 2.1]];   // polish 7: delivered loads by the camp ring
const TRUNK = 8;   // yard.js: four carts and horses, then Nan's trunk
const DISTRICT = {9: 'maelin', 10: 'hollis', 11: 'wynn', 12: 'nan', 13: 'tovin', 16: 'dace'};
const BYSTANDERS = [14, 15, 17, 18, 19, 20];

export default function whisperflow(ctx) {
 const {world, clip, make} = ctx;
 // The Landing after The True Line (layout client.settled): which yard actors
 // have gone, who stays at the camp and what the camp holds.
 const after = ctx.def?.client?.settled || null;
 let camp = null, gone = [], settledNow = null, built = false, writs = null, delivered = [];
 let silt = null, siltGone = false;
 let panel = null, plants, district, reflect, floor, ticks = [], flats = [], marker, rise, props = null;
 const walkers = [];
 // WS4 crossing cutscene: the ferry's position along the lane while a scene plays, and Maelin poling it.
 let ride = null, pilot = null;
 const lights = [];
 const floors = [];
 // The far-bank road and slip sink only the plants that would stand on them.
 const sink = (x, z, w) => z > 18 && (abs(x - 4) < 2.4 && z < 30 || world.nearRoad(x, z, w + 1).d < w);

 function makePilot() {const o = make('person', 10, 'Maelin Rowe'); o.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true}); panel.add(o); return o}
 function ferryFlat() {
  const g = new T.Group(), wood = new T.MeshLambertMaterial({color: 0x7a5a3d}), dark = new T.MeshLambertMaterial({color: 0x3d2e22}), rope = new T.MeshLambertMaterial({color: 0xbfa070});
  const deck = new T.Mesh(new T.BoxGeometry(2.7, .16, 5.6), wood); deck.position.y = .46; g.add(deck);
  for (let i = -6; i <= 6; i++) {const b = new T.Mesh(new T.BoxGeometry(2.72, .025, .05), dark); b.position.set(0, .545, i * .43); g.add(b)}
  for (const s of [-1, 1]) {
   const side = new T.Mesh(new T.BoxGeometry(.18, .38, 5.8), dark); side.position.set(s * 1.36, .38, 0); g.add(side);
   for (const z of [-2.4, 0, 2.4]) {const p = new T.Mesh(new T.CylinderGeometry(.05, .05, .9, 6), wood); p.position.set(s * 1.28, .95, z); g.add(p)}
   const rail = new T.Mesh(new T.CylinderGeometry(.035, .035, 5, 6), rope); rail.rotation.x = PI / 2; rail.position.set(s * 1.28, 1.32, 0); g.add(rail);
  }
  // The sheave that runs on the guide rope, on its own short mast so it never reads as a floating disc (WS5d).
  const sheave = new T.Mesh(new T.CylinderGeometry(.16, .16, .1, 12), dark); sheave.rotation.z = PI / 2; sheave.position.set(1.36, 1.62, 0); g.add(sheave);
  const mast = new T.Mesh(new T.BoxGeometry(.09, 1.2, .12), wood); mast.position.set(1.43, 1.05, 0); g.add(mast);
  const axle = new T.Mesh(new T.CylinderGeometry(.03, .03, .2, 6), dark); axle.rotation.z = PI / 2; axle.position.set(1.4, 1.62, 0); g.add(axle);
  g.traverse(o => {if (o.isMesh) {o.castShadow = true; o.receiveShadow = true}});
  g.name = "Maelin's ferry"; return g;
 }

 function* build() {
  panel = new T.Group(); panel.name = 'Whisperflow panel';
  const blocks = [], block = (x, z, w, d) => blocks.push([x, z, w, d]);
  // Original Whisperflow build order (world.js): terrain, soil, grove, fill, run, details, traces.
  floor = terrain(); soil(floor.material); panel.add(floor); floors.push(floor);
  plants = grove(panel, block, sink); district = fill(panel, block, ticks); reflect = run(panel);
  details(panel); district.posts = traces(panel, block);
  // Clear only sightline vegetation between the camera and the walker.
  for (const tree of [plants.canopy, plants.root]) {
   const m = tree.material, prepare = m.onBeforeCompile, oldKey = m.customProgramCacheKey(); m.customProgramCacheKey = () => oldKey + '-clear';
   m.onBeforeCompile = (s, rr) => {
    prepare.call(m, s, rr); s.uniforms.clipDistance = clip; s.uniforms.sightAt = sight;
    // Polish 5 (r1b_103, r2_41): and the trunk or canopy in front of the creature being fought (core/sight.js).
    s.fragmentShader = 'uniform float clipDistance;\nuniform vec4 sightAt;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
    if(clipDistance>0. && (vViewPosition.z<clipDistance*.61 || (length(vViewPosition.xy)<1.8 && vViewPosition.z<clipDistance-.12)))discard;
    ${SIGHT}`);
   };
  }
  for (const i of [...Object.keys(DISTRICT), ...BYSTANDERS]) district.actors[i].visible = false;
  // Open ground for the yard walkers: inside the panel, back from the bank,
  // clear of every lot, cart, crate stack and trunk the build blocked.
  const hit = (x, z, m) => {for (const [a, b, w, d] of blocks) if (abs(x - a) < w + m && abs(z - b) < d + m) return true; return false};
  const ok = (x, z) => abs(x) < PANEL.x - 3 && z > PANEL.z0 + 3 && z < PANEL.z1 - 3 && z < bank(x) - 2 && !hit(x, z, .4);
  BYSTANDERS.forEach(i => {
   const src = district.actors[i], o = make('person', i + 1);
   o.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true});
   panel.add(o);
   const w = new Walker({home: [src.position.x, src.position.z], half: [3.2, 3.2], ok, speed: 1.05, pause: [3, 11], seed: 300 + i * 17, yaw: src.rotation.y});
   walkers.push({o, w, i, home0: [src.position.x, src.position.z], half0: [3.2, 3.2]});
  });
  yield;
  // Maelin's ferry across to the far-bank slip, its guide rope and landing boards.
  flats = [ferryFlat(), ferryFlat()]; for (const f of flats) {f.visible = false; panel.add(f)}
  flats[0].visible = true; flats[0].position.set(4, 0, 22.6);
  const ropeMat = new T.MeshLambertMaterial({color: 0xb39463});
  const guide = new T.Mesh(new T.CylinderGeometry(.028, .028, 21.5, 5), ropeMat); guide.rotation.x = PI / 2; guide.position.set(5.36, 1.62, 15.85); panel.add(guide);
  for (const z of [5.4, 26.3]) {const post = new T.Mesh(new T.CylinderGeometry(.13, .16, 2.4, 7), new T.MeshLambertMaterial({color: 0x5b4330})); post.position.set(5.4, world.ground(5.4, z) + .7, z); post.castShadow = true; panel.add(post)}
  for (let i = 0; i < 9; i++) {
   const b = new T.Mesh(new T.BoxGeometry(2.6, .09, .32), new T.MeshLambertMaterial({color: i % 3 ? 0x6f5139 : 0x8a6a48}));
   const z = 23.9 + i * .34; b.position.set(4, max(.42, world.ground(4, z)) + .05 - i * .004, z); b.receiveShadow = true; panel.add(b);
  }
  // True post marker and the rising water ring used by The True Line.
  marker = new T.Group();
  // Hero true post (WS3): kit marker post seated on the stone.
  marker.add(...heroPost().children);
  marker.visible = false; panel.add(marker);
  // The river reading its mark (WS5): river water welling up over the stone in
  // the Landing's own water shader, with rings spreading from the post.
  rise = new T.Group(); rise.name = 'River reading its mark';
  const well = new T.Mesh(new T.CircleGeometry(1.7, 40).rotateX(-PI / 2), ctx.water(.45)); well.renderOrder = 2; rise.add(well);
  rise.userData.rings = [0, 1, 2].map(i => {const m = new T.Mesh(new T.RingGeometry(.92, 1, 48).rotateX(-PI / 2), new T.MeshBasicMaterial({color: 0xe8f2ee, transparent: true, opacity: .5, depthWrite: false})); m.position.y = .015; rise.add(m); return m});
  rise.visible = false; panel.add(rise);
  // The shallows at the old footing (WS5): a sheet of still river water over the
  // silt where the crawlers stir, so "wade into the shallows" reads as water.
  // The shallows (WS5): a ragged pool of still river water centred on the old
  // footing, about the reach of the wade (2.3 m), so standing in it is wading in.
  // Polish 6 (blind playtest 5: "the shallows are a flat blue decal"): the water shader fades by the
  // distance from the bank, which it reads from uv.x; the flat shape gave it the shape's own x, so
  // one half vanished and the rest ended in a hard cut-out edge. The pool is now rings of vertices
  // whose uv.x grows from 0 at the ragged rim to deep at the centre: it feathers into the mud at the
  // edge like the river's own margin, murky with silt, and darkens towards the footing.
  const N = 18, RING = [1, .78, .52, .26], pos = [], uvs = [], idx = [], rim = i => 2.5 + .45 * sin(i * 2.7) + .25 * sin(i * 5.1);
  RING.forEach((f, j) => {for (let i = 0; i < N; i++) {const a = i / N * PI * 2, r = rim(i) * f; pos.push(cos(a) * r, 0, -sin(a) * r * .85); uvs.push(j * .62, 0)}});
  pos.push(0, 0, 0); uvs.push(RING.length * .62, 0);
  for (let j = 0; j < RING.length - 1; j++) for (let i = 0; i < N; i++) {const a = j * N + i, b = j * N + (i + 1) % N, c = a + N, d = b + N; idx.push(a, c, b, b, c, d)}
  for (let i = 0; i < N; i++) idx.push((RING.length - 1) * N + i, RING.length * N, (RING.length - 1) * N + (i + 1) % N);
  const pool = new T.BufferGeometry(); pool.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); pool.setAttribute('uv', new T.Float32BufferAttribute(uvs, 2)); pool.setIndex(idx);
  const sheet = new T.Mesh(pool, ctx.water(1)); sheet.material.side = T.DoubleSide;
  sheet.position.set(46, H(46, -.8) + .06, -.8); sheet.name = 'Footing shallows'; sheet.renderOrder = 1; panel.add(sheet);
  // Floors the pointer can land on: the panel terrain plus a plane over the ferry steps.
  const steps = new T.Mesh(new T.PlaneGeometry(3.4, 9).rotateX(-PI / 2), new T.MeshBasicMaterial({visible: false}));
  steps.position.set(4, .54, 4.5); panel.add(steps); floors.push(steps);
  // WS3 hero props at the quest targets (after the panel, so its random draws are unchanged).
  props = landingProps(panel, ctx.time); lights.push(props.light);
  // Polish 7 (blind playtest 6: "Clear the silt" changed nothing to see): a low bank of silt lies over
  // the footing stone until the player clears it (present: silt_clear), then it washes down and away.
  {const sg = new T.CylinderGeometry(.74, .95, .16, 16, 1); const sp = sg.attributes.position; for (let i = 0; i < sp.count; i++) {const a = Math.atan2(sp.getZ(i), sp.getX(i)); if (sp.getY(i) > 0) sp.setY(i, sp.getY(i) + .03 * sin(a * 3) + .02 * sin(a * 7))} sg.computeVertexNormals();
   silt = new T.Mesh(sg, new T.MeshStandardMaterial({color: 0x51432f, roughness: 1, flatShading: true})); silt.name = 'Silt over the footing';
   silt.position.set(46, H(46, -.8) + .15, -.8); silt.userData.y = silt.position.y; silt.receiveShadow = true; panel.add(silt)}
  // pt3: a wooden signpost where the ferry road leaves the far bank, its arm pointing up the
  // road. Pre-EoC RuneScape puts signposts at road junctions, examined for the way (the wiki's
  // Signpost page). Examine reads it; no new place is named, only Brookhollow at the road's end.
  {
   const k = new Mesher(7330), x = SIGN[0], z = SIGN[1], y = H(x, z), wood = new T.Color(0x6f5236), board = new T.Color(0x9a7a52);
   k.span('oak', [x, y - .1, z], [x + .01, y + 1.75, z], .065, .055, wood, 6);
   const ry = -atan2(SIGN[3] - z, SIGN[2] - x);
   k.box('oak', x + .34 * cos(-ry), y + 1.48, z + .34 * sin(-ry), .78, .2, .045, board, {ry});
   k.box('oak', x + .72 * cos(-ry), y + 1.48, z + .72 * sin(-ry), .1, .14, .05, board, {ry: ry + PI / 4});
   const o = k.build('Signpost'); panel.add(o); block(x, z, .25, .25);
  }
  // Keep the yard walkers out of the new props (client-only list; host nav is the mask).
  for (const [x, z, w, d] of [[-24, -26, 1.1, 1.1], [-22, -25, .8, .8], [-33, -19, .8, .8], [-35.4, -21.6, 1.4, 1.4], [-35.6, -19.6, 1.3, 1], [-22, -27.45, .8, .3]]) block(x, z, w, d);
  if (after) {
   // The carts and horses that leave, each with the contact shade the yard laid under it.
   const shades = panel.children.filter(m => m.isMesh && m.geometry?.type === 'PlaneGeometry' && m.material?.transparent && m.material?.map);
   gone = after.gone.map(i => district.actors[i]).filter(Boolean).map(o => ({o, shade: shades.find(m => hypot(m.position.x - o.position.x, m.position.z - o.position.z) < .05)}));
   // The settled camp: bedrolls rolled by the fire, the households' bundles and a last few sacks.
   const k = new Mesher(7311), at = (x, z) => H(x, z);
   for (const [x, z, a] of after.bedrolls || []) bedroll(k, x, at(x, z), z, a, {tone: [0xb7a585, 0x8a7a5e, 0x9a5a3a, 0x6b5a4a][Math.abs(Math.round(x * 7)) % 4]});
   for (const [x, z, a] of after.bundles || []) bundle(k, x, at(x, z), z, a, {tone: [0x8f4d3a, 0x5b6346, 0x6b5a6a][Math.abs(Math.round(z * 5)) % 3]});
   for (const [x, z, a] of after.sacks || []) sackPile(k, x, at(x, z), z, a, {n: 2, rows: 2, top: 1});
   camp = k.build('Settled camp'); camp.visible = false; panel.add(camp);
   for (const [x, z] of [...(after.bedrolls || []), ...(after.bundles || []), ...(after.sacks || [])]) block(x, z, .55, .55);
  }
  // Polish 6 (blind playtest 5: "the sacks vanish when I set them down"): each load the player sets
  // down at the camp ring stays there as two sacks by the ring, as Tutorial Island leaves what you
  // make or bring where you put it; the settled camp (quest done) keeps its own pile.
  // Polish 7: they lie along the far (south-west) edge of the moved ring, away from the road in,
  // clear of the fire and the deposit chest (pt6 read the chest among them as a red sack).
  delivered = SACKS.map(([x, z, a], i) => {const k = new Mesher(7400 + i); sackPile(k, x, H(x, z), z, a, {n: 2, rows: 1, top: 0}); const m = k.build('Delivered sacks ' + (i + 1)); m.visible = false; panel.add(m); return m});
  built = true;
  return panel;
 }
 function seat(x, z) {
  if (outside(x, z) > 0) return undefined;
  if (onFerry(x, z) && z > 7.1 && z < 24.6) return .545;
  if (abs(x - 4) < 1 && z >= -1.72 && z < 7.26) return .542;
  for (const [k, a, c, w] of lots) if (k === 'crew' || k === 'grain') {
   const b = k === 'grain' ? 3.3 : 2.85;
   if (abs(x - a) < w - .58 && abs(z - c) < b) return H(a, c) + .18;
   if (abs(x - a + (k === 'crew' ? 1.48 : 0)) < 1.19 && z - c >= b && z - c < b + 1.4) return H(a, c) + .18 * (1 - (z - c - b) / 1.4);
  }
  return undefined;
 }
 return {
  floors, build, seat, lights, spots: SPOTS,
  overview: [2, 2, -6, 31, -.24, 20, 41],
  shadowAnchor: [0, 0],
  surface(x, z) {const o = outside(x, z); if (o >= PANEL.blend) return null; return {h: H(x, z), w: o <= 0 ? 1 : 1 - smooth(0, PANEL.blend, o)}},
  distance: outside,
  ownsWater: (x, z) => outside(x, z) <= 0,
  wild: (x, z) => outside(x, z) > 0,
  climate: 'landing', reach: 70,
  // Quest consequences shown in the world: the weathered post is gone once picked up.
  present(flags) {
   if (props?.oldPost) props.oldPost.visible = !flags.has('post_found');
   siltGone = flags.has('silt_clear');
   if (silt && !silt.userData.seen) {silt.userData.seen = true; if (siltGone) silt.scale.y = .02}   // already cleared at login: no replay
   delivered.forEach((m, i) => {m.visible = flags.has('sack' + (i + 1) + '_done') && !flags.has('quest_done')});
   // Polish 6 (pt5): the emergency writ ("OPEN") comes down from the tollpost once Hollis shuts the
   // crossing, so the board shows only the chalked "CROSSING SHUT".
   // Polish 7 (blind playtest 6: "the CROSSING SHUT / OPEN sign never changes"): the writ list was kept
   // from the first panel built, so after the Landing was rebuilt (streamed out and back) it hid meshes
   // no longer in the scene. It is looked up again whenever the panel is a new one.
   if (panel && writs?.panel !== panel) {writs = []; writs.panel = panel}
   if (panel) {writs ??= []; if (!writs.length) panel.traverse(m => {if (m.isMesh && m.material?.map?.name === 'Emergency writ') writs.push(m)}); for (const m of writs) m.material.visible = !flags.has('crossing_closed')}   // polish 7: the material, since the camera cut-away restores mesh visibility
   // After The True Line the carts have crossed and the camp has settled.
   const settled = !!after && flags.has(after.flag);
   if (after && built && settled !== settledNow) {
    settledNow = settled;
    for (const {o, shade} of gone) {o.visible = !settled; if (shade) shade.visible = !settled}
    if (camp) camp.visible = settled;
    for (const p of walkers) {
     const home = settled ? after.stay?.[p.i] : p.home0, w = p.w;
     p.o.visible = !settled || !!home;
     if (home) {w.home = home.slice(); w.half = settled ? [1.4, 1.4] : p.half0; w.u = home[0]; w.v = home[1]; w.goal = null; w.wait = w.r() * 3}
    }
   }
   // WS5d: Nan's trunk stays by the high landing fire once carried up (also after a relog).
   const trunk = district?.actors?.[TRUNK];
   // Polish 6: once carried up it stands behind Nan's new stand, not where people stop to talk.
   if (trunk) {const [x, z, yaw] = flags.has('trunk_done') ? [-27.5, -26.2, 1.1] : [-12.3, -7.5, .3]; trunk.position.set(x, H(x, z), z); trunk.rotation.y = yaw}
  },
  // Polish 6: solid props the walk mask does not hold (the seated true post on its stone, the camp
  // fire's ring, Nan's trunk once carried up): a player standing inside one is drawn at its edge.
  standOff(x, z) {
   const solids = [[-24, -26, 1.05]];
   // Polish 7 (pt6: the player stood in the delivered sack pile): the sacks are solid too.
   delivered.forEach((m, i) => {if (m.visible) solids.push([SACKS[i][0], SACKS[i][1], .62])});
   if (marker?.visible) solids.push([marker.position.x, marker.position.z, .62]);
   const tr = district?.actors?.[TRUNK]; if (tr) solids.push([tr.position.x, tr.position.z, .75]);
   for (const [cx, cz, r] of solids) {const dx = x - cx, dz = z - cz, d = hypot(dx, dz); if (d < r) {const k = d > .01 ? r / d : 1; return d > .01 ? [cx + dx * k, cz + dz * k] : [cx + r, cz]}}
   return null;
  },
  haze: (x, z) => 1 - smooth(0, 70, outside(x, z) + max(0, z - 22)),
  // pt3: things drawn only by this location that can be examined (the far-bank signpost).
  marks() {return panel ? [{x: SIGN[0], z: SIGN[1], name: 'Signpost', height: 2, r: .5, ex: 'A wooden signpost. Its arm points up the road: Brookhollow.'}] : []},
  actor(a) {
   const i = Object.entries(DISTRICT).find(([, id]) => id === a.id || id === 'maelin' && a.id === 'maelin_return')?.[0];
   if (i !== undefined) {
    // Dace stays seated at the crew fire, facing it as the yard pose did.
    if (DISTRICT[i] === 'dace') {const o = make('sit', 7, a.name); o.userData.face = district.actors[i].rotation.y; return o}
    return undefined;
   }
   if (a.kind === 'npc' && !(a.id.endsWith('_camp') || ['ansel', 'maelin_footing'].includes(a.id))) return null;
   return undefined;
  },
  update(t, dt, focus) {
   if (silt) {const s = silt.scale.y + (siltGone ? -dt * .7 : 1); silt.scale.y = Math.max(.02, Math.min(1, s)); silt.position.y = silt.userData.y - .1 * (1 - silt.scale.y); silt.visible = silt.scale.y > .03}
   ticks.forEach(fn => fn(t)); breeze.value = t; props?.update(t, ctx.cam);
   for (const p of walkers) {if (!p.o.visible) continue; const st = p.w.step(dt); p.o.position.set(st.u, H(st.u, st.v), st.v); p.o.rotation.y = st.yaw; stride(p.o, t, dt)}
   const live = ctx.live, st = live?.state, p = ctx.player.position;
   // Ferry: rides under whoever is on the lane, otherwise waits at the nearer slip.
   const riders = [p, ...(st?.peers || [])].filter(q => onFerry(q.x, q.z) && q.z > 7.6 && q.z < 24.4);
   if (ride !== null) {flats[0].visible = true; flats[0].position.set(4, .02 * sin(t * 1.3), ride); flats[1].visible = false}
   else flats.forEach((f, i) => {
    const q = riders[i];
    if (q) {f.visible = true; f.position.set(4, .02 * sin(t * 1.3), max(9.6, min(22.4, q.z)))}
    else if (i === 0) {f.visible = true; f.position.set(4, .02 * sin(t * 1.3), p.z > 15 ? 22.4 : 9.6)}
    else f.visible = false;
   });
   // Polish 5 (blind playtest 4, "The crossing"): the step says Maelin is ready at the ferry
   // steps, so while the ferry offers Cross she waits on its deck at the nearer slip, facing
   // the bank (Tutorial Island ends with the guide standing by the way off the island).
   const fe = st?.near?.find(a => a.kind === 'ferry'), waits = ride === null && fe?.opts?.some(o => o.o === 'Cross');
   if (waits) {
    const fz = flats[0].position.z, near = fz < 15;
    pilot ??= makePilot(); pilot.visible = true; pilot.rotation.set(0, near ? PI : 0, 0);
    pilot.position.set(4.7, .545 + flats[0].position.y, fz + (near ? 1.4 : -1.4));
   } else if (ride === null && pilot) pilot.visible = false;
   // Polish 6 (pt5): she was drawn twice, on the deck and at the camp fire; while she waits on the
   // ferry (or poles it) the camp-fire Maelin is not drawn.
   if (waits || ride !== null) for (const a of st?.near || []) if (a.kind === 'npc' && a.id.startsWith('maelin')) {const o = live.figure?.(a.id); if (o) o.visible = false}
   const post = st?.near?.find(a => a.id === 'true_post');
   marker.visible = !!post; if (post) marker.position.set(post.x, world.seat(post.x, post.z), post.z);
   rise.visible = (st?.me?.rise || 0) > 0;
   if (rise.visible) {
    const k = st.me.rise / 100;
    // Polish 7 (blind playtest 6: "nothing visible happens during Watch the river"): the water climbs to
    // the notch (0.45 m) and turns on itself while it stands there, and a camera shot (content cutscene
    // river_reads_mark) frames it.
    rise.position.set(46, world.seat(46, -.8) + .04 + .45 * sin(PI * k), -.8); rise.scale.setScalar(.7 + .7 * sin(PI * k)); rise.rotation.y = t * 1.4;
    rise.userData.rings.forEach((m, i) => {const a = (t * .55 + i / 3) % 1; m.scale.setScalar(.6 + 1.8 * a); m.material.opacity = .55 * (1 - a)});
   }
   void focus; void dt;
  },
  // Pull the lens in at exterior walls and cut away the roof when walking inside.
  lens(focus, cam, still) {
   const p = ctx.player.position, [a, b, e] = [focus.x, focus.y, focus.z];
   for (let i = 0; i < district.houses.length; i++) {
    const house = district.houses[i], [k, X, Z, w, L] = lots[i];
    for (const part of house.children) part.visible = true;
    if (still) continue;
    if ((k === 'crew' || k === 'grain') && abs(p.x - X) < w - .45 && abs(p.z - Z) < L - .45) {for (const part of house.children) if (part.userData.high) part.visible = false; continue}
    let limit = 1;
    for (let n = 1; n <= 25; n++) {
     const u = n * .04, x = a + (cam.position.x - a) * u, z = e + (cam.position.z - e) * u;
     if (abs(x - X) < w - .12 && abs(z - Z) < L - .15 && b + (cam.position.y - b) * u < house.position.y + 5.45) {limit = u - .046; break}
    }
    // WS5: a gentle, limited pull-in (never closer than 60%); a house still in the way
    // has its roof cut away instead of the camera diving into the timber.
    // pt3 (r1_86): a roof right beside the lens fills half the screen without being on the
    // line to the player; it is cut away too when the camera stands over or beside the
    // building (within 2.5 m of its walls) and no higher than 4 m above the ridge.
    const cx = cam.position.x, cz = cam.position.z, beside = abs(cx - X) < w + 2.5 && abs(cz - Z) < L + 2.5 && cam.position.y < house.position.y + 9.5;
    if (limit < .6 || beside) for (const part of house.children) if (part.userData.high) part.visible = false;
    if (limit < 1) cam.position.lerp(focus, 1 - max(.6, limit));
   }
  },
  // Cutscene hook (core/cutscene.js): the crossing played as a scene, no walking on
  // the water. k is 0..1 through the scene (null ends it); d.from / d.to are the
  // host's two ends. Returns the camera focus (the moving deck) and where the
  // player stands on it.
  scene(name, k, d) {
   // Polish 7 (blind playtest 6: after the crossing the ferry was drawn back at the Landing pier): the
   // far slip lies outside this location's area, so update() stops when the player lands there and the
   // ferry kept its last idle place. The scene's end now leaves it moored at the slip it went to.
   if (k === null || k === undefined) {if (ride !== null && flats[0]) {const zEnd = name === 'ferry_back' ? 9.6 : name === 'ferry_out' ? 22.4 : ride; flats[0].position.z = zEnd; flats[0].visible = true; flats[1].visible = false} ride = null; if (pilot) pilot.visible = false; return null}
   if (name !== 'ferry_out' && name !== 'ferry_back' || !panel) return null;
   const out = name === 'ferry_out', z0 = out ? 9.6 : 22.4, z1 = out ? 22.4 : 9.6;
   const m = k < .14 ? 0 : k > .86 ? 1 : (k - .14) / .72, e = m * m * (3 - 2 * m);
   ride = z0 + (z1 - z0) * e;
   pilot ??= makePilot();
   const bob = .02 * sin(k * 40), dir = out ? 1 : -1;
   pilot.visible = true; pilot.position.set(4.85, .545 + bob, ride - 1.9 * dir); pilot.rotation.y = out ? 0 : PI;
   pilot.rotation.z = .08 * sin(k * 9);
   const deck = {x: 3.6, y: .545 + bob, z: ride + .6 * dir};
   // Step aboard at the start and off at the end, from and to the host's two ends.
   const a = d?.from ? {x: d.from[0], z: d.from[1]} : deck, b = d?.to ? {x: d.to[0], z: d.to[1]} : deck;
   let rider = deck;
   if (k < .14) {const u = k / .14; rider = {x: a.x + (deck.x - a.x) * u, y: world.seat(a.x, a.z) * (1 - u) + deck.y * u, z: a.z + (deck.z - a.z) * u}}
   else if (k > .9) {const u = (k - .9) / .1; rider = {x: deck.x + (b.x - deck.x) * u, y: deck.y * (1 - u) + world.seat(b.x, b.z) * u, z: deck.z + (b.z - deck.z) * u}}
   return {focus: {x: 4, y: .9, z: ride}, rider: {...rider, yaw: out ? 0 : PI}};
  },
  beforeRender(r, cam, t, still) {if (panel.visible && !window.lab?.noReflect) reflect(r, cam, t, still % 2 === 0)}
 };
}
