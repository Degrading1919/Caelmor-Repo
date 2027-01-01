// Run against a fresh test process for each carrier. No application relay.
import {spawn} from 'node:child_process';
import {randomUUID} from 'node:crypto';
import {once} from 'node:events';
import {readFile,writeFile,mkdir} from 'node:fs/promises';
import {createInterface} from 'node:readline';
import {resolve} from 'node:path';
import assert from 'node:assert/strict';
const sdk=process.env.LAB_DOTNET || 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk/dotnet.exe';
const env={...process.env,TRIAL_RUN:'test',LOWMARK_PORT:'47503',LOWMARK_BIND:'127.0.0.1'};
const onlyVerify=process.argv.includes('--verify');
const out=onlyVerify?'.work/field-verify':'.work/field-results';
await mkdir(out,{recursive:true});
const id=env.ID=randomUUID().replaceAll('-','');
const host=kind=>resolve('.work',kind==='stock'?'bin':'field-host','LowmarkHost.dll');
async function run(file,args,options={}) {
 const proc=spawn(file,args,{env,windowsHide:true,...options});
 let log='';
 proc.stdout.on('data',b=>log+=b);
 proc.stderr.pipe(process.stderr);
 assert.equal((await once(proc,'exit'))[0],0);
 return log.trim().split(/\r?\n/).at(-1);
}
await run(sdk,[host('stock'),'seed',id]);
const report=[];
for(const kind of onlyVerify?['verify']:['stock','fields','fields','stock','verify']) {
 const check=kind==='verify';
 const opts={...env,VERIFY_FIELDS:check?'1':'0'};
 const spread=JSON.parse(await run(sdk,[host(kind),'spread',check?'12':'96'],{env:opts}));
 const proc=spawn(sdk,[host(kind)],{env:opts,windowsHide:true});
 proc.stderr.pipe(process.stderr);
 const closed=once(proc,'exit');
 const lines=createInterface({input:proc.stdout});
 const samples=[];
 const ready=new Promise(resolve=>{
  lines.on('line',line=>{
   if(line.startsWith('http://'))resolve();
   if(line.startsWith('{'))samples.push(JSON.parse(line));
  });
 });
 try {
  await Promise.race([ready,closed.then(()=>{throw Error('Host exited early')})]);
  const directory=out+'/'+report.length;
  await run(process.execPath,['tools/playable/net-trial.mjs','--index','.work/installed/shore.json',
   '--modes','direct','--direct-only','--players',check?'12':'72','--seconds',check?'9':'22',
   '--allow-pressure','--down','85000','--rtt','120','--out',directory]);
  const [live]=JSON.parse(await readFile(directory+'/network.json','utf8'));
  if(kind!=='stock')assert(live.full && live.partial);
  assert.equal(live.rejoined,live.options.n/6);
  if(kind!=='stock') {
   assert.equal(live.ready,live.options.n);
   assert.equal(live.errors+live.unexpectedCloses,0);
  }
  report.push({kind,spread,samples,live});
  await writeFile(out+'/report.json',JSON.stringify(report,null,2));
  console.log(kind,spread.metrics.p99,spread.metrics.outbound,live.delivery.tcpDown,live.ackMs.p99);
 } finally {
  proc.kill();
  await closed;
 }
}
