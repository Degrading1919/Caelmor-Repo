// Browser module selected only by the compiled experiment installation.
// Asset ownership transfers from prefetch to the regular residency manager.
let ticket = null;
const counts = {requests: 0, cancelled: 0, failures: 0, peakQueuedBytes: 0, shore: 0, town: 0, misses: 0, fetchMs: []};
globalThis.installedScene = {prepare, cancel, counts};

export function prepare() {
 if (ticket) return ticket.done;
 const request = {abort: new AbortController(), ready: new Map(), started: performance.now(), settled: false};
 ticket = request;
 counts.requests++;
 const start = performance.now(), signal = request.abort.signal;
 const get = async path => {
  const r = await fetch(`/installed/${path}`, {signal});
  if (!r.ok) throw new Error(`Installed resource missing (${r.status})`);
  return r;
 };
 request.done = (async () => {
  try {
   const scene = await (await get('scene.json')).json();
   for (const kind of ['shore','town']) {
    const parts = scene.entries.filter(e => e.kind === kind);
    if (!parts.length) continue;
    const blobs = [];
    for (let i = 0; i < parts.length; i += 3) {
     const packets = await Promise.all(parts.slice(i, i + 3).map(async part => {
      const bytes = await (await get(part.file)).arrayBuffer();
      if (bytes.byteLength !== part.bytes) throw new Error(`Incomplete scene chunk ${part.file}`);
      return bytes;
     }));
     blobs.push(...packets);
     const retained = blobs.reduce((n, b) => n + b.byteLength, 0) + [...request.ready.values()].reduce((n, v) => n + v.bytes, 0);
     counts.peakQueuedBytes = Math.max(counts.peakQueuedBytes, retained);
    }
    if (ticket !== request) return;
    request.ready.set(kind, {blobs, bytes: blobs.reduce((n,b) => n + b.byteLength, 0), scene});
   }
   counts.fetchMs.push(+(performance.now() - start).toFixed(2));
   if (counts.fetchMs.length > 32) counts.fetchMs.shift();
  } catch (e) {
   if (e.name !== 'AbortError') {counts.failures++; console.warn(e.message)}
  } finally {request.settled = true}
 })();
 return request.done;
}

// A nearby client can keep rendering while the pack read completes. A cold
// start or a failed read always has the procedural recovery path available.
export function canBuild() {return !ticket || ticket.settled || performance.now() - ticket.started >= 3000}

export function cancel() {
 if (!ticket) return;
 ticket.abort.abort();
 ticket.ready.clear();
 ticket = null;
 counts.cancelled++;
}

export function take(kind) {
 const found = ticket?.ready.get(kind);
 if (found) {ticket.ready.delete(kind); counts[kind]++}
 else counts.misses++;
 return found;
}

export function* restoreTree(bytes, T, materialFor) {
 const padded = new DataView(bytes).getUint32(0, true);
 const {metadata, ranges} = JSON.parse(new TextDecoder().decode(new Uint8Array(bytes, 4, padded)));
 const types = {Float32Array, Uint16Array, Uint32Array, Uint8Array};
 const attribute = ({part, type, itemSize, normalized}) => {
  const {start, size} = ranges[part], A = types[type];
  if (!A) throw new Error('Unknown compiled vertex format');
  return new T.BufferAttribute(new A(bytes, 4 + padded + start, size / A.BYTES_PER_ELEMENT), itemSize, normalized);
 };
 function* node(d) {
  let o;
  if (d.g) {
   const geometry = new T.BufferGeometry();
   for (const [key, a] of Object.entries(d.g.attributes)) geometry.setAttribute(key, attribute(a));
   if (d.g.index) geometry.setIndex(attribute(d.g.index));
   if (d.g.sphere) geometry.boundingSphere = new T.Sphere(new T.Vector3(...d.g.sphere.slice(0, 3)), d.g.sphere[3]);
   o = new T.Mesh(geometry, materialFor(d.g.material, d.name));
  } else o = new T.Group();
  const {name, castShadow, receiveShadow, frustumCulled, visible, renderOrder, userData} = d;
  Object.assign(o, {name, castShadow, receiveShadow, frustumCulled, visible, renderOrder, userData});
  o.layers.mask = d.layers;
  o.position.fromArray(d.position); o.quaternion.fromArray(d.rotation); o.scale.fromArray(d.scale);
  yield;
  for (const child of d.children) o.add(yield* node(child));
  return o;
 }
 return yield* node(metadata);
}
