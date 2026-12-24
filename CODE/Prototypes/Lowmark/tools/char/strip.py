# A contact strip of one clip from headless Blender: n evenly spaced frames from
# the side (or front), for checking poses and foot planting.
#   blender -b --factory-startup -P tools/char/strip.py -- body.glb out.png --clip walk [--n 8] [--view side|front|three]
import bpy, sys, os, math, argparse, tempfile
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('out')
ap.add_argument('--clip', default='walk'); ap.add_argument('--n', type=int, default=8)
ap.add_argument('--view', default='side'); ap.add_argument('--size', type=int, default=360)
ap.add_argument('--parts', default='')
A = ap.parse_args(argv)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath(A.src), disable_bone_shape=True)
scene = bpy.context.scene
arm = next(o for o in scene.objects if o.type == 'ARMATURE')
want = set(A.parts.split(',')) if A.parts else set()
for o in scene.objects:
    if o.type == 'MESH' and o.name.startswith('part_') and o.name[5:] not in want: o.hide_render = True
ad = arm.animation_data
act = next(a for a in bpy.data.actions if a.name == A.clip or a.name.startswith(A.clip + '_') or a.name.startswith(A.clip))
for t in ad.nla_tracks: t.mute = True
ad.action = act
if hasattr(ad, 'action_slot') and act.slots: ad.action_slot = act.slots[0]
f0, f1 = act.frame_range
scene.render.engine = 'BLENDER_WORKBENCH'
sh = scene.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_shadows = False
scene.render.resolution_x = A.size; scene.render.resolution_y = int(A.size * 1.3)
cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); scene.collection.objects.link(cam); scene.camera = cam
cd.type = 'ORTHO'; cd.ortho_scale = 2.3
d = {'side': Vector((-1, 0, 0)), 'front': Vector((0, -1, 0)), 'three': Vector((-0.8, -1, 0)).normalized()}[A.view]
cam.location = Vector((0, 0, 0.95)) + d * 6
cam.rotation_euler = (math.pi / 2, 0, math.atan2(d.x, -d.y))
# Ground line.
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0))
tmp = tempfile.mkdtemp()
files = []
for i in range(A.n):
    f = f0 + (f1 - f0) * i / A.n
    scene.frame_set(int(f), subframe=f - int(f))
    p = os.path.join(tmp, '%02d.png' % i); scene.render.filepath = p
    bpy.ops.render.render(write_still=True); files.append(p)
imgs = [bpy.data.images.load(p) for p in files]
W, H = imgs[0].size
out = bpy.data.images.new('strip', W * len(imgs), H)
px = [0.0] * (W * len(imgs) * H * 4)
for k, im in enumerate(imgs):
    src = list(im.pixels)
    for y in range(H):
        row = src[y * W * 4:(y + 1) * W * 4]
        o = (y * W * len(imgs) + k * W) * 4
        px[o:o + W * 4] = row
out.pixels = px
out.filepath_raw = os.path.abspath(A.out); out.file_format = 'PNG'; out.save()
print('strip', A.out, f0, f1)
