# blender -b --factory-startup -P weapons/tools/build.py -- [--ids a,b] [--shots dir]
import bpy, sys, os, json
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; arg = lambda k, d=None: A[A.index(k) + 1] if k in A else d
import samples, families
bpy.ops.wm.read_factory_settings(use_empty=True); want = arg('--ids'); fp = os.path.join(ROOT, 'audit.json'); aud = json.load(open(fp)) if os.path.exists(fp) else {}; out = arg('--out', os.path.join(ROOT, 'glb')); done = []
for fn in samples.ITEMS + families.ITEMS:
    if want and fn.__name__ not in want.split(','): continue
    it = fn(); wide = float(arg('--wide', 1))
    if wide != 1:                                     # trial: broader blade and guard, same grip
        if 'greatsword' not in it.id: continue
        it.id += '_wide'
        for p in it.parts:
            if p['name'].split('_')[0] in ('blade', 'guard', 'tenon'): p['v'] = [__import__('mathutils').Vector((v.x * wide, v.y, v.z)) for v in p['v']]
    c = bpy.data.collections.new(it.id); bpy.context.scene.collection.children.link(c); it.build(c); a = it.audit(); it.export(os.path.join(out, it.id + '.glb')); aud[it.id] = a; done.append(it); print('BUILT', it.id, a['tris'], 'verts', a['gpu_verts'], a['size'], 'open', a['open_edges'], 'sliver', a['slivers'], it.tris, flush=True)
if '--out' not in A: json.dump(aud, open(fp, 'w'), indent=1)
if arg('--shots'):
    import clay; clay.run(done, os.path.abspath(arg('--shots')), res=700, colour='--gray' not in A)
if not want and '--out' not in A:
    for i, it in enumerate(done): it.ob.location.x = i * .8
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blend', 'samples.blend'), compress=True)
