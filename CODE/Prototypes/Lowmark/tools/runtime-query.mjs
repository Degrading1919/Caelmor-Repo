// Same search order, bounds, tie rules and arithmetic as core/world.js.
// Cache segment scalars to remove the per-candidate point destructuring and
// repeated subtraction in the hot inner loop. Used only by benchmarks.
export function packedLineQuery() {
 const {ceil, floor, hypot, max, min, sign, sqrt} = Math;
 function prepare(line) {
  const segments = new Float64Array(line.p.length * 5);
  for (let i = 1; i < line.p.length; i++) {
   const [a, b] = line.p[i - 1], [c, d] = line.p[i], u = c - a, v = d - b;
   segments.set([a, b, u, v, u * u + v * v], i * 5);
  }
  return segments;
 }
 function near(line, segments, x, z, reach) {
  const {cell, cells, map} = line;
  const rings = ceil(reach / cell), cx = floor(x / cell), cz = floor(z / cell);
  if (cx + rings < cells[0] || cx - rings > cells[2] || cz + rings < cells[1] || cz - rings > cells[3]) {
   return {d: Infinity, s: 0, side: 0, i: 0};
  }
  const mark = line.mark ||= new Uint32Array(line.p.length);
  const stamp = line.stamp = (line.stamp + 1) >>> 0 || 1;
  let best = Infinity, index = 0, fraction = 0, dxBest = 0, dzBest = 0;
  for (let ring = 0; ring <= rings; ring++) {
   for (let ix = cx - ring; ix <= cx + ring; ix++) {
    const edge = ix === cx - ring || ix === cx + ring;
    for (let iz = cz - ring; iz <= cz + ring; iz += edge ? 1 : 2 * ring) {
     const list = map.get(ix * 100003 + iz);
     if (list) for (const i of list) {
      if (mark[i] === stamp) continue;
      mark[i] = stamp;
      const slot = i * 5;
      const px = x - segments[slot], pz = z - segments[slot + 1];
      const u = segments[slot + 2], v = segments[slot + 3];
      const t = max(0, min(1, (px * u + pz * v) / segments[slot + 4]));
      const dx = px - u * t, dz = pz - v * t, distance = hypot(dx, dz);
      if (distance < best || distance === best && i < index) {
       best = distance; index = i; fraction = t; dxBest = dx; dzBest = dz;
      }
     }
     if (ring === 0) break;
    }
   }
   if (best <= ring * cell) break;
  }
  if (best === Infinity) return {d: Infinity, s: 0, side: 0, i: 0};
  const slot = index * 5, u = segments[slot + 2], v = segments[slot + 3];
  return {d: best, s: line.s[index - 1] + fraction * sqrt(segments[slot + 4]), side: sign(u * dzBest - v * dxBest), i: index};
 }
 return {prepare, near};
}

export async function routePackedLine(context) {
 await context.route('**/core/world.js', async route => {
  const response = await route.fetch();
  const source = await response.text();
  if (!source.includes('export class Line {')) {await route.abort(); return}
  const extension = `
const benchmarkLine = (${packedLineQuery.toString()})();
const benchmarkLineSegments = new WeakMap();
Line.prototype.near = function (x, z, reach = 30) {
 let segments = benchmarkLineSegments.get(this);
 if (!segments) {segments = benchmarkLine.prepare(this); benchmarkLineSegments.set(this, segments)}
 return benchmarkLine.near(this, segments, x, z, reach);
};`;
  await route.fulfill({response, body: source + extension});
 });
}
