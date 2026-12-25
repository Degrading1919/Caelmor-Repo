// Shared creature kit: boars, river geese, leeches and skitters. Faceted
// primitives coloured per species; one small group per creature.
// Polish 5 (blind playtest 4, r1b_42/106: "geese look like bowling pins, the boar is a brown
// box"): the boar has a heavy shoulder, a bristled crest, a snout with tusks, ears and four
// jointed legs; the goose a full body, folded wings, a long neck, a head with a beak, and legs.
// Pre-EoC RuneScape creatures are a few dozen flat-shaded faces each but always read by
// silhouette (snout, tusks, neck, wings); these stay that low and are Caelmor's own shapes.
// Legs, head, neck, wings and tail hang from pivots (userData.rig), which core/anim.js swings
// for the walk, the idle and the windup. Every creature faces +z.
import * as T from 'three';

const ico = new T.IcosahedronGeometry(1, 1), ico0 = new T.IcosahedronGeometry(1, 0);
const cone = new T.ConeGeometry(1, 1, 5), cone4 = new T.ConeGeometry(1, 1, 4), cyl = new T.CylinderGeometry(1, 1, 1, 6);
export function creature(id){
 const g=new T.Group(),boar=id.includes('boar'),goose=id.includes('goose'),leech=id.includes('leech')||id==='wreck3';
 const mats=new Map(),mat=c=>{let m=mats.get(c);if(!m){m=new T.MeshStandardMaterial({color:c,flatShading:true,roughness:.9});mats.set(c,m)}return m};
 // A part: geometry, colour, parent, position, scale, rotation (x, y, z).
 function part(geo,c,p,x,y,z,a,b,d,rx=0,ry=0,rz=0){
  const m=new T.Mesh(geo,mat(c));m.position.set(x,y,z);m.scale.set(a,b,d);m.rotation.set(rx,ry,rz);m.castShadow=true;p.add(m);return m
 }
 const pivot=(p,x,y,z)=>{const o=new T.Group();o.position.set(x,y,z);p.add(o);return o};
 function form(c,x,y,z,a,b,d,r=0){return part(ico,c,g,x,y,z,a,b,d,r)}
 if(boar){
  const hide=0x5a3b2b,dark=0x3a2a22,crest=0x261c17,hoof=0x231a15,snout=0x8e6656,tusk=0xeadbb8;
  form(hide,0,.64,-.08,.41,.42,.74);                       // barrel
  form(0x4c3226,0,.76,.3,.42,.44,.44);                     // heavy shoulder
  form(0x523627,0,.6,-.55,.32,.33,.34);                    // haunch
  // Bristled crest: a ridge of dark spikes along the spine, tallest at the shoulder.
  const top=z=>{const e=(c,r,y,h)=>{const u=(z-c)/r;return Math.abs(u)<1?y+h*Math.sqrt(1-u*u):0};return Math.max(e(-.08,.74,.64,.42),e(.3,.44,.76,.44),e(-.55,.34,.6,.33))};
  for(let i=0;i<14;i++){const z=.62-i*.09,h=.07+.08*Math.sin(Math.PI*Math.min(1,(i+2)/9));part(cone4,crest,g,(i%2-.5)*.04,top(z)+h*.25,z,.035,h,.05,-1.0)}
  const head=pivot(g,0,.74,.68);
  part(ico,0x46302a,head,0,-.05,.2,.25,.26,.34,.38);       // skull, dipping to the snout
  part(cyl,0x4f362c,head,0,-.18,.47,.12,.24,.13,Math.PI/2+.25);  // snout
  part(cyl,snout,head,0,-.21,.6,.11,.03,.12,Math.PI/2+.25);      // snout disc
  for(const s of [-1,1]){
   part(cone,tusk,head,s*.1,-.17,.5,.026,.17,.026,-.75,0,s*.25);   // tusks curving up
   part(cone4,dark,head,s*.15,.15,.06,.06,.15,.035,-.35,0,s*.5);   // ears
   part(ico0,0x120c0a,head,s*.15,.0,.3,.028,.028,.028);           // eyes
  }
  const legs=[];
  for(const [s,z,ph] of [[-1,.42,0],[1,.42,Math.PI],[-1,-.5,Math.PI],[1,-.5,0]]){
   const hip=pivot(g,s*.2,.52,z);
   part(cyl,dark,hip,0,-.2,0,.075,.4,.085);
   part(cyl,hoof,hip,0,-.45,.02,.06,.09,.07);
   legs.push({p:hip,ph})
  }
  const tail=pivot(g,0,.74,-.86);part(cone4,dark,tail,0,-.1,-.03,.03,.22,.03,.4);
  g.userData.rig={legs,head,headX:0,tail,phase:Math.random()*9};
 }else if(goose){
  const body=0xcfc4a6,back=0x8b8270,neck=0x3a3830,beak=0xc98330,leg=0xcf8a3a;
  form(body,0,.38,-.02,.24,.21,.38);                       // body
  form(0xe2dac4,0,.34,.2,.2,.19,.21);                      // breast
  part(cone4,back,g,0,.44,-.4,.1,.22,.06,-1.25);            // tail, cocked up
  const wings=[];
  for(const s of [-1,1]){const w=pivot(g,s*.15,.5,.06);part(ico,back,w,s*.035,-.05,-.12,.06,.1,.3,.16);wings.push({p:w,s})}
  const neckP=pivot(g,0,.47,.27);
  part(cyl,neck,neckP,0,.2,.04,.048,.42,.055,.2);
  const head=pivot(neckP,0,.42,.1);
  part(ico,0x2f2e27,head,0,0,.02,.072,.075,.11);
  part(ico0,0xe6e0d0,head,0,-.03,-.01,.074,.04,.06);       // pale chin strap
  part(cone,beak,head,0,-.015,.15,.032,.11,.026,Math.PI/2);
  for(const s of [-1,1])part(ico0,0x0d0b09,head,s*.062,.015,.05,.016,.016,.016);
  const legs=[];
  for(const [s,ph] of [[-1,0],[1,Math.PI]]){
   const hip=pivot(g,s*.08,.22,.02);
   part(cyl,leg,hip,0,-.1,0,.018,.2,.018);
   part(cone4,leg,hip,0,-.2,.05,.05,.02,.08,Math.PI/2,Math.PI/4);
   legs.push({p:hip,ph})
  }
  g.userData.rig={legs,head,headX:0,neck:neckP,neckX:0,wings,phase:Math.random()*9};
 }else{
  for(let i=0;i<7;i++){const w=(8-i)*.032;form(leech?0x462932:0x415342,.13*Math.sin(i),.09+w*.46,.36-i*.17,w,w*.72,.21)}
  for(const s of [-1,1]){
   if(!leech)form(0x637463,s*.24,.12,.18,.16,.04,.22);
   form(0xd7a04f,s*.11,.28,.5,.04,.04,.035)
  }
 }
 return g
}
