// Lowmark client shell. Loads the world description, registers every location
// module it lists, and runs renderer, camera, input, residency, atmosphere and
// the authoritative connection. Nothing here names a location: locations join
// by adding a folder with layout.py and location.js.
//
// Order: title and name (core/ui/front.js) while the world file and location
// modules load; the loading screen while the locations build and the land
// streams; character creation once for a new character; then the game with the
// interface in core/ui (minimap, side panel, chatbox, dialogue, menus).
import * as T from 'three';
import './ui/style.js';
import {finish} from '../whisperflow/finish.js';
import {aim, silhouette} from './sight.js';
import {make} from '../kit/figure.js';
import {loadWorld, compose, Frame, rng, smooth} from './world.js';
import {materials, waterMaterial, makeShade, buildTile, track, puddles, ribbon, TILE, X0, Z0} from './terrain.js';
import {verge} from './verge.js';
import {Residency, LightPool, Places} from './residency.js';
import {Atmosphere, CLIMATES} from './atmosphere.js';
import {connect} from './net.js';
import {feedback} from './feedback.js';
import {sound} from './audio.js';
import {footfalls, speed} from './anim.js';
import {creature} from '../kit/creatures.js';
import {front as frontScreens} from './ui/front.js';
import {hud as makeHud} from './ui/hud.js';
import {NORTH_YAW} from './ui/minimap.js';
import {dialogue as makeDialogue} from './ui/dialogue.js';
import {dress, catalogue, valid} from './ui/look.js';
import {enabled as glbBodies, preload as preloadBodies} from '../kit/body.js';
import {cutscenes} from './cutscene.js';

const {sin, cos, abs, min, max, hypot, floor, PI} = Math;
const $ = s => document.getElementById(s), q = new URLSearchParams(location.search), review = q.has('review'), debug = q.has('debug');
// Automated runs (the tools in tools/) ask to skip the front screens with ?auto.
// Everyone else, a browser under automation included, gets the title screen and,
// for a new character, creation (WS5 playtest: a blind tester was dropped straight in).
const auto = review || q.has('auto');
const frontUi = frontScreens({auto});
if (auto) frontUi.el.hidden = true;
const nextPaint = () => new Promise(r => requestAnimationFrame(() => r()));

// ---- Renderer, scene, camera and lights (Whisperflow's look) -------------------
const r = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: review, powerPreference: q.has('eco') ? 'low-power' : 'high-performance'});
r.setPixelRatio(Math.min(1.35, devicePixelRatio)); r.setSize(innerWidth, innerHeight);
document.body.prepend(r.domElement); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.shadowMap.autoUpdate = false;
const scene = new T.Scene(), cam = new T.PerspectiveCamera(58, innerWidth / innerHeight, .082, 288);
scene.background = new T.Color(0xc7d4ce); scene.fog = new T.FogExp2(0xadc4ce, .0108);
const sun = new T.DirectionalLight(0xffe2b3, 2.85); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, {left: -36, right: 36, top: 36, bottom: -36, near: 1, far: 120}); sun.shadow.normalBias = .021; sun.shadow.bias = -.00018;
const hemi = new T.HemisphereLight(0xe0eeff, 0xb79c82, 1.58);
scene.add(hemi, sun, sun.target);
const pool = new LightPool(scene, 4);
const draw = finish(r); r.info.autoReset = false;
const atmosphere = new Atmosphere({scene, sun, hemi});

// ---- World and locations ---------------------------------------------------
const W = await loadWorld('');
const world = compose(W);
const time = {value: 0}, mat = materials();
const root = new T.Group(); root.name = 'Lowmark world'; scene.add(root);
const floors = [], res = new Residency(r);
const places = new Places({res, root, cam, scene, renderer: r, floors, pool, direct: q.has('simple'), clip: mat.clip, onRelease: m => atmosphere.waters.delete(m)});
const water = (silt = .3) => {const m = waterMaterial(time, silt); atmosphere.waters.add(m); return m};
let live = null, player = null;
for (const def of W.defs) {
 const mod = await import('../' + def.module);
 const ctx = {def, frame: new Frame(def.frame), world, rng, materials, water, time, make, clip: mat.clip, pool, atmosphere, cam, renderer: r, scene, root,
  get live() {return live}, get player() {return player}};
 const loc = mod.default(ctx);
 loc.def = def; loc.frame = ctx.frame;
 world.locations.push(loc);
}
// The title waits for a name; the world file and modules are already loaded.
const profile = await frontUi.login();
frontUi.loading(); frontUi.progress(.08, 'Reading the vale…'); await nextPaint();
// GLB bodies (?body=glb): loaded while the land builds; a body that fails keeps kit/figure.js.
const bodies = glbBodies() ? preloadBodies() : null;
for (const loc of world.locations) places.register(loc);
// Panel locations build now, before the player exists, so their authored
// random sequences are exactly as they were.
for (const p of places.list) if (p.panel) {frontUi.progress(.14, 'Building ' + p.loc.def.name + '…'); await nextPaint(); places.boot(p)}
frontUi.progress(.3, 'Laying the roads…'); await nextPaint();
player = make('player', 3); player.traverse(o => {if (o.isMesh) o.castShadow = o.receiveShadow = true}); scene.add(player);

// Static spine: road ribbons, puddles and river water. Cheap and always resident.
const spine = new T.Group(); spine.name = 'Roads and rivers'; root.add(spine);
W.roads.forEach((road, i) => {spine.add(track(world, road)); spine.add(puddles(world, road, 313 + i))});
for (const rv of W.rivers) {
 const skip = (x, z) => world.locations.some(l => l.ownsWater?.(x, z));
 spine.add(ribbon(world, rv, water(rv.silt), skip));
}

// ---- Terrain and vegetation streaming ----------------------------------------
const shade = makeShade(world);
const tiles = new Map(), plants = new Map();
const key = (i, j) => i + ',' + j, centre = (i, j) => [X0 + (i + .5) * TILE, Z0 + (j + .5) * TILE];
function solidTile(i, j) {
 const x0 = X0 + i * TILE, z0 = Z0 + j * TILE;
 for (const [a, b] of [[0, 0], [1, 0], [0, 1], [1, 1], [.5, .5]]) if (!world.solid(x0 + a * TILE, z0 + b * TILE)) return false;
 return true;
}
function stream(px, pz) {
 const want = new Map(), R = 300, ci = floor((px - X0) / TILE), cj = floor((pz - Z0) / TILE), span = Math.ceil(R / TILE) + 1;
 for (let i = ci - span; i <= ci + span; i++) for (let j = cj - span; j <= cj + span; j++) {
  const [x, z] = centre(i, j), d = hypot(x - px, z - pz);
  if (d < R && !solidTile(i, j)) want.set(key(i, j), {i, j, d, near: d < 125});
 }
 for (const [k, t] of tiles) {
  const w = want.get(k);
  if (!w || w.near !== t.near) {
   if (t.mesh) {places.forget(t.mesh); res.destroy(t.mesh); const f = floors.indexOf(t.mesh); if (f >= 0) floors.splice(f, 1)}
   res.cancel('tile ' + k); tiles.delete(k); res.event('drop', 'tile ' + k);
  }
 }
 const order = [...want.entries()].filter(([k]) => !tiles.has(k)).sort((a, b) => a[1].d - b[1].d);
 for (const [k, w] of order.slice(0, 6)) {
  const rec = {near: w.near, mesh: null}; tiles.set(k, rec);
  res.add('tile ' + k, buildTile(world, shade, w.i, w.j, w.near), m => {if (tiles.get(k) !== rec) {m && res.destroy(m); return} rec.mesh = m; if (m) {root.add(m); floors.push(m); places.upload(m)}});
 }
 for (const [k, p] of plants) {
  const [x, z] = centre(p.i, p.j);
  if (hypot(x - px, z - pz) > 175) {if (p.group) {places.forget(p.group); res.destroy(p.group)} res.cancel('plants ' + k); plants.delete(k); res.event('drop', 'plants ' + k)}
 }
 for (const [k, w] of want) {
  if (plants.has(k) || w.d > 150) continue;
  const rec = {i: w.i, j: w.j, group: null}; plants.set(k, rec);
  res.add('plants ' + k, verge({i: w.i, j: w.j, x0: X0 + w.i * TILE, z0: Z0 + w.j * TILE, size: TILE, world, time, clip: mat.clip}),
   g => {if (plants.get(k) !== rec) {g && res.destroy(g); return} rec.group = g; if (g) {root.add(g); places.upload(g)}});
 }
 places.update(px, pz);
 stats.tiles = [...tiles.values()].filter(t => t.mesh).length; stats.plants = [...plants.values()].filter(t => t.group).length;
 stats.places = Object.fromEntries(places.list.map(p => [p.loc.def.id, p.state]));
}
const knownPrograms = {n: 0, seen: new WeakSet()};
const stats = {frames: 0, tiles: 0, plants: 0, places: {}, streamMs: 0};

// ---- Camera, input and interface ---------------------------------------------
const focus = new T.Vector3(), ray = new T.Raycaster(), cursor = new T.Vector2();
// pt3: the camera starts facing north with the compass needle straight up, as RuneScape's
// camera does at login (it started 62 degrees off).
let lensK = 1, yaw = NORTH_YAW, pitch = 32, zoom = 7.5, plate = null, keys = {}, drag, still = 0, sim = 0, inspecting = false, wasd = false, sprint = false, making = null, playing = false;
const seat = (x, z) => world.seat(x, z);
const residents = () => places.list.filter(p => p.state === 'resident').map(p => p.loc);

// ---- Presentation pipelines: feedback, sound, cues (see FRAMEWORK.md) --------
const fx = feedback({scene, cam, seat, hud: $('hud'), floors, figure: id => live?.figure(id), skip: () => [player]}), audio = sound();
// Footing for footsteps: a location may answer through footing(x, z);
// otherwise water, decks, own-terrain ground, paving, road or grass.
function footing(x, z) {
 const here = world.at(x, z), own = here?.footing?.(x, z);
 if (own) return own;
 const g = world.ground(x, z), s = world.seat(x, z), w = world.water(x, z);
 if (w > s - .06) return 'water';
 if (s > g + .1) return 'boards';
 if (here) return here.surface ? 'road' : 'stone';
 return world.nearRoad(x, z, 4).d < 2.6 ? 'road' : 'grass';
}
function cue(name, d = {}) {
 const o = d.o?.position, a = d.a, at = o ? {x: o.x, y: o.y, z: o.z} : a ? {x: a.x, y: seat(a.x, a.z), z: a.z} : null, me = player.position;
 // Host hit events (WS2): a splat on whoever was struck, the swing and the blow.
 if (name === 'splat') {
  fx.splat(d.o, d.amount, d.miss, d.me ? 1.25 : d.id?.startsWith?.('peer') ? 1.25 : .75);
  if (d.mine || d.me || hypot((d.o?.position.x ?? 1e9) - me.x, (d.o?.position.z ?? 1e9) - me.z) < 16) {
   if (d.mine) audio.cue('swing');
   audio.cue(d.miss ? 'miss' : d.me ? 'hurt' : 'hit');
  }
  if (d.me && !d.miss) fx.hurt();
  return;
 }
 if (name === 'hit') {if (d.mine) audio.cue('swing'); audio.cue('hit'); if (at) fx.number('−' + d.amount, at.x, at.y + 1.3, at.z, 'enemy')}
 else if (name === 'hurt') {audio.cue('hurt'); fx.hurt(); fx.number('−' + d.amount, me.x, me.y + 2.1, me.z, 'me')}
 else if (name === 'heal') {audio.cue('heal'); if (d.amount > 1) fx.number('+' + d.amount, me.x, me.y + 2.1, me.z, 'heal')}   // polish 6: no stray "+1" from natural recovery
 else audio.cue(name);
}
let steps = 0, envAt = -1, lastDst = null, hostRun = undefined, walkOrder = false;
const env = {water: 99, town: 0, beds: []};
const pv = new T.Vector3(), ghost = silhouette(), foeGhost = silhouette('foe');
const project = (x, y, z) => {pv.set(x, y, z).project(cam); return pv.z < 1 && pv.z > -1 ? [(pv.x + 1) * innerWidth / 2, (1 - pv.y) * innerHeight / 2] : null};
function present(t, dt, weights) {
 const me = live?.me, p = player.position;
 if (playing) hoverStep(t);
 if (heldChat.length && !talk?.open) for (const [m, k] of heldChat.splice(0)) ui.chat(m, k);
 if (pendingCs && !talk?.open && !cine?.active) playPending();
 fx.update(t, dt, {me: me?.ready ? me : p, moving: !!me?.moving, sprint, speed: speed(player), channel: live?.channel, threat: live?.threat});
 // Polish 5 (r1b_103/104, r2_41/42; RuneScape keeps the fought NPC and the player readable):
 // scenery between the camera and the nearby enemy is cut away, and the player's figure
 // shows as a soft silhouette through a post or a trunk (core/sight.js).
 // Polish 7 (pt6 r2_39: a trunk filled Ansel's shot in the nightfall scene): during a cutscene the
 // scenery up to 5 m in front of the shot's subject is cut the same way, as is the lens's own line.
 {const th = playing && !plate ? live?.threat : null; aim(cam, th ? {x: th.x, y: seat(th.x, th.z) + .55, z: th.z} : cineFocus, cineFocus && !th ? 1.6 : 1.3); ghost(playing && !plate && !cine?.active ? player : null); foeGhost(th && !cine?.active ? live.figure(th.a.id) : null)}
 const n = footfalls(player);
 if (n !== steps) {steps = n; audio.step(footing(p.x, p.z), speed(player))}
 // The host's snapped destination (nearest walkable point to the click).
 const dst = live?.me.dst;
 if (dst !== lastDst) {lastDst = dst; if (dst && walkOrder) fx.destination(dst.x, dst.z); else if (!dst && live.ws2) fx.clearDestination()}
 // Run state as the host holds it (it switches run off at 0 energy).
 if (live?.me.run !== undefined && live.me.run !== hostRun) {hostRun = live.me.run; if (ui && !shift && ui.run !== hostRun) ui.setRun(hostRun, true); if (!hostRun && ui?.run) ui.setRun(false, true); sprint = hostRun}
 if (t - envAt > .25) {
  envAt = t;
  const rv = world.river(p.x, p.z);
  env.water = world.water(p.x, p.z) > world.ground(p.x, p.z) - .3 ? 0 : rv.d - rv.half;
  const people = (live?.state.near || []).filter(a => a.kind === 'npc' && hypot(a.x - p.x, a.z - p.z) < 22).length + (live?.state.peers.length || 0) * .5;
  env.town = min(1, people / 5) * (world.at(p.x, p.z) ? 1 : .4);
  env.beds = []; let used = 0;
  weights.forEach((e, i) => {if (e.w > 0) {const cl = places.list[i].loc.climate || 'vale'; env.beds.push({name: typeof cl === 'string' ? cl : cl.sound || 'vale', w: e.w}); used += e.w}});
  if (used < 1) env.beds.push({name: 'vale', w: 1 - used});
 }
 audio.update(dt, env);
 if (ui && playing) {
  ui.lessons.cover(!!talk?.open);
  const s = live?.state, j = s?.j, danger = live?.threat;
  // Health bars over every combatant that is hurt or fighting (host health and max).
  const bars = live.combatants().map(c => ({id: c.id, hp: c.hp, max: c.max, x: c.o.position.x, y: c.o.position.y + c.height, z: c.o.position.z}));
  const dots = [];
  for (const a of s?.near || []) if (a.kind === 'npc') dots.push({x: a.x, z: a.z, c: '#f2dc6a'}); else if (a.kind === 'enemy') dots.push({x: a.x, z: a.z, c: '#e8492f'});
  for (const pr of s?.peers || []) dots.push({x: pr.x, z: pr.z, c: '#ffffff'});
  // This player's recovery packs: minimap, ground ring and the time left (counted down between views).
  const packs = (live?.view?.packs || []).map(k => ({x: k.x, z: k.z, left: k.left - (performance.now() - (k.seen || performance.now())) / 100}));
  fx.pack(packs[0] || null);
  const packStatus = packs.length ? 'Recovery pack · ' + ui.clock(Math.min(...packs.map(k => k.left))) : '';
  ui.frame(t, dt, {x: p.x, z: p.z, yaw, facing: player.rotation.y, dots, quests: questStarts(), packs, bars, project, seat, projectAny: (x, y, z) => {pv.set(x, y, z).project(cam); return [(pv.x + 1) * innerWidth / 2, (1 - pv.y) * innerHeight / 2, pv.z]}, locate: id => {const h = live.pickables().find(q => q.id === id); return h ? [h.x, h.z, h.kind === 'npc' || h.kind === 'keeper' ? 1.85 : h.enemy ? .95 : Math.min(h.height, 1.25)] : null},
  // Polish 5: the live creature nearest the player within 10 m of a lesson arrow's place (lessons.js).
  foe: (x, z) => {let b = null, bd = 1e9; for (const q of live.pickables()) if (q.enemy && !q.a.dead && !q.a.calm && Math.hypot(q.x - x, q.z - z) < 10) {const d = Math.hypot(q.x - p.x, q.z - p.z); if (d < bd) {bd = d; b = q}} return b ? [b.x, b.z, .95] : null}, energy: live?.me.energy ?? live?.view?.me?.energy, hp: live?.me.hp != null ? [live.me.hp, live.me.hpMax] : null,
   status: me?.wait && j ? j.activity : danger?.close ? 'In combat' : packStatus});
 }
}
// Quest starts on the minimap: each location's unstarted quests whose
// requirements are met, at the location's anchor.
function questStarts() {
 const v = live?.view, cat = live?.cat; if (!v?.quests || !cat?.quests) return [];
 const out = [];
 for (const def of W.defs) for (const id of def.quests || []) {
  const s = v.quests.find(x => x.id === id), c = cat.quests.find(x => x.id === id);
  if (s?.status !== 'not_started' || !c) continue;
  if ((c.reqs?.quests || []).some(rq => v.quests.find(x => x.id === rq.id)?.status !== 'complete')) continue;
  if ((c.reqs?.skills || []).some(rq => (v.skills?.find(x => x.id === rq.id)?.level ?? 0) < rq.level)) continue;
  if (def.anchor) out.push({x: def.anchor[0], z: def.anchor[1]});
 }
 return out;
}
function follow() {plate = making ? plate : null; inspecting = false; $('info').hidden = true}
// Polish 6: a quiet moment the host holds (the river reading its mark) is watched to its end.
const held = () => !!live?.view?.lessons?.hold && (live.me.wait > 0);
function go(x, z) {if (held()) return; if (live?.send('move', '', x, z)) {walkOrder = true; fx.destination(x, z); lastDst = live.me.dst; talk?.hide()}}
const spots = world.locations.flatMap(loc => (loc.spots || []).map(s => ({loc, label: s[0], x: s[1], z: s[2], text: s[3], plate: s[4]})));
function nearestSpot() {
 const p = player.position, here = world.at(p.x, p.z);
 let best = null, bd = 1e9;
 for (const s of spots) {const d = hypot(s.x - p.x, s.z - p.z) * (s.loc === here ? 1 : 1.5); if (d < bd) {bd = d; best = s}}
 return best;
}
// Debug: frame the nearest clue (I).
function info() {
 const s = nearestSpot();
 if (inspecting) {plate = null; inspecting = false}
 if ($('info').hidden && s?.plate && hypot(s.x - player.position.x, s.z - player.position.z) < 14) {plate = s.plate; inspecting = true; still = 0}
 $('info').innerHTML = '<small>' + (s?.label || '') + '</small>' + (s?.text || '');
 $('info').hidden = !$('info').hidden;
}
function overview() {
 inspecting = false;
 const p = player.position, here = world.at(p.x, p.z);
 plate = here?.overview || [p.x, p.y + 1, p.z, 30, -.74, 44, 50];
 still = 0;
}
const c = r.domElement; c.oncontextmenu = e => e.preventDefault();
// Art pass B1 (12/24 playthrough): the browser's own menu never opens over the game.
// Windows fires contextmenu on mouse-up, after the game's own "Choose option" menu
// has opened under the cursor, so the event lands on that menu, not the canvas.
// Text fields keep the browser menu (paste). RuneScape reference: the game's menu is
// the only right-click menu (oldschool.runescape.wiki/w/Choose_Option).
addEventListener('contextmenu', e => {const t = e.target; if (!(t instanceof Element && t.closest('input, textarea, [contenteditable=""], [contenteditable="true"]'))) e.preventDefault()}, true);
// Approved model (UNITY/README.md, Phase 1.3 §1): left-click walks or takes the
// first option, right-click lists every option, right-drag orbits, the wheel
// zooms; the camera is never moved for the player.
c.onpointerdown = e => {audio.start(); if (cine?.active) return; drag = [e.clientX, e.clientY, yaw, pitch, false, e.button]; c.setPointerCapture(e.pointerId)};
const pointer = {x: -1, y: -1, at: 0};
c.onpointerleave = () => {pointer.x = -1; ui?.tip(null)};
c.onpointermove = e => {pointer.x = e.clientX; pointer.y = e.clientY; if (ui && hoverHtml) ui.tipMove(e); if (!drag || drag[5] !== 2 || making) return; const [x, y, a, b] = drag; if (hypot(x - e.clientX, y - e.clientY) < 4) return; drag[4] = true; plate = null; learn('camera'); yaw = a - (e.clientX - x) * .0042; pitch = max(12, min(68, b + (e.clientY - y) * .19))};   // pt3: gentler turning (was .007 rad and .32 deg per pixel)
function ground(px, py) {
 const rc = c.getBoundingClientRect(); cursor.set(2 * (px - rc.left) / rc.width - 1, 1 - 2 * (py - rc.top) / rc.height); ray.setFromCamera(cursor, cam);
 return ray.intersectObjects(floors, false)[0]?.point;
}
c.onpointerup = e => {
 if (!drag) return; const moved = drag[4], button = drag[5]; drag = null; if (moved || !playing) return;
 if (button === 2) {contextMenu(e.clientX, e.clientY); return}
 if (button !== 0) return;
 ui?.dismissLevel?.();
 // The first option of the nearest thing under the cursor; examine-only things walk.
 // Polish 7 (blind playtest 6: hover said "Talk-to Maelin Rowe" and Hollis answered; the deposit
 // chest opened Hollis): the click takes exactly what the hover text named (when it is still under
 // the cursor), as RuneScape's left click is the hover text's option; overlapping pick cylinders
 // can swap order between two hover steps, so the order is never re-decided at the click.
 const list = pickAll(e.clientX, e.clientY).filter(h => h.opts[0] && !/^examine/.test(h.opts[0].op));
 const h = hovered && list.find(x => x.id === hovered.id && x.name === hovered.name) || list[0];
 if (h) {perform(h.opts[0], h); return}
 const point = ground(e.clientX, e.clientY);
 if (point) {go(point.x, point.z); plate = null}
};
// Pick against the things in view (WS5 playtest fix): the cursor ray against a
// vertical cylinder round each thing, at its presented position (people and
// creatures move with their figures), generous radii by kind so small objects
// are easy to hit; the first thing along the ray comes first. A thing whose
// middle is within 16 px of the cursor also counts, so nothing small is missed.
// RuneScape reference (pre-EoC): the menu lists everything under the cursor,
// nearest first, with Walk here and Examine.
const pickRay = new T.Raycaster(), pickAt = new T.Vector2();
function pickAll(px, py) {
 const out = [];
 const rc = c.getBoundingClientRect();
 pickAt.set(2 * (px - rc.left) / rc.width - 1, 1 - 2 * (py - rc.top) / rc.height); pickRay.setFromCamera(pickAt, cam);
 const o = pickRay.ray.origin, d = pickRay.ray.direction;
 for (const h of [...(live?.pickables() || []), ...townsfolk()]) {
  const y0 = seat(h.x, h.z), H = h.height, R = h.r || .7;
  // Ray against the infinite cylinder in the ground plane.
  const ox = o.x - h.x, oz = o.z - h.z, A = d.x * d.x + d.z * d.z, B = 2 * (ox * d.x + oz * d.z), C = ox * ox + oz * oz - R * R;
  let t = null;
  if (A > 1e-9) {
   const disc = B * B - 4 * A * C;
   if (disc >= 0) {
    const q = Math.sqrt(disc), t1 = (-B - q) / (2 * A), t2 = (-B + q) / (2 * A);
    // Clip the inside span to the cylinder's height.
    let a = max(t1, 0), b = t2;
    if (abs(d.y) > 1e-9) {const ya = (y0 - o.y) / d.y, yb = (y0 + H - o.y) / d.y; a = max(a, min(ya, yb)); b = min(b, max(ya, yb))}
    else if (o.y < y0 || o.y > y0 + H) b = -1;
    if (b >= a && b > 0) t = a;
   }
  }
  // WS5d: screen distance to the thing's upright body (foot to head), so a person or
  // creature half hidden by foliage, or one walking, is still caught; people and
  // creatures get a wider margin, as RuneScape's menu lists everything under the cursor.
  let near = 1e9;
  pv.set(h.x, y0, h.z).project(cam); const ax = (pv.x + 1) * innerWidth / 2, ay = (1 - pv.y) * innerHeight / 2, az = pv.z;
  pv.set(h.x, y0 + H, h.z).project(cam); const bx = (pv.x + 1) * innerWidth / 2, by = (1 - pv.y) * innerHeight / 2;
  if (az < 1 && az > -1 && pv.z < 1 && pv.z > -1) {
   const sx = bx - ax, sy = by - ay, L2 = sx * sx + sy * sy, u = L2 > 1e-6 ? max(0, min(1, ((px - ax) * sx + (py - ay) * sy) / L2)) : 0;
   near = hypot(ax + sx * u - px, ay + sy * u - py);
  }
  const living = h.kind === 'npc' || h.kind === 'enemy' || h.kind === 'flock' || h.kind === 'keeper' || h.peer, margin = living ? 30 : 16;
  if (t === null && near > margin) continue;
  // pt3: where figures overlap (clicking Wynn talked to Maelin in front of her), the one
  // whose drawn body is under the cursor wins: a person's body is about 0.3 m either side
  // of their axis, so a cursor inside that on screen is a body hit; body hits come first,
  // nearest the camera first, then the rest of the generous pick cylinders.
  const dist = hypot(h.x - o.x, y0 + H * .5 - o.y, h.z - o.z), ppm = innerHeight / (2 * Math.tan(cam.fov * PI / 360) * max(.5, dist));
  const body = living && near <= max(6, (h.kind === 'enemy' || h.kind === 'flock' ? .45 : .3) * ppm);
  out.push({...h, d: (t ?? dist + 1e3 + near) + (living && !body ? 500 : 0)});
 }
 if (!out.length) return out;
 // WS5d: a marked ring on the ground (a set-down or work spot) with something to do
 // comes first when the cursor is on the ground inside it: the fire or the props
 // inside the ring never take the click that the ring's task needs.
 const g = ground(px, py);
 if (g) for (const h of out) if ((h.kind === 'camp' || h.kind === 'mark') && h.opts[0] && !/^examine/.test(h.opts[0].op) && hypot(g.x - h.x, g.z - h.z) <= (h.r || .7)) h.d = -1;
 out.sort((a, b) => a.d - b.d);
 return out;
}
// Names are coloured by kind, enemies' levels by the difference from the player's.
const esc = s => String(s ?? '').replace(/[&<>"]/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[ch]);
function label(h) {
 if (h.enemy) {
  const cb = live?.view?.me?.cb, lv = h.lvl, k = lv == null || cb == null ? 1 : lv < cb ? 0 : lv > cb ? 2 : 1;
  return '<span class="c-npc">' + esc(h.name) + '</span>' + (lv != null ? ' <span class="c-lv' + k + '">(level ' + lv + ')</span>' : '');
 }
 return '<span class="' + (h.kind === 'npc' ? 'c-npc' : h.peer ? 'c-peer' : 'c-obj') + '">' + esc(h.name) + '</span>';
}
// Polish 6 (pt5: "Pick up the weathered post Weathered post in the reeds"): an option that already
// names its target ("Pick up the weathered post") is not followed by the name again; RuneScape's
// hover text is the verb and the name once ("Pick-up Weathered post").
function optText(o, h) {
 const words = String(h.name || '').toLowerCase().replace(/^(the|a|an) /, '').split(/\s+/).slice(0, 2).join(' ');
 return words && String(o.o).toLowerCase().includes(words) ? esc(o.o).replace(new RegExp('(' + words.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'i'), '<span class="c-obj">$1</span>') : esc(o.o) + ' ' + label(h);
}
let hoverHtml = '', hovered = null;
function hoverStep(t) {
 if (t - pointer.at < .08) return; pointer.at = t;
 const h = pointer.x >= 0 && !drag && !ui.menuOpen ? pickAll(pointer.x, pointer.y).find(h => h.opts[0] && !/^examine/.test(h.opts[0].op)) || null : null;
 if (h?.id !== hovered?.id || h) fx.hover(h);
 hovered = h;
 c.style.cursor = h ? 'pointer' : '';
 const n = h ? h.opts.length - 1 : 0;
 const html = h ? optText(h.opts[0], h) + (n > 1 ? ' <span class="more">/ ' + (n - 1) + ' more option' + (n > 2 ? 's' : '') + '</span>' : '') : '';
 if (html !== hoverHtml) {hoverHtml = html; ui.tip(html ? {clientX: pointer.x, clientY: pointer.y} : null, html)}
}
function contextMenu(px, py) {
 const hits = pickAll(px, py), point = ground(px, py), list = [];
 for (const h of hits) for (const o of h.opts) if (!/^examine/.test(o.op)) list.push({html: optText(o, h), fn: () => perform(o, h)});
 if (point) list.push({html: 'Walk here', fn: () => go(point.x, point.z)});
 for (const h of hits) for (const o of h.opts) if (/^examine/.test(o.op)) list.push({html: 'Examine ' + label(h), fn: () => perform(o, h)});
 ui.menu(px, py, list);
}
// ---- Doing things: options, talk and dialogue --------------------------------
let pendingSpeaker = null, lastText = null, lastNotice = null, lastSay = null, examined = 0, talkShown = null, sayQueue = null, chosen = null, heldSay = null;
// pt3: the option the player picked is said first, as their own line (pre-EoC RuneScape
// repeats your chosen option with your head before the reply), then the person answers.
function withChoice(lines) {
 const c = chosen; chosen = null;
 if (!c || c.act || performance.now() - c.at > 15000 || lines[0]?.text === c.label) return lines;
 // Already on screen (the option shows as the player's line the moment it is picked): the
 // reply's first line follows it on the next click.
 if (talk.open && talk.state?.object === player && talk.state?.text === c.label) {const rest = lines; talk.show({...talk.state, echo: false, next: () => showSay(rest)}); return null}
 return [{who: 'me', name: live.view?.me?.name || profile.name, text: c.label}, ...lines];
}
// pt3: unnamed townsfolk a location draws (Brookhollow's streets) as pickable figures.
const folkWord = {wader: 'Wading the shallows.', dock: 'Watching the boats at the quay.', back: 'Going about the back lanes.', carry: 'Carrying a load through the town.', street: 'Going about the day.', queue: 'Waiting in line.', sit: 'Resting by the fire.', ground: 'Sitting on the ground.', stand: 'Warming their hands.', kneel: 'Kneeling at their work.', child: 'Playing nearby.', door: 'Standing in a doorway.', slip: 'Waiting by the slipway.', bay: 'Sitting out of the weather.', bayground: 'Sitting out of the weather.'};
function townsfolk() {
 const out = [];
 for (const l of residents()) for (const m of l.marks?.() || []) out.push({...m, id: 'mark', kind: 'thing', opts: [{o: 'Examine', op: 'mark-examine', key: 'mark'}]});
 for (const l of residents()) for (const f of l.folk?.() || []) {
  const w = f.o ? f.o.getWorldPosition(pickTmpV) : {x: f.x, z: f.z};
  out.push({id: 'folk', x: w.x, z: w.z, kind: 'npc', name: 'Townsperson', height: 1.8, r: .45, folk: f,
   opts: [{o: 'Talk-to', op: 'folk-talk', key: 'folk'}, {o: 'Examine', op: 'folk-examine', key: 'folk'}]});
 }
 return out;
}
const pickTmpV = new T.Vector3();
function perform(o, h) {
 audio.cue('click');
 if (held() && !/examine/.test(o.op)) return;
 if (!/^examine/.test(o.op)) {walkOrder = false; fx.clearDestination()}
 if (o.op === 'mark-examine') {ui.chat(h.ex, 'ex'); return}
 if (o.op === 'folk-examine') {ui.chat('A local of the town. ' + (h.folk.load ? 'Carrying a load through the town.' : folkWord[h.folk.role] || folkWord.street), 'ex'); return}
 if (o.op === 'folk-talk') {talk.show({name: 'Townsperson', object: h.folk.o || null, text: ['Busy. Sorry.', 'Can\'t stop.', 'Mind your step by the river.'][Math.abs(Math.round(h.x * 7 + h.z * 3)) % 3]}); return}
 if (o.op === 'examine-local') {ui.chat(live.cat?.targets?.[h.id]?.ex || (h.peer ? h.name + ', a fellow traveller.' : 'It is ' + h.name + '.'), 'ex'); return}
 if (o.op === 'examine') {examined = performance.now(); live.send('examine', o.key); return}
 if (o.op === 'talk-local') {
  const topics = (live.journal?.menu || []).filter(m => m.target === h.id);
  if (!topics.length) {ui.chat(h.name + ' has nothing to say to you right now.', 'game'); return}
  if (topics.length === 1) {pendingSpeaker = {h, at: performance.now()}; live.send(topics[0].op, topics[0].key); return}
  talk.show({name: h.name, object: live.figure(h.id), choices: topics.map(tp => ({label: tp.label, fn: () => {pendingSpeaker = {h, at: performance.now()}; if (spoken(tp.label)) talk.show({name: profile.name, object: player, text: tp.label}); else talk.hide(); live.send(tp.op, tp.key)}}))});
  return;
 }
 if (o.op === 'talk') {talkShown = null; live.send('talk', o.key); return}
 if (o.op === 'move') {live.send('move', '', o.x, o.z); fx.destination?.(o.x, o.z); return}   // WS5: walk onto an enter spot
 if (o.op === 'act' && h.kind === 'npc' && !live.cat) pendingSpeaker = {h, at: performance.now()};
 live.send(o.op, o.key);
}
// A dialogue (view.say): its lines in turn, then the topics if the person has more.
function showSay(lines, i = 0) {
 const ln = lines[i]; if (!ln) {return afterSay()}
 const who = ln.who === 'player' || ln.who === 'me' ? 'me' : ln.who;
 const obj = who ? live.figure(who) || headFigure(ln.head) : null;
 talk.show({name: ln.name || '', object: obj, text: ln.text, next: () => (i + 1 < lines.length ? showSay(lines, i + 1) : afterSay())});
}
function headFigure(head) {
 if (!head) return null;
 for (const a of live.state.near) if ((a.id === head || a.id.startsWith(head + '_') || a.name.toLowerCase().startsWith(head)) && live.figure(a.id)) return live.figure(a.id);
 return null;
}
function afterSay() {if (pendingCs) {talk.hide(); playPending(); return} const t = live.view?.talk; if (t) showTopics(t); else talk.hide()}
// Polish 6 (pt5 r2_39): a story scene the host starts as a reply arrives (the night after the choice)
// waits until the reply has been read, as RuneScape plays a cutscene after the dialogue that
// triggers it. Crossings (scene hooks) are timed by the host and play at once.
// Polish 7 (blind playtest 6: creatures spawned under the lesson panel, rings hid behind the side
// panel): panel-aware framing. The things that matter now (the player, the creature in reach, the
// set-down and lift rings, the hint arrow's target nearby) are kept out from under the interface by
// sliding the picture a little (the projection's view offset, so picking and every screen position
// follow it). RuneScape's fixed-size viewport left the play area clear of its panels; with panels
// over the picture, the picture moves instead. The shift is worked out from where the targets would
// be with no shift, so it settles instead of chasing itself; at most 150 px, eased.
const frameShift = {x: 0, y: 0}, framePts = [];
function frameAround(dt, off) {
 let wx = 0, wy = 0;
 if (!off && playing && ui) {
  const rects = [];
  for (const sel of ['#lesson', '#chat', '#side', '#mapbox', '#talk']) {const el = $('ui').querySelector(sel); if (!el || el.hidden || el.closest('[hidden]')) continue; const r = el.getBoundingClientRect(); if (r.width > 20 && r.height > 20) rects.push(r)}
  framePts.length = 0;
  const add = (x, z, h = 1) => framePts.push([x, seat(x, z) + h, z]);
  const me = live?.state?.me; if (me) add(me.x, me.z, 1);
  const th = live?.threat; if (th) add(th.x, th.z, .6);
  const cv = live?.view?.carry; if (cv?.drop) add(cv.drop.x, cv.drop.z, .1); for (const l of cv?.lifts || []) add(l.x, l.z, .3);
  const hn = ui.lessons?.hint; if (hn && me && hypot(hn.x - me.x, hn.z - me.z) < 14) add(hn.x, hn.z, 1);
  let nx = 0, ny = 0, px = 0, py = 0;
  for (const [x, y, z] of framePts) {
   pv.set(x, y, z).project(cam); if (pv.z > 1) continue;
   const sx = (pv.x + 1) * innerWidth / 2 - frameShift.x, sy = (1 - pv.y) * innerHeight / 2 - frameShift.y;
   for (const r of rects) {
    if (sx < r.left - 24 || sx > r.right + 24 || sy < r.top - 24 || sy > r.bottom + 24) continue;
    const L = r.left - 24 - sx, R = r.right + 24 - sx, U = r.top - 24 - sy, D = r.bottom + 24 - sy;
    const mx = abs(L) < abs(R) ? L : R, my = abs(U) < abs(D) ? U : D;
    if (abs(mx) < abs(my)) {if (mx < 0) nx = min(nx, mx); else px = max(px, mx)} else {if (my < 0) ny = min(ny, my); else py = max(py, my)}
   }
  }
  wx = max(-150, min(150, nx + px)); wy = max(-150, min(150, ny + py));
 }
 const k = min(1, dt * 2.5); frameShift.x += (wx - frameShift.x) * k; frameShift.y += (wy - frameShift.y) * k;
 if (abs(frameShift.x) < .5 && abs(frameShift.y) < .5 && !wx && !wy) {frameShift.x = frameShift.y = 0; if (cam.view?.enabled) cam.clearViewOffset(); return}
 cam.setViewOffset(innerWidth, innerHeight, -frameShift.x, -frameShift.y, innerWidth, innerHeight);
}
let pendingCs = null, cineFocus = null, cineAt = null;
const cineFocusV = new T.Vector3();
function playPending() {const d = pendingCs; pendingCs = null; if (d) cine.play(d, sim)}
// Polish 7 (blind playtest 6): a topic list of one was drawn as a continue line under the person's
// name and head, so the player's own words were shown as theirs first, then again as the player's,
// and a click meant only to read on said the next option (Hollis's proofs: choosing the walk then
// also "said" the old post and "Show the two proofs"). Pre-EoC RuneScape: the player's chosen
// option is said once, with the player's head; an option list always waits for a choice, and
// carries a way to leave. Here: every list is a real choice and ends with a leave option; the
// chosen words are shown once, as the player's; an option that is a deed, not words (no closing
// punctuation in content, such as "Show the two proofs" or "Offer cooked food to the crowd"), is
// never spoken by anyone: its reply simply follows.
const spoken = label => /[.?!"\u2019\u201d)]\s*$/.test(String(label || '').trim());
const LEAVE = 'Nothing more for now.';   // P7 provisional (client text)
function pickTopic(tp) {
 const say = spoken(tp.label);
 chosen = {label: tp.label, at: performance.now(), act: !say};
 if (say) {talk.show({name: live.view?.me?.name || profile.name, object: player, text: tp.label, echo: true, next: () => afterSay()}); talkShown = null}
 else talk.hide();   // talkShown stays: the list does not come back before the reply
 live.send('act', tp.key);
}
function showTopics(t) {
 talkShown = t.id;
 const obj = live.figure(t.id);
 const choices = t.topics.map(tp => ({label: tp.label, fn: () => pickTopic(tp)}));
 choices.push({label: LEAVE, leave: true, fn: () => {talk.hide(); talkShown = t.id}});
 talk.show({name: t.name, object: obj, choices});
}
function onView(j, near, v, closed) {
 if (closed) {ui?.chat('You have been disconnected. If the game is open in another tab, close it, then reload this page to carry on where you left off.', 'warn'); return}
 if (!ui) return;
 ui.data({cat: live.cat, view: v, j}); fx.carry(v?.carry);
 // Dialogue lines (host `say`), then topics (`talk`).
 const say = v?.say;
 const fresh = say && lastSay !== null && say.n !== lastSay;
 if (say) {if (lastSay === null) lastSay = say.n; else if (fresh) {lastSay = say.n; const lines = withChoice(say.lines || [{who: say.who, name: say.name, head: say.head, text: j.text}]); if (!lines) {} else if (cine?.active) heldSay = lines; else showSay(lines)}}
 else if (lastSay === null) lastSay = -1;
 // Polish 6 (pt5 r2: "Put it in the keepers' record" and "Everyone who crosses here" got no reply): the
 // topic list replaced the player's own line after the reply had been attached to it. Only a bare
 // echo (no reply attached, none expected for 1.5 s) gives way; a queued line never does.
 const bareEcho = talk.state?.echo === true && (!chosen || performance.now() - chosen.at > 1500);
 if (v?.talk && !fresh && !cine?.active && !pendingCs && talkShown !== v.talk.id && (!talk.open || !talk.state?.text || bareEcho)) showTopics(v.talk);
 if (!v?.talk && talkShown && talk.open && talk.state?.choices) {talk.hide(); talkShown = null}
 if (!v?.talk) talkShown = null;
 // Feedback text: the speaker's line in the dialogue box (journal-only host), or the chatbox.
 if (j.text !== lastText) {
  if (lastText !== null && j.text) {
   const sayText = say?.lines?.map(l => l.text).join(' ') || '';
   if (fresh || (say && (sayText.includes(j.text) || j.text.includes(say.lines?.[0]?.text || '\u0000')))) {}
   else if (pendingSpeaker && performance.now() - pendingSpeaker.at < 20000) {talk.show({name: pendingSpeaker.h.name, object: live.figure(pendingSpeaker.h.id), text: j.text}); pendingSpeaker = null}
   else ui.chat(j.text, 'game');
  }
  lastText = j.text;
 }
 // A blocked click walks to the nearest open ground (host); never a blocked message.
 if (j.notice !== lastNotice) {if (j.notice && lastNotice !== null && !/^blocked/i.test(j.notice)) ui.chat(j.notice, performance.now() - examined < 3000 ? 'ex' : 'game'); lastNotice = j.notice}
 // Levels and quest states, announced once (the host's `lv` and `qc` events
 // usually arrive first; core/ui/hud.js announces each level and quest once).
 for (const s of v?.skills || []) {
  const was = levels.get(s.id); levels.set(s.id, s.level);
  if (was == null) ui.seenLevels([s]); else if (s.level > was) ui.levelUp(s.id, s.level);
 }
 for (const qs of v?.quests || []) {
  const was = questState.get(qs.id); questState.set(qs.id, qs.status + '|' + qs.stage);
  if (!was) continue;
  const name = live.cat?.quests?.find(k => k.id === qs.id)?.name || qs.id, [ws] = was.split('|');
  if (qs.status === 'complete' && ws !== 'complete') {
   // A host without `qc`: the scroll from content.
   const c = live.cat?.quests?.find(k => k.id === qs.id);
   setTimeout(() => ui.questComplete({id: qs.id, name, qp: c?.qp || 0, xp: Object.entries((c?.xp || []).reduce((m, x) => (m[x.skill] = (m[x.skill] || 0) + x.amount, m), {})), rewards: c?.rewards || []}), 1600);
  }
  // Polish 5 (blind playtest 4): the journal line came before the NPC line that caused it;
  // while someone is speaking it waits until the dialogue closes.
  else if (qs.status === 'in_progress' && ws === 'not_started') afterTalk('Quest started: ' + name + '.', 'quest');
  else if (was !== qs.status + '|' + qs.stage && qs.status === 'in_progress') afterTalk('Your journal is updated: ' + name + '.', 'quest');
 }
}
const heldChat = [], afterTalk = (m, k) => {if (talk?.open) heldChat.push([m, k]); else ui.chat(m, k)};
const levels = new Map(), questState = new Map();
// pt3: zoom out to 20 m (was 12), about as far as RuneScape's own camera pulls back.
const ZOOM = [3.3, 20];
c.onwheel = e => {if (making || cine?.active) return; plate = null; learn('zoom'); zoom = max(ZOOM[0], min(ZOOM[1], zoom + e.deltaY * .006 * (1 + zoom / 10)))};
// Lessons (WS4): things the player did that only the client sees, sent once each.
const learned = new Set();
function learn(ev) {if (!learned.has(ev) && playing && live?.view?.lessons?.teaching) {learned.add(ev); live.send('learn', ev)}}
// Landmark travel, the overview and clue framing are inspection tools: debug only.
$('dbg').hidden = !debug;
$('map').onclick = () => {$('list').hidden = !$('list').hidden};
$('tour').onclick = () => {if (plate) follow(); else overview()};
{
 let group = null;
 for (const s of spots) {
  if (s.loc !== group) {group = s.loc; const h = document.createElement('small'); h.textContent = s.loc.def.name; $('list').append(h)}
  const b = document.createElement('button'); b.textContent = s.label; b.onclick = () => {$('list').hidden = true; go(s.x, s.z)}; $('list').append(b);
 }
}
let shift = false;
// Shift is a hold-to-run over the run toggle; no run at zero energy.
function setSprint() {const on = shift && (live?.me.energy ?? 100) > 0 || !!ui?.run; if (on !== sprint) {sprint = on; live?.send('sprint', '', on ? 1 : 0)}}
// E: the first option on the nearest thing within 6 m.
function interactNearest() {
 const p = player.position;
 const h = (live?.pickables() || []).filter(h => h.opts[0] && !/^examine/.test(h.opts[0].op) && hypot(h.x - p.x, h.z - p.z) < 6).sort((a, b) => hypot(a.x - p.x, a.z - p.z) - hypot(b.x - p.x, b.z - p.z))[0];
 if (h) perform(h.opts[0], h);
}
onkeydown = e => {
 const k = e.key.toLowerCase(); keys[k] = true; shift = e.shiftKey; setSprint();
 audio.start();
 if (e.target?.tagName === 'INPUT') return;
 if (e.repeat || !playing) return;
 // Polish 7 (pt6 r2_40: the nightfall scene was gone after 3 s): Space and Enter, pressed to read on
 // through the reply that starts a scene, skipped the scene itself. RuneScape's cutscenes are not
 // ended by the continue key; only Escape or the Skip button ends one here, and not in its first second.
 if (cine?.active) {if (k === ' ' || k === 'enter') e.preventDefault(); if (k === 'escape' && sim - (cineAt ?? 0) > 1) {e.preventDefault(); cine.skip()} return}
 if (k.startsWith('arrow')) e.preventDefault();
 if (k === 'h') $('hud').hidden = !$('hud').hidden;
 if (k === 'e' && !talk.open) interactNearest();
 if (k === 'm') {audio.toggle(); ui?.refresh()}
 if (k === 'escape') {
  // An open menu closes first, on its own (the bank or a window behind it stays).
  if (ui.menuOpen) {ui.closeMenu(); return}
  const closed = talk.open || ui.windowOpen || ui.menuOpen;
  talk.hide(); ui.closeWindows(); if (!held()) live?.send('cancel'); inspecting = false; $('list').hidden = true; plate = null;
  if (!closed) ui.toggleSettings();
 }
 if (debug && k === 'f3') {e.preventDefault(); wasd = !wasd}
 if (debug && k === 'i') info();
 if (debug && k === 'o') $('tour').click();
};
onkeyup = e => {keys[e.key.toLowerCase()] = false; shift = e.shiftKey; setSprint()}; onblur = () => {keys = {}; drag = null; shift = false; setSprint()};
onresize = () => {cam.aspect = innerWidth / innerHeight; r.setSize(innerWidth, innerHeight); cam.updateProjectionMatrix()};

let lastPlace = '', lastStream = -1;
function placeName(x, z) {
 const here = world.at(x, z);
 if (here) return here.def.name;
 let best = null, bd = 40;
 // Polish 5 (blind playtest 4): stepping off on the far bank announced "Maelin's ferry" as the
 // place; a ferry is a way across, not a place, so the far bank takes the road it starts.
 for (const rt of W.routes) {if (rt.kind && rt.kind !== 'road') continue; const n = rt.line.near(x, z, 40); if (n.d < bd) {bd = n.d; best = rt}}
 return best?.name || 'Lowmark Vale';
}
function frame(t, dt) {
 time.value = t; stats.frames++;
 const p = lab.ghost || player.position, U = wasd ? (+!!keys.d) - (+!!keys.a) : 0, V = wasd ? (+!!keys.s) - (+!!keys.w) : 0;
 if (U || V) {if (inspecting) {$('info').hidden = true; inspecting = false} plate = null}
 const dx = U * cos(yaw) + V * sin(yaw), dz = V * cos(yaw) - U * sin(yaw);
 live?.animate(t, dt, dx, dz);
 if (making) {
  // Character creation: a close, slowly turning view of the player's own figure.
  making.spin += dt * .22; player.rotation.y = making.spin;
  const pp = player.position, rx = cos(making.yaw), rz = -sin(making.yaw);
  plate = [pp.x - rx * .78, pp.y + .92, pp.z - rz * .78, 5.4, making.yaw, 9, 34];
 }
 // Polish 6 (pt5): the arrow keys turn and tilt the camera, as RuneScape's do (left and right
 // orbit, up and down pitch), alongside the right-drag.
 if (playing && !making && !cine?.active && !wasd && document.activeElement?.tagName !== 'INPUT') {
  const ty = (keys.arrowleft ? 1 : 0) - (keys.arrowright ? 1 : 0), tp = (keys.arrowup ? 1 : 0) - (keys.arrowdown ? 1 : 0);
  if (ty || tp) {plate = null; yaw += ty * dt * 1.9; pitch = max(12, min(68, pitch + tp * dt * 60)); learn('camera')}
 }
 talk?.update(t);
 // A cutscene (WS4) holds the camera and may carry the player (the ferry deck).
 const shotNow = cine?.update(t), cinePlate = shotNow?.plate || null;
 if (shotNow?.rider) {player.position.set(shotNow.rider.x, shotNow.rider.y, shotNow.rider.z); player.rotation.y = shotNow.rider.yaw ?? player.rotation.y}
 lantern(t);
 const [a, b, e, d, y, h, l] = cinePlate || plate || [p.x, p.y + 1.17, p.z, zoom, yaw, pitch, 58];
 focus.set(a, b, e);
 const s0 = performance.now();
 if (t - lastStream > .25) {lastStream = t; stream(lab.focus?.x ?? focus.x, lab.focus?.z ?? focus.z)}
 const s1 = performance.now();
 res.pump(lab.streamBudget ?? 5);
 const s2 = performance.now();
 places.step();
 const s3 = performance.now();
 stats.streamMs = s3 - s0;
 const here = residents();
 for (const loc of here) loc.update?.(t, dt, focus, cam);
 const v = h * PI / 180; cam.position.set(d * sin(y) * cos(v), d * sin(v), d * cos(y) * cos(v)).add(focus);
 // Collision-correcting camera (Phase 1.3 §1): never below the ground under it.
 if (!plate || making || cinePlate) {const g = seat(cam.position.x, cam.position.z) + .45; if (cam.position.y < g) cam.position.y = g}
 if (!plate && !cinePlate) {
  for (const loc of here) loc.lens?.(focus, cam);
  // WS5: the pull-in eases (fast in, slow back out), so the camera never snaps into
  // a close-up as the player passes a wall, and the wheel always zooms back out.
  const want = cam.position.distanceTo(focus) / d;
  lensK += (want - lensK) * min(1, dt * (want < lensK ? 9 : 2.2));
  cam.position.sub(focus).setLength(d * lensK).add(focus);
  const g2 = seat(cam.position.x, cam.position.z) + .45; if (cam.position.y < g2) cam.position.y = g2;
 }
 else for (const loc of here) loc.lens?.(focus, cam, true);
 mat.clip.value = cinePlate ? cam.position.distanceTo(focus) : plate ? 0 : cam.position.distanceTo(focus);
 cineFocus = cinePlate ? cineFocusV.copy(focus) : null; if (cinePlate && cineAt == null) cineAt = t; if (!cinePlate) cineAt = null;
 cam.fov = l; frameAround(dt, !!(plate || cinePlate || making)); cam.updateProjectionMatrix(); cam.lookAt(focus); cam.updateMatrixWorld();
 // Light: each location's climate by distance from its area (transition over
 // its `reach`, default 90 m of road), and a shadow frustum that follows the
 // walker unless the location anchors it (the Landing keeps its authored sun).
 const weights = places.list.map(P => {
  const loc = P.loc, cl = loc.climate || 'vale', climate = typeof cl === 'string' ? CLIMATES[cl] : cl;
  return {climate, w: 1 - smooth(0, loc.reach ?? 90, places.distance(P, focus.x, focus.z)), home: loc.haze?.(focus.x, focus.z) ?? 0};
 });
 atmosphere.update(dt, weights);
 const anchor = world.at(focus.x, focus.z)?.shadowAnchor;
 if (anchor) atmosphere.place(anchor[0], anchor[1]); else atmosphere.place(Math.round(focus.x / 6) * 6, Math.round(focus.z / 6) * 6);
 pool.update(focus, atmosphere.night);
 present(t, dt, weights);
 const name = placeName(p.x, p.z);
 if (name !== lastPlace) {lastPlace = name; if (playing) ui.area(name)}
 r.shadowMap.needsUpdate = still % 3 === 0 || places.shadowDirty; places.shadowDirty = false;
 r.info.reset();
 for (const loc of here) loc.beforeRender?.(r, cam, t, still);
 const s4 = performance.now();
 if (q.has('simple')) r.render(scene, cam); else draw(scene, cam);
 talk?.render();
 still++;
 // Shader programs created during play (each one is a compile on some frame).
 const progs = r.info.programs;
 if (progs && progs.length !== knownPrograms.n) {knownPrograms.n = progs.length; for (const pr of progs) if (!knownPrograms.seen.has(pr)) {knownPrograms.seen.add(pr); if (stats.frames > 2) res.event('program', pr.name || pr.cacheKey?.slice(0, 40) || '?')}}
 if (lab.trace) {const s5 = performance.now(); lab.trace.push([s0, s1 - s0, s2 - s1, s3 - s2, s4 - s3, s5 - s4, r.info.render.calls]); if (lab.trace.length > 20000) lab.trace.shift()}
}
live = connect({scene, player, seat, make, cam, follow, cue, actorFor: a => {const id = world.owner.get(a.id); return world.locations.find(l => l.def.id === id)?.actor?.(a)}, standOff: (x, z) => {for (const l of world.locations) {const r = l.standOff?.(x, z); if (r) return r} return null}});
// Shader programs for everything present at boot, drawn or not (carried load,
// feedback rings), and for the creature kit before the first enemy appears:
// one hidden specimen of each keeps those programs alive.
{
 const specimens = new T.Group(); specimens.name = 'Shader specimens'; specimens.visible = false;
 for (const id of ['boar', 'goose', 'leech']) {const o = creature(id); o.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true}); specimens.add(o)}
 scene.add(specimens); places.compile(scene);
}
const ui = makeHud({root: $('ui'), send: (op, ...a) => {if (op === 'examine') examined = performance.now(); return live.send(op, ...a)}, audio, debug, renderer: r, scene, world, places, clip: mat.clip, go,
 hideForMap: () => [player, fx.group], busy: () => res.queue.length + places.pending.length + (lab.ghost || lab.focus || inspecting ? 1 : 0), setYaw: v => {yaw = v; plate = null},
 onRun: on => {localStorage.setItem('lowmark.run', on ? 'on' : 'off'); setSprint()}, onRetaliate: on => live.send('retaliate', '', on ? 1 : 0), onLogout: logout, chat: (t, k) => ui.chat(t, k),
 fireworks: () => fx.fireworks(), talkOpen: () => talk?.open, yieldTalk: () => {if (!talk?.open || !talk.state?.choices || talk.state?.text || cine?.active) return false; const t = live.view?.talk; talk.hide(); talkShown = t ? t.id : null; live.send('cancel'); return true}, here: () => world.at(player.position.x, player.position.z)?.def.id, onLearn: ev => learn(ev)});
const cine = cutscenes({seat, atmosphere, locations: residents, send: op => live.send(op),
 onStart: () => {talk?.hide(); ui.closeMenu(); ui.lessons.hide(true); ui.tip(null); drag = null},
 onEnd: () => {ui.lessons.hide(false); plate = null; if (heldSay) {const l = heldSay; heldSay = null; showSay(l)} else if (live.view?.talk && !talk.open) showTopics(live.view.talk)}});
window.cine = cine;
// Ansel's lantern in the nightfall scene (pt5: in the night light he could not be
// seen). His own arrival line is "Lantern coming in!", so he carries one: a small
// hand lantern at his side and a warm pooled light, only while that scene plays.
const lanternReq = {position: new T.Vector3(), color: 0xffb262, distance: 9, intensity: 7, night: true, flicker: () => .9 + .1 * Math.sin(performance.now() * .011) * Math.sin(performance.now() * .0037)};
let lanternMesh = null, lanternOn = false;
function lantern() {
 const a = cine?.active && cine.current?.id === 'landing_nightfall' ? live.figure('ansel') : null;
 if (!a) {if (lanternOn) {pool.remove(lanternReq); lanternOn = false} lanternMesh?.removeFromParent(); return}
 if (!lanternMesh) {
  lanternMesh = new T.Group(); lanternMesh.name = 'Ansel lantern';
  const iron = new T.MeshStandardMaterial({color: 0x2b2622, roughness: .7, metalness: .4}), glow = new T.MeshStandardMaterial({color: 0xffd38a, emissive: 0xffa040, emissiveIntensity: 2.2});
  const cage = new T.Mesh(new T.CylinderGeometry(.075, .085, .16, 6, 1, true), iron), core = new T.Mesh(new T.CylinderGeometry(.055, .06, .12, 6), glow);
  const cap = new T.Mesh(new T.ConeGeometry(.09, .07, 6), iron), ring = new T.Mesh(new T.TorusGeometry(.04, .008, 4, 10), iron);
  cap.position.y = .115; ring.position.y = .17; cage.material.side = T.DoubleSide;
  lanternMesh.add(cage, core, cap, ring);
  lanternMesh.position.set(-.32, .9, .26);
 }
 if (lanternMesh.parent !== a) a.add(lanternMesh);
 lanternMesh.getWorldPosition(lanternReq.position); lanternReq.position.y += .3;
 if (!lanternOn) {pool.add(lanternReq); lanternOn = true}
}
const talk = makeDialogue({renderer: r, scene, clip: mat.clip, root: $('ui')});
// Every spoken line also goes to the chatbox (WS5), once.
{let lastLine = ''; talk.onLine = (name, text) => {const l = (name ? name + ': ' : '') + text; if (l !== lastLine) {lastLine = l; ui.chat(l, 'say')}}}
// The host keeps the run toggle in the save (WS2); an older host uses this browser's choice.
setTimeout(() => {if (!live.ws2) ui.setRun(localStorage.getItem('lowmark.run') === 'on')}, 4000);
live.onView(onView);
// ---- Milestones and death (core/ui/notify.js) ----------------------------------
// A death: the host's `dd` when sent; otherwise a respawn jump (more than 6 m in
// one frame after a fight), with a new recovery pack in the view for a death
// that cost something, or none for the Landing's protection.
let packIds = null, lastDeath = -1e9, fightAt = -1e9;
live.onHit(d => {if (d.me || d.mine) fightAt = performance.now()});
// Where this player woke: the host's own words ("You recovered at the crew fire."), else the place name.
const respawnName = () => /recovered at (the [^.,;]+)/i.exec(live.journal?.text || '')?.[1] || placeName(live.me.x, live.me.z);
const hostSaid = () => /recovered at/i.test(live.journal?.text || '');
const carried = v => [...Object.values(v?.gear || {}), ...(v?.bag || [])].filter(s => s?.id);
function fallen(d) {lastDeath = performance.now(); ui.fallen(d)}
live.onEvent((name, d) => {
 if (name === 'jump') {
  if (performance.now() - fightAt > 15000 && !(d.hp != null && d.hp <= 0)) return;
  const at = performance.now();
  setTimeout(() => {
   if (lastDeath >= at) return;
   const v = live.view;
   // Protected: the host says nothing was lost ("you keep everything"), or the tutorial rule from the catalogue.
   fallen({protected: /keep everything|nothing (is|was) lost/i.test(live.journal?.text || '') || ui.protectedNow(), kept: carried(v), lost: [], pack: null, respawn: respawnName(), hostSaid: hostSaid()});
  }, 1400);
 } else if (name === 'cs') {if (!d.scene && (talk?.open && talk.state?.text || chosen && performance.now() - chosen.at < 2500)) pendingCs = d; else cine.play(d, sim);
 } else if (name === 'dd') {
  const v = live.view, pk = d.pack ? (v?.packs || []).find(p => p.id === d.pack) : null;
  fallen({protected: !!d.protected, kept: d.kept || carried(v), lost: pk?.items || [], pack: pk, place: pk ? placeName(pk.x, pk.z) : '', respawn: respawnName()});
 } else ui.event(name, d);
});
live.onView((j, n, v) => {
 if (!v) return;
 const ids = (v.packs || []).map(p => p.id);
 if (packIds) for (const p of v.packs || []) if (!packIds.includes(p.id) && performance.now() - lastDeath > 3000)
  fallen({protected: false, kept: carried(v), lost: p.items || [], pack: p, place: placeName(p.x, p.z), respawn: respawnName(), hostSaid: hostSaid()});
 for (const p of v.packs || []) p.seen = performance.now();
 packIds = ids;
});
live.onView(j => {
 for (const loc of world.locations) loc.present?.(new Set(j?.flags || []));
});
// Creation view: the first turn of the camera around the player with nothing
// standing between the lens and the figure.
const shown = o => {for (; o; o = o.parent) if (!o.visible) return false; return true};
function clearView(y0) {
 const pp = player.position, at = new T.Vector3(), to = new T.Vector3(), dir = new T.Vector3(), caster = new T.Raycaster(); caster.camera = cam;
 const targets = scene.children.filter(o => o !== player && o !== fx.group && o.visible);
 let best = y0, score = -1;
 for (let k = 0; k < 12; k++) {
  const y = y0 + k * PI / 6, rx = cos(y), rz = -sin(y), v = 9 * PI / 180;
  at.set(pp.x - rx * .78, pp.y + .92, pp.z - rz * .78);
  to.set(5.4 * sin(y) * cos(v), 5.4 * sin(v), 5.4 * cos(y) * cos(v)).add(at);
  // Sight lines from the lens to the figure and the ground beside it: fewer blocked is better.
  let s = 0;
  const side = new T.Vector3(rx, 0, rz);
  for (const [h, k2] of [[.1, 0], [.9, 0], [1.6, 0], [.1, 1.3], [.1, -1.3], [.6, 2.2], [.6, -2.2]]) {
   const goal = new T.Vector3(pp.x, pp.y + h, pp.z).addScaledVector(side, k2); dir.subVectors(goal, to); const L = dir.length(); dir.normalize();
   caster.set(to, dir); caster.far = L - .25;
   if (!caster.intersectObjects(targets, true).some(i => shown(i.object) && !floors.includes(i.object) && !i.object.isInstancedMesh && !i.object.isSprite)) s++;
  }
  if (s > score + .01) {score = s; best = y}
 }
 return best;
}
// Log out: save, then back to the title screen (a fresh page load without ?auto).
async function logout() {
 live.send('save'); await new Promise(r => setTimeout(r, 400));
 const u = new URL(location.href); u.searchParams.delete('auto'); location.replace(u.href);
}
const spawn = W.defs.find(d => d.spawn)?.spawn || [0, 0];
player.position.set(spawn[0], seat(spawn[0], spawn[1]), spawn[1]);
let last = performance.now();
const samples = [];
window.lab = {get cine() {return cine}, get pendingCs() {return pendingCs}, r, cam, scene, world, places, res, stats, pool, atmosphere, player, go, frame, live, fx, audio, floors, tiles, plants, samples, sun, hemi, ui, talk, freeze: false, streamBudget: 5,
 shot: v => {plate = v; still = 0}, follow, get yaw() {return yaw}, set yaw(v) {yaw = v}, get pitch() {return pitch}, set pitch(v) {pitch = max(12, min(68, v))}, get zoom() {return zoom}, set zoom(v) {zoom = max(ZOOM[0], min(ZOOM[1], v))}, overview, get plate() {return plate}, set focus(v) {this._f = v}, get focus() {return this._f}, pickAll, contextMenu, perform};
function loop(now) {
 const dt = min(.067, (now - last) / 1000); last = now; sim += dt;
 if (!lab.freeze) {frame(sim, dt); samples.push(now); if (samples.length > 3600) samples.shift()}
 requestAnimationFrame(loop);
}
frame(0, 0); window.ready = true; requestAnimationFrame(loop);

// ---- Loading, then creation, then play ----------------------------------------
{
 const t0 = performance.now(); let peak = 1;
 while (performance.now() - t0 < 45000) {
  await new Promise(r => setTimeout(r, 120));
  const left = res.queue.length + places.pending.length; peak = max(peak, left);
  const ready = live.me.ready && live.journal;
  frontUi.progress(.35 + .6 * (ready ? 1 - left / peak : 0) * min(1, (performance.now() - t0) / 1500), !ready ? 'Finding your place…' : left ? 'Streaming the land… ' : 'Settling…');
  if (ready && !left && performance.now() - t0 > 1500) break;
  // Polish 5 (blind playtest 4): a new character waited for the whole land to stream before
  // the creator opened. RuneScape opens the character designer at once; here it opens as soon
  // as the host has placed the player and the location they stand in is drawn, and the rest
  // of the land streams behind it.
  if (ready && live.view?.me?.create && !auto && places.resident(world.at(player.position.x, player.position.z)?.def.id) && performance.now() - t0 > 900) break;
 }
 // Polish 7 (blind playtest 6: "loading sat at 100% Ready for seconds"): the bar reaches 100% only
 // once the bodies are dressed and the minimap is primed, the work that used to follow it.
 frontUi.progress(.96, 'Dressing your travellerâ€¦'); await nextPaint();
 ui.map.prime(player.position.x, player.position.z);
 const L = catalogue(live.cat), v = live.view, host = !!v?.me;
 const stored = (() => {try {return JSON.parse(localStorage.getItem('lowmark.look'))} catch {return null}})();
 let look = host ? v.me.look : stored;
 const needs = host ? v.me.create : !valid(stored, L);
 await bodies;
 if (valid(look, L)) dress(player, look, L);
 frontUi.progress(1, 'Ready'); await nextPaint();
 await frontUi.done();
 if (needs && !auto) {
  look = valid(look, L) ? look : [...L.default];
  dress(player, look, L);
  let y0 = yaw; try {y0 = clearView(yaw)} catch (e) {console.warn(e)}
  making = {spin: PI * .1, yaw: y0};
  const out = await frontUi.create({L, look, name: v?.me?.name || profile.name, apply: lk => dress(player, lk, L), spin: d => {making.spin += d}});
  making = null; plate = null; player.rotation.y = 0;
  dress(player, out.look, L); localStorage.setItem('lowmark.look', JSON.stringify(out.look)); profile.name = out.name;
  if (live.cat) live.send('profile', out.name, 0, 0, out.look);
  // Whatever is still streaming finishes before play begins (rarely anything after the creator).
  for (const t1 = performance.now(); res.queue.length + places.pending.length && performance.now() - t1 < 15000;) await new Promise(r => setTimeout(r, 120));
 }
 $('hud').hidden = review; playing = true;
 ui.chat('Welcome to Caelmor, ' + (live.view?.me?.name || profile.name) + '.', 'quest');
 ui.area(placeName(player.position.x, player.position.z));
 // Peers' and this player's looks follow the host from here on.
 live.onView((j, n, vv) => {const lk = vv?.me?.look; if (valid(lk, catalogue(live.cat)) && player.userData.look !== lk.join(',') && !vv.me.create) dress(player, lk, catalogue(live.cat))});
}
