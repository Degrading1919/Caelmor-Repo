# Review pictures of the built meshes at a fixed scale: side, three-quarter, back, wire and game camera.
import bpy, os, math, json
from mathutils import Vector
VIEW = {'side': (0, -1, 0), 'three': (-.68, -.80, .32), 'back': (.68, -.80, .32), 'game': (-.30, -.80, .53), 'inside': (.55, .80, .32), 'top': (0, -.02, 1), 'front': (-1, 0, 0), 'wire': (0, -1, 0), 'rear': (0, 1, 0)}
def setup():
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'; sc.eevee.taa_render_samples = 16
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .80
    for d, e in (((-.5, -.7, .8), 1.0), ((.7, .5, .3), .25)):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler(); l.angle = .2
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); sc.camera = o
    m = bpy.data.materials.new('WIRE'); m.use_nodes = True; N = m.node_tree.nodes; N.clear(); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (.01, .015, .03, 1); u = N.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(e.outputs[0], u.inputs[0]); return sc, o, m
def run(items, out, ppm=900, views=('side', 'three', 'back', 'wire', 'game'), pad=.012):
    os.makedirs(out, exist_ok=True); sc, cam, wm = setup(); mf = os.path.join(out, 'meta.json'); meta = json.load(open(mf)) if os.path.exists(mf) else {}
    for i in items:
        for o in i.obs: o.hide_render = True
    for it in items:
        for v in views + (('inside',) if it.cat == 'shield' else ()):
            obs = list(it.obs); extra = []
            if v == 'wire':
                for o in it.obs:
                    q = o.copy(); q.data = o.data.copy(); q.data.materials.clear(); q.data.materials.append(wm)
                    for p in q.data.polygons: p.material_index = 0
                    t = q.modifiers.new('t', 'TRIANGULATE'); t = q.modifiers.new('w', 'WIREFRAME'); t.thickness = .0013; t.offset = 1; t.use_even_offset = False; sc.collection.objects.link(q); extra.append(q)
            for o in obs + extra: o.hide_render = False
            d = Vector(VIEW[v]).normalized(); q = (-d).to_track_quat('-Z', 'Y'); R, U = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); P = [w.co for o in obs for w in o.data.vertices]; us, vs = [p.dot(R) for p in P], [p.dot(U) for p in P]
            x0, x1, y0, y1 = min(us) - pad, max(us) + pad, min(vs) - pad, max(vs) + pad; W, H = round((x1 - x0) * ppm), round((y1 - y0) * ppm); sc.render.resolution_x, sc.render.resolution_y = W, H
            cam.data.ortho_scale = max(W, H) / ppm; cam.rotation_euler = q.to_euler(); cam.location = R * (x0 + x1) / 2 + U * (y0 + y1) / 2 + d * 5
            sc.render.filepath = os.path.join(out, f'{it.id}_{v}.png'); bpy.ops.render.render(write_still=True); meta[f'{it.id}_{v}'] = dict(w=W, h=H, ppm=ppm, ox=-x0 * ppm, oy=y1 * ppm)
            for o in obs: o.hide_render = True
            for o in extra: bpy.data.objects.remove(o)
    for i in items:
        for o in i.obs: o.hide_render = False
    json.dump(meta, open(mf, 'w'), indent=1)
