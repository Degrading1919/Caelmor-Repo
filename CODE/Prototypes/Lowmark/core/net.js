// Presentation of the authoritative host. No position prediction and no inferred
// quest transitions. Frames are deltas (see Host.cs Link.Frame): centimetre
// positions, peers only when they enter, move or leave, a full refresh every
// 5 s, and the journal view only when it changes.
//
// Presentation cues are derived here from consecutive server views only: enemy
// health drops (hit), player health changes (hurt, heal), windup starts, enemies
// leaving the view after a fight (defeat), channel start and end, journal stage
// changes. They drive core/anim.js, core/feedback.js and core/audio.js through
// ctx.cue(name, data); none of them feeds back into gameplay.
import * as T from 'three';
import {creature} from '../kit/creatures.js';
import * as anim from './anim.js';

const $ = id => document.getElementById(id), max = Math.max;
function button(parent, label, fn) {const b = document.createElement('button'); b.textContent = label; b.onclick = fn; parent.append(b); return b}

// ctx: {scene, player, seat, make, cam, follow, actorFor(a) -> Object3D|null|undefined, cue(name, data)}
export function connect(ctx) {
 const {scene, player, seat, make, cam, follow} = ctx;
 const cue = (name, data) => ctx.cue?.(name, data);
 const nav = document.querySelector('nav'); nav.id = 'liveNav';
 $('hud').insertAdjacentHTML('beforeend', '<section id="book" aria-label="Journal"><div id="quest" aria-live="polite"></div><div id="pack" hidden></div><div id="choices" role="list"></div></section><div id="bar" role="status">Connecting…</div><div id="speech" aria-live="polite">Waiting for the crossing keeper…</div>');
 const socket = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/live');
 // Figures are built at most one per frame (a figure costs ~4 ms), so a crowd
 // or a group of travellers entering view never stalls a frame.
 const builds = [];
 // Peer rigs are kept by key and reused when a player re-enters interest range,
 // so walking past the same people does not build new geometry each time.
 // The cache holds the 48 most recent; older rigs release their buffers.
 const rigs = new Map();
 const rig = k => {
  let o = rigs.get(k);
  if (o) rigs.delete(k); else o = make('player', k + 5);
  rigs.set(k, o);
  if (rigs.size > 48) for (const [old, r] of rigs) {if ([...peers.values()].some(p => p.o === r)) continue; r.traverse(m => m.geometry?.dispose()); rigs.delete(old); break}
  return o;
 };
 let seq = 0, j = null, near = [], lastMove = 0, lastMenu = '', sent = 0, received = 0, frames = 0, fulls = 0;
 const me = {x: 0, z: 0, key: -1, moving: false, wait: 0, rise: 0, ready: false};
 const peers = new Map(), actors = new Map(), tags = [], point = new T.Vector3();
 const listeners = new Set();
 // Previous view, for cues.
 const seen = new Map();          // enemy id -> {hp, wind, max, a, at}
 let prevHp = null, prevStage = null, prevDone = 0, prevNotice = '', waitMax = 0, now = 0;
 function send(op, key = '', x = 0, z = 0) {
  if (socket.readyState !== 1) return;
  if (op !== 'save' && op !== 'sprint') follow();
  const msg = JSON.stringify({n: ++seq, op, key, x, z}); socket.send(msg); sent += msg.length; return seq;
 }
 const journal = button(nav, 'Journal', () => {const open = $('book').classList.toggle('expanded'); journal.textContent = open ? 'Nearby' : 'Journal'; journal.setAttribute('aria-expanded', open); $('book').scrollTop = 0; if (open) $('choices').querySelector('button')?.focus()});
 button(nav, 'Pack', () => {$('book').hidden = false; $('pack').hidden = !$('pack').hidden});
 button(nav, 'Save', () => send('save')); button(nav, 'Stop', () => send('cancel'));
 const cargo = new T.Mesh(new T.SphereGeometry(.29, 12, 9), new T.MeshStandardMaterial({color: 0xb9975c}));
 cargo.scale.set(.9, 1.45, .75); cargo.position.set(0, 1.18, -.31); cargo.visible = false; player.add(cargo);
 function choose(a) {
  const act = j?.menu.find(m => m.target === a.id);
  if (a.kind === 'enemy') {send('attack', a.id); return true}
  if (!act) return false;
  if (!$('book').classList.contains('expanded')) journal.click();
  $('choices').querySelector('[data-key="' + act.key + '"]')?.focus();
  return true;
 }
 function tag(label, o, style, click) {const b = button($('hud'), label, click); b.className = 'tag ' + style; b.hidden = true; b.tabIndex = -1; tags.push({b, o})}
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
  const state = JSON.stringify([j.menu, j.stage, j.bag, j.title]);
  if (state !== lastMenu) {
   lastMenu = state;
   $('quest').replaceChildren();
   const cap = document.createElement('small'); cap.textContent = j.title + '  ·  ' + j.stage;
   $('quest').append(cap, j.objective); $('choices').replaceChildren(); $('pack').replaceChildren('Inventory');
   for (const it of j.bag) {
    const name = it.name + ' × ' + it.count;
    if (it.heal) button($('pack'), 'Eat · ' + name, () => send('eat', it.id));
    else $('pack').append(document.createElement('br'), name);
   }
   if (!j.bag.length) $('pack').append(' · Empty');
   for (const a of j.menu) {const b = button($('choices'), a.label, () => send(a.op, a.key)); b.dataset.key = a.key; b.setAttribute('role', 'listitem'); const who = document.createElement('span'); who.textContent = a.name; b.prepend(who)}
  }
  $('speech').textContent = j.notice || j.text;
  cargo.visible = !!j.carry;
  for (const {b} of tags) b.remove(); tags.length = 0;
  // Owned actors (a location's authored poses) only hide when their target is near but absent.
  for (const o of actors.values()) if (o && (!o.userData.owned || o.position.distanceTo(player.position) < 22) && !(o.userData.motion?.defeat >= 0)) o.visible = false;
  for (const a of near) {
   const act = j.menu.find(m => m.target === a.id), enemy = a.kind === 'enemy';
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
   if ((act || enemy) && Math.hypot(a.x - me.x, a.z - me.z) < (enemy ? 11 : 6)) tag(a.name + (enemy ? ' · ' + a.hp + (a.wind ? ' !' : '') : ''), a, enemy ? 'enemy' : '', () => choose(a));
  }
  for (const [k, p] of peers) if (p.o?.visible) tag('Traveller ' + k, p, 'peer', () => {});
  for (const fn of listeners) fn(j, near);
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
  if (j.notice && j.notice !== prevNotice) cue('notice', {text: j.notice});
  prevNotice = j.notice || '';
 }
 socket.onmessage = e => {
  received += e.data.length; frames++;
  const f = JSON.parse(e.data);
  if (f.me !== undefined) {me.x = f.x / 100; me.z = f.z / 100; me.key = f.me; me.ready = true}
  const wasWait = me.wait;
  me.moving = !!f.m; me.wait = f.w || 0; me.rise = f.r || 0; me.tick = f.t;
  if (me.wait > 0 && !(wasWait > 0)) {waitMax = me.wait; cue('start', {label: j?.activity})}
  if (me.wait > waitMax) waitMax = me.wait;
  if (!me.wait && wasWait > 0) cue(wasWait <= 2 ? 'done' : 'stopped', {});
  let changed = false;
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
  if (f.v) {const data = JSON.parse(f.v); j = data.journal; near = data.near}
  if (!j) return;
  if (f.v) diff();
  if (f.v || changed) update();
  const local = new Set(near.filter(a => Math.hypot(me.x - a.x, me.z - a.z) < 6).map(a => a.id));
  for (const [i, b] of Array.from($('choices').children).entries()) b.classList.toggle('local', local.has(j.menu[i]?.target));
  const danger = threat();
  $('bar').textContent = 'Life ' + j.hp + '   ·   ' + (me.wait ? j.activity + ' ' + (me.wait / 10).toFixed(1) + 's' : me.moving ? 'Travelling' : danger?.close ? 'In reach · ' + danger.a.name + ' ' + danger.a.hp : j.carry || 'At rest') + '   ·   ' + [...peers.values()].filter(p => p.o).length + ' nearby' + (j.saved ? '   ·   Saved ' + j.saved : '');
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
 socket.onclose = () => {$('bar').textContent = 'Disconnected'; $('speech').textContent = 'Connection closed. Close duplicate tabs and reload to restore your last checkpoint.'};
 function pose(o, a, t, dt) {
  const p = o.position, dx = a.x - p.x, dz = a.z - p.z, d = Math.hypot(dx, dz), k = d > 3 ? 1 : 1 - Math.exp(-dt * 17);
  p.x += k * dx; p.z += k * dz; p.y = seat(p.x, p.z);
  if (d > .04) o.rotation.y = Math.atan2(dx, dz);
 }
 return {
  get combat() {return !!threat()?.close}, get threat() {return j ? threat() : null},
  get state() {return {me, j, near, sent, received, frames, fulls, peers: [...peers.values()].map(p => ({key: p.key, x: p.x, z: p.z}))}},
  get journal() {return j}, me, send, choose, onView: fn => listeners.add(fn),
  get channel() {return me.wait > 0 && j ? {label: j.activity, frac: waitMax ? 1 - (me.wait - 1) / waitMax : 0} : null},
  // Things under the cursor can be chosen: enemies, and people or props the journal offers.
  pickables() {
   const out = [];
   if (!j) return out;
   for (const a of near) {
    const enemy = a.kind === 'enemy', act = j.menu.some(m => m.target === a.id);
    if (!enemy && !act) continue;
    const o = actors.get(a.id), x = o?.visible && !o.userData.owned ? o.position.x : a.x, z = o?.visible && !o.userData.owned ? o.position.z : a.z;
    out.push({a, x, z, enemy, height: enemy ? 1.1 : a.kind === 'npc' ? 1.85 : 1.2, tag: tags.find(t => t.o === a)?.b});
   }
   return out;
  },
  // E: the first offered action near the player (production InteractNearest).
  interactNearest() {$('choices').querySelector('button.local')?.click()},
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
  },
  labels() {
   const used = [];
   for (const tg of tags) {
    const {b, o: a} = tg;
    if (!a || Math.hypot(a.x - me.x, a.z - me.z) > 10) {b.hidden = true; continue}
    point.set(a.x, seat(a.x, a.z) + (a.kind === 'enemy' ? 1.22 : 2.06), a.z).project(cam);
    let x = (point.x + 1) * innerWidth / 2, y = (1 - point.y) * innerHeight / 2;
    if (a.kind === 'enemy' && Math.abs(x - innerWidth * .5) < 80) y -= 62;
    for (let i = 0; i < 5 && used.some(p => Math.abs(p.x - x) < 126 && Math.abs(p.y - y) < 28); i++) y -= 29;
    b.hidden = x < Math.max(330, innerWidth * .23 + 80) || y < 115 && x > innerWidth - 520 || point.z > 1 || point.z < 0 || x < 50 || x > innerWidth - 50 || y < 40 || y > innerHeight - 45;
    if (!b.hidden) {used.push({x, y}); b.style.left = x + 'px'; b.style.top = y + 'px'}
   }
  }
 };
}
