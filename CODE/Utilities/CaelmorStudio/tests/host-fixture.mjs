import assert from 'node:assert/strict';
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync } from 'node:fs';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { createServer } from 'node:net';
import { dirname, resolve } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';

export async function hostOracle(browser, profile, content) {
  const low = resolve('../../Prototypes/Lowmark');
  const sdkBase = resolve(process.env.ProgramFiles || 'C:/Program Files', 'Unity/Hub/Editor');
  const unity = existsSync(sdkBase) ? readdirSync(sdkBase).sort().reverse().map(v => resolve(sdkBase, v, 'Editor/Data/DotNetSdk/dotnet.exe')).find(existsSync) : undefined;
  const dotnet = process.env.CAELMOR_PROOF_DOTNET || unity || 'dotnet';
  const hostBin = process.env.CAELMOR_PROOF_HOST || resolve(low, '.work/bin/LowmarkHost.dll');
  const runtimeRoot = resolve(profile, 'runtime-oracle/Lowmark');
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
  const child = spawn(dotnet, [hostBin], {
    cwd: runtimeRoot, windowsHide: true,
    env: { ...process.env, LOWMARK_ROOT: runtimeRoot, LOWMARK_CONTENT: content,
      LOWMARK_PORT: String(port), LOWMARK_BIND: '127.0.0.1', TRIAL_RUN: 'test' },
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
    return await page.evaluate(() => new Promise((resolve, reject) => {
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
  } finally {
    await context.close();
    if (child.exitCode === null && child.pid) { const closed = once(child, 'exit'); child.kill(); await closed; }
  }
}
