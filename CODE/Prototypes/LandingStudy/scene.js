import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {random,mats,part,box,shelter,setRoof,fittings,moveDoor,walls,cargo,pier,batch,glb} from './workshop.js';
const query=new URLSearchParams(location.search), study=query.has('study');
const renderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:study});
renderer.setSize(innerWidth,innerHeight);document.body.appendChild(renderer.domElement);
renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFShadowMap;
const gl=renderer.getContext(), ext=gl.getExtension('WEBGL_debug_renderer_info');
const device=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unknown';
const scene=new T.Scene(),camera=new T.PerspectiveCamera(58,innerWidth/innerHeight,.1,420);
scene.background=new T.Color(0xb9c6b9);scene.fog=new T.Fog(0xb9c6b9,24,65);
const sun=new T.DirectionalLight(0xffebcd,2.16);sun.position.set(-12,18,9);
sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-19,right:19,top:19,bottom:-19,near:.1,far:65});
sun.shadow.normalBias=.018;sun.shadow.bias=-.0003;
scene.add(new T.HemisphereLight(0xf1f4ff,0xa69c89,1.55),sun);
const src=new Float32Array(await (await fetch('.work/terrain.bin')).arrayBuffer());
function H(x,z){
 const u=(386+x)/8,v=(317-z)/8,i=Math.floor(u),j=Math.floor(v);
 const a=j*97+i,s=u-i,t=v-j;
 return (src[a]*(1-s)+src[a+1]*s)*(1-t)+(src[a+97]*(1-s)+src[a+98]*s)*t-61;
}
const y0=H(0,0);
const terrain=new T.PlaneGeometry(768,384,96,48).rotateX(-Math.PI/2).translate(-2,-61,125);
const pa=terrain.attributes.position,uv=terrain.attributes.uv;
for(let i=0;i<pa.count;i++){
 const x=pa.getX(i),z=pa.getZ(i);
 pa.setY(i,src[(48-Math.floor(i/97))*97+i%97]-61);
 uv.setXY(i,x*.31,z*.31);
}
terrain.computeVertexNormals();
const env=new T.Group();scene.add(env);
const ground=part(env,'F01_G01',terrain,'bank',0,0,0);ground.castShadow=false;
const river=part(env,'Whisperflow',new T.PlaneGeometry(170,202).rotateX(-Math.PI/2),'water',41,-1.37,56);
river.castShadow=false;
function track(name,points,width){
 let a=[],idx=[],uv=[];
 for(let i=0;i<points.length;i++){
  const [x,z]=points[i],l=points[Math.max(0,i-1)],r=points[Math.min(i+1,points.length-1)];
  const dx=r[0]-l[0],dz=r[1]-l[1],k=width/Math.hypot(dx,dz);
  for(let f of [-1,1]){
   const X=x+f*dz*k,Z=z-f*dx*k;
   a.push(X,H(X,Z)+.036,Z);uv.push(f,i*.28);
  }
  let j=i*2;if(i)idx.push(j-2,j-1,j,j,j-1,j+1);
 }
 let g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(a,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 g.setIndex(idx);g.computeVertexNormals();mats.road.side=T.DoubleSide;
 part(env,name,g,'road',0,0,0);
}
track('cart_track',Array.from({length:101},(_,i)=>[i-80,7+5*Math.sin((80-i)*.03)]),1.65);
track('threshold',Array.from({length:7},(_,i)=>[-1.5,2+i]),1.16);
let structure=shelter();structure.position.y=y0;
const supports=()=>JSON.stringify(structure.children.filter(o=>!o.name.startsWith('cover')&&!o.name.startsWith('skirt')).map(o=>[o.name,o.position,o.rotation,Array.from(o.geometry.attributes.position.array)]));
const initial=supports(),unit=cargo(),jet=pier();
const props=new T.Group();scene.add(props);props.add(structure);
const load=new GLTFLoader(),manual={};
async function getModel(id){
 const start=performance.now();
 let file=await fetch('.work/'+id+'.glb');if(!file.ok)return null;
 const data=await file.arrayBuffer(),o=(await load.parseAsync(data,'')).scene;
 o.traverse(m=>{if(m.isMesh)m.castShadow=m.receiveShadow=true;});
 const bounds=new T.Box3().setFromObject(o), c=bounds.getCenter(new T.Vector3());
 o.position.sub(new T.Vector3(c.x,bounds.min.y,c.z));
 const parent=new T.Group();parent.name=id;parent.add(o);manual[id]=parent;
 return [id,data.byteLength,performance.now()-start,bounds.getSize(new T.Vector3()).toArray()];
}
const times=await Promise.all((study?['frame0','frame1','carter']:['carter']).map(getModel));
const positions={carter:[-16,16],store:[7.31,40.08]};
async function stream(x,z){
 const [X,Z]=positions.store;
 if(Math.hypot(x-X,z-Z)<43){
   if(!manual.store){
     const log=await getModel('store');if(!log)return;
     times.push(log);manual.store.position.set(X,H(X,Z)-1,Z);
   }
   env.add(manual.store);
 }else if(manual.store)env.remove(manual.store);
 return Boolean(manual.store?.parent);
}
for(let [name,x,z] of [['carter',-16,16]]){
 const o=manual[name];if(o){o.position.set(x,H(x,z)-(name==='store'?1:0),z);env.add(o)}
}
jet.position.set(4,-.91,86);env.add(jet);
const vegetation=new T.Group();scene.add(vegetation);
function scatter(n,instanced=true){
 vegetation.clear();const r=random(437);
 const blade=new T.ConeGeometry(.064,.72,4).translate(0,.36,0);
 const mesh=new T.InstancedMesh(blade,mats.grass,n),o=new T.Object3D();
 for(let i=0;i<n;){
  let x=r()*76-38,z=r()*56-25;
  let y=H(x,z);
  if((Math.abs(x)<5&&z<10&&z>-4)||Math.abs(z-7-5*Math.sin(-x*.03))<2||y<-1.5)continue;
  for(let j=0;j<7&&i<n;j++,i++){
   o.position.set(x+r()*.39,y-.04,z+r()*.39);
   o.rotation.set(r()*.8-.4,r()*6,r()-.5);
   o.scale.set(1,(y<-1?1.95:.29)+r()*.64,1);o.updateMatrix();
   if(instanced)mesh.setMatrixAt(i,o.matrix);
   else{let leaf=part(vegetation,'blade',blade,'grass',...o.position.toArray());leaf.quaternion.copy(o.quaternion);leaf.scale.copy(o.scale);leaf.castShadow=leaf.receiveShadow=false;}
  }
 }
 if(instanced)vegetation.add(mesh);
}
scatter(2800);
const people=new T.Group();scene.add(people);
function actor(m){
 const o=new T.Group();people.add(o);
 part(o,'coat',new T.CylinderGeometry(.22,.33,.91,9),m,0,.9,0);
 part(o,'head',new T.SphereGeometry(.205,10,7),'wear',0,1.52,0);
 part(o,'hood',new T.SphereGeometry(.226,10,7,0,6.284,0,1.32),m,0,1.58,0);
 for(let x of [-.12,.12])box(o,'boot','oak',x,.25,0,.15,.5,.22);
 return o;
}
const player=actor('cloak'),npc=actor('red');npc.position.set(3.8,H(3.8,4),4);
player.position.set(-1.5,H(-1.5,8),8);
const render=()=>renderer.render(scene,camera);
function view(x,y,z,d=7.5,a=.32,p=32){
 let t=p*Math.PI/180;
 camera.position.set(x+d*Math.cos(t)*Math.sin(a),y+d*Math.sin(t),z+d*Math.cos(t)*Math.cos(a));
 camera.lookAt(x,y,z);render();
}
const look=(d=7.5,a=.32)=>view(-1.5,1.25+y0,7,d,a);
let old,newWalls,packed;
function revise(){
 let t=performance.now();setRoof(structure,.19,true);
 let protectedFrame=initial===supports();
 fittings(structure);old=walls(structure);moveDoor(structure,-1);newWalls=walls(structure);
 let p=unit.clone();p.position.set(1.45,y0+.172,.6);props.add(p);
 let q=unit.clone();q.position.set(-4,H(-4,3),3);props.add(q);
 packed=batch(props);
 return {protectedFrame,old,newWalls,ms:performance.now()-t};
}
function stats(){
 render();const info=renderer.info;
 return {calls:info.render.calls,tri:info.render.triangles,tex:info.memory.textures,geos:info.memory.geometries};
}
const compare=new T.Group();scene.add(compare);
function isolate(id,d,a){
 for(let o of [env,props,people,vegetation])o.visible=id==='world';
 compare.clear();
 if(id==='world'){look(d,a);return stats()}
 const obj=({custom:structure,cargo:unit,pier:jet,packed})[id]||manual[id];
 const v=obj.clone();v.position.set(0,0,0);compare.add(v);
 const plane=part(compare,'ground',new T.PlaneGeometry(90,90).rotateX(-Math.PI/2),'bank',0,id==='pier'?-1:0,0);
 plane.castShadow=false;
 const h=id==='cargo'?.56:id==='pier'?.3:1.25;
 view(0,h,0,d,a,32);return stats();
}
function toggle(enabled){
 isolate('world');props.visible=!enabled;
 if(enabled)compare.add(packed.clone());
 look();return stats();
}
function zoomSite(x,z,d,a){isolate('world');view(x,H(x,z)+1.25,z,d,a)}
async function exportAsset(id){
 let obj={site:batch(props),shelter:batch(structure),pallet:batch(unit),pier:batch(jet),frame:structure,
   terrain:ground,foliage:vegetation,scene:scene}[id];
 if(id==='blade')obj=new T.Mesh(vegetation.children[0].geometry,mats.grass);
 const vis=obj.visible;obj.visible=true;
 const data=await glb(obj);obj.visible=vis;
 return Array.from(new Uint8Array(data));
}
async function bench(n,instanced,count,merged=false){
 toggle(merged);scatter(n,instanced);
 while(people.children.length>2)people.remove(people.children.at(-1));
 const r=random(87);for(let i=2;i<count;i++){
   let x=r()*17-8,z=r()*13;
   actor('cloak').position.set(x,H(x,z),z);
 }
 const samples=[];let t;
 for(let i=-15;i<90;i++){
  await new Promise(f=>requestAnimationFrame(f));look(7.5,.32+.065*Math.sin(i/28));
  const next=performance.now();if(i>=0)samples.push(next-t);t=next;
 }
 samples.sort((a,b)=>a-b);
 return {n,instanced,count,merged,...stats(),median:samples[45],p95:samples[85],worst:samples[89],heap:performance.memory?.usedJSHeapSize};
}
look();
const beforeStream=performance.now();
const transitions=[await stream(-80,12),await stream(0,7),await stream(-80,12),await stream(0,7)];
look();
const base={beforeStream,transitions,device,times,first:performance.now(),...stats()};
window.lab={instances:()=>Array.from(vegetation.children[0].instanceMatrix.array),base,toggle,look,revise,stats,isolate,zoomSite,exportAsset,bench};
if(!study){
 revise();toggle(true);
 let yaw=.32,pitch=32,distance=7.5,aim=player.position.clone(),me,others=new Map();
 const sock=new WebSocket('ws://127.0.0.1:'+(query.has('godot')?'8952':'8951')+'/landing/');
 const status=document.querySelector('#status');
 sock.onclose=()=>status.textContent='Offline · start a study host and reload';
 function stand(x,z){
  if(Math.abs(x)<3.1&&Math.abs(z)<=2.12)return y0+.17;
  if(Math.abs(x+1.5)<1&&z>2&&z<=4)return T.MathUtils.lerp(y0+.17,H(x,4),(z-2)/2);
  return H(x,z);
 }
 sock.onmessage=e=>{
  let snap=JSON.parse(e.data);me=snap.id;
  const active=new Set();
  for(let [id,x,z] of snap.players){
   if(id===me)aim.set(x,stand(x,z),z);
   else{active.add(id);if(!others.has(id))others.set(id,actor('red'));others.get(id).position.set(x,stand(x,z),z)}
  }
  for(const [id,o] of others)if(!active.has(id)){people.remove(o);others.delete(id)}
  status.textContent='Tick '+snap.tick+' · '+snap.players.length+' connected · '+snap.note;
  window.state=snap;
 };
 function send(cmd){if(sock.readyState===1)sock.send(cmd)}
 oncontextmenu=e=>e.preventDefault();
 onmousemove=e=>{if(e.buttons&2){yaw-=.007*e.movementX;pitch=T.MathUtils.clamp(pitch+.2*e.movementY,15,70)}};
 onwheel=e=>distance=T.MathUtils.clamp(distance+.008*e.deltaY,3,12);
 onkeydown=e=>{if(e.key.toLowerCase()==='e')send('inspect')};
 onclick=e=>{
  const ray=new T.Raycaster();
  ray.setFromCamera({x:2*e.clientX/innerWidth-1,y:1-2*e.clientY/innerHeight},camera);
  const hit=ray.intersectObject(ground)[0];if(hit)send(hit.point.x+' '+hit.point.z);
 };
 window.walk=send;
 renderer.setAnimationLoop(()=>{player.position.lerp(aim,.24);let v=player.position;view(v.x,v.y+1.25,v.z,distance,yaw,pitch)});
}
