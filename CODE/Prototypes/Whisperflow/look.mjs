import {chromium} from 'playwright-core';
const b=await chromium.launch({channel:'msedge',args:['--enable-gpu']});
try{
const p=await b.newPage({viewport:{width:1280,height:720}});
p.on('pageerror',e=>console.error(e.stack));p.on('console',m=>{if(m.type()!=='info')console.log(m.text().slice(0,650))});
await p.goto('http://127.0.0.1:4186/?review');await p.waitForFunction(()=>window.ready,null,{timeout:45000});
let [name,...views]=process.argv.slice(2);
console.log(await p.evaluate(()=>{lab.freeze=true;return [performance.now(),lab.r.info.render,lab.r.info.memory,lab.poi.map(([,x,z])=>lab.legal(x,z))]}));
for(let i of views){
 await p.evaluate(i=>{if(i==='wide')lab.overview();else if(i.startsWith('E')){lab.visit(+i.slice(1));lab.shot(lab.inspectViews[+i.slice(1)])}else if(i.startsWith('['))lab.shot(JSON.parse(i));else lab.visit(+i);lab.frame(1.3,0);lab.frame(1.3,0)},i);
 await p.screenshot({path:'.work/'+name+i+'.jpg',quality:93})
}
}finally{await b.close()}
