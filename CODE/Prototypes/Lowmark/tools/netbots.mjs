// Real-socket soak: N WebSocket bots play through a latency/jitter proxy against
// a running host. Bots walk between quest points across all three locations (crossing the river with the cross op),
// disconnect and reconnect at random, and measure input round trips, frame
// cadence, bandwidth, rejoin time and position persistence.
// Usage: node tools/netbots.mjs <bots> <seconds> [delayMs] [jitterMs] [stallEveryS]
// Env: TRIAL_RUN (secret folder), LOWMARK_PORT (host port), SEEDED=1 to use the
// `seedmany` characters (True Line done) instead of fresh ones.
import net from 'node:net';
import {readFileSync, writeFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import {cookie, PORT} from './harness.mjs';

const [N = 50, SECONDS = 120, DELAY = 60, JITTER = 25, STALL = 0] = process.argv.slice(2).map(Number);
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
  setTimeout(() => {if (!to.destroyed) to.write(chunk)}, at - Date.now());
 });
 from.on('close', () => setTimeout(() => to.destroy(), Math.max(0, last - Date.now()) + 5));
 from.on('error', () => {});
}
const proxy = net.createServer(c => {const up = net.connect(HOST, '127.0.0.1'); pipe(c, up); pipe(up, c)});
await new Promise(r => proxy.listen(PROXY, '127.0.0.1', r));

// ---- Bots
const stats = {rtt: [], gaps: [], bytes: 0, frames: 0, joins: [], rejoins: [], persisted: 0, moved: 0, errors: 0, closes: 0, trips: 0, arrived: 0, denied: 0};
const pct = (a, p) => {if (!a.length) return null; const s = [...a].sort((x, y) => x - y); return +s[Math.min(s.length - 1, Math.floor(p * s.length))].toFixed(1)};
const end = Date.now() + SECONDS * 1000;
class Bot {
 constructor(i) {this.i = i; this.id = process.env.SEEDED ? (0xc000 + i).toString(16).padStart(32, '0') : randomUUID().replaceAll('-', ''); this.seq = 0; this.pending = new Map(); this.connect(true)}
 connect(first) {
  const t0 = performance.now();
  const ws = this.ws = new WebSocket(`ws://127.0.0.1:${PROXY}/live`, {headers: {Origin: ORIGIN, Cookie: 'lowmark=' + cookie(this.id)}});
  this.ready = false; this.lastFrame = 0;
  ws.onmessage = m => {
   const now = performance.now(), s = String(m.data), f = JSON.parse(s);
   stats.bytes += s.length; stats.frames++;
   if (this.lastFrame) stats.gaps.push(now - this.lastFrame);
   this.lastFrame = now;
   if (f.me !== undefined) {
    const x = f.x / 100, z = f.z / 100;
    if (!this.ready) {
     this.ready = true; (first ? stats.joins : stats.rejoins).push(now - t0);
     if (!first && this.at) {if (Math.hypot(x - this.at[0], z - this.at[1]) < 2) stats.persisted++; else stats.moved++}
    }
    this.x = x; this.z = z;
   }
   if (f.d) stats.denied = Math.max(stats.denied, f.d);
   for (const [n, t] of this.pending) if (f.a >= n) {stats.rtt.push(now - t); this.pending.delete(n)}
   if (this.ready && this.goal && f.m === undefined && f.me !== undefined && Math.hypot(this.x - this.goal.x, this.z - this.goal.z) < 3) {stats.arrived++; this.goal = null}
  };
  ws.onerror = () => {if (Date.now() < end) stats.errors++};
  ws.onclose = () => {stats.closes++; this.ready = false; this.at = [this.x, this.z]; if (!this.leaving && Date.now() < end) setTimeout(() => this.connect(false), 1000 + Math.random() * 4000)};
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
  if (Math.random() < 1 / 3000) {this.leaving = false; this.ws.close()}
 }
}
const bots = [];
for (let i = 0; i < N; i++) {bots.push(new Bot(i)); await new Promise(r => setTimeout(r, 40))}
const minute = [];
let mark = Date.now();
const loop = setInterval(() => {
 for (const b of bots) b.tick();
 if (Date.now() - mark >= 60000) {
  mark = Date.now();
  const row = {t: Math.round((Date.now() - end) / 1000 + SECONDS), ready: bots.filter(b => b.ready).length, rttP50: pct(stats.rtt, .5), rttP99: pct(stats.rtt, .99), gapP99: pct(stats.gaps, .99), kbps: +(stats.bytes / 60 / 1024 / N).toFixed(2), closes: stats.closes, rejoinP95: pct(stats.rejoins, .95), persisted: stats.persisted, moved: stats.moved, arrived: stats.arrived};
  minute.push(row); console.log(JSON.stringify(row));
  stats.rtt = []; stats.gaps = []; stats.bytes = 0;
 }
}, 100);
await new Promise(r => setTimeout(r, SECONDS * 1000));
clearInterval(loop);
for (const b of bots) {b.leaving = true; b.ws.close()}
await new Promise(r => setTimeout(r, 1500));
proxy.close();
const summary = {bots: N, seconds: SECONDS, delay: DELAY, jitter: JITTER, stallEvery: STALL, joinP50: pct(stats.joins, .5), joinP95: pct(stats.joins, .95), rejoins: stats.rejoins.length, rejoinP50: pct(stats.rejoins, .5), rejoinP95: pct(stats.rejoins, .95), persisted: stats.persisted, moved: stats.moved, trips: stats.trips, arrived: stats.arrived, denied: stats.denied, errors: stats.errors, minutes: minute};
console.log(JSON.stringify(summary));
writeFileSync(process.env.OUT || '.work/netbots.json', JSON.stringify(summary, null, 1));
process.exit(0);
