// Procedural sound, presentation only (WebAudio, no recorded assets). Nothing
// starts until the player's first click or key press. Quiet by default; M or
// the Sound button mutes, and the choice is remembered on this browser.
//
//   footsteps  sparse: on a change of footing, then only now and then (never
//              every step at run), varied in pitch and level, voiced by surface:
//              road (grit), stone (town paving), boards (decks, jetties), grass,
//              water (shallows)
//   river      a low running-water bed whose level follows the distance to water
//   beds       ambience keyed by the location's climate preset (the same data
//              that drives its light): open vale, river landing, flood cloud,
//              plateau; a town murmur rises inside an inhabited area
//   cues       action start and finish, strike, hit, hurt, enemy windup,
//              defeat, journal progress, notices, interface clicks
const {min, max, random, exp} = Math;

// Bed recipes per climate preset name. wind/murmur/water are levels (0..1);
// calls are occasional voices: [kind, mean seconds between].
const BEDS = {
 vale: {wind: .5, calls: [['bird', 7]]},
 landing: {wind: .3, water: .25, calls: [['bird', 9], ['plover', 16]]},
 floodcloud: {wind: .55, water: .2, calls: [['drip', 1.1], ['gust', 14]]},
 plateau: {wind: .85, calls: [['gull', 11], ['gust', 9]]}
};

export function sound() {
 let ctx = null, master = null, noise = null, beds = null, enabled = localStorage.getItem('lowmark.sound') !== 'off', level = .35;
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
 function bed(type, freq, q = .7) {
  const s = src(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  f.type = type; f.frequency.value = freq; f.Q.value = q; g.gain.value = 0;
  s.connect(f).connect(g).connect(master); s.start(0, random() * 1.5);
  return {f, g};
 }
 function makeBeds() {
  return {wind: bed('lowpass', 380, .4), river: bed('bandpass', 520, .5), riverLow: bed('lowpass', 180, .6), murmur: bed('bandpass', 620, 1.4)};
 }
 const set = (p, v, tc = .4) => p.setTargetAtTime(v, ctx.currentTime, tc);
 // A short filtered noise burst.
 function burst({type = 'bandpass', freq = 1000, q = 1, gain = .3, attack = .004, decay = .08, at = 0, sweep = 0}) {
  freq *= vary.f; gain *= vary.g; decay *= vary.d;
  const t = ctx.currentTime + at, s = src(false), f = ctx.createBiquadFilter(), g = ctx.createGain();
  f.type = type; f.frequency.setValueAtTime(freq, t); if (sweep) f.frequency.exponentialRampToValueAtTime(max(40, freq * sweep), t + attack + decay);
  f.Q.value = q; g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + attack); g.gain.exponentialRampToValueAtTime(.0008, t + attack + decay);
  s.connect(f).connect(g).connect(master); s.start(t, random() * 1.6); s.stop(t + attack + decay + .05);
 }
 function tone({freq = 440, to = 0, type = 'sine', gain = .15, attack = .01, decay = .3, at = 0, vibrato = 0}) {
  freq *= vary.f; if (to) to *= vary.f; gain *= vary.g; decay *= vary.d;
  const t = ctx.currentTime + at, o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type; o.frequency.setValueAtTime(freq, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + attack + decay);
  if (vibrato) {const l = ctx.createOscillator(), lg = ctx.createGain(); l.frequency.value = vibrato; lg.gain.value = freq * .03; l.connect(lg).connect(o.frequency); l.start(t); l.stop(t + attack + decay + .05)}
  g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(gain, t + attack); g.gain.exponentialRampToValueAtTime(.0008, t + attack + decay);
  o.connect(g).connect(master); o.start(t); o.stop(t + attack + decay + .05);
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
  gust: () => burst({type: 'lowpass', freq: 520, q: .5, gain: .07, attack: .9, decay: 1.6, sweep: .6})
 };
 const CUES = {
  start: () => tone({freq: 520, gain: .04, decay: .09}),
  done: () => {tone({freq: 660, gain: .05, decay: .3}); tone({freq: 990, gain: .035, decay: .45, at: .09})},
  swing: () => burst({freq: 900, q: .7, gain: .1, attack: .03, decay: .14, sweep: 2.4}),
  hit: () => {burst({type: 'lowpass', freq: 260, q: 1, gain: .24, decay: .12}); burst({freq: 1800, q: 1.5, gain: .06, decay: .05})},
  miss: () => burst({freq: 1300, q: .8, gain: .05, attack: .02, decay: .12, sweep: .5}),
  hurt: () => {burst({type: 'lowpass', freq: 180, q: 1, gain: .3, decay: .18}); tone({freq: 140, to: 90, gain: .08, decay: .2})},
  windup: () => tone({freq: 210, to: 330, type: 'triangle', gain: .055, attack: .05, decay: .35}),
  defeat: () => {tone({freq: 300, to: 120, type: 'triangle', gain: .07, decay: .6}); burst({type: 'lowpass', freq: 220, gain: .14, attack: .02, decay: .3, at: .25})},
  progress: () => {for (const [f, at] of [[523, 0], [659, .12], [784, .24]]) tone({freq: f, gain: .045, decay: .5, at})},
  notice: () => tone({freq: 440, to: 392, gain: .04, decay: .25}),
  click: () => tone({freq: 880, gain: .02, attack: .002, decay: .04}),
  heal: () => {tone({freq: 587, gain: .035, decay: .25}); tone({freq: 880, gain: .025, decay: .3, at: .07})}
 };
 // Footsteps are sparse: the Director found one per footfall repetitive. A
 // change of footing is always heard (two steps on the new surface); after
 // that only an occasional step, at most one every ~1.1 s at walk and every
 // ~2.4 s at run, never two alike: each is re-pitched, re-timed and quietened
 // at random through `vary`.
 let lastSurface = '', fresh = 0, lastStep = -9;
 let vary = {f: 1, g: 1, d: 1};
 api.footsteps = {falls: 0, heard: 0};
 api.step = (surface, v = 3) => {
  if (!api.on) return;
  api.footsteps.falls++;
  const t = ctx.currentTime, running = v > 4.2;
  if (surface !== lastSurface) {lastSurface = surface; fresh = 2}
  const gap = t - lastStep;
  let play = false;
  if (fresh > 0 && gap > .28) {fresh--; play = true}
  else if (gap > (running ? 2.4 : 1.1)) play = random() < (running ? .18 : .32);
  if (!play) return;
  lastStep = t; api.footsteps.heard++;
  vary = {f: .82 + random() * .36, g: (running ? .5 : .62) * (.7 + random() * .45), d: .8 + random() * .45};
  (STEPS[surface] || STEPS.grass)();
  vary = {f: 1, g: 1, d: 1};
 };
 api.cue = name => {if (api.on) CUES[name]?.()};
 // Per frame: {water: metres to the nearest water, beds: [{name, w}], town: 0..1}
 api.update = (dt, s) => {
  if (!ctx || !beds) return;
  const mix = {wind: 0, water: 0};
  const calls = new Map();
  for (const {name, w} of s.beds) {
   const b = BEDS[name] || BEDS.vale;
   mix.wind += (b.wind || 0) * w; mix.water += (b.water || 0) * w;
   for (const [k, every] of b.calls || []) calls.set(k, (calls.get(k) || 0) + w / every);
  }
  const river = max(mix.water * .5, exp(-max(0, s.water) / 14));
  set(beds.wind.g.gain, .05 * mix.wind, .8); set(beds.wind.f.frequency, 300 + 260 * mix.wind, 1.5);
  set(beds.river.g.gain, .075 * river, .6); set(beds.riverLow.g.gain, .11 * river, .6);
  set(beds.murmur.g.gain, .018 * s.town, 1.2);
  if (!api.on) return;
  for (const [k, rate] of calls) {timers[k] = (timers[k] ?? random() * 4) - dt; if (timers[k] <= 0) {timers[k] = -Math.log(1 - random() * .95) / max(.02, rate); CALLS[k]()}}
 };
 return api;
}
