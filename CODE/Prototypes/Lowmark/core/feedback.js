// Interaction feedback, presentation only. Everything shown here mirrors the
// authoritative state from core/net.js: the walk destination the player asked
// for, the people, props and enemies the journal offers, the channelled action's
// remaining ticks, health changes and enemy windup. One fixed set of meshes and
// a small pool of DOM elements, created once (no per-event geometry, material
// or texture), so nothing grows over a long session.
import * as T from 'three';

const {sin, min, max, hypot, PI} = Math;
const css = document.createElement('style');
css.textContent = `
#fx{position:absolute;inset:0;pointer-events:none;overflow:hidden;z-index:1}
.fxn{position:absolute;transform:translate(-50%,-50%);font:700 clamp(19px,2.3vh,32px) Georgia,serif;color:#ffe9c4;text-shadow:0 2px 3px #000c,0 0 8px #000a;opacity:0;white-space:nowrap}
.fxn.enemy{color:#ffd27a}.fxn.me{color:#ff8f78}.fxn.heal{color:#a8f0b8}
#fxring{position:absolute;width:clamp(46px,4.6vh,62px);height:clamp(46px,4.6vh,62px);transform:translate(-50%,-50%);display:none}
#fxring circle{fill:none;stroke-width:5}#fxring .bg{stroke:#11181599}#fxring .fg{stroke:#f2c77a;stroke-linecap:round;transition:stroke-dashoffset .1s linear}
#fxlabel{position:absolute;transform:translate(-50%,0);font:clamp(12px,1.25vh,15px) Georgia,serif;color:#f6e3bb;text-shadow:0 1px 3px #000;display:none;white-space:nowrap}
#fxhurt{position:absolute;inset:0;box-shadow:inset 0 0 14vh 2vh #a3221ccc;opacity:0}
#sprint{position:absolute;right:22px;bottom:19px;padding:7px 12px;font:12px system-ui;letter-spacing:.14em;text-transform:uppercase;color:#d8c39a;background:#181f1de0;border:1px solid #ad906888;opacity:.45;z-index:2}
#sprint.on{opacity:1;color:#ffe2a8;border-color:#e2b56a}#sprint.on::before{content:'» '}
.tag.hover{outline:2px solid #f3cf86;outline-offset:1px;background:#2a2a1ef2}.tag.enemy.hover{outline-color:#ff8a66}
`;
document.head.append(css);

function ringMesh(inner, outer, color, opacity, order) {
 const m = new T.Mesh(new T.RingGeometry(inner, outer, 48), new T.MeshBasicMaterial({color, transparent: true, opacity, depthTest: false, depthWrite: false, side: T.DoubleSide, fog: false}));
 m.rotation.x = -PI / 2; m.renderOrder = order; m.visible = false; m.frustumCulled = false; m.name = 'Feedback ring'; return m;
}

export function feedback({scene, cam, seat, hud}) {
 const layer = document.createElement('div'); layer.id = 'fx'; hud.prepend(layer);
 layer.insertAdjacentHTML('beforeend', '<div id="fxhurt"></div><svg id="fxring" viewBox="0 0 60 60"><circle class="bg" cx="30" cy="30" r="24"/><circle class="fg" cx="30" cy="30" r="24" transform="rotate(-90 30 30)" stroke-dasharray="150.8" stroke-dashoffset="150.8"/></svg><div id="fxlabel"></div>');
 const sprintTag = document.createElement('div'); sprintTag.id = 'sprint'; sprintTag.textContent = 'Sprint'; sprintTag.title = 'Hold Shift to sprint'; hud.append(sprintTag);
 const ringSvg = layer.querySelector('#fxring'), ringFg = layer.querySelector('.fg'), label = layer.querySelector('#fxlabel'), hurtVeil = layer.querySelector('#fxhurt');
 // World markers: walk destination, hover highlight, enemy reach and windup.
 const dest = ringMesh(.32, .4, 0xf5d79a, .9, 21), destDot = ringMesh(0, .09, 0xf5d79a, .9, 21);
 const hover = ringMesh(.55, .64, 0xf3cf86, .85, 22);
 const reach = ringMesh(.94, 1, 0xffb66b, .7, 20), wind = ringMesh(0, 1, 0xff4534, .32, 19), windEdge = ringMesh(.9, 1, 0xff4534, .95, 20);
 const group = new T.Group(); group.name = 'Feedback'; scene.add(group);
 for (const m of [dest, destDot, hover, reach, wind, windEdge]) group.add(m);
 // Floating numbers.
 const pool = Array.from({length: 14}, () => {const e = document.createElement('div'); e.className = 'fxn'; layer.append(e); return {e, t: -9, x: 0, y: 0, z: 0}});
 let next = 0, destAt = -9, hurtAt = -9, now = 0;
 const v = new T.Vector3();
 const toScreen = (x, y, z) => {v.set(x, y, z).project(cam); return v.z < 1 && v.z > -1 ? [(v.x + 1) * innerWidth / 2, (1 - v.y) * innerHeight / 2] : null};
 const api = {
  group,
  // The player asked to walk here.
  destination(x, z) {const y = seat(x, z) + .05; dest.position.set(x, y, z); destDot.position.set(x, y, z); dest.visible = destDot.visible = true; destAt = now},
  clearDestination() {dest.visible = destDot.visible = false},
  // A number rising from a world point: kind 'enemy' | 'me' | 'heal'.
  number(text, x, y, z, kind = 'enemy') {const p = pool[next++ % pool.length]; p.e.textContent = text; p.e.className = 'fxn ' + kind; Object.assign(p, {t: now, x, y, z, dx: (Math.random() - .5) * 26})},
  hurt() {hurtAt = now},
  hover(target) {
   api.hovered = target;
   if (target) {hover.material.color.set(target.enemy ? 0xff7a5c : 0xf3cf86); hover.visible = true} else hover.visible = false;
  },
  hovered: null,
  // Per frame. s: {me, moving, sprint, speed, channel: {label, frac} | null, threat: {x, z, wind, frac} | null}
  update(t, dt, s) {
   now = t;
   // Destination: a settling ring, gone on arrival.
   if (dest.visible) {
    const age = t - destAt, k = 1 + .45 * Math.exp(-age * 5) + .05 * sin(t * 5);
    dest.scale.setScalar(k); dest.material.opacity = destDot.material.opacity = .9 - .25 * (.5 + .5 * sin(t * 5));
    if (!s.moving && age > .5 && hypot(s.me.x - dest.position.x, s.me.z - dest.position.z) < 1.2 || age > 90) api.clearDestination();
   }
   const h = api.hovered;
   if (h) {const y = seat(h.x, h.z) + .06; hover.position.set(h.x, y, h.z); hover.scale.setScalar(h.enemy ? 1.35 : 1 + .04 * sin(t * 6))}
   // Enemy reach ring and windup telegraph: the fill grows to the reach edge as
   // the strike approaches; the edge pulses faster.
   const q = s.threat;
   reach.visible = !!q && !q.wind; wind.visible = windEdge.visible = !!q && !!q.wind;
   if (q) {
    const y = seat(q.x, q.z) + .06, R = q.radius || 1.48;
    for (const m of [reach, wind, windEdge]) m.position.set(q.x, y, q.z);
    reach.scale.setScalar(R); reach.material.opacity = q.close ? .8 : .45;
    windEdge.scale.setScalar(R); windEdge.material.opacity = .65 + .35 * sin(t * (10 + 18 * q.frac));
    wind.scale.setScalar(max(.08, R * q.frac)); wind.material.opacity = .14 + .2 * q.frac;
   }
   // Channel progress above the player's head.
   const c = s.channel, head = c && toScreen(s.me.x, seat(s.me.x, s.me.z) + 2.35, s.me.z);
   ringSvg.style.display = label.style.display = head ? 'block' : 'none';
   if (head) {
    ringSvg.style.left = head[0] + 'px'; ringSvg.style.top = head[1] + 'px';
    ringFg.setAttribute('stroke-dashoffset', (150.8 * (1 - min(1, c.frac))).toFixed(1));
    label.textContent = c.label; label.style.left = head[0] + 'px'; label.style.top = head[1] + ringSvg.clientHeight * .55 + 'px';
   }
   for (const p of pool) {
    const a = (t - p.t) / 1.1;
    if (a < 0 || a > 1) {if (p.e.style.opacity !== '0') p.e.style.opacity = '0'; continue}
    const at = toScreen(p.x, p.y + .9 * a, p.z);
    if (!at) {p.e.style.opacity = '0'; continue}
    p.e.style.left = at[0] + p.dx * a + 'px'; p.e.style.top = at[1] + 'px'; p.e.style.opacity = (a < .15 ? a / .15 : 1 - (a - .15) / .85).toFixed(2);
   }
   hurtVeil.style.opacity = max(0, 1 - (t - hurtAt) / .5).toFixed(2);
   sprintTag.classList.toggle('on', !!s.sprint);
   sprintTag.textContent = s.sprint ? (s.speed > 4.2 ? 'Sprinting' : 'Sprint') : 'Sprint';
  }
 };
 return api;
}
