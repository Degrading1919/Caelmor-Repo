import {execFileSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';

export async function readBrowserMemory(session) {
 try {
  const {processInfo} = await session.send('SystemInfo.getProcessInfo');
  const pids = processInfo.map(p => p.id).filter(p => Number.isSafeInteger(p) && p > 0);
  if (!pids.length) return null;
  const script = fileURLToPath(new URL('./runtime-process.ps1', import.meta.url));
  const readings = JSON.parse(execFileSync('powershell.exe',
   ['-NoProfile', '-NonInteractive', '-File', script, '-BrowserIds', pids.join(',')],
   {encoding: 'utf8', timeout: 15000}));
  const type = pid => processInfo.find(info => info.id === pid)?.type;
  return {
   browserProcesses: readings.processes.map(p => ({
    type: type(p.Id), workingSetBytes: p.WorkingSet64, privateBytes: p.PrivateMemorySize64,
   })),
   browserGpuMemory: readings.gpu.map(({id, ...entry}) => ({...entry, type: type(id)})),
   browserGpuMemoryCountersAvailable: readings.gpuCountersAvailable,
  };
 } catch (error) {
  return {browserMemoryError: String(error)};
 }
}

// Installed only by the traversal harness. The game always boots its normal runtime.
export function installTraversalProbe({policy, gpuTiming, buildProfile}) {
 const {places, res, r} = window.lab;
 const sharedBudget = policy === 'shared' || policy === 'combined';
 const smallBatches = policy === 'small' || policy === 'combined';
 const budgetMs = 4;
 let deadline = 0;
 let nextLane = 0;
 let sample;
 const quantities = () => ({
  frames: [], stageCalls: [], compileCalls: [], releaseCalls: [], gpu: [],
  peakBuildQueue: 0, peakResidencyQueue: 0, gpuDropped: 0, submittedRenderCalls: 0,
  reveals: [], slowBuildSteps: [],
 });
 window.__resetTraversalProbe = () => {sample = quantities()};
 window.__resetTraversalProbe();
 const event = res.event;
 res.event = function (kind, name, ms) {
  if (kind === 'show' && window.lab.focus) {
   const {x, z} = window.lab.focus;
   sample.reveals.push({name, x, z});
  }
  return event.call(this, kind, name, ms);
 };
 const render = r.render;
 r.render = function (scene, camera) {
  sample.submittedRenderCalls++;
  return render.call(this, scene, camera);
 };
 if (buildProfile) {
  window.__noteGreyharrowPhase = (phase, ms) => {
   if (ms >= 10) sample.slowBuildSteps.push({name: 'Greyharrow phase', phase, ms});
  };
  const add = res.add;
  res.add = function (name, iterator, done) {
   let count = 0;
   // Preserve the original job result and generator ordering.
   const traced = {next() {
    const start = performance.now();
    const result = iterator.next();
    const ms = performance.now() - start;
    count++;
    if (ms >= 10) sample.slowBuildSteps.push({name, step: count, ms});
    return result;
   }};
   return add.call(this, name, traced, done);
  };
 }

 const gl = r.getContext();
 const timer = gpuTiming ? gl.getExtension('EXT_disjoint_timer_query_webgl2') : null;
 const pending = [];
 const poll = () => {
  if (gl.getParameter(timer.GPU_DISJOINT_EXT)) {
   for (const entry of pending.splice(0)) {
    gl.deleteQuery(entry.query);
    entry.sample.gpuDropped++;
   }
   return;
  }
  while (pending.length && gl.getQueryParameter(pending[0].query, gl.QUERY_RESULT_AVAILABLE)) {
   const {query, sample: owner} = pending.shift();
   owner.gpu.push(gl.getQueryParameter(query, gl.QUERY_RESULT) / 1e6);
   gl.deleteQuery(query);
  }
 };
 const pump = res.pump;
 res.pump = function (budget) {
  if (timer) {
   poll();
   const owner = sample;
   const query = pending.length < 32 ? gl.createQuery() : null;
   if (query) {
    gl.beginQuery(timer.TIME_ELAPSED_EXT, query);
    // The microtask runs after the app's synchronous frame callback returns.
    queueMicrotask(() => {
     gl.endQuery(timer.TIME_ELAPSED_EXT);
     pending.push({query, sample: owner});
    });
   } else owner.gpuDropped++;
  }
  deadline = performance.now() + budgetMs;
  sample.peakBuildQueue = Math.max(sample.peakBuildQueue, this.queue.length);
  return pump.call(this, sharedBudget ? Math.min(budget, budgetMs) : budget);
 };
 for (const [method, timings] of [['stageStep', 'stageCalls'], ['compileStep', 'compileCalls'], ['freeStep', 'releaseCalls']]) {
  const original = places[method];
  places[method] = function (job) {
   if (smallBatches && method === 'stageStep') job.cap = Math.min(job.cap ?? 4, 4);
   const start = performance.now();
   try {return original.call(this, job)} finally {sample[timings].push(performance.now() - start)}
  };
 }
 const step = places.step;
 places.step = function () {
  sample.peakResidencyQueue = Math.max(sample.peakResidencyQueue, this.jobs.length);
  if (!sharedBudget || !this.lit) return step.call(this);
  const lanes = [
   ['compileStep', this.jobs.find(j => j.kind === 'compile')],
   ['stageStep', this.jobs.find(j => j.kind === 'stage' && !j.rec)],
   ['stageStep', this.jobs.find(j => j.kind === 'stage' && j.rec && j.rec.compiled !== false)],
   ['freeStep', this.jobs.find(j => j.kind === 'free')],
  ];
  let ran = false;
  const startLane = nextLane;
  for (let i = 0; i < lanes.length; i++) {
   const lane = (startLane + i) % lanes.length;
   const [method, job] = lanes[lane];
   if (!job) continue;
   // When a build overruns its quantum, still give one lane progress.
   // Otherwise the same large build can hold every upload and release indefinitely.
   if (ran && performance.now() >= deadline) break;
   if (this[method](job)) this.jobs.splice(this.jobs.indexOf(job), 1);
   nextLane = (lane + 1) % lanes.length;
   ran = true;
  }
 };
 window.__sampleTraversalProbe = () => {
  const {calls, triangles} = r.info.render;
  sample.frames.push([calls, triangles]);
 };
 window.__readTraversalProbe = () => {
  if (timer) poll();
  const resource = performance.getEntriesByType('resource');
  return {
   ...sample, gpuTimerSupported: Boolean(timer),
   gpuUnresolved: pending.filter(entry => entry.sample === sample).length,
   resourceTimingSinceNavigation: {
    requests: resource.length,
    transferBytes: resource.reduce((sum, entry) => sum + entry.transferSize, 0),
    encodedBytes: resource.reduce((sum, entry) => sum + entry.encodedBodySize, 0),
    durationsMs: resource.map(entry => entry.duration),
   },
  };
 };
}

export function distribution(values) {
 if (!values.length) return null;
 const sorted = [...values].sort((a, b) => a - b);
 const q = p => +sorted[Math.max(0, Math.ceil(sorted.length * p) - 1)].toFixed(2);
 return {samples: sorted.length, p50: q(.5), p95: q(.95), p99: q(.99), p999: q(.999), max: q(1)};
}

// Change the yield cadence of the authored shore without changing its loop order,
// generated vertices, material or visibility rules. Refuse stale source patterns.
export async function routeShoreSlices(context) {
 await context.route('**/kit/shore.js', async route => {
  const response = await route.fetch();
  let source = await response.text();
  const changes = [
   ['if (i % 10 === 9) yield;', 'if (i % 2 === 1) yield;'],
   ['const n = ceil(len / 2);', 'const n = ceil(len / 2); let waterStations = 0;'],
   ['if (k % 6 === 5) yield;', 'if (++waterStations % 2 === 0) yield;'],
   ['for (let b = 0; b <= nv; b++) for (let a = 0; a <= nu; a++) id.push(vert(...F.world(p0 + a * st, q0 + b * st)));',
    'for (let b = 0; b <= nv; b++) {\n     for (let a = 0; a <= nu; a++) id.push(vert(...F.world(p0 + a * st, q0 + b * st)));\n     if (b % 2 === 1) yield;\n    }'],
   ['if (i % 6000 === 5999) yield;', 'if (i % 1024 === 1023) yield;'],
  ];
  for (const [before, after] of changes) {
   if (source.split(before).length !== 2) {
    await route.abort();
    return;
   }
   source = source.replace(before, after);
  }
  await route.fulfill({response, body: source});
 });
}

export async function routeBuildProfile(context) {
 await context.route('**/locations/greyharrow/location.js', async route => {
  const response = await route.fetch();
  const original = await response.text();
  const pattern = /yield\* (banks\.build|streetsOverlay|waterworks|townBuildings|square|bankWalk|residents)\((.*)\);/g;
  if ([...original.matchAll(pattern)].length !== 7) {await route.abort(); return}
  const wrap = `
function* benchmarkPhase(name, iterator) {
 let step = 0;
 for (;;) {
  const start = performance.now();
  const result = iterator.next();
  window.__noteGreyharrowPhase?.(name + ':' + (++step), performance.now() - start);
  if (result.done) return result.value;
  yield result.value;
 }
}
`;
  const body = original.replace(pattern, (_, fn, args) => `yield* benchmarkPhase('${fn}', ${fn}(${args}));`);
  await route.fulfill({response, body: wrap + body});
 });
}
