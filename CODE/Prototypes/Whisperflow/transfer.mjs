// Proof of transport for static assets. No application or game import.
import {chromium} from 'playwright-core';
import fs from 'node:fs';
import {validateBytes} from 'gltf-validator';
const b=await chromium.launch({channel:'msedge',args:['--enable-gpu']});
try{
 const p=await b.newPage({viewport:{width:1280,height:720}});
 p.on('pageerror',e=>console.error(e.stack));
 await p.goto('http://127.0.0.1:4186/?review');
 await p.waitForFunction(()=>window.ready,null,{timeout:45000});
 const result=await p.evaluate(async()=>{
  lab.freeze=true;
  const T=await import('three'),{GLTFExporter}=await import('three/addons/exporters/GLTFExporter.js'),{GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js');
  let d=lab.district;
  let scene=new T.Scene();
  for(let source of [...d.houses,d.barge,d.pier,d.posts,d.wreck])scene.add(source.clone());
  function inspect(s){
   let bounds=new T.Box3().setFromObject(s),mats=new Set(),images=new Set(),meshes=0,triangles=0,vertexColored=0,uv=0;
   s.traverse(o=>{if(!o.isMesh)return;
    meshes++;triangles+=(o.geometry.index||o.geometry.attributes.position).count/3;
    if(o.geometry.attributes.uv)uv++;
    if(o.geometry.attributes.color)vertexColored++;
    mats.add(o.material);if(o.material.map)images.add(o.material.map);
   });
   return {bounds:[...bounds.min.toArray(),...bounds.max.toArray()].map(x=>+x.toFixed(4)),meshes,triangles,materials:mats.size,vertexColored,uv,maps:images.size};
  }
  const bytes=await new GLTFExporter().parseAsync(scene,{binary:true,onlyVisible:false});
  const restored=(await new GLTFLoader().parseAsync(bytes,'')).scene;
  let data=await new Promise(resolve=>{let reader=new FileReader();reader.onload=()=>resolve(reader.result.split(',')[1]);reader.readAsDataURL(new Blob([bytes]))});
  return {source:inspect(scene),return:inspect(restored),data}
 });
 const bytes=Buffer.from(result.data,'base64');delete result.data;
 let v=await validateBytes(new Uint8Array(bytes));result.bytes=bytes.length;result.errors=v.issues.numErrors;result.warnings=v.issues.numWarnings;
 result.diagnostics=[...new Set(v.issues.messages.map(m=>m.code))];
 console.log(result);if(v.issues.numErrors)console.log(v.issues.messages.slice(0,3));
 fs.writeFileSync('transfer.json',JSON.stringify(result,null,2)+'\n');
 fs.writeFileSync('Landing.glb',bytes);
 if(result.errors||result.source.triangles!==result.return.triangles)process.exitCode=1
}finally{await b.close()}
