# Build hair and beards on both fitting bodies and take review pictures.
#   blender -b --factory-startup -P tools/build_hair.py -- --fit <folder> [--on male] [--ids a,b] [--shots dir] [--save]
import bpy, sys, os, math, traceback
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.dont_write_bytecode = True; sys.path[:0] = [HERE, os.path.join(ROOT, 'items')]
import amk, wear, conhair, store
A = sys.argv[sys.argv.index('--') + 1:]; arg = lambda k, d=None: A[A.index(k) + 1] if k in A else d
SH = arg('--shots'); want = arg('--ids'); want = want and want.split(','); res = []; D = {}
bpy.ops.wm.read_factory_settings(use_empty=True)
for g in arg('--on', 'male,female').split(','):
    b = wear.Body(g, os.path.join(arg('--fit'), g + '_fit.blend'))
    for sid, name, fn, tone, slot in conhair.STYLES[g]:
        k = sid[2:] if sid.startswith('f_') else sid
        if want and k not in want: continue
        try:
            it = conhair.make(b, sid, name, fn, tone, slot); it.id = f'{it.slot}_{k}_{g}'; c = bpy.data.collections.new(it.id); bpy.context.scene.collection.children.link(c); it.build(c); a = it.audit(); a.update(set=f'{it.slot}_{g}', category=it.slot, painted_later=[], concept=''); fp = os.path.join(ROOT, 'glb', it.id + '.glb'); it.export(fp); a['glb_bytes'] = os.path.getsize(fp); D[it.id] = a; res.append((b, it, k))
            print('BUILT', it.id, a['tris'], 'max', a['budget'], 'sliver', a['sliver_tris'], 'open', a['open_edges'], flush=True)
        except Exception: print('FAIL', g, sid); traceback.print_exc()
store.merge(os.path.join(ROOT, 'audit.json'), D)
if SH:
    import shots; sc, cam, wm = shots.setup(); os.makedirs(SH, exist_ok=True); m = bpy.data.materials.new('skin'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.50, .30, .20, 1); obs = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in obs: o.hide_render = True
    for b, it, k in res:
        b.ob.data.materials.clear(); b.ob.data.materials.append(m); b.ob.hide_render = it.obs[0].hide_render = False; long = min(v.co.z for v in it.obs[0].data.vertices) < it.C.z - .16
        for v, d in (('front', (0, -1, .05)), ('three', (-.62, -.76, .22)), ('left', (1, 0, .05)), ('back', (.45, .86, .25)), ('rear', (0, 1, .05)), ('wire', (-.62, -.76, .22)), ('game', (-.45, -.72, .53))):
            q = None
            if v == 'wire':
                o = it.obs[0]; q = o.copy(); q.data = o.data.copy(); q.data.materials.clear(); q.data.materials.append(wm)
                for p in q.data.polygons: p.material_index = 0
                q.modifiers.new('t', 'TRIANGULATE'); t = q.modifiers.new('w', 'WIREFRAME'); t.thickness = .0007; t.offset = 1; t.use_even_offset = False; sc.collection.objects.link(q)
            d = Vector(d).normalized(); cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); cam.location = it.C + Vector((0, 0, -.10 if long else -.03)) + d * 3; cam.data.ortho_scale = .52 if long else .34; sc.render.resolution_x = sc.render.resolution_y = 400; sc.render.filepath = os.path.join(SH, f'{it.id}_{v}.png'); bpy.ops.render.render(write_still=True)
            if q: bpy.data.objects.remove(q)
        b.ob.hide_render = it.obs[0].hide_render = True
if '--save' in A:
    for b in {b for b, _, _ in res}: bpy.data.objects.remove(b.ob); bpy.data.objects.remove(b.arm)
    for o in list(bpy.data.objects):
        o.hide_render = False
        if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
    for i, (b, it, k) in enumerate(res): it.obs[0].location.x = (i % 16) * .4; it.obs[0].location.y = (i // 16) * .6
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blend', 'hair.blend'), compress=True)
print('DONE', len(res))
