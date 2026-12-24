// Shared browser harness for captures, journeys and benchmarks. Test identities
// come from `LowmarkHost.dll seed`, which plays real quests headlessly; the
// harness only signs the cookie with the run's secret.
import {chromium} from 'playwright-core';
import {readFileSync, existsSync} from 'node:fs';
import {createHmac} from 'node:crypto';

export const RUN = process.env.TRIAL_RUN || 'test';
export const PORT = process.env.LOWMARK_PORT || ({test: 4217, bench: 4218, local: 4216})[RUN];
export const URL = `http://127.0.0.1:${PORT}/`;
function guidBytes(n) {
 const h = n.match(/../g).map(x => parseInt(x, 16));
 return Buffer.from([h[3], h[2], h[1], h[0], h[5], h[4], h[7], h[6], ...h.slice(8)]);
}
export function cookie(id) {
 const secret = readFileSync(`.work/${RUN}/secret`);
 return id + '.' + createHmac('sha256', secret).update(guidBytes(id)).digest('hex').toUpperCase();
}
export async function launch({gpu = 'high-performance', headless = true, extra = []} = {}) {
 const args = ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist', `--force-${gpu}-gpu`, '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', ...extra];
 return chromium.launch({channel: 'msedge', headless, args});
}
export async function open(browser, {id, width = 1600, height = 900, query = '', live = true} = {}) {
 const context = await browser.newContext({viewport: {width, height}, deviceScaleFactor: 1});
 if (id) await context.addCookies([{name: 'lowmark', value: cookie(id), domain: '127.0.0.1', path: '/', httpOnly: true, sameSite: 'Strict'}]);
 const page = await context.newPage();
 const errors = [];
 page.on('pageerror', e => errors.push(String(e.stack || e)));
 page.on('console', m => {if (m.type() === 'error') errors.push(m.text())});
 await page.goto(URL + (query ? query + '&auto' : '?auto'), {timeout: 120000});   // ?auto: no title or creation screens
 await page.waitForFunction(live ? () => window.ready && window.lab?.live?.state?.me?.ready && window.lab.live.journal : () => window.ready, null, {timeout: 180000});
 return {context, page, errors};
}
export async function renderer(page) {
 return page.evaluate(() => {
  const gl = window.lab.r.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
  return {vendor: gl.getParameter(ext.UNMASKED_VENDOR_WEBGL), renderer: gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)};
 });
}
export async function walk(page, x, z, timeout = 300000) {
 await page.evaluate(([x, z]) => window.lab.go(x, z), [x, z]);
 await page.waitForFunction(([x, z]) => {const p = window.lab.live.state.me; return p && !p.moving && Math.hypot(p.x - x, p.z - z) < 3}, [x, z], {timeout, polling: 250});
}
// WS4/WS5: the ferry lane is shut to walking; the crossing is played with the cross op.
// Sends it (confirmed) and waits until the player has landed on the other side.
export async function cross(page, id = 'whisperflow_ferry', timeout = 120000) {
 const from = await page.evaluate(() => ({x: window.lab.live.state.me.x, z: window.lab.live.state.me.z}));
 await page.evaluate(id => window.lab.live.send('cross', id, 1, 0), id);
 await page.waitForFunction(([x, z]) => {const p = window.lab.live.state.me, v = window.lab.live.view; return p && !v?.lessons?.ferry && !document.body.classList.contains('cine') && Math.hypot(p.x - x, p.z - z) > 12}, [from.x, from.z], {timeout, polling: 250});
}
export async function settle(page, ms = 1500) {
 await page.waitForFunction(() => window.lab.res.queue.length === 0, null, {timeout: 90000, polling: 200}).catch(() => {});
 await sleep(ms);
 await page.waitForFunction(() => window.lab.res.queue.length === 0 && window.lab.places.pending.length === 0, null, {timeout: 90000, polling: 200}).catch(() => {});
}
export const sleep = ms => new Promise(r => setTimeout(r, ms));
