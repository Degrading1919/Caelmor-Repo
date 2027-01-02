export type V3 = [number, number, number];
export type PartKind = 'post' | 'beam' | 'brace' | 'brace-braced' | 'floor' | 'wall' | 'roof';
export type RoofKind = 'thatch' | 'boards';
export type Component = { id: string; slot?: string; kind: PartKind; at: V3; yaw: number; size: V3; locked?: boolean; override?: boolean;
  connected?: { component: string; socket: string; ownSocket: string } };
export type Footprint = { bays: number; bay: number; depth: number; height: number; roof: RoofKind };
export type Assembly = { id: string; name: string; at: V3; yaw: number; footprint?: Footprint; parts: Component[]; omitted: string[]; locked?: boolean };
export const defaultFootprint: Footprint = { bays: 2, bay: 2.8, depth: 3.6, height: 2.4, roof: 'thatch' };
export const kinds: Record<PartKind, { name: string; category: string; size: V3; source: string }> = {
  post: { name: 'Oak upright', category: 'Frame', size: [.2, 2.4, .2], source: 'Lowmark Mesher · oak' },
  beam: { name: 'Timber beam', category: 'Frame', size: [2.8, .22, .2], source: 'Lowmark Mesher · oak' },
  brace: { name: 'Swept knee brace', category: 'Supports', size: [.77, .67, .12], source: 'Lowmark Mesher · oak' },
  'brace-braced': { name: 'Double knee brace', category: 'Supports', size: [.77, .67, .12], source: 'Lowmark Mesher · oak and iron' },
  floor: { name: 'Plank deck bay', category: 'Surfaces', size: [2.8, .12, 3.6], source: 'Lowmark Mesher · metric plank UV' },
  wall: { name: 'Planked rear panel', category: 'Surfaces', size: [2.8, 2.06, .12], source: 'Lowmark Mesher · oak' },
  roof: { name: 'Gabled roof bay', category: 'Roof', size: [2.8, 1.0, 3.6], source: 'Lowmark masonry.roof · thatch / boards' }
};
const fixed = (n: number) => Number(n.toFixed(5));
const equal = (a: V3, b: V3) => a.every((v, i) => Math.abs(v - b[i]) < 1e-5);
export function rotated([x, y, z]: V3, yaw: number): V3 {
  const a = yaw * Math.PI / 180;
  return [fixed(x * Math.cos(a) + z * Math.sin(a)), y, fixed(z * Math.cos(a) - x * Math.sin(a))];
}
export function world(a: Assembly, p: V3): V3 {
  const r = rotated(p, a.yaw);
  return [a.at[0] + r[0], a.at[1] + r[1], a.at[2] + r[2]];
}
export function sockets(c: Component): { id: string; at: V3 }[] {
  const [x, y, z] = c.size;
  const offsets: { id: string; at: V3 }[] = c.kind === 'post' ?
    [{ id: 'foot', at: [0, 0, 0] }, { id: 'head', at: [0, y, 0] }, { id: 'brace', at: [0, y - .67, 0] }] :
    c.kind === 'brace' || c.kind === 'brace-braced' ?
    [{ id: 'foot', at: [-x / 2, 0, 0] }, { id: 'head', at: [x / 2, y, 0] }] :
    [{ id: 'left', at: [-x / 2, 0, 0] }, { id: 'right', at: [x / 2, 0, 0] },
      { id: 'back', at: [0, 0, -z / 2] }, { id: 'front', at: [0, 0, z / 2] }];
  return offsets.map(s => ({ id: s.id, at: rotated(s.at, c.yaw).map((n, i) => fixed(n + c.at[i])) as V3 }));
}
export function validFootprint(f: Footprint) {
  return !!f && Number.isInteger(f.bays) && f.bays >= 1 && f.bays <= 6 &&
    f.bay >= 1.8 && f.bay <= 4 && f.depth >= 2.4 && f.depth <= 5 && f.height >= 2 && f.height <= 3.4 &&
    ['thatch', 'boards'].includes(f.roof);
}
function slots(id: string, f: Footprint): Component[] {
  const parts: Component[] = [];
  function add(slot: string, kind: PartKind, at: V3, size: V3, yaw = 0) { parts.push({ id: id + '/' + slot, slot, kind, at, size, yaw }); }
  const { bays, bay, height, depth } = f, l = -depth / 2, r = depth / 2;
  for (let i = 0; i <= bays; i++) {
    const x = fixed(i * bay);
    add('post/back/' + i, 'post', [x, 0, l], [.2, height, .2]);
    add('post/front/' + i, 'post', [x, 0, r], [.2, height, .2]);
    add('tie/' + i, 'beam', [x, height - .13, 0], [depth, .22, .2], 90);
  }
  for (let i = 0; i < bays; i++) {
    const x = fixed((i + .5) * bay);
    add('deck/' + i, 'floor', [x, .02, 0], [bay, .12, depth]);
    add('eave/back/' + i, 'beam', [x, height - .12, l], [bay, .22, .2]);
    add('eave/front/' + i, 'beam', [x, height - .12, r], [bay, .22, .2]);
    add('rear/' + i, 'wall', [x, .14, l], [bay - .2, height - .28, .12]);
    add('roof/' + i, 'roof', [x, height, 0], [bay, 1, depth]);
    add('brace/front/' + i, 'brace', [fixed(i * bay + .385), height - .77, r], [.77, .67, .12]);
    add('brace/back/' + i, 'brace', [fixed(i * bay + .385), height - .77, l], [.77, .67, .12]);
  }
  return parts;
}
export function resize(a: Assembly, f: Footprint): { assembly?: Assembly; conflicts: string[] } {
  if (!validFootprint(f)) return { conflicts: ['Bay count or dimensions are outside the supported prototype range.'] };
  if (a.locked) return { conflicts: ['Unlock the assembly before resizing.'] };
  const priorSlots = new Map((a.footprint ? slots(a.id, a.footprint) : []).map(p => [p.slot!, p]));
  const nextSlots = slots(a.id, f);
  const proposed = new Map(nextSlots.map(p => [p.slot!, p]));
  const prior = new Map(a.parts.filter(p => p.slot).map(p => [p.slot!, p]));
  const conflicts: string[] = [];
  for (const p of a.parts) {
    if (!p.slot) continue;
    const next = proposed.get(p.slot), before = priorSlots.get(p.slot);
    const changes = !next || (before && (!equal(before.at, next.at) || !equal(before.size, next.size) ||
      (p.kind === 'roof' && a.footprint?.roof !== f.roof)));
    if (changes && (p.locked || p.override)) conflicts.push(p.slot + ' carries a locked or manual change in an affected bay.');
  }
  for (const p of a.parts.filter(p => p.connected)) {
    const target = a.parts.find(q => q.id === p.connected!.component);
    if (!target?.slot) continue;
    const before = priorSlots.get(target.slot), next = proposed.get(target.slot);
    if (!next || (before && (!equal(before.at, next.at) || !equal(before.size, next.size)))) {
      conflicts.push(p.id + ' is attached to a socket that would move or disappear.');
    }
  }
  if (conflicts.length) return { conflicts };
  return { assembly: { ...a, footprint: { ...f }, parts: [
    ...nextSlots.filter(p => !a.omitted.includes(p.slot!)).map(p => {
      const old = prior.get(p.slot!);
      return old?.locked || old?.override ? old : p;
    }), ...a.parts.filter(p => !p.slot)
  ] }, conflicts: [] };
}
export function duplicate(a: Assembly, id: string, transform: Pick<Assembly, 'at' | 'yaw'>): Assembly {
  const remap = new Map(a.parts.map((p, i) => [p.id, id + '/' + (p.slot || 'manual-' + i)]));
  return { ...structuredClone(a), ...transform, id, parts: a.parts.map(p => ({ ...structuredClone(p), id: remap.get(p.id)!,
    connected: p.connected ? { ...p.connected, component: remap.get(p.connected.component)! } : undefined })) };
}
export function snap(part: Component, own: string, target: Component, to: string): Component | undefined {
  const a = sockets(part).find(s => s.id === own), b = sockets(target).find(s => s.id === to);
  if (!a || !b || part.id === target.id) return;
  return { ...part, at: part.at.map((n, i) => fixed(n + b.at[i] - a.at[i])) as V3,
    connected: { component: target.id, socket: to, ownSocket: own }, override: part.slot ? true : part.override };
}
export function diagnostics(assemblies: Assembly[]) {
  const messages: string[] = [], ids = new Set<string>();
  const id = (value: string) => { if (ids.has(value)) messages.push('Duplicate identity ' + value); ids.add(value); };
  for (const a of assemblies) {
    id(a.id);
    for (const p of a.parts) {
      id(p.id);
      if (p.connected) {
        const b = a.parts.find(q => q.id === p.connected!.component);
        const x = sockets(p).find(s => s.id === p.connected!.ownSocket), y = b && sockets(b).find(s => s.id === p.connected!.socket);
        if (!x || !y || !equal(x.at, y.at)) messages.push('Disconnected socket on ' + (p.slot || p.id));
      }
    }
  }
  return messages;
}
export function placementDocument(assemblies: Assembly[]) {
  return {
    version: 1, stage: 'proposal-fixture', frame: 'lowmark-runtime-xz-y-up-metres', location: 'whisperflow',
    instances: assemblies.flatMap(a => [
      { id: a.id, asset: 'lowmark:covered-shed-assembly', parent: null,
        transform: { translation: a.at, rotationDegrees: [0, a.yaw, 0], scale: [1, 1, 1] },
        attachment: { type: 'terrain', policy: 'height-offset' },
        collision: { mode: 'none' }, navigation: { mode: 'none' }, interactions: [],
        overrides: { locked: !!a.locked, omittedSlots: a.omitted },
        provenance: { provider: 'studio-construction-fixture', recipe: a.footprint || null } },
      ...a.parts.map(p => ({
        id: p.id, asset: 'lowmark:construction:' + p.kind, parent: a.id,
        transform: { translation: p.at, rotationDegrees: [0, p.yaw, 0], scale: [1, 1, 1] },
        attachment: p.connected ? { type: 'socket', ...p.connected } : { type: 'parent-local' },
        materialVariant: p.kind === 'roof' ? a.footprint?.roof || 'thatch' : null,
        dimensions: p.size,
        collision: { mode: ['post', 'wall'].includes(p.kind) ? 'preview-proxy' : 'none' },
        navigation: { mode: ['post', 'wall'].includes(p.kind) ? 'check-obstruction' : 'none' },
        interactions: [], overrides: { locked: !!p.locked, manual: !!p.override || !p.slot },
        provenance: { provider: 'studio-construction-fixture', slot: p.slot || null }
      }))
    ])
  };
}
