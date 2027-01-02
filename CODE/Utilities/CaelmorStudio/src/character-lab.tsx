import { useEffect, useMemo, useRef, useState } from 'react';
import { Camera, Pause, Play, RotateCcw, Save } from 'lucide-react';
import { api, message, request } from './api.js';
import type { Entry, Note } from '../shared/types.js';

type Body = { id: string; name: string; sex: string; fitted: boolean; path: string; available: boolean };
type Piece = { family: string; slot: string; sex: string; label: string; path: string; variant: string };
type Manifest = { bodies: Body[]; equipment: Piece[]; clipCopies: boolean };
type Position = { time: number; selected: string; camera: string; lighting: string; position: number[]; target: number[] };
type Stats = { triangles: number; meshes: number; materials: number; textures: number; skeleton: string; missing: string[]; provenance: string[] };
type Outfit = { name: string; body: string; pieces: Record<string, string>; clip: string; time: number; speed: number; lighting: string; camera: string };
const slots = ['head', 'torso', 'legs', 'hands', 'feet', 'hair', 'beard', 'mainhand', 'offhand'];
const readable: Record<string,string> = { head: 'Head', torso: 'Torso', legs: 'Legs', hands: 'Hands', feet: 'Feet', hair: 'Hair', beard: 'Beard', mainhand: 'Main hand', offhand: 'Off hand' };
const opener = '/studio-lab/tools/char/lab/lab.html?d=lab2&n=';
const paths = 'CODE/Prototypes/Lowmark/';

function portrait(equipment: Piece[], sex: string, family: string) {
  return Object.fromEntries(slots.slice(0, 5).map(slot => [slot, equipment.find(p => p.family === family && p.sex === sex && p.slot === slot)?.path || '']));
}

export function CharacterLab({ entries, save }: { entries: Map<string, Entry>; save: (note: Partial<Note>) => Promise<boolean> }) {
  const [manifest, setManifest] = useState<Manifest>();
  const [body, setBody] = useState('');
  const [pieces, setPieces] = useState<Record<string, string>>({});
  const [clips, setClips] = useState<{ id: string; duration: number }[]>([]);
  const [hair, setHair] = useState<string[]>([]);
  const [clip, setClip] = useState('idle');
  const [position, setPosition] = useState<Position>();
  const [stats, setStats] = useState<Stats>();
  const [speed, setSpeed] = useState(1);
  const [playing, setPlaying] = useState(false);
  const [light, setLight] = useState('Neutral');
  const [camera, setCamera] = useState('Free');
  const [ready, setReady] = useState(false);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [outfitName, setOutfitName] = useState('');
  const [issue, setIssue] = useState('');
  const [outfits, setOutfits] = useState<Outfit[]>(() => {
    try { return JSON.parse(localStorage.getItem('caelmor.studio.outfits') || '[]'); }
    catch { return []; }
  });
  const frame = useRef<HTMLIFrameElement>(null);
  const restoreTime = useRef<number | undefined>(undefined);
  const selected = manifest?.bodies.find(value => value.id === body);
  const send = (type: string, data?: unknown) => frame.current?.contentWindow?.postMessage({ studioLab: true, type, data }, location.origin);
  useEffect(() => {
    let active = true;
    request<Manifest>('/api/lab').then(data => {
      if (!active) return;
      setManifest(data); setBody(data.bodies.find(b => b.available)?.id || '');
    }).catch(err => { if (active) setError(message(err)); });
    return () => { active = false; };
  }, []);
  useEffect(() => {
    function receive(event: MessageEvent) {
      if (event.origin !== location.origin || event.source !== frame.current?.contentWindow || event.data?.studioLab !== true) return;
      const { type, data } = event.data;
      if (type === 'ready') { setClips(data.clips); setHair(data.hair); setReady(true); setError(''); }
      if (type === 'position') setPosition(data);
      if (type === 'stats') setStats(data);
      if (type === 'error') { setError(data); setPlaying(false); }
      if (type === 'image' && typeof data === 'string' && data.startsWith('data:image/png;base64,')) {
        const link = document.createElement('a');
        link.href = data; link.download = 'caelmor-lab-' + body + '-capture.png'; link.click();
      }
    }
    addEventListener('message', receive);
    return () => removeEventListener('message', receive);
  }, [body]);
  const compatible = useMemo(() => {
    if (!manifest || !selected) return [];
    return manifest.equipment.filter(e => (!e.sex || e.sex === selected.sex) &&
      (selected.fitted || e.path === 'kit/items/crew_hatchet.glb'));
  }, [manifest, selected]);
  const selectedValue = clips.some(c => c.id === clip) ? clip : clips[0]?.id || '';
  useEffect(() => {
    if (!ready) return;
    setError('');
    const verified = (slot: string) => compatible.some(p => p.path === pieces[slot] && p.slot === slot) ? pieces[slot] : '';
    send('wear', { gear: slots.slice(0, 7).map(verified).filter(Boolean), right: verified('mainhand'), left: verified('offhand'), hair: pieces.stockHair });
  }, [pieces, compatible, ready]);
  useEffect(() => {
    if (!ready) return;
    send('clip', selectedValue);
    if (restoreTime.current !== undefined) { send('seek', restoreTime.current); restoreTime.current = undefined; }
  }, [ready, selectedValue]);
  useEffect(() => { if (ready) send('play', playing); }, [ready, playing]);
  useEffect(() => { if (ready) send('rate', speed); }, [ready, speed]);
  useEffect(() => { if (ready) send('camera', camera); }, [ready, camera]);
  useEffect(() => { if (ready) send('light', light); }, [ready, light]);
  const duration = clips.find(c => c.id === selectedValue)?.duration || 0;
  const families = [...new Set(compatible.map(p => p.family).filter(Boolean))].sort();
  function chooseBody(id: string, keep = false) {
    if (id !== body) { setReady(false); setStats(undefined); setPosition(undefined); setClips([]); setPlaying(false); }
    setBody(id);
    if (!keep) setPieces({});
  }
  function saveOutfit() {
    const name = outfitName.trim();
    if (!name) return;
    const next = [{ name, body, pieces, clip: selectedValue, time: position?.time || 0, speed, lighting: light, camera },
      ...outfits.filter(value => value.name !== name)].slice(0, 40);
    try { localStorage.setItem('caelmor.studio.outfits', JSON.stringify(next)); setOutfits(next); setNotice('Personal outfit saved.'); }
    catch (err) { setError(message(err)); }
  }
  function loadOutfit(name: string) {
    const outfit = outfits.find(value => value.name === name);
    if (!outfit) return;
    if (!manifest?.bodies.some(b => b.id === outfit.body && b.available)) {
      setError('The outfit requires ' + outfit.body + ', which is unavailable. No substitute was selected.');
      return;
    }
    const restored = manifest.bodies.find(b => b.id === outfit.body)!;
    const unavailable = Object.entries(outfit.pieces).filter(([slot, path]) => path && slot !== 'stockHair' &&
      !manifest.equipment.some(p => p.path === path && p.slot === slot && (!p.sex || p.sex === restored.sex)));
    if (unavailable.length) { setError('Outfit assets are unavailable: ' + unavailable.map(([, path]) => path).join(', ')); return; }
    chooseBody(outfit.body, true); setPieces(outfit.pieces); restoreTime.current = outfit.time;
    setClip(outfit.clip); setSpeed(outfit.speed); setLight(outfit.lighting); setCamera(outfit.camera); setPlaying(false);
    if (outfit.body === body && outfit.clip === selectedValue) { send('seek', outfit.time); restoreTime.current = undefined; }
  }
  async function saveIssue() {
    const key = [...entries.values()].find(e => e.category === 'Assets' &&
      e.id === (selected?.sex || 'male') && e.key.includes('kit/chars'))?.key;
    if (!key || !issue.trim() || !selected) { setError('An indexed runtime body and a short finding are required to attach the review.'); return; }
    const reproduction = { rig: selected.id, body: paths + selected.path, pieces, clip: selectedValue,
      timeSeconds: position?.time, playbackSpeed: speed, camera, lighting: light, position: position?.position, target: position?.target };
    if (await save({ entity: key, kind: 'Review flag', scope: 'Character Lab · ' + selected.name, status: 'Revision requested',
      dimension: 'Fitting', recipient: 'Opus', text: issue.trim() + '\n\nReproduction settings\n' + JSON.stringify(reproduction, null, 2) })) {
      setIssue(''); setNotice('Private fitting review saved with reproduction settings.');
    }
  }
  return <section className="browse character-lab">
    <header className="browse-header"><div><h1>Character Lab</h1><p>Opus’s fitting and animation laboratory</p></div>
      <button disabled={!ready || !!error} onClick={() => send('capture')}><Camera size={16}/> Capture PNG</button></header>
    {error && <p role="alert" className="error-inline">{error}</p>}
    {notice && <p role="status" className="section-help">{notice}</p>}
    {manifest && !manifest.bodies.some(b => b.fitted && b.available) && <p className="section-help">The local fitted rigs in .work/char/lab2 are unavailable. Lowmark bodies have their embedded clips and hairstyles. Fitted armor requires Opus’s rigs.</p>}
    <div className="lab-layout">
      <div className="lab-viewer">
        <div className="viewer-bar">
          <label>Camera <select aria-label="Lab camera" value={camera} onChange={e => setCamera(e.target.value)}>{['Free', 'Gameplay', 'Closest gameplay', 'Front', 'Rear', 'Side'].map(v => <option key={v}>{v}</option>)}</select></label>
          <label>Lighting <select aria-label="Lab lighting" value={light} onChange={e => setLight(e.target.value)}><option>Neutral</option><option>Landing daylight</option></select></label>
        </div>
        {body ? <iframe key={body} ref={frame} title="Opus character viewport" src={opener + encodeURIComponent(body)}/> : <p className="empty-state">No compatible character body is available.</p>}
        <div className="viewer-bar">
          <label>Animation <select aria-label="Lab animation" value={selectedValue} disabled={!ready} onChange={e => setClip(e.target.value)}>
            {clips.map(c => <option key={c.id}>{c.id}</option>)}</select></label>
          <button disabled={!ready} onClick={() => setPlaying(!playing)}>{playing ? <Pause size={14}/> : <Play size={14}/>} {playing ? 'Pause' : 'Play'}</button>
          <button aria-label="Restart animation" disabled={!ready} onClick={() => send('seek', 0)}><RotateCcw size={14}/></button>
          <select aria-label="Playback speed" value={speed} onChange={e => setSpeed(Number(e.target.value))}>{[.25, .5, 1, 1.5, 2].map(v => <option key={v} value={v}>{v}×</option>)}</select>
          <input aria-label="Scrub animation" disabled={!duration} type="range" min={0} max={duration || 1} step={.01} value={Math.min(duration, position?.time || 0)}
            onChange={e => { setPlaying(false); send('seek', Number(e.target.value)); }}/>
          <code>{(position?.time || 0).toFixed(2)} / {duration.toFixed(2)} s</code>
        </div>
      </div>
      <div className="lab-config">
        <label>Body <select aria-label="Lab body" value={body} onChange={e => chooseBody(e.target.value)}>
          {manifest?.bodies.map(b => <option key={b.id} value={b.id} disabled={!b.available}>{b.name}{!b.available ? ' · unavailable' : ''}</option>)}</select></label>
        {selected?.fitted && <label>Armor set <select aria-label="Armor set" value="" onChange={e => setPieces({ ...pieces, ...portrait(compatible, selected.sex, e.target.value) })}>
          <option value="">Choose or clear set</option><option value="clear">Clear armor</option>{families.map(f => <option key={f} value={f}>{f.replaceAll('_', ' ')}</option>)}</select></label>}
        {!selected?.fitted && <label>Hairstyle <select aria-label="Runtime hairstyle" value={pieces.stockHair || 'bald'} onChange={e => setPieces({ ...pieces, stockHair: e.target.value })}>
          {hair.map(s => <option key={s}>{s}</option>)}</select></label>}
        {slots.filter(slot => selected?.fitted || slot === 'mainhand').map(slot => <label key={slot}>{readable[slot]}
          <select aria-label={readable[slot]} value={pieces[slot] || ''} disabled={!!selected?.fitted && !compatible.some(p => p.slot === slot)}
            onChange={e => setPieces({ ...pieces, [slot]: e.target.value })}><option value="">None</option>
            {compatible.filter(p => p.slot === slot).map(p => <option key={p.path} value={p.path}>{p.label}</option>)}</select></label>)}
        <div className="section-line"><input aria-label="Outfit name" value={outfitName} placeholder="Personal outfit name" onChange={e => setOutfitName(e.target.value)}/>
          <button disabled={!ready || !outfitName.trim()} onClick={saveOutfit}><Save size={14}/> Save outfit</button></div>
        {outfits.length > 0 && <select aria-label="Load personal outfit" value="" disabled={!manifest} onChange={e => loadOutfit(e.target.value)}>
          <option value="">Load outfit…</option>{outfits.map(o => <option key={o.name}>{o.name}</option>)}</select>}
      </div>
    </div>
    <section className="publication-row"><h2>Technical inspection</h2>
      {stats && <p className="section-help">{stats.triangles.toLocaleString()} triangles · {stats.meshes} meshes · {stats.materials} materials · {stats.textures} textures · {stats.skeleton} · {selectedValue}</p>}
      <p className="section-help">{selected?.fitted ? 'Uses Opus’s bind-pose fitting, hollow clothing and covered-skin masking.' : 'Runtime sockets and embedded appearance parts. Experimental fitting clips and armor are not substituted.'}</p>
      {selected && <details><summary>Asset provenance and compatibility</summary><p className="source-path">{paths + selected.path}</p>
        {stats?.provenance.map(path => <p className="source-path" key={path}>{paths + path}</p>)}
        {!!stats?.missing.length && <p className="section-help">Rig mapping findings: {stats.missing.join(', ')}. Opus’s lab explicitly maps Spine1 to the torso spine for these fitting exports.</p>}
        <p className="section-help">Combinations are inspection configurations. A compatible skeleton does not certify that the outfit is free from clipping.</p>
        <button onClick={() => void api.reveal({ path: paths + 'kit/chars/' + (selected.sex === 'female' ? 'female' : 'male') + '.glb', label: 'Runtime body' }, false).catch(e => setError(message(e)))}>Reveal runtime body</button>
      </details>}
      <div className="review-toolbar"><input aria-label="Fitting review for Opus" value={issue} placeholder="Describe a fitting issue for Opus…" onChange={e => setIssue(e.target.value)}/>
        <button disabled={!ready || !issue.trim()} onClick={() => void saveIssue()}>Save private review</button></div>
    </section>
  </section>;
}
