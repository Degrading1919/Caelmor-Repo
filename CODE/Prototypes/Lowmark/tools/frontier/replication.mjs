// Isolated 10 Hz interest/encoding replay. This never opens a socket or reads
// a save. It compares three carriers for identical centimetre-quantized state.
import assert from 'node:assert/strict';
import {writeFileSync} from 'node:fs';
import {resolve, sep} from 'node:path';
import {PerformanceObserver} from 'node:perf_hooks';
import {distribution} from '../runtime-probe.mjs';
import {random} from './math.mjs';

const CELL = 1600, RANGE = 3600, R2 = RANGE * RANGE, STRIDE = 16;
const output = resolve(process.argv[2] || '.work/frontier/replication.json');
if (!output.startsWith(resolve('.work') + sep)) throw new Error('Store the replay under Lowmark .work');
const rounds = Number(process.argv[3] || 2);
const populations = (process.argv[4] || '150,400,800').split(',').map(Number);
const alternatives = (process.argv[5] || 'json,binary,shared').split(',');
const available = new Set(['json', 'binary', 'shared', 'binary-direct', 'shared-direct', 'binary-reuse', 'shared-reuse']);
if (alternatives.some(k => !available.has(k))) throw new Error('Unknown replication carrier');
const collection = [];
const observer = new PerformanceObserver(list => collection.push(...list.getEntries()));
observer.observe({entryTypes: ['gc']});
const eventLoop = () => new Promise(resolve => setImmediate(resolve));

function evolve(players, tick) {
 const rng = random(84173);
 const rows = [];
 for (let i = 0; i < players * 4; i++) {
  const center = i % 10 < 4 ? [0, 0] : i % 10 < 7 ? [9100, 7600] : [0, 0];
  const spread = i % 10 < 7 ? 6200 : 64000;
  const x = Math.round(center[0] + (rng() - .5) * spread), z = Math.round(center[1] + (rng() - .5) * spread);
  const move = i % 4 < 3 ? 260 : 0;
  const phase = rng() * Math.PI * 2, t = tick * .19 + phase;
  rows.push([i, (x + Math.round(Math.sin(t) * move)) || 0, (z + Math.round(Math.cos(t) * move)) || 0,
   70 - ((i + Math.floor(tick / 37)) % 21), i % 32, Math.floor(((t % (2 * Math.PI)) + Math.PI * 2) / (Math.PI * 2) * 128) % 128]);
 }
 return rows;
}

function layout(rows) {
 const grid = new Map();
 for (const row of rows) {
  const ix = Math.floor(row[1] / CELL), iz = Math.floor(row[2] / CELL);
  const k = `${ix}:${iz}`;
  if (!grid.has(k)) grid.set(k, {rows: [], page: null});
  grid.get(k).rows.push(row);
 }
 return grid;
}

const squareToEdge = (point, lo, hi) => Math.max((point - lo) ** 2, (point - hi) ** 2);

function visit(grid, x, z, row, whole) {
 for (let iz = Math.floor((z - RANGE) / CELL); iz <= Math.floor((z + RANGE) / CELL); iz++) {
  for (let ix = Math.floor((x - RANGE) / CELL); ix <= Math.floor((x + RANGE) / CELL); ix++) {
   const cell = grid.get(`${ix}:${iz}`);
   if (!cell) continue;
   if (whole && squareToEdge(x, ix * CELL, (ix + 1) * CELL) + squareToEdge(z, iz * CELL, (iz + 1) * CELL) <= R2) {
    whole(cell);
   } else for (const entity of cell.rows) {
    if ((entity[1] - x) ** 2 + (entity[2] - z) ** 2 <= R2) row(entity);
   }
  }
 }
}

function put(dst, i, v) {
 dst.writeUInt32LE(v[0], i);
 dst.writeInt32LE(v[1], i + 4);
 dst.writeInt32LE(v[2], i + 8);
 dst.writeUInt16LE(v[3], i + 12);
 dst[i + 14] = v[4]; dst[i + 15] = v[5];
}

function pack(rows) {
 const b = Buffer.allocUnsafe(rows.length * STRIDE);
 for (let i = 0; i < rows.length; i++) put(b, i * STRIDE, rows[i]);
 return b;
}

function unpack(src) {
 const rows = [];
 for (let i = 12; i < src.length; i += STRIDE) {
  rows.push([src.readUInt32LE(i), src.readInt32LE(i + 4), src.readInt32LE(i + 8), src.readUInt16LE(i + 12), src[i + 14], src[i + 15]]);
 }
 return [src.readUInt32LE(0), src.readUInt32LE(4), src.readUInt32LE(8), rows];
}

function frameStorage() {return {packets: [], edges: [], pages: [], bytes: 0}}

function encode(kind, player, tick, grid, counts, workspace) {
 const [id, x, z] = player;
 // A private per-recipient field is always written in the header. Spatial
 // pages contain only public presentation rows. Complete circle tests guard
 // sharing and prevent even a single extra entity from reaching the client.
 const privateState = (id * 31 + 91 * tick) >>> 0;
 if (kind === 'json') {
  const nearby = [];
  visit(grid, x, z, v => nearby.push(v));
  counts.references += nearby.length;
  counts.encoded += nearby.length;
  return Buffer.from(JSON.stringify([tick, id, privateState, nearby]));
 }
 const reuse = kind.endsWith('-reuse');
 const direct = reuse || kind.endsWith('-direct');
 const nearby = reuse ? workspace.edges : [], fragments = reuse ? workspace.pages : [];
 let sharedBytes = 0, edgeCount = 0, pageCount = 0;
 visit(grid, x, z, v => {nearby[edgeCount++] = v}, kind.startsWith('shared') ? cell => {
  if (!cell.page) {cell.page = pack(cell.rows); counts.encoded += cell.rows.length}
  counts.references += cell.rows.length;
  sharedBytes += cell.page.length;
  fragments[pageCount++] = cell.page;
 } : null);
 counts.references += edgeCount;
 counts.encoded += edgeCount;
 const length = 12 + sharedBytes + edgeCount * STRIDE;
 let header;
 if (reuse) {
  const prev = workspace.packets[id];
  if (!prev || prev.length < length) {
   const capacity = 2 ** Math.ceil(Math.log2(length));
   workspace.packets[id] = Buffer.allocUnsafe(capacity);
   workspace.bytes += capacity - (prev?.length ?? 0);
  }
  header = workspace.packets[id].subarray(0, length);
 } else {
  header = Buffer.allocUnsafe(direct ? length : 12);
 }
 header.writeUInt32LE(tick, 0); header.writeUInt32LE(id, 4); header.writeUInt32LE(privateState, 8);
 if (direct) {
  let at = 12;
  for (let i = 0; i < pageCount; i++) at += fragments[i].copy(header, at);
  for (let i = 0; i < edgeCount; i++) put(header, at + i * STRIDE, nearby[i]);
  return header;
 }
 // Include the final coalescing copy for a transport with one contiguous
 // payload per recipient. No savings from a hypothetical multicast are counted.
 return Buffer.concat([header, ...fragments, pack(nearby)], length);
}

const verifyTicks = [0, 10, 91, 187, 251];
const results = [];
for (const players of populations) {
 const verification = {viewsPerAlternative: 0, fieldMismatches: 0, rowsCompared: 0};
 const proofStorage = frameStorage();
 for (const tick of verifyTicks) {
  const rows = evolve(players, tick), grid = layout(rows);
  for (const player of rows.slice(0, players)) {
   const ordered = data => [data[0], data[1], data[2], data[3].sort((a, b) => a[0] - b[0])];
   const encodeKind = kind => encode(kind, player, tick, grid, {encoded: 0, references: 0}, proofStorage);
   const baseline = ordered(JSON.parse(encodeKind('json')));
   if (tick === 0 && player[0] % 11 === 0) {
    const [id, x, z] = player;
    const brute = rows.filter(v => (v[1] - x) ** 2 + (v[2] - z) ** 2 <= R2);
    assert.deepEqual(baseline, [tick, id, (id * 31 + 91 * tick) >>> 0, brute]);
   }
   for (const kind of available) if (kind !== 'json') assert.deepEqual(ordered(unpack(encodeKind(kind))), baseline);
   verification.viewsPerAlternative++;
   verification.rowsCompared += baseline[3].length;
  }
 }
 const trials = [];
 for (let r = 0; r < rounds; r++) for (const kind of r % 2 ? [...alternatives].reverse() : alternatives) {
  const times = [], interest = [], bytes = [], spans = [], counts = {encoded: 0, references: 0};
  const workspace = frameStorage();
  const prepared = Array.from({length: 135}, (_, t) => evolve(players, t));
  global.gc?.();
  const start = process.memoryUsage().rss;
  for (let tick = 0; tick < prepared.length; tick++) {
   const startInterest = performance.now(), rows = prepared[tick], grid = layout(rows);
   const startEncode = performance.now();
   let payload = 0;
   const counter = tick < 15 ? {encoded: 0, references: 0} : counts;
   for (let id = 0; id < players; id++) payload += encode(kind, rows[id], tick, grid, counter, workspace).length;
   const end = performance.now();
   if (tick >= 15) {times.push(end - startInterest); interest.push(startEncode - startInterest); bytes.push(payload); spans.push([startInterest, end])}
  }
  await eventLoop();
  await eventLoop();
  const gc = collection.splice(0).filter(e => e.startTime >= spans[0][0] && e.startTime <= spans.at(-1)[1]);
  const slowWithGc = spans.filter(([begin, end]) => end - begin > 20 && gc.some(e => e.startTime + e.duration >= begin && e.startTime <= end)).length;
  const result = {round: r, kind, players, npcs: players * 3, tickMs: distribution(times), buildIndexMs: distribution(interest),
   over100: times.filter(x => x > 100).length, bytesPerPlayerSecond: Math.round(bytes.reduce((a, b) => a + b, 0) * 10 / (bytes.length * players)),
   entityRecordsEncoded: counts.encoded, entityReferencesOnWire: counts.references, rssStart: start, rssEnd: process.memoryUsage().rss, retainedPacketBytes: workspace.bytes,
   gc: {pauseMs: distribution(gc.map(e => e.duration)), totalMs: +gc.reduce((sum, e) => sum + e.duration, 0).toFixed(2), framesAbove20MsOverlappingGC: slowWithGc}};
  trials.push(result);
  console.log(JSON.stringify(result));
 }
 results.push({players, verification, trials});
 writeFileSync(output, JSON.stringify(results, null, 2));
}
observer.disconnect();
