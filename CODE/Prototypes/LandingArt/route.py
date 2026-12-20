"""Independent sampled walking route on both pairs of final proxy exports. Blender, no game scripts."""
import math,bpy,heapq,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from pathlib import Path
def grid(key):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for asset in ['Crew','Kettle']:
        path=Path.cwd()/key/(asset+'_'+key+'.collision.glb')
        bpy.ops.import_scene.gltf(filepath=str(path))
        if asset=='Kettle':
            for o in bpy.context.selected_objects:
                if not o.parent:o.location+=Vector((2,-5,0))
    bpy.context.view_layer.update()
    verts=[];faces=[]
    for o in bpy.context.scene.objects:
        if o.type!='MESH':continue
        start=len(verts)
        verts.extend(o.matrix_world@v.co for v in o.data.vertices)
        faces.extend([[start+i for i in f.vertices] for f in o.data.polygons])
    tree=BVHTree.FromPolygons(verts,faces)
    def floor(x,y):
        p=tree.ray_cast((x,y,.46),(0,0,-1),1)[0]
        return max(-.094+.008*y-.003*x,p.z if p else -1)
    def test(x,y):
        z=floor(x,y)
        for i in range(13):
            a=i*math.pi/6;r=.31 if i else 0
            X=x+r*math.cos(a);Y=y+r*math.sin(a)
            h=floor(X,Y)
            if abs(h-z)>.104:return
            if tree.ray_cast((X,Y,h+.01),(0,0,1),1.82)[0]:return
        return z
    field={}
    for i in range(-55,56):
        for j in range(-70,34):
            h=test(i/10,j/10)
            if h!=None:field[i,j]=h
    # An open threshold can still lead to a disconnected side bay.
    reachable={(-19,4)};stack=list(reachable)
    while stack:
        a,b=stack.pop()
        for n in [(a+1,b),(a-1,b),(a,b+1),(a,b-1)]:
            if n in field and n not in reachable and abs(field[n]-field[a,b])<=.06:
                stack.append(n);reachable.add(n)
    seam=tree.ray_cast((.752,-.88,.45),(0,0,-1),.3)[0]
    print('BAY',key,'bench reached',(24,4) in reachable,'support at x=.752',seam is not None,flush=True)
    assert (24,4) in reachable and seam is not None
    # Walk from the approach across the hearth axis and between the benches.
    start=(26,-66);end=(-19,4)
    assert start in field and end in field and (20,-50) not in field
    cost={start:0};parent={};q=[(0,start)]
    while q:
        d,p=heapq.heappop(q)
        if p==end:break
        if d>cost[p]:continue
        x,y=p
        for i,j in [(1,0),(-1,0),(0,1),(0,-1),(-1,-1),(1,1),(1,-1),(-1,1)]:
            n=x+i,y+j
            if n not in field or (x+i,y) not in field or (x,y+j) not in field:continue
            if abs(field[n]-field[p])>.06:continue
            c=d+.1*math.hypot(i,j)
            if c<cost.get(n,1e8):
                parent[n]=p;cost[n]=c;heapq.heappush(q,(c,n))
    path=[end]
    while path[-1]!=start:path.append(parent[path[-1]])
    path.reverse()
    gate=next(x/10 for x,y in path if y==-27)
    assert -1.99<gate<-.41
    print('PATH',key,'m',round(cost[end],3),'gate X',gate,'points',len(path),'step',round(max(abs(field[p]-field[n]) for p,n in zip(path,path[1:])),4))
    Path('.work/grid'+key+'.json').write_text(json.dumps([[[x,y,z] for (x,y),z in field.items()],path]))
for key in 'AB':grid(key)
