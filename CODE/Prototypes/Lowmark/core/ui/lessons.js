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
#lesson.compact{width:auto;min-width:15rem;padding:.4rem .8rem .5rem}#lesson.compact .ttl{font-size:.95rem}
#lesson.pop{animation:lpop .45s ease-out}
@keyframes lpop{from{transform:translateY(.6rem);opacity:.2}}
#larrow{position:absolute;left:0;top:0;width:2.1rem;height:2.6rem;margin:-2.6rem 0 0 -1.05rem;pointer-events:none;z-index:6;filter:drop-shadow(0 2px 2px #000a)}
#larrow svg{width:100%;height:100%;animation:lbob .9s ease-in-out infinite}
@keyframes lbob{50%{transform:translateY(-.45rem)}}
#lmodal{z-index:9;width:min(30rem,60vw)}
#lmodal .page{padding:1rem 1.2rem}#lmodal p{margin:0 0 .9rem;line-height:1.45}
#lmodal .row{display:flex;gap:.6rem;justify-content:flex-end}
#lmodal .row .ui-btn{padding:.5rem 1rem}
#lmodal .row .no{background:linear-gradient(#5a4c3c,#3a3128);color:#f3e6c8}
#tabs button.hint{box-shadow:inset 0 0 0 2px #ffd23a}
.lesson-hidden{display:none!important}
@media (max-width:1100px){#lesson{width:min(28rem,48vw);bottom:10.1rem}}
`;
const ARROW = '<svg viewBox="0 0 24 30"><path d="M12 29L1 15h6.5V1h9v14H23z" fill="#ffd23a" stroke="#2a1a00" stroke-width="1.6" stroke-linejoin="round"/></svg>';

export function lessons(o) {
 const {root, send, audio, esc} = o;
 const st = document.createElement('style'); st.textContent = css; document.head.append(st);
 root.insertAdjacentHTML('beforeend', `
<section id="lesson" class="frame parch" role="status" aria-live="polite" hidden><header><span class="cap"></span><button class="skip" hidden>Skip lessons</button></header><b class="ttl"></b><p class="txt"></p><div class="track" hidden><i><em></em></i><span></span></div><p class="opt" hidden></p><div class="bar"><em></em></div></section>
<div id="larrow" hidden>${ARROW}</div>
<section id="lmodal" class="win frame" role="alertdialog" hidden><header><b></b></header><div class="page frame parch"><p></p><div class="row"><button class="ui-btn no"></button><button class="ui-btn yes"></button></div></div></section>`);
 const $ = s => root.querySelector(s);
 const panel = $('#lesson'), arrow = $('#larrow'), modal = $('#lmodal');
 let ls = null, shownKey = '', modalFor = null, dismissedCross = null, hidden = false, covered = false;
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
 function render() {
  const fell = ls?.fell, tk = ls?.track;
  // Lessons off (WS5): a compact counter only (no text, no skip), e.g. "Moving the camp · Carried 2 / 4".
  const s = ls?.step || (tk ? {id: 'track:' + tk.title, title: tk.title, text: tk.text || '', count: tk.of > 0 ? {label: tk.label, done: tk.done, of: tk.of} : null, compact: true} : null);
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
   panel.querySelector('.cap').textContent = s.compact ? 'Your task' : s.name + ' · ' + (s.optional ? 'Optional' : 'Step ' + s.n + ' of ' + s.of);
   panel.querySelector('.ttl').textContent = s.title;
   panel.querySelector('.txt').textContent = s.text;
   const tr = panel.querySelector('.track');
   tr.hidden = !s.count;
   if (s.count) {tr.querySelector('em').style.width = (100 * s.count.done / Math.max(1, s.count.of)).toFixed(0) + '%'; tr.querySelector('span').textContent = (s.count.label || 'Done') + ' ' + s.count.done + ' / ' + s.count.of}
   const op = panel.querySelector('.opt');
   op.hidden = !(s.optional && s.next); if (s.next) op.textContent = 'You can leave this and carry on to \u201c' + s.next + '\u201d.';
   panel.querySelector('.skip').hidden = !ls.skip || s.compact;
   panel.querySelector('.txt').hidden = !s.text;
   panel.querySelector('.bar em').style.width = s.compact ? '0' : (100 * s.done / Math.max(1, s.of)).toFixed(0) + '%';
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
  update(view) {
   ls = view?.lessons || null;
   o.reveal?.(ls?.tabs || null, ls?.orbs || null, ls?.flash || null);
   render();
   // The crossing warning: shown once per ask; "Not yet" tells the host.
   const c = ls?.cross;
   if (c && modalFor !== 'cross' && dismissedCross !== c.id) modalShow('cross', c, () => send('cross', c.id, 1), () => {dismissedCross = c.id; send('cross', c.id, -1)});
   if (!c) {dismissedCross = null; if (modalFor === 'cross') {modal.hidden = true; modalFor = null}}
   if (ls && !ls.skip && modalFor === 'skip') {modal.hidden = true; modalFor = null}
  },
  // Per frame: the hint arrow over a thing in the world, a tab or an orb.
  frame(project, seatAt, locate, tabRect) {
   const a = hidden ? null : ls?.arrow;
   let at = null;
   // People walk about (WS3): follow the live figure when the target is one.
   const live = a?.target && locate?.(a.target);
   if (live) {a.x = live[0]; a.z = live[1]; a.h = live[2]}
   if (a?.tab || a?.orb) {const r = tabRect(a.tab ? '[data-tab=' + a.tab + ']' : '.orb.' + a.orb); if (r) at = [r.left + r.width / 2, r.top - 2]}
   else if (a && a.x != null) {
    at = project(a.x, seatAt(a.x, a.z) + (a.h ? a.h + .35 : 2.2), a.z);
    // Off screen or under the side panel and minimap: the minimap arrow leads instead.
    const side = tabRect('#side'), map = tabRect('#mapbox'), chat = tabRect('#chat');
    const under = r => r && at && at[0] > r.left - 20 && at[0] < r.right + 20 && at[1] > r.top - 40 && at[1] < r.bottom + 20;
    if (at && (at[0] < 24 || at[1] < 48 || at[0] > innerWidth - 24 || at[1] > innerHeight - 12 || under(side) || under(map) || under(chat) || under(panel.getBoundingClientRect()))) at = null;
   }
   arrow.hidden = !at;
   if (at) arrow.style.transform = 'translate(' + at[0].toFixed(1) + 'px,' + at[1].toFixed(1) + 'px)';
  },
  // Minimap marker: the step's thing in the world.
  // With the lessons off the host still sends the step's place (`goal`): the minimap flags it.
  get hint() {const a = hidden ? null : ls?.arrow || ls?.goal; return a && a.x != null ? {x: a.x, z: a.z, flag: !ls?.arrow} : null}
 };
 void esc;
 return api;
}
