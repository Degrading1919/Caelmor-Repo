// Procedural interface art: item icons, tab, skill, orb and equipment-slot
// glyphs (inline SVG). Item icons come from each item's 3D model
// (iconsmith.js); the drawn canvas below is the stand-in until the sprite is
// made, and the icon for anything without a model. No third-party images.
import {sprite, want, spriteUrl, SPRITE} from './iconsmith.js';
const cache = new Map();
const S = 72;
function ctxFor() {const c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.lineJoin = g.lineCap = 'round'; return [c, g]}
function shade(g, fill, x0, y0, x1, y1, dark = .55) {
 const gr = g.createLinearGradient(x0, y0, x1, y1); gr.addColorStop(0, fill); gr.addColorStop(1, mix(fill, '#000000', dark)); return gr;
}
function mix(a, b, t) {
 const p = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)), A = p(a), B = p(b);
 return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join('');
}
function outline(g, w = 3) {g.lineWidth = w; g.strokeStyle = '#140e09'; g.stroke()}
const draw = {
 post(g, tone = '#8f8a7d') {
  g.save(); g.translate(36, 36); g.rotate(-.6);
  g.beginPath(); g.rect(-6, -27, 12, 50); g.fillStyle = shade(g, tone, -6, 0, 8, 0); g.fill(); outline(g);
  g.strokeStyle = '#3d362c'; g.lineWidth = 1.5; for (const y of [-18, -12, -6]) {g.beginPath(); g.moveTo(-6, y); g.lineTo(-1, y + 2); g.stroke()}
  g.beginPath(); g.moveTo(-6, 23); g.lineTo(-2, 19); g.lineTo(2, 24); g.lineTo(6, 20); g.strokeStyle = '#140e09'; g.lineWidth = 2; g.stroke();
  g.restore();
 },
 stem(g) {draw.post(g, '#b89566')},
 paper(g) {
  g.save(); g.translate(36, 36); g.rotate(-.12);
  g.beginPath(); g.rect(-17, -22, 34, 42); g.fillStyle = shade(g, '#eadcb6', 0, -22, 0, 20, .25); g.fill(); outline(g);
  g.strokeStyle = '#7a6a50'; g.lineWidth = 1.6; for (let y = -14; y < 10; y += 6) {g.beginPath(); g.moveTo(-11, y); g.lineTo(11 - (y % 4 ? 5 : 0), y); g.stroke()}
  g.beginPath(); g.arc(9, 13, 5, 0, 7); g.fillStyle = '#9e2c1d'; g.fill(); outline(g, 1.5);
  g.restore();
 },
 hatchet(g) {
  g.save(); g.translate(36, 38); g.rotate(-.75);
  g.beginPath(); g.rect(-3.5, -24, 7, 50); g.fillStyle = shade(g, '#9b6a3e', -4, 0, 4, 0); g.fill(); outline(g);
  g.beginPath(); g.moveTo(-3, -24); g.lineTo(-17, -29); g.quadraticCurveTo(-21, -16, -16, -6); g.lineTo(-3, -11); g.closePath();
  g.fillStyle = shade(g, '#a9adb0', -20, -28, -4, -6, .5); g.fill(); outline(g);
  g.restore();
 },
 logs(g, tone = '#8a5c34') {
  for (const [x, y] of [[24, 46], [46, 46], [35, 28]]) {
   g.beginPath(); g.ellipse(x, y, 13, 12, 0, 0, 7); g.fillStyle = shade(g, tone, x - 12, y - 12, x + 12, y + 12); g.fill(); outline(g);
   g.beginPath(); g.ellipse(x + 2, y, 7, 6.5, 0, 0, 7); g.fillStyle = '#d2ac77'; g.fill();
   g.beginPath(); g.ellipse(x + 2, y, 3, 2.8, 0, 0, 7); g.strokeStyle = '#8a6a43'; g.lineWidth = 1.2; g.stroke();
  }
 },
 bark(g) {
  g.save(); g.translate(36, 36); g.rotate(.5);
  for (const [dx, dy, w] of [[-8, -4, 12], [6, 4, 11]]) {
   g.beginPath(); g.moveTo(dx - w, dy - 18); g.quadraticCurveTo(dx, dy - 24, dx + w, dy - 18); g.lineTo(dx + w - 2, dy + 20); g.quadraticCurveTo(dx, dy + 14, dx - w + 2, dy + 20); g.closePath();
   g.fillStyle = shade(g, '#5a3a24', dx - w, 0, dx + w, 0, .5); g.fill(); outline(g);
   g.strokeStyle = '#2c1c12'; g.lineWidth = 1.4; for (let k = -2; k <= 2; k++) {g.beginPath(); g.moveTo(dx + k * 4, dy - 14); g.lineTo(dx + k * 4 + 1, dy + 14); g.stroke()}
  }
  g.restore();
 },
 meat(g, cooked) {
  g.beginPath(); g.moveTo(14, 40); g.quadraticCurveTo(16, 16, 40, 16); g.quadraticCurveTo(60, 18, 58, 38); g.quadraticCurveTo(54, 58, 32, 56); g.quadraticCurveTo(14, 54, 14, 40);
  g.fillStyle = shade(g, cooked ? '#8e4a26' : '#c2574a', 14, 16, 58, 56, .45); g.fill(); outline(g);
  g.beginPath(); g.moveTo(24, 30); g.quadraticCurveTo(36, 24, 48, 30); g.strokeStyle = cooked ? '#c98a4f' : '#f1d0c0'; g.lineWidth = 3; g.stroke();
 },
 strips(g) {
  for (let i = 0; i < 3; i++) {
   g.save(); g.translate(22 + i * 14, 36); g.rotate(-.25 + i * .18);
   g.beginPath(); g.rect(-5, -22, 10, 44); g.fillStyle = shade(g, '#8d4b28', -5, 0, 5, 0, .45); g.fill(); outline(g, 2.4);
   g.strokeStyle = '#c0864d'; g.lineWidth = 1.4; g.beginPath(); g.moveTo(-1, -16); g.lineTo(1, 14); g.stroke(); g.restore();
  }
 },
 fowl(g) {
  g.beginPath(); g.ellipse(32, 42, 18, 14, -.2, 0, 7); g.fillStyle = shade(g, '#e7b9a0', 14, 30, 50, 56, .35); g.fill(); outline(g);
  for (const k of [-1, 1]) {g.beginPath(); g.moveTo(44, 34 + k * 3); g.lineTo(58, 24 + k * 6); g.lineWidth = 6; g.strokeStyle = '#140e09'; g.stroke(); g.lineWidth = 3.5; g.strokeStyle = '#e7b9a0'; g.stroke()}
 },
 stew(g) {
  g.beginPath(); g.ellipse(36, 34, 24, 8, 0, 0, 7); g.fillStyle = '#9a5a2a'; g.fill();
  g.beginPath(); g.moveTo(12, 34); g.quadraticCurveTo(14, 60, 36, 60); g.quadraticCurveTo(58, 60, 60, 34); g.closePath(); g.fillStyle = shade(g, '#8b7a64', 12, 34, 60, 60, .5); g.fill(); outline(g);
  g.beginPath(); g.ellipse(36, 34, 24, 8, 0, 0, 7); outline(g, 2.5);
  g.strokeStyle = '#efe4d0aa'; g.lineWidth = 2; for (const x of [28, 40]) {g.beginPath(); g.moveTo(x, 24); g.quadraticCurveTo(x - 4, 18, x, 12); g.stroke()}
 },
 coins(g) {
  for (const [x, y] of [[28, 46], [44, 44], [36, 34], [30, 26]]) {
   g.beginPath(); g.ellipse(x, y, 12, 7, 0, 0, 7); g.fillStyle = shade(g, '#e3b65a', x - 12, y - 6, x + 12, y + 6, .45); g.fill(); outline(g, 2.2);
   g.beginPath(); g.ellipse(x, y - 1, 6, 3, 0, 0, 7); g.strokeStyle = '#9a7429'; g.lineWidth = 1.2; g.stroke();
  }
 },
 bowl(g) {
  g.beginPath(); g.moveTo(10, 34); g.quadraticCurveTo(12, 58, 36, 58); g.quadraticCurveTo(60, 58, 62, 34); g.closePath(); g.fillStyle = shade(g, '#9b6d42', 10, 34, 62, 58, .5); g.fill(); outline(g);
  g.beginPath(); g.ellipse(36, 34, 26, 8, 0, 0, 7); g.fillStyle = '#4e3420'; g.fill(); outline(g, 2.5);
 },
 knife(g) {
  g.save(); g.translate(36, 36); g.rotate(-.78);
  g.beginPath(); g.rect(-4, 6, 8, 22); g.fillStyle = shade(g, '#7a4f2c', -4, 0, 4, 0); g.fill(); outline(g);
  g.beginPath(); g.rect(-7, 3, 14, 4); g.fillStyle = '#6e6a64'; g.fill(); outline(g, 2);
  g.beginPath(); g.moveTo(-4, 3); g.lineTo(-4, -22); g.quadraticCurveTo(2, -30, 5, -24); g.lineTo(4, 3); g.closePath(); g.fillStyle = shade(g, '#c9cdd0', -4, -26, 5, 3, .45); g.fill(); outline(g);
  g.restore();
 },
 bow(g) {
  g.save(); g.translate(36, 36); g.rotate(-.78);
  g.beginPath(); g.moveTo(-2, -28); g.quadraticCurveTo(20, 0, -2, 28); g.lineWidth = 7; g.strokeStyle = '#140e09'; g.stroke(); g.lineWidth = 4.2; g.strokeStyle = '#a3713f'; g.stroke();
  g.beginPath(); g.moveTo(-2, -28); g.lineTo(-2, 28); g.lineWidth = 1.6; g.strokeStyle = '#efe2c4'; g.stroke();
  g.beginPath(); g.rect(5, -4, 6, 8); g.fillStyle = '#5a3a20'; g.fill(); outline(g, 1.6);
  g.restore();
 },
 arrows(g) {
  for (const k of [-1, 0, 1]) {
   g.save(); g.translate(36 + k * 7, 38); g.rotate(-.78 + k * .12);
   g.beginPath(); g.moveTo(0, -26); g.lineTo(0, 24); g.lineWidth = 4.5; g.strokeStyle = '#140e09'; g.stroke(); g.lineWidth = 2.4; g.strokeStyle = '#c8a169'; g.stroke();
   g.beginPath(); g.moveTo(0, -31); g.lineTo(4, -23); g.lineTo(-4, -23); g.closePath(); g.fillStyle = '#b9bdc0'; g.fill(); outline(g, 1.5);
   g.beginPath(); g.moveTo(0, 16); g.lineTo(5, 25); g.lineTo(0, 22); g.lineTo(-5, 25); g.closePath(); g.fillStyle = '#e9e2d2'; g.fill(); outline(g, 1.3);
   g.restore();
  }
 },
 jerkin(g) {
  g.beginPath(); g.moveTo(24, 12); g.lineTo(48, 12); g.lineTo(62, 22); g.lineTo(56, 34); g.lineTo(50, 30); g.lineTo(50, 60); g.lineTo(22, 60); g.lineTo(22, 30); g.lineTo(16, 34); g.lineTo(10, 22); g.closePath();
  g.fillStyle = shade(g, '#8c6038', 10, 12, 62, 60, .5); g.fill(); outline(g);
  g.beginPath(); g.moveTo(30, 12); g.lineTo(36, 24); g.lineTo(42, 12); g.strokeStyle = '#140e09'; g.lineWidth = 2.4; g.stroke();
  g.strokeStyle = '#d8b27a'; g.lineWidth = 2; for (const y of [34, 44]) {g.beginPath(); g.moveTo(24, y); g.lineTo(48, y); g.stroke()}
  g.beginPath(); g.moveTo(36, 24); g.lineTo(36, 58); g.strokeStyle = '#4a3018'; g.lineWidth = 1.6; g.stroke();
 },
 shard(g) {
  g.beginPath(); g.moveTo(36, 8); g.lineTo(50, 30); g.lineTo(42, 62); g.lineTo(24, 50); g.lineTo(22, 26); g.closePath();
  g.fillStyle = shade(g, '#f08a3a', 22, 8, 50, 62, .55); g.fill(); outline(g);
  g.beginPath(); g.moveTo(36, 12); g.lineTo(34, 46); g.lineTo(42, 60); g.strokeStyle = '#ffd59a'; g.lineWidth = 1.6; g.stroke();
 },
 bundle(g) {
  g.beginPath(); g.moveTo(18, 30); g.quadraticCurveTo(36, 10, 54, 30); g.quadraticCurveTo(62, 56, 36, 58); g.quadraticCurveTo(10, 56, 18, 30);
  g.fillStyle = shade(g, '#a98d62', 18, 12, 54, 58, .5); g.fill(); outline(g);
  g.beginPath(); g.moveTo(24, 28); g.quadraticCurveTo(36, 34, 48, 28); g.strokeStyle = '#5a3d22'; g.lineWidth = 3; g.stroke();
 }
};
// Item id or name keywords to a drawing.
function kind(id, name = '') {
 const s = (id + ' ' + name).toLowerCase();
 if (/stem|stake/.test(s)) return 'stem';
 if (/post|marker/.test(s)) return 'post';
 if (/order|letter|note|dispatch|cord|paper/.test(s)) return 'paper';
 if (/knife/.test(s)) return 'knife';
 if (/hatchet|axe/.test(s)) return 'hatchet';
 if (/arrow|bolt/.test(s)) return 'arrows';
 if (/bow/.test(s)) return 'bow';
 if (/jerkin|leathers|hide/.test(s)) return 'jerkin';
 if (/shard|ember/.test(s)) return 'shard';
 if (/bark/.test(s)) return 'bark';
 if (/timber|log|wood/.test(s)) return 'logs';
 if (/strip/.test(s)) return 'strips';
 if (/stew|soup/.test(s)) return 'stew';
 if (/fowl|bird|goose/.test(s)) return 'fowl';
 if (/meat|game/.test(s)) return 'meat';
 if (/pay|coin|silver/.test(s)) return 'coins';
 if (/bowl/.test(s)) return 'bowl';
 return 'bundle';
}
function drawn(id, name) {
 let src = cache.get(id);
 if (!src) {
  const [c, g] = ctxFor();
  g.shadowColor = '#0008'; g.shadowOffsetY = 2; g.shadowBlur = 2;
  draw[kind(id, name)](g);
  src = c; cache.set(id, src);
 }
 return src;
}
// One canvas per use. A modelled item shows its rendered sprite (at once when
// cached, else the drawn stand-in, replaced in place when the sprite is ready).
export function itemIcon(id, name) {
 const out = document.createElement('canvas'); out.width = out.height = SPRITE; out.className = 'ico';
 const g = out.getContext('2d'), ready = sprite(id);
 if (ready) {g.drawImage(ready, 0, 0); return out}
 g.drawImage(drawn(id, name), 0, 0, SPRITE, SPRITE);
 want(id, name, s => {g.clearRect(0, 0, SPRITE, SPRITE); g.drawImage(s, 0, 0)});
 return out;
}
// The stack number, top left, in the pre-EoC colours (oldschool.runescape.wiki/w/Stackable_items):
// yellow to 99,999, white in thousands (K) to 9,999,999, green in millions (M). always: show a 1 too (the bank).
export function stackCount(n, always) {
 const e = document.createElement('span'); e.className = 'n';
 if (n > 9999999) {e.textContent = Math.floor(n / 1e6) + 'M'; e.classList.add('m')}
 else if (n > 99999) {e.textContent = Math.floor(n / 1000) + 'K'; e.classList.add('k')}
 else e.textContent = n;
 if (n <= 1 && !always) e.hidden = true;
 return e;
}
// A skill's glyph as HTML: its rendered sprite once made, the drawn SVG before.
export function skillIcon(id) {const u = spriteUrl('skill:' + id); return u ? '<img src="' + u + '" alt="" draggable="false">' : SKILL[id] || SKILL._}
// Interface glyphs (tab stones and skills) from 3D: done() once all are made, to redraw.
export function forgeGlyphs(tabs, skills, onTab, done) {
 let left = tabs.length + skills.length; const one = () => {if (--left === 0) done?.()};
 for (const t of tabs) want('tab:' + t, '', s => {onTab(t, s); one()});
 for (const k of skills) {if (!/^(woodcutting|hunting|cooking|melee|ranged|magic|defence|vitality)$/.test(k)) {one(); continue} want('skill:' + k, '', one)}
}
// Ask for every catalogue item's sprite ahead of need (behind the loading screen).
export function forgeIcons(items) {for (const [id, it] of Object.entries(items || {})) want(id, it?.name || '', () => {})}

const svg = (body, vb = '0 0 32 32') => `<svg viewBox="${vb}" aria-hidden="true">${body}</svg>`;
const st = 'fill="none" stroke="#f0d9a6" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"';
export const TAB = {
 combat: svg(`<path ${st} d="M7 25L22 10l2-4-4 2L5 23"/><path ${st} d="M9 19l4 4M5 27l3-3"/><path ${st} d="M25 25L15 15M27 27l-3-3M23 19l-4 4"/>`),
 skills: svg(`<path ${st} d="M6 26V17M12 26V11M18 26V14M24 26V6"/><path ${st} d="M4 27h24"/>`),
 quests: svg(`<path ${st} d="M9 6h13a3 3 0 0 1 3 3v15a3 3 0 0 1-3 3H10a3 3 0 0 1-3-3V9"/><path ${st} d="M9 6a2 2 0 0 0-2 2v2h5V8a2 2 0 0 0-2-2"/><path ${st} d="M12 14h9M12 18h9M12 22h6"/>`),
 inventory: svg(`<path ${st} d="M9 12c0-4 3-6 7-6s7 2 7 6"/><path ${st} d="M7 12h18l-1.5 13a2 2 0 0 1-2 2h-11a2 2 0 0 1-2-2z"/><path ${st} d="M12 18h8"/>`),
 equipment: svg(`<path ${st} d="M16 4c-6 0-9 4-9 10v4l3 2v4h12v-4l3-2v-4c0-6-3-10-9-10z"/><path ${st} d="M11 14h10M16 14v10"/>`),
 settings: svg(`<circle ${st} cx="16" cy="16" r="4"/><path ${st} d="M16 4v4M16 24v4M4 16h4M24 16h4M7.5 7.5l2.8 2.8M21.7 21.7l2.8 2.8M7.5 24.5l2.8-2.8M21.7 10.3l2.8-2.8"/>`)
};
export const SKILL = {
 woodcutting: svg(`<path fill="#9b6a3e" stroke="#140e09" stroke-width="1.5" d="M19 5l3 3-12 18-3-3z"/><path fill="#b8bcbf" stroke="#140e09" stroke-width="1.5" d="M19 5c-4-2-9 0-10 4l5 3z"/>`),
 hunting: svg(`<path fill="none" stroke="#c9a36a" stroke-width="2.4" d="M8 4c10 4 10 20 0 24"/><path stroke="#efe2c4" stroke-width="1.2" d="M8 4v24"/><path fill="#b8bcbf" stroke="#140e09" d="M6 16h18l-3-3m3 3-3 3"/>`),
 cooking: svg(`<path fill="#7d6a52" stroke="#140e09" stroke-width="1.5" d="M5 14h22c0 8-5 12-11 12S5 22 5 14z"/><path fill="none" stroke="#efe4d0" stroke-width="1.6" d="M12 10c-2-2 2-4 0-6M19 10c-2-2 2-4 0-6"/>`),
 melee: svg(`<path fill="#c7cbcf" stroke="#140e09" stroke-width="1.5" d="M22 4h6v6L14 22l-4-4z"/><path fill="#8a5c34" stroke="#140e09" stroke-width="1.5" d="M8 16l8 8-2 2-3-3-4 4-2-2 4-4-3-3z"/>`),
 ranged: svg(`<path fill="none" stroke="#140e09" stroke-width="4" d="M10 4c12 4 12 20 0 24"/><path fill="none" stroke="#b27c44" stroke-width="2.4" d="M10 4c12 4 12 20 0 24"/><path stroke="#efe2c4" stroke-width="1.1" d="M10 4l8 12-8 12"/><path stroke="#140e09" stroke-width="3" d="M4 24L26 7"/><path stroke="#d9c39a" stroke-width="1.5" d="M4 24L26 7"/><path fill="#c9cdd0" stroke="#140e09" d="M29 4l-6 1 2 4z"/>`),
 magic: svg(`<path fill="#f3a54a" stroke="#140e09" stroke-width="1.5" d="M16 3c2 6 9 8 9 15a9 9 0 0 1-18 0c0-4 2-6 4-8 0 3 1 5 3 5-1-4 0-8 2-12z"/><path fill="#ffe2a0" d="M16 15c2 3 4 4 4 7a4 4 0 0 1-8 0c0-2 2-4 4-7z"/>`),
 defence: svg(`<path fill="#7d8a93" stroke="#140e09" stroke-width="1.6" d="M16 3l11 4c0 11-4 17-11 22C9 24 5 18 5 7z"/><path fill="none" stroke="#d9dde0" stroke-width="1.6" d="M16 7v18M9 10l7 3 7-3"/>`),
 vitality: svg(`<path fill="#c2392b" stroke="#140e09" stroke-width="1.5" d="M16 28S4 20 4 12a6 6 0 0 1 12-2 6 6 0 0 1 12 2c0 8-12 16-12 16z"/><path fill="none" stroke="#ffd8cf" stroke-width="2.2" stroke-linecap="round" d="M16 12v9M11.5 16.5h9"/>`),
 _: svg(`<circle cx="16" cy="16" r="9" fill="#a7894e" stroke="#140e09" stroke-width="1.5"/>`)
};
export const ORB = {
 hp: svg(`<path fill="#f7d6cf" stroke="#3a0f0a" stroke-width="1.5" d="M16 27S5 20 5 12a5.5 5.5 0 0 1 11-1 5.5 5.5 0 0 1 11 1c0 8-11 15-11 15z"/>`),
 run: svg(`<path fill="#fff3d2" stroke="#3a2a10" stroke-width="1.2" d="M17 5a2.6 2.6 0 1 1 0 5.2A2.6 2.6 0 0 1 17 5zM10 15l4-4 5 1 3 4h4v2.4h-5.4l-2-2.4-1.6 4 3.5 3.2V29h-2.6v-4.6l-4-3-2 3.6H7v-2.3h3.8l3.3-6.7-2 1.8V18H10z"/>`)
};
export const SLOT = {
 head: svg(`<path fill="#fff" d="M16 5c-6 0-9 4-9 10v4h18v-4c0-6-3-10-9-10z"/>`),
 neck: svg(`<path fill="none" stroke="#fff" stroke-width="3" d="M8 8c0 10 16 10 16 0"/><circle cx="16" cy="20" r="3.5" fill="#fff"/>`),
 back: svg(`<path fill="#fff" d="M9 5h14l3 22H6z"/>`),
 body: svg(`<path fill="#fff" d="M10 5h12l5 5-3 4-2-2v15H10V12l-2 2-3-4z"/>`),
 'main hand': svg(`<path fill="#fff" d="M22 3h6v6L14 23l-5-5zM8 18l6 6-2 2-6-6z"/>`),
 'off hand': svg(`<path fill="#fff" d="M16 4l11 4c0 10-4 16-11 20C9 24 5 18 5 8z"/>`),
 hands: svg(`<path fill="#fff" d="M9 27V12a2 2 0 0 1 4 0V8a2 2 0 0 1 4 0v1a2 2 0 0 1 4 0v3a2 2 0 0 1 4 0v8c0 4-3 7-7 7z"/>`),
 legs: svg(`<path fill="#fff" d="M9 4h14l1 23h-5l-3-15-3 15H8z"/>`),
 feet: svg(`<path fill="#fff" d="M9 6h6v12l11 4v5H7z"/>`),
 ammunition: svg(`<path fill="none" stroke="#fff" stroke-width="2.4" d="M8 26L24 8M12 28L27 12M5 22L20 5"/><path fill="#fff" d="M24 4l5 0 0 5zM27 9l3 0 0 4zM20 2l4 0-1 4z"/>`)
};
// Schema slot ids (items[].equipment.slot) to glyph keys.
SLOT.main_hand = SLOT['main hand']; SLOT.off_hand = SLOT['off hand'];
// A recovery pack: a tied bundle, for the minimap and the death window.
export const PACK = svg(`<path fill="#b98e55" stroke="#140e09" stroke-width="1.6" d="M9 12c2-5 12-5 14 0 4 3 5 12 1 15H8c-4-3-3-12 1-15z"/><path fill="none" stroke="#5a3a1c" stroke-width="2" d="M9 12c4 3 10 3 14 0M16 6v8"/><circle cx="16" cy="6" r="2.2" fill="#e9cf8e" stroke="#140e09"/>`);
// The Caelmor emblem: a river crossed by a single true post, in a ring.
export const EMBLEM = `<svg viewBox="0 0 100 100" aria-hidden="true"><defs><linearGradient id="emb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f6dfa6"/><stop offset="1" stop-color="#a87b3e"/></linearGradient></defs>
<circle cx="50" cy="50" r="44" fill="#1b1914" stroke="url(#emb)" stroke-width="5"/><circle cx="50" cy="50" r="36" fill="none" stroke="#a87b3e" stroke-width="1.2"/>
<path d="M14 58c10-6 18 6 28 0s18-6 28 0 12 4 16 2" fill="none" stroke="#5f8d8a" stroke-width="4" stroke-linecap="round"/>
<path d="M14 68c10-6 18 6 28 0s18-6 28 0 12 4 16 2" fill="none" stroke="#3f6a68" stroke-width="3" stroke-linecap="round"/>
<path d="M47 18h6v54h-6z" fill="url(#emb)" stroke="#140e09" stroke-width="1.2"/><path d="M47 28l6 2M47 36l6 2M47 44l6 2" stroke="#140e09" stroke-width="1.4"/></svg>`;
