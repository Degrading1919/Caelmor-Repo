import { lazy, Suspense, useEffect, useMemo, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import {
  ArrowLeft, ArrowRight, ArrowUpRight, BookOpen, Box, ChevronRight, CircleAlert, Clock3, FileText, Gem, Grid2X2, Layers3,
  List, Map as MapIcon, MessageSquare, Moon, Mountain, PanelLeft, PanelRight, Pin, Plus, RefreshCw, ScrollText, Search, Star, Sun, Swords, Users, X, Zap
} from 'lucide-react';
import { categories, type Catalogue, type Category, type Detail, type Entry, type Note } from '../shared/types.js';
import { api, message } from './api.js';
import { EntityPage, Inspector } from './detail.js';
import { Review } from './review.js';
import { AssetComparison } from './asset-inspection.js';
import { PendingChanges } from './pending.js';
import { CharacterLab } from './character-lab.js';
import { ItemCreation } from './item-creation.js';
import './studio.css';

const WorldAtlas = lazy(() => import('./world-atlas.js').then(module => ({ default: module.WorldAtlas })));

const icons = {
  Quests: ScrollText, Conversations: MessageSquare, Characters: Users, Items: Swords,
  'Skills & actions': Zap, 'Recipes & resources': Layers3, World: MapIcon,
  Assets: Box, Materials: Gem, 'Lore & factions': BookOpen, Validation: CircleAlert
};
type Page = Category | 'Favorites' | 'Recent' | 'Review queue' | 'Compare' | 'Pending changes' | 'Character Lab' | 'Create item' | 'World Atlas';
const questKey = 'lowmark:quests:lowmark.main.01_true_line';
const pageSet = new Set<string>([...categories, 'Favorites', 'Recent', 'Review queue', 'Compare', 'Pending changes', 'Character Lab', 'Create item', 'World Atlas']);
const validPage = (value: string): value is Page => pageSet.has(value);
const formatDate = (value: string) => new Date(value).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });

function useStored<T>(key: string, fallback: T) {
  const [value, set] = useState<T>(() => {
    try { return JSON.parse(localStorage.getItem('caelmor.studio.' + key) || 'null') ?? fallback; }
    catch { return fallback; }
  });
  useEffect(() => { try { localStorage.setItem('caelmor.studio.' + key, JSON.stringify(value)); } catch { /* Storage can be disabled by the browser. */ } }, [key, value]);
  return [value, set] as const;
}

function route(restore = true) {
  let previous = '';
  try { previous = localStorage.getItem('caelmor.studio.lastRoute') || ''; } catch { /* Workspace storage is optional. */ }
  const hash = location.hash || (restore ? previous : '');
  const params = new URLSearchParams(hash.slice(1));
  const page = params.get('page');
  return {
    key: params.get('entity') || (!hash ? questKey : ''),
    page: page && validPage(page) ? page : 'Quests' as Page,
    query: params.get('search') || ''
  };
}
function urlFor(page: Page, key = '', query = '') {
  const params = new URLSearchParams({ page });
  if (key) params.set('entity', key);
  if (query) params.set('search', query);
  return '#' + params;
}
function Thumb({ entry }: { entry: Entry }) {
  const [failed, setFailed] = useState(false);
  if (entry.image && !failed) return <img src={'/api/thumbnail?path=' + encodeURIComponent(entry.image.path)} loading="lazy" alt="" onError={() => setFailed(true)}/>;
  const Icon = entry.modelCount ? Box : icons[entry.category] || FileText;
  return <span className="thumbnail-placeholder"><Icon size={27} strokeWidth={1.25}/></span>;
}
function Browser({ entries, name, query, open, layout, setLayout, picked, select, compare, notes }: {
  entries: Entry[]; name: string; query: string; open: (key: string, order: string[]) => void;
  layout: 'Gallery' | 'Table'; setLayout: (v: 'Gallery' | 'Table') => void;
  picked: string[]; select: (key: string) => void; compare: () => void; notes: Note[];
}) {
  const [type, setType] = useState('All types');
  const [origin, setOrigin] = useState('All sources');
  const [sortMode, setSort] = useState('Name A–Z');
  const [limit, setLimit] = useState(72);
  const [facets, setFacets] = useState<Record<string, string[]>>({});
  const [tile, setTile] = useStored('thumbnailSize', 155);
  const isAssets = name === 'Assets' || name === 'Materials' || !!query && entries.some(e => e.facets);
  const reviewByKey = new Map<string, string[]>();
  for (const note of notes) reviewByKey.set(note.entity, [...(reviewByKey.get(note.entity) || []), note.status || (note.resolved ? 'Resolved' : note.kind),
    ...(note.revisionState === 'Changed' ? ['Needs reinspection'] : [])]);
  const facetValues = (entry: Entry, facet: string) => {
    const known = facet === 'Personal review' ? reviewByKey.get(entry.key) : entry.facets?.[facet];
    return known?.length ? known : ['Unrecorded'];
  };
  const facetNames = Object.keys(entries.find(e => e.facets)?.facets || {});
  if (isAssets) facetNames.push('Personal review');
  const types = [...new Set(entries.map(e => e.type))].sort();
  const origins = [...new Set(entries.map(e => e.origin))].sort();
  const filtered = entries.filter(e => (type === 'All types' || e.type === type) && (origin === 'All sources' || e.origin === origin) &&
    Object.entries(facets).every(([facet, values]) => !values.length || values.some(value => facetValues(e, facet).includes(value))));
  if (sortMode === 'Name Z–A') filtered.reverse();
  if (sortMode === 'Type') filtered.sort((a, b) => a.type.localeCompare(b.type));
  if (sortMode === 'Most model variants') filtered.sort((a, b) => b.modelCount - a.modelCount);
  const list = filtered.slice(0, limit);
  const track = (key: string) => open(key, filtered.map(e => e.key));
  const checkbox = (e: Entry) => e.facets && <input type="checkbox" checked={picked.includes(e.key)} disabled={picked.length >= 4 && !picked.includes(e.key)}
    aria-label={'Select ' + e.name + ' for comparison'} onClick={event => event.stopPropagation()} onChange={() => select(e.key)}/>;
  return <section className="browse">
    <div className="breadcrumbs"><span>Catalogue</span><ChevronRight size={13}/><span>{name}</span></div>
    <header className="browse-header">
      <div><h1>{name}</h1><p>{query ? 'Results for “' + query + '”' : name === 'Assets' ? 'Models, concept sheets and production exports' : filtered.length.toLocaleString() + ' records'}</p></div>
      <div className="segmented">
        <button title="Table view" aria-label="Table view" aria-pressed={layout === 'Table'} className={layout === 'Table' ? 'selected' : ''} onClick={() => setLayout('Table')}><List size={17}/></button>
        <button title="Gallery view" aria-label="Gallery view" aria-pressed={layout === 'Gallery'} className={layout === 'Gallery' ? 'selected' : ''} onClick={() => setLayout('Gallery')}><Grid2X2 size={16}/></button>
      </div>
    </header>
    <div className="filter-bar">
      <select aria-label="Filter by type" value={type} onChange={e => { setType(e.target.value); setLimit(72); }}><option>All types</option>{types.map(t => <option key={t}>{t}</option>)}</select>
      <select aria-label="Filter by source" value={origin} onChange={e => { setOrigin(e.target.value); setLimit(72); }}><option>All sources</option>{origins.map(t => <option key={t}>{t}</option>)}</select>
      <select aria-label="Sort results" value={sortMode} onChange={e => setSort(e.target.value)}><option>Name A–Z</option><option>Name Z–A</option><option>Type</option><option>Most model variants</option></select>
      <span>{filtered.length.toLocaleString()} shown in scope</span>
    </div>
    {isAssets && <div className="facet-bar">
      {facetNames.map(facet => {
        const options = [...new Set(entries.flatMap(e => facetValues(e, facet)))].sort();
        return <details className="facet" key={facet}><summary>{facet}{facets[facet]?.length ? ' (' + facets[facet].length + ')' : ''}</summary>
          <div className="facet-options">{options.map(value => <label key={value}><input type="checkbox" checked={!!facets[facet]?.includes(value)} onChange={e => {
            const current = facets[facet] || [];
            setFacets({ ...facets, [facet]: e.target.checked ? [...current, value] : current.filter(v => v !== value) }); setLimit(72);
          }}/><span>{value}</span></label>)}</div>
        </details>;
      })}
      {Object.values(facets).some(v => v.length) && <button onClick={() => setFacets({})}>Clear filters</button>}
      {layout === 'Gallery' && <label className="thumbnail-slider">Thumbnail size<input aria-label="Thumbnail size" type="range" min="122" max="290" step="7" value={tile} onChange={e => setTile(Number(e.target.value))}/></label>}
      <button className="primary" disabled={picked.length < 2} onClick={compare}>Compare selected ({picked.length})</button>
    </div>}
    {!list.length ? <p className="empty-state">No matching records.</p> : layout === 'Gallery' ?
      <div className="gallery" style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(' + tile + 'px, 1fr))' }}>{list.map(e => <div key={e.key} className="gallery-cell">
        <button className="gallery-tile" onClick={() => track(e.key)}>
          <div className="tile-image" style={{ height: Math.round(tile * .68) }}><Thumb entry={e}/></div><strong title={e.name}>{e.name}</strong>
          <span>{e.type}{e.modelCount > 0 && ' · ' + e.modelCount + ' GLB' + (e.modelCount === 1 ? '' : 's')}</span>
        </button><div className="tile-selection">{checkbox(e)}</div>
      </div>)}</div> :
      <table className="catalogue-table">
        <thead><tr><th>Name</th><th>Type</th><th>Source</th><th><span className="sr-only">Open</span></th></tr></thead>
        <tbody>{list.map(e => <tr key={e.key} onClick={() => track(e.key)}>
          <td>{checkbox(e)}<button onClick={event => { event.stopPropagation(); track(e.key); }}><Thumb entry={e}/><span>{e.name}<small>{e.type === 'Document' ? e.id.split('/').at(-1) : e.id}</small></span></button></td>
          <td>{e.type}</td><td>{e.origin}</td><td><ChevronRight size={14}/></td>
        </tr>)}</tbody>
      </table>}
    {filtered.length > limit && <div className="more"><button onClick={() => setLimit(limit + 72)}>Show more · {filtered.length - limit} remaining</button></div>}
  </section>;
}
function ResizeRail({ move, side, reset }: { move: (n: number) => void; side: 'left' | 'right'; reset: () => void }) {
  return <div className={'resize-rail ' + side} role="separator" aria-label={'Resize ' + side + ' panel'} aria-orientation="vertical" tabIndex={0}
    onDoubleClick={reset} onKeyDown={e => { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { e.preventDefault(); move(e.key === 'ArrowLeft' ? -16 : 16); } }}
    onPointerDown={e => { e.currentTarget.setPointerCapture(e.pointerId); e.preventDefault(); }}
    onPointerMove={e => { if (e.currentTarget.hasPointerCapture(e.pointerId)) move(e.movementX); }}
    onPointerUp={e => { if (e.currentTarget.hasPointerCapture(e.pointerId)) e.currentTarget.releasePointerCapture(e.pointerId); }}
  />;
}

function Studio() {
  const [nav, setNav] = useState(route);
  const [catalogue, setCatalogue] = useState<Catalogue>();
  const [detail, setDetail] = useState<Detail>();
  const [error, setError] = useState('');
  const [detailError, setDetailError] = useState('');
  const [notice, setNotice] = useState('');
  const [refreshing, setRefreshing] = useState(false);
  const [notes, setNotes] = useState<Note[]>([]);
  const [tabs, setTabs] = useStored<string[]>('tabs', [questKey]);
  const [pins, setPins] = useStored<string[]>('pinnedTabs', []);
  const [picked, setPicked] = useStored<string[]>('compareSelection', []);
  const [sequence, setSequence] = useState<string[]>([]);
  const [favorites, setFavorites] = useStored<string[]>('favorites', []);
  const [recent, setRecent] = useStored<string[]>('recent', []);
  const [theme, setTheme] = useStored<'dark' | 'light'>('theme', 'dark');
  const [left, setLeft] = useStored('leftWidth', 216);
  const [right, setRight] = useStored('rightWidth', 268);
  const [showLeft, setShowLeft] = useStored('showLeft', window.innerWidth > 650);
  const [showRight, setShowRight] = useStored('showRight', true);
  const [layouts, setLayouts] = useStored<Record<string, 'Gallery' | 'Table'>>('layouts', {});
  const [input, setInput] = useState(nav.query);
  const search = useRef<HTMLInputElement>(null);
  const content = useRef<HTMLDivElement>(null);
  const byKey = useMemo(() => new Map(catalogue?.entries.map(e => [e.key, e])), [catalogue]);
  const counts = useMemo(() => {
    const result = new Map<string, number>();
    for (const e of byKey.values()) result.set(e.category, (result.get(e.category) || 0) + 1);
    return result;
  }, [byKey]);
  const current = nav.page !== 'World Atlas' && detail?.key === nav.key ? detail : undefined;
  const sequenceIndex = current ? sequence.indexOf(current.key) : -1;
  const pick = (key: string) => setPicked(previous => previous.includes(key) ? previous.filter(id => id !== key) : [...previous, key].slice(0, 4));

  useEffect(() => {
    api.catalogue().then(setCatalogue).catch(e => setError(message(e)));
    api.notes().then(setNotes).catch(e => setNotice(message(e)));
  }, []);
  useEffect(() => { document.documentElement.dataset.theme = theme; }, [theme]);
  useEffect(() => {
    try { localStorage.setItem('caelmor.studio.lastRoute', urlFor(nav.page, nav.key, nav.query)); } catch { /* Workspace storage is optional. */ }
  }, [nav]);
  useEffect(() => {
    if (!location.hash) history.replaceState(null, '', urlFor(nav.page, nav.key, nav.query));
    const onHash = () => { const next = route(false); setNav(next); setInput(next.query); };
    window.addEventListener('hashchange', onHash);
    const keys = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); search.current?.focus(); search.current?.select(); }
    };
    window.addEventListener('keydown', keys);
    return () => { window.removeEventListener('hashchange', onHash); window.removeEventListener('keydown', keys); };
  }, []);
  useEffect(() => {
    content.current?.scrollTo(0, 0);
    setDetailError('');
    if (!nav.key || !catalogue || nav.page === 'World Atlas') return;
    let live = true;
    api.entity(nav.key).then(data => {
      if (!live) return;
      setDetail(data);
      setRecent(items => [data.key, ...items.filter(k => k !== data.key)].slice(0, 35));
    }).catch(e => { if (live) setDetailError(message(e)); });
    return () => { live = false; };
  }, [nav.key, nav.page, catalogue]);
  useEffect(() => {
    if (!notice) return;
    const timeout = window.setTimeout(() => setNotice(''), 6500);
    return () => clearTimeout(timeout);
  }, [notice]);

  function navigate(page: Page, key = '', query = '') {
    location.hash = urlFor(page, key, query);
    if (window.innerWidth <= 650) setShowLeft(false);
  }
  function open(key: string) {
    setTabs(items => items.includes(key) ? items : [...items, key]);
    navigate(byKey.get(key)?.category || nav.page, key);
  }
  function closeTab(key: string) {
    if (pins.includes(key)) return;
    const remaining = tabs.filter(id => id !== key);
    setTabs(remaining);
    if (nav.key !== key) return;
    const adjacent = remaining[Math.min(tabs.indexOf(key), remaining.length - 1)];
    if (adjacent) open(adjacent);
    else navigate(nav.page);
  }
  async function rebuild() {
    setRefreshing(true);
    try { setCatalogue(await api.rebuild()); setNotes(await api.notes()); setNotice('Repository index refreshed'); }
    catch (e) { setNotice(message(e)); }
    finally { setRefreshing(false); }
  }
  async function save(note: Partial<Note>) {
    try {
      const saved = await api.note(note);
      setNotes(existing => [saved, ...existing.filter(n => n.id !== saved.id)]);
      setNotice('Personal review note saved');
      return true;
    } catch (err) { setNotice(message(err)); return false; }
  }
  const query = (!nav.key ? (input.trim() || nav.query) : '').trim();
  const searchWords = query.toLocaleLowerCase().split(/\s+/).filter(Boolean);
  const entrySearch = (e: Entry) => {
    const primary = [e.name, e.id].join(' ').toLocaleLowerCase();
    const searchable = [primary, e.summary, e.category, e.origin, e.type].join(' ').toLocaleLowerCase();
    return searchWords.every(term => searchable.includes(term)) ? (primary.includes(query.toLocaleLowerCase()) ? 2 : 1) : 0;
  };
  let records: Entry[] = [];
  if (query) records = [...byKey.values()].map(e => ({ e, score: entrySearch(e) })).filter(v => v.score).sort((a, b) => b.score - a.score).map(v => v.e);
  else if (nav.page === 'Favorites' || nav.page === 'Recent') records = (nav.page === 'Favorites' ? favorites : recent).flatMap(key => byKey.get(key) || []);
  else records = (catalogue?.entries || []).filter(e => e.category === nav.page);
  const heading = query ? 'Search' : nav.page;
  const layout = layouts[heading] || (heading === 'Assets' || heading === 'Materials' ? 'Gallery' : 'Table');
  const navButton = (page: Page, Icon: typeof Star, count?: number) => <button key={page} className={nav.page === page && !query ? 'nav-item active' : 'nav-item'} onClick={() => navigate(page)} title={page}>
    <Icon size={16}/><span>{page}</span>{count !== undefined && <small>{count}</small>}
  </button>;

  return <div className="studio">
    <header className="topbar">
      <div className="brand"><div className="brand-mark"><Mountain size={21} strokeWidth={1.7}/></div><span>CAELMOR <strong>STUDIO</strong></span></div>
      <div className="history"><button aria-label="Back" title="Back" onClick={() => history.back()}><ArrowLeft size={17}/></button><button aria-label="Forward" title="Forward" onClick={() => history.forward()}><ArrowRight size={17}/></button></div>
      <form className="global-search" onSubmit={e => { e.preventDefault(); navigate(nav.page, '', input.trim()); }}>
        <Search size={16}/><input ref={search} value={input} aria-label="Global search" placeholder="Search Caelmor content…" onChange={e => {
          const value = e.target.value;
          setInput(value);
          if (nav.key) navigate(nav.page, '', value.trim());
          else {
            history.replaceState(null, '', urlFor(nav.page, '', value.trim()));
            setNav(previous => ({ ...previous, query: value.trim() }));
          }
        }} onKeyDown={e => {
          if (e.key === 'Escape') { setInput(''); navigate(nav.page); search.current?.blur(); }
        }}/><kbd>Ctrl K</kbd>
      </form>
      <div className="chrome-actions">
        <button aria-label="Toggle navigation" title="Toggle navigation" aria-pressed={showLeft} onClick={() => setShowLeft(!showLeft)}><PanelLeft size={17}/></button>
        <button aria-label="Toggle inspector" title="Toggle inspector" aria-pressed={showRight} onClick={() => setShowRight(!showRight)}><PanelRight size={17}/></button>
        <button aria-label={theme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'} title="Switch reading theme" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>{theme === 'dark' ? <Sun size={17}/> : <Moon size={17}/>}</button>
      </div>
    </header>
    <div className="workspace" style={{ gridTemplateColumns: (showLeft ? left + 'px 5px ' : '') + 'minmax(0, 1fr)' + (showRight && current ? ' 5px ' + right + 'px' : '') }}>
      {showLeft && <aside className="sidebar">
        <div className="sidebar-content">
          <div className="side-section"><div className="side-label">Catalogue</div>
            {categories.map(category => navButton(category, icons[category] as typeof Star, category === 'Validation' ? catalogue?.findings.length : counts.get(category)))}
          </div>
          <div className="side-section"><div className="side-label">Workspace</div>
            {navButton('Favorites', Star, favorites.length)}
            {navButton('Recent', Clock3)}
            {navButton('Review queue', MessageSquare, notes.filter(n => !n.resolved).length)}
            {navButton('Compare', Layers3, picked.length)}
            {navButton('Pending changes', FileText)}
            {navButton('Character Lab', Users)}
            {navButton('World Atlas', MapIcon)}
            {navButton('Create item', Plus)}
          </div>
          {!!recent.length && <div className="side-section side-recent"><div className="side-label">Recently opened</div>
            {recent.slice(0, 5).map(key => byKey.get(key) && <button className="nav-item" key={key} title={byKey.get(key)?.name} onClick={() => open(key)}><FileText size={14}/><span>{byKey.get(key)?.name}</span></button>)}
          </div>}
        </div>
        <div className="sidebar-bottom"><button disabled={refreshing} onClick={() => void rebuild()}><RefreshCw size={15} className={refreshing ? 'spinning' : ''}/>{refreshing ? 'Indexing…' : 'Refresh index'}</button></div>
      </aside>}
      {showLeft && <ResizeRail side="left" move={delta => setLeft(n => Math.min(340, Math.max(164, n + delta)))} reset={() => setLeft(216)}/>}
      <main className="main-pane">
        <div className="work-tabs" role="tablist" aria-label="Open entities">
          {[...tabs].sort((a, b) => Number(pins.includes(b)) - Number(pins.includes(a))).map(key => {
            const entry = byKey.get(key);
            const Icon = entry ? icons[entry.category] : FileText;
            return <div key={key} className={nav.key === key ? 'work-tab selected' : 'work-tab'}>
              <button role="tab" aria-selected={nav.key === key} onClick={() => open(key)} title={entry?.name || key}><Icon size={14}/><span>{entry?.name || key}</span></button>
              <button className={'pin-tab' + (pins.includes(key) ? ' pinned' : '')} title={pins.includes(key) ? 'Unpin tab' : 'Pin tab'}
                aria-label={(pins.includes(key) ? 'Unpin ' : 'Pin ') + (entry?.name || key)}
                aria-pressed={pins.includes(key)} onClick={() => setPins(previous => previous.includes(key) ? previous.filter(id => id !== key) : [...previous, key])}><Pin size={12}/></button>
              {!pins.includes(key) && <button title="Close tab" aria-label={'Close ' + (entry?.name || key)} className="close-tab" onClick={() => closeTab(key)}><X size={13}/></button>}
            </div>;
          })}
          <button className="new-tab" title="Browse catalogue" aria-label="Browse catalogue" onClick={() => navigate(nav.page)}><Plus size={17}/></button>
        </div>
        <div className="content-scroll" ref={content}>
          {error ? <p role="alert" className="empty-state">{error}</p> : !catalogue ? <p className="empty-state">Building catalogue…</p> :
            nav.page === 'World Atlas' && !query ? <Suspense fallback={<p className="empty-state">Opening World Atlas…</p>}><WorldAtlas focusKey={nav.key} revision={catalogue.indexedAt} catalogue={byKey} open={open} notes={notes} save={save}/></Suspense> :
            current && !detailError ? <EntityPage key={current.key} detail={current} entries={byKey} open={open} navigateCategory={() => navigate(current.category)} favorite={favorites.includes(current.key)}
              previous={sequenceIndex > 0 ? () => open(sequence[sequenceIndex - 1]) : undefined}
              next={sequenceIndex >= 0 && sequenceIndex < sequence.length - 1 ? () => open(sequence[sequenceIndex + 1]) : undefined}
              locate={catalogue.atlasKeys?.includes(current.key) ? () => navigate('World Atlas', current.key) : undefined}
              setFavorite={() => setFavorites(items => items.includes(current.key) ? items.filter(id => id !== current.key) : [current.key, ...items])} notes={notes} save={save} notify={setNotice}/> :
            nav.key ? <div className="empty-state"><p>{detailError || 'Opening entity…'}</p>{detailError && <button onClick={() => navigate(nav.page)}>Return to catalogue</button>}</div> :
            nav.page === 'Compare' && !query ? <AssetComparison ids={picked} remove={pick}/> :
            nav.page === 'Pending changes' && !query ? <PendingChanges refresh={rebuild} open={open}/> :
            nav.page === 'Character Lab' && !query ? <CharacterLab entries={byKey} save={save}/> :
            nav.page === 'Create item' && !query ? <ItemCreation entries={byKey} pending={() => navigate('Pending changes')}/> :
            nav.page === 'Review queue' && !query ? <div className="browse"><div className="breadcrumbs">Workspace <ChevronRight size={13}/> Review queue</div><h1>Review queue</h1><p className="section-help">Personal notes stored separately from repository sources.</p><Review notes={notes} save={save} openEntity={open} catalogue={byKey}/></div> :
            nav.page === 'Validation' && !query ? <div className="browse"><div className="breadcrumbs">Catalogue <ChevronRight size={13}/> Validation</div><h1>Index findings</h1><p className="section-help">Findings from the current Studio scan. Run the normal repository validators for gameplay validation.</p>
              {!catalogue.findings.length ? <p className="empty-state">No index findings.</p> : <table className="catalogue-table"><thead><tr><th>Source</th><th>Finding</th></tr></thead><tbody>{catalogue.findings.map((f, i) => <tr key={i}><td>{byKey.has(f.source) ? <button className="text-link" onClick={() => open(f.source)}>{byKey.get(f.source)?.name}<ArrowUpRight size={12}/></button> : f.source}</td><td>{f.message}</td></tr>)}</tbody></table>}
            </div> : <Browser key={heading + ':' + query} entries={records} name={heading} query={query} open={(key, order) => { setSequence(order); open(key); }} picked={picked} select={pick} compare={() => navigate('Compare')} notes={notes} layout={layout} setLayout={value => setLayouts(existing => ({ ...existing, [heading]: value }))}/>
          }
        </div>
      </main>
      {showRight && current && <ResizeRail side="right" move={delta => setRight(n => Math.min(440, Math.max(194, n - delta)))} reset={() => setRight(268)}/>}
      {showRight && current && <aside className="inspector"><Inspector detail={current} catalog={byKey} open={open} notes={notes}/></aside>}
    </div>
    <footer className="statusbar"><span><i/> Local workspace</span><span>Changes apply through Pending changes</span><span className="status-right">{catalogue && <>{catalogue.entries.length.toLocaleString()} records <b>·</b> Indexed {formatDate(catalogue.indexedAt)}</>}</span></footer>
    {notice && <div className="toast" role="status">{notice}<button onClick={() => setNotice('')} aria-label="Dismiss notification"><X size={15}/></button></div>}
  </div>;
}
createRoot(document.getElementById('root')!).render(<Studio/>);
