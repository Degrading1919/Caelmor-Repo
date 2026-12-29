// Interaction feedback, presentation only. Everything shown here mirrors the
// authoritative state from core/net.js: the walk destination the player asked
// for, the people, props and enemies the journal offers, the channelled action's
// remaining ticks, health changes and enemy windup. One fixed set of meshes and
// a small pool of DOM elements, created once (no per-event geometry, material
// or texture), so nothing grows over a long session.
import * as T from 'three';

const {sin, cos, min, max, hypot, PI} = Math;
const css = document.createElement('style');
css.textContent = `
#fx{position:absolute;inset:0;pointer-events:none;overflow:hidden;z-index:1}
.fxn{position:absolute;transform:translate(-50%,-50%);font:700 clamp(19px,2.3vh,32px) Georgia,serif;color:#ffe9c4;text-shadow:0 2px 3px #000c,0 0 8px #000a;opacity:0;white-space:nowrap}
.fxn.enemy{color:#ffd27a}.fxn.me{color:#ff8f78}.fxn.heal{color:#a8f0b8}
#fxring{position:absolute;width:clamp(46px,4.6vh,62px);height:clamp(46px,4.6vh,62px);transform:translate(-50%,-50%);display:none}
#fxring circle{fill:none;stroke-width:5}#fxring .bg{stroke:#11181599}#fxring .fg{stroke:#f2c77a;stroke-linecap:round;transition:stroke-dashoffset .1s linear}
#fxlabel{position:absolute;transform:translate(-50%,0);font:clamp(12px,1.25vh,15px) Georgia,serif;color:#f6e3bb;text-shadow:0 1px 3px #000;display:none;white-space:nowrap}
#fxhurt{position:absolute;inset:0;box-shadow:inset 0 0 14vh 2vh #a3221ccc;opacity:0}
/* Hit splats, the pre-EoC idiom in Caelmor's own art: a torn rust blot with the
   damage for a hit, a slate shield with 0 for a miss or a blow turned aside. */
.fxs{position:absolute;width:clamp(38px,4.3vh,58px);height:clamp(38px,4.3vh,58px);transform:translate(-50%,-50%);opacity:0;display:grid;place-items:center}
.fxs svg{position:absolute;inset:0;width:100%;height:100%;filter:drop-shadow(0 1px 1px #000c)}
.fxs b{position:relative;font:700 clamp(15px,1.9vh,25px) system-ui,sans-serif;color:#fff6e4;text-shadow:1px 1px 0 #000,-1px 1px 0 #000,1px -1px 0 #000,-1px -1px 0 #000}
.fxs .miss{display:none}.fxs.miss .hit{display:none}.fxs.miss .miss{display:block}
/* Level-up sparks and the recovery pack glyph. */
.fxk{position:absolute;left:0;top:0;width:clamp(5px,.6vh,8px);height:clamp(5px,.6vh,8px);margin:-3px 0 0 -3px;border-radius:50%;opacity:0;box-shadow:0 0 6px 1px currentColor,0 0 2px #fff}
.fxpack{position:absolute;width:clamp(30px,3.4vh,46px);height:clamp(30px,3.4vh,46px);transform:translate(-50%,-100%);display:none;filter:drop-shadow(0 2px 3px #000c)}
.fxpack svg{width:100%;height:100%}
`;
document.head.append(css);

// depth: true for marks that lie on the ground under figures (the windup
// fill), so the people and creatures standing in it stay readable.
function ringMesh(inner, outer, color, opacity, order, depth = false) {
 const m = new T.Mesh(new T.RingGeometry(inner, outer, 48), new T.MeshBasicMaterial({color, transparent: true, opacity, depthTest: depth, depthWrite: false, side: T.DoubleSide, fog: false, polygonOffset: depth, polygonOffsetFactor: -2, polygonOffsetUnits: -4}));
 m.rotation.x = -PI / 2; m.renderOrder = order; m.visible = false; m.frustumCulled = false; m.name = 'Feedback ring'; return m;
}

// Hover outline (art pass B4, 12/24 playthrough: "highlights around an object should
// outline the actual object, not a giant circle on the ground"). RuneScape reference:
// RS3 highlights the hovered entity's own silhouette (Interface settings, "Show
// object/NPC highlighting"); the OSRS idiom is the same edge outline. An inverted
// hull: each mesh of the hovered thing is drawn again just behind itself, pushed out
// along its normals by a fixed screen width, so only a rim shows round its shape
// (both faces, so open cloth such as skirts and capes is outlined too).
// Figures and creatures are outlined whole. A prop that is part of a location's
// merged meshes is outlined where those meshes lie inside its pick cylinder.
// One shared material (one program), shared geometry, no per-hover allocation of buffers.
const outlineMat = new T.ShaderMaterial({
 uniforms: {color: {value: new T.Color(0xf3cf86)}, width: {value: 2.2}, res: {value: new T.Vector2(1600, 900)}, center: {value: new T.Vector3()}, cyl: {value: new T.Vector3(-1, 0, 0)}, mid: {value: new T.Vector3()}},
 vertexShader: `uniform float width; uniform vec2 res; uniform vec3 mid; varying vec3 wp;
void main() {
 vec4 w = modelMatrix * vec4(position, 1.0); wp = w.xyz;
 vec4 v = viewMatrix * w, c = projectionMatrix * v;
 vec4 b = projectionMatrix * (v - vec4(0.0, 0.0, 0.12, 0.0));   // depth a hand behind the surface, same place on screen:
 c.z = b.z / b.w * c.w;                                          // only the rim beyond the silhouette shows
 // pt3: the rim grew out along each face's own normal, and on flat-shaded low-poly parts
 // (split normals at every corner) it broke into spiky yellow shards. Each vertex now moves
 // straight out from the part's middle on screen, blended with its normal only for the
 // direction's sign, so a part's outline is an even, smooth band (RuneScape's entity
 // highlight is a clean silhouette line).
 vec4 m = projectionMatrix * viewMatrix * vec4(mid, 1.0);
 vec2 r = (c.xy / c.w - m.xy / m.w) * res; float l = length(r);
 if (l < 1e-3) { vec3 n = normalMatrix * normal; r = n.xy * res; l = length(r); }
 if (l > 1e-4) c.xy += r / l * width * 2.0 / res * c.w;
 gl_Position = c;
}`,
 fragmentShader: `uniform vec3 color; uniform vec3 center; uniform vec3 cyl; varying vec3 wp;
void main() {
 if (cyl.x > 0.0 && (distance(wp.xz, center.xz) > cyl.x || wp.y < cyl.y || wp.y > cyl.z)) discard;
 gl_FragColor = vec4(color, 1.0);
}`,
 side: T.DoubleSide, transparent: true, depthWrite: false, fog: false,
});
outlineMat.name = 'Hover outline';
const usable = m => m.isMesh && !m.isInstancedMesh && !m.isSkinnedMesh && !m.userData.noOutline && m.geometry?.attributes?.normal && !(Array.isArray(m.material) ? m.material[0] : m.material)?.transparent && m.name !== 'Feedback ring' && m.name !== 'Hover outline';
const shown = o => {for (; o; o = o.parent) if (!o.visible) return false; return true};

export function feedback({scene, cam, seat, hud, floors = [], figure = () => null, skip = () => []}) {
 const layer = document.createElement('div'); layer.id = 'fx'; hud.prepend(layer);
 layer.insertAdjacentHTML('beforeend', '<div id="fxhurt"></div><svg id="fxring" viewBox="0 0 60 60"><circle class="bg" cx="30" cy="30" r="24"/><circle class="fg" cx="30" cy="30" r="24" transform="rotate(-90 30 30)" stroke-dasharray="150.8" stroke-dashoffset="150.8"/></svg><div id="fxlabel"></div>');
 const ringSvg = layer.querySelector('#fxring'), ringFg = layer.querySelector('.fg'), label = layer.querySelector('#fxlabel'), hurtVeil = layer.querySelector('#fxhurt');
 // World markers: walk destination, hover highlight, enemy reach and windup.
 // Polish 5 (blind playtest 4, r2_41/42): rings on the ground were drawn over everything, so
 // a ring behind the stores or a tree read as floating in the roof or the canopy. Every ground
 // ring is now depth-tested (lifted off the ground by a polygon offset), as RuneScape's tile
 // markers sit on the ground under roofs and trees.
 const dest = ringMesh(.32, .4, 0xf5d79a, .9, 21, true), destDot = ringMesh(0, .09, 0xf5d79a, .9, 21, true);
 const hover = ringMesh(.55, .64, 0xf3cf86, .85, 22, true);
 const reach = ringMesh(.94, 1, 0xffb66b, .7, 20, true), wind = ringMesh(0, 1, 0xff4534, .32, 19, true), windEdge = ringMesh(.9, 1, 0xff4534, .95, 20, true);
 // This player's recovery pack (after a death): a slow gold ring on the ground
 // and a bundle glyph bobbing above it (the minimap marks it too).
 const packRing = ringMesh(.5, .62, 0xf2c25a, .85, 21, true), packDot = ringMesh(0, .5, 0xf2c25a, .18, 21, true);
 // Carrying (WS5): the drop zone for the load in hand, a broad gold ring with a
 // soft fill, and a ring under each load waiting to be lifted.
 const dropRing = ringMesh(.9, 1, 0xf2c25a, .9, 21, true), dropFill = ringMesh(0, .9, 0xf2c25a, .16, 21, true);
 const liftRings = [0, 1, 2, 3].map(() => ringMesh(.86, 1, 0xf2dc8a, .8, 21, true));
 const group = new T.Group(); group.name = 'Feedback'; scene.add(group);
 for (const m of [dest, destDot, hover, reach, wind, windEdge, packRing, packDot, dropRing, dropFill, ...liftRings]) group.add(m);
 // Hit splats: a fixed pool; up to four on one combatant at once, laid out
 // centre, above, lower left, lower right; each shows for 1.2 s and rides on
 // the combatant as it moves.
 const SPLAT = '<svg viewBox="0 0 40 40"><path class="hit" fill="#9e2316" stroke="#3a0a05" stroke-width="1.6" d="M20 2l4 7 8-4-2 9 8 2-6 6 6 6-8 1 1 9-8-4-4 7-4-7-8 4 1-9-8-1 6-6-6-6 8-2-2-9 8 4z"/><path class="miss" fill="#3f5a78" stroke="#101b28" stroke-width="1.6" d="M20 3l14 5v10c0 9-6 15-14 19C12 33 6 27 6 18V8z"/></svg><b></b>';
 const splats = Array.from({length: 16}, () => {const e = document.createElement('div'); e.className = 'fxs'; e.innerHTML = SPLAT; layer.append(e); return {e, num: e.querySelector('b'), t: -9, o: null, h: 1, slot: 0}});
 const SLOTS = [[0, 0], [0, -1.05], [-.62, .55], [.62, .55]];
 // Floating numbers.
 const pool = Array.from({length: 14}, () => {const e = document.createElement('div'); e.className = 'fxn'; layer.append(e); return {e, t: -9, x: 0, y: 0, z: 0}});
 // Level-up fireworks over the player's head: a fixed pool of sparks (DOM).
 const sparks = Array.from({length: 36}, () => {const e = document.createElement('i'); e.className = 'fxk'; layer.append(e); return {e, a: 0, v: 0, c: 0}});
 let fireAt = -9;
 const packTag = document.createElement('div'); packTag.className = 'fxpack'; packTag.innerHTML = '<svg viewBox="0 0 32 32"><path fill="#d9a64e" stroke="#140e09" stroke-width="1.6" d="M9 12c2-5 12-5 14 0 4 3 5 12 1 15H8c-4-3-3-12 1-15z"/><path fill="none" stroke="#5a3a1c" stroke-width="2" d="M9 12c4 3 10 3 14 0M16 6v8"/><circle cx="16" cy="6" r="2.2" fill="#f3dc9a" stroke="#140e09"/></svg>'; layer.append(packTag);
 let pack = null, carrying = null;
 const dropTag = document.createElement('div'); dropTag.className = 'fxdrop'; layer.append(dropTag);
 css.textContent += '.fxdrop{position:absolute;transform:translate(-50%,-50%);font:clamp(13px,1.45vh,17px) Georgia,serif;color:#ffe39a;text-shadow:0 1px 3px #000,0 0 6px #000;display:none;white-space:nowrap;text-align:center}';
 // The hovered thing's outline: child meshes sharing each source mesh's geometry.
 const outlined = {key: '', list: []}, wsph = new T.Sphere();
 function outline(target, o, key) {
  for (const m of outlined.list) m.parent?.remove(m);
  outlined.list.length = 0; outlined.key = key;
  if (!target) return;
  const add = (m, at) => {
   const h = new T.Mesh(m.geometry, outlineMat); h.name = 'Hover outline'; h.renderOrder = 23; h.frustumCulled = false; h.castShadow = h.receiveShadow = false;
   if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere();
   h.onBeforeRender = () => {if (at) U.mid.value.copy(at); else U.mid.value.copy(m.geometry.boundingSphere.center).applyMatrix4(m.matrixWorld); outlineMat.uniformsNeedUpdate = true};
   m.add(h); outlined.list.push(h);
  };
  const U = outlineMat.uniforms;
  if (o) {U.cyl.value.set(-1, 0, 0); o.traverse(m => {if (usable(m) && shown(m)) add(m)}); return}
  // Polish 6 (pt5 r1_98: white shards round the camp fire): a marked zone on the ground (a set-down
  // or work spot) is shown by its ground ring alone; outlining "whatever lies inside" caught the
  // grass and litter there and drew them as jagged pale blades.
  if (target.kind === 'camp' || target.kind === 'mark') return;
  // A prop in merged location meshes: what lies inside its pick cylinder.
  const y0 = seat(target.x, target.z), R = (target.r || .7) * 1.05, H = target.height || 1.5;
  U.center.value.set(target.x, y0, target.z); U.cyl.value.set(R, y0 - .3, y0 + H + .3);
  const no = new Set([...floors, ...skip()]), found = [];
  scene.traverse(m => {
   if (!usable(m) || no.has(m) || /terrain|tile|ground|verge|grass|water|plant|reed|weed|tuft|flower|fern|litter|pebble|scatter|decal|shade/i.test(m.name)) return;
   if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere();
   wsph.copy(m.geometry.boundingSphere).applyMatrix4(m.matrixWorld);
   if (Math.hypot(wsph.center.x - target.x, wsph.center.z - target.z) > wsph.radius + R || wsph.center.y - wsph.radius > y0 + H + .3 || wsph.center.y + wsph.radius < y0 - .3) return;
   found.push(m);
  });
  const at = new T.Vector3(target.x, y0 + H / 2, target.z);
  for (const m of found) if (shown(m) && !(function under(p) {for (; p; p = p.parent) if (no.has(p)) return true; return false})(m)) add(m, at);
 }
 let next = 0, destAt = -9, hurtAt = -9, now = 0, propLine = false;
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
  // Fireworks for a level gained (pre-EoC idiom; drawn in Caelmor's palette).
  fireworks() {
   fireAt = now;
   const tones = ['#ffd27a', '#ff9a4a', '#fff1c0', '#9fe07a', '#e8b2ff'];
   sparks.forEach((p, i) => {p.a = i / sparks.length * PI * 2 + Math.random() * .2; p.v = 60 + Math.random() * 80; p.c = i % 3; p.e.style.background = tones[(i * 7) % tones.length]; p.d = Math.random() * .35});
  },
  // This player's recovery pack position, or null.
  pack(p) {pack = p && p.x != null ? p : null; packRing.visible = packDot.visible = !!pack; if (!pack) packTag.style.display = 'none'},
  // A splat on a combatant object: amount, miss, height of its body centre.
  splat(o, amount, miss, height = 1) {
   if (!o) return;
   const used = new Set(splats.filter(p => p.o === o && now - p.t < 1.2).map(p => p.slot));
   const slot = [0, 1, 2, 3].find(k => !used.has(k)) ?? 0;
   const p = splats.find(q => now - q.t >= 1.2) || splats.reduce((a, b) => a.t < b.t ? a : b);
   p.e.classList.toggle('miss', !!miss); p.num.textContent = miss ? '0' : amount;
   Object.assign(p, {t: now, o, h: height, slot});
  },
  hover(target) {
   api.hovered = target;
   const o = target ? figure(target.id) : null, key = target ? target.id + '|' + (o?.uuid || '') : '';
   if (key !== outlined.key) outline(target, o, key);
   // The ground ring stays only for a marked zone on the ground with nothing drawn to outline.
   hover.visible = !!target && !outlined.list.length;
   // Polish 5 (blind playtest 4): a prop's outline (the coppice) was a thick, bright yellow band;
   // scenery now takes a thinner, softer line, people and creatures keep the strong one.
   propLine = !!target && !o;
   if (target) {const c = target.enemy ? 0xff7a5c : target.kind === 'npc' || target.kind === 'keeper' ? 0xf6e07a : propLine ? 0xd8c393 : 0xf3cf86; hover.material.color.set(c); outlineMat.uniforms.color.value.set(c)}
  },
  hovered: null,
  // Carry view from the host (Host/Lessons.cs CarryView): {id, load, drop: {x, z, label}, lifts: [{x, z, label}]} or null.
  carry(c) {carrying = c || null},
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
   if (outlined.list.length) {outlineMat.uniforms.res.value.set(innerWidth, innerHeight); outlineMat.uniforms.width.value = propLine ? 1.3 + .2 * sin(t * 5) : 2.2 + .5 * sin(t * 5)}
   if (h && hover.visible) {const y = seat(h.x, h.z) + .06; hover.position.set(h.x, y, h.z); hover.scale.setScalar(max(h.enemy ? 1.35 : .9, (h.r || .6) / .62) * (1 + .04 * sin(t * 6)))}
   // Drop zone and loads to lift.
   const cz = carrying, dz = cz?.id && cz.drop;
   dropRing.visible = dropFill.visible = !!dz;
   if (dz) {
    const y = seat(dz.x, dz.z) + .07, R = 1.8 * (1 + .05 * sin(t * 3));   // polish 7: the host's DropRadius; walking in sets the load down
    dropRing.position.set(dz.x, y, dz.z); dropFill.position.set(dz.x, y, dz.z); dropRing.scale.setScalar(R); dropFill.scale.setScalar(R);
    dropRing.material.opacity = .65 + .3 * sin(t * 3);
    // Polish 5 (r1b_100): the label sat where the hint arrow points (above the zone) and the
    // two overlapped; it now hangs under the ring's near edge, the arrow keeps the space above.
    // Polish 7 (pt6: the label hung over a building): it now sits on the ring itself, on the ground
    // in its middle (the arrow keeps the space above), so it can never drift onto the scenery.
    const at = toScreen(dz.x, y, dz.z);
    if (at) at[1] += 10;
    dropTag.style.display = at ? 'block' : 'none';
    if (at) {dropTag.style.left = at[0] + 'px'; dropTag.style.top = at[1] + 'px'; const tx = 'Set down ' + (cz.load || 'the load') + ' here'; if (dropTag.textContent !== tx) dropTag.textContent = tx}
   } else dropTag.style.display = 'none';
   liftRings.forEach((m, i) => {
    const l = !cz?.id && cz?.lifts?.[i];
    m.visible = !!l;
    if (l) {m.position.set(l.x, seat(l.x, l.z) + .07, l.z); m.scale.setScalar(1.35 + .08 * sin(t * 4 + i)); m.material.opacity = .55 + .3 * sin(t * 4 + i)}
   });
   // Enemy reach ring and windup telegraph: the fill grows to the reach edge as
   // the strike approaches; the edge pulses faster.
   const q = s.threat;
   reach.visible = !!q && !q.wind; wind.visible = windEdge.visible = !!q && !!q.wind;
   if (q) {
    const y = seat(q.x, q.z) + .09, R = q.radius || 1.48;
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
   for (const p of splats) {
    const a = (t - p.t) / 1.2;
    if (a < 0 || a > 1 || !p.o) {if (p.e.style.opacity !== '0') p.e.style.opacity = '0'; continue}
    const q = p.o.position, at = toScreen(q.x, q.y + p.h, q.z);
    if (!at) {p.e.style.opacity = '0'; continue}
    const w = p.e.offsetWidth || 36, [sx, sy] = SLOTS[p.slot], pop = a < .08 ? .6 + 5 * a : 1;
    p.e.style.left = at[0] + sx * w + 'px'; p.e.style.top = at[1] + sy * w + 'px';
    p.e.style.transform = 'translate(-50%,-50%) scale(' + pop.toFixed(2) + ')';
    p.e.style.opacity = a > .85 ? ((1 - a) / .15).toFixed(2) : '1';
   }
   hurtVeil.style.opacity = max(0, 1 - (t - hurtAt) / .5).toFixed(2);
   // Fireworks: three bursts over 1.6 s, rising from the head.
   const fa = t - fireAt, top = fa < 2.2 && toScreen(s.me.x, seat(s.me.x, s.me.z) + 2.2, s.me.z);
   for (const p of sparks) {
    const k = (fa - p.d - p.c * .4) / 1.1;
    if (!top || k < 0 || k > 1) {if (p.e.style.opacity !== '0') p.e.style.opacity = '0'; continue}
    const r = p.v * (1 - (1 - k) ** 2.2), x = top[0] + cos(p.a) * r, y = top[1] - 30 - p.c * 18 + sin(p.a) * r * .8 + 60 * k * k;
    p.e.style.transform = 'translate(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px)'; p.e.style.opacity = (1 - k).toFixed(2);
   }
   if (pack) {
    const y = seat(pack.x, pack.z) + .06; packRing.position.set(pack.x, y, pack.z); packDot.position.set(pack.x, y, pack.z);
    packRing.scale.setScalar(1 + .12 * sin(t * 2.4)); packRing.rotation.z = t * .5;
    const at = toScreen(pack.x, y + 1.4 + .12 * sin(t * 2.6), pack.z), far = hypot(pack.x - s.me.x, pack.z - s.me.z) > 30 || at && (at[0] < 0 || at[1] < 0 || at[0] > innerWidth || at[1] > innerHeight);
    packTag.style.display = at && !far ? 'block' : 'none';
    if (at && !far) {packTag.style.left = at[0] + 'px'; packTag.style.top = at[1] + 'px'}
   }
  }
 };
 return api;
}
