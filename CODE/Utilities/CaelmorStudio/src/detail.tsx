import { lazy, Suspense, useEffect, useMemo, useState } from 'react';
import { ArrowUpRight, Box, ChevronLeft, ChevronRight, Copy, FileCode2, FolderOpen, Image, MessageSquare, Star } from 'lucide-react';
import Markdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import type { Data, Detail, Entry, Link, Note, Source } from '../shared/types.js';
import { api, message, pretty } from './api.js';
import { Review } from './review.js';
import { ReferenceList, Relationships } from './relationships.js';
import { QuestFacts, QuestReading } from './quest-reader.js';
import { Editing } from './editor.js';
import { StructuredEditor } from './structured-editor.js';
import { editFields, editSpec, type EditField } from '../shared/edits.js';
import { object } from '../shared/quest.js';
import { ConversationPreview } from './conversation-preview.js';
import { ImageInspection } from './asset-inspection.js';

type EntityMap = Map<string, Entry>;
const ModelViewer = lazy(() => import('./viewer.js').then(module => ({ default: module.ModelViewer })));
type Open = (key: string) => void;
const row = (v: unknown) => v && typeof v === 'object' && !Array.isArray(v) ? v as Data : {};
const values = (v: unknown) => Array.isArray(v) ? v : [];
const string = (v: unknown) => typeof v === 'string' ? v : '';
const populated = (v: unknown) => v !== undefined && v !== null && v !== '' && (!Array.isArray(v) || !!v.length);
const shownField = (key: string, value: unknown) => populated(value) && key !== 'provenance';
const docSource = (d: Detail) => d.type === 'Document' ? d.sources[0] : undefined;

export function Value({ value, complete = false }: { value: unknown; complete?: boolean }) {
  if (Array.isArray(value)) {
    if (!value.length) return <span className="muted">None</span>;
    return value.every(item => typeof item !== 'object') ? <div className="inline-values">{value.map((item, i) => <span className="tag" key={i}>{String(item)}</span>)}</div> :
      <ol className="object-list">{value.map((item, i) => <li key={i}><Value value={item} complete={complete}/></li>)}</ol>;
  }
  if (value && typeof value === 'object') return <Fields data={value as Data} complete={complete}/>;
  if (complete && (value === '' || value === null || value === undefined)) return <code>{value === '' ? '""' : String(value)}</code>;
  if (value === undefined || value === null || value === '') return <span className="muted">—</span>;
  if (typeof value === 'boolean') return <span>{value ? 'Yes' : 'No'}</span>;
  return <span className="verbatim">{String(value)}</span>;
}

export function Fields({ data, omit = [], complete = false }: { data: Data; omit?: string[]; complete?: boolean }) {
  const fields = Object.entries(data).filter(([key, value]) => !omit.includes(key) && (complete || shownField(key, value)));
  if (!fields.length) return <span className="muted">No fields recorded.</span>;
  return <dl className="fields">{fields.map(([key, value]) => <div key={key}><dt>{pretty(key)}</dt><dd><Value value={value} complete={complete}/></dd></div>)}</dl>;
}

function SourceReader({ source, fields }: { source: Source; fields?: Data }) {
  const [content, setContent] = useState<{ text: string; markdown: boolean }>();
  const [error, setError] = useState('');
  const [raw, setRaw] = useState(false);
  const sourceKey = JSON.stringify(source);
  const binary = !/\.(md|json|txt|csv|cs|js|py|yaml|yml)$/i.test(source.path);
  const jsonPointer = source.path.endsWith('.json') && source.pointer?.startsWith('/');
  useEffect(() => {
    let live = true;
    setContent(undefined);
    setError('');
    if (!binary) api.source(source).then(data => {
      if (!live) return;
      if (jsonPointer) {
        const original = JSON.parse(data.text);
        const value = source.pointer!.split('/').slice(1).reduce((parent, key) => parent?.[key.replace(/~1/g, '/').replace(/~0/g, '~')], original);
        if (value === undefined) throw new Error('The source moved. Rebuild the Studio index and try again.');
        setContent({ text: JSON.stringify(value, null, 2), markdown: false });
      } else setContent(data);
    }).catch(err => { if (live) setError(message(err)); });
    return () => { live = false; };
  }, [sourceKey, binary, jsonPointer]);
  return <section className="source-reader">
    <div className="section-line"><strong>{source.label}</strong>{content?.markdown && <button onClick={() => setRaw(!raw)}>{raw ? 'Read formatted' : 'View exact source'}</button>}</div>
    <p className="source-path">{source.path}{source.pointer ? '  ·  ' + source.pointer : ''}{source.from ? '  ·  Lines ' + source.from + '–' + source.to : ''}</p>
    {binary ? <p className="muted">Use Reveal file or Open folder to inspect this source in Windows.</p> : error ?
      <p role="status" className="error-inline">{error}</p> : content ?
        content.markdown && !raw ? <div className="markdown"><Markdown remarkPlugins={[remarkGfm]} components={{
          a: ({ children, href }) => <span title={href}>{children}</span>,
          img: ({ alt }) => <span>{alt || 'Image in source document'}</span>
        }}>{content.text}</Markdown></div> : <pre className="source-code">{content.text}</pre> :
        <p className="muted">{fields ? 'Reading the repository definition…' : 'Reading source…'}</p>}
  </section>;
}

function DialogueBlock({ detail, entries, open }: { detail: Detail; entries: EntityMap; open: Open }) {
  const f = detail.fields;
  const target = entries.get(detail.links.find(l => l.label === 'Target')?.key || '');
  return <article className="dialogue-block">
    <div className="dialogue-heading">
      <span className="tag">{detail.type}</span>
      {target && <button className="text-link" onClick={() => open(target.key)}>{target.name}</button>}
      <button className="text-link dialogue-id" onClick={() => open(detail.key)}>{detail.id}<ArrowUpRight size={12}/></button>
    </div>
    {populated(f.label) && <div className="player-line"><strong>Player option</strong><span className="verbatim">{String(f.label)}</span></div>}
    {populated(f.text) && <div className="spoken verbatim">{String(f.text)}</div>}
    <details>
      <summary>{detail.type === 'Cutscene' ? 'Shots, captions and conditions' : detail.type === 'Tutorial instructions' ? 'Steps, variants and NPC reminders' : 'Conditions, effects and rewards'}</summary>
      <Fields data={f} omit={['id', 'label', 'text']}/>
    </details>
  </article>;
}

function QuestDialogue({ detail, entries, open }: { detail: Detail; entries: EntityMap; open: Open }) {
  const [records, setRecords] = useState<Detail[]>([]);
  const [filter, setFilter] = useState('All content');
  const [error, setError] = useState('');
  const [ready, setReady] = useState(false);
  const keys = useMemo(() => [...new Set(detail.links.filter(link => {
    const item = entries.get(link.key);
    return item && ['Dialogue action', 'Action', 'Crafting action', 'Gathering action', 'Tutorial instructions', 'Cutscene', 'Crossings'].includes(item.type);
  }).map(link => link.key))], [detail, entries]);
  useEffect(() => {
    let live = true;
    Promise.all(keys.map(api.entity)).then(results => {
      if (!live) return;
      setRecords(results.filter(result => result.category === 'Conversations' || result.type === 'Crossings' || populated(result.fields.label) || populated(result.fields.text)).sort((a, b) => {
        const stage = (x: Detail) => typeof x.fields.minStage === 'number' && x.fields.quest ? x.fields.minStage : 100;
        return stage(a) - stage(b);
      }));
    }).catch(err => { if (live) setError(message(err)); }).finally(() => { if (live) setReady(true); });
    return () => { live = false; };
  }, [keys]);
  const targets = new Map<string, string>();
  for (const r of records) {
    const l = r.links.find(link => link.label === 'Target');
    if (l) targets.set(l.key, entries.get(l.key)?.name || l.key);
  }
  const visible = records.filter(r => filter === 'All content' || (filter === 'Cutscenes and instructions' ?
    ['Cutscene', 'Tutorial instructions', 'Crossings'].includes(r.type) : r.links.some(l => l.label === 'Target' && l.key === filter)));
  return <section className="quest-dialogue">
    <div className="section-line"><h2>Executable conversation record</h2>
      <select aria-label="Conversation speaker or target" value={filter} onChange={e => setFilter(e.target.value)}>
        <option>All content</option><option>Cutscenes and instructions</option>{[...targets].map(([key, name]) => <option key={key} value={key}>{name}</option>)}
      </select>
    </div>
    <p className="section-help">Player options, target responses, reminders and scene captions from the gameplay source. Open conditions to inspect when each entry is available.</p>
    {error ? <p className="error-inline">{error}</p> : !ready ? <p className="muted">Reading executable conversation data…</p> :
      visible.length ? visible.map(r => <DialogueBlock detail={r} key={r.key} entries={entries} open={open}/>) : <p className="empty-state">No lines in this view.</p>}
  </section>;
}

export function EntityPage({ detail, entries, open, navigateCategory, favorite, setFavorite, notes, save, notify, previous, next, locate }: {
  detail: Detail; entries: EntityMap; open: Open; navigateCategory: () => void; favorite: boolean;
  setFavorite: () => void; notes: Note[]; save: (note: Partial<Note>) => Promise<boolean>; notify: (message: string) => void;
  previous?: () => void; next?: () => void; locate?: () => void;
}) {
  const [section, setSection] = useState('Overview');
  const [source, setSource] = useState(detail.sources[0]);
  const [find, setFind] = useState('');
  const [editingField, selectEditingField] = useState<EditField>();
  const [singleField, setSingleField] = useState(false);
  const f = detail.fields;
  const quest = detail.type === 'Quest';
  const document = docSource(detail);
  const [documentText, setDocumentText] = useState('');
  useEffect(() => {
    let live = true;
    if (document) api.source(document).then(result => { if (live) setDocumentText(result.text); }).catch(() => undefined);
    return () => { live = false; };
  }, [document]);
  const reviewCount = notes.filter(n => n.entity === detail.key && !n.resolved).length;
  const authored = detail.links.filter(l => l.label === 'Read authored material');
  const attachedMedia = detail.models?.length ? detail : detail.links.map(l => entries.get(l.key)).find(e => e && detail.links.some(l => l.key === e.key && l.label === 'Runtime model'));
  const [linked, setLinked] = useState<Detail>();
  const linkedKey = attachedMedia?.key !== detail.key ? attachedMedia?.key : undefined;
  useEffect(() => {
    let live = true;
    if (linkedKey) api.entity(linkedKey).then(v => { if (live) setLinked(v); }).catch(err => { if (live) notify(message(err)); });
    return () => { live = false; };
  }, [linkedKey]);
  const models = detail.models?.length ? detail.models : linked?.models;
  const fieldsToEdit = editFields.flatMap(field => {
    const spec = editSpec(detail.key, field);
    if (!spec || spec.group === 'actions' && !['dialogue', 'inspect'].includes(String(f.kind)) ||
      typeof spec.keys.reduce<unknown>((value, key) => object(value)[key], f) !== 'string') return [];
    return [{ field, label: spec.label }];
  });
  const activeField = editingField || fieldsToEdit[0]?.field;
  const editable = !!activeField || detail.type === 'Tutorial instructions';
  const tabs = ['Overview', ...(quest ? ['Timeline', 'Transcript', 'Preview', 'Dialogue', 'Authored material'] : []), 'Fields', 'References', 'Source', ...(editable ? ['Edit'] : []), 'Review'];
  const objectives = values(f.stages);
  const presentation = row(f.presentation);
  const questSignals = values(f.all);
  const showSource = (value: Source) => { setSource(value); setSection('Source'); };
  const reveal = (value: Source, folder: boolean) => { void api.reveal(value, folder).catch(err => notify(message(err))); };
  const copy = (value: string, label: string) => void navigator.clipboard.writeText(value)
    .then(() => notify(label + ' copied')).catch(err => notify(message(err)));
  const fieldMatches = Object.fromEntries(Object.entries(f).filter(([key, value]) =>
    (key + ' ' + JSON.stringify(value)).toLowerCase().includes(find.trim().toLowerCase())));
  const referenceMatches = [...detail.links, ...detail.incoming].filter(link =>
    [link.label, entries.get(link.key)?.name || link.key, entries.get(link.key)?.summary].join(' ').toLowerCase().includes(find.trim().toLowerCase()));
  const matchingLines = documentText.split(/\r?\n/).map((text, i) => ({ text, line: i + (document?.from || 1) }))
    .filter(line => line.text.toLowerCase().includes(find.trim().toLowerCase()));
  return <article className="entity-page">
    <div className="breadcrumbs"><button onClick={navigateCategory}>Catalogue</button><ChevronRight size={13}/><button onClick={navigateCategory}>{detail.category}</button><ChevronRight size={13}/><span>{detail.name}</span></div>
    <header className="entity-header">
      <div><div className="type-row"><span className="tag accent">{detail.type}</span><span className="muted">{detail.origin}</span></div>
      <h1>{detail.name}</h1><code>{detail.type === 'Document' ? detail.sources[0]?.path.split('/').at(-1) : detail.id}</code></div>
      <div className="entity-tools">
        {locate && <button onClick={locate}>Locate in World Atlas</button>}
        {previous && <button aria-label="Previous catalogue result" title="Previous catalogue result" onClick={previous}><ChevronLeft size={14}/></button>}
        {next && <button aria-label="Next catalogue result" title="Next catalogue result" onClick={next}><ChevronRight size={14}/></button>}
        <button title="Copy entity ID" aria-label="Copy entity ID" onClick={() => copy(detail.id, 'Entity ID')}><Copy size={14}/> ID</button>
        <button title="Copy entity reference" aria-label="Copy entity reference" onClick={() => copy(location.href, 'Entity reference')}><Copy size={14}/> Link</button>
        <button className={favorite ? 'favorite on' : 'favorite'} onClick={setFavorite} aria-label={favorite ? 'Remove favorite' : 'Add favorite'} title={favorite ? 'Remove favorite' : 'Add favorite'}><Star size={18} fill={favorite ? 'currentColor' : 'none'}/></button>
      </div>
    </header>
    <nav className="entity-tabs" aria-label="Entity sections">{tabs.map(tab => <button key={tab} className={section === tab ? 'selected' : ''} onClick={() => setSection(tab)}>{tab}{tab === 'Review' && reviewCount > 0 && <span className="small-count">{reviewCount}</span>}</button>)}</nav>
    <div className="entity-find"><input placeholder="Find in fields and references…" aria-label="Search within entity" value={find} onChange={e => setFind(e.target.value)}/>{find && <button onClick={() => setFind('')}>Clear</button>}</div>
    {find.trim() ? <section className="data-section"><h2>Matching fields and references</h2><Fields data={fieldMatches} complete/><ReferenceList links={referenceMatches.filter((l, i, a) => a.findIndex(x => x.key === l.key && x.label === l.label) === i)} entries={entries} open={open}/>
      {document && <><h2>Document matches · {matchingLines.length}</h2>{matchingLines.slice(0, 100).map(line =>
        <p key={line.line} className="verbatim"><code>{line.line}</code> · {line.text}</p>)}</>}
    </section> : <>
    {section === 'Overview' && <>
      {document ? <SourceReader source={document}/> : <>
        {detail.summary && !['Dialogue action', 'Action', 'Crafting action', 'Gathering action'].includes(detail.type) && <p className="entity-summary verbatim">{detail.summary}</p>}
        {!!models?.length && <Suspense fallback={<p className="empty-state">Opening model inspection…</p>}><ModelViewer models={models}/></Suspense>}
        {detail.image && <details className="image-reference" open={!models?.length}><summary><Image size={15}/> {detail.image.label}</summary><ImageInspection image={detail.image} name={detail.name}/></details>}
        {detail.status && <section className="data-section"><h2>Production evidence</h2><Fields data={detail.status}/></section>}
        {quest ? <>
          <section className="data-section"><div className="section-line"><h2>Objectives</h2><span className="muted">{objectives.length} stages</span></div>
            <ol className="objectives">{objectives.map((value, i) => {
              const objective = row(value);
              return <li key={string(objective.id) || i}>
                <span className="stage-index">{String(i + 1).padStart(2, '0')}</span>
                <div><strong>{string(objective.objective)}</strong><details><summary>{string(objective.id)} · Completion conditions</summary><Fields data={objective} omit={['id', 'objective']}/></details></div>
              </li>;
            })}</ol>
          </section>
          <section className="data-section"><h2>Requirements and rewards</h2><Fields data={{
            start: presentation.startHint, requiredFlags: questSignals, rewards: presentation.rewards,
            questPoints: f.questPoints, xpRewards: f.xpRewards, authoredSource: presentation.source
          }}/></section>
          <QuestFacts detail={detail} entries={entries} open={open}/>
        </> : ['Dialogue action', 'Action', 'Crafting action', 'Gathering action', 'Cutscene', 'Tutorial instructions', 'Crossings'].includes(detail.type) ?
          <DialogueBlock detail={detail} entries={entries} open={open}/> :
          Object.values(f).some(populated) && <section className="data-section">
            <h2>{detail.type === 'Equipment' ? 'Equipment properties' : 'Details'}</h2>{populated(f.provenance) && <p className="section-help">{String(f.provenance)}</p>}
            {detail.type === 'Equipment' ? <Fields data={{ ...row(f.equipment), ...(Number(f.heal) > 0 ? { heal: f.heal } : {}) }}/> :
              <Fields data={f} omit={['id', 'name', 'examine']}/>}
          </section>}
      </>}
    </>}
    {section === 'Dialogue' && <QuestDialogue detail={detail} entries={entries} open={open}/>}
    {(section === 'Timeline' || section === 'Transcript') && <QuestReading key={section} mode={section} detail={detail} entries={entries} open={open}/>}
    {section === 'Preview' && <ConversationPreview quest={detail.key} entries={entries}/>}
    {section === 'Authored material' && <section className="data-section"><h2>Written quest and dialogue packages</h2>
      <p className="section-help">Repository narrative documents may contain scenes and variants beyond the executable quest.</p>
      <ReferenceList links={authored} entries={entries} open={open}/>
    </section>}
    {section === 'Fields' && <section className="data-section"><h2>Complete structured fields</h2><Fields data={f} complete/></section>}
    {section === 'References' && <Relationships detail={detail} entries={entries} open={open}/>}
    {section === 'Source' && <section className="data-section">
      {detail.sources.map(value => <div className="source-action" key={JSON.stringify(value)}>
        <button className="text-link" onClick={() => showSource(value)}><FileCode2 size={15}/>{value.label}</button>
        {/\.(md|json|txt|csv|cs|js|py|yaml|yml)$/i.test(value.path) && <button onClick={() => void api.openSource(value).catch(err => notify(message(err)))}>Open in Notepad</button>}
        <button onClick={() => reveal(value, false)}>Reveal file</button><button onClick={() => reveal(value, true)}><FolderOpen size={14}/> Open folder</button>
      </div>)}
      {source && <SourceReader source={source} fields={f}/>}
    </section>}
    {section === 'Review' && <Review entity={detail} notes={notes} save={save} openEntity={open}/>}
    {section === 'Edit' && editable && <>
      {activeField && <div className="review-toolbar"><button className={!singleField ? 'selected' : ''} onClick={() => setSingleField(false)}>Structured form</button>
        <button className={singleField ? 'selected' : ''} onClick={() => setSingleField(true)}>Single field and patch</button></div>}
      {!singleField || !activeField ? <StructuredEditor entity={detail.key}/> : <>
      <div className="filter-bar"><label>Editable field <select aria-label="Editable field" value={activeField} onChange={e => selectEditingField(e.target.value as EditField)}>
        {fieldsToEdit.map(({ field, label }) => <option key={field} value={field}>{label}</option>)}
      </select></label></div>
      <Editing key={activeField} entity={detail.key} field={activeField}/>
      </>}
    </>}
    </>}
  </article>;
}

export function Inspector({ detail, catalog, open, notes }: { detail: Detail; catalog: EntityMap; open: Open; notes: Note[] }) {
  return <div className="inspector-content">
    <div className="inspector-title"><span>Inspector</span><span className="muted">Source view</span></div>
    <section><h2>Provenance</h2><p>{detail.origin}</p>
      {detail.sources.slice(0, 3).map(s => <div className="source-preview" key={s.path + s.label}><FileCode2 size={14}/><span title={s.path}>{s.label}</span></div>)}
    </section>
    <Relationships key={detail.key} detail={detail} entries={catalog} open={open} compact/>
    <section><h2><MessageSquare size={14}/> Personal review</h2><p>{notes.filter(n => n.entity === detail.key && !n.resolved).length} outstanding</p></section>
    <div className="inspector-footer"><Box size={13}/> Local project sources</div>
  </div>;
}
