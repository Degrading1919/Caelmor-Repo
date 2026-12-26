# EXPERIMENT: photograph the modular cut lines on a <name>_rig.blend.  -- <name>_rig.blend out.png
import bpy, sys, os, numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
src, out = sys.argv[sys.argv.index('--') + 1:][:2]; bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); sc = bpy.context.scene
import types; b = next(o for o in sc.objects if o.type == 'MESH'); me = b.data; b.modifiers.clear(); b.parent = None
for o in [o for o in sc.objects if o is not b]: bpy.data.objects.remove(o)
b.color = (.62, .6, .57, 1); cols = [(1, .25, .1, 1), (.1, .6, 1, 1), (1, .8, .1, 1), (.4, 1, .3, 1), (.9, .2, .9, 1), (.1, 1, .9, 1), (1, .5, 0, 1), (.4, .4, 1, 1)]
wire = b.copy(); wire.data = me.copy(); sc.collection.objects.link(wire); w = wire.modifiers.new('w', 'WIREFRAME'); w.thickness = .0011; w.use_replace = True; wire.color = (.12, .12, .13, 1)
for i, a in enumerate([a for a in me.attributes if a.name.startswith('cut_')]):
    f = np.zeros(len(me.vertices), bool); a.data.foreach_get('value', f); E = [tuple(e.vertices) for e in me.edges if f[e.vertices[0]] and f[e.vertices[1]]]
    cu = bpy.data.curves.new(a.name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .0035
    for x, y in E: s = cu.splines.new('POLY'); s.points.add(1); s.points[0].co = (*me.vertices[x].co, 1); s.points[1].co = (*me.vertices[y].co, 1)
    o = bpy.data.objects.new(a.name, cu); o.color = cols[i % 8]; sc.collection.objects.link(o)
sc.render.engine = 'BLENDER_WORKBENCH'; s = sc.display.shading; s.light = 'STUDIO'; s.color_type = 'OBJECT'; sc.display.render_aa = '16'; sc.view_settings.view_transform = 'Standard'
wd = bpy.data.worlds.new('w'); wd.color = (.05, .05, .055); sc.world = wd
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = 1.8; sc.render.resolution_x, sc.render.resolution_y = 900, 1500
for k, d in (('front', (0, -1, 0)), ('back', (.5, 1, 0))):
    d = Vector(d).normalized(); c.location = Vector((0, 0, .85)) + d * 5; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.abspath(out.replace('.png', f'_{k}.png')); bpy.ops.render.render(write_still=True)
