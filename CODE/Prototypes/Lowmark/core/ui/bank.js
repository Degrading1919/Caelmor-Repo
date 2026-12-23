// The bank window (pre-EoC idiom in Caelmor's words): one personal vault, the
// same at every bank. A grid of everything held, each stack with its count;
// left-click withdraws the chosen quantity, right-click lists Withdraw-1,
// Withdraw-5, Withdraw-X and Withdraw-All. While it is open the inventory tab
// deposits instead (left-click Deposit at the chosen quantity, right-click for
// the rest), and the footer deposits the whole bag or everything worn. A
// deposit chest only takes things in. The window opens and closes with the
// host's `v.bank`; every change is an op (.work/sys/contract.md).
import {itemIcon} from './icons.js';

const short = n => n > 9999999 ? Math.floor(n / 1e6) + 'M' : n > 99999 ? Math.floor(n / 1000) + 'K' : String(n);
export function bank(k) {
 const {root, send, audio, esc} = k;
 root.insertAdjacentHTML('beforeend', `<section id="bankwin" class="win frame" role="dialog" aria-label="Bank" hidden><header><b></b><button aria-label="Close">✕</button></header>
<div class="btop"><span class="used"></span><input type="search" placeholder="Search" aria-label="Search the bank" spellcheck="false"></div>
<div class="bgrid" role="grid"></div><p class="bnote" hidden></p>
<footer><div class="qty" role="radiogroup" aria-label="Quantity"><span>Quantity</span></div><span class="xin" hidden><input type="number" min="1" max="2147483647" value="10" aria-label="Amount"></span><div class="dep"><button class="ui-btn" data-d="*bag">Deposit inventory</button><button class="ui-btn" data-d="*worn">Deposit worn items</button></div></footer></section>`);
 const win = root.querySelector('#bankwin'), grid = win.querySelector('.bgrid'), used = win.querySelector('.used'), search = win.querySelector('.btop input'), note = win.querySelector('.bnote');
 const qtyBox = win.querySelector('.qty'), xin = win.querySelector('.xin'), xval = xin.querySelector('input');
 let qty = 1, data = null, key = '', open = false, query = '';
 const amounts = () => [...new Set([...(k.cat()?.bankRules?.withdrawAmounts || [1, 5]), 10])].sort((a, b) => a - b);
 function buildQty() {
  qtyBox.querySelectorAll('button').forEach(b => b.remove());
  for (const q of [...amounts(), 'X', 'All']) {
   const b = document.createElement('button'); b.textContent = q; b.dataset.q = q; b.setAttribute('role', 'radio');
   b.onclick = () => {audio?.cue('click'); qty = q === 'All' ? 0 : q === 'X' ? 'X' : q; mark(); if (q === 'X') xval.focus()};
   qtyBox.append(b);
  }
  mark();
 }
 function mark() {
  for (const b of qtyBox.querySelectorAll('button')) {const on = String(b.dataset.q) === (qty === 0 ? 'All' : String(qty)); b.setAttribute('aria-checked', on); b.classList.toggle('on', on)}
  xin.hidden = qty !== 'X';
 }
 // The count a left-click moves (0 = all).
 const count = () => qty === 'X' ? Math.max(1, Math.floor(+xval.value || 1)) : qty;
 const label = (verb, n) => verb + '-' + (n === 0 ? 'All' : n);
 xval.onkeydown = e => e.stopPropagation();
 search.onkeydown = e => {e.stopPropagation(); if (e.key === 'Escape') {search.value = ''; query = ''; render(true)}};
 search.oninput = () => {query = search.value.trim().toLowerCase(); render(true)};
 win.oncontextmenu = e => e.preventDefault();
 win.querySelector('header button').onclick = () => {audio?.cue('click'); close()};
 for (const b of win.querySelectorAll('.dep button')) b.onclick = () => {audio?.cue('coins'); send('deposit', b.dataset.d, 0)};
 function close() {send('closebank'); win.hidden = true; open = false; k.onChange?.()}
 function opts(id, name, verb, op) {
  const list = [...amounts(), 'X', 0].map(n => ({html: label(verb, n === 'X' ? 'X' : n) + ' <span class="c-item">' + esc(name) + '</span>', fn: () => {
   if (n === 'X') {qty = 'X'; mark(); xval.focus(); xval.select(); return}
   send(op, id, n); audio?.cue('coins');
  }}));
  list.push({html: 'Examine <span class="c-item">' + esc(name) + '</span>', fn: () => send('examine', id)});
  return list;
 }
 // Where withdrawing is possible: the catalogue's full banks by name, else a plain phrase.
 function banksText() {
  const names = (k.cat()?.banks || []).filter(b => b && b.kind !== 'deposit' && b.withdraw !== false && b.name).map(b => b.name);
  return names.length ? names.join(' or ') : 'a town bank';
 }
 function render(force) {
  const items = data?.items || [], withdraw = data?.withdraw !== false;
  const sig = JSON.stringify([items, query, withdraw]);
  if (!force && sig === key) return; key = sig;
  win.querySelector('header b').textContent = data?.name || 'Bank';
  used.textContent = (data?.used ?? items.length) + ' / ' + (data?.capacity ?? k.cat()?.bankRules?.capacity ?? 400);
  win.classList.toggle('chest', !withdraw);
  note.hidden = withdraw; note.textContent = 'A deposit chest only takes things in. Withdraw at ' + banksText() + '.';
  const cells = [];
  for (const it of items) {
   const name = k.itemName(it.id);
   if (query && !name.toLowerCase().includes(query)) continue;
   const d = document.createElement('div'); d.className = 'slot full'; d.setAttribute('role', 'gridcell');
   d.append(itemIcon(it.id, name));
   const n = document.createElement('span'); n.className = 'n'; n.textContent = short(it.count); d.append(n);
   if (withdraw) {
    d.onclick = () => {send('withdraw', it.id, count()); audio?.cue('coins'); k.tip(null)};
    d.oncontextmenu = e => {e.preventDefault(); k.menu(e.clientX, e.clientY, opts(it.id, name, 'Withdraw', 'withdraw'))};
    d.onpointerenter = e => k.tip(e, label('Withdraw', count()) + ' <span class="c-item">' + esc(name) + '</span> <span class="more">/ ' + (amounts().length + 2) + ' more options</span><br><span class="more">' + it.count.toLocaleString('en-GB') + ' held</span>');
   } else {
    d.classList.add('dim');
    d.onpointerenter = e => k.tip(e, '<span class="c-item">' + esc(name) + '</span> <span class="more">· ' + it.count.toLocaleString('en-GB') + ' held</span>');
   }
   d.onpointermove = k.tipMove; d.onpointerleave = () => k.tip(null);
   cells.push(d);
  }
  if (!cells.length) {const p = document.createElement('p'); p.className = 'empty'; p.textContent = query ? 'Nothing here matches “' + query + '”.' : 'The vault is empty. Click things in your pack to put them in.'; cells.push(p)}
  grid.replaceChildren(...cells);
 }
 buildQty();
 return {
  get open() {return open},
  // Host view: v.bank present while open and in reach.
  update(v) {
   const b = v?.bank || null;
   if (b && !open) {open = true; win.hidden = false; data = b; key = ''; buildQty(); render(true); audio?.cue('coins'); k.onChange?.(); return}
   if (!b && open) {open = false; win.hidden = true; data = null; k.tip(null); k.onChange?.(); return}
   if (b) {data = b; render(false)}
  },
  close() {if (open) {close(); return true} return false},
  // The inventory while the bank is open: deposit at the chosen quantity.
  // Read at the moment of the click or hover, so a quantity chosen after the pack was drawn applies.
  slot(id, name) {
   return {
    first: () => {send('deposit', id, count()); audio?.cue('coins')},
    get hover() {return label('Deposit', count()) + ' <span class="c-item">' + esc(name) + '</span> <span class="more">/ ' + (amounts().length + 2) + ' more options</span>'},
    get menu() {return opts(id, name, 'Deposit', 'deposit')}
   };
  }
 };
}
