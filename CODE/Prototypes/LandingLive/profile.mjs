import {chromium} from 'playwright-core';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const b=await chromium.launch({channel:'msedge',args:['--enable-gpu','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']});
const samples=[],url='http://127.0.0.1:4197/';
async function run(cells,dual){
 const c=await b.newContext({viewport:{width:1152,height:648}}),p=await c.newPage();
 const start=Date.now();await p.goto(url+(cells?'?cells':''));
 await p.waitForFunction(()=>window.ready&&lab.live.state.packet);
 const load=Date.now()-start;
 const cdp=await c.newCDPSession(p);await cdp.send('Performance.enable');
 const stat=async()=>Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(m=>[m.name,m.value]));
 await p.waitForTimeout(1100);
 const before=await stat();
 const data=await p.evaluate(async()=>{
  const s=lab.live.state,r=lab.r,gl=r.getContext(),counts=[],tri=[],t=[],start=performance.now();
  await new Promise(resolve=>{
   function f(n){
    counts.push(r.info.render.calls);tri.push(r.info.render.triangles);t.push(n);
    if(n-start<7200)requestAnimationFrame(f);else resolve()
   }
   requestAnimationFrame(f)
  });
  const quant=(a,q)=>a.sort((a,b)=>a-b)[Math.floor((a.length-1)*q)];
  const d=t.slice(1).map((v,i)=>v-t[i]),end=lab.live.state,dt=(t.at(-1)-t[0])/1000;
  return {gpu:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),cells:window.cells,frames:d.length,dt,p50:quant(d,.5),p95:quant(d,.95),max:Math.max(...d),fps:d.length/dt,calls:quant(counts,.5),tri:quant(tri,.5),...r.info.memory,peers:end.packet.peers.length,down:end.received-s.received,ticks:end.packet.tick-s.packet.tick}
 });
 const after=await stat();
 samples.push({load,dual,...data,jsHeap:after.JSHeapUsedSize,mainThreadBusy:after.TaskDuration-before.TaskDuration});
 console.log(samples.at(-1));
 return p
}
try{
 const a=await run(false,false),b2=await run(false,true);
 assert.equal(samples[1].peers,1);
 await b2.context().close();
 const n=await a.evaluate(()=>lab.live.state.packet.ack);
 // A genuine DOM ground click. No go() call or position injection.
 await a.mouse.click(474,403);
 await a.waitForFunction(n=>lab.live.state.packet.ack>n&&!lab.live.state.packet.moving,n);
 const result=await a.evaluate(()=>{const {packet:s,j}=lab.live.state;return {tick:s.tick,x:s.x,z:s.z,notice:j.notice}});
 assert(!result.notice&&Math.hypot(result.x+3.7,result.z+2)>.2);
 await a.context().close();
 const d=await run(true,false);
 await d.screenshot({path:'.work/cells.jpg',quality:90});
 fs.writeFileSync('.work/profile.json',JSON.stringify({samples,click:result},null,2))
}finally{await b.close()}
