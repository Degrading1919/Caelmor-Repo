// Shared creature kit: boars, river geese, leeches and skitters. Faceted
// primitives coloured per species; one small group per creature.
import * as T from 'three';

export function creature(id){
 const g=new T.Group(),boar=id.includes('boar'),goose=id.includes('goose'),leech=id.includes('leech')||id==='wreck3';
 function form(c,x,y,z,a,b,d,r=0){
  const m=new T.Mesh(new T.IcosahedronGeometry(1,1),new T.MeshStandardMaterial({color:c,flatShading:true}));
  m.position.set(x,y,z);m.scale.set(a,b,d);m.rotation.x=r;m.castShadow=true;g.add(m)
 }
 if(boar){
  form(0x593829,0,.65,0,.45,.45,.82);form(0x362b28,0,.93,.12,.26,.27,.61);
  form(0x45302a,0,.56,.69,.33,.34,.49,.45);form(0x886052,0,.39,1.06,.21,.12,.14);
  for(const s of [-1,1]){
   for(const z of [-.47,.42])form(0x352924,s*.23,.29,z,.11,.32,.12);
   form(0x352921,s*.21,.88,.63,.09,.2,.1);form(0xf0dbb6,s*.18,.45,1.02,.045,.14,.04,.32);
   form(0xd0a55e,s*.234,.59,.91,.046,.042,.04)
  }
 }else if(goose){
  form(0xd2c7ac,0,.32,0,.26,.22,.44);form(0x584e41,0,.63,.25,.093,.38,.105,.3);
  form(0x393829,0,.97,.37,.11,.13,.17);form(0xbf8033,0,.95,.54,.08,.05,.1)
 }else{
  for(let i=0;i<7;i++){const w=(8-i)*.032;form(leech?0x462932:0x415342,.13*Math.sin(i),.09+w*.46,.36-i*.17,w,w*.72,.21)}
  for(const s of [-1,1]){
   if(!leech)form(0x637463,s*.24,.12,.18,.16,.04,.22);
   form(0xd7a04f,s*.11,.28,.5,.04,.04,.035)
  }
 }
 return g
}
