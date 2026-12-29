import * as T from 'three';
// Polish 5 (blind playtest 4, r1b_103/104, r2_41/42): the boar in the grain stood behind a
// trunk or the stores and the fight happened out of sight. Pre-EoC RuneScape keeps the thing
// being fought readable: roofs over the player are hidden, and an NPC behind scenery stays
// clickable at its tile. Caelmor cuts away whatever stands between the camera and the current
// target (the creature fought, about to strike, or under the hint arrow), as the player's own
// sightline is cut (core/residency.js), and draws the player's silhouette through scenery.
//
// sight.value: the target's position in the convention of three.js vViewPosition (the negated
// view-space position), w the cut radius in metres; w = 0 turns the cut off. Set per frame by
// core/app.js. SIGHT is the fragment test for a material that has vViewPosition (lit materials).
export const sight = {value: new T.Vector4(0, 0, 0, 0)};
// Only scenery within 5 m in front of the creature is cut (the trunk it stands behind); a tree
// beside the camera stays whole, and the creature's silhouette shows through it instead.
export const SIGHT = `if(sightAt.w>0.&&vViewPosition.z<sightAt.z-.9&&vViewPosition.z>sightAt.z-5.&&length(vViewPosition.xy-sightAt.xy)<sightAt.w&&vViewPosition.y<sightAt.y+.35)discard;`;
const tmp = new T.Vector3();
// target: {x, y, z} world position of the body's middle, or null.
export function aim(cam, target, radius = 1.3) {
 if (!target) {sight.value.w = 0; return}
 tmp.set(target.x, target.y, target.z).applyMatrix4(cam.matrixWorldInverse);
 sight.value.set(-tmp.x, -tmp.y, -tmp.z, tmp.z < 0 ? radius : 0);
}

// The player seen through scenery (RS3's "player silhouette" option; an occluded-figure
// outline in Caelmor's warm palette). Drawn only where something stands in front
// (GreaterDepth). Each vertex moves along its own view ray towards the camera, so it keeps
// its place on screen but clears the body's own surfaces: the figure never ghosts over itself.
// Polish 7 (blind playtest 6: "a white patch on the player's back"): seen from behind, the hand and the
// wielded tool are hidden by the player's own cape, more than 0.5 m away, so their silhouette showed
// through it in patches. The push towards the camera is now 0.95 m, past the figure's own depth.
const ghost = (color, alpha) => new T.ShaderMaterial({
 uniforms: {color: {value: new T.Color(color)}, alpha: {value: alpha}},
 vertexShader: `void main(){vec4 v=modelViewMatrix*vec4(position,1.);v.xyz+=normalize(-v.xyz)*.95;gl_Position=projectionMatrix*v;}`,
 fragmentShader: `uniform vec3 color;uniform float alpha;void main(){gl_FragColor=vec4(color,alpha);}`,
 transparent: true, depthWrite: false, depthFunc: T.GreaterDepth, fog: false, side: T.FrontSide,
});
const mats = {player: ghost(0xf0dcae, .42), foe: ghost(0xff7a5c, .5)};
for (const m of Object.values(mats)) m.name = 'Player silhouette';
const ok = m => m.isMesh && !m.isInstancedMesh && !m.isSkinnedMesh && m.geometry?.attributes?.position && m.name !== 'Hover outline' && m.name !== 'Player silhouette' && !(Array.isArray(m.material) ? m.material[0] : m.material)?.transparent;
// Keeps a silhouette on one object (the player's figure); call every frame with the current object.
// kind 'player' (warm) or 'foe' (the creature being fought, in the hover outline's enemy red).
export function silhouette(kind = 'player') {
 const ghostMat = mats[kind];
 let on = null, list = [];
 return o => {
  if (o === on && (!o || list.length && list[0].parent)) return;
  for (const g of list) g.parent?.remove(g);
  list = []; on = o;
  if (!o) return;
  const found = []; o.traverse(m => {if (ok(m)) found.push(m)});
  for (const m of found) {const g = new T.Mesh(m.geometry, ghostMat); g.name = 'Player silhouette'; g.renderOrder = 24; g.frustumCulled = false; g.castShadow = g.receiveShadow = false; g.raycast = () => {}; m.add(g); list.push(g)}
 };
}
