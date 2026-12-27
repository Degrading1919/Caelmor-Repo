"""Step 1 (Blender, background): copy a model, author its UVs, and write per-texel geometry buffers for the painter.

blender -b --factory-startup -P prep.py -- <work folder> <size> <asset ids>
The source .blend is opened read-only and never saved. Geometry, origin, anchors and _PART are untouched; only a UV layer is added.
Writes <id>.npz (buffers), <id>.blend (working copy).
"""
import bpy, bmesh, sys, os, math, json, time
import numpy as np
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = {'skirl_warhammer': 'prototypes', 'iron_shield': 'prototypes', 'iron_sword': 'prototypes', 'steel_greatsword': 'prototypes'}
SETS = ('battleaxe', 'curved_sword', 'dagger', 'greatsword', 'hatchet', 'mace', 'pickaxe', 'polearm', 'spear', 'sword', 'warhammer', 'crossbow', 'shield', 'bow', 'staff')


def source(id):
    if id.endswith('_tool'): return os.path.join(ROOT, 'models', 'blend', 'tools.blend')
    s = SRC.get(id) or ('iron_armour' if id.startswith('iron_') and id.endswith('male') else None) or next(s for s in SETS if id.endswith('_' + s) and (s != 'sword' or not id.endswith('curved_sword')))
    return os.path.join(ROOT, 'models', 'blend', s + '.blend')


def load(id):
    bpy.ops.wm.open_mainfile(filepath=source(id)); keep = bpy.data.objects[id]; fam = [keep] + list(keep.children)
    for o in list(fam):      # worn pieces are painted in their rest pose; armature and weights stay for export
        for m in o.modifiers: m.show_viewport = m.show_render = False; fam += [m.object] if getattr(m, 'object', None) else []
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


KEEP = None      # optional test (face, zone): buried at rest but seen in motion, so it keeps full texel density
BURIED = .08      # scale (or a function of the face) of faces that are never seen; raise it where moving layers let them through, or they borrow a neighbour's colour
BURIED_LIMIT = None      # finer seam angle for buried patches only, when they fold over themselves
GROW = None      # optional scale (face): extra texel density for parts with a fine pattern
def unwrap(o, comp, margin, S, limit=58, tubes=True):
    """Seams at firm corners, one back seam on hafts and wraps, equal texel density, axis-aligned packing."""
    me = o.data; vz = [round(d.value) for d in me.attributes['_PART'].data]
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='UVMap'); bpy.context.view_layer.objects.active = o
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_mode(type='FACE'); bm = bmesh.from_edit_mesh(me); bm.faces.ensure_lookup_table(); groups = {}
    hide = buried(o); hidden = {}
    if KEEP: hide = [0 if KEEP(f, vz[f.verts[0].index]) else h for f, h in zip(bm.faces, hide)]
    whole = {}
    for f in bm.faces: whole.setdefault(comp[f.index], []).append(f)
    zone = {c: vz[g[0].verts[0].index] for c, g in whole.items()}; axis = {c: is_tube([tuple(v.co) for v in {v for f in g for v in f.verts}]) if tubes and zone[c] in (1, 2) else None for c, g in whole.items()}      # only wood and wraps are round; a metal bar keeps flat charts
    done = set()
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
        if t is None: bpy.ops.uv.smart_project(angle_limit=math.radians(min(limit, BURIED_LIMIT or limit) if gone else limit), island_margin=.002, area_weight=.0, correct_aspect=True, scale_to_bounds=False); continue
        # hafts and wraps: unrolled straight from their axis, grain along V, one seam on the far side
        a = Vector(t[0]); a = -a if a.z < 0 else a; whole_v = {v for f in whole[c] for v in f.verts}; mid = sum((v.co for v in whole_v), Vector()) / len(whole_v); y = (Vector((0, 1, 0)) - a * a.y).normalized() if abs(a.y) < .9 else Vector((1, 0, 0)); x = y.cross(a)
        caps = [f for f in g if abs(f.normal.dot(a)) > .8]; side = [f for f in g if f not in caps]; uv = bm.loops.layers.uv.active; 
        tt = np.array([(v.co - mid).dot(a) for v in whole_v]); L = np.ptp(tt); cx, cy = (np.polyfit(tt / L, [(v.co - mid).dot(d) for v in whole_v], 4) if len(whole_v) > 20 else np.zeros(5) for d in (x, y)); bent = max(np.ptp(np.polyval(q, np.linspace(tt.min() / L, tt.max() / L, 30))) for q in (cx, cy)) > .05 * L; cx, cy = (cx, cy) if bent else (np.zeros(5), np.zeros(5)); rad = lambda p: (lambda q, h: q - a * h - x * float(np.polyval(cx, h / L)) - y * float(np.polyval(cy, h / L)))(p - mid, (p - mid).dot(a)); R = np.mean([rad(l.vert.co).length for f in side for l in f.loops]); ang = lambda p: math.atan2(rad(p).dot(x), -rad(p).dot(y))
        for f in side:
            fc = sum((rad(l.vert.co).normalized() for l in f.loops), Vector()); k = math.atan2(fc.dot(x), -fc.dot(y))
            for l in f.loops: d = ang(l.vert.co) - k; d = (d + math.pi) % (2 * math.pi) - math.pi; l[uv].uv = ((k + d) * R, (l.vert.co - mid).dot(a))
        if caps:
            for f in g: f.select = f in caps
            bmesh.update_edit_mesh(me); bpy.ops.uv.smart_project(angle_limit=math.radians(limit), island_margin=.002, correct_aspect=True, scale_to_bounds=False)
    for f in bm.faces: f.select = True
    bmesh.update_edit_mesh(me); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); uv = bm.loops.layers.uv.active; o['hidden_faces'] = len(hidden)
    if GROW:
        for f in bm.faces:
            if (k := GROW(f)) != 1:
                for l in f.loops: l[uv].uv *= k
    for f in bm.faces:          # buried islands keep a token share of the sheet
        if f.index in hidden:
            for l in f.loops: l[uv].uv *= (BURIED(f) if callable(BURIED) else BURIED) if hidden[f.index] == 2 else .30
    bmesh.update_edit_mesh(me)
    bpy.ops.uv.pack_islands(rotate=True, rotate_method='CARDINAL', scale=True, margin_method='SCALED', margin=margin, shape_method='CONVEX')
    bm = bmesh.from_edit_mesh(me); uv = bm.loops.layers.uv.active; bm.loops.index_update() if hasattr(bm.loops, 'index_update') else None; n = 0
    for f in bm.faces:
        for l in f.loops: l.index = n; n += 1
    full = sum(abs(sum(a[uv].uv.x * a.link_loop_next[uv].uv.y - a.link_loop_next[uv].uv.x * a[uv].uv.y for a in f.loops)) / 2 for f in bm.faces); best = max(rect_pack(bm, uv, S, max(2, round(8 * S / 2048))), key=lambda x: x[0] * (x[1] / S) ** .15); size = (S, S)
    if best[0] > full * 1.08: apply_pack(uv, best); size = best[1:3]
    bmesh.update_edit_mesh(me); bpy.ops.object.mode_set(mode='OBJECT'); return size


def rect_pack(bm, uv, S, m, shapes=((1, 1), (.5, 1), (.25, 1))):
    """Pack islands as upright rectangles on square, half and quarter-width sheets; long blades waste most of a square. Returns [(coverage, w, h, placements)]."""
    par = {l.index: l.index for f in bm.faces for l in f.loops}
    def f(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for fc in bm.faces:
        for l in fc.loops: par[f(l.index)] = f(fc.loops[0].index)
    for e in bm.edges:
        if len(e.link_loops) == 2:
            a, b = e.link_loops; a2, b2 = a.link_loop_next, b.link_loop_next
            if (a[uv].uv - b2[uv].uv).length < 1e-6 and (a2[uv].uv - b[uv].uv).length < 1e-6: par[f(a.index)] = f(b.index)
    isl = {}; [isl.setdefault(f(l.index), []).append(l) for fc in bm.faces for l in fc.loops]; R = []
    for ls in isl.values():
        q = np.array([l[uv].uv[:] for l in ls]); best = None
        for l in ls:
            d = l.link_loop_next[uv].uv - l[uv].uv
            if d.length < 1e-7: continue
            t = -math.atan2(d.y, d.x); M = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); z = q @ M.T; e = np.ptp(z, 0)
            if best is None or e.prod() < best[0] - 1e-12: best = (e.prod(), z - z.min(0), e)
        z, e = (best[1], best[2]) if best else (q - q.min(0), np.ptp(q, 0))
        if e[0] > e[1]: z = np.stack([e[1] - z[:, 1], z[:, 0]], 1); e = e[::-1]
        R.append((ls, z, e))
    R.sort(key=lambda r: -max(r[2])); area = sum(abs(sum(a[uv].uv.x * a.link_loop_next[uv].uv.y - a.link_loop_next[uv].uv.x * a[uv].uv.y for a in fc.loops)) / 2 for fc in bm.faces); out = []
    def place(k, W, H):
        sky = np.zeros(W, int); pos = []
        for _, _, e in R:
            best = None
            for turn in (0, 1):
                w, h = (int(math.ceil(x * k)) + 2 * m for x in (e[::-1] if turn else e))
                if w > W or h > H: continue
                top = np.lib.stride_tricks.sliding_window_view(sky, w).max(1); x = int(top.argmin()); y = int(top[x])
                if y + h <= H and (best is None or y + h < best[0]): best = (y + h, x, y, w, turn)
            if best is None: return None
            t, x, y, w, turn = best; sky[x:x + w] = t; pos.append((x + m, y + m, turn))
        return pos
    for a, b in shapes:
        W, H = int(S * a), int(S * b); lo, hi, got = 0, math.sqrt(W * H / area), None
        for _ in range(18):
            k = (lo + hi) / 2; p = place(k, W, H)
            if p: lo, got = k, (k, p)
            else: hi = k
        if got: out.append((area * got[0] ** 2 / (W * H), W, H, got, R))
    return out
def apply_pack(uv, best):
    _, W, H, (k, pos), R = best
    for (ls, z, e), (x, y, turn) in zip(R, pos):
        for l, q in zip(ls, z): u, v = (e[1] - q[1], q[0]) if turn else q; l[uv].uv = ((x + u * k) / W, (y + v * k) / H)


def rasterise(o, comp, W, H):
    """Exact per-texel triangle lookup: position, shading normal, facet normal, part and zone."""
    me = o.data; me.calc_loop_triangles(); uv = np.array([d.uv[:] for d in me.uv_layers[0].data]); co = np.array([v.co[:] for v in me.vertices]); cn = np.array([c.vector[:] for c in me.corner_normals]); zone = np.array([d.value for d in me.attributes['_PART'].data])
    tri = np.full((H, W), -1, np.int32); P = np.zeros((H, W, 3), np.float32); N = np.zeros_like(P); G = np.zeros_like(P); C = np.full((H, W), -1, np.int16); Z = np.full((H, W), -1, np.int8); clash = 0; ob = 0.
    for i, t in enumerate(me.loop_triangles):
        q = uv[list(t.loops)] * (W, H); x0, y0 = np.floor(q.min(0) - 1).astype(int).clip(0); x1, y1 = np.ceil(q.max(0) + 1).astype(int).clip(0, (W, H))
        X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); a, b, c = q; D = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(D) < 1e-9: continue
        v = ((X - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (Y - a[1])) / D; w = ((b[0] - a[0]) * (Y - a[1]) - (X - a[0]) * (b[1] - a[1])) / D; m = (v >= -1e-6) & (w >= -1e-6) & (v + w <= 1 + 1e-6)
        if not m.any(): continue
        yy, xx = np.nonzero(m); v, w = v[m], w[m]; B = np.stack([1 - v - w, v, w], 1); yy = yy + y0; xx = xx + x0
        inner = (B > 1e-3).all(1); clash += int((tri[yy, xx][inner] >= 0).sum()); tri[yy, xx] = i
        P[yy, xx] = B @ co[list(t.vertices)]; n = B @ cn[list(t.loops)]; N[yy, xx] = n / np.linalg.norm(n, axis=1, keepdims=True).clip(1e-6); G[yy, xx] = t.normal[:]; C[yy, xx] = comp[t.polygon_index]; Z[yy, xx] = round(zone[t.vertices[0]])
    return dict(tri=tri, P=P, N=N, G=G, C=C, Z=Z), clash


def swatch(used, n):
    """Lowest corner of an empty n x n block, with room around it."""
    k = n + 8 * n // 16; c = np.pad(used.astype(np.int64).cumsum(0).cumsum(1), ((1, 0), (1, 0))); free = c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k] == 0; y, x = np.argwhere(free)[0]; return int(x + (k - n) // 2), int(y + (k - n) // 2), n


def edges(o, comp):
    """Firm edges per part: end points, signed angle (+ convex, - concave)."""
    me = o.data; bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); out = []
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        a = e.calc_face_angle_signed(0)
        if abs(a) > math.radians(9): out.append((*e.verts[0].co, *e.verts[1].co, math.degrees(a), comp[e.link_faces[0].index], 0. if e.smooth else 1., *((e.link_faces[0].normal + e.link_faces[1].normal).normalized())))
    bm.free(); return np.array(out, np.float32)


def bake_ao(obs, o, W, H, samples=32, id_worn=False):
    """Contact (short) and form (long) occlusion through Cycles emission bakes."""
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; out = {}; keep = list(o.data.materials); idx = [p.material_index for p in o.data.polygons]
    sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 6   # the GPU path compiles ray kernels for minutes; the CPU takes seconds
    m = bpy.data.materials.new('AO'); m.use_nodes = True; T = m.node_tree; T.nodes.clear(); ao = T.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = samples; em = T.nodes.new('ShaderNodeEmission'); mo = T.nodes.new('ShaderNodeOutputMaterial'); T.links.new(ao.outputs['AO'], em.inputs[0]); T.links.new(em.outputs[0], mo.inputs[0]); im = T.nodes.new('ShaderNodeTexImage'); T.nodes.active = im
    o.data.materials.clear(); o.data.materials.append(m)
    for p in o.data.polygons: p.material_index = 0
    for x in bpy.data.objects: x.select_set(x == o)
    bpy.context.view_layer.objects.active = o
    for k, d in (('ao_s', .010), ('ao_l', .060)) + ((('ao_x', .350),) if id_worn else ()):
        ao.inputs['Distance'].default_value = d; ao.samples = 128 if k == 'ao_x' else samples; ao.only_local = False; img = bpy.data.images.new(k, W, H, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'; im.image = img
        bpy.ops.object.bake(type='EMIT', margin=0, use_clear=True); a = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(a); out[k] = a.reshape(H, W, 4)[:, :, 0].copy(); im.image = None; bpy.data.images.remove(img)
    o.data.materials.clear(); [o.data.materials.append(x) for x in keep]
    for p, i in zip(o.data.polygons, idx): p.material_index = i
    bpy.data.materials.remove(m); return out


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; W = os.path.abspath(A[0]); S = int(A[1]); os.makedirs(W, exist_ok=True)
    for id in A[2].split(','):
        t0 = time.time(); obs = load(id); o = obs[0]; before = [tuple(v.co) for v in o.data.vertices]; comp = components(o.data); tw, th = unwrap(o, comp, 8 / 2048 * 1.0, S)
        assert before == [tuple(v.co) for v in o.data.vertices]
        t1 = time.time(); B, clash = rasterise(o, comp, tw, th)
        for limit, tubes in ((45, True), (33, True), (22, True), (45, False), (22, False)):      # a small wall can fold onto its neighbour: split the charts more finely until nothing overlaps
            if clash: tw, th = unwrap(o, comp, 8 / 2048 * 1.0, S, limit, tubes); B, clash = rasterise(o, comp, tw, th)
        t2 = time.time(); sw = None
        for q in obs[1:]:   # a bow string is one flat colour: every corner points at a small swatch in empty space
            sw = sw or swatch(B['tri'] >= 0, max(8, S // 64)); q.data.uv_layers.new(name='UVMap') if not q.data.uv_layers else None
            for d in q.data.uv_layers[0].data: d.uv = ((sw[0] + sw[2] / 2) / tw, (sw[1] + sw[2] / 2) / th)
        B.update(bake_ao(obs, o, tw, th, id_worn=id.endswith('male'))); t3 = time.time(); me = o.data; me.calc_loop_triangles()
        cen = {}; tint = {}; col = me.color_attributes.get('Col')
        for p, c in zip(me.polygons, comp):      # the model's own part colour, so accents can find their material
            if col: tint.setdefault(c, []).extend(tuple(col.data[i].color)[:3] for i in p.loop_indices)
        for p, c in zip(me.polygons, comp): cen.setdefault(c, []).extend(me.vertices[i].co[:] for i in p.vertices)
        part = [dict(id=c, col=np.median(tint[c], 0).tolist() if c in tint else None, lo=np.min(v, 0).tolist(), hi=np.max(v, 0).tolist(), n=len({tuple(x) for x in v}), zone=int(B['Z'][B['C'] == c][0]) if (B['C'] == c).any() else -1) for c, v in sorted(cen.items())]
        area3 = sum(t.area for t in me.loop_triangles); cover = float((B['tri'] >= 0).mean()); info = dict(id=id, size=S, w=tw, h=th, swatch=sw, tris=len(me.loop_triangles), coverage=round(cover, 3), overlap_texels=clash, texels_per_cm=round(math.sqrt(cover * tw * th / area3) / 100, 1), t_uv=round(t1 - t0, 2), t_raster=round(t2 - t1, 2), t_ao=round(t3 - t2, 2), parts=part)
        np.savez(f'{W}/{id}.npz', edges=edges(o, comp), info=json.dumps(info), **B); at = me.attributes.new('part', 'INT', 'FACE'); at.data.foreach_set('value', comp)
        bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f'{W}/{id}.blend', compress=True)
        print('PREP', {k: v for k, v in info.items() if k != 'parts'}); [print('  PART', p['id'], 'zone', p['zone'], 'n', p['n'], [round(x, 3) for x in p['lo']], [round(x, 3) for x in p['hi']]) for p in part]
