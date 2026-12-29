# Share of Hollowglass armor's visible metalwork that is glass (standard: "Glass covers 40 to 55% of the visible metalwork"; armor exception about 25 to 35%).
# Counts pixels from eight level views round the body and from the game camera. Metalwork = the model's metal zone (_PART 0): plates and glass. Mail, cloth, gloves, straps, lining and skin are not counted.
# Glass is told from steel by its red vertex color, so it works on untextured models only.
#   blender -b --factory-startup -P glass_share.py -- --body <fit.blend> --out <prefix> <five glbs>
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
def opt(k): i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
BODY, OUT = opt('--body'), opt('--out'); g = 'female' if 'female' in os.path.basename(BODY) else 'male'
SOCK = dict(male=(0, -.004, 1.612), female=(0, -.027, 1.568))[g]
bpy.ops.wm.open_mainfile(filepath=BODY); sc = bpy.context.scene
def ink(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); q = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], q.inputs[0]); return m
INK = [ink('glass', (1, 0, 0)), ink('steel', (0, 1, 0)), ink('other', (0, 0, 1))]
for o in [o for o in bpy.data.objects if o.type == 'MESH']: o.data.materials.clear(); o.data.materials.append(INK[2])
for f in a:
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in old]; sk = any(o.type == 'ARMATURE' for o in new)
    for o in new:
        if not sk and o.parent is None: o.location += Vector(SOCK)
        if o.type != 'MESH': continue
        if o.name.startswith('Icosphere'): o.hide_render = True; continue
        me = o.data; zone = me.attributes['_PART'].data; ca = me.color_attributes[0]; cd = ca.data; o.data.materials.clear()
        for m in INK: me.materials.append(m)
        for p in me.polygons:
            z = max(zone[v].value for v in p.vertices); c = np.mean([cd[i if ca.domain == 'CORNER' else me.loops[i].vertex_index].color[:3] for i in p.loop_indices], 0)
            p.material_index = 2 if z > .5 else 0 if c[0] > 3 * max(c[1], 1e-5) else 1
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (1, 1, 1, 1)
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.resolution_x, sc.render.resolution_y = 600, 1000
G = M = 0
for v in [0, 45, 90, 135, 180, 225, 270, 315, 'game']:
    t = Vector((0, 0, .9)); y, p, d = (math.radians(25), math.radians(32), 7.5) if v == 'game' else (math.radians(v), 0, 6)
    cam.data.type = 'PERSP' if v == 'game' else 'ORTHO'; cam.data.angle = math.radians(18); cam.data.ortho_scale = 1.95
    cam.location = t + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * d; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
    fp = f'{OUT}_{v}.png'; sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(fp); px = np.array(im.pixels[:]).reshape(-1, 4)[:, :3]; gl = int(((px[:, 0] > .6) & (px[:, 1] < .4) & (px[:, 2] < .4)).sum()); st = int(((px[:, 1] > .6) & (px[:, 0] < .4) & (px[:, 2] < .4)).sum())
    print(f'GLASS {g} {v}: {gl / (gl + st):.1%}')
    if v != 'game': G += gl; M += gl + st
print(f'GLASS {g} ALL eight level views: {G / M:.1%}')
