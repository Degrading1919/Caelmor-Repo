import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { join } from 'node:path';
import { within } from './catalogue.js';
import { PlacementError } from './placement.js';
import type { HostPoint } from '../shared/placement.js';

const run = promisify(execFile);
type Blocker = { x: number; z: number; yaw: number; w: number; d: number };
type End = [number, number];
type Entrance = { id: string; inside: End; outside: End };
type Route = { id: string; line: End[]; half: number };
type Grid = { x: number; z: number; cols: number; rows: number; step: number };
const step = .4;

export function compareConnectivity(grid: Grid, baseline: string, blockers: Blocker[], anchors: HostPoint[], entrances: Entrance[] = [], routes: Route[] = []) {
  const { cols, rows, x, z } = grid;
  if (baseline.length !== cols * rows) throw new Error('Host grid size mismatch');
  const before = Uint8Array.from(baseline, bit => Number(bit === '1')), after = before.slice();
  const boxes = blockers.map(b => ({ ...b, c: Math.cos(b.yaw * Math.PI / 180), s: Math.sin(b.yaw * Math.PI / 180) }));
  const blocked: number[] = [];
  let overlapsPreexisting = 0;
  for (let i = 0; i < before.length; i++) {
    const px = x + i % cols * step, pz = z + Math.floor(i / cols) * step;
    if (boxes.some(b => {
      const dx = px - b.x, dz = pz - b.z;
      return Math.abs(dx * b.c - dz * b.s) <= b.w / 2 + .18 && Math.abs(dx * b.s + dz * b.c) <= b.d / 2 + .18;
    })) {
      if (before[i]) { after[i] = 0; blocked.push(i); }
      else overlapsPreexisting++;
    }
  }
  const scan = (walk: Uint8Array) => {
    const ids = new Int32Array(walk.length).fill(-1), sizes: number[] = [], exterior = new Set<number>();
    for (let i = 0; i < walk.length; i++) {
      if (!walk[i] || ids[i] !== -1) continue;
      const queue = [i], id = sizes.length;
      ids[i] = id;
      for (let j = 0; j < queue.length; j++) {
        const q = queue[j], c = q % cols;
        if (!c || c === cols - 1 || q < cols || q >= cols * (rows - 1)) exterior.add(id);
        for (const n of [q - cols, q + cols, c > 0 ? q - 1 : -1, c < cols - 1 ? q + 1 : -1]) {
          if (walk[n] && ids[n] === -1) { ids[n] = id; queue.push(n); }
        }
      }
      sizes.push(queue.length);
    }
    return { ids, sizes, exterior };
  };
  const a = scan(before), b = scan(after), partitions = new Map<number, Set<number>>();
  for (let i = 0; i < before.length; i++) if (after[i]) {
    const groups = partitions.get(a.ids[i]) || new Set<number>();
    groups.add(b.ids[i]); partitions.set(a.ids[i], groups);
  }
  const choose = (test: Uint8Array, x0: number, z0: number) => {
    let best = -1, d = .65;
    for (let i = 0; i < test.length; i++) if (test[i]) {
      const distance = Math.hypot(x + i % cols * step - x0, z + Math.floor(i / cols) * step - z0);
      if (distance <= d) { best = i; d = distance; }
    }
    return best;
  };
  const relevant = anchors.flatMap(p => {
    const [px, pz] = p.hostXZ;
    if (px < x + step || px > x + (cols - 2) * step || pz < z + step || pz > z + (rows - 2) * step) return [];
    const previous = choose(before, px, pz), current = choose(after, px, pz);
    return [{ id: p.id, kind: p.kind, before: previous >= 0, after: current >= 0,
      accessLost: previous >= 0 && a.exterior.has(a.ids[previous]) && (current < 0 || !b.exterior.has(b.ids[current])),
      split: previous >= 0 && (partitions.get(a.ids[previous])?.size || 0) > 1 }];
  });
  const connected = (walk: Uint8Array, ids: Int32Array, entrance: Entrance) => {
    const interior = choose(walk, ...entrance.inside), exterior = choose(walk, ...entrance.outside);
    return interior >= 0 && exterior >= 0 && ids[interior] === ids[exterior];
  };
  const entranceChecks = entrances.map(entrance => ({ id: entrance.id,
    before: connected(before, a.ids, entrance), after: connected(after, b.ids, entrance) }));
  const roads = routes.map(route => {
    const squared = (px: number, pz: number, from: End, to: End) => {
      const u = to[0] - from[0], v = to[1] - from[1];
      const f = Math.max(0, Math.min(1, ((px - from[0]) * u + (pz - from[1]) * v) / (u*u + v*v || 1)));
      return (px - from[0] - u*f) ** 2 + (pz - from[1] - v*f) ** 2;
    };
    const cells = blocked.filter(i => {
      const px = x + i % cols * step, pz = z + Math.floor(i / cols) * step;
      return route.line.some((to, j) => j > 0 && squared(px, pz, route.line[j - 1], to) < route.half ** 2);
    });
    return { id: route.id, obstructedSamples: cells.length };
  }).filter(route => route.obstructedSamples > 0);
  return { grid, baseline, blocked, overlapsPreexisting, entranceChecks, roads, before: a.sizes, after: b.sizes, anchors: relevant,
    disconnected: [...partitions.values()].filter(s => s.size > 1).length };
}

export async function constructionNavigation(root: string, studio: string, input: unknown) {
  const value = input as { x?: number; z?: number; blockers?: Blocker[]; entrances?: Entrance[] } | null;
  if (!value || !Number.isFinite(value.x) || !Number.isFinite(value.z) || value.x! < -52 || value.x! > 52 ||
    value.z! < -59 || value.z! > 6 || !Array.isArray(value.blockers) || value.blockers.length > 90 ||
    value.blockers.some(b => !b || ![b.x, b.z, b.yaw, b.w, b.d].every(Number.isFinite) ||
      Math.abs(b.x) > 83 || b.z < -90 || b.z > 37 || b.w <= 0 || b.d <= 0 || b.w > 12 || b.d > 12)) {
    throw new PlacementError(400, 'Invalid Landing sample location or collision proxy dimensions.');
  }
  const entrances = value.entrances || [];
  if (!Array.isArray(entrances) || entrances.length > 6 || entrances.some(e => !e || typeof e.id !== 'string' ||
    e.id.length > 32 || ![e.inside,e.outside].every(p => Array.isArray(p) && p.length === 2 &&
      p.every(n => Number.isFinite(n) && Math.abs(n) < 130)))) throw new PlacementError(400, 'Invalid preview entrance anchors.');
  const grid = { x: Math.round((value.x! - 16) / step) * step, z: Math.round((value.z! - 16) / step) * step,
    rows: 81, cols: 81, step };
  try {
    const low = within(root, 'CODE/Prototypes/Lowmark');
    const dll = within(root, 'CODE/Prototypes/Lowmark/.work/bin/LowmarkHost.dll');
    const pack = within(root, '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json');
    const { stdout } = await run(process.platform === 'win32' ? 'pwsh.exe' : 'pwsh',
      ['-NoProfile', '-File', join(studio,'server/host-placement.ps1'), '-HostDll', dll, '-WorldRoot', low, '-Content', pack,
        '-Grid', JSON.stringify(grid)], { windowsHide: true, timeout: 26000, maxBuffer: 6_000_000 });
    const data = JSON.parse(stdout) as { bits: string; records: HostPoint[]; routes: Route[]; module: string };
    return { ...compareConnectivity(grid, data.bits, value.blockers, data.records, entrances, data.routes),
      provenance: 'Lowmark Nav.Legal from the installed build, sampled every 0.4 m. After uses isolated proposed static proxy footprints and 0.18 m clearance.',
      hostModule: data.module };
  } catch (err) {
    console.error('Construction navigation:', err instanceof Error ? err.message.slice(0, 480) : err);
    throw new PlacementError(503, 'Host sample unavailable. Build a compatible Lowmark host and layout, then retry.');
  }
}
