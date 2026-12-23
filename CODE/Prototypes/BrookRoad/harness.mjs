// Shared browser harness for captures, journeys and benchmarks against the
// local test host (port 4207). Test identities come from `BrookRoad.dll seed`,
// which plays the real quests headlessly; the harness only signs the cookie.
import {chromium} from 'playwright-core';
import {readFileSync} from 'node:fs';
import {createHmac} from 'node:crypto';

export const URL = 'http://127.0.0.1:4207/';
// Guid.ToByteArray order: first three groups little-endian, remainder as written.
function guidBytes(n) {
 const h = n.match(/../g).map(x => parseInt(x, 16));
 return Buffer.from([h[3], h[2], h[1], h[0], h[5], h[4], h[7], h[6], ...h.slice(8)]);
}
export function cookie(id) {
 const secret = readFileSync('.work/test/secret');
 return id + '.' + createHmac('sha256', secret).update(guidBytes(id)).digest('hex').toUpperCase();
}
export async function launch({gpu = 'high-performance', headless = true, extra = []} = {}) {
 const args = ['--enable-gpu', '--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-unsafe-webgpu', `--force-${gpu}-gpu`, '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', ...extra];
 return chromium.launch({channel: 'msedge', headless, args});
}
export async function open(browser, {id, width = 1600, height = 900, query = ''} = {}) {
 const context = await browser.newContext({viewport: {width, height}, deviceScaleFactor: 1});
 if (id) await context.addCookies([{name: 'brookroad', value: cookie(id), domain: '127.0.0.1', path: '/', httpOnly: true, sameSite: 'Strict'}]);
 const page = await context.newPage();
 const errors = [];
 page.on('pageerror', e => errors.push(String(e)));
 page.on('console', m => {if (m.type() === 'error') errors.push(m.text())});
 await page.goto(URL + query);
 await page.waitForFunction(() => window.ready && window.lab?.live?.state?.packet, null, {timeout: 120000});
 return {context, page, errors};
}
export async function renderer(page) {
 return page.evaluate(() => {
  const gl = window.lab.r.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
  return {vendor: gl.getParameter(ext.UNMASKED_VENDOR_WEBGL), renderer: gl.getParameter(ext.UNMASKED_RENDERER_WEBGL)};
 });
}
// Walk with the real intent sender and wait until the server reports arrival.
export async function walk(page, x, z, timeout = 240000) {
 await page.evaluate(([x, z]) => window.lab.go(x, z), [x, z]);
 await page.waitForFunction(([x, z]) => {const p = window.lab.live.state.packet; return p && !p.moving && Math.hypot(p.x - x, p.z - z) < 3}, [x, z], {timeout, polling: 250});
}
export const sleep = ms => new Promise(r => setTimeout(r, ms));
