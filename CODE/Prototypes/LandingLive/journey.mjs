// Run with the Release build and port 4197 free. Records real rendered tabs, never injects state.
import {chromium} from 'playwright-core';
import fs from 'node:fs';
import {spawn} from 'node:child_process';
import {createInterface} from 'node:readline';
import assert from 'node:assert/strict';
const url='http://127.0.0.1:4197',sleep=t=>new Promise(r=>setTimeout(r,t));
const root='.work/film-'+Date.now();fs.mkdirSync(root,{recursive:true});
const browser=await chromium.launch({channel:'msedge',args:['--enable-gpu','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows']});
const events=[],errors=[],timings=[],stats=[];
let server,round=0;
async function start(){
 round++;
 server=spawn('dotnet',['bin/Release/net8.0/LandingLive.dll'],{windowsHide:true,env:{...process.env,TRIAL_RUN:'test'}});
 server.stderr.on('data',d=>{errors.push(String(d));console.error(String(d))});
 createInterface({input:server.stdout}).on('line',line=>{if(line.startsWith('{'))stats.push({round,...JSON.parse(line)})});
 for(let i=0;i<50;i++){
  if(server.exitCode!==null)throw Error('test server exited');
  try{if((await fetch(url)).ok)return}catch{}
  await sleep(200)
 }
 throw Error('startup timeout')
}
const read=p=>p.evaluate(()=>lab.live.state);
const wait=(p,fn,arg)=>p.waitForFunction(fn,arg,{timeout:85000,polling:110});
async function open(context,name){
 const p=await context.newPage();p.on('pageerror',e=>errors.push(e.message));
 const start=Date.now();await p.goto(url);await wait(p,()=>window.ready&&lab.live.state.packet);
 const ms=Date.now()-start;
 const data=await p.evaluate(()=>{
  const gl=lab.r.getContext();
  return {gpu:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),agent:navigator.userAgent,transfer:performance.getEntriesByType('resource').reduce((a,e)=>a+e.transferSize,performance.getEntriesByType('navigation')[0].transferSize)}
 });
 timings.push({name,ms,...data});return p
}
async function log(p,key){
 const {packet:s,j,sent,received}=await read(p);
 const record={key,round,tick:s.tick,id:s.me,ack:s.ack,denied:s.denied,peers:s.peers,x:s.x,z:s.z,stage:j.stage,hp:j.hp,carry:j.carry,text:j.notice||j.text,bag:j.bag.map(i=>i.id+' '+i.count),status:j.status,sent,received};
 events.push(record);fs.writeFileSync('.work/journey.json',JSON.stringify({root,timings,events,stats,errors},null,2));console.log(key,s.tick,j.stage,j.hp,s.denied,record.text.slice(0,52))
}
async function intent(p,op,key='',x=0,z=0){
 const n=await p.evaluate(a=>lab.live.send(...a),[op,key,x,z]);
 await wait(p,n=>lab.live.state.packet.ack>=n,n)
}
async function choose(p,key){
 const s=await read(p);
 const a=s.j.menu.find(a=>a.key===key);
 if(!a)throw Error('Missing '+key+' '+JSON.stringify(s.j));
 const item=p.locator('[data-key="'+key+'"]').first();
 const expand=!(await item.isVisible());
 if(expand)await p.locator('#liveNav button').filter({hasText:'Journal'}).click();
 await item.click({timeout:6000});
 if(expand)await p.locator('#liveNav button').filter({hasText:'Nearby'}).click();
 await wait(p,([key,n,attack])=>{
  const {packet:s,j}=lab.live.state;
  return s.ack>n&&!s.moving&&!s.wait&&(!attack||!j.menu.some(a=>a.key===key))
 },[key,s.packet.ack,a.op==='attack']);
 await log(p,key)
}
let recording=false;
async function film(p,tag){
 const cdp=await p.context().newCDPSession(p);let last=0;
 cdp.on('Page.screencastFrame',({data,metadata,sessionId})=>{
  cdp.send('Page.screencastFrameAck',{sessionId}).catch(()=>{});
  const t=Math.round(metadata.timestamp*1000);
  if(!recording||t-last<90)return;
  last=t;fs.writeFileSync(root+'/'+tag+'-'+t+'.jpg',Buffer.from(data,'base64'))
 });
 await cdp.send('Page.startScreencast',{format:'jpeg',quality:85,everyNthFrame:2});
 return ()=>cdp.send('Page.stopScreencast')
}
const snap=(p,name)=>p.screenshot({path:'.work/'+name+'.jpg',quality:91});
try{
 await start();
 const context=()=>browser.newContext({viewport:{width:1152,height:648}});
 const ca=await context(),cb=await context(),a=await open(ca,'A'),b=await open(cb,'B');
 await wait(a,()=>lab.live.state.packet.peers.length===1);
 assert.notEqual((await read(a)).packet.me,(await read(b)).packet.me);
 const stopA=await film(a,'a'),stopB=await film(b,'b');recording=true;
 await log(a,'arrival');await intent(a,'act','quest_finish');await intent(a,'setHealth','999');
 assert.equal((await read(a)).packet.denied,2);
 await intent(a,'use','hear_order');assert.match((await read(a)).j.text,/Cannot/);await log(a,'out of reach');
 await intent(a,'move','',0,-9.3);await log(a,'inside tollhouse');
 assert.match((await read(a)).j.notice,/Blocked/);
 await intent(b,'move','',4,5);
 await wait(b,()=>!lab.live.state.packet.moving);
 await wait(a,()=>lab.live.state.packet.peers[0]?.z===5);
 assert.equal((await read(a)).packet.x,-3.7);
 await log(a,'saw B on dock');await log(b,'dock');
 await intent(b,'move','',-1.4,-4);
 await wait(b,()=>!lab.live.state.packet.moving);
 await choose(a,'hear_order');await sleep(1300);await snap(a,'dialogue');await snap(b,'witness');
 for(const k of ['hear_river','settle','notch','earth','drag','post_found']){await choose(a,k);await sleep(540)}
 assert.equal((await read(b)).j.stage,1);assert.equal((await read(b)).packet.peers.length,0);
 await log(b,'outside radius');await stopB();await cb.close();
 await choose(a,'footing');
 for(const k of ['silt1','silt2','silt3','leech','clear','hatchet'])await choose(a,k);
 await snap(a,'loan');
 assert((await read(a)).j.bag.some(i=>i.id==='crew_hatchet'));
 await intent(a,'save');await log(a,'saved');assert((await read(a)).j.saved>0);await stopA();await a.close();await sleep(1500);
 server.kill();await sleep(800);await start();
 const c=await open(ca,'A restored');await log(c,'process restart');
 assert.equal((await read(c)).j.stage,5);
 assert((await read(c)).j.bag.some(i=>i.id==='crew_hatchet'));
 const stopC=await film(c,'c');
 for(const k of ['stem','notch_cut','seat','maelin_after','proof_notches','proof_walk','close_crossing','lift1','deliver1','lift2','deliver2','lift3','deliver3','trunk_lift','trunk_set','boar','uphill_done','TL_EVIDENCE_PLAYER','TL_STONE_KEPT','quest_finish']){
  await choose(c,k);await sleep(300)
 }
 await intent(c,'act','quest_finish');await log(c,'repeated reward attempt');
 const done=(await read(c)).j;
 assert.equal(done.stage,11);assert.equal(done.status,'Completed');assert.equal(done.bag.find(i=>i.id==='payment').count,8);
 await c.getByText('Pack',{exact:true}).click();await sleep(1100);await snap(c,'completed');
 await stopC();await c.close();await sleep(1200);
 const d=await open(ca,'A rejoined');await log(d,'restore on same process');
 assert.equal((await read(d)).j.bag.find(i=>i.id==='payment').count,8);
 await sleep(1000);assert.deepEqual(errors,[]);
 console.log('PASS')
}finally{
 fs.writeFileSync('.work/journey.json',JSON.stringify({root,timings,events,stats,errors},null,2));
 await browser.close();server?.kill()
}
