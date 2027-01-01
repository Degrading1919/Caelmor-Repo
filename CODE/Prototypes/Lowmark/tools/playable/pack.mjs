import {createHash, randomUUID} from 'node:crypto';
import {createReadStream, existsSync} from 'node:fs';
import {mkdir, open, readFile, readdir, rename, rm, stat, writeFile} from 'node:fs/promises';
import {basename, dirname, join, relative, resolve, sep} from 'node:path';
import {createGunzip, gzipSync} from 'node:zlib';
import {pipeline} from 'node:stream/promises';

const sha = bytes => createHash('sha256').update(bytes).digest('hex');
const blobPattern = /^content-[a-f0-9]{64}\.pak$/;
const safeName = path => path.startsWith('/') && !path.startsWith('//') && !path.split('/').includes('..');
const REPO_PATH = 'CODE/Prototypes/Lowmark';
export const mime = path => path === '/' || path.endsWith('.html') ? 'text/html; charset=utf-8' : /\.m?js$/.test(path) ? 'text/javascript; charset=utf-8' :
 path.endsWith('.json') ? 'application/json' : path.endsWith('.glb') ? 'model/gltf-binary' : 'application/octet-stream';

export function workPath(location) {
 const path = resolve(location);
 if (!path.startsWith(resolve('.work') + sep)) throw new Error('Keep launchable experiment artifacts inside Lowmark .work');
 return path;
}

async function files(root) {
 const paths = [];
 for (const node of await readdir(root, {withFileTypes: true})) {
  const p = join(root, node.name);
  if (node.isDirectory()) paths.push(...await files(p));
  else if (node.isFile()) paths.push(p);
 }
 return paths.sort();
}

export async function declaredInputs(deployPath) {
 const deploy = workPath(deployPath), low = join(deploy, REPO_PATH), map = new Map();
 for (const dir of ['core', 'kit', 'locations', 'node_modules/three']) {
  for (const path of await files(join(low, dir))) if (/\.(?:js|json|glb|bin)$/.test(path)) map.set('/' + relative(low, path).split(sep).join('/'), path);
 }
 const adjacent = join(deploy, 'CODE/Prototypes/Whisperflow');
 for (const path of await files(adjacent)) if (path.endsWith('.js')) map.set('/whisperflow/' + basename(path), path);
 for (const [url, path] of [['/', join(low, 'index.html')], ['/world.json', join(low, '.work/world.json')],
  ['/world.bin', join(low, '.work/world.bin')], ['/bend.bin', join(adjacent, 'bend.bin')]]) map.set(url, path);
 return map;
}

export async function buildPack(indexPath, inputs, {gzip = true, previous = null, metadata = {}} = {}) {
 const index = workPath(indexPath), root = dirname(index);
 await mkdir(root, {recursive: true});
 if (previous && dirname(workPath(previous)) !== root) throw new Error('An incremental index must share the installed pack directory');
 const old = previous ? await openPack(previous) : null;
 const prior = new Map(Object.values(old?.index.entries || {}).map(e => [`${e.hash}/${e.encoding}`, e]));
 const entries = Object.create(null), pending = [];
 const temp = join(root, `.building-${randomUUID()}`);
 const output = await open(temp, 'wx');
 const hash = createHash('sha256');
 let offset = 0, rawBytes = 0, referencedBytes = 0, reused = 0;
 try {
  for (const [path, original] of [...inputs.entries()].sort(([l], [r]) => l.localeCompare(r))) {
   if (!safeName(path)) throw new Error('Invalid installation entry');
   const data = Buffer.isBuffer(original) ? original : await readFile(original);
   const zipped = gzip && data.length >= 512 ? gzipSync(data, {level: 6}) : data;
   const bytes = zipped.length < data.length ? zipped : data;
   const encoding = bytes === zipped && zipped !== data ? 'gzip' : 'identity';
   const sum = sha(data);
   rawBytes += data.length;
   const oldEntry = prior.get(`${sum}/${encoding}`);
   if (oldEntry) {entries[path] = {...oldEntry}; reused++; referencedBytes += oldEntry.stored; continue}
   referencedBytes += bytes.length;
   const e = {hash: sum, encoding, offset, stored: bytes.length, size: data.length};
   entries[path] = e;
   pending.push(e);
   for (let n = 0; n < bytes.length;) {
    const w = await output.write(bytes, n, bytes.length - n, offset + n);
    if (!w.bytesWritten) throw new Error('Could not write installed pack');
    n += w.bytesWritten;
   }
   offset += bytes.length;
   hash.update(bytes);
  }
  await output.sync();
 } finally {await output.close()}
 const blob = `content-${hash.digest('hex')}.pak`;
 if (pending.length) {
  const destination = join(root, blob);
  if (existsSync(destination)) await rm(temp);
  else await rename(temp, destination);
  for (const e of pending) e.blob = blob;
 } else await rm(temp);
 const info = {format: 1, entries, metadata, totals: {entries: inputs.size, rawBytes, referencedBytes, updateBytes: offset, reused}};
 const tempIndex = join(root, `.index-${randomUUID()}`);
 await writeFile(tempIndex, JSON.stringify(info));
 await rename(tempIndex, index);
 return info;
}

export async function openPack(location) {
 const path = workPath(location), folder = dirname(path);
 const index = JSON.parse(await readFile(path, 'utf8'));
 if (index.format !== 1) throw new Error('Unknown installed index format');
 const sizes = new Map();
 for (const [key, entry] of Object.entries(index.entries)) {
  const {blob, offset, stored, size, encoding} = entry;
  if (!safeName(key) || !blobPattern.test(blob) || ![offset, stored, size].every(x => Number.isSafeInteger(x) && x >= 0) ||
      !['identity','gzip'].includes(encoding) || (encoding === 'identity' && size !== stored)) throw new Error('Invalid installed range');
  if (!sizes.has(blob)) sizes.set(blob, (await stat(join(folder, blob))).size);
  if (offset + stored > sizes.get(blob)) throw new Error('Truncated installed pack');
 }
 const source = (entry, start = 0, end = entry.stored - 1) => createReadStream(join(folder, entry.blob),
  {start: entry.offset + start, end: entry.offset + end, highWaterMark: 64 * 1024});
 return {index, async serve(key, req, res, stats) {
  if (!Object.hasOwn(index.entries, key)) return false;
  const e = index.entries[key];
  const accepts = /(?:^|[,\s])gzip(?:$|[,\s])/.test(req.headers['accept-encoding'] || '');
  const h = {'Content-Type': mime(key), 'Cache-Control': 'no-store', 'X-Lowmark-Asset': 'installed'};
  let start = 0, end = e.stored - 1, status = 200, unzip = e.encoding === 'gzip' && !accepts;
  if (req.headers.range) {
   const m = /^bytes=(\d+)-(\d*)$/.exec(req.headers.range);
   start = m ? Number(m[1]) : -1;
   end = m?.[2] ? Math.min(e.stored - 1, Number(m[2])) : e.stored - 1;
   if (!m || e.encoding !== 'identity' || !Number.isSafeInteger(start) || start < 0 || end < start) {
    res.writeHead(416, {'Content-Range': `bytes */${e.size}`}).end();
    return true;
   }
   h['Content-Range'] = `bytes ${start}-${end}/${e.size}`;
   status = 206;
  }
  if (e.encoding === 'identity') h['Accept-Ranges'] = 'bytes';
  if (e.encoding === 'gzip' && accepts) h['Content-Encoding'] = 'gzip';
  h['Content-Length'] = unzip ? e.size : end - start + 1;
  res.writeHead(status, h);
  if (req.method === 'HEAD' || e.stored === 0) {res.end(); return true}
  if (stats) {
   stats.assetRequests++;
   stats.installedBytes += end - start + 1;
   stats.installedRanges += Number(status === 206);
   stats.assetByPath[key] = (stats.assetByPath[key] || 0) + 1;
  }
  if (unzip) await pipeline(source(e), createGunzip(), res);
  else await pipeline(source(e, start, end), res);
  return true;
 }, async bytes(key) {
  if (!Object.hasOwn(index.entries, key)) return null;
  const e = index.entries[key];
  if (!e.stored) return Buffer.alloc(0);
  const list = [];
  const stream = e.encoding === 'gzip' ? source(e).pipe(createGunzip()) : source(e);
  for await (const b of stream) list.push(b);
  const bytes = Buffer.concat(list);
  if (bytes.length !== e.size || sha(bytes) !== e.hash) throw new Error('Installed asset verification failed');
  return bytes;
 }};
}
