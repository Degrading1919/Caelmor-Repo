// Instructions (WS4): the Tutorial-Island-style hint panel above the chatbox (a
// titled instruction, a tracker, "optional" steps naming what comes next), the
// yellow hint arrow over the thing the step names (and on a tab or an orb), the
// skip prompt, the point-of-no-return warning before a crossing and the "back on
// your feet" note after a protected fall. Data-driven: everything shown comes from
// the host view's `lessons` (Host/Lessons.cs, content `instructions`), so a later
// quest's instruction set uses the same panel. Presentation only: the host decides
// which step is current, which tabs are revealed and every crossing.
const css = `
#lesson{position:absolute;left:.6rem;bottom:10.3rem;width:min(33rem,42vw);pointer-events:auto;padding:.55rem .9rem .6rem;z-index:5;line-height:1.36}
#lesson header{display:flex;align-items:baseline;gap:.6rem;font:600 .62rem system-ui;letter-spacing:.16em;text-transform:uppercase;color:#7a5a2c}
#lesson header .skip{margin-left:auto;font:600 .64rem system-ui;letter-spacing:.06em;text-transform:none;color:#5b3d1a;background:none;border:0;border-bottom:1px dotted #5b3d1a;padding:0;cursor:pointer}
#lesson .ttl{display:block;font:700 1.08rem Georgia,serif;color:#4a1d0c;margin:.12rem 0 .18rem}
#lesson .txt{margin:0;font:.9rem/1.38 Georgia,serif;color:#2a1f13}
#lesson .track{display:flex;align-items:center;gap:.5rem;margin-top:.4rem;font:600 .72rem system-ui;color:#4a3a20}
#lesson .track i{flex:0 0 7rem;height:.42rem;border:1px solid #6d5636;background:#00000018;border-radius:2px;overflow:hidden}
#lesson .track em{display:block;height:100%;background:linear-gradient(#e7c35b,#b88a2a)}
#lesson .opt{margin:.35rem 0 0;font:italic .8rem Georgia,serif;color:#5b4326}
#lesson .bar{position:absolute;left:0;right:0;bottom:0;height:3px;background:#00000014}#lesson .bar em{display:block;height:100%;background:#a8802f}
#lesson.fell .ttl{color:#7a1f10}
#lesson.compact{width:auto;min-width:15rem;max-width:min(30rem,40vw);padding:.4rem .8rem .5rem}#lesson.compact .ttl{font-size:.95rem}
#lesson.pop{animation:lpop .45s ease-out}
@keyframes lpop{from{transform:translateY(.6rem)}}
#larrow{position:absolute;left:0;top:0;width:2.1rem;height:2.6rem;pointer-events:none;z-index:6;filter:drop-shadow(0 2px 2px #000a)}
#larrow{transform-origin:0 0}#larrow svg{width:100%;height:100%;animation:lbob .9s ease-in-out infinite}
@keyframes lbob{50%{transform:translateY(-.45rem)}}
#lmodal{z-index:9;width:min(30rem,60vw)}
#lmodal .page{padding:1rem 1.2rem}#lmodal p{margin:0 0 .9rem;line-height:1.45}
#lmodal .row{display:flex;gap:.6rem;justify-content:flex-end}
#lmodal .row .ui-btn{padding:.5rem 1rem}
#lmodal .row .no{background:linear-gradient(#5a4c3c,#3a3128);color:#f3e6c8}
#tabs button.hint{box-shadow:inset 0 0 0 2px #ffd23a;animation:lhint 1.1s steps(1,end) infinite}
@keyframes lhint{0%{filter:none}50%{filter:brightness(1.9) saturate(1.3) drop-shadow(0 0 .45rem #ffd23a);box-shadow:inset 0 0 0 2px #fff3b0,inset 0 0 1.2rem #ffd23a99}}
.orb.lhint .ball{animation:lorb 1.1s steps(1,end) infinite}
@keyframes lorb{50%{filter:brightness(1.6) drop-shadow(0 0 .5rem #ffd23a)}}
#lpoint{position:fixed;pointer-events:none;z-index:40;border:2px solid #ffd23a;border-radius:4px;box-shadow:0 0 .6rem #ffd23a,inset 0 0 .6rem #ffd23a66;animation:lpt 1.1s ease-in-out infinite}
@keyframes lpt{50%{border-color:#fff3b0;box-shadow:0 0 1.1rem #ffd23a,inset 0 0 .9rem #ffd23a99}}
#lesson.done .ttl{color:#3d6a1e}#lesson.done .ttl::before{content:'\\2714  ';color:#3d6a1e}
#lesson.done .txt{color:#6b5a40}
.lesson-hidden{display:none!important}
@media (max-width:1100px){#lesson{width:min(28rem,48vw);bottom:10.1rem}}
`;
const ARROW = '<svg viewBox="0 0 24 30"><path d="M12 29L1 15h6.5V1h9v14H23z" fill="#ffd23a" stroke="#2a1a00" stroke-width="1.6" stroke-linejoin="round"/></svg>';

export function lessons(o) {
 const {root, send, audio, esc} = o;
 const st = document.createElement('style'); st.textContent = css; document.head.append(st);
 root.insertAdjacentHTML('beforeend', `
<section id="lesson" class="frame parch" role="status" aria-live="polite" hidden><header><span class="cap"></span><button class="skip" hidden>Skip lessons</button></header><b class="ttl"></b><p class="txt"></p><div class="track" hidden><i><em></em></i><span></span></div><p class="opt" hidden></p><div class="bar"><em></em></div></section>
<div id="larrow" hidden>${ARROW}</div><div id="lpoint" hidden></div>
<section id="lmodal" class="win frame" role="alertdialog" hidden><header><b></b></header><div class="page frame parch"><p></p><div class="row"><button class="ui-btn no"></button><button class="ui-btn yes"></button></div></div></section>`);
 const $ = s => root.querySelector(s);
 const panel = $('#lesson'), arrow = $('#larrow'), modal = $('#lmodal'), point = $('#lpoint');
 let finale = 0, lastName = '', objective = null, ls = null, shownKey = '', modalFor = null, dismissedCross = null, hidden = false, covered = false;
 function modalShow(kind, p, yes, no) {
  modalFor = kind;
  modal.querySelector('header b').textContent = p.title;
  modal.querySelector('p').textContent = p.text;
  const y = modal.querySelector('.yes'), n = modal.querySelector('.no');
  y.textContent = p.confirm; n.textContent = p.cancel;
  y.onclick = () => {audio?.cue('click'); modal.hidden = true; modalFor = null; yes()};
  n.onclick = () => {audio?.cue('click'); modal.hidden = true; modalFor = null; no?.()};
  modal.hidden = false; n.focus({preventScroll: true});
 }
 panel.querySelector('.skip').onclick = () => {
  if (!ls?.skip) return;
  audio?.cue('click');
  modalShow('skip', ls.skip, () => send('lessons', '', 0));
 };
 // Polish 4: a finished step holds for a beat, ticked, with a soft bell, before the next
 // instruction replaces it (Tutorial Island moves on only once the last task visibly
 // landed; here the tick is that acknowledgement).
 let holdUntil = 0, lastStep = null;
 function render() {
  if (performance.now() < holdUntil) return;
  const fell = ls?.fell, tk = ls?.track;
  // Lessons off (WS5): a compact counter only (no text, no skip), e.g. "Moving the camp · Carried 2 / 4".
  // Polish 4: with the lessons off and no counted step, the journal's current objective
  // stands in, so a player who skipped is never left with only a flag on the map.
  const ob = !ls?.step && !tk && ls?.goal && objective ? {title: objective.title, text: objective.text} : null;
  // Polish 4: the hand-off. Tutorial Island ends with a last word on where to go next once
  // the player reaches the mainland; here a closing panel stays for a while after the crossing.
  const fin = !ls?.step && finale && performance.now() < finale ? {id: 'finale', name: lastName || 'Whisperflow Landing', title: 'Lessons complete', text: 'You have crossed the Whisperflow. The road on this bank runs to Brookhollow, and your Quest list shows where other work begins. Maelin will ferry you back to the Landing whenever you ask.', n: 0, of: 0, done: 0, fin: true} : null;
  const s = fin || ls?.step || (tk ? {id: 'track:' + tk.title, title: tk.title, text: tk.text || '', count: tk.of > 0 ? {label: tk.label, done: tk.done, of: tk.of} : null, compact: true} : ob ? {id: 'track:' + ob.title + ob.text, title: ob.title, text: ob.text, count: null, compact: true} : null);
  const id = fell ? 'fell' : s?.id || null;
  if (lastStep && id !== lastStep && lastStep !== 'fell' && !lastStep.startsWith('track:') && !panel.hidden && !hidden && !covered && ls?.teaching !== false) {
   lastStep = id; holdUntil = performance.now() + 1100;
   panel.classList.add('done'); panel.querySelector('.track').hidden = true; panel.querySelector('.opt').hidden = true;
   audio?.cue('step');
   setTimeout(() => {panel.classList.remove('done'); holdUntil = 0; shownKey = ''; render()}, 1100);
   return;
  }
  if (id) lastStep = id;
  const show = !hidden && !covered && (fell || s);
  panel.hidden = !show;
  if (!show) {shownKey = ''; return}
  const key = fell ? 'fell' : s.id + '|' + (s.count?.done ?? '') + '|' + s.text;
  if (key === shownKey) return;
  const fresh = (fell ? 'fell' : s.id) !== shownKey.split('|')[0];
  shownKey = key;
  panel.classList.toggle('fell', !!fell);
  if (fell) {
   panel.querySelector('.cap').textContent = 'Whisperflow Landing';
   panel.querySelector('.ttl').textContent = fell.title; panel.querySelector('.txt').textContent = fell.text;
   panel.querySelector('.track').hidden = true; panel.querySelector('.opt').hidden = true; panel.querySelector('.skip').hidden = true;
   panel.querySelector('.bar em').style.width = '0';
  } else {
   panel.classList.toggle('compact', !!s.compact);
   panel.querySelector('.cap').textContent = s.compact ? 'Your task' : s.fin ? s.name + ' · Complete' : s.name + ' · ' + (s.optional ? 'Optional' : 'Step ' + s.n + ' of ' + s.of);
   panel.querySelector('.ttl').textContent = s.title;
   panel.querySelector('.txt').textContent = s.text;
   const tr = panel.querySelector('.track');
   tr.hidden = !s.count;
   if (s.count) {tr.querySelector('em').style.width = (100 * s.count.done / Math.max(1, s.count.of)).toFixed(0) + '%'; tr.querySelector('span').textContent = (s.count.label || 'Done') + ' ' + s.count.done + ' / ' + s.count.of}
   const op = panel.querySelector('.opt');
   op.hidden = !(s.optional && s.next); if (s.next) op.textContent = 'You can leave this and carry on to \u201c' + s.next + '\u201d.';
   panel.querySelector('.skip').hidden = !ls.skip || s.compact;
   panel.querySelector('.txt').hidden = !s.text;
   panel.querySelector('.bar em').style.width = s.compact ? '0' : s.fin ? '100%' : (100 * s.done / Math.max(1, s.of)).toFixed(0) + '%';
  }
  if (fresh) {panel.classList.remove('pop'); void panel.offsetWidth; panel.classList.add('pop'); audio?.cue('click')}
 }
 const api = {
  get state() {return ls},
  get modalOpen() {return !modal.hidden},
  // Hide everything for a cutscene (and bring it back after).
  hide(on) {hidden = on; render(); if (on) arrow.hidden = true},
  // pt3 (r1_24): the dialogue box takes the panel's place while someone speaks, as
  // Tutorial Island's instruction box gives way to the dialogue in the chat area.
  cover(on) {if (covered !== !!on) {covered = !!on; render()}},
  // The host view: the step, the tabs the tutorial has revealed, prompts.
  update(view, j) {
   const was = ls?.step;
   ls = view?.lessons || null;
   if (was?.name) lastName = was.name;
   if (was?.id === 'cross' && ls && !ls.teaching && !ls.step) {finale = performance.now() + 16000; setTimeout(render, 16100)}
   objective = j?.objective && j.status !== 'Completed' ? {title: j.title || 'Your task', text: j.objective} : null;
   o.reveal?.(ls?.tabs || null, ls?.orbs || null, ls?.flash || null);
   render();
   // The crossing warning: shown once per ask; "Not yet" tells the host.
   api.crossCheck();
  },
  crossCheck() {
   const c = ls?.cross;
   // Polish 6 (pt5 r2_45): the quest-complete scroll comes before the point of no return.
   if (c && o.scrollPending?.()) return;
   if (c && modalFor !== 'cross' && dismissedCross !== c.id) modalShow('cross', c, () => send('cross', c.id, 1), () => {dismissedCross = c.id; send('cross', c.id, -1)});
   if (!c) {dismissedCross = null; if (modalFor === 'cross') {modal.hidden = true; modalFor = null}}
   if (ls && !ls.skip && modalFor === 'skip') {modal.hidden = true; modalFor = null}
  },
  // Per frame: the hint arrow over a thing in the world, a tab or an orb.
  frame(project, seatAt, locate, tabRect, foe, projectAny) {
   if (ls?.cross && modalFor !== 'cross') api.crossCheck();
   const a = hidden || !ls?.arrow ? null : {...ls.arrow};
   let at = null;
   // People walk about (WS3): follow the live figure when the target is one.
   const live = a?.target && locate?.(a.target);
   if (live) {a.x = live[0]; a.z = live[1]; a.h = live[2]}
   // Polish 5 (blind playtest 4, r1b_49/51/106): in a fight the arrow sat over the footing or
   // the grain, and read as pointing at a bystander. Tutorial Island's combat tutor points at
   // the rat to attack; a live creature near the arrow's place takes the arrow.
   const f = a && a.x != null && !a.tab && !a.orb && foe?.(a.x, a.z);
   if (f) {a.x = f[0]; a.z = f[1]; a.h = f[2]}
   let box = null, turn = 0;
   if (a?.tab || a?.orb) {
    const r = tabRect(a.tab ? '[data-tab=' + a.tab + ']' : '.orb.' + a.orb); if (r) at = [r.left + r.width / 2, r.top - 2];
    // Polish 6 (pt5): over the run orb the arrow sat between the two orbs; it points at the orb from its left.
    if (r && a.orb) {at = [r.left - 4, r.top + r.height / 2]; turn = -90}
    // Polish 4: once the named tab is open the arrow goes on into it, to the thing the step
    // names: the started quest in the list, or the pack slot whose item the text names
    // (Tutorial Island points at the item or interface element to use, not at an open tab).
    const open = a.tab && root.querySelector('[data-tab=' + a.tab + '][aria-selected=true]') && !root.querySelector('#pane')?.hidden;
    if (open) {
     let el = null;
     if (a.tab === 'quests' && root.querySelector('#qwin')?.hidden !== false) el = root.querySelector('#pane button.s1');
     if (a.tab === 'inventory') {
      const words = (ls?.step?.text || '').toLowerCase();
      for (const d of root.querySelectorAll('#pane .slot.full[data-name]')) {const nm = d.dataset.name, last = nm.split(' ').pop(); if (words.includes(nm) || last.length > 3 && words.includes(last)) {el = d; break}}
     }
     const er = el?.getBoundingClientRect();
     if (er?.width) {at = [er.left + er.width / 2, er.top + er.height * .3]; box = er}   // Polish 5 (r1b_69): the tip on the slot, not on the tab row above it
    }
    if (a.orb) root.querySelector('.orb.' + a.orb)?.classList.add('lhint');
   }
   // The chest lesson with the chest open: the pack slot to put in, then the stack to take
   // back out (Tutorial Island's bank lesson points at the bank interface itself).
   const bw = /^bank:/.test(a?.target || '') && root.querySelector('#bankwin');
   if (bw && !bw.hidden) {
    const el = bw.querySelector('.bgrid .slot.full') || root.querySelector('#pane .slot.full');
    const er = el?.getBoundingClientRect();
    if (er?.width) {at = [er.left + er.width / 2, er.top + er.height * .3]; box = er}
   }
   if (!a?.orb) for (const o of root.querySelectorAll('.orb.lhint')) o.classList.remove('lhint');
   point.hidden = !box;
   if (box) Object.assign(point.style, {left: box.left - 3 + 'px', top: box.top - 3 + 'px', width: box.width + 6 + 'px', height: box.height + 6 + 'px'});
   if (!box && !a?.tab && !a?.orb && a && a.x != null) {
    // Polish 5 (r1b_135/136): the tip sat 0.35 m over the pick height, which from the high
    // camera reads as over whoever stands behind; it now rests just over the head.
    at = project(a.x, seatAt(a.x, a.z) + (a.h ? a.h + .15 : 1.7), a.z);
    // Off screen or under the side panel and minimap: the minimap arrow leads instead.
    const side = tabRect('#side'), map = tabRect('#mapbox'), chat = tabRect('#chat');
    const under = r => r && at && at[0] > r.left - 20 && at[0] < r.right + 20 && at[1] > r.top - 40 && at[1] < r.bottom + 20;
    // Polish 7 (blind playtest 6: the arrow was drawn over the panels): a target on screen but under a
    // panel keeps its arrow at the panel's edge, pointing in at it (down onto the lesson panel and the
    // chat from above them, right into the side panel from its left), never on top of the panel.
    const track = root.querySelector('#ltrack'), panels = [side, map, chat, panel.hidden ? null : panel.getBoundingClientRect(), track && !track.hidden ? track.getBoundingClientRect() : null].filter(r => r && r.width);
    const hit = panels.find(r => under(r));
    if (at && hit && !(at[0] < 24 || at[1] < 48 || at[0] > innerWidth - 24 || at[1] > innerHeight - 12)) {
     if (hit.top > innerHeight * .4) {at = [Math.min(Math.max(at[0], 30), innerWidth - 30), hit.top - 44]; turn = 0}
     else {at = [hit.left - 22, Math.min(Math.max(at[1], 60), innerHeight - 20)]; turn = -90}
     if (panels.some(r => under(r))) at = null;
    }
    else if (at && (at[0] < 24 || at[1] < 48 || at[0] > innerWidth - 24 || at[1] > innerHeight - 12)) at = null;
    // Polish 6 (pt5: "The arrow shows the way" with no arrow in view): a target off screen gets the
    // arrow at the edge of the view, turned towards it, as well as the flag on the minimap.
    if (!at && projectAny) {
     const q = projectAny(a.x, seatAt(a.x, a.z) + 1, a.z), cx = innerWidth / 2, cy = innerHeight * .45;
     let dx = q[0] - cx, dy = q[1] - cy; if (q[2] > 1) {dx = -dx; dy = -dy}
     const onScreen = q[2] < 1 && q[0] > 24 && q[0] < innerWidth - 24 && q[1] > 48 && q[1] < innerHeight - 12;
     if (!onScreen && Math.hypot(dx, dy) > 1) {
      const L = Math.hypot(dx, dy), ux = dx / L, uy = dy / L, ex = innerWidth * .34, ey = innerHeight * .34;
      let k = Math.min(ex / Math.max(1e-3, Math.abs(ux)), ey / Math.max(1e-3, Math.abs(uy)));
      at = [cx + ux * k, cy + uy * k]; turn = Math.atan2(uy, ux) * 180 / Math.PI - 90;
      // Polish 7: the edge arrow slides in towards the middle until it is clear of every panel.
      for (let n = 0; n < 12 && panels.some(r => under(r)); n++) {k *= .85; at = [cx + ux * k, cy + uy * k]}
     }
    }
   }
   arrow.hidden = !at;
   // The tip stays on the point whichever way the arrow turns (the tip is the svg's bottom middle).
   if (at) arrow.style.transform = 'translate(' + at[0].toFixed(1) + 'px,' + at[1].toFixed(1) + 'px) rotate(' + turn.toFixed(0) + 'deg) translate(-1.05rem,-2.6rem)';
  },
  // Minimap marker: the step's thing in the world.
  // With the lessons off the host still sends the step's place (`goal`): the minimap flags it.
  get hint() {const a = hidden ? null : ls?.arrow || ls?.goal; return a && a.x != null ? {x: a.x, z: a.z, flag: !ls?.arrow} : null}
 };
 void esc;
 return api;
}
