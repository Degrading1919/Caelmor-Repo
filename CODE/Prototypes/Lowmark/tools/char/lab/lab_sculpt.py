# EXPERIMENT (character rigging lab): rework the female 5k's face and fingers on a COPY.
#   blender -b --factory-startup -P tools/char/lab/lab_sculpt.py -- <in.fbx> <out.fbx> [--height 1.663] [--no-face] [--no-hands]
# Face: the skin is one surface with the brows, eyeballs and lids laid over it as loose sheets.
# Each sheet is given a hidden back and fused with the skin where it lies, so her face keeps its shape.
# Hands: the facing sides of the three fingers are brought together; the outline of the hand stays.
import bpy, bmesh, sys, os, math
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]; HEIGHT = float(a[a.index('--height') + 1]) if '--height' in a else 1.663
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=os.path.abspath(SRC))
ob = next(o for o in bpy.data.objects if o.type == 'MESH')
for o in list(bpy.data.objects):
    if o is not ob:
        if o is ob.parent: mw = ob.matrix_world.copy(); ob.parent = None; ob.matrix_world = mw
        bpy.data.objects.remove(o)
me = ob.data; me.transform(ob.matrix_world); ob.matrix_world = Matrix.Identity(4); ob.modifiers.clear()
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
z = [v.co.z for v in bm.verts]; S = HEIGHT / (max(z) - min(z)); z0 = min(z)
for v in bm.verts: v.co = Vector((v.co.x, v.co.y, v.co.z - z0)) * S
rep = {'faces_in': len(bm.faces)}; shade = {}
_n = [l.vector.copy() for l in me.corner_normals]; N0 = {}                                             # her original shading, by corner
for p in me.polygons:
    m = sum((Vector(me.vertices[i].co) for i in p.vertices), Vector()) / len(p.vertices)
    for li in p.loop_indices: N0[p.index, me.loops[li].vertex_index] = _n[li]
NF = {}
for p in me.polygons:
    key = {i: tuple(round(x, 7) for x in Vector((me.vertices[i].co.x, me.vertices[i].co.y, me.vertices[i].co.z - z0)) * S) for i in p.vertices}; fk = tuple(sorted(key.values()))
    for i in p.vertices: NF[fk, key[i]] = N0[p.index, i]


def shading(c):
    """Triangles of a sheet with their corner normals, to look shading up by position later."""
    P, Q, M = [], [], []
    for f in c:
        key = [tuple(round(x, 7) for x in v.co) for v in f.verts]; nn = [NF[tuple(sorted(key)), k] for k in key]
        for i in range(1, len(key) - 1): s = len(P); P += [f.verts[0].co.copy(), f.verts[i].co.copy(), f.verts[i + 1].co.copy()]; M += [nn[0], nn[i], nn[i + 1]]; Q.append((s, s + 1, s + 2))
    return BVHTree.FromPolygons(P, Q), P, Q, M


def comps(faces):
    seen, C = set(), []
    for f in faces:
        if f in seen: continue
        st = [f]; seen.add(f); c = []
        while st:
            q = st.pop(); c.append(q)
            for e in q.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        C.append(c)
    return sorted(C, key=len, reverse=True)


def loops(edges):
    E, L = set(edges), []
    while E:
        e = E.pop(); l = [e.verts[0], e.verts[1]]
        while True:
            n = next((x for x in l[-1].link_edges if x in E), None)
            if n is None: break
            E.discard(n); l.append(n.other_vert(l[-1]))
        if l[0] is l[-1]: l.pop()
        L.append(l)
    return L


def solid(c, depth, k):
    """A loose sheet becomes a closed plug: its own surface in front, a copy sunk into the head behind."""
    V = {v for f in c for v in f.verts}; nb = bmesh.new(); up = bool(depth); a = {}; b = {}
    for v in V: a[v] = nb.verts.new(v.co)
    for f in c: nb.faces.new([a[v] for v in f.verts]).material_index = 0
    rim = [e for f in c for e in f.edges if e.is_boundary]
    if depth:
        for v in V: d = Vector((-v.co.x * .6, -.0 - v.co.y, 0)).normalized(); b[v] = nb.verts.new(v.co + d * depth)
        for f in c: nb.faces.new([b[v] for v in reversed(f.verts)])
        for e in rim: p, q = e.verts; nb.faces.new([a[p], a[q], b[q], b[p]]).material_index = 1
    else:
        l = loops(rim)[0]; m = nb.verts.new(sum((v.co for v in l), Vector()) / len(l))
        for n in range(len(l)): nb.faces.new([a[l[n - 1]], a[l[n]], m])
    bmesh.ops.recalc_face_normals(nb, faces=nb.faces); assert all(e.is_manifold for e in nb.edges)
    m = bpy.data.meshes.new('plug'); nb.to_mesh(m); nb.free(); [m.materials.append(bpy.data.materials.new(f'part{k}_{i}')) for i in range(2)]; return bpy.data.objects.new('plug', m)


def face():
    """Fuse the brows, eyeballs and lids with the skin exactly where they lie, so no visible surface moves."""
    global bm
    C = comps(bm.faces); skin, sheets = C[0], C[1:]
    assert sorted(len(c) for c in sheets) == [12, 12, 14, 14, 38, 38, 48, 48], [len(c) for c in C]
    for c in sheets:
        fs = set(c)
        for v in {v for f in c for v in f.verts}:
            if any(g not in fs for g in v.link_faces): bmesh.utils.vert_separate(v, [e for e in v.link_edges if e.is_boundary])
    ref = BVHTree.FromBMesh(bm); col = bpy.data.collections.new('plugs'); bpy.context.scene.collection.children.link(col)
    shade['skin'] = shading(skin)
    for k, c in enumerate(sorted(sheets, key=len)): shade[f'part{k}_0'] = shading(c); col.objects.link(solid(c, 0 if len(c) == 48 else .007 if len(c) == 38 else .004, k))
    me.materials.clear(); me.materials.append(bpy.data.materials.new('skin'))
    for f in bm.faces: f.material_index = 0
    for c in (c for c in sheets if len(c) == 48):                                                       # the socket wall steps back behind the eyeball
        mid = sum((v.co for f in c for v in f.verts), Vector()) / sum(len(f.verts) for f in c); hub = min((v for f in skin for v in f.verts if len(v.link_edges) >= 10), key=lambda v: (v.co - mid).length)
        for e in hub.link_edges: e.other_vert(hub).co.y += .003
        hub.co.y += .010
    skinset = set(skin); m = loops([e for e in bm.edges if e.is_boundary and e.link_faces[0] in skinset]); rep['mouth_edges'] = [len(l) for l in m]
    for l in m:                                                                                          # close the opening hidden behind the lips
        n = len(l); i = max(range(n), key=lambda i: l[i].co.x); l = l[i:] + l[:i]
        for k in range(n // 2): q = [l[k], l[k + 1], l[(n - k - 1) % n], l[(n - k) % n]]; bm.faces.new(list(dict.fromkeys(q)))
    bmesh.ops.delete(bm, geom=[f for c in sheets for f in c], context='FACES'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    old = {tuple(round(x, 6) for x in v.co) for v in bm.verts}; bm.to_mesh(me); bm.free()
    md = ob.modifiers.new('fuse', 'BOOLEAN'); md.operation = 'UNION'; md.operand_type = 'COLLECTION'; md.collection = col; md.solver = 'EXACT'; md.use_self = True; md.material_mode = 'TRANSFER'
    dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); ob.modifiers.clear(); bm = bmesh.new(); bm.from_mesh(r)
    for o in list(col.objects): bpy.data.objects.remove(o)
    rep['raw'] = (len(bm.faces), sum(e.is_boundary for e in bm.edges)); C = comps(bm.faces); rep['inner_shells'] = [len(c) for c in C[1:]]
    bmesh.ops.delete(bm, geom=[f for c in C[1:] for f in c], context='FACES')
    # Tidy the seams: merge slivers, never two original skin points.
    def isold(v): return tuple(round(x, 6) for x in v.co) in old
    for _ in range(4):
        short = sorted((e for e in bm.edges if e.calc_length() < .0011 and not (isold(e.verts[0]) and isold(e.verts[1]))), key=lambda e: e.calc_length()); used = set(); n = 0
        for e in short:
            if not e.is_valid: continue
            p, q = e.verts
            if p in used or q in used or len({x.other_vert(p) for x in p.link_edges} & {x.other_vert(q) for x in q.link_edges}) > sum(len(f.verts) == 3 for f in e.link_faces): continue
            keep, go = (p, q) if isold(p) or not isold(q) else (q, p); used |= {w for x in (p, q) for y in x.link_edges for w in y.verts}; bmesh.ops.weld_verts(bm, targetmap={go: keep}); n += 1
        if not n: break
    ng = [f for f in bm.faces if len(f.verts) > 4]; T = bmesh.ops.triangulate(bm, faces=ng, quad_method='BEAUTY', ngon_method='BEAUTY')['faces']
    bmesh.ops.join_triangles(bm, faces=T, angle_face_threshold=.7, angle_shape_threshold=.9, cmp_seam=False, cmp_sharp=False, cmp_uvs=False, cmp_vcols=False, cmp_materials=False)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # Close the pin-holes left where two sheets almost touched, then keep the seams crisp.
    for _ in range(3):
        for e in [e for e in bm.edges if not e.is_manifold]:
            if e.is_valid and e.calc_length() < .0004: bmesh.ops.weld_verts(bm, targetmap={e.verts[0]: e.verts[1]})
        dup = {}; [dup.setdefault(frozenset(f.verts), []).append(f) for f in bm.faces]; bmesh.ops.delete(bm, geom=[f for l in dup.values() if len(l) > 1 for f in l], context='FACES')
        bmesh.ops.delete(bm, geom=[f for c in comps(bm.faces)[1:] for f in c], context='FACES'); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=8)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    for e in bm.edges:
        if e.is_manifold and e.link_faces[0].material_index != e.link_faces[1].material_index and e.calc_face_angle(0) > .3: e.smooth = False
    rep['names'] = [m.name for m in r.materials]
    rep['parts'] = len({f.material_index for f in bm.faces})
    d = [ref.find_nearest(v.co)[3] for v in bm.verts if v.co.z > HEIGHT * .85 and not (abs(v.co.x + .01) < .035 and HEIGHT - .175 < v.co.z < HEIGHT - .16)]; rep['face_moved_mm_max'] = round(max(d) * 1000, 2)


def hands():
    """Close the gaps between the fingers: facing sides meet halfway, outer sides stay where they are."""
    bm.normal_update(); tree = BVHTree.FromBMesh(bm); V = [v for v in bm.verts if abs(v.co.x) > .29 and HEIGHT * .44 < v.co.z < HEIGHT * .4965]; S_ = set(V); mv = {}; gaps = []
    for v in V:
        if abs(v.normal.y) < .25: continue
        s = 1 if v.normal.y > 0 else -1; h = tree.ray_cast(v.co + Vector((0, s * 2e-4, 0)), Vector((0, s, 0)), .016)
        if h[0] is None or h[1].y * s > -.1: continue
        g = abs(h[0].y - v.co.y); w = max(0, min(1, (.016 - g) / .005)); mv[v] = s * max(0, g / 2 - .0002) * w; gaps.append(g)
    fixed = {v for v in V if v not in mv and abs(v.normal.y) > .8}; cur = {v: mv.get(v, 0.) for v in V}
    for _ in range(12): cur = {v: mv[v] if v in mv else 0. if v in fixed else sum(cur.get(e.other_vert(v), 0.) for e in v.link_edges) / len(v.link_edges) for v in V}
    for v, d in cur.items(): v.co.y += d
    rep['fingers'] = {'facing_verts': len(mv), 'gap_mm_median': round(float(np.median(gaps)) * 1000, 1), 'moved_mm_max': round(max(map(abs, cur.values())) * 1000, 1)}


if '--no-face' not in a: face()
if '--no-hands' not in a: hands()
bmesh.ops.recalc_face_normals(bm, faces=bm.faces); C = comps(bm.faces)
rep.update(faces_out=len(bm.faces), quads=sum(len(f.verts) == 4 for f in bm.faces), tris=sum(len(f.verts) - 2 for f in bm.faces), pieces=len(C), open_edges=sum(e.is_boundary for e in bm.edges), bad_edges=sum(not e.is_manifold for e in bm.edges))
rep['open_at'] = [tuple(round(c * 1000, 1) for c in v.co) for e in bm.edges if not e.is_manifold for v in e.verts]; print('[lab_sculpt]', rep); 
names = rep.pop('names', ['skin']); matof = [names[f.material_index] if f.material_index < len(names) else '' for f in bm.faces]
for f in bm.faces: f.material_index = 0
bm.to_mesh(me); bm.free(); me.update()
for p in me.polygons: p.use_smooth = True
if shade:
    from mathutils.interpolate import poly_3d_calc
    cn = [l.vector.copy() for l in me.corner_normals]; got = 0
    for p, m in zip(me.polygons, matof):
        if m not in shade or (abs(p.center.x) > .27 and HEIGHT * .4 < p.center.z < HEIGHT * .55): continue
        tree, P, Q, M = shade[m]
        for li in p.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co; h = tree.find_nearest(c.lerp(p.center, .02))
            if h[0] is None or h[3] > .003: continue
            q = Q[h[2]]; w = poly_3d_calc([P[i] for i in q], h[0]); n = sum((M[i] * x for i, x in zip(q, w)), Vector())
            if n.length > .1: cn[li] = n.normalized() * (1 if n.dot(p.normal) > -.2 else -1); got += 1    # her upper lids were modelled inside out
    me.normals_split_custom_set(cn); print('[lab_sculpt] corners with her original shading', got, 'of', len(cn))
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(OUT[:-4] + '.blend')); bpy.ops.export_scene.fbx(filepath=os.path.abspath(OUT), use_selection=True, object_types={'MESH'}, use_mesh_modifiers=False, mesh_smooth_type='EDGE')
