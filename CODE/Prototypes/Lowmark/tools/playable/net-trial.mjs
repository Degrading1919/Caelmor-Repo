// Real authority and WebSockets in both directions. The TCP proxy paces the
// framed bytes, after any negotiated compression, with bounded buffering.
import assert from 'node:assert/strict';
import {createHash, randomUUID} from 'node:crypto';
import {createServer, connect} from 'node:net';
import {mkdir, readFile, writeFile} from 'node:fs/promises';
import {join} from 'node:path';
import {WebSocket} from 'ws';
import {PORT, RUN, cookie, sleep} from '../harness.mjs';
import {distribution} from '../runtime-probe.mjs';
import {gateway} from './gateway.mjs';
import {openPack, workPath} from './pack.mjs';
import {decoder, applyFields} from './wire.mjs';

const args = process.argv.slice(2);
const opt = (k,d) => {const i = args.indexOf(k); return i < 0 ? d : args[i+1]};
const options = {n: +opt('--players',64), seconds: +opt('--seconds',36), waves: +opt('--waves',1), rtt: +opt('--rtt',120),
 jitter: +opt('--jitter',25), down: +opt('--down',45000), up: +opt('--up',12000)};
const out = workPath(opt('--out','.work/playable-net'));
const indexPath = opt('--index','.work/installed/procedural.json');
if (!['bench','test'].includes(RUN)) throw new Error('Use a disposable test authority');
await mkdir(out,{recursive:true});
const bytes = await (await openPack(indexPath)).bytes('/installed/catalogue.json');
const known = {hash:createHash('sha256').update(bytes).digest('hex'),frame:JSON.parse(bytes.toString())};
const template = JSON.parse(await readFile(`.work/${RUN}/${process.env.ID || '0000000000000000000000000000b047'}.save`,'utf8'));
const world = JSON.parse(await readFile('.work/world.json','utf8'));
const landing = world.locations.find(l => l.id === 'whisperflow');
const targets = Object.values(landing.points).filter(p => Math.hypot(p[0] - template.x,p[1] - template.z) < 27);
if (targets.length < 3) throw new Error('The socket fixture must start at the Landing');

async function newIdentity() {
 const owner = randomUUID(), id = owner.replaceAll('-','');
 await writeFile(`.work/${RUN}/${id}.save`,JSON.stringify({...template,owner}),{flag:'wx'});
 return id;
}

async function link(destination) {
 const origin = new URL(destination), sockets = new Set();
 const totals = {down:0,up:0,peakQueuedDown:0,peakQueuedUp:0,paused:0,drains:0};
 function pipe(source, sink, rate, direction) {
  const peak = direction === 'down' ? 'peakQueuedDown' : 'peakQueuedUp';
  const q = [];
  let cursor = 0, pending = 0, timer = null, blocked = false, ended = false;
  const maxQueue = 64 * 1024;
  function pump() {
   if (timer || blocked || sink.destroyed) return;
   if (!q.length) {if (ended) sink.end(); return}
   const chunk = q[0];
   const wait = chunk.due - performance.now();
   if (wait > 0) {timer = setTimeout(() => {timer = null; pump()},Math.max(1,wait)); return}
   q.shift();
   pending -= chunk.bytes.length;
   totals[direction] += chunk.bytes.length;
   blocked = !sink.write(chunk.bytes);
   if (source.isPaused() && pending < maxQueue / 2 && !blocked) source.resume();
   pump();
  }
  sink.on('drain',() => {
   totals.drains++;
   blocked = false;
   if (source.isPaused() && pending < maxQueue / 2) source.resume();
   pump();
  });
  source.on('data', bytes => {
   const random = (Math.random() - .5) * options.jitter;
   cursor = Math.max(cursor, performance.now() + Math.max(0, options.rtt/2 + random)) + bytes.length * 1000 / rate;
   pending += bytes.length;
   totals[peak] = Math.max(totals[peak],pending);
   q.push({bytes,due:cursor});
   if (pending > maxQueue) {source.pause();totals.paused++}
   pump();
  });
  source.on('end',() => {ended=true;pump()});
  for (const s of [source,sink]) s.on('close', () => {clearTimeout(timer);q.length=0});
 }
 const server = createServer(downstream => {
  const upstream = connect(Number(origin.port),'127.0.0.1');
  for (const [socket,other] of [[upstream,downstream],[downstream,upstream]]) {
   sockets.add(socket);
   socket.on('error',() => other.destroy());
   socket.on('close',() => {sockets.delete(socket);other.destroy()});
  }
  pipe(upstream,downstream,options.down,'down');
  pipe(downstream,upstream,options.up,'up');
 });
 await new Promise((ok,fail) => server.listen(0,'127.0.0.1',ok).once('error',fail));
 return {totals,url:`ws://127.0.0.1:${server.address().port}/live`,async close(){
  for(const s of sockets) s.destroy();
  await new Promise(ok => server.close(ok));
 }};
}

function attach(bot, destination, origin, stats, reference) {
 const decode = decoder(reference);
 let view;
 bot.ready=false; bot.intent=new Map(); bot.started=performance.now();
 const url = destination + (reference ? `?known=${reference.hash}` : '');
 const ws=bot.ws=new WebSocket(url,{origin,headers:{Host:new URL(origin).host,Cookie:'lowmark='+cookie(bot.id)}});
 ws.on('error',()=> {if (bot.ws===ws && !bot.closing && !bot.planned) stats.errors++});
 ws.on('close', code => {
  if (bot.ws!==ws) return;
  if (!bot.closing && !bot.planned) stats.unexpectedCloses++;
  stats.closeCodes[code]=(stats.closeCodes[code]||0)+1;
  bot.ready=false;
 });
 ws.on('message', buffer => {
  if (bot.ws!==ws) return;
  try {
   const text=buffer.toString();
   if(text.startsWith('["c",')) stats.catalogues++;
   const frame = decode(text);
   if (frame.vi || frame.vd) {
    view=applyFields(view,frame,stats);
    if (!view.journal || !view.near) throw Error('Invalid reconstructed view');
    if(frame.vi) stats.full++; else stats.partial++;
    frame.v=view;
   }
   const now=performance.now();
   stats.received += buffer.length; stats.messages++;
   if (frame.me !== undefined) {
    const next = [frame.x / 100, frame.z / 100];
    if (!bot.ready) {
     bot.ready = true;
     stats[bot.before ? 'rejoinMs' : 'joinMs'].push(now - bot.started);
     if (bot.before) {
      stats.rejoinDistances.push(Math.hypot(next[0] - bot.before[0],next[1] - bot.before[1]));
      bot.before = null;
     }
    }
    bot.at = next;
   }
   if (frame.v) stats.views++;
   for (const [n,t] of bot.intent) if (frame.a >= n) {stats.ackMs.push(now-t);bot.intent.delete(n)}
  } catch (error) {stats.errors++;console.error(error.message);ws.terminate()}
 });
}

async function until(fn, time) {
 const end = performance.now() + time;
 while (!fn() && performance.now() < end) await sleep(50);
 return fn();
}

const fresh = () => ({catalogues:0,references:0,full:0,partial:0,errors:0,unexpectedCloses:0, closeCodes:{},received:0,messages:0,views:0,joinMs:[],rejoinMs:[],rejoinDistances:[],ackMs:[]});
const report = [];
for (const mode of opt('--modes','plain,delta,deflate,delta-deflate').split(',')) {
 const direct=mode==='direct';
 const gatewayCase=direct ? {url:'http://127.0.0.1:'+PORT,stats:{failures:0,rawGameBytes:0},async close(){}} : await gateway({hostPort:+PORT,indexPath,wire:mode,verify:true});
 const proxy=await link(gatewayCase.url);
 const stats=fresh();
 const memoryStart=process.memoryUsage();
 const bots=[];
 try {
  for (let i=0;i<options.n;i++) {
   const b={id:await newIdentity(),seq:0,index:i};bots.push(b);
   attach(b,proxy.url,gatewayCase.url,stats,known);
   await sleep(26);
  }
  assert(await until(() => bots.every(b => b.ready),20000),`Cohort failed to join in ${mode}`);
  const cpuStart=process.cpuUsage();
  const atStart={...gatewayCase.stats}, counts={...proxy.totals}, measuredStart=performance.now();
  const receivedStart=stats.received;
  let connectedMs=0, observed=measuredStart;
  function observe(){const now=performance.now();connectedMs+=(now-observed)*bots.filter(b=>b.ready).length;observed=now}
  let timer, memoryTimer;
  const memorySamples=[];
  try {
   memoryTimer=setInterval(()=>{const m=process.memoryUsage();memorySamples.push({seconds:+((performance.now()-measuredStart)/1000).toFixed(2),rss:m.rss,heap:m.heapUsed,external:m.external})},2000);
   let tick=0;
   timer=setInterval(() => {
    observe();
    tick++;
    for(const b of bots) if(b.ready && !b.planned && (b.index+tick)%5===0 && b.ws.readyState===WebSocket.OPEN) {
     const [x,z]=targets[(b.index+Math.floor(tick/5))%targets.length];
     const n=++b.seq;
     b.intent.set(n,performance.now());
     b.ws.send(JSON.stringify({n,op:'move',key:'',x,z}));
    }
   },171);
   for(let wave=0;wave<options.waves;wave++) {
    const due=options.waves===1 ? options.seconds*390 : options.seconds*1000*(wave+1)/(options.waves+1);
    await sleep(Math.max(0,due-(performance.now()-measuredStart)));
    const cohort=bots.filter(b=>b.ready && (b.index+wave)%6===0);
    for(const b of cohort){b.planned=true;b.before=b.at;b.ws.terminate()}
    assert(await until(()=>cohort.every(b=>b.ws.readyState===WebSocket.CLOSED),6000),'Old client sockets did not close');
    if(!direct) assert(await until(()=>gatewayCase.stats.active<=bots.length-cohort.length,6000),'Old relay sessions did not release');
    await sleep(400);
    for(const b of cohort){b.planned=false;attach(b,proxy.url,gatewayCase.url,stats,known)}
   }
   await sleep(Math.max(0,options.seconds*1000-(performance.now()-measuredStart)));
  } finally {clearInterval(timer);clearInterval(memoryTimer)}
  observe();
  const time=(performance.now()-measuredStart)/1000, playerSeconds=connectedMs/1000;
  const ready=bots.filter(b=>b.ready).length;
  const round={mode,catalogues:stats.catalogues,references:stats.references, full:stats.full, partial:stats.partial, views:stats.views, options,time,playerSeconds,ready, errors:stats.errors,unexpectedCloses:stats.unexpectedCloses,closeCodes:stats.closeCodes,
   joined:stats.joinMs.length, joinMs:distribution(stats.joinMs), rejoined:stats.rejoinMs.length,
   rejoinMs:distribution(stats.rejoinMs), rejoinDistance:distribution(stats.rejoinDistances),ackMs:distribution(stats.ackMs),
   delivery:{applicationIn:(stats.received-receivedStart)/playerSeconds,tcpDown:(proxy.totals.down-counts.down)/playerSeconds,
    tcpUp:(proxy.totals.up-counts.up)/playerSeconds, original:direct ? null : (gatewayCase.stats.rawGameBytes-atStart.rawGameBytes)/playerSeconds},
   startup:{tcpDown:counts.down,rawGame:direct ? null : atStart.rawGameBytes,encodedGame:atStart.encodedGameBytes},
   queue:{...proxy.totals},stats:{...gatewayCase.stats},replayCpuMicros:process.cpuUsage(cpuStart),memoryStart,memorySamples,memoryEnd:process.memoryUsage()};
  report.push(round);
  console.log(JSON.stringify(round));
  await writeFile(join(out,'network.json'),JSON.stringify(report,null,2));
  if (!args.includes('--allow-pressure')) {assert.equal(ready,bots.length);assert.equal(stats.errors,0);assert.equal(stats.unexpectedCloses,0)}
  assert.equal(gatewayCase.stats.failures,0);
 } finally {
  for(const b of bots){b.closing=true;b.ws.terminate()}
  await proxy.close();await gatewayCase.close();
 }
}

if(args.includes('--matrix')) process.exit(0);
if(args.includes('--direct-only') && report.every(round=>round.mode==='direct')) process.exit(0);

// Deliberately impossible link, then reconnect through a normal path. Queue
// exhaustion fails closed rather than losing ordered authority events.
const b={id:await newIdentity(),seq:0,index:0}, fault=fresh();
const slow=await gateway({hostPort:+PORT,indexPath,wire:'delta',verify:true,down:35,capacity:4096});
try {
 attach(b,slow.url.replace('http:','ws:')+'/live',slow.url,fault,known);
 assert(await until(()=>slow.stats.overflows===1,19000),'The fault did not reach the queue bound');
 assert(slow.stats.peakQueueBytes<=4096);
} finally {b.closing=true;b.ws.terminate();await slow.close()}
const recovered=await gateway({hostPort:+PORT,indexPath,wire:'delta',verify:true});
try {
 b.closing=false;
 attach(b,recovered.url.replace('http:','ws:')+'/live',recovered.url,fresh(),known);
 assert(await until(()=>b.ready,9000),'The authority did not reconnect after the failed link');
 assert.equal(recovered.stats.failures,0);
 const result={slow:{...slow.stats},closeCodes:fault.closeCodes,recovered:{...recovered.stats}};
 await writeFile(join(out,'backpressure.json'),JSON.stringify(result,null,2));
 console.log(JSON.stringify({backpressure:result}));
} finally {b.closing=true;b.ws.terminate();await recovered.close()}

// A mismatched installed catalogue is a cache miss, including after a reconnect.
const fallback=await gateway({hostPort:+PORT,indexPath,wire:'delta',verify:true});
try {
 const stale={hash:'0'.repeat(64),frame:null};
 const client={id:await newIdentity(),seq:0};
 const checked=fresh();
 try {
  attach(client,fallback.url.replace('http:','ws:')+'/live',fallback.url,checked,stale);
  assert(await until(()=>client.ready,8000),'Stale catalogue client did not start');
  assert.equal(fallback.stats.catalogueRefs,0);
  assert.equal(checked.errors,0);
  await writeFile(join(out,'stale-catalogue.json'),JSON.stringify({ready:client.ready,...fallback.stats},null,2));
 } finally {client.closing=true;client.ws.terminate()}
} finally {await fallback.close()}
