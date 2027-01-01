export type Data = Record<string, unknown>;
export const categories = ['Quests', 'Conversations', 'Characters', 'Items', 'Skills & actions', 'Recipes & resources', 'World', 'Assets', 'Materials', 'Lore & factions', 'Validation'] as const;
export type Category = typeof categories[number];
export type Source = { path: string; label: string; pointer?: string; from?: number; to?: number };
export type Link = { key: string; label: string };
export type Media = { path: string; label: string };
export type Status = Record<'Design' | 'Geometry' | 'Texture' | 'Fitting' | 'Animation compatibility' | 'Director approval' | 'Runtime integration', string>;
export type Entity = {
  key: string; id: string; name: string; category: Category; type: string;
  origin: string; summary?: string; fields: Data; sources: Source[];
  links: Link[]; models?: Media[]; image?: Media; status?: Status;
  facets?: Record<string, string[]>;
};
export type Entry = Omit<Entity, 'fields' | 'sources' | 'links' | 'models'> & { modelCount: number };
export type Detail = Entity & { incoming: Link[] };
export const noteKinds = ['Bookmark', 'Proposed correction', 'Question', 'Review flag', 'Scoped decision'] as const;
export type Note = {
  id: string; entity: string; entityName: string; kind: typeof noteKinds[number];
  text: string; scope: string; resolved: boolean; updated: string; source?: Source;
};
export type Finding = { source: string; message: string };
export type Catalogue = { entries: Entry[]; findings: Finding[]; indexedAt: string };
