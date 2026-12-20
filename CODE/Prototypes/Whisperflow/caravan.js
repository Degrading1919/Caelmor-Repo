// Portraits of a halted crossing. Mesh axes are X right, Y up and Z forward.
// Section rows describe height, two radii, forward offset and lateral offset.
import * as T from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
const {PI,cos,sin,abs,sqrt}=Math, TAU=PI*2;
const v=p=>new T.Vector3(...p),cache={};
const oak=0x92613c,dark=0x513326,leather=0x663b25,straw=0xdfb87e,
      hemp=0xc7a775,brass=0xe7ad56,iron=0x383333,cream=0xe6d5ab,
      linen=0xd5bb8c, soot=0x292224,brick=0x99432f,woad=0x346269;
function die(n){return ()=>((n=Math.imul(1664525,n)+1013904223>>>0)/4294967296)}
function material(name){
 if(cache[name])return cache[name];
 const m=new T.MeshStandardMaterial({vertexColors:true,roughness:.9,side:T.DoubleSide});
 m.name='Caravan / '+name;
 if(name!=='plain'){
   const c=document.createElement('canvas'),ctx=c.getContext('2d'),r=die(453);
   c.width=c.height=256;ctx.fillStyle='#efefef';ctx.fillRect(0,0,256,256);
   const wood=name==='hew';
   for(let i=0;i<(wood?3200:12500);i++){
     const x=r()*256,y=r()*256,l=r()*(wood?127:10);
     ctx.fillStyle=r()<.6?'rgba(57,37,20,.09)':'rgba(255,252,242,.38)';
     for(let n=-1;n<=0;n++)ctx.fillRect(x+n*256,y,l,.5+1.9*r());
   }
   if(!wood)for(let i=0;i<256;i+=3){ctx.fillStyle='rgba(80,63,42,.08)';ctx.fillRect(i,0,1,256);ctx.fillRect(0,i,256,1)}
   m.map=new T.CanvasTexture(c);m.map.wrapS=m.map.wrapT=T.RepeatWrapping;m.map.colorSpace=T.SRGBColorSpace;
 }
 return cache[name]=m;
}
function group(p,x=0,y=0,z=0){let o=new T.Group();o.position.set(x,y,z);if(p)p.add(o);return o}
function mesh(p,g,c,x=0,y=0,z=0,tex='plain'){
 const m=new T.Mesh(g,material(tex)),col=new T.Color(c),a=g.attributes.position,colors=[];
 g.computeBoundingBox();let b=g.boundingBox;
 for(let i=0;i<a.count;i++){
   let h=(a.getY(i)-b.min.y)/(b.max.y-b.min.y||1),q=.76+.29*h+.03*sin(i);
   colors.push(col.r*q,col.g*q,col.b*q);
 }
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3));
 m.position.set(x,y,z);p.add(m);m.castShadow=m.receiveShadow=true;return m;
}
function box(p,c,x,y,z,w,h,d,t='plain'){return mesh(p,new T.BoxGeometry(w,h,d),c,x,y,z,t)}
function ball(p,c,x,y,z,w,h,d,n=9){
 return mesh(p,new T.SphereGeometry(1,n,Math.max(4,n>>1)).scale(w,h,d),c,x,y,z);
}
function axis(o,a,b,along=[0,1,0]){
 let k=v(a),d=v(b);o.position.lerpVectors(k,d,.5);
 o.quaternion.setFromUnitVectors(v(along),d.sub(k).normalize());return o;
}
function rod(p,c,a,b,r,R=r,n=7){return axis(mesh(p,new T.CylinderGeometry(R,r,v(a).distanceTo(v(b)),n),c),a,b)}
function plank(p,c,a,b,w,d){return axis(box(p,c,0,0,0,v(a).distanceTo(v(b)),w,d,'hew'),a,b,[1,0,0])}
function rope(p,c,r,...pts){
 return mesh(p,new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(v)),pts.length*2,r,4,false),c);
}
function ring(p,c,x,y,z,r,d,horizontal=false){
 const o=mesh(p,new T.TorusGeometry(r,d,5,18),c,x,y,z);o.rotation.y=horizontal?0:PI/2;return o;
}
function skin(p,c,rows,n=10,t='plain',f=()=>0){
 const points=[],uv=[],ix=[];
 rows.forEach(([y,w,d,z=0,x=0],j)=>{
   for(let i=0;i<=n;i++){
     const a=i/n*TAU,q=f(a,j),k=points.length/3;
     points.push(x+(w+q)*sin(a),y,z+(d+q)*cos(a));uv.push(i/n,j/(rows.length-1));
     if(j&&i)ix.push(k-n-2,k-n-1,k,k-n-2,k,k-1);
   }
 });
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(points,3));
 g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(ix);g.computeVertexNormals();return mesh(p,g,c,0,0,0,t);
}
// Collapse fixed geometry into each moving part's local frame.
function bind(p){
 const sets=new Map();
 for(let q of [...p.children])if(q.isMesh){
   q.updateMatrix();
   const g=q.geometry.index?q.geometry.toNonIndexed():q.geometry;
   g.applyMatrix4(q.matrix);
   if(!sets.has(q.material))sets.set(q.material,[]);
   sets.get(q.material).push(g);p.remove(q);
 }
 for(let [mat,gs] of sets){
   const m=new T.Mesh(mergeGeometries(gs),mat);m.name=p.name+' / '+mat.name;
   m.castShadow=m.receiveShadow=true;p.add(m);
 }
}
function canvas(p,r,tint){
 const a=[],u=[],indices=[],n=18,rows=20;
 const at=(i,j)=>{
   const q=i/n*PI,fold=.067*abs(sin(j/rows*PI*4)),w=.866-fold*.42;
   return [cos(q)*w,1.536+(.934-fold)*sin(q)+.01*sin(i*4+j),-1.45+j*2.91/rows];
 };
 for(let j=0;j<=rows;j++)for(let i=0;i<=n;i++){
   let k=a.length/3;a.push(...at(i,j));u.push(i/n,j/rows);
   if(i*j)indices.push(k-n-2,k-n-1,k,k-n-2,k,k-1);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(a,3));
 g.setAttribute('uv',new T.Float32BufferAttribute(u,2));g.setIndex(indices);g.computeVertexNormals();
 mesh(p,g,tint,0,0,0,'linen');
 for(let j of [0,5,10,15,20]){
   rope(p,oak,.031,...Array.from({length:n+1},(_,i)=>at(i,j)));
   if(j===0||j===20)rope(p,brick,.035,...Array.from({length:n+1},(_,i)=>at(i,j===0?.42:19.58)));
   else rope(p,dark,.013,...Array.from({length:n+1},(_,i)=>{let [x,y,z]=at(i,j);return [x*1.038,y+.036,z]}));
 }
 for(let s of [-1,1]){
   plank(p,tint,[s*.866,1.536,-1.45],[s*.866,1.536,1.46],.11,.055);
   for(let i=0;i<8;i++){
     let z=-1.45+i*.36;
     rod(p,hemp,[s*.895,1.56,z],[s*.84,1.256,z+.18],.011);
     rod(p,hemp,[s*.84,1.256,z+.18],[s*.895,1.56,z+.36],.011);
   }
 }
 box(p,0xb17a4d,-.677,2.081,-.418,.03,.394,.437,'linen').rotation.z=-.62;
}
function cart(p,s,r){
 const covered=s%2;
 for(let i=-4;i<=4;i++)plank(p,oak,[-.8,.786,i*.308],[.8,.786,i*.308],.08,.298);
 for(let sign of [-1,1]){
   let X=sign*.52;
   plank(p,dark,[X,.706,-1.535],[X,.706,1.51],.156,.16);
   plank(p,oak,[X,.71,1.2],[sign*.508,1.061,4.32],.09,.082);
   for(let j=0;j<=3;j++){
     let y=.879+j*.171;
     plank(p,[0x735238,0x986741,0xa4764b,0x835835][j],[sign*(.681+j*.042),y,-1.437],[sign*(.681+j*.042),y,1.442],.151,.058);
     plank(p,[0x61412b,oak,0xa57345,0x866346][j],[-.688-j*.042,y,sign*1.453],[.688+j*.042,y,sign*1.453],.15,.068);
   }
   for(let j=-2;j<=2;j++){
     const z=j*.704;
     plank(p,dark,[sign*.71,.76,z],[sign*.873,1.534+.039*sin(j*5+sign),z],.096,.082);
     for(let h of [.87,1.39])ball(p,iron,sign*(.79+.21*(h-.87)),h,z,.018,.026,.023,6);
   }
   const Z=sign*1.51;
   for(let k of [-1,1]){
     box(p,dark,k*.544,1.114,Z,.066,.816,.056);
     for(let y of [.854,1.223,1.379])ball(p,iron,k*.544,y,Z*1.02,.023,.023,.015,6);
   }
   rope(p,hemp,.021,[-.54,1.37,Z],[-.29,1.255,Z*1.07],[.049,1.239,Z*1.08],[.54,1.37,Z]);
 }
 for(let z of (covered?[-.973,.977]:[.003])){
   rod(p,iron,[-1.073,.581,z],[1.073,.581,z],.078);
   for(let S of [-1,1]){
     let x=.936*S;
     for(let i=0;i<12;i++){
       const a=i/12*TAU,pt=(q,m)=>[x,.581+m*cos(q),z+m*sin(q)];
       rod(p,oak,pt(a,.107),pt(a,.522),.042,.025,6);
       plank(p,oak,pt(a,.512),pt(a+PI/6,.512),.088,.095);
     }
     ring(p,iron,x,.581,z,.548,.034).scale.z=1.53;
     rod(p,dark,[x-.143,.581,z],[x+.143,.581,z],.124);
     ring(p,iron,x+S*.112,.581,z,.129,.018);
     rod(p,iron,[x+S*.145,.581,z],[x+S*.19,.581,z],.069);
   }
 }
 for(let i=0;i<10;i++){
   let q=group(p,(i%2?.338:-.338)+r()*.041,.819,Math.floor(i/2)*.545-1.105);
   q.rotation.z=r()*.24-.12;q.rotation.y=r()*.2-.1;
   skin(q,[linen,straw,hemp][i%3],[[0,.21,.19],[.13,.332,.24],[.48,.303,.26],[.689,.226,.23],[.816,.065,.057],[.933,.122,.112],[.92,0,0]],13,'linen',(a,j)=>sin(5*a+j*.23)*.022);
   rod(q,dark,[0,.788,0],[0,.839,0],.091);
   for(let k=0;k<3;k++)box(q,brick,(k-1)*.065,.593,(i<5?-1:1)*.248,.028,.148,.02).rotation.z=.127;
   box(q,brick,0,.596,(i<5?-1:1)*.257,.207,.024,.019).rotation.z=.435;
   const side=i%2?1:-1;
   const mark=(x,y,z)=>[side*x,y,z];
   if(!covered){
     q.scale.y=1.158;
     rod(q,iron,mark(.26,.574,0),mark(.222,.702,0),.012);
     for(let j=0;j<3;j++)for(let k of [-1,1]){
       const y=.568+.037*j,x=.267-j*.014;
       rod(q,iron,mark(x,y,0),mark(x-.017,y+.054,.056*k),.018,.008,5);
     }
   }
   bind(q);
 }
 if(covered)canvas(p,r,s%4===1?0xe4d4ad:0x709491);
 else for(let z of [-.55,.63])rope(p,dark,.022,[-.883,1.25,z],[-.519,1.817,z+.07],[.039,1.782,z],[.581,1.817,z],[.883,1.25,z]);
}
function horse(p,s,r){
 const coat=[0x754932,0x643929,0x633222,0x8a5135,0x553224][s%5];
 // Draft cob. Leg axes are offset in pairs so the animal can rest one hoof.
 const body=skin(p,coat,[[-1.139,.042,.105,-1.197],[-1.024,.31,.346,-1.184],[-.77,.395,.449,-1.185],[-.35,.392,.355,-1.18],[.009,.435,.449,-1.176],[.403,.404,.477,-1.156],[.776,.325,.398,-1.168],[.918,.152,.225,-1.19],[.956,0,0,-1.207]],13);
 body.rotation.x=PI/2;
 const nod=group(p,0,1.363,.671),neck=group(nod,0,-1.363,-.671);
 skin(neck,coat,[[.95,.24,.218,.577],[1.289,.309,.423,.707],[1.566,.243,.323,.858],[1.86,.177,.259,1.093],[2.03,.145,.157,1.195],[2.089,.064,.086,1.222]],12);
 const head=group(neck,0,1.973,1.215);
 head.rotation.x=-.258;head.rotation.y=(s%3-1)*.18;
 skin(head,coat,[[-.587,.045,.067,.332],[-.543,.119,.137,.325],[-.427,.111,.141,.277],[-.284,.109,.179,.159],[-.133,.173,.247,.069],[.032,.163,.221,.021],[.13,.09,.145,.022],[.161,0,0,0]],12);
 ball(head,dark,0,-.503,.334,.136,.118,.147);
 ball(head,straw,0,-.177,.313,.033,.18,.019).rotation.x=-.452;
 for(let k of [-1,1]){
   rod(head,coat,[k*.084,.036,.045],[k*.149,.312,.095],.069,.016);
   ball(head,soot,.159*k,-.091,.158,.03,.04,.038);
   ball(head,cream,.18*k,-.08,.163,.012,.012,.011,6);
   ball(head,soot,.079*k,-.507,.448,.031,.027,.03,7);
   rope(head,oak,.019,[k*.073,.155,.067],[k*.174,-.061,.05],[k*.129,-.389,.292],[k*.113,-.463,.397]);
   ring(head,brass,k*.136,-.395,.3,.045,.011);
   const bit=v([k*.136,-.395,.3]).applyEuler(head.rotation).add(head.position);
   rope(p,leather,.016,bit.toArray(),[k*.411,1.272,.843],[k*.477,1.334,.03],[k*.568,1.24,-1.231],[k*.513,.758,-2.172]);
   rod(p,oak,[k*.494,.745,-2.17],[k*.549,.936,-2.144],.031);
   for(let front of [false,true]){
     const x=k*(front?.226:.239),z=(front?.578:-.752)+k*.057;
     const hock=z+(front?-.028:-.148),foot=z+(front?-.017:-.123)-k*.068;
     ball(p,coat,x,1.054,z,.18,.373,front?.212:.274);
     rod(p,coat,[x,1.061,z],[x,.754,z+.011],.179,.119);
     ball(p,coat,x,.754,z+.011,.126,.142,.119);
     rod(p,coat,[x,.754,z+.011],[x,.498,hock],.117,.077);
     ball(p,coat,x,.485,hock,.084,.093,.096,7);
     rod(p,dark,[x,.476,hock],[x,.222,foot],.062,.051);
     ball(p,dark,x,.199,foot,.082,.087,.096,8);
     rod(p,(k===1||front)?cream:coat,[x,.211,foot],[x,.089,foot+.062],.072,.089);
     rod(p,soot,[x,.006,foot+.086],[x,.104,foot+.081],.115,.093,8);
   }
   rope(p,dark,.079,[0,1.776,.593],[k*.277,1.578,.674],[k*.383,1.254,.837],[k*.269,1.012,.977],[0,.962,.994]);
   rope(p,oak,.04,[0,1.802,.624],[k*.305,1.598,.704],[k*.418,1.266,.857],[k*.304,1.023,.991],[0,.937,1.005]);
   rope(p,oak,.034,[0,1.632,.093],[k*.36,1.448,.096],[k*.431,1.098,.082],[k*.295,.831,.128],[0,.762,.139]);
   ring(p,brass,.451*k,1.208,.77,.082,.019);
   rod(p,leather,[k*.424,1.202,.79],[k*.509,1.045,.637],.028);
   rod(p,leather,[k*.411,1.08,.083],[k*.499,1.002,.004],.034);
 }
 rope(head,oak,.025,[-.128,-.401,.296],[0,-.423,.436],[.128,-.401,.296]);
 for(let i=0;i<12;i++){
   let t=i/11;
   let z=.595+t*.487,h=1.723+t*.423;
   rod(neck,soot,[-.022,h,z],[.186,.031+h-r()*.292,z-.069],.097,.021);
 }
 rod(head,soot,[0,.104,.041],[-.041,-.044,.277],.106,.017);
 const twitch=group(p,0,1.39,-1.002),tail=group(twitch,0,-1.39,1.002);
 for(let i=0;i<5;i++){
   let d=r()*.108-.054;
   rope(tail,soot,.046,[d,1.39,-1.002],[d,1.258,-1.179],[d*1.6,.666,-1.221],[d*2.1+.113,.312,-1.258]);
 }
 bind(head);bind(tail);bind(neck);
 p.userData.tick=t=>{
   const q=t+s*47;
   nod.rotation.x=.016*sin(q*1.48)+.051*Math.max(0,cos(q*.927))**6;
   twitch.rotation.z=.13*sin(q*1.61)+.39*Math.max(0,sin(q*.94))**6*sin(7*q);
   twitch.rotation.x=.055+.082*cos(q*1.61);
 };
}
function trunk(p,s,r){
 const c=0x84482e;
 for(let j=0;j<4;j++)box(p,j===2?0x995638:c,-.35,.092+j*.138,0,.976,.131,.593,'hew');
 for(let i of [-1,1]){
   const x=-.35+i*.319;
   for(let k of [-1,1]){
     box(p,iron,x,.308,.302*k,.072,.581,.026);
     for(let y of [.091,.433,.552])ball(p,brass,x,y,k*.322,.015,.015,.014,6);
   }
   box(p,iron,x,.596,0,.072,.026,.623);
   ring(p,iron,-.35+i*.51,.344,0,.079,.015);
 }
 box(p,oak,-.35,.56,0,1.003,.049,.609,'hew');box(p,brass,-.35,.443,.31,.135,.143,.026);
 ball(p,dark,-.35,.434,.328,.017,.029,.01);
 const q=group(p,.49,0,0);
 rod(q,hemp,[0,.013,0],[0,.085,0],.355,.346,18);
 for(let i=0;i<15;i++){
   let a=i*TAU/15;
   const ray=(w,h)=>[cos(a)*w,h,sin(a)*w];
   rope(q,i%3===1?straw:oak,.014,ray(.333,.065),ray(.307,.339),ray(.211,.513),ray(.065,.614));
 }
 for(let [y,w] of [[.08,.337],[.147,.327],[.369,.299],[.488,.234],[.61,.097]]){
   let hoop=ring(q,hemp,0,y,0,w,.018,true);hoop.rotation.x=PI/2;
 }
 ring(q,dark,0,.673,0,.087,.015,true);
 ball(q,brick,0,.249,-.031,.142,.129,.193);
 for(let i of [-1,1]){
   ball(q,oak,.102*i,.267,-.043,.06,.081,.129);
   rod(q,straw,[i*.056,.066,0],[i*.056,.194,0],.014);
   rod(q,soot,[i*.056,.243,-.168],[i*.067,.394,-.288],.049,.017);
   ball(q,soot,i*.065,.399,.162,.013,.014,.011);
 }
 ball(q,straw,0,.362,.145,.072,.094,.071);
 rod(q,brass,[0,.375,.197],[0,.36,.253],.032,.002);
 ball(q,brick,0,.452,.142,.027,.039,.076);
 bind(q);
}
function figure(p,s,r,pc,sitting){
 const hat=s%5===0&&!pc, scarf=s%3===0&&!pc, cap=s%4===1&&!pc;
 const coat=pc||s===7||s===9;
 const apron=!pc&&s%3===0,dace=sitting||(!pc&&s===8);
 const smock=pc?0x644533:[0x778067,0x744037,0x527073,0x8d654b,0x886c3e,0x5d5740,0x685441,0x405564][s%8];
 const collar=pc?0x355761:[0x938059,0xa19474,0x525044,0x975541,0xccac71,0x584039,0x657069][s%7];
 const flesh=[0xc89165,0xbc8460,0xd39e77,0xa46949,0xe4b990,0xa96c46,0x90593f][s%7];
 const hair=[0x433028,0x322522,0x83472c,0x533420,0x97866b,0x563020][s%6];
 const trim=pc?0xe2ab50:straw;
 const leg=pc?0x42332e:0x51453d;
 const body=group(p,0,.882);body.name='Doublet';
 const folds=(a,j)=>.009*sin(8*a+.26*j);
 const dropping=sitting?-.055:-.194;
 skin(body,smock,[[dropping,.224,.177],[dropping+.058,.203,.169],[.051,.168,.133],[.143,.156,.121],[.317,.204,.139],[.435,.205,.122],[.493,.148,.097],[.518,.049,.06]],19,'plain',folds);
 skin(body,dark,[[dropping-.006,.226,.179],[dropping+.019,.221,.177]],19,'plain',folds);
 skin(body,collar,[[dropping+.023,.22,.179],[dropping+.039,.216,.177]],19,'plain',folds);
 if(apron){
   skin(body,smock,[[-.701,.288,.234],[-.563,.277,.218],[-.326,.254,.214],[-.136,.214,.169],[.07,.17,.149]],19,'plain',folds);
   skin(body,collar,[[-.681,.293,.239],[-.648,.29,.238]],19,'plain',folds);
   skin(body,s===3?0xada48e:0x86796a,[[-.539,.215,.141,.099],[-.306,.187,.123,.101],[-.145,.168,.098,.099],[.043,.129,.072,.078]],16,'plain',folds);
 }
 if(s===4||s===7||s===10){
   const plaid=group(body,-.161,.141,-.117);
   plaid.rotation.z=-.188;
   skin(plaid,s===7?brick:0x92805f,[[-.337,.087,.124],[-.272,.088,.137],[.216,.101,.176],[.319,.093,.168],[.358,.052,.131]],12,'plain',folds);
   for(let y of [.161,.183,-.261,-.238])rod(plaid,hemp,[-.064,y,-.092],[-.078,y-.03,.107],.008);
   bind(plaid);
 }
 skin(body,leather,[[.046,.18,.143],[.111,.17,.135]],14);
 box(body,brass,.015,.079,.142,.086,.062,.021);
 box(body,dark,.015,.079,.154,.063,.036,.015);
 box(body,brass,.03,.082,.164,.043,.011,.012);
 for(let i=0;i<4;i++)ball(body,brass,.037,.204+i*.05,.143,.011,.012,.012,6);
 // A slung satchel fastened just off the right hip.
 rope(body,dark,.028,[-.171,.427,-.136],[-.179,.486,.02],[-.12,.391,.134],[.012,.248,.141],[.171,.075,.092]);
 ball(body,leather,.197,.026,.021,.083,.119,.113);
 ball(body,oak,.212,.068,.023,.08,.076,.104);
 ball(body,brass,.289,.049,.035,.014,.016,.017,6);
 rod(body,flesh,[0,.427,0],[0,.649,.017],.068,.073);
 skin(body,collar,[[.336,.213,.15],[.38,.257,.166],[.426,.239,.151],[.476,.184,.13],[.526,.143,.119],[.548,.138,.128],[.569,.111,.089]],19,'plain',folds);
 skin(body,trim,[[.342,.228,.159],[.354,.243,.166]],18);
 for(let j=0;j<2;j++)rope(body,j===0?collar:smock,.017,[-.128,.413+j*.038,.128],[-.002,.392+j*.047,.151],[.177,.433+j*.031,.085]);
 ball(body,trim,-.128,.429,.141,.036,.037,.019,7);
 ball(body,iron,-.128,.429,.154,.023,.023,.014,7);
 const head=group(body,0,.545,.012);head.name='Head';
 head.scale.set(.906,.944,.93);
 skin(head,flesh,[[0,.05,.047,.053],[.036,.094,.081,.041],[.108,.123,.111,.026],[.189,.129,.122,.012],[.258,.09,.092],[.275,0,0]],15);
 rod(head,flesh,[0,.147,.124],[0,.092,.158],.016,.023);
 ball(head,hair,0,.205,-.023,.14,.123,.147,10);
 ball(head,hair,0,.126,-.073,.129,.103,.086);
 for(let k of [-1,1]){
   ball(head,flesh,k*.122,.106,.008,.024,.046,.029,7);
   ball(head,hair,k*.103,.168,.066,.034,.083,.041,7);
   ball(head,0xbba58b,k*.048,.127,.13,.019,.01,.006,6);
   ball(head,soot,k*.046,.125,.133,.011,.009,.007,6);
   box(head,hair,k*.049,.146,.13,.062,.012,.014).rotation.z=k*.108;
 }
 for(let i=0;i<12;i++){
   const a=i*.379+1.018;
   const z=.125*cos(a),x=.104*sin(a),h=.054+.063*r();
   rod(head,hair,[x*.75,.258+r()*.032,z*.64-.023],[x*1.19,h,z-.036],.047,.019,6);
   if(!scarf&&!cap&&!hat){
     const lock=ball(head,hair,x*1.065,.189,z*.958-.022,.034,.083,.034,7);
     lock.rotation.z=.257*cos(a);
     lock.rotation.x=.25;
   }
 }
 box(head,0x813e33,0,.05,.123,.055,.009,.01);
 if(pc||(!scarf&&s%4!==2)){
   ball(head,hair,0,.012,.078,.088,.068,.066,9);
   for(let i of [-1,1])rod(head,hair,[0,.054,.125],[i*.066,.024,.121],.018,.01);
   for(let k of [-1,1])rod(head,hair,[k*.107,.117,.067],[k*.042,-.016,.084],.025,.048);
 }
 if(scarf||cap||hat){
   let c=scarf?cream:smock;
   skin(head,c,[[.179,.137,.166,-.008],[.219,.165,.184,-.011],[.293,.14,.15,-.013],[.373,.082,.08,-.047],[.381,0,0,-.044]],12);
   if(scarf){
     ball(head,c,0,.143,-.145,.152,.134,.104);
     rod(head,c,[.032,.16,-.213],[-.115,-.131,-.17],.059,.025);
   }
   if(hat)rod(head,straw,[0,.211,.011],[0,.235,.011],.289,.223,14);
   if(!hat)skin(head,scarf?hemp:collar,[[.185,.145,.16,-.01],[.196,.155,.181,-.011],[.209,.15,.177,-.012]],12);
   for(let k of [-1,1])rod(head,hair,[k*.018,.207,.128],[k*.114,.13,.086],.028,.012);
 }
 if(dace){
   ball(head,hair,0,.249,-.022,.136,.105,.129);
   for(let i=0;i<3;i++)rod(head,i===1?cream:linen,[0,.171+i*.032,-.014],[0,.207+i*.032,-.014],.157,.156,12);
   ball(head,brick,.082,.221,.114,.024,.018,.009);
 }
 const cape=group(body,0,.445,-.017);cape.name='Mantle';
 if(coat){
   const creases=(a,j)=>.035*sin(a*7+.24*j)+.022*sin(4*a-j*.124);
   const length=pc?.866:.755;
   const fabric=skin(cape,collar,[[-length,.353,.156,-.213],[-.693,.318,.143,-.198],[-.553,.305,.14,-.173],[-.298,.218,.114,-.133],[-.083,.224,.118,-.076],[.011,.172,.091,-.061]],35,'plain',creases);
   const hem=skin(cape,trim,[[-length-.023,.355,.157,-.214],[-length+.004,.353,.156,-.213]],35,'plain',a=>creases(a,0));
   const welt=skin(cape,trim,[[-length+.039,.35,.157,-.213],[-length+.047,.348,.155,-.212]],35,'plain',a=>creases(a,0));
   for(const m of [fabric,hem,welt]){
     const a=m.geometry.attributes.position;
     for(let i=0;i<a.count;i++){
       const theta=(i%36)/35*TAU, h=a.getY(i);
       a.setY(i,h+(.077*sin(theta)+.022*sin(theta*6)+.014*cos(theta*3))*Math.max(0,-h/length)**3);
     }
     m.geometry.computeVertexNormals();
   }
   if(pc){
     const badge=group(cape,0,-length+.137,-.371);
     badge.rotation.x=.188;
     for(let i of [-1,1])for(let j=0;j<3;j++)rod(badge,trim,[0,j*.039-.047,0],[i*.05,j*.039+.011,0],.012,.004);
     rod(badge,trim,[0,-.079,0],[0,.079,0],.009);
     bind(badge);
   }
   // Sculpted hood gathers around, but leaves the face open.
   ball(body,collar,0,.492,-.106,.171,.144,.147);
 }
 if(pc){
   const bundle=group(cape,-.014,-.208,-.308);bundle.rotation.z=.078;
   rod(bundle,oak,[-.214,0,0],[.214,0,0],.096,.096,10);
   for(let i of [-1,1]){
     rod(bundle,dark,[i*.121,0,0],[i*.16,0,0],.103);
     rod(cape,dark,[i*.115,-.011,-.134],[i*.136,-.196,-.319],.025);
     ring(bundle,hemp,i*.217,0,0,.059,.009);
     ring(bundle,hemp,i*.218,0,0,.029,.007);
   }
   bind(bundle);
 }
 const sides=[-1,1].map(k=>{
   const upper=group(body,k*.203,.365,.001),arm=group(upper,0,-.292,.021);
   upper.name='Sleeve';arm.name='Cuff';
   ball(upper,smock,0,-.074,.005,.087,.121,.095);
   rod(upper,smock,[0,-.043,0],[0,-.287,.019],.086,.065);
   rod(upper,collar,[0,-.129,.01],[0,-.168,.015],.087,.084);
   rod(upper,trim,[0,-.144,.012],[0,-.152,.013],.088);
   ball(arm,smock,0,-.022,0,.07,.086,.076,7);
   rod(arm,smock,[0,0,0],[0,-.215,.023],.069,.046);
   rod(arm,leather,[0,-.145,.013],[0,-.252,.032],.062,.058);
   rod(arm,trim,[0,-.181,.022],[0,-.196,.025],.064);
   ball(arm,pc?dark:flesh,0,-.302,.056,.047,.09,.057,8);
   ball(arm,pc?dark:flesh,-k*.029,-.276,.099,.024,.044,.02,6);
   const thigh=group(p,k*.106,.882),shin=group(thigh,0,-.408),foot=group(shin,0,-.378);
   thigh.name='Breeches';shin.name='Gaiter';foot.name='Boot';
   rod(thigh,leg,[0,0,0],[0,-.409,0],.114,.079);
   ball(thigh,leg,0,-.31,0,.093,.118,.092,8);
   ball(shin,leg,0,0,0,.085,.095,.082,8);
   skin(shin,dark,[[-.392,.064,.074],[-.251,.067,.074],[-.132,.088,.095],[-.065,.09,.091],[-.053,.076,.072]],9);
   rod(shin,oak,[0,-.112,0],[0,-.071,0],.099,.102,9);
   rod(shin,leather,[0,-.302,0],[0,-.273,0],.077,.075);
   for(let i=0;i<3;i++)rod(shin,hemp,[k*.05,-.156-i*.032,.069],[-k*.046,-.19-i*.032,.071],.006);
   ball(foot,dark,0,-.033,.052,.078,.068,.139);
   if(apron)rod(foot,dark,[0,-.03,0],[0,.199,0],.064,.076);
   ball(foot,leather,0,-.047,.108,.079,.051,.099);
   skin(foot,soot,[[-.1,.056,.117,.056],[-.087,.083,.147,.061],[-.065,.081,.147,.061]],10);
   for(let o of [upper,arm,thigh,shin,foot])bind(o);
   if(apron)for(let limb of [thigh,shin])for(let mesh of limb.children)if(mesh.isMesh)mesh.visible=false;
   return {upper,arm,thigh,shin,foot,k};
 });
 bind(body);bind(head);bind(cape);
 if(!cache.woven){
   const wool=material('linen').clone();
   wool.name='Caravan / clothing';
   wool.map=wool.map.clone();wool.map.repeat.set(3,3);wool.map.needsUpdate=true;
   cache.woven=wool;
 }
 p.traverse(o=>{if(o.isMesh&&o.material===cache.plain)o.material=cache.woven;});
 if(!pc&&!sitting)p.scale.set(.93+.183*r(),.914+.073*r(),.943+.086*r());
 p.userData.tick=(t,walking)=>{
   const b=t*1.89+s*3,u=t*TAU/.557,walk=walking?1:0;
   const hip=sitting?.596:(walking?.788+.032*cos(2*u):.861);
   body.position.y=hip+.005*sin(b);body.position.x=.024*(walking?sin(u):sin(.43*b));
   body.rotation.y=(walking?.131*sin(u):.119*sin(.42*b));
   body.rotation.x=walking?.103:.032+.014*sin(b);
   head.rotation.y=.278*sin(t*.76+s);head.rotation.x=.064+.063*cos(.741*b);
   cape.rotation.x=.07+walk*(.234+.09*cos(2*u));
   cape.rotation.z=.043*sin(t*2+s)+.087*walk*cos(u);
   const talk=.5+.5*sin(2.06*t+s), occupied=!pc&&!walking;
   if(occupied){
     body.rotation.x=(sitting?.316:s===4||s===5?.197:s===3?.132:.046)+.022*sin(b);
     body.rotation.z=.052*cos(b*.42+s);
     head.rotation.x=(s===4||s===5||sitting?.219:.06)+.103*sin(t*1.56+s);
     body.position.x+=s%2?.036:-.036;
   }
   for(let {upper,arm,thigh,shin,foot,k} of sides){
     // Three.js units are metres. During stance, counter the 3.7 m/s path velocity.
     const phase=k===1?u:u+PI, secs=(phase/TAU*.557+.093)%.557;
     const stride=(secs-.186)/(.557-.186), planted=secs<.186;
     const trace=planted?3.7*(.093-secs):-.3441*cos(PI*stride);
     const toe=sitting?.512+k*.091:walking?trace*(apron?.39:1):k*(apron?.032:.104);
     const lift=walk*(planted?0:.147*sin(PI*stride));
     const h=hip-.099-lift,dx=sqrt(h*h+toe*toe);
     const bend=Math.acos(T.MathUtils.clamp((dx*dx-.408**2-.378**2)/(2*.408*.378),-1,1));
     const swing=-Math.atan2(toe,h)-Math.atan2(.378*sin(bend),.408+.378*cos(bend));
     thigh.position.y=hip;thigh.position.x=k*.109+body.position.x;
     thigh.rotation.x=swing;shin.rotation.x=bend;foot.rotation.x=-swing-bend;
     upper.rotation.z=k*.143;upper.rotation.x=walking?trace*1.41+.1:.051+.046*cos(b);
     arm.rotation.x=walking?-.42:(!pc&&s%2&&k===1?-1.33:-.229);
     arm.rotation.z=!walking&&!pc&&s%2&&k===1?-.74:0;
     if(occupied){
       if(sitting){
         upper.rotation.x=-.982+.029*sin(b);upper.rotation.z=-k*.046;
         arm.rotation.x=-.903;arm.rotation.z=-k*.519;
       }else if(s===2||s===9){
         upper.rotation.x=-.416;upper.rotation.z=k*.147;
         arm.rotation.z=-k*.929;arm.rotation.x=-1.92-k*.32;
       }else if(s===1&&k===1||s===3&&k===-1){
         upper.rotation.x=-.13-talk*.37;arm.rotation.x=-1.17-.238*cos(1.789*t);
         arm.rotation.z=-k*.196;
       }else if(s===4||s===5||s===7){
         upper.rotation.x=.312;arm.rotation.x=.213;arm.rotation.z=-k*.836;
       }else if(s===6||s===11){
         upper.rotation.x=-.328;upper.rotation.z=k*.069;
         arm.rotation.x=-.836;arm.rotation.z=-k*.826;
       }
     }
   }
 };
 p.userData.tick(0,false);
}
export function make(kind,seed=1){
 const p=group(null),r=die(seed*9193+129);p.name=kind+'_'+seed;
 if(kind==='person'||kind==='player'||kind==='sit')figure(p,kind==='sit'?8:seed,r,kind==='player',kind==='sit');
 else {
   if(kind==='cart')cart(p,seed,r);
   else if(kind==='horse')horse(p,seed,r);
   else if(kind==='trunk')trunk(p,seed,r);
   else throw new Error('Unknown caravan piece '+kind);
   bind(p);
 }
 return p;
}
