// Real-socket soak: N WebSocket bots play through a latency/jitter proxy against
// a running host. Bots walk between quest points across all three locations (crossing the river with the cross op),
// disconnect and reconnect at random, and measure input round trips, frame
// cadence, bandwidth, rejoin time and position persistence.
// Usage: node tools/netbots.mjs <bots> <seconds> [delayMs] [jitterMs] [stallEveryS]
// Env: TRIAL_RUN (secret folder), LOWMARK_PORT (host port), SEEDED=1 to use the
// `seedmany` characters (True Line done) instead of fresh ones, CHURN=0 for
// a stable-membership control.
import net from 'node:net';
import {readFileSync, writeFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import {cookie, PORT} from './harness.mjs';
import {distribution} from './runtime-probe.mjs';

const [N = 50, SECONDS = 120, DELAY = 60, JITTER = 25, STALL = 0] = process.argv.slice(2).map(Number);
const churn = process.env.CHURN !== '0';
const HOST = +PORT, PROXY = HOST + 100, ORIGIN = `http://127.0.0.1:${HOST}`;
const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
const points = W.locations.flatMap(l => Object.entries(l.points).map(([id, p]) => ({id, loc: l.id, x: p[0], z: p[1]})));

// ---- Proxy: each direction delays chunks by DELAY ± JITTER, preserving order,
// with optional whole-link stalls (a stand-in for loss and retransmission on TCP).
let stallUntil = 0;
if (STALL > 0) setInterval(() => {stallUntil = Date.now() + 250 + Math.random() * 350}, STALL * 1000);
function pipe(from, to) {
 let last = 0;
 from.on('data', chunk => {
  const at = Math.max(last, Date.now() + DELAY / 2 + (Math.random() * 2 - 1) * JITTER / 2, stallUntil);
  last = at;
  setTimeout(() => {if (!to.destroyed) to.write(chunk)}, Math.max(1, at - Date.now()));
 });
 from.on('close', () => setTimeout(() => to.destroy(), Math.max(0, last - Date.now()) + 5));
 from.on('error', () => {});
}
const proxy = net.createServer(c => {const up = net.connect(HOST, '127.0.0.1'); pipe(c, up); pipe(up, c)});
await new Promise(r => proxy.listen(PROXY, '127.0.0.1', r));

// ---- Bots
const stats = {rtt: [], gaps: [], bytes: 0, frames: 0, joins: [], rejoins: [], persisted: 0, moved: 0, errors: 0, closes: 0, trips: 0, arrived: 0, denied: 0};
const errorPhases = {}, closeCodes = {};
let interruptedIntents = 0;
const count = (obj, name) => {obj[name] = (obj[name] || 0) + 1};
const pct = (a, p) => {if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return +s[Math.min(s.length - 1, Math.floor(p * s.length))].toFixed(1)};
let end = Infinity;
class Bot {
 constructor(i) {this.i = i; this.id = process.env.SEEDED ? (0xc000 + i).toString(16).padStart(32, '0') : randomUUID().replaceAll('-', ''); this.seq = 0; this.pending = new Map(); this.connect(true)}
 connect(first) {
  const t0 = performance.now();
  const ws = this.ws = new WebSocket(`ws://127.0.0.1:${PROXY}/live`, {headers: {Origin: ORIGIN, Cookie: 'lowmark=' + cookie(this.id)}});
  this.ready = false; this.lastFrame = 0;
  this.churning = false;
  ws.onmessage = m => {
   const now = performance.now(), s = String(m.data), f = JSON.parse(s);
   stats.bytes += Buffer.byteLength(s, 'utf8'); stats.frames++;
   if (this.lastFrame) stats.gaps.push(now - this.lastFrame);
   this.lastFrame = now;
   if (f.me !== undefined) {
    const x = f.x / 100, z = f.z / 100;
    if (!this.ready) {
     this.ready = true;
     if (!this.everReady) {this.everReady = true; stats.joins.push(now - t0)}
     if (!first) stats.rejoins.push(now - t0);
     if (!first && this.at) {if (Math.hypot(x - this.at[0], z - this.at[1]) < 2) stats.persisted++; else stats.moved++}
    }
    this.x = x; this.z = z;
   }
   if (f.d) stats.denied = Math.max(stats.denied, f.d);
   for (const [n, t] of this.pending) if (f.a >= n) {stats.rtt.push(now - t); this.pending.delete(n)}
   if (this.ready && this.goal && f.m === undefined && f.me !== undefined && Math.hypot(this.x - this.goal.x, this.z - this.goal.z) < 3) {stats.arrived++; this.goal = null}
  };
  ws.onerror = () => {
   if (Date.now() >= end) return;
   stats.errors++;
   count(errorPhases, this.churning ? 'requestedChurn' : this.ready ? 'connected' : 'beforeReady');
  };
  ws.onclose = e => {
   stats.closes++;
   if (Date.now() < end) {
    count(closeCodes, e.code);
    interruptedIntents += this.pending.size;
   }
   this.pending.clear();
   this.ready = false; this.at = [this.x, this.z];
   if (!this.leaving && Date.now() < end) setTimeout(() => this.connect(false), 1000 + Math.random() * 4000);
  };
 }
 send(op, key, x, z) {if (this.ws.readyState !== 1) return; const n = ++this.seq; this.pending.set(n, performance.now()); this.ws.send(JSON.stringify({n, op, key, x, z}))}
 tick() {
  if (!this.ready) return;
  // New destination when idle: any quest point in any location, so bots cross roads and the river.
  // The ferry lane is shut to walking (WS4): a bot whose goal is across the river asks
  // Maelin to cross (cross op: the host walks it to the steps, then plays the crossing;
  // seeded characters only, fresh ones are refused), then walks on once landed.
  const landing = (x, z) => z < 23 && Math.abs(x) < 123;
  if (!this.goal || Math.random() < .004) {
   this.goal = points[Math.floor(Math.random() * points.length)]; stats.trips++;
   if (landing(this.x, this.z) !== landing(this.goal.x, this.goal.z)) {stats.crossings = (stats.crossings || 0) + 1; this.send('cross', 'whisperflow_ferry', 1, 0)}
   else this.send('move', '', this.goal.x, this.goal.z);
  }
  else if (Math.random() < .02) {if (landing(this.x, this.z) !== landing(this.goal.x, this.goal.z)) this.send('cross', 'whisperflow_ferry', 1, 0); else this.send('move', '', this.goal.x, this.goal.z)}
  // About one disconnect per bot every five minutes.
  if (churn && Math.random() < 1 / 3000) {this.churning = true; this.ws.close()}
 }
}
const bots = [];
for (let i = 0; i < N; i++) {bots.push(new Bot(i)); await new Promise(r => setTimeout(r, 40))}
const minute = [];
let mark = Date.now(), lastObservation = mark, playerMs = 0, measuredBytes = 0, measuredPlayerMs = 0;
end = mark + SECONDS * 1000;
// Ramp-up catalogue and frame traffic belongs to the join measurements.
stats.bytes = 0; stats.frames = 0; stats.rtt.length = 0; stats.gaps.length = 0;
function observe(now) {
 const ready = bots.filter(b => b.ready).length;
 playerMs += ready * (now - lastObservation);
 lastObservation = now;
 return ready;
}
function capture(now, ready) {
 const seconds = (now - mark) / 1000;
 if (seconds <= 0) return;
 const row = {t: +((now - end) / 1000 + SECONDS).toFixed(2), seconds, ready,
  rttP50: pct(stats.rtt, .5), rttP99: pct(stats.rtt, .99), gapP99: pct(stats.gaps, .99),
  ackMs: distribution(stats.rtt), packetGapMs: distribution(stats.gaps),
  kbps: +(stats.bytes / seconds / 1024 / N).toFixed(2),
  bytesPerConnectedPlayerSecond: playerMs ? +(stats.bytes / (playerMs / 1000)).toFixed(1) : null,
  closes: stats.closes, rejoinP95: pct(stats.rejoins, .95), persisted: stats.persisted, moved: stats.moved, arrived: stats.arrived};
 minute.push(row); console.log(JSON.stringify(row));
 measuredBytes += stats.bytes; measuredPlayerMs += playerMs;
 mark = now; playerMs = 0; stats.rtt = []; stats.gaps = []; stats.bytes = 0;
}
const loop = setInterval(() => {
 for (const b of bots) b.tick();
 const now = Date.now(), ready = observe(now);
 if (now - mark >= 60000) capture(now, ready);
}, 100);
await new Promise(r => setTimeout(r, SECONDS * 1000));
clearInterval(loop);
const finished = Date.now(), readyAtEnd = observe(finished);
if (finished > mark) capture(finished, readyAtEnd);
const messagesObserved = stats.frames;
const pendingAtEnd = bots.reduce((total, bot) => total + bot.pending.size, 0);
for (const b of bots) {b.leaving = true; b.ws.close()}
await new Promise(r => setTimeout(r, 1500));
proxy.close();
const summary = {bots: N, seconds: SECONDS, delay: DELAY, jitter: JITTER, stallEvery: STALL, seeded: Boolean(process.env.SEEDED), churn,
 joined: stats.joins.length, readyAtEnd, joinP50: pct(stats.joins, .5), joinP95: pct(stats.joins, .95), joinMs: distribution(stats.joins),
 rejoins: stats.rejoins.length, rejoinP50: pct(stats.rejoins, .5), rejoinP95: pct(stats.rejoins, .95),
 payloadBytesReceived: measuredBytes, messagesObserved, connectedPlayerSeconds: measuredPlayerMs / 1000,
 bytesPerConnectedPlayerSecond: measuredPlayerMs ? +(measuredBytes / (measuredPlayerMs / 1000)).toFixed(1) : null,
 persisted: stats.persisted, moved: stats.moved, trips: stats.trips, arrived: stats.arrived, denied: stats.denied, errors: stats.errors,
 interruptedIntents, pendingAtEnd, errorPhases, closeCodes, minutes: minute};
console.log(JSON.stringify(summary));
writeFileSync(process.env.OUT || '.work/netbots.json', JSON.stringify(summary, null, 1));
process.exit(stats.joins.length === N ? 0 : 1);
