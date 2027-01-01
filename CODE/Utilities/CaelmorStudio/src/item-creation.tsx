import { useEffect, useState } from 'react';
import { FilePlus2 } from 'lucide-react';
import { api, message } from './api.js';
import { draftAction } from './pending.js';
import type { Detail, Entry } from '../shared/types.js';

export function ItemCreation({ entries, pending }: { entries: Map<string, Entry>; pending: () => void }) {
  const templates = [...entries.values()].filter(entry => entry.key.startsWith('lowmark:items:'));
  const skills = [...entries.values()].filter(entry => entry.key.startsWith('lowmark:skills:'));
  const [template, setTemplate] = useState('');
  const [source, setSource] = useState<Detail>();
  const [id, setId] = useState('');
  const [name, setName] = useState('');
  const [examine, setExamine] = useState('');
  const [skill, setSkill] = useState('');
  const [busy, setBusy] = useState(false);
  const [preview, setPreview] = useState<{ item: object; token: string; validate: string }>();
  const [error, setError] = useState('');
  useEffect(() => {
    let live = true;
    setSource(undefined); setPreview(undefined); setSkill('');
    if (template) api.entity('lowmark:items:' + template).then(record => {
      if (live) { setSource(record); setExamine(String(record.fields.examine || '')); }
    }).catch(err => { if (live) setError(message(err)); });
    return () => { live = false; };
  }, [template]);
  const requirements = (source?.fields.equipment as { requirements?: { skill: string }[] } | undefined)?.requirements;
  async function run(queue: boolean) {
    setBusy(true); setError('');
    try {
      const data = { template, id, name, examine, skill, token: preview?.token };
      if (queue) { await draftAction('queueItem', data); pending(); }
      else setPreview(await draftAction<typeof preview>('previewItem', data));
    } catch (err) { setError(message(err)); setPreview(undefined); }
    finally { setBusy(false); }
  }
  return <section className="browse item-creation">
    <header className="browse-header"><div><h1>Create item draft</h1><p>Duplicate an authoritative Lowmark definition and review the generated record.</p></div></header>
    <form className="note-editor" onSubmit={event => { event.preventDefault(); void run(false); }}>
      <label>Existing item to duplicate<select aria-label="Existing item to duplicate" required value={template} onChange={e => setTemplate(e.target.value)}><option value="">Choose item</option>
        {templates.map(entry => <option key={entry.key} value={entry.id}>{entry.name} · {entry.id}</option>)}</select></label>
      <label>New item ID<input required aria-label="New item ID" value={id} pattern="[a-z][a-z0-9_]{1,63}" onChange={e => { setId(e.target.value); setPreview(undefined); }} placeholder="lowercase_item_id"/>
        <small>Use a new stable lowercase ID. Studio checks current and reserved IDs; publishing does not allocate any gameplay uses.</small></label>
      <label>Display name<input required aria-label="New item display name" value={name} maxLength={120} onChange={e => { setName(e.target.value); setPreview(undefined); }}/></label>
      <label>Examine description<input required aria-label="New item Examine text" value={examine} onChange={e => { setExamine(e.target.value); setPreview(undefined); }}/></label>
      {!!requirements?.length && <label>Existing equipment skill reference<select aria-label="New item equipment skill" value={skill} onChange={e => { setSkill(e.target.value); setPreview(undefined); }}>
        <option value="">Keep {requirements[0].skill}</option>{skills.map(entry => <option value={entry.id} key={entry.key}>{entry.name}</option>)}</select></label>}
      <p className="section-help">Required healing, quest status and tags are inherited from the source item. Equipment and other fields are preserved in the preview for review.</p>
      <button className="primary" disabled={busy || !source} type="submit"><FilePlus2 size={15}/> Validate generated item</button>
    </form>
    {error && <p className="error-inline" role="alert">{error}</p>}
    {preview && <section className="publication-row"><h2>Generated definition</h2>
      <pre className="source-code">{JSON.stringify(preview.item, null, 2)}</pre><details><summary>Repository validation passed</summary><pre className="source-code">{preview.validate}</pre></details>
      <button className="primary" disabled={busy} onClick={() => void run(true)}>Save item creation draft</button>
    </section>}
  </section>;
}
