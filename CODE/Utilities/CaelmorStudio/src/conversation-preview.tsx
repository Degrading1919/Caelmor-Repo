import { useEffect, useState } from 'react';
import { ArrowLeft, RotateCcw } from 'lucide-react';
import { request, message, mediaUrl } from './api.js';
import { TranscriptLines } from './quest-reader.js';
import { Fields } from './detail.js';
import { applyChoice, initialPreview, previewChoices, previewConditions, type PreviewModel, type PreviewState } from '../shared/preview.js';
import { dialogueLines, records, string } from '../shared/quest.js';
import type { Data, Entry } from '../shared/types.js';

type Exchange = { action: Data; speaker: string; before: PreviewState; after: PreviewState };
export function ConversationPreview({ quest, entries }: { quest: string; entries: Map<string, Entry> }) {
  const [activeQuest, setQuest] = useState(quest);
  const [model, setModel] = useState<PreviewModel>();
  const [start, setStart] = useState(0);
  const [target, setTarget] = useState('');
  const [flag, setFlag] = useState('');
  const [item, setItem] = useState('');
  const [counter, setCounter] = useState('');
  const [state, setState] = useState<PreviewState>();
  const [turns, setTurns] = useState<Exchange[]>([]);
  const [error, setError] = useState('');
  const [blocked, setBlocked] = useState(false);
  const [playerView, setPlayerView] = useState(false);
  const [lineIndex, setLineIndex] = useState(0);
  useEffect(() => {
    let live = true;
    setError(''); setModel(undefined);
    request<PreviewModel>('/api/preview?key=' + encodeURIComponent(activeQuest)).then(data => {
      if (!live) return;
      setModel(data); setState(initialPreview(data, 0)); setTarget(''); setStart(0); setTurns([]);
    }).catch(err => { if (live) setError(message(err)); });
    return () => { live = false; };
  }, [activeQuest]);
  if (error) return <p role="alert" className="error-inline">{error}</p>;
  if (!model || !state) return <p className="empty-state">Loading offline conversation data…</p>;
  const reset = (stage: number) => { setStart(stage); setState(initialPreview(model, stage)); setTurns([]); setLineIndex(0); };
  const stages = records(model.quest.stages);
  const options = previewChoices(model, state, target);
  const available = options.filter(c => !c.offered.length && !c.blocked.length);
  const unavailable = options.filter(c => c.offered.length || c.blocked.length);
  const cond = previewConditions(model);
  const people = model.targets.filter(t => t.kind === 'npc' && model.actions.some(a => a.target === t.id && ['dialogue', 'inspect'].includes(string(a.kind))));
  const targetName = string(people.find(t => t.id === target)?.name);
  const last = turns.at(-1);
  const choose = (action: Data) => {
    const after = applyChoice(model, state, target, string(action.id));
    setTurns([...turns, { action, speaker: targetName, before: state, after }]);
    setLineIndex(0); setState(after);
  };
  const replies = last ? dialogueLines(string(last.action.text), last.speaker, string(last.action.kind)) : [];
  const spoken = string(last?.action.label);
  const lines = last && /[.?!"\u2019\u201d)]\s*$/.test(spoken.trim()) && replies[0]?.text !== spoken ?
    [{ speaker: 'You', text: spoken }, ...replies] : replies;
  const currentLine = lines[lineIndex];
  const person = entries.get('lowmark:targets:' + target);
  const speaking = currentLine?.speaker || targetName;
  const image = currentLine && currentLine.speaker !== 'You' && speaking && targetName.startsWith(speaking) ? person?.image : undefined;
  return <section className="quest-reading conversation-preview">
    <div className="section-line"><h2>Offline conversation preview</h2><div className="entity-tools">
      <button className={playerView ? 'selected' : ''} onClick={() => setPlayerView(true)}>Player View</button>
      <button className={!playerView ? 'selected' : ''} onClick={() => setPlayerView(false)}>Technical view</button>
    </div><span className="tag">Simulated session</span></div>
    <p className="section-help">{playerView ? 'Dialogue only. Movement, combat and world interactions are outside this preview.' :
      'Assumes you are within reach of the selected NPC. The starting stage is seeded with known prior completion flags and minimum counters. Set branch conditions explicitly. Movement, timing, equipped tools, lessons, reminders, cutscenes, XP and world interactions are not run here.'}</p>
    <div className="preview-settings">
      <label>Quest<select aria-label="Preview quest" value={activeQuest} onChange={e => setQuest(e.target.value)}>{[...entries.values()].filter(e => e.type === 'Quest').map(q => <option key={q.key} value={q.key}>{q.name}</option>)}</select></label>
      <label>Starting stage<select value={start} onChange={e => reset(Number(e.target.value))}>{stages.map((s, i) => <option key={i} value={i}>{i + 1}. {string(s.objective)}</option>)}<option value={stages.length}>After completion</option></select></label>
      <label>NPC<select aria-label="Preview NPC" value={target} onChange={e => setTarget(e.target.value)}><option value="">Choose an NPC</option>{people.map(t => <option key={string(t.id)} value={string(t.id)}>{string(t.name)}</option>)}</select></label>
    </div>
    {!playerView && <p className="section-help"><strong>Current stage</strong> · {string(stages[state.stage]?.objective) || 'Completed'}</p>}
    <div className="review-toolbar">
      <button disabled={!last} onClick={() => { if (last) { setState(last.before); setTurns(turns.slice(0, -1)); setLineIndex(0); } }}><ArrowLeft size={14}/> Previous choice</button>
      <button onClick={() => reset(start)}><RotateCcw size={14}/> Restart conversation</button>
    </div>
    {playerView ? <section className="player-conversation">
      <div className="player-speaker">
        {image ? <img src={mediaUrl(image.path)} alt=""/> : <span aria-hidden="true">{speaking.split(' ').map(word => word[0]).slice(0, 2).join('') || '…'}</span>}
        <strong>{speaking || 'Conversation'}</strong>
      </div>
      {currentLine ? <><blockquote className="verbatim" aria-live="polite">{currentLine.text}</blockquote>
        <button className="primary" onClick={() => setLineIndex(lineIndex + 1)}>Continue</button></> :
        <><h2>What do you say?</h2>
          {available.map(({ action }) => <button className="preview-choice" key={string(action.id)} onClick={() => choose(action)}>{string(action.label)}</button>)}
          {!available.length && <p className="section-help">{target ? 'There is nothing more to say here under the current conditions.' : 'Choose someone to talk to.'}</p>}
        </>}
    </section> : <>
    <details className="preview-state"><summary>Adjust preview conditions</summary>
      <div className="preview-settings">
        <label>Flag<select value={flag} onChange={e => setFlag(e.target.value)}><option value="">Choose flag</option>{cond.map(f => <option key={f}>{f}</option>)}</select></label>
        <button disabled={!flag} onClick={() => setState({ ...state, flags: state.flags.includes(flag) ? state.flags.filter(f => f !== flag) : [...state.flags, flag] })}>{state.flags.includes(flag) ? 'Clear flag' : 'Set flag'}</button>
        <label>Item<select value={item} onChange={e => setItem(e.target.value)}><option value="">Choose item</option>{model.items.map(i => <option value={string(i.id)} key={string(i.id)}>{string(i.name)}</option>)}</select></label>
        <label>Item count<input type="number" min="0" max="9999" disabled={!item} value={state.items[item] || 0} onChange={e => setState({ ...state, items: { ...state.items, [item]: Math.min(9999, Math.max(0, Math.floor(Number(e.target.value) || 0))) } })}/></label>
        <label>Counter<select value={counter} onChange={e => setCounter(e.target.value)}><option value="">Choose counter</option>{[...new Set(stages.flatMap(s => records(s.counterRequirements).map(r => string(r.id))))].map(id => <option key={id}>{id}</option>)}</select></label>
        <label>Counter value<input type="number" min="0" max="9999" disabled={!counter} value={state.counters[counter] || 0} onChange={e => setState({ ...state, counters: { ...state.counters, [counter]: Math.min(9999, Math.max(0, Math.floor(Number(e.target.value) || 0))) } })}/></label>
      </div>
      <Fields data={state} complete/>
    </details>
    {turns.length > 0 && <div className="preview-history">{turns.map((turn, index) => <article className="dialogue-block" key={index}>
      <div className="dialogue-heading"><span className="tag">Player</span><strong>{string(turn.action.label)}</strong></div>
      <div className="beat-content"><TranscriptLines text={string(turn.action.text)} name={turn.speaker} kind={string(turn.action.kind)}/>
      <details><summary>Resulting state changes</summary><Fields data={{
        fromStage: turn.before.stage + 1, toStage: turn.after.stage + 1,
        flagsAdded: turn.after.flags.filter(flag => !turn.before.flags.includes(flag)),
        itemChanges: Object.fromEntries(Object.entries(turn.after.items).filter(([id, count]) => (turn.before.items[id] || 0) !== count)
          .map(([id, count]) => [id, count - (turn.before.items[id] || 0)])),
        counters: Object.fromEntries(Object.entries(turn.after.counters).filter(([id, count]) => (turn.before.counters[id] || 0) !== count))
      }} complete/></details></div>
    </article>)}</div>}
    <h2>Available responses</h2>
    {available.map(({ action }) => <button className="preview-choice" key={string(action.id)} onClick={() => choose(action)}>{string(action.label) || string(action.id)}</button>)}
    {!available.length && <p className="section-help">{target ? 'No supported responses with the current preview conditions.' : 'Choose an NPC to see responses.'}</p>}
    {!!unavailable.length && <><button onClick={() => setBlocked(!blocked)}>{blocked ? 'Hide unavailable responses' : 'Show unavailable responses'} ({unavailable.length})</button>
      {blocked && unavailable.map(c => <div className="beat-variant" key={string(c.action.id)}><strong>{string(c.action.label)}</strong><p>{[...c.offered, ...c.blocked].join(' · ')}</p></div>)}</>}
    </>}
  </section>;
}
