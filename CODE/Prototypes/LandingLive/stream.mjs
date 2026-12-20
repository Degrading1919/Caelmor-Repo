// Geometry residency test only. Force a complete 9 x 8 traversal without an art payload.
import {createServer} from 'node:http';
import fs from 'node:fs';
import {chromium} from 'playwright-core';
const server=createServer((req,res)=>{
 res.setHeader('Cache-Control','no-store');
 const path=req.url;
 if(path==='/'){res.setHeader('Content-Type','text/html');res.end('<!doctype html><title>Sector test</title>');return}
 if(/^\/[0-8]-[0-7]\.bin$/.test(path))return res.end(fs.readFileSync('.work/tiles'+path));
 if(/^\/three\.(core|module)\.js$/.test(path)){
  res.setHeader('Content-Type','text/javascript');return res.end(fs.readFileSync('node_modules/three/build'+path))
 }
 res.writeHead(404).end()
});
await new Promise(resolve=>server.listen(0,'127.0.0.1',resolve));
const b=await chromium.launch({channel:'msedge',args:['--enable-gpu']});
try{
 const p=await b.newPage();
 await p.goto('http://127.0.0.1:'+server.address().port);
 const result=await p.evaluate(async()=>{
  const T=await import('/three.module.js');
  const scene=new T.Scene(),camera=new T.OrthographicCamera(-590,590,590,-590,1,3000);
  const r=new T.WebGLRenderer();r.setSize(640,640);document.body.appendChild(r.domElement);
  const mat=new T.MeshNormalMaterial(),active=new Map(),times=[],seen=new Set();
  let bytes=0,loads=0,drops=0,edges=0,peak=0,buffers=0,triangles=0;
  async function load(key){
   const [x,y]=key.split('-').map(Number);
   const data=new Float32Array(await (await fetch('/'+key+'.bin')).arrayBuffer());
   if(data.length!==2401)throw Error(key);
   loads++;bytes+=data.byteLength;seen.add(key);
   const g=new T.PlaneGeometry(384,384,48,48).rotateX(-Math.PI/2);
   data.forEach((h,i)=>g.attributes.position.setY(i,h));
   g.computeVertexNormals();
   const mesh=new T.Mesh(g,mat);mesh.position.set(x*384,0,y*384);
   scene.add(mesh);active.set(key,{mesh,data})
  }
  for(let y=0;y<8;y++)for(let i=0;i<9;i++){
   const x=y%2?8-i:i,want=new Set(),start=performance.now();
   for(let u=Math.max(x-1,0);u<=Math.min(x+1,8);u++)for(let v=Math.max(y-1,0);v<=Math.min(y+1,7);v++)want.add(u+'-'+v);
   for(const [key,{mesh}] of active)if(!want.has(key)){
    scene.remove(mesh);mesh.geometry.dispose();active.delete(key);drops++
   }
   await Promise.all([...want].filter(k=>!active.has(k)).map(load));
   for(const [key,{data}] of active){
    const [u,v]=key.split('-').map(Number),east=active.get((u+1)+'-'+v),north=active.get(u+'-'+(v+1));
    for(let j=0;j<49;j++){
     if(east){edges++;if(data[j*49+48]!==east.data[j*49])throw Error('east')}
     if(north){edges++;if(data[2352+j]!==north.data[j])throw Error('north')}
    }
   }
   camera.position.set(x*384,1200,y*384);camera.lookAt(x*384,0,y*384);
   r.render(scene,camera);times.push(performance.now()-start);
   peak=Math.max(peak,active.size);buffers=Math.max(buffers,r.info.memory.geometries);triangles=Math.max(triangles,r.info.render.triangles);
   await new Promise(requestAnimationFrame)
  }
  const cold=times.shift();times.sort((a,b)=>a-b);
  return {sectors:seen.size,loads,drops,peak,buffers,triangles,edges,bytes,cold,median:times[35],p95:times[67],max:times.at(-1)}
 });
 console.log(result);fs.writeFileSync('.work/stream.json',JSON.stringify(result,null,2))
}finally{await b.close();server.close()}
