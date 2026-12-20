import {chromium} from 'playwright-core';
import fs from 'node:fs';
const b=await chromium.launch({channel:'msedge',args:['--enable-gpu']});
try{
const p=await b.newPage({viewport:{width:1280,height:720}});
p.on('pageerror',e=>console.error(e.stack));p.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,650))});
await p.goto('http://127.0.0.1:4186/?review');await p.waitForFunction(()=>window.ready,null,{timeout:45000});
await p.evaluate(()=>{
 const chunks=[],stream=lab.r.domElement.captureStream(30),rec=new MediaRecorder(stream,{mimeType:'video/webm;codecs=vp8',videoBitsPerSecond:5700000});
 window.clip=new Promise(resolve=>{
 rec.ondataavailable=e=>chunks.push(e.data);
 rec.onstop=async()=>{let file=new FileReader();file.onload=()=>resolve(file.result.split(',')[1]);file.readAsDataURL(new Blob(chunks,{type:'video/webm'}))}
 });window.rec=rec;rec.start()
});
let journey=[];
const wait=n=>p.waitForTimeout(n);
async function leg(id,n,target){
 await p.evaluate(([id,target])=>{lab.visit(id);if(target)lab.go(...target)},[id,target]);
 await wait(n);let end=await p.evaluate(()=>lab.player.position.toArray());
 journey.push({id,target,end})
}
await wait(1900);
// One unbroken walk from the cart rail to the slate, then turn to check the water.
await leg(1,2300,[-4.64,-5.8]);
await p.evaluate(()=>lab.go(-.26,-5.2));await wait(1850);await p.keyboard.press('e');await wait(1580);if(!await p.evaluate(()=>document.getElementById('info').innerText.toLowerCase().includes('chalk')))throw Error('counter did not focus slate');await p.keyboard.press('e');
await p.keyboard.down('r');await wait(1670);await p.keyboard.up('r');
await p.evaluate(()=>lab.go(-2.55,-3.28));await wait(2050);
await leg(2,1670,[11,-10.62]);
await leg(3,1200);await p.keyboard.press('e');await wait(1680);
await leg(4,1470,[4,6.56]);
await leg(5,2000);
await leg(8,1120);await p.keyboard.press('e');await wait(1240);
await leg(9,850);await p.keyboard.press('e');await wait(1440);
await p.evaluate(()=>{lab.visit(0);lab.overview()});await wait(1650);
let data=await p.evaluate(()=>{rec.stop();return clip});fs.writeFileSync('Walk.webm',Buffer.from(data,'base64'));
console.log(JSON.stringify(journey));
}finally{await b.close()}
