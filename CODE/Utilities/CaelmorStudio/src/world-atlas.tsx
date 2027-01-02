import { useEffect, useMemo, useRef, useState } from 'react';
import { Box, ChevronRight, Crosshair, Layers3, MapPin, Search } from 'lucide-react';
import { atlasLayers, type Atlas, type AtlasLayer, type AtlasObject, type Bounds, type Point } from '../shared/atlas.js';
import type { HostPlacement, Placement } from '../shared/placement.js';
import type { Detail, Entry, Note } from '../shared/types.js';
import { api, message, request } from './api.js';
import { Inspector } from './detail.js';
import { Review } from './review.js';
import { MapDrawing, colors, objectBounds, type View } from './atlas-map.js';
import './atlas.css';

const initialLayers = atlasLayers.filter(l => !['Navigation', 'Collision', 'Quadrants', 'Snapshot'].includes(l));
const metric = (p: Point) => p.map(n => n.toFixed(2)).join(', ');
const byBenchmark = (catalogue: Map<string, Entry>) => catalogue.has('atlas:reference:covered-grain-shed');
const prefKey = 'caelmor.studio.atlas';
function preferences(): { layers: AtlasLayer[]; focus: string; view?: View; labels: boolean; opacity?: Partial<Record<AtlasLayer, number>> } {
  try {
    const value = JSON.parse(localStorage.getItem(prefKey) || '{}');
    return { opacity: typeof value.opacity === 'object' && value.opacity ? value.opacity : {}, layers: Array.isArray(value.layers) ? atlasLayers.filter(l => value.layers.includes(l)) : initialLayers,
      focus: typeof value.focus === 'string' ? value.focus : '', labels: value.labels !== false,
      view: value.view && Array.isArray(value.view.center) && value.view.center.length === 2 &&
        value.view.center.every(Number.isFinite) && Number.isFinite(value.view.width) && value.view.width >= 12 &&
        value.view.width <= 12000 ? value.view : undefined };
  } catch { return { layers: initialLayers, focus: '', labels: true }; }
}

function SpatialInspector({ object, catalogue, open, notes, save, capture, close }: {
  object: AtlasObject; catalogue: Map<string, Entry>; open: (key: string) => void; notes: Note[];
  save: (note: Partial<Note>) => Promise<boolean>; capture?: string; close: () => void;
}) {
  const [entity, setEntity] = useState<Detail>();
  const [source, setSource] = useState<{ text: string; error?: boolean }>();
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    if (!object.catalogue) return;
    let active = true;
    api.entity(object.catalogue).then(e => { if (active) setEntity(e); }).catch(() => undefined);
    return () => { active = false; };
  }, [object.catalogue]);
  const references = object.related?.filter(key => catalogue.has(key) && key !== object.catalogue);
  return <aside className="atlas-inspector" aria-label="Atlas inspector">
    <div className="atlas-inspector-heading"><button className="atlas-close" aria-label="Close map inspection" onClick={close}>×</button>
      <span className="atlas-kicker">{object.layer} · {object.authority}</span><h2>{object.name}</h2><code>{object.id}</code></div>
    <div className="atlas-inspector-body">
      <dl className="atlas-coords">
        <dt>East / north</dt><dd>{metric(object.center)} m</dd>
        {object.local && <><dt>Local u / v</dt><dd>{metric(object.local)} m</dd></>}
        {object.world && <><dt>Builder X / Z</dt><dd>{metric(object.world)} m</dd></>}
        {object.runtime && <><dt>Mask-snapped X / Z</dt><dd>{metric(object.runtime)} m</dd></>}
        {object.snapshot && <><dt>Local snapshot X / Z</dt><dd>{metric(object.snapshot)} m</dd></>}
      </dl>
      {object.description && <p>{object.description}</p>}
      {object.alternate && <p>{object.alternate.label}. Dashed cyan on the map.</p>}
      <div className="atlas-source"><b>Spatial source</b><code>{object.source}{object.pointer}</code>
        <button onClick={() => {
          if (source) { setSource(undefined); return; }
          void api.source({ path: object.source, label: 'Spatial source' }).then(r => {
            let text = r.text;
            if (object.pointer && object.source.endsWith('.json')) try {
              const node = object.pointer.slice(1).split('/').reduce((value, key) => value?.[key], JSON.parse(text));
              text = JSON.stringify(node, null, 2) || text;
            } catch { /* The original source is still available. */ }
            setSource({ text });
          }).catch(e => setSource({ text: message(e), error: true }));
        }}>{source ? 'Hide source' : 'Read source'}</button>
        {source && <pre role={source.error ? 'alert' : undefined}>{source.text}</pre>}
      </div>
      {object.catalogue && <button onClick={() => open(object.catalogue!)}>Open catalogue record <ChevronRight size={14}/></button>}
      {!!references?.length && <div className="atlas-links"><b>Map relationships</b>{references.map(key =>
        <button key={key} className="text-link" onClick={() => open(key)}>{catalogue.get(key)?.name}<ChevronRight size={13}/></button>)}</div>}
      {entity && <>
        <Inspector detail={entity} catalog={catalogue} open={open} notes={notes}/>
        {capture && <form className="atlas-capture-note" onSubmit={e => {
          e.preventDefault(); setBusy(true);
          void save({ entity: entity.key, kind: 'Review flag', status: 'Review required', scope: 'World Atlas camera', text: note + '\n\n' + capture })
            .then(ok => { if (ok) setNote(''); }).finally(() => setBusy(false));
        }}>
          <label>Camera review note<textarea value={note} required onChange={e => setNote(e.target.value)}/></label>
          <button disabled={busy}>Save note with camera</button>
        </form>}
        <Review entity={entity} notes={notes} save={save} openEntity={open} catalogue={catalogue}/>
      </>}
    </div>
  </aside>;
}

export function WorldAtlas({ focusKey, revision, catalogue, open, notes, save }: {
  focusKey: string; revision: string; catalogue: Map<string, Entry>; open: (key: string) => void; notes: Note[];
  save: (note: Partial<Note>) => Promise<boolean>;
}) {
  const [stored] = useState(preferences);
  const [data, setData] = useState<Atlas>();
  const [error, setError] = useState('');
  const [layers, setLayers] = useState(stored.layers);
  const [labels, setLabels] = useState(stored.labels);
  const [opacity, setOpacity] = useState(stored.opacity || {});
  const [measure, setMeasure] = useState<'off' | 'distance' | 'area'>('off');
  const [draftOverlay, showDraftOverlay] = useState(false);
  const atlasShell = useRef<HTMLElement>(null);
  const [focus, setFocus] = useState(stored.focus);
  const [view, setView] = useState<View | undefined>(stored.view);
  const [selected, setSelected] = useState<string>();
  const [query, setQuery] = useState('');
  const [type, setType] = useState<AtlasLayer | ''>('');
  const [authority, setAuthority] = useState<AtlasObject['authority'] | ''>('');
  const [layerPanel, setLayerPanel] = useState(false);
  const [mode, setMode] = useState<'map' | 'scene' | 'editor' | 'construction'>('map');
  const [immersive, setImmersive] = useState(false);
  const [drafts, setDrafts] = useState<Placement[]>([]);
  const [fixture, setFixture] = useState<number>();
  const [host, setHost] = useState<HostPlacement>();
  const [hostError, setHostError] = useState('');
  const [hostBusy, setHostBusy] = useState(false);
  useEffect(() => {
    if (!data?.inspection) return;
    let active = true;
    request<{ state: { placements: Placement[] } }>('/api/world-placement')
      .then(p => { if (active) setDrafts(p.state.placements); }).catch(() => undefined);
    return () => { active = false; };
  }, [data?.inspection]);
  const [capture, setCapture] = useState('');
  const [ratio, setRatio] = useState(1.5);
  const object = data?.objects.find(o => o.id === selected);
  const currentLocation = data?.locations.find(l => l.id === focus);
  useEffect(() => {
    let active = true;
    request<Atlas>('/api/atlas').then(value => { if (active) { setError(''); setData(value); } }).catch(e => { if (active) setError(message(e)); });
    return () => { active = false; };
  }, [revision]);
  useEffect(() => {
    try { localStorage.setItem(prefKey, JSON.stringify({ view, layers, focus, labels, opacity })); } catch { /* Display storage is optional. */ }
  }, [view, layers, focus, labels, opacity]);
  const fit = ([w, s, e, n]: Bounds, padding = 1.14): View =>
    ({ center: [(w + e) / 2, (s + n) / 2], width: Math.max(20, e - w, (n - s) * ratio) * padding });
  const choose = (o: AtlasObject, center = false) => {
    setSelected(o.id);
    if (o.location) setFocus(o.location);
    setLayers(old => old.includes(o.layer) ? old : [...old, o.layer]);
    if (center || o.layer === 'Settlements') {
      const location = data?.locations.find(l => l.id === o.location);
      if (o.layer === 'Settlements' && location) setView(fit(location.bounds));
      else if (o.geometry === 'point') setView({ center: o.center, width: o.location ? 160 : 600 });
      else setView(fit(objectBounds(o), 2.2));
    }
  };
  useEffect(() => {
    if (!focusKey || !data) return;
    const candidates = data.objects.filter(o => o.catalogue === focusKey || o.related?.includes(focusKey));
    const found = candidates.find(o => o.catalogue === focusKey && o.layer !== 'Snapshot') ||
      candidates.find(o => o.layer === 'Settlements') || candidates[0];
    if (found) { setMode('map'); setType(''); setAuthority(''); choose(found, true); }
  }, [data, focusKey]);
  const match = (o: AtlasObject) => (!type || type === o.layer) && (!authority || authority === o.authority);
  const visible = useMemo(() => data?.objects.filter(o => layers.includes(o.layer) && match(o)).map(object =>
    ({ object, area: objectBounds(object) })) || [], [data, layers, type, authority]);
  const results = query.trim() ? data?.objects.filter(o => match(o) && !['Navigation', 'Collision'].includes(o.layer) &&
    query.toLowerCase().trim().split(/\s+/).every(term => [o.name, o.id, o.location,
      catalogue.get(o.catalogue || '')?.name, ...(o.related || []).map(key => catalogue.get(key)?.name)].join(' ').toLowerCase().includes(term)))
    .sort((a, b) => Number(b.location === focus) - Number(a.location === focus) || Number(a.layer === 'Snapshot') - Number(b.layer === 'Snapshot')).slice(0, 30) : undefined;
  if (error || !data) return <p className="empty-state" role={error ? 'alert' : undefined}>{error || 'Loading World Atlas…'}</p>;
  const regional = () => fit([0, 0, data.width, data.height], 1.07);
  const camera = view || (currentLocation ? fit(currentLocation.bounds) : regional());
  const zoom = (factor: number, around?: Point) => setView(old => {
    const before = old || camera;
    const width = Math.max(12, Math.min(12000, before.width * factor));
    const scale = width / before.width;
    return { width, center: around ? [around[0] + (before.center[0] - around[0]) * scale,
      around[1] + (before.center[1] - around[1]) * scale] : before.center };
  });
  function setSettlement(id: string) {
    setFocus(id); setSelected(undefined); setMode('map'); setType(''); setAuthority(''); setQuery('');
    const loc = data?.locations.find(l => l.id === id);
    setView(loc ? fit(loc.bounds) : undefined);
  }
  function openScene() {
    const landing = data?.objects.find(o => o.id === 'world:location:whisperflow');
    if (!landing) return;
    setSelected(landing.id); setFocus('whisperflow'); setMode('scene'); setCapture('');
  }
  return <section ref={atlasShell} className={'atlas' + (immersive ? ' atlas-immersive' : '') + (mode === 'editor' || mode === 'construction' ? ' atlas-editing' : '')}>
    <div className="atlas-header"><div className="breadcrumbs">Workspace <ChevronRight size={13}/> World Atlas</div>
      <div className="atlas-title"><div><h1>World Atlas</h1><p>Lowmark Vale · {data.width.toLocaleString()} × {data.height.toLocaleString()} m · {data.width * data.height / (384 * 384)} sectors</p></div>
        <div className="segmented"><button aria-pressed={mode === 'map'} className={mode === 'map' ? 'selected' : ''} onClick={() => setMode('map')}>Map</button>
          <button aria-pressed={mode === 'scene'} className={mode === 'scene' ? 'selected' : ''} disabled={!data.inspection || !data.locations.some(l => l.id === 'whisperflow')}
            onClick={openScene}><Box size={15}/> Landing 3D</button>
          <button aria-pressed={mode === 'editor'} className={mode === 'editor' ? 'selected' : ''} disabled={!data.inspection}
            onClick={() => { setMode('editor'); setSelected(undefined); setFixture(undefined); }}>Edit Landing</button>
          <button aria-pressed={mode === 'construction'} className={mode === 'construction' ? 'selected' : ''} disabled={!data.inspection}
            onClick={() => { setMode('construction'); setSelected(undefined); setFixture(undefined); }}>Build shed</button>
          <button onClick={() => {
            const task = document.fullscreenElement ? document.exitFullscreen() : atlasShell.current?.requestFullscreen();
            void task?.catch(() => setImmersive(true));
          }}>Fullscreen</button>
          <button aria-pressed={immersive} onClick={() => setImmersive(v => !v)}>{immersive ? 'Exit immersive view' : 'Immersive view'}</button></div></div>
    </div>
    {mode === 'construction' && <div className="atlas-toolbar">Local construction prototype · runtime scene read-only</div>}
    {mode === 'editor' && <div className="atlas-toolbar">
      <span>{fixture === undefined ? 'Local placement drafts · isolated fixture only' : 'Rebuilt isolated fixture · read-only'}</span>
      {fixture !== undefined && <button onClick={() => setFixture(undefined)}>Return to draft</button>}
      <button disabled={hostBusy} onClick={() => {
        setHostBusy(true); setHostError('');
        request<HostPlacement>('/api/world-placement/host').then(setHost)
          .catch(e => setHostError(message(e))).finally(() => setHostBusy(false));
      }}>{hostBusy ? 'Resolving host anchorsâ€¦' : 'Export host placements'}</button>
      {host && <a download="Lowmark host placements.json" href={'data:application/json;charset=utf-8,' + encodeURIComponent(JSON.stringify(host, null, 2))}>Download host export ({host.records.length})</a>}
      {host && <details><summary>Resolution differences</summary><p>{host.freshness}</p>
        {host.records.filter(r => (r.hostSnapMetres || 0) >= .5 || (r.layoutSnapshotDifferenceMetres || 0) >= .5)
          .sort((a, b) => (b.hostSnapMetres || 0) - (a.hostSnapMetres || 0)).map(r =>
            <div key={r.id}>{r.catalogue && catalogue.has(r.catalogue) ? <button onClick={() => open(r.catalogue!)}>{catalogue.get(r.catalogue)?.name}</button> : r.target}
              {' · ' + (r.hostSnapMetres ?? 0).toFixed(2) + ' m host snap · ' + (r.layoutSnapshotDifferenceMetres ?? 0).toFixed(2) + ' m from current layout'}</div>)}
      </details>}
      {hostError && <span role="alert">{hostError}</span>}
    </div>}
    {mode === 'map' && <div className="atlas-toolbar">
      <label className="atlas-search"><Search size={15}/><input aria-label="Search mapped entities" placeholder="Find a place or entity…" value={query} onChange={e => setQuery(e.target.value)}
        onKeyDown={e => { if (e.key === 'Escape') setQuery(''); if (e.key === 'Enter' && results?.length) { choose(results[0], true); setQuery(''); } }}/></label>
      <select aria-label="Settlement focus" value={currentLocation?.id || ''} onChange={e => setSettlement(e.target.value)}><option value="">Regional overview</option>
        {data.locations.map(l => <option key={l.id} value={l.id}>{l.name}</option>)}</select>
      <select aria-label="Object filter" value={type} onChange={e => {
        const value = e.target.value as AtlasLayer | ''; setType(value);
        if (value) setLayers(old => old.includes(value) ? old : [...old, value]);
      }}><option value="">All objects</option>{atlasLayers.filter(l => data.objects.some(o => o.layer === l)).map(l => <option key={l}>{l}</option>)}</select>
      <select aria-label="Source authority filter" value={authority} onChange={e => setAuthority(e.target.value as typeof authority)}><option value="">All authorities</option>
        {['Planned', 'Authored', 'Generated', 'Implemented'].map(a => <option key={a}>{a}</option>)}</select>
      <button title="Reset view to regional extent" aria-label="Regional overview" onClick={() => setSettlement('')}><Crosshair size={16}/></button>
      <select aria-label="Map measurement" value={measure} onChange={e => setMeasure(e.target.value as typeof measure)}>
        <option value="off">Measure</option><option value="distance">Distance</option><option value="area">Area</option>
      </select>
      <button aria-expanded={layerPanel} onClick={() => setLayerPanel(v => !v)}><Layers3 size={15}/> Layers</button>
      {results && <div className="atlas-results">{results.length ? results.map(o => <button key={o.id} onClick={() => { choose(o, true); setQuery(''); }}>
        <MapPin size={14}/><span>{o.name}<small>{o.location || o.authority} · {o.layer} · {o.id}</small></span></button>) : <p>No mapped records match.</p>}</div>}
    </div>}
    <div className={'atlas-work' + (object ? ' has-selection' : '')}>
      <div className="atlas-stage">
        {mode === 'map' ? <MapDrawing data={data} view={camera} visible={visible} selected={object} layers={layers} labels={labels}
          resize={setRatio} select={choose} zoom={zoom} drafts={draftOverlay ? drafts : undefined} opacity={opacity} measure={measure}
          move={(dx, dy) => setView(old => { const v = old || camera; return { ...v, center: [v.center[0] - dx, v.center[1] + dy] }; })}/>
          : <Scene data={data} onSelect={id => setSelected(id)} onCapture={setCapture} edit={mode === 'editor'} build={mode === 'construction'} fixture={fixture}
            onFixture={() => setFixture(Date.now())} onDraft={setDrafts} onCatalogue={id => open('placeable:' + id)}
            onBenchmark={byBenchmark(catalogue) ? () => open('atlas:reference:covered-grain-shed') : undefined}/>}
        {mode === 'map' && layerPanel && <div className="atlas-layer-panel" aria-label="Available map layers">
          <h2>Map layers</h2>
          <select aria-label="Layer preset" defaultValue="" onChange={e => {
            if (e.target.value === 'Overview') setLayers(initialLayers);
            if (e.target.value === 'Settlement') setLayers(['Terrain','Settlements','Routes','Buildings','Characters','Interactions','Resources','Enemies','Quest sites']);
            if (e.target.value === 'Navigation review') setLayers(['Terrain','Settlements','Buildings','Hydrology','Routes','Navigation','Collision']);
            e.target.value = '';
          }}><option value="">Choose preset</option><option>Overview</option><option>Settlement</option><option>Navigation review</option></select>
          {atlasLayers.map(l => <div className="atlas-layer-row" key={l}>
            <label><input type="checkbox" aria-label={l} checked={layers.includes(l)} onChange={e =>
              setLayers(old => e.target.checked ? [...old, l] : old.filter(item => item !== l))}/><i style={{ background: colors[l] }}/>{l}</label>
            <input type="range" aria-label={l + ' opacity'} min=".1" max="1" step=".05" value={opacity[l] ?? 1}
              disabled={!layers.includes(l)} onChange={e => setOpacity(o => ({ ...o, [l]: Number(e.target.value) }))}/>
          </div>)}
          <label><input type="checkbox" checked={draftOverlay} onChange={e => showDraftOverlay(e.target.checked)}/> Saved placement drafts</label>
          <label><input type="checkbox" checked={labels} onChange={e => setLabels(e.target.checked)}/> Map labels</label>
        </div>}
      </div>
      {object && <SpatialInspector key={object.id} object={object} catalogue={catalogue} open={open} notes={notes} save={save}
        capture={mode === 'scene' ? capture : undefined} close={() => setSelected(undefined)}/>}
    </div>
    <div className="atlas-legend" aria-label="Map legend">
      <span><i className="plan"/> Planned trace</span><span><i className="authored"/> Authored point</span>
      <span><i className="generated"/> Generated terrain, routes &amp; footprints</span><span><i className="implemented"/> Implemented site</span>
      <span><i className="snapped"/> Verified mask projection</span><span><i className="snapshot"/> Local build snapshot</span>
    </div>
    {!!data.notices.length && <details className="atlas-notices"><summary>Source availability · {data.notices.length}</summary>{data.notices.map(n => <p key={n}>{n}</p>)}</details>}
  </section>;
}

function Scene({ data, onSelect, onCapture, edit, build, fixture, onFixture, onDraft, onCatalogue, onBenchmark }: {
  data: Atlas; onSelect: (id: string) => void; onCapture: (text: string) => void; edit: boolean; build: boolean; fixture?: number;
  onFixture: () => void; onDraft: (placements: Placement[]) => void; onCatalogue: (id: string) => void; onBenchmark?: () => void;
}) {
  const frame = useRef<HTMLIFrameElement>(null);
  useEffect(() => {
    function receive(e: MessageEvent) {
      if (e.origin !== location.origin || e.source !== frame.current?.contentWindow) return;
      if (e.data?.type === 'atlas-camera' && typeof e.data.text === 'string') onCapture(e.data.text);
      if (edit && e.data?.type === 'atlas-placement-fixture') onFixture();
      if (edit && e.data?.type === 'atlas-placement-saved' && Array.isArray(e.data.placements)) onDraft(e.data.placements);
      if (edit && e.data?.type === 'atlas-placement-catalogue' && typeof e.data.id === 'string') onCatalogue(e.data.id);
      if (build && e.data?.type === 'atlas-shed-benchmark') onBenchmark?.();
      if (!edit && !build && e.data?.type === 'atlas-selection' && data.objects.some(o => o.id === e.data.id && o.location === 'whisperflow')) onSelect(e.data.id);
    }
    window.addEventListener('message', receive);
    return () => window.removeEventListener('message', receive);
  }, [data, onSelect, onCapture, edit, build, onFixture, onDraft, onCatalogue, onBenchmark]);
  return <iframe ref={frame} className="atlas-scene" title={build ? 'Landing construction lab' : edit ? fixture === undefined ? 'Whisperflow placement editor' : 'Rebuilt Landing fixture' : 'Whisperflow Landing 3D inspection'}
    src={build ? '/studio-atlas/build/landing.html' + (onBenchmark ? '?reference=1' : '') : edit ? fixture === undefined ? '/studio-atlas/editor/landing.html' : '/studio-atlas/fixture/landing.html?built=' + fixture : '/studio-atlas/landing.html'}
    sandbox="allow-scripts allow-same-origin allow-downloads"/>;
}
