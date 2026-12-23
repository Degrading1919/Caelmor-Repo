// High street and low-lane workshop frontages. Local +Z is the public face.
// Inputs are metres. Shared canvas finishes, one geometry per finish per building.
import * as T from 'three';
import {Field,canvas} from '../../whisperflow/land.js';

const {sin,cos,PI,abs,hypot}=Math, sides=[-1,1], tau=PI*2;
const color=(k,g=1)=>new T.Color(k).multiplyScalar(g);
const random=n=>()=>((n=Math.imul(1664525,n)+1013904223>>>0)/4294967296);
const timber=0x664230,heart=0x875b39,newOak=0xae8051,tar=0x382827,stone=0x898178,lead=0x343335,voids=0x201d20,ochre=0xe1ab51,ivory=0xf0dfaf,green=0x4b796b,red=0xa64932;
let palette;
function finishes(){
 if(palette)return palette;
 const r=random(812);
 function washed(what){
  return canvas(512,(c,n)=>{
   c.fillStyle='#f5eee6';c.fillRect(0,0,n,n);
   if(what==='shakes'){
    const g=c.createLinearGradient(0,0,0,n);
    g.addColorStop(0,'#21170ed0');g.addColorStop(.51,'#49332729');g.addColorStop(.95,'#fff8ce55');g.addColorStop(1,'#292e3277');
    c.fillStyle=g;c.fillRect(0,0,n,n);
   }
   for(let i=0;i<6100;i++){
    let x=r()*512,y=r()*512;
    c.fillStyle=i%4?'#3c271e':'#fffdef';c.globalAlpha=.07+r()*.16;
    if(what==='lime'){
     c.globalAlpha*=.6;c.beginPath();c.arc(x,y,i<540?5+r()*16:.4+r()*3,0,tau);c.fill()
    }else{
     let w=.7+r()**4*4,h=7+r()**6*135;
     c.beginPath();c.moveTo(x-w,y+h);c.quadraticCurveTo(x+3,y+h*.3,x,y);c.lineTo(x+w,y+h);c.fill();
    }
   }
   if(what==='shakes')for(let i=0;i<10;i++){
    let x=r()*500,y=r()*510;
    for(let j=0;j<105;j++){
     c.fillStyle=j%4?'#687647':'#bbbe79';c.globalAlpha=r()*.36;c.beginPath();c.arc(x+r()*71,y+r()*62,r()*8,0,tau);c.fill()
    }
   }
  })
 }
 const make=(name,map,extra={})=>{
  const m=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,map,...extra});
  m.name='Brookhollow / '+name;return m
 };
 palette={wood:make('rip sawn',washed('oak')),stone:make('washed lime',washed('lime')),roof:make('split shingles',washed('shakes')),plain:make('iron and cloth',null),fire:make('firelight',null,{emissive:0xff7719,emissiveIntensity:1.6}),glow:make('lamplit glass',null,{emissive:0xffa24a,emissiveIntensity:0})};
 // Each horizontal strip is one sign. The bottom strip holds the flood marks.
 const signs=canvas(1024,(c,n)=>{
  c.textAlign='center';c.textBaseline='middle';
  for(let [i,text] of ['THE DROWNED LAMB','NO RIVERGLASS FOR CELLARS','FLOW-MENDER'].entries()){
   c.fillStyle=['#712f28','#33535a','#465645'][i];c.fillRect(0,i*256,n,256);c.strokeStyle='#ccaa71';c.lineWidth=6;c.strokeRect(15,14+256*i,n-30,228);
   c.fillStyle='#ffe6aa';c.font='bold 102px Georgia';c.fillText(text,512,i*256+129,929)
  }
  c.fillStyle='#574139';c.fillRect(0,768,n,256);c.strokeStyle='#eee4cc';c.lineWidth=4;c.fillStyle='#efe4ce';c.font='bold 33px Georgia';
  for(let [i,s] of ['SPRING','WINTER','THAW','TONIGHT'].entries()){
   let y=804+i*61;c.beginPath();c.moveTo(18,y);c.lineTo(735-i*48,y-3+r()*6);c.stroke();c.fillText(s,865-i*48,y)
  }
  for(let i=0;i<47000;i++){c.fillStyle=i%3?'#180f0c':'#d1ad70';c.globalAlpha=.04+r()*.31;c.fillRect(r()*1024,r()*1024,r()*4,r()*5)}
 });
 palette.letter=make('paint and chalk',signs);return palette
}
// Lamplit window glass: its emissive intensity follows the location's climate.
export const lamplight=()=>finishes().glow;
export function house(kind,seed=1,opts={}){
 const materials=finishes(), fields=Object.fromEntries(Object.keys(materials).map(k=>[k,new Field()]));
 const r=random(seed*97241+1931),j=d=>(r()-.5)*2*d, pick=a=>a[Math.floor(r()*a.length)];
 const barn=kind==='shelter',inn=kind==='lamb',glass=kind==='glass',mend=kind==='mender',home=kind==='home'||kind==='narrow',trade=kind==='trade'||kind==='wide';
 const [w,d]=({shelter:[14,10],glass:[9,8],mender:[9,8],lamb:[13,10],trade:[11,8],home:[8,7],narrow:[6,7],wide:[12,7]})[kind];
 // Variation (2026-12 pass): storeys, jetty depth, eaves height, masonry or
 // weatherboarded storeys, dormers and lean-tos come from the seed, so the street
 // reads as houses built by different hands rather than one module repeated.
 const a=w*.5,b=d*.5,flood=!!opts.flood,lift=opts.lift||0;
 const narrow=kind==='narrow',wide=kind==='wide',special=barn||inn||glass||mend;
 const levels=special?(inn||glass?2:1):narrow?(seed%3===1?3:2):wide?(seed%2?2:1):kind==='trade'?(seed%4===1?3:2):(seed%5<2?2:1);
 const two=levels>1;
 const lo=barn?4.48:inn||glass||mend?3.04:2.86+((seed*37)%9)*.05;
 const upper=narrow?2.36:2.51,jet=two?(special?.32:.22+((seed*13)%7)*.07):0;
 const hi=lo+(levels>1?upper:0)+(levels>2?2.24:0);
 const masonry=!special&&seed%4===2, boarded=!special&&two&&seed%5===3;
 const cream=glass?0xe5d7b5:inn?0xe3c28e:pick([0xe1c5a0,0xc6b38b,0xe8d7b2,0xdab588,0xd9bf7a,0xcfae98,0xbcbca6,0xe9e2cf,0xc9a77a]);
 const stain=glass?0x387479:inn?0x8c3829:mend?0x617748:trade?pick([0xa35d39,0x5a6f78,0x7b5a2f]):pick([0x6b7760,0x896254,0x5d6767,0x7a4f3c,0x4f5b46,0x8a7a4a]);
 const tile=inn?0xa15c42:glass?0x637980:barn?0x85765e:pick([0x817362,0x737570,0x745e55,0x94805e,0x6d6458,0x8a6a52,0x5f6461]);
 const base0=masonry?pick([0x8d857a,0x7f7a70,0x9a8f7c]):cream;
 // Each wall's local X runs along it, Z runs out into the street.
 let transform=(x,y,z)=>[x,y,z];
 const at=(x,y,z)=>transform(x,y,z);
 function face(x,z,turn,draw){
  const prev=transform;
  transform=(u,v,w)=>prev(x+u*cos(turn)+w*sin(turn),v,z+w*cos(turn)-u*sin(turn));
  draw();transform=prev
 }
 function bar(k,x,y,z,w,h,d,angle=0,m='wood'){
  let C=color(k,1+j(.107)),f=fields[m];
  const p=(u,v,l)=>at(x+(u*w*cos(angle)-v*h*sin(angle))*.5,y+(v*h*cos(angle)+u*w*sin(angle))*.5,z+l*d*.5);
  const l=p(-1,-1,-1),n=p(-1,-1,1),q=p(1,-1,1),b=p(1,-1,-1),L=p(-1,1,-1),N=p(-1,1,1),Q=p(1,1,1),B=p(1,1,-1);
  f.quad(n,q,Q,N,C);f.quad(b,l,L,B,C);f.quad(l,n,N,L,C);f.quad(q,b,B,Q,C);
  f.quad(L,N,Q,B,C);f.quad(l,b,q,n,C)
 }
 const spar=(k,x,y,z,u,v,t=.15,e=t)=>bar(k,(x+u)/2,(y+v)/2,z,t,hypot(u-x,v-y),e,Math.atan2(x-u,v-y));
 function turn(k,x,y,z,profile,n=10,m='plain'){
  const f=fields[m],p=(i,[h,u])=>at(x+u*cos(tau*i/n),y+h,z+u*sin(tau*i/n));
  for(let g=1;g<profile.length;g++)for(let i=0;i<n;i++){
   let top=profile[g],under=profile[g-1];
   const c=color(k,1+j(.098));
   if(top[1]===0)f.tri(p(i,under),p(i,top),p(i+1,under),c);
   else f.quad(p(i,under),p(i,top),p(i+1,top),p(i+1,under),c)
  }
 }
 function sign(i,x,y,z,w,h){
  bar(heart,x,y,z,w+.13,h+.15,.14);
  let u=1-i*.25-.005,l=u-.24,C=color(0xffffff);
  const A=at(x-w/2,y-h/2,z+.074),B=at(x+w/2,y-h/2,z+.074),E=at(x+w/2,y+h/2,z+.074),D=at(x-w/2,y+h/2,z+.074);
  fields.letter.tri(A,B,E,C,C,C,[0,l,1,l,1,u]);fields.letter.tri(A,E,D,C,C,C,[0,l,1,u,0,u])
 }
 function window(x,y,z,w=1.24,h=1.24,leaded=false,shutter=false){
  bar(tar,x,y,z,w+.15,h+.2,.1);
  let cols=leaded?6:3,rows=leaded?4:3;
  const lit=((seed*7919+Math.round(x*13)+Math.round(y*7)+Math.round(z*3))>>>0)%5<3;
  for(let u=0;u<cols;u++)for(let v=0;v<rows;v++){
   let k=leaded?pick([0x639a98,0x9bbeba,0x387080,0xe8b755,0x57989c,0x669399]):pick([0x443d37,0x73644d,0x564e45,0x4b5352,0x655439]);
   let l=x-w*.5+w*u/cols+.021,b=y-h*.5+h*v/rows+.021,c=color(k);
   (lit?fields.glow:fields.plain).quad(at(l,b,z+.061),at(l+w/cols-.042,b,z+.061),at(l+w/cols-.042,b+h/rows-.042,z+.061),at(l,b+h/rows-.042,z+.061),lit?color(0xffc98a,.9):c,lit?color(0xd98a4a,.8):color(k,.69))
  }
  for(let s of sides){
   bar(heart,x+s*w*.5,y,z+.082,.086,h+.21,.12);
   bar(timber,x,y+s*h*.5,z+.117,w+.34,.117,s===-1?.27:.13);
   if(shutter){
    const u=x+s*(w*.75+.075);
    for(let l=-1;l<=1;l++)bar(stain,u+l*w/6,y+j(.02),z+.077,w/6-.012,h,.06);
    for(let t of sides)bar(tar,u,y+t*h*.3,z+.126,w*.42,.063,.06)
   }
  }
  bar(heart,x,y,z+.092,.067,h,.084);
  if(leaded)bar(timber,x,y,z+.096,w,.07,.08)
 }
 function door(x){
  bar(voids,x,1.33,.03,1.73,2.38,.14);
  for(let i=-3;i<=3;i++)bar(stain,x+i*.188,1.31,.134,.18,2.21,.09);
  for(let s of sides){
   bar(timber,x+s*.784,1.3,.17,.172,2.49,.27);
   bar(lead,x-.29,1.3+s*.69,.199,.71,.082,.054)
  }
  spar(newOak,x-.91,2.52,.15,x+.91,2.53,.19,.22);
  bar(ochre,x+.45,1.14,.221,.128,.15,.08);
  for(let i=0;i<2;i++)bar(stone,x,.05+.091*i,.39-.24*i,2.1-i*.21,.167,.81,0,'stone');
  // Raised threshold: the floor stands lift metres above the lane; steps come down to it.
  for(let i=1,n=Math.ceil(lift/.19);i<=n;i++)bar(i%2?stone:0x7d756a,x+j(.04),.05-i*.19,.39+i*.31,1.9-i*.06,.2,.34+i*.01,0,'stone');
  if(lift>.3)for(let s of sides)bar(0x6f685e,x+s*1.02,(.15-lift)/2,.39+lift*.8,.22,lift+.15,lift*1.6+.3,0,'stone');
  // Painted search ring on the low-lane doors.
  if(home&&seed%2)for(let i=0;i<13;i++){
   let t=tau*i/13;
   bar(ivory,x+.31*cos(t),1.62+.29*sin(t),.211,.028,.17,.027,t,'plain')
  }
 }
 function wall(length,base,height,front=false){
  let half=length/2,count=Math.round(length/2.36),step=length/count;
  let open=front&&barn;
  const stoneStorey=masonry&&!base,boards=boarded&&base>lo+.1;
  const core=(u,v)=>{
   bar(stoneStorey?base0:cream,(u+v)*.5,base+height*.5,-.15,v-u,height,.3,0,'stone');
   if(stoneStorey)for(let row=0;row<Math.floor(height/.31);row++){
    let x=u+(row%2)*.23;
    while(x<v-.05){let w=Math.min(v-x,.42+r()*.5);bar(pick([stone,0x7f786c,0x948a78,0x6f695f]),x+w*.5,.62+row*.31,.012,w-.03,.27,.05,0,'stone');x+=w}
   }
   if(boards)for(let y=base+.18;y<base+height-.1;y+=.2)bar(pick([heart,0x7a5a3e,0x6c4d35,timber]),(u+v)*.5,y,.03+((y*7)%1)*.015,v-u,.21,.05,.02);
   if(!base){
    bar(0x605750,(u+v)*.5,.1,-.14,v-u,.81,.4,0,'stone');
    // Flood-town plinth: dressed courses carried higher, a tarred sill board above them.
    if(flood)for(let row=3;row<5;row++){let x=u;while(x<v-.01){let w=Math.min(v-x,.45+r()*.6);bar(pick([0x7f786c,0x948a78,0x6f695f,stone]),x+w*.5,row*.237-.07,-.07+j(.02),w-.016,.211+j(.02),.36,j(.02),'stone');x+=w}}
    if(flood)bar(tar,(u+v)*.5,1.12,.01,v-u,.16,.1);
    for(let row=0;row<3;row++){
     let x=u;
     while(x<v-.01){
      let w=Math.min(v-x,.4+r()*.63);
      bar(pick([stone,0x716855,0x9c8d73,0x7b7771]),x+w*.5,row*.237-.07,-.062+j(.023),w-.016,.211+j(.027),.37,j(.03),'stone');x+=w
     }
    }
   }
   if(barn||trade&&!base){
    let n=Math.ceil((v-u)/.25),dx=(v-u)/n;
    for(let l=0;l<n;l++)bar(pick([heart,0x916044,0x977457]),u+(l+.5)*dx,base+height*.5+.23,.016,dx-.01,height-.46,.083)
   }
   spar(timber,u,base+(base?.12:.57),.09,v,base+(base?.12:.57),.163,.174);
  };
  if(open){core(-half,-2.35);core(2.35,half);bar(heart,0,4.07,-.12,4.7,.82,.28)}
  else core(-half,half);
  spar(timber,-half-.08,base+height-.11,.104,half+.08,base+height-.11,.23,.23);
  for(let i=0;i<=count;i++){
   let x=i*step-half;
   if(open&&abs(x)<2)continue;
   if((stoneStorey||boards)&&i>0&&i<count)continue;
   bar(timber,x,base+height/2,.102,.19,height,.212);
   if(i===0||i===count||(!front&&i%2===0)){
    let s=i===count?-1:1;
    spar(heart,x,base+height-1.4,.093,x+1.11*s,base+height-.17,.15,.149)
   }
  }
  if(!front){
   for(let i=1;i<count-1;i+=2)window((i+.5)*step-half,base+height*.566,.128,1.11,1.06,false,true)
  }
  if(front&&base>0){
   for(let i=0;i<count;i++){
    let x=(i+.5)*step-half;
    if(i===0||i===count-1)spar(heart,x+(i===0?1:-1)*step*.42,base+.18,.094,x+(i===0?-1:1)*step*.42,base+height-1.4,.12);
    else window(x,base+1.28,.133,1.1,1.4,glass,i%2===1)
   }
  }
 }
 function roof(run,span,eaves,rise,tone,over=.58){
  const u=run*.5+over,v=span*.5+over;
  const ridge=x=>eaves+rise-(.038+.009*run)*(1-(x/u)**2);
  const rows=Math.ceil(hypot(v,rise)/.415);
  function pt(x,q,s,dy=0){
   return at(x,(1-q)*ridge(x)+q*(eaves+.04*sin(2*x))+dy,s*v*q)
  }
  for(const s of sides){
   let atEnd=s*run*.5;
   fields.stone.tri(at(atEnd,eaves-.15,-v),at(atEnd,ridge(atEnd)-.072,0),at(atEnd,eaves-.15,v),color(barn?heart:cream,.94));
   face(atEnd,0,s*PI/2,()=>{
    spar(timber,-v,eaves-.13,.072,v,eaves-.13,.226);
    for(let i=-2;i<=2;i++)bar(heart,v*i*.28,eaves-.1+rise*(1-abs(i)*.28)/2,.096,.15,rise*(1-abs(i)*.28),.176);
    for(let t of sides){
     spar(timber,0,ridge(atEnd)-.115,.11,t*v,eaves-.13,.195);
     spar(heart,t*v*.2,eaves,.097,t*v*.55,eaves+rise*.377,.112)
    }
    if(rise>1.86)window(0,eaves+rise*.34,.19,1.01,1.06,glass,false);
    for(let i=-2;i<=2;i++){
     let x=v*i*.28;
     bar(heart,x,eaves+rise*(1-abs(i)*.28)-.17,over*.5,.159,.2,over+.1)
    }
   });
   let f=fields.roof;
   for(let row=0;row<rows;row++){
    let q0=row/rows,q1=(row+1)/rows;
    let n=Math.ceil(u*2/.34),step=u*2/n;
    for(let i=0;i<=n;i++){
     let x=-u+step*(i-(row%2)*.5),l=Math.max(x,-u),h=Math.min(x+step,u);
     if(h-l<.04)continue;
     let q=q1+j(.016)/rows+.005,d=j(.014);
     let A=pt(l,q0,s),B=pt(h,q0,s),C=pt(h,q,s,.078+d),D=pt(l,q,s,.078+d+j(.012));
     let k=r()<.063?0x77805a:tone;
     let mat=color(k,1+j(.26));
     f.quad(D,C,B,A,mat,mat.clone().multiplyScalar(.79));
     fields.plain.quad(D,pt(l,q,s,-.018),pt(h,q,s,-.018),C,color(k,.44));
    }
   }
   spar(timber,-u,eaves-.057,s*v,u,eaves-.037,.205,.174);
   for(let t of sides)face(t*u,0,t*PI/2,()=>spar(heart,0,ridge(u)+.036,0,-s*t*v,eaves+.012,.169,.17));
  }
  for(let i=0;i<8;i++){
   let l=-u+2*u*i/8,h=-u+2*u*(i+1)/8;
   spar(timber,l,ridge(l)+.088,0,h,ridge(h)+.088,.19,.34)
  }
 }

 function lantern(x,y,z){
  bar(lead,x,y+.22,z-.146,.087,.063,.46);
  turn(lead,x,y-.22,z,[[0,.14],[.064,.14],[.12,.111]],6);
  turn(0xffb532,x,y-.15,z,[[0,.108],[.27,.115]],6,'fire');
  turn(lead,x,y+.11,z,[[0,.172],[.12,.069],[.15,0]],6);
  for(let l of sides)bar(lead,x+.093*l,y,z+.07,.019,.31,.019)
 }
 function bowl(x,y,z,k){
  turn(k,x,y,z,[[0,.121],[.108,.191],[.14,.181],[.116,.148],[.049,.091],[.04,0]],12)
 }
 function pantry(){
  // Open bay, doors folded flat, ladder to a visible boarded loft.
  bar(tar,0,.094,-2.43,4.82,.17,5.16);
  // The bay reads as the warehouse floor beyond: a plank back wall the hearth
  // and the interior lamp light, families' sacking, wet clothes under the loft.
  bar(voids,0,1.98,-4.32,5.15,4,.08);
  for(let i=0;i<20;i++)bar(pick([0x8a6446,0x7a583c,0x94704c]),-2.4+i*.253,1.9,-4.22,.24,3.7,.06);
  for(let s of sides){
   for(let i=0;i<(s<0?2:3);i++){
    const z=-3.6+i*1.12;
    bar(pick([0xa48c62,0x8f7a55,0xb39a6c]),s*1.62,.24,z,1.25,.16,.98,j(.05),'stone');
    bar(pick([0x8f4d3a,0x5d6d73,0xb7a585,0x7b6b49]),s*1.82,.38,z+.1,.5,.16,.62,j(.1),'plain')
   }
  }
  spar(0xb39966,-2.3,3.12,-.9,2.3,3.05,.025);
  for(let i=0;i<9;i++){const x=-2+i*.5+j(.08),h=.5+r()*.45,k=pick([0xb7a585,0x8f4d3a,0x5d6d73,0xd8cdb2,0x7b6b49,0x6c5a7a]);fields.plain.quad(at(x-.2,3.09-.04*sin(x),-.9),at(x+.2,3.09-.04*sin(x),-.9),at(x+.19,3.09-h,-.86),at(x-.19,3.09-h*1.04,-.86),color(k),color(k,.7))}
  bar(timber,0,3.75,-2.3,7,.22,4.42);
  for(let s of sides){
   bar(tar,s*2.47,1.96,-2, .14,3.64,4.23);
   bar(timber,s*2.36,1.92,.154,.26,3.85,.32);
   for(let i=0;i<7;i++)bar(heart,s*(2.68+i*.25),1.86,.228,.238,3.42,.141);
   for(let y of [.42,1.93,3.3])bar(lead,s*3.34,y,.312,1.68,.111,.082);
   spar(newOak,s*2.63,.52,.328,s*4.08,3.16,.132);
   spar(heart,s*2.34,2.89,.19,s*1.68,3.74,.186,.22);
   lantern(s*2.42,2.63,.59)
  }
  bar(heart,0,3.76,.199,5.36,.28,.246);
  for(let x of [-1.68,-.96])spar(newOak,x,0,-1.73,x,4.16,.154);
  for(let i=0;i<11;i++)bar(heart,-1.32,.48+i*.306,-1.69,.858,.084,.13);
  for(let i=0;i<17;i++)bar(newOak,(i-8)*.189,.093,.632,.182,.22,1.33);
  // The flood marks are chalked straight onto the bay door (location.js), not on a board.
  // The bay's grain sacks are kit hero sacks now (location.js, WS3); the draws are kept so the shelter's seeded detail is unchanged.
  for(let i=0;i<7;i++){j(.7);j(.41)}
  // Shelter field kitchen, soot above a pot hung clear of red coals.
  for(let i=0;i<13;i++){
   let t=i*tau/13;
   bar(0x6a5b52,2.4+.53*cos(t),.115,.786+.455*sin(t),.24,.18+j(.05),.238,j(.3),'stone');
   turn(0xf17d26,2.4+j(.29),.12,.786+j(.196),[[0,.15],[.035+j(.01),.11],[.06,0]],6,'fire')   // embers; the flame itself is the kit's animated fire
  }
  for(let x of [1.71,3.11])bar(tar,x,.71,.79,.091,1.54,.108,j(.09));
  bar(lead,2.4,1.411,.79,1.72,.092,.106);
  bar(lead,2.4,1.18,.79,.038,.48,.034);
  for(let s of sides)spar(lead,2.4,1.09,.79,2.4+s*.35,.75,.042);
  turn(lead,2.4,.286,.79,[[0,.215],[.186,.4],[.38,.378],[.466,.322],[.521,.37],[.521,.29],[.42,.28]],14);
  turn(0xbc6633,2.4,.772,.79,[[0,.293],[.001,0]],14);
  // The soaked woodpile beside the kitchen is the kit logPile (location.js, WS3).
  bar(newOak,5.8,.92,.68,1.93,.117,.88);
  for(let x of [5.11,6.49])for(let z of [.4,.94])bar(timber,x,.457,z,.09,.93,.09);
  for(let i=0;i<4;i++)bowl(5.15+i*.43,.98,.68,0xb97644);
  // Gable over the old loading tackle. The projecting beam carries the rope.
  face(0,-.45,PI*.5,()=>roof(2.65,3.35,3.84,1.67,tile,.24));
  bar(heart,0,4.48,.87,.22,.249,2.71);
  turn(tar,0,3.32,2.08,[[0,.06],[.26,.06],[.29,0]],6);
  bar(0xb39966,0,3.95,2.08,.044,1.1,.044);
 }
 // Boarded lean-to against a gable (lean ±1) or the back wall (lean 2).
 function leanTo(where){
  const back=where===2,len=(back?w:d)*(back?.62:.72),D=2,h0=1.95,h1=Math.min(lo-.15,2.75);
  const go=back?()=>face(j(.8),-b,PI,body):()=>face(where*a,j(.4),where*PI/2,body);
  function body(){
   const n=Math.round(len/.23),st=len/n;
   for(let i=0;i<n;i++)bar(pick([heart,0x7d5a3c,timber,0x8a6a48]),-len/2+(i+.5)*st,h0/2,D,st-.012,h0+j(.05),.05);
   for(const t of sides)for(let z=.12;z<D;z+=.23){const h=h1+(h0-h1)*z/D;bar(pick([heart,0x7d5a3c,timber]),t*len/2,h/2,z,.05,h,.22)}
   for(const t of sides)bar(timber,t*len/2,h0/2,D,.14,h0,.14);
   spar(timber,-len/2-.1,h0,D,len/2+.1,h0,.14,.16);
   const rows=6;
   for(let q=0;q<rows;q++){
    const z0=-.05+(D+.3)*q/rows,z1=-.05+(D+.3)*(q+1)/rows+.06,y=z=>h1+.08+(h0+.02-h1-.08)*z/D;
    const k=color(tile,.85+j(.15));
    fields.roof.quad(at(-len/2-.22,y(z0),z0),at(len/2+.22,y(z0),z0),at(len/2+.22,y(z1)+.05,z1),at(-len/2-.22,y(z1)+.05,z1),k,k.clone().multiplyScalar(.8));
   }
   if(!back){bar(voids,len*.18,.95,D+.03,.9,1.8,.04);for(let i=0;i<4;i++)bar(stain,len*.18-.33+i*.22,.95,D+.06,.2,1.75,.04)}
   else for(let i=0;i<3;i++)for(let k=0;k<5-i;k++)bar(pick([heart,0x8a6a48,newOak]),-len/2+.5+k*.24,.12+i*.21,D+.32,.2,.2,1.1+j(.2));
  }
  go()
 }
 function awning(x,w,k,base=2.75){
  let n=Math.round(w/.54),step=w/n;
  for(let s of sides){
   bar(heart,x+s*(w/2-.074),base/2-.13,1.27,.12,base-.15,.12);
   spar(heart,x+s*(w/2-.074),base-1.12,1.27,x+s*(w/2-.63),base-.49,.113)
  }
  bar(heart,x,base-.414,1.27,w+.18,.12,.14);
  for(let i=0;i<n;i++){
   let l=x-w/2+i*step,k1=color(i%2?k:0xd9be8a),h=base-.383+.055*sin(l);
   const a=at(l,h,1.417),b=at(l+step,h,1.417);
   fields.stone.quad(a,b,at(l+step,base,.054),at(l,base,.054),k1);
   fields.stone.quad(at(l,h-.14,1.411),at(l+step,h-.14,1.411),b,a,k1);
   fields.stone.tri(at(l,h-.14,1.411),at(l+step,h-.14,1.411),at(l+step/2,h-.22,1.411),k1)
  }
 }
 function shop(){
  let dx=home?-.73:-a+1.46;
  door(dx);lantern(dx+1.09,2.01,.482);
  if(home){
   window(1.94,1.69,.146,1.46,1.27,false,true);
   bar(heart,1.98,.956,.38,1.92,.242,.37);
   for(let i=0;i<28;i++){
    let x=1.94+j(.81),y=1.109+r()*.29;
    spar(0x68702b,x,1.04,.42,x+j(.093),y,.052);
    if(i%2)bar(pick([0xe2b44a,0xb63c2c,ivory]),x,y,.445,.084,.086,.091,j(.46),'plain')
   }
   return
  }
  if(inn){
   for(let x of [-2.18,.44,3.2,5.28])window(x,1.69,.14,1.27,1.51,false);
   for(let i=0;i<5;i++){
    let x=(i-2)*2.95;
    bar(stone,x,.235,1.51,.414,.55,.424,0,'stone');
    bar(timber,x,1.524,1.51,.247,2.235,.263);
    for(let s of sides)if(abs(i+s-2)<3)spar(heart,x,1.875,1.51,x+s*.785,2.60,.182)
   }
   bar(timber,0,2.64,1.51,12.31,.223,.248);
   for(let i=0;i<32;i++){
    let x=(i-16)*.389;
    fields.roof.quad(at(x,2.66,1.87),at(x+.379,2.66,1.87),at(x+.379,3.126,.21),at(x,3.126,.21),color(0x705444,1+j(.137)))
   }
   sign(0,0,2.58,1.73,4.96,.687);
   // Suspended lamb cutout and a water bar on a brazen hoop.
   bar(timber,-3.77,3.61,1.39,.138,.137,2.64);
   for(let x of [-4.28,-3.27])bar(lead,x,3.31,2.5,.039,.57,.045);
   bar(stain,-3.77,2.55,2.5,1.463,1.17,.12);
   for(let s of sides){
    bar(ochre,-3.77,2.54+.55*s,2.587,1.44,.06,.028);
    for(let i=0;i<2;i++)bar(ivory,-3.77+s*.224+i*.087,2.353,2.608,.067,.26,.021,.12)
   }
   for(let i=0;i<5;i++)bar(ivory,-4.08+.144*i,2.592,2.631,.278,.392+j(.04),.04,j(.4));
   bar(voids,-3.381,2.659,2.672,.206,.283,.058,.151);
   bar(ochre,-3.337,2.724,2.713,.041,.044,.024);
   for(let i=0;i<9;i++)bar(0x7dacb4,-4.35+i*.147,2.151+.019*sin(i*3),2.618,.158,.066,.033,j(.34));
   return
  }
  let x=.961;
  window(x,1.72,.176,glass?3.33:3.82,1.47,glass);
  if(!glass)awning(x,4.36,stain,2.87);
  for(let s of sides)for(let t of [.41,.981])bar(timber,x+s*1.72,.492,t,.109,.99,.117);
  bar(heart,x,1,.675,3.88,.159,.9);
  bar(stain,x,.79,1.09,3.76,.361,.094);
  if(glass){
   sign(1,x,2.749,.36,4.22,.452);
   for(let i=0;i<8;i++)bowl(x-1.472+i*.416,1.081,.788,pick([0x69afae,0x346287,0xbcd9ca,0x578f97]));
   turn(0x925535,3.721,0,.53,[[0,.62],[.89,.604],[1.324,.382],[1.54,.256],[1.589,.149],[1.421,.153]],14,'stone');
   bar(voids,3.721,.553,1.093,.511,.522,.05);
   bar(ochre,3.721,.425,1.13,.381,.147,.039,0,'fire')
  }else if(mend){
   sign(2,-2.91,2.827,.337,2.55,.482);
   for(let x of [-.29,.67,1.6,2.44]){
    bar(heart,x,1.112,.77,.68,.099,.531);
    for(let s of sides)bar(ochre,x+.218*s,1.179,.77,.057,.078,.524)
   }
   for(let x of [3.84,-4.03]){
    bar(heart,x,1.18,.429,.235,2.438,.229,.058);
    for(let i=0;i<12;i++)bar(ivory,x-.062*i*.12,1.017+i*.11,.551,.158-i%2*.089,.032,.019)
   }
  }else{
   for(let i=0;i<6;i++){
    let x=-.644+i*.58;
    turn(pick([0xc79643,0x939951,0x7e503a]),x,1.06,.658,[[0,.21],[.223,.283],[.37,.26],[.406,.16],[.48,0]],9,'stone')
   }
  }
 }
 for(let s of sides){
  face(0,s*b,s===1?0:PI,()=>{
   wall(w,0,lo,s===1);
   if(s===1){if(barn)pantry();else shop()}
  });
  face(a*s,0,s*PI/2,()=>wall(d,0,lo));
  for(let k=1;k<levels;k++){
   const e=jet*k,p=jet*(k-1),base=lo+(k>1?upper:0),height=k===1?upper:2.24;
   face(0,s*(b+e),s===1?0:PI,()=>wall(w+2*e,base,height,s===1));
   face((a+e)*s,0,s*PI/2,()=>wall(d+2*e,base,height));
   for(let i=0;i<=w+2*p;i++)bar(heart,i-a-p,base-.028,s*(b+p),.193,.222,.974);
   for(let i=0;i<=d+2*p;i++)bar(heart,s*(a+p),base-.028,i-b-p,.974,.222,.193)
  }
 }
 const J=jet*(levels-1);
 let rise=barn?3.18:inn?3.61:glass?3.97:mend?2.18:narrow?3.5+j(.7):wide?(seed%3?1.75+j(.25):3.2+j(.3)):trade?2.6+j(.9):(seed%4===1?3.6+j(.4):2.1+j(.5));
 const cross=glass||narrow||home&&seed%3!==1||wide&&seed%3===0;
 if(cross)face(0,0,PI*.5,()=>roof(d+J*2,w+J*2,hi,rise,tile));
 else roof(w+J*2,d+J*2,hi,rise,tile);
 const dormer=!cross&&!special&&(trade||seed%3===0);
 if(inn||mend||dormer){
  let x=mend?-.82:inn?-a+2.79:(seed%2?-1:1)*(a*.38),depth=inn?3.38:2.6;
  face(x,b+J-depth/2+.266,PI*.5,()=>roof(depth,inn?4.56:wide||trade?3.49:2.7,hi-.063,inn?2.71:levels>1?2.31:1.9,tile,.319));
 }
 if(opts.lean)leanTo(opts.lean);
 if(!barn){
  let x=glass?3.46:inn?3.85:narrow?0:trade?(seed%2?-a+1.03:a-1.03):seed%3===1?-1.84:1.84,z=glass?.63:narrow?-b+.6:seed%2&&!special?1.2:-1.57;
  let top=hi+rise+(glass?-.766:.508)+j(.21)+(narrow?-.6:0);
  bar(0x806c5c,x,(top+hi)/2-.25,z,.642,top-hi+.5,.816,0,'stone');
  for(let i=0;i<6;i++)bar(i%2?stone:0x9b6b53,x,top-.157*i,z,.713+j(.02),.142,.83,0,'stone');
  bar(0x665b52,x,top+.11,z,.897,.182,.95,0,'stone');
  for(let s of sides)turn(0x885947,x,top+.2,z+.18*s,[[0,.139],[.32,.133],[.38,.183],[.456,.158],[.46,.097]],8,'stone')
 }
 const group=new T.Group();group.name='Brookhollow / '+kind+' '+seed;
 for(let [k,f] of Object.entries(fields))if(f.p.length){
  let o=f.mesh(materials[k]);o.name=group.name+' / '+k;
  o.geometry.computeBoundingSphere();group.add(o)
 }
 return group
}
