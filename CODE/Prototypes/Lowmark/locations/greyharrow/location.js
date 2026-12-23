// Greyharrow (scaffold): terrain grading and contract hooks only. The art build
// replaces this file's build() through the Gauntlet Loop.
import * as T from 'three';
import {smooth, mix} from '../../core/world.js';

const {abs, max} = Math;

export default function greyharrow(ctx) {
 const {frame: F, def} = ctx;
 const {plateau} = def.client;
 function* build() {
  const group = new T.Group(); group.name = 'Greyharrow';
  yield;
  return group;
 }
 return {
  floors: [], lights: [], spots: [], build,
  grade(x, z, base) {
   const [u, v] = F.local(x, z), edge = max(abs(u + 5) - 62, abs(v - 5) - 52);
   return mix(base, max(base, plateau), 1 - smooth(0, 10, edge));
  },
  wild(x, z) {const [u, v] = F.local(x, z); return !(abs(u + 5) < 70 && abs(v - 5) < 60)}
 };
}
