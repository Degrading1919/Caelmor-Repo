import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {WebSocket} from 'ws';
import {gateway} from './gateway.mjs';
import {workPath} from './pack.mjs';
import {decoder} from './wire.mjs';
import {PORT, RUN, cookie, launch, renderer, settle, sleep, walk} from '../harness.mjs';
import {distribution, installTraversalProbe, readBrowserMemory} from '../runtime-probe.mjs';

const args = process.argv.slice(2);
const opt = (name, value) => {const i = args.indexOf(name); return i >= 0 ? args[i+1] : value};
if (!['bench','test'].includes(RUN)) throw new Error('The fixture requires a disposable bench authority');
const out = workPath(opt('--out', '.work/playable-trials'));
const [width, height] = opt('--size','1920x1080').split('x').map(Number);
const gpu = opt('--gpu','low-power');
const layout = JSON.parse(await readFile('.work/world.json','utf8'));
const grey = layout.locations.find(l => l.id === 'greyharrow');
const source = process.env.ID || '0000000000000000000000000000b047';
const variants = opt('--variants','stock,procedural,shore,compiled,compiled-raw').split(',');
if(variants.includes('native')&&!opt('--native'))throw new Error('Supply the running native archive URL');
const installed = opt('--installed','.work/installed');
const fields=args.includes('--fields');
const crowdCount = Number(opt('--crowd',0));
const template = JSON.parse(await readFile(`.work/${RUN}/${source}.save`, 'utf8'));
const modes = [];
const plan = JSON.parse(await readFile('.work/installed-capture/scene.json', 'utf8'));
const sourceNames = plan.entries.map(e => e.name);
await mkdir(out, {recursive: true});

function at(u, v) {
 const f = grey.frame, a = f.angle;
 return [f.origin[0] + u * Math.cos(a) - v * Math.sin(a), f.origin[1] + u * Math.sin(a) + v * Math.cos(a)];
}

async function fixture(position) {
 const owner = randomUUID(), id = owner.replaceAll('-', '');
 const [x, z] = position;
 // A location fixture from a legitimate seeded quest state. The real host
 // validates ownership, quest state and legal placement on every connect.
 await writeFile(`.work/${RUN}/${id}.save`, JSON.stringify({...template, owner, x, z}), {flag: 'wx'});
 return id;
}

async function crowd(gw) {
 const peers=[];
 let tick=0;
 try {
  for(let i=0;i<crowdCount;i++) {
   const angle=i*Math.PI*2/Math.max(crowdCount,1), radius=3+i%8;
   const id=await fixture(at(Math.cos(angle)*radius,22+Math.sin(angle)*radius));
   const reader=decoder(gw.catalogue);
   const ws=new WebSocket(gw.url.replace('http:','ws:')+`/live?known=${gw.catalogue?.hash || ''}`,
    {origin:gw.url,headers:{Cookie:'lowmark='+cookie(id)}});
   const record={ws,ready:false,angle,radius,n:0};peers.push(record);
   ws.on('error',()=>{record.ready=false});
   ws.on('close',()=>{record.ready=false});
   ws.on('message',buffer=>{const f=reader(buffer.toString());if(f.me!==undefined)record.ready=true});
   await sleep(14);
  }
  for(let i=0;i<120 && !peers.every(p=>p.ready);i++)await sleep(80);
  assert(peers.every(p=>p.ready),'Not all market sockets reached authoritative play');
  const timer=setInterval(()=>{
   tick++;
   for(const [i,p] of peers.entries())if((tick+i)%5===0 && p.ws.readyState===WebSocket.OPEN){
    const a=p.angle+tick*.035;
    const [x,z]=at(Math.cos(a)*p.radius,22+Math.sin(a)*p.radius);
    p.ws.send(JSON.stringify({n:++p.n,op:'move',key:'',x,z}));
   }
  },300);
  return {get ready(){return peers.filter(p=>p.ready).length},close(){clearInterval(timer);for(const p of peers)p.ws.terminate()}};
 } catch(e){for(const p of peers)p.ws.terminate();throw e}
}

function beginProbe() {
 let prev;
 const frames = [];
 const start = performance.now();
 const p = {start, frames, run: true, residentAt: null};
 globalThis.playableProbe = p;
 const step = now => {
  if (!p.run) return;
  if (prev !== undefined) frames.push(now - prev);
  if (p.residentAt === null && window.lab?.stats?.places?.greyharrow === 'resident') p.residentAt = performance.now() - start;
  prev = now;
  requestAnimationFrame(step);
 };
 requestAnimationFrame(step);
}

async function geometryProof({names, logical}) {
 const L = window.lab, rows = [];
 for (const name of names) {
  const group = L.scene.getObjectByName(name);
  if (!group) throw new Error('Missing visual proof object ' + name);
  const meshes = [];
  group.traverse(o => {if (o.isMesh) meshes.push(o)});
  for (const m of meshes) {
   const g = m.geometry, a = Object.entries(g.attributes);
   if (g.index && !logical) a.push(['index', g.index]);
   const data = [];
   for (const [key, attr] of a) {
    let bytes = new Uint8Array(attr.array.buffer, attr.array.byteOffset, attr.array.byteLength);
    if (logical && g.index) {
     const stride=attr.array.BYTES_PER_ELEMENT*attr.itemSize;
     const expanded=new Uint8Array(g.index.count*stride);
     for(let i=0;i<g.index.count;i++) {const j=g.index.array[i]*stride;expanded.set(bytes.subarray(j,j+stride),i*stride)}
     bytes=expanded;
    }
    const hash = [...new Uint8Array(await crypto.subtle.digest('SHA-256', bytes))].map(x => x.toString(16).padStart(2,'0')).join('');
    data.push([key, hash]);
   }
   rows.push({name: m.name, material: m.material.name, castShadow: m.castShadow, receiveShadow: m.receiveShadow,
    layer: m.layers.mask, matrix: m.matrix.elements, drawOrder: m.renderOrder, data});
  }
 }
 return rows;
}

for (const [i, variant] of variants.entries()) {
 const pack = variant !== 'stock';
 const indexPath = pack ? join(installed, `${variant === 'native' ? 'compiled' : variant}.json`) : undefined;
 const gw = await gateway({hostPort: Number(PORT), indexPath, nativeUrl: variant === 'native' ? opt('--native') : undefined,
  wire: pack && !fields ? 'delta' : 'plain', verify: true});
 const browser = await launch({gpu, extra: ['--disable-gpu-vsync','--disable-frame-rate-limit']});
 let population;
 try {
  if (crowdCount) population=await crowd(gw);
  const context = await browser.newContext({viewport: {width,height}, deviceScaleFactor: 1});
  const id = await fixture(grey.points.bw_tamsin);
  await context.addCookies([{name:'lowmark', value:cookie(id), domain:'127.0.0.1', path:'/', httpOnly:true, sameSite:'Strict'}]);
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', e => {errors.push(String(e)); console.error(String(e))});
  page.on('console', m => {if (m.type() === 'error') errors.push(m.text())});
  await page.addInitScript(beginProbe);
  await page.goto(gw.url + '/?auto' + (args.includes('--glb') ? '&body=glb' : ''));
  await page.waitForFunction(() => window.lab?.live.state.me.ready && window.lab.live.journal && window.lab.stats.places.greyharrow === 'resident', null, {timeout:75000});
  const cold = await page.evaluate(() => {
   const p = window.playableProbe;
   p.run = false;
   return {residentMs: p.residentAt ?? performance.now() - p.start, frames: p.frames, residency: window.lab.res.log,
    scene: globalThis.installedScene?.counts, worstSliceMs: window.lab.res.stats.worstSliceMs};
  });
  const memory = args.includes('--memory') ? await browser.newBrowserCDPSession() : null;
  const startProcess = memory ? await readBrowserMemory(memory) : null;
  const before = await page.evaluate(() => {
   const L = window.lab;
   return {x: L.live.state.me.x, z: L.live.state.me.z, stages: L.live.journal.stages, before: L.live.journal.flags};
  });
  const [tx,tz] = grey.points.bw_tamsin;
  assert(Math.hypot(before.x - tx, before.z - tz) < 3, 'Invalid playable fixture position');
  await page.evaluate(() => window.lab.live.send('act', 'BW_start', 0, 0));
  await page.waitForFunction(() => window.lab.live.journal.flags.includes('BW_started'), null, {timeout:12000});
  if(args.includes('--gpu-timing')) await page.evaluate(installTraversalProbe,{policy:'stock',gpuTiming:true});
  await page.evaluate(()=>{window.lab.trace=[]});
  const finishCosts=args.includes('--costs')?await (await import('./costs.mjs')).costs(page,args.includes('--driver')):null;
  await page.evaluate(beginProbe);
  await walk(page, ...at(0,22), 120000);
  const walked = await page.evaluate(() => {
   const L = window.lab, p = globalThis.playableProbe;
   p.run = false;
   return {where: [L.live.state.me.x,L.live.state.me.z], stage: L.live.journal.stages,
    started: L.live.journal.flags.includes('BW_started'), frames: p.frames, peers: L.live.state.peers.length,
    importedAvatar: L.player.userData.body?.name || null,
    trace:L.trace.splice(0), fieldViews:globalThis.fieldFrames, pass: L.r.rangePass?.stats, profile: window.__readTraversalProbe?.()};
  });
  if(finishCosts)walked.costs=await finishCosts();
  if(population)assert.equal(population.ready,crowdCount);
  if(crowdCount)assert(walked.peers>=Math.floor(crowdCount*.65),'The market did not receive its representative peer population');
  if(args.includes('--glb'))assert(walked.importedAvatar,'The imported player rig did not load');
  const geometry = await page.evaluate(geometryProof, {names:sourceNames,logical:variants.includes('compiled-indexed')});
  await page.evaluate(([x,z]) => window.lab.shot([x,2,z,22,.6 - Math.PI/4,24,50]), at(0,22));
  await settle(page, 1000);
  await page.screenshot({path: join(out, `${i}-${variant}.jpg`), quality: 93});
  const compare = () => page.evaluate(async () => {
   if (!globalThis.renderTrial) return;
   const {draw,pass}=renderTrial, {r,scene,cam}=window.lab;
   const gl=r.getContext(), width=gl.drawingBufferWidth, height=gl.drawingBufferHeight;
   function snapshot(active) {
    pass.active=active;
    scene.traverse(o=>o.selectPalette?.(active));
    r.shadowMap.needsUpdate=true;
    r.info.reset();
    draw(scene,cam);
    const bytes=new Uint8Array(width*height*4);
    gl.readPixels(0,0,width,height,gl.RGBA,gl.UNSIGNED_BYTE,bytes);
    return {bytes,triangles:r.info.render.triangles,calls:r.info.render.calls};
   }
   const a=snapshot(false);
   if(r.present) pass.capture=true;
   const b=snapshot(true);
   if(r.present) b.bytes=await pass.read();
   let changed=0,max=0,total=0;
   for(let i=0;i<a.bytes.length;i++) {
    const d=Math.abs(a.bytes[i]-b.bytes[i]);
    if(d) changed++;
    max=Math.max(max,d);total+=d;
   }
   let rigs=0,shared=0;
   scene.traverse(o=>{if(o.userData.paletteCount)rigs++;if(o.selectPalette)shared++});
   return {rigs,shared,changed,max,mean:total/a.bytes.length,triangles:[a.triangles,b.triangles],calls:[a.calls,b.calls],error:gl.getError()};
  });
  const parity=await compare();
  const views=[], blocks=[];
  if (args.includes('--paired')) {
   assert(parity && !variant.includes('gpu'));
   for(const angle of [1.3,3.4,5.6]) {
    await page.evaluate(([x,z,a])=>window.lab.shot([x,2,z,22,a,24,50]),[...at(0,22),angle]);
    await settle(page,350);
    views.push(await compare());
   }
   for(const enabled of [false,true,true,false,true,false,false,true]) {
    const samples=await page.evaluate(async enabled=>{
     const {r}=window.lab;
     r.rangePass.active=enabled;
     window.lab.scene.traverse(o=>o.selectPalette?.(enabled));
     const next=()=>new Promise(ok=>requestAnimationFrame(ok));
     for(let i=0;i<16;i++)await next();
     const render=r.render, cpu=[],frames=[];
     let work=0;
     r.render=function(...args) {
      const start=performance.now();
      render.apply(this,args);
      work+=performance.now()-start;
     };
     try {
      let last=await next();
      for(let i=0;i<120;i++) {
       work=0;
       const now=await next();
       frames.push(now-last);cpu.push(work);last=now;
      }
     } finally {r.render=render}
     return {frames,cpu};
    },enabled);
    blocks.push({enabled,frames:distribution(samples.frames),submission:distribution(samples.cpu)});
   }
  }
  const endProcess = memory ? await readBrowserMemory(memory) : null;
  if (errors.length) throw new Error(errors.join('\n'));
  if (variant.startsWith('compiled') || variant === 'native') assert(cold.scene?.shore === 1 && cold.scene?.town === 1, 'Compiled hydration did not run');
  if (variant === 'shore') assert(cold.scene?.shore === 1 && cold.scene?.town === 0, 'Shore hydration did not run');
  if (pack) assert(gw.stats.authorityAssetRequests === 0 && gw.stats.installedBytes > 0 && gw.stats.catalogueRefs === (fields ? 0 : 1 + crowdCount));
  if(fields)assert(walked.fieldViews>1,'No authority field updates');
  if (modes.length) assert.deepEqual(geometry, modes[0].geometry, 'Playable scene geometry or presentation flags differed');
  const {frames: cFrames, ...c} = cold;
  const {frames: wFrames, profile, trace, ...w} = walked;
  w.cpuSlices=[1,2,3,4,5,6].map(index=>distribution(trace.map(row=>row[index])));
  w.frameMeanMs=wFrames.reduce((sum,x)=>sum+x,0)/wFrames.length;
  w.over=[16.67,33.33,100].map(limit=>wFrames.filter(ms=>ms>limit).length);
  if (profile) w.gpu={timing:distribution(profile.gpu),supported:profile.gpuTimerSupported,rejected:profile.gpuDropped,remaining:profile.gpuUnresolved,renderSubmissions:profile.submittedRenderCalls};
  const row = {variant, parity, views, blocks, gpu: await renderer(page), width, height, geometry, cold: {...c, frames: distribution(cFrames)},
   walk: {...w, frames: distribution(wFrames)}, verifiedQuest: walked.started, startProcess, endProcess, net: {...gw.stats}};
  modes.push(row);
  await writeFile(join(out,'playable.json'), JSON.stringify(modes,null,2));
  console.log(JSON.stringify({variant, resident: c.residentMs, cold: row.cold.frames, walk: row.walk.frames, scene: c.scene, quest: true,
   pass:w.pass, parity, wire: row.net.encodedGameBytes, fromAuthority: row.net.authorityAssetBytes, installed: row.net.installedBytes}));
 } finally {population?.close();await browser.close(); await gw.close()}
}
