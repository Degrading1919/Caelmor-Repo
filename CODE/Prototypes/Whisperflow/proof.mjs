// Run beside serve.mjs. Fresh page per rendering mode. Use local Edge with WebGL.
import {chromium} from 'playwright-core';
import {validateBytes} from 'gltf-validator';
import fs from 'node:fs';
import {pathToFileURL} from 'node:url';
const b=await chromium.launch({channel:'msedge',args:['--enable-gpu']});
const errors=[],out=[];
try{
for(let mode of ['full','simple']){
 let p=await b.newPage({viewport:{width:1280,height:720}});
 p.on('pageerror',e=>errors.push(e.stack));p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,250))});
 await p.route(/^https?:/,r=>r.abort());await p.goto(pathToFileURL('Whisperflow.html').href+'?'+mode);await p.waitForFunction(()=>window.ready,null,{timeout:45000});
 let data=await p.evaluate(async mode=>{
 let {r,scene,visit,poi}=lab,gl=r.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');
 let device=ext?gl.getParameter(ext.UNMASKED_RENDERER_WEBGL):'unknown';
 let result={mode,device,agent:navigator.userAgent,loadToProbeMs:Math.round(performance.now()),startVisits:poi.map(([label,x,z])=>[label,lab.legal(x,z)]),runs:[]};
 let geometries=new Set(),mats=new Set(),maps=new Set(),tot=0,bytes=0,meshCount=0;
 scene.traverse(o=>{
 if(!o.isMesh)return;
 meshCount++;let g=o.geometry;tot+=(g.index||g.attributes.position).count/3;
 if(!geometries.has(g)){geometries.add(g);for(let a of Object.values(g.attributes))bytes+=a.array.byteLength;bytes+=g.index?.array.byteLength||0}
 mats.add(o.material);if(o.material.map)maps.add(o.material.map)
 });
 Object.assign(result,{meshCount,geometries:geometries.size,geometryBufferBytes:bytes,materials:mats.size,mapCount:maps.size,mapPixels:[...maps].reduce((s,m)=>s+m.image.width*m.image.height,0),sceneTriangles:Math.round(tot)});
 let raf=()=>new Promise(f=>requestAnimationFrame(f));
 for(let i of [-1,0,4,2]){
 if(i!==-1)visit(i);for(let j=0;j<20;j++)await raf();
 let times=[],calls=[],tri=[],last=await raf();
 for(let j=0;j<100;j++){
 let now=await raf();times.push(now-last);last=now;calls.push(r.info.render.calls);tri.push(r.info.render.triangles)
 }
 times.sort((a,b)=>a-b);
 result.runs.push({view:i===-1?'Overview':poi[i][0],median:+times[49].toFixed(2),p95:+times[94].toFixed(2),worst:+times[99].toFixed(2),fps:+(1e5/times.reduce((a,b)=>a+b)).toFixed(2),calls:[Math.min(...calls),Math.max(...calls)],triangles:[Math.min(...tri),Math.max(...tri)],textures:r.info.memory.textures,jsHeap:performance.memory?.usedJSHeapSize})
 }
 visit(0);lab.go(-1,-5.21);lab.keys.r=true;
 let seq=[],last=await raf(),ms=last;while(last-ms<2800){let t=await raf();seq.push(t-last);last=t}
 lab.keys.r=false;seq.sort((a,b)=>a-b);
 result.inMotion={frames:seq.length,elapsedMs:last-ms,fps:Math.round(1000*seq.length/(last-ms)),median:seq[Math.floor(seq.length*.5)],p95:seq[Math.floor(seq.length*.95)],worst:seq.at(-1)};
 return result
 },mode);
 console.log(data);out.push(data);
 if(mode==='full'){
 await p.evaluate(()=>lab.overview());await p.waitForTimeout(400);await p.screenshot({path:'.work/interface.jpg',quality:93});await p.click('#map');await p.getByText('The crossing',{exact:true}).last().click();await p.waitForTimeout(270);
 const pos=()=>p.evaluate(()=>lab.player.position.toArray());
 let st=await pos();await p.mouse.click(640,354);await p.waitForTimeout(1200);let end=await pos();
 await p.mouse.move(730,500);await p.mouse.down();await p.mouse.move(815,520,{steps:6});await p.mouse.up();await p.mouse.wheel(0,120);await p.keyboard.press('e');let info=await p.locator('#info').innerText();
 await p.keyboard.down('d');await p.waitForTimeout(380);await p.keyboard.up('d');
 data.inputs={st,end,afterKeyboard:await pos(),info};
 console.log(data.inputs);
 }
 await p.close();
}
}finally{await b.close();fs.writeFileSync('measurements.json',JSON.stringify({runs:out,errors},null,2)+'\n')}
if(errors.length)throw Error(errors.join(' '));
