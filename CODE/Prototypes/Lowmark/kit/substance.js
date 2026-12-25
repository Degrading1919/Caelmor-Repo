// Optional Substance-derived finish tiles. tools/substance_stylize.py bakes small,
// painted, near-neutral tiles into kit/substance/ from Substance texture sets. The
// folder is git-ignored (Adobe's asset terms bar making the sources or tiles
// separately downloadable, and the repository is public), so a checkout without
// it keeps the canvas finishes. Trial only: off unless the page has ?subst=1, so
// reviews, tests and the deployed build are unchanged.
import * as T from 'three';

// manifest key -> finishes() material keys
const USE = {fieldstone: ['stone'], lime: ['lime'], oak: ['oak'], tar: ['tar'], thatch: ['thatch'], straw: ['straw']};

export async function substanceFinishes(M) {
 if (new URLSearchParams(location.search).get('subst') !== '1') return;
 const base = new URL('./substance/', import.meta.url);
 let manifest;
 try {const r = await fetch(new URL('manifest.json', base)); if (!r.ok) return; manifest = await r.json()} catch {return}
 const loader = new T.TextureLoader(), swaps = [];
 await Promise.all(Object.keys(manifest).filter(k => USE[k]).map(k => loader.loadAsync(new URL(k + '.png', base).href).then(t => {
  t.wrapS = t.wrapT = T.RepeatWrapping; t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; t.name = 'substance/' + k;
  for (const m of USE[k]) if (M[m]) {swaps.push([M[m], M[m].map, t]); M[m].map = t; M[m].needsUpdate = true}
 }).catch(() => {})));
 // Review tools: which tiles loaded, and a same-frame before/after switch.
 window.substanceTiles = Object.keys(manifest).filter(k => USE[k]);
 window.substanceShow = on => {for (const [m, canvas, tile] of swaps) {m.map = on ? tile : canvas; m.needsUpdate = true}};
}
