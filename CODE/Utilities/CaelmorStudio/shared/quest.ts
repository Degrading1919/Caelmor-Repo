import type { Data, Detail } from './types.js';

export const object = (value: unknown): Data => value && typeof value === 'object' && !Array.isArray(value) ? value as Data : {};
export const array = (value: unknown): unknown[] => Array.isArray(value) ? value : [];
export const records = (value: unknown) => array(value).map(object);
export const words = (value: unknown) => array(value).filter((item): item is string => typeof item === 'string');
export const string = (value: unknown) => typeof value === 'string' ? value : '';

export function dialogueLines(text: string, owner: string, topic: string) {
  let speaker = '';
  return text.split(/(?<=\n)/).filter(raw => raw.length).map((raw, index) => {
    const line = raw.replace(/\r?\n$/, '');
    const prefix = /^([A-Z][A-Za-z'-]{0,15}(?: [A-Z][A-Za-z'-]{0,15})?): (.+)$/.exec(line.trim());
    if (prefix) speaker = prefix[1];
    else if (index === 0 && topic === 'dialogue') speaker = owner;
    const offset = prefix ? line.indexOf(': ') + 2 : 0;
    return { speaker, text: line.slice(offset), raw };
  });
}

export type Beat = {
  key: string; link: string; type: 'Exchange' | 'Interaction' | 'Instruction' | 'Reminder' | 'Cutscene' | 'Crossing';
  title: string; text: string; target: string; from?: number; to?: number; fields: Data;
  gate: string; order: number;
};
export function questBeats(quest: Detail, related: Detail[]): Beat[] {
  const ids = records(quest.fields.stages).map(s => s.id);
  const result: Beat[] = [];
  const conditionRange = (value: unknown) => {
    const when = object(value);
    if (when.quest && when.quest !== quest.id) return {};
    const from = when.stageFrom === '#complete' ? ids.length : ids.indexOf(when.stageFrom);
    const to = when.stageTo === '#complete' ? ids.length : ids.indexOf(when.stageTo);
    return from < 0 && to < 0 ? {} : { from: from < 0 ? 0 : from, to: to < 0 ? ids.length : to };
  };
  function add(entity: Detail, type: Beat['type'], fields: Data, title: string, range: { from?: number; to?: number } = {}, suffix = '') {
    const all = [...words(fields.all), ...words(object(fields.when).flags), ...words(object(fields.trigger).flags)];
    const conditional = all.length || words(fields.none).length || words(fields.any).length ||
      Object.keys(object(fields.when)).some(key => !['quest', 'stageFrom', 'stageTo'].includes(key)) ||
      Object.keys(object(fields.trigger)).some(key => !['quest', 'stageFrom', 'stageTo'].includes(key));
    result.push({
      key: entity.key + suffix, link: entity.key, type, title, fields, text: string(fields.text),
      target: string(fields.target), ...range, gate: [
        conditional ? 'Conditional' : '',
        ['Exchange', 'Interaction'].includes(type) ? fields.once ? 'Once' : 'Repeatable' : '',
        range.from === undefined ? 'No stage window' : ''
      ].filter(Boolean).join(' · '), order: result.length
    });
  }
  for (const entity of related) {
    const f = entity.fields;
    if (entity.type === 'Tutorial instructions') {
      records(f.steps).forEach((s, i) => add(entity, 'Instruction', s, string(s.title || s.id), conditionRange(s.when), ':step:' + i));
      records(f.reminders).forEach((r, i) => add(entity, 'Reminder', r, 'NPC reminder', conditionRange(r.when), ':reminder:' + i));
    } else if (entity.type === 'Cutscene') {
      add(entity, 'Cutscene', f, entity.name, conditionRange(f.trigger));
    } else if (entity.type === 'Crossings') {
      add(entity, 'Crossing', f, entity.name);
    } else if (entity.key.startsWith('lowmark:actions:')) {
      const from = f.quest === quest.id && typeof f.minStage === 'number' ? f.minStage : undefined;
      const to = from === undefined ? undefined : typeof f.maxStage === 'number' && f.maxStage >= 0 ? f.maxStage : ids.length;
      add(entity, ['dialogue', 'inspect'].includes(string(f.kind)) && !!f.text ? 'Exchange' : 'Interaction', f, string(f.label) || entity.name, { from, to });
    }
  }
  return result;
}

/** Show prerequisites before dependent options in the same stage; otherwise preserve authored data order. */
export function orderBeats(beats: Beat[]) {
  const unplaced = [...beats];
  const ordered: Beat[] = [];
  const writes = (b: Beat) => [...words(b.fields.flags), string(b.fields.once)].filter(Boolean);
  const needs = (b: Beat) => [...words(b.fields.all), ...words(object(b.fields.when).flags), ...words(object(b.fields.trigger).flags)];
  while (unplaced.length) {
    const index = unplaced.findIndex(beat => !needs(beat).some(flag => unplaced.some(other => other !== beat && writes(other).includes(flag))));
    ordered.push(...unplaced.splice(Math.max(0, index), 1));
  }
  return ordered;
}
