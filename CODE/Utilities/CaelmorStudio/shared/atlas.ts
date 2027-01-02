export type Point = [number, number];
export type Bounds = [number, number, number, number];
export type AtlasLayer = 'Terrain' | 'Sectors' | 'Quadrants' | 'Planning' | 'Hydrology' | 'Routes' | 'Settlements' |
  'Buildings' | 'Characters' | 'Interactions' | 'Enemies' | 'Resources' | 'Quest sites' | 'Navigation' | 'Collision' | 'Snapshot';
export type AtlasAuthority = 'Planned' | 'Authored' | 'Generated' | 'Implemented';
export type AtlasObject = {
  id: string; name: string; location?: string; layer: AtlasLayer; authority: AtlasAuthority;
  center: Point; geometry: 'point' | 'line' | 'polygon'; points?: Point[]; width?: number;
  source: string; pointer?: string; catalogue?: string; related?: string[]; description?: string;
  local?: Point; world?: Point; snapshot?: Point; runtime?: Point; alternate?: { points: Point[]; source: string; label: string };
};
export type Atlas = {
  width: number; height: number; step?: number; terrain: boolean; mask?: { origin: Point; cols: number; rows: number; cell: number };
  notices: string[]; objects: AtlasObject[]; locations: { id: string; name: string; bounds: Bounds; entity: string }[];
  inspection: boolean;
};

const k = Math.SQRT1_2;
export function mapPoint([x, z]: Point): Point { return [2342 + (x + z) * k, 282 + (x - z) * k]; }
export function worldPoint([e, n]: Point): Point { return [(e - 2342 + n - 282) * k, (e - 2342 - n + 282) * k]; }
export function framePoint({ origin, angle }: { origin: Point; angle: number }, [u, v]: Point): Point {
  const c = Math.cos(angle), s = Math.sin(angle);
  return [origin[0] + u * c - v * s, origin[1] + u * s + v * c];
}
export function sector([e, n]: Point, width: number, height: number) {
  if (e < 0 || n < 0 || e >= width || n >= height) return;
  return String.fromCharCode(65 + Math.floor(e / 384)) + String(Math.floor(n / 384) + 1).padStart(2, '0') +
    '.' + (n % 384 >= 192 ? 'N' : 'S') + (e % 384 >= 192 ? 'E' : 'W');
}
export function bounds(points: Point[]): Bounds {
  return points.reduce<Bounds>(([w, s, e, n], [x, y]) => [Math.min(w, x), Math.min(s, y), Math.max(e, x), Math.max(n, y)],
    [Infinity, Infinity, -Infinity, -Infinity]);
}
export const atlasLayers: AtlasLayer[] = ['Terrain', 'Sectors', 'Quadrants', 'Planning', 'Hydrology', 'Routes', 'Settlements',
  'Buildings', 'Characters', 'Interactions', 'Enemies', 'Resources', 'Quest sites', 'Navigation', 'Collision', 'Snapshot'];
