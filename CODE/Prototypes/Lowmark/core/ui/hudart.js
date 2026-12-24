// Hand-made material for the game interface, painted once into canvases at
// start and handed to the stylesheet as CSS images (style.js reads the
// --h-* properties). Pre-EoC RuneScape framed its interface in carved stone and
// timber with worn edges (oldschool.runescape.wiki/w/Interface); Caelmor's
// version is its own: weathered river oak, dark fieldstone, bronze fittings
// gone green at the rivets, and vellum, the same family as the front screens'
// oak, bronze and parchment (front_style.js). Every surface is noise, grain,
// bevel and wear from a seeded source, with each corner, tab stone and slot
// painted separately so no two are quite alike. Nothing here runs per frame.
import {seeded} from '../../kit/finishes.js';

const {PI, sin, cos, floor, min, max, abs, hypot, atan2} = Math, tau = PI * 2;
const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
const mixc = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const hex = h => [(h >> 16) & 255, (h >> 8) & 255, h & 255];

// Tileable value noise on an n-pixel square with `cells` cells per side.
function field(n, cells, seed) {
 const r = seeded(seed), g = new Float32Array(cells * cells);
 for (let i = 0; i < g.length; i++) g[i] = r();
 const sm = t => t * t * (3 - 2 * t);
 return (x, y) => {
  const u = (x / n * cells % cells + cells) % cells, v = (y / n * cells % cells + cells) % cells;
  const i = floor(u), j = floor(v), fu = sm(u - i), fv = sm(v - j), i1 = (i + 1) % cells, j1 = (j + 1) % cells;
  const a = g[j * cells + i], b = g[j * cells + i1], c = g[j1 * cells + i], d = g[j1 * cells + i1];
  return a + (b - a) * fu + (c - a) * fv + (a - b - c + d) * fu * fv;
 };
}
function fbm(n, base, oct, seed) {
 const fs = Array.from({length: oct}, (_, k) => field(n, base << k, seed + k * 101));
 return (x, y) => {let s = 0, w = .5, t = 0; for (const f of fs) {s += f(x, y) * w; t += w; w *= .5} return s / t};
}
function canvas(w, h = w) {const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]}
// Per-pixel painter: fn(x, y) -> [r, g, b, a] (a 0..1).
function pixels(w, h, fn) {
 const [c, g] = canvas(w, h), img = g.createImageData(w, h), d = img.data;
 for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
  const p = fn(x, y), o = (y * w + x) * 4; if (!p) continue;
  d[o] = p[0]; d[o + 1] = p[1]; d[o + 2] = p[2]; d[o + 3] = 255 * clamp(p[3] ?? 1);
 }
 g.putImageData(img, 0, 0); return c;
}

// ---- Surfaces ----
// Weathered oak: long grain along X, rays, a knot or two, silvered where worn.
function oakSample(n, seed) {
 const grain = fbm(n, 2, 4, seed), streak = field(n, 6, seed + 9), wear = fbm(n, 3, 3, seed + 17);
 return (x, y) => {
  const g = grain(x * .25, y * 2.2), s = streak(x * .12, y * 3.5), w = wear(x, y);
  const lines = .5 + .5 * sin((y + g * 26 + s * 6) * 1.35);
  let c = mixc([46, 31, 18], [112, 78, 46], clamp(g * .9 + lines * .32 - .1));
  c = mixc(c, [128, 112, 92], clamp((w - .62) * 2.2) * .5);   // silvered wear
  const dark = lines < .12 ? .7 : 1;
  return [c[0] * dark, c[1] * dark, c[2] * dark];
 };
}
function oak(n = 256) {const f = oakSample(n, 311); return pixels(n, n, (x, y) => f(x, y))}
// Dark fieldstone: mottled, speckled, a few hairline cracks, warm brown-grey.
function stone(n = 256, seed = 71, base = [50, 44, 36]) {
 const big = fbm(n, 3, 4, seed), fine = field(n, 64, seed + 3), r = seeded(seed + 5);
 const c = pixels(n, n, (x, y) => {
  const b = big(x, y), f = fine(x, y), sp = r();
  let k = .72 + b * .55 + (f - .5) * .18 + (sp < .03 ? -.18 : sp > .985 ? .16 : 0);
  return [base[0] * k, base[1] * k * (.98 + b * .04), base[2] * k * (.95 + b * .08)];
 });
 const g = c.getContext('2d');
 for (let i = 0; i < 3; i++) {
  let x = r(0, n), y = r(0, n); g.strokeStyle = 'rgba(12,9,6,.28)'; g.lineWidth = r(.6, 1.2); g.beginPath(); g.moveTo(x, y);
  for (let j = 0; j < 9; j++) {x += r(-9, 9); y += r(-9, 9); g.lineTo(x, y)} g.stroke();
 }
 return c;
}
// Vellum: warm, fibrous, foxed at random.
function vellum(n = 256) {
 const big = fbm(n, 3, 4, 903), fib = field(n, 96, 907), r = seeded(911);
 const c = pixels(n, n, (x, y) => {
  const b = big(x, y), f = fib(x * .4, y * 2);
  const k = .86 + b * .2 + (f - .5) * .07;
  return [232 * k, 214 * k, 172 * k * (.96 + b * .05)];
 });
 const g = c.getContext('2d');
 for (let i = 0; i < 14; i++) {const x = r(0, n), y = r(0, n), s = r(.6, 2.2); g.fillStyle = `rgba(140,90,40,${r(.05, .14)})`; g.beginPath(); g.arc(x, y, s, 0, tau); g.fill()}
 return c;
}
// Fine grit: transparent specks to lay over a gradient (orb liquid, buttons).
function grit(n = 128) {
 const f = field(n, 32, 404), r = seeded(405);
 return pixels(n, n, (x, y) => {const v = f(x, y) + (r() - .5) * .5; return v > .5 ? [255, 236, 200, (v - .5) * .22] : [0, 0, 0, (.5 - v) * .3]});
}

// ---- Bronze ----
// Hammered bronze with verdigris in the low places: k 0..1 is the light on the face.
function bronze(k, pat, ham) {
 let c = mixc([70, 42, 16], [236, 196, 120], clamp(k * .95 + ham * .18));
 if (k > .85) c = mixc(c, [255, 240, 196], (k - .85) * 3);
 return mixc(c, [72, 128, 108], clamp((pat - .6) * 2.4) * .65);
}

// ---- The frame: an oak band for border-image (9-slice, stretched) ----
// Square S, band B px; the inner edge carries a bronze bead, the outer edge is chipped.
function frameBand(S = 512, B = 30, seed = 41) {
 const wood = oakSample(S, seed), chip = fbm(S, 24, 3, seed + 1), pat = fbm(S, 12, 2, seed + 3);
 return pixels(S, S, (x, y) => {
  const dl = x, dr = S - 1 - x, dt = y, db = S - 1 - y, d = min(dl, dr, dt, db);
  if (d >= B) return null;
  const vert = min(dl, dr) < min(dt, db);
  // Grain runs along the band; mitred corners swap direction on the diagonal.
  const along = vert ? y : x, across = vert ? (dl < dr ? dl : dr) : (dt < db ? dt : db);
  const c0 = wood(along * 1.0, across * 2.4 + (vert ? 97 : 0));
  // Outer chips: the edge eaten in by noise.
  const eat = chip(x, y) * 5.5 - 1;
  if (d < eat) return null;
  let t = d / B, light = 1;
  // Bevel: a lit rounded top edge on the outside, a shadowed inner fall.
  const lit = (dt === d || dl === d) ? 1 : -1;
  light *= 1 + .38 * lit * clamp(1 - abs(t - .16) / .16) - .45 * clamp((t - .72) / .2);
  if (abs(d - eat) < 1.5) light *= .55;                 // dark rim where chipped
  // Bronze bead on the inner edge.
  if (t > .8 && t < .93) {const k = .5 + .5 * cos((t - .865) / .065 * PI) * (lit > 0 ? 1 : .7); const b = bronze(k * .9, pat(x, y), chip(x * 2, y * 2)); return [b[0], b[1], b[2], 1]}
  if (t >= .93) return [14, 9, 5, .9];
  // Mitre seam at the corners.
  if (abs(min(dl, dr) - min(dt, db)) < .8 && d < B * .8) light *= .5;
  return [c0[0] * light, c0[1] * light, c0[2] * light, 1];
 });
}
// A bronze corner bracket for one corner (fx, fy flip it): two tapered straps
// meeting in a lobed knuckle, cast and hammered, bevelled toward the light, rivets
// proud, verdigris in the hollows. Each corner is drawn from its own seed.
function bracket(n = 112, seed = 1, fx = 1, fy = 1) {
 const r = seeded(seed), [c, g] = canvas(n), w = n * .27, la = n * r(.78, .92), lb = n * r(.78, .92), j = () => r(-1.2, 1.2);
 g.translate(fx > 0 ? 0 : n, fy > 0 ? 0 : n); g.scale(fx, fy);
 const path = () => {
  g.beginPath(); g.moveTo(3, 3); g.lineTo(la, 3 + j());
  g.quadraticCurveTo(la + 4, w * .45, la - 2, w * .72 + j());           // strap end, rounded
  g.lineTo(w * 1.55, w * .78 + j()); g.quadraticCurveTo(w * 1.05, w * 1.05, w * .78 + j(), w * 1.55);
  g.lineTo(w * .72 + j(), lb - 2); g.quadraticCurveTo(w * .45, lb + 4, 3 + j(), lb); g.closePath();
 };
 const knob = () => {g.beginPath(); g.arc(w * .9, w * .9, w * .78, 0, tau)};
 // Shadow on the frame below.
 g.save(); g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 4; g.shadowOffsetX = 2.5; g.shadowOffsetY = 3.5; g.fillStyle = '#000'; path(); g.fill(); knob(); g.fill(); g.restore();
 // Cast face: a gradient from the lit corner.
 const gr = g.createLinearGradient(0, 0, n * .8, n * .8);
 gr.addColorStop(0, '#f4d590'); gr.addColorStop(.25, '#c8924a'); gr.addColorStop(.6, '#8a5a26'); gr.addColorStop(1, '#5a3814');
 g.fillStyle = gr; path(); g.fill(); knob(); g.fill();
 // Hammer marks and patina, kept inside the metal.
 g.save(); path(); g.clip();
 for (let i = 0; i < 90; i++) {const x = r(0, n), y = r(0, n), s = r(1.5, 5); g.fillStyle = r() < .5 ? 'rgba(255,236,190,.16)' : 'rgba(40,20,6,.2)'; g.beginPath(); g.ellipse(x, y, s, s * .7, r(0, 3), 0, tau); g.fill()}
 for (let i = 0; i < 14; i++) {const x = r(w * .3, la), y = r(1, w), s = r(2, 6); const gp = g.createRadialGradient(x, y, 0, x, y, s); gp.addColorStop(0, 'rgba(84,140,112,.55)'); gp.addColorStop(1, 'rgba(84,140,112,0)'); g.fillStyle = gp; g.fillRect(x - s, y - s, 2 * s, 2 * s); g.fillRect(y - s, x - s, 2 * s, 2 * s)}
 g.restore();
 // Bevel: a bright line on the lit edges, dark on the far ones.
 g.lineJoin = 'round'; g.lineWidth = 2; g.strokeStyle = 'rgba(40,20,6,.9)'; path(); g.stroke();
 g.save(); g.translate(.9, .9); g.lineWidth = 1.1; g.strokeStyle = 'rgba(255,240,200,.55)'; g.beginPath(); g.moveTo(4, lb - 4); g.lineTo(4, 4); g.lineTo(la - 4, 4); g.stroke(); g.restore();
 g.lineWidth = 1.6; g.strokeStyle = 'rgba(30,14,4,.85)'; knob(); g.stroke();
 const kg = g.createRadialGradient(w * .7, w * .7, 1, w * .9, w * .9, w * .78); kg.addColorStop(0, 'rgba(255,240,200,.45)'); kg.addColorStop(.6, 'rgba(255,240,200,0)'); kg.addColorStop(1, 'rgba(0,0,0,.35)');
 g.fillStyle = kg; knob(); g.fill();
 // Rivets.
 for (const [x, y, rr] of [[w * .9, w * .9, w * .3], [la * .74, w * .42, w * .19], [w * .42, lb * .74, w * .19]]) {
  g.fillStyle = 'rgba(0,0,0,.5)'; g.beginPath(); g.arc(x + 1, y + 1.4, rr, 0, tau); g.fill();
  const rg = g.createRadialGradient(x - rr * .35, y - rr * .35, 0, x, y, rr); rg.addColorStop(0, '#fff2c8'); rg.addColorStop(.35, '#d8a858'); rg.addColorStop(1, '#4a2c0e');
  g.fillStyle = rg; g.beginPath(); g.arc(x, y, rr, 0, tau); g.fill();
 }
 return c;
}

// ---- Minimap ring and compass ----
// Ring around a hole of radius ri (fraction of the half size): oak rim, a bronze
// inner lip, four bronze bands with studs, a soft shadow cast onto the map.
function mapRing(n = 512, ri = .864, seed = 61) {
 const wood = oakSample(n * 2, seed), chip = fbm(n, 30, 3, seed + 2), pat = fbm(n, 10, 3, seed + 4), ham = field(n, 40, seed + 5), h = n / 2, R0 = ri * h;
 const bands = [-.65, .95, 2.5, 4.05].map(a => a + seeded(seed)() * .1);
 return pixels(n, n, (x, y) => {
  const dx = x - h + .5, dy = y - h + .5, d = hypot(dx, dy), a = atan2(dy, dx);
  if (d < R0) {const s = clamp(1 - (R0 - d) / (h * .09)); return s > 0 ? [8, 6, 4, s * s * .7] : null}
  const eat = h - 3 - chip(x, y) * 7;
  if (d > eat) return d < eat + 3 ? [0, 0, 0, .35 * (1 - (d - eat) / 3)] : null;
  const t = (d - R0) / (eat - R0);   // 0 at the lip, 1 at the outer edge
  // Light from the upper left on a rounded rim.
  const nx = cos(a), ny = sin(a), face = -(nx + ny) * .7071, curve = sin(t * PI);
  if (t < .14) {const k = .45 + .4 * (-face) * (1 - t / .14) + .25 * curve; return [...bronze(clamp(.5 - face * .35 + (t < .04 ? -.25 : 0)), pat(x, y), ham(x, y)), 1].map((v, i) => i < 3 ? v * (.75 + k * .4) : v)}
  for (const b of bands) {
   // A bronze strap across the rim, darker at its edges, one rivet proud in the middle.
   const da = abs(((a - b + PI) % tau + tau) % tau - PI), s = da * d, ring = (t - .5) * (eat - R0);
   if (s < 17) {
    if (s > 15) return [24, 14, 6, 1];
    const sd = hypot(s, ring);
    if (sd < 7) {const k = clamp(.95 - sd / 7 * .6 + face * .25); return [...bronze(k, pat(x, y) + .2, 0), 1]}
    if (sd < 8.4) return [30, 16, 6, 1];
    const k = .42 + face * .32 * curve + curve * .22 - s / 17 * .15;
    return [...bronze(clamp(k), pat(x, y), ham(x, y)), 1];
   }
  }
  const c = wood(a * 260 + 800, t * 60);
  const k = .72 + face * .3 * curve + curve * .2 - (t > .9 ? .3 : 0);
  return [c[0] * k, c[1] * k, c[2] * k, 1];
 });
}
// The compass dish: a bronze disc with an engraved rose and quarter ticks.
function compassDisc(n = 160, seed = 83) {
 const pat = fbm(n, 6, 3, seed), ham = field(n, 30, seed + 1), h = n / 2;
 const c = pixels(n, n, (x, y) => {
  const dx = x - h + .5, dy = y - h + .5, d = hypot(dx, dy) / h, a = atan2(dy, dx);
  if (d > .98) return d < 1.04 ? [0, 0, 0, .4] : null;
  const face = -(cos(a) + sin(a)) * .7071;
  if (d > .82) return [...bronze(.5 + face * .4 * (d > .9 ? 1 : -1), pat(x, y), ham(x, y)), 1];
  const dish = .32 + .18 * (1 - d) - face * .12 * d;
  return [...mixc(bronze(dish, pat(x, y) * .9, ham(x, y)), [34, 28, 20], .55), 1];
 });
 const g = c.getContext('2d');
 g.translate(h, h); g.strokeStyle = 'rgba(255,230,170,.35)'; g.lineWidth = 1.2;
 for (let i = 0; i < 16; i++) {const a = i / 16 * tau, l = i % 4 ? .7 : .56; g.beginPath(); g.moveTo(cos(a) * h * l, sin(a) * h * l); g.lineTo(cos(a) * h * .8, sin(a) * h * .8); g.stroke()}
 g.strokeStyle = 'rgba(0,0,0,.5)'; g.beginPath(); g.arc(0, 0, h * .81, 0, tau); g.stroke();
 return c;
}
// Orb bezel: a thick bronze ring with a dark seat for the glass.
function bezel(n = 128, hole = .74, seed = 91) {
 const pat = fbm(n, 8, 3, seed), ham = field(n, 36, seed + 1), chip = field(n, 40, seed + 2), h = n / 2;
 return pixels(n, n, (x, y) => {
  const dx = x - h + .5, dy = y - h + .5, d = hypot(dx, dy) / h, a = atan2(dy, dx);
  const out = .97 - chip(x, y) * .03;
  if (d < hole) return d > hole - .05 ? [0, 0, 0, .6 * (d - hole + .05) / .05] : null;
  if (d > out) return d < out + .06 ? [0, 0, 0, .45] : null;
  const t = (d - hole) / (out - hole), face = -(cos(a) + sin(a)) * .7071, curve = sin(t * PI);
  let k = .5 + face * (t < .5 ? -.42 : .42) * curve + curve * .12;
  if (t < .12) k *= .55;
  return [...bronze(clamp(k), pat(x, y), ham(x, y)), 1];
 });
}
// The orb's glass: a highlight and a darkening toward the rim, over the liquid.
function gloss(n = 128) {
 const h = n / 2;
 const c = pixels(n, n, (x, y) => {
  const dx = (x - h) / h, dy = (y - h) / h, d = hypot(dx, dy); if (d > 1) return null;
  const rim = clamp((d - .55) / .45) ** 2 * .55;
  return [0, 0, 0, rim];
 });
 const g = c.getContext('2d');
 const hl = g.createRadialGradient(h * .72, h * .58, 0, h * .72, h * .58, h * .55);
 hl.addColorStop(0, 'rgba(255,250,235,.55)'); hl.addColorStop(.5, 'rgba(255,250,235,.12)'); hl.addColorStop(1, 'rgba(255,250,235,0)');
 g.fillStyle = hl; g.beginPath(); g.ellipse(h * .78, h * .62, h * .42, h * .28, -.6, 0, tau); g.fill();
 g.fillStyle = 'rgba(255,245,220,.25)'; g.beginPath(); g.ellipse(h * 1.3, h * 1.45, h * .16, h * .07, -.7, 0, tau); g.fill();
 return c;
}

// ---- Tab stones and slots ----
// One irregular stone: a polygon with chamfered, uneven corners, bevelled and textured.
function stoneTab(w, hgt, seed, lit) {
 const r = seeded(seed), tex = fbm(128, 4, 4, seed + 1), fine = field(128, 48, seed + 2);
 const ch = () => r(3, 8);
 const poly = [[ch(), 0], [w - ch(), 0], [w, ch()], [w - r(0, 2), hgt], [r(0, 2), hgt], [0, ch()]].map(([x, y]) => [x + r(-.8, .8), y + r(-.6, .6)]);
 const inside = (x, y) => {let c = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {const [xi, yi] = poly[i], [xj, yj] = poly[j]; if ((yi > y) !== (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi) c = !c} return c};
 const base = lit ? [92, 58, 34] : [62, 55, 45];
 const pat = fbm(128, 8, 2, seed + 4);
 return pixels(w, hgt, (x, y) => {
  if (!inside(x + .5, y + .5)) return null;
  const e = [[-2, 0], [0, -2], [2, 0], [0, 2]].map(([a, b]) => inside(x + .5 + a, y + .5 + b) ? 0 : 1);
  let k = .78 + tex(x * 2, y * 2) * .45 + (fine(x * 2, y * 2) - .5) * .16;
  if (e[0] || e[1]) k *= 1.32; if (e[2]) k *= .62;
  if (!e.some(Boolean)) {const e2 = [[-4, 0], [0, -4], [4, 0]].map(([a, b]) => inside(x + .5 + a, y + .5 + b) ? 0 : 1); if (e2[0] || e2[1]) k *= 1.12; if (e2[2]) k *= .85}
  let c = [base[0] * k, base[1] * k, base[2] * k];
  if (lit) {
   const glow = clamp(1 - hypot((x - w / 2) / (w * .55), (y - hgt * .55) / (hgt * .7)));
   c = mixc(c, [196, 92, 40], glow * .45);
   if (e.some(Boolean)) c = bronze(.75 + (e[0] || e[1] ? .2 : -.3), pat(x * 2, y * 2), 0);
  }
  return c;
 });
}
// An inventory slot: a shallow hollow worked into the panel stone.
function hollow(n, seed) {
 const r = seeded(seed), f = fbm(n, 3, 3, seed), rr = n * r(.4, .46), sq = r(1.6, 2.4), ox = r(-1, 1), oy = r(-1, 1);
 return pixels(n, n, (x, y) => {
  const dx = (x - n / 2 - ox) / rr, dy = (y - n / 2 - oy) / rr, d = (abs(dx) ** (sq * 2) + abs(dy) ** (sq * 2)) ** (1 / (sq * 2)) + (f(x, y) - .5) * .12;
  if (d > 1.06) return null;
  if (d > .96) return [255, 228, 180, .06 * (1 - (d - .96) / .1) * (dy > 0 ? 1 : .2)];   // lit lower lip
  const top = clamp(-dy * .6 + .4), depth = clamp((d - .55) / .41);
  return [6, 4, 2, .14 + .22 * depth * top + .04];
 });
}
// A small stone plate for a number beside an orb.
function plate(w = 96, h = 30, seed = 131) {
 const f = fbm(w, 4, 3, seed), chip = field(w, 26, seed + 1);
 return pixels(w, h, (x, y) => {
  const ex = min(x, w - 1 - x), ey = min(y, h - 1 - y), e = min(ex * .7, ey) - chip(x, y) * 2.5;
  if (e < 0) return null;
  let k = .55 + f(x, y) * .5; if (ey < 2.5 && y < h / 2) k *= 1.4; if (ey < 2.5 && y > h / 2) k *= .55;
  const fade = clamp(x / (w * .25));   // fades out toward the orb side? no: toward the left end
  return [36 * k, 30 * k, 24 * k, .92 * (.35 + .65 * fade)];
 });
}

let done = null;
// Paint everything once and publish the --h-* properties on the document root.
// One surface per idle slot (none takes more than a few tens of milliseconds),
// encoded off the main thread to blob URLs; the stylesheet's flat colours stand
// in for the moment before each arrives (behind the loading screen).
export function hudArt() {
 if (done) return done;
 const t0 = performance.now(), root = document.documentElement.style, T0 = {};
 const jobs = [['band', () => frameBand()], ['stone', () => stone()], ['oak', () => oak()], ['vellum', () => vellum()], ['ring', () => mapRing()], ['bezel', () => bezel()], ['gloss', () => gloss()], ['dial', () => compassDisc()],
  ['tl', () => bracket(112, 3, 1, 1)], ['tr', () => bracket(112, 5, -1, 1)], ['bl', () => bracket(112, 7, 1, -1)], ['br', () => bracket(112, 11, -1, -1)],
  ['stone2', () => stone(256, 77, [40, 36, 30])], ['grit', () => grit()], ['plate', () => plate()]];
 for (let i = 0; i < 6; i++) jobs.push(['tab' + i, () => stoneTab(80, 62, 200 + i * 13, false)], ['tabon' + i, () => stoneTab(80, 62, 200 + i * 13, true)]);
 for (let i = 0; i < 4; i++) jobs.push(['slot' + i, () => hollow(72, 500 + i * 7)]);
 let busy = 0;
 done = new Promise(res => {
  const next = () => {
   const job = jobs.shift();
   if (!job) {res({ms: busy, wall: performance.now() - t0, T0}); return}
   const t = performance.now(), c = job[1]();
   c.toBlob(b => root.setProperty('--h-' + job[0], 'url(' + URL.createObjectURL(b) + ')'));
   busy += T0[job[0]] = Math.round(performance.now() - t);
   setTimeout(next, 0);
  };
  next();
 });
 return done;
}
