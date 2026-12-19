"""Factory background only. Local Director files are read-only and optional."""
from pathlib import Path
import bpy, math, time, hashlib
from mathutils import Vector
p=Path('.work').resolve()
folder=Path('../../../MEDIA/Maps/Lowmark_Blockout').resolve()
def export(key):
    bpy.ops.export_scene.gltf(filepath=str(p/(key+'.glb')),export_format='GLB',
        use_selection=True,export_materials='EXPORT',export_apply=True,export_yup=True)
for key,name in [('carter','carters_rest_hut'),('store','covered_grain_holding_shed_joined')]:
    src=folder/(name+'.blend')
    if not src.exists(): continue
    bpy.ops.wm.open_mainfile(filepath=str(src),use_scripts=False,load_ui=False)
    if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type=='MESH' and not o.hide_render: o.select_set(True)
    # Downsample loaded copies for the local comparison only.
    for im in bpy.data.images:
        if im.source=='FILE' and im.size[0]>256:
            im.scale(256,256)
            im.pack()
    export(key)
bpy.ops.wm.read_factory_settings(use_empty=True)
def box(label,x,y,z,w,h,d):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-z,y))
    o=bpy.context.object
    o.name=label
    o.dimensions=(w,d,h)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return o
t=time.perf_counter()
for x in (-3,0,3):
    for z in (-2,2): box('post',x,1.3,z,.22,3.2,.22)
for z in (-2,2): box('plate',0,2.85,z,6.6,.24,.26)
for x in (-3,0,3): box('tie',x,2.73,0,.2,.22,4.6)
roof=[]
for sign in (-1,1):
    o=box('cover',0,3.8,sign*1.36,7,.32,3.4)
    o.rotation_euler.x=-sign*math.atan2(2,2.72)
    roof.append(o)
def digest():
    bpy.context.view_layer.update()
    return hashlib.sha256(str([(a.name,[tuple(a.matrix_world@v.co) for v in a.data.vertices])
        for a in bpy.context.scene.objects if a not in roof]).encode()).hexdigest()
def save(name):
    bpy.ops.object.select_all(action='SELECT')
    export(name)
    print('RESULT',name,digest(),time.perf_counter()-t)
save('frame0')
t=time.perf_counter()
for o in roof:
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True)
    bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.subdivide(number_cuts=11)
    bpy.ops.object.mode_set(mode='OBJECT')
    for v in o.data.vertices:
        v.co+=o.rotation_euler.to_matrix().inverted()@Vector((0,0,-.19*math.sin(math.pi*(v.co.x+3)/3)**2))
save('frame1')
