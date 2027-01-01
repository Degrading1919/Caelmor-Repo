import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const send = (type, data) => parent.postMessage({ studioLab: true, type, data }, location.origin);
const setup = new URLSearchParams(location.search);
const rig = setup.get('n');
const fitted = rig === 'ref5k' || rig === 'reff5k2';
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
function reason(error) { return error instanceof Error ? error.message : String(error); }
try {
  for (let ms = 0; !window.ready && ms < 9000; ms += 100) await delay(100);
  if (!window.ready || !window.L) throw new Error('The Opus lab could not start. Check the selected rig, lab scripts and WebGL.');
  const L = window.L;
  if (!L.B.ready(fitted ? '../../.work/char/lab2/' + rig : rig)) throw new Error('The selected body failed to load. No substitute body was installed.');
  const S = await import('/studio-lab/tools/char/lab/lab_suite.js');
  const corrections = await fetch('/studio-lab/.work/char/suite/clip_copies.json').then(r => r.ok ? r.json() : {}).catch(() => ({}));
  Object.assign(S.COPIES, corrections);
  const actor = fitted ? S.body(rig) : L.make(rig);
  const state = actor.userData.body;
  if (!fitted) { L.prep(actor); actor.hip0 = state.bones.hips.position.clone(); }
  const clips = Object.entries(state.acts).filter(([id, a]) => !/^(grip_|fist_)|Up$|_old$/.test(id) && a.getClip().duration > 0)
    .map(([id, a]) => ({ id, duration: a.getClip().duration }));
  L.r.setPixelRatio(Math.min(devicePixelRatio, 1.6));
  const control = new OrbitControls(L.cam, L.r.domElement);
  let selected = clips.some(clip => clip.id === 'idle') ? 'idle' : clips[0]?.id || '';
  let current = 0, rate = 1, playing = false, previous = performance.now(), frame = 0, camera = 'Free', lighting = 'Neutral';
  let provenance = [], missing = [], queue = Promise.resolve(), remembered = {};
  function resize() {
    L.r.setSize(innerWidth, innerHeight);
    L.cam.aspect = innerWidth / innerHeight;
    L.cam.updateProjectionMatrix();
  }
  addEventListener('resize', resize);
  resize();
  function preset(name) {
    camera = name;
    if (name === 'Gameplay') S.gameCam(7.5, 32);
    else if (name === 'Closest gameplay') S.gameCam(3.6, 20, 1);
    else S.cam(({ Front: 0, Rear: 180, Side: -90, Free: -24 })[name] ?? 0, 4.2, 30, .92, .24);
    control.target.set(0, name === 'Gameplay' ? 1.17 : name === 'Closest gameplay' ? 1 : .92, 0);
    control.enabled = name === 'Free';
    control.update();
  }
  S.light('neutral');
  preset('Free');
  const stats = () => {
    let triangles = 0, meshes = 0;
    const mats = new Set(), textures = new Set();
    actor.traverseVisible(o => {
      if (!o.isMesh) return;
      meshes++;
      triangles += ((o.geometry.index || o.geometry.attributes.position)?.count || 0) / 3;
      for (const m of Array.isArray(o.material) ? o.material : [o.material]) if (m) {
        mats.add(m);
        for (const v of Object.values(m)) if (v?.isTexture) textures.add(v);
      }
    });
    return { triangles: Math.round(triangles), meshes, materials: mats.size, textures: textures.size,
      skeleton: state.body.skeleton.bones.length + ' joints · ' + state.body.skeleton.bones[0].name,
      missing, provenance };
  };
  const draw = now => {
    const duration = clips.find(c => c.id === selected)?.duration || 0;
    if (playing && duration > 0) current = (current + Math.min(.05, (now - previous) / 1000) * rate) % duration;
    previous = now;
    if (selected && (queueIdle || !playing) && !changing) S.setPose(actor, selected, current);
    if (camera === 'Free') control.update();
    L.r.render(L.s, L.cam);
    if (frame++ % 6 === 0) send('position', { time: current, selected, camera, lighting, position: L.cam.position.toArray(), target: control.target.toArray() });
    requestAnimationFrame(draw);
  };
  let changing = false, queueIdle = true;
  requestAnimationFrame(draw);
  function model(path) { return '/studio-lab/' + path; }
  async function wear(config) {
    const gear = Array.isArray(config.gear) ? config.gear : [];
    const right = config.right || '', left = config.left || '';
    const fittedPaths = fitted ? gear : [];
    missing = [];
    changing = true; queueIdle = false;
    try {
      if (fitted) {
        if (JSON.stringify(remembered.gear) !== JSON.stringify(fittedPaths)) {
          const body = state.body;
          if (actor.fullIndex) { body.geometry.setIndex(actor.fullIndex); actor.fullIndex = null; }
          if (fittedPaths.length) {
            await S.dress(actor, fittedPaths.map(model));
            if (fittedPaths.some(p => p.includes('/textures/armor/out/'))) S.finish(actor, 'reflect');
          } else await L.wear(actor, []);
        }
        if (remembered.right !== right || remembered.left !== left) await L.equip(actor, right ? 'glb:' + model(right) : '', left ? 'glb:' + model(left) : '');
      } else {
        state.dress({ body: rig, skin: '#b58a6c', top: '#706053', legs: '#56524a', feet: '#382a24', hair: config.hair || 'bald', hairColour: '#332211' });
        L.wield(actor, right === 'kit/items/crew_hatchet.glb' ? 'crew_hatchet' : '');
      }
      missing = [...new Set((actor.worn || []).flatMap(part => part.lost || []))];
      const unexpected = missing.filter(joint => !/^(?:mixamorig:?)?Spine1$/.test(joint));
      if (unexpected.length) {
        await L.wear(actor, []);
        if (actor.fullIndex) {
          state.body.geometry.setIndex(actor.fullIndex);
          actor.fullIndex = null;
        }
        remembered = {};
        provenance = [right, left].filter(Boolean);
        send('stats', stats());
        throw new Error('The selected fitting contains unmapped joints. Its armor was removed: ' + unexpected.join(', '));
      }
      remembered = { gear: fittedPaths, right, left };
      provenance = [...fittedPaths, right, left].filter(Boolean);
      send('stats', stats());
    } finally { changing = false; queueIdle = true; }
  }
  addEventListener('message', event => {
    if (event.origin !== location.origin || event.source !== parent || event.data?.studioLab !== true) return;
    const { type, data } = event.data;
    if (type === 'wear') queue = queue.then(() => wear(data)).catch(err => send('error', reason(err)));
    if (type === 'camera') preset(data);
    if (type === 'light') { lighting = data; S.light(data === 'Landing daylight' ? 'game' : 'neutral'); }
    if (type === 'clip' && clips.some(c => c.id === data)) { selected = data; current = 0; }
    if (type === 'seek') current = Math.max(0, Math.min(Number(data) || 0, clips.find(c => c.id === selected)?.duration || 0));
    if (type === 'play') playing = Boolean(data);
    if (type === 'rate') rate = Math.max(.1, Math.min(Number(data) || 1, 2));
    if (type === 'capture') {
      L.r.render(L.s, L.cam);
      send('image', L.r.domElement.toDataURL('image/png'));
    }
  });
  send('ready', { clips, hair: Object.keys(L.B.HAIRS), fitted });
  send('stats', stats());
} catch (error) { send('error', reason(error)); }
