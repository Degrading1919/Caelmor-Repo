// Front screens: the title with a display-name login (no password, no
// account: the name and the character stay with this browser's host
// identity), the loading screen with progress and tips while the world
// streams, and character creation (shown once, for a new character) on a lit
// stage with the player's own figure.
//
// RuneScape reference (research/front_end_art.md): the login over a living
// scene with the game's name as the hero, a framed box with one clear action,
// a loading bar with tips, and creation with gender first, then arrows for
// styles and swatches for colours beside a figure you can turn. Every word,
// shape and image here is Caelmor's own.
//
// Art drop-ins: kit/front/wordmark.png (the wordmark, transparent PNG) and
// kit/front/login_bg.jpg (a painted backdrop). Add the file, then set its path
// in ART below (null until then, so the title never asks the host for a file
// that is not there: no 404 in the console). Either one replaces its fallback: the carved-gold SVG wordmark and the live
// vista (core/ui/front_scene.js). ?vista keeps the live vista even when the
// painting exists.
import {frontStyle} from './front_style.js';
import {vista as liveVista, studio as makeStudio} from './front_scene.js';
import {SLOTS, BODY, sexOf, suits, normal} from './look.js';

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
const ART = {wordmark: null, backdrop: null};   // e.g. './kit/front/wordmark.png', './kit/front/login_bg.jpg'
const TIPS = [
 'Right-click anyone or anything to see every option. Examine tells you what you are looking at.',
 'The run orb beside the map turns running on and off. Holding Shift runs while you hold it.',
 'Click the compass to face north again.',
 'Open the quest list to see what a quest asks of you before you begin it.',
 'People along the Whisperflow notice what you have done. Talk to them again after things change.',
 'Food heals. Click it in your pack to eat.',
 'Drag with the right mouse button to turn the view, and use the wheel to bring it closer.',
 'The crossing keeps to the true post. While the post reads wrong, nobody crosses.',
 'Click the map to walk to the place you pick.',
 'Work teaches. Felling, hunting, cooking and fighting each grow with use.'
];

// The fallback wordmark: CAELMOR cast in gold on a shallow arch, with a dark
// bronze body beneath the face, a bevelled and grained face, and a soft shadow.
function wordmark() {
 const F = `font-family="'Palatino Linotype','Book Antiqua',Palatino,'URW Palladio L',Georgia,serif" font-weight="700" font-size="214" letter-spacing="20" text-anchor="middle"`;
 const depth = Array.from({length: 10}, (_, i) => `<use href="#cm-w" transform="translate(0 ${(i + 1) * 1.5})" fill="url(#cm-body)"/>`).join('');
 return `<svg class="wm" viewBox="0 0 1400 330" role="img" aria-label="Caelmor"><defs>
<path id="cm-arc" d="M60 268 Q700 196 1340 268"/>
<text id="cm-w" ${F}><textPath href="#cm-arc" startOffset="50%">CAELMOR</textPath></text>
<linearGradient id="cm-face" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff7d6"/><stop offset=".16" stop-color="#f8dc8c"/><stop offset=".4" stop-color="#d9a446"/><stop offset=".5" stop-color="#a86d26"/><stop offset=".58" stop-color="#cf9640"/><stop offset=".82" stop-color="#f4d283"/><stop offset="1" stop-color="#9a6424"/></linearGradient>
<linearGradient id="cm-body" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6a4116"/><stop offset="1" stop-color="#2a1606"/></linearGradient>
<linearGradient id="cm-rim" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f7d690"/><stop offset=".5" stop-color="#8a5a22"/><stop offset="1" stop-color="#d8a858"/></linearGradient>
<linearGradient id="cm-glint" gradientUnits="userSpaceOnUse" x1="-260" y1="0" x2="0" y2="120"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fffbe8" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-200 0;1700 0;1700 0" keyTimes="0;.35;1" dur="9s" repeatCount="indefinite"/></linearGradient>
<filter id="cm-shadow" x="-10%" y="-30%" width="120%" height="170%"><feGaussianBlur stdDeviation="9"/></filter>
<filter id="cm-bevel" x="-4%" y="-20%" width="108%" height="150%" color-interpolation-filters="sRGB">
 <feGaussianBlur in="SourceAlpha" stdDeviation="2.6" result="b"/>
 <feDiffuseLighting in="b" surfaceScale="5" diffuseConstant="1.15" lighting-color="#ffffff" result="d"><feDistantLight azimuth="255" elevation="38"/></feDiffuseLighting>
 <feComposite in="SourceGraphic" in2="d" operator="arithmetic" k1="1.3" k2=".12" k3="0" k4="0" result="lit"/>
 <feSpecularLighting in="b" surfaceScale="5" specularConstant="1.1" specularExponent="26" lighting-color="#fff3d2" result="s"><feDistantLight azimuth="255" elevation="44"/></feSpecularLighting>
 <feComposite in="s" in2="SourceAlpha" operator="in" result="s2"/>
 <feTurbulence type="fractalNoise" baseFrequency="1.1 .45" numOctaves="3" seed="11" result="n"/>
 <feColorMatrix in="n" type="matrix" values="0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 .5  0 0 0 0 1" result="flat"/>
 <feColorMatrix in="n" type="luminanceToAlpha" result="na"/>
 <feComposite in="lit" in2="na" operator="arithmetic" k1="-.55" k2="1.12" k3="0" k4="0" result="grain"/>
 <feComposite in="grain" in2="SourceAlpha" operator="in" result="g2"/>
 <feComposite in="g2" in2="s2" operator="arithmetic" k1="0" k2="1" k3=".9" k4="0"/>
</filter></defs>
<use href="#cm-w" transform="translate(0 22)" fill="#000" opacity=".75" filter="url(#cm-shadow)"/>
<use href="#cm-w" fill="none" stroke="#120a03" stroke-width="15" stroke-linejoin="round" transform="translate(0 8)"/>
${depth}
<use href="#cm-w" fill="none" stroke="#1a0e04" stroke-width="9" stroke-linejoin="round"/>
<use href="#cm-w" fill="none" stroke="url(#cm-rim)" stroke-width="4.5" stroke-linejoin="round"/>
<use href="#cm-w" fill="url(#cm-face)" filter="url(#cm-bevel)"/>
<use href="#cm-w" fill="url(#cm-glint)" opacity=".42" style="mix-blend-mode:screen"/>
</svg>`;
}
const FLOURISH = `<svg viewBox="0 0 160 16" aria-hidden="true"><defs><linearGradient id="cm-fl" x1="0" x2="1"><stop offset="0" stop-color="#f1cf82" stop-opacity="0"/><stop offset="1" stop-color="#f1cf82"/></linearGradient></defs>
<path d="M2 8 H118 M118 8 C126 2 134 2 140 8 C134 14 126 14 118 8" stroke="url(#cm-fl)" stroke-width="1.6" fill="none"/><path d="M146 8 l6 -5 l6 5 l-6 5z" fill="#f1cf82" stroke="#5a3410" stroke-width=".8"/></svg>`;
const RULE = `<svg class="cm-rule" viewBox="0 0 300 14" aria-hidden="true"><path d="M4 7 H128 M172 7 H296" stroke="#8a5a28" stroke-width="1.2"/><path d="M150 1 l8 6 l-8 6 l-8 -6z" fill="#a8742e" stroke="#4a2810" stroke-width=".8"/><circle cx="133" cy="7" r="2" fill="#8a5a28"/><circle cx="167" cy="7" r="2" fill="#8a5a28"/></svg>`;
const CORNERS = '<i class="cn tl"></i><i class="cn tr"></i><i class="cn bl"></i><i class="cn br"></i>';
const ARROW = d => `<svg viewBox="0 0 20 20" aria-hidden="true"><path d="${d ? 'M7 3 L15 10 L7 17 Z' : 'M13 3 L5 10 L13 17 Z'}" fill="#6a2e14" stroke="#2a1206" stroke-width=".8" stroke-linejoin="round"/></svg>`;
const SEX_ICON = {
 m: '<svg viewBox="0 0 24 32" aria-hidden="true"><circle cx="12" cy="6" r="4.6"/><path d="M3 30 L4.5 15 Q5 11.5 9 11.5 H15 Q19 11.5 19.5 15 L21 30 Z"/></svg>',
 f: '<svg viewBox="0 0 24 32" aria-hidden="true"><circle cx="12" cy="6.4" r="4.3"/><path d="M8 3.5 Q12 -1 16 3.5 Q18 7 16.5 11 L15 9 Q12 5 9 9 L7.5 11 Q6 7 8 3.5Z"/><path d="M2.5 30 L7 16 Q8 12 10.5 12 H13.5 Q16 12 17 16 L21.5 30 Z"/></svg>'
};
const DIE = '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="3.5" fill="#f8eed4" stroke="#5a3410" stroke-width="1.4"/><g fill="#6a2e14"><circle cx="8" cy="8" r="1.7"/><circle cx="16" cy="16" r="1.7"/><circle cx="12" cy="12" r="1.7"/><circle cx="16" cy="8" r="1.7"/><circle cx="8" cy="16" r="1.7"/></g></svg>';
const TURN = d => `<svg viewBox="0 0 20 20" aria-hidden="true"><path d="${d > 0 ? 'M4 10a6 6 0 1 0 2-4.5L4 3.5V9h5.5L7.6 7.1A4 4 0 1 1 6 10z' : 'M16 10a6 6 0 1 1-2-4.5L16 3.5V9h-5.5l1.9-1.9A4 4 0 1 0 14 10z'}"/></svg>`;
// Name suggestions: Caelmor-sounding syllables, within the name rule.
const NAME_A = ['Ash', 'Bran', 'Cal', 'Dun', 'Edd', 'Fen', 'Gar', 'Hal', 'Ira', 'Jor', 'Kes', 'Lin', 'Mar', 'Nel', 'Orr', 'Per', 'Ros', 'Sel', 'Tam', 'Wil', 'Yen', 'Ald', 'Bry', 'Cor', 'Del', 'Elo', 'Hew', 'Mae', 'Rho', 'Tov'];
const NAME_B = ['win', 'ric', 'a', 'en', 'eth', 'is', 'or', 'wyn', 'el', 'ard', 'ia', 'ett', 'orn', 'ley', 'mere', 'ath', 'ine', 'ock', 'ry', 'an'];
const suggest = () => {const a = NAME_A[Math.floor(Math.random() * NAME_A.length)], b = NAME_B[Math.floor(Math.random() * NAME_B.length)]; return (a + b).slice(0, 12)};

// Whether an art file exists (the host answers 404 until it is added).
const probe = src => !src ? Promise.resolve(false) : new Promise(done => {const i = new Image(); i.onload = () => done(i.naturalWidth > 0); i.onerror = () => done(false); i.src = src});

export function front({auto = false} = {}) {
 frontStyle();
 const q = new URLSearchParams(location.search);
 const el = document.createElement('div'); el.id = 'front';
 el.innerHTML = `<div class="cm-sky"></div><div class="cm-bg"></div><div class="cm-shade"></div><div class="cm-veil"></div>
<div class="cm-mark">${wordmark()}<img alt="Caelmor"><div class="cm-sub">${FLOURISH}<span>Lowmark Vale</span><span style="transform:scaleX(-1);display:flex">${FLOURISH}</span></div></div>
<form class="cm-login" autocomplete="off"><div class="cm-board">${CORNERS}<div class="cm-parch"><h2>Welcome to Caelmor</h2>${RULE}
<p class="lede">Tell the vale your name, traveller.</p>
<label class="cap" for="who" style="text-align:center">Your name</label><input id="who" class="cm-field" maxlength="12" spellcheck="false" placeholder="Name your traveller"><div class="cm-err err" aria-live="polite"></div>
<button class="cm-btn go" type="submit">Enter the vale</button><small class="cm-small">No account and no password. Your name and your progress stay with this browser.</small></div></div></form>
<div class="cm-load" aria-live="polite"><div class="cm-track"><div class="cm-bed"><div class="cm-fill"></div><div class="cm-pct">0%</div></div></div><div class="cm-what">Reading the vale…</div>
<div class="cm-tip"><div class="cm-board">${CORNERS}<div class="cm-parch"><span class="cap">Did you know</span><span class="tip-text"></span></div></div></div></div>
<div class="cm-foot"><span>Caelmor · Lowmark prototype</span><span>A riverland in the old vale</span></div>`;
 document.body.append(el);
 if (q.has('bare')) for (const s of ['.cm-login', '.cm-mark', '.cm-foot', '.cm-shade', '.cm-veil']) el.querySelector(s).style.display = 'none';   // review stills of the backdrop only
 const fade = document.createElement('div'); fade.id = 'fade'; document.body.append(fade);
 const form = el.querySelector('.cm-login'), input = form.querySelector('input'), err = form.querySelector('.cm-err'), load = el.querySelector('.cm-load');
 const fill = load.querySelector('.cm-fill'), pct = load.querySelector('.cm-pct'), what = load.querySelector('.cm-what'), tipText = load.querySelector('.tip-text');
 const saved = localStorage.getItem('lowmark.name') || '';
 input.value = saved;
 let tipTimer = 0, tipAt = Math.floor(Math.random() * TIPS.length), shown = 0, scene = null;
 const clean = s => s.trim().replace(/\s+/g, ' ');
 const ok = s => /^[A-Za-z][A-Za-z0-9 '\-]{0,11}$/.test(s);
 // Art: the wordmark PNG replaces the SVG; the painting replaces the live vista.
 if (!auto) {
  const mark = el.querySelector('.cm-mark');
  probe(ART.wordmark).then(has => {if (has) {mark.querySelector('img').src = ART.wordmark; mark.classList.add('png')}});
  probe(ART.backdrop).then(has => {
   if (has && !q.has('vista')) {const bg = el.querySelector('.cm-bg'); bg.style.backgroundImage = `url(${ART.backdrop})`; bg.classList.add('on'); return}
   if (q.has('novista')) return;
   scene = liveVista(el);
   if (!scene) return;
   scene.canvas.style.opacity = 0; scene.canvas.style.transition = 'opacity 2.4s';
   scene.start();
   scene.ready.then(() => {if (!scene) return; scene.canvas.style.opacity = 1; el.querySelector('.cm-sky').classList.add('gone'); window.frontVista = 'ready'});
  });
 }
 const api = {
  el,
  login() {
   if (auto) return Promise.resolve({name: saved || 'Traveller'});
   setTimeout(() => input.focus(), 60);
   return new Promise(done => {
    form.onsubmit = e => {
     e.preventDefault();
     const name = clean(input.value);
     if (!ok(name)) {err.textContent = 'Use 1 to 12 letters, numbers, spaces, \' or -, starting with a letter.'; input.focus(); return}
     localStorage.setItem('lowmark.name', name); done({name});
    };
   });
  },
  loading() {
   el.classList.add('loading'); scene?.hold();
   const tip = () => {tipText.textContent = TIPS[tipAt++ % TIPS.length]};
   tip(); clearInterval(tipTimer); tipTimer = setInterval(tip, 5200);
  },
  // The bar only moves forward.
  progress(f, text) {
   shown = Math.max(shown, Math.max(0, Math.min(1, f)));
   fill.style.width = (100 * shown).toFixed(1) + '%'; pct.textContent = Math.floor(100 * shown) + '%';
   if (text) what.textContent = text;
  },
  async done() {
   clearInterval(tipTimer);
   if (auto) {el.hidden = true; return}
   fade.style.opacity = 1; await new Promise(r => setTimeout(r, 450));
   el.hidden = true; fade.style.opacity = 0;
   scene?.dispose(); scene = null;
  },
  // Character creation. c: {L, look, name, apply(look), spin(dx), finish(look, name)}
  create(c) {
   const L = c.L;
   let look = normal([...c.look], L);
   // A new traveller starts as the default look; the default body is the male figure, as in RuneScape.
   if (JSON.stringify(c.look) === JSON.stringify(L.default)) {const m = L.body.findIndex(id => BODY[id]?.sex === 'm'); if (m >= 0) look[0] = m}
   const m = document.createElement('div'); m.id = 'shape';
   m.innerHTML = `<div class="hint">Drag to turn · Wheel to look closer</div>
<section class="cm-panel" aria-label="Character creation"><div class="cm-board">${CORNERS}<div class="cm-parch"><h2>Shape your traveller</h2>${RULE}<div class="sub">Choose with care: this is how the vale will know you.</div>
<div class="sex" role="group" aria-label="Body"></div><div class="cm-slots"></div>
<div class="sec"><h3>Name</h3><div class="namer"><input class="cm-field" maxlength="12" spellcheck="false" aria-label="Name"><button type="button" data-n title="Suggest a name" aria-label="Suggest a name">${DIE}</button></div><div class="cm-err"></div></div>
<div class="act"><button class="cm-btn" type="button" data-r>Randomise</button><button class="cm-btn go" type="button" data-go>Begin</button></div></div></div></section>
<div class="stage"><button class="cm-btn" type="button" data-t="-1" aria-label="Turn left">${TURN(-1)}</button><button class="cm-btn" type="button" data-v="head">Face</button><button class="cm-btn" type="button" data-v="body">Full figure</button><button class="cm-btn" type="button" data-t="1" aria-label="Turn right">${TURN(1)}</button></div>`;
   document.body.append(m);
   fade.style.opacity = 0;
   const st = makeStudio(m, {look, L});
   const slotsEl = m.querySelector('.cm-slots'), name = m.querySelector('.namer input'), sexEl = m.querySelector('.sex');
   name.value = c.name || '';
   const refreshers = [];
   const offered = s => s.i < L.sizes.length && Array.isArray(L[s.list]) && L[s.list].length;
   // Body: one button for each body the catalogue lists (Male first).
   const bodies = L.body.map((id, i) => ({id, i, b: BODY[id] || {label: 'Body ' + (i + 1), sex: 'm'}})).sort((a, b) => (a.b.sex === 'm' ? 0 : 1) - (b.b.sex === 'm' ? 0 : 1));
   for (const {i, b} of bodies) {
    const btn = document.createElement('button'); btn.type = 'button'; btn.innerHTML = (SEX_ICON[b.sex] || '') + '<span>' + esc(b.label) + '</span>';
    btn.onclick = () => set(SLOTS[0], i); sexEl.append(btn);
    refreshers.push(() => btn.setAttribute('aria-pressed', look[0] === i));
   }
   // The other slots, grouped (Head, Body, Clothing).
   let sec = null, group = '';
   for (const s of SLOTS.slice(1)) {
    if (!offered(s)) continue;
    if (s.group !== group) {group = s.group; sec = document.createElement('div'); sec.className = 'sec'; sec.innerHTML = '<h3>' + esc(group) + '</h3>'; slotsEl.append(sec)}
    const row = document.createElement('div'); row.className = 'row';
    row.innerHTML = '<label>' + esc(s.label) + '</label>';
    const list = L[s.list];
    if (s.kind === 'style') {
     const p = document.createElement('div'); p.className = 'pick';
     p.innerHTML = `<button type="button" aria-label="Previous ${esc(s.label)}">${ARROW(0)}</button><span></span><button type="button" aria-label="Next ${esc(s.label)}">${ARROW(1)}</button>`;
     const [prev, span, next] = p.children;
     const ids = () => list.map((id, j) => j).filter(j => suits(s, list[j], look, L));
     const step = d => {const a = ids(); if (!a.length) return; const k = a.indexOf(look[s.i]); set(s, a[(k < 0 ? 0 : k + d + a.length) % a.length])};
     prev.onclick = () => step(-1); next.onclick = () => step(1);
     row.append(p);
     refreshers.push(() => {
      const a = ids(), id = list[look[s.i]];
      // Polish 5 (blind playtest 4): hiding a row (the beard for one body) reflowed the whole
      // creator on a body switch. The row keeps its place and only its contents go.
      const off = !suits(s, id, look, L) && !a.length || (s.suits && s.suits !== sexOf(look, L));
      // Polish 7 (blind playtest 6: "a blank gap where facial hair is hidden for women"): the row
      // keeps its place, as polish 5 wanted, but reads as a settled choice ("None", no arrows)
      // instead of an empty band. RuneScape's designer keeps its rows on screen for both bodies.
      row.classList.toggle('off', !!off); row.inert = !!off;
      span.innerHTML = off ? 'None<small>not for this body</small>' : esc(s.names?.[id]?.label || id) + `<small>${a.indexOf(look[s.i]) + 1} of ${a.length}</small>`;
     });
    } else {
     const sw = document.createElement('div'); sw.className = 'sws';
     list.forEach((hex, j) => {
      const b = document.createElement('button'); b.type = 'button'; b.className = 'sw'; b.style.backgroundColor = hex;
      b.title = s.label + ' ' + (j + 1); b.setAttribute('aria-label', s.label + ' ' + (j + 1)); b.onclick = () => set(s, j); sw.append(b);
     });
     row.append(sw);
     refreshers.push(() => [...sw.children].forEach((b, j) => b.setAttribute('aria-pressed', look[s.i] === j)));
    }
    row.addEventListener('pointerenter', () => s.view && st?.view(s.view));
    sec.append(row);
   }
   // Keep every style slot on an entry that suits the body.
   function fit() {
    for (const s of SLOTS) {
     if (s.kind !== 'style' || !offered(s)) continue;
     const list = L[s.list];
     if (!suits(s, list[look[s.i]], look, L)) {const j = list.findIndex(id => suits(s, id, look, L) || (s.suits && id === 'none')); if (j >= 0) look[s.i] = j}
    }
   }
   function set(s, v) {
    look[s.i] = v; fit(); refresh();
    if (s.view) st?.view(s.view);
    st?.dress([...look]); c.apply([...look]);
   }
   function refresh() {for (const f of refreshers) f()}
   fit(); refresh();
   if (JSON.stringify(look) !== JSON.stringify(c.look)) {st?.dress([...look]); c.apply([...look])}
   m.querySelector('[data-r]').onclick = () => {
    for (const s of SLOTS) if (offered(s)) look[s.i] = Math.floor(Math.random() * L.sizes[s.i]);
    fit(); refresh(); st?.dress([...look]); c.apply([...look]);
   };
   m.querySelector('[data-n]').onclick = () => {name.value = suggest(); m.querySelector('.cm-err').textContent = ''};
   for (const b of m.querySelectorAll('[data-v]')) b.onclick = () => st?.view(b.dataset.v);
   for (const b of m.querySelectorAll('[data-t]')) b.onclick = () => st?.turn(+b.dataset.t * .7);
   if (!st) c.spin?.(0);
   return new Promise(done => {
    const go = () => {
     const n = clean(name.value);
     if (!ok(n)) {m.querySelector('.cm-err').textContent = 'Use 1 to 12 letters, numbers, spaces, \' or -, starting with a letter.'; name.focus(); return}
     localStorage.setItem('lowmark.name', n);
     st?.dispose(); m.remove(); done({look: normal([...look], L), name: n});
    };
    m.querySelector('[data-go]').onclick = go;
    name.onkeydown = e => {if (e.key === 'Enter') go()};
   });
  }
 };
 return api;
}
