// Shared by the browser runtime and the offline parity checks. Column major.
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm = a => {const l = Math.hypot(...a); return a.map(x => x / l)};
const radians = degrees => degrees * Math.PI / 180;

export function camera(frame, aspect, variant = 0, route = 'sweep') {
 const t = frame / 120;
 const market = route === 'market';
 const yaw = market ? -.78 + .47 * Math.sin(t * 1.9 + variant * 1.7) : Math.PI * (t * .83 + .51 + variant * .36);
 const pitch = market ? radians(22 + 13 * Math.sin(t * .83 + variant * 1.4) ** 2) : radians(12 + 56 * (.5 + .5 * Math.sin(t * .94 + variant * 1.6)));
 const radius = market ? 16 + 4 * Math.cos(t * .91 + variant * 2.3) ** 2 : 3.3 + 16.7 * (.5 + .5 * Math.sin(t * 1.11 + variant * .9));
 const focus = market ? [-14 + Math.sin(t * .87) * 26, 1.55, 20 + Math.sin(t * 1.13) * 9] : [Math.sin(t * .85) * 68, 1.55, Math.sin(t * 1.31) * 59];
 const z = [Math.cos(yaw) * Math.cos(pitch), Math.sin(pitch), Math.sin(yaw) * Math.cos(pitch)];
 const x = norm([z[2], 0, -z[0]]);
 const y = [z[1] * x[2], z[2] * x[0] - z[0] * x[2], -z[1] * x[0]];
 const eye = focus.map((v, i) => v + z[i] * radius);
 const tx = -dot(x, eye), ty = -dot(y, eye), tz = -dot(z, eye);
 const f = 1 / Math.tan(radians(58) / 2), near = .082, far = 288;
 const d = far / (near - far), e = near * far / (near - far);
 const matrix = new Float32Array(16);
 for (let i = 0; i < 4; i++) {
  matrix[i * 4] = (i === 3 ? tx : x[i]) * f / aspect;
  matrix[i * 4 + 1] = (i === 3 ? ty : y[i]) * f;
  matrix[i * 4 + 2] = (i === 3 ? tz : z[i]) * d + (i === 3 ? e : 0);
  matrix[i * 4 + 3] = -(i === 3 ? tz : z[i]);
 }
 const planes = new Float32Array(24);
 const rows = [[3, 0, 1], [3, 0, -1], [3, 1, 1], [3, 1, -1], [2, 2, 0], [3, 2, -1]];
 for (let p = 0; p < rows.length; p++) {
  const [a, b, sign] = rows[p];
  const values = [0, 4, 8, 12].map(i => matrix[i + a] + sign * matrix[i + b]);
  const length = Math.hypot(...values.slice(0, 3));
  for (let i = 0; i < 4; i++) planes[p * 4 + i] = values[i] / length;
 }
 return {matrix, planes, eye};
}

export function inView(p, x, y, z, r) {
 // Expand the bounds slightly so FP rounding cannot remove edge geometry.
 for (let i = 0; i < 24; i += 4) {
  if (p[i] * x + p[i + 1] * y + p[i + 2] * z + p[i + 3] < -r - .001) return false;
 }
 return true;
}

export function random(seed) {
 let s = seed >>> 0;
 return () => {s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296};
}

// District repetition is deliberate. Two figures, multiple clips/equipment and
// the same authored ground/building meshes are kept in every renderer case.
export function instances(meta, districts, residents) {
 const rng = random(12613);
 const side = Math.sqrt(districts);
 if (!Number.isInteger(side) || side % 2 !== 1) throw new Error('Use an odd square district count');
 const cells = [];
 for (let z = -(side - 1) / 2; z <= (side - 1) / 2; z++) {
  for (let x = -(side - 1) / 2; x <= (side - 1) / 2; x++) cells.push([x * 152, z * 152]);
 }
 const result = meta.meshes.map(mesh => ({mesh, entries: [], ranges: []}));
 const actors = result.filter(item => item.mesh.pose);
 for (const [cx, cz] of cells) {
  for (const group of result.filter(item => !item.mesh.pose)) {
   group.ranges.push({first: group.entries.length / 8, count: 1, x: cx, z: cz, pad: 0});
   group.entries.push(cx, 0, cz, 0, 0, 0, 0, 0);
  }
 }
 // Most residents occupy the central district. Others populate surrounding lots.
 // A road-and-square distribution keeps many figures inside a gameplay camera.
 const local = [0, -38, 33, -65, 63];
 const sorted = new Map(actors.map(actor => [actor, cells.map(() => [])]));
 for (let n = 0; n < residents; n++) {
  const actor = actors[n % actors.length];
  const cell = n % 5 < 3 ? (cells.length - 1) / 2 : Math.floor(rng() * cells.length);
  const [cx, cz] = cells[cell];
  const lane = local[Math.floor(rng() * local.length)];
  const along = (rng() - .5) * 110;
  const across = (rng() - .5) * 9;
  const vertical = n % 2 === 0;
  const x = cx + (vertical ? lane + across : along), z = cz + (vertical ? along : lane + across);
  const mx = vertical ? 0 : n % 4 ? 1.6 : -1.6, mz = vertical ? (n % 4 ? 1.6 : -1.6) : 0;
  const heading = Math.atan2(mx, mz);
  const clip = n % 11 === 0 ? 2 : n % 3 === 0 ? 0 : 1;
  sorted.get(actor)[cell].push(x, 0, z, heading, mx, mz, rng(), clip);
 }
 for (const actor of actors) {
  for (let i = 0; i < cells.length; i++) {
   const values = sorted.get(actor)[i];
   if (!values.length) continue;
   const [x, z] = cells[i];
   actor.ranges.push({first: actor.entries.length / 8, count: values.length / 8, x, z, pad: 86});
   actor.entries.push(...values);
  }
 }
 for (const group of result) group.entries = new Float32Array(group.entries);
 return result.filter(group => group.entries.length);
}
