import assert from 'node:assert/strict';
import { copyFileSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { Drafts } from '../dist-server/server/drafts.js';
import { contentPath, Editor } from '../dist-server/server/editor.js';

const workspace = resolve('.work');
mkdirSync(workspace, { recursive: true });
const fixture = mkdtempSync(resolve(workspace, 'drafts-'));
assert.equal(dirname(fixture), workspace);
const root = resolve(fixture, 'checkout');
const profile = resolve(fixture, 'profile');
const authority = resolve(root, contentPath);
const source = resolve('../../..', contentPath);
const input = { operation: 'load', entity: 'lowmark:items:crew_hatchet', field: 'examine' };
for (const path of [contentPath, 'DESIGNS/Templates & Schemas/GameplayContent.schema.json', 'CODE/Prototypes/Lowmark/tools/validate.py']) {
  mkdirSync(dirname(resolve(root, path)), { recursive: true });
  copyFileSync(resolve('../../..', path), resolve(root, path));
}
try {
  const original = readFileSync(source);
  const editor = new Editor(root, resolve(fixture, 'scratch'));
  const make = () => new Drafts(root, profile, resolve('server/publish.ps1'), editor);
  const drafts = make();
  const field = editor.execute(input);
  const name = { ...input, field: 'itemName' };
  const beforeName = editor.execute(name);
  drafts.action({ ...input, operation: 'queue', before: field.original, value: 'Verified fixture Examine text.' });
  drafts.action({ ...name, operation: 'queue', before: beforeName.original, value: 'Rehearsal crew hatchet' });
  const restarted = make();
  assert.equal(restarted.list().drafts.length, 2);
  let baseline = readFileSync(authority, 'utf8') + '\n';
  writeFileSync(authority, baseline);
  const preview = restarted.action({ operation: 'preview' });
  assert.ok(preview.externalChanges && preview.token && preview.validation.includes('0 errors'));
  const changed = baseline.replace(JSON.stringify(field.original), JSON.stringify('External edit.'));
  assert.notEqual(changed, baseline);
  writeFileSync(authority, changed);
  assert.throws(() => restarted.action({ operation: 'apply', token: preview.token, confirm: true }), /changed/);
  const clash = restarted.action({ operation: 'preview' }).changes.find(d => d.conflict);
  assert.equal(clash.current, 'External edit.');
  restarted.action({ operation: 'rebase', id: clash.id, updated: clash.updated, current: clash.current });
  baseline = changed;
  const reviewed = restarted.action({ operation: 'preview' });
  assert.ok(reviewed.token);
  assert.throws(() => restarted.action({ operation: 'apply', token: reviewed.token }), /Confirm/);
  if (process.platform === 'win32') {
    const published = restarted.action({ operation: 'apply', token: reviewed.token, confirm: true });
    assert.equal(editor.execute(input).original, 'Verified fixture Examine text.');
    assert.equal(editor.execute(name).original, 'Rehearsal crew hatchet');
    assert.equal(published.drafts.length, 0);
    const publishedBytes = readFileSync(authority, 'utf8');
    writeFileSync(authority, publishedBytes + '\n');
    assert.throws(() => restarted.action({ operation: 'undo', id: published.history[0].id }), /changed since publication/);
    writeFileSync(authority, publishedBytes);
    restarted.action({ operation: 'undo', id: published.history[0].id });
    assert.equal(readFileSync(authority, 'utf8'), baseline);
  }
  assert.deepEqual(readFileSync(source), original);
  const controls = editor.controls(input.entity);
  assert.throws(() => restarted.action({ operation: 'queue', entity: input.entity, field: 'value', before: 33, value: 2147483648 }), /wrong type/);
  assert.ok(controls.some(field => field.field === 'equipmentSlot' && field.options.includes('main_hand')));
  assert.ok(editor.controls('lowmark:quests:lowmark.main.01_true_line').some(field => field.field.startsWith('objective:')));
  assert.ok(editor.controls('lowmark:instructions:landing_onboarding').some(field => field.field.startsWith('reminder:')));
  const formation = { template: 'crew_hatchet', id: 'studio_fixture_hatchet', name: 'Rehearsal hatchet', examine: 'A disposable test definition.' };
  assert.throws(() => restarted.action({ ...formation, id: 'crew_hatchet', operation: 'previewItem' }), /already uses/);
  const create = restarted.action({ ...formation, operation: 'previewItem' });
  const creation = restarted.action({ ...formation, operation: 'queueItem', token: create.token });
  assert.equal(creation.drafts[0].field, 'draftItem');
  assert.throws(() => restarted.action({ ...formation, operation: 'previewItem' }), /already reserved/);
  const batch = restarted.action({ operation: 'preview' });
  assert.ok(batch.validation.includes('0 errors'));
  if (process.platform === 'win32') {
    const published = restarted.action({ operation: 'apply', token: batch.token, confirm: true });
    assert.equal(JSON.parse(readFileSync(authority, 'utf8')).items.find(item => item.id === formation.id).equipment.slot, 'main_hand');
    restarted.action({ operation: 'undo', id: published.history[0].id });
    assert.equal(readFileSync(authority, 'utf8'), baseline);
  }
  assert.deepEqual(readFileSync(source), original);
  console.log('Persistent drafts, field conflicts, unrelated changes, Windows publication and guarded undo verified on isolated content.');
} finally { rmSync(fixture, { recursive: true, force: true }); }
