import assert from 'node:assert/strict';
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync } from 'node:fs';
import { execFile, spawn } from 'node:child_process';
import { once } from 'node:events';
import { createServer } from 'node:net';
import { dirname, resolve } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { promisify } from 'node:util';

export async function hostOracle(browser, profile, content) {
  const low = resolve('../../Prototypes/Lowmark');
  const sdkBase = resolve(process.env.ProgramFiles || 'C:/Program Files', 'Unity/Hub/Editor');
  const unity = existsSync(sdkBase) ? readdirSync(sdkBase).sort().reverse().map(v => resolve(sdkBase, v, 'Editor/Data/DotNetSdk/dotnet.exe')).find(existsSync) : undefined;
  const dotnet = process.env.CAELMOR_PROOF_DOTNET || unity || 'dotnet';
  const hostBin = process.env.CAELMOR_PROOF_HOST || resolve(low, '.work/bin/LowmarkHost.dll');
  const runtimeRoot = resolve(profile, 'runtime-oracle/Lowmark');
  mkdirSync(resolve(runtimeRoot, '.work/sys'), { recursive: true });
  const copy = (src, dest) => { mkdirSync(dirname(dest), { recursive: true }); copyFileSync(src, dest); };
  for (const rel of ['layout/build.py', 'index.html', '.work/world.json', '.work/world.bin']) {
    copy(resolve(low, rel), resolve(runtimeRoot, rel));
  }
  const snapshot = JSON.parse(readFileSync(resolve(low, '.work/world.json')));
  for (const location of snapshot.locations) if (location.nav?.file) copy(resolve(low, location.nav.file), resolve(runtimeRoot, location.nav.file));
  const probe = createServer();
  probe.listen(0, '127.0.0.1');
  await once(probe, 'listening');
  const port = probe.address().port;
  await new Promise(resolve => probe.close(resolve));
  const url = 'http://127.0.0.1:' + port;
  const env = { ...process.env, LOWMARK_ROOT: runtimeRoot, LOWMARK_CONTENT: content,
    LOWMARK_PORT: String(port), LOWMARK_BIND: '127.0.0.1', TRIAL_RUN: 'test' };
  const child = spawn(dotnet, [hostBin], {
    cwd: runtimeRoot, windowsHide: true,
    env,
    stdio: ['ignore', 'ignore', 'pipe']
  });
  let errors = '';
  child.on('error', error => { errors += error.message; });
  child.stderr.on('data', data => { errors += data.toString(); });
  const context = await browser.newContext();
  try {
    let ready = false;
    for (let i = 0; i < 70 && !ready && child.exitCode === null && !errors; i++) {
      try { ready = (await context.request.get(url, { timeout: 250 })).ok(); }
      catch { await delay(180); }
    }
    assert.ok(ready, 'Normal Lowmark host did not start from disposable content: ' + errors);
    const page = await context.newPage();
    await page.goto(url + '/world.json');
    const catalogue = await page.evaluate(() => new Promise((resolve, reject) => {
      const socket = new WebSocket('ws://' + location.host + '/live');
      const timer = setTimeout(() => { socket.close(); reject(new Error('Lowmark did not send a content catalogue')); }, 8000);
      socket.onerror = () => { clearTimeout(timer); reject(new Error('Lowmark catalogue connection failed')); };
      socket.onmessage = event => {
        const frame = JSON.parse(event.data);
        if (!frame.cat) return;
        clearTimeout(timer);
        socket.close();
        resolve(frame.cat);
      };
    }));
    if (process.env.CAELMOR_PROOF_DIALOGUE === '1') {
      const proof = await promisify(execFile)(dotnet, [hostBin, 'proof'], { cwd: runtimeRoot, env, windowsHide: true,
        encoding: 'utf8', timeout: 120000, maxBuffer: 3_000_000 }).catch(error => {
        if (error.killed) throw error;
        return { status: error.code, stdout: error.stdout || '', stderr: error.stderr || '' };
      });
      const transitions = [...proof.stdout.matchAll(/^\d+ (hear_order|hear_river|settle) (\d+)\//gm)]
        .map(match => [match[1], Number(match[2])]);
      assert.deepEqual(transitions.slice(0, 3), [['hear_order', 1], ['hear_river', 1], ['settle', 2]]);
      console.log('Existing deterministic Lowmark proof matched the Studio preview stages for hear_order, hear_river and settle.');
      const foundation = proof.stdout.match(/^FOUNDATION \d+\/\d+ passed$/m);
      if (foundation) console.log(foundation[0]);
      if ('status' in proof) {
        const failures = proof.stdout.split(/\r?\n/).filter(line => line.startsWith('FAIL '));
        console.warn('The broader gameplay proof did not pass; Studio checks only the transition slice. ' +
          (failures.join(' | ') || proof.stderr.trim().split(/\r?\n/)[0]));
      }
    }
    return catalogue;
  } finally {
    await context.close();
    if (child.exitCode === null && child.pid) { const closed = once(child, 'exit'); child.kill(); await closed; }
  }
}
