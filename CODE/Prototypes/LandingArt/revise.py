"""Targeted change, run only against a fresh generated baseline. Other meshes stay in place."""
from pathlib import Path
import sys,time
start=time.perf_counter()
sys.path.insert(0,str(Path.cwd()))
from finish import *
key=sys.argv[-1]
if key=='A':
    exec((root/'A/make.py').read_text())
    threshold(-1.2,2.36)
else:
    for row in json.loads((tmp/'entry.json').read_text()):add(*row)
file=root/key/('Crew_'+key+'.blend')
bpy.ops.wm.open_mainfile(filepath=str(file),use_scripts=False)
def protected():
    results={}
    for o in bpy.context.scene.objects:
        if o.name.split('_')[0] in ('Access','Tackle','Hoist'):continue
        me=o.data
        state=[str(o.matrix_world),[tuple(v.co) for v in me.vertices],[tuple(f.vertices) for f in me.polygons],
               [tuple(loop.uv) for loop in me.uv_layers.active.data],[m.name for m in me.materials]]
        results[o.name]=hashlib.sha256(str(state).encode()).hexdigest()
    return results
before=protected()
assert not bpy.context.scene.get('revised')
previous={o.name for o in bpy.context.scene.objects if o.name.startswith('Access_')}
for name in previous:
    bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
changed=assemble()
assert {o.name for o in changed}==previous
# Stow the low hoist on the eastern jamb so the new lane is clear.
for o in bpy.context.scene.objects:
    if o.name.startswith(('Hoist_','Tackle_')):
        for v in o.data.vertices:v.co.x+=.57 if key=='A' else .63
bpy.context.view_layer.update()
assert before==protected()
bpy.context.scene['revised']=True
print('PATCH',key,len(previous),'entry objects',len(before),'protected',hashlib.sha256(str(sorted(before.items())).encode()).hexdigest(),flush=True)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True,relative_remap=False)
print('EDIT',key,time.perf_counter()-start,flush=True)
