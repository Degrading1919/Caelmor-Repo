import {distribution} from '../runtime-probe.mjs';

// Diagnostic runs only. Coarse browser clocks make single-call readings noisy.
// Aggregate per animation frame and retain the largest gaps with their work.
export async function costs(page,driver) {
 const session=await page.context().newCDPSession(page);
 const gc=[];
 session.on('Tracing.dataCollected',({value})=>{
  for(const e of value)if(['MajorGC','MinorGC'].includes(e.name) && e.ph==='X')gc.push([e.name,e.dur/1000,e.ts/1000,e.pid]);
 });
 await session.send('Tracing.start',{categories:'devtools.timeline,v8',transferMode:'ReportEvents'});
 await page.evaluate(async driver=>{
  const T=await import('/node_modules/three/build/three.module.js');
  const {r}=window.lab;
  const rows=[],restore=[];
  const reuse={actions:0,exact:0,hz30:0,frames:0};
  const exact=new Set(),quantized=new Set();
  let frame,previous,active=true,inShadow=false;
  function hook(target,key,wrapper){
   const original=target[key];
   target[key]=wrapper(original);
   restore.push(()=>target[key]=original);
  }
  function reset(){
   frame={mix:0,bones:0,render:0,shadow:0,skinned:0,mixers:0,palettes:0,rigDraws:0,updates:0};
  }
  reset();
  function tick(now){
   if(!active)return;
   if(previous!==undefined)rows.push({...frame,gap:now-previous});
   if(frame.mixers>=80 && rows.length%15===0) {
    exact.clear();quantized.clear();
    const seen=new Set();
    window.lab.scene.traverse(o=>{
     const mixer=o.userData.body?.mixer;
     if(!mixer || seen.has(mixer))return;
     seen.add(mixer);
     for(const a of mixer._actions)if(a.getEffectiveWeight()>0){
      const key=a.getClip().uuid+'/';
      exact.add(key+a.time);
      quantized.add(key+Math.round(a.time*30));
      reuse.actions++;
     }
    });
    reuse.frames++;reuse.exact+=exact.size;reuse.hz30+=quantized.size;
   }
   previous=now;
   reset();
   requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
  function timed(target,key,metric,counter){
   hook(target,key,original=>function(...args){
    const start=performance.now();
    const result=original.apply(this,args);
    frame[metric]+=performance.now()-start;
    if(counter)frame[counter]++;
    return result;
   });
  }
  const stalls=[];
  if(driver) {
   const gl=r.getContext();
   for(const key of ['getProgramParameter','getShaderParameter','linkProgram','compileShader','getUniformLocation',
    'bufferData','bufferSubData','texImage2D','texSubImage2D','useProgram','drawArrays','drawElements',
    'drawElementsInstanced','drawArraysInstanced','checkFramebufferStatus','getParameter','getError','clear']){
    hook(gl,key,original=>function(...args){
     const at=performance.now();
     const value=original.apply(this,args);
     const ms=performance.now()-at;
     if(ms>=4 && stalls.length<100)stalls.push({key,ms,inShadow,frame:rows.length});
     return value;
    });
   }
  }
  timed(T.AnimationMixer.prototype,'update','mix','mixers');
  timed(T.Skeleton.prototype,'update','bones','palettes');
  timed(r,'render','render');
  hook(r.shadowMap,'render',original=>function(...args){
   const start=performance.now();
   inShadow=true;
   if(this.needsUpdate)frame.updates++;
   original.apply(this,args);
   inShadow=false;
   frame.shadow+=performance.now()-start;
  });
  hook(r,'renderBufferDirect',original=>function(camera,scene,g,m,o,group){
   if(!o.isSkinnedMesh || inShadow)return original.call(this,camera,scene,g,m,o,group);
   frame.rigDraws++;
   const start=performance.now();
   original.call(this,camera,scene,g,m,o,group);
   frame.skinned+=performance.now()-start;
  });
  window.finishCosts=()=>{
   active=false;
   restore.forEach(fn=>fn());
   return {rows,reuse,stalls};
  };
 },driver);
 return async()=>{
  const {rows,reuse,stalls}=await page.evaluate(()=>window.finishCosts());
  const done=new Promise(resolve=>session.once('Tracing.tracingComplete',resolve));
  await session.send('Tracing.end');
  await done;
  await session.detach();
  const summarize=group=>group.length && Object.fromEntries(Object.keys(rows[0]).map(k=>[k,distribution(group.map(r=>r[k]))]));
  const crowded=rows.filter(r=>r.mixers>=80);
  return {reuse,stalls,all:summarize(rows),crowded:summarize(crowded),refresh:summarize(crowded.filter(r=>r.updates)),
   cached:summarize(crowded.filter(r=>!r.updates)),worst:rows.sort((a,b)=>b.gap-a.gap).slice(0,10),
   gc:distribution(gc.map(e=>e[1])),major:gc.filter(e=>e[0]==='MajorGC').length};
 };
}
