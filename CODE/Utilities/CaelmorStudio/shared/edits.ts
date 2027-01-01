export type EditField = 'examine';
export type EditInput = {
  operation: 'load' | 'rehearse' | 'preview' | 'save' | 'undo';
  entity: string; field: EditField; value?: string; rehearsal?: string; revision?: string; confirmed?: string;
};
export type EditResult = {
  original: string; revision: string; source: string; rehearsal?: string; rehearsalPath?: string;
  patch?: string; validator?: string; canUndo?: boolean; confirmed?: string;
};
export function editSpec(entity: unknown, field: unknown) {
  if (typeof entity !== 'string' || field !== 'examine' || !entity.startsWith('lowmark:items:')) return undefined;
  return { id: entity.slice('lowmark:items:'.length), group: 'items', keys: ['examine'], label: 'Item Examine description' };
}
