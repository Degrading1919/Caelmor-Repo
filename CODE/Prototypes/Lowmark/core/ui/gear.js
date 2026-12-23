// Worn equipment and combat options (pre-EoC idiom, Caelmor's own words and
// art): the paper doll by body slot with Remove, the worn bonuses, wield
// requirements on hover, the stance choice with what each trains, the skill
// that takes combat quest XP, and auto-retaliate. Presentation only: every
// change is an op to the host (.work/sys/contract.md); every number shown
// comes from the host view (`gear`, `bonus`, `me`) or the catalogue (`eq`).
import {SKILL, SLOT, PACK, itemIcon} from './icons.js';

const STYLES = ['melee', 'ranged', 'magic'];
const SLOT_NAME = {main_hand: 'Main hand', off_hand: 'Off hand', head: 'Head', body: 'Body', legs: 'Legs', hands: 'Hands', feet: 'Feet', ammunition: 'Ammunition'};
// The doll, four rows of three: head and ammunition above; main hand, body and
// off hand across; legs; hands and feet below (pre-EoC arrangement without the
// cape, neck and ring slots Caelmor does not have).
const DOLL = ['', 'head', 'ammunition', 'main_hand', 'body', 'off_hand', '', 'legs', '', 'hands', 'feet', '*kept'];
const sec = t => (t / 10).toFixed(1).replace(/\.0$/, '') + ' s';
const sign = n => (n > 0 ? '+' : '') + n;

export function gear(k) {
 const {send, audio, esc} = k;
 const eqOf = id => k.cat()?.items?.[id]?.eq || null;
 const skillName = id => k.cat()?.skills?.find(s => s.id === id)?.name || id[0].toUpperCase() + id.slice(1);
 const level = id => k.view()?.skills?.find(s => s.id === id)?.level ?? 1;
 const styleSkill = style => k.cat()?.skills?.find(s => s.role === 'style' && s.style === style)?.id || style;
 // Bonus lines of one item: "+5 Melee accuracy, +10 Melee power".
 function bonusText(eq) {
  const out = [];
  for (const [key, label] of [['acc', 'accuracy'], ['pow', 'power'], ['def', 'defence']]) for (const s of STYLES) {const n = eq?.[key]?.[s]; if (n) out.push(sign(n) + ' ' + skillName(styleSkill(s)) + ' ' + label)}
  return out;
 }
 // Requirement lines, green when met and red when not.
 function reqHtml(eq) {
  return (eq?.req || []).filter(r => r?.skill).map(r => '<span class="' + (level(r.skill) >= r.level ? 'req-ok' : 'req-no') + '">Requires ' + esc(skillName(r.skill)) + ' ' + r.level + '</span>').join('<br>');
 }
 const meets = eq => (eq?.req || []).every(r => !r?.skill || level(r.skill) >= r.level);
 // The detail under a hover line for an item that can be worn.
 function detail(id) {
  const eq = eqOf(id); if (!eq) return '';
  const lines = [SLOT_NAME[eq.slot] || eq.slot, ...bonusText(eq)];
  if (eq.ticks) lines.push('Speed ' + sec(eq.ticks) + (eq.reach ? ' · reach ' + eq.reach + ' m' : ''));
  if (eq.ammo) lines.push('Fires ' + eq.ammo + 's');
  const req = reqHtml(eq);
  return '<br><span class="more">' + lines.map(esc).join('<br>') + '</span>' + (req ? '<br>' + req : '');
 }
 function worn() {
  const g = k.view()?.gear;
  return g && typeof g === 'object' && !Array.isArray(g) ? g : {};
 }
 function bonuses() {
  const b = k.view()?.bonus;
  if (b) return b;
  // An older host without `bonus`: the worn totals from the catalogue.
  const out = {accuracy: {}, power: {}, defence: {}};
  for (const s of Object.values(worn())) {const eq = eqOf(s?.id); if (!eq) continue; for (const s2 of STYLES) {out.accuracy[s2] = (out.accuracy[s2] || 0) + (eq.acc?.[s2] || 0); out.power[s2] = (out.power[s2] || 0) + (eq.pow?.[s2] || 0); out.defence[s2] = (out.defence[s2] || 0) + (eq.def?.[s2] || 0)}}
  return out;
 }
 function bonusTable() {
  const b = bonuses(), t = document.createElement('table'); t.className = 'bonus';
  const icon = s => '<th title="' + esc(skillName(styleSkill(s))) + '">' + (SKILL[styleSkill(s)] || SKILL._) + '</th>';
  const cell = n => '<td class="' + (n > 0 ? 'up' : n < 0 ? 'down' : '') + '">' + sign(n || 0) + '</td>';
  t.innerHTML = '<tr><th></th>' + STYLES.map(icon).join('') + '</tr>' +
   [['Accuracy', 'accuracy'], ['Power', 'power'], ['Defence', 'defence']].map(([l, key]) => '<tr><th>' + l + '</th>' + STYLES.map(s => cell(b[key]?.[s])).join('') + '</tr>').join('');
  return t;
 }
 let lastEq = '';
 function equipment(force, pane) {
  const v = k.view(), key = JSON.stringify([v?.gear, v?.bonus, v?.me?.speed, v?.me?.reach, v?.skills?.map(s => s.level)]);
  if (!force && key === lastEq && pane.querySelector('.gear')) return; lastEq = key;
  const slots = (k.cat()?.gear?.slots || Object.keys(SLOT_NAME)).map(x => x.replace(/ /g, '_')), w = worn();
  const g = document.createElement('div'); g.className = 'gear';
  for (const s of DOLL) {
   if (s === '*kept') {
    // The kept-on-death rule, in the doll's free corner (as the pre-EoC tab's button).
    const b = document.createElement('button'); b.className = 'slot kept-btn'; b.innerHTML = PACK; b.setAttribute('aria-label', 'Kept on death');
    b.onclick = () => {audio?.cue('click'); k.tip(null); k.keptWindow()};
    b.onpointerenter = e => k.tip(e, 'Kept on death <span class="more">· what a fall costs</span>'); b.onpointermove = k.tipMove; b.onpointerleave = () => k.tip(null);
    g.append(b); continue;
   }
   const d = document.createElement('div'); d.className = 'slot' + (s && slots.includes(s) ? '' : ' blank');
   const it = s && w[s];
   if (it?.id) {
    d.classList.add('full', 'worn'); d.append(itemIcon(it.id, k.itemName(it.id)));
    if (it.count > 1) {const n = document.createElement('span'); n.className = 'n'; n.textContent = it.count > 99999 ? Math.floor(it.count / 1000) + 'K' : it.count; d.append(n)}
    const name = k.itemName(it.id), remove = () => {send('unequip', s); audio?.cue('equip')};
    d.onclick = () => {remove(); k.tip(null)};
    d.oncontextmenu = e => {e.preventDefault(); k.menu(e.clientX, e.clientY, [{html: 'Remove <span class="c-item">' + esc(name) + '</span>', fn: remove}, {html: 'Examine <span class="c-item">' + esc(name) + '</span>', fn: () => send('examine', it.id)}])};
    d.onpointerenter = e => k.tip(e, 'Remove <span class="c-item">' + esc(name) + '</span> <span class="more">/ 1 more option</span>' + detail(it.id));
    d.onpointermove = k.tipMove; d.onpointerleave = () => k.tip(null);
   } else if (s) {
    d.innerHTML = SLOT[s] || '';
    d.onpointerenter = e => k.tip(e, '<span class="more">' + esc(SLOT_NAME[s] || s) + ': nothing worn</span>'); d.onpointermove = k.tipMove; d.onpointerleave = () => k.tip(null);
   }
   g.append(d);
  }
  const me = v?.me || {}, weapon = w.main_hand?.id;
  const foot = document.createElement('div'); foot.className = 'gfoot';
  foot.innerHTML = '<span>' + esc(weapon ? k.itemName(weapon) : 'Unarmed') + '</span><span>' + (me.speed ? 'Speed ' + sec(me.speed) : '') + (me.reach ? ' · reach ' + me.reach + ' m' : '') + '</span>';
  pane.replaceChildren(Object.assign(document.createElement('h3'), {textContent: 'Worn equipment'}), g, bonusTable(), foot);
 }
 let lastCombat = '';
 function combat(force, pane, retaliate, setRetaliate) {
  const v = k.view(), me = v?.me || {}, key = JSON.stringify([retaliate, me.cb, me.stance, me.qskill, me.style, me.speed, me.fighting, v?.gear?.main_hand]);
  if (!force && key === lastCombat && pane.querySelector('.combat')) return; lastCombat = key;
  const c = document.createElement('div'); c.className = 'set combat';
  const weapon = v?.gear?.main_hand?.id, style = me.style || eqOf(weapon)?.style || 'melee', sk = styleSkill(style);
  const who = document.createElement('div'); who.className = 'weapon';
  who.innerHTML = (SKILL[sk] || SKILL._) + '<div><b>' + esc(weapon ? k.itemName(weapon) : 'Unarmed') + '</b><small>' + esc(skillName(sk)) + (me.speed ? ' · ' + sec(me.speed) : '') + '</small></div><span>Combat<br>level <b>' + (me.cb ?? '–') + '</b></span>';
  const hostStances = (k.cat()?.combat?.stances || []).filter(s => s?.id);
  const stances = hostStances.length ? hostStances : [{id: 'focused', name: 'Focused', styleShare: 1, defenceShare: 0}, {id: 'guarded', name: 'Guarded', styleShare: .5, defenceShare: .5, defenceBonus: 4}];
  const cur = me.stance || 'focused', defName = skillName(k.cat()?.skills?.find(s => s.role === 'defence')?.id || 'defence'), vit = skillName(k.cat()?.skills?.find(s => s.role === 'vitality')?.id || 'vitality');
  const box = document.createElement('div'); box.className = 'stances'; box.setAttribute('role', 'radiogroup'); box.setAttribute('aria-label', 'Stance');
  for (const s of stances) {
   const b = document.createElement('button'); b.className = 'stance' + (s.id === cur ? ' on' : ''); b.setAttribute('role', 'radio'); b.setAttribute('aria-checked', s.id === cur);
   const trains = s.defenceShare > 0 && s.styleShare > 0 ? skillName(sk) + ' and ' + defName : s.defenceShare > 0 ? defName : skillName(sk);
   b.innerHTML = '<b>' + esc(s.name) + '</b><small>Trains ' + esc(trains) + (s.defenceBonus ? ' · +' + s.defenceBonus + ' defence' : '') + '</small>';
   b.onpointerenter = e => k.tip(e, '<b>' + esc(s.name) + '</b><br><span class="more">' + (s.styleShare >= 1 ? 'All combat XP to ' + esc(skillName(sk)) : Math.round(s.styleShare * 100) + '% to ' + esc(skillName(sk)) + ', ' + Math.round(s.defenceShare * 100) + '% to ' + esc(defName)) + '.<br>' + esc(vit) + ' grows with every hit either way.' + (s.defenceBonus ? '<br>+' + s.defenceBonus + ' to all defence while held.' : '') + '</span>');
   b.onpointermove = k.tipMove; b.onpointerleave = () => k.tip(null);
   b.onclick = () => {audio?.cue('click'); if (s.id !== cur) send('stance', s.id)};
   box.append(b);
  }
  // Combat quest XP: the player's own choice among the style skills and Defence.
  const qs = document.createElement('div'); qs.className = 'qskill';
  const choices = (k.cat()?.skills || []).filter(s => s.role ? s.role === 'style' || s.role === 'defence' : /^(melee|ranged|magic|defence)$/.test(s.id));
  const chosen = me.qskill || sk;
  qs.innerHTML = '<span title="Which skill takes the combat XP that quests give">Quest XP to</span>';
  const seg = document.createElement('div'); seg.className = 'seg';
  for (const s of choices) {
   const b = document.createElement('button'); b.innerHTML = SKILL[s.id] || SKILL._; b.title = s.name; b.setAttribute('aria-label', s.name); b.setAttribute('aria-pressed', s.id === chosen);
   b.onpointerenter = e => k.tip(e, 'Combat XP from quests goes to <b>' + esc(s.name) + '</b>' + '<br><span class="more">' + esc(vit) + ' takes its share on top.</span>'); b.onpointermove = k.tipMove; b.onpointerleave = () => k.tip(null);
   b.onclick = () => {audio?.cue('click'); if (s.id !== chosen) send('questskill', s.id)};
   seg.append(b);
  }
  qs.append(seg);
  const ar = document.createElement('button'); ar.className = 'ui-btn retaliate' + (retaliate ? ' on' : ''); ar.setAttribute('aria-pressed', retaliate);
  ar.innerHTML = 'Auto retaliate <small>' + (retaliate ? 'On' : 'Off') + '</small>';
  ar.onclick = () => {audio?.cue('click'); setRetaliate(!retaliate)};
  c.append(Object.assign(document.createElement('h3'), {textContent: 'Combat options'}), who, box, qs, ar);
  if (me.fighting) {const f = document.createElement('p'); f.className = 'note'; f.textContent = 'Fighting: ' + (k.cat()?.targets?.[me.fighting]?.name || me.fighting) + '.'; c.append(f)}
  pane.replaceChildren(c);
 }
 return {equipment, combat, detail, meets, eqOf, bonusText, skillName, styleSkill};
}
