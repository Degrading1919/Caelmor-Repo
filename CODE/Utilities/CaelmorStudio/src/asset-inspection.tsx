import { lazy, Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { Image as ImageIcon, Maximize, Minus, Plus, RotateCcw, X } from 'lucide-react';
import { api, mediaUrl, message } from './api.js';
import type { Detail, Media } from '../shared/types.js';

const Viewer = lazy(() => import('./viewer.js').then(mod => ({ default: mod.ModelViewer })));
export type CameraPose = { position: number[]; target: number[] };
export type CameraBus = EventTarget & { pose?: CameraPose };

export function ImageInspection({ image, name }: { image: Media; name: string }) {
  const panel = useRef<HTMLElement>(null);
  const img = useRef<HTMLImageElement>(null);
  const viewport = useRef<HTMLDivElement>(null);
  const drag = useRef<{ x: number; y: number; left: number; top: number }>(undefined);
  const [zoom, setZoom] = useState(1);
  const [offset, setOffset] = useState({ x: 0, y: 0 });
  const [size, setSize] = useState('');
  const [failed, setFailed] = useState(false);
  const change = (factor: number) => setZoom(n => Math.min(24, Math.max(.25, n * factor)));
  useEffect(() => { setZoom(1); setOffset({ x: 0, y: 0 }); setSize(''); setFailed(false); }, [image.path]);
  useEffect(() => {
    const target = viewport.current;
    const zoomOnWheel = (event: WheelEvent) => { event.preventDefault(); change(event.deltaY > 0 ? .9 : 1.12); };
    target?.addEventListener('wheel', zoomOnWheel, { passive: false });
    return () => target?.removeEventListener('wheel', zoomOnWheel);
  }, []);
  return <section className="model-section image-inspector" ref={panel}>
    <div className="viewer-bar">
      <span><ImageIcon size={15}/>{image.label}</span>
      <button aria-label="Zoom image out" onClick={() => change(.8)}><Minus size={14}/></button>
      <button aria-label="Zoom image in" onClick={() => change(1.25)}><Plus size={14}/></button>
      <button onClick={() => { if (img.current?.clientWidth) setZoom(img.current.naturalWidth / img.current.clientWidth); }}>100%</button>
      <button aria-label="Fit image" onClick={() => { setZoom(1); setOffset({ x: 0, y: 0 }); }}><RotateCcw size={14}/></button>
      <button aria-label="Full-screen image" onClick={() => void (document.fullscreenElement ? document.exitFullscreen() : panel.current?.requestFullscreen())?.catch(() => undefined)}><Maximize size={14}/></button>
    </div>
    <div className="image-pan" ref={viewport}
      onDoubleClick={() => change(1.25)}
      onPointerDown={e => { if (e.button !== 0) return; e.currentTarget.setPointerCapture(e.pointerId); drag.current = { x: e.clientX, y: e.clientY, left: offset.x, top: offset.y }; }}
      onPointerMove={e => { if (e.currentTarget.hasPointerCapture(e.pointerId) && drag.current) setOffset({ x: drag.current.left + e.clientX - drag.current.x, y: drag.current.top + e.clientY - drag.current.y }); }}
      onPointerUp={e => { if (e.currentTarget.hasPointerCapture(e.pointerId)) e.currentTarget.releasePointerCapture(e.pointerId); drag.current = undefined; }}>
      {failed ? <p className="empty-state">Original image unavailable.</p> :
        <img ref={img} src={mediaUrl(image.path)} alt={name} draggable={false} onError={() => setFailed(true)}
          style={{ transform: 'translate(' + offset.x + 'px, ' + offset.y + 'px) scale(' + zoom + ')' }}
          onLoad={e => setSize(e.currentTarget.naturalWidth + ' × ' + e.currentTarget.naturalHeight + ' px')}/>}
    </div>
    <div className="viewer-meta"><span>{size || 'Original image'}</span><span>Drag to pan · Scroll to zoom</span></div>
  </section>;
}

function ComparisonItem({ id, close, bus }: { id: string; close: () => void; bus?: CameraBus }) {
  const [data, setData] = useState<Detail>();
  const [error, setError] = useState('');
  const [kind, setKind] = useState('Model');
  useEffect(() => {
    let live = true;
    api.entity(id).then(d => {
      if (!live) return;
      setData(d);
      setKind(d.models?.length || d.links.some(l => l.label === 'Runtime model' || l.label === 'Component export by production filename') ? 'Model' : 'Concept');
    }).catch(err => { if (live) setError(message(err)); });
    return () => { live = false; };
  }, [id]);
  const components = data?.links.filter(l => l.label === 'Component export by production filename') || [];
  const [component, setComponent] = useState('');
  const linked = component || data?.links.find(l => l.label === 'Runtime model')?.key || components[0]?.key;
  const [asset, setAsset] = useState<Detail>();
  useEffect(() => {
    let live = true;
    setAsset(undefined);
    if (linked) api.entity(linked).then(d => { if (live) setAsset(d); }).catch(err => { if (live) setError(message(err)); });
    return () => { live = false; };
  }, [linked]);
  const models = data?.models?.length ? data.models : asset?.models || [];
  return <article className="comparison-slot">
    <div className="section-line"><h2>{data?.name || 'Asset'}</h2><button onClick={close} aria-label={'Remove ' + (data?.name || 'asset') + ' from comparison'}><X size={15}/></button></div>
    {error ? <p className="error-inline">{error}</p> : data && <>
      <div className="filter-bar"><select aria-label={'Comparison view for ' + data.name} value={kind} onChange={e => setKind(e.target.value)}>
        <option>Model</option><option>Concept</option>
      </select>{components.length > 0 && kind === 'Model' && <select aria-label={'Armor component for ' + data.name} value={linked} onChange={e => setComponent(e.target.value)}>
        {components.map(c => <option key={c.key} value={c.key}>{c.key.split(':').at(-1)}</option>)}
      </select>}</div>
      {kind === 'Model' ? models.length ?
        <Suspense fallback={<p className="empty-state">Loading preview…</p>}><Viewer key={models[0].path} models={models} sync={bus}/></Suspense> :
        <p className="empty-state">No model is available for this record.</p> :
        data.image ? <ImageInspection image={data.image} name={data.name}/> : <p className="empty-state">No concept or review image is linked.</p>}
      {data.status && <dl className="fields">{Object.entries(data.status).map(([label, value]) => <div key={label}><dt>{label}</dt><dd>{value}</dd></div>)}</dl>}
    </>}
  </article>;
}
export function AssetComparison({ ids, remove }: { ids: string[]; remove: (id: string) => void }) {
  const [synced, setSync] = useState(true);
  const bus = useMemo(() => Object.assign(new EventTarget(), { pose: undefined }) as CameraBus, []);
  return <section className="browse"><header className="browse-header"><div><h1>Asset comparison</h1><p>Choose model or concept independently in each pane.</p></div>
    <label className="sync-camera"><input type="checkbox" checked={synced} onChange={e => setSync(e.target.checked)}/> Sync model cameras</label></header>
    {!ids.length && <p className="empty-state">Select two or more assets in the gallery.</p>}
    <div className="comparison-grid">{ids.map(id => <ComparisonItem key={id} id={id} close={() => remove(id)} bus={synced ? bus : undefined}/>)}</div>
  </section>;
}
