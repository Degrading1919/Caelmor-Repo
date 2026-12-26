# Build game meshes from concept scripts and hand-authored items.
#   blender -b --factory-startup -P tools/build.py -- [--ids a,b] [--shots dir] [--set name]
import bpy, sys, os, json, importlib.util, types, glob, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); CON = os.path.join(os.path.dirname(ROOT), 'concepts', 'tools'); sys.dont_write_bytecode = True
sys.path[:0] = [HERE, os.path.join(ROOT, 'items')]
import amk, lowkit
A = sys.argv[sys.argv.index('--') + 1:]; arg = lambda k, d=None: A[A.index(k) + 1] if k in A else d
def load(name, fp):
    sp = importlib.util.spec_from_file_location(name, fp); m = importlib.util.module_from_spec(sp); sys.modules[name] = m; sp.loader.exec_module(m); return m
bpy.ops.wm.read_factory_settings(use_empty=True)
src = load('concept_kit', os.path.join(CON, 'kit.py')); lowkit.SRC = src
for k in dir(src):                                      # anything the twin does not redefine comes from the concept kit
    if not k.startswith('_') and not hasattr(lowkit, k): setattr(lowkit, k, getattr(src, k))
sys.modules['kit'] = lowkit
import catalog                                          # items/catalog.py: which function makes which item
want = arg('--ids'); want = want.split(',') if want else None; sel = [e for e in catalog.ENTRIES if (not want or e['id'] in want) and (not arg('--set') or e['set'] == arg('--set'))]
lowkit.TUNE = catalog.TUNE; res = []; fail = []
for e in sel:
    try:
        n = len(lowkit.ITEMS)
        if 'make' in e: it = e['make'](amk)
        else: mod = sys.modules.get('c_' + e['module']) or load('c_' + e['module'], os.path.join(CON, e['module'] + '.py')); e['call'](mod); it = lowkit.ITEMS[n]; lowkit.flush(it)
        it.id, it.name, it.cat, it.budget = e['id'], e['name'], e['cat'], e.get('budget', 1000); it.family = e.get('family', it.family); it.empties.update(e.get('anchors', {}))
        if e.get('post'): e['post'](it)
        c = bpy.data.collections.new(it.id); bpy.context.scene.collection.children.link(c); it.build(c); a = it.audit(); a['painted_later'] = sorted(set(getattr(it, 'painted', []))); a['set'] = e['set']; a['concept'] = e.get('concept', '')
        it.export(os.path.join(ROOT, 'glb', it.id + '.glb')); a['glb_bytes'] = os.path.getsize(os.path.join(ROOT, 'glb', it.id + '.glb')); res.append((it, a))
        by = {}
        for p in it.parts: by[p['name']] = by.get(p['name'], 0) + sum(max(1, len(f) - 2) for f in p['f'])
        print('BUILT', it.id, a['tris'], a['size'], 'open', a['open_edges'], 'sliver', a['sliver_tris'], by, flush=True)
    except Exception: fail.append(e['id']); traceback.print_exc()
fp = os.path.join(ROOT, 'audit.json'); D = json.load(open(fp)) if os.path.exists(fp) else {}; D.update({a['id']: a for _, a in res}); json.dump(dict(sorted(D.items())), open(fp, 'w'), indent=1)
if arg('--shots'):
    import shots; shots.run([it for it, _ in res], arg('--shots'))
if arg('--set') and not want:                          # one editable file per set, items side by side
    x = 0.
    for it, a in res: it.obs[0].location.x = x; x += max(.5, a['size'][0] + .25)
    bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'blend', arg('--set') + '.blend'), compress=True)
print('DONE', len(res), 'failed', fail)
