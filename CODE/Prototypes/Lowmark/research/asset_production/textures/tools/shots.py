"""Step 4 (Blender, background): render variants under identical cameras, light, scale and background.

blender -b --factory-startup -P shots.py -- <work folder> <out folder> <asset id> <variants> <views> <modes> [pixels per metre] [texture folder] [suffix]
variants: M (model as delivered, vertex colour), A, B, C, N (B with normal and roughness), Cn; concept (O) comes from the concept source.
modes: unlit, lit. views: names below; 'play' is the game camera (58 degree lens, 7.5 m, 32 degree pitch, 1080 lines).
"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
VIEW = {'side': (0, -1, 0), 'three': (-.68, -.80, .32), 'rear': (.62, .78, .32), 'back': (0, 1, 0), 'low': (-.55, -.75, -.40)}


def tex_mat(id, v, tex, suf):
    m = bpy.data.materials.new(v); m.use_nodes = True; T = m.node_tree; N, L = T.nodes, T.links.new; N.clear(); o = N.new('ShaderNodeOutputMaterial'); e = N.new('ShaderNodeEmission'); b = N.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value = .62; b.inputs['Specular IOR Level'].default_value = .3
    def img(n, data=False):
        t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{tex}/{n}.png'); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t
    if v == 'M': c = N.new('ShaderNodeVertexColor'); c.layer_name = 'Col'
    else: c = img(f'{id}_{v[0] if v != "N" else "B"}{suf}')
    L(c.outputs[0], e.inputs[0]); L(c.outputs[0], b.inputs['Base Color'])
    if v in ('N', 'Cn'):
        k = 'B' if v == 'N' else 'C'; n = img(f'{id}_{k}_normal', True); q = N.new('ShaderNodeNormalMap'); L(n.outputs[0], q.inputs['Color']); L(q.outputs[0], b.inputs['Normal']); r = img(f'{id}_{k}_orm', True); s = N.new('ShaderNodeSeparateColor'); L(r.outputs[0], s.inputs[0]); L(s.outputs[1], b.inputs['Roughness'])
    return m, T, e, b, o


def scene():
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = True
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.80, .88, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .62
    for d, e, col in (((-.5, -.7, .8), 1.9, (1, .95, .86)), ((.7, .5, .3), .35, (.8, .88, 1))):
        l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.angle = .2; l.color = col; o = bpy.data.objects.new('s', l); sc.collection.objects.link(o); o.rotation_euler = (-Vector(d)).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; return sc, c


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; W, out, id = os.path.abspath(A[0]), os.path.abspath(A[1]), A[2]; variants, views, modes = (A[i].split(',') for i in (3, 4, 5)); ppm = float(A[6]) if len(A) > 6 else 900; tex = os.path.abspath(A[7]) if len(A) > 7 else W; suf = A[8] if len(A) > 8 else ''; os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=f'{W}/{id}.blend'); obs = [o for o in bpy.data.objects if o.type == 'MESH']; pts = np.array([o.matrix_world @ v.co for o in obs for v in o.data.vertices])
    groups = {}
    if 'O' in variants:
        import concept_views as cv
        src = os.path.join(cv.ROOT, 'concepts', 'blend', cv.BLEND.get(id, id.split('_')[0] + '_weapons') + '.blend'); shift = json.loads(str(np.load(f'{W}/{id}_concept.npz')['meta']))['shift']
        with bpy.data.libraries.load(src) as (a, b): b.collections = [id]
        c = b.collections[0]; bpy.context.scene.collection.children.link(c); groups['O'] = [o for o in c.objects if o.type == 'MESH']
        for o in groups['O']: o.location += Vector(shift)
    sc, cam = scene(); mats = {v: tex_mat(id, v, tex, suf) for v in variants if v != 'O'}
    for v in variants:
        for o in obs + groups.get('O', []): o.hide_render = (o in obs) == (v == 'O')
        if v != 'O':
            for o in obs:
                o.data.materials.clear(); o.data.materials.append(mats[v][0]); [setattr(p, 'material_index', 0) for p in o.data.polygons]
        for mode in modes:
            if v == 'O' and mode == 'lit': continue       # the concept is already a finished, lit picture
            if v != 'O': _, T, e, b, o = mats[v]; T.links.new((e if mode == 'unlit' else b).outputs[0], o.inputs[0])
            sc.cycles.samples = 8 if mode == 'unlit' and v != 'O' else 14
            for w in views:
                if w == 'play':
                    cam.data.type = 'PERSP'; cam.data.sensor_fit = 'VERTICAL'; cam.data.angle = math.radians(58); p = math.radians(32); d = Vector((-.45 * math.cos(p), -.893 * math.cos(p), math.sin(p))); aim = Vector(pts.mean(0)); cam.location = aim + d * 7.5; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); r = 220; sc.render.resolution_x = sc.render.resolution_y = r; cam.data.angle = 2 * math.atan(math.tan(math.radians(29)) * r / 1080)
                else:
                    d = Vector(VIEW[w]).normalized(); q = (-d).to_track_quat('-Z', 'Y'); R, U = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); us, vs = pts @ np.array(R), pts @ np.array(U); g = .012; x0, x1, y0, y1 = us.min() - g, us.max() + g, vs.min() - g, vs.max() + g; X, Y = round((x1 - x0) * ppm), round((y1 - y0) * ppm); sc.render.resolution_x, sc.render.resolution_y = X, Y; cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(X, Y) / ppm; cam.rotation_euler = q.to_euler(); cam.location = R * float(x0 + x1) / 2 + U * float(y0 + y1) / 2 + d * 5
                sc.render.filepath = f'{out}/{id}_{v}_{w}_{mode}.png'; bpy.ops.render.render(write_still=True)
    print('SHOTS', id)
