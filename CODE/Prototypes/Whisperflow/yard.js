import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {dock} from './dock.js';
import {build} from './joinery.js';
import {make} from './caravan.js';
import {smoke,craft} from './river.js';
import {H,bank,lots,roads,Field,canvas,grit,yard,R,sin,cos,min,max,abs,PI,tau,hypot,color} from './land.js';
export function batch(group,split=false){
 let all=new Map(),result=new T.Group();group.updateMatrixWorld(true);
 group.traverse(o=>{if(!o.isMesh)return;
 let m=o.material,g=(o.geometry.index?o.geometry.toNonIndexed():o.geometry.clone()).applyMatrix4(o.matrixWorld);
 for(let k of Object.keys(g.attributes))if(!['position','uv','normal','color'].includes(k))g.deleteAttribute(k);
 if(!g.attributes.normal)g.computeVertexNormals();
 g.computeBoundingBox();let high=split&&g.boundingBox.min.y>1.82;
 let key=String(high)+m.uuid+Object.keys(g.attributes).sort().join();
 if(!all.has(key))all.set(key,[m,[],high]);all.get(key)[1].push(g)});
 for(let [m,gs,high] of all.values()){let o=new T.Mesh(mergeGeometries(gs),m);o.userData.high=high;o.castShadow=o.receiveShadow=true;result.add(o)}
 return result
}
export function fill(scene,block,ticks){
 let shade=canvas(128,c=>{let g=c.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'#1d140dcc');g.addColorStop(.58,'#24180677');g.addColorStop(1,'#271c0e00');c.fillStyle=g;c.fillRect(0,0,128,128)});
 let contact=new T.MeshBasicMaterial({map:shade,transparent:true,depthWrite:false});
 const shadow=(x,z,w,d)=>{let m=new T.Mesh(new T.PlaneGeometry(w,d).rotateX(-PI/2),contact);m.position.set(x,H(x,z)+.032,z);scene.add(m)};
 let actors=[],houses=[],f=new Field(),wood=new Field();
 for(let [k,x,z,w,d] of lots){
 let o=batch(build(k),k==='grain'||k==='crew');o.name=k;o.position.set(x,H(x,z)-.011,z);scene.add(o);houses.push(o);
 let rect=(a,b,c,d)=>block(x+(a+c)/2,z+(b+d)/2,(c-a)/2,(d-b)/2);
 if(k==='crew')for(let r of [[-4.4,-2.9,4.4,-2.5],[-4.4,-2.6,-3.3,2.9],[-3.3,2.57,-2.6,2.9],[-.38,2.57,.76,2.9],[.52,-2.65,4.4,2.4]])rect(...r);
 else if(k==='grain')for(let r of [[-4.4,-3.3,-1.4,3.3],[1.4,-3.3,4.4,3.3],[-1.4,-3.3,1.4,-2.9]])rect(...r);
 else block(x,z,w-.39,d-.39);
 if(k==='hut')ticks.push(smoke(scene,x-2.16,o.position.y+5.78,z-1.085,false));
 }
 function add(k,j,x,z,yaw=0,s=1){
 let o=make(k,j);o.position.set(x,H(x,z),z);o.rotation.y=yaw;o.scale.setScalar(s);o.traverse(a=>{if(a.isMesh)a.castShadow=a.receiveShadow=true});scene.add(o);
 if(o.userData.tick)ticks.push(t=>o.userData.tick(t,false));
 shadow(x,z,k==='cart'?3.6:1.41,k==='cart'?4.2:k==='horse'?3.2:1.1);actors.push(o);return o
 }
 for(let [x,z,yaw,j] of [[-10,-10,.48,2],[-10.8,-20,.12,1],[-14,-29,.27,4],[-19,-39,.49,3]]){
 add('cart',j,x,z,yaw);block(x,z,1.17,1.44);
 let u=x+sin(yaw)*3.58,v=z+cos(yaw)*3.58;
 add('horse',j,u,v,yaw);block(u,v,.67,1.33);
 }
 add('trunk',1,-12.3,-7.5,.3);block(-12.3,-7.5,1,.48);
 [[-2,-6,.9],[.75,-5.6,-1.4],[-6.9,-8,-.82],[-12.5,-9,.94],[-11.6,-6.5,-2.4,.7],[-9.1,-17,-1.72],[11.1,-10,.7],[15.4,-10,-1.41],[-13,-15,1.23],[4.94,-.91,-.21],[17,-5,1.57],[-16,-23,.91]].forEach(([x,z,a,s],i)=>add(i===7?'sit':'person',i+1,x,z,a,s));
 let barge=craft();barge.position.set(6.36,-.25,4.6);barge.rotation.y=PI/2;scene.add(barge);
 let wreck=craft(true);wreck.position.set(-19,-.57,bank(-19)+4.4);wreck.rotation.set(.36,.17,-.208);let ribs=new Field();
 for(let i of [-.89,-.28,.33,.95]){
  ribs.span([i,.04,.34],[i+.044,.93,.68],.06,.042,color(0xb08b61),5);
  ribs.span([i,.04,.34],[i-.025,.14,-.48],.072,.048,color(0x856142),5)
 }
 wreck.add(ribs.mesh());scene.add(wreck);
 let grain=grit();
 let pier=batch(dock());pier.name='Ferry';scene.add(pier);
 for(let x of [3.15,4.85])for(let z=-.7;z<8;z+=2.54)block(x,z,.13,.13);
 wood.span([15.4,H(15.4,-10)-.08,-10],[15.4,H(15.4,-10)+.49,-10],.32,.29,color(0x6b4c37),10);block(15.4,-10,.32,.32);
 // Keep subsequent seeded detail stable after moving post construction to traces.
 for(let i=0;i<30;i++)R();
 for(let i=0;i<11;i++){let x=-23+i*.8;let z=bank(-19)+5.6+(i%2)*1.54;
 wood.span([x,-1.52,z],[x+.05,R(.09,.92),z],.19,.122,color(0x342f25),8)}
 function ring(x,z,burn){
 let y=H(x,z);shadow(x,z,2.68,2.68);
 for(let i=0;i<14;i++){let a=i*tau/14;let X=x+.71*cos(a),Z=z+.71*sin(a);wood.span([X,y-.07,Z],[X+.031,y+R(.17,.31),Z],.222,.164,color(0x918675,R(.6,1.11)),6)}
 for(let j=0;j<5;j++)wood.span([x-.47,y+.07,z+R(-.39,.39)],[x+.47,y+.13,z+R(-.4,.4)],.092,.072,color(0x32281f));
 if(!burn)return;
 for(let i=0;i<3;i++){let a=i*tau/3;wood.span([x+.93*cos(a),y-.08,z+.93*sin(a)],[x-.21*cos(a),y+2.17,z-.21*sin(a)],.066,.042,color(0x705235))}
 wood.span([x,y+1,z],[x,y+1.88,z],.02,.02,color(0x3a3229));
 wood.span([x,y+.71,z],[x,y+.98,z],.22,.265,color(0x353439),12);wood.span([x,y+.98,z],[x,y+1.082,z],.261,.205,color(0x313336),12);
 block(x,z,.82,.82);ticks.push(smoke(scene,x,y,z,true))
 }
 ring(13,-10.04,true);ring(-23,-30,false);ring(-28,-27,false);
 for(let [x,z,u,v] of [[-26,-10,-27,-29],[-7.1,-17,-14,-43],[26,-10,45,-14],[-26,-6,-38,-7],[8,-24,23,-28],[-28,-37,-45,-34]]){
 let n=Math.ceil(hypot(u-x,v-z)/2.15),last;
 for(let i=0;i<=n;i++){
 let X=x+(u-x)*i/n+R(-.09,.09),Z=z+(v-z)*i/n+R(-.09,.09),y=H(X,Z);
 wood.span([X,y-.14,Z],[X+.077,y+R(1,1.39),Z],.105,.086,color(0x695342),5);
 if(i)for(let h of [.45,.92])wood.span([X,y+h,Z],[last[0],last[1]+h,last[2]],.075,.067,color(0x896748),5);
 last=[X,y,Z];block(X,Z,.28,.31)
 }}
 // Broken wheel grooves, silt and road grit.
 for(let j=0;j<17800;j++){
 let x=R(-35,42),z=R(-35,7),d=yard(x,z),h=H(x,z);
 if(d>2&&abs(h)>.55||h<-.59)continue;
 let w=R(.016,.074)*(R()<.12?2.37:1),c=color(R()<.6?0x5f503d:0xc2a07e,R(.57,1.33));
 f.span([x,h-w*.37,z],[x+.019,h+w*.42,z],w,w*.76,c,5)
 }
 scene.add(f.mesh(),wood.mesh(new T.MeshStandardMaterial({map:grain,vertexColors:true,side:T.DoubleSide})));
 return {houses,actors,barge,wreck,pier}
}
