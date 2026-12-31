// Minimap: the world itself seen from straight above. Each 48 m square is
// rendered once with an orthographic camera into a small target and read back
// into a 2D canvas tile, so the map shows the real roofs, roads, water and
// fields in each location's own light. Tiles are made one at a time, only on a
// quiet frame (or all at once behind the loading screen), and re-made when a
// location finishes building. In play, a single in-flight readback keeps the
// GPU fence off the frame's synchronous path. Per frame the map draws a few
// rotated tiles plus dots for NPCs, enemies, other players and quests. The map
// turns with the camera; the compass shows north and resets the view to
// north when clicked. Clicking the map walks there.
import * as T from 'three';

const S = 48, PX = 128;                      // tile metres, tile pixels
let R = 34;                                  // map radius in metres (pt3: the wheel zooms the map, 18 to 64 m)
// World north (layout/build.py: north = (x - z) / sqrt 2) as a camera yaw.
export const NORTH_YAW = -Math.PI / 4;
const lut = new Uint8ClampedArray(256);
for (let i = 0; i < 256; i++) {
 // Linear to display, with the finishing pass's grade (whisperflow/finish.js).
 const c = Math.min(1, Math.pow(i / 255, 1.07) * 1.17 + .006);
 lut[i] = 255 * (c <= .0031308 ? c * 12.92 : 1.055 * Math.pow(c, 1 / 2.4) - .055);
}

export function minimap({renderer: r, scene, world, places, canvas, compass, hide = () => [], busy = () => 0, clip, onWalk, onNorth, onClickMap}) {
 const g = canvas.getContext('2d');
 const rt = new T.WebGLRenderTarget(PX, PX);
 const ortho = new T.OrthographicCamera(-S / 2, S / 2, S / 2, -S / 2, 1, 400);
 ortho.up.set(0, 0, -1);
 const buf = new Uint8Array(PX * PX * 4);
 const pendingPixels = new Uint8Array(buf.length);
 const tiles = new Map();
 let epoch = 0, sig = '', lastMake = -9, size = 0, yaw = 0, cx = 0, cz = 0, k = 1, pending = false;
 function readTile(i, j, pixels, asynchronous) {
  const x = (i + .5) * S, z = (j + .5) * S, y = world.ground(x, z) + 150;
  ortho.position.set(x, y, z); ortho.lookAt(x, y - 1, z); ortho.updateMatrixWorld();
  const fog = scene.fog, density = fog?.density, clipped = clip?.value, hidden = hide().filter(o => o && o.visible);
  if (fog) fog.density = 0;
  if (clip) clip.value = 0;
  for (const o of hidden) o.visible = false;
  const before = r.getRenderTarget();
  const info = r.info.render, was = [info.calls, info.triangles, info.points, info.lines];
  try {
   r.setRenderTarget(rt);
   r.render(scene, ortho);
   if (asynchronous) return r.readRenderTargetPixelsAsync(rt, 0, 0, PX, PX, pixels);
   r.readRenderTargetPixels(rt, 0, 0, PX, PX, pixels);
   return pixels;
  } finally {
   r.setRenderTarget(before);
   // Keep the frame counters about the player's view (probes read them).
   [info.calls, info.triangles, info.points, info.lines] = was;
   if (fog) fog.density = density;
   if (clip) clip.value = clipped;
   for (const o of hidden) o.visible = true;
  }
 }
 function storeTile(i, j, pixels, capturedEpoch) {
  const key = i + ',' + j;
  let t = tiles.get(key);
  if (t?.epoch >= capturedEpoch) return;
  if (!t) {const c = document.createElement('canvas'); c.width = c.height = PX; t = {c, img: c.getContext('2d').createImageData(PX, PX)}; tiles.set(key, t)}
  const d = t.img.data;
  for (let row = 0; row < PX; row++) {
   const src = (PX - 1 - row) * PX * 4, dst = row * PX * 4;
   for (let a = 0; a < PX * 4; a += 4) {d[dst + a] = lut[pixels[src + a]]; d[dst + a + 1] = lut[pixels[src + a + 1]]; d[dst + a + 2] = lut[pixels[src + a + 2]]; d[dst + a + 3] = 255}
  }
  t.c.getContext('2d').putImageData(t.img, 0, 0); t.epoch = capturedEpoch;
 }
 async function refreshTile(i, j) {
  const capturedEpoch = epoch;
  pending = true;
  try {
   const pixels = await readTile(i, j, pendingPixels, true);
   if (pixels) storeTile(i, j, pixels, capturedEpoch);
  } catch (error) {
   console.warn('Minimap tile readback failed', error);
  } finally {
   pending = false;
  }
 }
 // The nearest missing or out-of-date tile around (x, z).
 function want(x, z, reach) {
  let best = null, bd = Infinity;
  const i0 = Math.floor((x - reach) / S), i1 = Math.floor((x + reach) / S), j0 = Math.floor((z - reach) / S), j1 = Math.floor((z + reach) / S);
  for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
   const t = tiles.get(i + ',' + j);
   if (t && t.epoch === epoch) continue;
   const d = Math.hypot((i + .5) * S - x, (j + .5) * S - z);
   if (d < bd) {bd = d; best = [i, j]}
  }
  return best;
 }
 const api = {
  tiles,
  get radius() {return R},
  // All tiles around a point now (behind the loading screen).
  prime(x, z) {
   let n = 0, w;
   while (n < 16 && (w = want(x, z, R + S * .5))) {
    const [i, j] = w;
    storeTile(i, j, readTile(i, j, buf, false), epoch);
    n++;
   }
   return n;
  },
  update(t, dt, s) {
   const st = places.list.map(p => p.state).join();
   if (st !== sig) {sig = st; epoch++}
   // Not while land or a location is still arriving: the square would be drawn bare.
   if (!pending && t - lastMake > .35 && dt < .021 && !busy()) {
    const w = want(s.x, s.z, R + S * .5);
    if (w) {refreshTile(...w); lastMake = t}
   }
   const rect = canvas.getBoundingClientRect(), px = Math.round(rect.width * Math.min(2, devicePixelRatio));
   if (!px) return;
   if (px !== size) {size = canvas.width = canvas.height = px}
   yaw = s.yaw; cx = s.x; cz = s.z; k = size / 2 / R;
   g.save();
   g.fillStyle = '#26301f'; g.fillRect(0, 0, size, size);
   g.beginPath(); g.arc(size / 2, size / 2, size / 2, 0, 7); g.clip();
   g.translate(size / 2, size / 2); g.rotate(yaw);
   g.imageSmoothingEnabled = true;
   const i0 = Math.floor((cx - R * 1.5) / S), i1 = Math.floor((cx + R * 1.5) / S), j0 = Math.floor((cz - R * 1.5) / S), j1 = Math.floor((cz + R * 1.5) / S);
   for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
    const tile = tiles.get(i + ',' + j); if (!tile) continue;
    g.drawImage(tile.c, (i * S - cx) * k, (j * S - cz) * k, S * k + 1, S * k + 1);
   }
   const dot = (x, z, fill, rad = 2.6) => {
    const u = (x - cx) * k, v = (z - cz) * k; if (u * u + v * v > (size / 2) ** 2) return;
    g.beginPath(); g.arc(u, v, rad * size / 190, 0, 7); g.fillStyle = fill; g.fill(); g.lineWidth = size / 190; g.strokeStyle = '#000'; g.stroke();
   };
   for (const d of s.dots) dot(d.x, d.z, d.c, d.r);
   // Quest starts: a small banner.
   for (const q of s.quests || []) {
    const u = (q.x - cx) * k, v = (q.z - cz) * k, m = size / 2 - 9 * size / 190, d = Math.hypot(u, v), f = d > m ? m / d : 1;
    g.save(); g.translate(u * f, v * f); g.rotate(-yaw); const e = size / 190;
    g.beginPath(); g.moveTo(-5 * e, -7 * e); g.lineTo(5 * e, -7 * e); g.lineTo(5 * e, 4 * e); g.lineTo(0, 8 * e); g.lineTo(-5 * e, 4 * e); g.closePath();
    g.fillStyle = '#3f8fd0'; g.fill(); g.lineWidth = 1.4 * e; g.strokeStyle = '#06121c'; g.stroke();
    g.fillStyle = '#fff'; g.fillRect(-1 * e, -4.5 * e, 2 * e, 6 * e); g.restore();
   }
   // Recovery packs (this player's own, after a death): a tied bundle, held to
   // the rim when out of range so the way back always shows.
   for (const q of s.packs || []) {
    const u = (q.x - cx) * k, v = (q.z - cz) * k, m = size / 2 - 9 * size / 190, d = Math.hypot(u, v), f = d > m ? m / d : 1;
    g.save(); g.translate(u * f, v * f); g.rotate(-yaw); const e = size / 190, pulse = 1 + .12 * Math.sin(t * 5);
    g.scale(pulse, pulse);
    g.beginPath(); g.moveTo(-6 * e, -2 * e); g.quadraticCurveTo(0, -9 * e, 6 * e, -2 * e); g.quadraticCurveTo(9 * e, 7 * e, 0, 7 * e); g.quadraticCurveTo(-9 * e, 7 * e, -6 * e, -2 * e);
    g.fillStyle = '#d9a64e'; g.fill(); g.lineWidth = 1.5 * e; g.strokeStyle = '#1a0f05'; g.stroke();
    g.beginPath(); g.moveTo(-5 * e, -2 * e); g.quadraticCurveTo(0, 1 * e, 5 * e, -2 * e); g.strokeStyle = '#5a3a1c'; g.stroke();
    g.restore();
   }
   // WS4 lesson hint: a bobbing yellow arrow over the place the current instruction
   // names, held to the rim (pointing out) when it is beyond the map.
   if (s.hint) {
    const u = (s.hint.x - cx) * k, v = (s.hint.z - cz) * k, m = size / 2 - 10 * size / 190, d = Math.hypot(u, v), out = d > m, f = out ? m / d : 1, e = size / 190;
    g.save(); g.translate(u * f, v * f);
    if (s.hint.flag && !out) {
     // Lessons off (WS5): a small quest flag on its pole instead of the bobbing arrow.
     g.rotate(-yaw); g.scale(1.7, 1.7); g.lineWidth = 1.3 * e; g.strokeStyle = '#2a1a00';   // big enough to spot at a glance
     g.beginPath(); g.moveTo(0, 3 * e); g.lineTo(0, -10 * e); g.stroke();
     g.beginPath(); g.moveTo(0, -10 * e); g.lineTo(8 * e, -7 * e); g.lineTo(0, -4 * e); g.closePath(); g.fillStyle = '#ffd23a'; g.fill(); g.stroke(); g.restore();
    } else {
    // pt3: the way to a goal beyond the map (Brookhollow after the crossing) is a larger,
    // pulsing rim arrow, so it reads at a glance until the player arrives.
    if (out) {g.rotate(Math.atan2(v, u) - Math.PI / 2); const p = 1.45 + .12 * Math.sin(t * 4); g.scale(p, p)} else {g.rotate(-yaw); g.translate(0, -(5 + 2 * Math.sin(t * 6)) * e)}
    g.beginPath(); g.moveTo(0, 7 * e); g.lineTo(6 * e, -1 * e); g.lineTo(2.4 * e, -1 * e); g.lineTo(2.4 * e, -8 * e); g.lineTo(-2.4 * e, -8 * e); g.lineTo(-2.4 * e, -1 * e); g.lineTo(-6 * e, -1 * e); g.closePath();
    g.fillStyle = '#ffd23a'; g.fill(); g.lineWidth = 1.5 * e; g.strokeStyle = '#2a1a00'; g.stroke(); g.restore();
}
   }
   // The player's arrow, pointing the way the figure faces.
   g.save(); g.rotate(-s.facing); const e = size / 190;
   g.beginPath(); g.moveTo(0, 7 * e); g.lineTo(5 * e, -5 * e); g.lineTo(0, -2.5 * e); g.lineTo(-5 * e, -5 * e); g.closePath();
   g.fillStyle = '#fff'; g.fill(); g.lineWidth = 1.5 * e; g.strokeStyle = '#000'; g.stroke(); g.restore();
   g.restore();
   // Rim shading.
   const rg = g.createRadialGradient(size / 2, size / 2, size * .38, size / 2, size / 2, size / 2);
   rg.addColorStop(0, '#0000'); rg.addColorStop(1, '#0007');
   g.fillStyle = rg; g.beginPath(); g.arc(size / 2, size / 2, size / 2, 0, 7); g.fill();
   // Compass needle: the screen direction of world north.
   const nx = .7071, nz = -.7071, sx = nx * Math.cos(yaw) - nz * Math.sin(yaw), sy = nx * Math.sin(yaw) + nz * Math.cos(yaw);
   compass.style.transform = 'rotate(' + Math.atan2(sx, -sy).toFixed(3) + 'rad)';
  }
 };
 canvas.addEventListener('click', e => {
  const rect = canvas.getBoundingClientRect(), u = (e.clientX - rect.left - rect.width / 2) * (size / rect.width), v = (e.clientY - rect.top - rect.height / 2) * (size / rect.width);
  if (u * u + v * v > (size / 2) ** 2) return;
  const c = Math.cos(-yaw), s = Math.sin(-yaw), wx = (u * c - v * s) / k, wz = (u * s + v * c) / k;
  onWalk?.(cx + wx, cz + wz); onClickMap?.();
 });
 // pt3: the mouse wheel over the map zooms the map, as RuneScape's minimap does.
 canvas.addEventListener('wheel', e => {e.preventDefault(); e.stopPropagation(); R = Math.max(18, Math.min(64, R * (e.deltaY > 0 ? 1.15 : 1 / 1.15)))}, {passive: false});
 compass.parentElement.addEventListener('click', () => onNorth?.());
 return api;
}
