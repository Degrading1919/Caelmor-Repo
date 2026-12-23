// Front screens: the title with a display-name login (no password, no
// account: the name and the character stay with this browser's host
// identity), the loading screen with progress and tips while the world
// streams, and character creation (shown once, for a new character) over a
// live close view of the player's own figure.
import {EMBLEM} from './icons.js';
import {HAIR_NAMES} from './look.js';

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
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
// The vale at evening: ridges, fields, the river and the crossing post.
const VALE = `<svg class="vale" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><defs>
<radialGradient id="sun" cx="58%" cy="60%" r="32%"><stop offset="0" stop-color="#ffe6a6" stop-opacity=".95"/><stop offset=".35" stop-color="#f3c47a" stop-opacity=".45"/><stop offset="1" stop-color="#f3c47a" stop-opacity="0"/></radialGradient>
<linearGradient id="riv" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f2dca4"/><stop offset=".5" stop-color="#9cb3a2"/><stop offset="1" stop-color="#4f7472"/></linearGradient>
<linearGradient id="near" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#34452c"/><stop offset="1" stop-color="#141b12"/></linearGradient></defs>
<rect width="1600" height="900" fill="url(#sun)"/>
<path d="M0 520 C150 470 260 495 380 470 S620 430 760 468 1000 440 1130 462 1380 430 1600 470 V900 H0z" fill="#5f7470" opacity=".85"/>
<path d="M0 560 C120 530 240 548 360 528 S560 500 700 530 930 505 1060 528 1320 498 1600 532 V900 H0z" fill="#4b5f4c"/>
<path d="M0 610 C200 585 330 600 470 590 S760 565 900 588 1180 570 1330 590 1520 578 1600 584 V900 H0z" fill="#3d4f37"/>
<path d="M905 572 C890 610 840 640 800 680 S700 770 620 820 520 880 470 900 H760 C790 850 860 800 900 750 S960 640 940 600z" fill="url(#riv)" opacity=".92"/>
<path d="M0 690 C240 650 420 680 600 700 S840 690 980 720 1300 690 1600 700 V900 H0z" fill="url(#near)"/>
<g fill="#1e2a1b"><circle cx="210" cy="606" r="26"/><circle cx="240" cy="598" r="32"/><circle cx="272" cy="610" r="22"/><circle cx="1180" cy="596" r="24"/><circle cx="1212" cy="586" r="31"/><circle cx="1250" cy="600" r="20"/><circle cx="1420" cy="604" r="28"/></g>
<g fill="#151d13"><path d="M1010 655h70l-6-18h-58z"/><path d="M1000 655 l45-34 45 34z"/><rect x="852" y="610" width="7" height="70"/><path d="M852 622l7 2M852 634l7 2M852 646l7 2" stroke="#3a4a35" stroke-width="2"/></g>
<g fill="#0f150d"><circle cx="90" cy="760" r="70"/><circle cx="170" cy="790" r="64"/><circle cx="1500" cy="770" r="76"/><circle cx="1410" cy="800" r="58"/></g>
</svg>`;

export function front({auto = false} = {}) {
 const el = document.createElement('div'); el.id = 'front';
 el.innerHTML = `<div class="sky"></div>${VALE}<div class="mist"></div><div class="mist b"></div><div class="veil"></div>
<div class="brand">${EMBLEM}<h1>CAELMOR</h1><p>Lowmark Vale</p></div>
<form class="login frame" autocomplete="off"><label for="who">Your name</label><input id="who" maxlength="12" spellcheck="false" placeholder="Name your traveller"><div class="err" aria-live="polite"></div>
<button class="ui-btn" type="submit">Enter the vale</button><small>No account and no password. Your name and your progress stay with this browser.</small></form>
<div class="load" hidden><div class="track"><i></i></div><div class="what">Reading the vale…</div><div class="tip frame"><div class="cap">Did you know</div><span></span></div></div>
<div class="foot">Caelmor · Lowmark prototype</div>`;
 document.body.append(el);
 const fade = document.createElement('div'); fade.id = 'fade'; document.body.append(fade);
 const form = el.querySelector('.login'), input = form.querySelector('input'), err = form.querySelector('.err'), load = el.querySelector('.load');
 const saved = localStorage.getItem('lowmark.name') || '';
 input.value = saved;
 let tipTimer = 0, tipAt = Math.floor(Math.random() * TIPS.length);
 const clean = s => s.trim().replace(/\s+/g, ' ');
 const ok = s => /^[A-Za-z][A-Za-z0-9 '\-]{0,11}$/.test(s);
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
   form.hidden = true; load.hidden = false; el.querySelector('.brand').style.top = '11%';
   const tip = () => {load.querySelector('.tip span').textContent = TIPS[tipAt++ % TIPS.length]};
   tip(); clearInterval(tipTimer); tipTimer = setInterval(tip, 5200);
  },
  progress(f, what) {load.querySelector('.track i').style.width = (100 * Math.max(0, Math.min(1, f))).toFixed(1) + '%'; if (what) load.querySelector('.what').textContent = what},
  async done() {
   clearInterval(tipTimer);
   if (auto) {el.hidden = true; return}
   fade.style.opacity = 1; await new Promise(r => setTimeout(r, 450));
   el.hidden = true; fade.style.opacity = 0;
  },
  // Character creation. c: {L, look, name, apply(look), spin(dx), finish(look, name)}
  create(c) {
   const look = [...c.look], L = c.L;
   const m = document.createElement('div'); m.id = 'make';
   m.innerHTML = `<div class="spin" aria-hidden="true"></div><div class="hint">Drag to turn</div><section class="panel2 frame" aria-label="Character creation"><h2>Your traveller</h2><div class="sub">You can only shape this once.</div><div class="rows"></div>
<div class="grp"><div class="cap">Name</div><input maxlength="12" spellcheck="false"></div><div class="err" style="font:.74rem system-ui;color:#f19a7c;min-height:1em;margin-top:.3rem"></div>
<div class="act"><button class="ui-btn" data-r>Surprise me</button><button class="ui-btn" data-go>Begin</button></div></section>`;
   document.body.append(m);
   const rows = m.querySelector('.rows'), name = m.querySelector('input'); name.value = c.name || '';
   const groups = [];
   const sw = (title, idx, list) => {
    const g = document.createElement('div'); g.className = 'grp'; g.innerHTML = '<div class="cap">' + esc(title) + '</div><div></div>';
    const row = g.lastChild;
    list.forEach((hex, i) => {const b = document.createElement('button'); b.className = 'sw'; b.style.background = hex; b.title = title + ' ' + (i + 1); b.setAttribute('aria-label', title + ' ' + (i + 1)); b.onclick = () => set(idx, i); row.append(b)});
    groups.push(() => [...row.children].forEach((b, i) => b.setAttribute('aria-pressed', look[idx] === i)));
    rows.append(g);
   };
   const seg = (title, idx, labels) => {
    const g = document.createElement('div'); g.className = 'grp'; g.innerHTML = '<div class="cap">' + esc(title) + '</div><div class="seg"></div>';
    const row = g.lastChild;
    labels.forEach((l, i) => {const b = document.createElement('button'); b.textContent = l; b.onclick = () => set(idx, i); row.append(b)});
    groups.push(() => [...row.children].forEach((b, i) => b.setAttribute('aria-pressed', look[idx] === i)));
    rows.append(g);
   };
   const pick = (title, idx, list, label) => {
    const g = document.createElement('div'); g.className = 'grp'; g.innerHTML = '<div class="cap">' + esc(title) + '</div><div class="pick"><button aria-label="Previous">◀</button><span></span><button aria-label="Next">▶</button></div>';
    const [prev, span, next] = g.querySelector('.pick').children;
    prev.onclick = () => set(idx, (look[idx] + list.length - 1) % list.length); next.onclick = () => set(idx, (look[idx] + 1) % list.length);
    groups.push(() => {span.textContent = label(list[look[idx]])});
    rows.append(g);
   };
   seg('Frame', 0, L.body.map((_, i) => ['Lighter frame', 'Heavier frame'][i] || 'Frame ' + (i + 1)));
   sw('Skin', 1, L.skin);
   pick('Hair', 2, L.hair, h => HAIR_NAMES[h] || h);
   sw('Hair colour', 3, L.hairColour);
   sw('Mantle and hood', 4, L.cloth);
   sw('Breeches', 5, L.cloth);
   sw('Boots', 6, L.cloth);
   function set(i, v) {look[i] = v; refresh(); c.apply([...look])}
   function refresh() {for (const g of groups) g()}
   refresh();
   m.querySelector('[data-r]').onclick = () => {for (let i = 0; i < 7; i++) look[i] = Math.floor(Math.random() * L.sizes[i]); refresh(); c.apply([...look])};
   const spin = m.querySelector('.spin'); let dragX = null;
   spin.onpointerdown = e => {dragX = e.clientX; spin.setPointerCapture(e.pointerId); spin.style.cursor = 'grabbing'};
   spin.onpointermove = e => {if (dragX === null) return; c.spin((e.clientX - dragX) * .012); dragX = e.clientX};
   spin.onpointerup = () => {dragX = null; spin.style.cursor = ''};
   return new Promise(done => {
    m.querySelector('[data-go]').onclick = () => {
     const n = clean(name.value);
     if (!ok(n)) {m.querySelector('.err').textContent = 'Use 1 to 12 letters, numbers, spaces, \' or -, starting with a letter.'; name.focus(); return}
     localStorage.setItem('lowmark.name', n);
     m.remove(); done({look: [...look], name: n});
    };
   });
  }
 };
 return api;
}
