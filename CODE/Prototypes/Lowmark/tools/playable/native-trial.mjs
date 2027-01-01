// Verify identical positional reads, rehearsal patches, and the native archive
// reader under the same playable route used for the Node archive reader.
import assert from 'node:assert/strict';
import {spawn} from 'node:child_process';
import {createHash} from 'node:crypto';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {createInterface} from 'node:readline';
import {join} from 'node:path';
import {PORT} from '../harness.mjs';
import {distribution} from '../runtime-probe.mjs';
import {gateway} from './gateway.mjs';
import {openPack, workPath} from './pack.mjs';

const [exe, outArg = '.work/native-playable'] = process.argv.slice(2);
if (!exe) throw new Error('Supply the compiled native archive reader');
const out=workPath(outArg), index='.work/installed/compiled-raw.json';
await mkdir(out,{recursive:true});
const sha = b=>createHash('sha256').update(b).digest('hex');

async function native(path, fn) {
 const process=spawn(exe,[workPath(path)],{stdio:['ignore','pipe','inherit'],windowsHide:true});
 const closed=new Promise(resolve=>process.once('close',resolve));
 try {
  const url=await new Promise((resolve,reject)=>{
   const time=setTimeout(()=>reject(new Error('Native reader did not start')),9000);
   const lines=createInterface({input:process.stdout});
   lines.once('line',line=>{clearTimeout(time);lines.close();resolve(line.trim())});
   process.once('error',error=>{clearTimeout(time);reject(error)});
   process.once('exit',code=>{clearTimeout(time);reject(new Error(`Native reader exited (${code})`))});
  });
  assert(/^http:\/\/127\.0\.0\.1:\d+$/.test(url),url);
  return await fn(url);
 } finally {process.kill(); await closed}
}

const base=await openPack('.work/installed/compiled.json'), patch=await openPack('.work/installed/compiled-patch.json');
const changed=Object.keys(base.index.entries).filter(key=>base.index.entries[key].hash!==patch.index.entries[key]?.hash);
assert.deepEqual(changed,['/locations/greyharrow/town.js']);
for(const key of Object.keys(base.index.entries)) if(!changed.includes(key)) assert.deepEqual(base.index.entries[key],patch.index.entries[key]);
const revision={changed, unchanged:patch.index.totals.reused, patchBytes:patch.index.totals.updateBytes, indexBytes:(await readFile('.work/installed/compiled-patch.json')).length};
const raw=await openPack(index);
const keys=Object.keys(raw.index.entries).filter(key=>key.endsWith('.bin')&&raw.index.entries[key].size>=128*1024);
const probes=[];
for(let i=0;i<96;i++){
 const key=keys[(i*119)%keys.length], size=raw.index.entries[key].size;
 const begin=(i*221311+8191)%(size-65536), end=begin+65535;
 probes.push({key,begin,end});
}
const results=[];
async function repeat(url,reference) {
 const times=[], bodies=[];
 for(let i=0;i<probes.length;i+=4) {
  const at=performance.now();
  const chunk=await Promise.all(probes.slice(i,i+4).map(async ({key,begin,end})=>{
   const r=await fetch(url+key,{headers:{Range:`bytes=${begin}-${end}`}});
   assert.equal(r.status,206);
   const b=Buffer.from(await r.arrayBuffer());assert.equal(b.length,65536);return b;
  }));
  times.push(performance.now()-at);bodies.push(...chunk);
 }
 const digest=sha(Buffer.concat(bodies));
 if(reference) assert.equal(digest,reference);
 return {digest, batchesOfFourMs:distribution(times), bytes:bodies.length*65536};
}
await native(index,async url=>{
 const node=await gateway({hostPort:+PORT,indexPath:index});
 try {
  const canonical=await repeat(node.url,null);
  for(const [i,kind] of ['native','node','node','native'].entries()) {
   results.push({trial:i,kind,...await repeat(kind==='native'?url:node.url,canonical.digest)});
  }
 } finally {await node.close()}
});
await writeFile(join(out,'storage.json'),JSON.stringify({revision,results},null,2));
console.log(JSON.stringify({revision,results}));

if (!process.argv.includes('--only-storage')) await native('.work/installed/compiled.json',async url=>{
 const flags=process.argv.slice(4);const i=flags.indexOf('--variants');
 const p = spawn(process.execPath,['tools/playable/trial.mjs','--variants',i<0 ? 'compiled,compiled-indexed,native' : flags[i+1],'--native',url,
  '--memory','--gpu-timing','--out',out],{stdio:'inherit',windowsHide:true});
 const status=await new Promise((resolve,reject)=>{p.once('error',reject);p.once('close',resolve)});
 if(status!==0)throw new Error(`Native playable comparison returned ${status}`);
});
