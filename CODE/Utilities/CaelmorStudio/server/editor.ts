import { createHash, randomUUID } from 'node:crypto';
import { copyFileSync, mkdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { spawnSync } from 'node:child_process';
import { findNodeAtLocation, getNodeValue, parseTree } from 'jsonc-parser';
import { createTwoFilesPatch } from 'diff';
import { within } from './catalogue.js';
import { editSpec, reminderSelection, type EditControl, type EditInput, type EditResult, type EditValue } from '../shared/edits.js';

export const contentPath = '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json';
const schemaPath = 'DESIGNS/Templates & Schemas/GameplayContent.schema.json';
const validatorPath = 'CODE/Prototypes/Lowmark/tools/validate.py';
export const hash = (value: Buffer | string) => createHash('sha256').update(value).digest('hex');
export const decode = (buffer: Buffer) => new TextDecoder('utf-8', { fatal: true, ignoreBOM: true }).decode(buffer);
const safeId = /^[a-f0-9-]{36}$/;
export class EditError extends Error {
  constructor(public status: number, message: string) { super(message); }
}
function asObject(value: unknown) {
  return value && typeof value === 'object' && !Array.isArray(value) ? value as Record<string, unknown> : {};
}
function fieldOf(input: EditInput) {
  const spec = editSpec(input.entity, input.field);
  if (!spec) throw new EditError(400, 'This field is outside the supported authoring scope.');
  return spec;
}
export function recordAt(bytes: Buffer, input: EditInput) {
  const spec = fieldOf(input);
  const whole = decode(bytes);
  const bom = whole.startsWith('\uFEFF') ? 1 : 0;
  const text = whole.slice(bom);
  const parsed = JSON.parse(text);
  const data: unknown[] = asObject(parsed)[spec.group] as unknown[];
  const matches = Array.isArray(data) ? data.map((row, index) => asObject(row).id === spec.id ? index : -1).filter(i => i >= 0) : [];
  if (matches.length !== 1) throw new EditError(409, 'The stable entity ID is missing or ambiguous. Reindex before continuing.');
  const record = asObject(data[matches[0]]);
  if (spec.group === 'actions' && !['dialogue', 'inspect'].includes(String(record.kind))) {
    throw new EditError(400, 'Only existing dialogue and inspect text records are eligible.');
  }
  const tree = parseTree(text);
  const pointer: (string | number)[] = [spec.group, matches[0]];
  if (spec.selector) {
    const path = spec.selector.collection.split('.');
    const rows = path.reduce<unknown>((value, key) => asObject(value)[key], record);
    const key = spec.selector.kind;
    const located = Array.isArray(rows) ? rows.map((row, index) => {
      const obj = asObject(row);
      return (key === 'reminder' ? reminderSelection(obj) : obj[key]) === spec.selector!.id ? index : -1;
    }).filter(index => index >= 0) : [];
    if (located.length !== 1) throw new EditError(409, 'The selected stage, requirement or reminder is missing or ambiguous.');
    pointer.push(...path, located[0]);
  }
  pointer.push(...spec.keys);
  const node = tree && findNodeAtLocation(tree, pointer);
  const expected = spec.type === 'integer' ? 'number' : spec.type;
  if (node?.type !== expected) throw new EditError(409, 'The existing field is unavailable or has a different type.');
  const properties = node.parent?.parent?.children?.filter(property => property.children?.[0]?.value === spec.keys.at(-1));
  if (properties?.length !== 1) throw new EditError(409, 'The field name is duplicated.');
  const value = getNodeValue(node) as EditValue;
  return { whole, parsed, record, offset: node.offset + bom, length: node.length, value, spec };
}
const spoken = (text: string) => /[.?!"\u2019\u201d)]\s*$/.test(text.trim());
const speaker = (line: string) => (/^([A-Z][A-Za-z'-]{0,15}(?: [A-Z][A-Za-z'-]{0,15})?): (.+)$/.exec(line.trim()) || [])[1] || '';
const markers = (line: string) => line.match(/<[^<>\n]+>|\{[^{}\n]+\}|\[[^\[\]\n]+\]|%[A-Z0-9_]+%|\x60[^\x60\n]+\x60|[\t\u200B-\u200F\u202A-\u202E\u2066-\u2069]/g) || [];
const signature = (text: string) => JSON.stringify(text.split(/(\r?\n)/).map(line => [line.match(/^\s*/)?.[0], line.match(/\s*$/)?.[0], speaker(line), markers(line)]));
const firstReply = (text: string) => text.split(/\r?\n/).find(line => line.trim())?.trim().replace(/^[A-Z][A-Za-z'-]{0,15}(?: [A-Z][A-Za-z'-]{0,15})?: /, '') || '';
export function replaceString(bytes: Buffer, input: EditInput) {
  const base = recordAt(bytes, input);
  const value = input.value;
  const matches = base.spec.type === 'number' ? typeof value === 'number' && Number.isFinite(Math.fround(value)) && (value === 0 || Math.fround(value) !== 0) :
    base.spec.type === 'integer' ? typeof value === 'number' && Number.isInteger(value) && value >= -2147483648 && value <= 2147483647 :
      typeof value === base.spec.type;
  if (!matches) throw new EditError(400, 'The proposed value has the wrong type.');
  if (typeof value === 'string' && (!value.trim() || value.length > 6000 || /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/u.test(value))) {
    throw new EditError(400, 'Use nonempty text within 6,000 characters and without control characters.');
  }
  if (typeof value === 'string' && base.spec.keys.at(-1) !== 'text' && /[\r\n]/.test(value)) throw new EditError(400, 'This field accepts one line of text.');
  if (value === base.value) throw new EditError(400, 'The proposed value matches the current source.');
  const text = String(value), before = String(base.value);
  if ((input.field === 'dialogueText' || base.spec.selector?.kind === 'reminder') && (signature(text) !== signature(before) ||
    (firstReply(before) === base.record.label) !== (firstReply(text) === base.record.label))) {
    throw new EditError(400, 'Preserve speaker prefixes, line breaks, whitespace boundaries, control markers, and first-reply echo behavior.');
  }
  if (input.field === 'dialogueText' && (asObject(base.parsed).actions as unknown[]).some(action => asObject(action).text === input.value)) {
    throw new EditError(400, 'This would duplicate an existing action response and change speaker lookup.');
  }
  if (input.field === 'responseLabel' && (spoken(text) !== spoken(before) ||
    JSON.stringify(markers(text)) !== JSON.stringify(markers(before)) ||
    (firstReply(String(base.record.text)) === before) !== (firstReply(String(base.record.text)) === text))) {
    throw new EditError(400, 'Preserve whether the client speaks this option, its control markers, and first-reply echo behavior.');
  }
  const candidate = base.whole.slice(0, base.offset) + JSON.stringify(input.value) + base.whole.slice(base.offset + base.length);
  const output = Buffer.from(candidate);
  const verification = base.spec.selector?.kind === 'skill' && base.spec.keys[0] === 'skill'
    ? { ...input, field: ('requirement:' + text + ':skill') as EditInput['field'] } : input;
  const verified = recordAt(output, verification);
  if (verified.value !== input.value || candidate.slice(0, base.offset) !== base.whole.slice(0, base.offset) ||
    candidate.slice(base.offset + verified.length) !== base.whole.slice(base.offset + base.length)) throw new EditError(409, 'The proposed changes could not be isolated.');
  return { base, output };
}
function atomic(path: string, bytes: Buffer, revision: string) {
  const scratch = path + '.' + randomUUID() + '.tmp';
  try {
    writeFileSync(scratch, bytes, { flag: 'wx', flush: true });
    if (hash(readFileSync(path)) !== revision) throw new EditError(409, 'The rehearsal copy changed. Review a fresh diff.');
    renameSync(scratch, path);
  } finally { rmSync(scratch, { force: true }); }
}
export class Editor {
  constructor(private root: string, private scratch: string) {}
  private source() { return within(this.root, contentPath); }
  private fixture(id: string) {
    if (!safeId.test(id)) throw new EditError(400, 'Invalid rehearsal ID.');
    try { return within(this.scratch, id + '/' + contentPath); }
    catch { throw new EditError(404, 'This rehearsal copy is unavailable.'); }
  }
  private path(input: EditInput) { return input.rehearsal ? this.fixture(input.rehearsal) : this.source(); }
  private result(bytes: Buffer, input: EditInput): EditResult {
    const data = recordAt(bytes, input);
    return { original: String(data.value), revision: hash(bytes), source: contentPath, rehearsal: input.rehearsal,
      rehearsalPath: input.rehearsal ? relative(this.root, this.fixture(input.rehearsal)).replaceAll('\\', '/') : undefined };
  }
  controls(entity: string): EditControl[] {
    const raw = readFileSync(this.source());
    const content = JSON.parse(decode(raw).replace(/^\uFEFF/, ''));
    const schema = JSON.parse(readFileSync(within(this.root, schemaPath), 'utf8').replace(/^\uFEFF/, ''));
    const [, group, id] = entity.split(':');
    const definition = Array.isArray(content[group]) && content[group].find((value: { id: string }) => value.id === id);
    if (!definition) return [];
    const fields = ['examine', 'itemName', 'heal', 'value', 'stackable', 'equipmentSlot', 'equipmentStyle', 'attackTicks', 'reach', 'ammunition', 'ammunitionFamily',
      'questDescription', 'dialogueText', 'responseLabel',
      ...['accuracy', 'power', 'defence'].flatMap(key => ['melee', 'ranged', 'magic'].map(style => 'bonus:' + key + ':' + style)),
      ...(definition.equipment?.requirements || []).flatMap((value: { skill: string }) => ['requirement:' + value.skill + ':level', 'requirement:' + value.skill + ':skill']),
      ...(definition.stages || []).map((value: { id: string }) => 'objective:' + value.id),
      ...(definition.steps || []).flatMap((value: { id: string }) => ['title', 'text', 'task'].map(name => 'lesson:' + value.id + ':' + name)),
      ...(definition.reminders || []).map((value: Record<string, unknown>) => 'reminder:' + encodeURIComponent(reminderSelection(value)))];
    return fields.flatMap(field => {
      const spec = editSpec(entity, field);
      if (!spec) return [];
      try {
        const record = recordAt(raw, { operation: 'load', entity, field: field as EditInput['field'] });
        const [def, ...keys] = spec.schema;
        let config = keys.reduce((current, key) => {
          const reference = current?.$ref ? schema.$defs[current.$ref.split('/').at(-1)] : current;
          return reference?.properties?.[key];
        }, schema.$defs[def]);
        if (config?.$ref) config = { ...schema.$defs[config.$ref.split('/').at(-1)], ...config };
        const options = field.endsWith(':skill') ? content.skills.map((item: { id: string }) => item.id) :
          ['ammunition', 'ammunitionFamily'].includes(field) ? [...new Set(content.items.map((item: Record<string, unknown>) => asObject(item.equipment).ammunitionFamily).filter(Boolean))] :
          config?.enum;
        return [{ field, value: record.value, title: spec.label, group: spec.section, description: config?.description,
          kind: spec.type, multiline: spec.keys.at(-1) === 'text',
          min: config?.minimum ?? (spec.type === 'integer' ? -2147483648 : undefined),
          max: config?.maximum ?? (spec.type === 'integer' ? 2147483647 : undefined),
          exclusiveMinimum: config?.exclusiveMinimum, options }];
      } catch { return []; }
    });
  }
  validate(bytes: Buffer) {
    mkdirSync(this.scratch, { recursive: true });
    const folder = join(this.scratch, 'validator-' + randomUUID());
    try {
      for (const path of [contentPath, schemaPath, validatorPath]) mkdirSync(dirname(join(folder, path)), { recursive: true });
      writeFileSync(join(folder, contentPath), bytes);
      copyFileSync(within(this.root, schemaPath), join(folder, schemaPath));
      copyFileSync(within(this.root, validatorPath), join(folder, validatorPath));
      const executable = process.platform === 'win32' ? 'py' : 'python3';
      const args = [...(process.platform === 'win32' ? ['-3'] : []), join(folder, validatorPath)];
      const check = spawnSync(executable, args, { encoding: 'utf8', windowsHide: true, timeout: 15000, maxBuffer: 200_000 });
      if (check.error || check.status !== 0) {
        throw new EditError(422, 'Repository validation could not pass. ' + (check.stdout + '\n' + check.stderr).trim().slice(0, 1300) +
          (check.error ? ' Check Python 3 and jsonschema.' : ''));
      }
      return check.stdout.trim();
    } finally { rmSync(folder, { recursive: true, force: true }); }
  }
  execute(input: EditInput): EditResult {
    if (!input || typeof input !== 'object') throw new EditError(400, 'An editing request is required.');
    fieldOf(input);
    if (!['load', 'rehearse', 'preview', 'save', 'undo'].includes(input.operation)) throw new EditError(400, 'Invalid editing operation.');
    if (input.rehearsal !== undefined && (typeof input.rehearsal !== 'string' || !safeId.test(input.rehearsal))) throw new EditError(400, 'Invalid rehearsal ID.');
    const dest = this.path(input);
    const original = readFileSync(dest);
    const start = this.result(original, input);
    if (input.operation === 'load') return start;
    if (start.revision !== input.revision) throw new EditError(409, 'Source changed since it was opened. Reload it and review a fresh diff.');
    if (input.operation === 'rehearse') {
      if (input.rehearsal) throw new EditError(400, 'This session is already using a rehearsal copy.');
      const rehearsal = randomUUID();
      const path = join(this.scratch, rehearsal, contentPath);
      mkdirSync(dirname(path), { recursive: true });
      writeFileSync(path, original, { flag: 'wx', flush: true });
      return this.result(original, { ...input, rehearsal });
    }
    if (input.operation !== 'preview' && !input.rehearsal) throw new EditError(403, 'Production sources are served read-only. Export a validated patch.');
    if (input.operation === 'undo') {
      let recovery: { revision: string; prior: string };
      const undoPath = dest + '.undo.' + start.revision + '.json';
      try { recovery = JSON.parse(readFileSync(undoPath, 'utf8')); }
      catch { throw new EditError(409, 'There is no saved rehearsal edit to undo.'); }
      if (recovery.revision !== start.revision) throw new EditError(409, 'This rehearsal has changed since its saved edit.');
      const recovered = Buffer.from(recovery.prior, 'base64');
      const validator = this.validate(recovered);
      atomic(dest, recovered, start.revision);
      rmSync(undoPath, { force: true });
      return { ...this.result(recovered, input), validator };
    }
    const { output } = replaceString(original, input);
    const validator = this.validate(output);
    if (hash(readFileSync(dest)) !== start.revision) throw new EditError(409, 'The source changed while it was being validated.');
    const patch = createTwoFilesPatch('a/' + contentPath, 'b/' + contentPath, decode(original), decode(output), '', '', { context: 3 });
    const result = { ...start, patch, validator, confirmed: hash(output) };
    if (input.operation === 'preview') return result;
    if (input.confirmed !== hash(output)) throw new EditError(409, 'Review the exact proposed diff before saving.');
    const recovery = { revision: hash(output), prior: original.toString('base64') };
    writeFileSync(dest + '.' + start.revision + '.bak', original, { flush: true });
    writeFileSync(dest + '.undo.' + recovery.revision + '.json', JSON.stringify(recovery), { flush: true });
    atomic(dest, output, start.revision);
    return { ...this.result(output, input), validator, canUndo: true };
  }
}
