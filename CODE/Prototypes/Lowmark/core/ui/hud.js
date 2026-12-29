// The game interface: minimap with compass and orbs (top right), the tabbed
// side panel (combat, skills, quests, inventory, worn equipment, settings), the
// chatbox (bottom left), hover text, the right-click menu, overhead health, the
// area banner and the quest journal window; the bank (bank.js), worn gear and
// combat options (gear.js) and milestones (notify.js: level-ups, quest
// complete, death). Presentation only: every action goes to the host through
// `send`; every number comes from the host view.
import {TAB, SKILL, ORB, itemIcon, forgeIcons, forgeGlyphs, skillIcon, stackCount} from './icons.js';
import {minimap, NORTH_YAW} from './minimap.js';
import {gear as makeGear} from './gear.js';
import {bank as makeBank} from './bank.js';
import {notify as makeNotify} from './notify.js';
import {lessons as makeLessons} from './lessons.js';

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
const fmt = n => Number(n).toLocaleString('en-GB');
const CONTROLS = [['Left-click', 'Walk, or the first option on a person, object or enemy'], ['Right-click', 'All options: Walk here, Examine, Cancel'], ['Right-drag', 'Turn the camera'],
 ['Wheel', 'Zoom'], ['Shift (hold)', 'Run while held'], ['Run orb', 'Run on or off (shows run energy)'], ['Compass', 'Face north'], ['E', 'First option on the nearest thing'], ['Escape', 'Stop, or close a window'], ['Space · 1-9', 'Continue · choose in dialogue'], ['H · M', 'Hide the interface · sound']];

export function hud(o) {
 const {root, send, audio, debug} = o;
 {const st = document.createElement('style'); st.textContent = '#xpdrops{position:absolute;top:2.2rem;right:19.6rem;width:9rem;height:9rem;pointer-events:none}#xpdrops div{position:absolute;right:0;bottom:0;display:flex;align-items:center;gap:.35rem;font:700 1.2rem Georgia,serif;color:#fff3c4;text-shadow:0 1px 2px #000,0 0 4px #000;animation:xpup 1.9s ease-out forwards;white-space:nowrap}#xpdrops div img,#xpdrops div svg,#xpdrops div canvas{width:1.6rem;height:1.6rem}@keyframes xpup{0%{transform:translateY(0);opacity:0}10%{opacity:1}75%{opacity:1}100%{transform:translateY(-6.4rem);opacity:0}}'; document.head.append(st)}
 let xpNext = 0;
 const xpDrop = (id, n) => {const box = root.querySelector('#xpdrops'); if (!box) return; const now = performance.now(), wait = Math.max(0, xpNext - now); xpNext = now + wait + 380; const e = document.createElement('div'); e.innerHTML = skillIcon(id) + '<span>+' + n + '</span>'; e.style.animationDelay = wait + 'ms'; e.style.opacity = 0; box.append(e); setTimeout(() => e.remove(), 2000 + wait)};
 root.insertAdjacentHTML('beforeend', `
<div id="area"><span class="cap"></span><b></b></div><div id="xpdrops" aria-hidden="true"></div>
<div id="mapbox"><canvas id="minimap" aria-label="Minimap: click to walk"></canvas><i id="mapring"></i>
 <button id="compass" title="Face north" aria-label="Face north"><svg viewBox="0 0 40 40"><path d="M20 3.5l4.6 16.2-4.6 1.4-4.4-1.6z" fill="#b8321f" stroke="#1a0a04" stroke-width="1.1" stroke-linejoin="round"/><path d="M20 3.5l4.6 16.2-4.6 1.4z" fill="#7a1a0e"/><path d="M20 36.5l4.4-16.6-4.4-1.2-4.6 1.4z" fill="#e8d8b2" stroke="#1a0a04" stroke-width="1.1" stroke-linejoin="round"/><path d="M20 36.5l-4.6-16.4 4.6-1.4z" fill="#b8a47e"/><circle cx="20" cy="20" r="2.4" fill="#e0b56a" stroke="#2a1606" stroke-width="1"/><text x="20" y="14.6" text-anchor="middle" font-size="6.4" font-family="Palatino Linotype,Georgia,serif" font-weight="700" fill="#fff4d8" stroke="#1a0a04" stroke-width=".5" paint-order="stroke">N</text></svg></button>
 <div class="orb hp" title="Health"><span class="num">–</span><span class="ball"><span class="fill"></span>${ORB.hp}</span></div>
 <button class="orb run" title="Run (click to toggle)" aria-pressed="false"><span class="num">100</span><span class="ball"><span class="fill"></span>${ORB.run}</span></button>
</div>
<section id="side" class="frame" aria-label="Side panel"><div id="tabs" role="tablist"></div><div id="pane"></div></section>
<section id="chat" class="frame" aria-label="Messages"><div class="log" role="log" aria-live="polite"></div><div class="bar"><span>Game</span><em></em></div></section>
<div id="hovertext"></div>
<nav id="ctx" class="frame" hidden></nav>
<section id="qwin" class="win frame" role="dialog" hidden><header><b></b><button aria-label="Close">✕</button></header><div class="page frame parch"></div></section>`);
 const $ = s => root.querySelector(s);
 const pane = $('#pane'), tabs = $('#tabs'), log = $('#chat .log'), hover = $('#hovertext'), ctx = $('#ctx'), qwin = $('#qwin');
 const hpOrb = $('.orb.hp'), runOrb = $('.orb.run');
 let forged = false, prevTab = null, cat = null, view = null, j = null, tab = 'inventory', hpMax = 0, run = false, retaliate = true, hpNow = null, lastBag = '', lastSkills = '', lastQuests = '', drag = null;
 // ---- Tabs ----
 const TABS = [['combat', 'Combat options'], ['skills', 'Skills'], ['quests', 'Quests'], ['inventory', 'Inventory'], ['equipment', 'Worn equipment'], ['settings', 'Settings']];
 for (const [id, label] of TABS) {
  const b = document.createElement('button'); b.innerHTML = TAB[id]; b.title = label; b.setAttribute('role', 'tab'); b.setAttribute('aria-label', label); b.dataset.tab = id;
  // Clicking the open tab closes the panel (WS5: nothing is open until a tab is chosen).
  b.onclick = () => {audio?.cue('click'); show(tab === id ? null : id); o.onLearn?.('tab:' + id)}; tabs.append(b);
 }
 // Tab and skill glyphs rendered from 3D (iconsmith), swapped in when made.
 forgeGlyphs(TABS.map(t => t[0]), ['woodcutting', 'hunting', 'cooking', 'melee', 'ranged', 'magic', 'defence', 'vitality'], (id, s) => {
  const b = tabs.querySelector('[data-tab=' + id + ']'); if (!b) return;
  const c = document.createElement('canvas'); c.width = c.height = s.width; c.getContext('2d').drawImage(s, 0, 0); b.replaceChildren(c);
 }, () => {lastSkills = ''; render(true)});
 let bankTab;
 function show(id) {tab = id; pane.hidden = !id; $('#side').classList.toggle('closed', !id); for (const b of tabs.children) {b.setAttribute('aria-selected', b.dataset.tab === id); if (b.dataset.tab === id) b.classList.remove('flash', 'hint')} render(true)}
 function render(force) {
  if (!tab) return;
  if (tab === 'combat') G.combat(force, pane, retaliate, on => {api.setRetaliate(on); o.onRetaliate?.(on)}); else if (tab === 'inventory') inventory(force); else if (tab === 'equipment') G.equipment(force, pane); else if (tab === 'skills') skills(force); else if (tab === 'quests') quests(force); else settings();
 }
 const items = () => cat?.items || {};
 const itemName = id => items()[id]?.name || j?.bag?.find(b => b.id === id)?.name || id;
 // Slots: the host's fixed slots when present, otherwise the journal bag in order.
 function bagSlots() {
  if (view?.bag) return view.bag;
  const n = cat?.bagSize || 24, out = Array(n).fill(null);
  (j?.bag || []).forEach((b, i) => {if (i < n) out[i] = {id: b.id, count: b.count}});
  return out;
 }
 function itemOpts(id) {
  const it = items()[id], heal = it?.heal ?? j?.bag?.find(b => b.id === id)?.heal;
  let opts = it?.opts || (heal > 0 ? ['Eat', 'Examine'] : ['Examine']);
  // A host catalogue without Wield/Wear but with equipment data: offer it before Examine.
  if (it?.eq && !opts.some(x => x === 'Wield' || x === 'Wear')) opts = [/hand/.test(it.eq.slot) ? 'Wield' : 'Wear', ...opts];
  return opts.map(x => ({o: x, run: () => itemOp(x, id)}));
 }
 function itemOp(x, id) {
  if (x === 'Eat') send('eat', id);
  else if (x === 'Wield' || x === 'Wear') {send('equip', id); audio?.cue('equip')}
  else if (x === 'Examine') {if (cat) send('examine', id); else o.chat(itemName(id) + '.', 'ex')}
  else o.chat('Nothing interesting happens.', 'game');
 }
 function inventory(force) {
  const slots = bagSlots(), key = JSON.stringify([slots, B.open, view?.skills?.map(x => x.level)]);
  if (!force && key === lastBag) return; lastBag = key;
  tip(null);   // pt3: the slots are remade; old hover text would describe a slot that changed
  const grid = document.createElement('div'); grid.className = 'slots';
  const banking = B.open;
  grid.classList.toggle('banking', banking);
  slots.forEach((s, i) => {
   const d = document.createElement('div'); d.className = 'slot' + (s ? ' full' : ''); d.dataset.i = i;
   if (s) {
    d.append(itemIcon(s.id, itemName(s.id)));
    if (s.count > 1) d.append(stackCount(s.count));
    d.dataset.item = s.id; d.dataset.name = itemName(s.id).toLowerCase();   // polish 4: the lesson arrow finds the slot it names
    const name = itemName(s.id), opts = itemOpts(s.id), eq = G.eqOf(s.id);
    if (eq && !G.meets(eq)) d.classList.add('locked');
    if (banking) {
     // The bank is open: the pack deposits.
     const b = B.slot(s.id, name);
     d.onclick = () => {b.first(); tip(null)};
     d.oncontextmenu = e => {e.preventDefault(); menu(e.clientX, e.clientY, b.menu)};
     d.onpointerenter = e => tip(e, b.hover);
    } else {
     d.onclick = () => {opts[0]?.run(); tip(null); audio?.cue('click')};   // pt3: the hover text goes with the click ("Wield Crew hatchet" stayed after wielding)
     d.oncontextmenu = e => {e.preventDefault(); menu(e.clientX, e.clientY, opts.map(p => ({html: esc(p.o) + ' <span class="c-item">' + esc(name) + '</span>', fn: p.run})))};
     d.onpointerenter = e => tip(e, esc(opts[0].o) + ' <span class="c-item">' + esc(name) + '</span>' + (opts.length > 1 ? ' <span class="more">/ ' + (opts.length - 1) + ' more option' + (opts.length > 2 ? 's' : '') + '</span>' : '') + G.detail(s.id));
    }
    d.onpointermove = e => tipMove(e); d.onpointerleave = () => tip(null);
    if (view?.bag && !banking) {
     d.draggable = true;
     d.ondragstart = e => {drag = i; d.classList.add('drag'); e.dataTransfer.effectAllowed = 'move'; tip(null)};
     d.ondragend = () => {drag = null; d.classList.remove('drag')};
    }
   }
   d.ondragover = e => {if (drag !== null) {e.preventDefault(); d.classList.add('over')}};
   d.ondragleave = () => d.classList.remove('over');
   d.ondrop = e => {e.preventDefault(); d.classList.remove('over'); if (drag !== null && drag !== i) send('slot', '', drag, i); drag = null};
   grid.append(d);
  });
  pane.replaceChildren(grid);
 }
 // Skills: combat skills down the left (style skills, Defence, Vitality), the
 // rest down the right, each with its level and a bar to the next; hover for
 // the XP. Totals and the combat level below.
 const pulse = new Map();
 // XP at the start of a skill's current level: the host's `prev` when sent;
 // else 0 at level 1, or the next-level XP of any skill one level lower (one
 // approved threshold table for every skill).
 function floorXp(v) {
  if (v.prev != null) return v.prev;
  if (v.level <= 1) return 0;
  return view?.skills?.find(x => x.level === v.level - 1 && x.next != null)?.next ?? null;
 }
 function skills(force) {
  const list = cat?.skills || [{id: 'woodcutting', name: 'Woodcutting'}, {id: 'hunting', name: 'Hunting'}, {id: 'cooking', name: 'Cooking'}, {id: 'melee', name: 'Melee', role: 'style'}];
  const key = JSON.stringify([view?.skills || null, view?.me?.cb, [...pulse.keys()]]);
  if (!force && key === lastSkills) return; lastSkills = key;
  const ROLE = {melee: 'style', ranged: 'style', magic: 'style', defence: 'defence', vitality: 'vitality'}, role = s => s.role || ROLE[s.id];
  const combatSkills = list.filter(role), others = list.filter(s => !role(s)), rows = Math.max(combatSkills.length, others.length);
  const g = document.createElement('div'); g.className = 'skills'; g.style.gridTemplateRows = 'repeat(' + rows + ',1fr)'; let total = 0;
  const DOES = {style: s => 'Accuracy and power with ' + (s.style || s.id) + ((s.style || s.id) === 'magic' ? ' casting' : ' weapons'), defence: () => 'Turning aside every kind of attack', vitality: () => 'Your health: more with every level'};
  for (const [col, group] of [[1, combatSkills], [2, others]]) group.forEach((s, i) => {
   const v = view?.skills?.find(x => x.id === s.id), lvl = v?.level; total += lvl || 0;
   const d = document.createElement('div'); d.className = 'skill' + (pulse.has(s.id) ? ' pulse' : ''); d.style.gridColumn = col; d.style.gridRow = i + 1;
   const prev = v ? floorXp(v) : null, frac = v && v.next != null && prev != null ? (v.xp - prev) / Math.max(1, v.next - prev) : v?.next == null && v ? 1 : null;
   d.innerHTML = skillIcon(s.id) + '<span>' + esc(s.name) + (frac != null ? '<i><em style="width:' + (100 * Math.max(0, Math.min(1, frac))).toFixed(0) + '%"></em></i>' : '') + '</span><b>' + (lvl ?? '–') + '</b>';
   const does = role(s) && DOES[role(s)] ? '<br><span class="more">' + esc(DOES[role(s)](s)) + '</span>' : '';
   const text = v ? '<b>' + esc(s.name) + '</b> level ' + lvl + does + '<br><span class="more">XP: ' + fmt(v.xp) + (v.next != null ? '<br>Next level at: ' + fmt(v.next) + '<br>Remaining: ' + fmt(v.next - v.xp) : '<br>Mastered') + '</span>' : esc(s.name);
   d.onpointerenter = e => tip(e, text); d.onpointermove = tipMove; d.onpointerleave = () => tip(null);
   g.append(d);
  });
  const t = document.createElement('div'); t.className = 'total'; t.innerHTML = view?.skills ? 'Total level: <b>' + total + '</b> &nbsp;·&nbsp; Combat level: <b>' + (view.me?.cb ?? '–') + '</b>' : 'Your levels will appear here.';
  pane.replaceChildren(Object.assign(document.createElement('h3'), {textContent: 'Skills'}), g, t);
 }
 // Quests: the host list when present, otherwise what the journal carries.
 function questList() {
  if (view?.quests && cat?.quests) return view.quests.map(q => ({...cat.quests.find(c => c.id === q.id), ...q}));
  if (!j) return [];
  const out = [{id: j.page, name: j.title, status: j.status === 'Completed' ? 'complete' : 'in_progress', stage: j.stage, objective: j.objective}];
  for (const id of j.done || []) if (id !== j.page) out.push({id, name: id.split('.').pop().replace(/^\d+_/, '').replace(/_/g, ' ').replace(/^./, c => c.toUpperCase()), status: 'complete'});
  return out;
 }
 const ST = {not_started: 0, in_progress: 1, complete: 2};
 // Quest points: the host total, else the sum over completed quests from content.
 function questPoints() {
  if (view?.me?.qp != null) return view.me.qp;
  if (!view?.quests || !cat?.quests?.some(c => c.qp != null)) return null;
  return view.quests.filter(q => q.status === 'complete').reduce((n, q) => n + (cat.quests.find(c => c.id === q.id)?.qp || 0), 0);
 }
 // The reward section of a journal page: quest points, XP from content, then the content's reward lines.
 function rewards(q) {
  const out = [];
  if (q.qp) out.push('<p class="qpt">' + q.qp + ' Quest Point' + (q.qp > 1 ? 's' : '') + '</p>');
  // Polish 6 (pt5: Hollis "rewards 4,800 combat XP" while the scroll showed 2,550): an award paid
  // partway through the quest is listed on its own line, so the page and the scroll agree.
  const xp = new Map();
  for (const x of q.xp || []) {const k = x.skill + (x.afterStage ? '|mid' : ''); xp.set(k, (xp.get(k) || 0) + x.amount)}
  for (const [key, n] of xp) {const [sk, mid] = key.split('|'); out.push('<p>' + fmt(n) + ' ' + (sk === 'combat' ? 'combat XP <small>(in the skill you fight with' + (mid ? ', paid partway through' : '') + ')</small>' : esc(G.skillName(sk)) + ' XP' + (mid ? ' <small>(paid partway through)</small>' : '')) + '</p>')}
  for (const r of q.rewards || []) out.push('<p>' + esc(r) + '</p>');
  return out.length ? '<h4>Rewards</h4>' + out.join('') : '';
 }
 function quests(force) {
  const list = questList(), key = JSON.stringify([list.map(q => [q.id, q.status, q.stage]), view?.me?.qp]);
  if (!force && key === lastQuests) return; lastQuests = key;
  const box = document.createElement('div'); box.id = 'qlist';
  for (const [grp, test] of [['Main', id => /\.main\./.test(id)], ['Side', id => !/\.main\./.test(id)]]) {
   const qs = list.filter(q => test(q.id)); if (!qs.length) continue;
   box.append(Object.assign(document.createElement('div'), {className: 'grp', textContent: grp + ' quests'}));
   for (const q of qs) {const b = document.createElement('button'); b.className = 's' + ST[q.status]; b.textContent = q.name; b.onclick = () => {audio?.cue('click'); journal(q.id)}; box.append(b)}
  }
  const done = list.filter(q => q.status === 'complete').length;
  const keyRow = document.createElement('div'); keyRow.className = 'qkey'; keyRow.innerHTML = '<i class="k0">Not started</i><i class="k1">Started</i><i class="k2">Complete</i>';
  const total = document.createElement('div'); total.className = 'total';
  const qp = questPoints(), qpMax = (cat?.quests || []).reduce((n, c) => n + (c.qp || 0), 0);
  total.innerHTML = (qp != null ? 'Quest points: <b>' + qp + '</b>' + (qpMax ? ' of ' + qpMax : '') + ' &nbsp;·&nbsp; ' : '') + 'Completed: <b>' + done + '</b> of ' + list.length;
  pane.replaceChildren(Object.assign(document.createElement('h3'), {textContent: 'Quest list'}), box, keyRow, total);
 }
 let openQ = null, openKey = '';
 function journal(id, again) {
  const q = questList().find(x => x.id === id); if (!q) return;
  qwin.querySelector('header b').textContent = q.name;
  const page = qwin.querySelector('.page'), h = [];
  const skillLevel = sid => view?.skills?.find(s => s.id === sid)?.level ?? 0;
  const doneQ = qid => (view?.quests?.find(x => x.id === qid)?.status ?? (j?.done?.includes(qid) ? 'complete' : '')) === 'complete';
  if (q.status === 'not_started') {
   if (q.desc) h.push('<p>' + esc(q.desc) + '</p>');
   if (q.start) h.push('<h4>Where to begin</h4><p>' + esc(q.start) + '</p>');
   const rq = q.reqs || {}, reqs = [...(rq.quests || []).map(x => '<p class="' + (doneQ(x.id) ? 'ok' : 'no') + '">Complete ' + esc(x.name) + '</p>'), ...(rq.skills || []).map(x => '<p class="' + (skillLevel(x.id) >= x.level ? 'ok' : 'no') + '">Level ' + x.level + ' ' + esc(x.name) + '</p>')];
   h.push('<h4>Requirements</h4>' + (reqs.length ? reqs.join('') : '<p>None.</p>'));
   h.push('<h4>Items required</h4>' + (q.items?.length ? q.items.map(x => '<p>' + esc(x) + '</p>').join('') : '<p>None.</p>'));
   h.push(rewards(q));
  } else if (q.status === 'in_progress') {
   // RuneScape-style journal (WS5): the story so far, every step done struck
   // through, the current step in plain text, nothing beyond it.
   if (q.desc) h.push('<p class="intro">' + esc(q.desc) + '</p>');
   const steps = q.steps || cat?.quests?.find(c => c.id === q.id)?.steps;
   if (steps?.length) {
    const lines = steps.slice(0, Math.min(steps.length, q.stage + 1)).map((t, i) => i < q.stage ? '<p class="was"><s>' + esc(t) + '</s></p>' : '<p class="now">' + esc(t) + '</p>');
    // WS5d: with the lessons off, the current step's task line names the next action.
    const tk = view?.lessons?.track; if (tk?.text && tk.quest === q.id) lines.push('<p class="now">' + esc(tk.text) + '</p>');
    h.push('<h4>Progress · ' + q.stage + ' of ' + steps.length + ' steps done</h4>' + lines.join(''));
   } else if (q.objective) h.push('<h4>Now</h4><p>' + esc(q.objective) + '</p>');
   h.push(rewards(q));
  } else {
   if (q.desc) h.push('<p><s>' + esc(q.desc) + '</s></p>');
   h.push('<p class="done">QUEST COMPLETE!</p>');
   h.push(rewards(q));
   const qp = questPoints(); if (qp != null) h.push('<p class="qtot">Quest points: <b>' + qp + '</b></p>');
  }
  if (!h.length) h.push('<p>No journal entry yet.</p>');
  openQ = id; openKey = q.status + '|' + q.stage;
  page.innerHTML = h.join(''); qwin.hidden = false; if (!again) {qwin.querySelector('header button').focus({preventScroll: true}); o.onLearn?.('journal')}
 }
 qwin.querySelector('header button').onclick = () => {qwin.hidden = true};
 function settings() {
  const s = document.createElement('div'); s.className = 'set';
  const sound = document.createElement('button'); sound.className = 'ui-btn';
  const label = () => {sound.textContent = localStorage.getItem('lowmark.sound') === 'off' ? 'Off' : 'On'};
  sound.onclick = () => {audio?.start(); audio?.toggle(); label(); o.onSound?.()}; label();
  const row = document.createElement('div'); row.className = 'row'; row.append('Sound', sound);
  const runRow = document.createElement('div'); runRow.className = 'row'; const rb = document.createElement('button'); rb.className = 'ui-btn'; rb.textContent = run ? 'Run' : 'Walk'; rb.onclick = () => {api.setRun(!run); rb.textContent = run ? 'Run' : 'Walk'}; runRow.append('Movement', rb);
  const arRow = document.createElement('div'); arRow.className = 'row'; const arb = document.createElement('button'); arb.className = 'ui-btn'; arb.textContent = retaliate ? 'On' : 'Off'; arb.onclick = () => {api.setRetaliate(!retaliate); o.onRetaliate?.(retaliate); arb.textContent = retaliate ? 'On' : 'Off'}; arRow.append('Auto retaliate', arb);
  const dl = document.createElement('dl'); dl.innerHTML = CONTROLS.map(([k, v]) => '<dt>' + esc(k) + '</dt><dd>' + esc(v) + '</dd>').join('');
  const out = document.createElement('button'); out.className = 'ui-btn'; out.textContent = 'Log out'; out.onclick = () => o.onLogout?.();
  const outRow = document.createElement('div'); outRow.className = 'row'; outRow.append('Leave the vale', out);
  s.append(Object.assign(document.createElement('h3'), {textContent: 'Settings'}), row, runRow, arRow, outRow, Object.assign(document.createElement('h3'), {textContent: 'Controls'}), dl);
  if (debug && j) {
   const d = document.createElement('div'); d.className = 'dbg';
   d.append('Debug actions:');
   for (const a of j.menu || []) {const b = document.createElement('button'); b.textContent = a.name + ' · ' + a.label; b.onclick = () => send(a.op, a.key); d.append(b)}
   s.append(d);
  }
  pane.replaceChildren(s);
 }
 // ---- Hover text and menus ----
 function tip(e, html) {
  if (!html) {hover.style.display = 'none'; return}
  hover.innerHTML = html; hover.style.display = 'block'; tipMove(e);
 }
 function tipMove(e) {
  const w = hover.offsetWidth, h = hover.offsetHeight;
  let x = e.clientX + 14, y = e.clientY + 18;
  if (x + w > innerWidth - 6) x = e.clientX - w - 10;
  if (y + h > innerHeight - 6) y = e.clientY - h - 8;
  // Over the side panel (skills, items): beside the panel, never over it (WS5).
  const sd = $('#side').getBoundingClientRect();
  if (e.clientX >= sd.left && e.clientX <= sd.right && e.clientY >= sd.top && e.clientY <= sd.bottom) {x = sd.left - w - 10; y = Math.min(Math.max(6, e.clientY - h / 2), innerHeight - h - 6)}
  hover.style.transform = 'translate(' + x + 'px,' + y + 'px)';
 }
 let menuAt = 0;
 function menu(x, y, list, title = 'Choose option') {
  ctx.innerHTML = '<header>' + esc(title) + '</header>';
  for (const it of [...list, {html: 'Cancel', fn: () => {}}]) {
   const b = document.createElement('button'); b.innerHTML = it.html; b.onclick = () => {closeMenu(); it.fn(); audio?.cue('click')}; ctx.append(b);
  }
  ctx.hidden = false; tip(null);
  const w = ctx.offsetWidth, h = ctx.offsetHeight;
  ctx.style.left = Math.max(4, Math.min(innerWidth - w - 4, x - w / 2)) + 'px'; ctx.style.top = Math.max(4, Math.min(innerHeight - h - 4, y - 10)) + 'px';
  menuAt = performance.now();
 }
 function closeMenu() {ctx.hidden = true}
 ctx.addEventListener('pointerleave', e => {
  // Like the classic menu: moving well away from it closes it.
  const r = ctx.getBoundingClientRect(), far = e.clientX < r.left - 30 || e.clientX > r.right + 30 || e.clientY < r.top - 30 || e.clientY > r.bottom + 30;
  if (far) closeMenu(); else {const away = ev => {const q = ctx.getBoundingClientRect(); if (ev.clientX < q.left - 30 || ev.clientX > q.right + 30 || ev.clientY < q.top - 30 || ev.clientY > q.bottom + 30) {closeMenu(); removeEventListener('pointermove', away)}}; addEventListener('pointermove', away)}
 });
 addEventListener('pointerdown', e => {if (!ctx.hidden && !ctx.contains(e.target) && performance.now() - menuAt > 50) closeMenu()}, true);
 // ---- Chat ----
 const lines = [];
 // ---- Orbs ----
 runOrb.onclick = () => {audio?.start(); api.setRun(!run); audio?.cue('click')};
 // ---- Overhead health: every combatant hurt or fighting (up to eight) ----
 const bars = Array.from({length: 8}, () => {const d = document.createElement('div'); d.className = 'ohp'; d.innerHTML = '<i></i>'; root.prepend(d); return d});
 const maxHp = new Map();
 // ---- Minimap ----
 const map = minimap({renderer: o.renderer, scene: o.scene, world: o.world, places: o.places, clip: o.clip, hide: o.hideForMap, busy: o.busy,
  canvas: $('#minimap'), compass: $('#compass svg'), onWalk: (x, z) => o.go(x, z), onNorth: () => {o.setYaw(NORTH_YAW); audio?.cue('click')}, onClickMap: () => o.onLearn?.('minimap')});
 let areaTimer = 0;
 // ---- Gear, bank and milestones ----
 const K = {root, send, audio, esc, tip, tipMove, menu, cat: () => cat, view: () => view, itemName,
  chat: (t, c) => api.chat(t, c), keptWindow: () => N.kept(protectedNow()), onChange: () => {lastBag = ''; if (B?.open && tab !== 'inventory') {bankTab = tab; show('inventory')} else if (!B?.open && bankTab !== undefined) {const t = bankTab; bankTab = undefined; show(t)} else if (tab === 'inventory') inventory(true)},   // pt3: the pack opens beside the bank, as RuneScape's bank shows your inventory, and the tab you had comes back after
  skillName: id => G.skillName(id), flash: id => flash(id), fireworks: () => o.fireworks?.(), talkOpen: () => o.talkOpen?.(), yieldTalk: () => o.yieldTalk?.()};
 const G = makeGear(K), B = makeBank(K), N = makeNotify(K);
 // ---- Polish 4: items received ----
 // A new item rises over the side panel with its icon and name ("+1 Crew hatchet"), so a
 // gift, a harvest or a cut stem is seen landing in the pack even with another tab open.
 // Pre-EoC RuneScape shows an item box with the item's picture when someone hands you
 // something (runescape.wiki/w/Tutorial_Island); this is the same acknowledgement, kept
 // out of the way of the dialogue box. Not shown for the bank, which moves your own things.
 let had = null;
 const gainBox = document.createElement('div'); gainBox.id = 'gains'; root.append(gainBox);
 function gains() {
  if (!view?.bag && !j?.bag) return;
  const now = new Map(); for (const s of bagSlots()) if (s) now.set(s.id, (now.get(s.id) || 0) + (s.count || 1));
  const was = had; had = now;
  if (!was || B.open) return;
  for (const [id, n] of now) {
   const d = n - (was.get(id) || 0); if (d <= 0) continue;
   const e = document.createElement('div'); e.className = 'gain';
   e.append(itemIcon(id, itemName(id)));
   const t = document.createElement('span'); t.textContent = '+' + d.toLocaleString('en-GB') + ' ' + itemName(id); e.append(t);
   gainBox.append(e); setTimeout(() => e.remove(), 2600);
   if (tab !== 'inventory' && !tabs.querySelector('[data-tab=inventory]')?.classList.contains('lesson-hidden')) tabs.querySelector('[data-tab=inventory]')?.classList.add('flash');
  }
 }
 // ---- Lessons (WS4): the hint panel and progressive reveal of tabs and orbs ----
 let shownTabs = null;
 function reveal(list, orbs, flashTab) {
  const want = list ? new Set(list) : null;
  // Polish 4: the hint now flashes until the tab is opened, so it marks only a tab revealed on
  // its own (a lesson); skipping the lessons reveals every tab at once with one short flash.
  const fresh = [...tabs.children].filter(b => (!want || want.has(b.dataset.tab)) && b.classList.contains('lesson-hidden')).length;
  for (const b of tabs.children) {
   const on = !want || want.has(b.dataset.tab);
   if (on && b.classList.contains('lesson-hidden') && shownTabs) b.classList.add(...(fresh > 1 ? ['flash'] : ['flash', 'hint']));
   b.classList.toggle('lesson-hidden', !on);
  }
  if (flashTab && tab !== flashTab) tabs.querySelector('[data-tab=' + flashTab + ']')?.classList.add('hint');
  shownTabs = list;
  // Polish 5 (blind playtest 4, r1b_03): before the first tab is taught the side panel was a
  // full-width frame holding one Settings button; it now shrinks to that one tab.
  root.querySelector('#side')?.classList.toggle('solo', [...tabs.children].filter(b => !b.classList.contains('lesson-hidden')).length <= 1);
  if (want && tab && !want.has(tab)) show(want.has('inventory') ? 'inventory' : null);
  runOrb.classList.toggle('lesson-hidden', !!orbs && !orbs.includes('run'));
  hpOrb.classList.toggle('lesson-hidden', !!orbs && !orbs.includes('hp'));
 }
 const Lsn = makeLessons({root, send, audio, esc, reveal, scrollPending: () => N.pending});
 // The Landing's protection: The True Line active, or in its location before it is done.
 function protectedNow() {
  const t = cat?.tutorial; if (!t) return false;
  const st = view?.quests?.find(q => q.id === t.quest)?.status;
  return st === 'in_progress' || st !== 'complete' && o.here?.() === t.location;
 }
 function flash(id) {
  pulse.set(id, setTimeout(() => {pulse.delete(id); lastSkills = ''; if (tab === 'skills') skills(true)}, 6000));
  lastSkills = '';
  if (tab === 'skills') skills(true); else tabs.querySelector('[data-tab=skills]')?.classList.add('flash');
 }
 // Unlocks at a new level, read from content: wield requirements, quest requirements.
 function unlocks(skill, level) {
  const out = [];
  for (const [id, it] of Object.entries(cat?.items || {})) for (const r of it.eq?.req || []) if (r?.skill === skill && r.level === level) out.push((/hand/.test(it.eq.slot) ? 'wield ' : 'wear ') + (it.name || id));
  for (const q of cat?.quests || []) for (const r of q.reqs?.skills || []) if (r.id === skill && r.level === level) out.push('the quest ' + q.name);
  return out;
 }
 const announced = new Map();
 let cbSeen = null;
 const doneQuests = new Set();
 const api = {
  map, menu, closeMenu, tip, tipMove, journal,
  get menuOpen() {return !ctx.hidden}, get windowOpen() {return !qwin.hidden || N.open || B.open || Lsn.modalOpen},
  lessons: Lsn,
  get run() {return run},
  refresh() {render(true)},
  showTab: show,
  toggleSettings() {if (tab === 'settings') show(prevTab); else {prevTab = tab; show('settings')}},
  // silent: the host reported the state; nothing to send back.
  setRun(on, silent) {run = on; runOrb.classList.toggle('on', on); runOrb.setAttribute('aria-pressed', on); runOrb.title = 'Run ' + (on ? 'on' : 'off') + ' (click to toggle)'; if (!silent) o.onRun?.(on)},
  get retaliate() {return retaliate},
  setRetaliate(on) {retaliate = on; if (tab === 'combat') render(true)},
  closeWindows() {const any = !qwin.hidden || !ctx.hidden; qwin.hidden = true; closeMenu(); const n = N.close(), b = B.close(); return any || n || b},
  get bankOpen() {return B.open},
  // Host events (.work/sys/contract.md §2): lv (levels this tick), cl (combat level), qc (quest complete).
  event(name, d) {
   if (name === 'lv') {for (const [id, level] of d) api.levelUp(id, level)}
   // Polish 5 (blind playtest 4, r1b_60/62): RuneScape's XP drops. Every gain floats up beside
   // the orbs as it is earned (host `xp`: [[skill, amount], ...]), so progress reads at once
   // even when a level waits for the end of a stage.
   else if (name === 'xp') {for (const [id, n] of d || []) if (n > 0) xpDrop(id, n)}
   else if (name === 'cl') {
    // Folded into the level message showing (lv arrives before cl in a frame), and a chat line.
    if (cbSeen != null && d > cbSeen) N.combat(d);
    cbSeen = d;
   } else if (name === 'qc') api.questComplete(d);
  },
  // The quest-complete scroll, once per quest (host `qc`, or content for a host without it).
  questComplete(q) {
   if (!q?.id || doneQuests.has(q.id)) return; doneQuests.add(q.id);
   N.expect(); setTimeout(() => N.quest(q, questPoints()), 700);
  },
  protectedNow,
  clock: t => N.clock(t),
  // A level gained (host `lv`, or a view difference from a host without it). Announced once.
  dismissLevel() {N.dismissLevel()},   // polish 7: a click in the world puts the level-up message away
  levelUp(id, level) {
   if ((announced.get(id) || 0) >= level) return; announced.set(id, level);
   const s = cat?.skills?.find(x => x.id === id), name = s?.name || id;
   const health = s?.role === 'vitality' && cat?.combat?.healthBase != null ? cat.combat.healthBase + (cat.combat.healthPerVitalityLevel || 0) * (level - 1) : null;
   N.level({id, name, level, unlocks: unlocks(id, level), health});
  },
  seenLevels(list) {for (const s of list || []) if (!announced.has(s.id)) announced.set(s.id, s.level)},
  fallen: d => N.fallen(d),
  chat(text, cls = 'game') {
   if (!text) return;
   const p = document.createElement('p'); p.className = cls; p.textContent = text; log.append(p); lines.push(p);
   while (lines.length > 80) lines.shift().remove();
   log.scrollTop = log.scrollHeight;
  },
  area(name, sub = 'Lowmark Vale') {
   const a = $('#area'); a.querySelector('b').textContent = name; a.querySelector('.cap').textContent = sub; a.classList.add('show');
   clearTimeout(areaTimer); areaTimer = setTimeout(() => a.classList.remove('show'), 3800);
  },
  data(d) {
   cat = d.cat; view = d.view; j = d.j;
   if (cat?.items && !forged) {forged = true; forgeIcons(cat.items)}
   if (j && j.hp > hpMax) hpMax = j.hp;
   if (view?.me?.hpMax) hpMax = view.me.hpMax;
   if (view?.me?.retaliate !== undefined && view.me.retaliate !== retaliate) api.setRetaliate(view.me.retaliate);
   if (view?.me?.cb != null && cbSeen == null) cbSeen = view.me.cb;
   B.update(view);
   Lsn.update(view, j);
   gains();
   render(false);
   // An open journal follows the quest as it moves on (WS5: the counter lagged).
   if (!qwin.hidden && openQ) {const q = questList().find(x => x.id === openQ), k = q ? q.status + '|' + q.stage : ''; if (k !== openKey) journal(openQ, true)}
   if (!qwin.hidden) {const t = qwin.querySelector('header b').textContent, q = questList().find(x => x.name === t); if (q) journal(q.id)}
  },
  // Per frame: orbs, overheads and the minimap.
  frame(t, dt, s) {
   if (s.hp) {hpNow = s.hp[0]; if (s.hp[1]) hpMax = s.hp[1]}
   if (j || hpNow != null) {
    const n = hpNow ?? j.hp, f = hpMax ? n / hpMax : 1;
    hpOrb.querySelector('.num').textContent = n; hpOrb.querySelector('.num').style.color = f > .6 ? '#9ee07a' : f > .3 ? '#f2d64b' : '#ff6a4a';
    hpOrb.querySelector('.fill').style.height = (100 * f).toFixed(0) + '%';
   }
   const energy = s.energy;
   runOrb.querySelector('.num').textContent = energy == null ? '100' : Math.round(energy);
   runOrb.querySelector('.fill').style.height = (energy == null ? 100 : energy) + '%';
   $('#chat .bar em').textContent = s.status || '';
   let used = 0;
   for (const e of s.bars || []) {
    if (used >= bars.length) break;
    const m = Math.max(e.max || 0, maxHp.get(e.id) || 0, e.hp); maxHp.set(e.id, m);
    const p = s.project(e.x, e.y, e.z); if (!p) continue;
    const b = bars[used++]; b.style.display = 'block'; b.style.left = p[0] + 'px'; b.style.top = p[1] + 'px'; b.firstChild.style.width = (100 * Math.max(0, e.hp) / (m || 1)).toFixed(0) + '%';
   }
   for (let i = used; i < bars.length; i++) bars[i].style.display = 'none';
   Lsn.frame(s.project, s.seat || (() => 0), s.locate, sel => {const el = root.querySelector(sel); if (!el || el.classList.contains('lesson-hidden')) return null; const r = el.getBoundingClientRect(); return r.width ? r : null}, s.foe, s.projectAny);
   s.hint = Lsn.hint;
   map.update(t, dt, s);
  }
 };
 show('inventory');
 return api;
}
