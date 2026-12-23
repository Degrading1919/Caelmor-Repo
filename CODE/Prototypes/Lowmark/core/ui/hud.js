// The game interface: minimap with compass and orbs (top right), the tabbed
// side panel (inventory, equipment, skills, quests, settings), the chatbox
// (bottom left), hover text, the right-click menu, overhead health, the area
// banner and the quest journal window. Presentation only: every action goes
// to the host through `send`; every number comes from the host view.
import {TAB, SKILL, ORB, SLOT, itemIcon} from './icons.js';
import {minimap, NORTH_YAW} from './minimap.js';

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'})[c]);
const fmt = n => Number(n).toLocaleString('en-GB');
const CONTROLS = [['Left-click', 'Walk, or the first option on a person, object or enemy'], ['Right-click', 'All options: Walk here, Examine, Cancel'], ['Right-drag', 'Turn the camera'],
 ['Wheel', 'Zoom'], ['Shift (hold)', 'Run while held'], ['Run orb', 'Run on or off (shows run energy)'], ['Compass', 'Face north'], ['E', 'First option on the nearest thing'], ['Escape', 'Stop, or close a window'], ['Space · 1-9', 'Continue · choose in dialogue'], ['H · M', 'Hide the interface · sound']];

export function hud(o) {
 const {root, send, audio, debug} = o;
 root.insertAdjacentHTML('beforeend', `
<div id="area"><span class="cap"></span><b></b></div>
<div id="mapbox"><canvas id="minimap" aria-label="Minimap: click to walk"></canvas>
 <button id="compass" title="Face north" aria-label="Face north"><svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="18" fill="#1b1814" stroke="#c39a5c" stroke-width="2.5"/><path d="M20 5l4.5 15h-9z" fill="#c8402c" stroke="#140e09"/><path d="M20 35l4.5-15h-9z" fill="#e8dcc0" stroke="#140e09"/><text x="20" y="13.5" text-anchor="middle" font-size="7" font-family="system-ui" font-weight="700" fill="#fff">N</text></svg></button>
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
 let prevTab = null, cat = null, view = null, j = null, tab = 'inventory', hpMax = 0, run = false, retaliate = true, hpNow = null, lastBag = '', lastSkills = '', lastQuests = '', drag = null;
 // ---- Tabs ----
 const TABS = [['combat', 'Combat options'], ['skills', 'Skills'], ['quests', 'Quests'], ['inventory', 'Inventory'], ['equipment', 'Worn equipment'], ['settings', 'Settings']];
 for (const [id, label] of TABS) {
  const b = document.createElement('button'); b.innerHTML = TAB[id]; b.title = label; b.setAttribute('role', 'tab'); b.setAttribute('aria-label', label); b.dataset.tab = id;
  b.onclick = () => {audio?.cue('click'); show(id)}; tabs.append(b);
 }
 function show(id) {tab = id; for (const b of tabs.children) b.setAttribute('aria-selected', b.dataset.tab === id); render(true)}
 function render(force) {
  if (tab === 'combat') combat(); else if (tab === 'inventory') inventory(force); else if (tab === 'equipment') equipment(); else if (tab === 'skills') skills(force); else if (tab === 'quests') quests(force); else settings();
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
  const opts = it?.opts || (heal > 0 ? ['Eat', 'Examine'] : ['Examine']);
  return opts.map(x => ({o: x, run: () => itemOp(x, id)}));
 }
 function itemOp(x, id) {
  if (x === 'Eat') send('eat', id);
  else if (x === 'Examine') {if (cat) send('examine', id); else o.chat(itemName(id) + '.', 'ex')}
  else o.chat('Nothing interesting happens.', 'game');
 }
 function inventory(force) {
  const slots = bagSlots(), key = JSON.stringify(slots);
  if (!force && key === lastBag) return; lastBag = key;
  const grid = document.createElement('div'); grid.className = 'slots';
  slots.forEach((s, i) => {
   const d = document.createElement('div'); d.className = 'slot' + (s ? ' full' : ''); d.dataset.i = i;
   if (s) {
    d.append(itemIcon(s.id, itemName(s.id)));
    if (s.count > 1) {const n = document.createElement('span'); n.className = 'n'; n.textContent = s.count > 99999 ? Math.floor(s.count / 1000) + 'K' : s.count; d.append(n)}
    const name = itemName(s.id), opts = itemOpts(s.id);
    d.onclick = () => {opts[0]?.run(); audio?.cue('click')};
    d.oncontextmenu = e => {e.preventDefault(); menu(e.clientX, e.clientY, opts.map(p => ({html: esc(p.o) + ' <span class="c-item">' + esc(name) + '</span>', fn: p.run})))};
    d.onpointerenter = e => tip(e, esc(opts[0].o) + ' <span class="c-item">' + esc(name) + '</span>' + (opts.length > 1 ? ' <span class="more">/ ' + (opts.length - 1) + ' more option' + (opts.length > 2 ? 's' : '') + '</span>' : ''));
    d.onpointermove = e => tipMove(e); d.onpointerleave = () => tip(null);
    if (view?.bag) {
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
 function equipment() {
  const names = cat?.gear?.slots || ['head', 'neck', 'back', 'body', 'main hand', 'off hand', 'hands', 'legs', 'feet'];
  const layout = ['', 'head', '', 'back', 'neck', '', 'main hand', 'body', 'off hand', '', 'legs', '', 'hands', 'feet', ''];
  const g = document.createElement('div'); g.className = 'gear';
  for (const s of layout) {
   const d = document.createElement('div'); d.className = 'slot' + (s && names.includes(s) ? '' : ' blank');
   if (s) {d.innerHTML = SLOT[s] || ''; d.title = s[0].toUpperCase() + s.slice(1) + ' (empty)'}
   g.append(d);
  }
  const n = document.createElement('p'); n.className = 'note'; n.textContent = 'Nothing worn. Worn gear arrives with the equipment system.';
  pane.replaceChildren(Object.assign(document.createElement('h3'), {textContent: 'Worn equipment'}), g, n);
 }
 function skills(force) {
  const list = cat?.skills || [{id: 'woodcutting', name: 'Woodcutting'}, {id: 'hunting', name: 'Hunting'}, {id: 'cooking', name: 'Cooking'}, {id: 'melee', name: 'Melee'}];
  const key = JSON.stringify(view?.skills || null);
  if (!force && key === lastSkills) return; lastSkills = key;
  const g = document.createElement('div'); g.className = 'skills'; let total = 0;
  for (const s of list) {
   const v = view?.skills?.find(x => x.id === s.id), lvl = v?.level; total += lvl || 0;
   const d = document.createElement('div'); d.className = 'skill';
   d.innerHTML = (SKILL[s.id] || SKILL._) + '<span>' + esc(s.name) + '</span><b>' + (lvl ?? '–') + '</b>';
   const text = v ? '<b>' + esc(s.name) + '</b><br><span class="more">XP: ' + fmt(v.xp) + (v.next != null ? '<br>Next level at: ' + fmt(v.next) + '<br>Remaining: ' + fmt(v.next - v.xp) : '<br>Mastered') + '</span>' : esc(s.name);
   d.onpointerenter = e => tip(e, text); d.onpointermove = tipMove; d.onpointerleave = () => tip(null);
   g.append(d);
  }
  const t = document.createElement('div'); t.className = 'total'; t.innerHTML = view?.skills ? 'Total level: <b>' + total + '</b> &nbsp;·&nbsp; Combat level: <b>' + (view.me?.cb ?? '–') + '</b>' : 'Levels arrive from the host.';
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
 function quests(force) {
  const list = questList(), key = JSON.stringify(list.map(q => [q.id, q.status, q.stage]));
  if (!force && key === lastQuests) return; lastQuests = key;
  const box = document.createElement('div'); box.id = 'qlist';
  for (const [grp, test] of [['Main', id => /\.main\./.test(id)], ['Side', id => !/\.main\./.test(id)]]) {
   const qs = list.filter(q => test(q.id)); if (!qs.length) continue;
   box.append(Object.assign(document.createElement('div'), {className: 'grp', textContent: grp + ' quests'}));
   for (const q of qs) {const b = document.createElement('button'); b.className = 's' + ST[q.status]; b.textContent = q.name; b.onclick = () => {audio?.cue('click'); journal(q.id)}; box.append(b)}
  }
  const done = list.filter(q => q.status === 'complete').length;
  const keyRow = document.createElement('div'); keyRow.className = 'qkey'; keyRow.innerHTML = '<i class="k0">Not started</i><i class="k1">Started</i><i class="k2">Complete</i>';
  const total = document.createElement('div'); total.className = 'total'; total.innerHTML = 'Completed: <b>' + done + '</b> of ' + list.length;
  pane.replaceChildren(Object.assign(document.createElement('h3'), {textContent: 'Quest list'}), box, keyRow, total);
 }
 function journal(id) {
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
   if (q.rewards?.length) h.push('<h4>Rewards</h4>' + q.rewards.map(x => '<p>' + esc(x) + '</p>').join(''));
  } else if (q.status === 'in_progress') {
   if (q.desc) h.push('<p><s>' + esc(q.desc) + '</s></p>');
   if (q.start) h.push('<p><s>' + esc(q.start) + '</s></p>');
   const of = q.of ?? cat?.quests?.find(c => c.id === q.id)?.of;
   if (of) h.push('<h4>Progress</h4><p>' + q.stage + ' of ' + of + ' steps done.</p>');
   if (q.objective) h.push('<h4>Now</h4><p>' + esc(q.objective) + '</p>');
  } else {
   if (q.desc) h.push('<p><s>' + esc(q.desc) + '</s></p>');
   h.push('<p class="done">QUEST COMPLETE!</p>');
   if (q.rewards?.length) h.push('<h4>Rewards</h4>' + q.rewards.map(x => '<p>' + esc(x) + '</p>').join(''));
  }
  if (!h.length) h.push('<p>No journal entry yet.</p>');
  page.innerHTML = h.join(''); qwin.hidden = false; qwin.querySelector('header button').focus({preventScroll: true});
 }
 qwin.querySelector('header button').onclick = () => {qwin.hidden = true};
 // Combat options: weapon, combat level and the auto-retaliate toggle (the
 // pre-EoC combat tab; one unarmed style until weapons and styles exist).
 let lastCombat = '';
 function combat() {
  const key = [retaliate, view?.me?.cb, view?.me?.fighting].join('|');
  if (tab !== 'combat' || key === lastCombat && pane.querySelector('.combat')) return; lastCombat = key;
  const c = document.createElement('div'); c.className = 'set combat';
  const who = document.createElement('div'); who.className = 'row'; who.innerHTML = '<span>Unarmed</span><span>Combat level: <b>' + (view?.me?.cb ?? '–') + '</b></span>';
  const style = document.createElement('p'); style.className = 'note'; style.textContent = 'Fists and whatever comes to hand. Weapons and fighting styles arrive with the equipment system.';
  const ar = document.createElement('button'); ar.className = 'ui-btn retaliate' + (retaliate ? ' on' : ''); ar.setAttribute('aria-pressed', retaliate);
  ar.innerHTML = 'Auto retaliate<br><small>' + (retaliate ? 'On' : 'Off') + '</small>';
  ar.onclick = () => {audio?.cue('click'); api.setRetaliate(!retaliate); o.onRetaliate?.(retaliate)};
  const help = document.createElement('p'); help.className = 'note'; help.textContent = retaliate ? 'When something attacks you, you turn and fight back.' : 'When something attacks you, you stand your ground and do not fight back.';
  c.append(Object.assign(document.createElement('h3'), {textContent: 'Combat options'}), who, style, ar, help);
  if (view?.me?.fighting) {const f = document.createElement('p'); f.className = 'note'; f.textContent = 'Fighting: ' + (cat?.targets?.[view.me.fighting]?.name || view.me.fighting) + '.'; c.append(f)}
  pane.replaceChildren(c);
 }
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
  canvas: $('#minimap'), compass: $('#compass svg'), onWalk: (x, z) => o.go(x, z), onNorth: () => {o.setYaw(NORTH_YAW); audio?.cue('click')}});
 let areaTimer = 0;
 const api = {
  map, menu, closeMenu, tip, tipMove, journal,
  get menuOpen() {return !ctx.hidden}, get windowOpen() {return !qwin.hidden},
  get run() {return run},
  refresh() {render(true)},
  showTab: show,
  toggleSettings() {if (tab === 'settings') show(prevTab || 'inventory'); else {prevTab = tab; show('settings')}},
  // silent: the host reported the state; nothing to send back.
  setRun(on, silent) {run = on; runOrb.classList.toggle('on', on); runOrb.setAttribute('aria-pressed', on); runOrb.title = 'Run ' + (on ? 'on' : 'off') + ' (click to toggle)'; if (!silent) o.onRun?.(on)},
  get retaliate() {return retaliate},
  setRetaliate(on) {retaliate = on; lastCombat = ''; if (tab === 'combat') combat()},
  closeWindows() {const any = !qwin.hidden || !ctx.hidden; qwin.hidden = true; closeMenu(); return any},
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
   if (j && j.hp > hpMax) hpMax = j.hp;
   if (view?.me?.hpMax) hpMax = view.me.hpMax;
   if (view?.me?.retaliate !== undefined && view.me.retaliate !== retaliate) api.setRetaliate(view.me.retaliate);
   render(false);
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
   map.update(t, dt, s);
  }
 };
 show('inventory');
 return api;
}
