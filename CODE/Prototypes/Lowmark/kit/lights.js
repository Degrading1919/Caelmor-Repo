// Lamplight and fire for any location: lamp-glow sprites (one draw), animated
// flames that read as fire rather than cones (one instanced draw), chimney and
// brazier smoke (one instanced draw), contact shade under buildings, and the
// flicker used by light-pool requests. Night (0..1) comes from the location's
// climate; nothing here follows quests or a clock. Real lights stay with the
// shared LightPool: these are emissive stand-ins.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';

const {sin, PI} = Math;
const paint = (n, fn) => {const c = document.createElement('canvas'); c.width = c.height = n; fn(c.getContext('2d'), n); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; return t};

// Flicker factor for a light-pool request: {flicker: flicker(.011, .0037)}.
export const flicker = (a, b, depth = .14) => () => 1 - depth + depth * sin(performance.now() * a) * sin(performance.now() * b);

// Lamp halos as one Points draw. points: flat [x, y, z, ...]. Set night with .set(night).
export function glowPoints(points, {size = 2.6, color = 0xffb070, base = .1, gain = .55, name = 'Lamp glows'} = {}) {
 const tex = paint(64, c => {const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#fff2d0'); g.addColorStop(.18, '#ffc06acc'); g.addColorStop(.5, '#ff8a3033'); g.addColorStop(1, '#ff6a2000'); c.fillStyle = g; c.fillRect(0, 0, 64, 64)});
 const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(points, 3));
 const m = new T.PointsMaterial({map: tex, size, sizeAttenuation: true, transparent: true, depthWrite: false, blending: T.AdditiveBlending, color, opacity: 0, fog: true});
 const o = new T.Points(g, m); o.name = name; o.renderOrder = 6; o.frustumCulled = false; o.userData.ownMaterial = true;
 o.userData.set = night => {m.opacity = base + gain * night};
 return o;
}

// Flames: camera-facing (about Y) fire tongues drawn procedurally in the shader,
// licking upward with their own phase. list: [[x, y, z, height], ...] in the
// parent's frame (y is the flame's foot). time: ctx.time ({value}).
export function flames(list, time, {name = 'Flames', gain = 1} = {}) {
 const m = new T.ShaderMaterial({transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, fog: false,
  uniforms: {time, gain: {value: gain}},
  vertexShader: `attribute float phase;varying vec2 q;varying float ph;
  void main(){q=uv;ph=phase;
   vec4 c=modelMatrix*instanceMatrix*vec4(0.,0.,0.,1.);float s=length(instanceMatrix[1].xyz);
   vec3 right=normalize(vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]));
   vec3 w=c.xyz+right*position.x*s*.62+vec3(0.,1.,0.)*position.y*s;
   gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);}`,
  fragmentShader: `varying vec2 q;varying float ph;uniform float time;uniform float gain;
  float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
  void main(){
   float t=time*1.+ph*7.,y=q.y,x=(q.x-.5)*2.;
   // Sway grows up the flame; rising noise splits the top into tongues.
   x+=.22*y*sin(y*5.-t*7.)+.12*y*y*sin(t*11.3+ph*3.);
   float k=n(vec2(x*2.6+ph,y*3.2-t*3.4))*.65+n(vec2(x*5.3,y*6.-t*5.1))*.35;
   float w=smoothstep(0.,.2,y)*pow(max(0.,1.-y),.85)*1.05+.04;
   float d=abs(x)/w+(k-.45)*1.15*y+.2*(1.-smoothstep(0.,.12,y));
   float body=1.-smoothstep(.62,1.,d);
   float core=1.-smoothstep(.15,.55,d+y*.7);
   vec3 col=mix(vec3(.78,.16,.03),vec3(1.,.58,.14),body*(1.-y*.6));
   col=mix(col,vec3(1.,.93,.66),core);
   float a=body*(1.-smoothstep(.55,1.,y+k*.25))*gain;
   gl_FragColor=vec4(col*a,a);
  }`});
 const geo = new T.PlaneGeometry(1, 1).translate(0, .5, 0);
 const o = new T.InstancedMesh(geo, m, list.length), M = new T.Matrix4(), ph = new Float32Array(list.length);
 list.forEach(([x, y, z, h = .8], i) => {M.makeScale(h, h, h).setPosition(x, y, z); o.setMatrixAt(i, M); ph[i] = (i * .618) % 1});
 geo.setAttribute('phase', new T.InstancedBufferAttribute(ph, 1));
 o.name = name; o.renderOrder = 7; o.frustumCulled = false; o.castShadow = false; o.userData.ownMaterial = true;
 return o;
}

// Rising smoke: one instanced billboard draw for every column.
export class Smoke {
 constructor() {this.cols = []; this.n = 0; this.mesh = null; this.q = new T.Quaternion(); this.fq = new T.Quaternion(); this.m = new T.Matrix4(); this.p = new T.Vector3(); this.s = new T.Vector3()}
 // A column at (u, y, v) in the parent frame: n puffs rising `rise` metres, drifting `spread`.
 add(u, y, v, n = 8, rise = 5, spread = 1.6, op = .2) {this.cols.push({u, y, v, n, rise, spread, op, at: this.n}); this.n += n}
 build(name = 'Smoke', tint = 0xd6d0c4) {
  const puff = paint(128, c => {const p = c.createRadialGradient(64, 64, 0, 64, 64, 64); p.addColorStop(0, 'white'); p.addColorStop(.36, '#ffffffb0'); p.addColorStop(1, '#ffffff00'); c.fillStyle = p; c.fillRect(0, 0, 128, 128)});
  const m = new T.MeshBasicMaterial({map: puff, transparent: true, depthWrite: false, color: tint});
  m.onBeforeCompile = s => {s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'diffuseColor.a *= vColor.r;')};
  m.customProgramCacheKey = () => 'kit-smoke';
  const o = new T.InstancedMesh(new T.PlaneGeometry(1, 1), m, max1(this.n));
  o.instanceColor = new T.InstancedBufferAttribute(new Float32Array(max1(this.n) * 3), 3);
  o.frustumCulled = false; o.renderOrder = 7; o.name = name; o.userData.ownMaterial = true; o.castShadow = false;
  return this.mesh = o;
 }
 // parent: the group holding the mesh (for billboarding in its frame).
 update(t, cam, parent) {
  const o = this.mesh; if (!o) return;
  parent.getWorldQuaternion(this.fq); this.q.copy(this.fq).invert().multiply(cam.quaternion);
  const col = o.instanceColor.array;
  for (const c of this.cols) for (let i = 0; i < c.n; i++) {
   const a = (t * .11 + i / c.n) % 1, s = .3 + 2 * a * (c.spread / 2.4 * .6 + .4);
   this.p.set(c.u - c.spread * a * a + .25 * sin(i * 321 + t) * a, c.y + c.rise * a, c.v + .4 * a * Math.cos(i * 4 + t));
   this.m.compose(this.p, this.q, this.s.set(s, s, s)); o.setMatrixAt(c.at + i, this.m);
   col[(c.at + i) * 3] = c.op * sin(a * PI) ** .62;
  }
  o.instanceMatrix.needsUpdate = true; o.instanceColor.needsUpdate = true;
 }
}
const max1 = n => Math.max(1, n);

// Soft contact shade under buildings and heavy props: one merged mesh.
// list: [x, y, z, w, d, yaw]; strength 0..1.
let shadeTex = null;
export function contactShade(list, {strength = .75, name = 'Contact shade'} = {}) {
 shadeTex ??= paint(128, c => {const g = c.createRadialGradient(64, 64, 8, 64, 64, 64); g.addColorStop(0, 'rgba(22,16,10,.8)'); g.addColorStop(.55, 'rgba(26,18,10,.45)'); g.addColorStop(1, 'rgba(26,18,10,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128)});
 const m = new T.MeshBasicMaterial({map: shadeTex, transparent: true, depthWrite: false, opacity: strength, polygonOffset: true, polygonOffsetFactor: -3});
 m.name = 'Kit / contact shade';
 const o = new T.Mesh(mergeGeometries(list.map(([x, y, z, w, d, a = 0]) => new T.PlaneGeometry(w, d).rotateX(-PI / 2).rotateY(a).translate(x, y, z))), m);
 o.name = name; o.renderOrder = 2; o.userData.ownMaterial = true; return o;
}
