"""Step 2 (Blender, background): render the approved concept source without its sheet: six straight views with colour, position and zone.

blender -b --factory-startup -P concept_views.py -- <work folder> <pixels per metre> <asset id> [views]
Opens concepts/blend/*.blend read-only. The concept is moved onto the model's origin by matching bounds (the shield model has a fitted arm gap).
"""
import bpy, sys, os, json, time
import numpy as np
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BLEND = {'skirl_warhammer': 'skirl_warhammer', 'iron_shield': 'iron_sword_shield', 'iron_sword': 'iron_sword_shield', 'steel_greatsword': 'steel_greatsword_timber_bow', 'timber_bow': 'steel_greatsword_timber_bow'}
VIEWS = {'front': (0, -1, 0), 'back': (0, 1, 0), 'left': (-1, 0, 0), 'right': (1, 0, 0), 'top': (0, 0, 1), 'under': (0, 0, -1)}
WOODS = ('timber', 'riverash', 'charwood', 'stillwillow', 'stormwood', 'bogoak', 'ventpine', 'glasswood'); WRAPS = ('rawhide', 'brownleather', 'navyleather', 'bonehide', 'reed', 'wool', 'peathide', 'umberleather', 'charwire', 'greyhide', 'ivory', 'string')
METALS = ('copper', 'iron', 'steel', 'cinderbrand', 'stillsilver', 'skirl', 'mirewrought', 'ashsteel', 'hollowglass', 'deepwrought', 'dawnmetal')


def frame(d):
    q = (-Vector(d)).to_track_quat('-Z', 'Y'); return q, q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
def emit(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); e = T.nodes.new('ShaderNodeEmission'); o = T.nodes.new('ShaderNodeOutputMaterial'); T.links.new(e.outputs[0], o.inputs[0]); return m, T, e


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; W = os.path.abspath(A[0]); ppm = float(A[1]); id = A[2]; views = A[3].split(',') if len(A) > 3 else list(VIEWS); t0 = time.time()
    src = os.path.join(ROOT, 'concepts', 'blend', BLEND.get(id, id.split('_')[0] + '_weapons') + '.blend'); bpy.ops.wm.open_mainfile(filepath=src); sc = bpy.context.scene
    for c in list(sc.collection.children): c.hide_render = c.name != id
    obs = [o for o in bpy.data.collections[id].objects if o.type == 'MESH']; info = json.loads(str(np.load(f'{W}/{id}.npz')['info']))
    P = np.array([o.matrix_world @ v.co for o in obs for v in o.data.vertices]); L, H = P.min(0), P.max(0); lo = np.min([p['lo'] for p in info['parts']], 0); hi = np.max([p['hi'] for p in info['parts']], 0)
    if 'shield' in id: d = Vector(((lo[0] + hi[0] - L[0] - H[0]) / 2, lo[1] - L[1], (lo[2] + hi[2] - L[2] - H[2]) / 2))
    else: d = Vector((0, 0, 0))
    for o in obs: o.location += d
    bpy.context.view_layer.update(); P += np.array(d); L, H = P.min(0), P.max(0)
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.film_transparent = True; sc.render.use_persistent_data = False; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '32'
    cam = bpy.data.objects.new('ProjCam', bpy.data.cameras.new('ProjCam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.clip_end = 20
    mp, T, e = emit('POS'); g = T.nodes.new('ShaderNodeNewGeometry'); T.links.new(g.outputs['Position'], e.inputs[0]); Z = {}
    for k in range(5): Z[k], _, e = emit(f'Z{k}'); e.inputs[0].default_value = (k / 10, 0, 0, 1)
    keep = {o: list(o.data.materials) for o in obs}; meta = dict(ppm=ppm, shift=list(d), views={}); out = {}
    def zone(n): b = n.split('.')[0]; return 1 if b in WOODS else 2 if b in WRAPS else 4 if n.endswith('.dark') else 0 if b in METALS else 3
    for v in views:
        q, R, U = frame(VIEWS[v]); us = P @ np.array(R); vs = P @ np.array(U); x0, y1 = us.min() - .01, vs.max() + .01; w, h = round((us.max() + .01 - x0) * ppm), round((y1 - vs.min() + .01) * ppm)
        sc.render.resolution_x, sc.render.resolution_y = w, h; cam.data.ortho_scale = max(w, h) / ppm; cam.rotation_euler = q.to_euler(); cam.location = R * (x0 + w / ppm / 2) + U * (y1 - h / ppm / 2) + Vector(VIEWS[v]) * 5
        for kind, spp in (('col', 12), ('pos', 1), ('zone', 1)):
            for o in obs:
                for i, m in enumerate(keep[o]): o.data.materials[i] = m if kind == 'col' else mp if kind == 'pos' else Z[zone(m.name)]
            sc.cycles.samples = spp; sc.cycles.pixel_filter_type = 'BOX' if spp == 1 else 'BLACKMAN_HARRIS'; sc.cycles.filter_width = .01 if spp == 1 else 1.5; fp = f'{W}/_{id}_{v}_{kind}.exr'; sc.render.filepath = fp; bpy.ops.render.render(write_still=True)
            im = bpy.data.images.load(fp); im.colorspace_settings.name = 'Non-Color'; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, 4); bpy.data.images.remove(im); os.remove(fp)
            out[f'{v}_{kind}'] = a if kind == 'col' else a[:, :, :3] if kind == 'pos' else np.where(a[:, :, 3] > .5, np.round(a[:, :, 0] * 10), -1).astype(np.int8)
        meta['views'][v] = dict(R=list(R), U=list(U), D=VIEWS[v], x0=x0, y0=y1 - h / ppm, w=w, h=h)
    meta['seconds'] = round(time.time() - t0, 1); np.savez(f'{W}/{id}_concept.npz', meta=json.dumps(meta, default=float), **out); print('CONCEPT', id, meta['seconds'], {v: (m['w'], m['h']) for v, m in meta['views'].items()}, 'shift', list(d))
