// First-light check: load the client against a host, report errors and a still,
// then visit every registered location with the gameplay camera (a camera
// "ghost" at the location's respawn point; the authoritative player stays put)
// and report errors, draw calls and residency for each.
// Usage: TRIAL_RUN=test LOWMARK_PORT=4303 ID=<guid> node tools/smoke.mjs [out.jpg] [--size 1920x1080] [--towns] [--gpu-capabilities]
// QUERY='?body=glb' adds client switches (the GLB character bodies, FRAMEWORK.md Character pipeline).
import {launch, open, renderer, settle, sleep} from './harness.mjs';
import {readFileSync} from 'node:fs';
const argv = process.argv.slice(2), out = argv.find(a => !a.startsWith('--') && /\.(jpe?g|png)$/.test(a)) || '.work/smoke.jpg';
const opt = (k, d) => {const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d};
const [width, height] = opt('--size', '1600x900').split('x').map(Number), towns = argv.includes('--towns');
const browser = await launch();
try {
 const query = process.env.QUERY || '';
 const {page, errors} = await open(browser, {id: process.env.ID, width, height, live: process.env.LIVE !== '0', query});
 const capture = path => page.screenshot(path.toLowerCase().endsWith('.png') ? {path} : {path, quality: 85});
 console.log(JSON.stringify(await renderer(page)));
 await settle(page, 2500);
 await capture(out);
 const start = await page.evaluate(() => {
  const {player, r, stats, live} = window.lab;
  let skinnedMeshes = 0;
  player.traverse(o => {if (o.isSkinnedMesh && o.visible) skinnedMeshes++});
  return {stats, calls: r.info.render.calls, tris: r.info.render.triangles, me: live.state.me,
   title: live.journal?.title, importedBody: player.userData.body?.name ?? null, skinnedMeshes};
 });
 console.log(JSON.stringify(start));
 const body = new URLSearchParams(query).get('body');
 if (['glb', 'hero'].includes(body) && (!start.importedBody || !start.skinnedMeshes)) throw new Error('Requested imported body did not render');
 if (argv.includes('--gpu-capabilities')) {
  const webgpu = await page.evaluate(async () => {
   if (!navigator.gpu) return [{status: 'WebGPU unavailable in this context'}];
   const choices = [];
   for (const powerPreference of ['low-power', 'high-performance']) {
    try {
     const adapter = await navigator.gpu.requestAdapter({powerPreference});
     if (!adapter) {choices.push({powerPreference, status: 'No adapter returned'}); continue}
     const {vendor, architecture, device, description, isFallbackAdapter} = adapter.info ?? {};
     const gpu = await adapter.requestDevice();
     gpu.destroy();
     choices.push({powerPreference, vendor, architecture, device, description, isFallbackAdapter,
      adapterFeatures: [...adapter.features].sort(), status: 'Device created'});
    } catch (error) {
     choices.push({powerPreference, status: String(error)});
    }
   }
   return choices;
  });
  console.log(JSON.stringify({webgpu}));
 }
 if (towns) {
  const W = JSON.parse(readFileSync('.work/world.json', 'utf8'));
  for (const l of W.locations) {
   const [x, z] = l.spawn || Object.values(l.respawn || {})[0] || l.anchor;
   await page.evaluate(([x, z]) => {const L = window.lab; L.ghost = {x, y: L.world.seat(x, z), z}; L.focus = {x, z}}, [x, z]);
   await sleep(1500); await settle(page, 2500);
   const file = out.replace(/(\.\w+)$/, '-' + l.id + '$1');
   const stat = await page.evaluate(() => ({places: window.lab.stats.places, calls: window.lab.r.info.render.calls, tris: window.lab.r.info.render.triangles, textures: window.lab.r.info.memory.textures, geometries: window.lab.r.info.memory.geometries, programs: window.lab.r.info.programs.length}));
   if (stat.places[l.id] !== 'resident' || !stat.calls) throw new Error('Smoke view did not render resident location ' + l.id);
   await capture(file);
   console.log(l.id, file, JSON.stringify(stat));
  }
  await page.evaluate(() => {window.lab.ghost = null; window.lab.focus = null});
 }
 console.log('errors', JSON.stringify(errors.slice(0, 12), null, 1));
 if (errors.length) process.exitCode = 1;
} finally {
 await browser.close();
}
