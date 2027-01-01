import { useState } from 'react';
import { ArrowDownLeft, ArrowUpRight } from 'lucide-react';
import type { Detail, Entry, Link } from '../shared/types.js';

function group(entry: Entry | undefined, label: string) {
  if (entry?.type === 'Document') return 'Source documents';
  if (/^(Grants|Conditionally grants|Rewards|Produces)/.test(label)) return 'Rewards';
  if (entry?.category === 'Characters') return 'Characters';
  if (entry?.category === 'World') return 'Locations';
  if (entry?.category === 'Items') return 'Items';
  if (entry?.category === 'Conversations') return 'Conversations';
  if (entry?.type === 'Skill') return 'Skills';
  if (entry?.category === 'Skills & actions' || entry?.category === 'Recipes & resources') return 'Actions';
  if (entry?.category === 'Assets' || entry?.category === 'Materials') return 'Assets';
  return 'Other dependencies';
}
const groups = ['Characters', 'Locations', 'Items', 'Conversations', 'Actions', 'Skills', 'Rewards', 'Assets', 'Source documents', 'Other dependencies'];
function relation(label: string) {
  if (/^Requires|^Checks|^Blocked/.test(label)) return 'Requires';
  if (/grants|produces/i.test(label)) return 'Grants';
  if (/consum|removes/i.test(label)) return 'Consumes';
  if (/model|renders/i.test(label)) return 'Renders with';
  if (/location|placed at|involves|location content/i.test(label)) return 'Appears in';
  if (label === 'Spoken by') return 'Spoken by';
  return label;
}
export function ReferenceList({ links, entries, open }: { links: Link[]; entries: Map<string, Entry>; open: (key: string) => void }) {
  const grouped = new Map<string, Set<string>>();
  for (const { key, label } of links) {
    if (!grouped.has(key)) grouped.set(key, new Set());
    grouped.get(key)!.add(label);
  }
  const names = new Map<string, number>();
  for (const key of grouped.keys()) {
    const name = entries.get(key)?.name || key;
    names.set(name, (names.get(name) || 0) + 1);
  }
  return <div className="reference-list">{[...grouped].map(([key, labels]) => {
    const entry = entries.get(key);
    const name = entry?.name || key;
    const subtitle = (names.get(name) || 0) > 1 ? (entry?.id || key) + ' · ' : '';
    if (labels.size === 1) return <button key={key} onClick={() => open(key)}>
      <span><strong>{name}</strong><small>{subtitle}{[...labels][0]}</small></span><ArrowUpRight size={12}/>
    </button>;
    return <details key={key} className="reference-record"><summary><strong>{name}</strong> <small>{subtitle}{labels.size} relationships</small></summary>
      <ul>{[...labels].map(label => <li key={label}>{label}</li>)}</ul>
      <button className="text-link" onClick={() => open(key)}>Open record <ArrowUpRight size={12}/></button>
    </details>;
  })}</div>;
}
export function Relationships({ detail, entries, open, compact = false }: {
  detail: Detail; entries: Map<string, Entry>; open: (key: string) => void; compact?: boolean;
}) {
  const [filter, setFilter] = useState('');
  const [kind, setKind] = useState('');
  const [direction, setDirection] = useState('Outgoing');
  const kinds = [...new Set([...detail.links, ...detail.incoming].map(link => relation(link.label)))].sort();
  const selected = direction === 'Outgoing' ? detail.links : detail.incoming;
  const matches = selected.filter(l => (!kind || relation(l.label) === kind) &&
    [l.label, l.key, entries.get(l.key)?.name].join(' ').toLowerCase().includes(filter.toLowerCase().trim()));
  const Icon = direction === 'Outgoing' ? ArrowUpRight : ArrowDownLeft;
  return <section className={'relationships' + (compact ? ' compact' : '')}>
    <h2><Icon size={14}/> Relationships</h2>
    <div className="relationship-toolbar">
      <select aria-label="Relationship direction" value={direction} onChange={e => setDirection(e.target.value)}>
        <option value="Outgoing">Outgoing ({detail.links.length})</option><option value="Incoming">Incoming ({detail.incoming.length})</option>
      </select>
      <select aria-label="Relationship type" value={kind} onChange={e => setKind(e.target.value)}><option value="">All relationships</option>
        {kinds.map(k => <option key={k}>{k}</option>)}</select>
      <input aria-label="Find references" placeholder="Find references…" value={filter} onChange={e => setFilter(e.target.value)}/>
    </div>
    {!matches.length && <p className="muted">No matching references.</p>}
    {groups.map(category => {
      const links = matches.filter(l => group(entries.get(l.key), l.label) === category);
      return links.length > 0 && <details key={category} open={!compact || !!filter || !!kind || ['Characters', 'Locations', 'Assets', 'Source documents'].includes(category)}>
        <summary>{category} <small>{links.length}</small></summary><ReferenceList links={links} entries={entries} open={open}/>
      </details>;
    })}
  </section>;
}
