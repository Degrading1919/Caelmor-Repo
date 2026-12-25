import * as T from 'three';
import {H,Field,R,PI,cos,sin,tau,color,bank,far,canvas,hypot,abs} from './land.js';
export function traces(scene,block){
 let paint=new Field(),grass=new Field(),rail=new Field(),marsh=new Field();
 // Scarred posts have a missing slice above a charred shoe, cut on three sides.
 let stain=canvas(256,(c,n)=>{
 c.fillStyle='#dcdedb';c.fillRect(0,0,n,n);
 for(let i=0;i<570;i++){
 c.fillStyle=R()<.64?'#483421':'#fff9e7';c.globalAlpha=R(.03,.44);let x=R(0,n),y=R(-45,n);
 c.fillRect(x,y,R(.37,3.3),R(2,154))}
 for(let i=0;i<8;i++){c.globalAlpha=.28;c.strokeStyle='#473b2f';c.beginPath();c.ellipse(R(0,256),R(0,256),R(2,12),R(5,34),0,0,tau);c.stroke()}
 });
 for(let i=0;i<6;i++){
 let x=-7+i*1.14,z=bank(x)+.57,Y=i===5?.125:-.054,s=R(-.063,.058);
 let k=color(i===5?0xffdf99:0x8f9594),foot=color(0x251713); // polish 6: the old posts read grey, as Maelin calls them
 function end(c,y,t,b=0){
 let a=c*PI/4+.19;return [x+cos(a)*t+y*s,y+b,z+sin(a)*t+y*.041]}
 for(let j=0;j<8;j++){
 let last=end(j,-.6,.218),next=end(j+1,-.6,.218);
 for(let [y,t,C] of [[Y-.042,.224,k.clone().multiplyScalar(.55)],[Y-.041,.153,foot],[Y+.042,.153,color(0x090807)],[Y+.043,.224,foot],[Y+.065,.221,k],[Y+.159,.209,k.clone().multiplyScalar(.87)],[1.144,.203,k],[1.299,.101,k]]){
 let a=end(j,y,t),b=end(j+1,y,t);
 paint.quad(last,next,b,a,C,C.clone().setRGB(Math.min(1,C.r*1.1),Math.min(1,C.g*1.1),Math.min(1,C.b*1.1)));last=a;next=b}
 paint.tri(last,next,end(0,1.33,0),k);
 if(i<5&&j%2===0)paint.span(end(j,.63,.19),end(j,1.285,.184),.032,.006,k,4)
 }
 block(x,z,.21,.22)
 }
 let posts=paint.mesh(new T.MeshStandardMaterial({map:stain,side:T.DoubleSide,vertexColors:true}));posts.name='Sounding marks';scene.add(posts);
 // Silt track up to the abandoned footing.
 for(let i=0;i<490;i++){
 let x=-1.6+i*.105,z=bank(x)-.88-.28*sin(x*.38);
 if(x>2.76&&x<5.19)continue;
 for(let j of [-.12,.12]){
 let u=x+R(-.07,.07),v=z+j+R(-.065,.065),y=H(u,v)+.021;
 let k=color(R()<.6?0x4a3826:0x5a4430);rail.quad([u,y-.008,v-.036],[u+.3,y-.004,v-.026],[u+.3,y-.004,v+.026],[u,y-.008,v+.036],k,k); // polish 6: low dark scuffs, not pale jagged teeth
 }}
 // Layered banks. Dogwood and coppice create an uneven eyeline below the tall canopy.
 for(let i=0;i<320;i++){
 let x=R(-70,70),z=i<172?far(x)+R(1,15):R(-66,-26);
 if(i<172&&x>-16&&x<4&&z<far(x)+12)continue;
 if(i>=172&&abs(x)<32)continue;
 let y=H(x,z),h=R(.47,3.85),rad=R(.57,2.1),b=R()>.7?0x959436:0x5a712e;
 for(let l=0;l<12;l++){
 let X=x+R(-rad,rad),Z=z+R(-rad,rad),Y=y+h*R(.38,1.16),w=R(.36,1.16),shade=color(b,R(.5,1.28));
 for(let j=0;j<3;j++){let a=j*1.9;grass.quad([X-w*cos(a),Y-w,Z-w*sin(a)],[X+w*cos(a),Y-w,Z+w*sin(a)],[X+w*cos(a)+.07,Y+w,Z+w*sin(a)],[X-w*cos(a),Y+w,Z-w*sin(a)],shade.clone().multiplyScalar(.52),shade)}
 }}
 let leaf=canvas(128,c=>{for(let i=0;i<244;i++){c.fillStyle=R()<.51?'#d7ddbf':'white';let a=R(0,tau),r=Math.sqrt(R())*58;c.beginPath();c.ellipse(64+r*cos(a),64+r*sin(a),R(1.1,5),R(1.1,6),a,0,tau);c.fill()}});
 let bush=grass.mesh(new T.MeshLambertMaterial({map:leaf,alphaTest:.4,side:T.DoubleSide,vertexColors:true}));scene.add(bush);
 // A split-rail barrier and an interrupted chalk game beside Nan's box.
 for(let [a,b] of [[-13,-4.62],[-10.8,-4.64],[-8.7,-4.98]]){
 let y=H(a,b);rail.span([a,y-.08,b],[a+.055,y+.99,b],.079,.061,color(0x765433),5);
 block(a,b,.12,.12)
 }
 for(let z of [.4,.8]){
 rail.span([-13,H(-13,-4.62)+z,-4.62],[-10.8,H(-10.8,-4.64)+z,-4.64],.055,.074,color(0x9f8055),5);
 rail.span([-10.8,H(-10.8,-4.64)+z,-4.64],[-8.7,H(-8.7,-4.98)+z,-4.98],.07,.063,color(0x937349),5)
 }
 // Lowmark pt3 (r1_75): the bright, ruler-straight squares read as a debug grid. The game
 // is now a dusty, scuffed hopscotch: fewer, wobbly, low-contrast strokes with gaps where
 // feet have rubbed it out.
 for(let i=0;i<6;i++){
 let x=-11.19+(i%2)*.39,z=-5.95+(i>>1)*.37;
 for(let [k,[[a,b],[u,v]]] of [[[0,0],[.37,0]],[[0,0],[0,.35]],[[.37,0],[.37,.35]],[[0,.35],[.37,.35]],[[.13,.2],[.21,.13]]].entries()){
 if((i*5+k)%3===1)continue;
 let j=.025*Math.sin(i*7.1+k*3.3),q=.02*Math.cos(i*4.7+k*1.9);
 rail.span([x+a+j,H(x+a,z+b)+.02,z+b+q],[x+u-q,H(x+u,z+v)+.02,z+v+j],.008,.006,color(0xa9a38c),4)
 }
 }
 // Goose, neck and beak, by a hollow of bent reeds.
 for(let i=0;i<3;i++){
 let x=31.8+i*1.24,z=bank(x)-.48,y=H(x,z),c=color(i===2?0x826d50:0xd5cdad);
 function line(a,b,r,s,k){marsh.span([x+a[0],y+a[1],z+a[2]],[x+b[0],y+b[1],z+b[2]],r,s,k,8)}
 line([-.32,.3,0],[.03,.27,0],.073,.167,c);line([.03,.27,0],[.23,.29,0],.166,.11,c);
 line([.21,.28,0],[.161,.53,.02],.086,.045,c);line([.161,.53,.02],[.2,.72,.03],.049,.067,c);line([.2,.72,.03],[.31,.707,.03],.08,.061,c);
 line([.31,.707,.03],[.43,.67,.03],.055,.023,color(0xcc872b));
 for(let j of [-1,1])line([0,.21,j*.07],[.02,0,j*.06],.019,.016,color(0xa0692a))
 }
 for(let i=0;i<24;i++){
 let a=R(0,tau),x=33+.38*cos(a),z=bank(33)-1.24+.34*sin(a);
 marsh.span([x,H(x,z),z],[x-.18*sin(a),H(x,z)+.165,z+.19*cos(a)],.096,.069,color(0xb19156),5)
 }
 for(let i=0;i<4;i++){
 let x=32.95+.1*(i%2),z=bank(33)-1.31+(i>>1)*.135;
 marsh.span([x,H(x,z)+.02,z],[x,H(x,z)+.126,z],.065,.055,color(0xf6e9bd),7)
 }
 let X=47,Z=bank(X)-.42,Y=H(X,Z);
 for(let i=0;i<15;i++){
 let a=tau*i/15,u=X+.35*cos(a),v=Z+.35*sin(a);
 rail.span([u,H(u,v)-.047,v],[u+.021,H(u,v)+.102,v],.142,.094,color(i%2?0x79533a:0x886043),6)
 }
 rail.span([X,Y-.088,Z],[X,Y+.028,Z],.346,.298,color(0x241c17),13);
 rail.span([X-.27,-.2,Z+.71],[X+.27,-.25,Z+1.18],.25,.198,color(0x4b3b2b),5); // polish 6: a sunken, waterlogged timber (was a pale box floating on the water)
 // Long bent grass in pools of differing height, wildflower spikes.
 for(let i=0;i<620;i++){
 let x=R(-33,43),z=R(-34,3);
 if(i<190){x=R(-27,32);z=bank(x)-R(.28,1.27)}
 if(i>=190&&z>-19&&x>-14&&x<25)continue;
 if(abs(x-47)<1.25||abs(x-4)<1.54||x> -7.8&&x<-.4&&z>bank(x)-1.35)continue;
 for(let j=0;j<17;j++){
 let u=x+R(-.4,.4),v=z+R(-.31,.31),y=H(u,v)-.038,a=R(0,tau),h=R(.24,.73),w=R(.011,.025),d=h*R(.3,.87);
 let A=(i,k)=>[u+cos(a)*d*i*i+k*w*sin(a),y+i*h*(1.76-i),v+sin(a)*d*i*i-k*w*cos(a)];
 let C=color(j%3?0xa39e40:0xe2ba5a,R(.63,1.27));
 marsh.quad(A(0,-1),A(0,1),A(.57,.76),A(.57,-.76),C.clone().multiplyScalar(.34),C);
 marsh.tri(A(.57,.76),A(.57,-.76),A(1,0),C)
 if(j%5===1&&i%7===0)marsh.span([u,y+h*.69,v],[u+.025,y+h,v],.041,.018,color(0x9a80d1),5)
 }}
 for(let i=0;i<14;i++){
 let x=-36+(i%5)*1.67+R(-.34,.34),z=-25+(i/5|0)*1.84+R(-.4,.4),y=H(x,z);
 rail.span([x,y-.08,z],[x+.09,y+.34,z],.37,.26,color(0x6c5035),8);
 for(let j=0;j<8;j++){
 let a=R(0,tau),u=x+cos(a)*.21,v=z+sin(a)*.21,s=i%3===0?.16:R(1.18,2.54);
 rail.span([u,y+.2,v],[u+cos(a)*s*.29,y+.31+s,v+sin(a)*s*.29],.049,.022,color(0x8e6c3b),5);
 if(s<.22)rail.span([u,y+.447,v],[u,y+.481,v],.054,.051,color(0xf7ce88),5)
 }
 block(x,z,.26,.26)
 }
 scene.add(marsh.mesh(),rail.mesh());return posts
}
