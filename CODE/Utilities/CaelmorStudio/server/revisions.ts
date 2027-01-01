import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { object, records, array } from '../shared/quest.js';
import type { Detail, ReviewDimension } from '../shared/types.js';

const hash = (data: string | Buffer) => createHash('sha256').update(data).digest('hex');
export function canonical(value: unknown): string {
  if (Array.isArray(value)) return '[' + value.map(canonical).join(',') + ']';
  if (value && typeof value === 'object') return '{' + Object.keys(value).filter(key => object(value)[key] !== undefined).sort()
    .map(key => JSON.stringify(key) + ':' + canonical(object(value)[key])).join(',') + '}';
  return JSON.stringify(value) ?? 'null';
}

function glbScope(blob: Buffer, dimension: ReviewDimension) {
  if (blob.length < 20 || blob.toString('ascii', 0, 4) !== 'glTF') return hash(blob);
  try {
    const length = blob.readUInt32LE(12);
    const data = object(JSON.parse(blob.toString('utf8', 20, 20 + length).trim()));
    const binary = blob.subarray(28 + length);
    const views = records(data.bufferViews);
    const accessors = records(data.accessors);
    const slice = (buffer: number, offset: number, length: number) => buffer === 0 && Number.isFinite(length) ?
      hash(binary.subarray(offset, offset + length)) : ['external', buffer, offset, length];
    const view = (id: unknown) => {
      const v = views[Number(id)];
      if (!v) return null;
      const meshopt = object(object(v.extensions).EXT_meshopt_compression);
      const bytes = meshopt.byteLength ? slice(Number(meshopt.buffer), Number(meshopt.byteOffset || 0), Number(meshopt.byteLength)) :
        slice(Number(v.buffer), Number(v.byteOffset || 0), Number(v.byteLength));
      return { bytes, byteStride: v.byteStride, byteLength: meshopt.byteLength ? undefined : v.byteLength,
        meshopt: meshopt.byteLength ? { mode: meshopt.mode, filter: meshopt.filter, count: meshopt.count, stride: meshopt.byteStride } : undefined };
    };
    const accessor = (id: unknown) => {
      if (id === undefined) return null;
      const a = accessors[Number(id)];
      if (!a) return null;
      const sparse = object(a.sparse);
      const indices = object(sparse.indices);
      const values = object(sparse.values);
      return { ...a, bufferView: view(a.bufferView), sparse: a.sparse ? {
        ...sparse, indices: { ...indices, bufferView: view(indices.bufferView) }, values: { ...values, bufferView: view(values.bufferView) }
      } : undefined };
    };
    const attrs = (value: unknown) => Object.fromEntries(Object.entries(object(value)).map(([key, id]) => [key, accessor(id)]));
    const nodes = records(data.nodes).map(({ extras, ...node }) => node);
    if (dimension === 'Texture') return {
      images: records(data.images).map(i => ({ ...i, bufferView: view(i.bufferView) })),
      materials: data.materials, textures: data.textures, samplers: data.samplers
    };
    if (dimension === 'Animation compatibility') return {
      nodes, skins: records(data.skins).map(s => ({ ...s, inverseBindMatrices: accessor(s.inverseBindMatrices) })),
      animations: records(data.animations).map(a => ({ ...a,
        samplers: records(a.samplers).map(s => ({ ...s, input: accessor(s.input), output: accessor(s.output) })) }))
    };
    const meshes = records(data.meshes).map(mesh => ({
      weights: mesh.weights,
      primitives: records(mesh.primitives).map(p => {
        const draco = object(object(p.extensions).KHR_draco_mesh_compression);
        return { mode: p.mode, indices: accessor(p.indices), attributes: attrs(p.attributes), targets: array(p.targets).map(attrs),
          draco: draco.bufferView === undefined ? undefined : { attributes: draco.attributes, data: view(draco.bufferView) } };
      })
    }));
    return { nodes, meshes, skins: records(data.skins).map(s => ({ ...s, inverseBindMatrices: accessor(s.inverseBindMatrices) })) };
  } catch { return hash(blob); }
}

export function revisions(read: (path: string) => string | undefined) {
  const cache = new Map<string, string>();
  const assets = new Map<string, unknown>();
  function media(path: string, dimension: ReviewDimension) {
    const key = path + '\n' + dimension;
    if (assets.has(key)) return assets.get(key);
    const file = read(path);
    let result: unknown = null;
    if (file) try {
      const blob = readFileSync(file);
      result = path.endsWith('.glb') && ['Geometry', 'Texture', 'Fitting', 'Animation compatibility'].includes(dimension) ?
        glbScope(blob, dimension) : hash(blob);
    } catch { /* A missing file participates as unavailable. */ }
    assets.set(key, result);
    return result;
  }
  return (entity: Detail, dimension: ReviewDimension = 'Entity') => {
    const key = entity.key + '\n' + dimension;
    const previous = cache.get(key);
    if (previous) return previous;
    const sources = entity.type === 'Document' ? entity.sources.map(source => {
      const file = read(source.path);
      if (!file) return null;
      const text = readFileSync(file, 'utf8').replace(/\r\n/g, '\n');
      return source.from ? text.split('\n').slice(source.from - 1, source.to).join('\n') : text;
    }) : [];
    const modelData = () => entity.models?.map(model => [model.path, media(model.path, dimension)]);
    const imageData = () => entity.image ? [entity.image.path, media(entity.image.path, dimension)] : undefined;
    const relationData = (links: Detail['links']) => links.map(l => [l.key, l.label]).sort(([a, b], [c, d]) => a.localeCompare(c) || b.localeCompare(d));
    const audit = Object.entries(entity.fields).filter(([name]) => name.endsWith(' audit')).map(([name, value]) => {
      const item = object(value);
      return [name, item.anchors, item.size];
    });
    const specific = {
      Entity: [entity.fields, entity.status, entity.name, relationData(entity.links), sources, modelData, imageData],
      Design: [entity.fields.sheet, entity.fields.position, entity.fields.name, entity.status?.Design, sources, imageData],
      Geometry: [modelData],
      Texture: [modelData, ...(entity.category === 'Materials' || entity.type === 'Texture' ? [entity.fields, imageData] : [])],
      Fitting: [entity.status?.Fitting, audit, modelData],
      'Animation compatibility': [entity.status?.['Animation compatibility'], modelData],
      'Runtime integration': [entity.status?.['Runtime integration'], relationData([...entity.links, ...entity.incoming].filter(l => l.label === 'Runtime model'))]
    }[dimension];
    const fingerprint = hash(canonical(specific.map(value => typeof value === 'function' ? value() : value)));
    cache.set(key, fingerprint);
    return fingerprint;
  };
}
