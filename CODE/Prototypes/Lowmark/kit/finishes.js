// Procedural surface finishes for any location: fieldstone, dressed quoins,
// limewash render, cleft oak, tarred boards, stone slate, thatch, setts, straw,
// rotten ice and a lettering atlas. Every texture is painted on a canvas from a
// seeded random source, tiles seamlessly where it repeats, and is near neutral
// so vertex colours tint it. One cached material per finish.
import * as T from 'three';
import {substanceFinishes} from './substance.js';

const {sin, cos, PI, abs, min, max, sqrt, floor} = Math, tau = PI * 2;
export const seeded = n => {let s = (n * 2654435761) >>> 0 || 1; return (a = 0, b = 1) => {s = (Math.imul(1664525, s) + 1013904223) >>> 0; return a + (b - a) * s / 4294967296}};

export function canvasTexture(n, paint, {repeat = true, name = ''} = {}) {
 const c = document.createElement('canvas'); c.width = c.height = n; paint(c.getContext('2d'), n);
 const t = new T.CanvasTexture(c); if (repeat) t.wrapS = t.wrapT = T.RepeatWrapping;
 t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.name = name; return t;
}
// Draw fn at (x, y) and at its wrapped copies so the tile repeats without seams.
const wrap = (n, x, y, reach, fn) => {for (const dx of [-n, 0, n]) for (const dy of [-n, 0, n]) if (x + dx > -reach && x + dx < n + reach && y + dy > -reach && y + dy < n + reach) fn(x + dx, y + dy)};
const rgb = (r, g, b, a = 1) => `rgba(${r | 0},${g | 0},${b | 0},${a})`;

// Irregular rubble fieldstone in rough courses; each stone shaded for relief.
function fieldstone(c, n, r) {
 c.fillStyle = '#9d968a'; c.fillRect(0, 0, n, n);
 for (let i = 0; i < 9000; i++) {c.fillStyle = r() < .5 ? '#5f574c' : '#d8d2c4'; c.globalAlpha = r(.05, .25); c.fillRect(r(0, n), r(0, n), r(1, 3), r(1, 3))}
 c.globalAlpha = 1;
 const rows = 9, rh = n / rows;
 for (let row = 0; row < rows; row++) {
  let x = r(0, 40);
  while (x < n + 10) {
   const w = rh * r(.9, 2.1), h = rh * r(.72, .98), cx = x + w / 2, cy = row * rh + rh / 2 + r(-3, 3);
   const g = r(.78, 1.12), tint = r();
   const base = tint < .25 ? [138, 128, 112] : tint < .5 ? [150, 146, 138] : tint < .75 ? [128, 114, 96] : [160, 150, 128];
   const pts = []; const k = 7 + floor(r(0, 4));
   for (let j = 0; j < k; j++) {const a = j / k * tau + r(-.2, .2); pts.push([cos(a) * w * .5 * r(.82, 1), sin(a) * h * .5 * r(.8, 1)])}
   wrap(n, cx, cy, w, (X, Y) => {
    c.save(); c.translate(X, Y);
    const path = () => {c.beginPath(); pts.forEach(([a, b], j) => j ? c.lineTo(a, b) : c.moveTo(a, b)); c.closePath()};
    c.fillStyle = rgb(40, 34, 28, .55); c.translate(1.5, 2.5); path(); c.fill(); c.translate(-1.5, -2.5);
    const grad = c.createLinearGradient(-w * .3, -h * .5, w * .25, h * .5);
    grad.addColorStop(0, rgb(base[0] * g * 1.25, base[1] * g * 1.25, base[2] * g * 1.22)); grad.addColorStop(.55, rgb(base[0] * g, base[1] * g, base[2] * g)); grad.addColorStop(1, rgb(base[0] * g * .7, base[1] * g * .7, base[2] * g * .7));
    c.fillStyle = grad; path(); c.fill();
    c.save(); path(); c.clip();
    for (let s = 0; s < 26; s++) {c.fillStyle = r() < .5 ? '#2e261d' : '#f6efe0'; c.globalAlpha = r(.05, .2); c.beginPath(); c.arc(r(-w / 2, w / 2), r(-h / 2, h / 2), r(.5, 3), 0, tau); c.fill()}
    if (r() < .3) {c.fillStyle = r() < .5 ? '#7d8a4a' : '#c4b878'; for (let s = 0; s < 14; s++) {c.globalAlpha = r(.15, .45); c.beginPath(); c.arc(r(-w / 2, w / 2), r(-h / 2, 0), r(1, 4), 0, tau); c.fill()}}
    c.restore(); c.restore(); c.globalAlpha = 1;
   });
   x += w + r(1, 4);
  }
 }
}
// Coursed, roughly squared stone for quoins, lintels, piers and steps.
function ashlar(c, n, r) {
 c.fillStyle = '#b3ab9c'; c.fillRect(0, 0, n, n);
 for (let i = 0; i < 16000; i++) {c.fillStyle = r() < .5 ? '#4f483f' : '#efe9dc'; c.globalAlpha = r(.04, .2); c.fillRect(r(0, n), r(0, n), r(.6, 2.6), r(.6, 2.6))}
 for (let i = 0; i < 60; i++) {c.fillStyle = r() < .6 ? '#6c6458' : '#d6cfbf'; c.globalAlpha = r(.05, .14); c.beginPath(); c.arc(r(0, n), r(0, n), r(8, 40), 0, tau); c.fill()}
 c.globalAlpha = .55; c.strokeStyle = '#4a4238'; c.lineWidth = 3; c.strokeRect(1.5, 1.5, n - 3, n - 3);
 c.globalAlpha = .35; c.strokeStyle = '#f3ecdd'; c.lineWidth = 2; c.beginPath(); c.moveTo(5, n - 5); c.lineTo(5, 5); c.lineTo(n - 5, 5); c.stroke();
 for (let i = 0; i < 46; i++) {const y = r(0, n); c.globalAlpha = r(.05, .12); c.fillStyle = '#3d362e'; c.fillRect(r(0, n), y, r(20, 90), 1)}
}
// Limewash over render: chalky, mottled, faint trowel arcs, hairline cracks.
function limewash(c, n, r) {
 c.fillStyle = '#ece6da'; c.fillRect(0, 0, n, n);
 for (let i = 0; i < 260; i++) {const x = r(0, n), y = r(0, n), s = r(14, 70); wrap(n, x, y, s, (X, Y) => {const g = c.createRadialGradient(X, Y, 0, X, Y, s); const d = r() < .55; g.addColorStop(0, d ? 'rgba(120,108,88,.09)' : 'rgba(255,255,250,.2)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(X - s, Y - s, s * 2, s * 2)})}
 for (let i = 0; i < 180; i++) {const x = r(0, n), y = r(0, n), s = r(10, 34), a = r(0, tau); wrap(n, x, y, s, (X, Y) => {c.strokeStyle = r() < .5 ? 'rgba(110,96,74,.08)' : 'rgba(255,255,255,.14)'; c.lineWidth = r(2, 6); c.beginPath(); c.arc(X, Y, s, a, a + r(.6, 1.6)); c.stroke()})}
 for (let i = 0; i < 14000; i++) {c.fillStyle = r() < .55 ? '#6b5f4c' : '#ffffff'; c.globalAlpha = r(.03, .16); c.fillRect(r(0, n), r(0, n), r(.5, 2.2), r(.5, 2.2))}
 c.globalAlpha = 1;
 for (let i = 0; i < 9; i++) {
  let x = r(0, n), y = r(0, n); c.strokeStyle = 'rgba(70,60,48,.32)'; c.lineWidth = .8; c.beginPath(); c.moveTo(x, y);
  for (let j = 0; j < 14; j++) {x += r(-6, 6); y += r(2, 9); c.lineTo(x, y)} c.stroke();
 }
}
// Cleft oak: fibres running along V past a few knots, with checks.
function oak(c, n, r) {
 c.fillStyle = '#c8b398'; c.fillRect(0, 0, n, n);
 const knots = [[r(0, n), r(0, n)], [r(0, n), r(0, n)]];
 for (let i = 0; i < 1500; i++) {
  const x = r(0, n), y = r(-60, n); c.strokeStyle = i % 3 ? '#3a1d0e' : '#fff6dd'; c.globalAlpha = .03 + r() * .15; c.lineWidth = .4 + r() ** 4 * 6; c.beginPath();
  for (let j = 0, k = 2 + r() * 30; j < k; j++) {const h = y + j * 6; let q = x + sin(h * .02 + x * .03) * 2; for (const [a, b] of knots) {const dx = x - a, dy = h - b; q += Math.sign(dx) * 9 * Math.exp(-dx * dx / 600 - dy * dy / 2400)} c.lineTo(q, h)}
  c.stroke();
 }
 for (const [a, b] of knots) {c.fillStyle = '#3a2113'; c.globalAlpha = .45; c.beginPath(); c.ellipse(a, b, 4, 9, .1, 0, tau); c.fill()}
 for (let i = 0; i < 60; i++) {c.fillStyle = i % 3 ? '#43281a' : '#fff6d2'; c.globalAlpha = .16 * r(); c.fillRect(r(0, n), r(0, n), .7 + r() * 3, 20 + r() * 140)}
}
// Weathered, tarred boards: dark, streaked, silvering where the tar is worn.
function tarred(c, n, r) {
 c.fillStyle = '#8a7a68'; c.fillRect(0, 0, n, n);
 for (let i = 0; i < 2200; i++) {c.fillStyle = r() < .6 ? '#2a211b' : '#d9cdb9'; c.globalAlpha = r(.03, .2); c.fillRect(r(0, n), r(-40, n), r(.5, 3), r(10, 160))}
 for (let i = 0; i < 40; i++) {c.fillStyle = '#1c1612'; c.globalAlpha = r(.05, .2); c.beginPath(); c.ellipse(r(0, n), r(0, n), r(6, 30), r(20, 90), 0, 0, tau); c.fill()}
}
// A single stone slate: split face, lichen, darker lower edge.
function slate(c, n, r) {
 const g = c.createLinearGradient(0, 0, 0, n); g.addColorStop(0, '#9f978c'); g.addColorStop(.75, '#bdb6aa'); g.addColorStop(1, '#5d564d');
 c.fillStyle = g; c.fillRect(0, 0, n, n);
 for (let i = 0; i < 70; i++) {const y = r(0, n); c.globalAlpha = r(.04, .14); c.fillStyle = r() < .5 ? '#3f3a33' : '#f1ebde'; c.fillRect(0, y, n, r(1, 4))}
 for (let i = 0; i < 9000; i++) {c.fillStyle = r() < .5 ? '#3b352d' : '#f6f1e6'; c.globalAlpha = r(.03, .16); c.fillRect(r(0, n), r(0, n), r(.5, 2.5), r(.5, 2.5))}
 for (let k = 0; k < 7; k++) {const x = r(0, n), y = r(n * .2, n), col = r() < .5 ? '#c9c07a' : r() < .5 ? '#8f9a5c' : '#e3dcc0'; for (let i = 0; i < 40; i++) {c.fillStyle = col; c.globalAlpha = r(.15, .5); c.beginPath(); c.arc(x + r(-18, 18), y + r(-12, 12), r(1, 4.5), 0, tau); c.fill()}}
}
// Thatch: long straw strokes falling down the roof, course bands, weathering.
function thatch(c, n, r) {
 c.fillStyle = '#b29a6c'; c.fillRect(0, 0, n, n);
 for (let i = 0; i < 9000; i++) {
  const x = r(0, n), y = r(0, n), l = r(14, 46), a = PI / 2 + r(-.18, .18), v = r();
  wrap(n, x, y, l, (X, Y) => {c.strokeStyle = v < .35 ? '#4b3a23' : v < .7 ? '#8f7a52' : '#e8d8a6'; c.globalAlpha = r(.12, .5); c.lineWidth = r(.6, 2.1); c.beginPath(); c.moveTo(X, Y); c.lineTo(X + cos(a) * l, Y + sin(a) * l); c.stroke()});
 }
 c.globalAlpha = 1;
 for (let k = 0; k < 4; k++) {const y = k * n / 4; const g = c.createLinearGradient(0, y, 0, y + n / 4); g.addColorStop(0, 'rgba(40,30,18,0)'); g.addColorStop(.85, 'rgba(40,30,18,.0)'); g.addColorStop(1, 'rgba(40,30,18,.32)'); c.fillStyle = g; c.fillRect(0, y, n, n / 4)}
 for (let i = 0; i < 30; i++) {const x = r(0, n), y = r(0, n), s = r(10, 50); wrap(n, x, y, s, (X, Y) => {const g = c.createRadialGradient(X, Y, 0, X, Y, s); g.addColorStop(0, r() < .5 ? 'rgba(80,92,50,.28)' : 'rgba(50,40,28,.25)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(X - s, Y - s, 2 * s, 2 * s)})}
}
// Setts: worn granite cobbles in loose courses with earth in the joints.
function setts(c, n, r) {
 c.fillStyle = '#6f6350'; c.fillRect(0, 0, n, n);
 for (let i = 0; i < 5000; i++) {c.fillStyle = r() < .6 ? '#3e3326' : '#a39276'; c.globalAlpha = r(.1, .4); c.fillRect(r(0, n), r(0, n), r(1, 3), r(1, 3))}
 c.globalAlpha = 1;
 const rows = 16, rh = n / rows;
 for (let row = 0; row < rows; row++) {
  let x = (row % 2) * rh * .6 + r(0, 6);
  while (x < n + rh) {
   const w = rh * r(.9, 1.5), h = rh * r(.78, .92), cx = x + w / 2, cy = row * rh + rh / 2, g = r(.75, 1.15), t = r();
   const b = t < .4 ? [146, 140, 128] : t < .75 ? [132, 122, 106] : [158, 148, 126];
   wrap(n, cx, cy, w, (X, Y) => {
    c.fillStyle = 'rgba(30,24,18,.5)'; c.beginPath(); c.roundRect(X - w / 2 + 1, Y - h / 2 + 2, w - 2, h - 2, 6); c.fill();
    const gr = c.createLinearGradient(X - w / 2, Y - h / 2, X + w / 3, Y + h / 2);
    gr.addColorStop(0, rgb(b[0] * g * 1.2, b[1] * g * 1.2, b[2] * g * 1.18)); gr.addColorStop(1, rgb(b[0] * g * .72, b[1] * g * .72, b[2] * g * .7));
    c.fillStyle = gr; c.beginPath(); c.roundRect(X - w / 2 + 1.5, Y - h / 2 + .5, w - 3, h - 3, 7); c.fill();
    c.fillStyle = 'rgba(255,250,235,.12)'; c.fillRect(X - w / 3, Y - h / 2 + 2, w * .5, 2);
   });
   x += w;
  }
 }
 for (let i = 0; i < 50; i++) {const x = r(0, n), y = r(0, n), s = r(20, 70); wrap(n, x, y, s, (X, Y) => {c.fillStyle = 'rgba(60,46,30,.12)'; c.beginPath(); c.ellipse(X, Y, s, s * .5, r(0, 3), 0, tau); c.fill()})}
}
// Loose straw and hay for bales, roof ridges and litter.
function straw(c, n, r) {
 c.fillStyle = '#c2a96e'; c.fillRect(0, 0, n, n);
 for (let i = 0; i < 7000; i++) {const x = r(0, n), y = r(0, n), l = r(8, 40), a = r(0, tau); wrap(n, x, y, l, (X, Y) => {c.strokeStyle = r() < .4 ? '#6a5530' : '#ecdca8'; c.globalAlpha = r(.15, .55); c.lineWidth = r(.6, 1.8); c.beginPath(); c.moveTo(X, Y); c.lineTo(X + cos(a) * l, Y + sin(a) * l); c.stroke()})}
}
// Grey rotten ice: grainy, honeycombed, dirty.
function rotIce(c, n, r) {
 c.fillStyle = '#c7cfcf'; c.fillRect(0, 0, n, n);
 for (let i = 0; i < 2200; i++) {c.strokeStyle = r() < .5 ? '#8f9a9c' : '#f4fbfb'; c.globalAlpha = r(.1, .4); c.lineWidth = r(.5, 1.5); c.beginPath(); c.arc(r(0, n), r(0, n), r(2, 9), 0, tau); c.stroke()}
 for (let i = 0; i < 90; i++) {c.fillStyle = '#5d5444'; c.globalAlpha = r(.05, .22); c.beginPath(); c.arc(r(0, n), r(0, n), r(3, 22), 0, tau); c.fill()}
}

let cache = null;
// shared({name}) returns {materials, textures}. Materials use vertex colours on a
// near-neutral map; 'glow' is lamplit glass whose emissive follows night.
export function finishes() {
 if (cache) return cache;
 const r = seeded(5501), tex = {};
 const add = (k, fn, n = 512) => tex[k] = canvasTexture(n, (c, s) => fn(c, s, r), {name: k});
 add('fieldstone', fieldstone); add('ashlar', ashlar, 256); add('lime', limewash); add('oak', oak); add('tar', tarred);
 add('slate', slate, 256); add('thatch', thatch); add('setts', setts); add('straw', straw, 256); add('ice', rotIce, 256);
 const mk = (name, map, extra = {}) => {const m = new T.MeshStandardMaterial({vertexColors: true, map, roughness: .93, metalness: 0, side: T.DoubleSide, ...extra}); m.name = 'Kit / ' + name; return m};
 const M = {
  stone: mk('fieldstone', tex.fieldstone), ashlar: mk('dressed stone', tex.ashlar), lime: mk('limewash', tex.lime), oak: mk('cleft oak', tex.oak), tar: mk('tarred boards', tex.tar),
  slate: mk('stone slate', tex.slate), thatch: mk('thatch', tex.thatch), straw: mk('straw', tex.straw), ice: mk('rotten ice', tex.ice, {roughness: .97}),
  plain: mk('plain', null), iron: mk('iron', null, {roughness: .55, metalness: .45}),
  glow: mk('lamplit glass', null, {emissive: 0xffa04a, emissiveIntensity: 0, roughness: .3}),
  fire: mk('flame', null, {emissive: 0xff7a1c, emissiveIntensity: 1.6})
 };
 cache = {M, tex, letters: null};
 cache.ready = substanceFinishes(M);   // swaps in local Substance tiles when present
 return cache;
}
// Night drives every kit lamp: call from a location's update().
export function lamps(night) {const f = finishes(); f.M.glow.emissiveIntensity = .2 + 2.4 * night; f.M.fire.emissiveIntensity = .6 + 1.1 * night}

// A lettering atlas of horizontal strips. Each entry is {draw(c, x, y, w, h)} or
// {text, bg, fg}; returns {material, strip(i) -> [v0, v1]}.
export function atlas(name, entries, {n = 1024, rows = 8, seed = 31} = {}) {
 const r = seeded(seed), h = n / rows;
 const map = canvasTexture(n, c => {
  entries.forEach((e, i) => {
   const y = i * h;
   if (e.draw) {c.save(); c.beginPath(); c.rect(0, y, n, h); c.clip(); e.draw(c, 0, y, n, h, r); c.restore(); return}
   c.fillStyle = e.bg || '#4a3a2c'; c.fillRect(0, y, n, h);
   c.strokeStyle = e.rim || '#c8a874'; c.lineWidth = 5; c.strokeRect(10, y + 9, n - 20, h - 18);
   c.fillStyle = e.fg || '#f2e2bc'; c.font = `bold ${e.size || h * .46}px Georgia`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(e.text, n / 2, y + h * .54, n - 60);
  });
  for (let i = 0; i < n * 30; i++) {c.fillStyle = i % 3 ? '#1b130d' : '#e0c99a'; c.globalAlpha = .03 + r() * .2; c.fillRect(r(0, n), r(0, n), r(.5, 3), r(.5, 4))}
 }, {repeat: false, name});
 const material = new T.MeshStandardMaterial({vertexColors: true, map, roughness: .9, side: T.DoubleSide}); material.name = 'Kit / ' + name;
 return {material, rows, strip: i => [1 - (i + 1) / rows + .002, 1 - i / rows - .002]};
}
