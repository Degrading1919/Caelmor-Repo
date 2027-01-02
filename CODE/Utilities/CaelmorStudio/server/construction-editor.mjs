import * as T from 'three';
import { H, bank, far } from './whisperflow/land.js';
import { kinds, defaultFootprint, resize, duplicate, world, rotated, sockets, snap, diagnostics, placementDocument } from './construction-contract.js';
import { prototype, compile, metrics } from './construction-mesh.mjs';

const key = 'caelmor.construction.v1';
const clone = structuredClone;
const rand = () => crypto.randomUUID();
const num = n => Number(n.toFixed(3));
const byId = id => document.getElementById(id);
const initial = [-16, 0, -37];
function load() {
  try {
    const data = JSON.parse(localStorage.getItem(key) || 'null');
    if (data?.version === 1 && Array.isArray(data.assemblies) && Array.isArray(data.templates)) return data;
  } catch { /* A local workspace is optional. */ }
  return { version: 1, assemblies: [], templates: [] };
}
export function construction({ scene, panel, mount, camera, control, ray, landing, invalidate }) {
  const wrapper = mount.parentElement;
  const toolbar = document.createElement('div'); toolbar.className = 'shed-tools';
  toolbar.innerHTML = `
    <button id="shed-focus">Focus selection</button><button id="shed-undo">Undo</button><button id="shed-redo">Redo</button>
    <button id="shed-cancel">Cancel preview</button><label><input id="shed-isolate" type="checkbox"> Isolate assembly</label>
    <label><input id="shed-context" type="checkbox" checked> Settlement context</label><label><input id="shed-sockets" type="checkbox"> Show sockets</label><label><input id="shed-grid" type="checkbox"> 0.25 m grid</label>
    <label><input id="shed-ground" type="checkbox" checked> Terrain</label><label><input id="shed-compiled" type="checkbox"> Instanced preview</label>
    <button id="shed-nav">Compare host navigation</button><button id="shed-export">Export proposal</button>`;
  wrapper.before(toolbar);
  wrapper.classList.add('shed-work');
  const assets = document.createElement('aside'); assets.className = 'shed-assets';
  assets.innerHTML = `<h2>Construction kit</h2><p>Provisional Lowmark components</p><input id="shed-search" aria-label="Search construction kit" placeholder="Find a part…">
   <div id="shed-kit"></div><button id="shed-reference">Open authored shed benchmark</button>`;
  const inspector = document.createElement('aside'); inspector.className = 'shed-inspector';
  inspector.innerHTML = `
    <h2>Assembly</h2><div class="shed-row"><select id="shed-assembly" aria-label="Assembly hierarchy"></select><button id="shed-empty">New empty</button></div>
    <div class="shed-row"><label>Bays <input id="shed-bays" aria-label="Bay count" type="number" min="1" max="6" value="2"></label>
      <label>Bay m <input id="shed-bay" aria-label="Bay width" type="number" step=".1" value="2.8"></label>
      <label>Depth m <input id="shed-depth" aria-label="Shed depth" type="number" step=".1" value="3.6"></label>
      <label>Eaves m <input id="shed-height" aria-label="Eaves height" type="number" step=".1" value="2.4"></label>
      <label>Roof <select id="shed-roof" aria-label="Roofing"><option value="thatch">Thatch</option><option value="boards">Boarded</option></select></label></div>
    <div class="shed-row"><button id="shed-generate">Generate shed</button><button id="shed-resize">Resize shed</button></div>
    <div class="shed-row"><select id="shed-mode" aria-label="Selection mode"><option>Components</option><option>Assembly</option></select>
      <select id="shed-part" aria-label="Select component"></select></div>
    <div class="shed-row"><label>Frame <select id="shed-frame" aria-label="Transform frame"><option>Local</option><option>World</option></select></label>
      <label>X<input id="shed-x" aria-label="Transform X" type="number" step=".05"></label>
      <label>Y<input id="shed-y" aria-label="Transform Y" type="number" step=".05"></label>
      <label>Z<input id="shed-z" aria-label="Transform Z" type="number" step=".05"></label>
      <label>Yaw<input id="shed-yaw" aria-label="Transform yaw" type="number"></label>
      <select id="shed-yaw-step" aria-label="Construction rotation increment"><option value="0">Free yaw</option><option value="15">15°</option><option value="45">45°</option><option value="90">90°</option></select></div>
    <div class="shed-row"><button id="shed-transform">Set transform</button><button id="shed-lock">Lock</button>
      <button id="shed-remove">Remove component</button><button id="shed-duplicate">Duplicate assembly</button></div>
    <details open><summary>Manual part and sockets</summary>
      <div class="shed-row"><select id="shed-kind" aria-label="Manual component kind"></select><button id="shed-replace">Replace selected</button></div>
      <div class="shed-row"><label>Target socket <select id="shed-target" aria-label="Target socket"></select></label>
        <label>New socket <select id="shed-own" aria-label="New component socket"></select></label></div>
      <div class="shed-row"><button id="shed-preview">Preview attachment</button><button id="shed-attach">Attach component</button></div>
    </details>
    <details open><summary>Reusable assemblies</summary>
      <div class="shed-row"><input id="shed-template-name" aria-label="Template name" placeholder="Template name"><button id="shed-save">Save as template</button></div>
      <div class="shed-row"><select id="shed-templates" aria-label="Saved assemblies"></select><button id="shed-place-template">Place copy</button></div>
    </details>
    <p id="shed-status" role="status"></p>
    <details open><summary>Build measurements</summary><pre id="shed-metrics"></pre></details>
    `;
  const navOverlay = document.createElement('details');
  navOverlay.className = 'shed-nav-overlay';
  navOverlay.hidden = true;
  navOverlay.innerHTML = '<summary>Host navigation comparison</summary><div id="shed-diagnostics"></div>' +
    '<svg id="shed-nav-diagram" aria-label="Navigation change diagram" viewBox="0 0 81 81" hidden></svg>';
  wrapper.append(assets, inspector, navOverlay);
  document.body.classList.add('shed-active');

  const canvas = mount.querySelector('canvas');
  canvas.tabIndex = 0;
  let state = load(), selected = state.assemblies[0]?.id, partId = '', undo = [], redo = [], pending, ghost, snapped;
  let editRoot = new T.Group(), compiled, decoration = new T.Group(), down;
  const isolatedGround = landing.floors[0].clone();
  const groundTint = new T.MeshStandardMaterial({ color: 0x59604b, roughness: 1 });
  isolatedGround.material = groundTint; isolatedGround.receiveShadow = true; isolatedGround.castShadow = false;
  isolatedGround.visible = false;
  scene.add(editRoot, decoration, isolatedGround);
  const assembly = () => state.assemblies.find(a => a.id === selected);
  const part = () => assembly()?.parts.find(p => p.id === partId);
  const mode = () => byId('shed-mode').value;
  const status = text => { byId('shed-status').textContent = text; };
  const setState = change => {
    undo.push(clone(state)); undo = undo.slice(-36); redo = [];
    change(); persist(); render();
  };
  function persist() { try { localStorage.setItem(key, JSON.stringify(state)); } catch { status('Browser storage is unavailable.'); } }
  function snapshot(back) {
    const from = back ? undo : redo, to = back ? redo : undo;
    if (!from.length) return;
    to.push(clone(state)); state = from.pop(); cancel(); persist(); render();
  }
  function newAssembly(name) {
    return { id: 'shed-' + rand(), name, at: [...initial], yaw: 0, parts: [], omitted: [] };
  }
  function height(a) { return H(a.at[0], a.at[2]) + a.at[1]; }
  function pose(group, a) {
    group.position.set(a.at[0], height(a), a.at[2]);
    group.rotation.y = a.yaw * Math.PI / 180;
  }
  function visibleAssemblies() { return state.assemblies.filter(a => !byId('shed-isolate').checked || selected === a.id); }
  function drawPart(p, cover) {
    const group = prototype(p, cover).clone(true);
    group.position.fromArray(p.at); group.rotation.y = Math.PI * p.yaw / 180;
    group.userData.component = p.id;
    return group;
  }
  function previewPart(p, a) {
    clearGhost();
    ghost = new T.Group(); pose(ghost, a);
    const partMesh = drawPart(p, a.footprint?.roof);
    const material = new T.MeshBasicMaterial({ color: 0xa5dbc5, transparent: true, opacity: .45, depthWrite: false });
    partMesh.traverse(n => { if (n.isMesh) { n.material = material; n.castShadow = false; } });
    ghost.userData.material = material; ghost.add(partMesh); scene.add(ghost); invalidate();
  }
  function clearGhost() { ghost?.removeFromParent(); ghost?.userData.material.dispose(); ghost = undefined; }
  function cancel() { pending = undefined; snapped = undefined; clearGhost(); invalidate(); }
  function footprint() {
    return { bays: +byId('shed-bays').value, bay: +byId('shed-bay').value, depth: +byId('shed-depth').value,
      height: +byId('shed-height').value, roof: byId('shed-roof').value };
  }
  function inputs(f = defaultFootprint) {
    for (const name of ['bays', 'bay', 'depth', 'height', 'roof']) byId('shed-' + name).value = f[name];
  }
  const opts = (select, choices, current) => {
    select.replaceChildren(...choices.map(([id, label]) => new Option(label, id))); select.value = current ?? choices[0]?.[0] ?? '';
  };
  const reverse = (a, pos) => rotated(pos.map((n, i) => n - [a.at[0], height(a), a.at[2]][i]), -a.yaw);
  function render() {
    const t = performance.now();
    if (!assembly()) selected = state.assemblies[0]?.id;
    if (!part()) partId = '';
    const a = assembly(), p = part();
    panel.visible = !byId('shed-isolate').checked && byId('shed-context').checked;
    isolatedGround.visible = !panel.visible;
    editRoot.clear();
    for (const node of decoration.children.slice()) {
      node.removeFromParent(); node.geometry.dispose(); node.material.dispose();
    }
    if (compiled) {
      compiled.removeFromParent(); compiled.traverse(n => { if (n.isInstancedMesh) n.dispose(); });
    }
    for (const row of visibleAssemblies()) {
      const root = new T.Group(); pose(root, row); root.userData.assembly = row.id;
      for (const c of row.parts) {
        const mesh = drawPart(c, row.footprint?.roof); root.add(mesh);
        if (row === a && c === p && !byId('shed-compiled').checked) {
          scene.updateMatrixWorld(); root.updateMatrixWorld(true);
          const box = new T.BoxHelper(mesh, c.locked ? 0x9ec4d4 : 0xffcc78);
          box.material.depthTest = false; box.renderOrder = 10; decoration.add(box);
        }
      }
      editRoot.add(root);
      if (row === a && mode() === 'Assembly' && root.children.length && !byId('shed-compiled').checked) {
        const box = new T.BoxHelper(root, 0xffcc78); box.material.depthTest = false; box.renderOrder = 10; decoration.add(box);
      }
      if (row === a && byId('shed-sockets').checked && !byId('shed-compiled').checked) {
        for (const c of p ? [p] : row.parts) for (const sock of sockets(c)) {
          const at = world(row, sock.at); at[1] += H(row.at[0], row.at[2]);
          const dot = new T.Mesh(new T.SphereGeometry(.065, 8, 6), new T.MeshBasicMaterial({ color: 0x8ed4cb, depthTest: false }));
          dot.position.fromArray(at); dot.renderOrder = 12; decoration.add(dot);
        }
      }
    }
    compiled = compile(editRoot); scene.add(compiled);
    compiled.visible = byId('shed-compiled').checked; editRoot.visible = !compiled.visible;
    const report = { editable: metrics(editRoot), compiled: metrics(compiled),
      bytes: new TextEncoder().encode(JSON.stringify(visibleAssemblies())).length, rebuildMs: num(performance.now() - t) };
    byId('shed-metrics').dataset.report = JSON.stringify(report);
    const show = m => [m.geometry + ' geometry', m.triangles.toLocaleString() + ' tris', m.draws + ' draws', m.materials + ' materials', m.textures + ' textures'].join(' / ');
    byId('shed-metrics').textContent = 'Editable  ' + show(report.editable) + '\nInstanced ' + show(report.compiled) +
      '\n' + report.bytes + ' B placement JSON · ' + report.rebuildMs + ' ms rebuild';
    opts(byId('shed-assembly'), state.assemblies.map(row => [row.id, row.name]), selected);
    opts(byId('shed-part'), [['', 'Select a component'], ...(a?.parts || []).map(row => [row.id, (row.locked ? 'Locked · ' : '') + (row.slot || kinds[row.kind].name)])], partId);
    const usePart = p && mode() === 'Components', global = byId('shed-frame').value === 'World';
    const at = usePart ? global ? world(a, p.at).map((n, i) => n + (i === 1 ? H(a.at[0], a.at[2]) : 0)) : p.at : a && global ? [a.at[0], height(a), a.at[2]] : a?.at;
    ['x','y','z','yaw'].forEach((name, i) => byId('shed-' + name).value = at ? num(i === 3 ? usePart ? p.yaw + (global ? a.yaw : 0) : a.yaw : at[i]) : '');
    const targetSocket = byId('shed-target'), targetOptions = p ? sockets(p) : [];
    opts(targetSocket, targetOptions.map(s => [s.id, s.id]), targetOptions.some(s => s.id === targetSocket.value) ? targetSocket.value : undefined);
    updateOwn();
    opts(byId('shed-templates'), state.templates.map(row => [row.id, row.name]));
    byId('shed-lock').textContent = (usePart ? p.locked : a?.locked) ? 'Unlock' : 'Lock';
    byId('shed-undo').disabled = !undo.length; byId('shed-redo').disabled = !redo.length;
    byId('shed-resize').disabled = !a?.footprint;
    byId('shed-nav').disabled = !a?.parts.length;
    invalidate();
  }
  function choose(id, component = '') {
    selected = id; partId = component; cancel(); inputs(assembly()?.footprint); render();
  }
  function focus() {
    const a = assembly(); if (!a) return;
    const c = pWorld(a), target = new T.Vector3(c[0], c[1] + 1, c[2]);
    camera.position.copy(target).add(new T.Vector3(-7, 6, 10)); control.target.copy(target); control.update(); invalidate();
  }
  function pWorld(a) {
    const P = world(a, mode() === 'Components' && part() ? part().at : [(a.footprint?.bays || 1) * (a.footprint?.bay || 1) / 2, 0, 0]);
    P[1] += H(a.at[0], a.at[2]); return P;
  }
  function newPart(kind) { return { id: (selected || 'shed') + '/manual-' + rand(), kind, at: [0, 0, 0], yaw: 0, size: [...kinds[kind].size] }; }
  function updateOwn() {
    const type = byId('shed-kind').value || 'post';
    const picker = byId('shed-own'), options = sockets({ kind: type, at: [0,0,0], yaw: 0, size: kinds[type].size });
    opts(picker, options.map(s => [s.id, s.id]), options.some(s => s.id === picker.value) ? picker.value : undefined);
  }
  function addManual(p) {
    const a = assembly();
    if (!a || a.locked) { status('Select or create an unlocked assembly.'); return; }
    if (a.parts.length >= 96) { status('The prototype supports up to 96 parts per assembly.'); return; }
    setState(() => { a.parts.push(p); partId = p.id; }); status('Manual component added.');
  }
  function generation(existing) {
    cancel();
    const a = existing ? assembly() : newAssembly('Covered shed ' + (state.assemblies.length + 1));
    if (!a) return;
    if (!existing && state.assemblies.length >= 12) { status('The prototype supports up to 12 assemblies.'); return; }
    const result = resize(a, footprint());
    if (!result.assembly) { status(result.conflicts.join(' ')); return; }
    setState(() => {
      const i = state.assemblies.findIndex(row => row.id === a.id);
      if (i < 0) state.assemblies.push(result.assembly);
      else state.assemblies[i] = result.assembly;
      selected = a.id;
    });
    status(existing ? 'Resized. Unaffected IDs, replacements and locks were preserved.' : 'Footprint built. Select a component to edit it.');
    if (!existing) focus();
  }
  function attachPreview() {
    const a = assembly(), target = part();
    if (!a || !target || a.locked) { status('Select a component in an unlocked assembly.'); return; }
    const proposal = snap(newPart(byId('shed-kind').value), byId('shed-own').value, target, byId('shed-target').value);
    if (!proposal) { status('Choose valid socket ends.'); return; }
    pending = undefined; snapped = proposal; previewPart(proposal, a); status('Socket preview. Confirm attachment or cancel.');
  }
  function makeKit() {
    const search = byId('shed-search').value.toLowerCase(), grid = byId('shed-kit');
    grid.replaceChildren();
    for (const [kind, entry] of Object.entries(kinds)) {
      if (!Object.values(entry).slice(0, 2).some(value => value.toLowerCase().includes(search))) continue;
      const button = document.createElement('button'); button.type = 'button';
      const img = images.get(kind);
      if (img) { const preview = new Image(); preview.alt = ''; preview.src = img; button.append(preview); }
      const label = document.createElement('strong'); label.textContent = entry.name; button.append(label);
      const hint = document.createElement('small'); hint.textContent = entry.category + ' · ' + entry.size.join(' × ') + ' m'; button.append(hint);
      button.title = entry.source;
      button.onclick = () => {
        if (!assembly() || assembly().locked) { status('Create or select an unlocked assembly first.'); return; }
        cancel(); byId('shed-kind').value = kind; updateOwn(); pending = newPart(kind);
        status('Click the ground to place ' + entry.name + ', or preview a socket attachment.');
      };
      grid.append(button);
    }
  }
  function thumbnails() {
    const results = new Map();
    try {
      const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
      renderer.setSize(90, 60); renderer.setClearColor(0x363028);
      const preview = new T.Scene(), cam = new T.PerspectiveCamera(38, 1.5, .02, 25);
      preview.add(new T.HemisphereLight(0xffecd4, 0xa49886, 2.1));
      const key = new T.DirectionalLight(0xffebbf, 2.6); key.position.set(4, 6, 5); preview.add(key);
      for (const [kind, entry] of Object.entries(kinds)) {
        const model = prototype({ kind, size: entry.size }).clone();
        preview.add(model);
        const box = new T.Box3().setFromObject(model), middle = box.getCenter(new T.Vector3());
        cam.position.copy(middle).add(new T.Vector3(.9,.65,1).multiplyScalar(Math.max(...entry.size) * 2.3));
        cam.lookAt(middle); renderer.render(preview, cam); results.set(kind, renderer.domElement.toDataURL()); preview.remove(model);
      }
      renderer.dispose(); renderer.forceContextLoss();
    } catch { /* Keep text labels usable if a second graphics context is unavailable. */ }
    return results;
  }
  const images = thumbnails();
  function rayFor(e) {
    const rect = canvas.getBoundingClientRect();
    ray.setFromCamera({ x: 2 * (e.clientX - rect.left) / rect.width - 1, y: 1 - 2 * (e.clientY - rect.top) / rect.height }, camera);
  }
  function cursorPart(e) {
    const a = assembly();
    if (!a || !pending) return;
    rayFor(e);
    const hit = ray.intersectObject(landing.floors[0])[0];
    if (!hit) return;
    const point = reverse(a, hit.point.toArray()).map(n => byId('shed-grid').checked ? Math.round(n * 4) / 4 : num(n));
    return { ...pending, at: [point[0], byId('shed-ground').checked ? point[1] : 0, point[2]] };
  }
  canvas.addEventListener('pointermove', e => {
    if (e.buttons || !pending) return;
    const p = cursorPart(e); if (p) previewPart(p, assembly()); else clearGhost();
  });
  canvas.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  canvas.addEventListener('pointerup', e => {
    if (!down || e.button !== 0 || Math.hypot(down[0] - e.clientX, down[1] - e.clientY) > 5) return;
    if (pending) { const p = cursorPart(e); if (p) { cancel(); addManual(p); } return; }
    if (byId('shed-compiled').checked) return;
    rayFor(e);
    let node = ray.intersectObject(editRoot, true)[0]?.object;
    let picked = '';
    while (node && !node.userData.assembly) { picked ||= node.userData.component || ''; node = node.parent; }
    if (node) choose(node.userData.assembly, mode() === 'Components' ? picked : '');
  });
  canvas.addEventListener('keydown', e => {
    if (e.key === 'Escape') cancel();
    else if (e.key.toLowerCase() === 'f') focus();
    else if ((e.ctrlKey || e.metaKey) && ['z', 'y'].includes(e.key.toLowerCase())) { e.preventDefault(); snapshot(e.key.toLowerCase() === 'z' && !e.shiftKey); }
  });
  byId('shed-empty').onclick = () => {
    if (state.assemblies.length >= 12) return;
    const a = newAssembly('Manual assembly ' + (state.assemblies.length + 1));
    setState(() => { state.assemblies.push(a); selected = a.id; partId = ''; }); focus();
  };
  byId('shed-generate').onclick = () => generation(false);
  byId('shed-resize').onclick = () => generation(true);
  byId('shed-assembly').onchange = e => choose(e.target.value);
  byId('shed-part').onchange = e => { partId = e.target.value; cancel(); render(); };
  byId('shed-focus').onclick = focus;
  byId('shed-cancel').onclick = () => { cancel(); status('Current preview cancelled.'); };
  byId('shed-undo').onclick = () => snapshot(true);
  byId('shed-redo').onclick = () => snapshot(false);
  for (const id of ['shed-isolate','shed-context','shed-sockets','shed-compiled','shed-frame','shed-mode']) byId(id).onchange = render;
  byId('shed-search').oninput = makeKit;
  if (new URLSearchParams(location.search).get('reference') !== '1') {
    byId('shed-reference').disabled = true;
    byId('shed-reference').textContent = 'Local benchmark unavailable';
  }
  byId('shed-reference').onclick = () => parent.postMessage({ type: 'atlas-shed-benchmark' }, location.origin);
  byId('shed-kind').onchange = () => { cancel(); updateOwn(); };
  byId('shed-target').onchange = cancel;
  byId('shed-own').onchange = cancel;
  byId('shed-preview').onclick = attachPreview;
  byId('shed-attach').onclick = () => { if (snapped) { const p = snapped; cancel(); addManual(p); } else status('Preview a socket attachment first.'); };
  byId('shed-transform').onclick = () => {
    const a = assembly(), p = mode() === 'Components' ? part() : undefined;
    if (!a || a.locked || p?.locked) { status('Unlock the selection before transforming it.'); return; }
    const [x,y,z,w] = ['x','y','z','yaw'].map(n => byId('shed-' + n).valueAsNumber);
    if (![x,y,z,w].every(Number.isFinite) || Math.max(Math.abs(x),Math.abs(y),Math.abs(z)) > 120) { status('Enter finite local coordinates within 120 m.'); return; }
    if (!p && (x < -52 || x > 52 || z < -59 || z > 6)) { status('Keep the assembly inside the Landing pilot area.'); return; }
    if (p && a.parts.some(c => c.connected?.component === p.id)) {
      status('Remove dependent socket parts before moving their anchor.'); return;
    }
    const global = byId('shed-frame').value === 'World', step = Number(byId('shed-yaw-step').value);
    const round = n => byId('shed-grid').checked ? Math.round(n * 4) / 4 : num(n);
    const yaw = step ? Math.round(w / step) * step : w;
    setState(() => {
      if (p) {
        p.at = (global ? reverse(a, [x,y,z]) : [x,y,z]).map(round);
        p.yaw = ((yaw - (global ? a.yaw : 0)) % 360 + 360) % 360;
        p.override = !!p.slot; delete p.connected;
      } else {
        a.at = [round(x), !byId('shed-ground').checked && global ? round(y - H(x,z)) : byId('shed-ground').checked ? 0 : round(y), round(z)];
        a.yaw = (yaw % 360 + 360) % 360;
      }
    }); status('Transform saved locally.');
  };
  byId('shed-lock').onclick = () => {
    const a = assembly(), p = mode() === 'Components' ? part() : undefined;
    if (!a || p && a.locked) return;
    const target = p || a; setState(() => { target.locked = !target.locked; });
  };
  byId('shed-remove').onclick = () => {
    const a = assembly(), p = part();
    if (!a || a.locked || !p || p.locked || a.parts.some(c => c.connected?.component === p.id)) {
      status('Select an unlocked component without dependent attachments.'); return;
    }
    setState(() => { if (p.slot) a.omitted.push(p.slot); a.parts = a.parts.filter(c => c.id !== p.id); partId = ''; });
  };
  byId('shed-replace').onclick = () => {
    const a = assembly(), p = part(), kind = byId('shed-kind').value;
    if (!a || a.locked || !p || p.locked) { status('Select an unlocked component.'); return; }
    const braces = ['brace', 'brace-braced'];
    if (kind !== p.kind && !(braces.includes(kind) && braces.includes(p.kind))) {
      status('The selected part has no compatible replacement in this kit. Use manual placement for other roles.'); return;
    }
    setState(() => { p.kind = kind; p.override = !!p.slot; });
    status('Replaced the selected part and kept its instance identity.');
  };
  function copyOf(original) {
    if (!original || state.assemblies.length >= 12) return;
    const at = assembly()?.at || initial;
    const copy = duplicate(original, 'shed-' + rand(), { yaw: original.yaw, at: [at[0], at[1], at[2] - 5] });
    copy.name = original.name + ' copy';
    setState(() => { state.assemblies.push(copy); selected = copy.id; partId = ''; }); inputs(copy.footprint); focus();
  }
  byId('shed-duplicate').onclick = () => copyOf(assembly());
  byId('shed-save').onclick = () => {
    const a = assembly(), name = byId('shed-template-name').value.trim().slice(0, 65);
    if (!a?.parts.length || !name) { status('Name a nonempty assembly before saving.'); return; }
    const template = duplicate(a, 'template-' + rand(), { at: [0,0,0], yaw: a.yaw }); template.name = name;
    setState(() => { state.templates = [template, ...state.templates.filter(t => t.name !== name)].slice(0, 24); });
    status('Template saved locally.');
  };
  byId('shed-place-template').onclick = () => copyOf(state.templates.find(t => t.id === byId('shed-templates').value));

  byId('shed-export').onclick = () => {
    const issue = diagnostics(state.assemblies);
    if (issue.length) { status(issue.join(' ')); return; }
    const data = new Blob([JSON.stringify(placementDocument(state.assemblies), null, 2)], { type: 'application/json' });
    const href = URL.createObjectURL(data), link = document.createElement('a');
    link.href = href; link.download = 'Lowmark placement proposal.json'; link.click();
    setTimeout(() => URL.revokeObjectURL(href), 1000);
  };

  byId('shed-nav').onclick = async () => {
    const a = assembly(); if (!a?.parts.length) return;
    byId('shed-nav').disabled = true;
    status('Sampling the installed Lowmark host…');
    const local = a.parts.filter(p => ['post','wall'].includes(p.kind));
    const blockers = local.map(p => {
      const [x, , z] = world(a, p.at); return { x, z, yaw: p.yaw + a.yaw, w: p.size[0], d: p.size[2] };
    });
    const issues = diagnostics(state.assemblies);
    for (const p of a.parts.filter(p => p.kind === 'post')) {
      const [x, y, z] = world(a, p.at);
      if (x < -52 || x > 52 || z < -59 || z > 6) issues.push('Post outside the supported ground area.');
      if (z >= bank(x) && z <= far(x) && H(a.at[0], a.at[2]) + y < .1) issues.push('A post intersects the panel river.');
      const gap = H(a.at[0], a.at[2]) + y - H(x,z);
      if (gap > .18) issues.push('Possible floating foot at ' + (p.slot || p.id));
      else if (gap < -.24) issues.push('Possible ground penetration at ' + (p.slot || p.id));
    }
    const entrances = Array.from({ length: a.footprint?.bays || 0 }, (_, i) => {
      const { bay, depth } = a.footprint;
      const at = delta => { const [x, , z] = world(a, [(i + .5) * bay, 0, depth / 2 + delta]); return [x, z]; };
      return { id: 'Front bay ' + (i + 1), inside: at(-.55), outside: at(.75) };
    });
    const output = byId('shed-diagnostics');
    navOverlay.hidden = false; navOverlay.open = true;
    try {
      const center = pWorld(a);
      const r = await fetch('/api/world-construction/navigation', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ x: center[0], z: center[2], blockers, entrances })
      });
      const report = await r.json(); if (!r.ok) throw Error(report.error);
      const impacted = report.anchors.filter(n => n.before && (!n.after || n.accessLost || n.split));
      const text = [report.blocked.length + ' host-walkable sample cells intersect preview proxies.',
        report.disconnected + ' baseline walkable areas split inside the sample window.',
        ...report.roads.map(r => r.id + ': ' + r.obstructedSamples + ' proposed blocked road samples.'),
        ...report.entranceChecks.filter(n => !n.after).map(n => n.id + (n.before ? ' loses its approach in the sample.' : ' has no connected approach in the installed baseline.')),
        ...impacted.map(n => n.id + (n.accessLost ? ' loses a sampled route to the window edge.' :
          n.after ? ' near a split sample area.' : ' lost its nearby walkable sample.')),
        ...(report.overlapsPreexisting ? [report.overlapsPreexisting + ' draft proxy samples intersect already unwalkable terrain.'] : []), ...issues];
      output.textContent = text.join('\n'); output.dataset.report = JSON.stringify(report);
      const svg = byId('shed-nav-diagram'), ns = 'http://www.w3.org/2000/svg';
      svg.replaceChildren(); svg.removeAttribute('hidden');
      const cells = new Set(report.blocked);
      for (let i = 0; i < report.baseline.length; i++) if (report.baseline[i] === '1') {
        const cell = document.createElementNS(ns, 'rect');
        cell.setAttribute('x', i % 81); cell.setAttribute('y', Math.floor(i / 81));
        cell.setAttribute('width', 1); cell.setAttribute('height', 1);
        cell.setAttribute('fill', cells.has(i) ? '#ed9277' : '#829874'); svg.append(cell);
      }
      status('Host baseline and proposed proxy overlay compared. Red cells show proposed obstruction within this sample.');
    } catch (err) {
      status(err.message); output.textContent = issues.join('\n');
    } finally { byId('shed-nav').disabled = false; }
  };
  opts(byId('shed-kind'), Object.entries(kinds).map(([id, entry]) => [id, entry.name]));
  inputs(assembly()?.footprint); makeKit(); render(); if (assembly()) focus();
  else { control.target.set(initial[0], H(initial[0], initial[2]), initial[2]); camera.position.copy(control.target).add(new T.Vector3(-6,6,10)); control.update(); invalidate(); }
  return () => {
    const a = assembly();
    if (!a) return undefined;
    const f = a.footprint || defaultFootprint;
    const [x, , z] = world(a, [f.bays * f.bay / 2, 0, f.depth / 2 + .8]);
    return { at: [x, z], yaw: a.yaw * Math.PI / 180 - .32 };
  };
}
