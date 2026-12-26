# EXPERIMENT (character rigging lab): the shipped importer with a fitted grip.
# Runs tools/char/import_body.py from its own text with two substitutions, so the shipped
# file stays untouched and the difference is exactly what is below.
#   LAB_GRIP=<name>_grip.json blender ... -P lab_import.py -- <import_body.py arguments>
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); IMP = os.path.join(os.path.dirname(HERE), 'import_body.py')
LAB = json.load(open(os.environ['LAB_GRIP'])); src = open(IMP, encoding='utf-8').read()


def swap(a, b):
    global src
    assert src.count(a) == 1, ('import_body.py changed', a); src = src.replace(a, b)


# 1. The hand socket sits where the haft was fitted, not 52% along the hand.
swap("    g = h.head.lerp(h.tail, 0.52)\n", "    g = Vector(LAB['haft']['at']); g.x = abs(g.x) * (1 if sd == 'L' else -1)\n")


def fitted(ARM, clips, meta, rename):
    """Fitted fists and weapon grips for both hands: one-frame poses like the shipped grip_R."""
    import bpy
    from mathutils import Matrix, Quaternion
    inv = {o.replace('mixamorig:', '').replace('mixamorig', ''): n for o, n in rename.items()}
    for lab, act_name in (('haft', 'grip_'), ('fist', 'fist_')):
        for sd, side in (('R', 'Right'), ('L', 'Left')):
            act = bpy.data.actions.new(act_name + sd); ARM.animation_data.action = act; done = []
            for k, m in LAB[lab]['world_turn'][sd].items():
                b = ARM.data.bones[inv[side + 'Hand' + k]]; Rb = b.matrix_local.to_3x3(); pb = ARM.pose.bones[b.name]; pb.rotation_mode = 'QUATERNION'
                pb.rotation_quaternion = (Rb.inverted() @ Matrix(m) @ Rb).to_quaternion(); done.append(pb)
                for f in (0, 1): pb.keyframe_insert('rotation_quaternion', frame=f)
            clips.push(ARM, act, act_name + sd); meta[act_name + sd] = {'loop': True, 'duration': 1 / clips.FPS, 'pose': True}
            for pb in done: pb.rotation_quaternion = Quaternion()
    sys.path.insert(0, HERE); import lab_clips
    for k in ('slash', 'chop'):                          # two-handed takes whose left hand floats beside the haft
        if k in meta: meta[k]['secondHand'] = bool(lab_clips.second_hand(ARM, LAB, inv, k))
    meta['bow'] = lab_clips.bow_draw(ARM, LAB, inv, clips)
    if os.environ.get('LAB_MOVES'): import lab_moves; lab_moves.build(ARM, LAB, inv, clips, meta)


# 2. The fitted poses replace the fixed-angle fist.
swap("g = grip('R')\nif g: meta['grip_R'] = g\n", "fitted(ARM, clips, meta, rename)\n")
swap("    'sockets': list(rig.SOCKETS), 'parts': parts_meta,\n", "    'sockets': list(rig.SOCKETS), 'parts': parts_meta, 'labHaft': {'at': LAB['haft']['at'], 'dir': LAB['haft']['dir']},\n")
exec(compile(src, IMP, 'exec'), {'__name__': '__main__', '__file__': IMP, 'LAB': LAB, 'fitted': fitted})
