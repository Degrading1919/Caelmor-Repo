// Presentation of the authoritative host. No position prediction and no inferred
// quest transitions. Frames are deltas (see Host.cs Link.Frame): centimetre
// positions, peers only when they enter, move or leave, a full refresh every
// 5 s, and the view only when it changes. The first frame is the static
// catalogue (`cat`); `pl` carries peers' names and looks (.work/ws1 contract).
//
// Presentation cues are derived here from consecutive server views only: enemy
// health drops (hit), player health changes (hurt, heal), windup starts, enemies
// leaving the view after a fight (defeat), channel start and end, journal stage
// changes. They drive core/anim.js, core/feedback.js and core/audio.js through
// ctx.cue(name, data); none of them feeds back into gameplay. The interface
// (core/ui) reads the view and the options of each thing in view from here;
// nothing here draws interface elements.
import * as T from 'three';
import {creature} from '../kit/creatures.js';
import * as anim from './anim.js';
import {figure, dress, catalogue} from './ui/look.js';

const max = Math.max;

// ctx: {scene, player, seat, make, cam, follow, actorFor(a) -> Object3D|null|undefined, cue(name, data)}
export function connect(ctx) {
 const {scene, player, seat, make, follow} = ctx;
 const cue = (name, data) => ctx.cue?.(name, data);
 const socket = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/live');
 // Figures are built at most one per frame (a figure costs ~4 ms), so a crowd
 // or a group of travellers entering view never stalls a frame.
 const builds = [];
 // Peer rigs are kept by key and reused when a player re-enters interest range,
 // so walking past the same people does not build new geometry each time.
 // The cache holds the 48 most recent; older rigs release their buffers.
 const rigs = new Map(), looks = new Map(), names = new Map();
 let cat = null, view = null;
 const L = () => catalogue(cat);
 const rig = k => {
  let o = rigs.get(k);
  if (o) rigs.delete(k); else o = looks.get(k) ? figure(looks.get(k), L()) : make('player', k + 5);
  rigs.set(k, o);
  if (rigs.size > 48) for (const [old, r] of rigs) {if ([...peers.values()].some(p => p.o === r)) continue; r.traverse(m => m.geometry?.dispose()); rigs.delete(old); break}
  return o;
 };
 let seq = 0, j = null, near = [], lastMove = 0, sent = 0, received = 0, frames = 0, fulls = 0, open = false;
 const me = {x: 0, z: 0, key: -1, moving: false, wait: 0, rise: 0, ready: false};
 const peers = new Map(), actors = new Map();
 const listeners = new Set(), catListeners = new Set();
 // Previous view, for cues.
 const seen = new Map();          // enemy id -> {hp, wind, max, a, at}
 let prevHp = null, prevStage = null, prevDone = 0, waitMax = 0, now = 0;
 function send(op, key = '', x = 0, z = 0, a) {
  if (socket.readyState !== 1) return;
  if (op !== 'save' && op !== 'sprint' && op !== 'examine' && op !== 'slot' && op !== 'profile') follow();
  const m = {n: ++seq, op, key, x, z}; if (a) m.a = a;
  const msg = JSON.stringify(m); socket.send(msg); sent += msg.length; return seq;
 }
 const cargo = new T.Mesh(new T.SphereGeometry(.29, 12, 9), new T.MeshStandardMaterial({color: 0xb9975c}));
 cargo.scale.set(.9, 1.45, .75); cargo.position.set(0, 1.18, -.31); cargo.visible = false; cargo.userData.keep = true; player.add(cargo);
 // An owned actor belongs to a location group; after the location is dropped
 // and rebuilt the old object is detached, so ask the location again.
 const attached = o => {for (let p = o; p; p = p.parent) if (p === scene) return true; return false};
 function figureFor(a, enemy) {
  if (enemy) {const o = creature(a.id); o.userData.flashable = true; return o}
  if (a.kind === 'flock') return creature('goose');
  if (a.kind === 'npc') return 'person';
  return null;
 }
 function place(a, o) {
  if (o && !o.parent) {o.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true}); scene.add(o)}
  actors.set(a.id, o);
  if (o && !o.userData.owned) o.position.set(a.x, seat(a.x, a.z), a.z);
 }
 function update() {
  cargo.visible = !!j.carry;
  // Owned actors (a location's authored poses) only hide when their target is near but absent.
  for (const o of actors.values()) if (o && (!o.userData.owned || o.position.distanceTo(player.position) < 22) && !(o.userData.motion?.defeat >= 0)) o.visible = false;
  for (const a of near) {
   const enemy = a.kind === 'enemy';
   let o = actors.get(a.id);
   if (o && o.userData.owned && !attached(o)) {actors.delete(a.id); o = undefined}
   if (!actors.has(a.id) && !builds.some(b => b.a.id === a.id)) {
    let made = ctx.actorFor?.(a);
    if (made === undefined) made = figureFor(a, enemy);
    if (made === 'person') builds.push({a, fn: () => make('person', a.name.charCodeAt(0) % 11 + 1)});
    else place(a, made);
   }
   o = actors.get(a.id);
   if (o) {
    if (o.userData.motion?.defeat >= 0) anim.revive(o);
    o.visible = true; if (!enemy && !o.userData.owned) o.position.set(a.x, seat(a.x, a.z), a.z);
   }
  }
  for (const fn of listeners) fn(j, near, view);
 }
 // Cues from the difference between this view and the last.
 function diff() {
  const ids = new Set();
  for (const a of near) {
   if (a.kind !== 'enemy') continue;
   ids.add(a.id);
   const was = seen.get(a.id), o = actors.get(a.id);
   if (was) {
    if (a.hp < was.hp) {
     cue('hit', {a, amount: was.hp - a.hp, o, mine: Math.hypot(a.x - me.x, a.z - me.z) < 2.4});
     if (o) anim.hurt(o, now);
     if (Math.hypot(a.x - me.x, a.z - me.z) < 2.4) anim.strike(player, now - .2);
    }
    if (a.wind > 0 && !(was.wind > 0)) {was.max = a.wind; cue('windup', {a, o})}
   }
   seen.set(a.id, {hp: a.hp, wind: a.wind, max: a.wind > 0 ? max(was?.max || 0, a.wind) : 0, a, fought: (was?.fought || a.hp < (was?.hp ?? a.hp)) || Math.hypot(a.x - me.x, a.z - me.z) < 2.4});
  }
  for (const [id, was] of seen) if (!ids.has(id)) {
   seen.delete(id);
   const o = actors.get(id);
   if (was.fought && o && Math.hypot(was.a.x - me.x, was.a.z - me.z) < 14) {anim.defeat(o, now); o.visible = true; cue('defeat', {a: was.a, o})}
  }
  if (prevHp !== null && j.hp !== prevHp) {
   if (j.hp < prevHp) {anim.hurt(player, now); cue('hurt', {amount: prevHp - j.hp})}
   else cue('heal', {amount: j.hp - prevHp});
  }
  prevHp = j.hp;
  const stage = j.title + '|' + j.stage, done = (j.done || []).length;
  if (prevStage !== null && (stage !== prevStage || done > prevDone)) cue('progress', {title: j.title, stage: j.stage});
  prevStage = stage; prevDone = done;
 }
 function peerLook(k, name, look) {
  names.set(k, name);
  const key = Array.isArray(look) ? look.join(',') : '';
  if (!key || looks.get(k)?.join(',') === key) return;
  looks.set(k, look);
  const r = rigs.get(k); if (r) dress(r, look, L());
 }
 socket.onopen = () => {open = true};
 socket.onmessage = e => {
  received += e.data.length; frames++;
  const f = JSON.parse(e.data);
  if (f.cat) {cat = f.cat; for (const fn of catListeners) fn(cat); return}
  if (f.me !== undefined) {me.x = f.x / 100; me.z = f.z / 100; me.key = f.me; me.ready = true}
  const wasWait = me.wait;
  me.moving = !!f.m; me.wait = f.w || 0; me.rise = f.r || 0; me.tick = f.t;
  if (f.e !== undefined) me.energy = f.e;
  if (me.wait > 0 && !(wasWait > 0)) {waitMax = me.wait; cue('start', {label: j?.activity})}
  if (me.wait > waitMax) waitMax = me.wait;
  if (!me.wait && wasWait > 0) cue(wasWait <= 2 ? 'done' : 'stopped', {});
  let changed = false;
  for (const [k, name, look] of f.pl || []) peerLook(k, name, look);
  if (f.f) {
   fulls++;
   const keep = new Set((f.p || []).map(q => q[0]));
   for (const [k, p] of peers) if (!keep.has(k)) {if (p.o) {p.o.visible = false; scene.remove(p.o)} peers.delete(k); changed = true}
  }
  for (const [k, x, z] of f.p || []) {
   let p = peers.get(k);
   if (!p) {
    p = {o: null, x: x / 100, z: z / 100, key: k}; peers.set(k, p); changed = true;
    if (rigs.has(k)) {p.o = rig(k); scene.add(p.o); p.o.position.set(p.x, seat(p.x, p.z), p.z)}
    else builds.push({peer: p, a: {id: 'peer ' + k}, fn: () => rig(k)});
   }
   p.x = x / 100; p.z = z / 100; if (p.o) p.o.visible = true;
  }
  for (const k of f.g || []) {const p = peers.get(k); if (p) {if (p.o) scene.remove(p.o); peers.delete(k); changed = true}}
  if (f.v) {view = JSON.parse(f.v); j = view.journal; near = view.near}
  if (!j) return;
  if (f.v) diff();
  if (f.v || changed) update();
 };
 // The nearest enemy in view: its reach ring shows within 8 m, its windup
 // telegraph whenever it is winding up on this player.
 function threat() {
  let best = null, bd = 8;
  for (const a of near) if (a.kind === 'enemy') {const d = Math.hypot(a.x - me.x, a.z - me.z); if (d < bd || a.wind > 0 && d < 12) {bd = d; best = a}}
  if (!best) return null;
  const s = seen.get(best.id), o = actors.get(best.id), d = Math.hypot(best.x - me.x, best.z - me.z);
  return {a: best, x: o?.position.x ?? best.x, z: o?.position.z ?? best.z, wind: best.wind || 0, frac: best.wind > 0 && s?.max ? 1 - (best.wind - 1) / s.max : 0, close: d <= 1.85, radius: 1.48};
 }
 socket.onclose = () => {open = false; for (const fn of listeners) fn(j, near, view, 'closed')};
 function pose(o, a, t, dt) {
  const p = o.position, dx = a.x - p.x, dz = a.z - p.z, d = Math.hypot(dx, dz), k = d > 3 ? 1 : 1 - Math.exp(-dt * 17);
  p.x += k * dx; p.z += k * dz; p.y = seat(p.x, p.z);
  if (d > .04) o.rotation.y = Math.atan2(dx, dz);
 }
 // Options for a thing in view, default first, Examine last (host `opts`), or
 // built from the journal menu for a host without them.
 function options(a) {
  if (a.opts) return a.opts.map(o => ({...o}));
  const menu = j?.menu.filter(m => m.target === a.id) || [], out = [];
  if (a.kind === 'enemy') out.push({o: 'Attack', op: 'attack', key: menu.find(m => m.op === 'attack')?.key || a.id});
  else if (a.kind === 'npc') out.push({o: 'Talk-to', op: 'talk-local', key: a.id});
  else for (const m of menu) out.push({o: m.label, op: m.op, key: m.key});
  out.push({o: 'Examine', op: 'examine-local', key: a.id});
  return out;
 }
 return {
  get combat() {return !!threat()?.close}, get threat() {return j ? threat() : null},
  get state() {return {me, j, near, sent, received, frames, fulls, peers: [...peers.values()].map(p => ({key: p.key, x: p.x, z: p.z}))}},
  get journal() {return j}, get view() {return view}, get cat() {return cat}, get open() {return open},
  me, send, options, onView: fn => listeners.add(fn), onCatalogue: fn => {catListeners.add(fn); if (cat) fn(cat)},
  get channel() {return me.wait > 0 && j ? {label: j.activity, frac: waitMax ? 1 - (me.wait - 1) / waitMax : 0} : null},
  // The figure that stands for a target id (dialogue heads), or for this player.
  figure(id) {if (id === 'me' || id === 'player') return player; const o = actors.get(id); return o && o.visible && attached(o) ? o : null},
  peerName: k => names.get(k) || '',
  // Things under the cursor: everything in view with an option, and other players.
  pickables() {
   const out = [];
   if (!j) return out;
   for (const a of near) {
    if (a.kind === 'area' || a.kind === 'recovery') continue;
    const enemy = a.kind === 'enemy', opts = options(a);
    if (!opts.length) continue;
    const o = actors.get(a.id), x = o?.visible && !o.userData.owned ? o.position.x : a.x, z = o?.visible && !o.userData.owned ? o.position.z : a.z;
    out.push({a, id: a.id, x, z, enemy, kind: a.kind, name: a.name, lvl: a.lvl ?? cat?.targets?.[a.id]?.lvl, opts, height: enemy ? 1.1 : a.kind === 'npc' ? 1.85 : 1.2});
   }
   for (const p of peers.values()) if (p.o?.visible) {
    const nm = names.get(p.key) || 'Traveller';
    out.push({a: {id: 'peer ' + p.key, name: nm, kind: 'peer'}, id: 'peer ' + p.key, x: p.o.position.x, z: p.o.position.z, kind: 'peer', name: nm, opts: [{o: 'Examine', op: 'examine-local', key: 'peer ' + p.key}], height: 1.85, peer: true});
   }
   return out;
  },
  animate(t, dt, dx, dz) {
   now = t;
   // One queued figure per frame.
   const job = builds.shift();
   if (job) {
    const o = job.fn();
    if (job.peer) {if (peers.get(job.peer.key) === job.peer) {job.peer.o = o; scene.add(o); o.position.set(job.peer.x, seat(job.peer.x, job.peer.z), job.peer.z)}}
    else {place(job.a, o); o.visible = near.some(a => a.id === job.a.id)}
   }
   if (!me.ready) return;
   if ((dx || dz) && t - lastMove > .16) {lastMove = t; send('move', '', me.x + dx * 1.35, me.z + dz * 1.35)}
   pose(player, me, t, dt);
   const danger = threat();
   if (danger?.close && !me.moving) player.rotation.y = Math.atan2(danger.x - player.position.x, danger.z - player.position.z);
   anim.figure(player, t, dt, {channel: me.wait > 0, guard: !!danger?.close && !me.moving});
   for (const p of peers.values()) if (p.o) {pose(p.o, p, t, dt); anim.figure(p.o, t, dt)}
   for (const a of near) {
    const o = actors.get(a.id); if (!o) continue;
    if (a.kind === 'enemy') {
     if (!(o.userData.motion?.defeat >= 0)) {o.position.set(a.x, seat(a.x, a.z), a.z); o.rotation.y = Math.atan2(me.x - a.x, me.z - a.z)}
     anim.creature(o, t, dt, {wind: a.wind, facing: o.rotation.y});
    } else if (!o.userData.owned && o.visible && o.userData.tick) anim.figure(o, t, dt);
   }
   // Defeat falls continue after the enemy has left the view.
   for (const [id, o] of actors) if (o?.userData.motion?.defeat >= 0 && o.visible && !near.some(a => a.id === id)) anim.creature(o, t, dt);
  }
 };
}
