"""Independent Blender reopening and UV/geometry checks of the GLB payload."""
import bpy
from pathlib import Path
from mathutils import Vector
p=Path('.work').resolve()
for key in ('site','shelter','pier','pallet','terrain','foliage'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(p/(key+'.glb')))
    meshes=[o for o in bpy.context.scene.objects if o.type=='MESH']
    bad=uvbad=uvmissing=faces=0
    for o in meshes:
        mesh=o.data
        mesh.calc_loop_triangles()
        for tri in mesh.loop_triangles:
            faces+=1
            bad+=tri.area<1e-9
            if not mesh.uv_layers: uvmissing+=1
            else:
                a,b,c=[mesh.uv_layers.active.data[i].uv for i in tri.loops]
                uvbad+=abs((b-a).cross(c-a))<1e-9
    print('CHECK',key,len(meshes),faces,bad,uvmissing,uvbad,flush=True)
    if key=='site':
        bpy.ops.export_scene.gltf(filepath=str(p/'again.glb'),export_format='GLB')
