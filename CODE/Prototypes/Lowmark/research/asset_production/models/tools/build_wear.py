# Build worn equipment on both fitting bodies, audit it, pose it and take review pictures.
#   blender -b --factory-startup -P tools/build_wear.py -- --fit <folder with male_fit.blend and female_fit.blend> [--sets iron] [--shots dir] [--save]
import bpy, sys, os, json, math, traceback
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.dont_write_bytecode = True; sys.path[:0] = [HERE, os.path.join(ROOT, 'items')]
sys.path[:0] = [os.path.abspath(q) for q in (sys.argv[sys.argv.index('--with') + 1].split(',') if '--with' in sys.argv else [])]      # extra folders, for the benchmark sets
import amk, wear, armour
A = sys.argv[sys.argv.index('--') + 1:]; arg = lambda k, d=None: A[A.index(k) + 1] if k in A else d
sets = arg('--sets', 'base').split(','); SH = arg('--shots'); genders = arg('--on', 'male,female').split(','); FIT = arg('--fit'); OUT = arg('--out', ROOT); [__import__(m) for m in arg('--items', '').split(',') if m]; fp = os.path.join(OUT, 'audit.json'); D = {}; res = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
bodies = {g: wear.Body(g, os.path.join(FIT, g + '_fit.blend')) for g in genders}
for st in sets:
    for g, b in bodies.items():
        for slot, fn in armour.SETS[st].items():
            try:
                it = fn(b); it.id = f'{st}_{slot}_{g}'; c = bpy.data.collections.new(it.id); bpy.context.scene.collection.children.link(c); it.build(c); a = it.audit(); a.update(set=st + '_armour' if st != 'base' else 'fitted_layers', category=slot, painted_later=[], concept='')
                it.export(os.path.join(OUT, 'glb', it.id + '.glb')); a['glb_bytes'] = os.path.getsize(os.path.join(OUT, 'glb', it.id + '.glb')); D[it.id] = a; res[st, g, slot] = it
                by = {}
                for p in it.parts: by[p['name']] = by.get(p['name'], 0) + sum(max(1, len(f) - 2) for f in p['f'])
                print('BUILT', it.id, a['tris'], 'max', a['budget'], a['size'], 'sliver', a['sliver_tris'], by, flush=True)
            except Exception: print('FAIL', st, slot, g); traceback.print_exc()
import store; store.merge(fp, D)

# ---- poses: rotations about world axes in the rest pose, right side mirrored unless given ----
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
POSES = {
 'rest': {},
 'overhead': {'LeftArm': [(Y, -118), (X, -20)], 'RightArm': [(Y, 118), (X, -20)], 'LeftForeArm': [(X, -50)], 'RightForeArm': [(X, -50)]},
 'run': {'LeftUpLeg': [(X, -62)], 'LeftLeg': [(X, 78)], 'RightUpLeg': [(X, 32)], 'RightLeg': [(X, 42)], 'LeftArm': [(X, 42), (Y, 14)], 'LeftForeArm': [(X, -80)], 'RightArm': [(X, -38), (Y, -14)], 'RightForeArm': [(X, -85)], 'Spine1': [(Z, 12)]},
 'reach': {'LeftArm': [(X, -78)], 'RightArm': [(X, -78)], 'LeftForeArm': [(X, -18)], 'RightForeArm': [(X, -18)], 'Spine': [(X, 14)], 'Spine1': [(X, 10)], 'LeftUpLeg': [(X, -40)], 'RightUpLeg': [(X, -12)], 'LeftLeg': [(X, 40)], 'RightLeg': [(X, 30)]},
}
CLIPS = json.load(open(os.path.join(HERE, 'poses.json')))      # frames from the game's own clips (tools/clip_poses.py)
def pose(b, name):
    ar = b.arm; [setattr(p, 'matrix_basis', Matrix()) for p in ar.pose.bones]
    for bn, q in CLIPS.get(name, {}).items(): p = ar.pose.bones['mixamorig:' + bn]; m = p.bone.matrix_local.to_3x3(); p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (m.inverted() @ Quaternion(q).to_matrix() @ m).to_quaternion()
    for bn, rs in POSES.get(name, {}).items():
        p = ar.pose.bones['mixamorig:' + bn]; m = p.bone.matrix_local.to_3x3(); q = Matrix.Identity(3)
        for ax, deg in rs: q = Matrix.Rotation(math.radians(deg), 3, ax) @ q
        p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (m.inverted() @ q @ m).to_quaternion()
    bpy.context.view_layer.update()
def mesh_of(o): e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles(); r = [o.matrix_world @ v.co for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles]; e.to_mesh_clear(); return r
def poke(b, its, hidden):
    """Skin points that show through the set in this pose, away from openings (hidden: rest test of what the set covers)."""
    v, _ = mesh_of(b.ob); L = []
    for it in its:
        q, t = mesh_of(it.obs[0]); L.append(BVHTree.FromPolygons(q, t))
    n = 0
    for i in hidden:
        best = None
        for t in L:
            c, nn, _, d = t.find_nearest(v[i], .05)
            if c is not None and (best is None or d < best[0]): best = (d, (v[i] - c).dot(nn), (v[i] - c - nn * (v[i] - c).dot(nn)).length)
        if best and best[1] > .0015 and best[2] < .003: n += 1
    return n
def edge(b, p, its): return any(abs(p.z - b.cut[k]) < .014 for k in ('wrist', 'ankle', 'neck'))
def covered(b, it): lim = armour.covers(b, it.cat); return {i for i, (v, d) in enumerate(zip(b.V, b.dom)) if lim(v, d)}

if SH:
    import shots; sc, cam, wm = shots.setup(); os.makedirs(SH, exist_ok=True); skin = bpy.data.materials.new('skin'); skin.use_nodes = True; skin.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.50, .30, .20, 1); skin.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .7
    for (st, g, slot), it in res.items(): it.obs[0].hide_render = True
    for b in bodies.values(): b.ob.data.materials.clear(); b.ob.data.materials.append(skin); b.ob.hide_render = True
    rep = {}
    for st in sets:
        for g, b in bodies.items():
            its = [it for (s, gg, _), it in res.items() if s == st and gg == g]
            if not its: continue
            hid = set().union(*[covered(b, it) for it in its]); full = b.ob.data; cutm = full.copy(); import bmesh
            bm = bmesh.new(); bm.from_mesh(cutm); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in hid and not edge(b, v.co, its)], context='VERTS'); bm.to_mesh(cutm); bm.free()
            jobs = [('rest', v) for v in ('front', 'left', 'rear', 'three', 'game', 'wire')] + [(p, 'three') for p in ('overhead', 'run', 'reach')] + [('overhead', 'rear3'), ('rest', 'rear3'), ('reach', 'left'), ('run', 'left')] + [('windup', 'three'), ('windup', 'left3'), ('strike', 'left3'), ('draw', 'three'), ('draw', 'left3'), ('stride', 'left3'), ('stride2', 'three'), ('guard', 'three')]; CL = arg('--close'); jobs = [(CL.split(',')[1], v) for v in ('left3', 'three', 'top', 'rear3')] if CL else jobs; jobs = [tuple(q.split(':')) for q in arg('--jobs').split(',')] if arg('--jobs') else jobs; last = None
            for p, v in jobs:
                if p != last: pose(b, p); last = p; rep[f'{st}_{g}_{p}'] = poke(b, its, hid)
                b.ob.data = cutm; obs = [b.ob] + [it.obs[0] for it in its]; extra = []
                if v == 'wire':
                    for it in its:
                        o = it.obs[0]; q = o.copy(); q.data = o.data.copy(); q.data.materials.clear(); q.data.materials.append(wm)
                        for pp in q.data.polygons: pp.material_index = 0
                        q.modifiers.new('t', 'TRIANGULATE'); t = q.modifiers.new('w', 'WIREFRAME'); t.thickness = .0016; t.offset = 1; t.use_even_offset = False; sc.collection.objects.link(q); extra.append(q)
                for o in obs + extra: o.hide_render = False
                d = Vector({'front': (0, -1, 0), 'wire': (-.5, -.85, .15), 'left': (1, 0, 0), 'rear': (0, 1, 0), 'three': (-.62, -.80, .28), 'rear3': (.62, .80, .30), 'left3': (.62, -.80, .28), 'top': (.35, -.45, .82), 'game': (-.45, -.72, .53)}[v]).normalized(); q = (-d).to_track_quat('-Z', 'Y'); R, U = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0))
                W, H = (620, 1000) if p != 'overhead' else (620, 1100); ppm = 500; big = float(arg('--big', 1));  mid = 1.0 if p == 'overhead' else .88; sc.render.resolution_x, sc.render.resolution_y = W, H; cam.data.ortho_scale = max(W, H) / ppm; sc.render.resolution_x, sc.render.resolution_y = int(W * big), int(H * big); cam.rotation_euler = q.to_euler(); cam.location = Vector((0, 0, mid)) + d * 5
                if CL:      # close view of one bone, without the pieces named after it: --close Neck,windup,head
                    c = b.arm.matrix_world @ b.arm.pose.bones['mixamorig:' + CL.split(',')[0]].head; cam.location = c + d * 5; cam.data.ortho_scale = .42; sc.render.resolution_x = sc.render.resolution_y = 620
                    for it in its: it.obs[0].hide_render = it.id.split('_')[1] in CL.split(',')[2:]
                sc.render.filepath = os.path.join(SH, f'{"close_" if CL else ""}{st}_{g}_{p}_{v}.png'); bpy.ops.render.render(write_still=True)
                for o in obs: o.hide_render = True
                for o in extra: bpy.data.objects.remove(o)
                b.ob.data = full
            pose(b, 'rest')
    print('SKIN SHOWING', rep); json.dump(rep, open(os.path.join(SH, 'poke.json'), 'w'), indent=1)
if '--save' in A:
    for b in bodies.values(): bpy.data.objects.remove(b.ob)          # the fitting bodies stay on this PC
    for (s, g, _), it in res.items(): it.obs[0].hide_render = False
    for o in bpy.data.objects:
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'blend', '_'.join(sets) + '_armour.blend'), compress=True)
print('DONE', len(res))
