// Isolated CPU comparison of the existing world query with cached segment
// data. Usage from Lowmark after the world build: node tools/runtime-line.mjs
import {readFileSync, writeFileSync} from 'node:fs';
import {Line, rng} from '../core/world.js';
import {distribution} from './runtime-probe.mjs';
import {packedLineQuery} from './runtime-query.mjs';

const world = JSON.parse(readFileSync('.work/world.json', 'utf8'));
const lines = [...world.rivers.map(r => new Line(r.line, 16)), ...world.routes.map(r => new Line(r.line, 10))];
const {prepare, near} = packedLineQuery();
const compact = lines.map(prepare);

const random = rng(2580);
const queries = [];
for (let j = 0; j < lines.length; j++) {
 const line = lines[j];
 for (const [x, z] of line.p) queries.push([j, x, z, 40]);
 for (let i = 0; i < 6000; i++) {
  const p = line.at(random(0, line.length)), d = random(-96, 96);
  queries.push([j, p.x - p.dz * d, p.z + p.dx * d, i % 2 ? 8 : 40]);
 }
}
const baseline = (j, x, z, reach) => lines[j].near(x, z, reach);
const packed = (j, x, z, reach) => near(lines[j], compact[j], x, z, reach);
for (const query of queries) {
 const a = baseline(...query), b = packed(...query);
 if (Object.keys(a).some(k => !Object.is(a[k], b[k]))) {
  throw new Error('Exact query mismatch ' + JSON.stringify({query, a, b}));
 }
}
function trial(test) {
 const start = performance.now();
 let accumulator = 0;
 for (const query of queries) accumulator += test(...query).i;
 return {ms: performance.now() - start, accumulator};
}
trial(baseline); trial(packed);
const samples = {baseline: [], packed: []};
for (let i = 0; i < 8; i++) {
 const order = i % 2 ? ['packed', 'baseline'] : ['baseline', 'packed'];
 for (const key of order) samples[key].push(trial(key === 'baseline' ? baseline : packed));
}
if (new Set(Object.values(samples).flat().map(r => r.accumulator)).size !== 1) throw new Error('Timed workloads diverged');
const result = {node: process.version, lines: lines.length, exactQueries: queries.length,
 additionalBytes: compact.reduce((n, s) => n + s.byteLength, 0), samples,
 milliseconds: Object.fromEntries(Object.entries(samples).map(([k, rows]) => [k, distribution(rows.map(row => row.ms))])),
};
writeFileSync(process.argv[2] || '.work/runtime-line.json', JSON.stringify(result, null, 1) + '\n');
console.log(JSON.stringify(result));
