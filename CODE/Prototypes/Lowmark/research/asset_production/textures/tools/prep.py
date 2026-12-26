"""Step 1 (Blender, background): copy a model, author its UVs, and write per-texel geometry buffers for the painter.

blender -b --factory-startup -P prep.py -- <work folder> <size> <asset ids>
The source .blend is opened read-only and never saved. Geometry, origin, anchors and _PART are untouched; only a UV layer is added.
Writes <id>.npz (buffers), <id>.blend (working copy).
"""
import bpy, bmesh, sys, os, math, json, time
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'skirl_warhammer': 'prototypes', 'iron_shield': 'prototypes', 'iron_sword': 'prototypes', 'steel_greatsword': 'prototypes', 'timber_bow': 'prototypes'}
SETS = ('battleaxe', 'curved_sword', 'dagger', 'greatsword', 'hatchet', 'mace', 'pickaxe', 'polearm', 'spear', 'sword', 'warhammer', 'crossbow', 'shield')


def source(id):
    s = SRC.get(id) or next(s for s in SETS if id.endswith('_' + s) and (s != 'sword' or not id.endswith('curved_sword')))
    return os.path.join(ROOT, 'models', 'blend', s + '.blend')


def load(id):
    bpy.ops.wm.open_mainfile(filepath=source(id)); keep = bpy.data.objects[id]; fam = [keep] + list(keep.children)
    for o in list(bpy.data.objects):
        if o not in fam: bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):
        if keep.name not in c.objects: bpy.data.collections.remove(c)
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    keep.location = (0, 0, 0); return [o for o in fam if o.type == 'MESH']


def components(me):
    p = list(range(len(me.vertices)))
    def f(a):
        while p[a] != a: p[a] = p[p[a]]; a = p[a]
        return a
    for e in me.edges: p[f(e.vertices[0])] = f(e.vertices[1])
    r = {}; return [r.setdefault(f(l.vertices[0]), len(r)) for l in me.polygons]


def is_tube(vs):
    """Long, roughly round part: gets one lengthwise seam instead of many flat charts. Returns its axis."""
    P = np.array(vs); C = P - P.mean(0); w, V = np.linalg.eigh(C.T @ C / len(P)); a = V[:, 2]; L = np.ptp(C @ a); q = C @ V[:, :2]; W = np.ptp(q, 0)
    return (a, L) if L > 3.2 * W.max() and W.max() < 2.2 * W.min() else None


def buried(o, rays=40):
    """How buried each face is: 2 never seen (haft under the grip, plate backs inside a joint), 1 less than a third seen, 0 open."""
    from mathutils.bvhtree import BVHTree
    import random
    me = o.data; me.calc_loop_triangles(); r = random.Random(4); tree = BVHTree.FromPolygons([v.co[:] for v in me.vertices], [t.vertices[:] for t in me.loop_triangles]); D = [Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized() for _ in range(rays)]; out = []
    me.calc_loop_triangles(); hit = np.zeros((len(me.polygons), 2)); B = [(1/3, 1/3), (.08, .08), (.84, .08), (.08, .84), (.46, .46), (.08, .46), (.46, .08), (.2, .6), (.6, .2), (.2, .2)]      # on the real triangles, because twisted quads bulge past their centre
    for t in me.loop_triangles:
        n = t.normal; V = [me.vertices[i].co for i in t.vertices]
        for u, v in B: q = V[0] * (1 - u - v) + V[1] * u + V[2] * v + n * 6e-4; hit[t.polygon_index] += (t.area * any(tree.ray_cast(q, d if d.dot(n) > 0 else -d, 3)[0] is None for d in D), t.area)
    f = hit[:, 0] / hit[:, 1].clip(1e-12); out = [2 if x == 0 else 1 if x < .3 else 0 for x in f]
    return out


def unwrap(o, comp, margin):
    """Seams at firm corners, one back seam on hafts and wraps, equal texel density, axis-aligned packing."""
    me = o.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='UVMap'); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bm = bmesh.from_edit_mesh(me); bm.faces.ensure_lookup_table(); groups = {}
    hide = buried(o); hidden = {}
    whole = {}
    for f in bm.faces: whole.setdefault(comp[f.index], []).append(f)
    axis = {c: is_tube([tuple(v.co) for v in {v for f in g for v in f.verts}]) for c, g in whole.items()}; done = set()
    for f in bm.faces:           # connected patches of one part that are either all seen or all buried
        if f.index in done: continue
        c, st, g = comp[f.index], [f], []; done.add(f.index)
        while st:
            a = st.pop(); g.append(a)
            for e in a.edges:
                for b in e.link_faces:
                    if b.index not in done and hide[b.index] == hide[a.index]: done.add(b.index); st.append(b)
        groups[(c, hide[f.index], f.index)] = g
    for (c, gone, _), g in groups.items():
        if gone: hidden.update({f.index: gone for f in g})
        vs = list({v for f in g for v in f.verts}); t = axis[c] if not gone and any(abs(f.normal.dot(Vector(axis[c][0]))) <= .8 for f in g if axis[c]) else None
        for f in bm.faces: f.select = False
        for f in g: f.select = True
        bmesh.update_edit_mesh(me)
        if t is None: bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=.002, area_weight=.0, correct_aspect=True, scale_to_bounds=False); continue
        # hafts and wraps: unrolled straight from their axis, grain along V, one seam on the far side
        a = Vector(t[0]); a = -a if a.z < 0 else a; whole_v = {v for f in whole[c] for v in f.verts}; mid = sum((v.co for v in whole_v), Vector()) / len(whole_v); y = (Vector((0, 1, 0)) - a * a.y).normalized() if abs(a.y) < .9 else Vector((1, 0, 0)); x = y.cross(a)
        caps = [f for f in g if abs(f.normal.dot(a)) > .8]; side = [f for f in g if f not in caps]; uv = bm.loops.layers.uv.active; rad = lambda p: ((p - mid) - a * (p - mid).dot(a)); R = np.mean([rad(l.vert.co).length for f in side for l in f.loops]); ang = lambda p: math.atan2(rad(p).dot(x), -rad(p).dot(y))
        for f in side:
            fc = sum((rad(l.vert.co).normalized() for l in f.loops), Vector()); k = math.atan2(fc.dot(x), -fc.dot(y))
            for l in f.loops: d = ang(l.vert.co) - k; d = (d + math.pi) % (2 * math.pi) - math.pi; l[uv].uv = ((k + d) * R, (l.vert.co - mid).dot(a))
        if caps:
            for f in g: f.select = f in caps
            bmesh.update_edit_mesh(me); bpy.ops.uv.smart_project(angle_limit=math.radians(58), island_margin=.002, correct_aspect=True, scale_to_bounds=False)
    for f in bm.faces: f.select = True
    bmesh.update_edit_mesh(me); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); uv = bm.loops.layers.uv.active; o['hidden_faces'] = len(hidden)
    for f in bm.faces:          # buried islands keep a token share of the sheet
        if f.index in hidden:
            for l in f.loops: l[uv].uv *= .08 if hidden[f.index] == 2 else .30
    bmesh.update_edit_mesh(me)
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='SCALED', margin=margin, shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT')


def rasterise(o, comp, S):
    """Exact per-texel triangle lookup: position, shading normal, facet normal, part and zone."""
    me = o.data; me.calc_loop_triangles(); uv = np.array([d.uv[:] for d in me.uv_layers[0].data]); co = np.array([v.co[:] for v in me.vertices]); cn = np.array([c.vector[:] for c in me.corner_normals]); zone = np.array([d.value for d in me.attributes['_PART'].data])
    tri = np.full((S, S), -1, np.int32); P = np.zeros((S, S, 3), np.float32); N = np.zeros_like(P); G = np.zeros_like(P); C = np.full((S, S), -1, np.int16); Z = np.full((S, S), -1, np.int8); clash = 0; ob = 0.
    for i, t in enumerate(me.loop_triangles):
        q = uv[list(t.loops)] * S; x0, y0 = np.floor(q.min(0) - 1).astype(int).clip(0); x1, y1 = np.ceil(q.max(0) + 1).astype(int).clip(0, S)
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, c = q; D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(D) < 1e-9: continue
        v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / D; w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / D; m = (v >= -1e-6) & (w >= -1e-6) & (v + w <= 1 + 1e-6)
        if not m.any(): continue
        yy, xx = np.nonzero(m); v, w = v[m], w[m]; B = np.stack([1 - v - w, v, w], 1); yy = yy + y0; xx = xx + x0
        inner = (B > 1e-3).all(1); clash += int((tri[yy, xx][inner] >= 0).sum()); tri[yy, xx] = i
        P[yy, xx] = B @ co[list(t.vertices)]; n = B @ cn[list(t.loops)]; N[yy, xx] = n / np.linalg.norm(n, axis=1, keepdims=True).clip(1e-6); G[yy, xx] = t.normal[:]; C[yy, xx] = comp[t.polygon_index]; Z[yy, xx] = round(zone[t.vertices[0]])
    return dict(tri=tri, P=P, N=N, G=G, C=C, Z=Z), clash


def edges(o, comp):
    """Firm edges per part: end points, signed angle (+ convex, - concave)."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); out = []
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        a = e.calc_face_angle_signed(0)
        if abs(a) > math.radians(9): out.append((*e.verts[0].co, *e.verts[1].co, math.degrees(a), comp[e.link_faces[0].index], 0. if e.smooth else 1., *((e.link_faces[0].normal + e.link_faces[1].normal).normalized())))
    bm.free(); return np.array(out, np.float32)


def bake_ao(obs, o, S, samples=32):
    """Contact (short) and form (long) occlusion through Cycles emission bakes."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; out = {}; keep = list(o.data.materials); idx = [p.material_index for p in o.data.polygons]
    sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6   # the GPU path compiles ray kernels for minutes; the CPU takes seconds
    m = bpy.data.materials.new('AO'); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); ao = T.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = samples; em = T.nodes.new('ShaderNodeEmission'); mo = T.nodes.new('ShaderNodeOutputMaterial'); T.links.new(ao.outputs['AO'], em.inputs[0]); T.links.new(em.outputs[0], mo.inputs[0]); im = T.nodes.new('ShaderNodeTexImage'); T.nodes.active = im
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    for k, d in (('ao_s', .010), ('ao_l', .060)):
        ao.inputs['Distance'].default_value = d; ao.only_local = False; img = bpy.data.images.new(k, S, S, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'; im.image = img
        bpy.ops.object.bake(type='EMIT', margin=0, use_clear=True); a = np.empty(S * S * 4, np.float32); img.pixels.foreach_get(a); out[k] = a.reshape(S, S, 4)[:, :, 0].copy(); im.image = None; bpy.data.images.remove(img)
    o.data.materials.clear(); [o.data.materials.append(x) for x in keep]
    for p, i in zip(o.data.polygons, idx): p.material_index = i
    bpy.data.materials.remove(m); return out


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; W = os.path.abspath(A[0]); S = int(A[1]); os.makedirs(W, exist_ok=True)
    for id in A[2].split(','):
        t0 = time.time(); obs = load(id); o = obs[0]; before = [tuple(v.co) for v in o.data.vertices]; comp = components(o.data); unwrap(o, comp, 8 / 2048 * 1.0); t1 = time.time()
        for s in obs[1:]:   # a bow string is one flat colour: collapse it onto a texel of its own later
            if not s.data.uv_layers: s.data.uv_layers.new(name='UVMap')
        assert before == [tuple(v.co) for v in o.data.vertices]
        B, clash = rasterise(o, comp, S); t2 = time.time(); B.update(bake_ao(obs, o, S)); t3 = time.time(); me = o.data; me.calc_loop_triangles()
        cen = {}
        for p, c in zip(me.polygons, comp): cen.setdefault(c, []).extend(me.vertices[i].co[:] for i in p.vertices)
        part = [dict(id=c, lo=np.min(v, 0).tolist(), hi=np.max(v, 0).tolist(), n=len({tuple(x) for x in v}), zone=int(B['Z'][B['C'] == c][0]) if (B['C'] == c).any() else -1) for c, v in sorted(cen.items())]
        area3 = sum(t.area for t in me.loop_triangles); cover = float((B['tri'] >= 0).mean()); info = dict(id=id, size=S, tris=len(me.loop_triangles), coverage=round(cover, 3), overlap_texels=clash, texels_per_cm=round(math.sqrt(cover * S * S / area3) / 100, 1), t_uv=round(t1 - t0, 2), t_raster=round(t2 - t1, 2), t_ao=round(t3 - t2, 2), parts=part)
        np.savez(f'{W}/{id}.npz', edges=edges(o, comp), info=json.dumps(info), **B); at = me.attributes.new('part', 'INT', 'FACE'); at.data.foreach_set('value', comp)
        bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{W}/{id}.blend', compress=True)
        print('PREP', {k: v for k, v in info.items() if k != 'parts'}); [print('  PART', p['id'], 'zone', p['zone'], 'n', p['n'], [round(x, 3) for x in p['lo']], [round(x, 3) for x in p['hi']]) for p in part]
