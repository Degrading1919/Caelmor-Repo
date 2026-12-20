// Low-cost wire probes against a dedicated test instance. No production saves.
import {chromium} from 'playwright-core';
import fs from 'node:fs';
import assert from 'node:assert/strict';
const url='http://127.0.0.1:4197/',b=await chromium.launch({channel:'msedge'});
try{
 const p=await b.newPage();
 await p.route('**/world.js',r=>r.fulfill({contentType:'text/javascript',body:''}));
 assert.equal((await p.request.get(url+'.work/test/secret')).status(),404);
 await p.goto(url);
 const cookie=(await p.context().cookies()).find(c=>c.name==='landing');
 const id=cookie.value.split('.')[0];
 assert.match(id,/^[0-9a-f]{32}$/);
 const file='.work/test/'+id+'.save';
 assert(!fs.existsSync(file));
 const m=await p.evaluate(async()=>{
  const addr='ws://127.0.0.1:4197/live';
  const sleep=n=>new Promise(r=>setTimeout(r,n));
  const wait=async fn=>{for(let i=0;i<120;i++){if(fn())return;await sleep(50)}throw Error('timeout')};
  const ws=new WebSocket(addr);let state,view,max=0;
  ws.onmessage=e=>{
   const next=JSON.parse(e.data);
   if(state)max=Math.max(max,Math.hypot(next.x-state.x,next.z-state.z)/(next.tick-state.tick));
   state=next;if(next.view)view=JSON.parse(next.view)
  };
  await wait(()=>state);
  const duplicate=new WebSocket(addr);let got=false;duplicate.onmessage=()=>got=true;
  await wait(()=>duplicate.readyState===3);
  async function command(n,op,x,z,key){
   ws.send(JSON.stringify({n,op,x,z,key}));await wait(()=>state.ack===n&&!state.moving);
   return {x:state.x,z:state.z,notice:view.journal.notice,denied:state.denied,tick:state.tick}
  }
  const water=await command(1,'move',-4,7);
  ws.send(JSON.stringify({n:1,op:'move',x:0,z:-3}));
  await wait(()=>state.denied>0);
  const replay={x:state.x,z:state.z,denied:state.denied};
  const shed=await command(2,'move',-20,-16);
  const dock=await command(3,'move',4,6);
  const stop=await command(4,'save');
  ws.send(JSON.stringify({n:5,op:'move',x:0,z:0,health:999,items:[],playerId:'forged'}));
  await wait(()=>ws.readyState===3);await sleep(500);
  return {duplicateReceivedFrame:got,water,replay,shed,dock,stop,maxMetresPerTick:max,unknownFieldsDisconnected:true}
 });
 assert(!m.duplicateReceivedFrame);assert(m.water.notice&&m.replay.x===m.water.x&&m.replay.denied===1);
 assert(!m.shed.notice&&m.dock.z===6&&m.maxMetresPerTick<=.5501);
 const save=JSON.parse(fs.readFileSync(file));assert.equal(save.z,6);assert.equal(save.state.health,100);
 // Corrupt only this probe's disposable server-created save and require a closed join.
 const bad=JSON.stringify({...save,layout:'other'});fs.writeFileSync(file,bad);
 const fail=await p.evaluate(()=>new Promise(r=>{
  const ws=new WebSocket('ws://127.0.0.1:4197/live');
  ws.onmessage=()=>r(false);ws.onclose=()=>r(true);setTimeout(()=>r(false),4000)
 }));
 assert(fail&&fs.readFileSync(file,'utf8')===bad);m.badLayoutRefused=true;
 console.log(m);fs.writeFileSync('.work/gates.json',JSON.stringify(m,null,2))
}finally{await b.close()}
