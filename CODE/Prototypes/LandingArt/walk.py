"""Run on reimported GLBs. Route, UV, mesh and negative controls do not require the Unity Editor."""
import sys,math,json,bpy
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
base=Path.cwd()
for key in 'AB':
    for prefix in ['Crew','Kettle']:
        name=prefix+'_'+key
        stem=base/key/name
        side=json.loads(stem.with_suffix('.caelmor.json').read_text())
        center=side['source_validation'].get('threshold_center_x',0)
        surfaces=[]
        for ext in ['.glb','.collision.glb']:
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=str(stem.with_suffix(ext)))
            bpy.context.view_layer.update()
            items=[o for o in bpy.context.scene.objects if o.type=='MESH']
            if ext=='.glb':
                assert sorted(o.name for o in items)==sorted(o['name'] for o in side['objects'])
            else:assert len(items)==side['collision']['object_count']
            v=[];f=[];bad=uvbad=missing=0;faults={}
            for o in items:
                mesh=o.data;mesh.calc_loop_triangles();k=len(v)
                v.extend(o.matrix_world@vert.co for vert in mesh.vertices)
                for t in mesh.loop_triangles:
                    f.append([k+i for i in t.vertices])
                    if t.area<1e-10:bad+=1
                    if ext=='.glb':
                        if not mesh.uv_layers:missing+=1
                        else:
                            a,b,c=[mesh.uv_layers.active.data[i].uv for i in t.loops]
                            if abs((b-a).cross(c-a))<1e-9:
                                uvbad+=1;faults[o.name]=faults.get(o.name,0)+1
            print('MESH',name+ext,len(f),bad,missing,uvbad,faults,flush=True)
            assert not (bad or missing)
            bvh=BVHTree.FromPolygons(v,f,all_triangles=True)
            if prefix=='Kettle':
                assert bvh.ray_cast((0,-2,.55),(0,1,0),3)[0] is not None
                continue
            def point(x,y):
                return bvh.ray_cast((x,y,.72),(0,0,-1),1.4)[0]
            def clear(x,z):
                return bvh.ray_cast((x,-4.9,z),(0,1,0),5.4)[0] is None
            for shift in [-.35,0,.35]:
                for z in [.56,1.17,1.94]:
                    assert clear(center+shift,z),(key,ext,shift,z)
            # Sides of each opening must actually block a waist-high ray.
            for x in [-3.338,.284]:assert not clear(x,.88),(key,ext,x)
            if center>-1.4:assert not clear(-2.599,.87)
            ys=[-4.543+i*.031 for i in range(196)]
            series=[];gaps=0
            for y in ys:
                row=[point(center+dx,y) for dx in [-.285,0,.285]]
                if None in row:gaps+=1;series.append(None)
                else:series.append(row[1].z)
                if ext!='.glb':
                    assert all(row),(ext,name,y)
                    for shift in [-.29,0,.29]:
                        assert not bvh.ray_cast((center+shift,y,row[1].z+.015),(0,0,1),1.82)[0]
            surfaces.append(series)
            print('ROUTE',name+ext,'9 clear 2 closed','gaps',gaps,'step',round(max(abs(i-j) for i,j in zip(series,series[1:]) if i!=None and j!=None),5),flush=True)
        if surfaces:print('DELTA',name,round(max(abs(i-j) for i,j in zip(*surfaces) if i!=None and j!=None),5))
