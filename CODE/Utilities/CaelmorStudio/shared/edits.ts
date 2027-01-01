export const editFields = ['examine', 'itemName', 'questDescription', 'dialogueText', 'responseLabel'] as const;
export type EditField = typeof editFields[number] | 'heal' | 'stackable' | 'value' |
  'equipmentSlot' | 'equipmentStyle' | 'attackTicks' | 'reach' | 'ammunition' | 'ammunitionFamily' |
  'draftItem' | `objective:${string}` | `lesson:${string}:${string}` | `reminder:${string}` |
  `bonus:${string}:${string}` | `requirement:${string}:${string}`;
export type EditValue = string | number | boolean;
export type EditInput = {
  operation: 'load' | 'rehearse' | 'preview' | 'save' | 'undo';
  entity: string; field: EditField; value?: unknown; rehearsal?: string; revision?: string; confirmed?: string;
};
export type EditResult = {
  original: string; revision: string; source: string; rehearsal?: string; rehearsalPath?: string;
  patch?: string; validator?: string; canUndo?: boolean; confirmed?: string;
};
export type FieldSpec = {
  id: string; group: string; keys: string[]; label: string; type: 'string' | 'integer' | 'number' | 'boolean';
  section: string; schema: string[]; selector?: { collection: string; kind: 'id' | 'skill' | 'reminder'; id: string };
};
export type EditControl = { field: string; value: EditValue; title: string; group: string; description?: string; multiline?: boolean;
  min?: number; max?: number; exclusiveMinimum?: number; options?: string[]; kind: FieldSpec['type'] };

export function stableSelection(value: unknown): string {
  if (Array.isArray(value)) return '[' + value.map(stableSelection).join(',') + ']';
  if (value && typeof value === 'object') {
    const data = value as Record<string, unknown>;
    return '{' + Object.keys(data).sort().map(key => JSON.stringify(key) + ':' + stableSelection(data[key])).join(',') + '}';
  }
  return JSON.stringify(value) ?? 'null';
}
export const reminderSelection = (value: Record<string, unknown>) => stableSelection([value.target, value.when]);

const fixed = {
  examine: ['items', 'Examine description', 'string', 'Item identity', 'item', 'examine'],
  itemName: ['items', 'Display name', 'string', 'Item identity', 'item', 'name'],
  questDescription: ['quests', 'Quest description', 'string', 'Quest summary', 'quest', 'presentation', 'description'],
  dialogueText: ['actions', 'Dialogue text', 'string', 'Dialogue', 'action', 'text'],
  responseLabel: ['actions', 'Player response label', 'string', 'Dialogue', 'action', 'label'],
  heal: ['items', 'Healing', 'integer', 'Item properties', 'item', 'heal'],
  stackable: ['items', 'Stacks in inventory', 'boolean', 'Item properties', 'item', 'stackable'],
  value: ['items', 'Reference value', 'integer', 'Item properties', 'item', 'value'],
  equipmentSlot: ['items', 'Equipment slot', 'string', 'Equipment properties', 'equipment', 'equipment', 'slot'],
  equipmentStyle: ['items', 'Attack style', 'string', 'Equipment properties', 'equipment', 'equipment', 'style'],
  attackTicks: ['items', 'Attack interval (ticks)', 'integer', 'Equipment properties', 'equipment', 'equipment', 'attackTicks'],
  reach: ['items', 'Attack reach (metres)', 'number', 'Equipment properties', 'equipment', 'equipment', 'reach'],
  ammunition: ['items', 'Required ammunition family', 'string', 'Equipment properties', 'equipment', 'equipment', 'ammunition'],
  ammunitionFamily: ['items', 'Ammunition family', 'string', 'Equipment properties', 'equipment', 'equipment', 'ammunitionFamily']
} as const;

export function editSpec(entity: unknown, field: unknown): FieldSpec | undefined {
  if (typeof entity !== 'string' || typeof field !== 'string' || field.length > 4000) return;
  const parts = entity.split(':');
  if (parts.length !== 3 || parts[0] !== 'lowmark' || !/^[\w.-]+$/.test(parts[2])) return;
  const [, group, id] = parts;
  const spec = Object.hasOwn(fixed, field) ? fixed[field as keyof typeof fixed] : undefined;
  if (spec && group === spec[0]) {
    const [, label, type, section, def, ...keys] = spec;
    return { id, group, keys, label, type, section, schema: [def, ...(def === 'equipment' ? keys.slice(1) : keys)] };
  }
  const [kind, name, fieldName] = field.split(':');
  if (kind === 'objective' && group === 'quests' && /^[\w.-]+$/.test(name) && !fieldName) {
    return { id, group, keys: ['objective'], label: 'Objective · ' + name, type: 'string', section: 'Ordered objectives',
      schema: ['stage', 'objective'], selector: { collection: 'stages', kind: 'id', id: name } };
  }
  if (kind === 'lesson' && group === 'instructions' && /^[\w.-]+$/.test(name) && ['title', 'task', 'text'].includes(fieldName)) {
    return { id, group, keys: [fieldName], label: fieldName + ' · ' + name, type: 'string', section: 'Tutorial instructions',
      schema: ['lessonStep', fieldName], selector: { collection: 'steps', kind: 'id', id: name } };
  }
  if (kind === 'reminder' && group === 'instructions' && name && !fieldName) {
    let signature: string;
    try { signature = decodeURIComponent(name); } catch { return; }
    return { id, group, keys: ['text'], label: 'NPC reminder', type: 'string', section: 'Conditional reminders',
      schema: ['lessonReminder', 'text'], selector: { collection: 'reminders', kind: 'reminder', id: signature } };
  }
  if (kind === 'bonus' && group === 'items' && ['accuracy', 'power', 'defence'].includes(name) && ['melee', 'ranged', 'magic'].includes(fieldName)) {
    return { id, group, keys: ['equipment', name, fieldName], label: name + ' · ' + fieldName, type: 'integer', section: 'Combat bonuses',
      schema: ['styleBonus', fieldName] };
  }
  if (kind === 'requirement' && group === 'items' && /^[\w.-]+$/.test(name) && ['skill', 'level'].includes(fieldName)) {
    return { id, group, keys: [fieldName], label: name + ' · ' + fieldName, type: fieldName === 'level' ? 'integer' : 'string', section: 'Skill requirements',
      schema: ['skillRequirement', fieldName], selector: { collection: 'equipment.requirements', kind: 'skill', id: name } };
  }
}
