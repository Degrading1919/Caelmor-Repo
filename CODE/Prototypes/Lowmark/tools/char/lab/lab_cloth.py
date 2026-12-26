# EXPERIMENT (character rigging lab): does a garment with its own topology follow a body
# when its weights come from the nearest body surface?   blender -b ... -P lab_cloth.py -- <dir> <out> names
import sys, os
import numpy as np, bpy, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lab_test as L
a = L.a; res = {}
for n in L.NAMES:
    sc, arm, b = L.load(n); cam = L.setup(sc); L.set_pose(sc, arm, L.POSES[0]); b.color = (.72, .6, .5, 1); [setattr(p, 'use_smooth', True) for p in b.data.polygons]
    elbow = arm.data.bones['forearm_L'].head_local; sh = arm.data.bones['upperarm_L'].head_local; gi = {g.index: g.name for g in b.vertex_groups}
    dom = [gi[max(v.groups, key=lambda g: g.weight).group] for v in b.data.vertices]; ax = (elbow - sh).normalized()
    def inside(i):
        c = b.data.vertices[i].co; m = dom[i]
        if m.startswith('upperarm'): return (Vector((abs(c.x), c.y, c.z)) - sh).dot(ax) < (elbow - sh).length * .72
        return m in ('spine', 'x_Spine1', 'chest', 'hips', 'shoulder_L', 'shoulder_R') and .84 < c.z < 1.44 or m.startswith('thigh') and c.z > .8
    cov = [inside(i) for i in range(len(dom))]
    # A tunic: the covered skin pushed out 12 mm, then rebuilt with different polygons, no weights.
    g = b.copy(); g.data = b.data.copy(); g.name = 'tunic'; sc.collection.objects.link(g); g.modifiers.clear(); g.vertex_groups.clear(); nrm = [v.normal.copy() for v in g.data.vertices]
    for v, k in zip(g.data.vertices, nrm): v.co += k * .012
    import bmesh
    bm = bmesh.new(); bm.from_mesh(g.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(cov[v.index] for v in f.verts)], context='FACES'); bm.to_mesh(g.data)
    md = g.modifiers.new('s', 'SUBSURF'); md.levels = 1; de = g.modifiers.new('d', 'DECIMATE'); de.ratio = .3; bpy.context.view_layer.objects.active = g; bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.modifier_apply(modifier='d')
    for x in b.vertex_groups: g.vertex_groups.new(name=x.name)
    dt = g.modifiers.new('t', 'DATA_TRANSFER'); dt.object = b; dt.use_vert_data = True; dt.data_types_verts = {'VGROUP_WEIGHTS'}; dt.vert_mapping = 'POLYINTERP_NEAREST'; dt.layers_vgroup_select_src = 'ALL'; dt.layers_vgroup_select_dst = 'NAME'; bpy.ops.object.modifier_apply(modifier='t')
    am = g.modifiers.new('a', 'ARMATURE'); am.object = arm; g.color = (.24, .34, .3, 1); [setattr(p, 'use_smooth', True) for p in g.data.polygons]
    out = res[n] = {'tunic_tris': sum(len(p.vertices) - 2 for p in g.data.polygons), 'poses': {}}
    # Interior covered vertices: fully surrounded by covered skin.
    edge = {v for p in b.data.polygons if not all(cov[i] for i in p.vertices) for v in p.vertices}; edge |= {v for p in b.data.polygons if edge & set(p.vertices) for v in p.vertices}
    test = [i for i in range(len(cov)) if cov[i] and i not in edge]; k = 0
    for p in L.POSES:
        L.set_pose(sc, arm, p); dg = bpy.context.evaluated_depsgraph_get(); eb, eg = b.evaluated_get(dg).data, g.evaluated_get(dg).data
        t = BVHTree.FromPolygons([v.co.copy() for v in eg.vertices], [tuple(q.vertices) for q in eg.polygons]); bad = 0
        for i in test:
            c, m = eb.vertices[i].co, eb.vertices[i].normal
            q, qn, _, d = t.find_nearest(c)
            if (c - q).dot(qn) > .001: bad += 1
        out['poses'][p[0]] = round(100 * bad / len(test), 1)
        if p[0] in ('idle', 'run', 'crouch (test pose)', 'chop: raised', 'arms overhead (test pose)', 'slash'):
            h = arm.pose.bones['chest'].head; L.shot(sc, cam, h, (.62, -1, .12), 1.15, (400, 440), f'{L.OUT}/{n}_t{k}.png'); k += 1
json.dump(res, open(f'{L.OUT}/cloth.json', 'w'), indent=1); print('[cloth]', json.dumps(res))
