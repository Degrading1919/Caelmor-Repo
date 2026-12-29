// Procedural animation for presented actors. Presentation only: every cue comes
// from the authoritative frames and journal (core/net.js) — displacement speed,
// the channelled action, combat reach, hit events, health changes and enemy
// windup. Nothing here moves an actor's position on the server or decides an
// outcome.
//
// Figures from kit/figure.js (and the older Whisperflow caravan.js make())
// keep their authored tick (idle poses, occupations, upper-body sway); this module drives the gait from
// the measured ground speed: step length grows with speed, cadence follows
// speed / step length, a foot in stance moves back at exactly the ground speed
// (no foot sliding at any speed), legs blend to standing when the figure stops.
// It layers posture on top: run lean, breathing, work, guard, strike and
// recoil. Creatures (kit/creatures.js groups) get breathing, a trot whose
// cadence follows speed, windup crouch, lunge, hit recoil and a defeat fall.
import * as T from 'three';

const {sin, cos, exp, min, max, abs, PI, hypot} = Math;
const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);

function parts(o) {
 const by = n => {const out = []; o.traverse(c => {if (c.name === n) out.push(c)}); return out};
 const body = by('Doublet')[0], head = by('Head')[0], cape = by('Mantle')[0];
 if (!body) return null;
 const sleeves = by('Sleeve'), thighs = by('Breeches');
 const sides = sleeves.map(upper => {
  const k = Math.sign(upper.position.x) || 1, thigh = thighs.find(t => (Math.sign(t.position.x) || 1) === k);
  const shin = thigh?.children.find(c => c.name === 'Gaiter'), foot = shin?.children.find(c => c.name === 'Boot');
  return {upper, arm: upper.children.find(c => c.name === 'Cuff'), k, thigh, shin, foot};
 });
 return {body, head, cape, sides};
}

// Gait from measured ground speed. A full cycle (two steps) covers 2 x step
// metres; a foot in stance moves backwards at exactly the ground speed, so it
// stays planted on the ground at any speed (stance travel = duty x cycle).
//
// 12/24 (Director: the run "looks like they're squatting"): the old run kept
// the hip 11 cm low so a long, centred stance stayed in reach. Now the hip
// stays near standing height. The stance sits a little ahead of the hip at
// touch-down and well behind it at toe-off, the heel lifts at toe-off (the
// foot rolls onto the ball) instead of the knees bending, and the run spends
// half its cycle in the air (duty 0.25). The swing heel kicks up behind
// before the knee drives through. Cadence follows speed: about 3.6 steps/s at
// walk (3 m/s) and 3.6 at run (5.5 m/s, with steps 1.8 times as long); RuneScape
// runs at twice walking speed (oldschool.runescape.wiki/w/Energy), so the
// run reads as a longer, airborne stride rather than a faster shuffle.
const THIGH = .408, SHIN = .378, SOLE = .099, BALL = .16, REACH = (THIGH + SHIN) * .997;
const mix = (a, b, t) => a + (b - a) * t;
export const stepLength = v => {const run = ease((v - 3.6) / 1.6); return min(1.6, mix(.38 + .155 * v, .5 + .19 * v, run))};
function gait(v) {
 const run = ease((v - 3.6) / 1.6), L = stepLength(v), S = 2 * L;
 const duty = mix(.47, .25, run), sweep = duty * S;
 return {S, duty, sweep, run, front: mix(.33, .28, run) * sweep, lift: mix(.085, .34, run), hip: mix(.855, .85, run), bob: mix(.012, .014, run)};
}
// Per-object motion state, created on first use.
function state(o) {
 let m = o.userData.motion;
 if (!m) {
  m = o.userData.motion = {clock: Math.random() * 9, v: 0, last: o.position.clone(), first: true, strike: -9, hurt: -9, lunge: -9, defeat: -1, base: null, flash: 0, step: 0, steps: 0};
  m.rig = parts(o); m.rigFor = o.userData.tick;
 }
 // Re-dressing (core/ui/look.js dress) replaces the rig's parts and its tick:
 // find the new parts, or the old, detached ones would be animated instead.
 if (m.rigFor !== o.userData.tick) {m.rig = parts(o); m.rigFor = o.userData.tick}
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

// Two-bone leg placement for the current gait phase; g blends from standing.
function legs(R, G, cyc, g, walking) {
 const {body, sides} = R, TAU = 2 * PI, half = G.duty / 2;
 const feet = sides.map(s => {let ph = (cyc + (s.k > 0 ? 0 : .5)) % 1; if (ph < 0) ph += 1; return {s, q: ph > .5 ? ph - 1 : ph}});
 // Support: 1 with a foot under the hip, 0 at the edges of contact and in flight.
 let sup = 0; for (const f of feet) if (abs(f.q) <= half) sup = max(sup, cos(PI / 2 * f.q / half));
 // A walk rises over the supporting leg; a run sinks into it and rises in flight.
 const stand = .861, stride = G.hip + G.bob * mix(2 * sup - 1.2, .7 - 1.7 * sup, G.run);
 const hip = stand + (stride - stand) * g;
 body.position.y += hip - (walking ? .788 + .032 * cos(cyc * 2 * TAU) : .861);
 for (const {s, q} of feet) {
  let toe, lift = 0, pitch = 0, a = 0;
  const back = G.front - G.sweep, stance = abs(q) <= half;
  if (stance) toe = G.front - (q + half) / G.duty * G.sweep;     // planted: moves back at ground speed
  else {
   a = ((q > 0 ? q - half : q + 1 - half)) / (1 - G.duty);       // swing 0..1
   // The heel rises behind first (back-kick), then the knee drives the foot through.
   const k = ease(mix(a, a * a * (1.6 - .6 * a), G.run));
   toe = back + (G.front - back) * k;
   lift = G.lift * sin(PI * a ** mix(1, .7, G.run));
   pitch = G.run * .55 * sin(PI * min(1, a * 1.6)) - (1 - G.run) * .18 * ease((a - .7) / .3);   // toes trail, or lift for the heel strike
  }
  toe = s.k * .104 * (1 - g) + toe * g; lift *= g;
  let h = hip - SOLE - lift;
  // Out of reach: behind the hip the heel lifts and the foot rolls onto the
  // ball; in front the foot lands a little nearer.
  if (toe * toe + h * h > REACH * REACH) {
   if (toe < 0) {const e = min(BALL * .95, h - Math.sqrt(max(0, REACH * REACH - toe * toe))); h -= e; pitch += Math.asin(e / BALL)}
   else toe = Math.sqrt(max(0, REACH * REACH - h * h));
  }
  const dx = Math.sqrt(h * h + toe * toe);
  const bend = Math.acos(T.MathUtils.clamp((dx * dx - THIGH * THIGH - SHIN * SHIN) / (2 * THIGH * SHIN), -1, 1));
  const swing = -Math.atan2(toe, h) - Math.atan2(SHIN * sin(bend), THIGH + SHIN * cos(bend));
  s.thigh.position.y = hip; s.thigh.position.x = s.k * .109 + body.position.x * (1 - g); s.thigh.rotation.x = swing; s.shin.rotation.x = bend; s.foot.rotation.x = -swing - bend + pitch * g;
  if (g > .01) {
   // Arms swing against the legs: this side's arm is furthest back as this
   // foot lands. At a run the elbows bend past square and the arms pump.
   const A = mix(.32, .72, G.run), sw = A * cos(TAU * (q + half)), fwd = max(0, -sw / A);
   s.upper.rotation.x = s.upper.rotation.x * (1 - g) + (sw - .04 - .1 * G.run) * g;
   s.upper.rotation.z = s.upper.rotation.z * (1 - g * G.run) + s.k * .07 * g * G.run;
   if (s.arm) s.arm.rotation.x = s.arm.rotation.x * (1 - g) + (-mix(.26, 1.38, G.run) - mix(.18, .32, G.run) * fwd) * g;
  }
 }
}

// cues: {channel: bool, guard: bool, ...}; events via strike(o), hurt(o).
export function figure(o, t, dt, cues = {}) {
 const m = state(o), v = measure(o, m, dt), moving = v > .35;
 // A GLB body (kit/body.js) plays its clips from the same measured speed and cues.
 const B = o.userData.body;
 if (B) {B.drive(m, v, t, dt, cues); return m}
 const G = gait(max(v, .8));
 // Gait blend: legs ease between standing and striding instead of snapping.
 m.g = (m.g ?? 0) + ((moving ? 1 : 0) - (m.g ?? 0)) * min(1, dt * 7);
 const walking = m.g > .5;
 if (moving) m.cycles = (m.cycles || 0) + dt * v / G.S;
 const cyc = m.cycles || 0;
 // Footfalls: one per half cycle while moving.
 const fall = Math.floor(cyc * 2 + .25);
 if (moving && fall !== m.fall) {m.steps++}
 m.fall = fall;
 // The authored tick keeps its idle, occupations and upper-body sway; its
 // clock is the gait phase while walking, so the hip bob and twist match the feet.
 m.clock = walking ? cyc * .557 : m.clock + dt;
 o.userData.tick?.(m.clock, walking);
 const R0 = m.rig;
 if (R0 && !o.name.startsWith('sit') && R0.sides.every(s => s.thigh && s.shin && s.foot)) legs(R0, G, cyc, m.g, walking);
 const R = m.rig; if (!R) {o.userData.cloth?.(t, dt); return m}
 const {body, head, cape, sides} = R;
 const sprint = ease((v - 3.9) / 1.4), rest = 1 - ease(v / 1.2);
 // Breathing at rest: chest rise and a slow settle.
 body.position.y += .006 * sin(t * 2.2 + m.clock * .1) * rest;
 body.scale.set(1, 1 + .012 * sin(t * 2.2) * rest, 1 + .008 * sin(t * 2.2) * rest);
 if (sprint > 0) {
  body.rotation.x += .1 * sprint; head && (head.rotation.x -= .09 * sprint);
  if (cape) cape.rotation.x += .3 * sprint;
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
 // Cloth (capes, coat tails, skirts, aprons) hangs from the posed body.
 o.userData.cloth?.(t, dt);
 return m;
}

// Creatures: one group of faceted forms. cues: {wind: ticks, facing: radians}
export function creature(o, t, dt, cues = {}) {
 const m = state(o), v = measure(o, m, dt);
 if (!m.base) m.base = {scale: o.scale.clone(), rz: o.rotation.z};
 // Polish 5: parts hang from pivots (kit/creatures.js rig), so the flash finds every mesh.
 const forms = m.forms ??= (() => {const f = []; o.traverse(c => {if (c.isMesh && c !== o) f.push(c)}); return f})();
 if (m.defeat >= 0) {
  // Falls on its side, lies there for half a minute (WS5: a kill left nothing behind), then sinks away.
  // A corpse with a harvest left on it (m.keep, set from the host's view) does not sink.
  // Polish 7 (blind playtest 6: "the dead leech lies there"): as in RuneScape, where a slain creature
  // falls and is gone in a moment, it lies for 3.5 s, not half a minute, then sinks away.
  if (m.keep) m.defeat = Math.max(m.defeat, t - 3);
  const d = min(1, (t - m.defeat) / .9), sink = Math.max(0, min(1, (t - m.defeat - 3.5) / 1.2));
  // pt3: corpses lay at odd angles: the last lunge or stride tilt (rotation.x) stayed on,
  // and rolling on the feet sank half the body into the ground. The tilt now settles to
  // level and the body rises by half its own width as it rolls, so it lies flat on its side.
  if (m.fallY === undefined) {
   m.fallY = o.position.y; m.fallX = o.rotation.x;
   const r = o.rotation.clone(), b = new T.Box3(); o.rotation.set(0, 0, 0); o.updateMatrixWorld(true); b.setFromObject(o); o.rotation.copy(r); o.updateMatrixWorld(true);
   m.lift = Number.isFinite(b.min.x) ? min(.6, (b.max.x - b.min.x) * .5) : .2;
  }
  o.rotation.x = m.fallX * (1 - ease(d));
  // Polish 6 (pt5: a fallen goose read as an upturned bowl): the neck and head go limp along the ground.
  const rg = o.userData.rig; if (rg?.neck) {rg.neck.rotation.x = rg.neckX + 1.1 * ease(d); if (rg.head) rg.head.rotation.x = rg.headX - .3 * ease(d)}
  o.rotation.z = m.base.rz + ease(d) * PI * .5; o.position.y = m.fallY + (m.lift - .04) * ease(d) - (.4 + m.lift) * ease(sink);
  if (sink >= 1) o.visible = false;
  return m;
 }
 const wind = cues.wind > 0 ? 1 : 0;
 m.wind = (m.wind || 0) + (wind - (m.wind || 0)) * min(1, dt * 10);
 if (m.windWas && !wind && !cues.events) m.lunge = t;     // hosts without hit events
 m.windWas = wind;
 // Trot cadence follows ground speed (about 0.55 m per bound), so a creature
 // drifting slowly does not bob at full rate and a charge bounds faster.
 const trot = ease(v / 1.5);
 m.bound = (m.bound || 0) + dt * v / .55 * PI;
 o.rotation.x = -.2 * m.wind + sin(t * 3) * .026 * (1 - trot) - .06 * trot;
 o.rotation.z = m.base.rz + .05 * trot * sin(m.bound);
 o.position.y += .05 * trot * abs(sin(m.bound)) + .01 * sin(t * 2.4);
 // Polish 5: legs swing with the bound, the head bobs at rest and drops into the windup; a
 // goose's neck sways and dips to graze now and then, and its wings lift as it squares up.
 const rig = o.userData.rig;
 if (rig) {
  for (const L of rig.legs) L.p.rotation.x = .62 * trot * sin(m.bound + L.ph);
  const graze = rig.neck ? max(0, sin(t * .37 + rig.phase) - .82) / .18 * (1 - trot) * (1 - m.wind) : 0;
  if (rig.head) rig.head.rotation.x = rig.headX + .07 * sin(t * 1.6 + rig.phase) * (1 - trot) + (rig.neck ? -.35 : .32) * m.wind;
  if (rig.neck) rig.neck.rotation.x = rig.neckX + .06 * sin(t * 1.1 + rig.phase) + 1.05 * graze - .25 * m.wind + .12 * trot;
  if (rig.wings) for (const w of rig.wings) w.p.rotation.z = w.s * (.04 + .55 * m.wind * (.6 + .4 * abs(sin(t * 16))) + .1 * trot * abs(sin(m.bound)));
  if (rig.tail) rig.tail.rotation.y = .35 * sin(t * 4.5 + rig.phase) * (.4 + .6 * trot);
  // Polish 6: a swimmer's body ripples down its length, faster and wider as it moves or winds up.
  if (rig.segs) rig.segs.forEach((sg, i) => {sg.rotation.y = (.16 + .18 * trot + .2 * m.wind) * sin(t * (2.2 + 5 * trot + 6 * m.wind) - i * .85 + rig.phase); sg.rotation.x = .04 * sin(t * 1.7 - i * .6)})
 }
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
export const lunge = (o, t) => {state(o).lunge = t};
export const defeat = (o, t) => {const m = state(o); if (m.defeat < 0) m.defeat = t};
export const revive = o => {const m = state(o); m.defeat = -1; m.fallY = undefined; o.rotation.x = 0; o.rotation.z = m.base?.rz ?? 0; o.visible = true};
export const footfalls = o => o.userData.motion?.steps || 0;
export const speed = o => o.userData.motion?.v || 0;
