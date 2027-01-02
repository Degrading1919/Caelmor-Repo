import { useEffect, useRef, useState } from 'react';
import { Compass, Minus, Plus } from 'lucide-react';
import { bounds, mapPoint, sector, type Atlas, type AtlasLayer, type AtlasObject, type Bounds, type Point } from '../shared/atlas.js';

export type View = { center: Point; width: number };
export const colors: Record<AtlasLayer, string> = {
  Terrain: '#828c66', Sectors: '#d0bba0', Quadrants: '#c4aa7b', Planning: '#e5b57e', Hydrology: '#74b9c1',
  Routes: '#e8d0a5', Settlements: '#f3dab3', Buildings: '#ba9470', Characters: '#f5dc9b', Interactions: '#a8d4e1',
  Enemies: '#efa49a', Resources: '#a7d79e', 'Quest sites': '#d9b8f1', Navigation: '#9cdbb4', Collision: '#f29580', Snapshot: '#cb9fee'
};
const points = (p: Point[]) => p.map(([x, n]) => x + ',' + -n).join(' ');
const intersects = ([w, s, e, n]: Bounds, [x0, y0, x1, y1]: Bounds) => e >= x0 && x1 >= w && n >= y0 && y1 >= s;

export function MapDrawing({ data, visible, view, resize, select, selected, layers, labels, zoom, move }: {
  data: Atlas; visible: { object: AtlasObject; area: Bounds }[]; view: View; resize: (aspect: number) => void;
  select: (object: AtlasObject) => void; selected?: AtlasObject; layers: AtlasLayer[]; labels: boolean;
  zoom: (factor: number, around?: Point) => void; move: (dx: number, dy: number) => void;
}) {
  const svg = useRef<SVGSVGElement>(null);
  const [size, setSize] = useState([1000, 650]);
  const [cursor, setCursor] = useState<Point>();
  const drag = useRef<{ x: number; y: number; distance: number; id: number } | null>(null);
  const suppress = useRef(false);
  const sx = view.width / size[0], h = sx * size[1], [cx, cy] = view.center;
  const left = cx - view.width / 2, top = -cy - h / 2;
  const box: Bounds = [left, -top - h, left + view.width, -top];
  const local = (x: number, y: number): Point => {
    const rect = svg.current!.getBoundingClientRect();
    return [left + (x - rect.left) * sx, -top - (y - rect.top) * sx];
  };
  const latest = useRef({ local, zoom, resize });
  latest.current = { local, zoom, resize };
  useEffect(() => {
    const target = svg.current!;
    const observer = new ResizeObserver(([entry]) => {
      const { width, height } = entry.contentRect;
      if (width > 0 && height > 0) { setSize([width, height]); latest.current.resize(width / height); }
    });
    function wheel(e: WheelEvent) {
      e.preventDefault();
      latest.current.zoom(Math.exp(Math.max(-350, Math.min(350, e.deltaY)) * .0016), latest.current.local(e.clientX, e.clientY));
    }
    observer.observe(target);
    target.addEventListener('wheel', wheel, { passive: false });
    return () => { observer.disconnect(); target.removeEventListener('wheel', wheel); };
  }, []);
  const inView = visible.filter(({ object, area }) => object.id === selected?.id || intersects(area, box))
    .map(({ object }) => object)
    .filter(o => view.width < 950 || o.id === selected?.id || ['Hydrology', 'Routes', 'Planning', 'Settlements'].includes(o.layer));
  const scale = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000].filter(n => n / sx <= 116).at(-1) || 1;
  const sectorName = cursor && sector(cursor, data.width, data.height);
  const grid = layers.includes('Sectors');
  const step = data.step || 0;
  const quadrants = layers.includes('Quadrants') && view.width < 4400;
  const mask = data.mask;
  const maskOrigin = mask && mapPoint(mask.origin);
  return <div className="atlas-map">
    <svg ref={svg} aria-label="Lowmark interactive map" tabIndex={0} viewBox={[left, top, view.width, h].join(' ')}
      onKeyDown={e => {
        if (e.target !== e.currentTarget) return;
        if (e.key === '+' || e.key === '=') zoom(.75);
        else if (e.key === '-') zoom(1.33);
        else {
          const delta: Record<string, Point> = { ArrowLeft: [45, 0], ArrowRight: [-45, 0], ArrowUp: [0, 45], ArrowDown: [0, -45] };
          if (!delta[e.key]) return;
          move(delta[e.key][0] * sx, delta[e.key][1] * sx);
        }
        e.preventDefault();
      }}
      onPointerDown={e => {
        if (e.button !== 0) return;
        suppress.current = false;
        drag.current = { x: e.clientX, y: e.clientY, distance: 0, id: e.pointerId };
      }}
      onPointerMove={e => {
        setCursor(local(e.clientX, e.clientY));
        if (!drag.current) return;
        const delta = drag.current, dx = e.clientX - delta.x, dy = e.clientY - delta.y;
        delta.distance += Math.hypot(dx, dy);
        if (delta.distance > 4) {
          suppress.current = true;
          if (!e.currentTarget.hasPointerCapture(delta.id)) e.currentTarget.setPointerCapture(delta.id);
          move(dx * sx, dy * sx);
        }
        delta.x = e.clientX; delta.y = e.clientY;
      }}
      onPointerUp={() => { drag.current = null; }}
      onPointerCancel={() => { drag.current = null; }}
      onPointerLeave={() => { setCursor(undefined); if (!suppress.current) drag.current = null; }}>
      <defs>
        <clipPath id="atlas-terrain-frame"><rect x="0" y={-data.height} width={data.width} height={data.height}/></clipPath>
        <pattern id="atlas-sector-grid" patternUnits="userSpaceOnUse" width="384" height="384">
          <path d="M384 0H0V384" fill="none" stroke="#d7bd8e" strokeOpacity=".33" strokeWidth={sx * 1.35}/>
        </pattern>
        <pattern id="atlas-quadrant-grid" patternUnits="userSpaceOnUse" width="192" height="192">
          <path d="M192 0H0V192" fill="none" stroke="#e0c796" strokeOpacity=".42" strokeWidth={sx} strokeDasharray={3 * sx}/>
        </pattern>
      </defs>
      <rect x="0" y={-data.height} width={data.width} height={data.height} fill="#30382e" stroke="#aa9777" strokeWidth={sx}/>
      {layers.includes('Terrain') && data.terrain && <image href="/api/atlas/terrain" x={-step / 2} y={-data.height - step / 2}
        width={data.width + step} height={data.height + step} clipPath="url(#atlas-terrain-frame)" preserveAspectRatio="none"/>}
      {quadrants && <rect x="0" y={-data.height} width={data.width} height={data.height} fill="url(#atlas-quadrant-grid)" pointerEvents="none"/>}
      {grid && <rect x="0" y={-data.height} width={data.width} height={data.height} fill="url(#atlas-sector-grid)" pointerEvents="none"/>}
      {grid && view.width > 750 && Array.from({ length: Math.floor(data.width / 384) }, (_, col) =>
        Array.from({ length: Math.floor(data.height / 384) }, (_, row) =>
          <text key={col + ':' + row} x={col * 384 + 12 * sx} y={-(row + 1) * 384 + 18 * sx} fill="#edddba"
            opacity=".52" fontSize={11 * sx} pointerEvents="none">{String.fromCharCode(65 + col)}{String(row + 1).padStart(2, '0')}</text>))}
      {mask && maskOrigin && layers.includes('Navigation') && view.width < 650 && <image href="/api/atlas/mask"
        width={mask.cols * mask.cell} height={mask.rows * mask.cell} imageRendering="pixelated"
        transform={'matrix(' + [Math.SQRT1_2, -Math.SQRT1_2, Math.SQRT1_2, Math.SQRT1_2, maskOrigin[0], -maskOrigin[1]].join(' ') + ')'}
        pointerEvents="none"/>}
      {[...inView].sort((a, b) => Number(a.id === selected?.id) - Number(b.id === selected?.id) ||
        Number(a.geometry === 'point') - Number(b.geometry === 'point')).map(o => {
        const chosen = selected?.id === o.id, paint = chosen ? '#fff2c8' : colors[o.layer];
        const [x, n] = o.center, y = -n, big = o.layer === 'Settlements';
        const showLabel = labels && (chosen || big || (view.width < 115 && ['Buildings', 'Characters'].includes(o.layer)) ||
          (o.layer === 'Planning' && o.geometry === 'point' && (view.width < 1600 || ['plan:crestbridge', 'plan:ashenstead', 'plan:reedmere'].includes(o.id))));
        const dash = o.authority === 'Planned' ? 4 * sx + ' ' + 3 * sx : o.layer === 'Snapshot' ? 2 * sx + ' ' + 3 * sx : undefined;
        const selectable = !['Collision', 'Navigation'].includes(o.layer) || o.geometry === 'point';
        return <g key={o.id} data-id={o.id} className={selectable ? 'atlas-object' : undefined}
          role={selectable ? 'button' : undefined} aria-label={selectable ? o.name + ' · ' + o.id : undefined}
          tabIndex={selectable && (chosen || big) ? 0 : undefined}
          onClick={selectable ? e => { e.stopPropagation(); if (!suppress.current) select(o); } : undefined}
          onKeyDown={selectable ? e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); select(o); } } : undefined}>
          {o.geometry === 'polygon' && <polygon points={points(o.points!)} fill={paint}
            fillOpacity={o.layer === 'Buildings' ? (chosen ? '.76' : '.55') : o.layer === 'Collision' ? '.24' : o.layer === 'Routes' || o.layer === 'Hydrology' ? '.23' : '.09'}
            stroke={paint} strokeOpacity={chosen || o.layer === 'Buildings' ? '.95' : '.55'}
            strokeWidth={(chosen ? 2.2 : 1.1) * sx} strokeDasharray={dash} pointerEvents={selectable ? undefined : 'none'}/>}
          {o.geometry === 'line' && <><polyline points={points(o.points!)} stroke="transparent" strokeWidth={11 * sx} fill="none" pointerEvents={selectable ? 'stroke' : 'none'}/>
            <polyline points={points(o.points!)} stroke={paint} fill="none" strokeOpacity={chosen ? '1' : '.78'}
              pointerEvents="none" strokeLinejoin="round" strokeLinecap="round"
              strokeWidth={Math.max((chosen ? 2.6 : o.layer === 'Hydrology' ? 1.7 : 1.35) * sx,
                o.authority === 'Planned' ? 0 : Math.min(o.width || 0, 18) * .52)}
              strokeDasharray={dash}/></>}
          {(o.geometry === 'point' || big) && <g transform={'translate(' + x + ' ' + y + ') scale(' + sx + ')'}>
            <circle r={big ? 10 : 8} fill="transparent"/>
            {o.layer === 'Characters' ? <path d="M0 -6L5 0 0 6 -5 0Z" fill={paint} stroke="#22251e" strokeWidth="1.4"/>
              : <circle r={big ? 6.5 : chosen ? 5.5 : 3.6} fill={o.authority === 'Planned' ? '#495243' : paint}
                stroke={o.authority === 'Planned' ? paint : '#22251e'} strokeWidth="1.45"/>}
            {chosen && <circle r="9" fill="none" stroke={paint} strokeWidth="1"/>}
          </g>}
          {chosen && o.alternate && <polygon points={points(o.alternate.points)} stroke="#9ed6dc" fill="none"
            strokeWidth={sx * 2} strokeDasharray={sx * 4} pointerEvents="none"/>}
          {chosen && o.runtime && (() => {
            const [a, b] = mapPoint(o.runtime);
            return <g pointerEvents="none"><path d={`M${x},${y}L${a},${-b}`} stroke="#9edac5" strokeWidth={sx}/>
              <circle cx={a} cy={-b} r={2.5 * sx} fill="#9edac5" stroke="#263b33" strokeWidth={sx}/></g>;
          })()}
          {showLabel && <text x={x + (big ? 12 : 8) * sx} y={y - (o.geometry === 'polygon' && !big ? 4 : 7) * sx}
            fontSize={(big ? 14 : 11) * sx} fontWeight={big || chosen ? 700 : 500} paintOrder="stroke"
            stroke="#262921" strokeWidth={sx * 3.6} fill={paint} pointerEvents="none">{o.name}</text>}
        </g>;
      })}
    </svg>
    <div className="atlas-compass"><b>N</b><Compass size={25}/></div>
    <div className="atlas-zoom"><button aria-label="Zoom in" onClick={() => zoom(.72)}><Plus size={17}/></button>
      <button aria-label="Zoom out" onClick={() => zoom(1.38)}><Minus size={17}/></button></div>
    <div className="atlas-map-bottom"><span>{cursor ? 'E ' + cursor[0].toFixed(1) + ' · N ' + cursor[1].toFixed(1) + ' m' : 'East / north · metres'}
      {sectorName ? ' · ' + sectorName : ''}</span><span className="atlas-scale" style={{ width: scale / sx }}>{scale} m</span></div>
  </div>;
}
export const objectBounds = (o: AtlasObject) => bounds(o.points || [o.center]);
