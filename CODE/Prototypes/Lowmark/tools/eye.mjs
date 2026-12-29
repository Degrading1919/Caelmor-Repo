// Eye: a persistent in-game viewer. One browser session against a running host,
// driven by commands, so a reviewer (a person or an agent) can open the game,
// walk, turn the camera, click, right-click, hover, press keys, take screenshots
// and read the game state between steps. Requested by the Creative Director
// (12/24 playthrough: "take in-game screenshots and actually view what you're
// creating"). tools/eye-mcp.mjs exposes the same commands over MCP.
//
// Usage (a host must be running; TRIAL_RUN and LOWMARK_PORT as for the other tools):
//   TRIAL_RUN=test LOWMARK_PORT=4395 node tools/eye.mjs [commands.txt]
// Commands come from the file, or from stdin one per line, as plain words or JSON:
//   open [?query] [id=<guid>] [size=1600x900]   fresh identity unless id= (a seeded test guid)
//   goto <location|x,z|loc:u,v> [ghost]                walk there (server path); ghost = camera only
//   plate <loc|world> u,v,y,dist,yaw,pitch[,fov]  fixed review camera (as look.mjs); plate off
//   camera <yaw,pitch,zoom>                       radians, degrees (12-68), metres (3.3-12); "-" keeps one
//   click <x,y | entity id>   rightclick <...>    hover <...>
//   menu <option text>                            choose an entry of the open "Choose option" menu
//   key <Key>  type <text>  wait <ms | settle>
//   shot <name> [x,y,w,h]                         PNG to .work/eye/<name>.png (optional crop)
//   state                                         position, quest, open panel, hover text, menu, nearby things
//   eval <js expression>                          inspection only
//   quit
// Each command prints one JSON line: {ok, cmd, ...result}.
import {launch, cookie, settle, sleep, URL as BASE} from './harness.mjs';
import {mkdirSync, readFileSync, existsSync} from 'node:fs';
import {resolve} from 'node:path';
import {createInterface} from 'node:readline';
import {pathToFileURL} from 'node:url';

export const OUT = resolve('.work/eye');

export class Eye {
 constructor() {this.browser = null; this.context = null; this.page = null; this.errors = []}
 async open(args = []) {
  let query = '?auto', id = null, width = 1600, height = 900;
  for (const a of args) {
   if (a.startsWith('?')) query = a;
   else if (a.startsWith('id=')) id = a.slice(3);
   else if (a.startsWith('size=')) [width, height] = a.slice(5).split('x').map(Number);
  }
  if (!this.browser) this.browser = await launch({headless: process.env.EYE_HEADED !== '1'});
  if (this.context) await this.context.close().catch(() => {});
  this.context = await this.browser.newContext({viewport: {width, height}, deviceScaleFactor: 1});
  if (id) await this.context.addCookies([{name: 'lowmark', value: cookie(id), domain: '127.0.0.1', path: '/', httpOnly: true, sameSite: 'Strict'}]);
  this.page = await this.context.newPage(); this.errors = [];
  this.page.on('pageerror', e => this.errors.push(String(e.stack || e).slice(0, 400)));
  this.page.on('console', m => {if (m.type() === 'error') this.errors.push(m.text().slice(0, 400))});
  await this.page.goto(BASE + query, {timeout: 120000});
  const auto = /[?&](auto|review)\b/.test(query);
  // Without ?auto the title screen waits for a person: stop at window.ready.
  // Polish 7: the title form shows before window.ready is set (the app waits for the name), so
  // a title-screen open stops when the form is up.
  await this.page.waitForFunction(auto ? () => window.ready && window.lab?.live?.state?.me?.ready && window.lab.live.journal : () => window.ready || document.querySelector('.cm-login #who')?.offsetParent, null, {timeout: 180000});
  if (auto) await settle(this.page, 1500);
  return {url: BASE + query, id: id || 'fresh', size: [width, height]};
 }
 need() {if (!this.page) throw new Error('no page: run open first')}
 // A location id, or "x,z" in world metres.
 where(s) {
  const m = /^(-?[\d.]+)\s*,\s*(-?[\d.]+)$/.exec(s || '');
  if (m) return [+m[1], +m[2]];
  const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
  // loc:u,v is a point in a location's own frame (the frames layout.py and location.js use).
  const k = /^(\w+):(-?[\d.]+)\s*,\s*(-?[\d.]+)$/.exec(s || '');
  if (k) {
   const f = W.locations.find(l => l.id === k[1])?.frame; if (!f) throw new Error('unknown location ' + k[1]);
   const u = +k[2], v = +k[3], a = f.angle; return [f.origin[0] + u * Math.cos(a) - v * Math.sin(a), f.origin[1] + u * Math.sin(a) + v * Math.cos(a)];
  }
  const l = W.locations.find(l => l.id === s || l.id.startsWith(s) || l.name?.toLowerCase().startsWith(String(s).toLowerCase()));
  if (!l) throw new Error('unknown place ' + s + ' (known: ' + W.locations.map(l => l.id).join(', ') + ')');
  return l.spawn || Object.values(l.respawn || {})[0] || l.anchor;
 }
 async goto([to, mode]) {
  this.need();
  const [x, z] = this.where(to);
  if (mode === 'ghost') {
   await this.page.evaluate(([x, z]) => {const L = window.lab; L.ghost = {x, y: L.world.seat(x, z), z}; L.focus = {x, z}}, [x, z]);
   await sleep(1200); await settle(this.page, 1500);
   return {ghost: [x, z]};
  }
  await this.page.evaluate(() => {window.lab.ghost = null; window.lab.focus = null});
  await this.page.evaluate(([x, z]) => window.lab.go(x, z), [x, z]);
  const t0 = Date.now();
  await this.page.waitForFunction(([x, z]) => {const p = window.lab.live.state.me; return p && !p.moving && Math.hypot(p.x - x, p.z - z) < 3}, [x, z], {timeout: 120000, polling: 250}).catch(() => {});
  await settle(this.page, 800);
  const me = await this.page.evaluate(() => {const p = window.lab.live.state.me; return [+p.x.toFixed(2), +p.z.toFixed(2)]});
  return {asked: [x, z], at: me, arrived: Math.hypot(me[0] - x, me[1] - z) < 3, seconds: (Date.now() - t0) / 1000};
 }
 // A fixed camera plate, as tools/look.mjs: in a location's own frame (u,v) or world (loc "world").
 // plate <loc|world> u,v,y,distance,yaw,pitch[,fov]   (yaw in the location frame; "plate off" frees the camera)
 async plate([loc, s]) {
  this.need();
  if (loc === 'off') {await this.page.evaluate(() => {const L = window.lab; L.shot(null); L.focus = null}); return {plate: null}}
  const [u, v, y, d, yaw, pitch, fov = 50] = String(s).split(',').map(Number);
  let x = u, z = v, a = 0;
  if (loc !== 'world') {
   const W = JSON.parse(readFileSync('.work/world.json', 'utf8')), f = W.locations.find(l => l.id === loc)?.frame;
   if (!f) throw new Error('unknown location ' + loc);
   a = f.angle; x = f.origin[0] + u * Math.cos(a) - v * Math.sin(a); z = f.origin[1] + u * Math.sin(a) + v * Math.cos(a);
  }
  const p = [x, y, z, d, yaw - a, pitch, fov];
  await this.page.evaluate(p => {window.lab.focus = {x: p[0], z: p[2]}; window.lab.shot(p)}, p);
  await sleep(600); await settle(this.page, 1500);
  return {plate: p.map(n => +n.toFixed(3))};
 }
 async camera([s]) {
  this.need();
  const [yaw, pitch, zoom] = String(s || '').split(',').map(v => v === '-' || v === '' || v == null ? null : +v);
  const r = await this.page.evaluate(([y, p, z]) => {const L = window.lab; if (y != null) L.yaw = y; if (p != null) L.pitch = p; if (z != null) L.zoom = z; return {yaw: L.yaw, pitch: L.pitch, zoom: L.zoom}}, [yaw, pitch, zoom]);
  await sleep(400); return r;
 }
 // "x,y" in screen pixels, or an entity id (projected to the middle of its pick cylinder).
 async point(s) {
  const m = /^(\d+(?:\.\d+)?)\s*,\s*(\d+(?:\.\d+)?)$/.exec(s || '');
  if (m) return [+m[1], +m[2]];
  const p = await this.page.evaluate(id => {
   const L = window.lab, h = L.live.pickables().find(h => h.id === id || h.name?.toLowerCase() === String(id).toLowerCase());
   if (!h) return null;
   const v = new L.player.position.constructor(h.x, L.world.seat(h.x, h.z) + h.height * .55, h.z).project(L.cam);
   return [(v.x + 1) * innerWidth / 2, (1 - v.y) * innerHeight / 2];
  }, s);
  if (!p) throw new Error('no pickable ' + s + ' in view (see state.near)');
  const vp = this.page.viewportSize();
  if (!(p[0] >= 0 && p[1] >= 0 && p[0] < vp.width && p[1] < vp.height)) throw new Error(s + ' is off screen at ' + p.map(Math.round) + '; turn the camera (camera) or move');
  return p;
 }
 async click([s], button = 'left') {
  this.need();
  const [x, y] = await this.point(s);
  await this.page.mouse.move(x, y, {steps: 4}); await sleep(80);
  await this.page.mouse.down({button}); await sleep(60); await this.page.mouse.up({button}); await sleep(250);
  return {at: [Math.round(x), Math.round(y)], button};
 }
 async hover([s]) {this.need(); const [x, y] = await this.point(s); await this.page.mouse.move(x, y, {steps: 6}); await sleep(350); return {at: [Math.round(x), Math.round(y)], hover: await this.page.evaluate(() => {const h = document.querySelector('#hovertext'); return h && h.style.display !== 'none' ? h.textContent : ''})}}
 async menu(words) {
  this.need();
  const want = words.join(' ').toLowerCase();
  const ok = await this.page.evaluate(w => {const b = [...document.querySelectorAll('#ctx button')].find(b => b.textContent.toLowerCase().includes(w)); if (!b) return [...document.querySelectorAll('#ctx button')].map(b => b.textContent); b.click(); return true}, want);
  if (ok !== true) throw new Error('no menu entry "' + want + '"; menu has: ' + JSON.stringify(ok));
  await sleep(250); return {chose: want};
 }
 async key([k]) {this.need(); await this.page.keyboard.press(k); await sleep(150); return {key: k}}
 async type(words) {this.need(); await this.page.keyboard.type(words.join(' ')); return {typed: words.join(' ')}}
 async wait([w]) {this.need(); if (!w || w === 'settle') await settle(this.page, 1000); else await sleep(+w); return {waited: w || 'settle'}}
 async shot([name = 'shot-' + Date.now(), box]) {
  this.need(); mkdirSync(OUT, {recursive: true});
  const path = resolve(OUT, name.replace(/[^\w.-]/g, '_') + (name.endsWith('.png') ? '' : '.png'));
  const c = box && box.split(',').map(Number);   // optional x,y,w,h crop (zoomed detail)
  await this.page.screenshot({path, ...(c?.length === 4 ? {clip: {x: c[0], y: c[1], width: c[2], height: c[3]}} : {})});
  return {path};
 }
 async state() {
  this.need();
  const s = await this.page.evaluate(() => {
   const L = window.lab, me = L.live?.state?.me, j = L.live?.journal, v = L.live?.view;
   const sel = document.querySelector('#tabs [aria-selected="true"]'), pane = document.querySelector('#pane');
   const hov = document.querySelector('#hovertext'), ctx = document.querySelector('#ctx');
   const near = (L.live?.pickables?.() || []).map(h => ({id: h.id, name: h.name, kind: h.kind, d: me ? +Math.hypot(h.x - me.x, h.z - me.z).toFixed(1) : null, opts: h.opts.map(o => o.o), screen: (() => {const v = new L.player.position.constructor(h.x, L.world.seat(h.x, h.z) + h.height * .55, h.z).project(L.cam); const x = (v.x + 1) * innerWidth / 2, y = (1 - v.y) * innerHeight / 2; return v.z < 1 && x >= 0 && y >= 0 && x < innerWidth && y < innerHeight ? [Math.round(x), Math.round(y)] : null})()})).sort((a, b) => a.d - b.d).slice(0, 12);
   return {
    me: me ? {x: +me.x.toFixed(2), z: +me.z.toFixed(2), moving: !!me.moving, hp: v?.me?.hp, place: L.world.at(me.x, me.z)?.def?.name || null} : null,
    quest: j ? {title: j.title, stage: j.stage, status: j.status, objective: j.objective} : null,
    panel: sel && pane && !pane.hidden ? sel.dataset.tab : null,
    hover: hov && hov.style.display !== 'none' ? hov.textContent : '',
    menu: ctx && !ctx.hidden ? [...ctx.querySelectorAll('button')].map(b => b.textContent) : null,
    dialogue: document.querySelector('#talk:not([hidden]), .dialogue:not([hidden])')?.textContent?.slice(0, 300) || null,
    camera: {yaw: L.yaw, pitch: L.pitch, zoom: L.zoom},
    screen: document.body.className, near,
   };
  });
  return {...s, errors: this.errors.slice(-6)};
 }
 async eval(words) {this.need(); return {value: await this.page.evaluate(words.join(' '))}}
 async quit() {if (this.browser) await this.browser.close().catch(() => {}); this.browser = this.page = this.context = null; return {closed: true}}
 // One command: a JSON object {cmd, args} or a line of words.
 async run(line) {
  let cmd, args;
  if (typeof line === 'object') {cmd = line.cmd; args = Array.isArray(line.args) ? line.args.map(String) : line.args != null ? String(line.args).split(/\s+/) : []}
  else if (line.trim().startsWith('{')) return this.run(JSON.parse(line));
  else [cmd, ...args] = line.trim().split(/\s+/);
  if (!cmd || cmd.startsWith('#')) return null;
  const f = {open: a => this.open(a), goto: a => this.goto(a), plate: a => this.plate(a), camera: a => this.camera(a), click: a => this.click(a), rightclick: a => this.click(a, 'right'),
   hover: a => this.hover(a), menu: a => this.menu(a), key: a => this.key(a), type: a => this.type(a), wait: a => this.wait(a), shot: a => this.shot(a),
   state: () => this.state(), eval: a => this.eval(a), quit: () => this.quit()}[cmd];
  if (!f) return {ok: false, cmd, error: 'unknown command'};
  try {return {ok: true, cmd, ...await f(args)}} catch (e) {return {ok: false, cmd, error: String(e.message || e).slice(0, 500)}}
 }
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
 const eye = new Eye(), file = process.argv[2];
 const lines = file && existsSync(file) ? readFileSync(file, 'utf8').split(/\r?\n/) : null;
 if (lines) {for (const l of lines) {const r = await eye.run(l); if (r) console.log(JSON.stringify(r))} await eye.quit()}
 else {
  const rl = createInterface({input: process.stdin});
  for await (const l of rl) {const r = await eye.run(l); if (r) console.log(JSON.stringify(r)); if (r?.cmd === 'quit') break}
  await eye.quit();
 }
}
