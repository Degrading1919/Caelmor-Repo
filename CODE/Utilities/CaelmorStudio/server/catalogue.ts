import { placementAssets } from '../shared/placement.js';
import type { AtlasObject } from '../shared/atlas.js';
import { existsSync, readdirSync, readFileSync, realpathSync } from 'node:fs';
import { basename, dirname, extname, join, relative, resolve } from 'node:path';
import { DatabaseSync } from 'node:sqlite';
import { parse } from 'csv-parse/sync';
import type { Catalogue, Data, Detail, Entity, Media, Source, Status } from '../shared/types.js';
import type { PreviewModel } from '../shared/preview.js';
import { revisions } from './revisions.js';
import { dialogueLines } from '../shared/quest.js';

const low = 'CODE/Prototypes/Lowmark';
const art = low + '/research/asset_production';
const quests = '04_CONTENT_PRODUCTION/Quests';
const pack = quests + '/LowmarkGameplay.json';
const side = quests + '/Caelmor_Lowmark_Side_Quests_Work_and_Skills.md';
const economy = '04_CONTENT_PRODUCTION/Economy';
const runtime = 'Lowmark executable';
const authored = 'Authored narrative';
const row = (v: unknown): Data => v && typeof v === 'object' && !Array.isArray(v) ? v as Data : {};
const rows = (v: unknown): Data[] => Array.isArray(v) ? v.map(row) : [];
const list = (v: unknown): unknown[] => Array.isArray(v) ? v : [];
const str = (v: unknown): string => typeof v === 'string' ? v : '';
const slug = (v: string) => v.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');
const label = (v: string) => v.replace(/[_-]/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
const stem = (p: string) => basename(p, extname(p));
const source = (path: string, label: string, pointer?: string): Source => ({ path, label, pointer });
const media = (path: string, label: string): Media => ({ path, label });
const imageExt = /\.(png|jpe?g|webp)$/i;
const modelExt = /\.glb$/i;
const byName = (a: string, b: string) => a.localeCompare(b, 'en', { numeric: true });
const studioStatus = (v: Partial<Status> = {}): Status => ({
  Design: 'Unrecorded', Geometry: 'No export discovered', Texture: 'Unrecorded',
  Fitting: 'Unrecorded', 'Animation compatibility': 'Unrecorded',
  'Director approval': 'Unrecorded', 'Runtime integration': 'No binding verified', ...v
});

export function within(root: string, path: string) {
  const location = realpathSync(resolve(root, path));
  const rel = relative(root, location);
  if (rel === '..' || rel.startsWith('..\\') || rel.startsWith('../') || resolve(root, rel) !== location) throw new Error('Path is outside the project');
  return location;
}

export function buildCatalogue(root: string, spatial: AtlasObject[] = []) {
  const entities = new Map<string, Entity>();
  const findings: Catalogue['findings'] = [];
  const files = new Set<string>();
  const indexes = new Map<string, Map<string, string>>();
  const previews = new Map<string, PreviewModel>();
  const optional = (path: string) => {
    try { return within(root, path); } catch { return undefined; }
  };
  const found = (path: string) => !!optional(path);
  const read = (path: string) => readFileSync(within(root, path), 'utf8').replace(/^\uFEFF/, '');
  const json = (path: string) => row(JSON.parse(read(path)));
  const finding = (source: string, message: string) => findings.push({ source, message });
  function attempt(path: string, cb: () => void) {
    try { cb(); } catch (err) { finding(path, err instanceof Error ? err.message : String(err)); }
  }
  function walk(path: string): string[] {
    const dir = optional(path);
    if (!dir) return [];
    return readdirSync(dir, { withFileTypes: true }).flatMap(entry => {
      const next = path + '/' + entry.name;
      if (entry.isDirectory() && !entry.name.startsWith('.')) return walk(next);
      return entry.isFile() ? [next] : [];
    }).sort(byName);
  }
  function add(value: Omit<Entity, 'links'>) {
    const existing = entities.get(value.key);
    if (existing) { finding(value.sources[0]?.path || value.key, 'Duplicate identifier ' + value.key); return existing; }
    const entity = { ...value, links: [] as Entity['links'] };
    entities.set(entity.key, entity);
    for (const x of [...entity.sources, ...(entity.models || []), ...(entity.image ? [entity.image] : [])]) {
      if (found(x.path)) files.add(x.path);
      else finding(x.path, 'Referenced file is unavailable');
    }
    return entity;
  }
  function connect(from: Entity, key: string | undefined, label: string) {
    if (!key || !entities.has(key) || key === from.key || from.links.some(x => x.key === key && x.label === label)) return;
    from.links.push({ key, label });
  }
  function register(group: string, id: string, key: string) {
    if (!indexes.has(group)) indexes.set(group, new Map());
    indexes.get(group)!.set(id, key);
  }
  function ref(from: Entity, group: string, v: unknown, relation: string, strict = true) {
    const id = str(v);
    if (!id) return;
    const key = indexes.get(group)?.get(id);
    if (key) connect(from, key, relation);
    else if (strict) finding(from.key, relation + ' points to an unavailable ' + group + ' ID: ' + id);
  }
  function document(path: string, title: string, origin: string, category: Entity['category'], bounds?: [number, number]) {
    return add({
      key: 'doc:' + path + (bounds ? ':' + title : ''), id: path, name: title, type: 'Document', category, origin,
      fields: {}, sources: [{ path, label: title, from: bounds?.[0], to: bounds?.[1] }]
    });
  }

  const locs = [
    { id: 'whisperflow', name: 'Whisperflow Landing', quest: 'lowmark.main.01_true_line' },
    { id: 'greyharrow', name: 'Greyharrow', quest: 'lowmark.side.bank_walk' },
    { id: 'brookhollow', name: 'Brookhollow', quest: 'lowmark.side.flood_kitchen' }
  ];
  const snapshot = low + '/.work/world.json';
  const placement = new Map<string, string>();
  const world = new Map<string, Data>();
  if (found(snapshot)) attempt(snapshot, () => {
    for (const loc of rows(json(snapshot).locations)) {
      world.set(str(loc.id), loc);
      for (const id of Object.keys(row(loc.points))) placement.set(id, str(loc.id));
    }
  });
  for (const loc of locs) {
    const folder = low + '/locations/' + loc.id;
    const built = world.get(loc.id);
    const entry = add({
      key: 'world:location:' + loc.id, id: loc.id, name: loc.name, category: 'World',
      type: 'Settlement', origin: runtime, fields: built ? {
        frame: built.frame, points: built.points, gates: built.gates,
        provenance: 'Placement from the local build snapshot. Rebuild Lowmark to update these positions.'
      } : {}, sources: [
        source(folder + '/layout.py', 'Placement source'), source(folder + '/location.js', 'Scene source'),
        ...(built ? [source(snapshot, 'Generated world snapshot', '/locations/' + [...world.keys()].indexOf(loc.id))] : [])
      ]
    });
    register('locations', loc.id, entry.key);
  }

  function readLowmark() {
    const data = json(pack);
    const groups = ['quests', 'targets', 'items', 'skills', 'actions', 'enemies', 'banks', 'hazards', 'flocks', 'respawnRegions', 'presentationEvents', 'instructions', 'cutscenes', 'crossings'];
    const records = new Map<Entity, string>();
    for (const group of groups) {
      rows(data[group]).forEach((fields, index) => {
        const id = str(fields.id);
        if (!id) { finding(pack, 'Missing ID in ' + group + '/' + index); return; }
        const isNpc = group === 'targets' && fields.kind === 'npc';
        const isDialogue = group === 'actions' && fields.kind === 'dialogue';
        const isCraft = group === 'actions' && ['gather', 'craft'].includes(str(fields.kind));
        let category: Entity['category'] = 'World';
        let type = label(group);
        if (group === 'quests') { category = 'Quests'; type = 'Quest'; }
        if (group === 'items') { category = 'Items'; type = fields.equipment ? 'Equipment' : 'Item'; }
        if (group === 'skills') { category = 'Skills & actions'; type = 'Skill'; }
        if (group === 'actions') { category = 'Skills & actions'; type = 'Action'; }
        if (isDialogue) { category = 'Conversations'; type = 'Dialogue action'; }
        if (isCraft) { category = 'Recipes & resources'; type = fields.kind === 'craft' ? 'Crafting action' : 'Gathering action'; }
        if (isNpc || group === 'enemies') { category = 'Characters'; type = isNpc ? 'NPC placement' : 'Creature'; }
        if (group === 'targets' && !isNpc) type = 'Target / ' + label(str(fields.kind));
        if (group === 'instructions' || group === 'cutscenes') { category = 'Conversations'; type = group === 'instructions' ? 'Tutorial instructions' : 'Cutscene'; }
        const quest = rows(data.quests).find(q => q.id === fields.quest);
        const stages = rows(quest?.stages);
        const augmented = group === 'actions' && quest ? {
          ...fields, stageFromName: stages[Number(fields.minStage)]?.objective,
          stageToName: fields.maxStage === -1 ? 'Unbounded' : stages[Number(fields.maxStage)]?.objective
        } : fields;
        const location = group === 'targets' ? placement.get(id) : undefined;
        const targetName = group === 'enemies' ? rows(data.targets).find(t => t.id === fields.target)?.name : undefined;
        const entity = add({
          key: 'lowmark:' + group + ':' + id, id, category, type, origin: runtime,
          name: str(fields.name) || str(fields.label) || str(targetName) || label(id),
          summary: str(row(fields.presentation).description) || str(fields.examine) || str(fields.text),
          fields: location ? { ...augmented, snapshotPosition: row(world.get(location)?.points)[id] } : augmented,
          sources: [source(pack, 'Gameplay definition', '/' + group + '/' + index),
            ...(location ? [source(low + '/locations/' + location + '/layout.py', 'Placement source')] : [])]
        });
        records.set(entity, group);
        register(group, id, entity.key);
      });
    }

    function scan(entity: Entity, value: unknown) {
      if (Array.isArray(value)) { value.forEach(item => scan(entity, item)); return; }
      const fields = row(value);
      for (const [key, v] of Object.entries(fields)) {
        if (key === 'quest' || key === 'afterQuest') {
          const reserved = entity.type === 'Crossings' && !!fields.id && list(entity.fields.access).includes(fields) &&
            !indexes.get('quests')?.has(str(v));
          if (reserved) finding(entity.key, 'Reserved crossing access ' + str(fields.id) + ' awaits quest ' + str(v));
          else ref(entity, 'quests', v, 'Quest');
        }
        if (['target', 'boundaryTarget', 'recoverAt', 'sentinelTarget', 'openTarget', 'coverTarget', 'recoveryTarget', 'closedTarget'].includes(key)) ref(entity, 'targets', v, label(key));
        if (key === 'at' && !['player', 'scene', ''].includes(str(v))) ref(entity, 'targets', v, 'Shot anchor');
        if (key === 'location') ref(entity, 'locations', v, 'Location');
        if (key === 'skill' && v !== 'combat') ref(entity, 'skills', v, 'Skill');
        if (key === 'tool') ref(entity, 'items', v, 'Requires tool');
        if (key === 'cutscene') ref(entity, 'cutscenes', v, 'Plays cutscene');
        if (key === 'lootAction') ref(entity, 'actions', v, 'Loot action');
        if (key === 'flock') ref(entity, 'flocks', v, 'Flock');
        if (key === 'bank' || key === 'bankAvailable') ref(entity, 'banks', v, 'Bank');
        if (key === 'crossing' || key === 'crossed') ref(entity, 'crossings', v, 'Crossing');
        if (['inputs', 'outputs', 'conditionalOutputs', 'removeItems', 'items'].includes(key)) {
          for (const item of list(v)) ref(entity, 'items', str(row(item).id) || str(item),
            ({ inputs: 'Consumes', outputs: 'Grants', conditionalOutputs: 'Conditionally grants', removeItems: 'Removes', items: 'Item condition' })[key]!);
        }
        if (key === 'tagInputs') for (const input of rows(v)) {
          for (const item of rows(data.items)) if (list(item.tags).includes(input.tag)) ref(entity, 'items', item.id, 'Can consume item tagged ' + str(input.tag));
        }
        if (key === 'worn') for (const item of list(v)) ref(entity, 'items', item, 'Equipped item condition', false);
        if (typeof v === 'object') scan(entity, v);
      }
    }
    const producers = new Map<string, Entity[]>();
    const writers = (value: unknown, e: Entity) => {
      const id = str(value);
      if (id) producers.set(id, [...(producers.get(id) || []), e]);
    };
    for (const [entity, group] of records) {
      if (group === 'actions') {
        list(entity.fields.flags).forEach(value => writers(value, entity));
        writers(entity.fields.once, entity);
        rows(entity.fields.counterEffects).forEach(effect => writers('counter:' + str(effect.id), entity));
      }
      if (group === 'enemies') writers(entity.fields.killFlag, entity);
    }
    function conditions(entity: Entity, value: unknown, omitOutgoingFlags = false) {
      if (Array.isArray(value)) { value.forEach(v => conditions(entity, v)); return; }
      for (const [key, v] of Object.entries(row(value))) {
        if ((key === 'flags' && !omitOutgoingFlags) || ['all', 'none', 'any'].includes(key)) {
          for (const id of list(v)) for (const e of producers.get(str(id)) || []) {
            connect(entity, e.key, (key === 'none' ? 'Blocked by flag ' : 'Checks flag ') + str(id));
          }
        }
        if (key === 'counterRequirements') for (const c of rows(v)) {
          for (const e of producers.get('counter:' + str(c.id)) || []) connect(entity, e.key, 'Checks counter ' + str(c.id));
        }
        if (typeof v === 'object') conditions(entity, v);
      }
    }
    for (const [entity, group] of records) {
      scan(entity, entity.fields);
      if (group === 'actions' && ['dialogue', 'inspect'].includes(str(entity.fields.kind))) {
        const people = rows(data.targets).filter(t => t.kind === 'npc');
        const target = people.find(t => t.id === entity.fields.target);
        for (const line of dialogueLines(str(entity.fields.text), str(target?.name), str(entity.fields.kind))) {
          if (!line.speaker) continue;
          const first = line.speaker.split(' ')[0].toLowerCase();
          const speaker = str(target?.name).split(' ')[0].toLowerCase() === first ? target :
            people.find(t => str(t.name).split(' ')[0].toLowerCase() === first);
          if (speaker) ref(entity, 'targets', speaker.id, 'Spoken by');
        }
      }
      conditions(entity, entity.fields, group === 'actions');
      if (group === 'targets') ref(entity, 'locations', placement.get(entity.id), 'Placed at');
    }

    for (const loc of locs) {
      const quest = entities.get('lowmark:quests:' + loc.quest);
      if (!quest) continue;
      ref(quest, 'locations', loc.id, 'Quest location');
      for (const [e, group] of records) {
        const belongs = e.fields.quest === quest.id || (!e.fields.quest && group === 'actions' &&
          (placement.get(str(e.fields.target)) === loc.id || str(e.id).startsWith(loc.id === 'brookhollow' ? 'FK_' : loc.id === 'greyharrow' ? 'BW_' : '\u0000')));
        const shared = !e.fields.quest && (group === 'cutscenes' || group === 'crossings') && e.fields.location === loc.id;
        if (!belongs && !shared) continue;
        connect(quest, e.key, shared || !e.fields.quest ? 'Location content' : e.type);
        if (group === 'actions') {
          ref(quest, 'targets', e.fields.target, 'Involves');
          ref(quest, 'skills', e.fields.skill, 'Quest skill', false);
          for (const link of e.links) if (link.key.startsWith('lowmark:items:')) connect(quest, link.key, 'Quest item');
        }
      }
      const finishFlags = list(rows(quest.fields.stages).at(-1)?.all);
      for (const [other, group] of records) if (group === 'quests' && other !== quest &&
        list(other.fields.all).some(flag => finishFlags.includes(flag))) {
        connect(other, quest.key, 'Prerequisite quest');
        connect(quest, other.key, 'Subsequent quest');
      }
      const actions = rows(data.actions).filter(a => a.quest === quest.id || (!a.quest && placement.get(str(a.target)) === loc.id));
      previews.set(quest.key, { quest: quest.fields, actions,
        targets: rows(data.targets).filter(t => actions.some(a => a.target === t.id)),
        items: rows(data.items), exclusive: rows(data.exclusiveFlags),
        enemyLoot: rows(data.enemies).map(e => str(e.lootAction)).filter(Boolean),
        flockTargets: rows(data.flocks).flatMap(f => [str(f.target), str(f.recoveryTarget)]).filter(Boolean),
        placed: placement.size ? [...placement.keys()] : undefined });
    }
    const trueLine = entities.get('lowmark:quests:lowmark.main.01_true_line');
    if (trueLine) for (const [path, title] of [
      [quests + '/Caelmor_Lowmark_Quest_The_True_Line.md', 'The True Line · quest specification'],
      ['04_CONTENT_PRODUCTION/Dialogue & Narrative/Caelmor_Lowmark_The_True_Line_Cast_and_Dialogue.md', 'The True Line · cast and dialogue']
    ]) {
      connect(trueLine, document(path, title, authored, 'Quests').key, 'Read authored material');
    }
    if (found(side)) {
      const lines = read(side).split(/\r?\n/);
      for (const [id, section, title] of [['bank_walk', 'BW', 'The Bank Walk'], ['flood_kitchen', 'FK', 'The Flood Kitchen']]) {
        const from = lines.findIndex(line => line.startsWith('## ' + section + ' —'));
        if (from < 0) continue;
        const next = lines.findIndex((line, index) => index > from && /^## /.test(line));
        const quest = entities.get('lowmark:quests:lowmark.side.' + id);
        const doc = document(side, title + ' · full authored package', authored, 'Quests', [from + 1, next < 0 ? lines.length : next]);
        if (quest) connect(quest, doc.key, 'Read authored material');
      }
    }
    const hatchet = entities.get('lowmark:items:crew_hatchet');
    if (hatchet) {
      const path = low + '/kit/items/crew_hatchet.glb';
      const item = assetsForModel.get(path);
      if (item) {
        connect(hatchet, item.key, 'Runtime model');
        item.status = studioStatus({ Geometry: 'GLB available', 'Runtime integration': 'Explicit Crew hatchet mapping in Lowmark' });
        item.sources.push(source(low + '/core/wield.js', 'Runtime model mapping'));
        files.add(low + '/core/wield.js');
      }
    }
  }

  const assetsForModel = new Map<string, Entity>();
  function readAssets() {
    const modelRoots = [
      [art + '/textures/weapons/out', 'Repainted weapon export'], [art + '/weapons/glb', 'Weapon geometry export'],
      [art + '/textures/armor/out', 'Painted armor export'], [art + '/benchmarks/glb', 'Fitting benchmark export'],
      [art + '/textures/glb', 'First-method painted export'], [art + '/models/glb', 'Asset production export'],
      [low + '/kit/items', 'Lowmark kit item'], [low + '/kit/chars', 'Lowmark kit character or clip'],
      [art + '/benchmarks/items', 'Benchmark item'], ['MEDIA/Maps', 'World model'],
      ['DESIGNS/Character Design/Player Characters', 'Character design export'],
      ['CODE/Scripts/architectural_generator/dist', 'Architectural generator export']
    ];
    const modelGroups = new Map<string, Media[]>();
    for (const [folder, description] of modelRoots) for (const path of walk(folder).filter(p => modelExt.test(p))) {
      if (/\/(?:reference|references)\//i.test(path)) continue;
      const namespace = folder.startsWith(art) ? 'production' : folder;
      const key = namespace + ':' + stem(path);
      modelGroups.set(key, [...(modelGroups.get(key) || []), media(path, description)]);
    }
    const sheets = new Map<string, Entity>();
    for (const folder of [art + '/concepts/sheets', 'MEDIA/Concept Art']) for (const path of walk(folder).filter(p => imageExt.test(p))) {
      const asset = add({
        key: 'asset:sheet:' + path, id: stem(path), name: label(stem(path)), category: 'Assets',
        type: 'Concept sheet', origin: 'Design reference', fields: {},
        sources: [source(path, 'Reference image')], image: media(path, 'Concept sheet'),
        status: studioStatus({ Design: 'Image available' })
      });
      if (folder.startsWith(art)) sheets.set(asset.id, asset);
    }
    const inventory = art + '/weapons/INVENTORY.csv';
    const armour = art + '/benchmarks/briefs';
    const evidenceSources = [
      [art + '/models/audit.json', 'Original modeling audit'],
      [art + '/benchmarks/audit.json', 'Benchmark modeling audit'],
      [art + '/weapons/audit.json', 'Revised weapon audit'],
      [art + '/models/review.json', 'Original model review']
    ];
    const evidence = new Map<string, Data>();
    for (const [path] of evidenceSources) if (found(path)) attempt(path, () => evidence.set(path, json(path)));
    const weapons = new Map<string, Data>();
    attempt(inventory, () => {
      for (const fields of parse(read(inventory), { columns: true, skip_empty_lines: true }) as Data[]) {
        weapons.set(str(fields.project_id), fields);
      }
    });
    const prod = new Map<string, Entity>();
    const weaponFamilyImage = (fields: Data) => sheets.get(slug(str(fields.family)) + '_weapons')
      || sheets.get(({ Dagger: 'daggers', Hatchet: 'gathering_tools', Pickaxe: 'gathering_tools', 'Battleaxe': 'battleaxes',
        Crossbow: 'crossbows', Shield: 'shields', Bow: 'bows', Staff: 'staves' } as Record<string, string>)[str(fields.item)]);
    for (const id of weapons.keys()) if (!modelGroups.has('production:' + id)) modelGroups.set('production:' + id, []);
    for (const [key, models] of modelGroups) {
      const id = models.length ? stem(models[0].path) : key.slice('production:'.length);
      const inventoryRow = key.startsWith('production:') ? weapons.get(id) : undefined;
      const exactReference = sheets.get(id);
      const reference = inventoryRow && (exactReference || weaponFamilyImage(inventoryRow));
      const painted = models.find(m => /\/textures\//.test(m.path));
      const recordSources = key.startsWith('production:') ? evidenceSources.filter(([path]) => evidence.get(path)?.[id]) : [];
      const review = row(evidence.get(art + '/models/review.json')?.[id]);
      const fit = key.startsWith('production:') && str(review.fit);
      const clip = models.some(m => m.path.includes('/kit/chars/clips/'));
      const type = inventoryRow ? 'Weapon & tool' : clip ? 'Animation export' : models.some(m => m.path.includes('/kit/chars/')) ? 'Character export' : 'Model export';
      const entry = add({
        key: 'asset:model:' + key, id, name: inventoryRow ? str(inventoryRow.family) + ' ' + str(inventoryRow.item).toLowerCase() : label(id),
        type, category: 'Assets', origin: inventoryRow ? 'Weapon inventory' : 'Repository asset',
        summary: inventoryRow ? str(inventoryRow.reason) : undefined,
        fields: { ...inventoryRow, ...Object.fromEntries(recordSources.map(([path, name]) => [name, evidence.get(path)?.[id]])) },
        models, image: reference?.image,
        sources: [...(inventoryRow ? [source(inventory, 'Weapon inventory · ' + id)] : []), ...models.map(m => source(m.path, m.label)),
          ...recordSources.map(([path, name]) => source(path, name, '/' + id))],
        status: studioStatus({
          Design: inventoryRow ? 'Weapon inventory entry' : 'Unrecorded', Geometry: models.length ? models.length + ' GLB variant(s) available' : 'No export discovered',
          Texture: painted ? 'Painted export available' : inventoryRow ? str(inventoryRow.paint) || 'Unrecorded' : 'Unrecorded',
          ...(fit ? { Fitting: 'Original model review: ' + fit } : {})
        })
      });
      for (const model of models) assetsForModel.set(model.path, entry);
      if (key.startsWith('production:')) prod.set(id, entry);
      if (reference) connect(entry, reference.key, exactReference ? 'Item reference sheet' : 'Family or category reference sheet');
    }
    const prefixes: Record<string, string> = {
      stillwater_serpent: 'serpent', ridge_wool: 'ridgewool', riverwarden_linen: 'riverwarden',
      memorywarden_wrap: 'memorywarden', cinderweave_silk: 'cinderweave', flaremoth_silk: 'flaremoth',
      firstlight_vestments: 'firstlight', goat_leather: 'goatleather', ash_hound_pelt: 'ashhound',
      fell_stag: 'fellstag', tarnish_serpent: 'tarnishserpent', ember_hardened_hide: 'emberhide',
      slag_beetle_plate: 'slagbeetle', volkhari_flameward: 'volkhari'
    };
    for (const path of walk(armour).filter(p => /\/(?:mage|plate|ranged)\/\d+_.+\.md$|\/0[1-3]_[A-Z_]+\.md$/.test(p))) attempt(path, () => {
      const fileId = stem(path).replace(/^\d+_/, '').toLowerCase();
      const id = prefixes[fileId] || fileId;
      const title = read(path).match(/^# (.+)$/m)?.[1].replace(/, version \d+| build brief/g, '').trim() || label(fileId);
      const members = [...prod.values()].filter(model => model.id.startsWith(id + '_') &&
        /_(head|torso|hands|legs|feet)_(male|female)$/.test(model.id));
      const reference = sheets.get(id + '_armor');
      const overview = art + '/benchmarks/review/' + id + '_1.jpg';
      const image = found(overview) ? media(overview, 'Model review still') : reference?.image;
      const entry = add({
        key: 'asset:armour:' + id, id, name: title, type: 'Armor set', category: 'Assets', origin: 'Armor brief', fields: {
          family: basename(dirname(path)) === 'briefs' ? 'Benchmark' : label(basename(dirname(path))),
          compatibleExports: members.map(m => m.name)
        },
        image, sources: [source(path, 'Armor build brief'), ...(image ? [source(image.path, image.label)] : [])],
        status: studioStatus({
          Design: 'Brief available', Geometry: members.length ? members.length + ' component records' : 'No export discovered',
          Texture: members.some(m => m.models?.some(v => v.path.includes('/textures/'))) ? 'Painted components available' : 'Unrecorded'
        })
      });
      for (const member of members) connect(entry, member.key, 'Component export by production filename');
      if (reference) connect(entry, reference.key, 'Concept sheet');
    });
    const materialIndex = 'MEDIA/Materials/catalog.json';
    attempt(materialIndex, () => rows(json(materialIndex).materials).forEach((fields, index) => {
      const id = str(fields.id);
      const path = 'MEDIA/Materials/masters/' + id + '.png';
      add({
        key: 'material:surface:' + id, id, name: str(fields.name), category: 'Materials', type: 'Material master', origin: 'Art direction',
        summary: str(fields.use), fields, image: found(path) ? media(path, 'Grayscale master') : undefined,
        sources: [source(materialIndex, 'Material catalogue', '/materials/' + index), ...(found(path) ? [source(path, 'Master image')] : [])]
      });
    }));
    for (const folder of ['MEDIA/Materials/working', art + '/textures/maps']) {
      for (const path of walk(folder).filter(p => imageExt.test(p))) add({
        key: 'asset:texture:' + path, id: stem(path), name: label(stem(path)), category: 'Assets', type: 'Texture',
        origin: 'Repository asset', fields: {}, image: media(path, 'Texture'), sources: [source(path, 'Texture file')]
      });
    }
  }

  function readEconomy() {
    const path = economy + '/caelmor_economy.sqlite';
    const db = new DatabaseSync(within(root, path), { readOnly: true });
    try {
      const config = economy + '/balance_config.json';
      for (const [table, type, category] of [
        ['items', 'Modeled item', 'Items'], ['recipes', 'Modeled recipe', 'Recipes & resources'],
        ['gathering_nodes', 'Modeled node', 'Recipes & resources'], ['gathering_actions', 'Modeled gathering action', 'Recipes & resources']
      ] as const) {
        for (const fields of db.prepare('SELECT * FROM ' + table).all()) {
          const id = str(fields.id || fields.item_key || fields.recipe_key || fields.node_key || fields.action_key || fields.key);
          if (!id) { finding(path, 'Unrecognized identifier column in ' + table); break; }
          add({
            key: 'economy:' + table + ':' + id, id, name: str(fields.name || fields.display_name) || label(id),
            category, type, origin: 'Analytical economy', fields, summary: str(fields.description),
            sources: [
              ...(str(fields.source_file) ? [source(economy + '/interchange/' + str(fields.source_file), 'Authored economy batch')] : []),
              source(path, 'Generated economy database', table + ' / ' + id), source(config, 'Balance inputs')
            ]
          });
        }
      }
      for (const [table, from, to, fromColumn, toColumn, relation] of [
        ['recipe_inputs', 'recipes', 'items', 'recipe_id', 'item_id', 'Consumes'],
        ['recipe_outputs', 'recipes', 'items', 'recipe_id', 'item_id', 'Produces'],
        ['gathering_action_outputs', 'gathering_actions', 'items', 'action_id', 'item_id', 'Produces'],
        ['gathering_nodes', 'gathering_nodes', 'gathering_actions', 'id', 'action_id', 'Offers gathering action']
      ]) for (const value of db.prepare('SELECT * FROM ' + table).all()) {
        const left = value[fromColumn] || value[fromColumn.replace(/_id$/, '_key')] || (from === 'gathering_nodes' ? value.node_key : undefined);
        const right = value[toColumn] || value[toColumn.replace(/_id$/, '_key')];
        const entry = entities.get('economy:' + from + ':' + left);
        if (entry) connect(entry, 'economy:' + to + ':' + right, relation);
      }
    } finally { db.close(); }
  }
  attempt(art, readAssets);
  attempt(pack, readLowmark);
  attempt(economy, readEconomy);
  const fullDocuments = new Set([...entities.values()].filter(entity => entity.type === 'Document')
    .flatMap(entity => entity.sources.filter(s => !s.from).map(s => s.path)));
  for (const path of [...walk(quests), ...walk('04_CONTENT_PRODUCTION/Dialogue & Narrative')].filter(p => /\.md$/i.test(p))) attempt(path, () => {
    if (fullDocuments.has(path)) return;
    const title = read(path).match(/^# (.+)$/m)?.[1].trim() || label(stem(path));
    document(path, title, 'Repository narrative document', 'Quests');
  });
  for (const path of [...walk('LORE/Regions'), ...walk('LORE/Factions')].filter(p => /\.md$/i.test(p))) attempt(path, () => {
    const title = read(path).match(/^# (.+)$/m)?.[1].trim() || label(stem(path));
    document(path, title, 'Repository lore', 'Lore & factions');
  });

  for (const object of spatial) {
    if (found(object.source)) files.add(object.source);
    if (object.alternate && found(object.alternate.source)) files.add(object.alternate.source);
    if (!object.catalogue?.startsWith('atlas:')) {
      const existing = object.catalogue && entities.get(object.catalogue);
      if (existing && object.layer !== 'Snapshot') {
        existing.fields.atlasPlacement = {
          eastNorth: object.center, local: object.local, world: object.world, runtimeMaskProjection: object.runtime
        };
        if (found(object.source) && !existing.sources.some(s => s.path === object.source)) {
          existing.sources.push(source(object.source, 'Atlas placement source', object.pointer));
        }
        if (object.location) connect(existing, 'world:location:' + object.location, 'Mapped at');
      }
      continue;
    }
    const entry = add({
      key: object.catalogue, id: object.id, name: object.name, category: 'World', type: object.layer,
      summary: object.description, origin: object.authority + ' spatial record',
      sources: [source(object.source, 'Spatial source', object.pointer),
        ...(object.alternate ? [source(object.alternate.source, object.alternate.label)] : [])],
      fields: { settlement: object.location, eastNorth: object.center, local: object.local, world: object.world,
        footprint: object.points, alternate: object.alternate }
    });
    for (const key of object.related || []) connect(entry, key, key.startsWith('world:location:') ? 'Placed at' : 'Related entity');
  }

  for (const asset of placementAssets) {
    const path = asset.source.split(' · ')[0];
    if (!found(path)) continue;
    add({ key: 'placeable:' + asset.id, id: asset.id, name: asset.name, type: 'Placeable decoration',
      category: 'Assets', origin: 'Lowmark shared prop kit', summary: 'Eligible for the isolated Landing placement workspace.',
      fields: { placement: asset.requirement || 'Dry terrain or compatible deck. Decorative only.', Category: asset.category, approximateDimensions: asset.size },
      sources: [source(path, asset.source.split(' · ')[1])] });
  }

  const referenceShed = 'MEDIA/Maps/Lowmark_Blockout/covered_grain_holding_shed_joined.glb';
  if (found(referenceShed)) add({ key: 'atlas:reference:covered-grain-shed', id: 'covered-grain-shed', name: 'Covered grain holding shed',
    category: 'Assets', type: 'Construction benchmark', origin: 'Local authored blockout export',
    fields: { eligibility: 'Visual and technical benchmark. No approved modular socket or collision records.' },
    models: [{ path: referenceShed, label: 'Local joined shed export' }], sources: [source(referenceShed, 'Joined GLB')] });

  const reverse = new Map<string, Entity['links']>();
  for (const entity of entities.values()) for (const link of entity.links) {
    const incoming = reverse.get(link.key) || [];
    incoming.push({ key: entity.key, label: link.label });
    reverse.set(link.key, incoming);
  }
  const entries = [...entities.values()].map(({ fields, sources, links, models, ...e }) => {
    const evidence = Object.entries(fields).filter(([k]) => k.endsWith(' audit')).map(([, v]) => row(v));
    const stages = [e.status?.Design, e.status?.Texture, e.status?.Fitting].filter(value => value && value !== 'Unrecorded') as string[];
    const facet = (values: unknown[]) => [...new Set(values.map(str).filter(Boolean))];
    const facets = e.category === 'Assets' || e.category === 'Materials' ? {
      'Asset category': [e.type], Subcategory: facet([fields.item, fields.category, ...evidence.map(x => x.category)]),
      'Asset family': facet([fields.family, ...evidence.map(x => x.family)]),
      'Material family': facet(e.category === 'Materials' ? [fields.family] : []),
      Region: facet([...list(fields.regions), fields.region]),
      'Production stage evidence': stages,
      'Implementation status': facet([e.status?.['Runtime integration']]),
      Source: [e.origin],
      Availability: [...(models?.length ? ['3D export'] : []), ...(e.image ? ['Image'] : []), ...(!models?.length && !e.image ? ['Record only'] : [])]
    } : undefined;
    return { ...e, facets, modelCount: models?.length || 0 };
  }).sort((a, b) => byName(a.name, b.name) || byName(a.key, b.key));
  return {
    files, previews, catalogue: { entries, findings, indexedAt: new Date().toISOString(),
      atlasKeys: [...new Set(spatial.flatMap(object => [object.catalogue, ...(object.related || [])]
        .filter((key): key is string => !!key && entities.has(key))))] } satisfies Catalogue,
    revision: revisions(optional),
    get(key: string): Detail | undefined {
      const entity = entities.get(key);
      return entity && { ...entity, incoming: reverse.get(key) || [],
        validationFindings: findings.filter(finding => finding.source === key).map(finding => finding.message) };
    }
  };
}
