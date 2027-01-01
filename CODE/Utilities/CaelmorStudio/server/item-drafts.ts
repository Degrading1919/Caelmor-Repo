import { applyEdits, modify } from 'jsonc-parser';
import { decode, EditError } from './editor.js';
import { stableSelection } from '../shared/edits.js';

type Item = Record<string, unknown> & { id: string; name: string };

export function itemSource(bytes: Buffer) {
  const whole = decode(bytes);
  const prefix = whole.startsWith('\uFEFF') ? '\uFEFF' : '';
  const body = whole.slice(prefix.length);
  const content = JSON.parse(body);
  if (!Array.isArray(content.items)) throw new EditError(422, 'The item catalogue is unavailable.');
  return { whole, prefix, body, content, items: content.items as Item[] };
}

export function newItem(original: Buffer, data: Record<string, unknown>) {
  const { items, content } = itemSource(original);
  const template = items.find(item => item.id === data.template);
  if (!template) throw new EditError(400, 'Choose a current authoritative item to duplicate.');
  if (typeof data.id !== 'string' || !/^[a-z][a-z0-9_]{1,63}$/.test(data.id)) {
    throw new EditError(400, 'Enter a stable lowercase item ID with letters, digits or underscores.');
  }
  if (typeof data.name !== 'string' || !data.name.trim() || data.name.length > 120 || /[\u0000-\u001f\u007f]/.test(data.name)) {
    throw new EditError(400, 'Enter a single-line display name.');
  }
  if (typeof data.examine !== 'string' || !data.examine.trim() || data.examine.length > 6000 || /[\u0000-\u001f\u007f]/.test(data.examine)) {
    throw new EditError(400, 'Enter a single-line Examine description.');
  }
  const item: Item = { ...structuredClone(template), id: data.id, name: data.name, examine: data.examine };
  const equipment = template.equipment as { requirements?: { skill: string; level: number }[] } | undefined;
  if (data.skill) {
    if (!equipment?.requirements?.length || !content.skills.some((skill: { id: string }) => skill.id === data.skill)) {
      throw new EditError(400, 'Choose a verified skill for the existing equipment requirement.');
    }
    item.equipment = { ...equipment, requirements: [{ ...equipment.requirements[0], skill: data.skill }, ...equipment.requirements.slice(1)] };
  }
  return item;
}

export function appendItem(original: Buffer, item: Item) {
  const { prefix, body, items, content } = itemSource(original);
  if (items.some(existing => existing.id.toLowerCase() === item.id.toLowerCase())) {
    throw new EditError(409, 'An authoritative item already uses this ID.');
  }
  const indent = body.match(/[\r\n]([ \t]+)"/)?.[1] || '  ';
  const replacement = applyEdits(body, modify(body, ['items', -1], item, {
    isArrayInsertion: true,
    formattingOptions: { insertSpaces: !indent.includes('\t'), tabSize: indent.includes('\t') ? 1 : indent.length, eol: body.includes('\r\n') ? '\r\n' : '\n' }
  }));
  const check = JSON.parse(replacement);
  if (stableSelection(check) !== stableSelection({ ...content, items: [...items, item] })) {
    throw new EditError(409, 'The new definition could not be isolated from the existing catalogue.');
  }
  return Buffer.from(prefix + replacement);
}
