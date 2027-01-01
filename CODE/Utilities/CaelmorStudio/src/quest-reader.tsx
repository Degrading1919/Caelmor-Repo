import { useEffect, useMemo, useState } from 'react';
import { ArrowUpRight, ChevronDown, FileText } from 'lucide-react';
import { api, message, pretty } from './api.js';
import { Fields } from './detail.js';
import { ReferenceList } from './relationships.js';
import { dialogueLines, object, orderBeats, questBeats, records, string, words, type Beat } from '../shared/quest.js';
import type { Detail, Entry } from '../shared/types.js';

type Props = { detail: Detail; entries: Map<string, Entry>; open: (key: string) => void };
export function useQuestRecords(detail: Detail) {
  const [result, set] = useState<{ key: string; data?: Detail[]; error?: string }>();
  const signature = [...new Set(detail.links.map(l => l.key).filter(k => /^lowmark:(actions|instructions|cutscenes|crossings):/.test(k)))].join('\n');
  useEffect(() => {
    let live = true;
    const keys = signature ? signature.split('\n') : [];
    Promise.all(keys.map(api.entity)).then(data => { if (live) set({ key: signature, data }); })
      .catch(error => { if (live) set({ key: signature, error: message(error) }); });
    return () => { live = false; };
  }, [signature]);
  return result?.key === signature ? result : undefined;
}
function targets(entries: Map<string, Entry>) {
  return new Map([...entries.values()].filter(e => e.key.startsWith('lowmark:targets:')).map(e => [e.id, e]));
}
export function TranscriptLines({ text, name, kind }: { text: string; name: string; kind: string }) {
  let last = '';
  return <div className="transcript-lines">{dialogueLines(text, name, kind).map((line, index) => {
    const heading = last !== line.speaker ? line.speaker : '';
    last = line.speaker;
    return <div key={index}>{heading && <strong className="speaker">{heading}</strong>}<span className="verbatim">{line.text || '\u00a0'}</span></div>;
  })}</div>;
}
function BeatCard({ beat, target, entries, open, expanded = false }: { beat: Beat; target?: Entry; entries: Props['entries']; open: Props['open']; expanded?: boolean }) {
  const f = beat.fields;
  const when = object(f.when || f.trigger);
  const flagList = (flags: string[]) => [...new Set(flags)].map(pretty).join(', ');
  const all = flagList([...words(f.all), ...words(when.flags)]);
  const none = flagList([...words(f.none), ...words(when.none)]);
  const any = flagList([...words(f.any), ...words(when.any)]);
  const items = [
    ...records(f.inputs).map(r => ({ ...r, label: 'Consumes' })),
    ...records(f.outputs).map(r => ({ ...r, label: 'Grants' })),
    ...records(f.conditionalOutputs).map(r => ({ ...r, label: 'May grant' })),
    ...(f.tool ? [{ id: f.tool, count: 1, label: 'Requires tool' }] : [])
  ];
  const skill = entries.get('lowmark:skills:' + string(f.skill));
  return <details className="beat-card" open={expanded}>
    <summary><span className="tag">{beat.type}</span><strong>{beat.title}</strong>{target && <span>{target.name}</span>}
      <small>{beat.gate}</small><ChevronDown size={13}/></summary>
    <div className="beat-content">
      {beat.type === 'Exchange' && !!f.label && <p className="player-line"><strong>Player option</strong><span className="verbatim">{string(f.label)}</span></p>}
      {beat.text && <TranscriptLines text={beat.text} name={target?.name || ''} kind={string(f.kind)}/>}
      {string(f.task) && <p className="verbatim">{string(f.task)}</p>}
      {records(f.variants).map((v, i) => <div className="beat-variant" key={i}><strong>Conditional instruction</strong>
        {string(v.text) && <p className="verbatim">{string(v.text)}</p>}{string(v.task) && <p className="verbatim">{string(v.task)}</p>}
        <Fields data={object(v.when)}/></div>)}
      {records(f.shots).filter(shot => shot.caption).map((shot, i) => <div className="beat-variant" key={i}>
        <strong>Scene caption</strong><TranscriptLines text={string(shot.caption)} name="" kind=""/>
      </div>)}
      {(all || none || any) && <div className="reader-conditions">
        {all && <p><strong>Requires</strong> {all}</p>}
        {none && <p><strong>Unavailable after</strong> {none}</p>}
        {any && <p><strong>Requires {String(f.anyCount || when.anyCount || 1)} from</strong> {any}</p>}
      </div>}
      {(items.length > 0 || skill) && <div className="reader-conditions">
        {items.map((value, i) => {
          const r = object(value);
          const item = entries.get('lowmark:items:' + string(r.id));
          return <p key={i}><strong>{string(r.label)}</strong> {String(r.count || 1)} × {item ?
            <button className="text-link" onClick={() => open(item.key)}>{item.name}</button> : string(r.id)}</p>;
        })}
        {skill && <p><strong>Skill</strong> <button className="text-link" onClick={() => open(skill.key)}>{skill.name}</button></p>}
      </div>}
      <details className="reader-technical"><summary>Technical conditions and effects</summary><Fields data={f} omit={['id', 'label', 'text', 'task', 'title', 'variants']}/></details>
      <div className="beat-links">{target && <button className="text-link" onClick={() => open(target.key)}>{target.name}<ArrowUpRight size={12}/></button>}
        <button className="text-link" onClick={() => open(beat.link)}>Source record<ArrowUpRight size={12}/></button></div>
    </div>
  </details>;
}
export function QuestReading({ detail, entries, open, mode }: Props & { mode: 'Timeline' | 'Transcript' }) {
  const loaded = useQuestRecords(detail);
  const beats = useMemo(() => loaded?.data ? questBeats(detail, loaded.data) : [], [detail, loaded]);
  const stages = records(detail.fields.stages);
  const people = targets(entries);
  const [allOpen, setAllOpen] = useState(false);
  const [epoch, setEpoch] = useState(0);
  const [speaker, setSpeaker] = useState('');
  const [objective, setObjective] = useState('');
  const [kind, setKind] = useState('');
  const [availability, setAvailability] = useState('');
  const [origin, setOrigin] = useState('Executable');
  const localTargets = [...new Set(beats.map(b => b.target).filter(Boolean))].filter(id => people.get(id)?.type === 'NPC placement');
  const chosenStage = objective === '' ? undefined : Number(objective);
  const speakerName = people.get(speaker)?.name.split(' ')[0].toLowerCase();
  const visible = beats.filter(b => (!speaker || b.target === speaker ||
    dialogueLines(b.text, '', '').some(line => line.speaker.split(' ')[0].toLowerCase() === speakerName)) && (!kind || b.type === kind) &&
    (!availability || b.gate.includes(availability)) && (chosenStage === undefined || b.from !== undefined && b.from <= chosenStage && (b.to ?? b.from) >= chosenStage));
  const render = (selected: Beat[]) => orderBeats(selected).map(b => <BeatCard key={b.key} beat={b} target={people.get(b.target)} entries={entries} open={open} expanded={mode === 'Transcript' || allOpen}/>);
  const scoped = (index: number) => visible.filter(b => b.from !== undefined && b.from <= index && (b.to ?? b.from) >= index);
  const authoredLinks = detail.links.filter(l => l.label === 'Read authored material');
  return <section className="quest-reading">
    <div className="section-line"><h2>{mode === 'Timeline' ? 'Player progression' : 'Conversation transcript'}</h2>
      {mode === 'Timeline' && <button onClick={() => { setAllOpen(!allOpen); setEpoch(epoch + 1); }}>{allOpen ? 'Collapse all' : 'Expand all stages'}</button>}
    </div>
    <p className="section-help">Stages follow the quest definition. A group of available entries within a stage can be taken in different orders. Conditions and completion requirements show where the source enforces a dependency.</p>
    <div className="filter-bar">
      <select aria-label="Quest reading source" value={origin} onChange={e => setOrigin(e.target.value)}><option>Executable</option><option>Authored material</option></select>
      {origin === 'Executable' && <>
        <select aria-label="Quest reading NPC" value={speaker} onChange={e => setSpeaker(e.target.value)}><option value="">All NPCs and targets</option>
          {localTargets.map(id => <option key={id} value={id}>{people.get(id)?.name}</option>)}</select>
        <select aria-label="Quest objective" value={objective} onChange={e => setObjective(e.target.value)}><option value="">All objectives</option>
          {stages.map((s, i) => <option value={i} key={string(s.id)}>{i + 1}. {string(s.objective)}</option>)}<option value={stages.length}>Quest complete</option></select>
        <select aria-label="Conversation type" value={kind} onChange={e => setKind(e.target.value)}><option value="">All types</option>
          {['Exchange', 'Interaction', 'Instruction', 'Reminder', 'Cutscene', 'Crossing'].map(v => <option key={v}>{v}</option>)}</select>
        <select aria-label="Exchange availability" value={availability} onChange={e => setAvailability(e.target.value)}><option value="">All availability</option>
          {['Conditional', 'Repeatable', 'Once', 'No stage window'].map(v => <option key={v}>{v}</option>)}</select>
      </>}
    </div>
    {origin === 'Authored material' ? <section><p className="section-help">These narrative sources contain drafts, alternate responses, and scenes that may have no executable counterpart.</p>
      <ReferenceList links={authoredLinks} entries={entries} open={open}/></section> :
      loaded?.error ? <p role="alert">{loaded.error}</p> : !loaded ? <p className="muted">Reading quest records…</p> :
      <div key={epoch}>
        {mode === 'Timeline' ? <>
          {[...stages, { id: '#complete', objective: 'After quest completion' }].map((s, i) => {
            if (chosenStage !== undefined && chosenStage !== i || i === stages.length && !scoped(i).length) return null;
            const selected = scoped(i);
            return <details className="timeline-stage" key={string(s.id)} open={allOpen || i < 2 || chosenStage === i}>
              <summary><code>{i < stages.length ? String(i + 1).padStart(2, '0') : '✓'}</code><strong>{string(s.objective)}</strong><small>{selected.length} entries</small></summary>
              <div className="timeline-body">
                {render(selected)}
                {i < stages.length && <details className="completion"><summary>Completion conditions</summary><Fields data={s} omit={['id', 'objective']} complete/></details>}
              </div>
            </details>;
          })}
          {chosenStage === undefined && visible.some(b => b.from === undefined) && <details className="timeline-stage" open={allOpen}>
            <summary><FileText size={15}/><strong>Location and state-dependent content</strong><small>No fixed objective</small></summary>
            <div className="timeline-body">{render(visible.filter(b => b.from === undefined))}</div>
          </details>}
        </> : <>
          {[...new Set(visible.map(b => b.from ?? Infinity))].sort((a, b) => a - b)
            .map(from => <section key={from} className="data-section"><h2>{Number.isFinite(from) ? (string(stages[from]?.objective) || 'After quest completion') : 'Location and state-dependent content'}</h2>
              {render(visible.filter(b => (b.from ?? Infinity) === from))}</section>)}
          {!visible.length && <p className="empty-state">No exchanges match those filters.</p>}
        </>}
      </div>}
  </section>;
}
export function QuestFacts({ detail, entries, open }: Props) {
  const participating = detail.links.filter(l => ['Characters', 'Items', 'World', 'Skills & actions'].includes(entries.get(l.key)?.category || '') &&
    (l.label === 'Involves' || l.label === 'Quest location' || l.label === 'Prerequisite quest' || l.label === 'Subsequent quest' || l.label === 'Quest item' || l.label === 'Quest skill'));
  const id = detail.id.split('.');
  const classification = id[1] === 'side' ? 'Side quest' : id[1] === 'main' ? 'Main quest' : '';
  return <section className="data-section"><h2>Quest information</h2><Fields data={{ region: id[0], classification, implementation: 'Executable Lowmark content',
    studioIndex: detail.validationFindings?.join('\n') || 'No direct index findings. Gameplay validation runs separately.',
    requirements: words(detail.fields.all) }}/><ReferenceList links={participating} entries={entries} open={open}/></section>;
}
