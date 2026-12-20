import * as T from 'three';
import {roads,Field,color,R,smooth,PI,abs,sin,cos,max,min,hypot,canvas,bank,H} from './land.js';
// One weather layer across several substrates. UVs stay in metres at the scene edge.
export function soil(mat){
 const map=canvas(2048,(c,n)=>{
 c.fillStyle='#f5f2e7';c.fillRect(0,0,n,n);
 c.setTransform(24,0,0,24,1024,1230);
 function ellipse(x,z,w,d,a,c0,opacity){
 c.globalAlpha=opacity;c.fillStyle=c0;c.beginPath();c.ellipse(x,z,w,d,a,0,PI*2);c.fill()}
 for(let i=0;i<49000;i++){
 let x=R(-42,42),z=R(-50,34),s=R(.02,i<3800?1.53:.39),a=sin(x*.084+z*.25);
 ellipse(x,z,s,s*R(.23,.74),a,R()<.65?'#462a1e':'#fff9e1',R(.02,.13))}
 // Soft rut shoulders, muddier within each wheel channel. Continuous Catmull-Rom path.
 let curve=new T.CatmullRomCurve3(roads[0].map(([x,z])=>new T.Vector3(x,0,z)));
 for(let side of [-1,1]){
 let strip=curve.getSpacedPoints(980).map((p,j)=>{
 let v=curve.getTangentAt(j/980),d=side*.83+sin(j*.115)*.026;
 return [p.x+d*v.z,p.z-d*v.x]});
 for(let [width,alpha] of [[.86,.06],[.43,.12],[.276,.11],[.175,.18]]){
 c.beginPath();for(let [x,z] of strip)c.lineTo(x,z);c.strokeStyle='#2c1a16';c.globalAlpha=alpha;c.lineWidth=width;c.stroke()}
 for(let [x,z] of strip){
 for(let j=0;j<6;j++)ellipse(x+R(-.255,.255),z+R(-.16,.16),R(.01,.1),R(.012,.144),-.25,R()>.31?'#36241a':'#fffaf1',R(.05,.43));
 if(R()<.13)ellipse(x,z,R(.044,.183),R(.17,.5),-.15,'#483429',.32)
 }}
 for(let [x,z,w,d] of [[-10,-10,2.2,2.9],[-10.8,-20,2.4,3],[-14,-29,2.3,3],[-19,-39,2,2.7],[0,-9,4.83,3.6],[12,-16,6,4.5],[20,-7,4.9,3.8],[-20,-17,6,5],[13,-10,1.36,1.46],[-12,-7.5,1.24,.68]]){
 for(let i=1;i<=12;i++)ellipse(x,z,w*i/11,d*i/11,0,'#28170f',.14)}
 for(let i=0;i<43000;i++){
 let x=R(-39,39),z=R(-46,9),a=R(0,6),s=R(.012,.065);
 let omen=sin(x*.36+sin(z*.65))*cos(z*.41)>.1;
 ellipse(x,z,s,s*.55,a,omen?'#503729':'#56482b',R(.21,.61));
 ellipse(x,z-.026,s*.81,s*.37,a,omen?'#efc677':'#fff4d2',R(.12,.65))}
 c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;
 });map.flipY=false;map.wrapS=map.wrapT=T.ClampToEdgeWrapping;
 mat.onBeforeCompile=s=>{
 s.uniforms.stains={value:map};s.vertexShader='varying vec2 soilAt;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nsoilAt=position.xz;');
 s.fragmentShader='uniform sampler2D stains;varying vec2 soilAt;\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
 vec2 uvGround=(soilAt*24.+vec2(1024.,1230.))/2048.;
 float fade=1.-smoothstep(.41,.49,max(abs(uvGround.x-.5),abs(uvGround.y-.5)));
 diffuseColor.rgb*=mix(vec3(1.),texture2D(stains,uvGround).rgb*1.32,fade);`)};
}
export function details(scene){
 let wet=new Field(),trash=new Field(),stone=new Field(),stalk=new Field();
 for(let [x,z,k] of [[-8.81,-10.55,1.13],[-6.96,-6.85,1.5],[-8.75,-14,.8],[-4.4,-4.73,.95],[1.6,-4.2,1.1],[4.72,-2.23,.75],[-12.4,-27,1.8],[-9.1,-18,1.6]]){
 for(let j=0;j<16;j++){
 let X=x+R(-.17,.17)*k,Z=z+R(-.37,.37)*k,w=R(.03,.21)*k;
 let pt=a=>{let u=X+cos(a)*w,v=Z+sin(a)*w*.65;return [u,H(u,v)+.023,v]};
 let col=color(j%2?0x9e9788:0x949184);for(let i=0;i<7;i++)wet.tri(pt(i*.9),pt((i+1)*.9),[X,H(X,Z)+.023,Z],col)
 }}
 let mud=wet.mesh(new T.MeshStandardMaterial({vertexColors:true,metalness:.25,roughness:.19,side:T.DoubleSide}));mud.castShadow=false;
 for(let i=0;i<5200;i++){
 let x=R(-27,28),z=R(-33,3),h=H(x,z)+.024;
 if(h<0)continue;
 let a=R(0,6.28),u=cos(a),v=sin(a),w=R(.012,.05);
 let c=color([0xb59c4e,0x826336,0xa46124,0x61452f][i%4],R(.72,1.23));
 trash.quad([x-u*w,h,z-v*w],[x-v*w*.4,h+.009,z+u*w*.4],[x+u*w,h+.019,z+v*w],[x+v*w*.52,h,z-u*w*.52],c)
 }
 for(let i=0;i<2800;i++){
 let x=R(-36,45),z=bank(x)+R(-1.1,1.23),y=H(x,z)-.056,w=R(.042,.186);
 if(x>2.6&&x<5.4||x> -7.7&&x<-.5&&z>bank(x)-.59)continue;
 stone.span([x,y,z],[x+.028,y+w*.78,z],w,w*R(.4,.86),color(R()>.61?0x918271:0x514944,R(.77,1.37)),6);
 if(i%4===0&&y>-.28)for(let j=0;j<7;j++){
 let a=R(0,6.28),h=R(.19,.73),d=h*R(.26,.8),c=color(j%2?0xc9ae54:0x788132,R(.65,1.26)),u=sin(a),v=cos(a);
 stalk.quad([x,y,z],[x+.035*v,y,z-.035*u],[x+.019*v+.19*d*u,y+h*.7,z-.019*u+.19*d*v],[x+.19*d*u,y+h*.7,z+.19*d*v],c.clone().multiplyScalar(.36),c);
 stalk.tri([x+.19*d*u,y+h*.7,z+.19*d*v],[x+.019*v+.19*d*u,y+h*.7,z-.019*u+.19*d*v],[x+d*u,y+h,z+d*v],c)
 }}
 for(let [X,Z,u,v] of [[-29,-12,-26,-23],[-10,-24,-6,-18],[26,-7,40,-10],[14,-24,25,-23],[-28,-23,-37,-28]]){
 let n=~~(hypot(X-u,Z-v)*2.35);
 for(let i=0;i<n;i++)for(let j=0;j<3;j++){
 let t=(i+(j%2)*.48)/n,x=X+t*(u-X)+R(-.053,.053),z=Z+t*(v-Z)+R(-.056,.056),y=H(x,z)-.05+j*.218;
 stone.span([x,y,z],[x+.04,y+R(.233,.32),z],.316,.22,color(R()>.8?0x8b9049:0x9d9082,R(.54,1.1)),7)
 }}
 let o=trash.mesh();o.castShadow=false;scene.add(o,mud,stone.mesh(),stalk.mesh())
}
