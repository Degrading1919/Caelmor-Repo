import * as T from 'three';
import {Field,canvas,color} from '../../whisperflow/land.js';

// Brookhollow, eastern quay. Local metres from the high street. South is +Z.
// One local seed per build. No allocations or random draws in the animation loop.
export function waterfront(group,H,ticks){
 const {sin,cos,PI,hypot}=Math,turn=PI*2;
 let seed=1925;
 const rand=(a=0,b=1)=>a+(b-a)*((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/4294967296);
 const mix=(a,b,t)=>a.map((k,i)=>k+t*(b[i]-k)),add=(a,b,d=1)=>a.map((k,i)=>k+d*b[i]);
 const unit=a=>a.map(x=>x/hypot(...a)),cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u];
 const grain=canvas(256,(ctx,w)=>{
  ctx.fillStyle='#faf3e9';ctx.fillRect(0,0,w,w);
  for(let i=0;i<2900;i++){
   ctx.fillStyle=rand()<.2?'#fff':'#352214';ctx.globalAlpha=rand(.015,.31);
   ctx.fillRect(rand(0,w),rand(0,w),rand(1,36),rand(.3,1.7))
  }
  for(let k of [0,w-2]){ctx.globalAlpha=.3;ctx.fillStyle='#3d281e';ctx.fillRect(0,k,w,2)}
 });
 const mat=new T.MeshLambertMaterial({vertexColors:true,map:grain,side:T.DoubleSide});
 mat.name='Tide-worn boards and cargo';
 let f=new Field();
 function keep(name){
  const o=f.mesh(mat);o.name=name;group.add(o);f=new Field();return o
 }
 const oak=0x956b42,pale=0xc0996a,tar=0x57402d,wet=0x383329,hemp=0xc8a46e,iron=0x433b36,red=0xb55332,blue=0x496364;
 const timber=()=>[oak,0x8c704e,0x956a45,0x877059,0xa78462,0x9d7651,0xb18961][rand(0,7)|0];
 function frame(a,b){
  const d=unit(add(b,a,-1)),v=unit(cross(d,Math.abs(d[1])<.95?[0,1,0]:[0,0,1]));
  return [v,cross(v,d)]
 }
 // One local UV per face, dark bottom arris and weathered end grain.
 function beam(a,b,w,h,c){
  const [v,u]=frame(a,b);
  const q=(p,s,t)=>add(add(p,v,w*s*.5),u,h*t*.5);
  const corners=p=>[q(p,-1,-1),q(p,-1,1),q(p,1,1),q(p,1,-1)];
  const A=corners(a),B=corners(b);
  for(let k=0;k<4;k++){
   let n=(k+1)%4;
   f.quad(A[k],B[k],B[n],A[n],color(c,[.86,1.1,.92,.62][k]))
  }
  f.quad(...A,color(c,.8));f.quad(...B,color(c,.96))
 }
 function box(x,y,z,w,h,d,c){beam([x-w/2,y,z],[x+w/2,y,z],d,h,c)}
 function rod(a,b,r,s,c,n=7){
  const [v,u]=frame(a,b),pt=(p,i,t)=>add(add(p,v,t*cos(turn*i/n)),u,t*sin(turn*i/n));
  for(let i=0;i<n;i++){
   let k=pt(a,i,r),l=pt(a,i+1,r),m=pt(b,i+1,s),o=pt(b,i,s);
   f.quad(k,l,m,o,color(c,rand(.78,1.14)));
   if(s>.05)f.tri(o,m,b,color(c,1.09))
  }
 }
 function post(x,z,y,b,r,c=oak,n=8){rod([x,y,z],[x,b,z],r,r*.96,c,n)}
 function rope(a,b,sag,r=.022,c=hemp,n=7){
  let p=a;
  for(let i=1;i<=n;i++){
   const t=i/n,q=mix(a,b,t);q[1]-=4*sag*t*(1-t);rod(p,q,r,r,c,4);p=q
  }
 }
 function coil(x,y,z){
  let p=[x+.14,y,z];
  for(let i=1;i<=56;i++){
   const r=.14+i*.0046,a=i*turn/14,q=[x+cos(a)*r,y+.009*sin(a*2),z+sin(a)*r*.83];
   rod(p,q,.024,.024,hemp,4);p=q
  }
  rope(p,[x+.73,y,z+.39],0,.024)
 }
 function cask(x,y,z,w=.34,h=.89){
  const n=11,at=(i,t)=>[x+w*cos(turn*i/n)*(.86+.14*sin(t*PI)),y+t*h,z+w*sin(turn*i/n)*(.86+.14*sin(t*PI))];
  for(let i=0;i<n;i++){
   const c=color(timber());
   for(let t of [0,.5])f.quad(at(i,t),at(i+.974,t),at(i+.974,t+.5),at(i,t+.5),c);
   f.tri(at(i,1),at(i+1,1),[x,y+h,z],color(oak,.86))
  }
  for(let t of [.075,.35,.75,.92]){
   let r=w*(.86+.14*sin(t*PI))+.009;
   post(x,z,y+t*h-.022,y+t*h+.022,r,iron,n)
  }
 }
 function crate(x,y,z,s=.91){
  for(let i=0;i<5;i++)box(x,y+s*(.068+.14*i),z,s*.94,s*.132,.76*s,timber());
  for(let a of [-1,1]){
   for(let b of [-1,1])box(x+a*s*.46,y+s*.36,z+b*s*.392,.075,s*.74,.07,pale);
   beam([x-s*.456,y+.052,z+a*s*.41],[x+s*.456,y+s*.65,z+a*s*.41],.044,.085,pale);
   box(x+a*s*.34,y+s*.72,z,.058,.041,s*.81,tar)
  }
 }
 const top=.36,ramp=z=>top+(H(0,62)-top)*Math.max(0,Math.min(1,(66-z)/4));
 // Piles bear a grid of stringers. Offset plank ends bear on the middle stringer.
 for(const x of [-3.72,-1.88,0,1.88,3.72]){
  const tall=Math.abs(x)>3;
  beam([x,ramp(62)-.235,61.95],[x,.125,66],.28,.26,tar);
  beam([x,.125,65.93],[x,.125,85.13],.28,.26,tar);
  for(let i=0;i<=5;i++){
   const z=66.18+i*3.704,h=tall?rand(.94,1.24):.08;
   post(x,z,-2,h,.178,tar);
   post(x,z,-.42,-.17,.19,wet);
   if(!tall)continue;
   post(x,z,h,h+.03,.16,pale);
   if(i===0||i===5)post(x,z,h-.186,h-.119,.173,0xe9d5ac);
   for(let j=0;j<3;j++)post(x,z,.63+j*.048,.675+j*.048,.206,j===1?0xac8750:hemp);
   post(x,z,h-.112,h-.046,.18,iron);
   if(i>0){
    beam([x,-.72,z-3.704],[x,.24,z],.151,.158,wet);
    if(i===1||i===3)rope([x,.77,z-3.704],[x,.77,z],.19,.04)
   }
  }
 }
 const dz=23/83;
 for(let r=0;r<83;r++){
  const z=62+(r+.5)*dz,h=ramp(z)+rand(-.011,.011);
  for(let s of [-1,1]){
   const end=4+rand(-.04,.045),w=end-.009;
   const plank=r%17===1||r%17===2?pale:timber();
   box(s*(end-w/2),h-.049,z,w,.098,dz-.014,plank);
   const wear=Math.max(0,Math.min(1,(r-10)/8));
   const edge=3.25+.16*sin(.37*r)+.11*cos(r);
   const P=(u,v)=>[s*u,h+.0018,z+v];
   const brown=color(plank,.63),sun=color(plank,1.12);
   f.quad(P(edge-.22*wear,-.13),P(end,-.13),P(end,.13),P(edge,.13),brown,brown);
   const u=1.12+.13*sin(.08*r);
   f.quad(P(u-.28,-.128),P(u+.24,-.128),P(u+.26,.128),P(u-.21,.128),sun);
   for(let x of [.087,1.88,3.42])post(s*x,z,h,h+.009,.02,iron,5);
   if(rand()<.7)box(rand(.5,3)*s,h+.002,z+rand(-.095,.095),rand(.2,.84),.003,.008,tar)
  }
 }
 for(let i=0;i<3;i++){
  // Nan's worn step descends from the outboard side.
  const x=4.18+i*.335,y=.294-i*.187;
  box(x,y,72,.34,.12,2.41,i===2?wet:timber());
  for(let s of [-1,1])post(x,72+s*1.065,-.85,y,.086,wet)
 }
 for(let [x,z] of [[-2.94,67],[-2.9,68.05],[-3.05,81.56],[2.86,78.8],[2.8,79.58]])crate(x,top,z);
 crate(-2.91,top+.684,67.38,.72);
 for(let [x,z] of [[2.92,68],[3.15,69],[2.49,68.61],[-3.08,82.65],[-2.56,83.4]])cask(x,top,z);
 coil(-2.83,.41,75.1);coil(3,.41,83.3);
 // Braced timber derrick. The iron axle carries a crank, a rope drum and a raised load.
 const X=-3.16,Z=72.64;
 post(X,Z,.3,5.02,.212,tar);
 for(let s of [-1,1]){
  beam([X,.46,Z+s*1.51],[X,2.58,Z],.177,.201,oak);
  beam([X,.46,Z+s*1.64],[X,.46,Z],.26,.21,tar)
 }
 for(let y of [1.71,2.1,3.83,4.61])post(X,Z,y,y+.14,.231,iron);
 beam([X+.19,3.74,Z],[-6.65,4.48,Z],.244,.251,oak);
 beam([X,2.15,Z],[-5.41,4.19,Z],.184,.191,tar);
 rope([X,4.89,Z],[-6.36,4.51,Z],.021,.04);
 for(let u of [-.34,.34])box(X,1.42,Z+u,.79,.18,.14,oak);
 rod([X+.3,1.45,Z-.52],[X+.3,1.45,Z+.62],.15,.15,tar,11);
 for(let j=-4;j<=4;j++)rod([X+.3,1.45,Z+.059*j],[X+.3,1.45,Z+.059*j+.054],.203,.203,hemp,10);
 beam([X+.3,1.45,Z+.58],[X+.72,1.16,Z+.58],.066,.065,iron);
 rod([X+.72,1.16,Z+.58],[X+.72,1.16,Z+.88],.049,.048,pale);
 for(let [x,y] of [[X+.3,3.91],[-6.33,4.53]])rod([x,y,Z-.17],[x,y,Z+.17],.18,.18,iron,10);
 rope([X+.5,1.45,Z],[X+.48,3.98,Z],0,.027);
 rope([X+.3,4.08,Z],[-6.34,4.7,Z],.07,.026);
 post(-6.485,Z,2.66,4.54,.027,hemp,5);
 const load=-6.485;
 crate(load,1.52,Z,1);
 for(let s of [-1,1])for(let d of [-1,1])rod([load,2.7,Z],[load+s*.46,2.19,Z+d*.407],.024,.024,hemp,4);
 keep('The hoist and the river steps');

 // Loaded grain lighter and a low fishing punt. Construction follows the curved rib stations.
 function hull(x,z,L,w,cover){
  function point(i,s,t){
   const u=i/8,edge=.09+w*(1-Math.abs(u)**2.55);
   return [x+s*edge*(.7+.3*t),-.71+t*(cover?1.03:.82)+.27*u*u,z+u*L]
  }
  for(let i=-8;i<8;i++){
   for(let s of [-1,1]){
    for(let j=0;j<5;j++){
     const a=j/5,b=a+.195;
     f.quad(point(i,s,a),point(i+1,s,a),point(i+1,s,b),point(i,s,b),color([wet,tar,0x63503d,cover?red:blue,tar][j],rand(.83,1.11)))
    }
    beam(point(i,s,1),point(i+1,s,1),.107,.096,oak);
    if(i%2===0)beam(point(i,s*.92,.2),point(i,s*.92,1),.062,.07,tar)
   }
   f.quad(point(i,-1,.36),point(i,1,.36),point(i+1,1,.36),point(i+1,-1,.36),color(timber()));
   if(i%3===0)beam(point(i,-1,.72),point(i,1,.72),.23,.078,oak)
  }
  for(let s of [-1,1]){
   beam(point(s*8,0,0),point(s*8,0,1.24),.17,.18,tar);
   for(let i=0;i<4;i++)post(x,z+s*L,.33+i*.04,.37+i*.04,.141,hemp)
  }
  if(cover){
   // Sheer tarpaulin on ribs held by two long lines. Broken stripes mark a repaired panel.
   function bow(i,j){const a=PI*i/10;return [x+cos(a)*1.42,.36+1.26*sin(a)-.079*(j%2),z+.51+j*.47]}
   for(let j=0;j<8;j++){
    for(let i=0;i<10;i++){
     f.quad(bow(i,j),bow(i,j+1),bow(i+1,j+1),bow(i+1,j),color([0xb59361,0xc7ad81,blue,blue,0xac905d,0x9e814f,0xbfa677,0xab8d58][j]));
     if(j%2===0)rod(bow(i,j),bow(i+1,j),.045,.045,tar,5)
    }
   }
   for(let i=0;i<10;i++)rod(bow(i,8),bow(i+1,8),.045,.045,oak,5);
   for(let s of [-1,1]){
    rope([x+s*1.45,.4,z+.49],[x+s*1.45,.4,z+4.25],.15);
    for(let i=0;i<4;i++)cask(x+s*.67,-.042,z+.77+i*.89,.389,.83);
    crate(x+s*.61,-.046,z-1.27);
    crate(x+s*.61,-.046,z-2.45)
   }
   post(x,z,-.12,5.86,.105,oak);
   // The fore stay was made fast to the outboard rail to clear the slung crate.
   rope(point(-5,-1,1),[x,5.71,z],.05);rope([x,5.71,z],[x,.53,z+L],.08);
   beam([x-1.82,4.84,z],[x+1.8,5.24,z],.106,.1,pale);
   for(let i=0;i<12;i++){
    const at=t=>[x-1.8+t*.3,4.679+t*.033-.153*sin(PI*t/12),z+.021];
    rod(at(i),at(i+1),.15,.15,0xbba480,8);
    if(i%3===0){
     rod(at(i),at(i+.18),.165,.165,tar,7);
     rod(at(i+.08),[x-1.78+i*.3,4.88+i*.033,z],.029,.029,tar,5)
    }
   }
   f.tri([x,5.77,z],[x,5.36,z],[x+1.17,5.45,z+.26],color(red))
  }else{
   for(let s of [-1,1]){
    beam([x-.46*s,.26,z-1.8],[x+s*.52,.28,z+1.72],.058,.063,oak);
    beam([x+s*.52,.28,z+1.72],[x+s*.67,.29,z+2.4],.19,.043,pale)
   }
  }
  const boat=keep(cover?'The market lighter':'Fisher’s punt');
  ticks.push(t=>{boat.position.y=.034*sin(t*1.46+x);boat.position.x=.028*sin(t*.92+z)})
 }
 hull(-6.48,76.28,6.09,1.55,true);
 hull(5.97,78.7,4.15,.99,false);
 for(let [x,z,s,d] of [[-6.48,70.19,-3.72,69.884],[-6.48,82.37,-3.72,84.7],[5.97,74.55,3.72,73.588],[5.97,82.85,3.72,84.7]]){
  rope([x,.446,z],[s,.72,d],.36,.034);
 }
 keep('Warp lines');

 // Shore trestles lean out against the pull of wet nets. Preserve a gap between slung panels.
 function rack(x,z,w,type){
  const h=H(x,z),left=x-w/2,right=x+w/2;
  const upright=u=>[u,h+2.5+sin(u)*.09,z-.04];
  for(let u of [left,x,right]){
   const head=upright(u);
   for(let s of [-1,1]){
    beam([u,H(u,z+s*.76)-.24,z+s*.76],head,.124,.138,oak);
    beam([u,h+.79,z+s*.54],[u,h+.79,z],.1,.106,tar)
   }
   for(let i=0;i<3;i++)post(u,z-.04,head[1]-.2+i*.045,head[1]-.16+i*.045,.16,hemp)
  }
  function net(a,b){
   const A=upright(a+.12),B=upright(b-.12),span=(u,v)=>[
    a+.16+u*(b-a-.32),
    A[1]*(1-u)+B[1]*u-.14-1.74*v-.36*sin(PI*u)+.053*sin(u*14+v*2),
    z-.18-.31*v+.077*sin(u*25+v*5)
   ];
   const thread=color(0x56452f);
   for(let j=0;j<10;j++)for(let i=0;i<19;i++){
    const a=span(i/19,j/10),b=span((i+1)/19,(j+1)/10),c=span(i/19,(j+1)/10),d=span((i+1)/19,j/10);
    for(let [p,q] of [[a,b],[c,d]]){
     const u=[.013,0,.009];
     f.quad(add(p,u,-1),add(q,u,-1),add(q,u),add(p,u),thread)
    }
   }
   for(let i=0;i<18;i++){
    const a=span(i/18,0),b=span((i+1)/18,0);
    rod(a,b,.022,.022,hemp,4);
    if(i%2===0)rod(a,mix(a,b,.57),.057,.057,i%4===0?red:hemp,6);
    rod(span(i/18,1),span((i+1)/18,1),.021,.022,wet,4)
   }
  }
  function catchLine(a,b,t){
   const A=upright(a),B=upright(b);A[1]-=t;B[1]-=t;
   A[2]-=.27*t;B[2]-=.27*t;
   rope(A,B,.22,.021,hemp);
   for(let i=0;i<15;i++){
    if(rand()<.14)continue;
    const q=(i+.51)/15,p=mix(A,B,q),v=rand(-.07,.07),l=rand(.48,.76);
    p[1]-=.22*4*q*(1-q);
    const point=(x,y,d=0)=>[p[0]+x+v*y,p[1]-l*y,p[2]+d-.047*y];
    const flesh=color(rand()<.5?0xc8bd9e:0xd8b07c),back=color(0x5e6d65);
    rod(p,point(0,.29),.01,.009,tar,3);
    f.tri(point(-.091,.073),point(.076,.071),point(0,.31),back);
    for(let s of [-1,1]){
     const k=s>0?back:flesh;
     for(let d of [-1,1]){
      f.tri(point(0,.24),point(.098*s,.65),point(0,.66,d*.051),k);
      f.quad(point(.098*s,.65),point(.056*s,.89),point(0,1),point(0,.66,d*.051),k)
     }
    }
   }
  }
  for(let [a,b] of [[left,x],[x,right]]){
   beam(upright(a),upright(b),.132,.125,tar);
   if((type===0&&b===x)||type===1)net(a,b);
   else{catchLine(a,b,.18);catchLine(a,b,1.17)}
  }
  for(let u of [left+.68,right-.64]){
   const floor=H(u,z);
   cask(u,floor-.126,z,.34,.584)
  }
  // Interrupted work. A split lid serves as a shallow salting tray.
  box(x+1.54,H(x+1.54,z)+.06,z,1.28,.13,.82,oak);
  for(let s of [-1,1])box(x+1.54,H(x+1.54,z)+.176,z+.38*s,1.28,.14,.06,pale)
 }
 rack(-16,63,9.1,0);rack(-28,65,8.5,2);rack(11,63,8.58,1);
 keep('Drying trestles and cork lines');

 // The stake colours survive even where the feed traces disappear into the sedges.
 for(let i=0;i<9;i++){
  const x=42+i*1.78+rand(-.55,.55),z=64.1+.91*sin(i*.58)+rand(-.3,.3),y=H(x,z);
  const p=[x+rand(-.38,.38),y+rand(1.12,1.62),z+rand(-.2,.3)];
  rod([x,y-.23,z],p,.079,.057,oak,6);
  for(let k=0;k<3;k++)post(p[0],p[2],p[1]-.25+k*.041,p[1]-.21+k*.041,.082,i%4===2?0x8a4a32:0x9c8a62,7);
  for(let n=0;n<(i%3===1?1:2);n++){
   const k=color(n===0?(i%4===2?0x8e4630:0xb39a62):0xcdbb94,rand(.85,1.05));
   const point=(j,d)=>[p[0]+j*(n===0?.136:.096),p[1]-.104+.072*d-j*j*(n?.024:.012),p[2]+.075*sin(j*1.9)+n*.065];
   for(let j=0;j<4;j++)f.quad(point(j,-1),point(j+1,-1),point(j+1,1),point(j,1),k);
   f.tri(point(4,-1),point(4,1),point(5,1),k)
  }
 }
 for(let i=0;i<630;i++){
  const x=rand(19,61),z=rand(63.4,70.6);
  if((x<36&&z<68.7)||Math.sin(x*1.25+z*.49)<-.69)continue;
  const y=H(x,z)-.1;if(y< -1.1)continue;
  const l=rand(.37,1.48)*(x<37?.54:1);
  const k=color(rand()<.5?0x98914b:0x807c3b,rand(.73,1.19));
  for(let j=0;j<6;j++){
   const a=rand(0,turn),u=sin(a),v=cos(a),w=rand(.017,.041),q=l*rand(.6,1.19),r=rand(.15,.65);
   const p=(d,t)=>[x+r*u*t*t+d*w*v,y+q*t,z+r*v*t*t-d*w*u];
   f.quad(p(-1,0),p(1,0),p(1,.69),p(-1,.69),k.clone().multiplyScalar(.43),k);
   f.tri(p(-1,.69),p(1,.69),p(0,1),k)
  }
  if(i%6===0){
   rod([x,y,z],[x+.09,y+l,z],.015,.012,0x777245,4);
   rod([x+.09,y+l,z],[x+.105,y+l+.17,z],.033,.028,0x7d4829,5)
  }
 }
 for(let i=0;i<68;i++){
  const x=rand(25,33),z=65+sin(x*1.37)+rand(-.67,.67),y=H(x,z)+.087;
  const a=rand(0,turn),b=rand(.105,.231);
  for(let j of [-1,1])f.tri([x,y,z],[x+cos(a)*b*.58+j*.04*sin(a),y+.015,z+sin(a)*b*.58-j*.04*cos(a)],[x+b*cos(a),y+.071,z+b*sin(a)],color(j===1?0xede1cd:0xb7ab96))
 }
 for(const x of [46.7,49.1,52.6,56.2]){
  const z=66.5+sin(x),y=H(x,z)-.028;
  for(let j=0;j<3;j++)for(let n=0;n<12;n++){
   const at=k=>[x+(.4-.036*j)*cos(k*turn/12),y+.052*j+.022*sin(n),z+(.35-.04*j)*sin(k*turn/12)];
   rod(at(n),at(n+1),.044,.04,n%2?0x9e7746:0xab9055,4)
  }
  for(let s of [-1,1])rod([x+s*.1,y+.04,z],[x+s*.1,y+.215,z],.134,.098,0xd6ceaa,7)
 }
 keep('Rag line, nesting margin and feeding traces').castShadow=false;
}
