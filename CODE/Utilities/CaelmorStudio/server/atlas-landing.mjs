import * as T from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import makeLanding from './locations/whisperflow/location.js';
import { CLIMATES } from './core/atmosphere.js';
import { Line } from './core/world.js';
import { human, specFor } from './kit/figure.js';
import { H } from './whisperflow/land.js';

const get = id => document.getElementById(id);
const status = get('status');
const projection = new T.Vector3();
const sourceToMap = (x, z) => [2342 + (x + z) * Math.SQRT1_2, 282 + (x - z) * Math.SQRT1_2];
const mapToSource = ([e, n]) => [(e - 2342 + n - 282) * Math.SQRT1_2, (e - 2342 - n + 282) * Math.SQRT1_2];
const send = data => parent.postMessage(data, location.origin);
const ground = (x, z) => H(x, z);
const fmt = n => n.toFixed(2);
const frame = () => new Promise(resolve => requestAnimationFrame(resolve));

async function start() {
  const atlas = await fetch('/api/atlas').then(r => { if (!r.ok) throw Error('Atlas data unavailable'); return r.json(); });
  const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5));
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFShadowMap;
  const mount = get('view');
  mount.append(renderer.domElement);
  const scene = new T.Scene();
  const climate = CLIMATES.landing;
  scene.background = new T.Color(climate.bg);
  scene.fog = new T.FogExp2(climate.fog, climate.density);
  scene.add(new T.HemisphereLight(climate.sky, climate.ground, climate.hemiI));
  const sun = new T.DirectionalLight(climate.sun, climate.sunI);
  sun.position.fromArray(climate.dir); sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -54, right: 54, top: 54, bottom: -54, near: 1, far: 150 });
  sun.shadow.normalBias = .021;
  sun.shadow.bias = -.00018;
  scene.add(sun, sun.target);

  const camera = new T.PerspectiveCamera(58, 1, .07, 480);
  const control = new OrbitControls(camera, renderer.domElement);
  control.maxDistance = 180;
  control.minDistance = 2;
  const roads = atlas.objects.filter(o => o.layer === 'Routes' && o.points)
    .map(o => new Line(o.points.map(mapToSource), 10));
  const landing = makeLanding({
    world: { ground, seat: ground, nearRoad(x, z, reach) {
      return roads.reduce((best, road) => { const at = road.near(x, z, reach); return at.d < best.d ? at : best; }, { d: Infinity });
    } },
    clip: { value: 0 }, make: (_, seed) => human(specFor(seed), seed),
    cam: camera, player: new T.Object3D(), time: { value: 0 }, water: () => new T.MeshStandardMaterial({ color: 0x536e67, transparent: true, opacity: .62 })
  });
  const build = landing.build();
  let step = build.next();
  while (!step.done) { await frame(); step = build.next(); }
  const panel = step.value;
  scene.add(panel);
  landing.update(0, 0, control.target);
  const pinLayer = get('pins'), pins = [], buildingByMesh = new Map();
  let selected, dirty = true;
  const entries = atlas.objects.filter(o => o.location === 'whisperflow' && o.world &&
    (o.layer === 'Buildings' || ['Characters','Interactions','Resources','Quest sites','Enemies'].includes(o.layer)));
  function select(o) {
    selected = o;
    status.textContent = o.name + ' · ' + o.id;
    send({ type: 'atlas-selection', id: o.id });
    dirty = true;
  }
  for (const o of entries) {
    const building = o.layer === 'Buildings';
    const mesh = building && panel.getObjectByName(o.id.split(':').at(-1));
    if (mesh) buildingByMesh.set(mesh, o);
    if (!building && !['maelin', 'hollis', 'nan', 'fire', 'landing_deposit_chest', 'true_post'].some(id => o.id.endsWith(':' + id))) continue;
    const [x, z] = o.runtime || o.world;
    const pin = document.createElement('button');
    pin.type = 'button';
    pin.title = o.name;
    pin.setAttribute('aria-label', 'Inspect ' + o.name);
    pin.dataset.kind = building ? 'building' : 'point';
    pin.textContent = building ? '□' : '•';
    pin.onclick = () => select(o);
    pinLayer.append(pin);
    pins.push({ pin, o, at: new T.Vector3(x, ground(x, z) + (building ? 6 : 1.8), z) });
  }

  const mode = get('mode');
  let constructionCamera;
  function plate(x, y, z, distance, yaw, pitch, fov) {
    const tilt = pitch * Math.PI / 180;
    control.target.set(x, y, z);
    camera.position.set(distance * Math.sin(yaw) * Math.cos(tilt), distance * Math.sin(tilt), distance * Math.cos(yaw) * Math.cos(tilt)).add(control.target);
    camera.fov = fov;
    camera.updateProjectionMatrix(); control.update(); dirty = true;
  }
  function setMode() {
    const [x, z] = location.pathname.includes('/build/') ? [control.target.x, control.target.z] :
      selected?.runtime || selected?.world || [0, -7];
    if (mode.value === 'overhead') plate(0, 0, -12, 105, -Math.PI / 4, 89.8, 51);
    else if (mode.value === 'play' || mode.value === 'near') {
      const a = constructionCamera?.();
      const [px, pz] = a?.at || [x, z];
      plate(px, ground(px, pz) + 1.17, pz, mode.value === 'near' ? 3.3 : 7.5, a?.yaw ?? -Math.PI / 4, 32, 58);
    }
    else plate(...landing.overview);
  }
  const observer = new ResizeObserver(() => {
    renderer.setSize(mount.clientWidth, mount.clientHeight, false);
    camera.aspect = mount.clientWidth / Math.max(1, mount.clientHeight);
    camera.updateProjectionMatrix(); dirty = true;
  });
  observer.observe(mount);
  control.addEventListener('change', () => { dirty = true; });
  mode.onchange = setMode;
  get('markers').onchange = () => { pinLayer.hidden = !get('markers').checked; };
  setMode();

  const ray = new T.Raycaster();
  let down;
  renderer.domElement.addEventListener('pointerdown', e => { down = [e.clientX, e.clientY]; });
  renderer.domElement.addEventListener('pointerup', e => {
    if (!down || e.button !== 0 || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    const rect = mount.getBoundingClientRect();
    ray.setFromCamera({ x: 2 * (e.clientX - rect.left) / rect.width - 1, y: 1 - 2 * (e.clientY - rect.top) / rect.height }, camera);
    const hits = ray.intersectObjects([...buildingByMesh.keys()], true);
    let hit = hits[0]?.object;
    while (hit && !buildingByMesh.has(hit)) hit = hit.parent;
    if (hit) select(buildingByMesh.get(hit));
  });
  function draw() {
    camera.updateMatrixWorld();
    landing.beforeRender(renderer, camera, 1, 0);
    renderer.render(scene, camera);
    for (const { pin, at, o } of pins) {
      projection.copy(at).project(camera);
      pin.hidden = projection.z > 1 || projection.z < -1 || Math.abs(projection.x) > .97 || Math.abs(projection.y) > .95;
      pin.style.left = (projection.x * .5 + .5) * 100 + '%';
      pin.style.top = (.5 - projection.y * .5) * 100 + '%';
      pin.setAttribute('aria-pressed', String(selected === o));
    }
    const [e, n] = sourceToMap(control.target.x, control.target.z);
    get('coords').textContent = 'Focus E ' + fmt(e) + ' · N ' + fmt(n) + ' m';
    renderer.domElement.dataset.frameReady = 'true';
    dirty = false;
  }
  renderer.setAnimationLoop(() => { if (dirty && mount.clientWidth && mount.clientHeight) draw(); });
  function cameraRecord() {
    return JSON.stringify({ location: 'whisperflow', mode: mode.value, position: camera.position.toArray(),
      target: control.target.toArray(), eastNorth: sourceToMap(control.target.x, control.target.z), fov: camera.fov, selected: selected?.id }, null, 2);
  }
  get('capture').onclick = () => {
    const record = cameraRecord();
    get('camera').value = record; document.querySelector('details').open = true;
    send({ type: 'atlas-camera', text: record });
    status.textContent = 'Camera captured. Use the Atlas inspector to attach it to a private note.';
  };
  get('restore').onclick = () => {
    try {
      const v = JSON.parse(get('camera').value);
      const vector = a => Array.isArray(a) && a.length === 3 && a.every(x => Number.isFinite(x) && Math.abs(x) < 1000);
      if (v.location !== 'whisperflow' || !vector(v.position) || !vector(v.target) ||
        !Number.isFinite(v.fov) || v.fov < 10 || v.fov > 120 ||
        !Array.from(mode.options).some(option => option.value === v.mode)) throw Error();
      mode.value = v.mode; camera.position.fromArray(v.position); control.target.fromArray(v.target);
      camera.fov = v.fov; camera.updateProjectionMatrix(); control.update(); dirty = true;
      const o = entries.find(row => row.id === v.selected);
      if (o) select(o);
      status.textContent = 'Camera restored.';
    } catch { status.textContent = 'Supply a captured Whisperflow Landing camera record.'; }
  };
  const cameraKey = 'caelmor.studio.whisperflow-cameras';
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(cameraKey) || '{}'); } catch { /* Camera preferences are optional. */ }
  function cameraOptions() {
    get('saved-cameras').replaceChildren(new Option('Saved positions', ''), ...Object.keys(saved).sort().map(key => new Option(key)));
  }
  get('save-camera').onclick = () => {
    const name = get('camera-name').value.trim().slice(0, 65);
    if (!name || ['__proto__', 'constructor', 'prototype'].includes(name)) return;
    saved = { ...saved, [name]: cameraRecord() };
    try { localStorage.setItem(cameraKey, JSON.stringify(saved)); cameraOptions(); } catch { /* Camera preferences are optional. */ }
  };
  get('saved-cameras').onchange = e => {
    const record = saved[e.target.value];
    if (typeof record !== 'string') return;
    get('camera').value = record; get('restore').click();
  };
  cameraOptions();
  get('screenshot').onclick = () => {
    draw();
    renderer.domElement.toBlob(blob => {
      if (!blob) { status.textContent = 'Screenshot data is unavailable.'; return; }
      const url = URL.createObjectURL(blob), link = document.createElement('a');
      link.href = url; link.download = 'Whisperflow Landing.png'; link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    }, 'image/png');
  };
  get('capture').disabled = get('screenshot').disabled = false;
  status.textContent = 'Scene ready · placement pins represent authored records.';
  if (location.pathname.includes('/build/')) {
    document.querySelector('header div small').textContent = 'Construction lab / local prototype';
    const { construction } = await import('./construction-editor.mjs');
    constructionCamera = construction({ scene, panel, mount, camera, control, ray, landing, invalidate: () => { dirty = true; } });
  } else if (location.pathname.includes('/editor/')) {
    document.querySelector('header div small').textContent = 'Placement draft workspace · decorative props only';
    const { setupEditor } = await import('./placement-editor.mjs');
    setupEditor({ atlas, view: mount, mount, scene, panel, camera, control, ray, landing, invalidate: () => { dirty = true; } });
  } else if (location.pathname.includes('/fixture/')) {
    const focus = panel.getObjectByName('decor:whisperflow:camp-spare-timber');
    if (focus) {
      const t = focus.position.clone(); t.y += .35;
      plate(t.x, t.y, t.z, 6.4, 2.7, 32, 49);
      status.dataset.worldTransform = JSON.stringify({ position: focus.getWorldPosition(new T.Vector3()).toArray(), yaw: focus.rotation.y });
      status.textContent = 'Isolated fixture loaded · camp timber X ' + fmt(t.x) + ' / Z ' + fmt(t.z) + ' m · yaw ' +
        fmt(focus.rotation.y * 180 / Math.PI) + '°';
    }
  }
}
start().catch(error => { status.textContent = 'Landing scene unavailable · ' + error.message; console.error(error); });
