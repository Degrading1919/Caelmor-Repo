"""Step 6 (Blender, background): write the textured game file and an editable source.

blender -b --factory-startup -P export.py -- <work folder> <out root> <asset id> <variant> <runtime size> [stored map size, 2048]
GLB: same mesh, origin, anchors, _PART and node names as the delivered model, plus UVs and one base-colour texture; provisional vertex colour is dropped.
BLEND: working copy with the stored map linked as switchable materials.
"""
import bpy, sys, os, json, shutil
import numpy as np
from mathutils import Matrix
A = sys.argv[sys.argv.index('--') + 1:]; W, out, id, v, size = os.path.abspath(A[0]), os.path.abspath(A[1]), A[2], A[3], int(A[4]); keep_px = int(A[5]) if len(A) > 5 else 2048; bpy.ops.wm.open_mainfile(filepath=f'{W}/{id}.blend'); obs = [o for o in bpy.data.objects if o.type == 'MESH']; root = bpy.data.objects[id]


def mat(name, png):
    m = bpy.data.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links.new; b = N['Principled BSDF']; t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(png); L(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .62; b.inputs['Metallic'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .3; m.use_backface_culling = True; return m
def use(o, m):
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
before = [tuple(x.co) for x in root.data.vertices]
for d in ('glb', 'blend', 'maps'): os.makedirs(f'{out}/{d}', exist_ok=True)
png = f'{out}/maps/{id}_basecolor_{size}.png'; shutil.copy(f'{W}/{id}_{v}_{size}.png', png); full = f'{out}/maps/{id}_basecolor_{keep_px}.png'; shutil.copy(f'{W}/{id}_{v}.png' if keep_px == 2048 else f'{W}/{id}_{v}_{keep_px}.png', full)
shared = mat('Caelmor item', png); [use(o, shared) for o in obs]      # a bow's string uses a swatch on the same sheet
keep = {}
for o in obs:
    for a in [c.name for c in o.data.color_attributes]: o.data.color_attributes.remove(o.data.color_attributes[a])
    if 'part' in o.data.attributes: o.data.attributes.remove(o.data.attributes['part'])
bpy.ops.object.select_all(action='DESELECT')
HEAD = {'male': (0, -.004, 1.612), 'female': (0, -.027, 1.568)}.get(id.rsplit('_', 1)[-1]) if '_head_' in id else None      # helmets hang on the head socket, unskinned (integration/CONVENTIONS.md)
if HEAD: root.modifiers.clear(); root.vertex_groups.clear(); root.parent = None; root.data.transform(Matrix.Translation([-x for x in HEAD]))
rig = [m.object for m in root.modifiers if getattr(m, 'object', None)]
for o in [root] + list(root.children) + rig: o.select_set(True)
for m in root.modifiers: m.show_viewport = m.show_render = True
names = {o: o.name for o in root.children}
for o in names: o.name = o['anchor'] if 'anchor' in o else o.name.split('__')[-1]
bpy.ops.export_scene.gltf(filepath=f'{out}/glb/{id}.glb', export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_vertex_color='NONE', export_attributes=True, export_extras=True, export_texcoords=True, export_image_format='AUTO')
for o, n in names.items(): o.name = n
if HEAD: root.data.transform(Matrix.Translation(HEAD))
big = mat(f'{id} painted {keep_px}', full); [use(o, big) for o in obs]; assert np.abs(np.array(before) - np.array([tuple(x.co) for x in root.data.vertices])).max() < 1e-6
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{out}/blend/{id}.blend', compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile()
print('EXPORT', id, v, size, 'glb', os.path.getsize(f'{out}/glb/{id}.glb'), 'tris', sum(len(p.vertices) - 2 for o in obs for p in o.data.polygons))
