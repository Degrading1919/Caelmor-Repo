import { useState } from 'react';
import { Bookmark, Check, Download, MessageSquarePlus } from 'lucide-react';
import { noteKinds, type Detail, type Note } from '../shared/types.js';

type Props = {
  notes: Note[]; save: (note: Partial<Note>) => Promise<boolean>;
  openEntity: (key: string) => void;
};
const exportText = (notes: Note[]) => ['# Caelmor Studio review notes', '', ...notes.flatMap(note => [
  '## ' + note.entityName + ' · ' + note.kind,
  '', '- Status: ' + (note.resolved ? 'Resolved' : 'Outstanding'),
  '- Entity: ' + note.entity,
  '- Updated: ' + note.updated,
  ...(note.source ? ['- Source: ' + note.source.path + (note.source.pointer ? ' (' + note.source.pointer + ')' : '')] : []),
  ...(note.scope ? ['- Scope: ' + note.scope] : []), '', note.text || 'Bookmarked for review.', ''
])].join('\n');

export function Review({ notes, save, openEntity, entity }: Props & { entity?: Detail }) {
  const [editing, setEditing] = useState<Partial<Note>>();
  const [selected, setSelected] = useState<string[]>([]);
  const [pending, setPending] = useState(false);
  const [filter, setFilter] = useState('Outstanding');
  const entries = entity ? notes.filter(n => n.entity === entity.key) : notes;
  const visible = filter === 'All' || entity ? entries : entries.filter(n => n.resolved === (filter === 'Resolved'));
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
      {entity ? <button className="primary" onClick={() => setEditing({ entity: entity.key, kind: 'Proposed correction', text: '', scope: '' })}><MessageSquarePlus size={15}/> New note</button> :
        <select aria-label="Review status" value={filter} onChange={e => setFilter(e.target.value)}><option>Outstanding</option><option>All</option><option>Resolved</option></select>}
      <button disabled={!selected.length} onClick={() => download(entries.filter(n => selected.includes(n.id)))}><Download size={14}/> Export selected</button>
      <button disabled={!entries.some(n => !n.resolved)} onClick={() => download(entries.filter(n => !n.resolved))}><Download size={14}/> Export outstanding</button>
    </div>
    {editing && <form className="note-editor" onSubmit={async e => {
      e.preventDefault();
      setPending(true);
      try { if (await save(editing)) setEditing(undefined); } finally { setPending(false); }
    }}>
      <label>Type<select aria-label="Note type" value={editing.kind} onChange={e => setEditing({ ...editing, kind: e.target.value as Note['kind'] })}>
        {noteKinds.map(kind => <option key={kind}>{kind}</option>)}
      </select></label>
      <label>{editing.kind === 'Scoped decision' ? 'Decision scope' : 'Scope (optional)'}<input maxLength={1000} required={editing.kind === 'Scoped decision'} value={editing.scope || ''} onChange={e => setEditing({ ...editing, scope: e.target.value })} placeholder="Asset variant, quest step, or proposed change"/></label>
      <label>Review note<textarea rows={5} maxLength={20000} required={editing.kind !== 'Bookmark'} value={editing.text || ''} onChange={e => setEditing({ ...editing, text: e.target.value })}/></label>
      <div><button className="primary" disabled={pending} type="submit">Save note</button> <button type="button" onClick={() => setEditing(undefined)}>Cancel</button></div>
    </form>}
    {!visible.length && <p className="empty-state">{entity ? 'No personal review notes for this entity.' : 'No review notes match this filter.'}</p>}
    <div className="notes-list">{visible.map(note => <article key={note.id} className="note">
      <div className="note-top">
        <input type="checkbox" aria-label={'Select ' + note.kind} checked={selected.includes(note.id)} onChange={e => setSelected(e.target.checked ? [...selected, note.id] : selected.filter(id => id !== note.id))}/>
        <Bookmark size={14}/><strong>{note.kind}</strong>
        <span>{note.resolved ? 'Resolved' : 'Outstanding'}</span>
        <time dateTime={note.updated}>{new Date(note.updated).toLocaleString()}</time>
      </div>
      {!entity && <button className="text-link" onClick={() => openEntity(note.entity)}>{note.entityName}</button>}
      {note.scope && <p className="mini">Scope · {note.scope}</p>}
      {note.text && <p className="verbatim">{note.text}</p>}
      <div className="note-actions">
        <button onClick={() => setEditing(note)}>Edit</button>
        <button onClick={() => void save({ ...note, resolved: !note.resolved })}><Check size={13}/>{note.resolved ? 'Reopen' : 'Resolve'}</button>
      </div>
    </article>)}</div>
  </div>;
}
