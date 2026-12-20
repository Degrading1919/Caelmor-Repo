import * as T from 'three';
export const {sin,cos,PI,abs,max,min,hypot,sqrt}=Math, tau=PI*2;
let seed=2415;
export function R(a=0,b=1){seed=(Math.imul(1664525,seed)+1013904223)>>>0;return a+(b-a)*seed/4294967296}
export function smooth(a,b,x){let k=max(0,min(1,(x-a)/(b-a)));return k*k*(3-2*k)}
const heights=new Float32Array(await(await fetch('./bend.bin')).arrayBuffer());
export function land(x,z){
 let u=(2342+(x+z)*.70710678)/8-262,v=(282+(x-z)*.70710678)/8-8;
 u=max(0,min(u,65.999));v=max(0,min(v,56.999));
 let i=u|0,j=v|0,k=i+j*67,s=u-i,t=v-j;
 return ((1-s)*heights[k]+s*heights[k+1])*(1-t)+((1-s)*heights[k+67]+s*heights[k+68])*t-59.65;
}
export const bank=x=>.72*sin(x*.26)+.68*sin(x*.11)+.13*sin(x*.92)+.003*x*x*smooth(23,75,abs(x));
export const far=x=>21+sin(x*.177)*2.2+sin(x*.06)*3.7+bank(x)*.72;
export const lots=[
 ['toll',0,-9.3,3.61,2.6],['crew',12,-16,5.18,3.7],['grain',-20,-17,5.16,4.1],
 ['hut',-.7,-22,3.72,2.8],['boat',20,-6.8,3.68,2.9]];
export function H(x,z){
 const r=land(x,z),b=bank(x)-z,q=z-far(x),d=max(b,q);
 let h=.35*sin(.18*x+.22*z)+.29*sin(.32*z)+sin(x*.095)*.39;
 const j=smooth(2,38,d);
 const close=.47*min(1,d*.6)+d*.021+.05*sin(x*.52+z*.72)+.029*cos(x*1.9-z*1.41);
 let val=d<0?max(-1.45,d*.38)+.037*sin(x*1.84-z*1.51):close+j*(max(.83,r)+h-close)+.23*(1-j)*smooth(0,2,d)*(max(.1,r)+.28-close);
 val+=smooth(34,70,d)*(1.3+sin(x*.22+z*.11))*1.62;
 for(const [,a,c,w,l] of lots)val+= ( .49-c*.021-val)*(1-smooth(0,1.4,max(abs(x-a)-w,abs(z-c)-l)));
 if(abs(x-4)<2.6&&z>-4&&z<3)val+=(.51-val)*(1-smooth(1.1,2.6,abs(x-4)))*(smooth(-4,-2,z)*(1-smooth(-1,3,z)));
 return val;
}
export const roads=[
 [[-40,-90],[-27,-55],[-16,-35],[-11,-20],[-8.4,-10],[-5,-5],[1,-3.6],[4,0]],
 [[-22,-9],[-15,-8],[-8,-7],[-4,-5],[4,-5],[9,-9],[16,-9],[20,-3],[29,-5],[40,-3],[53,1],[67,7]],
 [[-9,-10],[-4,-13],[4,-14],[8,-9]],[[6,-7],[5,-15],[4,-25],[10,-39],[14,-65]],
 [[-9,-5],[-16,-4],[-28,-4],[-39,-1],[-56,4]]];
export const road=(x,z)=>{let m=1e4;for(let k=0;k<roads.length;k++){
 let pts=roads[k];for(let i=1;i<pts.length;i++){
 let [a,b]=pts[i-1],[c,d]=pts[i],u=c-a,v=d-b,t=max(0,min(1,((x-a)*u+(z-b)*v)/(u*u+v*v)));
 let f=(x-a-u*t)**2+(z-b-v*t)**2;m=min(m,f*(k===0?.56:k===4?2.3:1));}}
 return sqrt(m)};
export function yard(x,z){let d=road(x,z);for(const [,a,c,w,l] of lots)d=min(d,max(abs(x-a)-w+.9,abs(z-c)-l+.9));return min(d,hypot(x*.32,(z+5)*.7),hypot((x-12)*.6,z+10.5),hypot((x+12)*.47,z+7))}
export function canvas(n,paint){let p=document.createElement('canvas');p.width=p.height=n;paint(p.getContext('2d'),n);let m=new T.CanvasTexture(p);m.wrapS=m.wrapT=T.RepeatWrapping;m.colorSpace=T.SRGBColorSpace;m.anisotropy=4;return m}
export const color=(c,t=1)=>new T.Color(c).multiplyScalar(t);
export class Field{
 constructor(){this.p=[];this.c=[];this.uv=[]}
 tri(a,b,c,k,l=k,m=k,uv=[0,0,1,0,1,1]){this.p.push(...a,...b,...c);for(let v of [k,l,m])this.c.push(v.r,v.g,v.b);this.uv.push(...uv)}
 quad(a,b,c,d,k,l=k){this.tri(a,b,c,k,k,l);this.tri(a,c,d,k,l,l,[0,0,1,1,0,1])}
 span(a,b,r,s,col,n=7){
 let ax=new T.Vector3(...a),end=new T.Vector3(...b),dir=end.clone().sub(ax).normalize(),u=new T.Vector3(0,1,0);
 if(abs(dir.y)>.91)u.set(1,0,0);
 u.cross(dir).normalize();let v=dir.clone().cross(u);
 const pt=(i,p,w)=>p.clone().addScaledVector(u,w*cos(i*tau/n)).addScaledVector(v,w*sin(i*tau/n)).toArray();
 for(let i=0;i<n;i++){let d=col.clone().multiplyScalar(R(.79,1.15));this.quad(pt(i,ax,r),pt(i+1,ax,r),pt(i+1,end,s),pt(i,end,s),d);if(s>.04)this.tri(pt(i,end,s),pt(i+1,end,s),b,col)}
 }
 mesh(mat=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide})){
 let g=new T.BufferGeometry();
 for(let [k,v,n] of [['position',this.p,3],['color',this.c,3],['uv',this.uv,2]])g.setAttribute(k,new T.Float32BufferAttribute(v,n));
 g.computeVertexNormals();this.p=this.c=this.uv=null;let o=new T.Mesh(g,mat);o.castShadow=o.receiveShadow=true;return o}
}
export function grit(){
return canvas(512,(c,n)=>{
 c.fillStyle='#dfdad0';c.fillRect(0,0,n,n);
 for(let i=0;i<37000;i++){
  let x=R(0,n),y=R(0,n),w=i<900?R(3,16):R(.5,3),h=w*R(.3,1);
  c.fillStyle=R()<.45?'#372c20':'#fffef4';c.globalAlpha=R(.04,i<900?.095:.36);c.fillRect(x,y,w,h);
  if(i%7===0){c.globalAlpha=.29;c.fillStyle='#fff9de';c.fillRect(x,y,w,.71)}
 }
})}
export function terrain(){
 let g=new T.PlaneGeometry(246,196,410,332).rotateX(-PI/2);let p=g.attributes.position,c=[];
 for(let i=0;i<p.count;i++){
 let x=p.getX(i),z=p.getZ(i); x*=.51+.49*(x/123)**2;z*=.51+.49*(z/98)**2;p.setX(i,x);p.setZ(i,z);let h=H(x,z),d=yard(x,z),a=sin(.53*x+.42*z)*.38+cos(.91*z)*.3+sin(x*1.12+z*.52)*.32;
 let path=smooth(.32,2.05,d+R(-.39,.39)+a*.31);
 let shade=color(0x987e65).lerp(color(0x777e33).lerp(color(0xaba34c),.42+.45*a),path);
 shade.lerp(color(0x746454),1-smooth(-.3,.52,h)).multiplyScalar(R(.83,1.1)*(.92+a*.13));
 for(let [,a,b,w,l] of lots)shade.multiplyScalar(.47+.53*smooth(-.4,1,max(abs(x-a)-w+.34,abs(z-b)-l+.35)));
 c.push(...shade.toArray());p.setY(i,h);g.attributes.uv.setXY(i,x/4,z/4)}
 g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();
 let gr=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,map:grit(),roughness:.95}));gr.receiveShadow=true;return gr;
}
