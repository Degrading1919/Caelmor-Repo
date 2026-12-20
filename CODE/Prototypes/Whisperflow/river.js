import * as T from 'three';
import {canvas,Field,bank,far,R,sin,cos,PI,tau,color,abs,H} from './land.js';
export function run(scene){
 const target=new T.WebGLRenderTarget(640,360,{type:T.HalfFloatType});
 const mirror=new T.PerspectiveCamera();
 const u={reflection:{value:target.texture},time:{value:0}};
 const m=new T.ShaderMaterial({transparent:true,uniforms:u,depthWrite:false,
 vertexShader:`varying vec3 wp;varying vec4 cp;varying float edge;
 void main(){wp=position;edge=uv.x;cp=projectionMatrix*viewMatrix*vec4(position,1.);gl_Position=cp;}`,
 fragmentShader:`
 varying vec3 wp;varying vec4 cp;varying float edge;
 uniform sampler2D reflection;uniform float time;
 float hash(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
 float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
 return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+1.),f.x),f.y);}
 void main(){
 vec2 p=wp.xz;float t=time;
 vec2 a=p*vec2(1.4,7.)+vec2(t*.67,t*.15);
 a.y+=.7*sin(p.x*1.76-t)+n(p*.74+t*.23)*2.;
 float b=n(a)+.54*n(a*2.34+t*.23)+.34*n(a*4.7);
 float v=n(a*1.63-1.);
 vec2 uv=cp.xy/cp.w*.5+.5;
 vec3 refl=texture2D(reflection,clamp(vec2(uv.x,1.-uv.y)+vec2((v-.5)*.021,(b-.85)*.076),.002,.998)).rgb;
 float f=pow(1.-abs(normalize(cameraPosition-wp).y),3.);
 vec3 water=mix(vec3(.067,.136,.139),vec3(.055,.113,.149),smoothstep(.4,3.,edge));
 vec3 col=mix(water,refl,.3+f*.54)*(.61+b*.51);
 float foam=abs(edge-.19-.097*sin(p.x*3.+t)-.1*b);
 float flash=smoothstep(1.31,1.64,b)*(.38+.63*n(p+t*.12));
 float seam=abs(sin(p.y*1.17+sin(p.x*.27+t*.22)+b*.28+t*.07));
 col+=vec3(.71,.81,.86)*(.16+.72*smoothstep(.65,4.,edge))*(flash+.36*(1.-smoothstep(.0,.092,seam))*smoothstep(.38,.65,n(p*.68+vec2(.4*t,0.)))+.43*(1.-smoothstep(.02,.13,foam))*v);
 gl_FragColor=vec4(col,.245+.725*smoothstep(.48,2.7,edge));
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`});
 let g=new T.PlaneGeometry(1,1,450,32),p=g.attributes.position;
 for(let i=0;i<p.count;i++){
 let x=p.getX(i)*246,a=bank(x)-.4,b=far(x)+.4,z=a+(b-a)*(.5-p.getY(i));
 p.setXYZ(i,x,0,z);g.attributes.uv.setX(i,Math.min(z-a,b-z))}
 let o=new T.Mesh(g,m);o.name='Whisperflow Run';scene.add(o);
 return function reflect(r,c,t,update){
  u.time.value=t;if(!update)return;
  mirror.copy(c);mirror.position.y*=-1;
  let d=c.getWorldDirection(new T.Vector3());d.y*=-1;
  mirror.up.set(0,1,0);mirror.lookAt(mirror.position.clone().add(d));
  o.visible=false;r.setRenderTarget(target);r.render(scene,mirror);r.setRenderTarget(null);o.visible=true;
 }
}
export function craft(wreck=false){
 let s=new T.Group(),f=new Field(),L=wreck?2.41:4.2;
 function P(i,y,o=0){
 let t=i/8,h=(1-Math.pow(Math.abs(t),2.46));
 return [L*t,y*.76+.25*t*t,o*((wreck?.72:1.16)*(.61+y*.39)*h+.07)]}
 const wood=[0x5e4431,0x826344,0x493f32,0x8b7250,0x614b32,0x99734b];
 for(let a of [-1,1])for(let j=0;j<6;j++){
 let low=j/6,hi=low+.159;
 for(let i=-8;i<8;i++){
 if(wreck&&i>1&&i<5&&j>2&&a===1)continue;
 let c=color(wood[j],R(.79,1.04));
 f.quad(P(i,low,a),P(i+1,low,a),P(i+1,hi,a),P(i,hi,a),c);
 if(j===5)f.span(P(i,1,a),P(i+1,1,a),.064,.064,color(0xa08355),6);
 if(i%2===0)f.span(P(i,0,a*.91),P(i,1,a*.96),.046,.054,color(0x3c2a1c),5)
 }}
 for(let i=-8;i<8;i++){
 f.quad(P(i,0,1),P(i+1,0,1),P(i+1,0,-1),P(i,0,-1),color(0x564232));
 if(i%3===0)f.quad(P(i,.68,1),P(i+.46,.68,1),P(i+.46,.68,-1),P(i,.68,-1),color(0x927550))
 }
 for(let i of [-8,8])f.span(P(i,0),P(i,1.28),.115,.068,color(0x423625));
 s.add(f.mesh());return s
}
export function smoke(scene,x,y,z,flame){
 let group=new T.Group();scene.add(group);group.position.set(x,y,z);
 let puff=canvas(128,c=>{let p=c.createRadialGradient(64,64,0,64,64,64);p.addColorStop(0,'white');p.addColorStop(.36,'#ffffffb0');p.addColorStop(1,'#ffffff00');c.fillStyle=p;c.fillRect(0,0,128,128)});
 let cloud=Array.from({length:23},()=>new T.Sprite(new T.SpriteMaterial({map:puff,transparent:true,color:0xe1dbce,depthWrite:false})));
 group.add(...cloud);
 let sparks=[];
 if(flame){
 for(let j=0;j<12;j++){let o=new T.Mesh(new T.OctahedronGeometry(1),new T.MeshBasicMaterial({color:j%2?0xffab27:0xffef88}));o.position.set(R(-.25,.25),.43,R(-.18,.18));group.add(o);sparks.push(o)}
 let light=new T.PointLight(0xff8733,6,5);light.position.y=.87;group.add(light);
 let glow=new T.Sprite(new T.SpriteMaterial({map:puff,color:0xff8831,opacity:.44,blending:T.AdditiveBlending,transparent:true,depthWrite:false}));glow.scale.setScalar(1.86);glow.position.y=.49;group.add(glow);
 }
 return t=>{cloud.forEach((o,i)=>{let a=(t*.144+i/23)%1;o.position.set(-2.83*a*a+.32*sin(i*321+t)*a,.55+6*a,.53*a*cos(i*4+t));o.scale.setScalar(.28+2.36*a);o.material.opacity=.235*sin(a*PI)**.62});
 sparks.forEach((o,i)=>{o.scale.set(.095,.21+.172*sin(i+t*8.3),.088);o.rotation.z=.28*sin(t*8+i)})}
}
