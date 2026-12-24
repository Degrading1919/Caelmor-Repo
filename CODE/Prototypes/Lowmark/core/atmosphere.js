// Location-driven atmosphere (Director ruling 2026-12-23): light and air belong
// to places, not to quest completion, progression, parties or a clock. Each
// location names a climate preset (or supplies its own); the vale's open-road
// air fills the space between them, and the walker crosses from one to the next
// by distance, so transitions follow the geography. The Whisperflow panel keeps
// its denser authored haze close to home.
import * as T from 'three';
import {smooth} from './world.js';

export const CLIMATES = {
 // Open vale between the towns: soft high-cloud afternoon.
 vale: {bg: 0xc7d4ce, fog: 0xadc4ce, density: .0056, sun: 0xffe2b3, sunI: 2.7, sky: 0xe0eeff, ground: 0xb79c82, hemiI: 1.55, dir: [-37, 49, 22], night: 0, water: 0},
 // Whisperflow Landing: the reviewed river afternoon; density rises with its haze.
 landing: {bg: 0xc7d4ce, fog: 0xadc4ce, density: .0056, near: .0108, sun: 0xffe2b3, sunI: 2.85, sky: 0xe0eeff, ground: 0xb79c82, hemiI: 1.58, dir: [-37, 49, 22], night: 0, water: 0},
 // Brookhollow: the low town under the flood's storm cloud, lamps lit early.
 floodcloud: {bg: 0x353f4e, fog: 0x34404f, density: .0042, sun: 0xff9a5c, sunI: .95, sky: 0x8295bb, ground: 0x3a312b, hemiI: .78, dir: [-62, 17, 30], night: 1, water: .38},
 // Greyharrow: wind-scoured plateau air, clear and cool, long shadows.
 plateau: {bg: 0xc9d3d6, fog: 0xb4c2c9, density: .0042, sun: 0xfff0d6, sunI: 2.6, sky: 0xd9e6f7, ground: 0xa89a88, hemiI: 1.42, dir: [-48, 38, 34], night: 0, water: 0},
 // Cutscene presets only (core/cutscene.js), never a place's light: the camp's night
 // at the high landing, and first light over the river (The True Line, WS4).
 nightcamp: {bg: 0x18202e, fog: 0x1c2534, density: .0105, sun: 0xff9a52, sunI: .62, sky: 0x4a5a80, ground: 0x2a2019, hemiI: .66, dir: [-24, 14, 28], night: 1, water: .55},
 firstlight: {bg: 0xe6c7a6, fog: 0xd8b89c, density: .0074, sun: 0xffc488, sunI: 2.15, sky: 0xefd6c0, ground: 0x9a826c, hemiI: 1.22, dir: [58, 15, -32], night: .25, water: .18}
};
const NUM = ['density', 'sunI', 'hemiI', 'night', 'water'], COL = ['bg', 'fog', 'sun', 'sky', 'ground'];

export class Atmosphere {
 constructor({scene, sun, hemi}) {
  Object.assign(this, {scene, sun, hemi});
  this.state = {...CLIMATES.vale};
  this.waters = new Set();
  this.c = Object.fromEntries(COL.map(k => [k, new T.Color()]));
  this.tmp = new T.Color();
  this.override = null;
 }
 get night() {return this.state.night}
 // weights: [{climate, w, home}] summing to at most 1; the vale fills the rest.
 // home (0..1) raises a climate's density toward its `near` value.
 update(dt, weights = []) {
  const list = this.override ? [{climate: CLIMATES[this.override] || this.override, w: 1}] : weights.filter(e => e.w > 0);
  const rest = Math.max(0, 1 - list.reduce((a, e) => a + e.w, 0));
  if (rest > 0) list.push({climate: CLIMATES.vale, w: rest});
  const total = list.reduce((a, e) => a + e.w, 0) || 1, s = this.state, {c} = this;
  for (const k of NUM) s[k] = 0;
  s.dir = [0, 0, 0];
  for (const k of COL) c[k].setRGB(0, 0, 0);
  for (const {climate: m, w, home = 0} of list) {
   const f = w / total;
   for (const k of NUM) s[k] += (k === 'density' && m.near ? m.density + (m.near - m.density) * home : m[k]) * f;
   m.dir.forEach((v, i) => s.dir[i] += v * f);
   for (const k of COL) c[k].add(this.tmp.set(m[k]).multiplyScalar(f));
  }
  this.scene.background.copy(c.bg);
  this.scene.fog.color.copy(c.fog);
  this.scene.fog.density = s.density;
  this.sun.color.copy(c.sun); this.sun.intensity = s.sunI;
  this.hemi.color.copy(c.sky); this.hemi.groundColor.copy(c.ground); this.hemi.intensity = s.hemiI;
  for (const m of this.waters) {if (m.uniforms.dusk) m.uniforms.dusk.value = s.water; if (m.uniforms.sky) m.uniforms.sky.value.copy(c.fog).lerp(c.sky, .3)}
 }
 // Sun placement relative to a shadow focus.
 place(sx, sz) {const [x, y, z] = this.state.dir; this.sun.position.set(sx + x, y, sz + z); this.sun.target.position.set(sx, 0, sz - 8); this.sun.target.updateMatrixWorld()}
}
