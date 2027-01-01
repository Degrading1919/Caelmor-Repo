import { useEffect, useState } from 'react';
import { Save } from 'lucide-react';
import { message, request } from './api.js';
import { draftAction, draftsApi } from './pending.js';
import type { EditControl, EditValue } from '../shared/edits.js';
import type { Draft, Pending } from '../shared/drafts.js';

export function StructuredEditor({ entity }: { entity: string }) {
  const [fields, setFields] = useState<EditControl[]>();
  const [drafts, setDrafts] = useState<Draft[]>([]);
  const [values, setValues] = useState<Record<string, EditValue>>({});
  const [notice, setNotice] = useState('');
  const [busy, setBusy] = useState(false);
  useEffect(() => {
    let live = true;
    Promise.all([request<EditControl[]>('/api/edit-controls?entity=' + encodeURIComponent(entity)), draftsApi()]).then(([controls, pending]) => {
      if (!live) return;
      const scoped = pending.drafts.filter(d => d.entity === entity);
      setFields(controls); setDrafts(scoped);
      setValues(Object.fromEntries(controls.map(field => [field.field, scoped.find(d => d.field === field.field)?.after as EditValue ?? field.value])));
    }).catch(err => { if (live) setNotice(message(err)); });
    return () => { live = false; };
  }, [entity]);
  function set(id: string, value: EditValue) { setValues(before => ({ ...before, [id]: value })); }
  const changed = (fields || []).filter(f => values[f.field] !== (drafts.find(d => d.field === f.field)?.after ?? f.value));
  async function queue() {
    setBusy(true); setNotice('');
    try {
      const result = await draftAction<Pending>('queueBatch', { fields: changed.map(f => ({
        entity, field: f.field, value: values[f.field], before: f.value, updated: drafts.find(d => d.field === f.field)?.updated
      })) });
      setDrafts(result.drafts.filter(d => d.entity === entity)); setNotice('Drafts saved. Review their combined effect in Pending changes.');
    } catch (err) { setNotice(message(err)); }
    finally { setBusy(false); }
  }
  return <section className="data-section structured-editor">
    <div className="section-line"><h2>Structured authoring</h2><button className="primary" disabled={!changed.length || busy} onClick={() => void queue()}><Save size={14}/> Save form to drafts</button></div>
    <p className="section-help">The form exposes supported fields already present in the source. IDs, flags, rules and other fields remain in the Fields tab. Validate the pending batch before applying it.</p>
    {notice && <p className="section-help" role="status">{notice}</p>}
    {!fields && <p className="section-help">Loading schema controls…</p>}
    {fields?.length === 0 && <p className="empty-state">No supported fields on this record.</p>}
    {[...new Set(fields?.map(f => f.group))].map(group => <details className="structured-group" key={group} open={group !== 'Conditional reminders'}>
      <summary>{group}</summary>
      <div className="structured-fields">{fields?.filter(f => f.group === group).map(f => {
        const value = values[f.field] ?? f.value;
        const label = f.title + (f.field.startsWith('reminder:') ? ' · ' + reminderName(f.field) : '');
        return <label key={f.field}>
          <span>{label}{value !== f.value && <small> · Draft</small>}</span>
          {f.kind === 'boolean' ? <input aria-label={label} type="checkbox" checked={Boolean(value)} onChange={e => set(f.field, e.target.checked)}/> :
            f.options?.length ? <select aria-label={label} value={String(value)} onChange={e => set(f.field, e.target.value)}>
              {[...new Set([String(value), ...f.options])].map(option => <option key={option}>{option}</option>)}</select> :
            f.kind === 'integer' || f.kind === 'number' ? <input aria-label={label} type="number" min={f.min ?? f.exclusiveMinimum} max={f.max} step={f.kind === 'integer' ? 1 : 'any'}
              value={String(value)} onChange={e => set(f.field, e.target.value === '' ? '' : Number(e.target.value))}/> :
            f.multiline || f.field === 'examine' || f.field === 'questDescription' ? <textarea aria-label={label} rows={3} value={String(value)} onChange={e => set(f.field, e.target.value)}/> :
            <input aria-label={label} value={String(value)} onChange={e => set(f.field, e.target.value)}/>}
          {!!f.description && <small>{f.description}</small>}
        </label>;
      })}</div>
    </details>)}
  </section>;
}
function reminderName(field: string) {
  try {
    const [target, when] = JSON.parse(decodeURIComponent(field.slice('reminder:'.length)));
    return [target, when?.stageFrom, ...(when?.flags || [])].filter(Boolean).join(' / ');
  } catch { return 'Conditional reminder'; }
}
