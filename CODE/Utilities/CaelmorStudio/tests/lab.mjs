import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync } from 'node:fs';
import { resolve } from 'node:path';
import { chromium } from 'playwright-core';
import { spawn } from 'node:child_process';
import { createServer } from 'node:net';
import { once } from 'node:events';

const work = resolve('.work');
mkdirSync(work, { recursive: true });
const profile = mkdtempSync(resolve(work, 'lab-proof-'));
const probe = createServer();
probe.listen(0, '127.0.0.1');
await once(probe, 'listening');
const port = probe.address().port;
await new Promise(done => probe.close(done));
const url = 'http://127.0.0.1:' + port;
const studio = spawn(process.execPath, ['dist-server/server/main.js'], { env: { ...process.env,
  CAELMOR_STUDIO_PORT: String(port), CAELMOR_STUDIO_PROFILE: profile }, stdio: ['ignore', 'pipe', 'inherit'] });
let browser;
try {
  await new Promise((resolve, reject) => {
    studio.once('exit', code => reject(Error('Studio exited ' + code)));
    studio.stdout.on('data', chunk => { if (String(chunk).includes('Caelmor Studio at')) resolve(); });
  });
  const manifest = await fetch(url + '/api/lab').then(response => response.json());
  browser = await chromium.launch({ channel: 'msedge', headless: true, args: ['--enable-unsafe-swiftshader', '--disable-background-networking'] });
  try {
    const context = await browser.newContext({ viewport: { width: 1460, height: 980 } });
    const external = [], failures = [];
    await context.route('**/*', route => {
      const dest = route.request().url();
      if (dest.startsWith(url + '/')) return route.continue();
      external.push(dest);
      return route.abort();
    });
    const page = await context.newPage();
    page.setDefaultTimeout(18000);
    page.on('pageerror', err => failures.push(err.message));
    page.on('console', msg => { if (msg.type() === 'error') console.log('Browser:', msg.text().slice(0, 220)); });
    await page.goto(url + '/#page=Character+Lab');
    await page.getByRole('heading', { name: 'Character Lab', exact: true }).waitFor();
    await page.getByText(/triangles · .* joints/).waitFor();
    await page.getByLabel('Lab body').selectOption(manifest.bodies.find(body => body.sex === 'female' && body.available).id);
    await page.getByText(/triangles · .* joints/).waitFor();
    const fitted = manifest.bodies.some(body => body.id === 'reff5k2' && body.available);
    if (fitted) {
      await page.getByLabel('Armor set').selectOption('steel');
      await page.getByLabel('Hair', { exact: true }).selectOption({ label: 'side braid · Production geometry' });
      const sword = manifest.equipment.find(p => p.path.endsWith('/steel_sword.glb'));
      const shield = manifest.equipment.find(p => p.path.endsWith('/steel_shield.glb'));
      await page.getByLabel('Main hand', { exact: true }).selectOption(sword.path);
      await page.getByLabel('Off hand', { exact: true }).selectOption(shield.path);
      await page.locator('.publication-row details summary').click();
      try { await page.waitForFunction(() => document.querySelector('.publication-row')?.textContent?.includes('steel_shield.glb'), null, { timeout: 15000 }); }
      catch (error) {
        console.log(await page.getByRole('alert').allTextContents());
        await page.screenshot({ path: resolve(profile, 'lab-failure.png') });
        console.log(profile);
        throw error;
      }
      await page.getByText(/textures · [0-9]+ joints/).waitFor();
      await page.getByText(/The selected export/).count().then(n => assert.equal(n, 0));
      await page.getByLabel('Lab animation').selectOption('walk');
    }
    await page.getByLabel('Lab camera').selectOption('Front');
    await page.getByLabel('Lab lighting').selectOption('Landing daylight');
    await page.getByRole('button', { name: 'Play', exact: true }).click();
    await page.getByRole('button', { name: 'Pause', exact: true }).click();
    await page.getByLabel('Outfit name').fill('Proof outfit');
    await page.getByRole('button', { name: 'Save outfit' }).click();
    await page.getByText('Personal outfit saved.').waitFor();
    await page.getByLabel('Fitting review for Opus').fill('Disposable character lab review.');
    await page.getByRole('button', { name: 'Save private review' }).click();
    await page.getByText('Private fitting review saved with reproduction settings.').waitFor();
    const shot = page.waitForEvent('download');
    await page.getByRole('button', { name: 'Capture PNG' }).click();
    assert.match((await shot).suggestedFilename(), /caelmor-lab-.*-capture\.png/);
    await page.locator('.content-scroll').evaluate(el => { el.scrollTop = 0; });
    await page.screenshot({ path: resolve(profile, 'character-lab.png') });
    await page.reload();
    await page.getByLabel('Load personal outfit').selectOption('Proof outfit');
    await page.getByLabel('Lab camera').waitFor();
    assert.equal(await page.getByLabel('Lab camera').inputValue(), 'Front');
    const reviews = await fetch(url + '/api/notes').then(response => response.json());
    assert.ok(reviews.some(note => note.text.includes('Reproduction settings')));
    assert.deepEqual(external, []);
    assert.deepEqual(failures, []);
    console.log('Character Lab worked offline with ' + (fitted ? 'Opus’s fitted female rig, armor, hair, a weapon and a shield.' : 'the available female runtime body.'));
    console.log('Capture and disposable profile: ' + profile);
  } finally { await browser.close(); }
} finally {
  if (studio.exitCode === null) { const exit = once(studio, 'exit'); studio.kill(); await exit; }
}
