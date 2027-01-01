import type { Catalogue, Detail, Note, Source } from '../shared/types.js';

export async function request<T>(path: string, data?: unknown): Promise<T> {
  const response = await fetch(path, data === undefined ? undefined : {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data)
  });
  const value = await response.json();
  if (!response.ok) throw new Error(value.error || 'Studio request failed');
  return value as T;
}
export const api = {
  catalogue: () => request<Catalogue>('/api/catalogue'),
  rebuild: () => request<Catalogue>('/api/reindex', {}),
  entity: (key: string) => request<Detail>('/api/entity?key=' + encodeURIComponent(key)),
  notes: () => request<Note[]>('/api/notes'),
  note: (note: Partial<Note>) => request<Note>('/api/notes', note),
  source: (source: Source) => request<{ text: string; markdown: boolean }>(
    '/api/source?' + new URLSearchParams({ path: source.path, from: String(source.from || 0), to: String(source.to || 0) })
  ),
  reveal: (source: Source, folder: boolean) => request<{ ok: boolean }>('/api/reveal', { path: source.path, folder }),
  openSource: (source: Source) => request<{ ok: boolean }>('/api/open-source', { path: source.path })
};
export const pretty = (name: string) => name.replace(/([a-z0-9])([A-Z])/g, '$1 $2').replace(/[_-]/g, ' ').replace(/^./, c => c.toUpperCase());
export const message = (e: unknown) => e instanceof Error ? e.message : String(e);
export const mediaUrl = (path: string) => '/api/media?path=' + encodeURIComponent(path);
