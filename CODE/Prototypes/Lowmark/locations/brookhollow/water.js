// Brookhollow's still flood water moved into the shared library (kit/water.js:
// stillWater, WaterFeed, tide bands, hull rings, wet margins). Shim for the old names.
import {stillWater} from '../../kit/water.js';
export {LAMPS, RINGS} from '../../kit/water.js';
export const floodMaterial = time => stillWater(time, {name: 'Brookhollow flood'});
