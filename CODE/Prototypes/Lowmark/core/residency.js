// Time-sliced building and three-tier residency: resident (drawn), parked
// (CPU geometry kept, GPU buffers released) and cold (discarded).
import * as T from 'three';

const {max} = Math;

export class Residency {
 constructor(renderer) {this.r = renderer; this.log = []; this.queue = []; this.stats = {built: 0, freed: 0, parked: 0, buildMs: 0, worstSliceMs: 0}}
 freeGPU(obj) {let bytes = 0; obj.traverse(o => {if (o.geometry) {for (const a of Object.values(o.geometry.attributes)) bytes += a.array.byteLength; if (o.geometry.index) bytes += o.geometry.index.array.byteLength; o.geometry.dispose()}}); this.stats.parked++; this.stats.parkedMB = +(bytes / 1048576).toFixed(1)}
 destroy(obj) {obj.traverse(o => {if (o.geometry) o.geometry.dispose(); if (o.material && o.userData.ownMaterial) for (const m of [].concat(o.material)) m.dispose()}); obj.removeFromParent(); this.stats.freed++}
 event(kind, name, ms = 0) {this.log.push({t: Math.round(performance.now()), kind, name, ms: +ms.toFixed(2)}); if (this.log.length > 4000) this.log.shift()}
 pump(budget = 5) {
  const start = performance.now();
  while (this.queue.length && performance.now() - start < budget) {
   const job = this.queue[0], t0 = performance.now();
   const step = job.it.next();
   const dt = performance.now() - t0; job.ms += dt; this.stats.worstSliceMs = max(this.stats.worstSliceMs, dt);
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

// Location residency driven by def.residency: 'panel' locations are built at
// boot and only hidden/parked; streamed ones build on approach.
export class Places {
 constructor({res, root, cam, scene, renderer, floors, pool}) {
  Object.assign(this, {res, root, cam, scene, renderer, floors, pool});
  this.list = []; this.pending = [];
 }
 register(loc) {
  const d = loc.def.residency;
  const rec = {loc, state: 'cold', group: null, panel: d === 'panel', cfg: d === 'panel' ? {show: 140, hide: 150, park: 200} : d, timer: 0, warm: false};
  this.list.push(rec);
  return rec;
 }
 warm(g) {
  if (!this.renderer?.compileAsync) return;
  const t0 = performance.now();
  this.renderer.compileAsync(g, this.cam, this.scene).then(() => this.res.event('compiled', g.name, performance.now() - t0)).catch(() => {});
 }
 reveal(g) {g.traverse(o => {if (o.isMesh || o.isPoints || o.isSprite) {if (o.visible) {o.visible = false; this.pending.push(o)}}})}
 drip(budget) {
  const t0 = performance.now(); let n = 0;
  // Uploads happen at first draw, so pace by what each mesh will upload: its
  // textures go up here (synchronously, inside the time budget) and its vertex
  // buffers count against a per-frame byte budget.
  let bytes = 0;
  this.uploaded ||= new WeakSet();
  while (this.pending.length && n < 16 && bytes < 6e6 && performance.now() - t0 < budget) {
   const o = this.pending.shift();
   for (const m of [].concat(o.material || [])) for (const k of ['map', 'normalMap', 'roughnessMap', 'emissiveMap', 'alphaMap', 'aoMap', 'bumpMap']) {
    const t = m[k]; if (t && !this.uploaded.has(t)) {this.uploaded.add(t); this.renderer?.initTexture?.(t)}
   }
   const g = o.geometry;
   if (g && !g.userData.counted) {for (const at of Object.values(g.attributes)) bytes += at.array.byteLength; if (g.index) bytes += g.index.array.byteLength}
   o.visible = true; n++;
  }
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
 update(x, z) {
  for (const P of this.list) {
   const {loc, cfg, res = this.res} = P, name = loc.def.name;
   if (P.panel) {
    const d = this.distance(P, x, z);
    if (d > cfg.hide && P.state === 'resident') {if (!P.warm) {P.warm = true; this.warm(P.group)} P.group.visible = false; P.state = 'hidden'; P.timer = performance.now(); loc.hide?.(); this.floorsOn(P, false); res.event('hide', name)}
    else if (d > cfg.park && P.state === 'hidden' && performance.now() - P.timer > 4000) {res.freeGPU(P.group); P.state = 'parked'; res.event('park', name)}
    else if (d < cfg.show && P.state !== 'resident' && P.state !== 'cold') {if (P.state === 'parked') this.reveal(P.group); P.group.visible = true; P.state = 'resident'; loc.show?.(); this.floorsOn(P, true); res.event('show', name)}
    continue;
   }
   const [ax, az] = loc.def.anchor, d = Math.hypot(x - ax, z - az);
   if (P.state === 'cold' && d < cfg.build) {
    P.state = 'building'; res.event('request', name);
    res.add(name, loc.build(), g => {P.group = g; P.state = 'parked'; this.root.add(g); this.warm(g); g.visible = false});
   }
   if (P.group) {
    if (d < cfg.show && P.state !== 'resident') {this.reveal(P.group); P.group.visible = true; P.state = 'resident'; loc.show?.(); this.floorsOn(P, true); res.event('show', name)}
    else if (d > cfg.park && P.state === 'resident') {P.group.visible = false; loc.hide?.(); res.freeGPU(P.group); P.state = 'parked'; this.floorsOn(P, false); res.event('park', name)}
    else if (d > cfg.drop && P.state === 'parked') {res.destroy(P.group); loc.dispose?.(); P.group = null; P.state = 'cold'; res.event('drop', name)}
   } else if (P.state === 'building' && d > cfg.drop) {res.cancel(name); P.state = 'cold'}
  }
 }
 // Boot a panel location synchronously (its art is part of the first frame).
 boot(rec) {
  const it = rec.loc.build(); let step;
  while (!(step = it.next()).done);
  rec.group = step.value; this.root.add(rec.group); rec.state = 'resident'; this.floorsOn(rec, true); rec.loc.show?.();
 }
 resident(id) {return this.list.find(p => p.loc.def.id === id)?.state === 'resident'}
}
