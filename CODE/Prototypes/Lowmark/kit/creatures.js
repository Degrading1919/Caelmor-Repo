// Shared creature kit: boars, river geese, silt swimmers, leeches and skitters. Faceted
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
  // Polish 6 (blind playtest 5: "the geese still read as vases and bowls"): a goose reads from a
  // horizontal, boat-shaped body longer than it is tall, a cocked tail, folded wings whose dark
  // tips cross over the tail, and an S-shaped neck carrying a small head and beak forward.
  const body=0xc9bea0,belly=0xe6dfca,back=0x7f7664,tip=0x3d3a33,neck=0x34322b,beak=0xd08a33,leg=0xd28c3c;
  part(ico,body,g,0,.36,-.05,.2,.17,.44,-.06);             // long body, a little higher at the tail
  part(ico,belly,g,0,.3,.02,.17,.12,.36);                  // pale belly
  part(ico,belly,g,0,.39,.25,.165,.165,.19);               // full breast
  part(ico,back,g,0,.45,-.1,.15,.07,.32,-.08);             // darker mantle
  part(cone4,back,g,0,.45,-.5,.085,.2,.05,-1.95);          // tail, cocked up behind
  part(ico0,0xf3efe3,g,0,.39,-.43,.07,.05,.06);           // pale under-tail
  const wings=[];
  for(const s of [-1,1]){
   const w=pivot(g,s*.155,.46,.16);
   part(ico,back,w,s*.015,-.03,-.24,.05,.095,.31,.1);     // folded wing along the flank
   part(ico,0x9a917d,w,s*.02,-.02,-.08,.045,.07,.16,.08); // covert band
   part(cone4,tip,w,-s*.03,.03,-.56,.035,.2,.028,-1.72,0,-s*.12);  // primaries crossing over the tail
   wings.push({p:w,s})
  }
  // S-neck: the lower neck leans forward, the upper neck back, the head looks forward again.
  const neckP=pivot(g,0,.47,.31);
  part(cyl,neck,neckP,0,.1,.0,.05,.22,.056,0);
  neckP.rotation.x=.62;
  const upper=pivot(neckP,0,.2,0);upper.rotation.x=-1.12;
  part(cyl,neck,upper,0,.11,0,.043,.23,.048);
  const head=pivot(upper,0,.23,.0);head.rotation.x=.5;
  part(ico,0x2b2a24,head,0,.02,.04,.062,.065,.11);
  part(ico0,0xece6d6,head,0,-.01,.0,.064,.035,.05);        // pale cheek strap
  part(cone,beak,head,0,.0,.17,.03,.1,.022,Math.PI/2);
  for(const s of [-1,1])part(ico0,0x0d0b09,head,s*.054,.035,.07,.014,.014,.014);
  const legs=[];
  for(const [s,ph] of [[-1,0],[1,Math.PI]]){
   const hip=pivot(g,s*.08,.24,.0);
   part(cyl,leg,hip,0,-.11,0,.018,.22,.018);
   part(cone4,leg,hip,0,-.225,.05,.06,.018,.09,Math.PI/2,Math.PI/4);   // webbed foot
   legs.push({p:hip,ph})
  }
  g.userData.rig={legs,head,headX:.5,neck:neckP,neckX:.62,wings,phase:Math.random()*9};
 }else{
  // Polish 6 (blind playtest 5: "the swimmer is a crude slug"): the silt swimmer is a long, low
  // river creature, eel-like with an otter's flat head: a tapering body of linked segments that
  // ripples as it moves (core/anim.js rig.segs), a fin ridge along the back, a tail paddle,
  // small eyes high on the head and whisker barbels. The leech is the same chain, thinner,
  // darker and without fins.
  const top=leech?0x3e2430:0x6b5a40,under=leech?0x6a4a52:0xb8a57c,blot=leech?0x2a1820:0x45382a,fin=leech?0x3e2430:0x5a4a36;
  const N=leech?8:9,segs=[];let p=pivot(g,0,.1,.42);
  const headM=part(ico,top,p,0,.04,.1,.135,.08,.18);
  part(ico,under,p,0,.0,.08,.1,.045,.15);
  part(ico0,top,p,0,.025,.24,.07,.045,.07);                // snout
  for(const s of [-1,1]){
   part(ico0,0xe0b048,p,s*.07,.09,.16,.022,.022,.02);       // eyes high on the head
   if(!leech)part(cone4,0x2c2a1c,p,s*.06,.0,.28,.006,.12,.006,Math.PI/2-.2,0,s*.6);  // barbels
  }
  void headM;
  for(let i=0;i<N;i++){
   const q=pivot(p,0,0,i?-.14:-.02);segs.push(q);p=q;
   const w=(leech?.085:.135)*(1-i/(N+1.5))+.02;
   part(ico,top,q,0,.03,-.08,w,w*.62,.15);
   part(ico,under,q,0,-.01,-.08,w*.88,w*.38,.14);
   if(i%3===1)part(ico0,blot,q,w*.35,.06,-.06,w*.35,.02,.05);
   if(!leech&&i>0&&i<N-2)part(cone4,fin,q,0,.02+w*.62,-.08,.01,.05,.07,0,Math.PI/4);   // fin ridge
  }
  if(!leech)part(ico,fin,p,0,.03,-.2,.018,.085,.15);           // tail paddle
  else part(cone4,top,p,0,.02,-.16,.03,.12,.02,-Math.PI/2);
  g.userData.rig={legs:[],segs,phase:Math.random()*9,swim:true};
 }
 return g
}
