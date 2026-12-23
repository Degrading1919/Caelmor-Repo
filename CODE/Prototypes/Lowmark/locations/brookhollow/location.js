// Brookhollow as a location module. Built in the town frame (u east, v south)
// inside one rotated group, from its layout (world.json) and Astra's building
// kit and quay. build() is a generator so residency can slice it.
import * as T from 'three';
import {house, lamplight} from './buildings.js';
import {waterfront} from './quay.js';
import {Acc} from '../../kit/geometry.js';
import {smooth, mix} from '../../core/world.js';

const {sin, cos, abs, min, max, hypot, PI, floor} = Math, tau = PI * 2;
const C = (k, s = 1) => new T.Color(k).multiplyScalar(s);
const plough = C(0x6e5841), stubble = C(0xb9a466);
const size = {shelter: [14, 10], glass: [9, 8], lamb: [13, 10], mender: [9, 8], home: [8, 7], trade: [11, 8], narrow: [6, 7], wide: [12, 7]};

function paint(n, fn, repeat = true) {
 const c = document.createElement('canvas'); c.width = c.height = n; fn(c.getContext('2d'), n);
 const t = new T.CanvasTexture(c); if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; return t;
}

export default function brookhollow(ctx) {
 const {world, frame: F, def, rng, make, pool, atmosphere} = ctx;
 const {ground, river} = world;
 const plan = {buildings: def.client.buildings, blocks: def.nav.blocks, people: def.client.people};
 const {street: STREET, lanes: LANES, flood: FLOOD} = def.client;
 const fromTown = (u, v) => F.world(u, v), toTown = (x, z) => F.local(x, z);
 const Hg = (u, v) => ground(...fromTown(u, v));
 let waterMat = null;
 const floors = [], boxes = [], ticks = [], people = [], hearth = new T.Vector3();
 const fire = {position: new T.Vector3(), color: 0xff8733, intensity: 1.4, distance: 7, flicker: () => .9 + .1 * sin(performance.now() * .011) * sin(performance.now() * .0037)};
 let group = null, own = [], lit = false;

 function* build() {
  const r = rng(1931);
  group = new T.Group(); group.name = 'Brookhollow';
  const frame = F.group('Brookhollow frame'); group.add(frame);
  waterMat = waterMat || ctx.water(.85);
  const keep = (o, name) => {o.name = name; o.userData.ownMaterial = true; frame.add(o); own.push(o); return o};
  const plainM = new T.MeshLambertMaterial({vertexColors: true, side: T.DoubleSide});
  plainM.name = 'Brookhollow plain';
  yield;

  // ---- Street surface: packed earth and setts, alpha-faded at the edges.
  const setts = paint(512, (c, n) => {
   c.fillStyle = '#8d8172'; c.fillRect(0, 0, n, n);
   for (let y = 0; y < n; y += 22) for (let x = -(y % 44) / 2; x < n; x += 30) {
    const w = 26 + r(-4, 3), h = 19 + r(-3, 2), g = ~~r(112, 152);
    c.fillStyle = `rgb(${g + 6},${g},${g - 12})`; c.globalAlpha = .9; c.beginPath(); c.roundRect(x + r(0, 3), y + r(0, 2), w, h, 5); c.fill();
    c.globalAlpha = .1; c.fillStyle = '#fff8e0'; c.fillRect(x + 4, y + 3, w * .6, 2);
   }
   for (let i = 0; i < 7000; i++) {c.globalAlpha = r(.05, .35); c.fillStyle = r() < .6 ? '#3a2c20' : '#c9b89a'; c.fillRect(r(0, n), r(0, n), r(.5, 3), r(.5, 3))}
   for (let i = 0; i < 40; i++) {c.globalAlpha = .18; c.fillStyle = '#4b3a28'; c.beginPath(); c.ellipse(r(0, n), r(0, n), r(20, 60), r(8, 24), r(0, 3), 0, tau); c.fill()}
  });
  {
   const pos = [], col = [], uv = [], idx = [], N = 1, du = 1, u0 = -96, u1 = 64, v0 = -8, v1 = 27;
   const nu = Math.round((u1 - u0) / du), nv = Math.round((v1 - v0) / du);
   const mask = (u, v) => {
    let m = smooth(-7.5, -5.2, v) * (1 - smooth(19.5, 21.8, v));
    if (abs(u) < 12.5) m = max(m, smooth(-7.5, -5.2, v) * (1 - smooth(24, 26.5, v)) * (1 - smooth(10, 12.5, abs(u))));
    return m * smooth(u0 + 2, u0 + 15 + 5 * sin(v * .9), u + 3 * sin(v * 1.7 + u * .4)) * (1 - smooth(u1 - 8, u1, u)) * (.62 + .38 * smooth(-.3, .5, sin(u * .21) * cos(v * .33) + sin(u * .05)));
   };
   for (let b = 0; b <= nv; b++) for (let a = 0; a <= nu; a++) {
    const u = u0 + a * du, v = v0 + b * du;
    pos.push(u, Hg(u, v) + .025, v); uv.push(u / 3.2, v / 3.2);
    const wet = v > 18 ? .7 : 1; col.push(wet, wet, wet, mask(u, v));
   }
   for (let b = 0; b < nv; b++) for (let a = 0; a < nu; a++) {const k = a + b * (nu + 1); idx.push(k, k + nu + 1, k + 1, k + 1, k + nu + 1, k + nu + 2)}
   const g = new T.BufferGeometry();
   g.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new T.Float32BufferAttribute(col, 4)); g.setAttribute('uv', new T.Float32BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
   const m = new T.MeshStandardMaterial({map: setts, vertexColors: true, transparent: true, depthWrite: false, roughness: .9, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2});
   const o = keep(new T.Mesh(g, m), 'High street setts'); o.receiveShadow = true; o.renderOrder = 2; void N;
  }
  yield;

  // ---- Flood water over the low lanes and margin.
  {
   const g = new T.PlaneGeometry(196, 58, 98, 29).rotateX(-PI / 2); g.translate(-2, 0, 47);
   const uv = g.attributes.uv, p = g.attributes.position;
   for (let i = 0; i < p.count; i++) {const u = p.getX(i), v = p.getZ(i); p.setY(i, -.05); uv.setX(i, max(0, min(3, (-.05 - Hg(u, v)) * 5.5)))}
   // Leave the river channel to the river ribbon, so the two sheets never stack.
   const wet = (u, v) => {const [x, z] = fromTown(u, v), q = river(x, z); return q.d > q.half + .4};
   const keepIdx = [], ix = g.index.array;
   for (let k = 0; k < ix.length; k += 3) {let u = 0, v = 0; for (let j = 0; j < 3; j++) {u += p.getX(ix[k + j]) / 3; v += p.getZ(ix[k + j]) / 3} if (wet(u, v)) keepIdx.push(ix[k], ix[k + 1], ix[k + 2])}
   g.setIndex(keepIdx);
   const o = new T.Mesh(g, waterMat); o.renderOrder = 1; o.name = 'Low lanes flood'; frame.add(o);
  }
  yield;

  // ---- Revetment, lane stairs and slip walls.
  const stone = new Acc(r), stoneC = [0x8a8172, 0x7a7466, 0x9b907d, 0x6f685c];
  function block(u, y, v, w, h, d, k) {
   const a = [u - w / 2, y, v - d / 2], b = [u + w / 2, y, v - d / 2], c = [u + w / 2, y, v + d / 2], e = [u - w / 2, y, v + d / 2];
   const top = a => [a[0], a[1] + h, a[2]], col = C(k, r(.85, 1.12));
   stone.quad(top(e), top(c), top(b), top(a), col.clone().multiplyScalar(1.08));
   stone.quad(e, c, top(c), top(e), col); stone.quad(b, a, top(a), top(b), col.clone().multiplyScalar(.85));
   stone.quad(a, e, top(e), top(a), col.clone().multiplyScalar(.92)); stone.quad(c, b, top(b), top(c), col.clone().multiplyScalar(.92));
  }
  const walls = [[-90, -64], [-56, -52], [-41, -37.5], [-26, -12.6], [12.6, 21], [26, 38], [43, 52], [52, 92]];
  for (const [a, b] of walls) {
   for (let row = 0; row < 5; row++) {
    let u = a + (row % 2) * .35;
    while (u < b - .05) {const w = min(b - u, r(.55, 1.15)); block(u + w / 2, -.9 + row * .5, 22.4 + r(-.03, .03), w - .03, .47, .7, stoneC[(r() * 4) | 0]); u += w}
   }
   for (let u = a; u < b - .05; u += .9) block(u + .45, STREETY() - .02, 22.3, .88, .16, .82, 0x9c9384);
  }
  function STREETY() {return STREET}
  // Lane stairs
  for (const c of [-50.5, -27.5, 23.75]) {
   for (let s = 0; s < 8; s++) {const v = 19.6 + s * .78, y = 1.45 - (s + 1) * .215; block(c, y - .3, v + .39, 3, .3 + .02, .8, 0x8f8676)}
   for (const sd of [-1, 1]) for (let s = 0; s < 4; s++) block(c + sd * 1.65, -.7, 20 + s * 1.5, .32, 2.2 - s * .45, 1.5, 0x7a7466);
  }
  // Slip edges
  for (const sd of [-1, 1]) for (let v = 8; v < 27; v += 1.1) {const y = Hg(sd * 12.8, v); block(sd * 12.9, y - .6, v + .55, .55, .85, 1.08, stoneC[(r() * 4) | 0])}
  // Quay lip along the river
  for (let u = -92; u < 92; u += 1.05) {if (abs(u) < 4.3 || u > 17) continue; block(u + .5, -.85, 59.4, 1.02, .87 + r(-.03, .03), 1.6, stoneC[(r() * 4) | 0])}
  keep(stone.mesh(plainM, 'Revetment and quay stones'), 'Revetment and quay stones');
  yield;

  // ---- Buildings from the shared parcels.
  const shadowTex = paint(128, c => {const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, '#1d140dcc'); g.addColorStop(.6, '#24180666'); g.addColorStop(1, '#271c0e00'); c.fillStyle = g; c.fillRect(0, 0, 128, 128)}, false);
  const contact = new T.MeshBasicMaterial({map: shadowTex, transparent: true, depthWrite: false});
  const tide = new T.MeshLambertMaterial({vertexColors: true, transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -1});
  for (const [kind, u, v, rot, hw, hd, seed] of plan.buildings) {
   const g = house(kind, seed);
   const corners = [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]].map(([a, b]) => Hg(u + a, v + b));
   const low = v > 22.5 && v < 58;
   const base = low ? max(...corners) - .02 : max(...corners) - .04;
   g.position.set(u, base, v); g.rotation.y = -rot * PI / 2;
   frame.add(g); own.push(g); g.traverse(o => {if (o.isMesh) {o.castShadow = o.receiveShadow = true}});
   // Plinth down to the lowest corner so slopes never show daylight.
   const drop = base - min(...corners) + .6, [w, d] = rot % 2 ? [hd * 2, hw * 2] : [hw * 2, hd * 2];
   const pl = new Acc(r); const k = low ? 0x5d5a52 : 0x766c60;
   const A = [-w / 2 - .06, -drop, -d / 2 - .06], B = [w / 2 + .06, -drop, -d / 2 - .06], Cc = [w / 2 + .06, -drop, d / 2 + .06], D = [-w / 2 - .06, -drop, d / 2 + .06], up = p => [p[0], .12, p[2]];
   for (const [p, q] of [[A, B], [B, Cc], [Cc, D], [D, A]]) pl.quad(p, q, up(q), up(p), C(k, r(.9, 1.05)));
   const plinth = pl.mesh(plainM, 'plinth'); plinth.position.set(u, base, v); plinth.rotation.y = 0; frame.add(plinth); own.push(plinth);
   const sh = new T.Mesh(new T.PlaneGeometry(w + 2.4, d + 2.4).rotateX(-PI / 2), contact); sh.position.set(u, Hg(u, v) + .04, v); frame.add(sh); sh.userData.ownMaterial = false; own.push(sh);
   boxes.push([u, v, w / 2, d / 2, base + 6.5]);
   if (low) {
    // Tide mark: dark wet band to well above tonight's water, softening upward.
    const bp = [], bc = [], o = .07, ys = [-.08, .32, .78];
    const ring = [[-w / 2 - o, -d / 2 - o], [w / 2 + o, -d / 2 - o], [w / 2 + o, d / 2 + o], [-w / 2 - o, d / 2 + o], [-w / 2 - o, -d / 2 - o]];
    for (let q = 0; q < 4; q++) for (let s = 0; s < 2; s++) {
     const [a0, b0] = ring[q], [a1, b1] = ring[q + 1], y0 = -.05 - base + ys[s], y1 = -.05 - base + ys[s + 1], al0 = s ? .55 : .8, al1 = s ? 0 : .55;
     bp.push(a0, y0, b0, a1, y0, b1, a1, y1, b1, a0, y0, b0, a1, y1, b1, a0, y1, b0);
     for (const al of [al0, al0, al1, al0, al1, al1]) bc.push(.16, .13, .09, al);
    }
    const bg = new T.BufferGeometry(); bg.setAttribute('position', new T.Float32BufferAttribute(bp, 3)); bg.setAttribute('color', new T.Float32BufferAttribute(bc, 4)); bg.computeVertexNormals();
    const band = new T.Mesh(bg, tide); band.position.set(u, base, v); band.renderOrder = 3; frame.add(band); own.push(band);
   }
   yield;
  }

  // ---- Quay, boats, drying racks and the reed margin (Astra).
  const quay = new T.Group(); quay.name = 'Brookhollow quay';
  waterfront(quay, (u, v) => Hg(u, v), ticks);
  quay.traverse(o => {if (o.isMesh) o.userData.ownMaterial = true});
  frame.add(quay); own.push(quay);
  yield;

  // ---- Storytelling props.
  const props = new Acc(r);
  const wood = [0x6f5139, 0x8a6a48, 0x5b4330, 0x9d7a52];
  function box(u, y, v, w, h, d, k, a = 0) {
   const ca = cos(a), sa = sin(a), P = (x, yy, z) => [u + x * ca + z * sa, y + yy, v - x * sa + z * ca];
   const p = [P(-w / 2, 0, -d / 2), P(w / 2, 0, -d / 2), P(w / 2, 0, d / 2), P(-w / 2, 0, d / 2)], q = p.map(e => [e[0], e[1] + h, e[2]]), col = C(k, r(.85, 1.1));
   props.quad(q[3], q[2], q[1], q[0], col.clone().multiplyScalar(1.1));
   for (let i = 0; i < 4; i++) {const j = (i + 1) % 4; props.quad(p[i], p[j], q[j], q[i], col.clone().multiplyScalar([.95, .82, .9, .78][i]))}
  }
  // Sandbags and door boards on the street side of the low rows.
  for (const [kind, u, v, rot] of plan.buildings) {
   if (!(rot === 2 && v > 8 && v < 22)) continue;
   const dv = v - (kind === 'trade' ? 4.2 : 3.7) - .5;
   for (let i = 0; i < 6; i++) box(u + (kind === 'home' ? -.73 : -1.5 - (kind === 'trade' ? 2.2 : 0)) + (i % 3 - 1) * .55, Hg(u, dv) + floor(i / 3) * .2, dv, .52, .2, .32, 0x9d8a62, r(-.1, .1));
  }
  // Wrack line where the flood reached on the slip: reed straw and sticks.
  for (let i = 0; i < 260; i++) {
   const u = r(-12, 12), v = 20.2 + .5 * sin(u * .7) + r(-.45, .45), y = Hg(u, v) + .02, a = r(0, tau), l = r(.15, .7);
   props.quad([u, y, v], [u + cos(a) * l, y + .01, v + sin(a) * l], [u + cos(a) * l, y + .03, v + sin(a) * l + .03], [u, y + .02, v + .03], C(r() < .7 ? 0x9a8a5a : 0x4b3d2c, r(.8, 1.2)));
  }
  // Floating debris in the lanes and a chair floating upright.
  const floaters = new Acc(r);
  for (let i = 0; i < 26; i++) {const u = r(-70, 60), v = r(25, 57), a = r(0, PI), l = r(.6, 2.2); if (plan.blocks.some(b => abs(u - b[0]) < b[2] + .4 && abs(v - b[1]) < b[3] + .4)) continue; const ca = cos(a), sa = sin(a); floaters.quad([u - ca * l / 2, -.02, v - sa * l / 2], [u + ca * l / 2, -.02, v + sa * l / 2], [u + ca * l / 2 - sa * .18, -.02, v + sa * l / 2 + ca * .18], [u - ca * l / 2 - sa * .18, -.02, v - sa * l / 2 + ca * .18], C(wood[i % 4], .9))}
  const drift = keep(floaters.mesh(plainM, 'Flood debris'), 'Flood debris');
  ticks.push(t => {drift.position.y = .015 * sin(t * 1.1)});
  {
   const chair = new Acc(r), k = C(0x7b5a3a);
   const leg = (x, z) => chair.span([x, -.25, z], [x, .2, z], .025, .025, k, 5);
   for (const x of [-.2, .2]) for (const z of [-.2, .2]) leg(x, z);
   chair.span([-.22, .2, -.22], [.22, .2, -.22], .03, .03, k, 4); chair.span([-.22, .2, .22], [.22, .2, .22], .03, .03, k, 4);
   for (let i = 0; i < 5; i++) chair.span([-.22 + i * .11, .21, -.22], [-.22 + i * .11, .21, .22], .028, .028, C(0x9a7650), 4);
   for (const x of [-.2, .2]) chair.span([x, .2, -.22], [x * .95, .75, -.26], .025, .022, k, 5);
   for (const y of [.45, .62, .74]) chair.span([-.2, y, -.24], [.2, y, -.25], .02, .02, k, 4);
   const o = keep(chair.mesh(plainM, 'Floating chair'), 'Floating chair'); o.position.set(-5.5, -.12, 37.5); o.scale.setScalar(1.3);
   ticks.push(t => {o.position.y = -.12 + .02 * sin(t * 1.3); o.rotation.y = .4 + .08 * sin(t * .21); o.rotation.z = .03 * sin(t * .9)});
  }
  // Barrels by the shelter, stacked stores and bedding hung from the north row.
  const barrel = (u, y, v, s = 1) => {
   const n = 10, at = (i, t) => [u + .3 * s * cos(tau * i / n) * (.88 + .12 * sin(t * PI)), y + t * .82 * s, v + .3 * s * sin(tau * i / n) * (.88 + .12 * sin(t * PI))];
   for (let i = 0; i < n; i++) {const c = C(wood[i % 4]); props.quad(at(i, 0), at(i + 1, 0), at(i + 1, .5), at(i, .5), c); props.quad(at(i, .5), at(i + 1, .5), at(i + 1, 1), at(i, 1), c); props.tri(at(i, 1), at(i + 1, 1), [u, y + .82 * s, v], C(0x6a5038))}
  };
  for (const [u, v] of [[-8.6, -4.4], [-8.1, -3.5], [8.4, -4.2], [9.1, -3.6], [8.7, -2.7], [-3.4, 21.8]]) barrel(u, Hg(u, v), v);
  for (let i = 0; i < 10; i++) box(-10.6 + (i % 4) * .62, Hg(-10, -3.4) + floor(i / 4) * .32, -3.4 + (i % 2) * .1, .58, .3, .4, 0xb59a6a, r(-.1, .1));
  const cloth = [0xb7a585, 0x8f4d3a, 0x5d6d73, 0xd8cdb2, 0x7b6b49];
  for (const [kind, u, v, rot] of plan.buildings) {
   if (rot !== 0 || v > -3 || v < -12 || kind === 'shelter' || r() < .25) continue;
   const fv = v + size[kind][1] / 2 + .45, y = Hg(u, fv) + 3.1;
   for (let i = 0; i < 3; i++) {const x = u - 2.5 + i * 1.6 + r(-.2, .2), c = C(cloth[(r() * 5) | 0]), w = r(.55, .8), h = r(.7, 1.15); props.quad([x - w, y, fv], [x + w, y, fv], [x + w * .95, y - h, fv + .05], [x - w * .95, y - h * 1.03, fv + .05], c)}
  }
  // Public pump at the well block, a wayside post with chalk at the gate, the tan-yard notice.
  props.span([2.5, Hg(2.5, -4), -4], [2.5, Hg(2.5, -4) + 1.5, -4], .16, .13, C(0x5b4b3c), 7);
  props.span([2.5, Hg(2.5, -4) + 1.3, -4], [3.2, Hg(2.5, -4) + 1.55, -4], .04, .04, C(0x3a3634), 5);
  box(2.5, Hg(2.5, -4) - .1, -4, 1.9, .5, 1.9, 0x7f776a);
  props.span([-87.5, Hg(-87.5, 6), 6], [-87.5, Hg(-87.5, 6) + 1.55, 6], .11, .1, C(0x8f7f68), 6);
  for (let i = 0; i < 5; i++) box(-87.5, Hg(-87.5, 6) + .5 + i * .18, 6.1, .2, .02, .05, 0xeae4d2);
  props.span([68, Hg(68, 8), 8], [68, Hg(68, 8) + 2.2, 8], .07, .07, C(0x5b4330), 5);
  box(68, Hg(68, 8) + 1.5, 8, 1.4, .55, .05, 0x5b4636);
  keep(props.mesh(plainM, 'Brookhollow props'), 'Brookhollow props');
  {
   const board = paint(256, c => {c.fillStyle = '#4e3b2c'; c.fillRect(0, 0, 256, 256); c.fillStyle = '#efe2c4'; c.font = 'bold 44px Georgia'; c.textAlign = 'center'; c.fillText('NO HIDES', 128, 100); c.fillText('AFTER DARK', 128, 160)}, false);
   const o = new T.Mesh(new T.PlaneGeometry(1.3, .5), new T.MeshLambertMaterial({map: board})); o.position.set(68, Hg(68, 8) + 1.78, 8.04); keep(o, 'Tan-yard notice');
  }
  yield;

  // ---- Kitchen smoke, chimney smoke and lit windows.
  const puff = paint(128, c => {const p = c.createRadialGradient(64, 64, 0, 64, 64, 64); p.addColorStop(0, 'white'); p.addColorStop(.36, '#ffffffb0'); p.addColorStop(1, '#ffffff00'); c.fillStyle = p; c.fillRect(0, 0, 128, 128)}, false);
  const smokeM = new T.SpriteMaterial({map: puff, transparent: true, color: 0xe1dbce, depthWrite: false});
  function smoke(u, y, v, n = 14, rise = 7, spread = 2.4) {
   const s = new T.Group(); s.position.set(u, y, v); frame.add(s);
   const sprites = Array.from({length: n}, () => {const o = new T.Sprite(smokeM.clone()); s.add(o); o.userData.ownMaterial = true; return o});
   ticks.push(t => sprites.forEach((o, i) => {const a = (t * .11 + i / n) % 1; o.position.set(-spread * a * a + .25 * sin(i * 321 + t) * a, rise * a, .4 * a * cos(i * 4 + t)); o.scale.setScalar(.3 + 2 * a); o.material.opacity = .22 * sin(a * PI) ** .62}));
   own.push(s);
  }
  smoke(2.4, Hg(2.4, -2.3) + 1.2, -4.3, 18, 9, 2.8);
  for (const [kind, u, v, rot] of plan.buildings) if (r() < .32 && kind !== 'shelter' && !(v > 22.5 && v < 58)) smoke(u + (rot % 2 ? 0 : 1.84), Hg(u, v) + 8.6, v - 1.5, 9, 5, 1.6);
  // The hearth light is a request to the shared light pool, so the number of
  // lights, and with it every shader program, never changes on reveal.
  const [hx, hz] = fromTown(2.4, -4.1); hearth.set(hx, Hg(2.4, -2.3) + 1, hz); fire.position.copy(hearth);
  yield;

  // ---- Residents.
  const routes = [];
  let seed = 41;
  for (const [role, u, v, rad] of plan.people) {
   const o = make(role === 'door' ? 'person' : 'person', (seed++ % 11) + 1);
   o.traverse(m => {if (m.isMesh) {m.castShadow = true; m.receiveShadow = true}});
   frame.add(o); own.push(o);
   routes.push({o, role, u, v, rad, phase: r(0, tau), speed: role === 'wader' ? .35 : role === 'street' ? .55 : .25});
   if (people.length % 4 === 3) yield;
   people.push(o);
  }
  ticks.push((t, dt) => {
   for (const p of routes) {
    let u = p.u, v = p.v, walk = false, face = p.phase;
    if (p.role === 'street' || p.role === 'wader' || p.role === 'back' || p.role === 'slip') {
     const a = t * p.speed / max(1, p.rad) + p.phase, w = (sin(t * .21 + p.phase) + 1) * .5 > .3;
     u = p.u + cos(a) * p.rad; v = p.v + sin(a * .7) * p.rad * .35; walk = w; face = Math.atan2(-sin(a), cos(a) * .3) ;
     if (!w) {u = p.u + cos(p.phase) * p.rad; v = p.v}
     p.o.rotation.y = Math.atan2(-p.rad * sin(a), p.rad * .35 * .7 * cos(a * .7));
    } else {
     p.o.rotation.y = p.phase + .3 * sin(t * .3 + p.phase);
    }
    p.o.position.set(u, Hg(u, v), v);
    p.o.userData.tick?.(t, walk);
    void face;
   }
  });
  return group;
 }

 const lensPoint = new T.Vector3();
 return {
  floors, build, hearth,
  update(t, dt) {for (const f of ticks) f(t, dt); lamplight().emissiveIntensity = 1.15 * atmosphere.night},
  // Pull the camera in front of any house wall between it and the walker.
  lens(focus, cam) {
   if (!group) return;
   const [fu, fv] = toTownLocal(focus.x, focus.z), [cu, cv] = toTownLocal(cam.position.x, cam.position.z);
   let limit = 1;
   for (const [u, v, w, d, top] of boxes) {
    if (abs(u - fu) > w + 16 || abs(v - fv) > d + 16) continue;
    for (let n = 1; n <= 25; n++) {
     const k = n * .04, x = fu + (cu - fu) * k, z = fv + (cv - fv) * k, y = focus.y + (cam.position.y - focus.y) * k;
     if (abs(x - u) < w + .75 && abs(z - v) < d + .75 && y < top + 1.5) {limit = min(limit, max(.2, k - .08)); break}
    }
   }
   if (limit < 1) {lensPoint.copy(focus); cam.position.lerp(lensPoint, 1 - limit)}
  },
  dispose() {for (const o of own) o.traverse(m => {m.geometry?.dispose()}); own = []; boxes.length = 0; ticks.length = 0; people.length = 0; group = null},
  lights: [fire], spots: SPOTS.map(([label, u, v, text]) => [label, ...(u === null ? v : fromTown(u, v)), text]),
  grade(x, z, base) {const [u, v] = toTown(x, z); return townGrade(u, v, base)},
  water(x, z) {const [u, v] = toTown(x, z); return abs(u) < 100 && v > 20 && v < 110 ? FLOOD : -Infinity},
  wild(x, z) {const [u, v] = toTown(x, z); return !(u > -100 && u < 100 && v > -80 && v < 100)},
  shade(x, z, h, out, rd) {
   // Strip fields on the inside of the bend, between the Landing road and the river.
   const [u, v] = toTown(x, z), rv = river(x, z);
   if (rd.d > 9 && rv.d > rv.half + 14 && u < -105 && u > -330 && rd.side < 0 && rd.road?.id === 'brookhollow_to_landing') {
    const strip = floor((u * .8 + v * .6) / 11), k = (strip * 7919 >>> 0) % 4;
    if (k === 0 || k === 2) {const f = .5 + .5 * sin((u * .6 - v * .8) * 2.6); out.lerp(plough, .55 + .2 * f)}
    else if (k === 1) out.lerp(stubble, .5);
   }
  },
  present(flags) {lit = flags.has('FK_fire_lit') || flags.has('FK_done'); fire.on = true; fire.intensity = lit ? 5 : 1.4},
 };
 function toTownLocal(x, z) {return toTown(x, z)}
 // Town grading in the town frame: dry high street, flooded low lanes, quay and margin.
 function noise(x, z) {return .5 * sin(x * .37 + sin(z * .29)) * cos(z * .41 - x * .13) + .25 * sin(x * 1.3 + z * .9)}
 function townGrade(u, v, base) {
  const edge = max(abs(u) - 96, -74 - v, v - 96);
  const w = 1 - smooth(0, 14, edge);
  if (w <= 0) return base;
  let h;
  if (v < -6) h = max(STREET + (-6 - v) * .032, mix(STREET + (-6 - v) * .032, base, .35)) + .05 * noise(u, v);
  else if (v < 22) h = STREET + .03 * noise(u * .7, v);
  else if (v < 58.5) h = LANES + .05 * noise(u, v);
  else if (v < 61.5) h = mix(LANES + .05, -1.1, smooth(59, 62, v));
  else h = -1.25 - .45 * smooth(62, 76, v);
  if (v > 4 && v < 30 && abs(u) < 13) {const t = smooth(6, 26, v), k = 1 - smooth(10.5, 13, abs(u)); h = mix(h, mix(STREET, LANES - .03, t), k)}
  for (const c of [-50.5, -27.5, 23.75]) if (abs(u - c) < 1.6 && v > 18 && v < 27) h = mix(h, mix(STREET, LANES, smooth(19.5, 25.5, v)), 1 - smooth(1.1, 1.6, abs(u - c)));
  if (u > 17 && v > 54) h = mix(h, -.42 + .1 * noise(u, v) - .55 * smooth(66, 72, v), smooth(17, 22, u));
  return mix(base, h, w);
 }
}

// [label, u, v, text] in the town frame; u null means v holds world [x, z].
const SPOTS = [
 ['Brookhollow road', null, [-14, 52], 'Cart road over the inside of the bend. Hedges, strip fields and the river beyond the willows.'],
 ['Field gate', null, [18, 168], 'A tally-notched gate post. The low strips flooded last spring; the high ones are in stubble.'],
 ['Brookhollow gate', -86, 9.5, 'The high street begins at a chalked wayside post. Smoke from the shelter kitchen.'],
 ['Flood shelter', 0, -1, 'The old grain warehouse. Chalked flood lines on the wall, oldest highest. Tonight\'s is lower.'],
 ['High street', -36, 4, 'Jettied fronts, lime render, the glass shop\'s bowls in the window. NO RIVERGLASS FOR CELLARS.'],
 ['The slip', 0, 17, 'The river has climbed the slip. A chair floats upright in the lane below.'],
 ['Low lanes', -4, 38, 'Chalked rings on every door: searched, empty, everyone out.'],
 ['Brookhollow quay', 0, 62, 'Hoist, lighter and Nan\'s worn step. The Drowned Lamb\'s river door is shut.'],
 ['Reed margin', 28, 60, 'Feeding traces in the mud. Rag stakes mark the closed nesting ground.']
];
