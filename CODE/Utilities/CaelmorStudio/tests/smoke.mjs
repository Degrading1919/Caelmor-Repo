import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { once } from 'node:events';
import { createServer } from 'node:net';
import { resolve } from 'node:path';
import { chromium } from 'playwright-core';
import { hostOracle } from './host-fixture.mjs';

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
    env: { ...process.env, CAELMOR_STUDIO_PORT: String(port), CAELMOR_STUDIO_PROFILE: profile,
      CAELMOR_STUDIO_EDIT_SCRATCH: resolve(profile, 'editing') }, stdio: ['ignore', 'pipe', 'inherit']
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
  await section('Preview').click();
  await page.locator('.preview-settings select').nth(1).selectOption('1');
  await page.getByLabel('Preview NPC').selectOption('hollis');
  await page.getByRole('button', { name: 'What does the order say?', exact: true }).click();
  await page.getByLabel('Preview NPC').selectOption('maelin');
  await page.getByRole('button', { name: "Why won't you cross?", exact: true }).click();
  await page.getByLabel('Preview NPC').selectOption('hollis');
  await page.getByRole('button', { name: 'So how do we settle this?', exact: true }).click();
  await page.getByText(/Current stage.*Examine the new marker post/).waitFor();
  await page.screenshot({ path: resolve(profile, 'conversation-preview.png') });
  await page.getByRole('button', { name: 'Previous choice', exact: true }).click();
  await page.getByRole('button', { name: 'So how do we settle this?', exact: true }).waitFor();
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
  await section('Edit').click();
  await page.getByRole('button', { name: 'Single field and patch', exact: true }).click();
  await page.getByRole('button', { name: 'Edit field' }).click();
  const proposed = 'The Crew hatchet carries a bright edge. Studio rehearsal.';
  await page.getByLabel('Proposed value').fill(proposed);
  await page.getByRole('button', { name: 'Validate and preview diff' }).click();
  await page.getByRole('heading', { name: 'Validated change' }).waitFor();
  await page.screenshot({ path: resolve(profile, 'editing.png') });
  await page.getByRole('button', { name: 'Create rehearsal copy' }).click();
  await page.getByText('Disposable rehearsal', { exact: true }).waitFor();
  await page.getByRole('button', { name: 'Validate and preview diff' }).click();
  await page.getByRole('button', { name: 'Save rehearsal', exact: true }).click();
  await page.getByText('Rehearsal saved and reread.', { exact: false }).waitFor();
  await page.getByRole('button', { name: 'Undo rehearsal save', exact: true }).click();
  await page.getByLabel('Original value').waitFor();
  const input = { entity: hatchet, field: 'examine', value: proposed };
  const original = await write('/api/edit', { ...input, operation: 'load' });
  const deny = await fetch(url + '/api/edit', { method: 'POST', headers: { Origin: url, 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...input, operation: 'save', revision: original.revision }) });
  assert.equal(deny.status, 403);
  const malformed = await fetch(url + '/api/edit', { method: 'POST', headers: { Origin: url, 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...input, operation: 'preview', revision: original.revision, value: '' }) });
  assert.equal(malformed.status, 400);
  const fixture = await write('/api/edit', { ...input, operation: 'rehearse', revision: original.revision });
  const authoring = { ...input, rehearsal: fixture.rehearsal, revision: fixture.revision };
  const rehearsalPath = resolve('../../..', fixture.rehearsalPath);
  const baseline = readFileSync(rehearsalPath);
  const preview = await write('/api/edit', { ...authoring, operation: 'preview' });
  assert.match(preview.patch, /Studio rehearsal/);
  writeFileSync(rehearsalPath, Buffer.concat([baseline, Buffer.from('\n')]));
  const changed = await fetch(url + '/api/edit', { method: 'POST', headers: { Origin: url, 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...authoring, operation: 'save', confirmed: preview.confirmed }) });
  assert.equal(changed.status, 409);
  writeFileSync(rehearsalPath, baseline);
  const saved = await write('/api/edit', { ...authoring, operation: 'save', confirmed: preview.confirmed });
  assert.equal(saved.original, proposed);
  if (process.env.CAELMOR_PROOF_RUNTIME === '1') {
    const runtime = await hostOracle(browser, profile, rehearsalPath);
    assert.equal(runtime.items.crew_hatchet.ex, proposed);
    console.log('Normal Lowmark loader and client catalogue received the rehearsal description.');
  }
  const recovered = await write('/api/edit', { ...authoring, operation: 'undo', revision: saved.revision });
  assert.equal(recovered.original, original.original);
  assert.deepEqual(readFileSync(rehearsalPath), baseline);
  assert.equal((await write('/api/edit', { ...input, operation: 'load' })).revision, original.revision);
  for (const [entity, field, change] of [
    [hatchet, 'itemName', text => text + ' (rehearsal)'],
    [quest, 'questDescription', text => text + ' Rehearsal description.'],
    ['lowmark:actions:hear_order', 'dialogueText', text => text.replace('Grain for', 'Cargo for')],
    ['lowmark:actions:hear_order', 'responseLabel', text => text.replace('order', 'dispatch order')]
  ]) {
    const fieldInput = { entity, field };
    const initial = await write('/api/edit', { ...fieldInput, operation: 'load' });
    const next = await write('/api/edit', { ...fieldInput, operation: 'preview', revision: initial.revision, value: change(initial.original) });
    assert.match(next.validator, /0 errors/);
    assert.ok(next.patch.includes('LowmarkGameplay.json'));
  }
  const phrase = { entity: 'lowmark:actions:hear_order', field: 'dialogueText' };
  const phraseStart = await write('/api/edit', { ...phrase, operation: 'load' });
  const prefixChanged = await fetch(url + '/api/edit', { method: 'POST', headers: { Origin: url, 'Content-Type': 'application/json' },
    body: JSON.stringify({ ...phrase, operation: 'preview', revision: phraseStart.revision, value: phraseStart.original.replace('Hollis:', 'Wynn:') }) });
  assert.equal(prefixChanged.status, 400);
  await page.getByRole('button', { name: 'Add favorite' }).click();
  await section('Review').click();
  await page.getByRole('button', { name: 'New note' }).click();
  await page.getByLabel('Note type', { exact: true }).selectOption('Scoped decision');
  await page.getByLabel('Note status', { exact: true }).selectOption('Approved');
  await page.getByLabel('Review area', { exact: true }).selectOption('Runtime integration');
  await page.getByLabel('Intended recipient', { exact: true }).selectOption('Opus');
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
  await search.fill('steel greatsword');
  await page.getByRole('checkbox', { name: 'Select Steel greatsword for comparison', exact: true }).check();
  await search.fill('iron sword');
  await page.getByRole('checkbox', { name: 'Select Iron sword for comparison', exact: true }).check();
  await page.getByRole('button', { name: 'Compare selected (2)', exact: true }).click();
  await heading('Asset comparison').waitFor();
  await page.locator('.comparison-slot').nth(1).getByText(/triangles ·/).waitFor({ timeout: 15000 });
  const otherCanvas = page.locator('.comparison-slot').nth(1).locator('canvas');
  await page.locator('.comparison-slot').nth(1).locator('canvas[data-camera-pose]').waitFor();
  const priorCamera = await otherCanvas.getAttribute('data-camera-pose');
  await page.locator('.comparison-slot').first().getByRole('combobox', { name: 'Camera view' }).selectOption('Rear');
  await page.waitForFunction(prior => {
    const updated = document.querySelectorAll('.comparison-slot canvas')[1]?.getAttribute('data-camera-pose');
    return !!updated && updated !== prior;
  }, priorCamera);
  await page.getByRole('combobox', { name: 'Comparison view for Steel greatsword' }).selectOption('Concept');
  await page.getByRole('button', { name: 'Zoom image in' }).click();
  await page.getByText(/triangles ·/).waitFor({ timeout: 15000 });
  await page.screenshot({ path: resolve(profile, 'asset-comparison.png') });
  await page.getByRole('tab', { name: 'Steel greatsword', exact: true }).click();
  await heading('Steel greatsword').waitFor();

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
  assert.equal((await get('/api/notes'))[0].status, 'Approved');
  assert.equal((await get('/api/notes'))[0].dimension, 'Runtime integration');
  assert.equal((await get('/api/notes'))[0].revisionState, 'Current');
  await page.getByLabel('Review recipient filter').selectOption('Sol');
  await page.getByText('No review notes match this filter.').waitFor();
  await page.getByLabel('Review recipient filter').selectOption('Opus');
  await page.getByText('Smoke note on the Crew hatchet.').waitFor();
  const baselineResult = await write('/api/review-changes');
  assert.ok(baselineResult.baseline);
  assert.deepEqual((await get('/api/review-changes')).modified, []);
  assert.deepEqual(errors, []);
  assert.deepEqual(unexpectedNetwork, []);
  console.log('Studio smoke passed with ' + catalogue.entries.length + ' records.');
  console.log('Offline Edge, 3D previews, authored dialogue, references, sources, review export, restart and missing assets checked.');
  console.log('Screenshots and disposable review profile: ' + profile);
} finally {
  await browser?.close();
  await stop();
}
