import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync } from 'node:fs';
import { once } from 'node:events';
import { createServer } from 'node:net';
import { resolve } from 'node:path';
import { chromium } from 'playwright-core';

const work = resolve('.work');
mkdirSync(work, { recursive: true });
const profile = mkdtempSync(resolve(work, 'smoke-'));
const portFinder = createServer();
portFinder.listen(0, '127.0.0.1');
await once(portFinder, 'listening');
const port = portFinder.address().port;
await new Promise(resolve => portFinder.close(resolve));
const url = 'http://127.0.0.1:' + port;
const quest = 'lowmark:quests:lowmark.main.01_true_line';
const hatchet = 'lowmark:items:crew_hatchet';
const path = key => '/api/entity?key=' + encodeURIComponent(key);
const get = async end => {
  const res = await fetch(url + end);
  assert.equal(res.status, 200, end);
  return res.json();
};
const write = async (end, body = {}) => {
  const res = await fetch(url + end, { method: 'POST', headers: { Origin: url, 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  assert.equal(res.status, 200, end);
  return res.json();
};
let host;
async function start() {
  host = spawn(process.execPath, ['dist-server/server/main.js'], {
    env: { ...process.env, CAELMOR_STUDIO_PORT: String(port), CAELMOR_STUDIO_PROFILE: profile }, stdio: ['ignore', 'pipe', 'inherit']
  });
  await new Promise((resolve, reject) => {
    host.once('exit', code => reject(new Error('Studio stopped with exit ' + code)));
    host.stdout.on('data', buffer => { if (buffer.toString().includes('Caelmor Studio at')) resolve(); });
  });
}
async function stop() {
  if (!host || host.exitCode !== null) return;
  const exited = once(host, 'exit');
  host.kill();
  await exited;
}
let browser;
try {
  await start();
  const catalogue = await get('/api/catalogue');
  const byKey = new Map(catalogue.entries.map(entry => [entry.key, entry]));
  const includes = type => catalogue.entries.filter(entry => entry.type === type);
  assert.equal(includes('Quest').length, 3);
  assert.equal(includes('Armor set').length, 28);
  assert.equal(includes('Weapon & tool').length, 161);
  assert.ok(includes('Concept sheet').length >= 42);
  assert.equal(includes('Material master').length, 100);
  assert.equal(includes('Modeled recipe').length, 77);
  for (const q of includes('Quest')) {
    const record = await get(path(q.key));
    assert.ok(record.fields.stages.length > 4);
    for (const link of record.links) assert.ok(byKey.has(link.key), link.key);
    const docs = record.links.filter(l => l.label === 'Read authored material');
    assert.ok(docs.length > 0);
    for (const link of docs) {
      const doc = await get(path(link.key));
      const source = doc.sources[0];
      const read = await get('/api/source?' + new URLSearchParams({ path: source.path, from: String(source.from || 0), to: String(source.to || 0) }));
      assert.ok(read.markdown && read.text.length > 1000 && read.text.includes(q.name));
      if (q.name === 'The Bank Walk') assert.ok(!read.text.includes('## FK — The Flood Kitchen'));
    }
  }
  const item = await get(path(hatchet));
  assert.ok(item.incoming.some(x => x.label === 'Grants'));
  assert.ok(item.incoming.some(x => x.label === 'Requires tool'));
  const model = item.links.find(x => x.label === 'Runtime model');
  assert.ok(model);
  const modelDetails = await get(path(model.key));
  assert.ok(modelDetails.incoming.some(x => x.key === hatchet));
  assert.equal(modelDetails.status['Director approval'], 'Unrecorded');
  const glb = await fetch(url + '/api/media?path=' + encodeURIComponent(modelDetails.models[0].path));
  assert.equal(Buffer.from(await glb.arrayBuffer()).subarray(0, 4).toString(), 'glTF');
  assert.equal((await fetch(url + '/api/source?path=..%2F..%2FAGENTS.md')).status, 404);
  assert.equal((await fetch(url + '/api/notes', { method: 'POST', headers: { Origin: 'http://example.invalid', 'Content-Type': 'application/json' }, body: '{}' })).status, 403);

  browser = await chromium.launch({ channel: 'msedge', headless: true, args: ['--enable-unsafe-swiftshader', '--disable-background-networking'] });
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 }, offline: false });
  const unexpectedNetwork = [];
  await context.route('**/*', route => {
    const target = route.request().url();
    if (target.startsWith(url + '/')) return route.continue();
    unexpectedNetwork.push(target);
    return route.abort();
  });
  const page = await context.newPage();
  page.setDefaultTimeout(10000);
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  const heading = name => page.getByRole('heading', { level: 1, name, exact: true });
  const section = name => page.getByRole('navigation', { name: 'Entity sections' }).getByRole('button', { name, exact: true });
  await page.goto(url);
  await heading('The True Line').waitFor();
  await page.screenshot({ path: resolve(profile, 'quest.png') });
  await page.getByRole('button', { name: 'Pin The True Line', exact: true }).click();
  await page.getByLabel('Search within entity').fill('questPoints');
  await page.getByRole('heading', { name: 'Matching fields and references' }).waitFor();
  await page.getByRole('button', { name: 'Clear', exact: true }).click();
  await section('Timeline').click();
  await page.getByRole('button', { name: 'Expand all stages' }).click();
  await page.getByText('Talking to people', { exact: true }).first().waitFor();
  await page.screenshot({ path: resolve(profile, 'timeline.png') });
  await section('Transcript').click();
  await page.getByLabel('Quest reading NPC').selectOption({ label: 'Hollis Avery' });
  await page.getByRole('main').getByText("Maelin: Marker's wrong.", {exact: true}).count().then(n => assert.equal(n, 0));
  await page.getByRole('main').getByText("Marker's wrong.", {exact: true}).first().waitFor();
  await section('Dialogue').click();
  await page.getByText('Executable conversation record').waitFor();
  await page.locator('.quest-dialogue').getByText('What does the order say?', { exact: true }).waitFor();
  await page.getByText("Maelin: Marker's wrong.", { exact: false }).first().waitFor();
  await page.locator('.quest-dialogue').getByRole('button', { name: 'Hollis Avery', exact: true }).first().click();
  await page.getByRole('heading', { level: 1 }).filter({ hasText: /Hollis/ }).waitFor();
  await page.getByRole('button', { name: 'Back', exact: true }).click();
  await heading('The True Line').waitFor();

  const search = page.getByRole('textbox', { name: 'Global search' });
  await search.fill('crew hatchet');
  await page.getByRole('button', { name: /Crew hatchet crew_hatchet/i }).first().click();
  await heading('Crew hatchet').waitFor();
  await page.getByText(/triangles · 1 mesh/).waitFor({ timeout: 15000 });
  const canvas = page.locator('canvas[aria-label="Interactive 3D asset"]');
  await canvas.waitFor();
  await page.getByRole('combobox', { name: 'Camera view' }).selectOption('Rear');
  await page.getByRole('button', { name: 'Wireframe' }).click();
  await page.getByRole('button', { name: 'Wireframe', pressed: true }).waitFor();
  await page.getByRole('button', { name: 'Wireframe' }).click();
  await page.screenshot({ path: resolve(profile, 'hatchet.png') });

  await section('Source').click();
  await page.locator('.source-code').getByText(/crew_hatchet/).waitFor();
  await page.getByRole('button', { name: 'Add favorite' }).click();
  await section('Review').click();
  await page.getByRole('button', { name: 'New note' }).click();
  await page.getByLabel('Note type', { exact: true }).selectOption('Scoped decision');
  await page.getByLabel('Decision scope').fill('Smoke test, local disposable profile');
  await page.getByLabel('Review note').fill('Smoke note on the Crew hatchet.');
  await page.getByRole('button', { name: 'Save note' }).click();
  await page.getByText('Smoke note on the Crew hatchet.').waitFor();
  const download = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Export outstanding' }).click();
  assert.match((await download).suggestedFilename(), /^caelmor-studio-review-.*\.md$/);

  await page.getByRole('button', { name: /^Assets/ }).first().click();
  await heading('Assets').waitFor();
  await page.getByLabel('Filter by type').selectOption('Concept sheet');
  await page.locator('.gallery-tile img').first().waitFor();
  await page.waitForFunction(() => {
    const images = [...document.querySelectorAll('.gallery-tile img')].slice(0, 15);
    return images.length > 10 && images.every(image => image.complete && image.naturalWidth > 0 && image.naturalWidth <= 360);
  });
  await page.screenshot({ path: resolve(profile, 'gallery.png') });
  await page.getByRole('button', { name: 'Table view' }).click();
  await page.locator('.catalogue-table tbody tr').first().waitFor();
  await search.fill('steel greatsword');
  await page.getByRole('button', { name: /Steel greatsword steel_greatsword/i }).first().click();
  await heading('Steel greatsword').waitFor();
  await page.getByText('No binding verified', { exact: true }).waitFor();
  await page.getByText(/triangles ·/).waitFor({ timeout: 15000 });

  await page.route('**/api/media?*', route => route.request().url().includes('.glb') ? route.fulfill({ status: 404 }) : route.continue());
  await page.reload();
  await page.getByRole('button', { name: 'Unpin The True Line', exact: true }).waitFor();
  await page.getByText('This model could not be loaded.', { exact: false }).waitFor();
  await page.unroute('**/api/media?*');
  await write('/api/reindex');
  assert.equal((await get('/api/notes'))[0].entity, hatchet);
  await stop();
  await start();
  await page.reload();
  await page.getByRole('button', { name: /^Review queue/ }).first().click();
  await page.getByText('Smoke note on the Crew hatchet.').waitFor();
  assert.equal((await get('/api/notes'))[0].kind, 'Scoped decision');
  assert.deepEqual(errors, []);
  assert.deepEqual(unexpectedNetwork, []);
  console.log('Studio smoke passed with ' + catalogue.entries.length + ' records.');
  console.log('Offline Edge, 3D previews, authored dialogue, references, sources, review export, restart and missing assets checked.');
  console.log('Screenshots and disposable review profile: ' + profile);
} finally {
  await browser?.close();
  await stop();
}
