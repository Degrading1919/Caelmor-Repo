// The page side of devgame.mjs: dresses the player in a benchmark set and plays the cast. window.dev is used by devshots.mjs.
const until = async f => {while (!f()) await new Promise(r => setTimeout(r, 100))};
await until(() => window.ready && window.lab?.live?.state?.me?.ready);
const {paint, rev, sets, arms: given} = await (await fetch('/dev/set.json')).json(), G = window.lab, T = await import('three');
await import('/dev/core.js'); const L = window.L, S = await import('/tools/char/lab/lab_suite.js'), look = await import('/core/ui/look.js'), {CLIMATES} = await import('/core/atmosphere.js');
const M = 'glb:/research/asset_production/textures/glb/', SLOTS = ['head', 'torso', 'legs', 'feet', 'hands'], SETS = ['', ...(sets || ['steel', 'stillwaterserpent', 'echohewn'])];
export const ARMS = {steel: [M + 'steel_sword.glb', M + 'steel_shield.glb'], stillwaterserpent: ['', M + 'stillwillow_bow.glb'], echohewn: [M + 'stillwillow_staff.glb', '']};
const urls = (set, male) => set ? SLOTS.map(s => `${paint}${set}_${s}_${male ? 'male' : 'female'}.glb`) : [];
// The reflection follows the place's light, as the texture thread's note asks: one image per light preset.
const climate = () => {const s = G.atmosphere.state; return Object.values(CLIMATES).reduce((a, c) => Math.abs(c.sunI - s.sunI) + Math.abs(c.hemiI - s.hemiI) < Math.abs(a.sunI - s.sunI) + Math.abs(a.hemiI - s.hemiI) ? c : a)};
const shine = () => {if (!dev.set) return; const c = climate(), held = []; S.finish(p, 'reflect', c); for (const o of p.items || []) o.traverse(m => {if (m.isMesh) held.push(m)}); S.finish({worn: held}, 'reflect', c)};
const dev = window.dev = {T, L, S, G, ARMS, SETS, rev, shine, set: '', arms: false, busy: false, climate};
const p = G.player, malePlayer = () => /ref5k$/.test(p.userData.body?.name || '');
// Dress the player: in the bind pose, unturned, at its place.
dev.dress = async (set = dev.set, arms = dev.arms) => {
 dev.busy = true; const ran = !G.freeze; G.freeze = true; await new Promise(r => setTimeout(r, 40));   // nothing may move the figure while it is fitted
 const c = p.userData.body, turn = p.rotation.y; p.rotation.y = 0; c.mixer.stopAllAction();
 if (!p.ready0 || p.ready0 !== c) {p.ready0 = c; c.acts = Object.fromEntries(c.mixer._actions.map(a => [a.getClip().name, a])); p.updateMatrixWorld(true); p.worn = p.items = []; p.fullIndex = p.weld = p.weldOf = p.skinIdx = null; L.restOf(p); L.prep(p); L.seats(p); p.hip0 = c.bones.hips.position.clone(); p.trunk0 = null; for (const [id, o] of Object.entries(c.parts)) o.visible = false}
 for (const [k, q] of Object.entries(c.bind)) c.bones[k].quaternion.copy(q); p.updateMatrixWorld(true);
 const B = c.body; if (p.fullIndex) {B.geometry = B.geometry.clone(); B.geometry.setIndex(p.fullIndex); p.fullIndex = null}
 const at = p.position.clone(); p.arms = null; if (set) {await S.dress(p, urls(set, malePlayer())); S.armGap(p, 'L')} else await L.wear(p, []); p.position.copy(at); p.updateMatrixWorld(true); p.userData.motion && (p.userData.motion.cast = -99); await L.equip(p, ...(arms && (given || ARMS[set]) || ['', '']));
 for (const o of p.worn) {o.castShadow = o.receiveShadow = true; o.userData.shared = true} c.hold(false); dev.set = set; shine();
 for (const a of c.mixer._actions) a.play(); p.rotation.y = turn; if (ran) G.freeze = false; Object.assign(dev, {set, arms, busy: false, worn: c});
};
dev.body = b => {const l = [...(p.userData.look || '1,2,0,1,0,1,2').split(',').map(Number)], cat = look.catalogue(G.live.cat); l[0] = cat.body.indexOf(b); look.dress(p, l, cat); return dev.dress()};
// The clip starts on the driver's own clock.
dev.cast = () => {p.userData.motion.cast = p.userData.body.now};
// Stand the figure anywhere ([x, z, facing]) without walking there; the host's own position is not touched. Empty: back to the host's place.
dev.place = dev.pose = null; {const own = G.live.animate; G.live.animate = (...a) => {own(...a); if (!dev.place) return; const [x, z, f] = dev.place; p.position.set(x, G.world.seat(x, z), z); p.rotation.set(0, f, 0); if (dev.pose) {L.pose(p, dev.pose); p.updateMatrixWorld(true)}}}
await until(() => p.userData.body); await dev.dress(SETS[1]);
addEventListener('keydown', e => {if (dev.busy) return; const i = SETS.indexOf(dev.set); if (e.key === 'F6') dev.dress(SETS[(i + 1) % SETS.length]); else if (e.key === 'F7') dev.dress(dev.set, !dev.arms); else if (e.key === 'F8') dev.body(malePlayer() ? 'a' : 'b'); else if (e.key === 'F9') dev.cast(); else return; e.preventDefault()});
setInterval(() => {if (!dev.busy && p.userData.body && p.userData.body !== dev.worn) dev.dress(); else if (!dev.busy) shine()}, 500);   // the host re-dressed the player, or the light changed
dev.ready = true;
