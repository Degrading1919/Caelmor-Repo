// Fine shore skin and depth-edged water for a location's stretch of river.
// The shared terrain tiles are 1.46 m (near) or 4.1 m (far) triangles, which
// facet steep banks into saw-teeth, self-shadow into acne and show their
// lattice through the transparent river. Inside a band along every river in
// the location's area this module claims the ground (`surface` w = 1, so the
// tiles leave holes), redraws it as a 0.5 m curvilinear skin that follows the
// river with the shared ground material and shade, and draws the water itself
// with its edge taken from real depth, so the shore line is smooth and
// shallows fade in naturally. Self-contained: a kit candidate (needs only the
// composed world, a frame and the core terrain material).
import * as T from 'three';
import {materials, makeShade} from '../core/terrain.js';
import {smooth, mix} from '../core/world.js';

const {max, min, ceil} = Math;

// A location's water value: the core river shader scaled by `tone` (and tinted)
// so the river sits below its banks in value from the gameplay camera. The
// patch is textual and harmless if the core shader changes (no match, no tone).
export function toned(m, tone = 1, tint = [1, 1, 1]) {
 if (m.userData.toned) return m;
 m.uniforms.tone = {value: new T.Vector3(tone * tint[0], tone * tint[1], tone * tint[2])};
 m.fragmentShader = 'uniform vec3 tone;\n' + m.fragmentShader.replace('col*=1.-.55*dusk;', 'col*=(1.-.55*dusk)*tone;');
 m.userData.toned = true; m.needsUpdate = true;
 return m;
}

// opts: {area: [u0, v0, u1, v1] local rectangle, band: metres of bank claimed
// beyond the water's edge, extra(u, v) -> true for additional claimed ground
// (a dock basin) inside extraBox [u0, v0, u1, v1], silt, tone, hue [r, g, b] for the water, inset, tint(x, z, h,
// colour, k metres from the water's edge, normal y, river) to recolour banks}
export function shore(ctx, opts) {
 const {world, frame: F} = ctx;
 const [a0, b0, a1, b1] = opts.area, band = opts.band ?? 8, inset = opts.inset ?? 3;
 const inRect = (u, v, pad = 0) => u > a0 - pad && u < a1 + pad && v > b0 - pad && v < b1 + pad;
 // Ground as the world computes it without this hook (raw + road blend).
 function base(x, z) {
  let h = world.raw(x, z);
  const r = world.nearRoad(x, z, 8);
  if (r.d < 7) h = mix(world.roadY(r.road, r.s), h, smooth(2.4, 6.5, r.d));
  return h;
 }
 const inExtra = (u, v) => {if (!opts.extra) return false; const [p, q, r, s] = opts.extraBox; return u > p && u < r && v > q && v < s && opts.extra(u, v)};
 function claimed(x, z) {
  const [u, v] = F.local(x, z);
  if (!inRect(u, v, -inset)) return false;
  if (inExtra(u, v)) return true;
  const rv = world.river(x, z);
  return rv.d - rv.half < band;
 }
 // The claim is unconditional: tiles in the area exist only while the
 // location is within residency build range, and the skin is drawn outside the
 // location group so a parked location never leaves holes.
 let busy = false;
 const hooks = {
  // Re-entrant calls (the road profile asks for surfaced ground while base()
  // is reading it) fall back to the raw ground, as without this hook.
  surface(x, z) {if (busy || !claimed(x, z)) return null; busy = true; try {return {h: base(x, z), w: 1}} finally {busy = false}},
  ownsWater(x, z) {const [u, v] = F.local(x, z); return inRect(u, v, -inset)},
  *build(add, floors) {
   const shade = makeShade(world), c = new T.Color(), ground = materials().ground.clone();
   ground.polygonOffset = true; ground.polygonOffsetFactor = -1; ground.polygonOffsetUnits = -2; ground.name = 'Shore skin';
   const waterM = toned(ctx.water(opts.silt ?? .3), opts.tone ?? 1, opts.hue);
   const reach = band + 3.5, ds = .6, dt = .5;
   const pos = [], col = [], uv = [], idx = [], keep = [];
   const vert = (x, z) => {const h = world.ground(x, z), [u, v] = F.local(x, z); pos.push(x, h, z); shade(x, z, h, c); col.push(c.r, c.g, c.b); uv.push(x / 4, z / 4); keep.push(inRect(u, v, 1.5)); return pos.length / 3 - 1};
   const wpos = [], wuv = [], widx = [];
   for (const rv of world.rivers) {
    const line = rv.line, len = line.length;
    // Contiguous runs of stations whose cross-section can reach the area.
    const runs = []; let run = null;
    for (let s = 0; s <= len; s += ds) {
     const p = line.at(s), [u, v] = F.local(p.x, p.z);
     if (inRect(u, v, reach + rv.half(s) + 2)) {if (!run) runs.push(run = []); run.push(s)} else run = null;
    }
    for (const ss of runs) {
     let prev = null;
     for (const [i, s] of ss.entries()) {
      const p = line.at(s), W = rv.half(s) + reach, m = ceil(2 * W / dt), row = [];
      for (let a = 0; a <= m; a++) {const t = -W + a * 2 * W / m; row.push(vert(p.x - p.dz * t, p.z + p.dx * t))}
      if (prev) {
       // Stitch rows of possibly differing width by relative position.
       const na = prev.length, nb = row.length;
       for (let a = 0; a < na - 1; a++) {
        const b = Math.round(a * (nb - 1) / (na - 1)), b2 = Math.round((a + 1) * (nb - 1) / (na - 1));
        if (!(keep[prev[a]] || keep[prev[a + 1]] || keep[row[b]] || keep[row[b2]])) continue;
        idx.push(prev[a], prev[a + 1], row[b]);
        if (b2 !== b) idx.push(prev[a + 1], row[b2], row[b]);
       }
      }
      prev = row;
      if (i % 10 === 9) yield;
     }
    }
    // Water over exactly the ribbon segments the core spine skips here (same
    // rule as core/terrain ribbon), edge alpha from depth.
    const n = ceil(len / 2);
    for (let k = 0; k < n; k++) {
     const pm = line.at((k + .5) * len / n);
     if (!hooks.ownsWater(pm.x, pm.z)) continue;
     const sA = k * len / n, sB = (k + 1) * len / n, sub = 4;
     for (let q = 0; q < sub; q++) {
      const s0 = sA + (sB - sA) * q / sub, s1 = sA + (sB - sA) * (q + 1) / sub, W = rv.half((s0 + s1) / 2) + 3.5, m = ceil(2 * W / dt), b0 = wpos.length / 3;
      for (const s of [s0, s1]) {
       const p = line.at(s), lv = rv.level(s);
       for (let a = 0; a <= m; a++) {
        const t = -W + a * 2 * W / m, x = p.x - p.dz * t, z = p.z + p.dx * t, depth = lv - world.ground(x, z);
        wpos.push(x, lv, z); wuv.push(max(0, min(3, depth * 2.4)), depth);
       }
      }
      for (let a = 0; a < m; a++) {
       const i = b0 + a, j = b0 + m + 1 + a;
       if (max(wuv[i * 2 + 1], wuv[i * 2 + 3], wuv[j * 2 + 1], wuv[j * 2 + 3]) < -.05) continue;
       widx.push(i, i + 1, j, i + 1, j + 1, j);
      }
     }
     if (k % 6 === 5) yield;
    }
   }
   // Additional claimed ground (the dock basin) on a plain local grid.
   if (opts.extra) {
    const [p0, q0, p1, q1] = opts.extraBox, st = .5, nu = ceil((p1 - p0) / st), nv = ceil((q1 - q0) / st), id = [];
    for (let b = 0; b <= nv; b++) for (let a = 0; a <= nu; a++) id.push(vert(...F.world(p0 + a * st, q0 + b * st)));
    for (let b = 0; b < nv; b++) {
     for (let a = 0; a < nu; a++) {
      const u = p0 + (a + .5) * st, v = q0 + (b + .5) * st;
      if (!inExtra(u, v) && !inExtra(u - .6, v) && !inExtra(u + .6, v) && !inExtra(u, v - .6) && !inExtra(u, v + .6)) continue;
      const k = b * (nu + 1) + a;
      idx.push(id[k], id[k + nu + 1], id[k + 1], id[k + 1], id[k + nu + 1], id[k + nu + 2]);
     }
     if (b % 8 === 7) yield;
    }
   }
   const g = new T.BufferGeometry();
   g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2));
   g.setIndex(idx); g.computeVertexNormals(); g.computeBoundingSphere();
   // Optional bank recolour by distance from the water's edge and steepness.
   if (opts.tint) {
    const P = g.attributes.position.array, N = g.attributes.normal.array, Cc = g.attributes.color.array;
    for (let i = 0; i < P.length / 3; i++) {
     const x = P[i * 3], z = P[i * 3 + 2], rv = world.river(x, z);
     c.setRGB(Cc[i * 3], Cc[i * 3 + 1], Cc[i * 3 + 2]);
     opts.tint(x, z, P[i * 3 + 1], c, rv.d - rv.half, N[i * 3 + 1], rv);
     Cc[i * 3] = c.r; Cc[i * 3 + 1] = c.g; Cc[i * 3 + 2] = c.b;
     if (i % 6000 === 5999) yield;
    }
   }
   const o = new T.Mesh(g, ground); o.receiveShadow = true; o.userData.ownMaterial = true; o.name = 'Shore skin'; add(o); floors?.push(o);
   yield;
   if (widx.length) {
    const w = new T.BufferGeometry();
    w.setAttribute('position', new T.Float32BufferAttribute(wpos, 3)); w.setAttribute('uv', new T.Float32BufferAttribute(wuv, 2)); w.setIndex(widx); w.computeBoundingSphere();
    const ow = new T.Mesh(w, waterM); ow.renderOrder = 1; ow.name = 'Shore water'; add(ow);
   }
   return o;
  }
 };
 return hooks;
}
