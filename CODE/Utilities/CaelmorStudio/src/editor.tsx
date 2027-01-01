import { useEffect, useState } from 'react';
import { Download, FilePenLine, RotateCcw } from 'lucide-react';
import { request, message } from './api.js';
import { editSpec, type EditField, type EditInput, type EditResult } from '../shared/edits.js';
import { draftAction, draftsApi } from './pending.js';
import type { Draft, Pending } from '../shared/drafts.js';

const send = (input: EditInput) => request<EditResult>('/api/edit', input);
export function Editing({ entity, field }: { entity: string; field: EditField }) {
  const spec = editSpec(entity, field);
  const [current, setCurrent] = useState<EditResult>();
  const [preview, setPreview] = useState<EditResult>();
  const [value, setValue] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [editing, setEditing] = useState(false);
  const [draft, setDraft] = useState<Draft>();
  const [saved, setSaved] = useState(false);
  useEffect(() => {
    let live = true;
    Promise.all([send({ operation: 'load', entity, field }), draftsApi()]).then(([data, pending]) => {
      const previous = pending.drafts.find(d => d.entity === entity && d.field === field);
      if (live) {
        setCurrent(data); setDraft(previous); setValue(typeof previous?.after === 'string' ? previous.after : data.original);
      }
    }).catch(err => { if (live) setError(message(err)); });
    return () => { live = false; };
  }, [entity, field]);
  const operate = async (operation: EditInput['operation']) => {
    if (busy) return;
    setBusy(true);
    setError('');
    try {
      const data = await send({ operation, field, entity, value, rehearsal: current?.rehearsal,
        revision: current?.revision, confirmed: preview?.confirmed });
      if (operation === 'preview') setPreview(data);
      else {
        setCurrent(data);
        if (operation !== 'rehearse') setValue(data.original);
        setPreview(undefined);
      }
    } catch (err) { setError(message(err)); }
    finally { setBusy(false); }
  };
  const download = () => {
    if (!preview?.patch) return;
    const url = URL.createObjectURL(new Blob([preview.patch], { type: 'text/plain;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = (spec?.id || 'studio-content') + '-' + field + '.patch';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  return <section className="data-section edit-panel">
    <div className="section-line"><h2><FilePenLine size={17}/> {spec?.label}</h2>
      <span className="tag">{current?.rehearsal ? 'Disposable rehearsal' : 'Authoritative source · local draft'}</span></div>
    <p className="source-path">{current?.rehearsalPath || current?.source}</p>
    <p className="section-help">Save a local draft and apply it through Pending changes. You can also export a validated patch or save to a rehearsal copy. Lowmark reads production changes on reload or rebuild.</p>
    {error && <p className="error-inline" role="alert">{error} <button onClick={() => void operate('load')}>Reload source</button></p>}
    {saved && <p role="status" className="section-help">Draft saved. Open Pending changes to review and apply it.</p>}
    {!current ? <p className="muted">Reading source…</p> : !editing ?
      <><p className="verbatim edit-original">{current.original}</p><button className="primary" onClick={() => setEditing(true)}>Edit field</button>
      {current.canUndo && <button disabled={busy} onClick={() => void operate('undo')}><RotateCcw size={14}/> Undo rehearsal save</button>}</> :
      <>
        <div className="edit-values">
          <label>Original value<textarea readOnly rows={4} value={current.original}/></label>
          <label>Proposed value<textarea rows={4} maxLength={6000} value={value} onChange={e => { setValue(e.target.value); setPreview(undefined); }}/></label>
        </div>
        <div className="review-toolbar">
          {!current.rehearsal && <button className="primary" disabled={busy || value === current.original} onClick={async () => {
            setBusy(true); setSaved(false); setError('');
            try {
              const result = await draftAction<Pending>('queue', { entity, field, value, before: current.original, updated: draft?.updated });
              setDraft(result.drafts.find(d => d.entity === entity && d.field === field)); setSaved(true);
            } catch (err) { setError(message(err)); }
            finally { setBusy(false); }
          }}>Save draft</button>}
          <button className="primary" disabled={busy || value === current.original} onClick={() => void operate('preview')}>{busy ? 'Checking…' : 'Validate and preview diff'}</button>
          {!current.rehearsal && <button disabled={busy} onClick={() => void operate('rehearse')}>Create rehearsal copy</button>}
          <button disabled={busy} onClick={() => { setValue(current.original); setPreview(undefined); }}>Revert draft</button>
          <button disabled={busy} onClick={() => { setValue(current.original); setPreview(undefined); setEditing(false); }}>Cancel</button>
          {current.canUndo && <button disabled={busy} onClick={() => void operate('undo')}><RotateCcw size={14}/> Undo rehearsal save</button>}
        </div>
        {preview?.patch && <div className="edit-diff"><h2>Validated change</h2><pre className="source-code">{preview.patch.split('\n').map((line, i) =>
          <span key={i} className={line.startsWith('+') ? 'diff-added' : line.startsWith('-') ? 'diff-removed' : ''}>{line + '\n'}</span>)}</pre>
          <div className="review-toolbar"><button onClick={download}><Download size={14}/> Export patch</button>
            {current.rehearsal && <button className="primary" disabled={busy} onClick={() => void operate('save')}>Save rehearsal</button>}</div>
          <details><summary>Repository validation passed</summary><pre className="source-code">{preview.validator}</pre></details>
        </div>}
        {current.canUndo && !preview && <p role="status" className="section-help">Rehearsal saved and reread. A recovery copy is available.</p>}
      </>}
  </section>;
}
