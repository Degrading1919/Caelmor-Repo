// Run from an exported Lowmark fixture. A template expands to two catalogues
// and an independently addressable placement file. No production save data.
import assert from 'node:assert/strict';
import {mkdir,open,writeFile,readFile} from 'node:fs/promises';
import {gzipSync} from 'node:zlib';
import {performance} from 'node:perf_hooks';
import {launch} from '../harness.mjs';
import {distribution} from '../runtime-probe.mjs';

const definitions=[
 {id:101,color:0x856044,height:1.1,drop:'ochre',ticks:40},
 {id:107,color:0x536474,height:1.4,drop:'slate',ticks:60},
 {id:211,color:0x477764,height:1.2,drop:'verdigris',ticks:80}
];
// Source order of definition declarations is independent of art direction.
const recipe={palette:[101,107,211],spacing:3,overrides:[]};
function compile(count,source=recipe,library=definitions) {
 const ids=new Set(library.map(d=>d.id));
 assert.equal(ids.size,library.length);
 const overrides=new Map(source.overrides);
 assert.equal(overrides.size,source.overrides.length);
 for(const id of [...source.palette,...overrides.values()])assert(ids.has(id));
 const used=new Set();
 const side=Math.ceil(Math.sqrt(count));
 const cells=new Map();
 const records=[];
 for(let i=0;i<count;i++){
  const x=i%side,z=Math.floor(i/side);
  const cell=(x>>4)+','+(z>>4);
  if(!cells.has(cell))cells.set(cell,[]);
  // Coordinate identity independent of serialization order or template size.
  const id=z*65536+x+1;
  const hash=Math.imul(id,0x9e3779b1)>>>0;
  const def=overrides.get(id)??source.palette[hash%source.palette.length];
  if(overrides.has(id))used.add(id);
  const row={id,def,x:x*source.spacing,z:z*source.spacing,yaw:hash>>>24};
  cells.get(cell).push(row);
  records.push(row);
 }
 assert.equal(used.size,overrides.size);
 const storage=Buffer.alloc(count*12),index={};
 let offset=0;
 for(const [key,rows] of cells){
  index[key]={offset,length:rows.length*12,deps:[...new Set(rows.map(x=>x.def))]};
  for(const row of rows){
   storage.writeUInt32LE(row.id,offset);
   storage.writeUInt16LE(row.def,offset+4);
   storage.writeUInt16LE(row.x,offset+6);
   storage.writeUInt16LE(row.z,offset+8);
   storage[offset+10]=row.yaw;
   offset+=12;
  }
 }
 const render=library.map(({id,color,height})=>({id,color,height}));
 const gameplay=library.map(({id,drop,ticks})=>({id,drop,ticks}));
 return {storage,records,manifest:{side,index,render,gameplay}};
}

async function bench({side,index,render,mode,count}) {
 const T=await import('/three.module.js');
 const renderer=new T.WebGLRenderer({antialias:true,powerPreference:'low-power'});
 renderer.setSize(1280,720);
 const gl=renderer.getContext();
 const scene=new T.Scene(),camera=new T.OrthographicCamera(-32,32,18,-18,.1,100);
 camera.up.set(0,0,-1);
 scene.background=new T.Color(0x242e22);
 const sun=new T.DirectionalLight(0xffe4bc,2);
 sun.position.set(3,5,1);
 scene.add(sun,new T.HemisphereLight(0xcbdfff,0x776147,1.6));
 const material=new T.MeshStandardMaterial({vertexColors:true,roughness:.9});
 const defs=new Map(render.map(({id,color,height})=>{
  const geometry=new T.IcosahedronGeometry(1,0);
  geometry.scale(.94,height,.81);
  const p=geometry.attributes.position;
  const colors=new Float32Array(p.count*3);
  for(let i=0;i<p.count;i++)new T.Color(color).multiplyScalar(i%12<3?1.35:1).toArray(colors,i*3);
  geometry.setAttribute('color',new T.BufferAttribute(colors,3));
  return [id,geometry];
 }));
 const lookup=new Map();
 const cache=new Map(),depleted=new Set(),pixel=new Uint8Array(4);
 const stats={loads:0,hits:0,evictions:0,bytes:0,peak:0,peakBuffer:0,events:0};
 const flat=mode==='flat',merged=mode==='merged';
 const matrix=new T.Matrix4();
 function place(row) {
  matrix.makeRotationY(row.yaw*Math.PI/128);
  matrix.setPosition(row.x,depleted.has(row.id)?-200:0,row.z);
  return matrix;
 }
 async function load(key,batch) {
  if(cache.has(key)){
   const item=cache.get(key);
   cache.delete(key);cache.set(key,item);stats.hits++;return;
  }
  const entry=flat?{offset:0,length:count*12,deps:render.map(d=>d.id)}:index[key];
  const raw=Uint8Array.fromBase64(batch?.[key] ?? await window.readField([[key,entry.offset,entry.length]]).then(result=>result[key]));
  const data=new DataView(raw.buffer);
  stats.bytes+=raw.length;stats.loads++;
  const groups=new Map(entry.deps.map(id=>[id,[]]));
  for(let i=0;i<raw.length;i+=12){
   const id=data.getUint32(i,true),def=data.getUint16(i+4,true);
   const x=data.getUint16(i+6,true),z=data.getUint16(i+8,true);
   if(id!==z/3*65536+x/3+1)throw Error('Placement identity drift');
   groups.get(def).push({id,x,z,yaw:raw[i+10]});
  }
  const cell={draws:[],bytes:0};
  for(const [def,rows] of groups){
   const model=defs.get(def),stride=model.attributes.position.count;
   let mesh;
   if(merged){
    const geometry=new T.BufferGeometry();
    for(const name of ['position','normal','color']){
     const dst=new T.BufferAttribute(new Float32Array(rows.length*stride*3),3);
     for(const [i,row] of rows.entries()){
      const offset=i*stride;
      dst.array.set(model.attributes[name].array,offset*3);
      const sub=new T.BufferAttribute(dst.array.subarray(offset*3,(offset+stride)*3),3);
      if(name==='position')sub.applyMatrix4(place(row));
      if(name==='normal')sub.transformDirection(place(row));
     }
     geometry.setAttribute(name,dst);
     cell.bytes+=dst.array.byteLength;
    }
    mesh=new T.Mesh(geometry,material);
   } else {
    mesh=new T.InstancedMesh(model,material,rows.length);
    rows.forEach((row,i)=>mesh.setMatrixAt(i,place(row)));
    cell.bytes+=mesh.instanceMatrix.array.byteLength;
   }
   mesh.userData={rows,stride,model};
   rows.forEach((row,i)=>lookup.set(row.id,{mesh,i}));
   scene.add(mesh);cell.draws.push(mesh);
  }
  cache.set(key,cell);
 }
 function event(id,harvested){
  if(harvested)depleted.add(id);else depleted.delete(id);
  stats.events++;
  const hit=lookup.get(id);
  if(hit){
   const {mesh,i}=hit;
   const {rows,stride,model}=mesh.userData;
   if(merged){
    const dst=mesh.geometry.attributes.position;
    const start=i*stride*3;
    dst.array.set(model.attributes.position.array,start);
    new T.BufferAttribute(dst.array.subarray(start,start+stride*3),3).applyMatrix4(place(rows[i]));
    dst.addUpdateRange(start,stride*3);dst.needsUpdate=true;
    mesh.geometry.boundingSphere=null;
   }else{
    mesh.setMatrixAt(i,place(rows[i]));
    mesh.instanceMatrix.addUpdateRange(i*16,16);mesh.instanceMatrix.needsUpdate=true;
    mesh.boundingSphere=null;
   }
   return;
  }
 }
 function pick(x,z){
  const ray=new T.Raycaster(new T.Vector3(x,30,z),new T.Vector3(0,-1,0),0,50);
  const hit=ray.intersectObjects(scene.children,false)[0];
  if(!hit)return null;
  const {rows,stride}=hit.object.userData;
  return rows[hit.instanceId??Math.floor(hit.faceIndex*3/stride)].id;
 }
 function draw(){
  renderer.render(scene,camera);
  gl.readPixels(640,360,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
 }
 let first;
 const frames=[],travel=[],queries=[],captures=[];
 const end=Math.floor((Math.floor(count/side)-1)/16);
 const route=[0,1,2,3,4,5,6,7,6,5,4,3,2,1,0].map(n=>Math.round(n*end/7));
 for(const [step,c] of route.entries()){
  const start=performance.now(),needed=new Set();
  if(flat)needed.add('*');
  else for(let i=c-1;i<=c+1;i++)for(let j=c-1;j<=c+1;j++){
   const key=i+','+j;if(index[key])needed.add(key);
  }
  const missing=[...needed].filter(k=>!cache.has(k));
  const batch=mode==='batch' && missing.length ? await window.readField(
   missing.map(k=>[k,index[k].offset,index[k].length])) : null;
  for(const key of needed){
   if(!cache.has(key)&&cache.size>=12){
    const old=[...cache.keys()].find(k=>!needed.has(k));
    for(const mesh of cache.get(old).draws){
     for(const row of mesh.userData.rows)lookup.delete(row.id);
     scene.remove(mesh);
     if(merged)mesh.geometry.dispose();else mesh.dispose();
    }
    cache.delete(old);stats.evictions++;
   }
   await load(key,batch);
  }
  stats.peak=Math.max(stats.peak,cache.size);
  stats.peakBuffer=Math.max(stats.peakBuffer,[...cache.values()].reduce((n,c)=>n+c.bytes,0));
  const k=c*16,x=k*3,id=k*65536+k+1;
  camera.position.set(x,30,x);camera.lookAt(x,0,x);
  draw();travel.push(performance.now()-start);
  if(step===route.length-1){
   if(pick(0,0)!==null)throw Error('Depletion lost on return');
   if(!await window.respawn(1,first.ticks))throw Error('Missing scheduled return');
   event(1,false);
  }
  if(c || step===0 || step===route.length-1){
   const at=performance.now();
   if(pick(x,x)!==id)throw Error('Incorrect selection');
   queries.push(performance.now()-at);
   const result=await window.harvest(id);
   if(!result?.drop || await window.harvest(id) || await window.respawn(id,result.ticks-1))throw Error('Duplicate or early harvest');
   if(step===0)first=result;
   event(id,true);
   if(pick(x,x)!==null)throw Error('Harvest still selectable');
   if(step!==0){
    if(!await window.respawn(id,result.ticks))throw Error('Respawn failed');
    event(id,false);
   }
  }
  for(let i=0;i<4;i++){
   const t=performance.now();draw();frames.push(performance.now()-t);
  }
  const bytes=new Uint8Array(1280*720*4);
  gl.readPixels(0,0,1280,720,gl.RGBA,gl.UNSIGNED_BYTE,bytes);
  captures.push(Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))).join('.'));
 }
 const {calls,triangles}=renderer.info.render;
 if(gl.getError())throw Error('WebGL failure');
 const ext=gl.getExtension('WEBGL_debug_renderer_info');
 return {stats,travel,frames,queries,captures,calls,triangles,gpu:ext&&gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)};
}

// A one-placement art override changes one record without renumbering neighbors.
const control=compile(1000);
assert.deepEqual(control.storage,compile(1000,recipe,[...definitions].reverse()).storage);
const next=control.records[0].def===101?107:101;
const edit=compile(1000,{...recipe,overrides:[[1,next]]});
assert.equal(edit.storage.readUInt16LE(4),next);
assert.deepEqual(edit.storage.subarray(12),control.storage.subarray(12));
assert.throws(()=>compile(1000,{...recipe,overrides:[[1,999]]}));

const out='.work/field-cache',results=[];
await mkdir(out,{recursive:true});
const browser=await launch({gpu:'low-power'});
try {
 for(const count of [1000,10000,100000]){
  const start=performance.now();
  const {storage,manifest,records}=compile(count);
  const compileMs=performance.now()-start;
  const json=JSON.stringify(records),index=JSON.stringify(manifest);
  await writeFile(out+'/placements.bin',storage);
  await writeFile(out+'/index.json',index);
  const file=await open(out+'/placements.bin','r');
  const row={count,compileMs,templateBytes:JSON.stringify({count,recipe}).length,jsonBytes:json.length,raw:storage.length,index:index.length,
   jsonGzip:gzipSync(json).length,packedGzip:gzipSync(storage).length,modes:[]};
  let reference;
  try {
   for(const mode of ['flat','cells','batch','merged']){
    const page=await browser.newPage();
    await page.route('https://field.test/**',async route=>{
     const name=new URL(route.request().url()).pathname;
     if(name==='/')return route.fulfill({contentType:'text/html',body:'<!doctype html>'});
     if(!['/three.module.js','/three.core.js'].includes(name))return route.abort();
     return route.fulfill({contentType:'text/javascript',body:await readFile('node_modules/three/build'+name)});
    });
    // Independent sparse gameplay fixture. Only events cross into rendering.
    const pending=new Map();
    const rules=new Map(manifest.gameplay.map(rule=>[rule.id,rule]));
    await page.exposeFunction('harvest',id=>{
     const row=Math.floor(id/65536),column=(id-1)%65536;
     const resource=records[row*manifest.side+column];
     assert.equal(resource.id,id);
     if(pending.has(id))return null;
     const rule=rules.get(resource.def);
     pending.set(id,rule.ticks);
     return {id,drop:rule.drop,ticks:rule.ticks};
    });
    await page.exposeFunction('respawn',(id,ticks)=>{
     if(!pending.has(id) || ticks<pending.get(id))return false;
     pending.delete(id);
     return true;
    });
    await page.exposeFunction('readField',async ranges=>Object.fromEntries(await Promise.all(
     ranges.map(async([key,offset,length])=>{
      const buffer=Buffer.alloc(length);
      assert.equal((await file.read(buffer,0,length,offset)).bytesRead,length);
      return [key,buffer.toString('base64')];
     })
    )));
    await page.goto('https://field.test/');
    const {frames,travel,queries,captures,...data}=await page.evaluate(bench,{side:manifest.side,index:manifest.index,render:manifest.render,mode,count});
    reference??=captures;
    const result={mode,...data,matching:captures.filter((v,i)=>v===reference[i]).length,
     draws:distribution(frames),cold:travel[0],travel:distribution(travel.slice(1)),selection:distribution(queries)};
    assert.equal(pending.size,0);
    assert.equal(result.matching,15);
    assert(result.stats.peak<=12);
    row.modes.push(result);
    console.log(count,mode,result.matching,result.draws.p50,result.travel.p50,result.stats.peakBuffer);
    await page.close();
   }
  } finally {await file.close()}
  results.push(row);
  await writeFile(out+'/report.json',JSON.stringify(results,null,2));
 }
} finally {await browser.close()}
