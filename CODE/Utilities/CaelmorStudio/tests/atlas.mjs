import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, rmSync } from 'node:fs';
import { resolve } from 'node:path';
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import { createServer } from 'node:net';
import { once } from 'node:events';
import sharp from 'sharp';
import { mapPoint, worldPoint, framePoint, sector } from '../dist-server/shared/atlas.js';

const originPoint = [2342, 282];
assert.deepEqual(mapPoint([0, 0]), originPoint);
for (const coords of [[0, 0], [3456, 3072], [2680, 203], [3134, 751], [2226, 305]]) {
  assert.ok(mapPoint(worldPoint(coords)).every((point, i) => Math.abs(point - coords[i]) < 1e-8));
}
assert.ok(framePoint({ origin: [10, 20], angle: Math.PI / 2 }, [1, 2])
  .every((v, i) => Math.abs(v - [8, 21][i]) < 1e-8));
assert.equal(sector([0, 0], 3456, 3072), 'A01.SW');
assert.equal(sector([192, 192], 3456, 3072), 'A01.NE');
assert.equal(sector([3455.99, 3071.99], 3456, 3072), 'I08.NE');
assert.equal(sector([3456, 3072], 3456, 3072), undefined);

const work = resolve('.work');
mkdirSync(work, { recursive: true });
const profile = mkdtempSync(resolve(work, 'atlas-proof-'));
const evidence = resolve(work, 'atlas-screenshots');
mkdirSync(evidence, { recursive: true });
const probe = createServer().listen(0, '127.0.0.1');
await once(probe, 'listening');
const port = probe.address().port;
await new Promise(done => probe.close(done));
const url = 'http://127.0.0.1:' + port;
const studio = spawn(process.execPath, ['dist-server/server/main.js'], { env: { ...process.env,
  CAELMOR_STUDIO_PORT: String(port), CAELMOR_STUDIO_PROFILE: profile }, stdio: ['ignore', 'pipe', 'inherit'] });
let browser;
try {
  await new Promise((resolveStart, reject) => {
    studio.once('exit', code => reject(Error('Studio exited ' + code)));
    studio.stdout.on('data', data => { if (String(data).includes('Caelmor Studio at')) resolveStart(); });
  });
  const atlas = await fetch(url + '/api/atlas').then(r => r.json());
  assert.deepEqual([atlas.width, atlas.height], [3456, 3072]);
  assert.deepEqual(atlas.locations.map(l => l.id), ['brookhollow', 'greyharrow', 'whisperflow']);
  assert.equal(atlas.notices.length, 0, atlas.notices.join('; '));
  assert.equal(atlas.terrain, true);
  for (const layer of ['Characters', 'Buildings', 'Interactions', 'Enemies', 'Resources', 'Quest sites', 'Navigation', 'Collision']) {
    assert.ok(atlas.objects.some(o => o.layer === layer), 'Discovered ' + layer);
  }
  const primary = atlas.objects.find(o => o.id === 'point:whisperflow:maelin');
  assert.deepEqual(primary.world, primary.local);
  assert.deepEqual(primary.center, mapPoint(primary.world));
  assert.deepEqual(primary.runtime, [-2, -6]);
  const chest = atlas.objects.find(o => o.id === 'bank:whisperflow:landing_deposit_chest');
  assert.ok(chest.runtime && chest.catalogue === 'lowmark:banks:landing_deposit_chest');
  const brook = atlas.objects.find(o => o.id === 'world:location:brookhollow');
  assert.ok(Math.abs(brook.center[0] - 2680) < .002 && Math.abs(brook.center[1] - 183) < .002);
  const grey = atlas.objects.find(o => o.location === 'greyharrow' && o.name === 'Gatehouse');
  const edge = polygon => Math.hypot(...polygon[1].map((value, i) => value - polygon[0][i]));
  assert.ok(Math.abs(edge(grey.points) - 7.5) < 1e-9 && Math.abs(edge(grey.alternate.points) - 14.4) < 1e-9);
  assert.ok(atlas.objects.some(o => o.runtime && o.world.some((n, i) => Math.abs(n - o.runtime[i]) > .05)), 'Mask exhibits a measurable snap');
  const png = Buffer.from(await (await fetch(url + '/api/atlas/terrain')).arrayBuffer());
  const metadata = await sharp(png).metadata();
  assert.deepEqual([metadata.width, metadata.height], [433, 385]);
  const alpha = Buffer.from(await (await fetch(url + '/api/atlas/mask')).arrayBuffer());
  const { data: maskPixels, info: maskInfo } = await sharp(alpha).raw().toBuffer({ resolveWithObject: true });
  assert.equal(maskInfo.channels, 4);
  const col = Math.round((primary.runtime[0] - atlas.mask.origin[0]) / atlas.mask.cell - .5);
  const row = Math.round((primary.runtime[1] - atlas.mask.origin[1]) / atlas.mask.cell - .5);
  assert.ok(maskPixels[(row * maskInfo.width + col) * 4 + 3] > 0);
  assert.equal((await fetch(url + '/studio-atlas/locations/brookhollow/location.js')).status, 404);
  const response = await fetch(url + '/api/reindex', { method: 'POST', headers: { Origin: url, 'Content-Type': 'application/json' }, body: '{}' });
  assert.equal(response.status, 200);
  const catalogue = await response.json();
  for (const object of [primary, chest, grey, brook]) {
    assert.ok(catalogue.atlasKeys.includes(object.catalogue), object.id);
    assert.ok(catalogue.entries.some(e => e.key === object.catalogue), object.id);
  }

  browser = await chromium.launch({ channel: 'msedge', headless: true, args: ['--enable-unsafe-swiftshader', '--disable-background-networking'] });
  const context = await browser.newContext({ viewport: { width: 1500, height: 960 }, acceptDownloads: true });
  const external = [], errors = [], bad = [], urls = [];
  await context.route('**/*', route => {
    const dest = route.request().url();
    urls.push(dest);
    if (dest.startsWith(url + '/')) return route.continue();
    external.push(dest);
    return route.abort();
  });
  const page = await context.newPage();
  page.setDefaultTimeout(26000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', r => { if (r.status() >= 400) bad.push(r.url() + ' ' + r.status()); });
  page.on('console', msg => { if (msg.type() === 'error') console.log('Browser:', msg.text().slice(0, 240)); });
  await page.goto(url + '/#page=World+Atlas');
  const map = page.getByLabel('Lowmark interactive map');
  await map.waitFor();
  await page.waitForFunction(() => document.querySelector('.atlas-map svg')?.getAttribute('viewBox')?.length > 10);
  await page.getByText('72 sectors', { exact: false }).waitFor();
  await page.screenshot({ path: resolve(evidence, '01-regional-overview.png') });

  const settlement = page.getByLabel('Settlement focus');
  await settlement.selectOption('brookhollow');
  await page.getByRole('button', { name: /Flood shelter · building:brookhollow:/ }).waitFor();
  await page.screenshot({ path: resolve(evidence, '02-settlement-overview.png') });
  await settlement.selectOption('whisperflow');

  const find = page.getByRole('textbox', { name: 'Search mapped entities' });
  await find.fill('maelin');
  await page.locator('.atlas-results').getByRole('button', { name: /Maelin Rowe.*point:whisperflow:maelin$/ }).click();
  const inspector = page.getByRole('complementary', { name: 'Atlas inspector' });
  await inspector.getByRole('heading', { name: 'Maelin Rowe' }).waitFor();
  await inspector.getByText('Relationships', { exact: true }).waitFor();
  await inspector.getByText('Mask-snapped X / Z').waitFor();
  await page.screenshot({ path: resolve(evidence, '03-selected-npc.png') });
  await inspector.getByRole('button', { name: 'Open catalogue record' }).click();
  await page.getByRole('button', { name: 'Locate in World Atlas' }).click();
  await inspector.getByRole('heading', { name: 'Maelin Rowe' }).waitFor();
  await inspector.getByRole('button', { name: 'The True Line', exact: true }).first().click();
  await page.getByRole('heading', { name: 'The True Line' }).waitFor();
  await page.getByRole('button', { name: 'Locate in World Atlas' }).click();
  await inspector.getByRole('heading', { name: 'Whisperflow Landing' }).waitFor();

  await settlement.selectOption('greyharrow');
  const gate = map.getByRole('button', { name: /Gatehouse · building:greyharrow:/ });
  await gate.click({ position: { x: 7, y: 4 } });
  await inspector.getByText(/Dashed cyan on the map/).waitFor();
  await page.getByRole('button', { name: 'Zoom in', exact: true }).click();
  await page.screenshot({ path: resolve(evidence, '04-selected-building.png') });

  await page.getByRole('button', { name: 'Layers', exact: true }).click();
  await page.getByRole('checkbox', { name: 'Navigation', exact: true }).check();
  await page.getByRole('checkbox', { name: 'Collision', exact: true }).check();
  await page.getByRole('checkbox', { name: 'Quadrants', exact: true }).check();
  await settlement.selectOption('whisperflow');
  await page.screenshot({ path: resolve(evidence, '05-map-layers.png') });
  await page.getByRole('slider', { name: 'Hydrology opacity' }).fill('0.5');
  await page.getByRole('button', { name: 'Layers', exact: true }).click();
  await page.getByLabel('Map measurement').selectOption('distance');
  await map.click({ position: { x: 310, y: 200 } });
  await map.click({ position: { x: 410, y: 200 } });
  await page.getByText(/^[1-9][0-9.]* m .* 2 points$/).waitFor();
  await page.getByLabel('Map measurement').selectOption('area');
  await map.click({ position: { x: 310, y: 200 } });
  await map.click({ position: { x: 410, y: 200 } });
  await map.click({ position: { x: 410, y: 300 } });
  await page.locator('.atlas-measure').getByText(/^[1-9][0-9.]* m/).waitFor();
  await page.getByLabel('Map measurement').selectOption('off');
  const before = await map.getAttribute('viewBox');
  await map.focus(); await page.keyboard.press('ArrowRight');
  assert.notEqual(await map.getAttribute('viewBox'), before);
  await page.reload();
  await page.getByRole('button', { name: 'Layers', exact: true }).click();
  assert.equal(await page.getByRole('checkbox', { name: 'Collision', exact: true }).isChecked(), true);
  assert.equal(await page.getByRole('slider', { name: 'Hydrology opacity' }).inputValue(), '0.5');

  assert.ok(!urls.some(url => url.includes('/studio-atlas/whisperflow/')), '2D does not load 3D modules');
  await page.getByRole('button', { name: 'Landing 3D' }).click();
  const scene = page.frameLocator('iframe[title="Whisperflow Landing 3D inspection"]');
  await scene.getByText(/Scene ready/).waitFor({ timeout: 42000 }).catch(async err => {
    throw Error(bad.join(' ') + ' ' + (await scene.locator('#status').textContent()) + '\n' + err.message);
  });
  await page.screenshot({ path: resolve(evidence, '06-landing-3d.png') });
  await scene.getByLabel('Camera', { exact: true }).selectOption('overhead');
  await scene.getByRole('button', { name: 'Capture camera' }).click();
  const capture = JSON.parse(await scene.getByRole('textbox', { name: 'Camera settings' }).inputValue());
  assert.equal(capture.mode, 'overhead');
  await scene.getByRole('textbox', { name: 'Saved camera name' }).fill('Overhead proof');
  await scene.getByRole('button', { name: 'Save position' }).click();
  await scene.getByLabel('Camera', { exact: true }).selectOption('play');
  await scene.getByLabel('Saved camera positions').selectOption('Overhead proof');
  assert.equal(await scene.getByLabel('Camera', { exact: true }).inputValue(), 'overhead');
  await page.getByLabel('Camera review note').fill('Atlas deterministic camera proof.');
  await page.getByRole('button', { name: 'Save note with camera' }).click();
  await page.getByText('Personal review note saved', { exact: true }).waitFor();
  const notes = await fetch(url + '/api/notes').then(r => r.json());
  assert.ok(notes.some(n => n.entity === 'world:location:whisperflow' && n.text.includes('"mode": "overhead"')));
  await scene.getByLabel('Camera', { exact: true }).selectOption('play');
  await scene.getByRole('button', { name: 'Capture camera' }).click();
  const play = JSON.parse(await scene.getByRole('textbox', { name: 'Camera settings' }).inputValue());
  assert.ok(Math.abs(Math.hypot(...play.position.map((n, i) => n - play.target[i])) - 7.5) < 1e-6);
  await scene.getByRole('button', { name: 'Restore camera' }).click();
  await scene.getByLabel('Camera', { exact: true }).selectOption('overview');
  await scene.getByRole('button', { name: 'Inspect Tollpost shelter' }).click();
  await inspector.getByRole('heading', { name: 'Tollpost shelter' }).waitFor();
  const download = page.waitForEvent('download');
  await scene.getByRole('button', { name: 'Capture PNG' }).click();
  assert.equal((await download).suggestedFilename(), 'Whisperflow Landing.png');
  assert.deepEqual(external, []);
  assert.deepEqual(bad, []);
  assert.deepEqual(errors, []);
  console.log('World Atlas passed with ' + atlas.objects.length + ' spatial records and six offline screenshots.');
} finally {
  await browser?.close();
  if (studio.exitCode === null) {
    const stopped = once(studio, 'exit'); studio.kill(); await stopped.catch(() => {});
  }
  rmSync(profile, { recursive: true, force: true });
}
