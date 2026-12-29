"""Armor textures, step 1 (Blender, background): author UVs for reviewed benchmark GLBs and write per-texel buffers.
blender -b --factory-startup -P prep_armor.py -- <work folder> <size> <glb> [glb ...]        The GLB is only read. UVs go to <name>_uv.npy, one pair per triangle corner, in the GLB's own index order; finish.py puts them into a copy."""
import bpy, sys, os, math, json, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); import prep
A = sys.argv[sys.argv.index('--') + 1:]; W = os.path.abspath(A[0]); S = int(A[1])
LATER = dict(iron=dict(torso=((0, 47, 48), (47, 48)), legs=((0, 4, 5, 6, 7), ()), head=((26,), ()), feet=((2, 3), ())), cinderbrand=dict(torso=((0, 29, 30, 33, 34), (33, 34)), legs=((0, 2, 3, 4, 5), ()), head=((8,), ())), stillsilver=dict(torso=((0, 12, 13, 20, 21), (20, 21)), legs=((0, 1, 2, 3, 4), ()), head=((10,), ())),
    mirewrought=dict(torso=((0, 6, 9, 10, 17, 18), (17, 18)), legs=((0,), ()), head=((19,), ())), ashsteel=dict(torso=((0, 24, 25), (24, 25)), legs=((0,), ()), head=((27,), ())), boarhide=dict(torso=((), (3, 4))), emberhide=dict(torso=((), (34, 35))),
    hollowglass=dict(torso=((0, 20, 21), (20, 21)), legs=((0, 4), ()), head=((8,), ())), fellstag=dict(torso=((), (48, 49))), riverwarden=dict(torso=((), (23, 24))), homespun=dict(torso=((), (16, 17))), ridgewool=dict(torso=((), (20, 21))), goatleather=dict(torso=((), (26, 27))),
    dawnmetal=dict(torso=((), (32, 33))), skirl=dict(torso=((0, 13, 14, 21, 22), (21, 22)), legs=((0,), ()), head=((14,), ())))
for path in A[2:]:
    t0 = time.time(); name = os.path.basename(path)[:-4]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.abspath(path)); o = bpy.data.objects[name]
    for x in list(bpy.data.objects):
        if x is not o: bpy.data.objects.remove(x)
    o.parent = None; o.modifiers.clear(); o.vertex_groups.clear(); n0 = len(o.data.polygons); raw = np.array([[o.data.vertices[i].co[:] for i in p.vertices] for p in o.data.polygons])
    cn0 = np.array([c.vector[:] for c in o.data.corner_normals])
    # an inside sheet can lie exactly on its outer face; welding would drop it, so this copy sets the sheet .2 mm back and still counts it as the same part
    seen, twin = {}, {}
    for i, t in enumerate(np.round(raw, 5)): k = tuple(sorted(map(tuple, t.tolist()))); twin.update({i: seen[k]}) if k in seen else seen.update({k: i})
    if twin:
        _, at0 = np.unique(np.round(raw.reshape(-1, 3), 5), axis=0, return_inverse=True); at0 = at0.reshape(-1, 3).tolist(); par = list(range(len(raw) * 3))
        def root(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for a, b, c in at0: par[root(a)] = root(b); par[root(b)] = root(c)
        rank = {}; whole = [rank.setdefault(root(t[0]), len(rank)) for t in at0]; back = {}      # parts as they were before the sheet moved
        for i in twin:
            for v in o.data.polygons[i].vertices: back.setdefault(v, []).append(o.data.polygons[i].normal.copy())
        for v, n in back.items(): o.data.vertices[v].co += sum(n[1:], n[0]).normalized() * 2e-4
        raw = np.array([[o.data.vertices[i].co[:] for i in p.vertices] for p in o.data.polygons]); print('inside faces', len(twin))
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-5); bpy.ops.object.mode_set(mode='OBJECT'); me = o.data; new = np.array([[me.vertices[i].co[:] for i in p.vertices] for p in me.polygons]); assert len(me.polygons) == n0 and np.abs(new - raw).max() < 3e-5, 'corner order changed'
    # welding loses which edges are hard: read it back from the reviewed normals, then restore those normals
    at = {}
    for p in me.polygons:
        ls = list(p.loop_indices)
        for i, l in enumerate(ls): m = ls[(i + 1) % len(ls)]; at.setdefault(me.loops[l].edge_index, []).append({me.loops[l].vertex_index: cn0[l], me.loops[m].vertex_index: cn0[m]})
    for e in me.edges: q = at[e.index]; e.use_edge_sharp = bool(len(q) == 2 and min(q[0][v] @ q[1][v] for v in q[0]) < .996)
    me.normals_split_custom_set([tuple(x) for x in cn0]); me.update(); print('hard edges', sum(e.use_edge_sharp for e in me.edges), 'normals off by', round(float(np.abs(np.array([c.vector[:] for c in me.corner_normals]) - cn0).max()), 3))
    top = max(v.co.z for v in me.vertices); prep.KEEP = (lambda f, z: comp[f.index] in (5, 6, 28, 29) or z == 2 and f.calc_center_median().z > .84 * top and abs(f.calc_center_median().x) > .06) if 'steel_torso_' in name else (lambda f, z: (i := comp[f.index] - max(comp) + 32) == 0 and abs(f.calc_center_median().x) > .12 or i in (1, 4, 7)) if 'serpent_torso_' in name else None      # Serpent: sleeves at the armpit, the mantle's base cloth, and the pale band, whose tucked edge shows in steps. Steel: mail under the shoulder plates shows when the arms swing, and the navy back band and the steel under the backplate (parts 5 and 6) when the chest leans; and the chest panels behind the armholes (28 and 29) when an arm is raised
    mail = {'torso': (0, 20, 21, 28, 29), 'legs': (0, 4, 5, 6, 7), 'head': (9,), 'feet': (0, 1, 2, 3)}.get(name.split('_')[1], ()) if name.startswith('steel_') else (); band = {'feet': (14, 15), 'hands': tuple(range(12, 18)), 'legs': (21, 22, 23, 24)}.get(name.split('_')[1], ()) if name.startswith('stillwaterserpent_') else (); prep.GROW = (lambda f: 1.5 if comp[f.index] in mail else 1) if mail else (lambda f: (2 if '_feet_' in name else 1.6) if comp[f.index] in band else 1) if band else None      # mail links need about 5 pixels each to show a ring
    prep.BURIED = .30 if 'serpent_torso_' in name else (lambda f: .60 if comp[f.index] else .03) if 'steel_torso_' in name else .08      # Steel: the sides of the chest and back plates show under a raised arm; the shirt under them never does
    prep.BURIED_LIMIT = 30 if 'steel_torso_' in name else None
    if name.split('_')[0] not in ('steel', 'stillwaterserpent', 'echohewn'):      # the later sets, by part number: mail that needs room for its rings, and panels hidden at rest that a raised arm shows
        slot = name.split('_')[1]; mail, side = LATER.get(name.split('_')[0], {}).get(slot, ((), ())); side = [i + dict(boarhide=-1, emberhide=1, fellstag=1, homespun=1).get(name.split('_')[0], 0) for i in side] if '_female' in name else side; prep.GROW = (lambda f: 1.4 if comp[f.index] in mail else 1) if mail else None; prep.KEEP = (lambda f, z: comp[f.index] in side) if side else None; prep.BURIED = {'torso': .30, 'legs': .16}.get(slot, .08)
    comp = prep.components(me)
    if twin: comp = whole
    tw, th = prep.unwrap(o, comp, 8 / 2048, S, tubes=False); B, clash = prep.rasterise(o, comp, tw, th)
    best = (clash, None)
    for lim in (45, 33, 22, 14, 58, 27):
        if clash > 0: tw, th = prep.unwrap(o, comp, 8 / 2048, S, lim, False); B, clash = prep.rasterise(o, comp, tw, th); best = min(best, (clash, lim), key=lambda x: x[0])
    if clash > best[0]: tw, th = prep.unwrap(o, comp, 8 / 2048, S, *([best[1]] if best[1] else []), False) if best[1] else prep.unwrap(o, comp, 8 / 2048, S, tubes=False); B, clash = prep.rasterise(o, comp, tw, th)      # none was clean: keep the least bad
    B.update(prep.bake_ao([o], o, tw, th)); C = np.array(comp); co = np.array([v.co[:] for v in me.vertices]); col = me.color_attributes[0]; pz = np.array([d.value for d in me.attributes['_PART'].data]); parts = []
    for c in range(C.max() + 1):
        f = np.nonzero(C == c)[0]; vs = sorted({v for i in f for v in me.polygons[i].vertices}); p = co[vs]; parts.append(dict(id=c, zone=int(round(np.median(pz[vs]))), col=[round(float(x), 3) for x in np.median([col.data[i].color[:3] for k in f for i in me.polygons[k].loop_indices], 0)], lo=p.min(0).round(3).tolist(), hi=p.max(0).round(3).tolist(), mid=p.mean(0).round(3).tolist(), n=len(f)))
    tri = B.pop('tri'); m = tri >= 0; me.calc_loop_triangles(); T = np.array([t.vertices[:] for t in me.loop_triangles])[tri[m]]; Lp = np.array([t.loops[:] for t in me.loop_triangles])[tri[m]]; cc = np.array([c.color[:3] for c in col.data], np.float32); a, b, c_ = (co[T[:, k]] for k in range(3)); q = B['P'][m]; n = np.cross(b - a, c_ - a); d = (n * n).sum(1).clip(1e-18); v = (np.cross(q - a, c_ - a) * n).sum(1) / d; w = (np.cross(b - a, q - a) * n).sum(1) / d; B['K'] = np.zeros(m.shape + (3,), np.float32); B['K'][m] = cc[Lp[:, 0]] * (1 - v - w)[:, None] + cc[Lp[:, 1]] * v[:, None] + cc[Lp[:, 2]] * w[:, None]      # the modeler's placeholder colours: they mark rims, fields and navy
    uv = np.array([d.uv[:] for d in me.uv_layers[0].data], np.float32).reshape(-1, 3, 2); np.save(f'{W}/{name}_uv.npy', uv); area = sum(p.area for p in me.polygons)
    np.savez(f'{W}/{name}.npz', mask=m, edges=prep.edges(o, comp), parts=json.dumps(parts), **{k: v[m] for k, v in B.items() if k != 'Z'}); print('PIECE', name, tw, th, 'overlap', clash, 'px/cm', round(math.sqrt(m.sum() / area / 1e4), 1), 'parts', len(parts), round(time.time() - t0), 's', flush=True)
    for p in parts: print('PART', name.split('_', 1)[1], p['id'], p['zone'], p['col'], p['lo'], p['hi'], p['n'])
