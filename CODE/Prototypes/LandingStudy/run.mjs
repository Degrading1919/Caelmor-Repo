import {chromium} from 'playwright-core';
import fs from 'node:fs';
import {createServer} from 'node:http';
const server=createServer((req,res)=>{
 const path=new URL(req.url,'http://localhost').pathname.slice(1)||'index.html';
 if(!/^(index.html|scene.js|workshop.js|node_modules\/three\/[\w./-]+\.js|\.work\/[\w-]+\.(bin|glb))$/.test(path)||path.includes('..')||!fs.existsSync(path)){
   res.writeHead(404);res.end();return;
 }
 res.setHeader('Content-Type',path.endsWith('js')?'text/javascript':path.endsWith('html')?'text/html':'application/octet-stream');
 fs.createReadStream(path).pipe(res);
});
server.listen(8950,'127.0.0.1');
const url='http://127.0.0.1:8950/', mode=process.argv[2]||'serve';
console.log(url);
if(mode!=='serve'){
 const browser=await chromium.launch({channel:'msedge',headless:true,args:['--enable-gpu','--disable-background-timer-throttling','--disable-renderer-backgrounding']});
 try{
 const open=async query=>{
 const page=await browser.newPage({viewport:{width:960,height:540}});
 page.on('console',msg=>{if(msg.type()==='error')console.log(msg.text().slice(0,250))});
 page.on('pageerror',e=>console.log(String(e).slice(0,400)));
 await page.goto(url+query);await page.waitForFunction(()=>window.lab);
 return page;
 };
 if(mode.startsWith('net')){
 const pages=await Promise.all([open(mode==='netG'?'?godot':''),open(mode==='netG'?'?godot':'')]);
 for(const p of pages)await p.waitForFunction(()=>window.state?.players.length===2);
 let p=pages[0];console.log('start',await p.evaluate(()=>state));
 await p.mouse.click(480,390);await p.waitForTimeout(600);
 console.log('clicked',await p.evaluate(()=>state));
 for(const cmd of ['1.5 2','-1.5 0','2.5 4','inspect']){
   await p.evaluate(c=>walk(c),cmd);
   await p.waitForTimeout(cmd==='-1.5 0'?3200:cmd==='2.5 4'?4500:500);
   const peers=await Promise.all(pages.map(t=>t.evaluate(()=>state)));
   console.log(cmd,JSON.stringify(peers));
   if(!peers[0].note.startsWith(cmd==='inspect'?'Clerk':cmd==='1.5 2'?'Blocked':'Arrived')||
      JSON.stringify(peers[0].players)!==JSON.stringify(peers[1].players))throw Error('network regression');
 }
 await p.screenshot({path:'.work/'+mode+'.png'});
 }else{
 const p=await open('?study');
 const call=(method,...args)=>p.evaluate(([m,a])=>lab[m](...a),[method,args]);
 const snap=async id=>{let img=await p.evaluate(()=>document.querySelector('canvas').toDataURL());fs.writeFileSync('.work/'+id+'.png',Buffer.from(img.split(',')[1],'base64'))};
 const save=async id=>fs.writeFileSync('.work/'+id+'.glb',Buffer.from(await call('exportAsset',id)));
 console.log(await p.evaluate(()=>lab.base));
 if(mode==='generate'){
 await call('isolate','custom',12,.38);await snap('initial');await save('frame');
 }
 const rev=await call('revise');console.log('revision',rev);
 const blocked=(boxes,x,z)=>boxes.some(([a,b,c,d])=>x>=a-.34&&x<=c+.34&&z>=b-.34&&z<=d+.34);
 if(!rev.protectedFrame||!blocked(rev.old,-1.5,2)||blocked(rev.old,1.5,2)||
    !blocked(rev.newWalls,1.5,2)||blocked(rev.newWalls,-1.5,2)||!blocked(rev.newWalls,0,2))throw Error("regression");
 fs.writeFileSync('.work/barriers.csv',rev.newWalls.map(a=>a.join(',')).join('\n')+'\n-4.8,2.4,-3.2,3.6\n.65,0,2.25,1.2\n');
 if(mode==='generate'){
 for(const enabled of [true,false]){console.log('batch',enabled,await call('toggle',enabled));await snap('batch'+enabled)}
 fs.writeFileSync('.work/instances.bin',Buffer.from(new Float32Array(await call('instances')).buffer));
 for(let id of ['shelter','site','pier','pallet','terrain','foliage','blade'])await save(id);
 for(let id of ['frame0','frame1','custom','store','carter','cargo','pier','packed','world']){
  if(['carter','store','frame0','frame1'].includes(id)&&!fs.existsSync('.work/'+id+'.glb'))continue;
  for(let [ix,d,a] of [[0,7.5,.32],[1,12,-.72],[2,3,2.48],[3,12,.38]]){
   let data=await call('isolate',id,d,a);if(ix===0)console.log(id,data);
   await snap(id+ix);
  }
 }
 for(let [key,x,z,d,a] of [['high',0,2,23,.61],['down',4,86,13,1.13],['arrival',-80,12,12,-1.57],['manual',7,40,25,.55]]){
   await call('zoomSite',x,z,d,a);await snap(key);
 }
 }else {
 const session=await browser.newBrowserCDPSession();
 const costs=async()=> (await session.send("SystemInfo.getProcessInfo")).processInfo.reduce((acc,p)=>acc+p.cpuTime,0);
 for(let v of [[0,true,2],[2800,true,2],[2800,false,2],[28000,true,2],[2800,true,32],[2800,true,2,true],[2800,true,2]]){
  let before=await costs(),start=Date.now();
  const data=await call('bench',...v);
  console.log('benchmark',JSON.stringify({...data,elapsed:Date.now()-start,cpu:(await costs())-before}));
 }
 }
 }
 }finally{await browser.close();server.close()}
}
