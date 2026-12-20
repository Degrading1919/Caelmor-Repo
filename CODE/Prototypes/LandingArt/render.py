"""Render actual artist sources or exported packages at the proposed G01 footprint."""
import sys,time,math,numpy as np
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
from finish import *
args=sys.argv[sys.argv.index('--')+1:]
key=args[0];base=root/key
scene_name='Crew_'+key
mode=args[1]
if mode=='source':
    bpy.ops.wm.open_mainfile(filepath=str(base/(scene_name+'.blend')),use_scripts=False)
elif mode=='ref':
    path=root/'../../../MEDIA/Maps/Lowmark_Blockout'/('carters_rest_hut.blend' if key=='B' else 'covered_grain_holding_shed_joined.blend')
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),use_scripts=False)
    if bpy.context.object and bpy.context.object.mode!='OBJECT':bpy.ops.object.mode_set(mode='OBJECT')
    pts=[o.matrix_world@Vector(v) for o in bpy.context.scene.objects if o.type=='MESH' for v in o.bound_box]
    delta=Vector((-(min(p.x for p in pts)+max(p.x for p in pts))/2,-(min(p.y for p in pts)+max(p.y for p in pts))/2,-min(p.z for p in pts)-(1 if key=='A' else 0)))
    for o in bpy.context.scene.objects:
        if not o.parent:o.location+=delta
        if o.type!='MESH':o.hide_render=True
else:
    bpy.ops.import_scene.gltf(filepath=str(base/(scene_name+'.glb')))
if (base/('Kettle_'+key+'.glb')).exists() and mode!='ref':
    bpy.ops.import_scene.gltf(filepath=str(base/('Kettle_'+key+'.glb')))
    for o in bpy.context.selected_objects:
        if not o.parent:o.location+=Vector((2,-5,0))
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=7 if 'draft' in args else 18
s.cycles.max_bounces=4;s.cycles.use_denoising=True
p=bpy.context.preferences.addons['cycles'].preferences
try:
    p.compute_device_type='OPTIX';p.refresh_devices()
    for device in p.devices:device.use=device.type=='OPTIX'
    s.cycles.device='GPU'
except Exception:pass
s.render.resolution_percentage=100
s.render.resolution_x=960 if 'draft' in args else 1440
s.render.resolution_y=int(s.render.resolution_x*9/16)
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.use_persistent_data=True;s.render.film_transparent=False
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=.35
s.world=bpy.data.worlds.new('Late summer');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.59,.74,.97,1);bg.inputs[1].default_value=.69
bpy.ops.object.light_add(type='SUN',location=(5,-8,12))
sun=bpy.context.object;sun.rotation_euler=Vector((.75,1.08,-.87)).to_track_quat('-Z','Y').to_euler()
sun.data.energy=3.95;sun.data.angle=.083;sun.data.color=(1,.87,.68)
# Soft bounce from the open riverward side.
bpy.ops.object.light_add(type='AREA',location=(.5,-6.7,3.9))
fill=bpy.context.object;fill.data.energy=390;fill.data.shape='DISK';fill.data.size=8
fill.data.color=(.89,.92,1);fill.rotation_euler=Vector((0,1,-.36)).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add();cam=bpy.context.object;s.camera=cam
cam.data.sensor_fit='VERTICAL';cam.data.angle=math.radians(58)
# Sample tracked composite height at the proposed D site. Mildly level the dry approach.
heights=np.load(root/'../../../MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy')
def terrain(x,y):
    a=(2315+x)/8;b=(342+y)/8;i=int(a);j=int(b);a-=i;b-=j
    return float((1-b)*((1-a)*heights[j,i]+a*heights[j,i+1])+b*((1-a)*heights[j+1,i]+a*heights[j+1,i+1]))
datum=terrain(0,0)
def level(x,y):
    raw=terrain(x,y)-datum
    mask=max(0,min(1,max(abs(x)/5.3,abs(y+.6)/5)-1))
    return mask*raw+(1-mask)*(-.094+.008*y-.003*x)
rng=random.Random(631)
def cover():
    verts=[];faces=[];n=111
    for j in range(n):
        for i in range(n):
            x=(i-55)*.9;y=(j-55)*.9
            verts.append((x,y,level(x,y)))
            if i and j:
                k=len(verts)-1;faces.append((k-1-n,k-n,k,k-1))
    add('Setting','Path',verts,faces)
    for i in range(3600):
        x=rng.uniform(-16,16);y=rng.uniform(-12,16)
        if (-4.7<x<4.67 and -2.87<y<3.12) or (-3.47<x<3.31 and -6.8<y<0) or abs(y+7+.08*x)<.78:continue
        for j in range(9):
            q=x+rng.uniform(-.23,.23);b=y+rng.uniform(-.21,.21);z=level(q,b)-.024
            ang=rng.random()*6.28;h=rng.uniform(.085,.41);dx=.026*cos(ang);dy=.026*sin(ang)
            add('Setting',rng.choice(['Sedge','Hay','Leaf']),[(q-dx,b-dy,z),(q+dx,b+dy,z),(q+dy*5,b-dx*5,z+h)],[(0,1,2)])
    paints.update(Sedge=('Yarn',(.17,.206,.071)),Leaf=('Yarn',(.256,.303,.122)),Hay=('Yarn',(.543,.392,.147)))
    assemble()
cover()
views={'front':((0,-.3,2.16),11.8,.41,20),'rear':((0,.1,2.13),12,-2.53,24),
       'play':((-1.65,-5.6,1.17),7.5,.28,32),'max':((-1.65,-5.6,1.17),12,.28,32),
       'door':((-1.85,-2.7,1.48),4.55,-.42,12),'bench':((2.97,-1.96,1.35),3,-.46,12),
       'west':((-.3,0,2.29),10.7,-.85,22),'roof':((-1.6,-1,4.3),4.8,.82,39),
       'cook':((2,-5,.65),2.7,.77,29),'hero':((0,-1.25,1.98),12.55,.48,24),'wide':((0,-.5,3.9),23,.48,24),
       'line':((-3.61,-2.8,1.18),3,.68,12),'east':((3.91,.25,1.49),6,1.19,19)}
for name in args[2:]:
    if name not in views:continue
    f,d,yaw,pitch=views[name];f=Vector(f);t=math.radians(pitch)
    cam.location=f+Vector((sin(yaw)*cos(t),-cos(yaw)*cos(t),sin(t)))*d
    cam.rotation_euler=(f-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(tmp/(key+'_'+mode+'_'+name+'.png'))
    bpy.ops.render.render(write_still=True)
