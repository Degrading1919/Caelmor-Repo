import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { spawnSync } from 'node:child_process';
import sharp from 'sharp';
import { parse } from 'csv-parse/sync';
import { bounds, framePoint, mapPoint, type Atlas, type AtlasObject, type AtlasLayer, type Bounds, type Point } from '../shared/atlas.js';
import { within } from './catalogue.js';

const low = 'CODE/Prototypes/Lowmark/';
const controlsPath = 'CODE/Scripts/terrain_generation/lowmark_controls.json';
const terrainPath = 'MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy';
const packPath = '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json';
const worldPath = low + '.work/world.json';
const maskPath = 'CODE/Prototypes/LandingLive/walkable.bin';
const blockoutPath = 'MEDIA/Maps/Lowmark_Blockout/Whisperflow_Landing_Proposed_Blockout_Coordinates.csv';
const bankRules = low + 'Host/Progress.cs';
const landPath = 'CODE/Prototypes/Whisperflow/land.js';
const title = (id: string) => id.replace(/[_-]/g, ' ').replace(/\b\w/g, c => c.toUpperCase());

type Trace = { id: string; name?: string; xy?: Point; points?: Point[]; polygon?: Point[]; status?: string;
  placement_status?: string; half_width_m?: number; width_m?: number; water_level_m?: number };
type Controls = { world: { width_m: number; height_m: number; nominal_resolution_m: number }; settlements: Trace[];
  landmark_anchors: Trace[]; hydrology: { reaches: Trace[]; nodes: Trace[] }; routes: Trace[]; wetlands: Trace[]; floodplains: Trace[] };
type Nav = { kind: string; x0: number; z0: number; cols: number; rows: number; cell: number; claim: Bounds;
  envelope?: Bounds; walk?: Bounds[]; blocks?: Bounds[]; decks?: Bounds[]; water?: boolean };
type Location = { id: string; name: string; area: Bounds; frame: { origin: Point; angle: number }; nav: Nav;
  points: Record<string, Point>; respawn: Record<string, Point>; gates: Record<string, Point>; spawn?: Point;
  waypoints: Point[][]; anchor: Point; anchor_uv?: Point; quests: string[];
  atlasFeatures: [string, string, AtlasLayer, AtlasObject['geometry'], Point[], string, number | null][];
  atlasBuildings: [string, number, number, number, number, number, number | string][] };
type World = { frame: { extent: Point; K: number; datum: number }; locations: Location[];
  routes: { id: string; line: Point[]; half: number; kind: string }[]; rivers: { id: string; line: Point[]; half: Point[] }[] };
type RecordFields = { id: string; name?: string; kind?: string; x?: number; z?: number; nodeInstanceId?: number;
  target?: string; quest?: string; location?: string; label?: string };

const rect = ([w, s, e, n]: Bounds): Point[] => [[w, s], [e, s], [e, n], [w, n]];
const inset = ([x, z, w, h]: Bounds): Bounds => [x - w, z - h, x + w, z + h];
const withinRect = ([x, z]: Point, [w, s, e, n]: Bounds) => x >= w && x <= e && z >= s && z <= n;
const distance = ([x, z]: Point, [a, b]: Point) => Math.hypot(x - a, z - b);

function tryRead(root: string, file: string) {
  try { return readFileSync(within(root, file)); } catch { return undefined; }
}
function json<T>(root: string, file: string): T | undefined {
  const data = tryRead(root, file);
  if (data) return JSON.parse(data.toString('utf8').replace(/^\uFEFF/, '')) as T;
}
function extract(root: string, studio: string): World | undefined {
  const command = process.env.CAELMOR_STUDIO_PYTHON || (process.platform === 'win32' ? 'py' : 'python3');
  const result = spawnSync(command, ['-B', join(studio, 'server', 'atlas-layout.py'), root], {
    cwd: studio, encoding: 'utf8', timeout: 12000, maxBuffer: 8_000_000, windowsHide: true
  });
  if (result.status === 0) return JSON.parse(result.stdout) as World;
}

function readHeights(bytes: Buffer | undefined, cols: number, rows: number) {
  if (!bytes || bytes[0] !== 0x93 || bytes.toString('ascii', 1, 6) !== 'NUMPY' || bytes[6] !== 1) return;
  const offset = 10 + bytes.readUInt16LE(8);
  const header = bytes.toString('ascii', 10, offset);
  const size = header.includes("'descr': '<f8'") ? 8 : header.includes("'descr': '<f4'") ? 4 : 0;
  if (!size || !header.includes("'fortran_order': False") ||
    !header.includes("'shape': (" + rows + ', ' + cols + ')') || bytes.length !== offset + rows * cols * size) return;
  const at = (x: number, y: number) => offset + (y * cols + x) * size;
  return (x: number, y: number) => size === 8 ? bytes.readDoubleLE(at(x, y)) : bytes.readFloatLE(at(x, y));
}
function terrainImage(root: string, width: number, height: number, step: number) {
  const cols = width / step + 1, rows = height / step + 1;
  if (!Number.isInteger(cols) || !Number.isInteger(rows) || cols * rows > 2_000_000) return;
  const h = readHeights(tryRead(root, terrainPath), cols, rows);
  if (!h) return;
  const rgb = Buffer.alloc(cols * rows * 3);
  for (let y = 0; y < rows; y++) for (let x = 0; x < cols; x++) {
    const z = h(x, y);
    const dx = h(Math.min(cols - 1, x + 1), y) - h(Math.max(0, x - 1), y);
    const dy = h(x, Math.min(rows - 1, y + 1)) - h(x, Math.max(0, y - 1));
    const shade = Math.max(-25, Math.min(25, (dy - dx) * 1.25));
    const high = Math.max(0, Math.min(1, (z - 56) / 135));
    const i = ((rows - 1 - y) * cols + x) * 3;
    const contour = Math.floor(z / 10) !== Math.floor((z + dy / 2) / 10) ? -6 : 0;
    [48 + high * 75, 64 + high * 58, 48 + high * 52].forEach((value, c) =>
      rgb[i + c] = Math.max(0, Math.min(255, value + shade + contour)));
  }
  return () => sharp(rgb, { raw: { width: cols, height: rows, channels: 3 } }).png().toBuffer();
}
function bitAt(mask: Buffer, nav: Nav, [x, z]: Point) {
  const c = Math.round((x - nav.x0) / nav.cell), r = Math.round((z - nav.z0) / nav.cell);
  if (c < 0 || c >= nav.cols || r < 0 || r >= nav.rows) return false;
  const bit = r * nav.cols + c;
  return !!(mask[bit >> 3] & (1 << (bit & 7)));
}
function maskImage(mask: Buffer, nav: Nav) {
  const pixels = Buffer.alloc(nav.cols * nav.rows * 4);
  for (let i = 0; i < nav.cols * nav.rows; i++) if (mask[i >> 3] & (1 << (i & 7))) {
    pixels.set([100, 214, 169, 135], i * 4);
  }
  return () => sharp(pixels, { raw: { width: nav.cols, height: nav.rows, channels: 4 } }).png().toBuffer();
}
function roundEven(value: number) {
  const lo = Math.floor(value);
  return value - lo === .5 && lo % 2 === 0 ? lo : Math.round(value);
}

// Restrict projection to the baked claim. A ring that reaches an unknown cell
// cannot certify the host's nearest point across that boundary.
function snapMask(mask: Buffer, nav: Nav, [x, z]: Point): Point | undefined {
  const cx = roundEven(Math.fround(Math.fround(x) * 5));
  const cz = roundEven(Math.fround(Math.fround(z) * 5));
  for (let r = 0, best: Point | undefined, score = Infinity; r <= 80; r++) {
    for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i += Math.abs(j) === r ? 1 : 2 * r) {
      const p: Point = [(cx + i) / 5, (cz + j) / 5];
      if (!withinRect(p, nav.claim)) return;
      if (!bitAt(mask, nav, p)) continue;
      const d = distance(p, [x, z]);
      if (d < score) { best = p; score = d; }
    }
    if (score < (r + .5) * .2) return best;
  }
}

export function buildAtlas(root: string, studio: string) {
  const controls = json<Controls>(root, controlsPath);
  const width = controls?.world.width_m || 0, height = controls?.world.height_m || 0;
  const terrain = controls && terrainImage(root, width, height, controls.world.nominal_resolution_m);
  const notices: string[] = [];
  let snapshot: World | undefined;
  try { snapshot = json<World>(root, worldPath); }
  catch { notices.push('The local world snapshot is unreadable. Current sources remain available.'); }
  const generated = controls && extract(root, studio);
  const coherent = generated && generated.frame.extent[0] === width && generated.frame.extent[1] === height &&
    generated.frame.datum === 59.65 && Math.abs(generated.frame.K - Math.SQRT1_2) < 1e-10;
  const world = coherent ? generated : undefined;
  if (!controls) notices.push('Regional terrain controls are unavailable.');
  if (!terrain && controls) notices.push('The composite elevation array does not match the current regional grid or is unavailable.');
  if (!world) notices.push('Current layout extraction is unavailable. Check Python 3 and the Lowmark layout sources. Snapshot points, when present, are shown separately.');
  let pack: Record<string, RecordFields[]> | undefined;
  try { pack = json<Record<string, RecordFields[]>>(root, packPath); }
  catch { notices.push('Gameplay definitions are unreadable. Spatial positions are shown with layout identifiers.'); }
  const hostBankRules = tryRead(root, bankRules)?.toString('utf8') || '';
  const offsets = new Map([...hostBankRules.matchAll(/\["([\w-]+)"\]\s*=\s*\("([\w-]+)",\s*(-?[\d.]+)f,\s*(-?[\d.]+)f\)/g)]
    .map(match => [match[1], { target: match[2], dx: Number(match[3]), dz: Number(match[4]) }]));
  const targets = new Map((pack?.targets || []).map((row, i) => [row.id, { row, i }]));
  const actions = new Map<string, RecordFields[]>();
  for (const action of pack?.actions || []) if (action.target) {
    const list = actions.get(action.target) || [];
    list.push(action); actions.set(action.target, list);
  }
  const mask = tryRead(root, maskPath);
  const landing = world?.locations.find(l => l.id === 'whisperflow');
  const nav = landing?.nav;
  const usableMask = nav?.kind === 'mask' && mask?.length === Math.ceil(nav.cols * nav.rows / 8) ? mask : undefined;
  if (landing && !usableMask) notices.push('The Landing navigation mask is missing or has unexpected dimensions.');
  const objects: AtlasObject[] = [];
  const locations: Atlas['locations'] = [];
  const authored = world as (World & { authored: Record<string, Record<string, Point>> }) | undefined;
  const add = (id: string, name: string, layer: AtlasLayer, authority: AtlasObject['authority'], source: string,
    points: Point[], geometry: AtlasObject['geometry'], extra: Partial<AtlasObject> = {}) => {
    if (!points.length || !points.every(p => p.every(Number.isFinite))) return;
    const [w, s, e, n] = bounds(points);
    objects.push({ id, name, layer, authority, source, center: [(w + e) / 2, (s + n) / 2], geometry,
      points: geometry === 'point' ? undefined : points, ...extra });
  };
  if (controls) {
    const scaled = ([e, n]: Point): Point => [e * width, n * height];
    for (const [group, traces] of Object.entries({ settlements: controls.settlements, landmark_anchors: controls.landmark_anchors,
      routes: controls.routes, 'hydrology/reaches': controls.hydrology.reaches, 'hydrology/nodes': controls.hydrology.nodes,
      wetlands: controls.wetlands, floodplains: controls.floodplains })) {
      traces.forEach((v, i) => {
        const hydro = group.startsWith('hydrology') || !!v.polygon;
        add('plan:' + v.id, v.name || title(v.id), hydro ? 'Hydrology' : 'Planning', 'Planned', controlsPath,
          (v.polygon || v.points || (v.xy ? [v.xy] : [])).map(scaled), v.polygon ? 'polygon' : v.points ? 'line' : 'point',
          { pointer: '/' + group + '/' + i, width: v.width_m ?? (v.half_width_m === undefined ? undefined : v.half_width_m * 2),
            description: [v.status || v.placement_status, v.water_level_m === undefined ? '' : v.water_level_m + ' m modelled water level'].filter(Boolean).join(' · ') });
      });
    }
  }
  const blockout = tryRead(root, blockoutPath);
  if (blockout) try {
    const placements = parse(blockout, { bom: true, columns: true, skip_empty_lines: true }) as Record<string, string>[];
    for (const row of placements) {
      if (!row.world_x_east_m || !row.world_y_north_m || !row.quest_area || !row.name) continue;
      const center: Point = [Number(row.world_x_east_m), Number(row.world_y_north_m)];
      if (!withinRect(center, [0, 0, width, height])) continue;
      add('blockout:whisperflow:' + row.quest_area, row.name, 'Planning', 'Planned', blockoutPath, [center], 'point',
        { location: 'whisperflow', description: 'Proposed Blender blockout. ' + row.status_and_verification +
          (row.working_width_m && row.working_depth_m ? ' Working span ' + row.working_width_m + ' × ' + row.working_depth_m + ' m.' : '') });
    }
  } catch { notices.push('The proposed Landing blockout CSV could not be read.'); }

  for (const [group, lines] of Object.entries({ routes: world?.routes || [], rivers: world?.rivers || [] })) lines.forEach(row => {
    const river = 'half' in row && Array.isArray(row.half);
    add('runtime:' + row.id, title(row.id), river ? 'Hydrology' : 'Routes', 'Generated', low + 'layout/routes.py',
      row.line.map(mapPoint), 'line', { width: typeof row.half === 'number' ? row.half * 2 : undefined,
        description: river ? 'Generated river centreline. Local scene water and banks may differ.' : 'Generated connected-world route centreline.' });
  });
  for (const loc of world?.locations || []) {
    const path = low + 'locations/' + loc.id + '/layout.py';
    const settlement = 'world:location:' + loc.id;
    const projected = (p: Point) => mapPoint(framePoint(loc.frame, p));
    const footprint = rect(loc.area).map(projected);
    locations.push({ id: loc.id, name: loc.name, bounds: bounds(footprint), entity: settlement });
    add(settlement, loc.name, 'Settlements', 'Implemented', path, footprint, 'polygon',
      { center: mapPoint(loc.anchor), location: loc.id, catalogue: settlement, related: loc.quests.map(q => 'lowmark:quests:' + q),
        world: loc.anchor, local: loc.anchor_uv ?? [0, 0], description: 'Location coverage and builder anchor. Coverage is not a building footprint.' });
    for (const [id, at] of Object.entries(loc.points)) {
      const t = targets.get(id);
      const matches = actions.get(id) || [];
      const enemies = (pack?.enemies || []).filter(e => e.target === id);
      const banks = (pack?.banks || []).filter(b => b.target === id);
      const kind = t?.row.kind;
      const layer = kind === 'npc' ? 'Characters' : enemies.length ? 'Enemies' : t?.row.nodeInstanceId ||
        matches.some(a => a.kind === 'gather') ? 'Resources' : kind === 'area' ? 'Quest sites' : 'Interactions';
      const old = snapshot?.locations.find(l => l.id === loc.id)?.points[id];
      const runtime = loc.id === 'whisperflow' && usableMask ? snapMask(usableMask, loc.nav, at) : undefined;
      const placeholder = t && typeof t.row.x === 'number' && typeof t.row.z === 'number' ?
        ' Gameplay pack X/Z ' + t.row.x + ', ' + t.row.z + ' are overridden on host load.' : '';
      add('point:' + loc.id + ':' + id, t?.row.name || title(id), layer, 'Authored', path, [mapPoint(at)], 'point',
        { location: loc.id, local: authored?.authored[loc.id]?.[id], world: at, snapshot: old, runtime,
          catalogue: t ? 'lowmark:targets:' + id : undefined,
          related: [...new Set([...loc.quests, ...matches.flatMap(a => a.quest || [])])].map(q => 'lowmark:quests:' + q).concat(
            enemies.map(e => 'lowmark:enemies:' + e.id), banks.map(b => 'lowmark:banks:' + b.id)),
          description: 'Authored placement transformed into runtime X/Z before host navigation snapping.' + placeholder });
    }
    for (const bank of pack?.banks || []) {
      if (bank.location !== loc.id) continue;
      const rule = offsets.get(bank.id);
      const target = bank.target || rule?.target;
      const base = target ? loc.points[target] : loc.anchor;
      if (!base) continue;
      const snappedBase = loc.id === 'whisperflow' && usableMask && target ? snapMask(usableMask, loc.nav, base) : undefined;
      const from = snappedBase || base;
      const candidate: Point = !bank.target && rule ? [from[0] + rule.dx, from[1] + rule.dz] : from;
      const runtime = loc.id === 'whisperflow' && usableMask && (snappedBase || !target) ?
        bank.target ? snappedBase : snapMask(usableMask, loc.nav, candidate) : undefined;
      add('bank:' + loc.id + ':' + bank.id, bank.name || title(bank.id), 'Interactions', runtime ? 'Implemented' : 'Generated',
        bankRules, [mapPoint(candidate)], 'point', { catalogue: 'lowmark:banks:' + bank.id, location: loc.id, world: candidate,
          runtime, related: [settlement, ...(target ? ['lowmark:targets:' + target] : [])],
          description: runtime ? 'Host bank placement rule projected through the baked Landing mask.' :
            'Bank placement rule input. Final position depends on host navigation snapping.' });
    }
    for (const [id, name, layer, geometry, vertices, file, width] of loc.atlasFeatures) {
      const featureSource = file === 'land.js' ? landPath : low + 'locations/' + loc.id + '/' + file;
      add('feature:' + loc.id + ':' + id, name, layer, 'Implemented', featureSource, vertices.map(projected), geometry,
        { location: loc.id, related: [settlement], width: width ?? undefined,
          description: 'Local presentation geometry used by the settlement renderer.' });
    }
    const buildings = loc.atlasBuildings;
    buildings.forEach(([kind, u, v, hw, hd, angle, seed]) => {
      const center = (p: Point) => projected(framePoint({ origin: [u, v], angle }, p));
      const id = 'building:' + loc.id + ':' + seed;
      const labels: Record<string, string> = { toll: 'Tollpost shelter', crew: 'Crew shelter', grain: 'Grain holding shed',
        hut: 'Hut', boat: 'Boat shelter', shelter: 'Flood shelter', lamb: 'Drowned Lamb', tower: 'Bell tower' };
      const primary = loc.id === 'whisperflow' ? landPath : path;
      add(id, labels[kind] || title(kind), 'Buildings', loc.id === 'brookhollow' ? 'Generated' : 'Implemented', primary,
        rect([-hw, -hd, hw, hd]).map(center), 'polygon', {
          location: loc.id, catalogue: 'atlas:' + id, local: [u, v], world: framePoint(loc.frame, [u, v]),
          related: [settlement], description: 'Main footprint from the location assembly. Roof overhangs, annexes and collision are separate.',
          alternate: loc.id === 'greyharrow' && kind === 'gatehouse'
            ? { points: rect([-7.2, -2.6, 7.2, 2.6]).map(center), source: low + 'locations/greyharrow/town.js', label: 'Rendered 14.4 m gatehouse span (authored 7.5 m)' }
            : undefined
        });
    });
    for (const [kind, coordinates] of Object.entries({ Gate: loc.gates, Respawn: loc.respawn, Spawn: loc.spawn ? { spawn: loc.spawn } : {} })) {
      for (const [key, point] of Object.entries(coordinates)) add(kind + ':' + loc.id + ':' + key, kind + ' · ' + title(key), 'Navigation',
        'Authored', path, [mapPoint(point)], 'point', { location: loc.id, world: point, related: [settlement] });
    }
    loc.waypoints.forEach((line, i) => add('way:' + loc.id + ':' + i, 'Waypoint chain ' + (i + 1), 'Navigation',
      'Generated', path, line.map(mapPoint), 'line', { location: loc.id }));
    const navAreas = { envelope: loc.nav.envelope ? [loc.nav.envelope] : [], walk: (loc.nav.walk || []).map(inset),
      decks: (loc.nav.decks || []).map(inset), blocks: (loc.nav.blocks || []).map(inset) };
    for (const [kind, areas] of Object.entries(navAreas)) areas.forEach((area, i) =>
      add('nav:' + loc.id + ':' + kind + ':' + i, title(kind) + ' ' + (i + 1), kind === 'blocks' ? 'Collision' : 'Navigation',
        'Generated', path, rect(area).map(projected), 'polygon', { location: loc.id, description: loc.nav.water ?
          'Area rule input. Host water exclusion and deck exceptions also apply.' : 'Area rule input.' }));
  }
  for (const [i, loc] of (snapshot?.locations || []).entries()) for (const [id, point] of Object.entries(loc.points)) {
    const object = objects.find(o => o.id === 'point:' + loc.id + ':' + id);
    if (object && distance(object.world!, point) < .001) continue;
    add('snapshot:' + loc.id + ':' + id, targets.get(id)?.row.name || title(id), 'Snapshot', 'Generated', worldPath,
      [mapPoint(point)], 'point', { location: loc.id, world: point, pointer: '/locations/' + i + '/points/' + id,
        catalogue: object?.catalogue, description: 'Local build snapshot. It may predate source edits and is upstream of host snapping.' });
  }
  for (const obj of objects) {
    if (!obj.catalogue && obj.geometry === 'point') obj.catalogue = 'atlas:' + obj.id;
  }
  const imageOnce = (image: (() => Promise<Buffer>) | undefined) => {
    if (!image) return;
    let encoded: Promise<Buffer> | undefined;
    return () => encoded ??= image();
  };
  return {
    data: { width, height, terrain: !!terrain, notices, locations, objects, step: controls?.world.nominal_resolution_m,
      inspection: !!tryRead(root, low + 'locations/whisperflow/location.js') && !!tryRead(root, landPath) &&
        !!tryRead(root, 'CODE/Prototypes/Whisperflow/bend.bin'),
      mask: usableMask && nav ? { origin: [nav.x0 - nav.cell / 2, nav.z0 - nav.cell / 2], cols: nav.cols, rows: nav.rows, cell: nav.cell } : undefined } as Atlas,
    terrain: imageOnce(terrain), mask: imageOnce(usableMask && nav ? maskImage(usableMask, nav) : undefined)
  };
}
