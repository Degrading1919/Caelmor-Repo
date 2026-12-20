"""Shared material assignment, metric UV projection and packaging for both artists."""
import bpy,bmesh,sys,math,json,random,hashlib,time,os
from pathlib import Path
from mathutils import Vector,Matrix
from collections import defaultdict
from math import pi,sin,cos
root=Path.cwd()
tmp=root/'.work'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.scene.unit_settings.system='METRIC'
reset()
paints={'Oak':('Oak',(.87,.88,.84)),'Ash':('Ash',(.95,.96,.95)),
        'Tar':('Oak',(.39,.42,.41)),'Patch':('Ash',(1.,.95,.78)),
        'Shakes':('Reed',(.75,.79,.79)),'Lime':('Lime',(.69,.641,.532)),
        'Iron':('Iron',(.78,.81,.79)),'Stone':('Stone',(.83,.84,.83)),
        'Flax':('Yarn',(.925,.637,.34)),'Ochre':('Yarn',(.69,.157,.079)),
        'Woad':('Yarn',(.083,.257,.285)),'Char':('Oak',(.19,.19,.18)),
        'Path':('Path',(.93,.92,.9))}
scales={'Oak':(3.2,.8),'Ash':(2.4,1),'Reed':(1.28,2.4),'Iron':(.52,.52),'Stone':(1.55,1.55),'Yarn':(.27,.27),'Lime':(2.2,2.2),'Path':(3,3)}
def material(key):
    old=bpy.data.materials.get('D_'+key)
    if old:return old
    name,col=paints[key]
    m=bpy.data.materials.new('D_'+key);m.use_nodes=True
    tree=m.node_tree;n=tree.nodes;link=tree.links.new
    bs=next(a for a in n if a.type=='BSDF_PRINCIPLED')
    bs.inputs['Roughness'].default_value=.83
    def texture(k,y):
        path=root/'maps'/(name+'_'+k+'.png')
        if not path.exists():return
        im=bpy.data.images.load(str(path),check_existing=True)
        im.colorspace_settings.name='sRGB' if k=='albedo' else 'Non-Color'
        tx=n.new('ShaderNodeTexImage');tx.image=im;tx.location=(-1000,y)
        return tx.outputs[0]
    mix=n.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.location=(-590,290)
    mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*col,1)
    link(texture('albedo',320),mix.inputs[1]);link(mix.outputs[0],bs.inputs['Base Color'])
    norm=texture('normal',-30);rough=texture('rough',-370)
    if norm:
        a=n.new('ShaderNodeNormalMap');a.location=(-570,-30);link(norm,a.inputs[1])
        link(a.outputs[0],bs.inputs['Normal'])
    if rough:
        a=n.new('ShaderNodeSeparateColor');a.location=(-610,-360);link(rough,a.inputs[0])
        link(a.outputs[1],bs.inputs['Roughness']);link(a.outputs[2],bs.inputs['Metallic'])
    return m
batches=defaultdict(list)
def add(part,mat,verts,faces,axis=(1,0,0),bevel=0,roof=None):
    batches[part,mat].append((verts,faces,axis,bevel,roof))
def create(part,mat,items,collider=False):
    vs=[];fs=[];meta=[]
    for verts,faces,axis,bevel,roof in items:
        k=len(vs);vs.extend(verts)
        for face in faces:
            fs.append([k+i for i in face]);meta.append((axis,bevel,roof))
    name=part+'_'+mat
    me=bpy.data.meshes.new(name)
    me.from_pydata(vs,[],fs);me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.normal_update()
    if not collider:
        uv=bm.loops.layers.uv.new('Surface')
        bevels=defaultdict(set)
        su,sv=scales[paints[mat][0]]
        for f,(axis,bevel,roof) in zip(bm.faces,meta):
            if bevel>=.008 and (mat!='Stone' or 'Kettle' in part):bevels[bevel].update(f.edges)
            a=Vector(axis);n=f.normal
            if n.length<.01:raise ValueError((name,'degenerate'))
            u=a-n*n.dot(a)
            if u.length<.01:u=n.orthogonal()
            u.normalize();v=n.cross(u)
            for l in f.loops:
                p=l.vert.co
                if roof and abs(n.z)>.55:
                    slope,offset,phase=roof
                    l[uv].uv=(p.y/1.28+phase,(p.x*slope+offset)/2.4)
                else:l[uv].uv=(p.dot(u)/su,p.dot(v)/sv)
        for width,edges in bevels.items():
            edges=[e for e in edges if e.is_valid and e.is_manifold and e.calc_face_angle()>.45]
            if edges:bmesh.ops.bevel(bm,geom=edges,offset=width,segments=1,affect='EDGES',clamp_overlap=True)
    bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(name,me)
    group=part.split('_')[0]
    coll=bpy.data.collections.get(group)
    if not coll:
        coll=bpy.data.collections.new(group);bpy.context.scene.collection.children.link(coll)
    coll.objects.link(o)
    if not collider:me.materials.append(material(mat))
    o['caelm_buffer_id']=name;o['caelm_semantic']=part;o['caelm_component_role']=group
    return o
def assemble():
    return [create(part,mat,items) for (part,mat),items in batches.items()]
def stats(objects):
    return {o.name:hashlib.sha256(b''.join(bytes(str(tuple(v.co)),'ascii') for v in o.data.vertices)).hexdigest() for o in objects}
def save_source(path):
    for im in bpy.data.images:
        if im.source=='FILE' and im.filepath:
            im.filepath='//'+os.path.relpath(bpy.path.abspath(im.filepath),str(path.parent)).replace(chr(92),'/')
    bpy.context.scene.render.engine='CYCLES'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='VIEW_3D':
                sp=area.spaces.active;sp.shading.color_type='TEXTURE'
                sp.region_3d.view_location=(0,0,2.2);sp.region_3d.view_distance=14
                sp.region_3d.view_rotation=Vector((6,-14,5)).to_track_quat('Z','Y')
                sp.overlay.show_floor=False
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True,relative_remap=False)
