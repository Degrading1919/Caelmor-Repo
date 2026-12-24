// Whisperflow Landing interactive props (WS3, 2026-12-23). The reviewed
// Landing art (../../whisperflow/*) is left untouched; this overlay adds a
// readable hero model at each quest target the panel drew thinly or not at
// all, built from kit/props.js after the panel so the panel's seeded random
// sequence is unchanged. Positions are the layout's target points (world =
// Landing frame); nothing here touches navigation, which is the host's mask.
//
//   fire (-24, -26)        high-landing cooking fire: kerb, ash, logs, meat rack, flames, smoke
//   chalk_ring (-22, -25)  the marking stone: flat slab, old cut mark, chalk ring
//   coppice (-33, -19)     ribbon-tied coppice stool with straight stems
//   timber (-35, -20)      regrowth stools and a stack of cut poles
//   old_post (32, -2)      the old grey post dragged into the reeds, snapped at the foot
//   footing (46, -.8)      the flat footing stone under the silt, grooved, with the torn post hole
//   true_post (46, -.6)    the new post seated on the stone (quest-presented; see heroPost)
import * as T from 'three';
import {Mesher, col} from '../../kit/mesher.js';
import {cookFire, markingStone, coppiceStool, timberStack, markerPost} from '../../kit/props.js';
import {flames, Smoke, flicker, contactShade} from '../../kit/lights.js';
import {emit} from '../../core/audio.js';
import {H} from '../../whisperflow/land.js';

export function landingProps(parent, time) {
 const k = new Mesher(7301), g = new T.Group(); g.name = 'Landing props (WS3)';
 const at = (x, z) => H(x, z);
 // High-landing cooking fire. The rack runs north-south so the camp people stand clear.
 const foot = cookFire(k, -24, at(-24, -26), -26, PI2, {r: .68, rack: true});
 // Spare wood by the kerb and a seat log.
 timberStack(k, -25.6, at(-25.6, -24.9), -24.9, .5, {n: 5, len: 1.4, r: .07, bark: 0x5e4a38});
 k.span('oak', [-22.6, at(-22.6, -27.3) + .2, -27.3], [-21.4, at(-21.4, -27.6) + .2, -27.6], .2, .19, col(0x5b4636), 8);
 // Marking stone with its chalk ring.
 markingStone(k, -22, at(-22, -25), -25, .4, {r: .5, h: .2, chalk: true, groove: false, mark: true, tone: 0xa49e90});
 // Coppice: the ribboned stool, and two cut stools regrowing beside the stacked poles.
 coppiceStool(k, -33, at(-33, -19), -19, .2, {rods: 10, cut: 4});
 coppiceStool(k, -35, at(-35, -20), -20, 1.3, {rods: 6, cut: 6, ribbon: 0, h: 1.4});
 coppiceStool(k, -36.4, at(-36.4, -19.1), -19.1, 2.1, {rods: 5, cut: 5, ribbon: 0, h: 1.2});
 timberStack(k, -35.4, at(-35.4, -21.6), -21.6, 1.9, {n: 7, len: 2.4});
 // WS5: the new yellow marker post at its target, clean and bright, standing
 // proud of the reeds so it reads as the post the lessons name.
 markerPost(k, -1.5, at(-1.5, -1.25), -1.25, .3, {h: 1.75, r: .12, tone: 0xd8b13a, notches: [1.05], band: true, sunk: .1});
 // The old footing: the flat stone under the silt, its groove and the torn post hole.
 markingStone(k, 46, max(at(46, -.8), .02), -.8, .1, {r: .66, h: .2, sunk: .02, groove: true, mark: true, tone: 0xcac3b1});
 k.lathe('plain', 45.3, at(45.3, -.3) + .015, -.3, [[0, .2], [.001, 0]], 10, col(0x1c1712));
 const m = k.build('Landing props'); g.add(...m.children);
 // The old post in the reeds: grey, notched, snapped off at the foot. Its own
 // group, hidden once the player has picked it up (location present: post_found).
 const ko = new Mesher(7303);
 markerPost(ko, 32, at(32, -2) - .04, -2, .35, {lying: true, snapped: true, h: 1.9, r: .14, tone: 0x8e8a80, notches: [.55, .68, .81, .94, 1.07, 1.2]});
 const oldPost = ko.build('Weathered post'); g.add(oldPost);
 g.add(contactShade([[-24, at(-24, -26) + .03, -26, 2.2, 2.2], [-33, at(-33, -19) + .03, -19, 1.8, 1.8]], {strength: .5, name: 'Landing props shade'}));
 const fl = flames([[foot[0], foot[1], foot[2], 1.15]], time, {name: 'Camp fire'}); g.add(fl);
 const smoke = new Smoke(); smoke.add(foot[0], foot[1] + .6, foot[2], 9, 5.5, 1.6, .2); g.add(smoke.build('Camp fire smoke'));
 parent.add(g);
 const light = {position: new T.Vector3(foot[0], foot[1] + .8, foot[2]), color: 0xff8a3d, intensity: 1.8, distance: 7, flicker: flicker(.012, .0041)};
 // Positional sound: both fires, the river at the marker bank and the ferry, the crew's work.
 emit('landing.campfire', {x: foot[0], z: foot[2], kind: 'fire', r: 15});
 emit('landing.crewfire', {x: 13, z: -10.04, kind: 'fire', r: 14});
 emit('landing.ferry', {x: 4.5, z: 3, kind: 'water', r: 18, level: .8});
 emit('landing.marker', {x: -3, z: 1.5, kind: 'water', r: 16, level: .7});
 emit('landing.crew', {x: 11.6, z: -8.6, kind: 'work', r: 20, level: .8});
 emit('landing.camp', {x: -22.5, z: -27, kind: 'crowd', r: 12, level: .7});
 return {group: g, light, oldPost, update(t, cam) {smoke.update(t, cam, g)}};
}
const PI2 = Math.PI / 2, {max} = Math;

// The true post as a hero: a pale new post, notched and banded, seated on
// the stone with a fresh chalk line. Built once and parented to the marker.
export function heroPost() {
 const k = new Mesher(7302);
 markerPost(k, 0, 0, 0, 0, {h: 1.45, r: .11, tone: 0xc9a46a, notches: [.45, .58, .71, .84], sunk: .05, band: true});
 k.box('plain', 0, 1.02, .111, .2, .05, .01, col(0xe1cd91));
 for (let i = 0; i < 6; i++) {const t = i / 6 * Math.PI * 2; k.box('stone', Math.cos(t) * .2, .03, Math.sin(t) * .2, .12, .07, .1, col(0x8d877c, .7 + .05 * i), {ry: -t})}
 return k.build('True post');
}
