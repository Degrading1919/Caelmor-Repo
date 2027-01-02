import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:net';
import { resolve } from 'node:path';
import { execFileSync, spawn } from 'node:child_process';
import { once } from 'node:events';
import { chromium } from 'playwright-core';
import { binding, checkDraft } from '../dist-server/server/placement.js';
import { starterId } from '../dist-server/shared/placement.js';

const source = resolve('../../Prototypes/Lowmark/locations/whisperflow/props.js');
const sourceBefore = readFileSync(source);
const digest = data => createHash('sha256').update(data).digest('hex');
const config = binding(sourceBefore.toString('utf8'));
assert.equal(config.base.id, starterId);
assert.match(config.module, /isolateTimber\(k,/);
assert.throws(() => binding(sourceBefore.toString('utf8').replace('Spare wood', 'Other wood')), /binding changed/);
assert.ok(checkDraft([config.base, config.base]).some(d => /Duplicate/.test(d.message)));
assert.ok(checkDraft([{ ...config.base, asset: 'wrong' }]).some(d => d.severity === 'Error'));
const work = resolve('.work');
mkdirSync(work, { recursive: true });
const screenshots = resolve(work, 'world-placement-screenshots');
mkdirSync(screenshots, { recursive: true });
const profile = mkdtempSync(resolve(work, 'world-placement-proof-'));
const probe = createServer().listen(0, '127.0.0.1');
await once(probe, 'listening');
const port = probe.address().port;
await new Promise(done => probe.close(done));
const origin = 'http://127.0.0.1:' + port;
const studio = spawn(process.execPath, ['dist-server/server/main.js'], { env: { ...process.env, CAELMOR_STUDIO_PORT: String(port),
  CAELMOR_STUDIO_PROFILE: profile }, stdio: ['ignore', 'pipe', 'inherit'] });
const api = async (path = '', data) => fetch(origin + '/api/world-placement' + path, data && {
  method: 'POST', headers: { 'Content-Type': 'application/json', Origin: origin }, body: JSON.stringify(data)
});
let browser;
try {
  await new Promise((resolveStart, reject) => {
    studio.once('exit', code => reject(Error('Studio exited ' + code)));
    studio.stdout.on('data', chunk => { if (String(chunk).includes('Caelmor Studio at')) resolveStart(); });
  });
  const base = await (await api()).json();
  assert.equal(base.revision.length, 64);
  assert.deepEqual(base.state.placements[0], config.base);
  const notAllowed = await api('', { operation: 'apply', revision: base.revision, sourceRevision: base.state.sourceRevision });
  assert.equal(notAllowed.status, 400);
  const stale = await api('', { operation: 'save', revision: 'stale', sourceRevision: base.state.sourceRevision, placements: base.state.placements });
  assert.equal(stale.status, 409);
  const staleFixture = await api('', { operation: 'apply', confirm: true, revision: base.revision,
    sourceRevision: base.state.sourceRevision, fixtureRevision: 'old isolated source' });
  assert.equal(staleFixture.status, 409);
  if (process.env.CAELMOR_VERIFY_HOST_PLACEMENT === '1') {
    const hostResponse = await api('/host');
    assert.equal(hostResponse.status, 200, await hostResponse.clone().text());
    const report = await hostResponse.json();
    assert.ok(report.records.length > 50);
    const maelin = report.records.find(r => r.id === 'point:whisperflow:maelin');
    assert.equal(maelin.kind, 'spawn-anchor');
    assert.deepEqual(maelin.hostXZ, [-2, -6]);
    assert.ok(!report.records.some(r => r.id === starterId));
    console.log('Installed host resolved ' + report.records.length + ' static target, spawn and bank anchors.');
  }
  browser = await chromium.launch({ channel: 'msedge', headless: true, args: ['--enable-unsafe-swiftshader', '--disable-background-networking'] });
  const context = await browser.newContext({ viewport: { width: 1550, height: 990 } });
  const external = [], errors = [];
  await context.route('**/*', route => {
    const dest = route.request().url();
    if (dest.startsWith(origin + '/')) return route.continue();
    external.push(dest); return route.abort();
  });
  const page = await context.newPage();
  page.setDefaultTimeout(23000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('console', message => { if (message.type() === 'error') console.log('Browser:', message.text().slice(0, 300)); });
  await page.goto(origin + '/#page=World+Atlas');
  await page.getByRole('button', { name: 'Edit Landing' }).click();
  await page.getByRole('button', { name: 'Immersive view' }).click();
  const editor = page.frameLocator('iframe[title="Whisperflow placement editor"]');
  await editor.getByRole('heading', { name: 'Placeable assets' }).waitFor({ timeout: 42000 }).catch(async error => {
    throw Error((await editor.locator('#status').textContent()) + '\n' + error.message);
  });
  await editor.locator('#view canvas[data-frame-ready]').waitFor();
  await page.screenshot({ path: resolve(screenshots, '01-integrated-asset-browser.png') });
  const canvas = editor.locator('#view canvas');
  const box = await canvas.boundingBox();
  assert.ok(box);
  const x = box.x + box.width / 2, y = box.y + box.height / 2;
  // The positive X gizmo projects right from the pivot in the deterministic focus plate.
  const picks = [[38, 27], [33, 31], [25, 35], [15, 42], [27, 51], [12, 47], [-30, 56]];
  let manipulated = false;
  for (const [dx, dy] of picks) {
    await page.mouse.move(x + dx, y + dy);
    await page.mouse.down(); await page.mouse.move(x + dx + 72, y + dy - 28, { steps: 7 }); await page.mouse.up();
    const current = Number(await editor.getByLabel('Placement X', { exact: true }).inputValue());
    if (Math.abs(current - config.base.transform.x) > .05) { manipulated = true; break; }
    await editor.getByRole('button', { name: 'Focus · F' }).click();
  }
  assert.ok(manipulated, 'Expected a real visual translation through the gizmo');
  await editor.getByRole('button', { name: 'Focus · F' }).click();
  await editor.getByRole('button', { name: 'Yaw · R' }).click();
  const beforeYaw = Number(await editor.getByLabel('Placement yaw').inputValue());
  let visualYaw = beforeYaw;
  for (const [dx, dy, sx, sy] of [[0, 74, 46, -15], [26, 69, -47, -18], [-37, 62, 51, -20], [57, 56, -50, 12]]) {
    await page.mouse.move(x + dx, y + dy);
    await page.mouse.down();
    await page.mouse.move(x + dx + sx, y + dy + sy, { steps: 8 });
    await page.mouse.up();
    visualYaw = Number(await editor.getByLabel('Placement yaw').inputValue());
    if (Math.abs(visualYaw - beforeYaw) > .5) break;
    await editor.getByRole('button', { name: 'Focus · F' }).click();
  }
  assert.ok(Math.abs(visualYaw - beforeYaw) > .5, 'Expected a real visual yaw rotation');
  await page.screenshot({ path: resolve(screenshots, '02-visual-transform-and-ghost.png') });
  await editor.getByLabel('Placement yaw').fill('75');
  await editor.getByRole('button', { name: 'Set transform' }).click();
  await editor.getByRole('button', { name: 'Undo', exact: true }).click();
  assert.ok(Math.abs(Number(await editor.getByLabel('Placement yaw').inputValue()) - visualYaw) < .01);
  await editor.getByRole('button', { name: 'Redo', exact: true }).click();
  await editor.getByRole('button', { name: 'Focus · F' }).click();
  await editor.getByRole('button', { name: 'Lock', exact: true }).click();
  assert.equal(await editor.getByLabel('Placement X', { exact: true }).isDisabled(), true);
  await editor.getByRole('button', { name: 'Unlock', exact: true }).click();
  for (const name of ['Oak barrel', 'Wooden crate', 'Grain sack']) {
    await editor.getByRole('button', { name: 'Place ' + name, exact: true }).click();
    await page.mouse.move(x - 85, y + 62);
    await page.mouse.click(x - 85, y + 62);
  }
  await editor.getByRole('button', { name: 'Save placement draft' }).click();
  await editor.getByText('Draft saved locally.').waitFor();
  const saved = await (await api()).json();
  assert.deepEqual(new Set(saved.state.placements.map(p => p.asset)), new Set(['camp-timber', 'barrel', 'crate', 'sack']));
  const proposed = saved.state.placements.find(p => p.id === starterId).transform;
  assert.equal(proposed.yaw, 75);
  assert.notEqual(proposed.x, config.base.transform.x);
  const revision = saved.revision;
  assert.deepEqual(JSON.parse(readFileSync(resolve(profile, 'world-placement/draft.json'), 'utf8')), saved.state);
  if (process.env.CAELMOR_VERIFY_HOST_PLACEMENT === '1') {
    const check = 'import json,sys,jsonschema; s=json.load(open(sys.argv[1], encoding="utf-8-sig")); jsonschema.Draft202012Validator.check_schema(s); jsonschema.validate(json.load(sys.stdin),s)';
    execFileSync(process.platform === 'win32' ? 'py' : 'python3', ['-c', check, resolve('server/placement-fixture.schema.json')], {
      input: JSON.stringify(saved.state), windowsHide: true
    });
  }
  await page.reload();
  await page.getByRole('button', { name: 'Edit Landing' }).click();
  await editor.getByRole('heading', { name: 'Placeable assets' }).waitFor();
  assert.equal((await (await api()).json()).revision, revision);
  await editor.getByRole('button', { name: 'Review isolated apply' }).click();
  await editor.getByLabel('Confirm isolated operation').check();
  await editor.getByRole('button', { name: 'Apply & rebuild fixture' }).click();
  const rebuilt = page.frameLocator('iframe[title="Rebuilt Landing fixture"]');
  const proof = rebuilt.locator('#status[data-world-transform]');
  await proof.waitFor();
  const actual = JSON.parse(await proof.getAttribute('data-world-transform'));
  assert.equal(actual.position[0], proposed.x);
  assert.equal(actual.position[2], proposed.z);
  assert.ok(Math.abs(actual.yaw - proposed.yaw * Math.PI / 180) < 1e-9);
  await page.screenshot({ path: resolve(screenshots, '03-rebuilt-fixture.png') });
  await page.getByRole('button', { name: 'Return to draft' }).click();
  await editor.getByRole('button', { name: 'Review isolated apply' }).click();
  await editor.getByLabel('Confirm isolated operation').check();
  await editor.getByRole('button', { name: 'Restore fixture baseline' }).click();
  await proof.waitFor();
  const restored = JSON.parse(await proof.getAttribute('data-world-transform'));
  assert.equal(restored.position[0], config.base.transform.x);
  assert.equal(restored.position[2], config.base.transform.z);
  assert.ok(Math.abs(restored.yaw - config.base.transform.yaw * Math.PI / 180) < 1e-9);
  await page.screenshot({ path: resolve(screenshots, '04-restored-fixture.png') });
  assert.equal(digest(readFileSync(source)), digest(sourceBefore));
  writeFileSync(resolve(screenshots, 'placement-proof.json'), JSON.stringify({
    original: config.base.transform, visualYaw, proposed, rebuilt: actual, restored, sourceUnchanged: true
  }, null, 2));
  assert.deepEqual(external, []);
  assert.deepEqual(errors, []);
  console.log('Placement visual transform, three new shared props, persistent draft, isolated rebuild, and restoration passed offline.');
} finally {
  await browser?.close();
  if (studio.exitCode === null && studio.pid) { const stopped = once(studio, 'exit'); studio.kill(); await stopped; }
  rmSync(profile, { recursive: true, force: true });
}
