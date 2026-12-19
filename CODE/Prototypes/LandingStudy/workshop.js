import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';

export function random(seed=12345){
  return ()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
}
const rng=random();
export const mats={};
for(const [name,base,grain] of [
 ['oak',0x715039,1],['wear',0x997550,1],['reed',0xa08356,2],['lime',0xd8bc8f,0],
 ['canvas',0xc6a275,0],['grass',0x798041,2],['bank',0x72714c,0],['road',0x8c7556,0],
 ['iron',0x3b4141,0],['water',0x477270,1],['cloak',0x3f6260,0],['red',0x9d4d30,0]]){
 const c=document.createElement('canvas'); c.width=c.height=256;
 const ctx=c.getContext('2d'); const data=ctx.createImageData(256,256);
 const lines=Array.from({length:256},()=>rng()-.5);
 for(let i=0;i<65536;i++){
   let x=i%256,y=i>>8;
   let tint=1+(rng()-.5)*.21+.028*Math.cos(.049087*x+.024544*y)+.019*Math.sin(.073631*y+.049087*x);
   if(grain)tint+=lines[grain===1?y:x]*.34;
   for(let k=0;k<3;k++) data.data[4*i+k]=(base>>(16-8*k)&255)*tint;
   data.data[4*i+3]=255;
 }
 ctx.putImageData(data,0,0);
 const map=new T.CanvasTexture(c);map.wrapS=map.wrapT=T.RepeatWrapping;map.colorSpace=T.SRGBColorSpace;
 mats[name]=new T.MeshStandardMaterial({map,roughness:name==='water'?.28:.88,metalness:name==='iron'?.56:0});
 mats[name].name=name;
}
export function part(group,name,g,mat,x,y,z){
 const o=new T.Mesh(g,mats[mat]);o.position.set(x,y,z);o.name=name;
 o.castShadow=o.receiveShadow=true;group.add(o);return o;
}
export function box(group,name,m,x,y,z,w,h,d){
 const g=new T.BoxGeometry(w,h,d),uv=g.attributes.uv;
 for(let i=0;i<24;i++){
  const side=i>>3;
  let a=uv.getX(i)*(side===0?d:w), b=uv.getY(i)*(side===1?d:h);
  if(h>w && m==='oak') [a,b]=[b,a];
  uv.setXY(i,a*.65,b*.65);
 }
 return part(group,name,g,m,x,y,z);
}
function beam(group,id,m,a,b,width){
 const p=new T.Vector3(...a),q=new T.Vector3(...b),v=q.clone().sub(p);
 const mid=p.lerp(q,.5),o=box(group,id,m,...mid.toArray(),v.length(),width,width);
 o.quaternion.setFromUnitVectors(new T.Vector3(1,0,0),v.normalize());return o;
}
export function shelter(){
 const s=new T.Group();s.name='Toll_shelter';
 for(let x of [-3,0,3]){
   for(let z of [-2,2])box(s,'post_'+x+'_'+z,'oak',x,1.3,z,.22,3.2,.22);
   box(s,'tie_'+x,'oak',x,2.73,0,.2,.22,4.6);
 }
 for(let z of [-2,2]) box(s,'plate_'+z,'oak',0,2.85,z,6.6,.24,.26);
 setRoof(s,0,false);
 return s;
}
export function setRoof(s,sag,fringe){
 const rand=random(34);
 for(let sign of [-1,1]){
  const id='cover_'+sign;
  let o=s.getObjectByName(id);
  if(!o){o=part(s,id,new T.BoxGeometry(7,.32,3.4,24,1,3),'reed',0,3.8,sign*1.36);
   o.rotation.x=sign*Math.atan2(2,2.72)}
  const g=o.geometry,pos=g.attributes.position,uv=g.attributes.uv;
  if(!o.userData.initialZ)o.userData.initialZ=Array.from(pos.array).filter((_,i)=>i%3===2);
  if(!o.userData.initialY)o.userData.initialY=Array.from(pos.array).filter((_,i)=>i%3===1);
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i),drop=sag*Math.sin(Math.PI*(x+3)/3)**2;
    pos.setY(i,o.userData.initialY[i]-drop*Math.cos(o.rotation.x));
    pos.setZ(i,o.userData.initialZ[i]+drop*Math.sin(o.rotation.x));
    if(Math.abs(g.attributes.normal.getY(i))>.5)uv.setXY(i,x*1.25,pos.getZ(i)*.7);
  }
  pos.needsUpdate=uv.needsUpdate=true;g.computeVertexNormals();g.computeBoundingSphere();
  if(fringe&&!s.getObjectByName('skirt_'+sign)){
    const tuft=new T.Group();tuft.name='skirt_'+sign;s.add(tuft);
    for(let i=0;i<48;i++){
      let x=(i-23.5)*.145;
      let b=box(tuft,'bundle_'+i,'reed',x,2.84-sag*Math.sin(Math.PI*(x+3)/3)**2-rand()*.07,sign*2.67,.15,.21,.35+rand()*.26);
      b.rotation.x=o.rotation.x;
    }
  }
 }
}
export function fittings(s){
 for(let x of [-3,0,3])for(let sign of [-1,1]){
   beam(s,'rafter_'+x+'_'+sign,'oak',[x,2.75,sign*2.52],[x,4.61,0],.18);
   if(x)beam(s,'brace_'+x+'_'+sign,'wear',[x,1.87,2*sign],[x*.72,2.74,2*sign],.16);
 }
 box(s,'ridge','wear',0,4.94,0,7.16,.25,.28);
 for(let x of [-1.5,1.5]){
   box(s,'plaster_'+x,'lime',x,1.41,-2,2.86,2.52,.15);
   beam(s,'rear_brace_'+x,'oak',[x*1.9,.34,-1.88],[x*.12,2.64,-1.88],.16);
 }
 for(let i=0;i<20;i++)box(s,'deck_'+i,'wear',0,.06,(i-9.5)*.21,6.28,.22,.203);
 for(let x of [-2.85,0,2.85])box(s,'foot_'+x,'oak',x,-.13,0,.26,.43,4.2);
 for(let i=0;i<10;i++)box(s,'apron_'+i,'oak',0,-.27,(i-4.5)*.42,6.2,.44,.41);
 const wing=new T.Group();wing.name='front_panel';s.add(wing);
 box(wing,'infill','lime',0,1.34,2,2.8,2.36,.14);
 for(let y of [.26,2.47])box(wing,'band_'+y,'oak',0,y,2.08,2.84,.16,.17);
 const ramp=new T.Group();ramp.name='ramp';s.add(ramp);
 for(let i=0;i<10;i++)box(ramp,'step_'+i,'wear',0,.11-i*.023,2.19+i*.19,1.91,.16,.192);
 moveDoor(s,1);
}
export function moveDoor(s,side){
 s.getObjectByName('front_panel').position.x=-1.5*side;
 s.getObjectByName('ramp').position.x=1.5*side;
}
export function walls(s){
 s.updateMatrixWorld(true);
  const barriers=[];
 s.traverse(o=>{
  if(!/^(post_|infill|plaster_)/.test(o.name))return;
  const b=new T.Box3().setFromObject(o);
  barriers.push([b.min.x,b.min.z,b.max.x,b.max.z]);
 });
 return barriers;
}
export function cargo(){
 const p=new T.Group();p.name='grain_pallet';
 for(let z of [-.45,.45])box(p,'runner_'+z,'oak',0,.06,z,1.6,.12,.1);
 for(let i=0;i<7;i++)box(p,'slat_'+i,'wear',.23*(i-3),.16,0,.21,.09,1.18);
 for(let i=0;i<3;i++){
  const profile=[[.01,0],[.25,.025],[.34,.18],[.32,.48],[.23,.63],[.068,.72],[.13,.81]];
  const g=new T.LatheGeometry(profile.map(v=>new T.Vector2(...v)),12);
  const a=g.attributes.position;
  for(let j=0;j<a.count;j++)a.setX(j,a.getX(j)+.052*Math.sin(9*a.getY(j)+4*a.getZ(j)));
  g.computeVertexNormals();
  const x=[-.41,.33,.06][i],z=i===2?-.24:.2;
  part(p,'sack_'+i,g,'canvas',x,.206,z);
  part(p,'cord_'+i,new T.CylinderGeometry(.083,.094,.052,10),'oak',x,.92,z);
 }
 return p;
}
export function pier(){
 const p=new T.Group();p.name='drowned_jetty';const rand=random(444);
 for(let z of [-.86,.86]){
  box(p,'stringer_'+z,'oak',0,-.2,z,11,.26,.19);
  for(let i=0;i<5;i++){
    let x=i*2.6-5;
    part(p,'pile_'+i+'_'+z,new T.CylinderGeometry(.15,.18,2.45+rand()*.6,9),'oak',x,-.8,z*1.32);
    box(p,'strap_'+i+'_'+z,'iron',x,.28,z*1.32,.328,.11,.328);
  }
 }
 for(let i=0;i<32;i++){
  if(i===28||i===30)continue;
  box(p,'board_'+i,i%5?'wear':'oak',i*.342-5.29,0,rand()*.055,.331,.13,2.22+rand()*.13).rotation.x=(rand()-.5)*.035;
 }
 return p;
}
// Bake leaf transforms into one primitive per shared surface, keep source editable.
export function batch(source){
 source.updateMatrixWorld(true);
 const by=new Map(),dst=new T.Group();dst.name=source.name+'_batch';
 source.traverse(o=>{if(!o.isMesh)return;
  const m=o.material;
  if(!by.has(m))by.set(m,[]);
  by.get(m).push(o.geometry.clone().applyMatrix4(o.matrixWorld));
 });
 for(let [m,list] of by){const o=new T.Mesh(mergeGeometries(list),m);o.name=m.name;
  o.castShadow=o.receiveShadow=true;dst.add(o)}
 return dst;
}
export async function glb(obj){
 return new GLTFExporter().parseAsync(obj,{binary:true,onlyVisible:true});
}
