import assert from 'node:assert/strict';
import { mkdirSync, mkdtempSync, readFileSync, writeFileSync, rmSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createServer } from 'node:net';
import { buildCatalogue } from '../dist-server/server/catalogue.js';
import { canonical } from '../dist-server/server/revisions.js';

assert.equal(canonical({ y: 3, x: [1, 2] }), canonical({ x: [1, 2], y: 3 }));
const work = resolve('.work');
mkdirSync(work, { recursive: true });
const fixture = mkdtempSync(resolve(work, 'revisions-'));
assert.equal(dirname(fixture), work);
try {
  const relative = '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json';
  const path = resolve(fixture, relative);
  const glbPath = 'CODE/Prototypes/Lowmark/kit/items/crew_hatchet.glb';
  const localGlb = resolve(fixture, glbPath);
  const glb = readFileSync(resolve('../../../', glbPath));
  mkdirSync(dirname(localGlb), { recursive: true });
  writeFileSync(localGlb, glb);
  const source = JSON.parse(readFileSync(resolve('../../../', relative), 'utf8'));
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, JSON.stringify(source));
  const before = buildCatalogue(fixture);
  const hatchet = 'lowmark:items:crew_hatchet';
  const quest = 'lowmark:quests:lowmark.main.01_true_line';
  const initial = before.revision(before.get(hatchet));
  const questBaseline = before.revision(before.get(quest));
  const modelKey = before.get(hatchet).links.find(l => l.label === 'Runtime model').key;
  const geometryRevision = before.revision(before.get(modelKey), 'Geometry');
  const textureRevision = before.revision(before.get(modelKey), 'Texture');
  writeFileSync(path, JSON.stringify(source, null, 4) + '\n');
  const formatting = buildCatalogue(fixture);
  assert.equal(formatting.revision(formatting.get(hatchet)), initial);
  source.items.find(i => i.id === 'crew_hatchet').examine = 'Disposable verification only.';
  writeFileSync(path, JSON.stringify(source));
  const changed = buildCatalogue(fixture);
  assert.notEqual(changed.revision(changed.get(hatchet)), initial);
  assert.equal(changed.revision(changed.get(quest)), questBaseline);
  assert.equal(changed.revision(changed.get(hatchet), 'Runtime integration'), before.revision(before.get(hatchet), 'Runtime integration'));
  const jsonBytes = glb.readUInt32LE(12);
  const asset = JSON.parse(glb.toString('utf8', 20, 20 + jsonBytes));
  asset.materials[0].pbrMetallicRoughness = { ...asset.materials[0].pbrMetallicRoughness, baseColorFactor: [0.5, 0.5, 0.5, 1] };
  const painted = Buffer.from(JSON.stringify(asset));
  const padded = Buffer.alloc(Math.ceil(painted.length / 4) * 4, 32);
  painted.copy(padded);
  const rewritten = Buffer.concat([glb.subarray(0, 20), padded, glb.subarray(20 + jsonBytes)]);
  rewritten.writeUInt32LE(rewritten.length, 8);
  rewritten.writeUInt32LE(padded.length, 12);
  writeFileSync(localGlb, rewritten);
  const repaint = buildCatalogue(fixture);
  assert.equal(repaint.revision(repaint.get(modelKey), 'Geometry'), geometryRevision);
  assert.notEqual(repaint.revision(repaint.get(modelKey), 'Texture'), textureRevision);
  const oldItem = source.items.pop();
  source.items.push({ ...oldItem, id: 'test_discovery', name: 'Disposable discovery' });
  writeFileSync(path, JSON.stringify(source));
  const delta = buildCatalogue(fixture);
  assert.ok(delta.get('lowmark:items:test_discovery'));
  assert.equal(delta.get('lowmark:items:' + oldItem.id), undefined);
  const probe = createServer();
  probe.listen(0, '127.0.0.1');
  await once(probe, 'listening');
  const port = probe.address().port;
  await new Promise(done => probe.close(done));
  const origin = 'http://127.0.0.1:' + port;
  const server = spawn(process.execPath, ['dist-server/server/main.js'], {
    env: { ...process.env, CAELMOR_REPO: fixture, CAELMOR_STUDIO_PORT: String(port), CAELMOR_STUDIO_PROFILE: resolve(fixture, 'personal') },
    stdio: ['ignore', 'pipe', 'inherit']
  });
  try {
    await new Promise((done, reject) => {
      server.once('exit', code => reject(new Error('Test Studio exited with ' + code)));
      server.stdout.on('data', output => { if (output.toString().includes('Caelmor Studio at')) done(); });
    });
    const request = async (path, data) => {
      const response = await fetch(origin + path, data === undefined ? undefined : {
        method: 'POST', headers: { Origin: origin, 'Content-Type': 'application/json' }, body: JSON.stringify(data)
      });
      assert.equal(response.status, 200, path);
      return response.json();
    };
    const reviewed = await request('/api/notes', { entity: hatchet, kind: 'Scoped decision',
      dimension: 'Entity', status: 'Approved', scope: 'Test record only', recipient: 'Opus', text: 'Fixture review' });
    assert.equal(reviewed.revisionState, 'Current');
    await request('/api/review-changes', {});
    source.items.find(i => i.id === 'crew_hatchet').examine += ' Changed after review.';
    source.items.pop();
    source.items.push(oldItem);
    writeFileSync(path, JSON.stringify(source));
    await request('/api/reindex', {});
    const changes = await request('/api/review-changes');
    assert.ok(changes.modified.some(r => r.key === hatchet));
    assert.ok(changes.added.some(r => r.key === 'lowmark:items:' + oldItem.id));
    assert.ok(changes.removed.some(r => r.key === 'lowmark:items:test_discovery'));
    const [stale] = await request('/api/notes');
    assert.equal(stale.revisionState, 'Changed');
    assert.equal((await request('/api/notes', { ...stale, reinspect: true })).revisionState, 'Current');
  } finally {
    if (server.exitCode === null && server.pid) { const exit = once(server, 'exit'); server.kill(); await exit; }
  }
  console.log('Stable revisions detect modification, discovery and removal. Formatting, unrelated records and geometry-neutral material changes preserve the appropriate fingerprints.');
} finally { rmSync(fixture, { recursive: true, force: true }); }
