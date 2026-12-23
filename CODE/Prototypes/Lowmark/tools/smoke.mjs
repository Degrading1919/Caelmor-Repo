// First-light check: load the client against a host, report errors and a still.
import {launch, open, renderer, settle} from './harness.mjs';
const out = process.argv[2] || '.work/smoke.jpg';
const browser = await launch();
const {page, errors} = await open(browser, {live: process.env.LIVE !== '0'}).catch(async e => {console.log('open failed', String(e)); return {page: null, errors: []}});
if (page) {
 console.log(JSON.stringify(await renderer(page)));
 await settle(page, 2500);
 await page.screenshot({path: out, quality: 85});
 console.log(JSON.stringify(await page.evaluate(() => ({stats: window.lab.stats, calls: window.lab.r.info.render.calls, tris: window.lab.r.info.render.triangles, me: window.lab.live.state.me, title: window.lab.live.journal?.title}))));
}
console.log('errors', JSON.stringify(errors.slice(0, 12), null, 1));
await browser.close();
