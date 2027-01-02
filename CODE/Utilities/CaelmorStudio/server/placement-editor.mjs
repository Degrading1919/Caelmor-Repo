import * as T from 'three';
import { TransformControls } from 'three/addons/controls/TransformControls.js';
import { H, bank, far } from './whisperflow/land.js';
import { library, placement, makeInstance, setTransform } from './placement-geometry.mjs';

const special = placement.original.id;
const clone = value => structuredClone(value);
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const num = n => Number(n.toFixed(3));
const angle = n => num(((n + 180) % 360 + 360) % 360 - 180);
const get = id => document.getElementById(id);
const api = async (suffix = '', body) => {
  const r = await fetch('/api/world-placement' + suffix, body && { method: 'POST',
    headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const result = await r.json();
  if (!r.ok) throw Error(result.error);
  return result;
};
const send = event => parent.postMessage(event, location.origin);
const prefsKey = 'caelmor.studio.placeable-assets';
function preference() { try { return JSON.parse(localStorage.getItem(prefsKey) || '{}'); } catch { return {}; } }

export function setupEditor({ atlas, view, mount, scene, panel, camera, control, ray, landing, invalidate }) {
  const wrap = document.createElement('div');
  wrap.className = 'placement-tools';
  wrap.innerHTML = `
  <div class="edit-strip" aria-label="World placement tools">
    <button id="move" aria-pressed="true">Move · G</button><button id="rotate" aria-pressed="false">Yaw · R</button>
    <button id="focus">Focus · F</button><button id="undo">Undo</button><button id="redo">Redo</button>
    <button id="cancel">Cancel · Esc</button>
    <label><input id="terrain-snap" type="checkbox" checked> Terrain</label>
    <label><input id="surface-snap" type="checkbox"> Deck surfaces</label>
    <label><input id="grid-snap" type="checkbox"> Grid</label>
    <label>Grid m <input id="grid-size" aria-label="Grid metres" type="number" min=".1" max="20" step=".1" value="1"></label>
    <label>Yaw step <select id="yaw-snap" aria-label="Rotation increment"><option value="0">Free</option><option value="5">5°</option><option value="15" selected>15°</option><option value="45">45°</option><option value="90">90°</option></select></label>
  </div>
  <aside id="asset-browser">
    <h2>Placeable assets</h2>
    <input id="asset-search" aria-label="Search placeable assets" placeholder="Search props…">
    <select id="asset-filter" aria-label="Asset category"></select>
    <div id="asset-grid"></div>
    <label class="repeat"><input id="repeat" type="checkbox"> Repeat placement</label>
    <small>Move cursor across the ground. Q / E turns the preview.</small>
  </aside>
  <aside id="placement-inspector">
    <h2>Placement</h2><label>Instance <select id="instance" aria-label="Select instance"></select></label>
    <div id="identity"></div>
    <div class="transform-fields">
      <label>X m <input id="tx" aria-label="Placement X" type="number" step=".1"></label>
      <label>Z m <input id="tz" aria-label="Placement Z" type="number" step=".1"></label>
      <label>Height m <input id="to" aria-label="Height above terrain" type="number" step=".05"></label>
      <label>Yaw ° <input id="ty" aria-label="Placement yaw" type="number" step="1"></label>
    </div>
    <div class="edit-actions"><button id="numeric">Set transform</button><button id="lock">Lock</button>
      <button id="duplicate">Duplicate</button><button id="delete">Delete draft asset</button><button id="original">Restore original placement</button></div>
    <h3>Before and proposed</h3><div id="comparison"></div><div id="diagnostics"></div>
    <button id="save-draft">Save placement draft</button><button id="review-fixture">Review isolated apply</button>
    <div id="fixture-actions" hidden>
      <div id="batch-preview"></div><p>Apply rebuilds the isolated fixture. The repository layout stays read-only.</p>
      <label><input type="checkbox" id="confirm-fixture"> Confirm isolated operation</label>
      <button id="apply-fixture">Apply &amp; rebuild fixture</button><button id="restore-fixture">Restore fixture baseline</button>
      <button id="view-fixture">Open rebuilt fixture</button>
    </div>
    <details id="placement-map-wrap" open><summary>2D Atlas comparison</summary><svg id="placement-map" viewBox="0 0 240 126" aria-label="Placement preview map"></svg></details>
    <p id="edit-status" role="status"></p>
  </aside>`;
  document.body.insertBefore(wrap, view.parentElement);
  const browser = get('asset-browser'), inspector = get('placement-inspector'), strip = wrap.querySelector('.edit-strip');
  view.parentElement.before(strip);
  view.parentElement.classList.add('editing-view');
  view.parentElement.append(browser, inspector);
  wrap.remove();
  document.body.classList.add('placement-active');
  const catalog = new Map(placement.assets.map(asset => [asset.id, asset]));
  const info = preference();
  let favorites = new Set(info.favorites || []), recent = info.recent || [];
  const images = makeThumbnails();
  let rows = clone(placement.state.placements), selected = new Set([special]);
  let session = placement, fixture, tool = 'translate', pendingAsset, pendingYaw = 0, preview, busy = false;
  let saved = JSON.stringify(rows), undo = [], redo = [], beforeDrag, mouseDown, worldY = 0;
  let maskPixels;
  const groups = new Map(), boxes = [], ghosts = [], pivot = new T.Object3D();
  for (const row of rows) {
    const existing = panel.getObjectByName(row.id);
    if (existing) groups.set(row.id, existing);
  }
  const terrain = landing.floors[0];
  if (atlas.mask) {
    const img = new Image();
    img.onload = () => {
      const canvas = document.createElement('canvas');
      canvas.width = img.width; canvas.height = img.height;
      const context = canvas.getContext('2d'); context.drawImage(img, 0, 0);
      maskPixels = context.getImageData(0, 0, img.width, img.height).data;
      refreshInspector();
    };
    img.src = '/api/atlas/mask';
  }
  scene.add(pivot);
  const gizmo = new TransformControls(camera, mount.querySelector('canvas'));
  gizmo.setSize(.8);
  scene.add(gizmo.getHelper());
  gizmo.addEventListener('change', invalidate);
  gizmo.addEventListener('dragging-changed', e => {
    control.enabled = !e.value;
    if (e.value) {
      beforeDrag = { rows: clone(rows), origin: pivot.position.clone(), yaw: pivot.rotation.y };
      worldY = pivot.position.y;
    } else if (beforeDrag) {
      const start = beforeDrag.rows;
      beforeDrag = undefined;
      if (!same(start, rows)) remember(start);
      sync();
    }
  });
  gizmo.addEventListener('objectChange', () => {
    if (!beforeDrag) return;
    const destination = pivot.position, start = beforeDrag.origin;
    const deltaYaw = pivot.rotation.y - beforeDrag.yaw, cos = Math.cos(deltaYaw), sin = Math.sin(deltaYaw);
    rows = beforeDrag.rows.map(row => {
      if (!selected.has(row.id) || row.locked) return row;
      const t = row.transform, dx = t.x - start.x, dz = t.z - start.z;
      const x = num(destination.x + dx * cos + dz * sin), z = num(destination.z - dx * sin + dz * cos);
      const offset = get('terrain-snap').checked ? t.offset :
        H(t.x, t.z) + t.offset + (destination.y - worldY) - H(x, z);
      return { ...row, transform: { x, z, offset: num(offset), yaw: angle(t.yaw + deltaYaw * 180 / Math.PI) } };
    });
    paint(); refreshInspector();
  });

  function setStatus(text) { get('edit-status').textContent = text; }
  function remember(value) { undo.push(clone(value)); undo = undo.slice(-45); redo = []; }
  function change(next) { if (!same(next, rows)) { remember(rows); rows = next; } sync(); }
  function timeTravel(back) {
    const from = back ? undo : redo, to = back ? redo : undo;
    if (!from.length) return;
    cancel(false); to.push(clone(rows)); rows = from.pop(); sync();
  }
  function highlight(group, color) {
    const box = new T.BoxHelper(group, color);
    box.material.depthTest = false; box.renderOrder = 20; scene.add(box); boxes.push(box);
  }
  function ghostOf(asset, transform, color) {
    const group = makeInstance(asset), mat = new T.MeshBasicMaterial({ color, transparent: true, opacity: .27, depthWrite: false, wireframe: false });
    group.traverse(mesh => { if (mesh.isMesh) { mesh.material = mat; mesh.castShadow = false; mesh.receiveShadow = false; } });
    group.userData.previewMaterial = mat; setTransform(group, transform); scene.add(group);
    return group;
  }
  function releaseGhost(group) { group?.removeFromParent(); group?.userData.previewMaterial?.dispose(); }
  function paint() {
    for (const [id, group] of groups) if (!rows.some(row => row.id === id)) { group.removeFromParent(); groups.delete(id); }
    for (const box of boxes.splice(0)) { box.removeFromParent(); box.geometry.dispose(); box.material.dispose(); }
    for (const ghost of ghosts.splice(0)) releaseGhost(ghost);
    for (const row of rows) {
      if (!groups.has(row.id)) {
        const group = makeInstance(row.asset); group.name = row.id;
        group.userData.studioPlacement = row.id; groups.set(row.id, group); panel.add(group);
      }
      const group = groups.get(row.id); setTransform(group, row.transform);
      if (selected.has(row.id)) {
        highlight(group, row.locked ? 0x99acbb : 0xf9cc78);
        if (row.id === special && !same(row.transform, placement.original.transform)) {
          ghosts.push(ghostOf(row.asset, placement.original.transform, 0x69ced7));
        }
      }
    }
    invalidate();
  }
  function snapSettings() {
    const yaw = Number(get('yaw-snap').value);
    gizmo.setMode(tool);
    gizmo.showX = tool === 'translate'; gizmo.showZ = tool === 'translate';
    gizmo.showY = tool === 'rotate' || !get('terrain-snap').checked;
    gizmo.setTranslationSnap(get('grid-snap').checked ? Math.min(20, Math.max(.1, Number(get('grid-size').value) || 1)) : null);
    gizmo.setRotationSnap(yaw ? yaw * Math.PI / 180 : null);
    get('move').setAttribute('aria-pressed', String(tool === 'translate'));
    get('rotate').setAttribute('aria-pressed', String(tool === 'rotate'));
  }
  function refreshGizmo() {
    gizmo.detach();
    const active = rows.filter(row => selected.has(row.id) && !row.locked);
    if (active.length && !pendingAsset) {
      pivot.position.set(0, 0, 0);
      for (const row of active) pivot.position.add(groups.get(row.id).position);
      pivot.position.divideScalar(active.length);
      pivot.rotation.set(0, 0, 0);
      gizmo.attach(pivot);
    }
    snapSettings(); invalidate();
  }
  function sync() {
    for (const id of selected) if (!rows.some(row => row.id === id)) selected.delete(id);
    paint(); refreshGizmo(); refreshInspector();
  }
  function choose(id, multi = false) {
    if (!multi) selected = new Set([id]);
    else if (selected.has(id)) selected.delete(id);
    else selected.add(id);
    sync();
  }
  function focus() {
    const group = groups.get([...selected][0]);
    if (!group) return;
    const at = group.position.clone(); at.y += .4;
    const offset = new T.Vector3(-3.8, 3.15, 4.8);
    control.target.copy(at); camera.position.copy(at).add(offset); control.update(); invalidate();
  }
  function rotatePreview(delta) {
    const step = Number(get('yaw-snap').value) || 15;
    pendingYaw = angle(pendingYaw + delta * step);
    if (preview) { preview.rotation.y = pendingYaw * Math.PI / 180; invalidate(); }
  }
  function cancel(redraw = true) {
    if (beforeDrag) { rows = beforeDrag.rows; beforeDrag = undefined; gizmo.reset(); control.enabled = true; }
    pendingAsset = undefined; releaseGhost(preview); preview = undefined;
    if (redraw) sync();
  }
  function addAsset(asset, transform) {
    const row = { id: 'draft:whisperflow:' + crypto.randomUUID(), asset, transform, locked: false };
    selected = new Set([row.id]);
    recent = [asset, ...recent.filter(id => id !== asset)].slice(0, 8);
    savePrefs(); renderAssets();
    change([...rows, row]);
  }
  function setRay(e) {
    const rect = mount.getBoundingClientRect();
    ray.setFromCamera({ x: 2 * (e.clientX - rect.left) / rect.width - 1,
      y: 1 - 2 * (e.clientY - rect.top) / rect.height }, camera);
  }
  function groundHit(e) {
    setRay(e);
    const hit = ray.intersectObjects(get('surface-snap').checked ? landing.floors : [terrain])[0];
    if (!hit) return;
    const snap = gizmo.translationSnap;
    const round = n => num(snap ? Math.round(n / snap) * snap : n);
    const x = round(hit.point.x), z = round(hit.point.z);
    return { x, z, offset: get('surface-snap').checked && hit.object !== terrain ? num(hit.point.y - H(x, z)) : 0, yaw: pendingYaw };
  }
  const canvas = mount.querySelector('canvas');
  canvas.tabIndex = 0;
  let justDragged = false;
  gizmo.addEventListener('mouseUp', () => { justDragged = true; });
  canvas.addEventListener('pointerdown', e => { justDragged = false; mouseDown = [e.clientX, e.clientY]; });
  canvas.addEventListener('pointermove', e => {
    if (!preview || e.buttons) return;
    const t = groundHit(e);
    preview.visible = !!t;
    if (t) setTransform(preview, t);
    invalidate();
  });
  canvas.addEventListener('pointerup', e => {
    if (!mouseDown || e.button !== 0 || justDragged || gizmo.dragging ||
      Math.hypot(e.clientX - mouseDown[0], e.clientY - mouseDown[1]) > 5) return;
    if (pendingAsset) {
      const t = groundHit(e);
      if (t && t.x >= -52 && t.x <= 52 && t.z >= -59 && t.z <= 6) {
        addAsset(pendingAsset, t);
        if (!get('repeat').checked) cancel();
      }
      return;
    }
    setRay(e);
    const hit = ray.intersectObjects([...groups.values()], true)[0];
    let object = hit?.object;
    while (object && !object.userData.studioPlacement) object = object.parent;
    if (object) choose(object.userData.studioPlacement, e.shiftKey);
  });
  function shortcut(e) {
    if (e.target instanceof HTMLElement && ['INPUT', 'SELECT', 'TEXTAREA', 'BUTTON'].includes(e.target.tagName)) return;
    const key = e.key.toLowerCase();
    if (key === 'escape') cancel();
    else if (key === 'g' || key === 'r') { tool = key === 'g' ? 'translate' : 'rotate'; refreshGizmo(); }
    else if (key === 'f') focus();
    else if ((key === 'q' || key === 'e') && pendingAsset) rotatePreview(key === 'q' ? -1 : 1);
    else if ((e.ctrlKey || e.metaKey) && ['z', 'y'].includes(key)) timeTravel(key === 'z' && !e.shiftKey);
    else return;
    e.preventDefault();
  }
  document.addEventListener('keydown', shortcut);
  for (const id of ['grid-snap', 'grid-size', 'yaw-snap', 'terrain-snap']) get(id).onchange = snapSettings;
  get('move').onclick = () => { tool = 'translate'; refreshGizmo(); };
  get('rotate').onclick = () => { tool = 'rotate'; refreshGizmo(); };
  get('focus').onclick = focus;
  get('undo').onclick = () => timeTravel(true);
  get('redo').onclick = () => timeTravel(false);
  get('cancel').onclick = () => cancel();
  get('instance').onchange = e => choose(e.target.value);
  get('lock').onclick = () => change(rows.map(row => selected.has(row.id) ? { ...row, locked: !row.locked } : row));
  get('original').onclick = () => change(rows.map(row => row.id === special && !row.locked ?
    { ...row, transform: clone(placement.original.transform) } : row));
  get('delete').onclick = () => change(rows.filter(row => row.id === special || row.locked || !selected.has(row.id)));
  get('duplicate').onclick = () => {
    const row = rows.find(row => selected.has(row.id) && !row.locked);
    if (row) addAsset(row.asset, { ...row.transform, x: Math.min(52, row.transform.x + 1) });
  };
  get('numeric').onclick = () => {
    const row = rows.find(row => selected.has(row.id) && !row.locked);
    if (!row) return;
    const fields = ['tx', 'tz', 'to', 'ty'].map(id => get(id).valueAsNumber);
    if (!fields.every(Number.isFinite)) { setStatus('Enter finite X, Z, height and yaw values.'); return; }
    const [x, z, offset, yaw] = fields;
    change(rows.map(p => p.id === row.id ? { ...p, transform: { x, z, offset, yaw: angle(yaw) } } : p));
  };
  function makeThumbnails() {
    const thumbnails = new Map();
    try {
      const renderer = new T.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
      renderer.setSize(112, 74); renderer.setClearColor(0x363128);
      const stage = new T.Scene(), cam = new T.PerspectiveCamera(35, 112 / 74, .01, 30);
      stage.add(new T.HemisphereLight(0xffe4ba, 0x94a3ac, 2.1));
      const light = new T.DirectionalLight(0xffe3b5, 2.6); light.position.set(2, 4, 3); stage.add(light);
      for (const asset of placement.assets) {
        const prop = makeInstance(asset.id);
        const box = new T.Box3().setFromObject(prop), center = box.getCenter(new T.Vector3()), size = box.getSize(new T.Vector3());
        const distance = Math.max(size.x, size.y, size.z) * 2.5;
        cam.far = Math.max(30, distance * 3);
        cam.updateProjectionMatrix();
        cam.position.copy(center).add(new T.Vector3(.9, .63, .88).multiplyScalar(distance)); cam.lookAt(center);
        stage.add(prop); renderer.render(stage, cam); stage.remove(prop);
        thumbnails.set(asset.id, { uri: renderer.domElement.toDataURL(), size: size.toArray().map(num) });
      }
      renderer.dispose(); renderer.forceContextLoss();
    } catch { /* Metadata stays available if the second WebGL context is unavailable. */ }
    return thumbnails;
  }
  function savePrefs() {
    try { localStorage.setItem(prefsKey, JSON.stringify({ favorites: [...favorites], recent })); } catch { /* Optional display settings. */ }
  }
  function renderAssets() {
    const filter = get('asset-filter').value, search = get('asset-search').value.toLowerCase().trim();
    const list = placement.assets.filter(asset => (!search || [asset.name, asset.id, asset.category].some(t => t.toLowerCase().includes(search))) &&
      (filter === 'All assets' || filter === asset.category || filter === 'Favorites' && favorites.has(asset.id) ||
        filter === 'Recently used' && recent.includes(asset.id)));
    const grid = get('asset-grid');
    grid.replaceChildren();
    for (const asset of list) {
      const tile = document.createElement('div'); tile.className = 'placeable-tile';
      const add = document.createElement('button'); add.type = 'button'; add.setAttribute('aria-label', 'Place ' + asset.name);
      const image = images.get(asset.id);
      if (image) { const thumb = new Image(); thumb.src = image.uri; thumb.alt = ''; add.append(thumb); }
      const name = document.createElement('strong'); name.textContent = asset.name; add.append(name);
      const dims = document.createElement('small'); dims.textContent = (image?.size || asset.size).join(' × ') + ' m'; add.append(dims);
      add.title = asset.source + ' | ' + (asset.requirement || 'Dry terrain or compatible deck. Decorative only.');
      add.onclick = () => {
        cancel(false); pendingAsset = asset.id; pendingYaw = 0;
        preview = ghostOf(asset.id, { x: 0, z: 0, offset: 0, yaw: 0 }, 0xc4d6a9); preview.visible = false;
        setStatus('Placing ' + asset.name + '. Click the terrain or press Esc to cancel.'); sync();
      };
      const mark = document.createElement('button'); mark.className = 'placeable-star'; mark.type = 'button';
      mark.setAttribute('aria-label', 'Favorite ' + asset.name); mark.textContent = favorites.has(asset.id) ? '★' : '☆';
      mark.onclick = () => { if (favorites.has(asset.id)) favorites.delete(asset.id); else favorites.add(asset.id); savePrefs(); renderAssets(); };
      const provenance = document.createElement('button'); provenance.type = 'button'; provenance.className = 'placeable-source';
      provenance.setAttribute('aria-label', 'Catalogue for ' + asset.name); provenance.textContent = 'Source';
      provenance.onclick = () => send({ type: 'atlas-placement-catalogue', id: asset.id });
      tile.append(add, mark, provenance); grid.append(tile);
    }
    if (!list.length) { const empty = document.createElement('p'); empty.textContent = 'No matching prop definitions.'; grid.append(empty); }
  }

  function diagnostics() {
    const result = [];
    const add = (row, msg) => result.push(catalog.get(row.asset).name + ' · ' + msg);
    for (const row of rows) {
      if (row.id === special && same(row.transform, placement.original.transform)) continue;
      const { x, z, offset } = row.transform;
      const object = groups.get(row.id), area = new T.Box3().setFromObject(object);
      if (x < -52 || x > 52 || z < -59 || z > 6) add(row, 'Error. Outside the editable Landing area.');
      if (offset > .12) add(row, 'Warning. Raised above the terrain anchor.');
      if (offset < -.06) add(row, 'Warning. Terrain penetration is possible.');
      const positions = [[x, z], [area.min.x, area.min.z], [area.max.x, area.max.z], [area.max.x, area.min.z], [area.min.x, area.max.z]];
      if (positions.some(([a, b]) => b > bank(a) && b < far(a) && area.min.y < .1)) add(row, 'Warning. Visual bounds may intersect river water.');
      for (const feature of atlas.objects.filter(o => o.location === 'whisperflow' && o.world)) {
        const [px, pz] = feature.runtime || feature.world;
        if (feature.layer === 'Buildings' && feature.points) {
          const local = feature.points.map(([e, n]) => [(e - 2342 + n - 282) * Math.SQRT1_2, (e - 2342 - n + 282) * Math.SQRT1_2]);
          const xs = local.map(p => p[0]), zs = local.map(p => p[1]);
          if (area.max.x >= Math.min(...xs) && area.min.x <= Math.max(...xs) &&
            area.max.z >= Math.min(...zs) && area.min.z <= Math.max(...zs)) add(row, 'Warning. Approximate visual overlap with ' + feature.name + '.');
        } else if (['Characters', 'Interactions', 'Resources'].includes(feature.layer) && Math.hypot(x - px, z - pz) < 1.2) {
          add(row, 'Warning. Near the ' + feature.name + ' anchor. Review approach clearance.');
        }
      }
      if (maskPixels && atlas.mask) {
        const { cols, rows: count, origin, cell } = atlas.mask, c = Math.floor((x - origin[0]) / cell), r = Math.floor((z - origin[1]) / cell);
        if (c >= 0 && c < cols && r >= 0 && r < count && maskPixels[(r * cols + c) * 4 + 3]) add(row, 'Warning. Over the baked walk mask. Draft art does not change host collision.');
      }
      if (rows.some(other => other !== row && Math.hypot(x - other.transform.x, z - other.transform.z) < .35)) {
        add(row, 'Warning. Very close to another decorative pivot.');
      }
    }
    return result;
  }
  function mapPlot() {
    const svg = get('placement-map'), ns = 'http://www.w3.org/2000/svg';
    svg.replaceChildren();
    const raw = ([x, z]) => [2342 + (x + z) * Math.SQRT1_2, 282 + (x - z) * Math.SQRT1_2];
    const local = ([e, n]) => [120 + (e - 2324) * 1.6, 63 - (n - 286) * 1.6];
    function element(tag, attributes) {
      const node = document.createElementNS(ns, tag);
      for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
      svg.append(node); return node;
    }
    for (const o of atlas.objects.filter(o => o.location === 'whisperflow' && o.points && ['Buildings', 'Routes'].includes(o.layer))) {
      element(o.geometry === 'polygon' ? 'polygon' : 'polyline', { points: o.points.map(p => local(p).join(',')).join(' '),
        fill: o.geometry === 'polygon' ? '#695c44' : 'none', stroke: '#a89466', 'stroke-width': '1' });
    }
    const original = placement.original.transform, [sx, sy] = local(raw([original.x, original.z]));
    element('circle', { cx: sx, cy: sy, r: 4, fill: 'none', stroke: '#82d6df', 'stroke-width': 1.4 });
    for (const row of rows) {
      const { x, z } = row.transform, [cx, cy] = local(raw([x, z]));
      if (row.id === special) element('line', { x1: sx, y1: sy, x2: cx, y2: cy, stroke: '#e6c181', 'stroke-dasharray': '3 2' });
      const marker = element('circle', { cx, cy, r: selected.has(row.id) ? 4.5 : 2.7,
        fill: row.id === special ? '#f7db9e' : '#a9cda5', 'data-instance': row.id });
      marker.addEventListener('click', e => choose(row.id, e.shiftKey));
    }
  }
  function refreshInspector() {
    const active = rows.filter(row => selected.has(row.id)), first = active[0];
    const picker = get('instance');
    picker.replaceChildren(new Option('Select an instance', ''), ...rows.map(row => new Option(catalog.get(row.asset).name + ' · ' +
      (row.id === special ? 'original' : row.id.slice(-6)), row.id)));
    picker.value = first?.id || '';
    const id = get('identity');
    id.textContent = first ? first.id + (active.length > 1 ? ' · ' + active.length + ' selected' : '') : 'Click a prop or use the instance picker.';
    for (const [i, field] of ['tx', 'tz', 'to', 'ty'].entries()) {
      get(field).value = first ? num(Object.values(first.transform)[i]) : '';
      get(field).disabled = !first || first.locked || active.length !== 1;
    }
    get('numeric').disabled = !first || first.locked || active.length !== 1;
    get('delete').disabled = !active.some(row => row.id !== special && !row.locked);
    get('duplicate').disabled = !active.some(row => !row.locked);
    get('lock').disabled = !first;
    get('lock').textContent = active.every(row => row.locked) ? 'Unlock' : 'Lock';
    get('original').disabled = !active.some(row => row.id === special && !row.locked);
    get('undo').disabled = !undo.length;
    get('redo').disabled = !redo.length;
    const fmt = t => [t.x, t.z, t.offset].map(n => n.toFixed(2)).join(' / ') + ' m · ' + t.yaw.toFixed(1) + '°';
    const data = get('comparison');
    const original = rows.find(row => row.id === special);
    data.textContent = first?.id === special ?
      'Original ' + fmt(placement.original.transform) + '\nProposed ' + fmt(original.transform) :
      first ? 'New instance · ' + fmt(first.transform) : '';
    const findings = diagnostics();
    const box = get('diagnostics');
    box.textContent = findings.slice(0, 7).join('\n');
    box.hidden = !findings.length;
    get('save-draft').disabled = busy || JSON.stringify(rows) === saved || session.sourceChanged;
    get('review-fixture').disabled = busy || session.sourceChanged;
    mapPlot();
  }
  async function runOperation(action) {
    if (busy) return;
    busy = true; refreshInspector();
    try { await action(); }
    catch (err) { setStatus(err.message); }
    finally { busy = false; refreshInspector(); }
  }
  const operation = (name, fields) => api('', { operation: name, revision: session.revision, sourceRevision: session.state.sourceRevision, ...fields });
  async function save() {
    if (JSON.stringify(rows) === saved) return;
    session = await operation('save', { placements: rows });
    saved = JSON.stringify(session.state.placements);
    send({ type: 'atlas-placement-saved', placements: session.state.placements });
  }
  get('save-draft').onclick = () => runOperation(async () => { await save(); setStatus('Draft saved locally.'); });
  get('review-fixture').onclick = () => runOperation(async () => {
    await save(); fixture = await api('/fixture');
    get('batch-preview').replaceChildren(...rows.map(row => {
      const t = row.transform, before = fixture.state.placements.find(p => p.id === row.id);
      const value = document.createElement('p');
      value.textContent = catalog.get(row.asset).name + ' · ' + (before ? [before.transform.x, before.transform.z, before.transform.yaw.toFixed(1)].join(' / ') : 'New') +
        ' → ' + [t.x, t.z, t.yaw.toFixed(1)].join(' / ');
      return value;
    }));
    get('fixture-actions').hidden = false; get('confirm-fixture').checked = false;
    setStatus('Review the original and proposed transforms before applying to the isolated fixture.');
  });
  async function apply(name) {
    if (!get('confirm-fixture').checked) { setStatus('Confirm the isolated operation first.'); return; }
    await save();
    session = await operation(name, { confirm: true, fixtureRevision: fixture.fileRevision });
    fixture = await api('/fixture'); get('confirm-fixture').checked = false;
    setStatus(name === 'apply' ? 'Isolated fixture rebuilt from validated placement source.' : 'Isolated fixture restored to the original placement.');
    send({ type: 'atlas-placement-fixture' });
  }
  get('apply-fixture').onclick = () => runOperation(() => apply('apply'));
  get('restore-fixture').onclick = () => runOperation(() => apply('restore'));
  get('view-fixture').onclick = () => send({ type: 'atlas-placement-fixture' });
  get('asset-filter').replaceChildren(...['All assets', 'Favorites', 'Recently used',
    ...new Set(placement.assets.map(asset => asset.category))].map(value => new Option(value)));
  get('asset-filter').onchange = renderAssets;
  get('asset-search').oninput = renderAssets;
  renderAssets(); sync(); focus();
  if (session.sourceChanged) setStatus('Original source changed. The local draft is preserved pending adapter review.');
  else setStatus('Shift-click to select several props. Changes remain local.');
}
