import { randomUUID } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, renameSync, rmSync, unlinkSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { spawnSync } from 'node:child_process';
import { createTwoFilesPatch } from 'diff';
import { contentPath, decode, EditError, Editor, hash, recordAt, replaceString } from './editor.js';
import { within } from './catalogue.js';
import { editSpec, type EditInput } from '../shared/edits.js';
import type { Draft, DraftChange, DraftPreview, Pending, Publication } from '../shared/drafts.js';
import { appendItem, newItem } from './item-drafts.js';

type State = { root: string; drafts: Draft[]; history: Publication[] };
const same = (first: unknown, second: unknown) => JSON.stringify(first) === JSON.stringify(second);

export class Drafts {
  constructor(private root: string, private profile: string, private script: string, private editor: Editor) {}
  private path() { return join(this.root, contentPath); }
  private vault() { return join(this.profile, 'authoring-recovery'); }
  private file() { return join(this.profile, 'pending-changes.json'); }
  private state(): State {
    if (!existsSync(this.file())) return { root: this.root, drafts: [], history: [] };
    const data = JSON.parse(readFileSync(this.file(), 'utf8')) as State;
    if (data.root !== this.root || !Array.isArray(data.drafts) || !Array.isArray(data.history)) {
      throw new EditError(409, 'This authoring profile is attached to a different repository.');
    }
    return data;
  }
  private save(state: State) {
    mkdirSync(this.profile, { recursive: true });
    const tmp = this.file() + '.' + randomUUID();
    try {
      writeFileSync(tmp, JSON.stringify(state, null, 2), { flag: 'wx', flush: true });
      renameSync(tmp, this.file());
    } finally { rmSync(tmp, { force: true }); }
  }
  private locked<T>(work: () => T): T {
    mkdirSync(this.profile, { recursive: true });
    const lock = join(this.profile, 'authoring.lock');
    try { writeFileSync(lock, String(process.pid), { flag: 'wx' }); }
    catch { throw new EditError(409, 'Another Studio process is editing this profile. If it crashed, close all Studio processes before removing the authoring.lock marker in the local profile.'); }
    try { return work(); }
    finally { unlinkSync(lock); }
  }
  list(): Pending {
    const state = this.state();
    return { drafts: state.drafts, history: state.history.slice(0, 20), canPublish: process.platform === 'win32',
      interrupted: state.history.some(p => p.state === 'pending') };
  }
  private candidate(state: State) {
    const original = readFileSync(within(this.root, contentPath));
    let output = original;
    const changes: DraftChange[] = [];
    const revision = hash(original);
    const ordered = [...state.drafts].sort((a, b) => Number(a.field.endsWith(':skill')) - Number(b.field.endsWith(':skill')));
    for (const draft of ordered) {
      if (draft.field === 'draftItem') {
        try {
          output = appendItem(output, draft.after as { id: string; name: string });
          changes.push(draft);
        } catch (error) {
          changes.push({ ...draft, conflict: error instanceof Error ? error.message : 'The new definition conflicts with the source.' });
        }
        continue;
      }
      const input = { operation: 'preview', entity: draft.entity, field: draft.field, value: draft.after } as EditInput;
      try {
        const current = recordAt(original, input).value;
        if (!same(current, draft.before)) changes.push({ ...draft, current, conflict: 'This field changed outside Studio.' });
        else {
          output = replaceString(output, input).output;
          changes.push({ ...draft, current });
        }
      } catch (error) {
        changes.push({ ...draft, conflict: error instanceof Error ? error.message : 'Field is unavailable.' });
      }
    }
    const preview: DraftPreview = {
      source: contentPath, changes,
      externalChanges: state.drafts.some(draft => draft.sourceRevision !== revision)
    };
    if (!changes.length || changes.some(change => change.conflict)) return { preview, original, output };
    try { preview.validation = this.editor.validate(output); }
    catch (error) {
      preview.validationError = error instanceof Error ? error.message : 'Validation failed.';
      return { preview, original, output };
    }
    preview.token = hash(revision + ':' + hash(output));
    preview.patch = createTwoFilesPatch('a/' + contentPath, 'b/' + contentPath, decode(original), decode(output), '', '', { context: 3 });
    return { preview, original, output };
  }
  private publish(state: State, before: Buffer, after: Buffer, names: string[], discard: boolean) {
    if (process.platform !== 'win32') throw new EditError(501, 'Publishing is currently supported on Windows.');
    if (state.history.some(p => p.state === 'pending')) throw new EditError(409, 'Recover the interrupted publication before applying another batch.');
    const source = within(this.root, contentPath);
    if (source !== this.path().replaceAll('/', '\\')) throw new EditError(409, 'Publishing requires the authoritative file at its normal repository path.');
    const id = randomUUID();
    const staged = join(dirname(source), '.studio-stage-' + id + '.tmp');
    const displaced = join(dirname(source), '.studio-recovery-' + id + '.tmp');
    const event: Publication = { id, time: new Date().toISOString(), names, state: 'pending',
      before: hash(before), after: hash(after), displaced };
    mkdirSync(this.vault(), { recursive: true });
    writeFileSync(join(this.vault(), id + '.json'), before, { flag: 'wx', flush: true });
    writeFileSync(staged, after, { flag: 'wx', flush: true });
    state.history.unshift(event);
    this.save(state);
    try {
      const proc = spawnSync('powershell.exe', ['-NoLogo', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File',
        this.script, '-Source', source, '-Staged', staged, '-Displaced', displaced, '-Before', event.before],
      { encoding: 'utf8', windowsHide: true, timeout: 12000, maxBuffer: 64_000 });
      if (proc.error || proc.status !== 0) {
        if (existsSync(source) && !existsSync(displaced)) {
          state.history = state.history.filter(p => p.id !== id);
          this.save(state);
        }
        throw new EditError(409, (proc.stderr || proc.error?.message || 'Publication did not complete. Review recovery before retrying.').split(/\r?\n/).slice(0, 3).join(' '));
      }
      event.state = 'published';
      if (discard) state.drafts = [];
      this.save(state);
      rmSync(displaced, { force: true });
      return event;
    } finally { rmSync(staged, { force: true }); }
  }
  action(data: Record<string, unknown>) {
    if (!data || typeof data !== 'object') throw new EditError(400, 'An authoring request is required.');
    if (data.operation === 'preview') return this.candidate(this.state()).preview;
    return this.locked(() => {
      const state = this.state();
      if (data.operation === 'previewItem' || data.operation === 'queueItem') {
        const source = readFileSync(within(this.root, contentPath));
        const item = newItem(source, data);
        const entity = 'lowmark:items:' + item.id;
        if (state.drafts.some(draft => draft.entity.toLowerCase() === entity.toLowerCase())) {
          throw new EditError(409, 'This item ID is already reserved in Pending changes.');
        }
        const output = appendItem(source, item);
        const validate = this.editor.validate(output);
        if (hash(readFileSync(within(this.root, contentPath))) !== hash(source)) throw new EditError(409, 'The source changed during validation.');
        const token = hash(hash(source) + ':' + hash(output));
        if (data.operation === 'previewItem') return { item, token, validate };
        if (data.token !== token) throw new EditError(409, 'Review the generated definition again before saving the creation draft.');
        state.drafts.unshift({ id: randomUUID(), entity, field: 'draftItem', title: 'New item · ' + item.name,
          before: null, after: item, updated: new Date().toISOString(), sourceRevision: hash(source) });
        this.save(state);
        return this.list();
      }
      if (data.operation === 'queue' || data.operation === 'queueBatch') {
        const fields = data.operation === 'queue' ? [data] : data.fields;
        if (!Array.isArray(fields) || !fields.length || fields.length > 50) throw new EditError(400, 'Choose a batch of up to fifty fields.');
        const source = readFileSync(within(this.root, contentPath));
        for (const entry of fields) {
          if (!entry || typeof entry !== 'object') throw new EditError(400, 'Invalid field in batch.');
          const spec = editSpec(entry.entity, entry.field);
          if (!spec) throw new EditError(400, 'This field is outside the supported authoring scope.');
          const input = { operation: 'preview', entity: entry.entity, field: entry.field, value: entry.value } as EditInput;
          const previous = state.drafts.find(draft => draft.entity === entry.entity && draft.field === entry.field);
          const field = recordAt(source, input);
          if (!same(field.value, entry.before) || previous && (previous.updated !== entry.updated || !same(previous.before, field.value))) {
            throw new EditError(409, 'The source or the saved draft changed. Review the conflict in Pending changes.');
          }
          if (same(field.value, entry.value) && previous) {
            state.drafts = state.drafts.filter(d => d.id !== previous.id);
            continue;
          }
          replaceString(source, input);
          const draft: Draft = { id: previous?.id || randomUUID(), entity: input.entity, field: input.field,
            title: spec.label + ' · ' + String(field.record.name || spec.id), before: field.value, after: entry.value,
            updated: new Date(Math.max(Date.now(), previous ? Date.parse(previous.updated) + 1 : 0)).toISOString(), sourceRevision: hash(source) };
          state.drafts = [draft, ...state.drafts.filter(d => d.id !== draft.id)];
        }
        this.save(state);
        return this.list();
      }
      if (data.operation === 'discard' || data.operation === 'rebase') {
        const draft = state.drafts.find(d => d.id === data.id);
        if (!draft || data.updated !== draft.updated) throw new EditError(409, 'The draft changed. Reload Pending Changes.');
        if (data.operation === 'discard') state.drafts = state.drafts.filter(d => d.id !== draft.id);
        else {
          const source = readFileSync(within(this.root, contentPath));
          const input = { entity: draft.entity, field: draft.field, value: draft.after, operation: 'preview' } as EditInput;
          const current = recordAt(source, input).value;
          if (!same(current, data.current)) throw new EditError(409, 'The source changed again.');
          replaceString(source, input);
          draft.before = current;
          draft.sourceRevision = hash(source);
          draft.updated = new Date(Math.max(Date.now(), Date.parse(draft.updated) + 1)).toISOString();
        }
        this.save(state);
        return this.list();
      }
      if (data.operation === 'apply') {
        if (data.confirm !== true) throw new EditError(400, 'Confirm this change after reviewing the validated comparison.');
        const { preview, original, output } = this.candidate(state);
        if (!preview.token || data.token !== preview.token) throw new EditError(409, 'Drafts or source have changed. Review and validate the batch again.');
        this.publish(state, original, output, state.drafts.map(d => d.title), true);
        return this.list();
      }
      if (data.operation === 'undo') {
        const event = state.history.find(p => p.state === 'published');
        if (!event || event.id !== data.id) throw new EditError(409, 'Only the latest publication can be undone.');
        const current = readFileSync(within(this.root, contentPath));
        if (hash(current) !== event.after) throw new EditError(409, 'Source changed since publication. Undo would discard other changes.');
        const prior = readFileSync(join(this.vault(), event.id + '.json'));
        if (hash(prior) !== event.before) throw new EditError(409, 'Recovery copy has changed.');
        this.editor.validate(prior);
        const undo = this.publish(state, current, prior, ['Undo ' + event.names.join(', ')], false);
        undo.state = 'undone';
        event.state = 'undone';
        this.save(state);
        return this.list();
      }
      if (data.operation === 'recover') {
        const pending = state.history.find(p => p.state === 'pending');
        if (!pending) throw new EditError(409, 'No interrupted publication was recorded.');
        const source = this.path();
        const displaced = join(dirname(source), '.studio-recovery-' + pending.id + '.tmp');
        if (!existsSync(source)) {
          if (!existsSync(displaced)) throw new EditError(409, 'Recover the original from the local authoring-recovery folder before continuing.');
          // Move without replacement. An external writer may already have reclaimed the name.
          const { status } = spawnSync('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command',
            '[IO.File]::Move($env:STUDIO_DISPLACED,$env:STUDIO_DESTINATION)'], {
            env: { ...process.env, STUDIO_DISPLACED: displaced, STUDIO_DESTINATION: source }, windowsHide: true });
          if (status !== 0) throw new EditError(409, 'Recovery could not take the source name. No existing source was overwritten.');
        }
        if (hash(readFileSync(source)) === pending.after) {
          pending.state = 'published';
        } else {
          state.history = state.history.filter(p => p.id !== pending.id);
        }
        this.save(state);
        return this.list();
      }
      throw new EditError(400, 'Unknown authoring operation.');
    });
  }
}
