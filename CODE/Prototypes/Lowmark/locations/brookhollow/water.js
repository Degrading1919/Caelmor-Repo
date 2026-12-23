// Brookhollow's flood: still, silty water standing in the low lanes at night.
// Built on the shared river shader (core/terrain.js waterMaterial) so the two
// meet without a seam: same noise field, same sky mirror, same glints, with the
// silt pushed high and the body darker. On top of that it mirrors lit windows
// and lanterns (true mirror-point reflections, smeared by the ripple field) and
// carries ripple rings around posts, wrecks and waders. uv.x is depth (x5.5),
// uv.y fades the sheet into the river channel. Registered with the atmosphere.
import * as T from 'three';

export const LAMPS = 24, RINGS = 24;

export function floodMaterial(time) {
 const lamps = [], rings = [];
 for (let i = 0; i < LAMPS; i++) lamps.push(new T.Vector4(0, -99, 0, 0));
 for (let i = 0; i < RINGS; i++) rings.push(new T.Vector4(0, 0, 0, 0));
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
   vec3 deep=mix(vec3(.075,.14,.142),vec3(.06,.118,.15),smoothstep(.4,3.,e.x));
   vec3 mud=mix(vec3(.12,.1,.058),vec3(.04,.055,.04),smoothstep(.3,2.4,e.x));
   deep=mix(deep,mud,silt)*.7;
   vec3 col=mix(deep,sky*.6,(.08+f*.5)*(1.-.55*silt))*(.7+b*.36*(1.-.35*silt));
   col+=sky*.42*clamp(ring,0.,1.)*(.45+f);col*=1.-.35*clamp(-ring,0.,1.);
   float flash=smoothstep(1.3+.18*silt,1.62+.1*silt,b)*(.35+.6*n(p*.8+t*.1));
   col+=vec3(.7,.8,.85)*flash*(.3+.4*smoothstep(.5,3.,e.x))*(1.-.5*silt);
   // The atmosphere's dusk tops out at its preset's water value (.38): normalise it.
   float dk=clamp(dusk/.38,0.,1.);col*=1.-mix(.66,.21,near)*dk;   // toward the channel it brightens to the river's own dusk level
   // Lit windows and lanterns: the mirror image of each light, broken by the ripples.
   vec3 warm=vec3(0.);
   for(int i=0;i<${LAMPS};i++){vec4 L=lamps[i];if(L.w<=0.)continue;
    vec3 M=vec3(L.x,2.*wp.y-L.y,L.z);vec3 dir=M-cameraPosition;if(dir.y>=0.)continue;
    vec3 R=cameraPosition+dir*((wp.y-cameraPosition.y)/dir.y);
    vec2 d=p-R.xz;vec2 fw=normalize(R.xz-cameraPosition.xz+1e-4);
    float along=dot(d,fw),side=dot(d,vec2(-fw.y,fw.x));
    side+=(b-1.)*.18+ring*.12;
    float g=exp(-side*side*14.-along*along*.09)*(.55+.45*smoothstep(.95,1.35,b+.2*sin(along*6.-t*1.3)));
    warm+=vec3(1.,.62,.3)*g*L.w;}
   col+=warm*night*.36;
   float alpha=smoothstep(0.,.3,e.x)*(.86+.13*smoothstep(.2,1.2,e.x))*e.y;
   alpha=max(alpha,min(1.,length(warm)*night)*e.y*smoothstep(0.,.15,e.x));
   gl_FragColor=vec4(col,alpha);
   #include <tonemapping_fragment>
   #include <colorspace_fragment>
   #include <fog_fragment>
  }`});
 m.uniforms.time = time; m.uniforms.lamps = {value: lamps}; m.uniforms.rings = {value: rings}; m.name = 'Brookhollow flood';
 return m;
}
