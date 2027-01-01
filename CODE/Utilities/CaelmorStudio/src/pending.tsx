import { useEffect, useState } from 'react';
import { Check, FileDiff, RotateCcw, Trash2 } from 'lucide-react';
import { message, request } from './api.js';
import type { Draft, DraftPreview, Pending } from '../shared/drafts.js';

export const draftsApi = () => request<Pending>('/api/drafts');
export const draftAction = <T,>(operation: string, values: object = {}) => request<T>('/api/drafts', { operation, ...values });
function print(value: unknown) { return typeof value === 'string' ? value : JSON.stringify(value, null, 2) || 'Unavailable'; }

export function PendingChanges({ refresh, open }: { refresh: () => Promise<void>; open: (id: string) => void }) {
  const [pending, setPending] = useState<Pending>();
  const [preview, setPreview] = useState<DraftPreview>();
  const [approved, setApproved] = useState(false);
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState('');
  useEffect(() => { draftsApi().then(setPending).catch(err => setNotice(message(err))); }, []);
  async function act(operation: string, body: object = {}) {
    setBusy(true); setNotice('');
    try {
      if (operation === 'preview') { setPreview(await draftAction<DraftPreview>(operation, body)); setApproved(false); }
      else {
        const result = await draftAction<Pending>(operation, body);
        setPending(result); setPreview(undefined); setApproved(false);
        if (['apply', 'undo', 'recover'].includes(operation)) {
          await refresh();
          setNotice(operation === 'apply' ? 'Published and reindexed. Restart the Lowmark host or rebuild its staged content to use the changes.' : 'Recovery operation completed. The repository index was refreshed.');
        }
      }
    } catch (err) {
      setNotice(message(err));
      if (operation !== 'preview') setApproved(false);
      try { setPending(await draftsApi()); } catch { /* Keep the original error. */ }
    } finally { setBusy(false); }
  }
  const byId = new Map(preview?.changes.map(d => [d.id, d]));
  const last = pending?.history.find(item => item.state === 'published');
  function discard(d: Draft) { void act('discard', { id: d.id, updated: d.updated }); }
  return <section className="browse">
    <header className="browse-header"><div><h1>Pending changes</h1><p>{pending?.drafts.length ?? '…'} local drafts</p></div>
      <button className="primary" disabled={busy || !pending?.drafts.length} onClick={() => void act('preview')}><FileDiff size={15}/> Review and validate</button></header>
    {notice && <p className="section-help" role="status">{notice}</p>}
    {pending?.interrupted && <div className="error-inline">A publication did not complete. The recovery copy is retained in your Studio profile.
      <button disabled={busy} onClick={() => void act('recover')}>Recover interrupted publication</button></div>}
    {preview?.externalChanges && <p className="section-help">The source has changed since some drafts were opened. The comparison below uses the current file and preserves unrelated changes.</p>}
    {preview?.validationError && <p className="error-inline">{preview.validationError}</p>}
    {!pending?.drafts.length && <p className="empty-state">Save a field from an entity’s Edit tab to begin.</p>}
    {pending?.drafts.map(d => {
      const result = byId.get(d.id);
      return <section className="publication-row" key={d.id}>
        <div className="section-line"><h2>{d.title}</h2><div className="entity-tools">{d.field !== 'draftItem' && <button onClick={() => open(d.entity)}>Open record</button>}
          <button aria-label={'Discard ' + d.title} disabled={busy} onClick={() => discard(d)}><Trash2 size={14}/></button></div></div>
        <div className="edit-values">
          <label>Before<pre className="edit-original verbatim">{d.field === 'draftItem' ? 'New record' : print(d.before)}</pre></label>
          <label>Proposed<pre className="edit-original verbatim">{print(d.after)}</pre></label>
        </div>
        {result?.conflict && <div className="error-inline"><strong>{result.conflict}</strong>
          {result.current !== undefined && <><p className="verbatim">Current source: {print(result.current)}</p>
            <button disabled={busy} onClick={() => void act('rebase', { id: d.id, updated: d.updated, current: result.current })}>Use current value as draft baseline</button></>}
        </div>}
      </section>;
    })}
    {preview?.token && <section className="publication-row">
      <h2><Check size={16}/> Repository validation passed</h2><p className="source-path">{preview.source}</p>
      <details><summary>Technical source diff and validation log</summary><pre className="source-code">{preview.patch}</pre><pre className="source-code">{preview.validation}</pre></details>
      <div className="review-toolbar"><label><input type="checkbox" checked={approved} onChange={e => setApproved(e.target.checked)}/> I reviewed these changes and am ready to update the authoritative file</label>
        <button className="primary" disabled={!approved || busy || !pending?.canPublish || pending.interrupted}
          onClick={() => void act('apply', { confirm: true, token: preview.token })}>Apply to authoritative file</button>
      </div><p className="section-help">Stop the game before rebuilding. Pause other editors or agents working on this file while applying a batch.</p>
    </section>}
    {!!pending?.history.length && <section className="publication-row"><h2>Publication history</h2>
      {pending.history.map(row => <p className="section-help" key={row.id}>{new Date(row.time).toLocaleString()} · {row.state} · {row.names.join(', ')}</p>)}
      {last && <button disabled={busy} onClick={() => void act('undo', { id: last.id })}><RotateCcw size={14}/> Undo latest publication</button>}
    </section>}
  </section>;
}
