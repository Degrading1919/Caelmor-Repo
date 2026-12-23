// Shared water pieces for any location: a still-water material for flooded
// lanes, ponds and basins that meets the shared river shader (core/terrain.js)
// without a seam; a feed that mirrors the nearest lamps in it and rings ripples
// round posts, hulls and waders; and wet-margin helpers for the land beside it.
// The material reads uv.x as depth (metres x 5.5) and uv.y as the fade into a
// river channel, plus an optional `rv` attribute (nearness to the channel).
// Register the material with ctx.atmosphere.waters so the climate drives it.
import * as T from 'three';

export const LAMPS = 24, RINGS = 24;

// opts: {name, body (deep colour), silt (mud colour), dark (how far the climate's
// water value darkens it, 0..1)}.
export function stillWater(time, {name = 'Still water', body = [.075, .14, .142], silt = [.12, .1, .058], dark = .66} = {}) {
 const lamps = [], rings = [];
 for (let i = 0; i < LAMPS; i++) lamps.push(new T.Vector4(0, -99, 0, 0));
 for (let i = 0; i < RINGS; i++) rings.push(new T.Vector4(0, 0, 0, 0));
 const v3 = a => `vec3(${a.map(x => x.toFixed(4)).join(',')})`;
 const m = new T.ShaderMaterial({transparent: true, depthWrite: false, fog: true,
  uniforms: T.UniformsUtils.merge([T.UniformsLib.fog, {time: {value: 0}, sky: {value: new T.Color(0xb9cdd2)}, dusk: {value: 0}, night: {value: 0}}]),
  vertexShader: `attribute float rv;varying vec3 wp;varying vec2 e;varying float near;
  #include <fog_pars_vertex>
  void main(){wp=(modelMatrix*vec4(position,1.)).xyz;e=uv;near=rv;vec4 mvPosition=viewMatrix*vec4(wp,1.);gl_Position=projectionMatrix*mvPosition;
  #include <fog_vertex>
  }`,
  fragmentShader: `varying vec3 wp;varying vec2 e;varying float near;uniform float time;uniform vec3 sky;uniform float dusk;uniform float night;
  uniform vec4 lamps[${LAMPS}];uniform vec4 rings[${RINGS}];
  #include <fog_pars_fragment>
  float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
  void main(){
   vec2 p=wp.xz;float t=time;
   // Ripple rings: expanding, fading wavelets around anything standing in the water.
   float ring=0.;vec2 push=vec2(0.);
   for(int i=0;i<${RINGS};i++){vec4 r=rings[i];if(r.w<=0.)continue;vec2 d=p-r.xy;float l=length(d);if(l>r.z*3.2)continue;
    float ph=l*5.5-t*(2.4+r.w)+r.x;float w=sin(ph)*exp(-l/r.z)*smoothstep(.04,.25,l)*r.w;ring+=w;push+=d/max(l,.01)*w;}
   // Still water: the river's field, slowed right down.
   vec2 a=p*vec2(1.1,1.6)+vec2(t*.09,t*.05)+push*.35;a+=n(p*.5+t*.03)*2.;
   float b=n(a)+.54*n(a*2.34+t*.11)+.34*n(a*4.7)+ring*.35;
   vec3 v=normalize(cameraPosition-wp);
   float f=pow(1.-abs(v.y),3.);
   float silt=mix(.62+.25*n(p*.15+vec2(t*.01,-t*.007)),.3,near);
   vec3 deep=mix(${v3(body)},${v3(body)}*vec3(.8,.84,1.06),smoothstep(.4,3.,e.x));
   vec3 mud=mix(${v3(silt)},${v3(silt)}*vec3(.33,.55,.69),smoothstep(.3,2.4,e.x));
   deep=mix(deep,mud,silt)*.7;
   vec3 col=mix(deep,sky*.6,(.08+f*.5)*(1.-.55*silt))*(.7+b*.36*(1.-.35*silt));
   col+=sky*.42*clamp(ring,0.,1.)*(.45+f);col*=1.-.35*clamp(-ring,0.,1.);
   float flash=smoothstep(1.3+.18*silt,1.62+.1*silt,b)*(.35+.6*n(p*.8+t*.1));
   col+=vec3(.7,.8,.85)*flash*(.3+.4*smoothstep(.5,3.,e.x))*(1.-.5*silt);
   // The climate's water value (dusk) darkens the body; toward a channel it eases to the river's own level.
   float dk=clamp(dusk/.38,0.,1.);col*=1.-mix(${dark.toFixed(3)},.21,near)*dk;
   // Lit windows and lanterns: the mirror image of each light, broken by the ripples.
   vec3 warm=vec3(0.);
   for(int i=0;i<${LAMPS};i++){vec4 L=lamps[i];if(L.w<=0.)continue;
    vec3 M=vec3(L.x,2.*wp.y-L.y,L.z);vec3 dir=M-cameraPosition;if(dir.y>=0.)continue;
    vec3 R=cameraPosition+dir*((wp.y-cameraPosition.y)/dir.y);
    vec2 d=p-R.xz;vec2 fw=normalize(R.xz-cameraPosition.xz+1e-4);
    float along=dot(d,fw),side=dot(d,vec2(-fw.y,fw.x));
    // A thin vertical streak, not a pool: narrow across the view, broken into
    // dashes by the wave field along it, and fading with distance from the
    // lamp's foot so a high lamp does not lay a beam across the whole lane.
    side+=(b-1.)*.11+ring*.08;
    float wid=.04+.012*abs(along);
    float g=exp(-side*side/(wid*wid))*exp(-along*along*.07);
    float dash=smoothstep(.15,.7,sin(along*7.3+b*5.-t*1.6)*.5+.5)*smoothstep(.8,1.3,b+.25);
    float foot=length(p-L.xz);float fade=1./(1.+foot*foot*.06);
    warm+=vec3(1.,.64,.32)*g*(.25+.75*dash)*fade*L.w;}
   warm=min(warm*night*.5,vec3(.35));
   col+=warm;
   float alpha=smoothstep(0.,.3,e.x)*(.86+.13*smoothstep(.2,1.2,e.x))*e.y;
   alpha=max(alpha,min(1.,length(warm)*2.)*e.y*smoothstep(0.,.15,e.x));
   gl_FragColor=vec4(col,alpha);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   #include <fog_fragment>
  }`});
 m.uniforms.time = time; m.uniforms.lamps = {value: lamps}; m.uniforms.rings = {value: rings}; m.name = name;
 return m;
}

// Feeds a stillWater material the lamps and ripple sources nearest the camera.
// Sources are given in the location frame (`frame` is the Three group that
// holds them); `o` makes a ripple follow a moving object, which only rings
// while it stands below `level` + .1.
export class WaterFeed {
 constructor(mat, frame, level) {Object.assign(this, {mat, frame, level}); this.mirrors = []; this.rings = []; this.n = 0; this.nearL = []; this.nearR = []; this.v = new T.Vector3(); this.cam = new T.Vector3()}
 mirror(u, y, v, k = 1) {this.mirrors.push([u, y, v, k])}
 ripple(u, v, rad = .5, k = .6, o = null) {this.rings.push({u, v, rad, k, o})}
 clear() {this.mirrors.length = 0; this.rings.length = 0; this.nearL = []; this.nearR = []}
 update(cam, {reach = 75, ringReach = 50} = {}) {
  const {frame, mat, v: w} = this, c = this.cam.copy(cam.position); frame.worldToLocal(c);
  if (this.n++ % 8 === 0) {
   const d2 = (u, v) => (u - c.x) ** 2 + (v - c.z) ** 2;
   this.nearL = this.mirrors.filter(m => d2(m[0], m[2]) < reach * reach).sort((a, b) => d2(a[0], a[2]) - d2(b[0], b[2])).slice(0, LAMPS);
   for (const s of this.rings) {const q = s.o?.position; s.d = d2(q ? q.x : s.u, q ? q.z : s.v)}
   this.nearR = this.rings.filter(s => s.d < ringReach * ringReach).sort((a, b) => a.d - b.d).slice(0, RINGS);
  }
  const L = mat.uniforms.lamps.value, R = mat.uniforms.rings.value;
  for (let i = 0; i < LAMPS; i++) {const m = this.nearL[i]; if (!m) {L[i].w = 0; continue} w.set(m[0], m[1], m[2]); frame.localToWorld(w); L[i].set(w.x, w.y, w.z, m[3])}
  for (let i = 0; i < RINGS; i++) {
   const s = this.nearR[i]; if (!s) {R[i].w = 0; continue}
   const q = s.o?.position, u = q ? q.x : s.u, v = q ? q.z : s.v, wet = !q || q.y < this.level + .1 ? 1 : 0;
   w.set(u, this.level, v); frame.localToWorld(w); R[i].set(w.x, w.z, s.rad, s.k * wet);
  }
 }
}

// 0..1 wetness of ground at height h beside water at `level`: soaked at the
// waterline, drying over `reach` metres of rise. Use in a location's shade().
export const wetness = (h, level, reach = .45) => {const t = (h - level) / reach; return t < -.2 ? 0 : t > 1 ? 0 : 1 - Math.max(0, t) ** 1.5};

// Tide mark: a dark wet band round a footprint, softening upward. ring: closed
// list of [x, z] corners in the building's frame; R(x, y, z) maps to the target
// frame; y0 the waterline; returns {p, c} arrays (positions, RGBA colours) to
// append to a transparent vertex-coloured mesh (see tideMaterial()).
export function tideBand(ring, R, y0, {heights = [-.1, .5, 1.25], tone = [.075, .062, .045], alpha = [.92, .62, 0], out = {p: [], c: []}} = {}) {
 for (let q = 0; q + 1 < ring.length; q++) for (let s = 0; s + 1 < heights.length; s++) {
  const [a0, b0] = ring[q], [a1, b1] = ring[q + 1], y1 = y0 + heights[s], y2 = y0 + heights[s + 1], al0 = alpha[s], al1 = alpha[s + 1];
  for (const [x, y, z] of [[a0, y1, b0], [a1, y1, b1], [a1, y2, b1], [a0, y1, b0], [a1, y2, b1], [a0, y2, b0]]) out.p.push(...R(x, y, z));
  for (const al of [al0, al0, al1, al0, al1, al1]) out.c.push(...tone, al);
 }
 return out;
}
export function tideMaterial() {
 const m = new T.MeshLambertMaterial({vertexColors: true, transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1});
 m.name = 'Kit / tide mark'; return m;
}
export function tideMesh({p, c}, name = 'Tide marks') {
 const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('color', new T.Float32BufferAttribute(c, 4)); g.computeVertexNormals();
 const o = new T.Mesh(g, tideMaterial()); o.name = name; o.renderOrder = 3; o.userData.ownMaterial = true; return o;
}

// Dark waterline rings round hulls sitting in the water: [x, z, halfLength, halfBeam, y].
export function hullRings(list, name = 'Hull waterlines') {
 const g = [];
 for (const [x, z, L, w, y] of list) {
  const ring = new T.RingGeometry(.86, 1.22, 40, 1).rotateX(-Math.PI / 2), p = ring.attributes.position, c = [];
  for (let i = 0; i < p.count; i++) {const px = p.getX(i), pz = p.getZ(i), rr = Math.hypot(px, pz); p.setXYZ(i, x + px * (w + .2), y, z + pz * (L + .25)); c.push(.04, .05, .05, rr < 1 ? .85 : 0)}
  ring.setAttribute('color', new T.Float32BufferAttribute(c, 4)); ring.deleteAttribute('uv'); ring.deleteAttribute('normal'); g.push(ring);
 }
 const geo = g.length > 1 ? mergeList(g) : g[0];
 const o = new T.Mesh(geo, new T.MeshBasicMaterial({vertexColors: true, transparent: true, depthWrite: false, fog: true}));
 o.name = name; o.renderOrder = 3; o.userData.ownMaterial = true; return o;
}
function mergeList(list) {
 let n = 0; for (const g of list) n += g.index ? g.index.count : g.attributes.position.count;
 const P = [], C = [];
 for (const g of list) {const q = g.index ? g.toNonIndexed() : g; P.push(...q.attributes.position.array); C.push(...q.attributes.color.array)}
 const out = new T.BufferGeometry(); out.setAttribute('position', new T.Float32BufferAttribute(P, 3)); out.setAttribute('color', new T.Float32BufferAttribute(C, 4)); void n; return out;
}

// Contact-only foam: soft, broken, slowly crawling foam hugging whatever stands
// in the water, never free-floating sheets. list: [x, z, halfX, halfZ, yaw, y,
// round (0 box .. 1 ellipse)] in the target frame; width: how far the foam
// reaches out from the contact edge (m); opacity 0.3-0.5 reads as foam.
export function contactFoam(list, {width = .35, opacity = .32, name = 'Contact foam', time = null} = {}) {
 const P = [], Q = [], B = [], I = [];
 for (const [x, z, hx, hz, yaw = 0, y = 0, round = 0] of list) {
  const c = Math.cos(yaw), s = Math.sin(yaw), ex = hx + width * 1.6, ez = hz + width * 1.6, n = P.length / 3;
  for (const [lx, lz] of [[-ex, -ez], [ex, -ez], [ex, ez], [-ex, ez]]) {P.push(x + lx * c + lz * s, y + .012, z - lx * s + lz * c); Q.push(lx, lz); B.push(hx, hz, round)}
  I.push(n, n + 2, n + 1, n, n + 3, n + 2);
 }
 const g = new T.BufferGeometry();
 g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('local', new T.Float32BufferAttribute(Q, 2)); g.setAttribute('box', new T.Float32BufferAttribute(B, 3)); g.setIndex(I);
 const m = new T.ShaderMaterial({transparent: true, depthWrite: false, fog: true, polygonOffset: true, polygonOffsetFactor: -2,
  uniforms: T.UniformsUtils.merge([T.UniformsLib.fog, {time: {value: 0}, width: {value: width}, opacity: {value: opacity}}]),
  vertexShader: `attribute vec2 local;attribute vec3 box;varying vec2 l;varying vec3 bx;varying vec2 wp;
  #include <fog_pars_vertex>
  void main(){l=local;bx=box;vec4 w=modelMatrix*vec4(position,1.);wp=w.xz;vec4 mvPosition=viewMatrix*w;gl_Position=projectionMatrix*mvPosition;
  #include <fog_vertex>
  }`,
  fragmentShader: `varying vec2 l;varying vec3 bx;varying vec2 wp;uniform float time;uniform float width;uniform float opacity;
  #include <fog_pars_fragment>
  float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
  void main(){
   vec2 q=abs(l)-bx.xy;float dBox=length(max(q,0.))+min(max(q.x,q.y),0.);
   float dEl=(length(l/max(bx.xy,vec2(.05)))-1.)*min(bx.x,bx.y);
   float d=mix(dBox,dEl,bx.z);
   if(d<-.02)discard;
   float k=n(wp*7.+vec2(time*.21,-time*.17))*.6+n(wp*17.-time*.3)*.4;
   float reach=width*(.55+.7*n(wp*1.7+time*.05));
   float a=smoothstep(-.02,.03,d)*(1.-smoothstep(reach*.25,reach,d))*smoothstep(.4,.75,k+.2*(1.-d/reach));
   if(a<.01)discard;
   gl_FragColor=vec4(vec3(.56,.6,.58),a*opacity);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   #include <fog_fragment>
  }`});
 if (time) m.uniforms.time = time;
 m.name = 'Kit / contact foam';
 const o = new T.Mesh(g, m); o.name = name; o.renderOrder = 3; o.userData.ownMaterial = true; return o;
}

// Wrack: a tangle of flood debris caught against something (a post, a fence, a
// corner) on a Mesher k at (x, y = water level, z), facing a (the side the
// current pushes from). Broken planks with split ends, barrel staves, reed
// straw and sticks, sometimes a basket. Returns the foam footprint
// [x, z, hx, hz, yaw, y, round] for contactFoam().
export function wrack(k, x, y, z, a = 0, {r = .9, seed = 1, basket = false} = {}) {
 let s = (seed * 2654435761) >>> 0 || 1; const rr = (lo = 0, hi = 1) => {s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return lo + ((s >>> 0) / 4294967296) * (hi - lo)};
 const wood = [0x6f5139, 0x8a6a48, 0x5b4330, 0x9d7a52, 0x4b3a2a], C = (h, f = 1) => new T.Color(h).multiplyScalar(f);
 k.push(x, y, z, a);
 // Planks: two pieces each, the break offset and slightly kinked, riding half-sunk.
 for (let i = 0; i < 3 + (seed % 3); i++) {
  const L = rr(.7, 1.9), w = rr(.12, .24), ry = rr(-.9, .9), px = rr(-r, r) * .6, pz = rr(-.2, .35) * r, tone = C(wood[(seed + i) % 5], rr(.7, 1));
  const cut = L * rr(.35, .65);
  k.box('oak', px - Math.cos(ry) * (L - cut) / 2, .014, pz + Math.sin(ry) * (L - cut) / 2, cut, .045, w, tone, {ry, a: rr(-.06, .06)});
  k.box('oak', px + Math.cos(ry) * cut / 2, .01, pz - Math.sin(ry) * cut / 2, L - cut - .04, .045, w * rr(.7, 1), tone, {ry: ry + rr(-.18, .18), rx: rr(-.05, .05)});
 }
 // Barrel staves: narrow curved slats.
 for (let i = 0; i < 4; i++) {const ry = rr(0, Math.PI), px = rr(-r, r) * .7, pz = rr(-.1, .4) * r; for (let j = 0; j < 3; j++) k.box('oak', px + j * .05 * Math.cos(ry), .012 + .015 * Math.sin(j * 1.4), pz - j * .05 * Math.sin(ry), .07, .02, .62, C(0x6f5139, rr(.75, 1)), {ry, a: (j - 1) * .18})}
 // Reed straw and sticks matted along the face.
 for (let i = 0; i < 26; i++) {const ry = rr(-.6, .6) + (i % 2 ? Math.PI / 2 : 0), px = rr(-r, r), pz = rr(-.05, .3) * r; k.box('straw', px, .02, pz, rr(.25, .8), .015, .03, C(rr() < .7 ? 0x9a8a5a : 0x4b3d2c, rr(.8, 1.2)), {ry})}
 for (let i = 0; i < 5; i++) k.span('oak', [rr(-r, r), -.02, rr(0, .4) * r], [rr(-r, r), .01, rr(0, .4) * r], .018, .014, C(0x4b3a2a), 4);
 if (basket) {k.push(rr(-.3, .3) * r, -.12, .25 * r, rr(0, 3), .25, 0); k.lathe('straw', 0, 0, 0, [[0, 0], [.22, .03], [.27, .28], [.25, .3]], 10, C(0x9a7b4f)); k.pop()}
 k.pop();
 return [x, z, r * .7, r * .22, a, y, .6];
}
