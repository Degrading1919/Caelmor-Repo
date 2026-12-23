// Window glass that follows a location's atmosphere: dark glass in daylight,
// lamplight as night rises. The kit's shared 'glow' keeps a warm emissive
// floor so dusk towns read lit, which makes windows glow at noon on a clear
// climate. A location that wants dark daytime glass builds its Meshers with
// mesher() here and calls night(atmosphere.night) from its update hook.
// Note: one shared glass material; a second adopter should key it per location.
import * as T from 'three';
import {Mesher} from './mesher.js';
import {finishes} from './finishes.js';

let glass = null;
export function windowGlass() {
 if (glass) return glass;
 glass = finishes().M.glow.clone(); glass.name = 'Greyharrow window glass';
 glass.userData.ownMaterial = true;
 night(0);
 return glass;
}
const day = new T.Color(.2, .23, .26), lit = new T.Color(1, 1, 1);
// Call each frame with atmosphere.night (0 on the plateau).
export function night(n) {
 const g = glass; if (!g) return;
 g.color.copy(day).lerp(lit, n);
 g.emissiveIntensity = 2.4 * n;
 g.roughness = .3 - .1 * (1 - n);
}
export const mesher = (seed, extra = {}) => new Mesher(seed, {glow: windowGlass(), ...extra});
