// GLB character bodies (character pipeline, FRAMEWORK.md "Character pipeline").
// A body is kit/chars/<name>.glb from tools/char/import_body.py: one skinned mesh
// on the Caelmor rig, its clips (idle, walk, run, attack, hit, guard), sockets
// (socket_head, socket_hand_R, socket_hand_L, socket_back, socket_hips) and fitted
// parts (part_<id>: hair styles and rigid pieces on sockets, hood, cape and
// jerkin skinned to the same skeleton). The GLB extras (`caelmor`) carry the
// clip strides, the tint slots and the parts list.
//
// Each instance is a SkeletonUtils clone sharing geometry and textures; its
// materials are per instance (look tints) but share one program per kind.
// Motion comes from the same inputs core/anim.js uses: anim.figure() measures
// the presented ground speed and calls body.drive(). Walk and run advance one
// phase by speed / stride (strides from the GLB), so the planted foot moves
// back at exactly the ground speed.
//
// Clips: idle, walk, run (one cycle each, phase-locked by `contactL`), chop
// (the work loop; strikes use it when there is no attack clip), attack, hit
// (played additively), fall (defeat), guard, and grip_R (a closed right fist laid
// over every clip while an item is held). More clips are dropped in without
// re-importing a body: kit/chars/clips/clips.json names GLBs on the body's
// source skeleton ({"male": {"attack": {"file": "male_swing_1h.glb"}}}); each
// is retargeted onto the body at load (retarget() below).
//
// Switch: `?body=glb` (or BODY_GLB below) dresses the player, co-op partners
// and the creation studio with GLB bodies; NPCs keep kit/figure.js. With no GLB
// (missing file, failed load) core/ui/look.js falls back to kit/figure.js.
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';

// Framework flag: true makes GLB bodies the default for players (NPCs keep figure.js).
export const BODY_GLB = false;
// `?body=hero` uses the hero bodies instead (kit/chars/hero_*.glb, from
// tools/char/hero_prep.py on the sculpted hero GLBs), for review.
const BODY_Q = typeof location !== 'undefined' ? new URLSearchParams(location.search).get('body') : null;
export function enabled() {
 return BODY_Q ? BODY_Q === 'glb' || BODY_Q === 'hero' : BODY_GLB;
}
// Body file per look body id (core/ui/look.js BODY: 'a' female, 'b' male).
export const FILES = BODY_Q === 'hero' ? {a: 'hero_female', b: 'hero_male'} : {a: 'female', b: 'male'};

const {min, max, floor, PI} = Math;
const ease = x => x <= 0 ? 0 : x >= 1 ? 1 : x * x * (3 - 2 * x);
const mix = (a, b, t) => a + (b - a) * t;
const cache = new Map();
let loader = null;

function load(name) {
 if (cache.has(name)) return cache.get(name).promise;
 loader ??= new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
 const entry = {gltf: null, meta: null, failed: false};
 entry.promise = loader.loadAsync(new URL('./chars/' + name + '.glb', import.meta.url).href).then(async g => {
  let meta = null;
  g.scene.traverse(o => {if (!meta && o.userData?.caelmor) meta = JSON.parse(o.userData.caelmor)});
  if (!meta) throw new Error(name + '.glb has no caelmor extras (not from tools/char/import_body.py)');
  // The tint mask (COLOR_0) is read by the body shader, not as vertex colour.
  g.scene.traverse(o => {
   if (o.isMesh && o.geometry.attributes.color && !o.geometry.attributes.tintMask) {
    o.geometry.setAttribute('tintMask', o.geometry.attributes.color); o.geometry.deleteAttribute('color');
   }
  });
  const clips = {};
  for (const c of g.animations) clips[c.name] = c;
  entry.gltf = g; entry.meta = meta; entry.clips = clips;
  await extraClips(entry, name);
  if (clips.hit) clips.hitAdd = T.AnimationUtils.makeClipAdditive(clips.hit.clone(), 0);
  const upper = upperBones(g.scene);
  // The fist pose touches only the fingers (the exporter samples every bone).
  if (clips.grip_R) {
   const fingers = new Set(); let hand = null;
   g.scene.traverse(o => {if (!hand && o.isBone && o.name === 'hand_R') hand = o});
   hand?.traverse(o => {if (o.isBone && o !== hand && !o.name.startsWith('socket')) fingers.add(o.name)});
   clips.grip_R = new T.AnimationClip('grip_R', clips.grip_R.duration, clips.grip_R.tracks.filter(tr => fingers.has(tr.name.split('.')[0])));
  }
  for (const k of ['attack', 'chop']) if (clips[k]) clips[k + 'Up'] = new T.AnimationClip(k + 'Up', clips[k].duration, clips[k].tracks.filter(tr => upper.has(tr.name.split('.')[0])));
  return entry;
 }).catch(e => {entry.failed = true; console.warn('body', name, String(e)); return null});
 cache.set(name, entry);
 return entry.promise;
}
// The bones from the spine up (with the arms and hands): strikes on these only
// leave the legs to walk.
function upperBones(scene) {
 const out = new Set(); let spine = null;
 scene.traverse(o => {if (!spine && o.isBone && o.name === 'spine') spine = o});
 spine?.traverse(o => {if (o.isBone) out.add(o.name)});
 return out;
}

// ---- Dropped-in clips ------------------------------------------------------------
let manifest = null;
async function extraClips(entry, name) {
 manifest ??= fetch(new URL('./chars/clips/clips.json', import.meta.url).href).then(r => r.ok ? r.json() : {}).catch(() => ({}));
 const all = await manifest, list = {...(all['*'] || {}), ...(all[name] || {})};
 for (const [kind, spec] of Object.entries(list)) {
  try {
   const g = await loader.loadAsync(new URL('./chars/clips/' + spec.file, import.meta.url).href);
   const src = spec.clip ? g.animations.find(c => c.name === spec.clip) : g.animations[0];
   if (!src) throw new Error('no clip in ' + spec.file);
   const c = retarget(entry, g.scene, src, kind);
   entry.clips[kind] = c;
   entry.meta.clips[kind] = {...(entry.meta.clips[kind] || {}), duration: c.duration, loop: !!spec.loop, impact: spec.impact ?? c.userData.impact, from: spec.file};
  } catch (e) {console.warn('body clip', name, kind, String(e))}
 }
}
// A clip authored on the body's source skeleton (Mixamo or Tripo names, its own
// rest pose and scale) re-expressed on the Caelmor body: each mapped bone keeps
// its world-space turn from rest, corrected for the turn and scale the importer
// applied (both measured here from the two rest poses: the shoulder line and the
// hip height). Sampled at 30 fps once, at load. The blow (`impact`) is taken
// where the right hand moves fastest unless clips.json gives it.
const _qa = new T.Quaternion(), _v = new T.Vector3();
function retarget(entry, srcScene, clip, kind) {
 const body = entry.gltf.scene, map = entry.meta.map || {};
 const sane = n => T.PropertyBinding.sanitizeNodeName(n);
 const sb = {}, bb = [];
 srcScene.traverse(o => {sb[o.name] = o});
 body.updateMatrixWorld(true); srcScene.updateMatrixWorld(true);
 body.traverse(o => {if (o.isBone) bb.push(o)});
 const srcOf = b => b && sb[sane(map[b.name] || b.name)];
 const wq = o => o.getWorldQuaternion(new T.Quaternion()), wp = o => o.getWorldPosition(new T.Vector3());
 const byName = n => bb.find(b => b.name === n);
 const hips = byName('hips'), sh = srcOf(hips);
 if (!sh) throw new Error('the clip skeleton has no ' + (map.hips || 'hips'));
 const lineB = wp(byName('upperarm_L')).sub(wp(byName('upperarm_R'))), lineS = wp(srcOf(byName('upperarm_L'))).sub(wp(srcOf(byName('upperarm_R'))));
 const G = new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 1, 0), Math.atan2(lineS.z, lineS.x) - Math.atan2(lineB.z, lineB.x));
 const scale = wp(hips).y / Math.max(1e-4, wp(sh).y);
 const C = new Map(), restLocal = new Map(), parentRestW = new Map();
 for (const b of bb) {
  restLocal.set(b, b.quaternion.clone());
  if (!b.parent?.isBone) parentRestW.set(b, wq(b.parent));
  const s = srcOf(b); if (s) C.set(b, G.clone().multiply(wq(s)).invert().multiply(wq(b)));
 }
 const hipsRest = wp(hips), srcHipsRest = wp(sh), hipsParentInv = hips.parent.matrixWorld.clone().invert();
 const mixer = new T.AnimationMixer(srcScene); mixer.clipAction(clip).play();
 const n = Math.max(2, Math.round(clip.duration * 30) + 1), times = new Float32Array(n);
 const Q = new Map(bb.map(b => [b, new Float32Array(n * 4)])), P = new Float32Array(n * 3);
 const handSrc = srcOf(byName('hand_R')); let prevHand = null, fast = 0, impact = .45;
 const W = new Map();
 for (let i = 0; i < n; i++) {
  const t = Math.min(clip.duration, i / 30); times[i] = t;
  mixer.setTime(t); srcScene.updateMatrixWorld(true);
  for (const b of bb) {   // traverse order: parents first
   const s = srcOf(b), pw = b.parent?.isBone ? W.get(b.parent) : parentRestW.get(b);
   const w = s && C.has(b) ? G.clone().multiply(wq(s)).multiply(C.get(b)) : pw.clone().multiply(restLocal.get(b));
   W.set(b, w);
   _qa.copy(pw).invert().multiply(w).toArray(Q.get(b), i * 4);
  }
  _v.copy(wp(sh)).sub(srcHipsRest).multiplyScalar(scale).applyQuaternion(G).add(hipsRest).applyMatrix4(hipsParentInv).toArray(P, i * 3);
  if (handSrc) {const h = wp(handSrc); if (prevHand) {const sp = h.distanceTo(prevHand); if (sp > fast) {fast = sp; impact = t / clip.duration}} prevHand = h}
 }
 mixer.stopAllAction(); mixer.uncacheRoot(srcScene);
 const tracks = [new T.VectorKeyframeTrack(hips.name + '.position', times, P)];
 for (const b of bb) if (C.has(b)) tracks.push(new T.QuaternionKeyframeTrack(b.name + '.quaternion', times, Q.get(b)));
 const out = new T.AnimationClip(kind, clip.duration, tracks);
 out.userData = {impact};
 return out;
}

// Load the bodies the look catalogue can ask for. Resolves when every load has
// finished or failed; never rejects.
export function preload(names = Object.values(FILES)) {return Promise.all(names.map(load))}
export const ready = name => !!cache.get(name)?.gltf;
export const fileFor = bodyId => FILES[bodyId] || null;

// ---- Materials -------------------------------------------------------------------
// Body: the painted texture times a per-slot ratio (look colour / the texture's
// mean colour under that slot), weighted by the RGBA mask.
const SLOTS = ['skin', 'top', 'legs', 'feet'];
function bodyMaterial(src, tintBase) {
 const u = Object.fromEntries(SLOTS.map(s => ['t_' + s, {value: new T.Vector3(1, 1, 1)}]));
 const m = new T.MeshStandardMaterial({map: src.map, normalMap: src.normalMap || null, roughness: .86, metalness: 0});
 if (src.normalMap) m.normalScale.copy(src.normalScale);
 m.name = 'Body / painted';
 m.userData.tint = u; m.userData.base = tintBase;
 m.onBeforeCompile = s => {
  Object.assign(s.uniforms, u);
  s.vertexShader = 'attribute vec4 tintMask;\nvarying vec4 vTintMask;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvTintMask = tintMask;');
  s.fragmentShader = 'uniform vec3 t_skin, t_top, t_legs, t_feet;\nvarying vec4 vTintMask;\n' + s.fragmentShader.replace('#include <map_fragment>',
   '#include <map_fragment>\nfloat wSum = dot(vTintMask, vec4(1.));\ndiffuseColor.rgb *= vTintMask.r * t_skin + vTintMask.g * t_top + vTintMask.b * t_legs + vTintMask.a * t_feet + max(0., 1. - wSum) * vec3(1.);');
 };
 m.customProgramCacheKey = () => 'caelmor-body';
 return m;
}
const _c = new T.Color();
function setTint(m, slot, hex) {
 const b = m.userData.base?.[slot] || [1, 1, 1];
 _c.set(hex);   // linear working colour
 m.userData.tint['t_' + slot].value.set(min(4, _c.r / max(.004, b[0])), min(4, _c.g / max(.004, b[1])), min(4, _c.b / max(.004, b[2])));
}

// ---- Sockets -----------------------------------------------------------------------
// A socket frame matching kit/figure.js conventions, so items made for the
// figure fit unchanged: the hand frames are core/wield.js's fist frame (+y up the
// forearm, +z forward, the grip at the origin); the head helper is named 'Head'
// like the figure's head group (+y up, +z forward, origin at the top of the
// neck), so core/ui/dialogue.js frames the speaker's face the same way.
const _m = new T.Matrix4(), _q = new T.Quaternion(), _a = new T.Vector3(), _b = new T.Vector3(), _x = new T.Vector3(), _y = new T.Vector3(), _z = new T.Vector3();
function frameOn(bone, y, zHint, name, at) {
 _y.copy(y).normalize(); _z.copy(zHint).addScaledVector(_y, -zHint.dot(_y)).normalize(); _x.crossVectors(_y, _z);
 _m.makeBasis(_x, _y, _z); _q.setFromRotationMatrix(_m);
 const f = new T.Object3D(); f.name = name;
 bone.updateWorldMatrix(true, false);
 const wq = bone.getWorldQuaternion(new T.Quaternion());
 f.quaternion.copy(wq.invert().multiply(_q));
 if (at) f.position.copy(bone.worldToLocal(at.clone()));
 bone.add(f);
 return f;
}

// ---- Instances -----------------------------------------------------------------------
// look: {body: 'a'|'b', skin, hair (style id), hairColour, top, legs, feet} with hex colours.
export function create(look) {
 const name = fileFor(look.body), E = name && cache.get(name);
 if (!E?.gltf) return null;
 const root = SkeletonUtils.clone(E.gltf.scene); root.name = 'GLB body ' + name;
 root.updateMatrixWorld(true);
 const bones = {}, parts = {};
 let body = null;
 root.traverse(o => {
  if (o.isBone) bones[o.name] = o;
  if (o.isMesh) {
   o.castShadow = o.receiveShadow = true; o.userData.shared = true; o.userData.noOutline = true;
   if (o.name === 'body') body = o; else if (o.name.startsWith('part_')) parts[o.name.slice(5)] = o;
   if (o.isSkinnedMesh) o.frustumCulled = false;
  }
 });
 const meta = E.meta;
 body.material = bodyMaterial(body.material, meta.tintBase);
 for (const [id, p] of Object.entries(parts)) {
  const pm = meta.parts?.[id] || {};
  p.material = new T.MeshStandardMaterial({color: new T.Color().setRGB(...(pm.colour || [.5, .5, .5])), roughness: pm.kind === 'hair' ? .7 : .9, metalness: 0, side: pm.double ? T.DoubleSide : T.FrontSide});
  p.material.name = 'Body part';
  p.visible = false;
 }
 // Frames: the fist frames and the 'Head' helper (bind pose, root space).
 const W = n => bones[n]?.getWorldPosition(new T.Vector3());
 const fwd = new T.Vector3(0, 0, 1), up = new T.Vector3(0, 1, 0);
 const sockets = {};
 for (const s of ['R', 'L']) {
  const sock = bones['socket_hand_' + s], hand = bones['hand_' + s], fore = bones['forearm_' + s];
  if (sock && hand && fore) sockets['hand_' + s] = frameOn(sock, _a.subVectors(W('forearm_' + s), W('hand_' + s)), fwd, 'Grip ' + s);
 }
 for (const s of ['head', 'back', 'hips']) if (bones['socket_' + s]) sockets[s] = frameOn(bones['socket_' + s], up, fwd, 'Socket ' + s);
 if (bones.head) frameOn(bones.head, up, fwd, 'Head', W('head'));
 // Animation.
 const mixer = new T.AnimationMixer(root), A = {};
 for (const [k, c] of Object.entries(E.clips)) {
  if (k === 'hit') continue;
  const add = k === 'hitAdd', a = mixer.clipAction(c, root, add ? T.AdditiveAnimationBlendMode : T.NormalAnimationBlendMode);
  a.play(); a.setEffectiveWeight(0); a.timeScale = 0; A[add ? 'hit' : k] = a;
 }
 const clipMeta = meta.clips || {};
 const strideW = clipMeta.walk?.stride || 1.69, strideR = clipMeta.run?.stride || 3.09;
 const st = {phase: Math.random(), work: 0, guard: 0, g: 0, fall: 0, hold: 0, holding: false, offset: Math.random() * 9};
 const dur = k => A[k]?.getClip().duration || 1, contact = k => clipMeta[k]?.contactL || 0;
 const strikeClip = A.attack ? 'attack' : A.chop ? 'chop' : null;
 const impactT = strikeClip ? (clipMeta[strikeClip]?.impact ?? .45) * dur(strikeClip) : .3;
 const holder = new T.Group(); holder.name = 'Body'; holder.add(root);
 const ctrl = {
  name, meta, root, bones, parts, sockets, mixer, body, look: null, worn: new Set(),
  socket: id => sockets[id.replace(/^socket_/, '')] || null,
  // Show a part (hair_*, hood, cape, jerkin, or any authored part_<id>).
  wear(id, on = true) {
   if (!parts[id]) return false;
   parts[id].visible = on; on ? this.worn.add(id) : this.worn.delete(id);
   const hides = meta.parts?.[id]?.hides || [];
   for (const [pid, p] of Object.entries(parts)) if (hides.some(h => pid.startsWith(h))) p.visible = on ? false : this.worn.has(pid);
   return true;
  },
  // Attach any object (a rigid item) to a socket frame; returns it.
  attach(obj, socket) {const f = this.socket(socket); if (f) f.add(obj); return f ? obj : null},
  // Close the right hand round a held item (core/wield.js calls it).
  hold(on) {st.holding = !!on},
  dress(lk) {
   this.look = lk;
   const m = body.material;
   setTint(m, 'skin', lk.skin); setTint(m, 'top', lk.top); setTint(m, 'legs', lk.legs); setTint(m, 'feet', lk.feet);
   for (const id of Object.keys(parts)) if (id.startsWith('hair_') || id === 'hood' || id === 'cape') this.wear(id, false);
   const hair = HAIRS[lk.hair] ?? 'cropped';
   if (hair === 'hood') this.wear('hood'); else if (hair) this.wear('hair_' + hair);
   if (lk.cape === true || (lk.cape !== false && meta.parts?.cape?.default)) this.wear('cape');   // the modelled outfit shows unless the look asks for the cape
   for (const [id, p] of Object.entries(parts)) {
    const t = meta.parts?.[id]?.tint;
    if (t === 'hairColour') p.material.color.set(lk.hairColour);
    else if (t === 'top') p.material.color.set(id === 'cape' ? new T.Color(lk.top).multiplyScalar(.62) : lk.top);
   }
  },
  // Worn equipment by item id (the host view's gear): a part whose extras name the item.
  equip(gear) {
   const key = JSON.stringify(gear || null); if (key === this.gearKey) return; this.gearKey = key;
   for (const [id, pm] of Object.entries(meta.parts || {})) if (pm.item) this.wear(id, Object.values(gear || {}).some(g => (g?.id || g) === pm.item));
  },
  // Called by core/anim.js figure() with its motion state m (speed m.v, strike,
  // hurt) and the cues (channel, guard). Writes m.steps for footstep audio.
  drive(m, v, t, dt, cues = {}) {
   this.now = t;
   const moving = v > .35;
   st.g += ((moving ? 1 : 0) - st.g) * min(1, dt * 7);
   const run = ease((v - 3.6) / 1.6), S = mix(strideW, strideR, run);
   if (moving) st.phase += dt * v / S;
   const fall = floor(st.phase * 2);
   if (moving && fall !== st.fall) m.steps++;
   st.fall = fall;
   const ph = st.phase - floor(st.phase), g = st.g;
   const walking = g > .02;
   st.work += ((cues.channel && !walking ? 1 : 0) - st.work) * min(1, dt * 6);
   st.guard += ((cues.guard && !walking ? 1 : 0) - st.guard) * min(1, dt * 8);
   const set = (k, w, time) => {const a = A[k]; if (!a) return; a.setEffectiveWeight(w); if (time != null) a.time = time};
   // Defeat: the fall clip, once, over everything.
   if (m.defeat >= 0 && A.fall) {
    for (const k of Object.keys(A)) set(k, 0);
    set('fall', 1, min(t - m.defeat, dur('fall') - .001));
    mixer.update(0); return m;
   }
   set('fall', 0);
   const loco = k => ((ph + contact(k)) % 1) * dur(k);
   set('walk', g * (1 - run), loco('walk'));
   set('run', g * run, loco('run'));
   const still = 1 - g, guarded = A.guard ? st.guard : 0;
   set('guard', still * guarded, A.guard ? t % dur('guard') : 0);
   set('idle', still * (1 - guarded), A.idle ? (t + st.offset) % dur('idle') : 0);
   // Strike: the attack clip (or the chop), its wind-up compressed so the blow
   // lands 0.4 s after the host's strike event, then at its own pace. Channelled
   // work loops the chop, a blow about every 2.5 s.
   const e = t - m.strike;
   let atk = 0, at = 0;
   if (strikeClip && e >= 0 && e < .4 + dur(strikeClip) - impactT) {
    at = e < .4 ? impactT * e / .4 : impactT + (e - .4);
    atk = ease(e / .08) * (1 - ease((e - .75) / .3));
   }
   for (const k of ['attack', 'chop']) {set(k, 0); set(k + 'Up', 0)}
   if (atk > .001) {set(strikeClip, atk * 30 * (1 - g), at); set(strikeClip + 'Up', atk * 30 * g, at)}
   else if (st.work > .01 && A.chop) set('chop', st.work * 30, (t * 1.6) % dur('chop'));
   else if (st.work > .01 && A.attack) set('attack', st.work * 30, (t * 1.05 % 1) * dur('attack'));
   const h = t - m.hurt;
   set('hit', h >= 0 && h < dur('hit') ? 1 : 0, h >= 0 && h < dur('hit') ? h : 0);
   // A closed fist while holding.
   st.hold += ((st.holding ? 1 : 0) - st.hold) * min(1, dt * 10);
   set('grip_R', st.hold * 200, 0);
   mixer.update(0);
   return m;
  },
  dispose() {for (const o of [body, ...Object.values(parts)]) o.material.dispose(); mixer.stopAllAction(); mixer.uncacheRoot(root)}
 };
 holder.userData.body = ctrl;
 return holder;
}
// Look hair ids (core/ui/look.js HAIR) to the fitted styles; '' wears none.
export const HAIRS = {cropped: 'cropped', shaved: '', bald: '', hooded: 'hood', tied: 'tied', long: 'long', braided: 'tied', bun: 'bun', topknot: 'bun', crown: 'bun', swept: 'cropped', shaggy: 'cropped', loose: 'long', plait: 'tied'};
