# Reads real clip frames from a game rig and stores them as pose turns for the fitting bodies, so worn pieces are checked in the poses the game uses.
#   blender -b --factory-startup -P tools/clip_poses.py -- <rig.glb>     writes tools/poses.json
import bpy, json, os, sys
FRAMES = {'windup': ('impact_2h', 11), 'strike': ('impact_2h', 18), 'draw': ('bow', 24), 'stride': ('run', 6), 'stride2': ('run', 21), 'guard': ('block', 11)}
N = {'hips': 'Hips', 'spine': 'Spine', 'x_Spine1': 'Spine1', 'chest': 'Spine2', 'neck': 'Neck', 'head': 'Head'}
for a, b in (('L', 'Left'), ('R', 'Right')): N.update({f'shoulder_{a}': b + 'Shoulder', f'upperarm_{a}': b + 'Arm', f'forearm_{a}': b + 'ForeArm', f'hand_{a}': b + 'Hand', f'thigh_{a}': b + 'UpLeg', f'shin_{a}': b + 'Leg', f'foot_{a}': b + 'Foot', f'toe_{a}': b + 'ToeBase'})
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=sys.argv[-1]); ar = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); out = {}; print('BONES', [b.name for b in ar.data.bones if b.name not in N])
for k, (clip, f) in FRAMES.items():
    ad = ar.animation_data or ar.animation_data_create(); [setattr(t, 'mute', True) for t in ad.nla_tracks]; act = bpy.data.actions[clip]; ad.action = act
    if act.slots: ad.action_slot = act.slots[0]
    bpy.context.scene.frame_set(f); D = {p.name: (p.matrix @ p.bone.matrix_local.inverted()).to_quaternion() for p in ar.pose.bones}; q = {}
    for p in ar.pose.bones:
        if p.name in N:
            up = p.parent
            while up and up.name not in N: up = up.parent
            q[N[p.name]] = [round(x, 5) for x in ((D[up.name].inverted() if up else 1) @ D[p.name] if up else D[p.name])]
    out[k] = q
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'poses.json'), 'w'), indent=0); print('WROTE', list(out))
