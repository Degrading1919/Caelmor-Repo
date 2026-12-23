// Time of day follows each player's own story, not a clock. The True Line is an
// afternoon; The Flood Kitchen is tonight ("Tonight's is lower"); after it the
// river falls by morning. Each location may tint fog through atmosphere(),
// and the Whisperflow panel keeps its denser authored haze close to home.
import * as T from 'three';
import {smooth} from './world.js';

const P = {
 afternoon: {bg: 0xc7d4ce, fog: 0xadc4ce, density: .0108, far: .0056, sun: 0xffe2b3, sunI: 2.85, sky: 0xe0eeff, ground: 0xb79c82, hemiI: 1.58, dir: [-37, 49, 22], night: 0, water: 0},
 dusk: {bg: 0x46505f, fog: 0x56606e, density: .0098, far: .0068, sun: 0xff9a5c, sunI: .95, sky: 0x8295bb, ground: 0x3a312b, hemiI: .78, dir: [-62, 17, 30], night: 1, water: .38},
 morning: {bg: 0xd6ddd9, fog: 0xc8d2d1, density: .0094, far: .0058, sun: 0xfff1d8, sunI: 2.45, sky: 0xe7efff, ground: 0xa99a84, hemiI: 1.5, dir: [44, 31, 24], night: .12, water: 0}
};
// story: world.json's ordered [{after?: questId, phase}]; done: completed quest ids.
export const phaseOf = (story, done) => story.reduce((p, s) => !s.after || done?.includes(s.after) ? s.phase : p, 'afternoon');

export class Atmosphere {
 constructor({scene, sun, hemi}) {
  Object.assign(this, {scene, sun, hemi});
  this.from = this.to = 'afternoon'; this.k = 1;
  this.state = {...P.afternoon};
  this.waters = new Set();
  this.c = {bg: new T.Color(), fog: new T.Color(), sun: new T.Color(), sky: new T.Color(), ground: new T.Color()};
  this.override = null;
 }
 set(phase) {if (phase !== this.to) {this.from = this.current(); this.to = phase; this.k = 0}}
 current() {return this.k >= 1 ? this.to : this.from}
 get night() {return this.state.night}
 // home: 1 inside the Whisperflow haze, 0 out on the roads. tint: location override
 // {color, amount, density}: fog colour blend and an optional density cap.
 update(dt, home = 0, tint = null) {
  this.k = Math.min(1, this.k + dt / 3);
  const name = this.override || this.to, a = P[this.override ? name : this.from], b = P[name], t = this.override ? 1 : smooth(0, 1, this.k);
  const s = this.state;
  for (const key of ['density', 'far', 'sunI', 'hemiI', 'night', 'water']) s[key] = a[key] + (b[key] - a[key]) * t;
  s.dir = a.dir.map((v, i) => v + (b.dir[i] - v) * t);
  const {c} = this;
  for (const key of ['bg', 'fog', 'sun', 'sky', 'ground']) c[key].set(a[key]).lerp(new T.Color(b[key]), t);
  if (tint) c.fog.lerp(new T.Color(tint.color), tint.amount), c.bg.lerp(new T.Color(tint.color), tint.amount * .6);
  this.scene.background.copy(c.bg);
  this.scene.fog.color.copy(c.fog);
  // A location tint may also cap fog density (clear air over a lamplit town).
  let density = s.far + (s.density - s.far) * home;
  if (tint?.density !== undefined) density = Math.min(density, tint.density);
  this.scene.fog.density = density;
  this.sun.color.copy(c.sun); this.sun.intensity = s.sunI;
  this.hemi.color.copy(c.sky); this.hemi.groundColor.copy(c.ground); this.hemi.intensity = s.hemiI;
  for (const m of this.waters) {if (m.uniforms.dusk) m.uniforms.dusk.value = s.water; if (m.uniforms.sky) m.uniforms.sky.value.copy(c.fog).lerp(c.sky, .3)}
 }
 // Sun placement relative to a shadow focus.
 place(sx, sz) {const [x, y, z] = this.state.dir; this.sun.position.set(sx + x, y, sz + z); this.sun.target.position.set(sx, 0, sz - 8); this.sun.target.updateMatrixWorld()}
}
