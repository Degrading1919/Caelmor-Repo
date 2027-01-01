import { useState } from 'react';
import { Bookmark, Check, Download, History, MessageSquarePlus } from 'lucide-react';
import { noteKinds, reviewDimensions, reviewRecipients, reviewStatuses, type Detail, type Entry, type Note, type ReviewChanges } from '../shared/types.js';
import { request, message } from './api.js';

type ReviewInput = Partial<Note> & { reinspect?: boolean };
type Props = {
  notes: Note[]; save: (note: ReviewInput) => Promise<boolean>;
  openEntity: (key: string) => void; catalogue?: Map<string, Entry>;
};
const statusOf = (note: Note) => note.status || (note.resolved ? 'Resolved' : note.kind === 'Question' ? 'Question' : 'Review required');
const exportText = (notes: Note[]) => ['# Caelmor Studio review notes', '', ...notes.flatMap(note => [
  '## ' + note.entityName + ' · ' + note.kind,
  '', '- Status: ' + statusOf(note),
  '- Entity: ' + note.entity,
  '- Updated: ' + note.updated,
  '- Review area: ' + (note.dimension || 'Entity'),
  ...(note.recipient ? ['- Intended recipient: ' + note.recipient] : []),
  ...(note.category ? ['- Category: ' + note.category] : []),
  ...(note.family ? ['- Asset family: ' + note.family] : []),
  ...(note.revisionState === 'Changed' || note.revisionState === 'Removed' ? ['- Source status: ' + note.revisionState + ' since review'] : []),
  ...(note.source ? ['- Source: ' + note.source.path + (note.source.pointer ? ' (' + note.source.pointer + ')' : '')] : []),
  ...(note.scope ? ['- Scope: ' + note.scope] : []), '', note.text || 'Bookmarked for review.', ''
])].join('\n');

function ChangeReview({ open, notes }: { open: Props['openEntity']; notes: Note[] }) {
  const [data, setData] = useState<ReviewChanges>();
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const changed = notes.filter(n => n.revisionState === 'Changed' || n.revisionState === 'Removed');
  async function check(capture: boolean) {
    setBusy(true); setError('');
    try { setData(await request<ReviewChanges>('/api/review-changes', capture ? {} : undefined)); }
    catch (err) { setError(message(err)); }
    finally { setBusy(false); }
  }
  return <section className="revision-panel">
    <div className="section-line"><h2><History size={15}/> Since last review</h2><span className="tag">{changed.length} reviewed records changed</span></div>
    <div className="review-toolbar"><button disabled={busy} onClick={() => void check(false)}>{busy ? 'Reading revisions…' : 'Check changes'}</button>
      <button disabled={busy} onClick={() => void check(true)}>Set baseline to now</button></div>
    <p className="section-help">The baseline compares discovered entities across the catalogue. Individual notes keep their own last reviewed version within their review area.</p>
    {error && <p className="error-inline">{error}</p>}
    {data && <>
      <p className="muted">{data.baseline ? 'Baseline · ' + new Date(data.baseline).toLocaleString() : 'Set a baseline to track newly discovered, modified, and removed entities.'}</p>
      {data.baseline && (['added', 'modified', 'removed'] as const).map(kind => <details className="revision-list" key={kind}>
        <summary>{kind === 'added' ? 'Newly discovered' : kind === 'modified' ? 'Modified' : 'Removed'} · {data[kind].length}</summary>
        {data[kind].map(record => <div key={record.key} className="revision-result">{kind === 'removed' ? record.name :
          <button className="text-link" onClick={() => open(record.key)}>{record.name}</button>}<span>{record.category}</span></div>)}
      </details>)}
    </>}
    {!!changed.length && <details open className="revision-list"><summary>Reviewed entities needing reinspection · {changed.length}</summary>
      {changed.map(note => <div className="revision-result" key={note.id}>{note.revisionState === 'Removed' ? note.entityName :
        <button className="text-link" onClick={() => open(note.entity)}>{note.entityName}</button>}<span>{note.dimension || 'Entity'} · {note.revisionState}</span></div>)}
    </details>}
  </section>;
}

export function Review({ notes, save, openEntity, entity, catalogue }: Props & { entity?: Detail }) {
  const [editing, setEditing] = useState<ReviewInput>();
  const [selected, setSelected] = useState<string[]>([]);
  const [pending, setPending] = useState(false);
  const [filter, setFilter] = useState('Outstanding');
  const [entityFilter, setEntityFilter] = useState('');
  const [category, setCategory] = useState('');
  const [family, setFamily] = useState('');
  const [recipient, setRecipient] = useState('');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');
  const [revisions, setRevisions] = useState(false);
  const entries = entity ? notes.filter(n => n.entity === entity.key) : notes;
  const visible = entries.filter(n => (filter === 'All' || entity || (filter === 'Outstanding' ? !n.resolved :
    filter === 'Needs reinspection' ? n.revisionState === 'Changed' || n.revisionState === 'Removed' || statusOf(n) === filter : statusOf(n) === filter)) &&
    (!entityFilter || (n.entityName + ' ' + n.entity).toLowerCase().includes(entityFilter.trim().toLowerCase())) &&
    (!category || (n.category || catalogue?.get(n.entity)?.category) === category) && (!family || n.family === family) &&
    (!recipient || n.recipient === recipient) && (!dateFrom || n.updated.slice(0, 10) >= dateFrom) && (!dateTo || n.updated.slice(0, 10) <= dateTo));
  const chosen = entries.filter(n => selected.includes(n.id));
  const outstanding = visible.filter(n => !n.resolved);
  function download(items: Note[]) {
    const url = URL.createObjectURL(new Blob([exportText(items)], { type: 'text/markdown;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'caelmor-studio-review-' + new Date().toISOString().slice(0, 10) + '.md';
    link.click();
    window.setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  return <div className="review">
    <div className="review-toolbar">
      {entity ? <button className="primary" onClick={() => setEditing({ entity: entity.key, kind: 'Proposed correction', text: '', scope: '', status: 'Proposed change', dimension: 'Entity' })}><MessageSquarePlus size={15}/> New note</button> :
        <><select aria-label="Review status" value={filter} onChange={e => setFilter(e.target.value)}><option>Outstanding</option><option>All</option>
          {reviewStatuses.map(value => <option key={value}>{value}</option>)}</select>
          <button onClick={() => setRevisions(!revisions)}><History size={14}/> {revisions ? 'Hide revision tracking' : 'Since last review'}</button></>}
      <button disabled={!chosen.length} onClick={() => download(chosen)}><Download size={14}/> Export selected</button>
      <button disabled={!outstanding.length} onClick={() => download(outstanding)}><Download size={14}/> Export outstanding</button>
      {!entity && <button disabled={!visible.length} onClick={() => download(visible)}><Download size={14}/> Export filtered</button>}
    </div>
    {!entity && <div className="filter-bar review-filter">
      <input aria-label="Filter review by entity" placeholder="Entity name or ID" value={entityFilter} onChange={e => setEntityFilter(e.target.value)}/>
      <select aria-label="Review category" value={category} onChange={e => setCategory(e.target.value)}><option value="">All categories</option>
        {[...new Set(entries.map(n => n.category || catalogue?.get(n.entity)?.category).filter(Boolean))].map(value => <option key={value}>{value}</option>)}</select>
      <select aria-label="Review asset family" value={family} onChange={e => setFamily(e.target.value)}><option value="">All asset families</option>
        {[...new Set(entries.map(n => n.family).filter(Boolean))].map(value => <option key={value}>{value}</option>)}</select>
      <select aria-label="Review recipient filter" value={recipient} onChange={e => setRecipient(e.target.value)}><option value="">All recipients</option>
        {reviewRecipients.map(value => <option key={value}>{value}</option>)}</select>
      <label>From <input aria-label="Updated on or after" type="date" value={dateFrom} onChange={e => setDateFrom(e.target.value)}/></label>
      <label>To <input aria-label="Updated on or before" type="date" value={dateTo} onChange={e => setDateTo(e.target.value)}/></label>
    </div>}
    {revisions && !entity && <ChangeReview open={openEntity} notes={notes}/>}
    {editing && <form className="note-editor" onSubmit={async e => {
      e.preventDefault();
      setPending(true);
      try { if (await save(editing)) setEditing(undefined); } finally { setPending(false); }
    }}>
      <div className="preview-settings">
        <label>Type<select aria-label="Note type" value={editing.kind} onChange={e => setEditing({ ...editing, kind: e.target.value as Note['kind'] })}>
          {noteKinds.map(kind => <option key={kind}>{kind}</option>)}
        </select></label>
        <label>Decision<select aria-label="Note status" value={editing.status || 'Review required'} onChange={e => setEditing({ ...editing, status: e.target.value as Note['status'] })}>
          {reviewStatuses.map(value => <option key={value}>{value}</option>)}
        </select></label>
        <label>Review area<select aria-label="Review area" value={editing.dimension || 'Entity'} onChange={e => setEditing({ ...editing, dimension: e.target.value as Note['dimension'] })}>
          {reviewDimensions.map(value => <option key={value}>{value}</option>)}
        </select></label>
        <label>Recipient<select aria-label="Intended recipient" value={editing.recipient || ''} onChange={e => setEditing({ ...editing, recipient: e.target.value as Note['recipient'] })}>
          <option value="">Unassigned</option>{reviewRecipients.map(value => <option key={value}>{value}</option>)}
        </select></label>
      </div>
      <label>{editing.kind === 'Scoped decision' || editing.status === 'Approved' ? 'Decision scope' : 'Scope (optional)'}
        <input maxLength={1000} required={editing.kind === 'Scoped decision' || editing.status === 'Approved'} value={editing.scope || ''}
          onChange={e => setEditing({ ...editing, scope: e.target.value })} placeholder="Asset variant, quest step, or proposed change"/></label>
      <label>Review note<textarea rows={5} maxLength={20000} required={editing.kind !== 'Bookmark'} value={editing.text || ''} onChange={e => setEditing({ ...editing, text: e.target.value })}/></label>
      <div><button className="primary" disabled={pending} type="submit">Save note</button> <button type="button" onClick={() => setEditing(undefined)}>Cancel</button></div>
    </form>}
    {!visible.length && <p className="empty-state">{entity ? 'No personal review notes for this entity.' : 'No review notes match this filter.'}</p>}
    <div className="notes-list">{visible.map(note => <article key={note.id} className="note">
      <div className="note-top">
        <input type="checkbox" aria-label={'Select ' + note.kind} checked={selected.includes(note.id)} onChange={e => setSelected(e.target.checked ? [...selected, note.id] : selected.filter(id => id !== note.id))}/>
        <Bookmark size={14}/><strong>{note.kind}</strong>
        <span className="tag">{statusOf(note)}</span>
        <span>{note.dimension || 'Entity'}{note.recipient ? ' · ' + note.recipient : ''}</span>
        {(note.revisionState === 'Changed' || note.revisionState === 'Removed') && <span className="tag accent">{note.revisionState === 'Removed' ? 'Entity removed' : 'Needs reinspection'}</span>}
        <time dateTime={note.updated}>{new Date(note.updated).toLocaleString()}</time>
      </div>
      {!entity && (note.revisionState === 'Removed' ? <strong>{note.entityName}</strong> : <button className="text-link" onClick={() => openEntity(note.entity)}>{note.entityName}</button>)}
      {note.scope && <p className="mini">Scope · {note.scope}</p>}
      {note.text && <p className="verbatim">{note.text}</p>}
      <div className="note-actions">
        <button onClick={() => setEditing(note)}>Edit</button>
        <button onClick={() => void save({ ...note, status: note.resolved ? 'Review required' : 'Resolved', resolved: !note.resolved })}><Check size={13}/>{note.resolved ? 'Reopen' : 'Resolve'}</button>
        {(note.revisionState === 'Changed' || note.revisionState === 'Untracked') && <button onClick={() => void save({ ...note, reinspect: true })}>Mark reinspected</button>}
      </div>
    </article>)}</div>
  </div>;
}
