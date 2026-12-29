// Milestones, in the pre-EoC idiom and Caelmor's own words: the level-up
// message that takes over the chatbox (skill icon, new level, what it opens),
// with fireworks, a short fanfare and the Skills tab flashing; the quest
// complete scroll (quest points, XP and the rewards from content); the fallen
// window (what was kept, where the recovery pack lies, or the Landing's
// protection) and the kept-on-death rule. Presentation only: each is fed by a
// host event or view change (.work/sys/contract.md) and decides nothing.
import {PACK, EMBLEM, itemIcon, stackCount, skillIcon} from './icons.js';

const fmt = n => Number(n).toLocaleString('en-GB');
const clock = ticks => {const s = Math.max(0, Math.ceil(ticks / 10)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0')};
export function notify(k) {
 const {root, audio, esc} = k;
 root.insertAdjacentHTML('beforeend', `<section id="lvlwin" class="frame parch" role="alertdialog" aria-live="assertive" hidden><div class="ico"></div><div class="txt"><b></b><p class="say"></p><p class="new"></p><button class="more">Click here to continue</button></div></section>
<section id="scroll" class="win" role="dialog" aria-label="Quest complete" hidden><div class="roll top"></div><div class="sheet"><button class="x" aria-label="Close">✕</button><h2>Quest complete!</h2><p class="qn"></p><div class="seal">${EMBLEM}</div><h4>You are awarded</h4><ul class="aw"></ul><p class="qp"></p></div><div class="roll bot"></div></section>
<section id="fallen" class="win frame" role="alertdialog" hidden><header><b>You have fallen</b><button aria-label="Close">✕</button></header><div class="page frame parch"></div></section>
<div id="fallveil" hidden><b>You have fallen</b></div>`);
 const lw = root.querySelector('#lvlwin'), sc = root.querySelector('#scroll'), fw = root.querySelector('#fallen'), veil = root.querySelector('#fallveil');
 // ---- Level-up: one message at a time; the rest wait their turn ----
 // pt3 (blind playtest r1_106): the quest-complete scroll, a dialogue still open and a
 // level-up message all showed at once. As in pre-EoC RuneScape, each waits its turn:
 // nothing shows while someone is speaking or a cutscene plays; the quest scroll comes
 // first, then the level-ups one by one (oldschool.runescape.wiki/w/Quest_complete,
 // .../w/Level_up: the level-up message replaces the chatbox dialogue, one at a time).
 const queue = [], quests = [];
 let showing = null, until = 0, expectUntil = 0;
 const busy = () => !!k.talkOpen?.() || document.body.classList.contains('cine');
 function pump() {
  // Polish 4: a quest-complete scroll does not wait behind a topic list that reopened after
  // the last line (the finished quest's giver still "talking"): the list gives way, as in
  // RuneScape, where the scroll comes up the moment the closing dialogue ends.
  if (quests.length && sc.hidden && !showing && !document.body.classList.contains('cine')) k.yieldTalk?.();
  if (busy() || !sc.hidden || showing) return;
  if (quests.length) {showQuest(...quests.shift()); return}
  if (queue.length) nextLevel();
 }
 function nextLevel() {
  showing = queue.shift() || null;
  if (!showing) {lw.hidden = true; pump(); return}
  const s = showing;
  lw.querySelector('.ico').innerHTML = skillIcon(s.id);
  lw.querySelector('b').textContent = s.name + ' level ' + s.level;
  lw.querySelector('.say').textContent = 'Well done! You have advanced ' + (s.level === 2 ? 'your first ' : 'a ') + s.name + ' level.';
  const extra = [];
  if (s.unlocks.length) extra.push('<span class="cap">Now available</span> ' + s.unlocks.map(esc).join(' · '));
  else {
   // Polish 4 (playtest 3): "2 / 99" borrowed RuneScape's cap; Caelmor copies no caps, so the
   // message shows the way to the next level from the host's own thresholds instead.
   const v = k.view?.()?.skills?.find(x => x.id === s.id);
   if (v?.next != null && v.xp != null) extra.push('<span class="cap">Next level</span> ' + fmt(Math.max(0, v.next - v.xp)) + ' XP to go');
  }
  if (s.health) extra.push('Health now ' + s.health + '.');
  if (s.combat) extra.push('Combat level now <b>' + s.combat + '</b>.');
  lw.querySelector('.new').innerHTML = extra.join('<br>');
  lw.hidden = false; lw.classList.remove('pop'); void lw.offsetWidth; lw.classList.add('pop');
  // Polish 7 (blind playtest 6: level-up messages queued up and stood in the way): RuneScape's level-up
  // box went as soon as the player clicked on to do something else; here it gives way to any click in
  // the world (dismissLevel) and stays 5 s, 3 s while more wait behind it.
  until = performance.now() + (queue.length ? 3000 : 5000);
  audio?.cue('levelup'); k.fireworks?.();
 }
 lw.querySelector('.more').onclick = () => {audio?.cue('click'); nextLevel()};
 lw.onclick = e => {if (e.target === lw) nextLevel()};
 addEventListener('keydown', e => {if (!lw.hidden && (e.key === ' ' || e.key === 'Enter') && !k.talkOpen?.()) {e.preventDefault(); nextLevel()}});
 setInterval(() => {if (showing && performance.now() > until) nextLevel(); else pump()}, 400);
 // ---- Quest complete scroll ----
 sc.querySelector('.x').onclick = () => {audio?.cue('click'); sc.hidden = true; pump()};
 function showQuest(q, total) {
   sc.querySelector('.qn').textContent = 'You have completed ' + q.name + '.';
   const aw = [];
   if (q.qp) aw.push('<li class="big">' + q.qp + ' Quest Point' + (q.qp > 1 ? 's' : '') + '</li>');
   for (const [sk, n] of q.xp || []) aw.push('<li>' + fmt(n) + ' ' + esc(k.skillName(sk)) + ' XP</li>');
   for (const r of q.rewards || []) if (!/\bXP\b/.test(r)) aw.push('<li>' + esc(r) + '</li>');
   sc.querySelector('.aw').innerHTML = aw.join('');
   sc.querySelector('.qp').innerHTML = total != null ? 'Quest points: <b>' + total + '</b>' : '';
   sc.hidden = false; sc.classList.remove('pop'); void sc.offsetWidth; sc.classList.add('pop');
   audio?.cue('quest');
 }
 // ---- Fallen ----
 fw.querySelector('header button').onclick = () => {audio?.cue('click'); fw.hidden = true};
 function itemRow(list) {
  const row = document.createElement('div'); row.className = 'kept';
  for (const it of list) {
   const d = document.createElement('div'); d.className = 'slot full'; d.append(itemIcon(it.id, k.itemName(it.id)));
   if (it.count > 1) d.append(stackCount(it.count));
   d.title = k.itemName(it.id) + (it.count > 1 ? ' × ' + it.count : '');
   row.append(d);
  }
  return row;
 }
 return {
  get open() {return !lw.hidden || !sc.hidden || !fw.hidden},
  // Polish 6: a quest scroll is due or showing (the crossing warning waits for it).
  get pending() {return quests.length > 0 || !sc.hidden || performance.now() < expectUntil},
  expect() {expectUntil = performance.now() + 1500},
  dismissLevel() {if (showing) {showing = null; lw.hidden = true; setTimeout(pump, 600)}},
  close() {const any = !sc.hidden || !fw.hidden; sc.hidden = fw.hidden = true; if (any) setTimeout(pump, 0); return any},
  // A level gained: {id, name, level, unlocks:[text], health?, combat?}.
  level(s) {
   queue.push(s); k.flash?.(s.id);
   k.chat('Well done! Your ' + s.name + ' level is now ' + s.level + '.', 'lvl');
   if (s.combat) k.chat('Your combat level is now ' + s.combat + '.', 'lvl');
   pump();
  },
  // A combat level change with no skill level beside it this tick.
  combat(n) {
   // Told with the last level of the tick (the one that raised it), or the one showing.
   const last = queue[queue.length - 1];
   if (last) last.combat = n;
   else if (showing) {showing.combat = n; lw.querySelector('.new').insertAdjacentHTML('beforeend', '<br>Combat level now <b>' + n + '</b>.')}
   k.chat('Your combat level is now ' + n + '.', 'lvl');
  },
  // Host `qc`: {id, name, qp, xp:[[skill, amount]], rewards:[text]}; total quest points after it.
  quest(q, total) {
   quests.push([q, total]); pump();
   k.chat('Quest complete: ' + q.name + '! ' + (q.qp ? q.qp + ' quest point' + (q.qp > 1 ? 's' : '') + '.' : ''), 'quest');
  },
  // A death. d: {protected, kept:[{id,count}], lost:[{id,count}], pack:{x,z,left}|null, place, respawn}
  fallen(d) {
   audio?.cue('fallen');
   veil.hidden = false; veil.classList.remove('go'); void veil.offsetWidth; veil.classList.add('go');
   setTimeout(() => {veil.hidden = true}, 2600);
   const page = fw.querySelector('.page'); page.replaceChildren();
   const p = (html, cls) => {const e = document.createElement('p'); if (cls) e.className = cls; e.innerHTML = html; page.append(e); return e};
   const h = t => page.append(Object.assign(document.createElement('h4'), {textContent: t}));
   if (d.protected) {
    p('You wake by ' + esc(d.respawn || 'the crew fire') + '. Nothing was lost.');
    p('While you are still learning the work at Whisperflow Landing, a fall costs you nothing but the walk back.', 'soft');
    if (!d.hostSaid) k.chat('You have fallen. Nothing is lost while you learn at the Landing.', 'warn');
   } else {
    p('You wake ' + (d.respawn ? 'at ' + esc(d.respawn) : 'at the nearest safe place') + '.');
    if (d.kept?.length) {h('You kept'); page.append(itemRow(d.kept)); p('Quest items always stay with you, and so do your three most valuable things.', 'soft')}
    if (d.pack) {
     h('Your recovery pack');
     const at = document.createElement('div'); at.className = 'packline'; at.innerHTML = PACK + '<span>Everything else is in a pack where you fell' + (d.place ? ', near <b>' + esc(d.place) + '</b>' : '') + '. Only you can see it; it is marked on your minimap.</span>'; page.append(at);
     if (d.lost?.length) page.append(itemRow(d.lost));
     p('Take it back within <b>' + clock(d.pack.left ?? 9000) + '</b> of play. After that a recovery keeper at your waking place holds it for you. Nothing is ever destroyed.', 'soft');
    } else if (!d.kept?.length) p('You carried nothing that could be lost.', 'soft');
    if (!d.hostSaid) k.chat(d.pack ? 'You have fallen. Your recovery pack lies where you fell; it is marked on your minimap.' : 'You have fallen.', 'warn');
   }
   setTimeout(() => {fw.hidden = false; fw.querySelector('header button').focus({preventScroll: true})}, 900);
  },
  // The kept-on-death rule, opened from the Worn equipment tab.
  kept(protectedNow) {
   const page = fw.querySelector('.page'); fw.querySelector('header b').textContent = 'Kept on death';
   page.innerHTML = (protectedNow ? '<p class="ok">You are protected: while you learn at Whisperflow Landing, a fall costs you nothing.</p>' : '') +
    '<h4>If you fall</h4><p>You keep every quest item, your skills and your progress, and your three most valuable things (worn gear counts).</p>' +
    '<p>Everything else goes into a recovery pack where you fell. Only you can see it, and it waits for <b>15 minutes of play</b>; the time stops while you are away.</p>' +
    '<p>An unclaimed pack goes to a recovery keeper where you wake. Nothing is ever destroyed.</p>';
   fw.hidden = false;
   const restore = () => {fw.querySelector('header b').textContent = 'You have fallen'};
   fw.querySelector('header button').addEventListener('click', restore, {once: true});
  },
  // Per frame: a recovery pack's remaining time in the chat bar is drawn by the HUD.
  clock
 };
}
