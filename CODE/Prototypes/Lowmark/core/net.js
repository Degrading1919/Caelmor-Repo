// Presentation of the authoritative host. No position prediction and no inferred
// quest transitions. Frames are deltas (see Host.cs Link.Frame): centimetre
// positions, peers only when they enter, move or leave, a full refresh every
// 5 s, and the view only when it changes. The first frame is the static
// catalogue (`cat`); `pl` carries peers' names and looks (.work/ws1 contract).
// WS2 adds run energy and the run toggle (`e`, `rn`), the player's health
// (`hp`), resolved hits (`hits`), moving enemies (`en`, `eg`) and the snapped
// walk destination (`dst`, when the host sends it). WS3 adds roaming people
// (`np`: [[id, x, z], ...] in centimetres, on change and on a full refresh;
// `ng`: ids that left), so a walking NPC never resends the whole view. The
// foundation host (.work/sys/contract.md) adds milestone events: `lv` levels
// gained, `cl` combat level, `xp` XP gained, `qc` quest complete, and `dd` a
// death when sent; they reach the interface through onEvent(name, data), as
// does `jump` (this player moved more than 6 m in one frame: a respawn).
//
// Motion: every presented position (this player, peers, people, enemies) is
// drawn on a short, fixed delay behind the host and interpolated between host
// ticks at constant velocity, so a walker moves evenly between 10 Hz samples
// and its measured speed (core/anim.js) matches the feet. Nothing is predicted.
//
// Presentation cues come from host events (`hits`) or, for a host without
// them, from consecutive views: enemy health drops (hit), player health
// changes (hurt, heal), windup starts, enemies leaving the view after a fight
// (defeat), channel start and end, journal stage changes. They drive
// core/anim.js, core/feedback.js and core/audio.js through ctx.cue(name, data);
// none of them feeds back into gameplay. The interface (core/ui) reads the view
// and the options of each thing in view from here; nothing here draws
// interface elements.
import * as T from 'three';
import {creature} from '../kit/creatures.js';
import * as anim from './anim.js';
import {figure, dress, catalogue} from './ui/look.js';
import {setFocus} from '../kit/figure.js';
import {Mesher} from '../kit/mesher.js';
import {wield} from './wield.js';
import {enabled as glbBodies, preload as preloadBodies} from '../kit/body.js';
import {chest, bundle, table, crate, grainSack, slatCrate} from '../kit/props.js';

const max = Math.max, TICK = .1, DELAY = .14;
// Pick cylinders by kind: [radius m, height m]. Generous, so a moving person or
// a small object is easy to click (WS5 playtest).
// WS5d: generous bodies for people and creatures (they move, and foliage hides parts of them).
const PICK = {npc: [.85, 2.05], keeper: [.85, 2.05], enemy: [1.15, 1.4], flock: [1, 1.2], post: [.55, 1.9], tree: [1.1, 2.4], cart: [1.7, 1.9],
 camp: [2.6, .7], fire: [1.1, 1.1], mark: [.9, .7], stone: [1, 1.1], bank: [1.1, 1.6], pack: [.75, .9], ferry: [2, 1.8], thing: [.8, 1.3]};
// Ops that leave the camera where it is (interface changes, not orders to move).
const QUIET = new Set(['save', 'sprint', 'run', 'retaliate', 'examine', 'slot', 'profile', 'equip', 'unequip', 'stance', 'deposit', 'withdraw', 'closebank', 'eat']);
const clock = () => performance.now() / 1000;
const pickTmp = new T.Vector3();

// Host-tick samples of one presented position, read back at a delayed time.
function track() {
 const s = [];
 return {
  s,
  push(t, x, z) {
   const last = s[s.length - 1];
   if (last && t <= last[0]) {last[1] = x; last[2] = z; return}
   if (last && Math.hypot(x - last[1], z - last[2]) > 4) s.length = 0;      // a teleport: no glide
   else if (last && t - last[0] > TICK * 1.5) s.push([t - TICK, last[1], last[2]]);  // was standing: start moving one tick ago
   s.push([t, x, z]);
   if (s.length > 12) s.splice(0, s.length - 12);
  },
  at(t, out) {
   if (!s.length) return false;
   if (t <= s[0][0] || s.length === 1) {out.x = s[0][1]; out.z = s[0][2]; return true}
   for (let i = s.length - 1; i > 0; i--) if (t >= s[i - 1][0]) {
    const a = s[i - 1], b = s[i], k = Math.min(1, (t - a[0]) / (b[0] - a[0]));
    out.x = a[1] + (b[1] - a[1]) * k; out.z = a[2] + (b[2] - a[2]) * k; return true;
   }
   return false;
  },
  get last() {return s[s.length - 1]}
 };
}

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
 const rigs = new Map(), looks = new Map(), names = new Map(), wields = new Map();
 let cat = null, view = null;
 const L = () => catalogue(cat);
 const rig = k => {
  let o = rigs.get(k);
  if (o) rigs.delete(k); else o = looks.get(k) ? figure(looks.get(k), L()) : make('player', k + 5);
  rigs.set(k, o);
  if (rigs.size > 48) for (const [old, r] of rigs) {if ([...peers.values()].some(p => p.o === r)) continue; r.traverse(m => {if (!m.userData.shared) m.geometry?.dispose()}); r.userData.body?.dispose(); rigs.delete(old); break}
  return o;
 };
 let seq = 0, j = null, near = [], lastMove = 0, sent = 0, received = 0, frames = 0, fulls = 0, open = false;
 const me = {x: 0, z: 0, key: -1, moving: false, wait: 0, rise: 0, ready: false, energy: undefined, run: undefined, hp: null, hpMax: null, dst: null};
 const peers = new Map(), actors = new Map();
 const listeners = new Set(), catListeners = new Set(), hitListeners = new Set(), eventListeners = new Set();
 const emit = (name, d) => {for (const fn of eventListeners) fn(name, d)};
 // Interpolation: one track per presented id ('me', 'peer k', target id).
 const tracks = new Map(), tr = id => {let t = tracks.get(id); if (!t) tracks.set(id, t = track()); return t};
 let offset = null, hostTime = 0;
 // Enemies from the fast path (`en`): id -> {x, z, hp, max, state, tgt}.
 const live = new Map();
 // Roaming people from the fast path (`np`): id -> {x, z}.
 const walkers = new Map();
 // Combat presentation: last time each combatant ('me', 'peer k', enemy id) took part in a hit.
 const fought = new Map();
 let ws2 = false;               // the host sends hit events and health (WS2)
 const blows = [];               // hits waiting for the swing to land
 // Previous view, for cues.
 const seen = new Map();          // enemy id -> {hp, wind, max, a, at}
 let prevHp = null, prevStage = null, prevDone = 0, waitMax = 0, now = 0;
 function send(op, key = '', x = 0, z = 0, a) {
  if (socket.readyState !== 1) return;
  if (!QUIET.has(op)) follow();
  const m = {n: ++seq, op, key, x, z}; if (a) m.a = a;
  const msg = JSON.stringify(m); socket.send(msg); sent += msg.length; return seq;
 }
 // The carried load (WS5): a tied grain sack over the shoulder, a chest or a
 // slat crate held in front, chosen by the content's carry id.
 const cargo = new T.Group(); cargo.visible = false; cargo.userData.keep = true; player.add(cargo);
 const loads = {};
 {
  const k = new Mesher(901); k.push(0, 1.02, -.24, 0, -.35, 1.35); grainSack(k, {s: .9, mark: true}); k.pop();
  loads.sack = k.build('Carried sack');
  const c = new Mesher(902); c.push(0, .62, .34, 0, .08, 0); c.push(0, 0, 0, 0, 0, 0); chest(c, 0, -.28, 0, 0); c.pop(); c.pop();
  loads.chest = c.build('Carried trunk'); loads.chest.scale.setScalar(.72);
  const b = new Mesher(903); slatCrate(b, 0, .62, .36, 0); loads.crate = b.build('Carried crate');
  // Polish 7 (blind playtest 6: "a white patch on the player's back"): the carried load stood between the
  // camera and the body, so the see-through silhouette (core/sight.js, drawn where something hides the
  // player) lit up the back through the sack. The load is drawn after the silhouette (a later render
  // order in the transparent pass, fully opaque), so it no longer counts as scenery in front of the body.
  for (const g of Object.values(loads)) {g.visible = false; g.traverse(m => {if (m.isMesh) {m.castShadow = true; m.material = m.material.clone(); m.material.transparent = true; m.material.opacity = 1; m.renderOrder = 30}}); cargo.add(g)}
 }
 const loadKind = id => /trunk|chest/i.test(id) ? 'chest' : /crate|slat/i.test(id) ? 'crate' : 'sack';
 // An owned actor belongs to a location group; after the location is dropped
 // and rebuilt the old object is detached, so ask the location again.
 const attached = o => {for (let p = o; p; p = p.parent) if (p === scene) return true; return false};
 function figureFor(a, enemy) {
  if (enemy) {const o = creature(a.id); o.userData.flashable = true; return o}
  if (a.kind === 'flock') return creature('goose');
  if (a.kind === 'npc' || a.kind === 'keeper') return 'person';
  // Foundation pseudo-entities with no location object (.work/sys/contract.md):
  // a bank's strongbox on a counting table, a deposit chest, a recovery pack.
  if (a.kind === 'bank' || a.kind === 'pack') {
   const k = new Mesher(a.id.length * 7 + 3);
   if (a.kind === 'pack') bundle(k, 0, 0, 0, .4, {tone: 0x9a7448, s: .9});
   else if (/chest/.test(a.id)) chest(k, 0, 0, 0, 0);
   else {table(k, 0, 0, 0, 0, {len: 1.6}); chest(k, -.3, .78, 0, 0, 0x6e3c26); crate(k, .5, .78, 0, .4, .3, .35, .2)}
   const g = k.build(a.kind === 'pack' ? 'Recovery pack' : 'Bank: ' + a.name); return g;
  }
  return null;
 }
 // Polish 7 (blind playtest 6: "Maelin teleports to the footing"): a person who comes to a new stand
 // while the player is near walks the last stretch in (an offset from the stand to where she starts),
 // as RuneScape's NPCs walk on in a quest's scripted moments. Not on joining: only after the view settled.
 const ARRIVE = {maelin_footing: [-8, -.4]}, arrivals = new Map(); let views = 0;
 function place(a, o) {
  if (o && !o.parent) {o.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true}); scene.add(o)}
  actors.set(a.id, o);
  if (o && !o.userData.owned) {
   const p = pos(a.id, a); o.position.set(p.x, seat(p.x, p.z), p.z);
   const off = ARRIVE[a.id];
   if (off && views > 40 && Math.hypot(p.x - me.x, p.z - me.z) < 30) arrivals.set(a.id, {t0: now, x: p.x + off[0], z: p.z + off[1], hx: p.x, hz: p.z});
  }
 }
 const enemyOf = id => near.find(a => a.id === id && a.kind === 'enemy');
 function update() {
  views++;
  cargo.visible = !!j.carry; if (j.carry) {const kind = loadKind(j.carry); for (const [n, g] of Object.entries(loads)) g.visible = n === kind}
  for (const o of actors.values()) if (o?.userData.motion) o.userData.motion.keep = false;   // set again below for corpses still listed
  // Owned actors (a location's authored poses) only hide when their target is near but absent.
  for (const o of actors.values()) if (o && (!o.userData.owned || o.position.distanceTo(player.position) < 22) && !(o.userData.motion?.defeat >= 0)) o.visible = false;
  for (const a of near) {
   const enemy = a.kind === 'enemy';
   let o = actors.get(a.id);
   if (o && o.userData.owned && !attached(o)) {actors.delete(a.id); o = undefined}
   if (!actors.has(a.id) && !builds.some(b => b.a.id === a.id)) {
    let made = ctx.actorFor?.(a);
    if (made === undefined) made = figureFor(a, enemy);
    if (made === 'person') builds.push({a, fn: () => make('person', a.name.charCodeAt(0) % 11 + 1, a.name)});
    else place(a, made);
   }
   o = actors.get(a.id);
   if (o) {
    // WS5: a corpse with a harvest left on it (host `dead`) lies where it fell until taken.
    if (a.dead) {if (!(o.userData.motion?.defeat >= 0)) anim.defeat(o, now - 1); o.userData.motion.keep = true}
    else if (o.userData.motion?.defeat >= 0) anim.revive(o);
    o.visible = true;
   }
  }
  for (const fn of listeners) fn(j, near, view);
 }
 // Where an id is now on the host (latest sample), for logic rather than drawing.
 function pos(id, a) {
  if (id === 'me') return me;
  const e = live.get(id); if (e) return e;
  const w = walkers.get(id); if (w) return w;
  const l = tracks.get(id)?.last; if (l) return {x: l[1], z: l[2]};
  return a || {x: 0, z: 0};
 }
 // The 3D object standing for a combatant reference from `hits` (target id or player key).
 function holder(ref) {
  if (ref === me.key || ref === 'me') return {o: player, id: 'me', mine: true};
  if (typeof ref === 'number') {const p = peers.get(ref); return p?.o ? {o: p.o, id: 'peer ' + ref} : null}
  const o = actors.get(ref); return o ? {o, id: ref, enemy: true} : null;
 }
 function hitEvents(list) {
  for (const [src, dst, amount, kind] of list) {
   const S = holder(src), D = holder(dst);
   if (S) fought.set(S.id, now);
   if (D) fought.set(D.id, now);
   // The attacker's swing starts as the host resolves the hit; the splat,
   // recoil and sound land on the blow (0.18 s into a swing, 0.15 s into a lunge).
   let land = .18;
   if (S?.mine) anim.strike(player, now);
   else if (S?.enemy) {anim.lunge(S.o, now); land = .15}
   else if (S) anim.strike(S.o, now);
   const data = {src, dst, amount, miss: kind === 'miss' || !amount, o: D?.o, id: D?.id, me: !!D?.mine, mine: !!S?.mine, a: D?.enemy ? enemyOf(D.id) : null};
   blows.push({at: now + land, data, D});
   for (const fn of hitListeners) fn(data);
  }
 }
 // Cues from the difference between this view and the last.
 function diff() {
  const ids = new Set();
  for (const a of near) {
   if (a.kind !== 'enemy') continue;
   ids.add(a.id);
   const was = seen.get(a.id), o = actors.get(a.id), p = pos(a.id, a);
   const close = Math.hypot(p.x - me.x, p.z - me.z) < 2.4;
   if (was) {
    if (!ws2 && a.hp < was.hp) {
     cue('hit', {a, amount: was.hp - a.hp, o, mine: close});
     if (o) anim.hurt(o, now);
     if (close) anim.strike(player, now - .2);
    }
    if (a.wind > 0 && !(was.wind > 0)) {was.max = a.wind; cue('windup', {a, o})}
   }
   seen.set(a.id, {hp: a.hp, top: max(was?.top || 0, a.hp, a.max || 0), wind: a.wind, max: a.wind > 0 ? max(was?.max || 0, a.wind) : 0, a, fought: (was?.fought || a.hp < (was?.hp ?? a.hp)) || close || fought.has(a.id)});
  }
  for (const [id, was] of seen) if (!ids.has(id)) {
   seen.delete(id);
   const o = actors.get(id), p = pos(id, was.a);
   // Out of view after a fight at hand: defeated (an enemy walking home stays in `en`).
   if (was.fought && o && (!ws2 || now - (fought.get(id) ?? -99) < 4) && Math.hypot(p.x - me.x, p.z - me.z) < 14) {anim.defeat(o, now); o.visible = true; cue('defeat', {a: was.a, o})}
  }
  const hp = me.hp ?? j.hp;
  if (prevHp !== null && hp !== prevHp) {
   if (hp < prevHp) {if (!ws2) {anim.hurt(player, now); cue('hurt', {amount: prevHp - hp})}}
   else cue('heal', {amount: hp - prevHp});
  }
  prevHp = hp;
  const stage = j.title + '|' + j.stage, done = (j.done || []).length;
  if (prevStage !== null && (stage !== prevStage || done > prevDone)) cue('progress', {title: j.title, stage: j.stage});
  prevStage = stage; prevDone = done;
 }
 // GLB bodies (?body=glb): partners rigged before the files finished loading are re-dressed.
 if (glbBodies()) preloadBodies().then(() => {for (const [k, r] of rigs) if (looks.get(k) && !r.userData.body) dress(r, looks.get(k), L())});
 function peerLook(k, name, look, held) {
  names.set(k, name); wields.set(k, held || '');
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
  // Host time of this frame, and the receive offset (lower envelope, slowly
  // relaxing) that maps it onto this client's clock.
  if (f.t !== undefined) {
   hostTime = f.t * TICK;
   const est = clock() - hostTime;
   offset = offset === null || est < offset || est - offset > 1 ? est : offset + (est - offset) * .01;
  }
  if (f.me !== undefined) {
   const nx = f.x / 100, nz = f.z / 100;
   if (me.ready && Math.hypot(nx - me.x, nz - me.z) > 6) emit('jump', {from: [me.x, me.z], to: [nx, nz], hp: me.hp, hpMax: me.hpMax});
   me.x = nx; me.z = nz; me.key = f.me;
   if (!me.ready) tr('me').push(hostTime, me.x, me.z);
   me.ready = true;
  }
  const wasWait = me.wait;
  me.moving = !!f.m; me.wait = f.w || 0; me.rise = f.r || 0; me.tick = f.t;
  if (f.e !== undefined) me.energy = f.e;
  if (f.rn !== undefined) {me.run = !!f.rn; ws2 = true}
  if (f.hp !== undefined) {me.hp = f.hp[0]; me.hpMax = f.hp[1]; ws2 = true}
  // Milestones, in order: levels before the combat level they may raise.
  // WS4: `cs` a cutscene to play (Host/Lessons.cs), once.
  for (const k of ['xp', 'lv', 'cl', 'qc', 'dd', 'cs']) if (f[k] !== undefined) {if (k === 'cl') me.cl = f.cl; emit(k, f[k])}
  if (f.dst !== undefined) me.dst = f.dst && f.dst.length ? {x: f.dst[0] / 100, z: f.dst[1] / 100} : null;
  if (me.ready) tr('me').push(hostTime, me.x, me.z);
  if (me.wait > 0 && !(wasWait > 0)) {waitMax = me.wait; cue('start', {label: j?.activity})}
  if (me.wait > waitMax) waitMax = me.wait;
  if (!me.wait && wasWait > 0) cue(wasWait <= 2 ? 'done' : 'stopped', {});
  let changed = false;
  for (const [k, name, look, held] of f.pl || []) peerLook(k, name, look, held);
  if (f.f) {
   fulls++;
   const keep = new Set((f.p || []).map(q => q[0]));
   for (const [k, p] of peers) if (!keep.has(k)) {if (p.o) {p.o.visible = false; scene.remove(p.o)} peers.delete(k); tracks.delete('peer ' + k); changed = true}
  }
  for (const [k, x, z] of f.p || []) {
   let p = peers.get(k);
   if (!p) {
    p = {o: null, x: x / 100, z: z / 100, key: k}; peers.set(k, p); changed = true;
    if (rigs.has(k)) {p.o = rig(k); scene.add(p.o); p.o.position.set(p.x, seat(p.x, p.z), p.z)}
    else builds.push({peer: p, a: {id: 'peer ' + k}, fn: () => rig(k)});
   }
   p.x = x / 100; p.z = z / 100; if (p.o) p.o.visible = true;
   tr('peer ' + k).push(hostTime, p.x, p.z);
  }
  for (const k of f.g || []) {const p = peers.get(k); if (p) {if (p.o) scene.remove(p.o); peers.delete(k); tracks.delete('peer ' + k); changed = true}}
  for (const [id, x, z, hp, mx, state, tgt] of f.en || []) {
   ws2 = true;
   const e = {x: x / 100, z: z / 100, hp, max: mx, state, tgt}; live.set(id, e); tr(id).push(hostTime, e.x, e.z);
   if (state === 1) fought.set(id, max(fought.get(id) ?? -9, now - 5));
  }
  for (const id of f.eg || []) live.delete(id);
  // A roaming person's first live point replaces the post the view listed (no glide from the post).
  for (const [id, x, z] of f.np || []) {const w = {x: x / 100, z: z / 100}; if (!walkers.has(id)) tr(id).s.length = 0; walkers.set(id, w); tr(id).push(hostTime, w.x, w.z)}
  for (const id of f.ng || []) walkers.delete(id);
  if (f.v) {
   view = JSON.parse(f.v); j = view.journal; near = view.near;
   if (view.me?.energy !== undefined && me.energy === undefined) me.energy = view.me.energy;
   if (view.me?.run !== undefined && me.run === undefined) me.run = !!view.me.run;
   for (const a of near) if (a.kind !== 'area' && a.kind !== 'recovery' && !(a.kind === 'enemy' && live.has(a.id)) && !walkers.has(a.id)) tr(a.id).push(hostTime, a.x, a.z);
  }
  if (!j) return;
  if (f.hits?.length) {ws2 = true; hitEvents(f.hits)}
  if (f.v) diff();
  if (f.v || changed) update();
 };
 // The nearest enemy in view: its reach ring shows within 8 m, its windup
 // telegraph whenever it is winding up on this player.
 function threat() {
  let best = null, bd = 8;
  // Polish 5 (r2_43..53): a slain boar still listed for its harvest kept the reach ring and
  // "In combat" until the crossing. A corpse is never a threat.
  for (const a of near) if (a.kind === 'enemy' && !a.dead) {
   const p = pos(a.id, a), d = Math.hypot(p.x - me.x, p.z - me.z), mine = live.get(a.id)?.tgt === me.key;
   if (live.get(a.id)?.state === 2) continue;      // walking home
   if (d < bd || a.wind > 0 && d < 12 && (mine || !ws2)) {bd = d; best = a}
  }
  if (!best) return null;
  const s = seen.get(best.id), o = actors.get(best.id), p = pos(best.id, best), d = Math.hypot(p.x - me.x, p.z - me.z);
  return {a: best, x: o?.position.x ?? p.x, z: o?.position.z ?? p.z, wind: best.wind || 0, frac: best.wind > 0 && s?.max ? 1 - (best.wind - 1) / s.max : 0, close: d <= 1.85, radius: 1.48};
 }
 socket.onclose = () => {open = false; for (const fn of listeners) fn(j, near, view, 'closed')};
 // Presented position: the track at the delayed host time; heading follows
 // motion and turns at a bounded rate.
 const at = {x: 0, z: 0};
 function pose(o, id, t, dt, face) {
  const p = o.position;
  if (!tracks.get(id)?.at(t, at)) return false;
  const dx = at.x - p.x, dz = at.z - p.z, d = Math.hypot(dx, dz);
  p.x = at.x; p.z = at.z; p.y = seat(p.x, p.z);
  let want = d > .004 && d < 3 ? Math.atan2(dx, dz) : face;
  if (want !== undefined) {
   let delta = want - o.rotation.y; delta = Math.atan2(Math.sin(delta), Math.cos(delta));
   o.rotation.y += delta * Math.min(1, dt * 12);
  }
  return true;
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
 const renderTime = () => offset === null ? hostTime : clock() - offset - DELAY;
 return {
  get combat() {return !!threat()?.close}, get threat() {return j ? threat() : null},
  get state() {return {me, j, near, sent, received, frames, fulls, peers: [...peers.values()].map(p => ({key: p.key, x: p.x, z: p.z}))}},
  get journal() {return j}, get view() {return view}, get cat() {return cat}, get open() {return open},
  get ws2() {return ws2},
  me, send, options, onView: fn => listeners.add(fn), onEvent: fn => eventListeners.add(fn), onCatalogue: fn => {catListeners.add(fn); if (cat) fn(cat)}, onHit: fn => hitListeners.add(fn),
  get channel() {return me.wait > 0 && j ? {label: j.activity, frac: waitMax ? 1 - (me.wait - 1) / waitMax : 0} : null},
  // The figure that stands for a target id (dialogue heads), or for this player.
  figure(id) {if (id === 'me' || id === 'player') return player; const o = actors.get(id); return o && o.visible && attached(o) ? o : null},
  peerName: k => names.get(k) || '',
  // Combatants to mark with a health bar: enemies hurt or fighting, and
  // players within six seconds of a hit. [{id, o, hp, max, height}]
  combatants() {
   const out = [], recent = id => now - (fought.get(id) ?? -99) < 6;
   for (const a of near) if (a.kind === 'enemy') {
    const o = actors.get(a.id), e = live.get(a.id), hp = e?.hp ?? a.hp, mx = e?.max ?? a.max ?? seen.get(a.id)?.top;
    if (!o?.visible || !attached(o) || a.dead || hp <= 0 || o.userData.motion?.defeat >= 0) continue;
    // Polish 6 (pt5: stacked and orphaned bars): only creatures near this player, each bar just over
    // its own body (a goose's is not a boar's), never one for a corpse.
    if (Math.hypot(a.x - me.x, a.z - me.z) > 14) continue;
    if (o.userData.barH == null) {const b = new T.Box3().setFromObject(o); o.userData.barH = Number.isFinite(b.max.y) ? Math.min(1.6, Math.max(.5, b.max.y - o.position.y + .3)) : 1.25}
    if ((mx && hp < mx) || e?.state === 1 || recent(a.id)) out.push({id: a.id, o, hp, max: mx, height: o.userData.barH});
   }
   const fighting = !!view?.me?.fighting;
   const hp = me.hp ?? j?.hp;
   if (hp != null && (recent('me') || fighting)) out.push({id: 'me', o: player, hp, max: me.hpMax ?? max(hp, view?.me?.hpMax || 0), height: 2.02});
   return out;
  },
  // Things under the cursor: everything in view with an option, and other players.
  // Each has a pick cylinder (radius r, height) at its presented position: a
  // figure where it is drawn now, a roaming person where the host has them,
  // never a stale post. Creatures that are not drawn (falling, not built) are left out.
  pickables() {
   const out = [];
   if (!j) return out;
   for (const a of near) {
    if (a.kind === 'area' || a.kind === 'recovery') continue;
    const enemy = a.kind === 'enemy', opts = options(a);
    if (!opts.length) continue;
    const o = actors.get(a.id), drawn = o && o.visible && !o.userData.owned && attached(o);
    if ((enemy || a.kind === 'flock') && o && !o.userData.owned && (!o.visible || o.userData.motion?.defeat >= 0 && !a.dead)) continue;
    let p = drawn ? o.position : walkers.get(a.id) || live.get(a.id) || a;
    // WS5d: a location's own figure (swimmers, the ferryman) is picked where it is drawn.
    if (!drawn && o && o.visible && o.userData.owned && attached(o)) {const w = o.getWorldPosition(pickTmp); if (Math.hypot(w.x - a.x, w.z - a.z) < 30) p = {x: w.x, z: w.z}}
    const [r, height] = PICK[a.kind] || PICK.thing;
    out.push({a, id: a.id, x: p.x, z: p.z, enemy, kind: a.kind, name: a.name, lvl: a.lvl ?? cat?.targets?.[a.id]?.lvl, opts, height, r: cat?.targets?.[a.id]?.pick || r});
   }
   for (const p of peers.values()) if (p.o?.visible) {
    const nm = names.get(p.key) || 'Traveller';
    out.push({a: {id: 'peer ' + p.key, name: nm, kind: 'peer'}, id: 'peer ' + p.key, x: p.o.position.x, z: p.o.position.z, kind: 'peer', name: nm, opts: [{o: 'Examine', op: 'examine-local', key: 'peer ' + p.key}], height: 1.9, r: .5, peer: true});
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
   for (let i = blows.length - 1; i >= 0; i--) if (t >= blows[i].at) {
    const {data, D} = blows[i]; blows.splice(i, 1);
    if (D && !data.miss) anim.hurt(D.o, t);
    cue('splat', data);
   }
   if (!me.ready) return;
   setFocus(player.position);
   if ((dx || dz) && t - lastMove > .16) {lastMove = t; send('move', '', me.x + dx * 1.35, me.z + dz * 1.35)}
   const rt = renderTime();
   const danger = threat(), drawnMoving = speedOf(player) > .35;
   const face = danger?.close && !drawnMoving ? Math.atan2(danger.x - player.position.x, danger.z - player.position.z) : undefined;
   pose(player, 'me', rt, dt, face);
   // Polish 6 (pt5: the player stood inside the seated post, the fire and the trunk): a player who
   // stops on a solid prop the host's walk grid does not know is drawn just clear of it.
   if (!drawnMoving) {const so = ctx.standOff?.(player.position.x, player.position.z); if (so) {player.position.x = so[0]; player.position.z = so[1]; player.position.y = seat(so[0], so[1])}}
   // Polish 7 (pt6: the player clipped into Hollis, Maelin and the people at the fire): a stopped
   // player is drawn at least 0.75 m from anyone standing, as RuneScape's people never share a tile.
   if (!drawnMoving) for (const a of near) {
    if (a.kind !== 'npc' && a.kind !== 'keeper') continue;
    const o = actors.get(a.id), p = o?.visible && attached(o) ? o.position : walkers.get(a.id) || a;
    const dx = player.position.x - p.x, dz = player.position.z - p.z, d = Math.hypot(dx, dz), R = .75;
    if (d < R && d > .001) {player.position.x = p.x + dx / d * R; player.position.z = p.z + dz / d * R; player.position.y = seat(player.position.x, player.position.z)}
   }
   anim.figure(player, t, dt, {channel: me.wait > 0, guard: !!danger?.close && !drawnMoving});
   // Art pass B5: the main-hand item in the fist (this player from the view, peers from pl).
   wield(player, view?.gear?.main_hand?.id);
   player.userData.body?.equip(view?.gear);   // worn pieces a GLB body has fitted (the hide jerkin)
   for (const p of peers.values()) if (p.o) {pose(p.o, 'peer ' + p.key, rt, dt); anim.figure(p.o, t, dt); wield(p.o, wields.get(p.key))}
   for (const a of near) {
    const o = actors.get(a.id); if (!o) continue;
    if (a.kind === 'enemy') {
     if (!(o.userData.motion?.defeat >= 0)) {
      // Face the fight when standing; face the way it walks when roaming, chasing or going home.
      const e = live.get(a.id), tgt = e?.tgt === me.key ? player.position : e?.tgt ? peers.get(e.tgt)?.o?.position : !ws2 ? player.position : null;
      const still = speedOf(o) < .3, f = still && tgt ? Math.atan2(tgt.x - o.position.x, tgt.z - o.position.z) : undefined;
      pose(o, a.id, rt, dt, f);
      // Polish 6 (pt5: geese and the boar stood inside the player): a creature is drawn no closer
      // than its body allows; RuneScape's NPCs fight from the next tile, never inside the player.
      const sx = o.position.x - player.position.x, sz = o.position.z - player.position.z, sd = Math.hypot(sx, sz), keep = /boar/.test(a.id) ? .95 : .7;
      if (sd < keep) {const ux = sd > .01 ? sx / sd : Math.sin(o.rotation.y + Math.PI), uz = sd > .01 ? sz / sd : Math.cos(o.rotation.y + Math.PI); o.position.x = player.position.x + ux * keep; o.position.z = player.position.z + uz * keep; o.position.y = seat(o.position.x, o.position.z)}
     }
     anim.creature(o, t, dt, {wind: a.wind, facing: o.rotation.y, events: ws2});
    } else if (!o.userData.owned && o.visible) {
     // A person who has stopped beside this player turns to face them (talking, trading, passing).
     const dpx = player.position.x - o.position.x, dpz = player.position.z - o.position.z, close = dpx * dpx + dpz * dpz < 3.6 * 3.6;
     // A seated person keeps their authored facing (userData.face), e.g. Dace at the fire.
     pose(o, a.id, rt, dt, o.userData.face !== undefined ? o.userData.face : close && speedOf(o) < .3 ? Math.atan2(dpx, dpz) : undefined);
     const ar = arrivals.get(a.id);
     if (ar) {
      const k = Math.min(1, (t - ar.t0) / 6.5), x = ar.x + (ar.hx - ar.x) * k, z = ar.z + (ar.hz - ar.z) * k;
      o.position.set(x, seat(x, z), z); if (k < 1) o.rotation.y = Math.atan2(ar.hx - ar.x, ar.hz - ar.z); else arrivals.delete(a.id);
      if (!o.userData.tick) anim.figure(o, t, dt);
     }
     if (o.userData.tick) anim.figure(o, t, dt);
    }
   }
   // Defeat falls continue after the enemy has left the view.
   for (const [id, o] of actors) if (o?.userData.motion?.defeat >= 0 && o.visible && !near.some(a => a.id === id)) anim.creature(o, t, dt);
  }
 };
}
const speedOf = o => anim.speed(o);
