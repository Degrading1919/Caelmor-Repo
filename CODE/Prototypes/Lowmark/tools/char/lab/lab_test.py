# EXPERIMENT (character rigging lab): pose, measure and photograph the candidates.
#   blender -b --factory-startup -P tools/char/lab/lab_test.py -- <dir> <out> name[,name...] [--set full|close|grip]
# Needs <dir>/<name>_kit.blend (import_body.py --keep) and <dir>/<name>_rig.blend
# (lab_rig.py, original polygons). Writes shots and <out>/<name>_poses.json.
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
import rig, clips
a = sys.argv[sys.argv.index('--') + 1:]; DIR, OUT, NAMES = a[0], a[1], a[2].split(','); FAST = '--fast' in a; os.makedirs(OUT, exist_ok=True)
UPV = Vector((0, 0, 1))


def load(n):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(f'{DIR}/{n}_kit.blend')); sc = bpy.context.scene
    arm = next(o for o in sc.objects if o.type == 'ARMATURE'); old = next(o for o in sc.objects if o.type == 'MESH')
    m = json.loads(arm['caelmor'])['map']; inv = {re_(v): k for k, v in m.items()}
    with bpy.data.libraries.load(os.path.abspath(f'{DIR}/{n}_rig.blend')) as (src, dst): dst.objects = ['body']
    b = dst.objects[0]; sc.collection.objects.link(b); b.parent = None; b.matrix_world = Matrix.Identity(4); b.modifiers.clear()
    for g in b.vertex_groups: g.name = inv.get(re_(g.name), g.name)
    lo = np.array([v.co for v in old.data.vertices]); nw = np.array([v.co for v in b.data.vertices])
    b.data.transform(Matrix.Translation(Vector(((lo.min(0) + lo.max(0)) - (nw.min(0) + nw.max(0))) / 2)))
    bpy.data.objects.remove(old); md = b.modifiers.new('a', 'ARMATURE'); md.object = arm
    bpy.context.view_layer.update(); return sc, arm, b


re_ = lambda s: s.replace('mixamorig:', '').replace('mixamorig', '')


def mute_all(arm):
    for t in arm.animation_data.nla_tracks: t.mute = True


def play(sc, arm, clip, f):
    mute_all(arm); arm.animation_data.action = None
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    act = next(s.action for t in arm.animation_data.nla_tracks for s in t.strips if t.name == clip)
    arm.animation_data.action = act
    if act.slots: arm.animation_data.action_slot = act.slots[0]
    sc.frame_set(int(f), subframe=f - int(f)); return act


def pose(sc, arm, P):
    """An authored test pose, in the same angle convention as clips.py."""
    mute_all(arm); arm.animation_data.action = None
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    clips._standing.clear(); have = [n for n in rig.NAMES if n in arm.data.bones]
    for s in 'LR':       # clavicle lift about the world's forward axis, so every rig gets the same lift
        if 'raise_' + s in P:
            S = arm.data.bones['shoulder_' + s].matrix_local.to_3x3(); P['shoulder_' + s] = tuple((S.transposed() @ Matrix.Rotation(-P['raise_' + s], 3, 'Y') @ S).to_euler('ZYX'))
    act = bpy.data.actions.new('tmp'); arm.animation_data.action = act; clips.bake_pose(arm, P, 0, have); sc.frame_set(0)


def crouch(arm, d=.36):
    M = clips.measure(arm); P = {'off': Vector((0, .10, -d))}; h = M['stand'] - d; T, S = M['thigh'], M['shin']; hh = h - M['sole']; fwd = -.10
    L = math.hypot(hh, fwd); bend = math.acos(max(-1, min(1, (L * L - T * T - S * S) / (2 * T * S)))); sw = math.atan2(-fwd, hh) + math.atan2(S * math.sin(bend), T + S * math.cos(bend))
    for s, k in (('L', 1), ('R', -1)):
        P['thigh_' + s] = (sw, 0, k * .22); P['shin_' + s] = (-bend, 0, 0); P['foot_' + s] = (bend - sw, 0, 0)
        P['upperarm_' + s] = (.75, 0, k * .2); P['forearm_' + s] = (1.1, 0, 0)
    P['hips'] = (.35, 0, 0); P['spine'] = (.12, 0, 0); P['chest'] = (.08, 0, 0); P['neck'] = (-.2, 0, 0); P['head'] = (-.25, 0, 0); return P


def overhead(arm):
    P = {'off': Vector()}
    for s, k in (('L', 1), ('R', -1)): P['raise_' + s] = k * .3; P['upperarm_' + s] = (2.75, 0, k * .12); P['forearm_' + s] = (.35, 0, 0)
    return P


def twist(arm):
    P = {'off': Vector(), 'spine': (0, .35, 0), 'chest': (0, .4, 0), 'neck': (0, .35, 0), 'head': (0, .4, 0)}
    P['upperarm_L'] = (1.5, 0, .1); P['forearm_L'] = (2.2, 0, 0); P['upperarm_R'] = (0, 0, -1.5); P['forearm_R'] = (1.5, 0, 0); return P


hp = lambda arm, n: arm.pose.bones[n].head.copy()


def pick(sc, arm, clip, fn):
    act = play(sc, arm, clip, 0); f1 = int(act.frame_range[1]); best = None
    for f in range(0, f1 + 1, 2 if f1 > 60 else 1):
        sc.frame_set(f); v = fn(arm)
        if best is None or v > best[0]: best = (v, f)
    return best[1]


POSES = [('A-pose rest', 'rest', None), ('idle', 'idle', 20), ('walk', 'walk', lambda A: (hp(A, 'foot_L') - hp(A, 'foot_R')).length), ('run', 'run', lambda A: (hp(A, 'foot_L') - hp(A, 'foot_R')).length),
         ('sprint 5.5 m/s (shared clip)', 'srun', .3), ('crouch (test pose)', crouch, None), ('chop: raised', 'chop', lambda A: hp(A, 'hand_R').z), ('chop: impact', 'chop', 28),
         ('one-hand swing', 'swing', lambda A: hp(A, 'hand_R').z), ('slash', 'slash', 48), ('bow draw', 'shoot', lambda A: (hp(A, 'hand_R') - hp(A, 'hand_L')).length),
         ('cast', 'cast', 52), ('arms overhead (test pose)', overhead, None), ('twist and elbow (test pose)', twist, None), ('fallen', 'fall', 72)]


def set_pose(sc, arm, p):
    lab, k, f = p
    if k == 'rest':
        mute_all(arm); arm.animation_data.action = None
        for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
        sc.frame_set(0)
    elif callable(k): pose(sc, arm, k(arm))
    elif k == 'srun': pose(sc, arm, clips.locomotion(clips.measure(arm), f, 5.5)[0])
    else:
        if callable(f): f = pick(sc, arm, k, f)
        play(sc, arm, k, f); return f
    bpy.context.view_layer.update()


def mesh_now(b):
    ev = b.evaluated_get(bpy.context.evaluated_depsgraph_get()); return np.array([v.co for v in ev.data.vertices])


def measure(co, r, tri, polys, base, reg):
    ta = lambda c: np.linalg.norm(np.cross(c[tri[:, 1]] - c[tri[:, 0]], c[tri[:, 2]] - c[tri[:, 0]]), axis=1) / 2
    vol = lambda c: abs(np.einsum('ij,ij->i', c[tri[:, 0]], np.cross(c[tri[:, 1]], c[tri[:, 2]])).sum() / 6)
    a0, a1 = ta(r), ta(co); q = a1 / np.maximum(a0, 1e-9); big = a0 > 2e-6
    t = BVHTree.FromPolygons([tuple(c) for c in co], polys); near = [set(p) for p in polys]
    ov = {(min(i, j), max(i, j)) for i, j in t.overlap(t) if i != j and not near[i] & near[j]}
    # Contact between limbs is normal (thigh on calf in a crouch): count a crossing only within one joint's skin.
    out = {}
    for k, m in (reg or {}).items():     # region figures: q is the area ratio of each triangle in it
        z = q[big & m]; mk = set(np.where(m)[0].tolist())
        out[k] = {'n': len(z), 'crushed': int((z < .3).sum()), 'stretched': int((z > 2.5).sum()), 'p99': round(float(np.percentile(z, 99)), 2), 'stretched_cm2': round(float((a1[big & m] - a0[big & m])[z > 2.5].sum() * 1e4), 1)}
    return {**out, 'volume': round(float(vol(co) / vol(r)), 4), 'crushed': int((q[big] < .3).sum()), 'stretched': int((q[big] > 2.5).sum()), 'crossings': len(ov - base)}, ov


def setup(sc):
    for o in list(sc.objects):
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'OBJECT'; s.show_cavity = True; s.cavity_type = 'BOTH'
    s.show_shadows = False; w = bpy.data.worlds.new('w'); w.color = (.19, .19, .21); sc.world = w; sc.display.render_aa = '16'; sc.view_settings.view_transform = 'Standard'
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; return c


def shot(sc, cam, at, d, scale, res, path):
    d = Vector(d).normalized(); cam.location = Vector(at) + d * 5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.data.ortho_scale = scale
    sc.render.resolution_x, sc.render.resolution_y = res; sc.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True)


CLOSE = [('crouch (test pose)', 'thigh_L', (.45, -1, .1), .62, 'groin and hip'), ('crouch (test pose)', 'shin_L', (1, -.15, 0), .5, 'knee'), ('crouch (test pose)', 'hips', (.5, 1, .25), .7, 'seat'),
         ('arms overhead (test pose)', 'upperarm_L', (.3, -1, 0), .6, 'shoulder, front'), ('arms overhead (test pose)', 'upperarm_L', (.5, 1, .2), .6, 'shoulder, back'),
         ('twist and elbow (test pose)', 'forearm_L', (.7, -1, .5), .45, 'bent elbow'), ('twist and elbow (test pose)', 'neck', (.1, -1, 0), .5, 'turned neck'),
         ('chop: raised', 'upperarm_R', (-.6, -1, .1), .6, 'chop shoulder'), ('run', 'thigh_L', (1, -.3, 0), .8, 'run hip'), ('bow draw', 'hand_L', (.3, -1, .3), .3, 'open hand in clip')]
if __name__ == '__main__':
    for n in NAMES:
        sc, arm, b = load(n); cam = setup(sc); b.color = (.72, .66, .6, 1)
        for p in b.data.polygons: p.use_smooth = True
        set_pose(sc, arm, POSES[0]); r = mesh_now(b); polys = [tuple(p.vertices) for p in b.data.polygons]
        tri = np.array([(p[0], p[i], p[i + 1]) for p in polys for i in range(1, len(p) - 1)]); _, base = measure(r, r, tri, polys, set(), None)
        cen = r[tri].mean(1); sh_ = [np.array(arm.data.bones['upperarm_' + s].head_local) for s in 'LR']; REG = {'shoulder': np.min([np.linalg.norm(cen - c - [0, 0, -.05], axis=1) for c in sh_], 0) < .21}
        res = {'rest_crossings': len(base), 'poses': {}}; tag = {}
        for i, p in enumerate(POSES):
            f = set_pose(sc, arm, p); co = mesh_now(b); m, _ = measure(co, r, tri, polys, base, REG); m['frame'] = f; res['poses'][p[0]] = m; h = arm.pose.bones['hips'].head
            at = Vector((h.x, h.y, 1.0)) if p[1] != 'fall' else Vector((h.x, h.y - .1, .35))
            if FAST: continue
            shot(sc, cam, at, (.62, -1, .12), 2.3, (430, 600), f'{OUT}/{n}_p{i:02d}.png')
            for j, c in enumerate(CLOSE):
                if c[0] == p[0]: shot(sc, cam, arm.pose.bones[c[1]].head, c[2], c[3], (480, 480), f'{OUT}/{n}_c{j:02d}.png')
        W = [len([g for g in v.groups if g.weight > .001]) for v in b.data.vertices]; res['influences'] = {'max': max(W), 'mean': round(sum(W) / len(W), 2), 'unweighted': sum(1 for x in W if not x)}
        json.dump(res, open(f'{OUT}/{n}_poses.json', 'w'), indent=1); print('[lab_test]', n, json.dumps(res))
