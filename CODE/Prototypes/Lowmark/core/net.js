// Presentation of the authoritative host. No position prediction and no inferred
// quest transitions. Frames are deltas (see Host.cs Link.Frame): centimetre
// positions, peers only when they enter, move or leave, a full refresh every
// 5 s, and the journal view only when it changes.
import * as T from 'three';
import {creature} from '../kit/creatures.js';

const $ = id => document.getElementById(id);
const css = document.createElement('style');
css.textContent = `
#book,#speech{position:absolute;pointer-events:auto;background:linear-gradient(120deg,#171f1efa,#252921e8);border:1px solid #a58a5f;box-shadow:0 4px 18px #12161248}
#book{left:22px;top:100px;width:clamp(235px,23vw,310px);max-height:calc(100% - 186px);overflow:auto;scrollbar-width:thin;scrollbar-color:#977c53 transparent}
#quest{line-height:1.26;padding:12px 14px;font-size:16px}#quest small{margin-bottom:7px}
#book button{display:block;text-align:left;width:100%;border-top:1px solid #ac976444;padding:8px 14px;font-size:14px}
#book button span{display:block;color:#d3b886;font:11px system-ui;margin-bottom:2px}
#speech{bottom:19px;left:56%;transform:translateX(-50%);padding:12px 19px;max-height:32vh;overflow:auto;line-height:1.38;font-size:15px;white-space:pre-line;width:min(630px,57%);text-align:center}
#tips{display:none}#book:not(.expanded) #choices button:not(.local){display:none}
#book:not(.expanded) #choices button.local:nth-child(n+4 of .local){display:none}
#book:not(.expanded){max-height:47vh}#book:not(.expanded)::after{content:'Journal  ·  All actions & travel';display:block;padding:9px 14px;font:11px system-ui;color:#bca87c}
#choices button:focus{outline:1px solid #edc681;outline-offset:-2px}#info{bottom:33%;z-index:4}#list{z-index:5;max-height:76vh;overflow:auto}
#list small{padding:8px 16px 2px}
#bar{position:absolute;top:71px;right:22px;pointer-events:auto;background:#181f1de8;color:#ebd4a6;border:1px solid #ad9068;padding:7px 11px;font:12px system-ui}
#liveNav button{padding:11px}#pack{padding:12px 14px;background:#20241d}
.tag{position:absolute;transform:translate(-50%,-100%);white-space:nowrap;background:#141d1ccf;color:#f9e4b0;padding:4px 9px;border-radius:2px;font:13px Georgia;pointer-events:auto;border-bottom:1px solid #b29b6a}
.tag.peer{color:#bcf5e0;border-color:#6bb89b;pointer-events:none}.tag.enemy{color:#ffcfb0;border-color:#cc7356}
#hud header,#book,#speech,nav,#bar{z-index:2}#hud nav{z-index:3}#book[hidden]{display:none}
@media(max-width:850px){#book{left:7px;top:78px;max-height:56vh}#liveNav button{padding:8px 6px}#bar{right:8px;top:46px}#speech{font-size:13px;bottom:8px}}
`;
document.head.append(css);
function button(parent, label, fn) {const b = document.createElement('button'); b.textContent = label; b.onclick = fn; parent.append(b); return b}

// ctx: {scene, player, seat, make, cam, follow, actorFor(a) -> Object3D|null|undefined}
export function connect(ctx) {
 const {scene, player, seat, make, cam, follow} = ctx;
 const nav = document.querySelector('nav'); nav.id = 'liveNav';
 $('hud').insertAdjacentHTML('beforeend', '<section id="book"><div id="quest"></div><div id="pack" hidden></div><div id="choices"></div></section><div id="bar">Connecting…</div><div id="speech">Waiting for the crossing keeper…</div>');
 const socket = new WebSocket((location.protocol === 'https:' ? 'wss://' : 'ws://') + location.host + '/live');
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
 function send(op, key = '', x = 0, z = 0) {
  if (socket.readyState !== 1) return;
  if (op !== 'save' && op !== 'sprint') follow();
  const msg = JSON.stringify({n: ++seq, op, key, x, z}); socket.send(msg); sent += msg.length; return seq;
 }
 const journal = button(nav, 'Journal', () => {const open = $('book').classList.toggle('expanded'); journal.textContent = open ? 'Nearby' : 'Journal'; $('book').scrollTop = 0});
 button(nav, 'Pack', () => {$('book').hidden = false; $('pack').hidden = !$('pack').hidden});
 button(nav, 'Save', () => send('save')); button(nav, 'Stop', () => send('cancel'));
 const target = new T.Mesh(new T.RingGeometry(.53, .59, 42), new T.MeshBasicMaterial({color: 0xffb66b, side: T.DoubleSide, transparent: true, opacity: .87, depthTest: false}));
 target.rotation.x = -Math.PI / 2; target.renderOrder = 20; target.visible = false; scene.add(target);
 const cargo = new T.Mesh(new T.SphereGeometry(.29, 12, 9), new T.MeshStandardMaterial({color: 0xb9975c}));
 cargo.scale.set(.9, 1.45, .75); cargo.position.set(0, 1.18, -.31); cargo.visible = false; player.add(cargo);
 function tag(label, o, style, click) {const b = button($('hud'), label, click); b.className = 'tag ' + style; b.hidden = true; tags.push({b, o})}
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
   for (const a of j.menu) {const b = button($('choices'), a.label, () => send(a.op, a.key)); b.dataset.key = a.key; const who = document.createElement('span'); who.textContent = a.name; b.prepend(who)}
  }
  $('speech').textContent = j.notice || j.text;
  cargo.visible = !!j.carry;
  for (const {b} of tags) b.remove(); tags.length = 0;
  // Owned actors (a location's authored poses) only hide when their target is near but absent.
  for (const o of actors.values()) if (o && (!o.userData.owned || o.position.distanceTo(player.position) < 22)) o.visible = false;
  for (const a of near) {
   const act = j.menu.find(m => m.target === a.id), enemy = a.kind === 'enemy';
   if (!actors.has(a.id)) {
    let o = ctx.actorFor?.(a);
    if (o === undefined) o = enemy ? creature(a.id) : a.kind === 'flock' ? creature('goose') : a.kind === 'npc' ? make('person', a.name.charCodeAt(0) % 11 + 1) : null;
    if (o && !o.parent) {o.traverse(m => {if (m.isMesh) m.castShadow = m.receiveShadow = true}); scene.add(o)}
    actors.set(a.id, o);
    if (o && !o.userData.owned) o.position.set(a.x, seat(a.x, a.z), a.z);
   }
   const o = actors.get(a.id);
   if (o) {o.visible = true; if (!enemy && !o.userData.owned) o.position.set(a.x, seat(a.x, a.z), a.z)}
   if ((act || enemy) && Math.hypot(a.x - me.x, a.z - me.z) < (enemy ? 11 : 6)) tag(a.name + (enemy ? ' · ' + a.hp + (a.wind ? ' !' : '') : ''), a, enemy ? 'enemy' : '', () => {
    if (enemy) send('attack', a.id);
    else {if (!$('book').classList.contains('expanded')) journal.click(); $('choices').querySelector('[data-key="' + act.key + '"]')?.focus()}
   });
  }
  for (const [k, p] of peers) if (p.o.visible) tag('Traveller ' + k, p, 'peer', () => {});
  for (const fn of listeners) fn(j, near);
 }
 function pose(o, a, t, dt) {
  const p = o.position, dx = a.x - p.x, dz = a.z - p.z, d = Math.hypot(dx, dz), k = d > 3 ? 1 : 1 - Math.exp(-dt * 17);
  p.x += k * dx; p.z += k * dz; p.y = seat(p.x, p.z);
  if (d > .04) o.rotation.y = Math.atan2(dx, dz);
  o.userData.tick?.(t, d > .045);
 }
 socket.onmessage = e => {
  received += e.data.length; frames++;
  const f = JSON.parse(e.data);
  if (f.me !== undefined) {me.key = f.me; me.x = f.x / 100; me.z = f.z / 100; me.ready = true}
  me.moving = !!f.m; me.wait = f.w || 0; me.rise = f.r || 0; me.tick = f.t;
  let changed = false;
  if (f.f) {
   fulls++;
   const keep = new Set((f.p || []).map(q => q[0]));
   for (const [k, p] of peers) if (!keep.has(k)) {p.o.visible = false; peers.delete(k); scene.remove(p.o); changed = true}
  }
  for (const [k, x, z] of f.p || []) {
   let p = peers.get(k);
   if (!p) {const o = rig(k); scene.add(o); p = {o, x: x / 100, z: z / 100, key: k}; peers.set(k, p); o.position.set(p.x, seat(p.x, p.z), p.z); changed = true}
   p.x = x / 100; p.z = z / 100; p.o.visible = true;
  }
  for (const k of f.g || []) {const p = peers.get(k); if (p) {scene.remove(p.o); peers.delete(k); changed = true}}
  if (f.v) {const data = JSON.parse(f.v); j = data.journal; near = data.near}
  if (!j) return;
  if (f.v || changed) update();
  const local = new Set(near.filter(a => Math.hypot(me.x - a.x, me.z - a.z) < 6).map(a => a.id));
  for (const [i, b] of Array.from($('choices').children).entries()) b.classList.toggle('local', local.has(j.menu[i]?.target));
  const danger = near.filter(a => a.kind === 'enemy').sort((a, b) => Math.hypot(a.x - me.x, a.z - me.z) - Math.hypot(b.x - me.x, b.z - me.z))[0];
  target.visible = !!danger && Math.hypot(danger.x - me.x, danger.z - me.z) <= 1.85;
  if (target.visible) {target.position.set(danger.x, seat(danger.x, danger.z) + .04, danger.z); target.material.color.set(danger.wind ? 0xff4534 : 0xffb66b)}
  $('bar').textContent = 'Life ' + j.hp + '   ·   ' + (me.wait ? j.activity + ' ' + (me.wait / 10).toFixed(1) + 's' : me.moving ? 'Travelling' : target.visible ? 'In reach · ' + danger.name + ' ' + danger.hp : j.carry || 'At rest') + '   ·   ' + peers.size + ' nearby' + (j.saved ? '   ·   Saved ' + j.saved : '');
 };
 socket.onclose = () => {$('bar').textContent = 'Disconnected'; $('speech').textContent = 'Connection closed. Close duplicate tabs and reload to restore your last checkpoint.'};
 return {
  get combat() {return target.visible}, get state() {return {me, j, near, sent, received, frames, fulls, peers: [...peers.values()].map(p => ({key: p.key, x: p.x, z: p.z}))}},
  get journal() {return j}, me, send, onView: fn => listeners.add(fn),
  // E: the first offered action near the player (production InteractNearest).
  interactNearest() {$('choices').querySelector('button.local')?.click()},
  animate(t, dt, dx, dz) {
   if (!me.ready) return;
   if ((dx || dz) && t - lastMove > .16) {lastMove = t; send('move', '', me.x + dx * 1.35, me.z + dz * 1.35)}
   pose(player, me, t, dt);
   if (target.visible && !me.moving) player.rotation.y = Math.atan2(target.position.x - player.position.x, target.position.z - player.position.z);
   for (const p of peers.values()) pose(p.o, p, t, dt);
   for (const a of near) if (a.kind === 'enemy') {
    const o = actors.get(a.id); if (!o) continue;
    o.position.set(a.x, seat(a.x, a.z), a.z);
    o.rotation.y = Math.atan2(me.x - a.x, me.z - a.z); o.rotation.x = a.wind ? -.18 : Math.sin(t * 3) * .026;
   }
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
