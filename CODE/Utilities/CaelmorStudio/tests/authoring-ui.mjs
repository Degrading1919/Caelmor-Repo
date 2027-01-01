import assert from 'node:assert/strict';
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import { createServer } from 'node:net';
import { once } from 'node:events';

const work = resolve('.work');
mkdirSync(work, { recursive: true });
const profile = mkdtempSync(resolve(work, 'authoring-ui-'));
const root = resolve(profile, 'checkout');
const pack = '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json';
const checkout = resolve('../../..');
for (const file of [pack, 'DESIGNS/Templates & Schemas/GameplayContent.schema.json', 'CODE/Prototypes/Lowmark/tools/validate.py']) {
  mkdirSync(dirname(resolve(root, file)), { recursive: true });
  copyFileSync(resolve(checkout, file), resolve(root, file));
}
const original = readFileSync(resolve(root, pack));
const probe = createServer();
probe.listen(0, '127.0.0.1');
await once(probe, 'listening');
const port = probe.address().port;
await new Promise(done => probe.close(done));
const url = 'http://127.0.0.1:' + port;
const server = spawn(process.execPath, ['dist-server/server/main.js'], {
  env: { ...process.env, CAELMOR_REPO: root, CAELMOR_STUDIO_PORT: String(port), CAELMOR_STUDIO_PROFILE: resolve(profile, 'profile'),
    CAELMOR_STUDIO_EDIT_SCRATCH: resolve(profile, 'validation') }, stdio: ['ignore', 'pipe', 'inherit']
});
let browser;
try {
  await new Promise((done, reject) => {
    server.once('exit', code => reject(Error('Studio exited ' + code)));
    server.stdout.on('data', chunk => { if (String(chunk).includes('Caelmor Studio at')) done(); });
  });
  browser = await chromium.launch({ channel: 'msedge', headless: true, args: ['--disable-background-networking'] });
  const context = await browser.newContext({ viewport: { width: 1500, height: 1020 } });
  const external = [];
  await context.route('**/*', route => {
    if (route.request().url().startsWith(url + '/')) return route.continue();
    external.push(route.request().url()); return route.abort();
  });
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  const tab = name => page.getByRole('navigation', { name: 'Entity sections' }).getByRole('button', { name, exact: true });
  const menu = name => page.locator('.sidebar').getByRole('button', { name, exact: true });
  await page.goto(url + '/#page=Items&entity=lowmark:items:crew_hatchet');
  await tab('Edit').click();
  await page.getByLabel('Examine description', { exact: true }).fill('A disposable editorial rehearsal for Studio.');
  await page.getByLabel('Reference value', { exact: true }).fill('34');
  await page.getByRole('button', { name: 'Save form to drafts' }).click();
  await page.getByText('Drafts saved. Review their combined effect', { exact: false }).waitFor();
  await page.screenshot({ path: resolve(profile, 'structured-editing.png') });
  await menu('Pending changes').click();
  await page.getByRole('button', { name: 'Review and validate' }).click();
  await page.getByRole('heading', { name: 'Repository validation passed' }).waitFor();
  await page.screenshot({ path: resolve(profile, 'pending-changes.png') });
  await page.getByText('I reviewed these changes and am ready to update the authoritative file', { exact: true }).click();
  await page.getByRole('button', { name: 'Apply to authoritative file' }).click();
  await page.getByText('Published and reindexed.', { exact: false }).waitFor();
  const item = await fetch(url + '/api/entity?key=lowmark%3Aitems%3Acrew_hatchet').then(r => r.json());
  assert.equal(item.fields.value, 34);
  assert.equal(item.fields.examine, 'A disposable editorial rehearsal for Studio.');
  await page.getByRole('button', { name: 'Undo latest publication' }).click();
  await page.getByText('Recovery operation completed.', { exact: false }).waitFor();
  assert.deepEqual(readFileSync(resolve(root, pack)), original);

  await menu('Create item').click();
  await page.getByLabel('Existing item to duplicate').selectOption('crew_hatchet');
  await page.getByLabel('New item ID').fill('fixture_hatchet');
  await page.getByLabel('New item display name').fill('Fixture hatchet');
  await page.getByLabel('New item Examine text').fill('Disposable item creation proof.');
  await page.getByRole('button', { name: 'Validate generated item' }).click();
  await page.getByRole('heading', { name: 'Generated definition' }).waitFor();
  await page.getByRole('button', { name: 'Save item creation draft' }).click();
  await page.getByRole('heading', { name: 'Pending changes', exact: true }).waitFor();
  await page.getByRole('heading', { name: 'New item · Fixture hatchet', exact: true }).waitFor();
  assert.deepEqual(readFileSync(resolve(root, pack)), original);

  await page.goto(url + '/#page=Quests&entity=lowmark:quests:lowmark.main.01_true_line');
  await tab('Preview').click();
  await page.getByRole('button', { name: 'Player View', exact: true }).click();
  await page.locator('.preview-settings select').nth(1).selectOption('1');
  await page.getByLabel('Preview NPC').selectOption('hollis');
  await page.getByRole('button', { name: 'What does the order say?', exact: true }).click();
  assert.equal(await page.getByText(/Grain for the far-bank households/).count(), 0);
  await page.getByRole('button', { name: 'Continue', exact: true }).click();
  await page.getByText(/Grain for the far-bank households/).waitFor();
  assert.equal(await page.getByText("Marker's wrong.", { exact: true }).count(), 0);
  assert.equal(await page.getByText('Show unavailable responses', { exact: false }).count(), 0);
  await page.screenshot({ path: resolve(profile, 'player-view.png') });
  assert.deepEqual(external, []);
  assert.deepEqual(readFileSync(resolve(checkout, pack)), original);
  console.log('Structured drafts, pending UI, publication/reindex, undo, item creation and sequential Player View passed offline.');
  console.log('Captures and disposable profile: ' + profile);
} finally {
  await browser?.close();
  if (server.exitCode === null) { const exit = once(server, 'exit'); server.kill(); await exit; }
}
