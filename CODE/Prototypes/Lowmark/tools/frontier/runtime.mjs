import {camera, inView, instances} from './math.mjs';
import {render, cull, blend} from './shaders.mjs';

const FRAME_BYTES = 176;
const CLEAR = {r: .503, g: .569, b: .604, a: 1};
const nextFrame = () => new Promise(resolve => requestAnimationFrame(resolve));

async function asset(file) {
 const result = await fetch(`/artifact/${file}`);
 if (!result.ok) throw new Error(`Could not load ${file}`);
 return result.arrayBuffer();
}

function pixelDelta(a, b, width, height, stride) {
 let differing = 0, delta = 0, active = 0;
 const bg = a.slice(0, 4);
 for (let row = 0; row < height; row++) {
  for (let col = 0; col < width; col++) {
   const base = row * stride + col * 4;
   let m = 0, occupied = false;
   for (let k = 0; k < 3; k++) {
    const change = Math.abs(a[base + k] - b[base + k]);
    m = Math.max(m, change);
    delta += change;
    occupied ||= a[base + k] !== bg[k];
   }
   differing += m > 2;
   active += occupied;
  }
 }
 return {active, differing, meanAbsChannel: delta / (width * height * 3)};
}

export async function prepare(canvas, config) {
 const {pref, districts, residents, resolvePoses, route, size: [width, height]} = config;
 const timeStart = performance.now();
 const adapter = await navigator.gpu?.requestAdapter({powerPreference: pref});
 if (!adapter || adapter.info.isFallbackAdapter) throw new Error(`Physical WebGPU adapter unavailable for ${pref}`);
 const timestamps = adapter.features.has('timestamp-query');
 const device = await adapter.requestDevice({requiredFeatures: timestamps ? ['timestamp-query'] : []});
 const webErrors = [];
 device.addEventListener('uncapturederror', e => webErrors.push(e.error.message));
 device.lost.then(e => {if (e.reason !== 'destroyed') webErrors.push(`Device lost: ${e.message}`)});
 const assertValid = () => {if (webErrors.length) throw new Error(webErrors.join('\n'))};
 canvas.width = width; canvas.height = height;
 const context = canvas.getContext('webgpu'), format = navigator.gpu.getPreferredCanvasFormat();
 context.configure({device, format, alphaMode: 'opaque', usage: GPUTextureUsage.RENDER_ATTACHMENT | GPUTextureUsage.COPY_SRC});
 const depthFormat = 'depth24plus';
 const depth = device.createTexture({size: [width, height], format: depthFormat, usage: GPUTextureUsage.RENDER_ATTACHMENT});
 const meta = await (await fetch('/artifact/manifest.json')).json();
 const fetchEndBefore = performance.now();
 const [staticSource, actorSource, indices, poses, layers] = await Promise.all(Object.keys(meta.files).map(asset));
 const downloadedAt = performance.now();
 for (const [i, [file, bytes]] of Object.entries(meta.files).entries()) {
  if ([staticSource, actorSource, indices, poses, layers][i].byteLength !== bytes) throw new Error(`Wrong size for ${file}`);
 }

 let bytesAllocated = 0;
 function buffer(usage, input, size = input?.byteLength) {
  const b = device.createBuffer({size, usage, mappedAtCreation: Boolean(input)});
  bytesAllocated += size;
  if (input) {
   const data = ArrayBuffer.isView(input) ? new Uint8Array(input.buffer, input.byteOffset, input.byteLength) : new Uint8Array(input);
   new Uint8Array(b.getMappedRange()).set(data);
   b.unmap();
  }
  return b;
 }

 const kv = buffer(GPUBufferUsage.VERTEX, staticSource), av = buffer(GPUBufferUsage.VERTEX, actorSource);
 const ix = buffer(GPUBufferUsage.INDEX, indices), palette = buffer(GPUBufferUsage.STORAGE, poses);
 const frameBuffer = buffer(GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST, null, FRAME_BYTES);
 const layerTexture = device.createTexture({size: [meta.layerSize, meta.layerSize, meta.layerCount], format: 'rgba8unorm-srgb',
  usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST});
 device.queue.writeTexture({texture: layerTexture}, layers, {bytesPerRow: meta.layerSize * 4, rowsPerImage: meta.layerSize},
  [meta.layerSize, meta.layerSize, meta.layerCount]);
 const whenPrepared = performance.now();
 const sampler = device.createSampler({addressModeU: 'repeat', addressModeV: 'repeat', magFilter: 'linear', minFilter: 'linear'});
 const common = device.createBindGroupLayout({entries: [
  {binding: 0, visibility: GPUShaderStage.VERTEX | GPUShaderStage.FRAGMENT | GPUShaderStage.COMPUTE, buffer: {type: 'uniform'}},
  {binding: 1, visibility: GPUShaderStage.FRAGMENT, texture: {viewDimension: '2d-array'}},
  {binding: 2, visibility: GPUShaderStage.FRAGMENT, sampler: {}},
  {binding: 3, visibility: GPUShaderStage.VERTEX | GPUShaderStage.COMPUTE, buffer: {type: 'read-only-storage'}},
 ]});
 const batchBindings = device.createBindGroupLayout({entries: [
  {binding: 0, visibility: GPUShaderStage.VERTEX, buffer: {type: 'read-only-storage'}},
  {binding: 1, visibility: GPUShaderStage.VERTEX, buffer: {type: 'uniform'}},
  {binding: 2, visibility: GPUShaderStage.VERTEX, buffer: {type: 'read-only-storage'}},
 ]});
 const computeBindings = device.createBindGroupLayout({entries: [
  {binding: 0, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'read-only-storage'}},
  {binding: 1, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'storage'}},
  {binding: 2, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'uniform'}},
  {binding: 3, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'storage'}},
 ]});
 const blendBindings = device.createBindGroupLayout({entries: [
  {binding: 0, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'read-only-storage'}},
  {binding: 1, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'storage'}},
  {binding: 2, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'uniform'}},
  {binding: 3, visibility: GPUShaderStage.COMPUTE, buffer: {type: 'storage'}},
 ]});
 const viewGroup = device.createBindGroup({layout: common, entries: [
  {binding: 0, resource: {buffer: frameBuffer}},
  {binding: 1, resource: layerTexture.createView({dimension: '2d-array'})},
  {binding: 2, resource: sampler},
  {binding: 3, resource: {buffer: palette}},
 ]});

 const shaders = device.createShaderModule({code: render, label: 'matched opaque rendering'});
 const compShader = device.createShaderModule({code: cull, label: 'frustum compaction'});
 const layout = device.createPipelineLayout({bindGroupLayouts: [common, batchBindings]});
 function vertexLayout(usePose) {
  const attributes = [
   {shaderLocation: 0, offset: 0, format: 'float32x3'}, {shaderLocation: 1, offset: 12, format: 'float32x3'},
   {shaderLocation: 2, offset: 24, format: 'float32x3'}, {shaderLocation: 3, offset: 36, format: 'float32x2'},
   {shaderLocation: 4, offset: 44, format: 'float32'},
  ];
  if (usePose) attributes.push({shaderLocation: 5, offset: 48, format: 'float32x4'}, {shaderLocation: 6, offset: 64, format: 'uint16x4'});
  return {arrayStride: usePose ? 72 : 48, attributes};
 }
 const renderPipeline = entryPoint => device.createRenderPipelineAsync({layout,
   vertex: {module: shaders, entryPoint, buffers: [vertexLayout(entryPoint !== 'solid')]},
   fragment: {module: shaders, entryPoint: 'shade', targets: [{format}]},
   primitive: {topology: 'triangle-list', cullMode: 'none'},
   depthStencil: {format: depthFormat, depthWriteEnabled: true, depthCompare: 'less'},
  });
 const [solid, actor, comp, resolvedActor, blendPoses] = await Promise.all([
  renderPipeline('solid'), renderPipeline('actor'),
  device.createComputePipelineAsync({layout: device.createPipelineLayout({bindGroupLayouts: [common, computeBindings]}),
   compute: {module: compShader, entryPoint: 'compact'}}),
  resolvePoses ? renderPipeline('resolvedActor') : null,
  resolvePoses ? device.createComputePipelineAsync({layout: device.createPipelineLayout({bindGroupLayouts: [common, blendBindings]}),
   compute: {module: device.createShaderModule({code: blend}), entryPoint: 'pose'}}) : null,
 ]);
 const pipelinesAt = performance.now();

 const inputs = instances(meta, districts, residents);
 const groups = [], preparedCells = new Map();
 const empty = buffer(GPUBufferUsage.STORAGE, null, 64);
 for (const {mesh, entries, ranges} of inputs) {
  const params = new ArrayBuffer(32);
  new Float32Array(params).set([...mesh.center, mesh.radius]);
  if (mesh.pose) new Uint32Array(params).set([mesh.pose.base, mesh.pose.joints, mesh.pose.frames, 0], 4);
  const settings = buffer(GPUBufferUsage.UNIFORM, params);
  const all = buffer(GPUBufferUsage.STORAGE, entries);
  const output = buffer(GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST, null, entries.byteLength);
  const args = buffer(GPUBufferUsage.INDIRECT | GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST | GPUBufferUsage.COPY_SRC,
   new Uint32Array([mesh.indexCount, 0, mesh.firstIndex, 0, 0]));
  const resolved = resolvePoses && mesh.pose ? buffer(GPUBufferUsage.STORAGE, null, entries.length / 8 * mesh.pose.joints * 64) : empty;
  const set = v => device.createBindGroup({layout: batchBindings, entries: [
   {binding: 0, resource: {buffer: v}}, {binding: 1, resource: {buffer: settings}},
   {binding: 2, resource: {buffer: resolved}},
  ]});
  const source = device.createBindGroup({layout: computeBindings, entries: [
   {binding: 0, resource: {buffer: all}}, {binding: 1, resource: {buffer: output}},
   {binding: 2, resource: {buffer: settings}}, {binding: 3, resource: {buffer: args}},
  ]});
  const poseSource = resolved !== empty ? device.createBindGroup({layout: blendBindings, entries: [
   {binding: 0, resource: {buffer: output}}, {binding: 1, resource: {buffer: resolved}},
   {binding: 2, resource: {buffer: settings}}, {binding: 3, resource: {buffer: args}},
  ]}) : null;
  const group = {mesh, entries, full: set(all), packed: set(output), source, args, output,
   staging: new Float32Array(entries.length), count: entries.length / 8,
   p: mesh.pose ? actor : solid, v: mesh.pose ? av : kv, poseSource};
  groups.push(group);
  for (const r of ranges) {
   const cell = `${r.x}/${r.z}`;
   if (!preparedCells.has(cell)) preparedCells.set(cell, {x: r.x, z: r.z, radius: 0, draws: []});
   const node = preparedCells.get(cell);
   node.radius = Math.max(node.radius, Math.hypot(...mesh.center) + mesh.radius + r.pad);
   node.draws.push({group, ...r});
  }
 }

 const bundle = () => device.createRenderBundleEncoder({colorFormats: [format], depthStencilFormat: depthFormat});
 function batch(pass, group, bindGroup, pipeline = group.p) {
  pass.setPipeline(pipeline);
  pass.setVertexBuffer(0, group.v);
  pass.setBindGroup(0, viewGroup);
  pass.setBindGroup(1, bindGroup);
  pass.setIndexBuffer(ix, 'uint32');
 }
 const offlineIndirect = bundle();
 for (const group of groups) {
  batch(offlineIndirect, group, group.packed);
  offlineIndirect.drawIndexedIndirect(group.args, 0);
 }
 const indirectBundle = offlineIndirect.finish();
 const resolvedBundle = resolvePoses ? (() => {
  const pass = bundle();
  for (const group of groups) {
   batch(pass, group, group.packed, group.poseSource ? resolvedActor : group.p);
   pass.drawIndexedIndirect(group.args, 0);
  }
  return pass.finish();
 })() : null;
 const cells = [...preparedCells.values()];
 for (const cell of cells) {
  const pass = bundle();
  for (const {group, count, first} of cell.draws) {
   batch(pass, group, group.full);
   pass.drawIndexed(group.mesh.indexCount, count, group.mesh.firstIndex, 0, first);
  }
  cell.bundle = pass.finish();
 }
 const readyAt = performance.now();
 const bytesTracked = {buffers: bytesAllocated, textures: layers.byteLength, depthEstimate: 4 * width * height};
 const frameData = new Float32Array(FRAME_BYTES / 4);
 const copyStride = Math.ceil(width * 4 / 256) * 256;

 function begin(frame, variant) {
  const c = camera(frame, width / height, variant, route);
  frameData.set(c.matrix); frameData.set(c.planes, 16); frameData.set(c.eye, 40); frameData[43] = frame / 30;
  device.queue.writeBuffer(frameBuffer, 0, frameData);
  return c;
 }

 function collect(group, p, output, visit) {
  const {entries, mesh} = group;
  const [x, y, z] = mesh.center;
  let count = 0;
  for (let i = 0; i < entries.length; i += 8) {
   if (!inView(p, entries[i] + x, entries[i + 1] + y, entries[i + 2] + z, mesh.radius)) continue;
   if (output) for (let k = 0; k < 8; k++) output[count * 8 + k] = entries[i + k];
   if (visit) visit(i / 8);
   count++;
  }
  return count;
 }

 function encode(kind, frame, variant, timer, capture = null) {
  const view = begin(frame, variant);
  const commands = device.createCommandEncoder();
  const indirect = kind.startsWith('gpu');
  if (indirect) {
   for (const group of groups) commands.clearBuffer(group.args, 4, 4);
   const pass = commands.beginComputePass(timer ? {timestampWrites: {querySet: timer.query, beginningOfPassWriteIndex: 0, endOfPassWriteIndex: 1}} : {});
   pass.setPipeline(comp); pass.setBindGroup(0, viewGroup);
   for (const group of groups) {
    pass.setBindGroup(1, group.source);
    pass.dispatchWorkgroups(Math.ceil(group.count / 64));
   }
   if (kind === 'gpu-pose') {
    pass.setPipeline(blendPoses);
    for (const group of groups) if (group.poseSource) {
     pass.setBindGroup(1, group.poseSource);
     pass.dispatchWorkgroups(Math.ceil(group.mesh.pose.joints / 16), Math.ceil(group.count / 4));
    }
   }
   pass.end();
  }
  const target = context.getCurrentTexture();
  const colour = target.createView();
  const pass = commands.beginRenderPass({colorAttachments: [{view: colour, loadOp: 'clear', clearValue: CLEAR, storeOp: 'store'}],
   depthStencilAttachment: {view: depth.createView(), depthClearValue: 1, depthLoadOp: 'clear', depthStoreOp: 'discard'},
   timestampWrites: timer ? {querySet: timer.query, beginningOfPassWriteIndex: 2, endOfPassWriteIndex: 3} : undefined});
  const stats = {calls: 0, triangles: 0, instances: 0, uploadedBytes: FRAME_BYTES};
  function account(group, count, draws = 1) {
   stats.calls += draws;
   stats.instances += count;
   stats.triangles += count * group.mesh.indexCount / 3;
  }
  if (kind === 'cells') {
   const visible = [];
   for (const cell of cells) if (inView(view.planes, cell.x, 0, cell.z, cell.radius)) {
    visible.push(cell.bundle);
    for (const {group, count} of cell.draws) account(group, count);
   }
   pass.executeBundles(visible);
  } else if (kind === 'gpu-bundle' || kind === 'gpu-pose') {
   pass.executeBundles([kind === 'gpu-pose' ? resolvedBundle : indirectBundle]);
   stats.calls = groups.length;
  } else for (const group of groups) {
   const mesh = group.mesh;
   if (kind === 'all') {
    batch(pass, group, group.full);
    pass.drawIndexed(mesh.indexCount, group.count, mesh.firstIndex);
    account(group, group.count);
   } else if (kind === 'gpu') {
    batch(pass, group, group.packed);
    pass.drawIndexedIndirect(group.args, 0);
    stats.calls++;
   } else if (kind === 'cpu') {
    const n = collect(group, view.planes, group.staging);
    if (!n) continue;
    device.queue.writeBuffer(group.output, 0, group.staging, 0, n * 8);
    batch(pass, group, group.packed);
    pass.drawIndexed(mesh.indexCount, n, mesh.firstIndex);
    account(group, n);
    stats.uploadedBytes += n * 32;
   } else if (kind === 'objects') {
    let first = true;
    const n = collect(group, view.planes, null, i => {
     if (first) {batch(pass, group, group.full); first = false}
     pass.drawIndexed(mesh.indexCount, 1, mesh.firstIndex, 0, i);
    });
    account(group, n, n);
   } else throw new Error(`Unknown mode ${kind}`);
  }
  pass.end();
  if (timer) {
   // The first pair has no writes in CPU modes. Resolve only written slots.
   const queryOffset = indirect ? 0 : 2;
   const count = indirect ? 4 : 2;
   commands.resolveQuerySet(timer.query, queryOffset, count, timer.resolve, 0);
   commands.copyBufferToBuffer(timer.resolve, 0, timer.read, 0, count * 8);
  }
  if (capture?.pixels) commands.copyTextureToBuffer({texture: target}, {buffer: capture.pixels, bytesPerRow: copyStride, rowsPerImage: height}, [width, height]);
  if (capture?.counts && indirect) {
   for (let i = 0; i < groups.length; i++) commands.copyBufferToBuffer(groups[i].args, 4, capture.counts, i * 4, 4);
  }
  device.queue.submit([commands.finish()]);
  return stats;
 }

 const gpuSlots = timestamps ? [0, 1, 2, 3].map(() => ({query: device.createQuerySet({type: 'timestamp', count: 4}),
  resolve: buffer(GPUBufferUsage.QUERY_RESOLVE | GPUBufferUsage.COPY_SRC, null, 32),
  read: buffer(GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST, null, 32), free: true})) : [];

 async function timeQueries(slot, kind, stats) {
  try {
   await slot.read.mapAsync(GPUMapMode.READ);
   const ts = new BigUint64Array(slot.read.getMappedRange());
   const gpu = i => Number(ts[i + 1] - ts[i]) / 1e6;
   if (kind.startsWith('gpu')) {
    const [c, r] = [gpu(0), gpu(2)];
    if (c >= 0 && r >= 0 && c + r < 10000) {stats.computeMs.push(c); stats.renderMs.push(r); stats.gpuMs.push(c + r)}
   } else {
    const r = gpu(0);
    if (r >= 0 && r < 10000) {stats.renderMs.push(r); stats.gpuMs.push(r)}
   }
   slot.read.unmap();
  } finally {slot.free = true}
 }

 async function run({kind, frames, inFlightLimit = 2}) {
  const warm = 30;
  for (let i = 0; i < warm; i++) {await nextFrame(); encode(kind, i, 0, null); await device.queue.onSubmittedWorkDone()}
  const series = {frameMs: [], cpuSubmitMs: [], gpuMs: [], computeMs: [], renderMs: [], drawCommands: [], triangles: [], uploadedBytes: []};
  let inFlight = 0, skipped = 0, last, start, end;
  const pending = [];
  for (let i = 0; i < frames;) {
   const stamp = await nextFrame();
   if (inFlight >= inFlightLimit) {skipped++; continue}
   if (last !== undefined) series.frameMs.push(stamp - last);
   if (start === undefined) start = stamp;
   last = end = stamp;
   const timer = i % 5 === 0 ? gpuSlots.find(s => s.free) : null;
   if (timer) timer.free = false;
   const t = performance.now();
   const n = encode(kind, i++, 0, timer);
   series.cpuSubmitMs.push(performance.now() - t);
   series.drawCommands.push(n.calls);
   if (n.triangles) series.triangles.push(n.triangles);
   series.uploadedBytes.push(n.uploadedBytes);
   if (timer) pending.push(timeQueries(timer, kind, series));
   inFlight++;
   device.queue.onSubmittedWorkDone().then(() => inFlight--);
  }
  await device.queue.onSubmittedWorkDone();
  await Promise.all(pending);
  assertValid();
  return {frames, inFlightLimit, skippedRaf: skipped, elapsedMs: +(end - start).toFixed(2), fps: +((frames - 1) * 1000 / (end - start)).toFixed(2),
   over16: series.frameMs.filter(x => x > 1000 / 60).length,
   over33: series.frameMs.filter(x => x > 1000 / 30).length,
   over100: series.frameMs.filter(x => x > 100).length, series};
 }

 async function shot(kind, f, variant) {
  const pixels = buffer(GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST, null, copyStride * height);
  const counts = buffer(GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST, null, groups.length * 4);
  const stats = encode(kind, f, variant, null, {pixels, counts});
  await Promise.all([pixels.mapAsync(GPUMapMode.READ), counts.mapAsync(GPUMapMode.READ)]);
  const bytes = new Uint8Array(pixels.getMappedRange().slice(0));
  const drawn = new Uint32Array(counts.getMappedRange().slice(0));
  if (kind.startsWith('gpu')) {
   stats.instances = drawn.reduce((sum, n) => sum + n, 0);
   stats.triangles = drawn.reduce((sum, n, i) => sum + n * groups[i].mesh.indexCount / 3, 0);
  }
  pixels.destroy(); counts.destroy();
  assertValid();
  return {bytes, stats};
 }

 async function proof(modes) {
  const checks = [];
  for (const [i, frame] of [0, 41, 99, 166, 239].entries()) {
   const reference = await shot('all', frame, i);
   const p = camera(frame, width / height, i, route).planes;
   const cpuInstances = groups.reduce((sum, g) => sum + collect(g, p), 0);
   for (const kind of modes) {
    const {bytes, stats} = await shot(kind, frame, i);
    const diff = pixelDelta(reference.bytes, bytes, width, height, copyStride);
    const sameSelection = kind === 'cells' || kind === 'all' || cpuInstances === stats.instances;
    checks.push({frame, variant: i, kind, cpuInstances, ...stats, ...diff});
    if (!sameSelection || diff.differing > width * height * .0002 || diff.active < width * height * .08) {
     throw new Error('Render equivalence gate failed ' + JSON.stringify(checks.at(-1)));
    }
   }
   if (i === 2) {
    const pic = document.createElement('canvas');
    pic.width = width; pic.height = height;
    const paint = pic.getContext('2d'), img = paint.createImageData(width, height);
    const swizzle = format === 'bgra8unorm' ? [2, 1, 0, 3] : [0, 1, 2, 3];
    for (let row = 0; row < height; row++) for (let col = 0; col < width * 4; col += 4) {
     for (let c = 0; c < 4; c++) img.data[row * width * 4 + col + c] = reference.bytes[row * copyStride + col + swizzle[c]];
    }
    paint.putImageData(img, 0, 0);
    canvas.hidden = true;
    document.body.append(pic);
   }
  }
  return checks;
 }

 const {vendor, architecture, description, device: adapterId} = adapter.info;
 const info = {adapter: {vendor, architecture, description, adapterId}, timestamps,
  counts: {meshGroups: groups.length, cells: cells.length, buildings: districts * meta.buildingCount, residents,
   allInstances: groups.reduce((sum, g) => sum + g.count, 0)},
  allocations: bytesTracked,
  startupMs: {fetchMs: downloadedAt - fetchEndBefore, resourceBuildMs: whenPrepared - downloadedAt,
   pipelineMs: pipelinesAt - whenPrepared, commandPreparationMs: readyAt - pipelinesAt, totalMs: readyAt - timeStart}};
 return {info, run, proof};
}
