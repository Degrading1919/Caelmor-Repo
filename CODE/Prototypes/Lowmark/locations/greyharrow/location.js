// Greyharrow (P05): a compact fortified river town on a plateau wrapped west and
// south by the Whisperflow side branch. Built in the town frame (u east, v
// south) from layout.py's buildings and the plan in plan.js, with the shared
// architecture and props kits. build() is a generator; residency slices it.
import * as T from 'three';
import {STREETS, SQUARE, QUAY, BASIN, JETTIES, BRIDGE, plateauAt, rampart, lowDist, streetDist, squareDist, segDist, polyDist, inPoly, smooth, mix, noise, deckY} from './plan.js';
import {lamps} from '../../kit/finishes.js';
import {townBuildings, footprints} from './town.js';
import {waterworks} from './water.js';
import {bankWalk} from './bank.js';
import {residents} from './people.js';
import {square} from './square.js';
import {shore} from '../../kit/shore.js';
import {emit} from '../../core/audio.js';
import {night as glassNight} from '../../kit/glass.js';

const {abs, max, min, hypot, sin, cos, PI, floor} = Math;
const C = k => new T.Color(k);
const trodden = C(0x86704f), lane = C(0x7a6a52), yard = C(0x6f6c45), mud = C(0x5a4b3a), wetMud = C(0x3f3a31), plough = C(0x6b5440), turf = C(0x617236), bankTurf = C(0x5d6c34), earth = C(0x6a5440), bed = C(0x2c2a22);

const DESIRE = [[[-17, 24.5], [-6, 22], [2, 23.5], [5.4, 12.5]], [[-6, 22], [-1, 29], [0, 36]], [[5.4, 12.5], [-2, 10.5], [-10.5, 11]], [[2, 23.5], [9, 24]]];
export default function greyharrow(ctx) {
 const {frame: F, def, world, rng, atmosphere} = ctx;
 const {plateau, quay} = def.client;
 const W = (u, v) => F.world(u, v), L = (x, z) => F.local(x, z);
 const Hg = (u, v) => world.ground(...W(u, v));
 const P = Object.fromEntries(Object.entries(def.points).map(([k, p]) => [k, L(p[0], p[1])]));
 let s0 = null, townSide = 0;
 function bankFrame() {
  if (s0 !== null) return;
  s0 = world.river(...W(...def.client.bank.origin)).s;
  townSide = world.river(...W(P.bw_upper[0], P.bw_upper[1])).side;
 }
 const floors = [], ticks = [], lights = [], own = [];
 let group = null, present = () => {}, flags = new Set(), boxes = [];
 const feet = footprints(def.client.buildings);
 // Fine bank skin and depth-edged water along the branch and in the dock basin.
 const banks = shore(ctx, {area: def.area, band: 8, silt: .62, tone: .64, hue: [.92, 1, .96], inset: 4, extraBox: [5, 33, 59, 76], extra: (u, v) => polyDist(u, v, BASIN) < 1.2 || (abs(lowDist(u, v)) < 2.4 && v < 63), tint: bankTint});
 // Banks: turf held by roots down to a dark wet line; raw earth only where the
 // face is steep (the scoured Bank Walk face, the cut under the plateau).
 function bankTint(x, z, h, c, k, ny) {
  const [u, v] = L(x, z), n = noise(u * .9, v * .9);
  const up = 1 - smooth(2.5, 5, k);
  if (up <= 0) return;
  c.lerp(bankTurf, up * smooth(-.2, 1.4, k) * (.72 + .2 * n));
  c.lerp(earth, up * smooth(.86, .5, ny) * .85);
  c.lerp(wetMud, (1 - smooth(-.2, .7, k + .25 * n)) * .8);
  if (k < -.2) c.lerp(bed, min(1, -k * .5) * .7);
 }
 const shoreObjs = [];

 // ---- Terrain ---------------------------------------------------------------
 function townGrade(u, v, base, x, z) {
  bankFrame();
  const r = world.river(x, z), k = r.d - r.half, town = r.side === townSide;
  let h = base;
  // Plateau, cut back steeply where it meets the river.
  let e = max(abs(u + 5) - 62, abs(v - 5) - 52) + 1.2 * noise(u * .25, v * .25);
  // The north gate's causeway: the scarp is drawn out into a ramp to the fields.
  if (v < -44 && abs(u) < 8) e *= mix(.2, 1, smooth(4.5, 8, abs(u)));
  // Under the revetment (south face, west of the slip) the plateau stops at a wall.
  const walled = u > -66 && u < 7.5 && v > 30;
  const wP = (1 - smooth(0, 2.8, e)) * (walled ? smooth(1.75, 2.2, k) : smooth(.3, 3.8, k));
  if (wP > 0) {
   let top = plateauAt(u, v, plateau) + .04 * noise(u * .6, v * .6);
   const sd = streetDist(u, v);
   if (sd.d < 1.5) top -= .05 * smooth(-1.4, -.2, sd.d) * (1 - smooth(.2, 1.2, sd.d)) + .025 * (1 - smooth(-.5, .5, sd.d));
   h = mix(h, top, wP);
  }
  // Earthen rampart under the palisade, the ditch outside it.
  {
   const rp = rampart(u, v);
   if (rp.f > 0 && abs(rp.d) < 9) {
    const d = rp.d, crest = (1 - smooth(.9, 4.6, d)) * smooth(-1.4, -.2, d), ditch = 1 - smooth(.4, 2.1, abs(d + 3.8));
    h += rp.f * (.95 * crest - 1.15 * ditch * (1 - smooth(0, 1, -rp.d - 7)));
   }
  }
  // The Bank Walk stretch: a turf bank top with a steep scoured face, falling to
  // the lower household's mud landing behind the holder.
  if (town && k > -.5) {
   const t = r.s - s0;
   const w = smooth(-14, -2, t) * (1 - smooth(92, 104, t)) * (1 - smooth(22, 34, k));
   if (w > 0) {
    const low = smooth(54, 60, t) * (1 - smooth(70, 79, t)), lvl = r.level;
    const top = mix(mix(3.95, 4.3, smooth(10, 28, t)), 3.28, low) + .1 * noise(u * .4, v * .4) + .25 * smooth(14, 30, k);
    // Beside the jam the scour has slumped the face into a long slope, so the
    // crest sits back below the line from the bank path down to the water.
    const slump = smooth(38, 46, t) * (1 - smooth(56, 62, t));
    const face = mix(mix(smooth(.1, 2.2, k), smooth(.2, 7.5, k) ** 1.4, slump), smooth(-.4, 8, k), low);
    // Scour hollow under the jam and the undercut bank beside it.
    const scour = smooth(44, 50, t) * (1 - smooth(55, 60, t)) * (1 - smooth(0, 2.2, k));
    const hb = lvl - .2 - .45 * scour + (top - lvl + .2) * face;
    h = mix(h, hb, w);
   }
  }
  // Quay terrace and the dock basin.
  const qd = max(QUAY.u0 - u, u - QUAY.u1, QUAY.v0 - v, v - QUAY.v1);
  // Sharp terrace: flat under the flags, retaining wall at the back, short batter at the ends.
  if (qd < .08) h = quay - .03;
  else if (qd < 1.6 && v > QUAY.v0) h = mix(h, quay - .03, 1 - smooth(.08, 1.6, qd));
  const bd = polyDist(u, v, BASIN);
  if (bd < 1) h = mix(h, min(h, 1.55 + .08 * noise(u, v)), 1 - smooth(-.5, .35, bd));
  // Slipway west of the basin, from the quay down into the branch.
  if (u > 8.5 && u < 12.5 && v > 55 && v < 71) h = mix(h, mix(quay, 2.2, smooth(55.6, 69, v)), 1 - smooth(1.2, 2, abs(u - 10.5)));
  // Bridge approach embankment on the south bank, carrying the road up to the deck.
  if (v > 68 && v < 100 && abs(u + 50) < 26) {
   const emb = BRIDGE.yS - .02 - .088 * max(0, hypot((u + 50) * .75, (v - 76.4) * 1.25) - 1.2);
   h = max(h, mix(h, emb, smooth(.3, 2.6, k)));
  }
  return h;
 }
 function inBuilding(u, v, pad = 0) {
  for (const f of feet) {const du = u - f.u, dv = v - f.v, lx = du * f.c - dv * f.s, lz = du * f.s + dv * f.c; if (abs(lx) < f.w / 2 + pad && abs(lz) < f.d / 2 + pad) return f}
  return null;
 }

 // ---- Build -------------------------------------------------------------------
 function* build() {
  bankFrame();
  const r = rng(5005);
  group = new T.Group(); group.name = 'Greyharrow';
  const frame = F.group('Greyharrow frame'); group.add(frame);
  const env = {ctx, F, frame, Hg, P, floors, ticks, lights, r, own, world, W, L, def, feet, boxes, plateau, quay, s0, townSide};
  env.add = (o, name) => {if (name) o.name = name; frame.add(o); own.push(o); return o};
  yield* banks.build(o => {ctx.root.add(o); shoreObjs.push(o)}, floors);
  yield* streetsOverlay(env);
  yield* waterworks(env);
  yield* townBuildings(env);
  yield* square(env);
  const bank = yield* bankWalk(env);
  present = bank.present; present(flags);
  // Positional sound (WS3): the market crowd, the quay water and work at the docks and the gate.
  for (const [id, u, v, o] of [['square', 0, 22, {kind: 'crowd', r: 26}], ['quay', 26, 56, {kind: 'water', r: 22}], ['docks', 24, 52, {kind: 'work', r: 20, level: .8}], ['gate', -50, 52, {kind: 'work', r: 16, level: .5}]]) {const [x, z] = W(u, v); emit('greyharrow.' + id, {x, z, ...o})}
  yield* residents(env);
  return group;
 }
 function* streetsOverlay(env) {
  const {r} = env;
  const setts = (() => {
   const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'); const rr = rng(77);
   g.fillStyle = '#6f6350'; g.fillRect(0, 0, 512, 512);
   const rows = 18, rh = 512 / rows;
   for (let row = 0; row < rows; row++) {
    let x = (row % 2) * rh * .5;
    while (x < 512 + rh) {
     const w = rh * rr(.85, 1.35), h = rh * rr(.8, .93), gg = rr(.78, 1.15), t = rr();
     const b = t < .45 ? [150, 143, 130] : t < .8 ? [134, 124, 108] : [162, 150, 128];
     for (const dx of [-512, 0, 512]) for (const dy of [-512, 0, 512]) {
      const X = x + dx, Y = row * rh + dy;
      if (X < -rh * 2 || X > 512 + rh || Y < -rh || Y > 512) continue;
      g.fillStyle = 'rgba(28,22,16,.55)'; g.beginPath(); g.roundRect(X + 1, Y + 2.5, w - 2, h - 1.5, 6); g.fill();
      const gr = g.createLinearGradient(X, Y, X + w * .7, Y + h);
      gr.addColorStop(0, `rgb(${b[0] * gg * 1.18 | 0},${b[1] * gg * 1.18 | 0},${b[2] * gg * 1.15 | 0})`); gr.addColorStop(1, `rgb(${b[0] * gg * .72 | 0},${b[1] * gg * .72 | 0},${b[2] * gg * .7 | 0})`);
      g.fillStyle = gr; g.beginPath(); g.roundRect(X + 1.5, Y + .8, w - 3, h - 2.4, 7); g.fill();
      g.fillStyle = 'rgba(255,248,230,.13)'; g.fillRect(X + w * .2, Y + 2, w * .5, 1.6);
     }
     x += w;
    }
   }
   for (let i = 0; i < 9000; i++) {g.globalAlpha = rr(.05, .3); g.fillStyle = rr() < .6 ? '#30251a' : '#c9b898'; g.fillRect(rr(0, 512), rr(0, 512), rr(.5, 2.5), rr(.5, 2.5))}
   for (let i = 0; i < 46; i++) {g.globalAlpha = .14; g.fillStyle = '#4a3825'; g.beginPath(); g.ellipse(rr(0, 512), rr(0, 512), rr(20, 70), rr(8, 26), rr(0, 3), 0, 6.3); g.fill()}
   const t = new T.CanvasTexture(c); t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t;
  })();
  const step = .7, u0 = -56, u1 = 21, v0 = 3, v1 = 49;
  const nu = Math.round((u1 - u0) / step), nv = Math.round((v1 - v0) / step);
  const pos = [], col = [], uv = [], idx = [];
  const mask = (u, v) => {
   // The setts stop 3.5 m short of the frontages: a trodden earth margin
   // under the eaves, so the paved square reads smaller and lived on.
   let d = squareDist(u, v) + 3.5;
   for (const st of STREETS) if (st.surface === 'setts') d = min(d, segDist(u, v, st.pts).d - st.half);
   d += .35 * noise(u * 1.7, v * 1.7);
   return 1 - smooth(-.9, .25, d);
  };
  for (let b = 0; b <= nv; b++) for (let a = 0; a <= nu; a++) {
   const u = u0 + a * step, v = v0 + b * step, m = mask(u, v);
   pos.push(u, Hg(u, v) + .03, v); uv.push(u / 3.4, v / 3.4);
   // Desire lines worn darker and smoother: gate to well, gate to the
   // roster, well to the stalls, round the market cross.
   let wp = 9;
   for (const pth of DESIRE) wp = min(wp, segDist(u, v, pth).d);
   const wear = (.86 + .14 * noise(u * .5, v * .5)) * (1 - .2 * (1 - smooth(.3, 2.2, wp + .6 * noise(u * 1.3, v * 1.3))));
   col.push(wear, wear, wear * .98, m);
  }
  for (let b = 0; b < nv; b++) for (let a = 0; a < nu; a++) {
   const k = a + b * (nu + 1);
   if (col[k * 4 + 3] + col[(k + 1) * 4 + 3] + col[(k + nu + 1) * 4 + 3] + col[(k + nu + 2) * 4 + 3] < .01) continue;
   idx.push(k, k + nu + 1, k + 1, k + 1, k + nu + 1, k + nu + 2);
  }
  const g = new T.BufferGeometry();
  g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 4)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  const m = new T.MeshStandardMaterial({map: setts, vertexColors: true, transparent: true, depthWrite: false, roughness: .88, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
  m.name = 'Greyharrow setts';
  const o = env.add(new T.Mesh(g, m), 'Gate Street and tower square setts'); o.receiveShadow = true; o.renderOrder = 2; o.userData.ownMaterial = true;
  yield;
 }

 // ---- Hooks ---------------------------------------------------------------
 const lensPoint = new T.Vector3();

 return {
  floors, lights, build,
  spots: SPOTS.map(([label, u, v, text, plate]) => [label, ...W(u, v), text, plate]),
  overview: (() => {const [x, z] = W(-6, 22); return [x, 4.5, z, 92, .8 - F.a, 40, 45]})(),
  // Clear, cool plateau air above the river haze. Location climate.
  climate: 'plateau', reach: 110,
  update(t, dt, focus, cam) {for (const f of ticks) f(t, dt, focus, cam); lamps(atmosphere.night); glassNight(atmosphere.night)},
  lens(focus, cam) {
   if (!group) return;
   const [fu, fv] = L(focus.x, focus.z), [cu, cv] = L(cam.position.x, cam.position.z);
   let limit = 1;
   for (const [u, v, hw, hd, top, c, s] of boxes) {
    if (abs(u - fu) > 22 || abs(v - fv) > 22) continue;
    for (let n = 1; n <= 25; n++) {
     const k = n * .04, x = fu + (cu - fu) * k, z = fv + (cv - fv) * k, y = focus.y + (cam.position.y - focus.y) * k;
     const du = x - u, dv = z - v, lx = du * c - dv * s, lz = du * s + dv * c;
     // Keep the camera clear of walls: the margin grows to 2 m at the camera end.
     const pad = .6 + 1.4 * k;
     if (abs(lx) < hw + pad && abs(lz) < hd + pad && y < top) {limit = min(limit, max(.55, k - .08)); break}   // WS5: limited pull-in
    }
   }
   if (limit < 1) {lensPoint.copy(focus); cam.position.lerp(lensPoint, 1 - limit)}
  },
  surface: banks.surface, ownsWater: banks.ownsWater,
  dispose() {for (const o of shoreObjs) {o.removeFromParent(); o.geometry.dispose()} shoreObjs.length = 0; for (const o of own) o.traverse(m => m.geometry?.dispose()); own.length = 0; ticks.length = 0; floors.length = 0; boxes.length = 0; lights.length = 0; group = null},
  grade(x, z, base) {const [u, v] = L(x, z); return townGrade(u, v, base, x, z)},
  seat(x, z) {
   const [u, v] = L(x, z);
   if (abs(u - BRIDGE.u) < BRIDGE.half + .25 && v > BRIDGE.v0 && v < BRIDGE.v1) return deckY(v) + .02;
   for (const j of JETTIES) if (abs(u - j.u) < j.half + .15 && v > j.v0 - .2 && v < j.v1 + .2) return quay + .08;
   return undefined;
  },
  shade(x, z, h, out, rd, rv) {
   const [u, v] = L(x, z);
   if (abs(u) > 140 || v < -110 || v > 165) return;
   bankFrame();
   const n = noise(u * .7, v * .7);
   const onPlateau = h > plateau - .25 && abs(u + 5) < 66 && v < 58 && v > -45;
   if (onPlateau) {
    const sd = streetDist(u, v);
    out.lerp(yard, .42 + .18 * n);
    if (sd.d < 2.5) out.lerp(sd.surface === 'setts' ? lane : trodden, (1 - smooth(-1.2, 2.5, sd.d + .7 * n)) * .92);
    {const qd = squareDist(u, v); if (qd < 1) out.lerp(trodden, .75 * (1 - smooth(-1, 1, qd + .8 * n)))}
    const f = inBuilding(u, v, 1.4);
    if (f) out.lerp(lane, .45).multiplyScalar(.82);
    // Paths worn to doors and wells, trodden ground round the gate.
    if (hypot(u + 50, v - 38) < 9) out.lerp(trodden, .55 * (1 - smooth(4, 9, hypot(u + 50, v - 38))));
   }
   const k = rv.d - rv.half;
   if (rv.id && k < 6 && k > -1 && (abs(u + 5) < 90)) out.lerp(k < 1.2 ? wetMud : mud, (1 - smooth(-.5, 6, k + n)) * .85);
   // The upper household's field: ridged strips behind the bank-top path.
   const fu = u - P.bw_upper[0], fv = v - P.bw_upper[1];
   if (rv.side === townSide && k > 13 && k < 34 && fu > -18 && fu < 26 && fv > -16 && fv < 22) {
    const strip = sin((u * .62 + v * .78) * 2.3);
    out.lerp(plough, (.45 + .25 * strip) * smooth(13, 16, k) * (1 - smooth(-18, -14, -fu)) );
   }
   // Lower household's landing: mud, boat drag marks.
   if (hypot(u - P.bw_lower[0], v - P.bw_lower[1]) < 14) out.lerp(mud, .45 * (1 - smooth(6, 14, hypot(u - P.bw_lower[0], v - P.bw_lower[1]))));
   if (v > 68 && abs(u + 50) < 9 && v < 86) out.lerp(trodden, .6 * (1 - smooth(3, 9, abs(u + 50))));
  },
  wild(x, z) {
   const [u, v] = L(x, z);
   if (abs(u + 5) < 64 && v > -50 && v < 58) {
    const sd = streetDist(u, v);
    if (sd.d < 2.2 || inBuilding(u, v, 1.6)) return false;
    // Town yards stay mostly clear; ragged grass only along walls and the plateau edge.
    const edge = max(abs(u + 5) - 56, v - 50, -46 - v);
    if (edge < 0 && noise(u * .5, v * .5) < .25) return false;
   }
   if (polyDist(u, v, BASIN) < 2.5 || (u > QUAY.u0 - 2 && u < QUAY.u1 + 2 && v > QUAY.v0 - 2 && v < QUAY.v1 + 1)) return false;
   if (abs(u - BRIDGE.u) < 10 && v > 40 && v < 90) return false;
   for (const id of ['bw_tamsin', 'bw_stake', 'bw_measure1', 'bw_measure2', 'bw_measure3', 'bw_repair', 'bw_jam', 'bw_leaner', 'bw_holder', 'bw_old_tree', 'bw_stage', 'bw_old_cord']) {
    const p = P[id]; if (p && hypot(u - p[0], v - p[1]) < (id === 'bw_jam' ? 6 : 3.2)) return false;
   }
   for (const id of ['bw_upper', 'bw_lower']) {const p = P[id]; if (hypot(u - p[0], v - p[1]) < 9) return false}
   return true;
  },
  present(f) {flags = f; present(f)},
  actor(a) {
   if (a.id === 'bw_tamsin') {const o = ctx.make('person', 6); o.scale.setScalar(.74); return o}
   return undefined;
  }
 };
}

// [label, u, v, text, plate?]
const SPOTS = [
 ['Greyharrow bridge', -50, 66, 'Timber spans on stone footings. The gate road comes in over the side branch.'],
 ['Gatehouse', -50, 40, 'Fieldstone piers and a timber chamber over the arch. The gates stand open in the day.'],
 ['Gate Street', -32, 30, 'Stone below, limewash above. Bread and wet rope.'],
 ['Tower square', 0, 26, 'Trestles stacked for Rope Day, bunting still in its basket.'],
 ['The silent bell', 0, 39.5, 'The roster board on the tower wall. A three-colour rope hangs through the ceiling hole inside.'],
 ['Militia house', -18, 14, 'The militia keep the gate and the lookout gallery.'],
 ['Greyharrow docks', 26, 52, 'Two jetties, a slip and the winter boom across the dock mouth, still holding rotten ice.'],
 ['Coombe ice house', 36, 47, 'Ice poles racked by the door. Straw in the doorway.'],
 ['The staked bank', 46, 76, 'A stake with a chalk cross and a knotted cord. A barrow of spring stakes waits.'],
 ['The driftroots', 74, 104, 'The leaner, the holder and the old one with its nesting holes.'],
 ['North gate', 0, -44, 'A gap in the palisade onto the fields.']
];
