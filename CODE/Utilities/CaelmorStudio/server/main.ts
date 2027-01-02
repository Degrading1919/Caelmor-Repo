import { createServer, type IncomingMessage, type ServerResponse } from 'node:http';
import { createReadStream, existsSync, mkdirSync, readFileSync, realpathSync, renameSync, statSync, writeFileSync, rmSync } from 'node:fs';
import { dirname, extname, join, resolve } from 'node:path';
import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { homedir } from 'node:os';
import sharp from 'sharp';
import { constructionNavigation } from './construction-nav.js';
import { hostPlacement, PlacementError, WorldPlacement } from './placement.js';
import { serveAtlasScene } from './atlas-scene.js';
import { buildAtlas } from './atlas.js';
import { buildCatalogue, within } from './catalogue.js';
import { EditError, Editor } from './editor.js';
import { Drafts } from './drafts.js';
import { labManifest, serveLab } from './lab.js';
import { noteKinds, reviewDimensions, reviewRecipients, reviewStatuses, type Note, type ReviewChanges, type RevisionRecord } from '../shared/types.js';

const studio = fileURLToPath(new URL('../../', import.meta.url));
const root = realpathSync(process.env.CAELMOR_REPO || resolve(studio, '../../..'));
const dist = join(studio, 'dist');
const profile = process.env.CAELMOR_STUDIO_PROFILE || join(process.env.LOCALAPPDATA || homedir(), 'Caelmor', 'Studio');
const notesPath = join(profile, 'review-notes.json');
const reviewBaseline = join(profile, 'review-baseline.json');
const port = Number(process.env.CAELMOR_STUDIO_PORT || 4276);
const address = '127.0.0.1:' + port;
const origin = 'http://' + address;
function readAtlas(): ReturnType<typeof buildAtlas> {
  try { return buildAtlas(root, studio); }
  catch (err) {
    console.error('World Atlas:', err instanceof Error ? err.message : err);
    return { data: { width: 0, height: 0, terrain: false, inspection: false, objects: [], locations: [],
      notices: ['The Atlas could not read a spatial source. Check the launcher console and refresh the index.'] },
      terrain: undefined, mask: undefined };
  }
}
const placements = new WorldPlacement(root, profile);
let atlas = readAtlas();
let index = buildCatalogue(root, atlas.data.objects);
function refreshIndex() {
  const updated = readAtlas();
  index = buildCatalogue(root, updated.data.objects);
  atlas = updated;
  return index.catalogue;
}
const editor = new Editor(root, process.env.CAELMOR_STUDIO_EDIT_SCRATCH || join(studio, '.work', 'editing'));
const drafts = new Drafts(root, profile, join(studio, 'server', 'publish.ps1'), editor);
const thumbnails = new Map<string, Promise<Buffer>>();

const mime: Record<string, string> = {
  '.js': 'text/javascript', '.css': 'text/css', '.html': 'text/html; charset=utf-8',
  '.png': 'image/png', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg',
  '.glb': 'model/gltf-binary', '.svg': 'image/svg+xml'
};
const textExtensions = new Set(['.md', '.json', '.txt', '.csv', '.cs', '.js', '.py', '.yml', '.yaml']);

class RequestError extends Error {
  constructor(public status: number, message: string) { super(message); }
}
function json(res: ServerResponse, value: unknown, status = 200) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(JSON.stringify(value));
}
async function body(req: IncomingMessage) {
  const parts: Buffer[] = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > 128_000) throw new RequestError(413, 'Request is too large');
    parts.push(chunk);
  }
  try { return JSON.parse(Buffer.concat(parts).toString('utf8')); }
  catch { throw new RequestError(400, 'Invalid request document'); }
}
function notes(): Note[] {
  if (!existsSync(notesPath)) return [];
  const data = JSON.parse(readFileSync(notesPath, 'utf8'));
  if (data.version !== 1 || !Array.isArray(data.notes)) throw new Error('Unexpected review file; existing data was preserved');
  return data.notes;
}
function storeProfile(path: string, value: unknown) {
  mkdirSync(profile, { recursive: true });
  const temporary = join(profile, 'studio-' + randomUUID() + '.tmp');
  try {
    writeFileSync(temporary, JSON.stringify(value, null, 2) + '\n', { flag: 'wx', flush: true });
    renameSync(temporary, path);
  } finally { rmSync(temporary, { force: true }); }
}
function reviewState(note: Note): Note {
  const entity = index.get(note.entity);
  const revisionState = !entity ? 'Removed' : !note.fingerprint ? 'Untracked' :
    index.revision(entity, note.dimension) === note.fingerprint ? 'Current' : 'Changed';
  return { ...note, revisionState };
}
function compareRevisions(capture: boolean): ReviewChanges {
  const prior: { date: string; records: RevisionRecord[] } | undefined = existsSync(reviewBaseline) ?
    JSON.parse(readFileSync(reviewBaseline, 'utf8')) : undefined;
  if (!capture && !prior) return { added: [], modified: [], removed: [] };
  const current: RevisionRecord[] = index.catalogue.entries.map(entry => ({
    key: entry.key, name: entry.name, category: entry.category, fingerprint: index.revision(index.get(entry.key)!)
  }));
  if (capture) {
    const date = new Date().toISOString();
    storeProfile(reviewBaseline, { date, records: current });
    return { baseline: date, added: [], modified: [], removed: [] };
  }
  const old = new Map(prior!.records.map(record => [record.key, record]));
  const now = new Set(current.map(record => record.key));
  return {
    baseline: prior!.date,
    added: current.filter(record => !old.has(record.key)),
    modified: current.filter(record => old.has(record.key) && old.get(record.key)?.fingerprint !== record.fingerprint),
    removed: prior!.records.filter(record => !now.has(record.key))
  };
}
function saveNote(data: Record<string, unknown>) {
  if (!data || typeof data !== 'object') throw new RequestError(400, 'A review note is required');
  const all = notes();
  const previous = typeof data.id === 'string' ? all.find(note => note.id === data.id) : undefined;
  if (data.id && !previous) throw new RequestError(404, 'This note is unavailable');
  if (previous && data.updated !== previous.updated) throw new RequestError(409, 'This note changed. Reload the review queue and try again.');
  const entity = index.get(previous?.entity || String(data.entity));
  if (!entity && !previous) throw new RequestError(404, 'This entity is unavailable');
  const kind = noteKinds.find(value => value === data.kind);
  if (!kind) throw new RequestError(400, 'Choose a note type');
  if (data.status !== undefined && !reviewStatuses.some(value => value === data.status) ||
    data.dimension !== undefined && !reviewDimensions.some(value => value === data.dimension) ||
    data.recipient && !reviewRecipients.some(value => value === data.recipient)) throw new RequestError(400, 'Choose a supported review status, area and recipient.');
  const text = typeof data.text === 'string' ? data.text.trim() : '';
  const scope = typeof data.scope === 'string' ? data.scope.trim() : '';
  const status = reviewStatuses.find(value => value === data.status) || (data.resolved === true ? 'Resolved' : kind === 'Question' ? 'Question' : 'Review required');
  const dimension = reviewDimensions.find(value => value === data.dimension) || previous?.dimension || 'Entity';
  const recipient = reviewRecipients.find(value => value === data.recipient);
  if ((!text && kind !== 'Bookmark') || text.length > 20_000 || scope.length > 1_000) throw new RequestError(400, 'Supply note text within 20,000 characters and scope within 1,000 characters');
  if ((kind === 'Scoped decision' || status === 'Approved') && !scope) throw new RequestError(400, 'Describe the scope of this decision');
  const refreshFingerprint = !previous || data.reinspect === true || previous.dimension !== dimension || (status === 'Approved' && previous.status !== 'Approved');
  if (refreshFingerprint && !entity && status === 'Approved') throw new RequestError(409, 'This entity is unavailable for approval');
  const assetFamily = index.catalogue.entries.find(e => e.key === entity?.key)?.facets?.['Asset family'];
  const note: Note = {
    id: previous?.id || randomUUID(), entity: previous?.entity || entity!.key,
    entityName: entity?.name || previous!.entityName, kind, text, scope, resolved: status === 'Resolved',
    status, dimension, recipient, category: entity?.category || previous?.category, family: assetFamily?.join(', ') || previous?.family,
    fingerprint: refreshFingerprint && entity ? index.revision(entity, dimension) : previous?.fingerprint,
    updated: new Date(Math.max(Date.now(), previous ? Date.parse(previous.updated) + 1 : 0)).toISOString(),
    source: entity?.sources[0] || previous?.source
  };
  storeProfile(notesPath, { version: 1, notes: [note, ...all.filter(n => n.id !== note.id)] });
  return reviewState(note);
}
function localFile(path: string) {
  if (!index.files.has(path)) throw new RequestError(404, 'This source is unavailable in the current index');
  try { return within(root, path); }
  catch { throw new RequestError(404, 'This file is missing or unavailable'); }
}
function sendFile(res: ServerResponse, path: string) {
  const stat = statSync(path);
  if (!stat.isFile()) throw new RequestError(404, 'This file is unavailable');
  res.writeHead(200, { 'Content-Type': mime[extname(path).toLowerCase()] || 'application/octet-stream', 'Content-Length': stat.size });
  const stream = createReadStream(path);
  stream.on('error', () => res.destroy());
  res.on('close', () => stream.destroy());
  stream.pipe(res);
}
async function sendThumbnail(res: ServerResponse, path: string) {
  const target = localFile(path);
  const stamped = statSync(target);
  const key = path + ':' + stamped.size + ':' + stamped.mtimeMs;
  let thumbnail = thumbnails.get(key);
  if (!thumbnail) {
    thumbnail = sharp(target, { limitInputPixels: 80_000_000 }).rotate()
      .resize({ width: 360, height: 240, fit: 'inside', withoutEnlargement: true })
      .webp({ quality: 82 }).toBuffer();
    thumbnails.set(key, thumbnail);
    if (thumbnails.size > 192) thumbnails.delete(thumbnails.keys().next().value!);
  }
  let bytes: Buffer;
  try { bytes = await thumbnail; } catch {
    thumbnails.delete(key);
    throw new RequestError(422, 'A thumbnail could not be prepared for this image');
  }
  res.writeHead(200, { 'Content-Type': 'image/webp', 'Content-Length': bytes.length });
  res.end(bytes);
}
function openLocal(target: string, folder: boolean) {
  if (process.platform !== 'win32') throw new RequestError(501, 'Opening Explorer is available on Windows');
  const child = spawn('explorer.exe', folder ? [dirname(target)] : ['/select,', target], { detached: true, stdio: 'ignore', windowsHide: true });
  child.on('error', err => console.error('Explorer:', err.message));
  child.unref();
}

const server = createServer(async (req, res) => {
  res.setHeader('X-Content-Type-Options', 'nosniff');
  res.setHeader('Referrer-Policy', 'no-referrer');
  res.setHeader('Cross-Origin-Resource-Policy', 'same-origin');
  res.setHeader('Content-Security-Policy', "default-src 'none'; script-src 'self' 'wasm-unsafe-eval'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; connect-src 'self' blob: data:; font-src 'self'; frame-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'");
  res.setHeader('Cache-Control', 'no-store');
  try {
    if (req.headers.host !== address) throw new RequestError(403, 'Use the Studio loopback address');
    const url = new URL(req.url || '/', origin);
    if (url.origin !== origin) throw new RequestError(403, 'Use the Studio loopback address');
    const get = req.method === 'GET';
    const mutate = req.method === 'POST';
    if (!get && (!mutate || req.headers.origin !== origin || req.headers['content-type'] !== 'application/json')) {
      throw new RequestError(403, 'Use the Studio interface to make this request');
    }
    const path = url.searchParams.get('path') || '';
    if (get && url.pathname.startsWith('/studio-atlas/')) return serveAtlasScene(root, studio, url, res, placements);
    if (get && url.pathname.startsWith('/studio-lab/')) return await serveLab(root, studio, url, res);
    switch (url.pathname) {
      case '/api/health':
        if (get) return json(res, { app: 'Caelmor Studio', root });
        break;
      case '/api/catalogue':
        if (get) return json(res, index.catalogue);
        break;
      case '/api/world-construction/navigation':
        if (mutate) return json(res, await constructionNavigation(root, studio, await body(req)));
        break;
      case '/api/world-placement':
        if (get) return json(res, placements.get());
        if (mutate) return json(res, placements.act(await body(req)));
        break;
      case '/api/world-placement/fixture':
        if (get) return json(res, placements.fixture());
        break;
      case '/api/world-placement/host':
        if (get) return json(res, await hostPlacement(root, studio, atlas.data.objects));
        break;
      case '/api/atlas':
        if (get) return json(res, atlas.data);
        break;
      case '/api/atlas/terrain':
      case '/api/atlas/mask':
        if (get) {
          const image = url.pathname.endsWith('terrain') ? atlas.terrain : atlas.mask;
          if (!image) throw new RequestError(404, 'This Atlas raster is unavailable.');
          const png = await image();
          res.writeHead(200, { 'Content-Type': 'image/png', 'Content-Length': png.length });
          return res.end(png);
        }
        break;
      case '/api/lab':
        if (get) return json(res, labManifest(root));
        break;
      case '/api/reindex':
        if (mutate) return json(res, refreshIndex());
        break;
      case '/api/entity':
        if (get) {
          const entity = index.get(url.searchParams.get('key') || '');
          if (!entity) throw new RequestError(404, 'This entity is unavailable');
          return json(res, entity);
        }
        break;
      case '/api/preview':
        if (get) {
          const model = index.previews.get(url.searchParams.get('key') || '');
          if (model) return json(res, model);
          throw new RequestError(404, 'No executable quest preview is available.');
        }
        break;
      case '/api/media':
        if (get && /\.(png|jpe?g|webp|glb)$/i.test(path)) return sendFile(res, localFile(path));
        break;
      case '/api/thumbnail':
        if (get && /\.(png|jpe?g|webp)$/i.test(path)) return await sendThumbnail(res, path);
        break;
      case '/api/source':
        if (get && textExtensions.has(extname(path).toLowerCase())) {
          const file = localFile(path);
          if (statSync(file).size > 5_000_000) throw new RequestError(413, 'Open the source in Explorer to read this large file');
          let text = readFileSync(file, 'utf8');
          const from = Number(url.searchParams.get('from'));
          const to = Number(url.searchParams.get('to'));
          if (from > 0 && to >= from && Number.isInteger(from) && Number.isInteger(to)) {
            text = text.split(/(?<=\n)/).slice(from - 1, to).join('');
          }
          return json(res, { text, markdown: /\.md$/i.test(path), path });
        }
        break;
      case '/api/reveal':
        if (mutate) {
          const data = await body(req);
          openLocal(localFile(String(data.path)), data.folder === true);
          return json(res, { ok: true });
        }
        break;
      case '/api/open-source':
        if (mutate) {
          const data = await body(req);
          const file = localFile(String(data.path));
          if (!textExtensions.has(extname(file).toLowerCase())) throw new RequestError(400, 'Only indexed text sources can be opened in the text editor.');
          if (process.platform !== 'win32') throw new RequestError(501, 'Opening Notepad is available on Windows.');
          const proc = spawn('notepad.exe', [file], { detached: true, stdio: 'ignore', windowsHide: false });
          proc.on('error', err => console.error('Text editor:', err.message));
          proc.unref();
          return json(res, { ok: true });
        }
        break;
      case '/api/notes':
        if (get) return json(res, notes().map(reviewState));
        if (mutate) return json(res, saveNote(await body(req)), 200);
        break;
      case '/api/review-changes':
        if (get || mutate) return json(res, compareRevisions(mutate));
        break;
      case '/api/edit':
        if (mutate) return json(res, editor.execute(await body(req)));
        break;
      case '/api/edit-controls':
        if (get) return json(res, editor.controls(url.searchParams.get('entity') || ''));
        break;
      case '/api/drafts':
        if (get) return json(res, drafts.list());
        if (mutate) {
          const input = await body(req);
          const result = drafts.action(input);
          if (['apply', 'undo', 'recover'].includes(input.operation)) refreshIndex();
          return json(res, result);
        }
        break;
      default:
        if (get && (url.pathname === '/' || /^\/assets\/[a-zA-Z0-9_.-]+$/.test(url.pathname))) {
          const file = url.pathname === '/' ? join(dist, 'index.html') : join(dist, url.pathname);
          if (existsSync(file)) return sendFile(res, file);
        }
    }
    throw new RequestError(404, 'This Studio resource is unavailable');
  } catch (err) {
    if (res.headersSent) { res.destroy(); return; }
    if (err instanceof RequestError || err instanceof EditError || err instanceof PlacementError) return json(res, { error: err.message }, err.status);
    console.error(err);
    return json(res, { error: 'Studio could not complete this operation. See the launcher console for details.' }, 500);
  }
});
function openBrowser() {
  if (process.platform !== 'win32') return;
  const child = spawn('rundll32.exe', ['url.dll,FileProtocolHandler', origin], { detached: true, stdio: 'ignore', windowsHide: true });
  child.on('error', err => console.error('Browser:', err.message));
  child.unref();
}
server.on('error', async (err: NodeJS.ErrnoException) => {
  if (err.code === 'EADDRINUSE' && process.argv.includes('--open')) {
    try {
      const response = await fetch(origin + '/api/health', { signal: AbortSignal.timeout(1000) });
      const status = await response.json();
      if (status.app === 'Caelmor Studio' && status.root === root) {
        openBrowser();
        return;
      }
    } catch { /* A different application may occupy the port. */ }
  }
  console.error('Studio could not start:', err.message);
  process.exitCode = 1;
});
server.listen(port, '127.0.0.1', () => {
  console.log('Caelmor Studio at ' + origin);
  console.log(index.catalogue.entries.length + ' records indexed from ' + root);
  if (process.argv.includes('--open')) openBrowser();
});
