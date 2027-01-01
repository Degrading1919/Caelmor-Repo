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
const native=process.argv.includes('--native');
const matrix=native || process.argv.includes('--matrix');
const onlyVerify=process.argv.includes('--verify');
const out=native?'.work/native-fields':matrix?'.work/unified':onlyVerify?'.work/field-verify':'.work/field-results';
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
const cases=native?['early','keyed','keyed','early','verify']:matrix?['stock','fields','keyed','early','early','keyed','verify']:onlyVerify?['verify']:['stock','fields','fields','stock','verify'];
for(const kind of cases) {
 const wire=native || !matrix?'direct':kind==='fields'?'deflate-context':'delta-deflate-context';
 const check=kind==='verify';
 const opts={...env,NATIVE_CARRIER:native?'1':'0',KEYED_NEAR:native && kind!=='early'?'1':'0',
  EARLY_SKILLS:native || matrix && ['early','verify'].includes(kind)?'1':'0',VERIFY_FIELDS:check?'1':'0'};
 const spread=matrix?null:JSON.parse(await run(sdk,[host(kind),'spread',check?'12':'96'],{env:opts}));
 const proc=spawn(sdk,[host(kind)],{env:opts,windowsHide:true});
 proc.stderr.pipe(process.stderr);
 const closed=once(proc,'exit');
 const lines=createInterface({input:proc.stdout});
 const samples=[],projection=[];
 const ready=new Promise(resolve=>{
  lines.on('line',line=>{
   if(line.startsWith('http://'))resolve();
   if(line.startsWith('projection '))projection.push(line.split(' ').slice(1).map(Number));
   if(line.startsWith('{'))samples.push(JSON.parse(line));
  });
 });
 try {
  await Promise.race([ready,closed.then(()=>{throw Error('Host exited early')})]);
  const directory=out+'/'+report.length;
  await run(process.execPath,['tools/playable/net-trial.mjs','--index','.work/installed/shore.json',
   '--modes',wire,matrix?'--matrix':'--direct-only','--players',check?'12':matrix?'48':'72','--seconds',check?'10':matrix?'16':'22',
   '--allow-pressure','--down',matrix?'22000':'85000','--rtt','120','--out',directory]);
  const [live]=JSON.parse(await readFile(directory+'/network.json','utf8'));
  if(kind!=='stock')assert(live.full && live.partial);
  assert.equal(live.rejoined,live.options.n/6);
  if(kind!=='stock') {
   assert.equal(live.ready,live.options.n);
   assert.equal(live.errors+live.unexpectedCloses,0);
  }
  if(native) {
   assert.equal(live.catalogues,live.joined+live.rejoined);
   if(kind!=='early')assert(live.references>0);
  }
  if(matrix && opts.EARLY_SKILLS==='1' && !check)assert(projection.at(-1)?.[1]>0);
  if(matrix && !native && kind!=='fields')assert.equal(live.stats.catalogueRefs,live.joined+live.rejoined);
  report.push({kind,spread,samples,projection,live});
  await writeFile(out+'/report.json',JSON.stringify(report,null,2));
  console.log(kind,samples.at(-1)?.p99,live.stats.viewDeltas,live.delivery.tcpDown,live.ackMs.p99);
 } finally {
  proc.kill();
  await closed;
 }
}
