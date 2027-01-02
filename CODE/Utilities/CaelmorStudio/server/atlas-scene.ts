import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { randomBytes } from 'node:crypto';
import type { ServerResponse } from 'node:http';
import type { WorldPlacement } from './placement.js';
import { within } from './catalogue.js';

const modulePaths = new Set([
  'core/anim.js', 'core/atmosphere.js', 'core/audio.js', 'core/sight.js', 'core/verge.js', 'core/world.js',
  'kit/crowd.js', 'kit/figure.js', 'kit/finishes.js', 'kit/geometry.js', 'kit/lights.js', 'kit/masonry.js', 'kit/mesher.js', 'kit/props.js', 'kit/substance.js', 'kit/trees.js',
  'locations/whisperflow/grove.js', 'locations/whisperflow/location.js', 'locations/whisperflow/props.js',
  'whisperflow/caravan.js', 'whisperflow/dock.js', 'whisperflow/joinery.js', 'whisperflow/land.js',
  'whisperflow/river.js', 'whisperflow/surface.js', 'whisperflow/traces.js', 'whisperflow/yard.js'
]);
export function serveAtlasScene(root: string, studio: string, url: URL, res: ServerResponse, placement: WorldPlacement) {
  const target = url.pathname.slice('/studio-atlas/'.length);
  const workspace = /^(editor|fixture|build)\//.exec(target)?.[1];
  const path = workspace ? target.slice(workspace.length + 1) : target;
  function send(kind: string, data: string | Buffer) {
    res.writeHead(200, { 'Content-Type': kind }); res.end(data);
  }
  try {
    if (path === 'landing.html') {
      const nonce = randomBytes(18).toString('base64');
      res.setHeader('Content-Security-Policy', "default-src 'none'; script-src 'self' 'nonce-" + nonce +
        "'; style-src 'self'; img-src 'self' blob: data:; connect-src 'self'; frame-ancestors 'self'; base-uri 'none'");
      const html = readFileSync(join(studio, 'server/atlas-landing.html'), 'utf8').replaceAll('{{nonce}}', nonce)
        .replace('<body>', workspace === 'editor' ? '<link href="placement.css" rel="stylesheet"><body>' :
          workspace === 'build' ? '<link href="construction.css" rel="stylesheet"><body>' : '<body>');
      send('text/html; charset=utf-8', html);
      return;
    }
    if (path === 'landing.css' || path === 'landing.mjs') {
      send(path.endsWith('css') ? 'text/css' : 'text/javascript', readFileSync(join(studio, 'server/atlas-' + path)));
      return;
    }
    if (/^three\/(?:build|src|examples\/jsm)\/[a-zA-Z0-9/_.-]+\.js$/.test(path)) {
      send('text/javascript', readFileSync(within(join(studio, 'node_modules/three'), path.slice('three/'.length))));
      return;
    }
    if (path === 'bend.bin') {
      send('application/octet-stream', readFileSync(within(root, 'CODE/Prototypes/Whisperflow/bend.bin')));
      return;
    }
    if (workspace && ['placement-geometry.mjs', 'placement-editor.mjs', 'placement.css'].includes(path)) {
      send(path.endsWith('.css') ? 'text/css' : 'text/javascript', readFileSync(join(studio, 'server', path)));
      return;
    }
    if (workspace === 'build' && ['construction-editor.mjs', 'construction-mesh.mjs', 'construction.css'].includes(path)) {
      send(path.endsWith('.css') ? 'text/css' : 'text/javascript', readFileSync(join(studio, 'server', path)));
      return;
    }
    if (workspace === 'build' && path === 'construction-contract.js') {
      send('text/javascript', readFileSync(join(studio, 'dist-server/shared/construction.js')));
      return;
    }
    if ((workspace === 'editor' || workspace === 'fixture') && path === 'locations/whisperflow/props.js') {
      send('text/javascript', placement.source().module);
      return;
    }
    if (modulePaths.has(path)) {
      const source = path.startsWith('whisperflow/') ? 'CODE/Prototypes/Whisperflow/' + path.slice('whisperflow/'.length) :
        'CODE/Prototypes/Lowmark/' + path;
      send('text/javascript', readFileSync(within(root, source)));
      return;
    }
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw error;
  }
  res.writeHead(404); res.end('This scene dependency is unavailable.');
}
