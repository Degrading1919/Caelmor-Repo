import type { EditField } from './edits.js';

export type Draft = {
  id: string; entity: string; field: EditField; title: string;
  before: unknown; after: unknown; updated: string; sourceRevision: string;
};
export type DraftChange = Draft & { current?: unknown; conflict?: string };
export type DraftPreview = {
  changes: DraftChange[]; source: string; patch?: string; token?: string;
  validation?: string; validationError?: string; externalChanges: boolean;
};
export type Publication = { id: string; before: string; after: string; time: string; names: string[]; state: 'pending' | 'published' | 'undone'; displaced: string };
export type Pending = { drafts: Draft[]; history: Publication[]; canPublish: boolean; interrupted: boolean };
