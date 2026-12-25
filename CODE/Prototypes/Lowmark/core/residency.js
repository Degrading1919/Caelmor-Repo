// Time-sliced building and three-tier residency: resident (drawn), parked
// (CPU geometry kept, GPU buffers released) and cold (discarded).
//
// No frame uploads or frees a whole location. A location that is about to be
// shown is first staged: its meshes are drawn a batch per frame into a 1×1
// target on a private layer (so buffers, textures and the exact shader variant
// of the finishing pass reach the GPU while nothing is on screen), and only when
// every batch is up does the group become visible. Parking and dropping hand
// their buffers, materials and textures to a release queue that disposes a few
// per frame.
import * as T from 'three';
import {sight, SIGHT} from './sight.js';

const {max} = Math;
const WARM = 31;                      // private layer for staging draws
const MESHY = o => o.isMesh || o.isPoints || o.isLine || o.isSprite;
const MAPS = ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'emissiveMap', 'alphaMap', 'aoMap', 'bumpMap', 'lightMap', 'displacementMap', 'specularMap'];
function texturesOf(m, out) {
 for (const k of MAPS) if (m[k]?.isTexture) out.add(m[k]);
 if (m.uniforms) for (const u of Object.values(m.uniforms)) if (u?.value?.isTexture) out.add(u.value);
 return out;
}
function bytesOf(g) {
 let b = 0;
 for (const a of Object.values(g.attributes)) b += a.array.byteLength;
 if (g.index) b += g.index.array.byteLength;
 return b;
}

export class Residency {
 constructor(renderer) {this.r = renderer; this.log = []; this.queue = []; this.stats = {built: 0, freed: 0, parked: 0, buildMs: 0, worstSliceMs: 0, worstSlice: ''}}
 freeGPU(obj) {let bytes = 0; obj.traverse(o => {if (o.geometry) {bytes += bytesOf(o.geometry); o.geometry.dispose()}}); this.stats.parked++; this.stats.parkedMB = +(bytes / 1048576).toFixed(1)}
 destroy(obj) {obj.traverse(o => {if (o.geometry) o.geometry.dispose(); if (o.material && o.userData.ownMaterial) for (const m of [].concat(o.material)) m.dispose()}); obj.removeFromParent(); this.stats.freed++}
 event(kind, name, ms = 0) {this.log.push({t: Math.round(performance.now()), kind, name, ms: +ms.toFixed(2)}); if (this.log.length > 4000) this.log.shift()}
 pump(budget = 5) {
  const start = performance.now();
  while (this.queue.length && performance.now() - start < budget) {
   const job = this.queue[0], t0 = performance.now();
   const step = job.it.next();
   const dt = performance.now() - t0; job.ms += dt;
   if (dt > this.stats.worstSliceMs) {this.stats.worstSliceMs = dt; this.stats.worstSlice = job.name}
   if (step.done) {this.queue.shift(); this.stats.built++; this.stats.buildMs += job.ms; this.event('built', job.name, job.ms); job.done?.(step.value)}
  }
  return performance.now() - start;
 }
 add(name, it, done) {this.queue.push({name, it, done, ms: 0})}
 cancel(name) {this.queue = this.queue.filter(j => j.name !== name)}
}

// A fixed pool of point lights at scene level. Locations request lights; the
// pool shows the nearest requests and never changes the scene's light count,
// so no shader program recompiles when a location appears.
export class LightPool {
 constructor(scene, size = 4) {
  this.lights = Array.from({length: size}, (_, i) => {const l = new T.PointLight(0xff8733, 0, 8, 2); l.name = 'Pool light ' + i; scene.add(l); return l});
  this.requests = new Set();
 }
 add(req) {this.requests.add(req); return req}
 remove(req) {this.requests.delete(req)}
 update(focus, scale = 1) {
  const list = [...this.requests].filter(r => r.on !== false).sort((a, b) => a.position.distanceToSquared(focus) - b.position.distanceToSquared(focus));
  this.lights.forEach((l, i) => {
   const r = list[i];
   if (!r) {l.intensity = 0; return}
   l.position.copy(r.position); l.color.set(r.color); l.distance = r.distance;
   l.intensity = r.intensity * (r.night ? scale : 1) * (r.flicker ? r.flicker() : 1);
  });
 }
}

// WS5d: roofs, walls and canopies between the camera and the player are cut away
// (pre-EoC RuneScape hides roofs over the player). Each lit material of a location
// discards fragments inside a slim cylinder round the view axis, in front of the
// player, and the near part of anything the camera has pushed into. Below the axis
// (floors, decks, the ground at the player's feet) is kept. Plant materials that
// already cut themselves (clipDistance) are left alone. The shadow pass is unaffected.
// pt3: the cylinder widens with the camera distance (a quarter of it, at least 1.75 m), so a
// roof over the player opens wide enough to see them at the longer zoom-out.
const CUT = `if(clipDistance>0.){float cr=length(vViewPosition.xy);
 if(vViewPosition.y<.75&&((cr<max(1.75,clipDistance*.24)&&vViewPosition.z<clipDistance-.65)||(vViewPosition.z<min(clipDistance*.32,2.4)&&vViewPosition.y<.3)))discard;}`;
function cameraCut(group, clip) {
 group.traverse(o => {
  if (!o.isMesh) return;
  for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
   if (!m || m.userData.cut !== undefined) continue;
   const lit = m.isMeshStandardMaterial || m.isMeshLambertMaterial || m.isMeshPhongMaterial;
   const prior = m.onBeforeCompile, src = prior ? prior.toString() : '';
   // Polish 4 (playtest 3, "NPCs vanish while the deposit chest is open"): people are never cut.
   // The figure material is one shared material, so cutting it for a location's bystanders also
   // cut every quest NPC standing between the lens and a player who stood still (at the chest,
   // turning the camera). RuneScape hides roofs and walls over the player, never people.
   if (!lit || m.transparent || src.includes('clipDistance') || /^Figure\b/.test(m.name || '')) {m.userData.cut = false; continue}
   const key = m.customProgramCacheKey();
   m.userData.cut = true;
   m.onBeforeCompile = function (s, r) {
    prior?.call(this, s, r);
    s.uniforms.clipDistance = clip; s.uniforms.sightAt = sight;
    if (!s.fragmentShader.includes('uniform float clipDistance')) s.fragmentShader = 'uniform float clipDistance;\n' + s.fragmentShader;
    // Polish 5: and whatever stands between the camera and the creature being fought (core/sight.js).
    s.fragmentShader = 'uniform vec4 sightAt;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n' + CUT + '\n' + SIGHT);
   };
   m.customProgramCacheKey = () => key + '|cut|sight';
   m.needsUpdate = true;
  }
 });
}

// Location residency driven by def.residency: 'panel' locations are built at
// boot and only hidden/parked; streamed ones build on approach. States:
// cold → building → parked → staging → ready → resident, and back through
// parked (release queued) to cold.
export class Places {
 constructor({res, root, cam, scene, renderer, floors, pool, direct = false, onRelease, clip = null}) {
  Object.assign(this, {res, root, cam, scene, renderer, floors, pool, direct, onRelease, clip});
  this.list = []; this.jobs = [];
  this.budget = {bytes: 3e6, meshes: 32, textures: 2, frees: 120};
  if (renderer) {
   // The finishing pass draws the scene into a render target, so programs are
   // compiled and staged against one (linear output), not the canvas.
   this.target = direct ? null : new T.WebGLRenderTarget(1, 1);
   this.eye = new T.PerspectiveCamera(); this.eye.layers.set(WARM);
  }
 }
 // Kept for tools that wait for residency work to finish.
 get pending() {return this.jobs}
 register(loc) {
  const d = loc.def.residency;
  const rec = {loc, state: 'cold', group: null, panel: d === 'panel', cfg: d === 'panel' ? {show: 140, hide: 150, park: 200} : d, timer: 0, warm: false, uploaded: false};
  this.list.push(rec);
  return rec;
 }
 // Programs for a new group are requested over frames, one mesh per distinct
 // material, and at most one *new* shader program per frame: a driver links
 // programs on the GPU thread, so a burst of them stalls the frames that
 // follow even with parallel compilation (36 at once cost 1.5 s on the 780M).
 // A location is staged only once all of its programs are ready.
 compile(g, rec = null) {
  if (!this.renderer?.compileAsync) {if (rec) rec.compiled = true; return}
  const list = [], seen = new Set();
  g.traverse(o => {if (!MESHY(o) || !o.material) return; const k = [].concat(o.material).map(m => m.uuid).join() + (o.receiveShadow ? 'r' : '') + (o.isInstancedMesh ? 'i' : '') + (o.geometry?.attributes.color ? 'c' + o.geometry.attributes.color.itemSize : ''); if (!seen.has(k)) {seen.add(k); list.push(o)}});
  if (rec) rec.compiled = false;
  this.jobs.push({kind: 'compile', rec, name: g.name, list, i: 0, waiting: 0, t0: performance.now()});
 }
 compileStep(job) {
  const r = this.renderer, programs = r.info.programs, prev = r.getRenderTarget(), t0 = performance.now();
  const finish = () => {if (job.i >= job.list.length && job.waiting === 0 && !job.over) {job.over = true; if (job.rec) job.rec.compiled = true; this.res.event('compiled', job.name, performance.now() - job.t0)}};
  r.setRenderTarget(this.target);
  while (job.i < job.list.length && performance.now() - t0 < 3) {
   const o = job.list[job.i++], n = programs.length;
   const p = r.compileAsync({traverse: f => f(o), traverseVisible() {}}, this.cam, this.scene);
   job.waiting++;
   p.then(() => {job.waiting--; finish()}, () => {job.waiting--; finish()});
   if (programs.length > n) break;
  }
  r.setRenderTarget(prev);
  if (job.i >= job.list.length) finish();
  return job.i >= job.list.length;
 }
 // A light left inside a location group would leave the scene's light set when
 // the group hides, and every lit program would relink (40 programs, 0.9 s on
 // the 780M). Such lights become LightPool requests at their world position.
 adopt(rec) {
  const found = [];
  if (this.clip) cameraCut(rec.group, this.clip);
  rec.group.updateMatrixWorld(true);
  rec.group.traverse(o => {if (o.isPointLight) found.push(o)});
  if (!found.length) return;
  rec.loc.lights ||= [];
  for (const l of found) {
   rec.loc.lights.push({position: l.getWorldPosition(new T.Vector3()), color: l.color.clone(), distance: l.distance || 8, intensity: l.intensity});
   l.removeFromParent();
  }
  this.res.event('adopted', rec.loc.def.name + ' ' + found.length + ' light(s)');
 }
 floorsOn(rec, on) {
  for (const f of rec.loc.floors || []) {const i = this.floors.indexOf(f); if (on && i < 0) this.floors.push(f); if (!on && i >= 0) this.floors.splice(i, 1)}
  for (const l of rec.loc.lights || []) on ? this.pool.add(l) : this.pool.remove(l);
 }
 // Distance from the focus to a location's area rectangle (0 inside).
 distance(rec, x, z) {
  if (rec.loc.distance) return rec.loc.distance(x, z);
  const [u, v] = rec.loc.frame.local(x, z), a = rec.loc.def.area;
  const du = max(a[0] - u, 0, u - a[2]), dv = max(a[1] - v, 0, v - a[3]);
  return Math.hypot(du, dv);
 }

 // ---- Staging: upload a hidden group a batch per frame ----------------------
 stage(rec) {
  if (rec.uploaded || this.jobs.some(j => j.rec === rec && j.kind === 'stage')) return;
  this.unqueue(rec, 'free');
  this.upload(rec.group, rec);
  rec.state = 'staging'; this.res.event('stage', rec.loc.def.name);
 }
 // Any new object (a location, a terrain tile, a verge group): hidden from the
 // main camera until its buffers and textures are up, then shown (a location
 // stays hidden until Places shows it).
 upload(obj, rec = null) {
  const list = [], masks = new Map();
  obj.traverse(o => {if (MESHY(o)) {list.push(o); masks.set(o, o.layers.mask); o.layers.mask = 0}});
  obj.visible = true;
  this.jobs.push({kind: 'stage', rec, obj, list, masks, i: 0, seen: new Set(), t0: performance.now(), bytes: 0});
 }
 forget(obj) {this.jobs = this.jobs.filter(j => j.obj !== obj)}
 unstage(job) {
  for (const [o, m] of job.masks) o.layers.mask = m;
  if (job.rec) job.rec.group.visible = false;
 }
 unqueue(rec, kind) {
  this.jobs = this.jobs.filter(j => {
   if (j.rec !== rec || j.kind !== kind) return true;
   if (kind === 'stage') this.unstage(j);
   return false;
  });
 }
 stageStep(job) {
  const r = this.renderer, batch = [], {budget} = this, t0 = performance.now();
  // Batch size adapts to the GPU: a job starts at 8 meshes, halves after a
  // batch over 30 ms and grows after one under 8 ms (up to the budget).
  job.cap ??= 8;
  let bytes = 0, textures = 0;
  while (job.i < job.list.length && batch.length < Math.min(budget.meshes, job.cap) && bytes < budget.bytes * job.cap / budget.meshes) {
   const o = job.list[job.i];
   const tex = new Set();
   for (const m of [].concat(o.material || [])) texturesOf(m, tex);
   const fresh = [...tex].filter(t => !job.seen.has(t));
   if (textures + fresh.length > budget.textures && batch.length) break;
   for (const t of fresh) {job.seen.add(t); r.initTexture(t); textures++}
   job.i++;
   if (!o.visible || !o.geometry) continue;
   bytes += bytesOf(o.geometry); batch.push(o);
  }
  if (batch.length) {
   const cull = batch.map(o => o.frustumCulled), prev = r.getRenderTarget(), shadow = r.shadowMap.needsUpdate, auto = r.info.autoReset;
   for (const o of batch) {o.layers.set(WARM); o.frustumCulled = false}
   this.eye.position.copy(this.cam.position); this.eye.quaternion.copy(this.cam.quaternion);
   // The staging draw also runs the shadow pass for the batch, so its depth
   // programs compile here; the frame's own shadow pass then redraws the map.
   r.shadowMap.needsUpdate = true;
   r.setRenderTarget(this.target); r.render(this.scene, this.eye); r.setRenderTarget(prev);
   r.shadowMap.needsUpdate = shadow; r.info.autoReset = auto; this.shadowDirty = true;
   batch.forEach((o, k) => {o.layers.mask = 0; o.frustumCulled = cull[k]});
   const ms = performance.now() - t0;
   job.cap = ms > 30 ? Math.max(2, job.cap >> 1) : ms < 8 ? Math.min(budget.meshes, job.cap * 2) : job.cap;
  }
  job.bytes += bytes;
  if (job.i < job.list.length) return false;
  this.unstage(job);
  if (job.rec) {job.rec.uploaded = true; this.res.event('staged', job.rec.loc.def.name + ' ' + (job.bytes / 1048576).toFixed(1) + ' MB', performance.now() - job.t0)}
  return true;
 }

 // ---- Release: free GPU buffers (park) or everything (drop) over frames -----
 park(rec) {
  this.unqueue(rec, 'stage');
  rec.group.visible = false; rec.uploaded = false;
  const geos = [];
  rec.group.traverse(o => {if (o.geometry) geos.push(o.geometry)});
  this.jobs.push({kind: 'free', rec, geos, i: 0});
  this.res.stats.parked++;
 }
 drop(rec) {
  this.unqueue(rec, 'stage'); this.unqueue(rec, 'free'); this.unqueue(rec, 'compile');
  const g = rec.group; g.removeFromParent();
  const geos = new Set(), mats = new Set(), texs = new Set();
  g.traverse(o => {if (o.geometry) geos.add(o.geometry); for (const m of [].concat(o.material || [])) {mats.add(m); texturesOf(m, texs)}});
  // Materials and textures still drawn elsewhere (shared kits, the player) stay.
  this.scene.traverse(o => {for (const m of [].concat(o.material || [])) {mats.delete(m); for (const t of texturesOf(m, new Set())) texs.delete(t)}});
  this.jobs.push({kind: 'free', rec: null, geos: [...geos, ...mats, ...texs], i: 0, released: [...mats]});
  this.res.stats.freed++;
 }
 freeStep(job) {
  const end = Math.min(job.geos.length, job.i + this.budget.frees);
  for (; job.i < end; job.i++) job.geos[job.i].dispose();
  if (job.i < job.geos.length) return false;
  if (job.released) for (const m of job.released) this.onRelease?.(m);
  return true;
 }
 // One staging batch and one release slice per frame.
 step() {
  if (!this.jobs.length || !this.renderer) return;
  if (!this.lit) {this.lit = true; this.scene.traverse(o => {if (o.isLight) o.layers.enable(WARM)})}
  const compile = this.jobs.find(j => j.kind === 'compile');
  // A streamed tile or verge group, and a batch of a location, per frame.
  const loose = this.jobs.find(j => j.kind === 'stage' && !j.rec), stage = this.jobs.find(j => j.kind === 'stage' && j.rec && j.rec.compiled !== false), free = this.jobs.find(j => j.kind === 'free');
  if (compile && this.compileStep(compile)) this.jobs.splice(this.jobs.indexOf(compile), 1);
  if (loose && this.stageStep(loose)) this.jobs.splice(this.jobs.indexOf(loose), 1);
  if (stage && this.stageStep(stage)) this.jobs.splice(this.jobs.indexOf(stage), 1);
  if (free && this.freeStep(free)) this.jobs.splice(this.jobs.indexOf(free), 1);
 }

 show(rec) {
  rec.group.visible = true; rec.state = 'resident'; rec.loc.show?.(); this.floorsOn(rec, true); this.res.event('show', rec.loc.def.name);
 }
 update(x, z) {
  for (const P of this.list) {
   const {loc, cfg, res = this.res} = P, name = loc.def.name;
   if (P.panel) {
    const d = this.distance(P, x, z);
    if (d > cfg.hide && P.state === 'resident') {if (!P.warm) {P.warm = true; this.compile(P.group, P)} P.group.visible = false; P.state = 'hidden'; P.timer = performance.now(); loc.hide?.(); this.floorsOn(P, false); res.event('hide', name)}
    else if (d > cfg.park && P.state === 'hidden' && performance.now() - P.timer > 4000) {this.park(P); P.state = 'parked'; res.event('park', name)}
    else if (d < cfg.show + 30 && P.state === 'parked') this.stage(P);
    else if (d > cfg.park + 20 && P.state === 'staging') {this.unqueue(P, 'stage'); this.park(P); P.state = 'parked'}
    if (d < cfg.show && (P.state === 'hidden' || P.uploaded && P.state === 'staging')) this.show(P);
    continue;
   }
   const [ax, az] = loc.def.anchor, d = Math.hypot(x - ax, z - az);
   if (P.state === 'cold' && d < cfg.build) {
    P.state = 'building'; res.event('request', name);
    res.add(name, loc.build(), g => {P.group = g; P.state = 'parked'; P.uploaded = false; g.visible = false; this.root.add(g); this.adopt(P); this.compile(g, P)});
   }
   if (P.group) {
    // Stage a little before the show distance so the reveal is a flag flip.
    if (P.state === 'parked' && d < cfg.show + 25) this.stage(P);
    if (P.state === 'staging' && P.uploaded) P.state = 'ready';
    if (d < cfg.show && P.state === 'ready') this.show(P);
    else if (d > cfg.park && (P.state === 'resident' || P.state === 'ready' || P.state === 'staging')) {
     if (P.state === 'resident') {loc.hide?.(); this.floorsOn(P, false)}
     this.park(P); P.state = 'parked'; res.event('park', name);
    }
    else if (d > cfg.drop && P.state === 'parked') {this.drop(P); loc.dispose?.(); P.group = null; P.state = 'cold'; res.event('drop', name)}
   } else if (P.state === 'building' && d > cfg.drop) {res.cancel(name); P.state = 'cold'}
  }
 }
 // Boot a panel location synchronously (its art is part of the first frame).
 boot(rec) {
  const it = rec.loc.build(); let step;
  while (!(step = it.next()).done);
  rec.group = step.value; this.root.add(rec.group); this.adopt(rec); rec.state = 'resident'; rec.uploaded = true; rec.compiled = true; this.floorsOn(rec, true); rec.loc.show?.();
 }
 resident(id) {return this.list.find(p => p.loc.def.id === id)?.state === 'resident'}
}
