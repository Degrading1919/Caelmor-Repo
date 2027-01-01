import { readFileSync, readdirSync, statSync } from 'node:fs';
import { extname, join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { randomBytes } from 'node:crypto';
import type { ServerResponse } from 'node:http';
import { within } from './catalogue.js';

const low = 'CODE/Prototypes/Lowmark/';
const base = 'research/asset_production/';
const lab = 'tools/char/lab/';
const bodies = [
  { id: 'ref5k', name: 'Male · Opus fitting rig', sex: 'male', fitted: true, path: '.work/char/lab2/ref5k.glb' },
  { id: 'reff5k2', name: 'Female · Opus fitting rig', sex: 'female', fitted: true, path: '.work/char/lab2/reff5k2.glb' },
  { id: 'male', name: 'Male · Lowmark body', sex: 'male', fitted: false, path: 'kit/chars/male.glb' },
  { id: 'female', name: 'Female · Lowmark body', sex: 'female', fitted: false, path: 'kit/chars/female.glb' }
] as const;

function partFiles(root: string, folder: string) {
  try { return readdirSync(within(root, low + folder), { withFileTypes: true }).filter(f => f.isFile() && /\.glb$/i.test(f.name)).map(f => f.name).sort(); }
  catch { return []; }
}
export function labManifest(root: string) {
  const fitted = [
    [base + 'textures/armor/out', 'Painted'],
    [base + 'benchmarks/glb', 'Fitting geometry'],
    [base + 'models/glb', 'Production geometry']
  ];
  const equipment = fitted.flatMap(([folder, variant]) => partFiles(root, folder).flatMap(file => {
    const wear = /^(.+)_(head|torso|legs|feet|hands)_(male|female)\.glb$/i.exec(file);
    const cosmetic = /^(hair|beard)_(.+)_(male|female)\.glb$/i.exec(file);
    if (!wear && !cosmetic) return [];
    return [{ family: wear?.[1] || '', slot: wear?.[2] || cosmetic?.[1] || '', sex: wear?.[3] || cosmetic?.[3] || '',
      label: (wear?.[1] || cosmetic?.[2] || '').replaceAll('_', ' ') + ' · ' + variant,
      path: folder + '/' + file, variant }];
  }));
  const handFolders = [
    [base + 'textures/weapons/out', 'Painted'], [base + 'weapons/glb', 'Geometry'], [base + 'models/glb', 'Production geometry']
  ];
  for (const [folder, variant] of handFolders) for (const file of partFiles(root, folder)) {
    const category = /_(dagger|sword|curved_sword|greatsword|mace|warhammer|battleaxe|spear|polearm|crossbow|hatchet|pickaxe|staff|shield|bow|longbow|shortbow)\.glb$/.exec(file);
    if (!category) continue;
    equipment.push({ family: '', slot: /shield|^(bow|longbow|shortbow)$/.test(category[1]) ? 'offhand' : 'mainhand',
      sex: '', label: file.slice(0, -4).replaceAll('_', ' ') + ' · ' + variant, path: folder + '/' + file, variant });
  }
  if (present(root, 'kit/items/crew_hatchet.glb')) equipment.unshift({ family: '', slot: 'mainhand', sex: '',
    label: 'Crew hatchet · Runtime binding', path: 'kit/items/crew_hatchet.glb', variant: 'Runtime binding' });
  return { bodies: bodies.map(body => ({ ...body, available: present(root, body.path) })), equipment,
    clipCopies: present(root, '.work/char/suite/clip_copies.json') };
}
function present(root: string, path: string) {
  try { return statSync(within(root, low + path)).isFile(); } catch { return false; }
}
function repoAsset(root: string, path: string) { return within(root, low + path); }
const scripts = new Set([lab + 'lab_suite.js', 'kit/body.js', 'core/wield.js', 'kit/mesher.js', 'kit/finishes.js', 'kit/substance.js']);
function send(res: ServerResponse, kind: string, data: string | Buffer) {
  res.writeHead(200, { 'Content-Type': kind });
  res.end(data);
}
export async function serveLab(root: string, studio: string, url: URL, res: ServerResponse) {
  const path = url.pathname.slice('/studio-lab/'.length);
  const nonce = randomBytes(18).toString('base64');
  res.setHeader('Content-Security-Policy', "default-src 'none'; script-src 'self' 'nonce-" + nonce +
    "' 'wasm-unsafe-eval'; style-src 'unsafe-inline'; img-src 'self' blob: data:; connect-src 'self' blob: data:; frame-ancestors 'self'; base-uri 'none'");
  if (path === lab + 'lab.html') {
    const body = bodies.find(item => item.id === url.searchParams.get('n'));
    if (!body || !present(root, body.path) || url.searchParams.get('d') !== 'lab2') { res.writeHead(404); res.end('Selected rig is unavailable.'); return; }
    let html = readFileSync(repoAsset(root, path), 'utf8')
      .replace(/<script\b/g, '<script nonce="' + nonce + '"')
      .replace(/(['"])\/(node_modules|kit|core)\//g, '$1/studio-lab/$2/')
      .replace("const gl = new GLTFLoader(), glbs", "const gl = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder), glbs")
      .replace("import {GLTFLoader}", "import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';\nimport {GLTFLoader}");
    if (!body.fitted) html = html.replace('/studio-lab/kit/body.js', '/studio-lab/kit/body.js?stock=1');
    send(res, 'text/html; charset=utf-8', html + '<script type="module" src="/studio-lab/bridge.mjs"></script>');
    return;
  }
  if (path === 'bridge.mjs') {
    send(res, 'text/javascript', readFileSync(join(studio, 'server', 'lab-bridge.mjs')));
    return;
  }
  if (scripts.has(path)) {
    let source = readFileSync(repoAsset(root, path), 'utf8');
    if (path === 'kit/body.js' && url.searchParams.get('stock') !== '1') {
      // Match the A-pose adapter the original lab uses. Never rewrite repository source.
      const { patch } = await import(pathToFileURL(repoAsset(root, lab + 'body_patch.mjs')).href);
      source = patch(source);
    }
    if (path === lab + 'lab_suite.js') source += '\nexport { light, gameCam, cam };\n';
    send(res, 'text/javascript', source);
    return;
  }
  if (/^node_modules\/three\/(?:build|src|examples\/jsm)\/[a-zA-Z0-9/_.-]+\.js$/.test(path)) {
    send(res, 'text/javascript', readFileSync(within(join(studio, 'node_modules', 'three'), path.slice('node_modules/three/'.length))));
    return;
  }
  const lookup = /^(?:kit\/(?:chars(?:\/clips)?|items)\/[\w-]+\.(glb|json)|\.work\/char\/(?:lab2\/(?:ref5k|reff5k2)\.glb|suite\/clip_copies\.json)|research\/asset_production\/(?:benchmarks\/glb|models\/glb|weapons\/glb|textures\/(?:weapons|armor)\/out)\/[\w-]+\.glb)$/i;
  if (lookup.test(path) && present(root, path)) {
    send(res, extname(path) === '.json' ? 'application/json' : 'model/gltf-binary', readFileSync(repoAsset(root, path)));
    return;
  }
  res.writeHead(404); res.end();
}
