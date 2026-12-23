// Procedural animation for presented actors. Presentation only: every cue comes
// from the authoritative frames and journal (core/net.js) — displacement speed,
// the channelled action, combat reach, health changes and enemy windup. Nothing
// here moves an actor's position on the server or decides an outcome.
//
// Figures from ../Whisperflow/caravan.js make() keep their authored tick (gait,
// idle sway, NPC occupations); this module drives its clock from the measured
// speed, so the feet stay planted at walk (3 m/s) and sprint (5.5 m/s), and
// layers posture on top: sprint lean, breathing, work, guard, strike and
// recoil. Creatures (kit/creatures.js groups) get breathing, trot, windup
// crouch, lunge, hit recoil and a defeat fall.
import * as T from 'three';

const {sin, cos, exp, min, max, abs, PI, hypot} = Math;
const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
const GAIT = 3.7;            // metres per second the authored gait cycle is drawn for

function parts(o) {
 const by = n => {const out = []; o.traverse(c => {if (c.name === n) out.push(c)}); return out};
 const body = by('Doublet')[0], head = by('Head')[0], cape = by('Mantle')[0];
 if (!body) return null;
 const sleeves = by('Sleeve'), sides = sleeves.map(upper => ({upper, arm: upper.children.find(c => c.name === 'Cuff'), k: Math.sign(upper.position.x) || 1}));
 return {body, head, cape, sides};
}

// Per-object motion state, created on first use.
function state(o) {
 let m = o.userData.motion;
 if (!m) {
  m = o.userData.motion = {clock: Math.random() * 9, v: 0, last: o.position.clone(), first: true, strike: -9, hurt: -9, lunge: -9, defeat: -1, base: null, flash: 0, step: 0, steps: 0};
  m.rig = parts(o);
 }
 return m;
}
// Measured ground speed from the presented position (smoothed over ~0.2 s).
function measure(o, m, dt) {
 if (m.first || dt <= 0) {m.first = false; m.last.copy(o.position); return 0}
 const d = hypot(o.position.x - m.last.x, o.position.z - m.last.z); m.last.copy(o.position);
 const v = d > 2 ? m.v : d / dt;               // a teleport (refresh, ferry) is not a stride
 m.v += (v - m.v) * min(1, dt * 9);
 return m.v;
}

// cues: {channel: bool, guard: bool, ...}; events via strike(o), hurt(o).
export function figure(o, t, dt, cues = {}) {
 const m = state(o), v = measure(o, m, dt), walking = v > .45;
 const rate = walking ? v / GAIT : 1;
 m.clock += dt * rate;
 // Footfalls: two per authored cycle (0.557 s of gait clock).
 if (walking) {m.step += dt * rate * 2 / .557; if (m.step >= 1) {m.step -= 1; m.steps++}} else m.step = .5;
 o.userData.tick?.(m.clock, walking);
 const R = m.rig; if (!R) return m;
 const {body, head, cape, sides} = R;
 const sprint = ease((v - 3.7) / 1.4), rest = 1 - ease(v / 1.2);
 // Breathing at rest: chest rise and a slow settle.
 body.position.y += .006 * sin(t * 2.2 + m.clock * .1) * rest;
 body.scale.set(1, 1 + .012 * sin(t * 2.2) * rest, 1 + .008 * sin(t * 2.2) * rest);
 if (sprint > 0) {
  body.rotation.x += .2 * sprint; head && (head.rotation.x -= .12 * sprint);
  if (cape) cape.rotation.x += .3 * sprint;
  for (const s of sides) {s.upper.rotation.x *= 1 + .6 * sprint; if (s.arm) s.arm.rotation.x -= .6 * sprint}
 }
 const work = cues.channel && !walking ? 1 : 0;
 m.work = (m.work || 0) + (work - (m.work || 0)) * min(1, dt * 6);
 if (m.work > .01) {
  const w = m.work, beat = t * 6.5;
  body.rotation.x += .24 * w; head && (head.rotation.x += .28 * w);
  for (const s of sides) {
   s.upper.rotation.x += w * (-.9 + .22 * sin(beat + (s.k > 0 ? 0 : 2.2)) - s.upper.rotation.x * .6);
   s.upper.rotation.z = s.upper.rotation.z * (1 - w) + w * s.k * .05;
   if (s.arm) s.arm.rotation.x += w * (-.75 - .25 * sin(beat + 1 + (s.k > 0 ? 0 : 2.2)) - s.arm.rotation.x * .6);
  }
 }
 const guard = cues.guard && !walking ? 1 : 0;
 m.guard = (m.guard || 0) + (guard - (m.guard || 0)) * min(1, dt * 8);
 if (m.guard > .01) {
  const g = m.guard;
  body.rotation.x += .1 * g; body.position.y -= .03 * g;
  for (const s of sides) {s.upper.rotation.x += g * (-.55 - s.upper.rotation.x * .5); if (s.arm) s.arm.rotation.x += g * (-1.05 - s.arm.rotation.x * .5)}
 }
 // Strike: 0.45 s overhead blow with the leading arm.
 const a = (t - m.strike) / .45;
 if (a >= 0 && a < 1) {
  const s = sides.find(q => q.k > 0) || sides[0], up = a < .38 ? ease(a / .38) : 1 - ease((a - .38) / .25), down = a < .38 ? 0 : ease((a - .38) / .2) * (1 - ease((a - .7) / .3));
  if (s) {s.upper.rotation.x = -2.35 * up + .55 * down; s.upper.rotation.z = -.25 * up; if (s.arm) s.arm.rotation.x = -.5 * up - .2}
  body.rotation.y += .32 * (up - down); body.rotation.x += .18 * down;
 }
 // Recoil when struck.
 const h = t - m.hurt;
 if (h >= 0 && h < .6) {const k = exp(-h * 7) * sin(min(PI, h * 14)); body.rotation.x -= .32 * k; head && (head.rotation.x -= .25 * k)}
 return m;
}

// Creatures: one group of faceted forms. cues: {wind: ticks, facing: radians}
export function creature(o, t, dt, cues = {}) {
 const m = state(o), v = measure(o, m, dt);
 if (!m.base) m.base = {scale: o.scale.clone(), rz: o.rotation.z};
 const forms = o.children.filter(c => c.isMesh);
 if (m.defeat >= 0) {
  const d = min(1, (t - m.defeat) / 1.1);
  m.fallY ??= o.position.y;
  o.rotation.z = m.base.rz + ease(d) * PI * .5; o.position.y = m.fallY - .35 * ease((d - .4) / .6);
  if (d >= 1) o.visible = false;
  return m;
 }
 const wind = cues.wind > 0 ? 1 : 0;
 m.wind = (m.wind || 0) + (wind - (m.wind || 0)) * min(1, dt * 10);
 if (m.windWas && !wind) m.lunge = t;
 m.windWas = wind;
 const trot = ease(v / 1.5);
 o.rotation.x = -.2 * m.wind + sin(t * 3) * .026 * (1 - trot) - .06 * trot;
 o.rotation.z = m.base.rz + .05 * trot * sin(t * 11);
 o.position.y += .05 * trot * abs(sin(t * 11)) + .01 * sin(t * 2.4);
 const q = 1 + .025 * sin(t * 2.4) * (1 - m.wind) + .05 * m.wind * sin(t * 22);
 const b = m.base.scale; o.scale.set(b.x * (1 + .04 * m.wind), b.y * (q - .07 * m.wind), b.z * (1 + .04 * m.wind));
 // Lunge after the windup releases, recoil when hit (towards / away from facing).
 const l = (t - m.lunge) / .32, hit = (t - m.hurt) / .4, f = cues.facing ?? o.rotation.y;
 let push = 0;
 if (l >= 0 && l < 1) push += .42 * sin(PI * l);
 if (hit >= 0 && hit < 1) {push -= .22 * sin(PI * hit) ; o.rotation.z += .12 * sin(hit * 18) * (1 - hit)}
 if (push) {o.position.x += sin(f) * push; o.position.z += cos(f) * push}
 // Hit flash: these forms own their materials (kit/creatures.js).
 if (m.flash > 0 || hit >= 0 && hit < 1) {
  m.flash = hit >= 0 && hit < 1 ? 1 - hit : 0;
  const k = m.flash * m.flash;
  for (const c of forms) if (c.material?.emissive && o.userData.flashable) c.material.emissive.setRGB(k * .42, k * .2, k * .12);
 }
 return m;
}
export const strike = (o, t) => {state(o).strike = t};
export const hurt = (o, t) => {state(o).hurt = t};
export const defeat = (o, t) => {const m = state(o); if (m.defeat < 0) m.defeat = t};
export const revive = o => {const m = state(o); m.defeat = -1; m.fallY = undefined; o.rotation.z = m.base?.rz ?? 0; o.visible = true};
export const footfalls = o => o.userData.motion?.steps || 0;
export const speed = o => o.userData.motion?.v || 0;
