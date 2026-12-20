"""Derive static GLB batches and collision from named source parts. Never save the joined file."""
import sys,struct,json,hashlib,time
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from finish import *
from mathutils.bvhtree import BVHTree
def gltf(path):
    with open(path,'rb') as f:
        f.seek(12);n=struct.unpack('<I',f.read(4))[0];f.read(4)
        return json.loads(f.read(n))
def write_glb(path,items,anchor):
    bpy.ops.object.select_all(action='DESELECT')
    anchor.select_set(True)
    for obj in items:
        obj.parent=anchor;obj.select_set(True)
    bpy.context.view_layer.objects.active=anchor
    bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
        export_extras=True,export_yup=True,export_materials='EXPORT',export_apply=True,
        export_texcoords=True,export_normals=True,export_tangents=True,export_image_format='AUTO',export_keep_originals=False)
def bind_tints(path):
    # Blender's MIX export may omit constant multiply tints. Preserve the shared image.
    data=gltf(path);raw=path.read_bytes()
    rest=raw[20+struct.unpack_from('<I',raw,12)[0]:]
    for m in data['materials']:
        key=m['name'][2:]
        pbr=m['pbrMetallicRoughness']
        pbr['baseColorFactor']=[min(v,1.) for v in paints[key][1]]+[1.]
        m['doubleSided']=key in ('Flax','Woad','Ochre')
    for img in data['images']:
        assert 'uri' not in img and data['bufferViews'][img['bufferView']]['byteLength']>1000,img
    chunk=json.dumps(data,separators=(',',':')).encode()
    chunk+=b' '*((-len(chunk))%4)
    path.write_bytes(raw[:8]+struct.pack('<II',20+len(chunk)+len(rest),len(chunk))+b'JSON'+chunk+rest)
def package(variant,pot):
    path=root/variant/(('Kettle_' if pot else 'Crew_')+variant+'.blend')
    tick=time.perf_counter()
    bpy.ops.wm.open_mainfile(filepath=str(path),use_scripts=False,load_ui=False)
    source=[o for o in bpy.context.scene.objects if o.type=='MESH']
    assert all(o.data.uv_layers and len(o.data.materials)==1 for o in source)
    assert all(Path(bpy.path.abspath(im.filepath)).is_file() for im in bpy.data.images if im.source=='FILE' and im.filepath)
    anchor=bpy.data.objects.new(path.stem+'_Anchor',None);bpy.context.scene.collection.objects.link(anchor)
    def add_proxy(name,x,y,z,w,d,h,tilt=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
        p=bpy.context.object;p.name='Proxy_'+name;p.dimensions=(w,d,h)
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        p.rotation_euler.x=tilt;proxies.append(p)
    proxies=[]
    if pot:
        add_proxy('Hearth',0,0,.13,1.24,1.24,.47)
        add_proxy('Tripod',0,0,1.13,.61,.61,1.63)
    else:
        deck=next(o for o in source if o.name in ('Access_plank_Ash','Access_ramp_Ash'))
        left=min(v.co.x for v in deck.data.vertices);right=max(v.co.x for v in deck.data.vertices)
        center=.5*(left+right)
        rails=next(o for o in source if o.name in ('Access_newel_Oak','Access_post_Oak'))
        xs=sorted(set(round(v.co.x,3) for v in rails.data.vertices))
        a=max(x for x in xs if x<center);b=min(x for x in xs if x>center)
        center=(a+b)*.5
        add_proxy('Deck',-1.91,.02,.076,5.32,5.65,.432)
        # A 5 mm nominal deck joint previously split two traversable surfaces.
        add_proxy('Apron',2.6675,.435,.076,3.875,4.82,.432)
        add_proxy('Ramp',center,-3.686,.047,right-left,1.923,.117,math.atan(.385/1.87))
        add_proxy('Back',0,2.68,1.525,9.06,.225,2.77)
        add_proxy('West',-4.38,0,1.526,.25,5.51,2.78)
        add_proxy('East',4.43,.41,.881,.212,4.66,1.298)
        for k,x0,x1 in [('Left',-4.385,a),('Right',b,.61)]:
            add_proxy('Gate'+k,(x0+x1)/2,-2.66,.866,x1-x0,.178,1.19)
        for i,(x,y) in enumerate([(-4.38,-2.64),(.62,-2.64),(.62,0),(4.43,-1.84),(4.43,.42)]):
            add_proxy('Post'+str(i),x,y,1.472,.282,.287,2.939 if x<1 else 2.4)
        for k,x in enumerate([-3.59,-.16]):add_proxy('Seat'+str(k),x,.75,.551,.64,2.85,.704)
        add_proxy('Workbench',2.653,-.983,.755,3.239,.811,.979)
        add_proxy('Pail',-3.18,-1.7,.52,.47,.47,.46)
        add_proxy('Tool_pail',3.8,0,.512,.52,.52,.476)
    batches=defaultdict(list)
    for obj in source:
        kind=obj.name.split('_')[0]
        role='Top' if kind in ('Roof','Cover','Gable','Loft','Rafter') else 'Entry' if kind=='Access' else 'Body'
        mat=obj.data.materials[0].name
        batches[role,mat].append(obj)
    items=[]
    for (role,mat),members in sorted(batches.items()):
        bpy.ops.object.select_all(action='DESELECT')
        for obj in members:obj.select_set(True)
        obj=members[0];bpy.context.view_layer.objects.active=obj
        if len(members)>1:bpy.ops.object.join()
        bm=bmesh.new();bm.from_mesh(obj.data)
        bmesh.ops.triangulate(bm,faces=list(bm.faces))
        bm.to_mesh(obj.data);bm.free();obj.data.update()
        obj.name=role+'_'+mat
        obj.data.name=obj.name
        obj['caelm_buffer_id']=obj.name;obj['caelm_semantic']=role;obj['caelm_component_role']=role
        items.append(obj)
    bpy.context.view_layer.update()
    checks={'units':'metres','objects':len(items),'source_triangles':sum(len(p.vertices)-2 for o in items for p in o.data.polygons)}
    for o in items:
        assert all(math.isfinite(v) for vert in o.data.vertices for v in vert.co)
        assert all(f.area>1e-10 for f in o.data.polygons),o.name
    if not pot:
        checks.update(clear_width_m=round(b-a,4),threshold_center_x=round(center,4))
        assert b-a>1.5
    out=path.with_suffix('.glb');coll=path.with_suffix('.collision.glb')
    write_glb(out,items,anchor);bind_tints(out)
    write_glb(coll,proxies,anchor)
    for f in (out,coll):
        data=gltf(f)
        assert len(data['scenes'])==1 and len(data['scenes'][0]['nodes'])==1
        assert set(data.get('extensionsUsed',[]))<=set(['KHR_texture_transform']),data.get('extensionsUsed')
        assert len(set(n['name'] for n in data['nodes']))==len(data['nodes'])
        assert all('extensions' not in m and m.get('alphaMode','OPAQUE') in ('MASK','OPAQUE') for m in data.get('materials',[]))
        assert all(img.get('mimeType') in ('image/jpeg','image/png') and 'bufferView' in img for img in data.get('images',[]))
        assert all(s.get('minFilter',9987)==9987 and s.get('magFilter',9729)==9729 for s in data.get('samplers',[]))
    assert len(gltf(coll)['meshes'])==len(proxies)
    vis=gltf(out)
    assert all('baseColorTexture' in m['pbrMetallicRoughness'] for m in vis['materials'])
    meta={'format':'CaelmorBuildingExport','version':1,'generator_version':'LandingArt',
          'functional_program':None,'settings':{},'architecture':'LandingArtTrial','construction_zones':[],
          'source_validation':dict(valid=True,scope='Static study source geometry and GLB structure only',**checks),
          'source_geometry_hash':hashlib.sha256(out.read_bytes()).hexdigest(),
          'has_protected_buffers':False,'protected_buffer_count':0,'units':'metres','up_axis':'Y',
          'collision':{'file':coll.name,'object_count':len(proxies),'note':'Simplified gameplay solids. No overhead clearance or camera mesh.'},
          'anchor':{'name':anchor.name,'location':[0,0,0],'rotation_euler':[0,0,0],'scale':[1,1,1]},
          'layers':sorted(set(o['caelm_semantic'] for o in items)),
          'objects':[dict(name=o.name,layer=o['caelm_semantic'],material=o.data.materials[0].name,
              semantic=o['caelm_semantic'],world_zone='main',protected=False,structural_role=o['caelm_component_role'],
              functional_role='',roof_envelope=None,support_surface=None) for o in items]}
    path.with_suffix('.caelmor.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
    print('PACKAGE',path.stem,checks,out.stat().st_size,round(time.perf_counter()-tick,3),flush=True)
for key in sys.argv[sys.argv.index('--')+1:]:
    package(key,False)
    package(key,True)
