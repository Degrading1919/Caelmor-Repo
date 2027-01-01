// Loopback-only experiment. Authentication and all gameplay remain on the host.
import {createServer, request as httpRequest} from 'node:http';
import {createHash} from 'node:crypto';
import {isDeepStrictEqual} from 'node:util';
import {Readable} from 'node:stream';
import {pipeline} from 'node:stream/promises';
import {WebSocket, WebSocketServer} from 'ws';
import {openPack} from './pack.mjs';
import {decoder, encoder, semantic} from './wire.mjs';

const limit = 4 * 1024 * 1024;
const sha = text => createHash('sha256').update(text).digest('hex');

export class PacedWriter {
 constructor(socket, options, counters, overflow) {
  this.socket = socket;
  this.options = options;
  this.stats = counters;
  this.overflow = overflow;
  this.pending = [];
  this.bytes = 0;
  this.end = 0;
  this.timer = null;
  this.buffer = null;
  this.busy = false;
  this.closed = false;
 }
 push(text) {
  if (this.closed) return false;
  const n = Buffer.byteLength(text);
  if (n + this.bytes > this.options.capacity) {this.close(); this.overflow(); return false}
  const now = performance.now();
  const jitter = (Math.random() * 2 - 1) * this.options.jitter;
  const base = Math.max(this.end, now + Math.max(0, this.options.delay + jitter));
  this.end = base + (this.options.rate ? n * 1000 / this.options.rate : 0);
  this.pending.push({text, n, due: this.end, start: now});
  this.bytes += n;
  this.stats.peakQueueBytes = Math.max(this.stats.peakQueueBytes, this.bytes);
  this.stats.peakQueueDepth = Math.max(this.stats.peakQueueDepth, this.pending.length + Number(this.busy));
  this.flush();
  return true;
 }
 flush() {
  if (this.closed || this.busy || this.timer || !this.pending.length || this.socket.readyState !== WebSocket.OPEN) return;
  const next = this.pending[0];
  const wait = next.due - performance.now();
  if (wait > 0) {this.timer = setTimeout(() => {this.timer = null; this.flush()}, Math.max(1, wait)); return}
  this.pending.shift();
  if (!this.buffer || this.buffer.length < next.n) this.buffer = Buffer.allocUnsafe(2 ** Math.ceil(Math.log2(Math.max(1, next.n))));
  this.buffer.write(next.text, 0, next.n, 'utf8');
  this.stats.peakLeaseBytes = Math.max(this.stats.peakLeaseBytes, this.buffer.length);
  this.stats.peakSendWaitMs = Math.max(this.stats.peakSendWaitMs, performance.now() - next.start);
  this.busy = true;
  // ws may be retaining this view while it compresses or queues the send.
  // Its callback returns ownership. No other send writes this buffer first.
  this.socket.send(this.buffer.subarray(0, next.n), {binary: false}, error => {
   this.busy = false;
   this.bytes -= next.n;
   if (error) {if (!this.closed) {this.stats.sendErrors++; this.close(); this.overflow()} return}
   this.stats.sentMessages++;
   this.stats.sentBytes += next.n;
   this.flush();
  });
 }
 close() {
  this.closed = true;
  clearTimeout(this.timer);
  this.pending.length = 0;
  this.buffer = null;
 }
}

export async function gateway({hostPort, port = 0, indexPath, nativeUrl, wire = 'plain', verify = false,
 down = 0, up = 0, rtt = 0, jitter = 0, capacity = 1024 * 1024}) {
 if (!['plain', 'deflate', 'deflate-context', 'delta', 'delta-deflate', 'delta-deflate-context'].includes(wire)) throw new Error('Unknown transport experiment');
 const compress = wire.includes('deflate'), delta = wire.startsWith('delta'), keepContext = wire.endsWith('-context');
 const pack = indexPath ? await openPack(indexPath) : null;
 const native = nativeUrl && new URL(nativeUrl);
 if (native && (!pack || native.protocol !== 'http:' || native.hostname !== '127.0.0.1' || native.username || native.password)) {
  throw new Error('The native archive reader must be a loopback HTTP service with a matching installed index');
 }
 const knowledge = await pack?.bytes('/installed/catalogue.json');
 const text = knowledge?.toString('utf8');
 const catalogue = text ? {text, hash: sha(text), frame: JSON.parse(text)} : null;
 const stats = {wire, installed: Boolean(pack), verifiedFrames: 0, verifiedViewFrames: 0, frames: 0, rawGameBytes: 0, encodedGameBytes: 0,
  authorityAssetRequests: 0, authorityAssetBytes: 0, bootstrapRequests: 0, assetRequests: 0, installedBytes: 0,
  installedRanges: 0, assetByPath: Object.create(null), upstreamBytes: 0, catalogueRefs: 0, viewDeltas: 0,
  connections: 0, closed: 0, socketWireBytes: 0, overflows: 0, failures: 0, active: 0, peakActive: 0,
  sentMessages: 0, sentBytes: 0, peakQueueBytes: 0, peakQueueDepth: 0, peakLeaseBytes: 0, peakSendWaitMs: 0, sendErrors: 0};
 const incoming = {sentMessages: 0,sentBytes: 0,peakQueueBytes: 0,peakQueueDepth: 0,peakLeaseBytes: 0,peakSendWaitMs: 0,sendErrors: 0};
 const remote = `http://127.0.0.1:${hostPort}`;
 const sockets = new Set();
 let endpoint;
 const server = createServer(async (req, res) => {
  if (req.headers.host !== endpoint || !['GET', 'HEAD'].includes(req.method)) {res.writeHead(403).end(); return}
  try {
   const path = new URL(req.url, `http://${endpoint}`).pathname;
   if (path === '/installed/stats') {
    const bytes = [...sockets].reduce((s, v) => s + (v.raw?.bytesWritten ?? 0), 0);
    res.writeHead(200, {'Content-Type': 'application/json', 'Cache-Control': 'no-store'}).end(JSON.stringify({...stats,
     activeWireBytes: bytes, incoming, rss: process.memoryUsage().rss, heap: process.memoryUsage().heapUsed}));
    return;
   }
   if (pack) {
    if (path === '/' && !req.headers.cookie?.includes('lowmark=')) {
     const response = await fetch(remote, {headers: {Cookie: req.headers.cookie || ''}});
     stats.bootstrapRequests++;
     const cookie = response.headers.get('set-cookie');
     if (cookie) res.setHeader('set-cookie', cookie);
     await response.body?.cancel();
    }
    if (native && Object.hasOwn(pack.index.entries, path)) {
     const outgoing = new URL(path, native);
     const pass = {};
     for (const k of ['accept-encoding','range']) if (req.headers[k]) pass[k] = req.headers[k];
     const answer = await new Promise((ok, fail) => {
      httpRequest(outgoing,{method:req.method,headers:pass},ok).once('error',fail).end();
     });
     res.writeHead(answer.statusCode, answer.headers);
     if (req.method==='GET' && [200,206].includes(answer.statusCode)) {
      stats.assetRequests++;
      answer.on('data', bytes => {stats.installedBytes += bytes.length});
      stats.installedRanges += Number(answer.statusCode===206);
      stats.assetByPath[path]=(stats.assetByPath[path]||0)+1;
     }
     await pipeline(answer,res);
    } else if (!await pack.serve(path, req, res, stats)) res.writeHead(404).end();
   } else {
    if (path === '/installed/catalogue.json') {res.writeHead(404).end(); return}
    const response = await fetch(remote + path, {method: req.method, headers: {Cookie: req.headers.cookie || ''}});
    for (const k of ['content-type', 'set-cookie', 'cache-control']) {
     const v = response.headers.get(k);
     if (v) res.setHeader(k, v);
    }
    res.writeHead(response.status);
    stats.authorityAssetRequests++;
    if (!response.body) {res.end(); return}
    const data = Readable.fromWeb(response.body);
    data.on('data', b => stats.authorityAssetBytes += b.length);
    await pipeline(data, res);
   }
  } catch (error) {
   if (error.code === 'ERR_STREAM_PREMATURE_CLOSE') return;
   if (!res.headersSent) res.writeHead(500);
   res.end();
  }
 });
 const listener = new WebSocketServer({noServer: true, maxPayload: limit, perMessageDeflate: compress ? {
  serverNoContextTakeover: !keepContext, clientNoContextTakeover: !keepContext, threshold: 256, concurrencyLimit: 8,
 } : false});
 server.on('upgrade', (req, socket, head) => {
  const url = new URL(req.url, `http://${endpoint}`);
  if (req.headers.host !== endpoint || req.headers.origin !== `http://${endpoint}` || url.pathname !== '/live' || !req.headers.cookie?.includes('lowmark=')) {
   socket.end('HTTP/1.1 403 Forbidden\r\nConnection: close\r\n\r\n');
   return;
  }
  listener.handleUpgrade(req, socket, head, client => {
   const known = catalogue && url.searchParams.get('known') === catalogue.hash ? catalogue : null;
   const encode = delta ? encoder({knownCatalogue: known?.hash, authorityCatalogue: catalogue, size: Buffer.byteLength}) : null;
   const mirror = verify ? decoder(known) : null;
   const source = new WebSocket(`ws://127.0.0.1:${hostPort}/live`, {maxPayload: limit, perMessageDeflate: false,
    origin: remote, headers: {Cookie: req.headers.cookie}});
   const session = {raw: socket, downstream: client, upstream: source};
   sockets.add(session);
   stats.connections++; stats.active++; stats.peakActive = Math.max(stats.peakActive, stats.active);
   const fail = () => {
    stats.overflows++;
    if (client.readyState === WebSocket.OPEN) client.close(1013, 'Experiment queue exhausted');
    source.terminate();
   };
   const out = new PacedWriter(client, {rate: down, delay: rtt / 2, jitter: jitter / 2, capacity}, stats, fail);
   const input = new PacedWriter(source, {rate: up, delay: rtt / 2, jitter: jitter / 2, capacity: Math.min(capacity, 64 * 1024)}, incoming, fail);
   let closing = false;
   const finish = () => {
    if (closing) return;
    closing = true;
    stats.closed++; stats.active--;
    stats.socketWireBytes += socket.bytesWritten;
    sockets.delete(session);
    input.close(); out.close();
    if (client.readyState === WebSocket.OPEN) client.close(1012, 'Authority stream ended');
    if (source.readyState === WebSocket.OPEN) source.close();
    else if (source.readyState === WebSocket.CONNECTING) source.terminate();
   };
   source.on('open', () => input.flush());
   source.on('message', buffer => {
    try {
     const raw = buffer.toString('utf8');
     const frame = encode || mirror ? JSON.parse(raw) : null;
     const message = encode ? encode(raw, frame) : {kind: 'raw', text: raw};
     if (mirror) {
      if (!isDeepStrictEqual(semantic(frame), semantic(mirror(message.text)))) throw new Error('Frame equivalence failed');
      stats.verifiedFrames++;
      stats.verifiedViewFrames += Number(typeof frame.v === 'string');
     }
     stats.frames++; stats.rawGameBytes += buffer.length;
     stats.encodedGameBytes += Buffer.byteLength(message.text);
     stats.catalogueRefs += Number(message.kind === 'catalogue');
     stats.viewDeltas += Number(message.kind === 'view');
     out.push(message.text);
    } catch (e) {
     stats.failures++;
     console.error(e.message);
     client.close(1011, 'Experiment frame verification failed');
     source.terminate();
    }
   });
   client.on('message', data => {stats.upstreamBytes += data.length; input.push(data.toString('utf8'))});
   source.on('close', finish); client.on('close', finish);
   source.on('error', () => {if (!closing && client.readyState === WebSocket.OPEN) stats.failures++; finish()});
   client.on('error', finish);
  });
 });
 await new Promise((ok, fail) => server.listen(port, '127.0.0.1', ok).once('error', fail));
 endpoint = `127.0.0.1:${server.address().port}`;
 return {url: `http://${endpoint}`, stats, incoming, catalogue, async close() {
  for (const session of sockets) {session.downstream.terminate();session.upstream.terminate()}
  listener.close();
  server.closeAllConnections();
  await new Promise(ok => server.close(ok));
 }};
}
