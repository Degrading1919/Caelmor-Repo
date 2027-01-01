// Compatibility gate only. Every production feature stays enabled.
import {writeFile} from 'node:fs/promises';
import {launch, URL, RUN, cookie} from '../harness.mjs';
import {workPath} from './pack.mjs';
import {replace} from './capture.mjs';

const out = workPath(process.argv[2] || '.work/renderer-gate.json');
const subject = process.env.ID || '0000000000000000000000000000b047';
const rows = [];
for (const [api,infoAdapter] of [['webgpu',false],['webgpu-gl',false],['webgpu',true],['webgpu-gl',true]]) {
 const browser=await launch({gpu:'high-performance'});
 try {
  const context=await browser.newContext({viewport:{width:1280,height:720}});
  await context.addCookies([{name:'lowmark',value:cookie(subject),domain:'127.0.0.1',path:'/',httpOnly:true,sameSite:'Strict'}]);
  await context.route('**/core/app.js', async route=>{
   const response=await route.fetch();
   let body=await response.text();
   body='import {WebGPURenderer} from "/node_modules/three/build/three.webgpu.js";\n'+replace(body,
    'const r = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: review, powerPreference: q.has(\'eco\') ? \'low-power\' : \'high-performance\'});',
    `const r = new WebGPURenderer({antialias:true,forceWebGL:${api==='webgpu-gl'}});\nawait r.init();\n${infoAdapter ? 'r.info.programs ??= [];' : ''}\nglobalThis.backendProbe = r.backend.isWebGPUBackend ? 'WebGPU' : 'WebGL';`);
   await route.fulfill({response,body});
  });
  const page=await context.newPage();
  const errors=[],warnings=[];
  let signal;
  const failed=new Promise(r => {signal=r});
  page.on('pageerror',e=>{if(errors.length<4) errors.push(e.stack?.split('\n').slice(0,4).join('\n') || e.message);signal()});
  page.on('console',m=>{if (['error','warning'].includes(m.type()) && warnings.length<16) warnings.push(m.text().split('\n')[0])});
  await page.goto(URL+'?auto');
  await Promise.race([failed,page.waitForFunction(()=>window.ready,null,{timeout:12000}).catch(()=>{})]);
  const state=await page.evaluate(()=>({backend:globalThis.backendProbe||null,ready: Boolean(window.ready),frames:window.lab?.stats?.frames||0}));
  rows.push({api,infoAdapter,...state,errors,warnings,testOnly:RUN});
 } finally{await browser.close()}
}
await writeFile(out,JSON.stringify(rows,null,2));
console.log(JSON.stringify(rows));
