// Controlled readback comparison using the playable HUD and authored scene.
// Usage: node tools/runtime-minimap.mjs <out> <sync-source.js> <async-source.js> [low-power]
import {mkdirSync, readFileSync, writeFileSync} from 'node:fs';
import {launch, open, renderer, settle} from './harness.mjs';
import {distribution} from './runtime-probe.mjs';

const [, , out, syncPath, asyncPath, gpu = 'low-power'] = process.argv;
if (!out || !syncPath || !asyncPath) throw new Error('Supply an output directory and both minimap module sources');
mkdirSync(out, {recursive: true});
const sources = {sync: readFileSync(syncPath, 'utf8'), async: readFileSync(asyncPath, 'utf8')};
const tests = [];
for (const [i, kind] of ['sync', 'async', 'async', 'sync'].entries()) {
 const browser = await launch({gpu, extra: ['--disable-gpu-vsync', '--disable-frame-rate-limit']});
 try {
  const {page, errors} = await open(browser, {
   width: 1920, height: 1080, id: process.env.ID || '0000000000000000000000000000b003',
   configure: context => context.route('**/core/ui/minimap.js', route =>
    route.fulfill({contentType: 'text/javascript', body: sources[kind]})),
  });
  const info = await renderer(page);
  await settle(page, 2500);
  const result = await page.evaluate(async () => {
   const L = window.lab, map = L.ui.map, r = L.r;
   const originalUpdate = map.update;
   const sync = r.readRenderTargetPixels.bind(r), asyncRead = r.readRenderTargetPixelsAsync.bind(r);
   const read = [], resolve = [], samples = [], misses = [];
   const offsets = [-48, -24, 0, 24, 48];
   let lastTarget, invalidate = true, syncCount = 0, asyncCount = 0;
   let lastStamp;
   const start = performance.now();
   const matchingTarget = rt => rt.width === 128 && rt.height === 128;
   const complete = ms => {resolve.push(ms); invalidate = true};
   r.readRenderTargetPixels = (...args) => {
    if (!matchingTarget(args[0])) return sync(...args);
    const before = performance.now();
    const result = sync(...args);
    syncCount++;
    lastTarget = args[0];
    const duration = performance.now() - before;
    read.push(duration);
    complete(duration);
    return result;
   };
   r.readRenderTargetPixelsAsync = (...args) => {
    if (!matchingTarget(args[0])) return asyncRead(...args);
    const before = performance.now();
    const result = asyncRead(...args);
    asyncCount++;
    lastTarget = args[0];
    read.push(performance.now() - before);
    return result.then(value => {complete(performance.now() - before); return value});
   };
   map.update = function (t, dt, state) {
    if (resolve.length >= 20) return;
    if (invalidate) {
     // Force comparable tile work while the player's actual area stays resident.
     for (const tile of map.tiles.values()) tile.epoch = -1;
     invalidate = false;
    }
    const i = resolve.length;
    const x = state.x + offsets[i % offsets.length];
    const z = state.z + offsets[Math.floor(i / offsets.length) % offsets.length];
    const before = performance.now();
    originalUpdate.call(this, t, dt, {...state, x, z});
    const duration = performance.now() - before;
    if (duration > 50) misses.push(duration);
   };
   await new Promise(done => {
    const step = now => {
     if (lastStamp !== undefined) samples.push(now - lastStamp);
     lastStamp = now;
     if (resolve.length >= 20 || performance.now() - start > 45000) done();
     else requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
   });
   const elapsedMs = performance.now() - start;
   L.freeze = true;
   if (resolve.length !== 20 || !lastTarget) throw new Error('Minimap did not finish twenty test readbacks');
   const a = new Uint8Array(128 * 128 * 4), b = new Uint8Array(a.length);
   sync(lastTarget, 0, 0, 128, 128, a);
   await asyncRead(lastTarget, 0, 0, 128, 128, b);
   let mismatch = 0;
   for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) mismatch++;
   return {read, resolve, samples, misses, syncCount, asyncCount, elapsedMs, comparedBytes: a.length, mismatch};
  });
  const row = {kind, ...info, browser: browser.version(), syncCount: result.syncCount, asyncCount: result.asyncCount,
   comparedBytes: result.comparedBytes, differingBytes: result.mismatch, elapsedMs: result.elapsedMs,
   synchronousReadCallMs: distribution(result.read), readToAvailableMs: distribution(result.resolve),
   frames: distribution(result.samples), over33: result.samples.filter(x => x > 1000 / 30).length,
   over100: result.samples.filter(x => x > 100).length, minimapFramesOver50: result.misses.length, errors};
  tests.push(row);
  writeFileSync(`${out}/minimap.json`, JSON.stringify(tests, null, 1));
  await page.screenshot({path: `${out}/${kind}-${i + 1}.png`});
  console.log(JSON.stringify(row));
  if (errors.length || result.mismatch || (kind === 'sync' ? result.syncCount !== 20 : result.asyncCount !== 20)) {
   throw new Error('Minimap parity, path selection or browser error check failed');
  }
 } finally {
  await browser.close();
 }
}
