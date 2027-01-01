// Experimental carrier for original Lowmark frame semantics. Each ordered
// connection owns its previous view. The game still sees the original fields.
const plainObject = x => x !== null && typeof x === 'object' && !Array.isArray(x);
const sameKeys = (a, b) => a.length === b.length && a.every((k, i) => k === b[i]);
const keysById = a => {
 const ids = a.map(v => v?.id);
 return ids.every(v => typeof v === 'string' && v.length) && new Set(ids).size === a.length ? ids : null;
};

export function patch(before, after) {
 if (before === after) return null;
 if (Array.isArray(before) && Array.isArray(after)) {
  const a = keysById(before), b = keysById(after);
  if (a && b && !sameKeys(a, b)) {
   const old = new Map(a.map((key, i) => [key, before[i]]));
   const changes = [];
   for (let i = 0; i < after.length; i++) {
    const delta = patch(old.get(b[i]), after[i]);
    if (delta) changes.push([i, delta]);
   }
   return [2, b, changes];
  }
  if (before.length !== after.length) return [0, after];
  const changes = [];
  for (let i = 0; i < after.length; i++) {
   const delta = patch(before[i], after[i]);
   if (delta) changes.push([i, delta]);
  }
  return changes.length ? [1, changes] : null;
 }
 if (plainObject(before) && plainObject(after)) {
  const list = Object.keys(after);
  if (!sameKeys(Object.keys(before), list)) return [0, after];
  const changes = [];
  for (const key of list) {
   const delta = patch(before[key], after[key]);
   if (delta) changes.push([key, delta]);
  }
  return changes.length ? [1, changes] : null;
 }
 return [0, after];
}

export function restore(before, delta) {
 if (delta === null) return before;
 if (delta[0] === 0) return delta[1];
 if (delta[0] === 2) {
  const prev = new Map(before.map(v => [v.id, v]));
  const changes = new Map(delta[2]);
  return delta[1].map((id, i) => changes.has(i) ? restore(prev.get(id), changes.get(i)) : prev.get(id));
 }
 if (delta[0] !== 1) throw new Error('Unknown view operation');
 const next = Array.isArray(before) ? [...before] : {...before};
 for (const [key, value] of delta[1]) {
  if (!Object.hasOwn(next, key)) throw new Error('View operation references an unknown field');
  next[key] = restore(before[key], value);
 }
 return next;
}

// Full frames bound history and recover state when a fresh socket is opened.
// A delta is sent only when its UTF-8 payload is smaller than the full frame.
export function encoder({knownCatalogue = null, authorityCatalogue = null, size = s => s.length} = {}) {
 let previous, revision = 0, carried = 0;
 return (text, json) => {
  const frame = json ?? JSON.parse(text);
  if (frame.cat && knownCatalogue && authorityCatalogue?.hash === knownCatalogue && text === authorityCatalogue.text) {
   return {kind: 'catalogue', text: JSON.stringify(['c', knownCatalogue])};
  }
  if (frame.vi) previous=frame.vi;
  if (frame.vd) {
   if(!previous)throw Error('Missing full field view');
   const changes={};
   for(const [name,value] of Object.entries(frame.vd)) changes[name]=patch(previous[name],value);
   previous={...previous,...frame.vd};
   const {vd,...events}=frame;
   const candidate=JSON.stringify(['fields',events,changes]);
   if(size(candidate)<size(text))return {kind:'view',text:candidate};
  }
  if (typeof frame.v !== 'string') return {kind: 'raw', text};
  const body = JSON.parse(frame.v);
  const base = revision++;
  let result = {kind: 'raw', text};
  if (previous !== undefined && carried < 49) {
   const partial = {...frame}; delete partial.v;
   const candidate = JSON.stringify(['v', base, partial, patch(previous, body)]);
   if (size(candidate) < size(text)) result = {kind: 'view', text: candidate};
  }
  previous = body;
  carried = result.kind === 'view' ? carried + 1 : 0;
  return result;
 };
}

export function decoder(catalogue = null) {
 let previous, revision = 0;
 return text => {
  const frame = JSON.parse(text);
  if (Array.isArray(frame)) {
   if (frame[0] === 'c' && catalogue?.hash === frame[1]) return catalogue.frame;
   if(frame[0]==='fields'){
    if(!previous)throw Error('Missing field baseline');
    const vd={};
    for(const [name,delta] of Object.entries(frame[2])) vd[name]=restore(previous[name],delta);
    previous={...previous,...vd};
    return {...frame[1],vd};
   }
   if (frame[0] !== 'v' || frame[1] !== revision++ || previous === undefined) throw new Error('Unexpected carrier state');
   previous = restore(previous, frame[3]);
   return {...frame[2], v: JSON.stringify(previous)};
  }
  if(frame.vi)previous=frame.vi;
  if(frame.vd)previous={...previous,...frame.vd};
  if (typeof frame.v === 'string') {previous = JSON.parse(frame.v); revision++}
  return frame;
 };
}

// A native field message preserves row order and uses a string only for
// an unchanged target. Absence removes a target from the subscription.
export function applyFields(view,frame,stats) {
 if(frame.vi)return frame.vi;
 if(!view || !frame.vd)throw Error('Missing session view');
 const next={...view,...frame.vd};
 if(frame.vd.near) {
  const prior=new Map(view.near.map(item=>[item.id,item]));
  next.near=frame.vd.near.map(item=>{
   if(typeof item!=='string')return item;
   if(!prior.has(item))throw Error('Unknown cached target');
   if(stats)stats.references++;
   return prior.get(item);
  });
 }
 return next;
}

export function semantic(frame) {
 return typeof frame.v === 'string' ? {...frame, v: JSON.parse(frame.v)} : frame;
}

export async function installKnowledge() {
 const response = await fetch('/installed/catalogue.json');
 if (!response.ok) return null;
 const text = await response.text();
 const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
 return {hash: [...new Uint8Array(hash)].map(b => b.toString(16).padStart(2, '0')).join(''), frame: JSON.parse(text)};
}
