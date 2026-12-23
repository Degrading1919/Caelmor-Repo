// Lowmark client shell. Loads the world description, registers every location
// module it lists, and runs renderer, camera, input, residency, atmosphere and
// the authoritative connection. Nothing here names a location: locations join
// by adding a folder with layout.py and location.js.
import * as T from 'three';
import {finish} from '../whisperflow/finish.js';
import {make} from '../whisperflow/caravan.js';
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

const {sin, cos, abs, min, max, hypot, floor, PI} = Math;
const $ = s => document.getElementById(s), q = new URLSearchParams(location.search), review = q.has('review'), debug = q.has('debug');

// ---- Renderer, scene, camera and lights (Whisperflow's look) -------------------
const r = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: review, powerPreference: q.has('eco') ? 'low-power' : 'high-performance'});
r.setPixelRatio(Math.min(1.35, devicePixelRatio)); r.setSize(innerWidth, innerHeight);
document.body.appendChild(r.domElement); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.shadowMap.autoUpdate = false;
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
const places = new Places({res, root, cam, scene, renderer: r, floors, pool, direct: q.has('simple'), onRelease: m => atmosphere.waters.delete(m)});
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
for (const loc of world.locations) places.register(loc);
// Panel locations build now, before the player exists, so their authored
// random sequences are exactly as they were.
for (const p of places.list) if (p.panel) places.boot(p);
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

// ---- Camera, input and HUD ---------------------------------------------------
const focus = new T.Vector3(), ray = new T.Raycaster(), cursor = new T.Vector2();
let yaw = .3, pitch = 32, zoom = 7.5, plate = null, keys = {}, drag, still = 0, sim = 0, inspecting = false, wasd = false, sprint = false;
const seat = (x, z) => world.seat(x, z);
const residents = () => places.list.filter(p => p.state === 'resident').map(p => p.loc);

// ---- Presentation pipelines: feedback, sound, cues (see FRAMEWORK.md) --------
const fx = feedback({scene, cam, seat, hud: $('hud')}), audio = sound();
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
 if (name === 'hit') {if (d.mine) audio.cue('swing'); audio.cue('hit'); if (at) fx.number('−' + d.amount, at.x, at.y + 1.3, at.z, 'enemy')}
 else if (name === 'hurt') {audio.cue('hurt'); fx.hurt(); fx.number('−' + d.amount, me.x, me.y + 2.1, me.z, 'me')}
 else if (name === 'heal') {audio.cue('heal'); fx.number('+' + d.amount, me.x, me.y + 2.1, me.z, 'heal')}
 else audio.cue(name);
}
let steps = 0, envAt = -1;
const env = {water: 99, town: 0, beds: []};
function present(t, dt, weights) {
 const me = live?.me, p = player.position;
 hoverStep(t);
 fx.update(t, dt, {me: me?.ready ? me : p, moving: !!me?.moving, sprint, speed: speed(player), channel: live?.channel, threat: live?.threat});
 const n = footfalls(player);
 if (n !== steps) {steps = n; audio.step(footing(p.x, p.z))}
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
}
function follow() {plate = null; inspecting = false; $('info').hidden = true}
function go(x, z) {if (live?.send('move', '', x, z)) fx.destination(x, z)}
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
// The controls panel (Escape, ?).
function help(open = $('help-panel').hidden) {
 $('help-panel').hidden = !open; $('help').setAttribute('aria-expanded', open);
 if (open) $('help-panel').querySelector('.debug').hidden = !debug;
}
function overview() {
 inspecting = false;
 const p = player.position, here = world.at(p.x, p.z);
 plate = here?.overview || [p.x, p.y + 1, p.z, 30, -.74, 44, 50];
 still = 0;
}
const c = r.domElement; c.oncontextmenu = e => e.preventDefault();
// Approved model (UNITY/README.md, Phase 1.3 §1): left-click walks, right-drag
// orbits, the wheel zooms; the camera is never moved for the player.
c.onpointerdown = e => {audio.start(); drag = [e.clientX, e.clientY, yaw, pitch, false, e.button]; c.setPointerCapture(e.pointerId)};
const pointer = {x: -1, y: -1, at: 0};
c.onpointerleave = () => {pointer.x = -1};
c.onpointermove = e => {pointer.x = e.clientX; pointer.y = e.clientY; if (!drag || drag[5] !== 2) return; const [x, y, a, b] = drag; if (hypot(x - e.clientX, y - e.clientY) < 4) return; drag[4] = true; plate = null; yaw = a - (e.clientX - x) * .007; pitch = max(12, min(68, b + (e.clientY - y) * .32))};
c.onpointerup = e => {
 if (!drag) return; const moved = drag[4], button = drag[5]; drag = null; if (moved || button !== 0) return;
 const rc = c.getBoundingClientRect(); cursor.set(2 * (e.clientX - rc.left) / rc.width - 1, 1 - 2 * (e.clientY - rc.top) / rc.height); ray.setFromCamera(cursor, cam);
 // A person, object or enemy under the cursor is chosen like its name tag.
 const h = pick(e.clientX, e.clientY);
 if (h && live?.choose(h.a)) {audio.cue('click'); return}
 const point = ray.intersectObjects(floors, false)[0]?.point;
 if (point) {go(point.x, point.z); plate = null}
};
// Screen-space pick against the offered people, props and enemies: a box from
// the feet to the head, at least 18 px wide.
const pv = new T.Vector3();
function pick(px, py) {
 let best = null, bd = Infinity;
 for (const h of live?.pickables() || []) {
  const y0 = seat(h.x, h.z);
  pv.set(h.x, y0, h.z).project(cam); if (pv.z > 1) continue;
  const fx0 = (pv.x + 1) * innerWidth / 2, fy0 = (1 - pv.y) * innerHeight / 2;
  pv.set(h.x, y0 + h.height, h.z).project(cam);
  const hy = (1 - pv.y) * innerHeight / 2, w = max(18, (fy0 - hy) * .42);
  if (px < fx0 - w || px > fx0 + w || py < hy - 6 || py > fy0 + 6) continue;
  const d = hypot(px - fx0, py - (fy0 + hy) / 2);
  if (d < bd) {bd = d; best = h}
 }
 return best;
}
let hoverTag = null;
function hoverStep(t) {
 if (t - pointer.at < .08) return; pointer.at = t;
 const h = pointer.x >= 0 && !drag ? pick(pointer.x, pointer.y) : null;
 if (h?.a.id !== fx.hovered?.a.id) fx.hover(h);
 else if (h) fx.hover(h);
 c.style.cursor = h ? 'pointer' : '';
 const tag = h?.tag || null;
 if (tag !== hoverTag) {hoverTag?.classList.remove('hover'); tag?.classList.add('hover'); hoverTag = tag}
}
c.onwheel = e => {plate = null; zoom = max(3.3, min(12, zoom + e.deltaY * .006))};
// Landmark travel, the overview and clue framing are inspection tools: debug only.
$('map').hidden = $('tour').hidden = !debug;
$('map').onclick = () => {$('list').hidden = !$('list').hidden};
$('tour').onclick = () => {if (plate) follow(); else overview()};
$('help').onclick = () => help();
$('sound').onclick = () => {audio.start(); soundLabel(audio.toggle())};
const soundLabel = on => {$('sound').textContent = on ? 'Sound' : 'Muted'; $('sound').setAttribute('aria-pressed', on)};
soundLabel(localStorage.getItem('lowmark.sound') !== 'off');
{
 let group = null;
 for (const s of spots) {
  if (s.loc !== group) {group = s.loc; const h = document.createElement('small'); h.textContent = s.loc.def.name; $('list').append(h)}
  const b = document.createElement('button'); b.textContent = s.label; b.onclick = () => {$('list').hidden = true; go(s.x, s.z)}; $('list').append(b);
 }
}
function setSprint(on) {if (on !== sprint) {sprint = on; live?.send('sprint', '', on ? 1 : 0)}}
onkeydown = e => {
 const k = e.key.toLowerCase(); keys[k] = true; setSprint(e.shiftKey);
 audio.start();
 // Arrow keys move through the journal's actions while one has focus.
 const inBook = document.activeElement?.closest?.('#choices');
 if (inBook && (k === 'arrowdown' || k === 'arrowup')) {
  e.preventDefault();
  const list = [...$('choices').querySelectorAll('button')].filter(b => b.offsetParent), i = list.indexOf(document.activeElement);
  list[(i + (k === 'arrowdown' ? 1 : -1) + list.length) % list.length]?.focus();
  return;
 }
 if (e.repeat) return;
 if (k === 'h') $('hud').hidden = !$('hud').hidden;
 if (k === 'e') live?.interactNearest();
 if (k === 'm') soundLabel(audio.toggle());
 if (k === 'escape') {const open = $('help-panel').hidden; live?.send('cancel'); inspecting = false; $('list').hidden = true; plate = null; help(open)}
 if (debug && k === 'f3') {e.preventDefault(); wasd = !wasd}
 if (debug && k === 'i') info();
 if (debug && k === 'o') $('tour').click();
};
onkeyup = e => {keys[e.key.toLowerCase()] = false; setSprint(e.shiftKey)}; onblur = () => {keys = {}; drag = null; setSprint(false)};
onresize = () => {cam.aspect = innerWidth / innerHeight; r.setSize(innerWidth, innerHeight); cam.updateProjectionMatrix()};

let lastPlace = '', lastStream = -1;
function placeName(x, z) {
 const here = world.at(x, z);
 if (here) return here.def.name;
 let best = null, bd = 40;
 for (const rt of W.routes) {const n = rt.line.near(x, z, 40); if (n.d < bd) {bd = n.d; best = rt}}
 return best?.name || 'Lowmark Vale';
}
function frame(t, dt) {
 time.value = t; stats.frames++;
 const p = lab.ghost || player.position, U = wasd ? (+!!keys.d) - (+!!keys.a) : 0, V = wasd ? (+!!keys.s) - (+!!keys.w) : 0;
 if (U || V) {if (inspecting) {$('info').hidden = true; inspecting = false} plate = null}
 const dx = U * cos(yaw) + V * sin(yaw), dz = V * cos(yaw) - U * sin(yaw);
 live?.animate(t, dt, dx, dz);
 const [a, b, e, d, y, h, l] = plate || [p.x, p.y + 1.17, p.z, zoom, yaw, pitch, 58];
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
 if (!plate) {const g = seat(cam.position.x, cam.position.z) + .45; if (cam.position.y < g) cam.position.y = g}
 if (!plate) for (const loc of here) loc.lens?.(focus, cam);
 else for (const loc of here) loc.lens?.(focus, cam, true);
 mat.clip.value = plate ? 0 : cam.position.distanceTo(focus);
 cam.fov = l; cam.updateProjectionMatrix(); cam.lookAt(focus); cam.updateMatrixWorld(); live?.labels();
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
 if (name !== lastPlace) {lastPlace = name; $('place').textContent = name}
 r.shadowMap.needsUpdate = still % 3 === 0 || places.shadowDirty; places.shadowDirty = false;
 r.info.reset();
 for (const loc of here) loc.beforeRender?.(r, cam, t, still);
 const s4 = performance.now();
 if (q.has('simple')) r.render(scene, cam); else draw(scene, cam);
 still++;
 // Shader programs created during play (each one is a compile on some frame).
 const progs = r.info.programs;
 if (progs && progs.length !== knownPrograms.n) {knownPrograms.n = progs.length; for (const pr of progs) if (!knownPrograms.seen.has(pr)) {knownPrograms.seen.add(pr); if (stats.frames > 2) res.event('program', pr.name || pr.cacheKey?.slice(0, 40) || '?')}}
 if (lab.trace) {const s5 = performance.now(); lab.trace.push([s0, s1 - s0, s2 - s1, s3 - s2, s4 - s3, s5 - s4, r.info.render.calls]); if (lab.trace.length > 20000) lab.trace.shift()}
}
live = connect({scene, player, seat, make, cam, follow, cue, actorFor: a => {const id = world.owner.get(a.id); return world.locations.find(l => l.def.id === id)?.actor?.(a)}});
// Shader programs for everything present at boot, drawn or not (carried load,
// feedback rings), and for the creature kit before the first enemy appears:
// one hidden specimen of each keeps those programs alive.
{
 const specimens = new T.Group(); specimens.name = 'Shader specimens'; specimens.visible = false;
 for (const id of ['boar', 'goose', 'leech']) {const o = creature(id); o.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true}); specimens.add(o)}
 scene.add(specimens); places.compile(scene);
}
live.onView(j => {
 for (const loc of world.locations) loc.present?.(new Set(j.flags || []));
});
const spawn = W.defs.find(d => d.spawn)?.spawn || [0, 0];
player.position.set(spawn[0], seat(spawn[0], spawn[1]), spawn[1]);
let last = performance.now();
const samples = [];
window.lab = {r, cam, scene, world, places, res, stats, pool, atmosphere, player, go, frame, live, fx, audio, floors, tiles, plants, samples, sun, hemi, freeze: false, streamBudget: 5,
 shot: v => {plate = v; still = 0}, follow, get yaw() {return yaw}, set yaw(v) {yaw = v}, overview, get plate() {return plate}, set focus(v) {this._f = v}, get focus() {return this._f}};
function loop(now) {
 const dt = min(.067, (now - last) / 1000); last = now; sim += dt;
 if (!lab.freeze) {frame(sim, dt); samples.push(now); if (samples.length > 3600) samples.shift()}
 requestAnimationFrame(loop);
}
frame(0, 0); $('loading').hidden = true; $('hud').hidden = review; window.ready = true; requestAnimationFrame(loop);
