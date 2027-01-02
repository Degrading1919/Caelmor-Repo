import { existsSync, mkdirSync, readFileSync, writeFileSync, renameSync, rmSync, statSync } from 'node:fs';
import { createHash, randomUUID } from 'node:crypto';
import { join } from 'node:path';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { placementAssets, starterId, transformsEqual, type HostPlacement, type PlacementState, type Placement,
  type PlacementDiagnostic } from '../shared/placement.js';
import type { AtlasObject } from '../shared/atlas.js';
import { within } from './catalogue.js';

const run = promisify(execFile);
const sceneSource = 'CODE/Prototypes/Lowmark/locations/whisperflow/props.js';
const assembly = 'CODE/Prototypes/Lowmark/.work/bin/LowmarkHost.dll';
const lowmark = 'CODE/Prototypes/Lowmark';
const content = '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json';
const digest = (bytes: string | Buffer) => createHash('sha256').update(bytes).digest('hex');
const exactKeys = (value: object, keys: string[]) =>
  Object.keys(value).length === keys.length && keys.every(k => Object.hasOwn(value, k));
const isObject = (v: unknown): v is Record<string, unknown> => !!v && typeof v === 'object' && !Array.isArray(v);

// A conservative fixture binding to the named camp furnishing. No match means
// the source needs review. This adapter is never used by the read-only scene.
const timberCall = /(^[ \t]*\/\/ Spare wood by the kerb and a seat log\.[^\S\r\n]*\r?\n[ \t]*)(timberStack\(k, (-?[\d.]+), at\(\3, (-?[\d.]+)\), \4, (-?[\d.]+), \{n: 5, len: 1\.4, r: \.07, bark: 0x5e4a38\}\);)/gm;
export function binding(source: string) {
  const found = [...source.matchAll(timberCall)];
  if (found.length !== 1 || source.split('g.add(...m.children);').length !== 2) throw new PlacementError(409, 'The camp timber binding changed. Review the source adapter before applying any placement.');
  const [matched, prefix, call, x, z, yaw] = found[0];
  const base: Placement = { id: starterId, asset: 'camp-timber', locked: false,
    transform: { x: Number(x), z: Number(z), offset: 0, yaw: Number(yaw) * 180 / Math.PI } };
  return {
    revision: digest(source), base, module: "import { isolateTimber, mountPlacements } from '../../placement-geometry.mjs';\n" +
      source.replace(matched, prefix + 'const studioTimber = isolateTimber(k, () => ' + call.slice(0, -1) + ');')
        .replace("g.add(...m.children);", "g.add(...m.children); mountPlacements(g, studioTimber);")
  };
}
export class PlacementError extends Error {
  constructor(public status: number, message: string) { super(message); }
}
function read(path: string) { return existsSync(path) ? JSON.parse(readFileSync(path, 'utf8')) : undefined; }
function write(path: string, data: unknown) {
  const temporary = path + '.' + randomUUID() + '.tmp';
  try {
    writeFileSync(temporary, JSON.stringify(data, null, 2) + '\n', { flag: 'wx', flush: true });
    renameSync(temporary, path);
  } finally { rmSync(temporary, { force: true }); }
}
export function checkDraft(input: unknown): PlacementDiagnostic[] {
  if (!Array.isArray(input) || input.length < 1 || input.length > 90) {
    return [{ id: '', severity: 'Error', message: 'Supply one to 90 placement records.' }];
  }
  const findings: PlacementDiagnostic[] = [];
  const seen = new Set<string>();
  for (const entry of input) {
    if (!isObject(entry) || !exactKeys(entry, ['id', 'asset', 'transform', 'locked']) || typeof entry.id !== 'string' ||
      typeof entry.asset !== 'string' || typeof entry.locked !== 'boolean') {
      findings.push({ id: '', severity: 'Error', message: 'Each placement needs an ID, asset, transform and lock state.' });
      continue;
    }
    const { id, asset, transform } = entry;
    const error = (message: string) => findings.push({ id, severity: 'Error', message });
    const warn = (message: string) => findings.push({ id, severity: 'Warning', message });
    if (seen.has(id)) error('Duplicate instance identity.');
    seen.add(id);
    if (!(id === starterId || /^draft:whisperflow:[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/.test(id))) {
      error('Invalid or foreign instance identity.');
    }
    if (!placementAssets.some(item => item.id === asset) || id === starterId && asset !== 'camp-timber') error('Unsupported asset reference.');
    if (!isObject(transform) || !exactKeys(transform, ['x', 'z', 'offset', 'yaw'])) {
      error('Expected X, Z, height offset and yaw.'); continue;
    }
    const { x, z, offset, yaw } = transform;
    if (typeof x !== 'number' || typeof z !== 'number' || typeof offset !== 'number' || typeof yaw !== 'number' ||
      ![x, z, offset, yaw].every(Number.isFinite)) { error('Transform values must be finite numbers.'); continue; }
    if (x < -52 || x > 52 || z < -59 || z > 6) error('Outside the supported Landing ground editing area.');
    if (Math.abs(offset) > 12 || Math.abs(yaw) > 360) error('Height offset or rotation is outside the supported range.');
    if (offset > .12) warn('Positive terrain offset. Verify there is a supporting surface.');
    if (offset < -.06) warn('Below the terrain contact point. Verify deliberate burial.');
  }
  if (!seen.has(starterId)) findings.push({ id: starterId, severity: 'Error', message: 'Keep the original camp timber instance.' });
  return findings;
}
export class WorldPlacement {
  private folder: string;
  constructor(private root: string, profile: string) { this.folder = join(profile, 'world-placement'); }
  source() { return binding(readFileSync(within(this.root, sceneSource), 'utf8')); }
  private path(name: string) { return join(this.folder, name + '.json'); }
  private put(name: string, data: unknown) {
    mkdirSync(this.folder, { recursive: true });
    write(this.path(name), data);
  }
  get(mode = 'draft') {
    const source = this.source();
    const current = read(this.path(mode === 'fixture' ? 'fixture' : 'draft')) as PlacementState | undefined;
    const state: PlacementState = current || { version: 1, frame: 'whisperflow-ground-relative',
      sourceRevision: source.revision, placements: [source.base] };
    if (state.version !== 1 || state.frame !== 'whisperflow-ground-relative' || !/^[a-f0-9]{64}$/.test(state.sourceRevision)) {
      throw new PlacementError(409, 'Unrecognized local placement source. The file was preserved.');
    }
    const findings = checkDraft(state.placements);
    if (findings.some(f => f.severity === 'Error')) throw new PlacementError(409, 'Existing local placement file is invalid. It was preserved.');
    return { state, original: source.base, source: sceneSource, sourceChanged: state.sourceRevision !== source.revision,
      revision: digest(JSON.stringify(state)), assets: placementAssets, findings,
      fixtureExists: existsSync(this.path('fixture')), recovery: existsSync(this.path('recovery')) };
  }
  act(input: unknown) {
    if (!isObject(input)) throw new PlacementError(400, 'Supply a placement operation.');
    const current = this.get();
    if (input.revision !== current.revision) throw new PlacementError(409, 'Draft changed in another Studio window. Reload before continuing.');
    if (current.sourceChanged || input.sourceRevision !== current.state.sourceRevision) {
      throw new PlacementError(409, 'The original placement source changed. The draft and recovery files were preserved.');
    }
    if (input.operation === 'save') {
      const findings = checkDraft(input.placements);
      if (findings.some(f => f.severity === 'Error')) throw new PlacementError(422, findings.filter(f => f.severity === 'Error').map(f => f.message).join(' '));
      const next = input.placements as Placement[];
      for (const old of current.state.placements.filter(r => r.locked)) {
        const entry = next.find(r => r.id === old.id);
        if (!entry || entry.asset !== old.asset || entry.locked && !transformsEqual(entry.transform, old.transform)) {
          throw new PlacementError(409, 'Unlock a placement before transforming or deleting it.');
        }
      }
      this.put('draft', { ...current.state, placements: next });
    } else if (input.operation === 'apply' || input.operation === 'restore') {
      if (input.confirm !== true) throw new PlacementError(400, 'Confirm this isolated fixture operation.');
      const isolated = read(this.path('fixture')) as PlacementState | undefined;
      const fileRevision = isolated ? digest(JSON.stringify(isolated)) : 'baseline';
      if (input.fixtureRevision !== fileRevision) throw new PlacementError(409, 'Isolated fixture source changed. Reload and review it.');
      if (isolated && isolated.sourceRevision !== current.state.sourceRevision) throw new PlacementError(409, 'Isolated fixture uses a different source revision.');
      if (input.operation === 'apply') {
        if (isolated) this.put('recovery', isolated);
        this.put('fixture', current.state);
      } else {
        const baseline = { ...current.state, placements: [current.original] };
        if (isolated) this.put('recovery', isolated);
        this.put('fixture', baseline);
      }
    } else throw new PlacementError(400, 'Unknown placement operation.');
    return this.get();
  }
  fixture() {
    const state = this.get('fixture');
    return { ...state, fileRevision: state.fixtureExists ? state.revision : 'baseline' };
  }
}

export async function hostPlacement(root: string, studio: string, objects: AtlasObject[]) {
  try {
    const dll = within(root, assembly);
    const game = within(root, lowmark);
    const path = join(game, '.work/world.json');
    const pack = within(root, content);
    const stamp = statSync(dll);
    const { stdout } = await run(process.platform === 'win32' ? 'pwsh.exe' : 'pwsh',
      ['-NoProfile', '-File', join(studio, 'server/host-placement.ps1'), '-HostDll', dll, '-WorldRoot', game, '-Content', pack],
      { windowsHide: true, timeout: 24000, maxBuffer: 6_000_000 });
    const output = JSON.parse(stdout) as HostPlacement;
    if (output.version !== 1 || !Array.isArray(output.records) ||
      output.worldHash !== digest(readFileSync(path)) || output.contentHash !== digest(readFileSync(pack))) {
      throw new PlacementError(409, 'Host source changed during export. Retry once the build has settled.');
    }
    const layout = new Map(objects.filter(o => o.authority === 'Authored' && o.id.startsWith('point:') && o.world)
      .map(o => [o.id, o.world!]));
    const records = output.records.map(record => {
      const currentLayoutXZ = layout.get(record.id);
      const generated = record.generatedXZ;
      const delta = (a: [number, number], b: [number, number]) => Math.hypot(a[0] - b[0], a[1] - b[1]);
      return { ...record, currentLayoutXZ, hostSnapMetres: generated && delta(generated, record.hostXZ),
        layoutSnapshotDifferenceMetres: generated && currentLayoutXZ ? delta(generated, currentLayoutXZ) : undefined };
    });
    return { ...output, records, built: stamp.mtime.toISOString(), exportSource: assembly,
      freshness: 'Resolved by the installed host binary against the local world build snapshot and the current gameplay pack. Compare the source stamps before using as current build evidence.' };
  } catch (err) {
    if (err instanceof PlacementError) throw err;
    console.error('Placement host export:', err instanceof Error ? err.message.slice(0, 600) : err);
    throw new PlacementError(503, 'Host placement export needs PowerShell 7 and a compatible built Lowmark host, world snapshot, content pack and navigation payload.');
  }
}
