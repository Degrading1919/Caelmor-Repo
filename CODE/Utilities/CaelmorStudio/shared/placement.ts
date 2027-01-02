export type Transform = { x: number; z: number; offset: number; yaw: number };
export type Placement = { id: string; asset: string; transform: Transform; locked: boolean };
export type PlacementAsset = { id: string; name: string; category: string; source: string; size: [number, number, number]; requirement?: string };
export type PlacementState = {
  version: 1; frame: 'whisperflow-ground-relative'; sourceRevision: string; placements: Placement[];
};
export const starterId = 'decor:whisperflow:camp-spare-timber';
const kit = 'CODE/Prototypes/Lowmark/kit/props.js';
export const placementAssets: PlacementAsset[] = [
  { id: 'camp-timber', name: 'Camp spare timber stack', category: 'Storage', source: kit + ' · timberStack (Landing variant)', size: [.85, .42, 1.54] },
  { id: 'barrel', name: 'Oak barrel', category: 'Storage', source: kit + ' · barrel', size: [.61, .86, .61] },
  { id: 'crate', name: 'Wooden crate', category: 'Storage', source: kit + ' · crate', size: [.62, .45, .49] },
  { id: 'sack', name: 'Grain sack', category: 'Supplies', source: kit + ' · sack', size: [.65, .94, .52] },
  { id: 'bench', name: 'Wooden bench', category: 'Furniture', source: kit + ' · bench', size: [1.6, .55, .55] },
  { id: 'hurdle', name: 'Woven hurdle', category: 'Fences', source: kit + ' · hurdle', size: [1.87, 1, .16] },
  { id: 'basket', name: 'Woven basket', category: 'Storage', source: kit + ' · basket', size: [.67, .37, .67] },
  { id: 'slat-crate', name: 'Slatted crate', category: 'Storage', source: kit + ' · slatCrate', size: [.62, .44, .44] },
  { id: 'bucket', name: 'Wooden bucket', category: 'Supplies', source: kit + ' · bucket', size: [.44, .48, .44] },
  { id: 'trestle', name: 'Drying trestle', category: 'Workyard', source: kit + ' · trestle', size: [2.2, .92, .75] },
  { id: 'wheelbarrow', name: 'Wheelbarrow', category: 'Workyard', source: kit + ' · wheelbarrow', size: [1.55, .65, .62] },
  { id: 'log-pile', name: 'Stacked firewood', category: 'Workyard', source: kit + ' · logPile', size: [1.4, .7, .5] },
  { id: 'chair', name: 'Timber chair', category: 'Furniture', source: kit + ' · chair', size: [.5, .84, .46] },
  { id: 'table', name: 'Plank table', category: 'Furniture', source: kit + ' · table', size: [1.5, .81, .75] },
  { id: 'river-tree', name: 'River tree', category: 'Vegetation', source: 'CODE/Prototypes/Lowmark/kit/trees.js · riverTree',
    size: [12.77, 12.09, 11.02], requirement: 'Terrain contact. Decorative roots and trunk have no host collider in this draft.' },
  { id: 'stump', name: 'Cut stump', category: 'Vegetation', source: 'CODE/Prototypes/Lowmark/kit/trees.js · stump',
    size: [.85, .62, .81], requirement: 'Terrain contact. Decorative only.' }
];
export const transformsEqual = (a: Transform, b: Transform) =>
  a.x === b.x && a.z === b.z && a.offset === b.offset && a.yaw === b.yaw;
export type PlacementDiagnostic = { id: string; severity: 'Warning' | 'Error'; message: string };
export type HostPoint = { id: string; target: string; location: string; kind: string; catalogue?: string; availability?: string; generatedXZ?: [number, number];
  contentXZ?: [number, number]; currentLayoutXZ?: [number, number]; hostSnapMetres?: number; layoutSnapshotDifferenceMetres?: number; hostXZ: [number, number]; all?: string[]; none?: string[] };
export type HostPlacement = { version: 1; frame: string; worldHash: string; contentHash: string; hostModule: string;
  records: HostPoint[]; navigation: unknown[]; built: string; exportSource: string; freshness: string };
