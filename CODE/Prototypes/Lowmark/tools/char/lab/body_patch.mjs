// EXPERIMENT (character rigging lab): the change kit/body.js would need for A-posed bodies.
// The lab server applies it to the served text; the shipped file is not edited.
const swap = (s, a, b) => {if (s.split(a).length !== 2) throw new Error('kit/body.js changed: ' + a.slice(0, 60)); return s.replace(a, () => b)};
export function patch(s) {
 // 1. Clips dropped in from a skeleton with another arm rest pose. Each bone keeps its turn
 // from rest, which is only right when both rests agree. Where a whole limb rests more than
 // LIMIT away from the source's (a T-posed clip on an A-posed body), that limb copies the
 // source's direction and roll instead. Limbs that agree keep the shipped result exactly.
 s = swap(s, ' const hipsRest = wp(hips), srcHipsRest', ` const LIMIT = 20 * Math.PI / 180, FWDV = new T.Vector3(0, 0, 1), UPV = new T.Vector3(0, 1, 0);
 const frameOf = (d, turn) => {const y = d.clone().normalize(), f = FWDV.clone(), u = Math.abs(y.dot(f)) > .7 ? UPV : f, x = new T.Vector3().crossVectors(y, u).normalize(); return new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, new T.Vector3().crossVectors(x, y)))};
 const kidsOf = b => b.children.filter(c => c.isBone && !c.name.startsWith('socket'));
 const nextOf = b => {const k = kidsOf(b), f = k.filter(c => /Index1|Middle1/.test(c.name)); return f[0] || k[0]};
 const dirB = b => {const n = nextOf(b); return n ? wp(n).sub(wp(b)) : b.parent ? wp(b).sub(wp(b.parent)) : null};
 const dirS = b => {const n = nextOf(b), s = srcOf(b), t = n && srcOf(n); return (t ? wp(t).sub(wp(s)) : wp(s).sub(wp(srcOf(b.parent)))).applyQuaternion(G)};
 for (const top of ['upperarm_L', 'upperarm_R', 'thigh_L', 'thigh_R']) {
  const b0 = byName(top); if (!b0 || !srcOf(b0) || dirB(b0).angleTo(dirS(b0)) < LIMIT) continue;
  b0.traverse(b => {
   if (!b.isBone || !C.has(b) || b.name.startsWith('socket') || !srcOf(b)) return;
   const turn = frameOf(dirS(b)).multiply(frameOf(dirB(b)).invert());   // body rest -> source rest
   C.set(b, G.clone().multiply(wq(srcOf(b))).invert().multiply(turn).multiply(wq(b)));
  });
 }
 const hipsRest = wp(hips), srcHipsRest`);
 // 2. Every hand pose touches only its own fingers, as grip_R already does.
 s = swap(s, "  for (const k of ['attack', 'chop']) if (clips[k]) clips[k + 'Up']", `  for (const [k, sd] of [['grip_L', 'L'], ['fist_R', 'R'], ['fist_L', 'L']]) if (clips[k]) {
   const fs = new Set(); g.scene.traverse(o => {if (o.isBone && o.name === 'hand_' + sd) o.traverse(c => {if (c.isBone && c !== o && !c.name.startsWith('socket')) fs.add(c.name)})});
   clips[k] = new T.AnimationClip(k, clips[k].duration, clips[k].tracks.filter(tr => fs.has(tr.name.split('.')[0])));
  }
  for (const k of ['attack', 'chop']) if (clips[k]) clips[k + 'Up']`);
 return s;
}
