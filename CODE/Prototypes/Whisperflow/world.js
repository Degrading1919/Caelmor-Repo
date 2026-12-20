import {traces} from './traces.js';
import {finish} from "./finish.js";
import {soil,details} from './surface.js';
import * as T from 'three';
import {H,lots,terrain,bank,smooth,hypot,max,min,abs,PI,sin,cos} from './land.js';
import {grove,breeze} from './grove.js';
import {run} from './river.js';
import {fill} from './yard.js';
import {make} from './caravan.js';
const $=s=>document.getElementById(s),q=new URLSearchParams(location.search),review=q.has('review');
let r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:review,powerPreference:'high-performance'});
r.setPixelRatio(Math.min(1.35,devicePixelRatio));r.setSize(innerWidth,innerHeight);
document.body.appendChild(r.domElement);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFShadowMap;r.shadowMap.autoUpdate=false;
let scene=new T.Scene(),cam=new T.PerspectiveCamera(58,innerWidth/innerHeight,.082,288);
scene.background=new T.Color(0xc7d4ce);scene.fog=new T.FogExp2(0xadc4ce,.0108);
const sun=new T.DirectionalLight(0xffe2b3,2.85);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-36,right:36,top:36,bottom:-36,near:1,far:120});sun.shadow.normalBias=.021;sun.shadow.bias=-.00018;
const hemi=new T.HemisphereLight(0xe0eeff,0xb79c82,1.58);
scene.add(hemi,sun,sun.target);
let blocks=[],ticks=[],block=(x,z,w,d)=>blocks.push([x,z,w,d]);
const draw=finish(r);r.info.autoReset=false;
let floor=terrain();soil(floor.material);scene.add(floor);
const plants=grove(scene,block),district=fill(scene,block,ticks),reflect=run(scene);
details(scene);district.posts=traces(scene,block);
// Clear only sightline vegetation between the camera and the walker.
const clipDistance={value:0};
for(let tree of [plants.canopy,plants.root]){
 const m=tree.material,prepare=m.onBeforeCompile,oldKey=m.customProgramCacheKey();m.customProgramCacheKey=()=>oldKey+'-clear';
 m.onBeforeCompile=(s,rr)=>{
  prepare.call(m,s,rr);s.uniforms.clipDistance=clipDistance;
  s.fragmentShader='uniform float clipDistance;\n'+s.fragmentShader.replace('#include <clipping_planes_fragment>',`#include <clipping_planes_fragment>
  if(clipDistance>0. && (vViewPosition.z<clipDistance*.61 || (length(vViewPosition.xy)<1.65 && vViewPosition.z<clipDistance-.42)))discard;`);
 }
}
let player=make('player',3);player.traverse(o=>{if(o.isMesh)o.castShadow=o.receiveShadow=true});scene.add(player);
const focus=new T.Vector3(),goal=new T.Vector3(),ray=new T.Raycaster(),cursor=new T.Vector2();
const poi=[
 ['The crossing',-3.7,-2,.23,7.5,32,'A pin cuts through the chalk. The clean paper claims the crossing is open.'],
 ['The waiting carts',-9.92,-3.94,-.34,8,26,'Crestbridge grain. A long wait in the mud.'],
 ['Crew fire',11.9,-7.5,.43,9,26,'A broken oar, a wet sounding line and one man with a fresh bandage.'],
 ['The marker bank',-2.64,bank(-2.64)-2.6,2.42,5.5,36,'Water over the notch means shut. Five submerged cuts. One clean cut a hand higher.'],
 ['Ferry steps',4,3.4,2.54,9,26,'The loading rope hangs idle.'],
 ['The drowned pier',-15.4,bank(-15.4)-2.05,3.41,7.4,31,'A skiff lies against the stumps of the old crossing.'],
 ['Grain holding shed',-20,-11.86,.49,8.2,25,'Dry straw above the flood soil.'],
 ['High landing',-24,-26,-.7,10,21,'Old fire rings mark a refuge above the river.'],
 ['Reed walk',31.35,bank(31.35)-3.08,3.12,5.6,36,'Follow the disturbed mud towards the old footing.'],
 ['The old footing',46.4,bank(46.4)-2.4,3.18,4.6,40,'A torn post hole. Pale stone under the silt.'],
 ['Brookhollow road',-12.8,-34,-2.92,7.5,22,'The line of carts has stopped. Smoke drifts up through the trees.'],
 ['Renewal coppice',-33,-19.1,.65,8,31,'Last year’s stools are throwing up new rods beside the cut ones.']
];
let yaw=.3,pitch=32,zoom=7.5,plate=null,route=[],keys={},drag,still=0,sim=0,view=0;
function seat(x,z){
 if(abs(x-4)<1&&z>=-1.72&&z<7.26)return .542;
 for(let [k,a,c,w,d] of lots)if(k==='crew'||k==='grain'){
 let b=k==='grain'?3.3:2.85;
 if(abs(x-a)<w-.58&&abs(z-c)<b)return H(a,c)+.18;
 if(abs(x-a+(k==='crew'?1.48:0))<1.19&&z-c>=b&&z-c<b+1.4)return H(a,c)+.18*(1-(z-c-b)/1.4)
 }
 return H(x,z)
}
function legal(x,z){
 if(abs(x)>52||z< -59||z>bank(x)-.28&&!(abs(x-4)<.87&&z<7.1))return false;
 for(let [a,b,w,d] of blocks)if(abs(x-a)<w+.29&&abs(z-b)<d+.29)return false;
 return true
}
function go(x,z){
 const unit=.38,X=Math.round(player.position.x/unit),Z=Math.round(player.position.z/unit);
 const code=(x,z)=>x*1000+z,seen=new Set(),queue=[[X,Z,null]];let best=null,dist=1e6;
 for(let i=0;i<queue.length&&i<49000;i++){
 let p=queue[i],[a,b]=p,d=hypot(x-unit*a,z-unit*b);if(d<dist){best=p;dist=d}if(d<.31)break;
 for(let [u,v] of [[1,1],[1,-1],[-1,-1],[-1,1],[1,0],[0,1],[-1,0],[0,-1]]){
 let k=code(a+u,b+v);if(seen.has(k))continue;
 if(legal((a+u)*unit,(b+v)*unit)&&(!u||!v||legal(a*unit,(b+v)*unit)&&legal((a+u)*unit,b*unit))){seen.add(k);queue.push([a+u,b+v,p])}
 }}
 route=[];while(best&&best[2]){route.push([best[0]*unit,best[1]*unit]);best=best[2]}
}
function visit(i){
 inspecting=false;
 let [,x,z,a,d,t]=poi[i];player.position.set(x,seat(x,z),z);player.rotation.y=a+PI;route=[];yaw=a;zoom=d;pitch=t;plate=null;
 $('place').textContent=poi[i][0];$('info').hidden=$('list').hidden=true;view=i;still=0
}
function overview(){inspecting=false;plate=[2,2,-6,31,-.24,20,41];$('place').textContent='Whisperflow Landing';still=0}
let c=r.domElement;c.oncontextmenu=e=>e.preventDefault();c.onpointerdown=e=>{drag=[e.clientX,e.clientY,yaw,pitch];c.setPointerCapture(e.pointerId)};
c.onpointermove=e=>{if(!drag)return;let [x,y,a,b]=drag;if(hypot(x-e.clientX,y-e.clientY)<4)return;drag[4]=true;plate=null;yaw=a-(e.clientX-x)*.007;pitch=max(12,min(68,b+(e.clientY-y)*.32))};
c.onpointerup=e=>{if(!drag)return;let moved=drag[4];drag=null;if(moved)return;
 let rc=c.getBoundingClientRect();cursor.set(2*(e.clientX-rc.left)/rc.width-1,1-2*(e.clientY-rc.top)/rc.height);ray.setFromCamera(cursor,cam);
 let point=ray.intersectObject(floor)[0]?.point;if(point){if(abs(point.x-4)<1.7&&point.z>0&&point.z<9)ray.ray.intersectPlane(new T.Plane(new T.Vector3(0,1,0),-.54),point);go(point.x,point.z);plate=null}};
c.onwheel=e=>{plate=null;zoom=max(3.3,min(12,zoom+e.deltaY*.006))};
const inspectViews={
 0:[1.35,2,-7.2,3.7,.26,7,36],
 1:[-8,1.7,-8,8,-.57,14,42],
 2:[12.62,1.95,-11.4,8,-.21,14,42],
 3:[-2.8,.53,-.48,4.8,2.18,14,36],
 4:[5,.71,4,10,.86,26,40],
 5:[-18.8,.15,4.4,7.8,2.78,19,33],
 8:[33,.65,bank(33)-1,4.4,2.75,17,39],
 9:[47,.05,bank(47),3,2.1,35,39]
};
let inspecting=false;
function info(help){
 let near=poi.reduce((a,b)=>hypot(player.position.x-a[1],player.position.z-a[2])<hypot(player.position.x-b[1],player.position.z-b[2])?a:b);
 // The approach camera is not the interaction point. The board takes precedence at the counter.
 const {x,z}=player.position;
 if(x>=-3.25&&x<=3.42&&z>=-7.8&&z<=-4.18)near=poi[0];
 if(inspecting){plate=null;inspecting=false}
 if(!help&&$('info').hidden&&inspectViews[poi.indexOf(near)]){
   plate=inspectViews[poi.indexOf(near)];inspecting=true;still=0
 }
 $('info').innerHTML=help?'<small>Travel</small>WASD or click the ground to walk. Drag to turn. Q and R rotate. Scroll to zoom. Explore jumps to a landmark. E reads the nearest clue. H hides the interface.': '<small>'+near[0]+'</small>'+near[6];$('info').hidden=!$('info').hidden
}
$('map').onclick=()=>{$('list').hidden=!$('list').hidden};$('tour').onclick=()=>{if(plate){plate=null;$('place').textContent=poi[view][0]}else overview()};$('help').onclick=()=>info(true);
poi.forEach(([label],i)=>{let b=document.createElement('button');b.textContent=label;b.onclick=()=>visit(i);$('list').append(b)});
onkeydown=e=>{let k=e.key.toLowerCase();keys[k]=true;if(e.repeat)return;if(k==='h')$('hud').hidden=!$('hud').hidden;if(k==='e')info(false);if(k==='o')$('tour').click();if(k==='escape'){inspecting=false;$('list').hidden=$('info').hidden=true;plate=null}};
onkeyup=e=>keys[e.key.toLowerCase()]=false;onblur=()=>{keys={};drag=null};
onresize=()=>{cam.aspect=innerWidth/innerHeight;r.setSize(innerWidth,innerHeight);cam.updateProjectionMatrix()};
function frame(t,dt){
 let p=player.position,U=(+!!keys.d)-(+!!keys.a),V=(+!!keys.s)-(+!!keys.w),da=(+!!keys.r)-(+!!keys.q);
 if(U||V||da){if(inspecting){$('info').hidden=true;inspecting=false}plate=null;route=[];yaw+=da*dt*1.7}
 let dx=U*cos(yaw)+V*sin(yaw),dz=V*cos(yaw)-U*sin(yaw);
 if(route.length){let [x,z]=route.at(-1);dx=x-p.x;dz=z-p.z;if(hypot(dx,dz)<.13)route.pop()}
 let m=hypot(dx,dz),walk=m>.009;
 if(walk){let s=min(1,dt*3.7/m);if(legal(p.x+dx*s,p.z))p.x+=dx*s;if(legal(p.x,p.z+dz*s))p.z+=dz*s;p.y=seat(p.x,p.z);player.rotation.y=Math.atan2(dx,dz)}
 player.userData.tick(t,walk);ticks.forEach(fn=>fn(t));breeze.value=t;
 let [a,b,e,d,y,h,l]=plate||[p.x,p.y+1.17,p.z,zoom,yaw,pitch,58];focus.set(a,b,e);
 let v=h*PI/180;cam.position.set(d*sin(y)*cos(v),d*sin(v),d*cos(y)*cos(v)).add(focus);
 // Pull the lens in at exterior walls and cut away the roof when walking inside.
 for(let i=0;i<district.houses.length;i++){
 const house=district.houses[i],[k,X,Z,w,L]=lots[i];
 for(let part of house.children)part.visible=true;
 if(plate)continue;
 if((k==='crew'||k==='grain')&&abs(p.x-X)<w-.45&&abs(p.z-Z)<L-.45){for(let part of house.children)if(part.userData.high)part.visible=false;continue}
 let limit=1;
 for(let n=1;n<=25;n++){
  const u=n*.04,x=a+(cam.position.x-a)*u,z=e+(cam.position.z-e)*u;
  if(abs(x-X)<w-.12&&abs(z-Z)<L-.15&&b+(cam.position.y-b)*u<house.position.y+5.45){
   limit=max(.23,u-.046);break
  }
 }
 if(limit<1)cam.position.lerp(focus,1-limit)
 }
 clipDistance.value=plate?0:cam.position.distanceTo(focus);
 cam.fov=l;cam.updateProjectionMatrix();cam.lookAt(focus);cam.updateMatrixWorld();
 sun.position.set(-37,49,22);sun.target.position.set(0,0,-8);
 r.shadowMap.needsUpdate=still%3===0;
 r.info.reset();reflect(r,cam,t,still%2===0);if(q.has("simple"))r.render(scene,cam);else draw(scene,cam);still++;
}
visit(0);overview();
let last=performance.now(),samples=[];
window.lab={r,cam,scene,plants,district,player,visit,overview,go,legal,poi,keys,inspectViews,frame,shot:v=>{plate=v;still=0},samples,sun,hemi,freeze:false};
function loop(now){let dt=min(.067,(now-last)/1000);last=now;sim+=dt;
 if(!lab.freeze){frame(sim,dt);samples.push(now);if(samples.length>3600)samples.shift()}
 requestAnimationFrame(loop)}
frame(0,0);$('loading').hidden=true;$('hud').hidden=review;window.ready=true;requestAnimationFrame(loop);
