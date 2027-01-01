export const editFields = ['examine', 'itemName', 'questDescription', 'dialogueText', 'responseLabel'] as const;
export type EditField = typeof editFields[number];
export type EditInput = {
  operation: 'load' | 'rehearse' | 'preview' | 'save' | 'undo';
  entity: string; field: EditField; value?: string; rehearsal?: string; revision?: string; confirmed?: string;
};
export type EditResult = {
  original: string; revision: string; source: string; rehearsal?: string; rehearsalPath?: string;
  patch?: string; validator?: string; canUndo?: boolean; confirmed?: string;
};
export function editSpec(entity: unknown, field: unknown) {
  const specs = {
    examine: { group: 'items', keys: ['examine'], label: 'Item Examine description' },
    itemName: { group: 'items', keys: ['name'], label: 'Item display name' },
    questDescription: { group: 'quests', keys: ['presentation', 'description'], label: 'Quest description' },
    dialogueText: { group: 'actions', keys: ['text'], label: 'Dialogue text' },
    responseLabel: { group: 'actions', keys: ['label'], label: 'Player response label' }
  };
  if (typeof entity !== 'string' || !editFields.some(value => value === field)) return undefined;
  const spec = specs[field as EditField];
  const prefix = 'lowmark:' + spec.group + ':';
  return entity.startsWith(prefix) ? { ...spec, id: entity.slice(prefix.length) } : undefined;
}
