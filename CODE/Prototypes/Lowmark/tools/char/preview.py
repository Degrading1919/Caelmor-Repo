# Review stills of a character GLB (or .blend) from headless Blender: front,
# side, back and face views, optionally posed at a clip frame.
#   blender -b --factory-startup -P tools/char/preview.py -- in.glb outdir [--clip walk --at 0.25] [--parts hair_cropped,cape]
import bpy, sys, os, math, argparse
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--clip', default=''); ap.add_argument('--at', type=float, default=0)
ap.add_argument('--parts', default='*')
ap.add_argument('--size', type=int, default=640)
ap.add_argument('--tag', default='')
A = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
if A.src.endswith('.blend'):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(A.src))
else:
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(A.src), disable_bone_shape=True)
scene = bpy.context.scene
arm = next((o for o in scene.objects if o.type == 'ARMATURE'), None)
meshes = [o for o in scene.objects if o.type == 'MESH']
want = None if A.parts == '*' else set(A.parts.split(','))
for o in meshes:
    if want is not None and o.name.startswith('part_') and o.name[5:] not in want:
        o.hide_render = True
if arm and A.clip:
    ad = arm.animation_data
    act = bpy.data.actions.get(A.clip) or next((a for a in bpy.data.actions if a.name.startswith(A.clip)), None)
    if ad and act:
        for t in ad.nla_tracks: t.mute = True
        ad.action = act
        if hasattr(ad, 'action_slot') and act.slots: ad.action_slot = act.slots[0]
        f0, f1 = act.frame_range
        scene.frame_set(int(round(f0 + (f1 - f0) * A.at)))
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading
sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = True; sh.show_cavity = True
scene.render.resolution_x = A.size; scene.render.resolution_y = int(A.size * 1.25)
scene.render.film_transparent = False
dg = bpy.context.evaluated_depsgraph_get()
lo, hi = Vector((1e9,) * 3), Vector((-1e9,) * 3)
for o in meshes:
    if o.hide_render: continue
    e = o.evaluated_get(dg)
    for v in e.data.vertices:
        w = e.matrix_world @ v.co
        lo = Vector(map(min, lo, w)); hi = Vector(map(max, hi, w))
h = hi.z - lo.z
cam_d = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cam_d); scene.collection.objects.link(cam); scene.camera = cam
cam_d.type = 'ORTHO'
os.makedirs(A.out, exist_ok=True)
c = (lo + hi) / 2
views = {'front': (0, -1, 0), 'side': (-1, 0, 0), 'back': (0, 1, 0), 'three': (-0.7, -1, 0)}
for name, d in views.items():
    d = Vector(d).normalized()
    cam.location = c + d * 6
    cam.rotation_euler = (math.pi / 2, 0, math.atan2(d.x, -d.y))
    cam_d.ortho_scale = h * 1.12
    scene.render.filepath = os.path.join(os.path.abspath(A.out), (A.tag or os.path.basename(A.src).split('.')[0]) + '_' + name + '.png')
    bpy.ops.render.render(write_still=True)
# Face.
cam_d.ortho_scale = 0.36
cam.location = Vector((c.x - 3 * math.sin(math.radians(25)), -3 * math.cos(math.radians(25)), hi.z - 0.13))
cam.rotation_euler = (math.pi / 2, 0, math.radians(-25))
scene.render.filepath = os.path.join(os.path.abspath(A.out), (A.tag or os.path.basename(A.src).split('.')[0]) + '_face.png')
bpy.ops.render.render(write_still=True)
print('height', round(h, 4), 'min', tuple(round(x, 3) for x in lo), 'max', tuple(round(x, 3) for x in hi))
