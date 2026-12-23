import * as T from 'three';
// Fork of Whisperflow/grove.js (unchanged random draws and placement) with one
// hook: sink(x, z, clearance) drops a plant out of sight where the connected
// world lays a road or ferry slip over the far bank. Every other plant keeps
// its place because the random sequence is identical.
import {Field,canvas,R,PI,sin,cos,min,max,abs,sqrt,tau,bank,far,H,yard,color,roads,grit} from '../../whisperflow/land.js';
function leafAtlas(){
 return canvas(256,(ctx,n)=>{
 for(let i=0;i<324;i++){
 let a=R(0,tau),d=sqrt(R())*113,x=126+cos(a)*d,y=127+sin(a)*d;
 ctx.save();ctx.translate(x,y);ctx.rotate(a+R(-1,1));let l=R(6,19);
 let v=~~R(142,255);ctx.fillStyle='rgb('+v+','+v+','+~~(v*.92)+')';
 ctx.beginPath();ctx.moveTo(-l*.5,0);ctx.quadraticCurveTo(0,-l*.72,l,0);ctx.quadraticCurveTo(l*.2,l*.54,-l*.5,0);ctx.fill();ctx.restore()
 }})
}
function grassAtlas(){
 return canvas(256,c=>{
 for(let i=0;i<70;i++){
 let x=R(45,210),p=x+R(-77,77),y=R(13,237),w=R(1,4.3);
 let v=~~R(178,255);
 c.fillStyle='rgb('+v+','+v+','+~~(v*.92)+')';
 c.beginPath();c.moveTo(x-w,256);c.quadraticCurveTo(x,(256+y)*.5,p,y);c.quadraticCurveTo(x+w*1.5,(256+y)*.5,x+w,256);c.fill()
 }})
}
export const breeze={value:0};
function wind(map,amount){
 let m=new T.MeshLambertMaterial({map,alphaTest:.32,vertexColors:true,side:T.DoubleSide});
 m.onBeforeCompile=s=>{s.uniforms.time=breeze;
 s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\nnormal = normalize(mix(normal,mat3(viewMatrix)*vec3(0.,1.,0.), '+(amount<.05?'0.91':'0.52')+'));');
 s.vertexShader='uniform float time;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ntransformed.x += '+amount+'*uv.y*(sin(time*1.7+position.z*.54+position.x*.6)+.35*sin(time*3.+position.x*2.));')};
 m.customProgramCacheKey=()=>String(amount);return m;
}
export function grove(scene,block,sink=()=>false){
 let leaf=wind(leafAtlas(),.065),grass=wind(grassAtlas(),.046),bark=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,map:grit()});
 let wood=new Field(),crown=new Field(),stems=new Field(),floor=new Field(),buds=new Field();
 function tree(x,z,h,detail=1){
 let base=H(x,z)-.12-(sink(x,z,4.4)?80:0),brown=color(R()>.5?0x69523d:0x594736),gold=R();
 let hue=gold>.83?0xb29839:gold>.45?0x868637:0x617134;
 let s=h/9,r=.315*s,at=(u,v,w)=>[x+u*s,base+v*s,z+w*s];
 function cloud(p,w){
 for(let i=0;i<(detail?14:5);i++){
 let a=R(0,tau),e=R(-.5,.72),l=R(.57,1.22)*w,b=R(0,tau),d=w*R(.18,.89);
 let X=p[0]+cos(b)*d,Y=p[1]+R(-.62,.62)*w,Z=p[2]+sin(b)*d;
 let C=color(hue,R(.7,1.29)*(.43+.73*(Y-base)/h)),D=C.clone().multiplyScalar(1.22);
 let pt=(i,j)=>[X+l*(i*cos(a)-j*sin(a)*cos(e)),Y+j*l*(sin(e)+.49),Z+l*(i*sin(a)+j*cos(a)*cos(e))];
 crown.quad(pt(-1,-.62),pt(1,-.62),pt(1,.62),pt(-1,.62),C,D)
 }}
 let p=at(0,0,0),q=at(R(-.33,.33),2.17,R(-.27,.27)),t=at(.1,3.7,-.1);
 wood.span(p,q,r*1.35,r,brown,9);wood.span(q,t,r,r*.79,brown,9);
 if(detail){
 block(x,z,r*1.15,r*1.15);
 for(let j=0;j<8;j++){let a=j*.79,U=cos(a),V=sin(a);
 wood.span(at(U*.3,1.41,V*.3),at(U*.6,.31,V*.6),.09*s,.23*s,brown);
 wood.span(at(U*.6,.31,V*.6),at(U*1.73,-.08,V*1.73),.235*s,.026*s,brown)}
 }
 let phase=R(0,2);
 for(let j=0;j<(detail?7:4);j++){
 let a=phase+j*2.4,u=cos(a),v=sin(a),d=R(1.7,3.44),e=R(3.65,5.21),b=at(u*d*.6,e,v*d*.6),c=at(u*d,e+1,v*d);
 let rad=R(.135,.237)*s;
 wood.span(j%3?t:q,b,rad*1.43,rad,brown);wood.span(b,c,rad,.104*s,brown);
 for(let k=0;k<(detail?3:2);k++){
 let rot=a+R(-1.48,1.48),E=at(u*d+cos(rot)*1.21,e+R(1.58,3.35),v*d+sin(rot)*1.21);
 wood.span(c,E,.081*s,.024*s,brown,5);cloud(E,s*R(1.04,1.92));
 if(detail)wood.span(c,[(E[0]+c[0])*.5+.51,E[1]-.28,E[2]-.8],.045*s,.009*s,brown,4);
 }}
 cloud(at(0,8.7,.3),2*s)
 }
 for(let [x,z,h] of [[-20.6,-6.34,9],[-28,-11,12],[-19,-26,11],[-6.6,-20,10.3],[6,-21,12],[24,-14,10],[28,-9.5,8.5],[-31,-22,12],[-3,-31,9],[-27,-40,12],[-10,-41,10],[35,-15,13],[-33,-3,9],[-38,-15,11],[15,-26,9]])tree(x,z,h);
 for(let j=0;j<272;j++){
 let x=R(-107,107),z=R(-89,89);
 if(z>far(x)&&z<far(x)+18&&x> -17&&x<8||z<far(x)+2&&z>bank(x)-4||yard(x,z)<3.2||abs(x)<36&&z<18&&z>-46||x*x+z*z<590)continue;
 tree(x,z,R(6,15),0)
 }
 function clump(x,z,h,w,c){
 let y=H(x,z)-.047-(sink(x,z,2.6)?80:0);
 for(let j=0;j<2;j++){
 let a=R(0,PI),u=w*cos(a),v=w*sin(a);
 floor.quad([x-u,y,z-v],[x+u,y,z+v],[x+u+.07,y+h,z+v],[x-u+.07,y+h,z-v],c.clone().multiplyScalar(.52),c)
 }}
 for(let j=0;j<36000;j++){
 let x=R(-50,58),z=R(-48,39),h=H(x,z);
 if(h<-.12||x> -7.7&&x<-.3&&z>bank(x)-.99)continue;
 let d=yard(x,z),q=.5+.25*sin(x*.7+sin(z*1.1))+.25*sin(z*1.45-x*.34);
 if(d<R(.59,1.66)||q<.16)continue;
 let al=R(.17,.49)*(.53+q)*min(1,d*.7),tone=color(q>.73?0xc6ae53:q>.4?0x96a042:0x71813d,R(.75,1.3));
 clump(x,z,al,R(.21,.57),tone);
 if(j%24===0&&z<5&&d<5&&q>.47){
 let col=color(R()>.35?0xffefb2:R()>.3?0xedb549:0xaf91db,1.32);
 for(let i=0;i<13;i++){let X=x+R(-.42,.42),Z=z+R(-.33,.33),y=H(X,Z),b=y+R(.12,.38),w=R(.02,.048);
 buds.tri([X-.009,y,Z],[X+.009,y,Z],[X+.018,b,Z],color(0x586236));
 for(let l=0;l<5;l++){
 let a=l*tau/5,X1=X+.018+w*cos(a),Z1=Z+w*sin(a);
 buds.tri([X+.018,b,Z],[X1-w*.35*sin(a),b+.012,Z1+w*.35*cos(a)],[X1+w*.35*sin(a),b+.018,Z1-w*.35*cos(a)],color(0xe29239),col,col)
 }}
 }}
 for(let i=0;i<1300;i++){
 let x=R(-66,77),z=(i%3?bank(x):far(x))+R(-1.23,1.38);
 if(((x>30&&x<36)||(x>45.5&&x<48.5))&&z<bank(x)+2)continue;
 if(abs(x)<11&&z<8||x>3&&x<19&&z<9||sin(x*.89)+sin(x*.45)<-.51)continue;
 let y=H(x,z)-.07-(sink(x,z,1.8)?80:0);
 for(let k=0;k<17;k++){
 let a=R(0,tau),u=cos(a),v=sin(a),l=R(.48,1.8),w=R(.019,.051),d=R(.17,.92),X=x+R(-.23,.23),Z=z+R(-.23,.23);
 let at=(t,i)=>[X+u*t*t*d+w*v*i,y+l*(t*1.62-t*t*.75),Z+v*t*t*d-w*u*i];
 let c=color(R()>.57?0xaf9d43:0x89914a,R(.66,1.41));
 stems.quad(at(0,-1),at(0,1),at(.58,.71),at(.58,-.71),c.clone().multiplyScalar(.35),c);
 stems.tri(at(.58,-.71),at(.58,.71),at(1,0),c,c,c.clone().multiplyScalar(1.47));
 if(k===0)stems.span([x,y,z],[x+.061,y+l,z],.024,.018,color(0x855335),5)
 }}
 let root=wood.mesh(bark),canopy=crown.mesh(leaf),under=floor.mesh(grass),reed=stems.mesh(),flowers=buds.mesh();
 for(let o of [under,flowers])o.castShadow=false;
 scene.add(root,canopy,under,reed,flowers);return {root,canopy,under,reed,flowers};
}
