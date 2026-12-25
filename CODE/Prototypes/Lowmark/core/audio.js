// Procedural sound, presentation only (WebAudio, no recorded assets). Nothing
// starts until the player's first click or key press. Quiet by default; M or
// the Sound button mutes, and the choice is remembered on this browser.
//
//   footsteps  rare: one step on a change of footing, then only an occasional
//              step (at most one in ~2.6 s walking, ~5 s running), so a long
//              walk is not a metronome; varied in pitch and level, voiced by
//              surface: road, stone, boards, grass, water
//   river      a low running-water bed whose level follows the distance to water
//   beds       ambience keyed by the location's climate preset (the same data
//              that drives its light): open vale (wind, birds), river landing
//              (water, birds, plover), flood cloud (rain, drips, gusts),
//              plateau (wind, gulls); a crowd murmur rises among people. Beds
//              crossfade over seconds as the climate weights change by distance.
//   sources    positional emitters a location registers with emit(): fires
//              (crackle and pops), water (weir, lapping), work (taps, chops,
//              saw), crowd (murmur). The four nearest within reach play through
//              a fixed voice pool, panned by the camera and faded by distance.
//   cues       action start and finish, strike, hit, hurt, enemy windup,
//              defeat, journal progress, notices, interface clicks
// Presentation only: none of this decides anything. Procedural WebAudio, no
// recorded or third-party audio.
const {min, max, random, exp, hypot, sqrt} = Math;

// Positional sources, registered by locations in world metres. Keyed, so a
// rebuilt location replaces its own entries. kind: fire | water | work | crowd.
const SOURCES = new Map();
export function emit(id, {x, y = 0, z, kind = 'fire', r = 16, level = 1}) {SOURCES.set(id, {id, x, y, z, kind, r, level})}
export const sources = SOURCES;

// Bed recipes per climate preset name. wind/murmur/water are levels (0..1);
// calls are occasional voices: [kind, mean seconds between].
const BEDS = {
 vale: {wind: .5, calls: [['bird', 7], ['lark', 19]]},
 landing: {wind: .3, water: .25, calls: [['bird', 9], ['plover', 16]]},
 floodcloud: {wind: .45, water: .2, rain: 1, calls: [['drip', .9], ['gust', 16], ['patter', 2.2]]},
 plateau: {wind: .85, calls: [['gull', 11], ['gust', 9]]}
};

export function sound() {
 let ctx = null, master = null, noise = null, beds = null, enabled = localStorage.getItem('lowmark.sound') !== 'off', level = .3;
 const timers = {};
 const api = {
  get on() {return enabled && !!ctx}, get started() {return !!ctx},
  toggle() {enabled = !enabled; localStorage.setItem('lowmark.sound', enabled ? 'on' : 'off'); if (master) master.gain.setTargetAtTime(enabled ? level : 0, ctx.currentTime, .05); return enabled},
  // Call from a user gesture.
  start() {
   if (ctx) {if (ctx.state === 'suspended') ctx.resume(); return}
   const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
   ctx = new AC(); master = ctx.createGain(); master.gain.value = enabled ? level : 0;
   const comp = ctx.createDynamicsCompressor(); comp.threshold.value = -18; comp.ratio.value = 4;
   master.connect(comp).connect(ctx.destination);
   const n = ctx.sampleRate * 2; noise = ctx.createBuffer(1, n, ctx.sampleRate);
   const d = noise.getChannelData(0); let b = 0;
   for (let i = 0; i < n; i++) {const w = random() * 2 - 1; b = .97 * b + .03 * w; d[i] = w * .6 + b * 3}   // white with a brown tail
   beds = makeBeds();
  }
 };
 function src(loop = true) {const s = ctx.createBufferSource(); s.buffer = noise; s.loop = loop; s.loopStart = random(); return s}
 function bed(type, freq, q = .7, out = master) {
  const s = src(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  f.type = type; f.frequency.value = freq; f.Q.value = q; g.gain.value = 0;
  s.connect(f).connect(g).connect(out); s.start(0, random() * 1.5);
  return {f, g};
 }
 // Slow random wobble on a gain (crowd syllables, wind gusting): an LFO pair.
 function wobble(param, depth, rate) {
  for (const r of [rate, rate * 1.73]) {const o = ctx.createOscillator(), g = ctx.createGain(); o.frequency.value = r * (.8 + random() * .4); g.gain.value = depth / 2; o.connect(g).connect(param); o.start()}
 }
 function makeBeds() {
  const b = {wind: bed('lowpass', 380, .4), river: bed('bandpass', 520, .5), riverLow: bed('lowpass', 180, .6),
   // Crowd: two voice bands whose level wobbles at speech rate, under one gain.
   crowd: ctx.createGain(), rain: bed('highpass', 3600, .3), rainBody: bed('bandpass', 1300, .6)};
  b.crowd.gain.value = 0; b.crowd.connect(master);
  for (const [f, q] of [[480, 1.6], [1050, 2.2]]) {const v = bed('bandpass', f, q, b.crowd); v.g.gain.value = .5; wobble(v.g.gain, .35, 2.6)}
  wobble(b.wind.g.gain, .012, .07);
  voices = [0, 1, 2, 3].map(makeVoice);
  return b;
 }
 const set = (p, v, tc = .4) => p.setTargetAtTime(v, ctx.currentTime, tc);
 // A short filtered noise burst.
 function burst({type = 'bandpass', freq = 1000, q = 1, gain = .3, attack = .004, decay = .08, at = 0, sweep = 0, out = master}) {
  freq *= vary.f; gain *= vary.g; decay *= vary.d;
  const t = ctx.currentTime + at, s = src(false), f = ctx.createBiquadFilter(), g = ctx.createGain();
  f.type = type; f.frequency.setValueAtTime(freq, t); if (sweep) f.frequency.exponentialRampToValueAtTime(max(40, freq * sweep), t + attack + decay);
  f.Q.value = q; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + attack); g.gain.exponentialRampToValueAtTime(.0008, t + attack + decay);
  s.connect(f).connect(g).connect(out); s.start(t, random() * 1.6); s.stop(t + attack + decay + .05);
 }
 function tone({freq = 440, to = 0, type = 'sine', gain = .15, attack = .01, decay = .3, at = 0, vibrato = 0, out = master}) {
  freq *= vary.f; if (to) to *= vary.f; gain *= vary.g; decay *= vary.d;
  const t = ctx.currentTime + at, o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type; o.frequency.setValueAtTime(freq, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + attack + decay);
  if (vibrato) {const l = ctx.createOscillator(), lg = ctx.createGain(); l.frequency.value = vibrato; lg.gain.value = freq * .03; l.connect(lg).connect(o.frequency); l.start(t); l.stop(t + attack + decay + .05)}
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + attack); g.gain.exponentialRampToValueAtTime(.0008, t + attack + decay);
  o.connect(g).connect(out); o.start(t); o.stop(t + attack + decay + .05);
 }
 const STEPS = {
  road: () => {burst({freq: 2600, q: .9, gain: .11, decay: .07}); burst({freq: 900, q: .6, gain: .06, decay: .05, at: .012})},
  stone: () => {burst({type: 'lowpass', freq: 420, q: .8, gain: .16, decay: .05}); burst({freq: 3200, q: 2, gain: .04, decay: .025})},
  boards: () => {burst({type: 'lowpass', freq: 300, q: 2.5, gain: .2, decay: .09}); tone({freq: 150 + random() * 30, gain: .05, decay: .08})},
  grass: () => burst({freq: 1500, q: .5, gain: .055, attack: .012, decay: .1}),
  water: () => {burst({freq: 700, q: .8, gain: .14, attack: .01, decay: .22, sweep: 1.8}); burst({freq: 2400, q: 1.2, gain: .05, attack: .02, decay: .16, at: .03})}
 };
 const CALLS = {
  bird: () => {const f = 2800 + random() * 1600; for (let i = 0; i < 2 + (random() * 3 | 0); i++) tone({freq: f, to: f * (1.15 + random() * .2), gain: .018, attack: .005, decay: .07, at: i * .11})},
  plover: () => {tone({freq: 2100, to: 1500, gain: .02, decay: .25}); tone({freq: 2100, to: 1400, gain: .016, decay: .3, at: .35})},
  gull: () => {for (let i = 0; i < 3; i++) tone({freq: 1300, to: 850, type: 'sawtooth', gain: .008, attack: .03, decay: .22, at: i * .3, vibrato: 18})},
  drip: () => tone({freq: 1500 + random() * 1300, to: 900, gain: .02, attack: .002, decay: .06}),
  gust: () => burst({type: 'lowpass', freq: 520, q: .5, gain: .07, attack: .9, decay: 1.6, sweep: .6}),
  lark: () => {const f = 3400 + random() * 900; for (let i = 0; i < 6; i++) tone({freq: f * (1 + .12 * Math.sin(i * 2.1)), to: f * 1.1, gain: .009, attack: .004, decay: .05, at: i * .075})},
  // Rain on boards and roofs nearby: a few soft ticks.
  patter: () => {for (let i = 0; i < 3 + (random() * 4 | 0); i++) burst({type: 'bandpass', freq: 2200 + random() * 1800, q: 2, gain: .025, attack: .001, decay: .025, at: random() * .5})}
 };
 // ---- Positional voices: a fixed pool; each frame the nearest sources take
 // them. A voice is a looped noise bed through a filter, a gain and a panner;
 // events (pops, taps) are routed through the same panner.
 let voices = [];
 const VOICE = {
  fire: {type: 'lowpass', freq: 900, q: .5, gain: .05, every: .45},
  water: {type: 'bandpass', freq: 640, q: .45, gain: .07, every: 0},
  work: {type: 'bandpass', freq: 800, q: .7, gain: 0, every: 2.2},
  crowd: {type: 'bandpass', freq: 560, q: 1.4, gain: .03, every: 3.5}
 };
 function makeVoice() {
  const pan = ctx.createStereoPanner ? ctx.createStereoPanner() : ctx.createGain(), g = ctx.createGain();
  g.gain.value = 0; g.connect(pan).connect(master);
  const b = bed('lowpass', 900, .5, g);
  return {src: null, g, pan, f: b.f, bedG: b.g, t: random() * 2, near: 0};
 }
 const EVENTS = {
  // Fire: crackle pops, now and then a soft log shift.
  fire: out => {burst({freq: 1800 + random() * 2600, q: 3, gain: .05, attack: .001, decay: .02, out}); if (random() < .12) burst({type: 'lowpass', freq: 260, q: 1, gain: .06, decay: .2, out})},
  // Work: a mallet on a stake, a hatchet bite or a few saw strokes.
  work: out => {const k = random(); if (k < .45) {for (let i = 0; i < 2; i++) {burst({type: 'lowpass', freq: 420, q: 2.4, gain: .14, decay: .08, at: i * .55, out}); tone({freq: 190 + random() * 40, gain: .03, decay: .07, at: i * .55, out})}} else if (k < .8) burst({freq: 1500, q: 1.2, gain: .1, attack: .002, decay: .07, out}); else for (let i = 0; i < 4; i++) burst({freq: 2400, q: .9, gain: .045, attack: .12, decay: .16, at: i * .36, sweep: i % 2 ? 1.3 : .75, out})},
  // Crowd: a word or a laugh standing out of the murmur (vowel-ish formant).
  crowd: out => {const f = 140 + random() * 90; tone({freq: f, to: f * (.85 + random() * .3), type: 'sawtooth', gain: .006, attack: .04, decay: .25, out})}
 };
 const lp = {x: 0, z: 0}, rt = {x: 1, z: 0};
 function placeVoices(dt) {
  const L = globalThis.lab, p = L?.ghost || L?.player?.position, cam = L?.cam;
  if (!p) return;
  lp.x = p.x; lp.z = p.z;
  if (cam) {const e = cam.matrixWorld.elements; rt.x = e[0]; rt.z = e[2]; const l = hypot(rt.x, rt.z) || 1; rt.x /= l; rt.z /= l}
  const near = [];
  for (const q of SOURCES.values()) {const d = hypot(q.x - lp.x, q.z - lp.z); if (d < q.r) near.push([d, q])}
  near.sort((a, b) => a[0] - b[0]);
  // Sticky assignment: a voice keeps its source while it stays among the
  // nearest; free voices take the newcomers, so nothing retunes mid-sound.
  const top = near.slice(0, voices.length), want = new Map(top.map(e => [e[1], e])), slot = new Array(voices.length);
  voices.forEach((v, i) => {if (v.src && want.has(v.src)) {slot[i] = want.get(v.src); want.delete(v.src)}});
  const rest = [...want.values()];
  voices.forEach((v, i) => {if (!slot[i] && rest.length) slot[i] = rest.shift()});
  voices.forEach((v, i) => {
   const e = slot[i];
   if (!e) {set(v.g.gain, 0, .8); v.src = null; return}
   const [d, q] = e, k = VOICE[q.kind] || VOICE.fire;
   if (v.src !== q) {v.src = q; v.f.type = k.type; set(v.f.frequency, k.freq, .2); set(v.f.Q, k.q, .2)}
   // Distance falloff: full inside 2 m, inverse-square-ish to silence at reach.
   const fall = 1 / (1 + (max(0, d - 2) / 4) ** 2) * (1 - smooth01(q.r * .6, q.r, d));
   v.near = fall * q.level;
   set(v.bedG.gain, k.gain, .3);
   set(v.g.gain, v.near, .6);
   if (v.pan.pan) set(v.pan.pan, max(-.85, min(.85, ((q.x - lp.x) * rt.x + (q.z - lp.z) * rt.z) / max(2, d) * .9)), .2);
   if (k.every && api.on) {v.t -= dt; if (v.t <= 0) {v.t = k.every * (.4 + random() * 1.4); if (v.near > .02) EVENTS[q.kind]?.(v.g)}}
  });
 }
 const smooth01 = (a, b, x) => {const t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)};

 const CUES = {
  start: () => tone({freq: 520, gain: .04, decay: .09}),
  done: () => {tone({freq: 660, gain: .05, decay: .3}); tone({freq: 990, gain: .035, decay: .45, at: .09})},
  // Polish 4: a lesson step completed (a soft bell, under the journal's progress chime).
  step: () => {tone({freq: 784, gain: .032, decay: .35}); tone({freq: 1175, gain: .024, decay: .55, at: .1})},
  swing: () => burst({freq: 900, q: .7, gain: .1, attack: .03, decay: .14, sweep: 2.4}),
  hit: () => {burst({type: 'lowpass', freq: 260, q: 1, gain: .24, decay: .12}); burst({freq: 1800, q: 1.5, gain: .06, decay: .05})},
  miss: () => burst({freq: 1300, q: .8, gain: .05, attack: .02, decay: .12, sweep: .5}),
  hurt: () => {burst({type: 'lowpass', freq: 180, q: 1, gain: .3, decay: .18}); tone({freq: 140, to: 90, gain: .08, decay: .2})},
  windup: () => tone({freq: 210, to: 330, type: 'triangle', gain: .055, attack: .05, decay: .35}),
  defeat: () => {tone({freq: 300, to: 120, type: 'triangle', gain: .07, decay: .6}); burst({type: 'lowpass', freq: 220, gain: .14, attack: .02, decay: .3, at: .25})},
  progress: () => {for (const [f, at] of [[523, 0], [659, .12], [784, .24]]) tone({freq: f, gain: .045, decay: .5, at})},
  notice: () => tone({freq: 440, to: 392, gain: .04, decay: .25}),
  click: () => tone({freq: 880, gain: .02, attack: .002, decay: .04}),
  // Milestones (the system UI, core/ui/notify.js): short original phrases.
  // A level: a rising open fifth on a plucked lute-like voice over a held drone.
  levelup: () => {
   for (const [f, at, d] of [[392, 0, .35], [523, .14, .35], [587, .28, .3], [784, .42, 1.1]]) {tone({freq: f, type: 'triangle', gain: .07, decay: d, at}); tone({freq: f * 2, gain: .018, decay: d * .7, at})}
   tone({freq: 196, type: 'triangle', gain: .045, attack: .2, decay: 1.4, at: .1});
   for (const k of [0, 1, 2]) burst({freq: 5200, q: 3, gain: .02, decay: .3, at: .5 + k * .11});
  },
  // A quest: a longer cadence that settles home.
  quest: () => {
   for (const [f, at, d] of [[523, 0, .3], [659, .16, .3], [784, .32, .3], [698, .5, .3], [659, .66, .3], [523, .84, 1.4]]) tone({freq: f, type: 'triangle', gain: .06, decay: d, at});
   for (const [f, at] of [[262, .84], [392, .84]]) tone({freq: f, type: 'triangle', gain: .035, attack: .15, decay: 1.6, at});
  },
  fallen: () => {for (const [f, at] of [[392, 0], [330, .3], [262, .6], [196, .95]]) tone({freq: f, type: 'triangle', gain: .055, decay: .9, at}); burst({type: 'lowpass', freq: 160, gain: .2, decay: .8, at: .1})},
  reclaim: () => {tone({freq: 494, gain: .04, decay: .3}); tone({freq: 740, gain: .035, decay: .45, at: .1}); burst({freq: 2400, q: 2, gain: .04, decay: .1, at: .05})},
  equip: () => {burst({freq: 2600, q: 4, gain: .05, decay: .12}); burst({type: 'lowpass', freq: 400, gain: .08, decay: .08, at: .03})},
  coins: () => {for (const at of [0, .05, .11]) burst({freq: 3800 + random() * 1200, q: 6, gain: .04, decay: .09, at})},
  heal: () => {tone({freq: 587, gain: .035, decay: .25}); tone({freq: 880, gain: .025, decay: .3, at: .07})}
 };
 // Footsteps are rare (Director, 23 Dec 2026: hearing every step is annoying
 // on a large map). A change of footing is heard once; after that only an
 // occasional step, no closer than ~2.6 s at walk and ~5 s at run, each
 // re-pitched, re-timed and quietened at random through `vary`.
 let lastSurface = '', fresh = 0, lastStep = -9;
 let vary = {f: 1, g: 1, d: 1};
 api.footsteps = {falls: 0, heard: 0};
 api.step = (surface, v = 3) => {
  if (!api.on) return;
  api.footsteps.falls++;
  const t = ctx.currentTime, running = v > 4.2;
  if (surface !== lastSurface) {lastSurface = surface; fresh = 1}
  const gap = t - lastStep;
  let play = false;
  if (fresh > 0 && gap > .5) {fresh--; play = true}
  else if (gap > (running ? 5 : 2.6)) play = random() < (running ? .1 : .2);
  if (!play) return;
  lastStep = t; api.footsteps.heard++;
  vary = {f: .82 + random() * .36, g: (running ? .42 : .52) * (.7 + random() * .45), d: .8 + random() * .45};
  (STEPS[surface] || STEPS.grass)();
  vary = {f: 1, g: 1, d: 1};
 };
 api.cue = name => {if (api.on) CUES[name]?.()};
 // Inspection: which sources hold the voices, and how loud.
 api.voices = () => voices.map(v => ({id: v.src?.id, kind: v.src?.kind, near: +v.near.toFixed(3)}));
 // Per frame: {water: metres to the nearest water, beds: [{name, w}], town: 0..1}
 api.update = (dt, s) => {
  if (!ctx || !beds) return;
  const mix = {wind: 0, water: 0, rain: 0};
  const calls = new Map();
  for (const {name, w} of s.beds) {
   const b = BEDS[name] || BEDS.vale;
   mix.wind += (b.wind || 0) * w; mix.water += (b.water || 0) * w; mix.rain += (b.rain || 0) * w;
   for (const [k, every] of b.calls || []) calls.set(k, (calls.get(k) || 0) + w / every);
  }
  const river = max(mix.water * .5, exp(-max(0, s.water) / 14));
  // Long time constants: locations crossfade over a few seconds of walking.
  set(beds.wind.g.gain, .045 * mix.wind, 2); set(beds.wind.f.frequency, 300 + 260 * mix.wind, 2.5);
  set(beds.river.g.gain, .07 * river, 1); set(beds.riverLow.g.gain, .1 * river, 1);
  set(beds.rain.g.gain, .022 * mix.rain, 2.5); set(beds.rainBody.g.gain, .02 * mix.rain, 2.5);
  set(beds.crowd.gain, .03 * s.town, 1.8);
  placeVoices(dt);
  if (!api.on) return;
  for (const [k, rate] of calls) {timers[k] = (timers[k] ?? random() * 4) - dt; if (timers[k] <= 0) {timers[k] = -Math.log(1 - random() * .95) / max(.02, rate); CALLS[k]()}}
 };
 return api;
}
