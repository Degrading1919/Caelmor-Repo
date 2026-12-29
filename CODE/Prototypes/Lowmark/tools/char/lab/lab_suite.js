// EXPERIMENT: measurements for worn equipment, run inside lab.html (window.L). Used by lab_suite.mjs.
// Everything works on posed world positions in plain arrays, so a whole clip can be scanned instead of a few chosen moments.
const T = L.T;

// ---- Movements -------------------------------------------------------------------------------------------------------------
// [clip or clips, item right, item left]. `M:` is this folder of delivered models.
const M = 'glb:/research/asset_production/models/glb/';
export const MOVES = {
 idle: {idle: ['idle']}, walking: {walk: ['walk'], walk_2h: ['walk+carry_2h', 'iron_warhammer'], walk_shield: ['walk+carry_1h+carry_shield', 'iron_sword', 'iron_shield']},
 running: {run: ['run'], run_2h: ['run+carry_2h', 'iron_warhammer'], run_staff: ['run+carry_staff', 'timber_staff']},
 'one-handed': {ready_1h: ['ready_1h', 'iron_sword'], slash_1h: ['slash_1h', 'iron_sword'], impact_1h: ['impact_1h', 'iron_mace'], stab: ['stab', 'iron_dagger'], block: ['block', 'iron_sword', 'iron_shield']},
 'two-handed': {ready_2h: ['ready_2h', 'iron_warhammer'], slash_2h: ['slash_2h', 'iron_greatsword'], impact_2h: ['impact_2h', 'iron_warhammer'], thrust: ['thrust', 'iron_spear']},
 ranged: {bow: ['bow', '', 'timber_bow'], ready_xbow: ['ready_xbow', 'iron_crossbow'], crossbow: ['crossbow', 'iron_crossbow']},
 magic: {ready_staff: ['ready_staff', 'timber_staff'], cast_staff: ['cast_staff', 'timber_staff'], cast: ['cast']},
 gathering: {mine: ['mine', 'iron_pickaxe'], chop: ['chop'], rod_cast: ['rod_cast', 'rod_tool'], net_scoop: ['net_scoop', 'net_tool'], reap: ['reap', 'sickle_tool']},
 reactions: {hit: ['hit'], fall: ['fall']},
};
// Hand-set poses for movements the library has no clip for. Not animation: each is one still pose, always labelled STRESS.
// [bone, axis, degrees], applied parents first in the character's own axes (X its left, Y up, Z forward).
const both = (b, a, d) => [[b + '_L', a, d], [b + '_R', a, a === 'x' ? d : -d]];
export const STRESS = {
 overhead: [...both('shoulder', 'z', 18), ...both('upperarm', 'z', 118)],
 arms_out: [...both('upperarm', 'z', 42)],
 arms_crossed: [...both('upperarm', 'x', -62), ...both('upperarm', 'y', -34), ...both('forearm', 'y', -62)],
 elbows_full: [...both('upperarm', 'x', -48), ...both('forearm', 'x', -128)],
 arms_back: [...both('upperarm', 'x', 48)],
 crouch: [['hips', 'x', 14], ['spine', 'x', 12], ...both('thigh', 'x', -104), ...both('thigh', 'y', 14), ...both('shin', 'x', 118), ...both('foot', 'x', -28), ...both('upperarm', 'x', -40)],
 kneel: [['spine', 'x', 6], ['thigh_L', 'x', -88], ['shin_L', 'x', 88], ['thigh_R', 'x', 4], ['shin_R', 'x', 88], ['foot_R', 'x', 34]],
 high_step: [['thigh_L', 'x', -108], ['shin_L', 'x', 96], ['spine', 'x', 6]],
 lunge: [['thigh_L', 'x', -62], ['shin_L', 'x', 62], ['thigh_R', 'x', 38], ['shin_R', 'x', 12]],
 side_step: [['thigh_L', 'z', 34], ['thigh_R', 'z', -34], ['foot_L', 'z', -30], ['foot_R', 'z', 30]],
 bend: [['hips', 'x', 26], ['spine', 'x', 24], ['chest', 'x', 20], ...both('thigh', 'x', -26), ...both('upperarm', 'x', -40)],
 twist: [['spine', 'y', 18], ['chest', 'y', 24], ['neck', 'y', 14], ['head', 'y', 22]],
 head_turn: [['neck', 'y', 24], ['head', 'y', 36]], head_down: [['neck', 'x', 16], ['head', 'x', 24]], head_back: [['neck', 'x', -14], ['head', 'x', -20]],
};
const AX = {x: new T.Vector3(1, 0, 0), y: new T.Vector3(0, 1, 0), z: new T.Vector3(0, 0, 1)}, V = () => new T.Vector3(), Q = () => new T.Quaternion();
export function stress(h, name) {
 const c = h.userData.body, B = c.bones; for (const a of c.mixer._actions) a.setEffectiveWeight(0); for (const [k, q] of Object.entries(c.bind)) B[k].quaternion.copy(q);
 B.hips.position.copy(h.hip0); h.position.set(0, 0, 0); h.updateMatrixWorld(true);
 for (const [b, a, d] of STRESS[name]) {const o = B[b]; if (!o) throw Error('no bone ' + b); const p = o.parent.getWorldQuaternion(Q()), w = o.getWorldQuaternion(Q()); o.quaternion.copy(p.invert().multiply(Q().setFromAxisAngle(AX[a], d * Math.PI / 180)).multiply(w)); o.updateMatrixWorld(true)}
 // Stand the lowest point of the body on the ground.
 const P = posed(c.body); let y = 9; for (let i = 1; i < P.length; i += 3) y = Math.min(y, P[i]); h.position.y = -y; h.updateMatrixWorld(true);
}
// The hit reaction is stored as differences and played on top of another clip; here, on the idle pose.
function additive(h, name, t) {
 const B = h.userData.body.bones; L.pose(h, [['idle', 0]]);
 for (const tr of h.userData.body.acts[name].getClip().tracks) {const [bn, pr] = tr.name.split('.'), b = B[bn]; if (!b) continue; const v = (tr._lab ??= tr.createInterpolant()).evaluate(t); if (pr === 'quaternion') b.quaternion.multiply(new T.Quaternion().fromArray(v)); else if (pr === 'position') b.position.add(new T.Vector3().fromArray(v))} h.updateMatrixWorld(true);
}
export function setPose(h, key, t) {
 if (key.startsWith('STRESS ')) return stress(h, key.slice(7)); const c = h.userData.body; h.position.set(0, 0, 0); c.bones.hips.position.copy(h.hip0); if (key === 'hit') additive(h, 'hit', t); else L.pose(h, key.split('+').map(n => [n, t]));
 const w = c.bones.hips.getWorldPosition(V()); if (key !== 'fall') {h.position.set(-w.x, 0, -w.z); h.updateMatrixWorld(true)}
}
export const length = (h, key) => key.startsWith('STRESS ') ? 0 : h.userData.body.acts[key.split('+')[0]].getClip().duration;
export function body(n) {const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); L.seats(h); h.hip0 = h.userData.body.bones.hips.position.clone(); for (const [k, c] of Object.entries(COPIES[n] ?? {})) addCopy(h, k, c); return h}
// Corrected copies of clips, for the lab only: {body: {name: {from, bone, times, values}}}. The original clip is never changed.
export const COPIES = {};
// A mended clip keeps its name; the original then answers to `<name>_old`. `bones: {bone: values}` changes several joints at the same times.
function addCopy(h, name, c) {const A = h.userData.body.acts, K = A[c.from].getClip(), v = c.bones ?? {[c.bone]: c.values}; if (name === c.from) A[name + '_old'] = A[name]; const tr = K.tracks.map(x => {const b = x.name.replace(/\.quaternion$/, ''); return b !== x.name && v[b] ? new T.QuaternionKeyframeTrack(x.name, c.times, v[b]) : x.clone()}), clip = new T.AnimationClip(name, K.duration, tr); A[name] = {getClip: () => clip, setEffectiveWeight() {}}}

// Mend a two-handed clip between two good moments: the right arm turns evenly from one to the other in its own joints, and the left hand
// keeps its place on the haft (its pose against the right hand goes evenly from one to the other; shoulder and elbow follow it).
export function mend(h, name, t0, t1) {
 const B = h.userData.body.bones, A = h.userData.body.acts, src = A[name + '_old'] ? name + '_old' : name, arm = s => ['shoulder_', 'upperarm_', 'forearm_', 'hand_'].map(b => b + s), all = [...arm('R'), ...arm('L')], wq = b => B[b].getWorldQuaternion(Q()), wp = b => B[b].getWorldPosition(V()), D = length(h, src), N = Math.round(D * 60), times = [], bones = Object.fromEntries(all.map(b => [B[b].name, []]));
 const grab = t => {setPose(h, src, t); const q = wq('hand_R').invert(); return {loc: all.map(b => B[b].quaternion.clone()), p: wp('socket_hand_L').sub(wp('hand_R')).applyQuaternion(q), off: wp('hand_L').sub(wp('socket_hand_L')).applyQuaternion(wq('hand_L').invert()), q: q.clone().multiply(wq('hand_L'))}}, a = grab(t0), z = grab(t1); let miss = 0;
 const turn = (b, dq) => {const p = B[b].parent.getWorldQuaternion(Q()); B[b].quaternion.copy(p.clone().invert().multiply(dq).multiply(wq(b))); B[b].updateMatrixWorld(true)};
 for (let i = 0; i <= N; i++) {const t = D * i / N; setPose(h, src, t); times.push(+t.toFixed(5)); if (t > t0 && t < t1) {const x = (t - t0) / (t1 - t0), u = x * x * (3 - 2 * x); all.forEach((b, k) => B[b].quaternion.copy(a.loc[k]).slerp(z.loc[k], u)); h.updateMatrixWorld(true);
   const R = wq('hand_R'), hq = R.clone().multiply(a.q.clone().slerp(z.q, u)), goal = a.p.clone().lerp(z.p, u).applyQuaternion(R).add(wp('hand_R')).add(a.off.clone().applyQuaternion(hq)), S = wp('upperarm_L'), E = wp('forearm_L'), W = wp('hand_L'), l1 = E.distanceTo(S), l2 = W.distanceTo(E), to = goal.clone().sub(S), d = Math.min(to.length(), (l1 + l2) * .999), n = to.normalize(), pole = E.clone().sub(S); pole.addScaledVector(n, -pole.dot(n)).normalize(); const c = (l1 * l1 - l2 * l2 + d * d) / (2 * d), E2 = S.clone().addScaledVector(n, c).addScaledVector(pole, Math.sqrt(Math.max(0, l1 * l1 - c * c)));
   turn('upperarm_L', Q().setFromUnitVectors(E.sub(S).normalize(), E2.sub(S).normalize())); const E3 = wp('forearm_L'); turn('forearm_L', Q().setFromUnitVectors(wp('hand_L').sub(E3).normalize(), goal.clone().sub(E3).normalize())); B.hand_L.quaternion.copy(B.hand_L.parent.getWorldQuaternion(Q()).invert().multiply(hq)); h.updateMatrixWorld(true); miss = Math.max(miss, wp('hand_L').distanceTo(goal))}
  for (const b of all) bones[B[b].name].push(...B[b].quaternion.toArray().map(x => +x.toFixed(6)))}
 return {copy: {from: name, times, bones}, miss: Math.round(miss * 1000)};
}

// Move a two-handed hold as one piece: both hands and the haft shift by `by` metres [left, up, forward] and turn `roll` degrees round the haft
// and `tip` degrees round the body's left-right axis, all seen from the shoulders; the arms follow. Returns the reach still missing (mm) and the bend of each wrist (degrees).
const ARM = s => ['upperarm_', 'forearm_', 'hand_'].map(b => b + s), wQ = (h, b) => h.userData.body.bones[b].getWorldQuaternion(Q()), wP = (h, b) => h.userData.body.bones[b].getWorldPosition(V());
function aim(h, b, q) {const o = h.userData.body.bones[b]; o.quaternion.copy(o.parent.getWorldQuaternion(Q()).invert().multiply(q)); o.updateMatrixWorld(true)}
function armTo(h, s, goal, hq) {
 const [u, f, w] = ARM(s), S = wP(h, u), E = wP(h, f), W = wP(h, w), l1 = E.distanceTo(S), l2 = W.distanceTo(E), to = goal.clone().sub(S), far = to.length(), d = Math.min(far, (l1 + l2) * .998), n = to.normalize(), pole = E.clone().sub(S); pole.addScaledVector(n, -pole.dot(n)).normalize(); const c = (l1 * l1 - l2 * l2 + d * d) / (2 * d), E2 = S.clone().addScaledVector(n, c).addScaledVector(pole, Math.sqrt(Math.max(0, l1 * l1 - c * c)));
 aim(h, u, Q().setFromUnitVectors(E.clone().sub(S).normalize(), E2.sub(S).normalize()).multiply(wQ(h, u))); const E3 = wP(h, f); aim(h, f, Q().setFromUnitVectors(wP(h, w).sub(E3).normalize(), S.clone().addScaledVector(n, d).sub(E3).normalize()).multiply(wQ(h, f))); aim(h, w, hq); return Math.max(0, far - d);
}
export function regrip(h, {by = [0, 0, 0], roll = 0, tip = 0}, k = 1) {
 const o = h.items[0], left = wP(h, 'upperarm_L').sub(wP(h, 'upperarm_R')).setY(0).normalize(), up = V().set(0, 1, 0), fwd = left.clone().cross(up), sock = wP(h, 'socket_hand_R'), haft = o.localToWorld(V().set(0, 1, 0)).sub(o.localToWorld(V())).normalize(), T1 = Q().setFromAxisAngle(left, tip * k * Math.PI / 180).multiply(Q().setFromAxisAngle(haft, roll * k * Math.PI / 180)), mv = left.clone().multiplyScalar(by[0] * k).addScaledVector(up, by[1] * k).addScaledVector(fwd, by[2] * k);
 const want = ['R', 'L'].map(s => [s, wP(h, 'hand_' + s).sub(sock).applyQuaternion(T1).add(sock).add(mv), T1.clone().multiply(wQ(h, 'hand_' + s))]); let miss = 0; for (const [s, p, q] of want) miss = Math.max(miss, armTo(h, s, p, q)); h.updateMatrixWorld(true);
 return {miss: Math.round(miss * 1000), wrist: ['R', 'L'].map(s => wristBend(h, s))};
}
export const wristBend = (h, s) => {const r = (h.restWrist ??= {})[s] ??= (() => {const B = h.userData.body, a = B.bind['hand_' + s]; return a.clone()})(); return Math.round(2 * Math.acos(Math.min(1, Math.abs(h.userData.body.bones['hand_' + s].quaternion.dot(r)))) * 57.3)};
// The whole clip with that hold; `weight(t)` 0 to 1 says how much of it applies.
export function regripClip(h, name, how, weight = () => 1) {const B = h.userData.body.bones, D = length(h, name), N = Math.max(1, Math.round(D * 60)), all = ['shoulder_R', ...ARM('R'), 'shoulder_L', ...ARM('L')], times = [], bones = Object.fromEntries(all.map(b => [B[b].name, []])); let miss = 0; for (let i = 0; i <= N; i++) {const t = D * i / N, k = weight(t); setPose(h, name, t); times.push(+t.toFixed(5)); if (k > 0) miss = Math.max(miss, regrip(h, how, k).miss); for (const b of all) bones[B[b].name].push(...B[b].quaternion.toArray().map(x => +x.toFixed(6)))} return {copy: {from: name, grip: how, times, bones}, miss}}

// ---- Posed positions -------------------------------------------------------------------------------------------------------
export function posed(o, extra = 0) { // extra: distance along the rest normal, for outward directions
 const g = o.geometry, n = g.attributes.position.count, key = 'lab' + extra; let c = g.userData[key];
 if (!c) {const v = V(), m = V(), P = new Float32Array(n * 3), J = new Uint16Array(n * 4), W = new Float32Array(n * 4); for (let i = 0; i < n; i++) {v.fromBufferAttribute(g.attributes.position, i); if (extra) v.addScaledVector(m.fromBufferAttribute(g.attributes.normal, i), extra); if (o.isSkinnedMesh) {v.applyMatrix4(o.bindMatrix); let s = 0; for (let k = 0; k < 4; k++) {J[i * 4 + k] = g.attributes.skinIndex.getComponent(i, k); s += W[i * 4 + k] = g.attributes.skinWeight.getComponent(i, k)} for (let k = 0; k < 4; k++) W[i * 4 + k] /= s || 1} v.toArray(P, i * 3)} c = g.userData[key] = {P, J, W}}
 const {P, J, W} = c, out = new Float32Array(n * 3); o.updateWorldMatrix(true, false);
 if (!o.isSkinnedMesh) {const e = o.matrixWorld.elements; for (let i = 0; i < n * 3; i += 3) {const x = P[i], y = P[i + 1], z = P[i + 2]; for (let k = 0; k < 3; k++) out[i + k] = e[k] * x + e[4 + k] * y + e[8 + k] * z + e[12 + k]} return out}
 o.skeleton.update(); const E = o.skeleton.boneMatrices;
 for (let i = 0; i < n; i++) {const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2]; for (let k = 0; k < 4; k++) {const w = W[i * 4 + k]; if (!w) continue; const b = J[i * 4 + k] * 16; for (let a = 0; a < 3; a++) out[i * 3 + a] += w * (E[b + a] * x + E[b + 4 + a] * y + E[b + 8 + a] * z + E[b + 12 + a])}}
 return out;
}

// ---- Fitting limits: how far the skin moves out of a rigid plate that rides on one bone --------------------------------------
// For every skin point: its path in the frame of its zone's bone, over every movement. `out` is the largest move along the rest
// normal (a rigid plate must stand at least that far off), `slide` the largest move of any kind (how far the edge must overlap).
const ZONES = {chest: 'chest', spine: 'spine', hips: 'hips', upperarm: 'upperarm', forearm: 'forearm', thigh: 'thigh', shin: 'shin'}, NEXT = {upperarm: 'forearm', forearm: 'hand', thigh: 'shin', shin: 'foot'};
export function limits(h, keys, step = .06) {
 const c = h.userData.body, B = c.bones, mesh = c.body, n = mesh.geometry.attributes.position.count, inv = {}, frame = k => {const p = B[k].getWorldPosition(V()), q = B[k].getWorldQuaternion(Q()).invert(); return new T.Matrix4().compose(V(), q, new T.Vector3(1, 1, 1)).multiply(new T.Matrix4().makeTranslation(-p.x, -p.y, -p.z))};
 setPose(h, 'STRESS rest0', 0); const R = posed(mesh), RN = posed(mesh, .01), ids = [], bone = k => B[k].getWorldPosition(V());
 // Zones by rest position: limbs by nearest bone segment, trunk by height.
 const seg = {}; for (const k of Object.keys(NEXT)) for (const s of 'LR') seg[k + '_' + s] = [bone(`${k}_${s}`), bone(`${NEXT[k]}_${s}`)]; const yH = bone('hips').y, yS = bone('spine').y, yC = bone('chest').y, yN = bone('neck').y, p = V(), nn = V(), cp = V(), yHd = bone('head').y;
 for (let i = 0; i < n; i++) {p.fromArray(R, i * 3); nn.fromArray(RN, i * 3).sub(p).normalize(); let best = null, bd = 9, u = 0; for (const [k, [a, b]] of Object.entries(seg)) {const d = b.clone().sub(a), t = p.clone().sub(a).dot(d) / d.lengthSq(); if (t < -.05 || t > 1.0) continue; const q = cp.copy(a).addScaledVector(d, Math.max(0, Math.min(1, t))).distanceTo(p); if (q < bd && q < (k.startsWith('thigh') ? .16 : .1)) {bd = q; best = k; u = t}}
  const face = Math.abs(nn.z) > Math.abs(nn.x) ? nn.z > 0 ? 'front' : 'back' : (nn.x > 0) === (p.x > 0) ? 'outer' : 'inner'; let z = null, fr = null;
  if (best) {const k = best.split('_')[0]; fr = best; z = `${k} ${u < .2 ? 'top fifth' : u < .8 ? 'middle' : 'bottom fifth'} ${face}`} else if (p.y > yHd || (Math.abs(p.x) > .24 && p.y < yC)) continue; else if (p.y > yN - .02) {fr = 'chest'; z = `neck base ${face}`} else if (p.y > yC) {fr = 'chest'; z = `${Math.abs(p.x) > .115 ? 'shoulder slope and armpit' : 'upper chest'} ${face}`} else if (p.y > yS) {fr = 'chest'; z = `waist and ribs ${face}`} else if (p.y > yH - .16) {fr = 'hips'; z = `hips ${face}`} else continue; ids.push([i, fr, z])}
 const F = {}; for (const [, f] of ids) F[f] ??= frame(f); const rest = ids.map(([i, f]) => p.fromArray(R, i * 3).applyMatrix4(F[f]).toArray()), nor = ids.map(([i, f], k) => p.fromArray(RN, i * 3).applyMatrix4(F[f]).toArray().map((x, a) => (x - rest[k][a]) / .01)), out = new Float32Array(ids.length), sl = new Float32Array(ids.length), who = [];
 for (const key of keys) {const D = length(h, key); for (let t = 0; t <= D; t += D ? step : 1) {setPose(h, key, t); const X = posed(mesh), G = {}; for (const f in F) G[f] = frame(f); ids.forEach(([i, f], k) => {p.fromArray(X, i * 3).applyMatrix4(G[f]); const d = [p.x - rest[k][0], p.y - rest[k][1], p.z - rest[k][2]], o = d[0] * nor[k][0] + d[1] * nor[k][1] + d[2] * nor[k][2], a = Math.hypot(...d); if (o > out[k]) {out[k] = o; who[k] = key} if (a > sl[k]) sl[k] = a})}}
 const Z = {}; ids.forEach(([, , z], k) => (Z[z] ??= []).push(k)); const q = (a, f) => {const s = [...a].sort((x, y) => x - y); return Math.round(1000 * s[Math.min(s.length - 1, Math.floor(s.length * f))])};
 return Object.fromEntries(Object.entries(Z).filter(([, a]) => a.length > 7).map(([z, a]) => {const w = {}; for (const k of a) if (out[k] > .005) w[who[k]] = (w[who[k]] || 0) + 1; return [z, {n: a.length, out50: q(a.map(k => out[k]), .5), out95: q(a.map(k => out[k]), .95), slide95: q(a.map(k => sl[k]), .95), by: Object.entries(w).sort((x, y) => y[1] - x[1])[0]?.[0] ?? '-'}]}));
}
STRESS.rest0 = []; Object.defineProperty(STRESS, 'rest0', {enumerable: false});
// Largest joint bends over a list of movements, degrees between the two bone directions (0 is straight).
export function bends(h, keys, step = .04) {
 const B = h.userData.body.bones, w = k => B[k].getWorldPosition(V()), dir = (a, b) => w(b).sub(w(a)).normalize(), deg = (a, b) => Math.round(a.angleTo(b) * 57.2958), o = {}, up = (k, v, key) => {if (!(o[k]?.[0] >= v)) o[k] = [v, key]};
 for (const key of keys) {const D = length(h, key); for (let t = 0; t <= D; t += D ? step : 1) {setPose(h, key, t); const trunk = dir('hips', 'neck'); for (const s of 'LR') {const ua = dir('upperarm_' + s, 'forearm_' + s), th = dir('thigh_' + s, 'shin_' + s); up('elbow bend', deg(ua, dir('forearm_' + s, 'hand_' + s)), key); up('arm lifted from hanging', 180 - deg(ua, trunk), key); up('knee bend', deg(th, dir('shin_' + s, 'foot_' + s)), key); up('thigh lifted from straight', 180 - deg(th, trunk), key)} up('neck and head against trunk', deg(dir('neck', 'head'), trunk), key)}}
 return o;
}

// ---- The worn test ---------------------------------------------------------------------------------------------------------
// Every piece is split into its separate shells (a plate, a strap, a cloth panel). At rest we note which shells lie over which
// points; in each pose we look for: skin or a lower layer that has come out through the shell that covered it, places where the skin
// was removed and nothing covers it any more, rigid shells whose edges change length, and held items cutting into worn pieces.
const avgNormals = g => {if (g.userData.avg) return; const P = g.attributes.position, N = g.attributes.normal, m = new Map(), id = new Uint32Array(P.count), sum = [], first = []; for (let i = 0; i < P.count; i++) {const k = [P.getX(i), P.getY(i), P.getZ(i)].map(x => Math.round(x * 1e4)).join(); let j = m.get(k); if (j === undefined) {j = first.length; m.set(k, j); first.push(i); sum.push([0, 0, 0])} id[i] = j; sum[j][0] += N.getX(i); sum[j][1] += N.getY(i); sum[j][2] += N.getZ(i)}
 for (const s of sum) {const l = Math.hypot(...s) || 1; s[0] /= l; s[1] /= l; s[2] /= l} g.userData.avg = {id, first, sum}; const n2 = new Float32Array(P.count * 3); for (let i = 0; i < P.count; i++) n2.set(sum[id[i]], i * 3); g.userData.smooth = n2};
function posedOut(o) {const g = o.geometry; avgNormals(g); if (!g.userData.outGeo) {const c = new T.BufferGeometry(); for (const k of ['position', 'skinIndex', 'skinWeight']) if (g.attributes[k]) c.setAttribute(k, g.attributes[k]); c.setAttribute('normal', new T.BufferAttribute(g.userData.smooth, 3)); g.userData.outGeo = c} return posed({geometry: g.userData.outGeo, isSkinnedMesh: o.isSkinnedMesh, bindMatrix: o.bindMatrix, skeleton: o.skeleton, matrixWorld: o.matrixWorld, updateWorldMatrix: (...a) => o.updateWorldMatrix(...a)}, .01)}
function shells(o) {
 const g = o.geometry; if (g.userData.shells) return g.userData.shells; avgNormals(g); const {id, first} = g.userData.avg, I = g.index, up = first.map((_, i) => i), find = x => {while (up[x] !== x) x = up[x] = up[up[x]]; return x}; for (let f = 0; f < I.count; f += 3) {const a = find(id[I.getX(f)]); for (const k of [1, 2]) up[find(id[I.getX(f + k)])] = a}
 const no = new Map(), of = first.map((_, i) => {const r = find(i); if (!no.has(r)) no.set(r, no.size); return no.get(r)}), part = g.attributes._part, cnt = [...no].map(() => ({v: 0, metal: 0})); first.forEach((v, i) => {const c = cnt[of[i]]; c.v++; if (part && Math.round(part.getX(v)) === 0) c.metal++});
 const J = g.attributes.skinIndex, W = g.attributes.skinWeight, edges = cnt.map(() => new Map()); for (let f = 0; f < I.count; f += 3) for (const [a, b] of [[0, 1], [1, 2], [2, 0]]) {const x = I.getX(f + a), y = I.getX(f + b), p = id[x], q = id[y]; edges[of[p]].set(Math.min(p, q) * 1e6 + Math.max(p, q), [x, y])}
 const names = o.isSkinnedMesh ? o.skeleton.bones.map(b => b.name.replace('mixamorig', '')) : ['head']; const list = cnt.map((c, k) => {const w = {}; first.forEach((v, i) => {if (of[i] !== k) return; if (!J) {w.head = (w.head || 0) + 1; return} for (let q = 0; q < 4; q++) {const x = W.getComponent(v, q); if (x > .01) {const n = names[J.getComponent(v, q)]; w[n] = (w[n] || 0) + x}}}); const bones = Object.entries(w).sort((a, b) => b[1] - a[1]).filter(x => x[1] > c.v * .02).map(([n, x]) => `${n} ${Math.round(100 * x / c.v)}%`); return {n: c.v, metal: part ? c.metal > c.v * .5 : null, bones, edges: [...edges[k].values()]}});
 return g.userData.shells = {of, list};
}
// A grid of triangles for short rays.
class Grid {
 constructor(cell = .04) {this.c = cell; this.m = new Map(); this.t = []; this.o = []}
 key(x, y, z) {return ((x + 512) << 20) | ((y + 512) << 10) | (z + 512)}
 add(P, a, b, c, owner) {const k = this.o.length, C = this.c, t = [P[a * 3], P[a * 3 + 1], P[a * 3 + 2], P[b * 3], P[b * 3 + 1], P[b * 3 + 2], P[c * 3], P[c * 3 + 1], P[c * 3 + 2]]; this.t.push(...t); this.o.push(owner); const lo = [0, 1, 2].map(i => Math.floor(Math.min(t[i], t[i + 3], t[i + 6]) / C)), hi = [0, 1, 2].map(i => Math.floor(Math.max(t[i], t[i + 3], t[i + 6]) / C)); for (let x = lo[0]; x <= hi[0]; x++) for (let y = lo[1]; y <= hi[1]; y++) for (let z = lo[2]; z <= hi[2]; z++) {const q = this.key(x, y, z), l = this.m.get(q); l ? l.push(k) : this.m.set(q, [k])}}
 // Nearest hit within far; `ok(owner)` picks targets. Returns [distance, owner] or null.
 ray(p, d, far, ok) {
  let best = null; const C = this.c, seen = new Set(), n = Math.ceil(far / C * 2); for (let s = 0; s <= n; s++) {const u = far * s / n; const q = this.key(Math.floor((p[0] + d[0] * u) / C), Math.floor((p[1] + d[1] * u) / C), Math.floor((p[2] + d[2] * u) / C)); if (seen.has(q)) continue; seen.add(q);
   for (const k of this.m.get(q) || []) {const w = this.o[k]; if (!ok(w)) continue; const T0 = this.t, i = k * 9, e1x = T0[i + 3] - T0[i], e1y = T0[i + 4] - T0[i + 1], e1z = T0[i + 5] - T0[i + 2], e2x = T0[i + 6] - T0[i], e2y = T0[i + 7] - T0[i + 1], e2z = T0[i + 8] - T0[i + 2], px = d[1] * e2z - d[2] * e2y, py = d[2] * e2x - d[0] * e2z, pz = d[0] * e2y - d[1] * e2x, det = e1x * px + e1y * py + e1z * pz; if (Math.abs(det) < 1e-12) continue; const tx = p[0] - T0[i], ty = p[1] - T0[i + 1], tz = p[2] - T0[i + 2], a = (tx * px + ty * py + tz * pz) / det; if (a < 0 || a > 1) continue; const qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, b = (d[0] * qx + d[1] * qy + d[2] * qz) / det; if (b < 0 || a + b > 1) continue; const r = (e2x * qx + e2y * qy + e2z * qz) / det; if (r > 1e-5 && r <= far && (!best || r < best[0])) best = [r, w]}} return best;
 }
}
const boneName = (o, v) => {const g = o.geometry; if (!g.attributes.skinIndex) return 'head'; let b = 0, w = -1; for (let k = 0; k < 4; k++) {const x = g.attributes.skinWeight.getComponent(v, k); if (x > w) {w = x; b = g.attributes.skinIndex.getComponent(v, k)}} return o.skeleton.bones[b].name.replace('mixamorig', '')};
export async function dress(h, urls) {setPose(h, 'STRESS rest0', 0); h.position.set(0, 0, 0); h.updateMatrixWorld(true); const M = h.userData.body.body; if (h.fullIndex) {M.geometry.setIndex(h.fullIndex); h.fullIndex = null} await L.wear(h, urls); const c = L.cover(h, true); const S = h.suite = {pieces: h.worn, shells: [], pts: []};
 h.worn.forEach((o, i) => {const s = shells(o); s.list.forEach((x, k) => S.shells.push({...x, piece: i, k, label: `${o.name.replace(/_(fe)?male$/, '')}#${k} ${x.bones[0]?.split(' ')[0] ?? ''}`}))}); S.base = []; let n = 0; h.worn.forEach((o, i) => {S.base[i] = n; n += shells(o).list.length});
 // Points to watch: skin still drawn or removed, and every piece vertex, each with the shells that lie over it at rest.
 const {G, P, O} = scene(h); h.weld.forEach(({i}, k) => {if (h.cov[k]) S.pts.push({o: -1, v: i, deep: !!h.deep[k], shell: -1})}); h.worn.forEach((o, i) => {const s = shells(o); o.geometry.userData.avg.first.forEach((v, j) => S.pts.push({o: i, v, shell: S.base[i] + s.of[j]}))});
 for (const q of S.pts) {const [p, d] = at(P, O, q), over = new Set(); let from = 0; for (let r = 0; r < 4; r++) {const t = G.ray(p.map((x, a) => x + d[a] * from), d, .07 - from, w => w !== q.shell && !over.has(w)); if (!t) break; over.add(t[1])} q.over = over} S.pts = S.pts.filter(q => q.over.size); S.rest = S.shells.map(s => lens(P[s.piece], s)); return c}
const at = (P, O, q) => {const a = q.o < 0 ? P.skin : P[q.o], b = q.o < 0 ? O.skin : O[q.o], i = q.v * 3, d = [b[i] - a[i], b[i + 1] - a[i + 1], b[i + 2] - a[i + 2]], l = Math.hypot(...d) || 1; return [[a[i], a[i + 1], a[i + 2]], d.map(x => x / l)]};
const lens = (P, s) => s.edges.map(([a, b]) => Math.hypot(P[a * 3] - P[b * 3], P[a * 3 + 1] - P[b * 3 + 1], P[a * 3 + 2] - P[b * 3 + 2]));
function scene(h) {const G = new Grid(), P = [], O = [], S = h.suite; h.worn.forEach((o, i) => {P[i] = posed(o); O[i] = posedOut(o); const I = o.geometry.index, {id} = o.geometry.userData.avg, s = shells(o); for (let f = 0; f < I.count; f += 3) {const a = I.getX(f); G.add(P[i], a, I.getX(f + 1), I.getX(f + 2), S.base[i] + s.of[id[a]])}}); const b = h.userData.body.body; P.skin = posed(b); O.skin = posedOut(b); return {G, P, O}}
// One pose. `far` finds: {skin, layers, open, stretch, item}.
export function check(h, items = true) {
 const S = h.suite, {G, P, O} = scene(h), r = {skin: {n: 0, mm: 0}, layers: {}, open: 0, stretch: {}, item: {n: 0}}, name = w => S.shells[w].label;
 for (const q of S.pts) {const [p, d] = at(P, O, q), up = G.ray(p, d, .09, w => w !== q.shell); if (up) continue; if (q.deep) {if (q.finger ??= /Hand(Index|Thumb|Middle|Mitten)|^x_.*Hand|hand_/.test(boneName(h.userData.body.body, q.v))) continue; const c = G.ray(p, d, .2, () => true); if (!c) {r.open++; (r.openAt ??= {})[boneName(h.userData.body.body, q.v)] = ((r.openAt)[boneName(h.userData.body.body, q.v)] || 0) + 1} continue}
  const dn = G.ray(p, d.map(x => -x), .035, w => q.over.has(w)); if (!dn || dn[0] < .002) continue; const mm = Math.round(dn[0] * 1000); if (q.o < 0) {r.skin.n++; if (mm > r.skin.mm) Object.assign(r.skin, {mm, at: p.map(x => +x.toFixed(2)), bone: boneName(h.userData.body.body, q.v), through: name(dn[1])})} else {const k = `${name(q.shell)} through ${name(dn[1])}`, l = r.layers[k] ??= {n: 0, mm: 0}; l.n++; if (mm > l.mm) Object.assign(l, {mm, at: p.map(x => +x.toFixed(2)), bone: boneName(S.pieces[q.o], q.v)})}}
 S.shells.forEach((s, k) => {if (s.metal === false) return; const L0 = S.rest[k], L1 = lens(P[s.piece], s), a = []; for (let i = 0; i < L0.length; i++) if (L0[i] > .004) a.push(L1[i] / L0[i]); if (a.length < 3) return; a.sort((x, y) => x - y); const lo = a[Math.floor(a.length * .05)], hi = a[Math.floor(a.length * .95)]; if (lo < .95 || hi > 1.05) r.stretch[s.label] = [+lo.toFixed(2), +hi.toFixed(2)]});
 if (items && h.items?.length) {const hand = ['L', 'R'].map(s => h.userData.body.bones['socket_hand_' + s].getWorldPosition(V())), a = V(), b = V(); for (const o of h.items) o.traverse(m => {if (!m.isMesh || !m.geometry.index) return; const X = m.geometry.index, A = m.geometry.attributes.position, st = Math.max(3, 3 * Math.floor(X.count / 3 / 900)); for (let f = 0; f < X.count; f += st) for (const [i, j] of [[0, 1], [1, 2]]) {m.localToWorld(a.fromBufferAttribute(A, X.getX(f + i))); m.localToWorld(b.fromBufferAttribute(A, X.getX(f + j))); if (hand.some(q => q.distanceTo(a) < .13 || q.distanceTo(b) < .13)) continue; const l = a.distanceTo(b); if (l < 1e-4) continue; const t = G.ray(a.toArray(), b.clone().sub(a).divideScalar(l).toArray(), l, () => true); if (t) {r.item.n++; const k = S.shells[t[1]].label.split('#')[0]; (r.item.on ??= {})[k] = (r.item.on[k] || 0) + 1; r.item.at ??= a.toArray().map(x => +x.toFixed(2)); const p = m.worldToLocal(a.clone().addScaledVector(b.clone().sub(a).normalize(), t[0])), w = m.geometry.attributes._part ? Math.round(m.geometry.attributes._part.getX(X.getX(f + i))) : 0, e = ((r.item.spots ??= {})[`${o.children[0]?.name || 'item'} part ${w} on ${S.shells[t[1]].label}`] ??= [9, -9, 9, -9]); e[0] = Math.min(e[0], p.x); e[1] = Math.max(e[1], p.x); e[2] = Math.min(e[2], p.y); e[3] = Math.max(e[3], p.y)}}})}
 return r;
}
const score = r => r.skin.n * 3 + r.open + Object.values(r.layers).reduce((a, b) => a + b.n, 0) * .5 + r.item.n * .5;
// A whole movement: every `step` seconds, the worst of each finding with its moment.
export function scan(h, key, step = .08) {
 const D = length(h, key), out = {frames: 0, skin: {n: 0, mm: 0}, layers: {}, open: {n: 0}, stretch: {}, item: {n: 0}, worst: 0, sWorst: -1}; for (let t = 0; t <= D + 1e-6; t += D ? step : 1) {setPose(h, key, t); const r = check(h), T1 = +t.toFixed(2); out.frames++; const s = score(r); if (s > out.sWorst) {out.sWorst = s; out.worst = T1}
  if (r.skin.n > out.skin.n || (r.skin.n === out.skin.n && r.skin.mm > out.skin.mm)) out.skin = {...r.skin, t: T1}; if (r.open > out.open.n) out.open = {n: r.open, t: T1, at: r.openAt}; if (r.item.n > out.item.n) out.item = {...r.item, t: T1}; for (const [k, l] of Object.entries(r.layers)) if (!(out.layers[k]?.n >= l.n)) out.layers[k] = {...l, t: T1}; for (const [k, [lo, hi]] of Object.entries(r.stretch)) {const o = out.stretch[k] ??= {lo: 1, hi: 1}; if (lo < o.lo) {o.lo = lo; o.t = T1} if (hi > o.hi) {o.hi = hi; o.t = T1}}}
 return out;
}
// Pictures: four sides of one pose, drawn into a sheet row.
export function shoot(h, g, y, W, text, views = [[-1.7, .5, 3.4], [3.6, .4, .5], [1.2, .6, -3.6], [-3, 1.4, 1.4]]) {
 const X = posed(h.userData.body.body), lo = [9, 9, 9], hi = [-9, -9, -9]; for (let i = 0; i < X.length; i++) {const a = i % 3; if (X[i] < lo[a]) lo[a] = X[i]; if (X[i] > hi[a]) hi[a] = X[i]} const m = new T.Vector3(...lo.map((x, a) => (x + hi[a]) / 2)), fov = Math.max(28, Math.min(46, 2 * Math.atan((Math.max(hi[1] - lo[1], .8 * Math.hypot(hi[0] - lo[0], hi[2] - lo[2])) / 2 + .12) / 3.75) * 57.3));
 views.forEach((d, q) => {view([m.x + d[0], m.y + d[1], m.z + d[2]], [m.x, m.y, m.z], fov); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, q * W, y, W, W)}); g.fillStyle = '#fff'; g.font = '14px Arial'; g.fillText(text, 6, y + 16);
}

// A close look at one spot, from outside the body.
export function closeup(h, g, x, y, W, at, text) {const c = h.userData.body.bones.chest.getWorldPosition(V()), a = new T.Vector3(...at), d = a.clone().sub(new T.Vector3(c.x, a.y, c.z)); if (d.length() < .02) d.set(0, 0, 1); d.normalize().multiplyScalar(1.5); d.y += .45; view([a.x + d.x, a.y + d.y, a.z + d.z], at, 15); L.r.render(L.s, L.cam); g.drawImage(L.r.domElement, x, y, W, W); g.strokeStyle = '#ff5'; g.beginPath(); g.arc(x + W / 2, y + W / 2, 16, 0, 7); g.stroke(); g.fillStyle = '#fff'; g.font = '12px Arial'; text.forEach((t, i) => g.fillText(t, x + 5, y + 14 + 14 * i))}
// The worst findings of a run, one per kind and place, for close-ups and the written list.
export function worst(moves, max = 12) {
 const f = []; for (const [k, m] of Object.entries(moves)) {if (m.skin.n > 1 && m.skin.mm > 3) f.push({kind: 'skin', what: `skin (${m.skin.bone}) through ${m.skin.through}`, n: m.skin.n, mm: m.skin.mm, at: m.skin.at, t: m.skin.t, move: k}); for (const [w, l] of Object.entries(m.layers)) if (l.n > 3 && l.mm > 4) f.push({kind: 'layer', what: w, n: l.n, mm: l.mm, at: l.at, t: l.t, move: k}); if (m.item.n > 5) f.push({kind: 'item', what: 'held item cuts ' + Object.keys(m.item.on).join(', '), n: m.item.n, mm: 0, at: m.item.at, t: m.item.t, move: k})}
 const best = new Map(); for (const x of f) {const k = x.kind + x.what + (x.kind === 'item' ? x.move : ''), b = best.get(k); if (!b || x.n * (x.mm + 5) > b.n * (b.mm + 5)) best.set(k, {...x, moves: (b?.moves || 0) + 1}); else b.moves++} return [...best.values()].sort((a, b) => b.n * (b.mm + 5) - a.n * (a.mm + 5)).slice(0, max);
}
// Which hair each head piece can sit over: share of the hair outside the head piece's shell, looking out from the head's middle.
export function hairUnder(h) {const [head, hair] = h.worn, c = h.userData.body.bones.socket_head.getWorldPosition(V()).add(new T.Vector3(0, .0, .0)), G = new Grid(), P = posed(head), I = head.geometry.index, H = posed(hair); for (let f = 0; f < I.count; f += 3) G.add(P, I.getX(f), I.getX(f + 1), I.getX(f + 2), 0); let out = 0, under = 0, n = 0; const top = c.y + .02; for (let i = 0; i < H.length; i += 3) {n++; const d = [H[i] - c.x, H[i + 1] - c.y, H[i + 2] - c.z], l = Math.hypot(...d), u = d.map(x => x / l), t = G.ray([c.x, c.y, c.z], u, .5, () => true); if (!t) continue; if (t[0] < l - .002) out++; else under++} return {out: +(out / n).toFixed(2), under: +(under / n).toFixed(2), open: +((n - out - under) / n).toFixed(2)}}

// ---- Speed ------------------------------------------------------------------------------------------------------------------
// Crowds of one outfit in several builds, all prepared before the clock starts so their order can be shuffled.
// `x2`, `x4`: the merged outfit with every triangle split, which shows what triangles alone cost at the same number of draws.
const COPY = (a, i) => {const o = []; for (let k = 0; k < a.itemSize; k++) o.push(a.getComponent(i, k)); return o};
function split(g) {const A = g.attributes, I = g.index, out = {}, idx = [], mid = new Map(), P = A.position; for (const k in A) out[k] = [...A[k].array]; let n = P.count; const m = (a, b) => {const k = Math.min(a, b) * 1e6 + Math.max(a, b); if (!mid.has(k)) {for (const q in A) {const x = COPY(A[q], a), y = COPY(A[q], b); out[q].push(...(/skin/.test(q) ? x : x.map((v, i) => (v + y[i]) / 2)))} mid.set(k, n++)} return mid.get(k)}, d = (a, b) => (P.getX(a) - P.getX(b)) ** 2 + (P.getY(a) - P.getY(b)) ** 2 + (P.getZ(a) - P.getZ(b)) ** 2;
 for (let f = 0; f < I.count; f += 3) {let t = [I.getX(f), I.getX(f + 1), I.getX(f + 2)]; const l = [d(t[0], t[1]), d(t[1], t[2]), d(t[2], t[0])], k = l.indexOf(Math.max(...l)); t = [t[k], t[(k + 1) % 3], t[(k + 2) % 3]]; const q = m(t[0], t[1]); idx.push(t[0], q, t[2], q, t[1], t[2])} const r = new T.BufferGeometry(); for (const k in A) r.setAttribute(k, new T.BufferAttribute(new A[k].array.constructor(out[k]), A[k].itemSize, A[k].normalized)); r.setIndex(idx); return r}
// ---- Painted pieces -----------------------------------------------------------------------------------------------------------
// The texture thread's finish (textures/samples/view.html): one small reflection of sky, horizon and ground without the sun, used for shine only.
const envs = new Map(); let pmrem;
function reflection(c) {if (envs.has(c)) return envs.get(c); const e = new T.Scene(), sky = new T.Color(c.sky).multiplyScalar(c.hemiI * .62), gr = new T.Color(c.ground).multiplyScalar(c.hemiI * .24);
 e.add(new T.Mesh(new T.SphereGeometry(5, 48, 32), new T.ShaderMaterial({side: T.BackSide, uniforms: {a: {value: sky}, b: {value: gr}}, vertexShader: 'varying vec3 n;void main(){n=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'uniform vec3 a,b;varying vec3 n;void main(){vec3 m=normalize(n);float h=m.y;vec3 k=mix(b,a*.62,smoothstep(-.06,.10,h));k=mix(k,a*1.25,smoothstep(.10,.75,h));k*=1.-.45*exp(-pow((h-.02)/.10,2.));gl_FragColor=vec4(k,1.);}'})));
 pmrem ??= new T.PMREMGenerator(L.r); const t = pmrem.fromScene(e, 0, .1, 100, {size: 64}).texture; envs.set(c, t); return t}
// mode 'reflect': color map, roughness and metal map, reflection. mode 'flat': the color map alone, no metal.
function painted(map, orm, mode, c) {const m = new T.MeshStandardMaterial({map, side: T.DoubleSide, roughness: .62, metalness: 0}); if (mode === 'reflect') {m.roughnessMap = m.metalnessMap = orm; m.roughness = 1; m.metalness = .75; m.envMap = reflection(c); m.envMapIntensity = 1; m.onBeforeCompile = x => {x.fragmentShader = x.fragmentShader.replace('#include <lights_fragment_maps>', T.ShaderChunk.lights_fragment_maps.replace(/iblIrradiance \+= getIBLIrradiance\([^;]*;/, '') + '\nradiance *= mix(.55, 1., metalnessFactor);')}; m.customProgramCacheKey = () => 'reflect-only'} return m}
const paints = new Map();
export function finish(h, mode = 'reflect', c = NEUTRAL) {for (const o of h.worn) {const src = o.userData.src ??= o.material; if (!src.map) continue; const k = [src.uuid, mode, c.sun].join(); if (!paints.has(k)) paints.set(k, painted(src.map, src.metalnessMap, mode, c)); o.material = paints.get(k)}}
// All five pieces on one 2048 sheet, so a merged set needs one material.
function mergePainted(h, keep, mode) {if (!keep.sheet) {const im = h.worn.map(o => o.material.map.image), at = [], order = im.map((x, i) => i).sort((a, b) => im[b].width - im[a].width); let x = 0, y = 0, row = 0; for (const i of order) {if (x + im[i].width > 2048) {x = 0; y += row; row = 0} at[i] = [x, y]; x += im[i].width; row = Math.max(row, im[i].height)}
  const sheet = (k, srgb) => {const v = document.createElement('canvas'); v.width = v.height = 2048; const g = v.getContext('2d'); h.worn.forEach((o, i) => g.drawImage(o.material[k].image, at[i][0], at[i][1], im[i].width, im[i].height)); const t = new T.CanvasTexture(v); t.flipY = false; t.anisotropy = 4; if (srgb) t.colorSpace = T.SRGBColorSpace; return t};
  const uv = h.worn.flatMap((o, i) => {const a = o.geometry.attributes.uv, r = []; for (let q = 0; q < a.count; q++) r.push((at[i][0] + a.getX(q) * im[i].width) / 2048, (at[i][1] + a.getY(q) * im[i].height) / 2048); return r}); keep.sheet = {map: sheet('map', true), orm: sheet('metalnessMap'), uv: new T.Float32BufferAttribute(uv, 2), mats: {}};
  for (const o of h.worn) if (!o.geometry.attributes.color) o.geometry.setAttribute('color', new T.Float32BufferAttribute(new Float32Array(o.geometry.attributes.position.count * 3).fill(1), 3))}
 const q = keep.sheet; q.geo = L.mergeWorn(h, q.geo); q.geo.setAttribute('uv', q.uv); h.worn[0].material = q.mats[mode] ??= painted(q.map, q.orm, mode, GAME)}
// Kinds: bare; pieces, merged (x2, x4 triangles, noshadow) without textures; p_flat, p_reflect painted pieces; m_flat, m_reflect painted and merged.
export async function crowd(n, urls, kinds, max, sword, paint) {
 const pools = {}, keep = {}; for (const k of kinds) {const hs = pools[k] = []; for (let i = 0; i < max; i++) {const h = L.make(n); h.updateMatrixWorld(true); L.restOf(h); L.prep(h); L.seats(h); if (k !== 'bare') {const pt = /^[pm]_/.test(k); await L.wear(h, pt ? paint : urls); const M = h.userData.body.body; if (!keep.skin) {L.cover(h, true); keep.skin = M.geometry} else M.geometry = keep.skin; if (k[1] === '_' && k[0] === 'p') finish(h, k.slice(2), GAME); else if (pt) mergePainted(h, keep, k.slice(2)); else if (k !== 'pieces') {keep.merged = L.mergeWorn(h, keep.merged); if (k === 'x2' || k === 'x4') {keep.x2 ??= split(keep.merged); if (k === 'x4') keep.x4 ??= split(keep.x2); h.worn[0].geometry = keep[k]}} if (k === 'noshadow') h.traverse(o => {o.castShadow = false}); if (sword) await L.equip(h, sword, '')} h.position.set((i % 10 - 4.5) * 1.5, 0, (Math.floor(i / 10) - 4.5) * 1.5); h.m = {v: 0, strike: -9, hurt: -9, defeat: -1, steps: 0}; h.v = [0, 3, 5.5][i % 3]; h.removeFromParent(); hs.push(h)} await new Promise(r => setTimeout(r))}
 Object.assign(L.sun.shadow.camera, {left: -14, right: 14, top: 14, bottom: -14}); L.sun.shadow.camera.updateProjectionMatrix(); L.sun.position.set(6, 14, 10); view([0, 9, 17], [0, .6, 0], 50); const gl = L.r.getContext(), q = gl.getExtension('EXT_disjoint_timer_query_webgl2'), px = new Uint8Array(4), med = a => {const s = [...a].sort((x, y) => x - y); return s[s.length >> 1]}; let t = 0; const e = gl.getExtension('WEBGL_debug_renderer_info');
 window.crowdInfo = {gpu: gl.getParameter(e.UNMASKED_RENDERER_WEBGL).slice(0, 60), timer: !!q}; for (const k of kinds) {const h = pools[k][0]; let v = 0, f = 0, d = 0; h.traverse(o => {if (o.isMesh && o.visible) {v += o.geometry.attributes.position.count; f += (o.geometry.index?.count ?? o.geometry.attributes.position.count) / 3; d++}}); window.crowdInfo[k] = {vertices: v, triangles: f, meshes: d}}
 window.trial = async (kind, N, frames = 90, warm = 25) => {for (const k in pools) pools[k].forEach((h, i) => {if (k === kind && i < N) L.s.add(h); else h.removeFromParent()}); const hs = pools[kind].slice(0, N), A = [], R = [], F = [], Q = []; const t0 = Date.now(); for (let f = 0; f < warm + frames; f++) {t += 1 / 60; const a = performance.now(); for (const h of hs) h.userData.body.drive(h.m, h.v, t, 1 / 60); const b = performance.now(); let u = null; if (q && f >= warm) {u = gl.createQuery(); gl.beginQuery(q.TIME_ELAPSED_EXT, u)} L.r.render(L.s, L.cam); if (u) {gl.endQuery(q.TIME_ELAPSED_EXT); Q.push(u)} const c = performance.now(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const d = performance.now(); if (f >= warm) {A.push(b - a); R.push(c - b); F.push(d - a)} if (f % 10 === 0) await new Promise(r => setTimeout(r))}
  await new Promise(r => setTimeout(r, 60)); const bad = q && gl.getParameter(q.GPU_DISJOINT_EXT), G = Q.filter(u => gl.getQueryParameter(u, gl.QUERY_RESULT_AVAILABLE)).map(u => gl.getQueryParameter(u, gl.QUERY_RESULT) / 1e6); Q.forEach(u => gl.deleteQuery(u)); const S = [...F].sort((x, y) => x - y); return {kind, N, t0, t1: Date.now(), anim: +med(A).toFixed(2), submit: +med(R).toFixed(2), gpu: G.length && !bad ? +med(G).toFixed(2) : null, frame: +med(F).toFixed(2), p95: +S[Math.floor(S.length * .95)].toFixed(2), tris: L.r.info.render.triangles, calls: L.r.info.render.calls}}; return window.crowdInfo;
}

// ---- Comparison views (section 9): the same cameras and lights for every version of a set ------------------------------------
const GAME = {sun: 0xffe2b3, sunI: 2.85, sky: 0xe0eeff, ground: 0xb79c82, hemiI: 1.58, dir: [-37, 49, 22], bg: 0xc7d4ce}; // the Landing's daylight, core/atmosphere.js
const NEUTRAL = {sun: 0xffffff, sunI: 2.4, sky: 0xf2f2f2, ground: 0x8a8a8a, hemiI: 1.6, dir: [-3, 6, 5], bg: 0x4a4a4e};
let gameFinish; const hemiOf = () => L.s.children.find(o => o.isHemisphereLight), fillOf = () => L.s.children.find(o => o.isDirectionalLight && o !== L.sun);
function light(k) {const c = k === 'game' ? GAME : NEUTRAL, d = V().set(...c.dir).normalize().multiplyScalar(9), m = hemiOf(); L.sun.color.set(c.sun); L.sun.intensity = c.sunI; L.sun.position.copy(d); m.color.set(c.sky); m.groundColor.set(c.ground); m.intensity = c.hemiI; fillOf().intensity = k === 'game' ? 0 : .7; if (!L.back) {L.back = new T.DirectionalLight(0xffffff, 1.5); L.back.position.set(3, 4, -5); L.s.add(L.back)} L.back.intensity = k === 'game' ? 0 : 1.5; L.s.background.set(c.bg); L.r.toneMapping = k === 'game' ? T.NoToneMapping : T.ACESFilmicToneMapping; L.r.toneMappingExposure = 1.15}
async function draw(k) {if (k !== 'game') return L.r.render(L.s, L.cam); gameFinish ??= (await import('/whisperflow/finish.js')).finish(L.r); L.cam.near = .082; L.cam.far = 288; L.cam.updateProjectionMatrix(); gameFinish(L.s, L.cam); L.cam.near = .1; L.cam.far = 200}
const SIDES = {front: 0, 'three-quarter': -38, side: -90, rear: 180};
const cam = (deg, dist, fov, y = .88, up = .25) => {const a = deg * Math.PI / 180; window.view([Math.sin(a) * dist, y + up, Math.cos(a) * dist], [0, y, 0], fov)};
const gameCam = (d, deg, y = 1.17) => {const a = deg * Math.PI / 180, w = .35; window.view([Math.sin(w) * Math.cos(a) * d, y + Math.sin(a) * d, Math.cos(w) * Math.cos(a) * d], [0, y, 0], 58)};
const CLAY = new T.MeshStandardMaterial({color: 0xb4b2ac, roughness: .75, side: T.DoubleSide}), WIRE = new T.MeshBasicMaterial({color: 0x101014, wireframe: true, transparent: true, opacity: .55});
// versions: [{name, urls, bare: urls without the head piece plus hair}]
// Two pages: the figure in each light, then mesh, poses, pieces, pack icons and numbers. Versions sit under each other, row by row.
export async function board(n, versions, W = 400, concept = '', notes = []) {
 const H = Math.round(W * 1.34), groups = [], out = {}, tile = async (text, w = W, h = H, k = 'neutral') => {L.r.setSize(w, h); L.cam.aspect = w / h; L.cam.updateProjectionMatrix(); await draw(k); const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); g.drawImage(L.r.domElement, 0, 0); g.fillStyle = k === 'game' ? '#111' : '#fff'; g.font = '13px Arial'; g.fillText(text, 6, 16); return c};
 if (concept) {const im = await new T.ImageLoader().loadAsync(concept), k = document.createElement('canvas'); k.width = W * 4; k.height = Math.round(W * 4 * im.height / im.width); k.getContext('2d').drawImage(im, 0, 0, k.width, k.height); concept = [k]}
 for (const v of versions) {
  const rows = []; groups.push(rows); const h = S0(n); await dress(h, v.urls); const own = h.worn.map(o => o.material), all = m => h.worn.forEach((o, i) => {o.material = m ?? own[i]}), rest = () => {setPose(h, 'STRESS rest0', 0)}; let r = [];
  const tri = o => (o.geometry.index?.count ?? 0) / 3; out[v.name] = {pieces: Object.fromEntries(h.worn.map(o => [o.name, {triangles: tri(o), vertices: o.geometry.attributes.position.count, shells: shells(o).list.length, textures: ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap'].filter(k => own[h.worn.indexOf(o)][k]).map(k => `${k} ${own[h.worn.indexOf(o)][k].image?.width}`)}])), triangles: h.worn.reduce((a, o) => a + tri(o), 0), vertices: h.worn.reduce((a, o) => a + o.geometry.attributes.position.count, 0), meshes: h.worn.length, materials: new Set(own.map(m => m.uuid)).size};
  light('neutral'); rest(); all(CLAY); for (const s in SIDES) {cam(SIDES[s], 4, 27); r.push(await tile(`${v.name}, shape only, ${s}`))} rows.push(r); r = [];
  all(); finish(h); for (const s in SIDES) {cam(SIDES[s], 4, 27); r.push(await tile(`${v.name}, neutral light, ${s}`))} rows.push(r); r = [];
  light('game'); finish(h, 'reflect', GAME); for (const s of ['three-quarter', 'rear']) {cam(SIDES[s], 4, 27); r.push(await tile(`${v.name}, game daylight, ${s}`, W, H, 'game'))}
  // The game's own camera, drawn as a 1600 by 900 window and cut out around the character: true pixels, not enlarged.
  const window1 = async text => {const c = await tile('', 1600, 900, 'game'), k = document.createElement('canvas'); k.width = W; k.height = H; const g = k.getContext('2d'); g.drawImage(c, (W - 1600) / 2, (H - 900) / 2); g.fillStyle = '#111'; g.font = '13px Arial'; g.fillText(text, 6, 16); return k};
  gameCam(7.5, 32); r.push(await window1('game camera, default, true pixels')); gameCam(3.6, 20, 1); r.push(await window1('game camera, zoomed in, true pixels')); rows.push(r); r = [];
  light('neutral'); rest(); all(CLAY); const wires = h.worn.map(o => {const w = o.isSkinnedMesh ? new T.SkinnedMesh(o.geometry, WIRE) : new T.Mesh(o.geometry, WIRE); w.frustumCulled = false; o.parent.add(w); if (o.isSkinnedMesh) w.bind(o.skeleton, o.bindMatrix); else {w.position.copy(o.position); w.quaternion.copy(o.quaternion)} return w}); h.updateMatrixWorld(true); for (const s of ['front', 'rear']) {cam(SIDES[s], 4, 27); r.push(await tile(`${v.name}, mesh, ${s}`))} wires.forEach(w => w.removeFromParent()); all(); finish(h);
  if (v.bare) {const b = S0(n); h.visible = false; await L.wear(b, v.bare); finish(b); L.cover(b, true); setPose(b, 'STRESS rest0', 0); for (const s of ['three-quarter', 'rear']) {cam(SIDES[s], 4, 27); r.push(await tile('without the head piece'))} b.removeFromParent(); h.visible = true} rows.push(r); r = [];
  const pw = Math.floor(W * 4 / 6); for (const [key, t, R, Lf] of [['walk', .4], ['run', .55], ['impact_2h', .4, 'iron_warhammer'], ['bow', 1, '', 'timber_bow'], ['cast', 2.4], ['STRESS crouch', 0]]) {await L.equip(h, R ? M + R + '.glb' : '', Lf ? M + Lf + '.glb' : ''); setPose(h, key, t); if (key === 'bow') L.drawBow(h, t); cam(-38, 4.3, 32); r.push(await tile(key.startsWith('STRESS') ? 'STRESS POSE: crouch' : `${key} ${t}s`, pw, Math.round(pw * 1.2)))} await L.equip(h, '', ''); rows.push(r); r = [];
  // Single pieces, then the pack icon of each: the icon tool's own light and tilt, large and at the size the pack draws.
  rest(); const sc = L.s.children.filter(o => o !== h && !o.isLight), body = h.userData.body.body; body.visible = false; const q = Math.floor(W * 4 / Math.max(5, h.worn.length)); for (const o of h.worn) {h.worn.forEach(x => {x.visible = x === o}); const bx = new T.Box3().setFromObject(o, true), c = bx.getCenter(V()), z = bx.getSize(V()).length(); view([c.x - z * 1.5, c.y + z * .7, c.z + z * 2.2], c.toArray(), 23); r.push(await tile(o.name.replace(/_(fe)?male$/, ''), q, q))} rows.push(r); r = [];
  sc.forEach(o => {o.visible = false}); L.s.background.set(0x3b342a); for (const o of h.worn) {h.worn.forEach(x => {x.visible = x === o}); const bx = new T.Box3().setFromObject(o, true), c = bx.getCenter(V()), z = bx.getSize(V()).length(); view([c.x - z * 1.1, c.y + z * .8, c.z + z * 2.4], c.toArray(), 23); const big = await tile('', 96, 96), k = document.createElement('canvas'); k.width = q; k.height = 104; const g = k.getContext('2d'); g.fillStyle = '#3b342a'; g.fillRect(0, 0, q, 104); g.drawImage(big, 8, 4); g.drawImage(big, 120, 36, 36, 36); g.fillStyle = '#ddd'; g.font = '11px Arial'; g.fillText('pack size', 120, 88); r.push(k)} rows.push(r); sc.forEach(o => {o.visible = true}); h.worn.forEach(x => {x.visible = true}); for (const o of h.worn) o.removeFromParent(); h.removeFromParent();
 }
 const page = (from, to, first, lines) => {const rows = [...first ? [first] : []]; for (let i = from; i < to; i++) for (const g of groups) if (g[i]) rows.push(g[i]); const cv = document.createElement('canvas'), foot = lines.length ? 26 + lines.length * 26 : 0; cv.width = W * 4; cv.height = rows.reduce((a, r) => a + r[0].height + 2, 0) + foot; const g = cv.getContext('2d'); g.fillStyle = '#1c1c1e'; g.fillRect(0, 0, cv.width, cv.height); let y = 0; for (const r of rows) {let x = 0; for (const c of r) {g.drawImage(c, x, y); x += c.width} y += r[0].height + 2} g.fillStyle = '#eee'; g.font = '18px Arial'; lines.forEach((t, i) => g.fillText(t, 14, y + 30 + i * 26)); return cv.toDataURL('image/jpeg', .9)};
 return {out, urls: [page(0, 3, concept || null, []), page(3, 9, null, notes)]};
}
const S0 = n => body(n);
// ---- Shimmer at the game's camera -----------------------------------------------------------------------------------------
// Each frame is drawn as the game draws it (1600 by 900, its finish pass) and again at four times the size, scaled down as the true picture.
// Shimmer is how much the difference between the two changes from one frame to the next, in brightness steps of 255, over the character's own pixels.
// `plain` paints every piece in its average color, so what the painting adds shows against what the shape does alone.
const mean = (tex, srgb) => {const c = document.createElement('canvas'); c.width = c.height = 1; const g = c.getContext('2d', {willReadFrequently: true}); g.imageSmoothingQuality = 'high'; const m = document.createElement('canvas'); m.width = m.height = 64; const q = m.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(tex.image, 0, 0, 64, 64); g.drawImage(m, 0, 0, 1, 1); const t = new T.CanvasTexture(c); if (srgb) t.colorSpace = T.SRGBColorSpace; return t};
export async function shimmer(h, plain, key, dist, deg, y, turn, frames = 36, fps = 60) {
 light('game'); finish(h, 'reflect', GAME); const own = h.worn.map(o => o.material); if (plain) h.worn.forEach(o => {const m = o.material.clone(); m.onBeforeCompile = o.material.onBeforeCompile; m.map = mean(m.map, true); if (m.roughnessMap) m.roughnessMap = m.metalnessMap = mean(m.roughnessMap); o.material = m});
 const W = 1600, H = 900, w = dist > 5 ? 260 : 520, hh = dist > 5 ? 380 : 760, X = (W - w) / 2, Y = (H - hh) / 2, cv = document.createElement('canvas'); cv.width = w; cv.height = hh; const g = cv.getContext('2d', {willReadFrequently: true}); g.imageSmoothingQuality = 'high'; L.cam.aspect = W / H; gameCam(dist, deg, y);
 const shot = async k => {L.r.setSize(W * k, H * k, false); L.cam.aspect = W / H; L.cam.updateProjectionMatrix(); await draw('game'); g.drawImage(L.r.domElement, X * k, Y * k, w * k, hh * k, 0, 0, w, hh); const d = g.getImageData(0, 0, w, hh).data, o = new Float32Array(w * hh); for (let i = 0; i < o.length; i++) o[i] = .24 * d[i * 4] + .66 * d[i * 4 + 1] + .1 * d[i * 4 + 2]; return o};
 h.visible = false; const bg = await shot(1); h.visible = true; const heat = new Float32Array(w * hh), on = new Uint8Array(w * hh), D = length(h, key); let prev, first = ''; for (let f = 0; f < frames; f++) {setPose(h, key, (f / fps) % D); h.rotation.y = turn * f / fps * Math.PI / 180; h.updateMatrixWorld(true); const a = await shot(1); if (!f) first = cv.toDataURL('image/png'); const b = await shot(4), e = a.map((x, i) => x - b[i]); for (let i = 0; i < e.length; i++) {if (Math.abs(b[i] - bg[i]) > 5) on[i] = 1; if (prev) heat[i] += Math.abs(e[i] - prev[i])} prev = e}
 h.rotation.y = 0; h.worn.forEach((o, i) => {o.material = own[i]}); let n = 0, s = 0, hot = 0; for (let i = 0; i < heat.length; i++) {heat[i] /= frames - 1; if (on[i]) {n++; s += heat[i]; if (heat[i] > 8) hot++}} const im = g.createImageData(w, hh); for (let i = 0; i < heat.length; i++) {const v = Math.min(255, heat[i] * 16); im.data.set([v, v > 128 ? (v - 128) * 2 : 0, 0, 255], i * 4)} g.putImageData(im, 0, 0); L.r.setPixelRatio(1); return {mean: +(s / n).toFixed(2), hot: +(100 * hot / n).toFixed(1), first, heat: cv.toDataURL('image/png')}
}

// ---- Arms that sink into the body -----------------------------------------------------------------------------------------
// How far a forearm and hand lie behind the front of the bare trunk, in the trunk's own axes. `gap` is metres in front of the skin;
// negative means inside. Points beside the trunk, where there is nothing in front of or behind them, do not count.
function armSets(h) {
 if (h.arms) return h.arms; const M = h.userData.body.body, g = M.geometry, J = g.attributes.skinIndex, W = g.attributes.skinWeight, B = h.userData.body.bones, names = M.skeleton.bones.map(b => Object.keys(B).find(k => B[k] === b) ?? b.name), a = {trunk: [], L: [], R: []};
 for (let i = 0; i < J.count; i++) {let w = 0, s = '', arm = 0; for (let k = 0; k < 4; k++) {const x = W.getComponent(i, k), nm = names[J.getComponent(i, k)]; if (/arm|hand|shoulder|finger|thumb/i.test(nm)) arm += x; if (x > w) {w = x; s = nm}}
  if (/^(hips|spine|chest)/.test(s) && arm < .05) a.trunk.push(i); const m = /^(forearm|hand)\w*_([LR])$/.exec(s); if (m && w > .6) a[m[2]].push(i)}
 setPose(h, 'STRESS rest0', 0); h.trunk0 = B.spine.getWorldQuaternion(Q()).invert(); return h.arms = a;
}
const trunkQ = h => h.userData.body.bones.spine.getWorldQuaternion(Q()).multiply(h.trunk0);
export function armGap(h, side) {
 const A = armSets(h), P = posed(h.userData.body.body), q = trunkQ(h).invert(), loc = i => V().set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]).applyQuaternion(q), tr = A.trunk.map(loc), R = .035; let best = {gap: 9, p: null};
 for (const i of A[side]) {const v = loc(i); let front = -9, back = 9; for (const t of tr) if (Math.abs(t.x - v.x) < R && Math.abs(t.y - v.y) < R) {front = Math.max(front, t.z); back = Math.min(back, t.z)} if (front < -8 || v.z < back - .02) continue; const gap = v.z - front; if (gap < best.gap) best = {gap, p: V().set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2])}}
 return best;
}
// The same question without the trunk-front rule, which reads wrongly when an arm hangs beside the body: which forearm and hand points are truly enclosed
// by the trunk (winding number over .5), and how deep the deepest one is.
export function armIn(h, side) {
 const A = armSets(h), M = h.userData.body.body, P = posed(M), at = i => V().set(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]), T = new Set(A.trunk), I = M.geometry.index, n = I ? I.count : P.length / 3, tri = []; for (let i = 0; i < n; i += 3) {const t = [0, 1, 2].map(k => I ? I.getX(i + k) : i + k); if (t.every(x => T.has(x))) tri.push(t.map(at))}
 let count = 0, mm = 0; const c = V(), F = new L.T.Triangle(); for (const i of A[side]) {const p = at(i); let w = 0; for (const t of tri) {const [a, b, d] = t.map(x => x.clone().sub(p)), x = a.length(), y = b.length(), z = d.length(); w += Math.atan2(a.dot(b.clone().cross(d)), x * y * z + a.dot(b) * z + b.dot(d) * x + d.dot(a) * y)} if (Math.abs(w) / (2 * Math.PI) < .5) continue; count++; let near = 9; for (const t of tri) near = Math.min(near, F.set(...t).closestPointToPoint(p, c).distanceTo(p)); mm = Math.max(mm, near * 1000)}
 return {n: count, mm: Math.round(mm), tris: tri.length, pts: A[side].length};
}
// Turn one bone about one of the trunk's own axes by `deg`: y positive swings the figure's right arm outward, x positive lowers a raised arm, z positive lifts the right shoulder.
export function swing(h, bone, deg, axis = 'y') {
 armSets(h); const b = h.userData.body.bones[bone], w = Q().setFromAxisAngle(AX[axis].clone().applyQuaternion(trunkQ(h)), (axis === 'x' ? 1 : -1) * deg * Math.PI / 180), p = b.parent.getWorldQuaternion(Q()); b.quaternion.copy(p.clone().invert().multiply(w).multiply(p).multiply(b.quaternion)); h.updateMatrixWorld(true);
}
// Swing the upper arm forward just enough to leave `margin` in front of the skin, spread over time so that nothing jumps.
export function clearArm(h, from, side, margin, spread = .09, fps = 30) {
 armSets(h); const B = h.userData.body.bones, up = B['upperarm_' + side], n = Math.round(length(h, from) * fps), D = [...Array(n + 1)].map(V), time = f => Math.min(f / fps, length(h, from) - 1e-4), turn = r => {const a = r.length(); if (a < 1e-6) return; const w = Q().setFromAxisAngle(r.clone().divideScalar(a).applyQuaternion(trunkQ(h)), a), p = up.parent.getWorldQuaternion(Q()); up.quaternion.copy(p.clone().invert().multiply(w).multiply(p).multiply(up.quaternion)); h.updateMatrixWorld(true)};
 const smooth = X => X.map((_, f) => {const o = V(); let s = 0; const k = spread * fps; for (let g = Math.max(0, Math.floor(f - 3 * k)); g <= Math.min(n, f + 3 * k); g++) {const w = Math.exp(-.5 * ((g - f) / k) ** 2); o.addScaledVector(X[g], w); s += w} return o.divideScalar(s)});
 for (let pass = 0; pass < 14; pass++) {const E = D.map(V); let any = 0; for (let f = 0; f <= n; f++) {setPose(h, from, time(f)); turn(D[f]); const g = armGap(h, side); if (g.gap >= margin) continue; any++; const c = up.getWorldPosition(V()), r = g.p.clone().sub(c), z = AX.z.clone().applyQuaternion(trunkQ(h)), ax = r.clone().cross(z); const lever = ax.length(); if (lever < .02) continue; E[f] = ax.divideScalar(lever).applyQuaternion(trunkQ(h).invert()).multiplyScalar(Math.min(.35, (margin - g.gap) / lever))}
  if (!any) break; const S = smooth(E), peak = Math.max(...E.map(x => x.length())), sp = Math.max(...S.map(x => x.length())), k = Math.min(3, peak / (sp || 1)); D.forEach((d, f) => {d.addScaledVector(S[f], k * .8); if (d.length() > 1.3) d.setLength(1.3)})}
 const times = [], values = []; let prev = null, most = 0; for (let f = 0; f <= n; f++) {setPose(h, from, time(f)); turn(D[f]); const q = up.quaternion.clone(); if (prev && prev.dot(q) < 0) q.set(-q.x, -q.y, -q.z, -q.w); prev = q; times.push(f / fps); values.push(...q.toArray().map(x => +x.toFixed(5))); most = Math.max(most, D[f].length())}
 return {copy: {from, bone: 'upperarm_' + side, times, values}, most: most * 180 / Math.PI, turn: D.map(d => Math.round(d.length() * 180 / Math.PI))};
}

// ---- Which layer is it? ----------------------------------------------------------------------------------------------------
// Every separate shell in one flat color, its inside white, bare skin pink. Returns the shells with their colors, for counting pixels.
export function layers(h) {
 const S = h.suite, list = []; h.worn.forEach((o, i) => {
  const s = shells(o), {id} = o.geometry.userData.avg, n = o.geometry.attributes.position.count, C = new Uint8Array(n * 3), col = s.list.map((_, k) => {const j = S.base[i] + k + 1; return [20 + (j * 67) % 200, 30 + (j * 131) % 200, 25 + (j * 29) % 200]});
  for (let v = 0; v < n; v++) C.set(col[s.of[id[v]]] ?? [0, 0, 0], v * 3); o.geometry.setAttribute('labColor', new T.BufferAttribute(C, 3, true));
  o.material = new T.MeshBasicMaterial({side: T.DoubleSide, toneMapped: false}); o.material.onBeforeCompile = m => {m.vertexShader = 'attribute vec3 labColor; varying vec3 vLab;\n' + m.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n vLab = labColor;'); m.fragmentShader = 'varying vec3 vLab;\n' + m.fragmentShader.replace(/}\s*$/, ' gl_FragColor = vec4(gl_FrontFacing ? vLab : vec3(1.), 1.);\n}')};
  s.list.forEach((x, k) => list.push({label: S.shells[S.base[i] + k].label, bones: x.bones, metal: x.metal, color: col[k]}))});
 h.userData.body.body.material = new T.MeshBasicMaterial({color: 0xff00ff, side: T.DoubleSide, toneMapped: false}); L.floor.visible = false; L.s.background = new T.Color(0, 0, 0); return list;
}
