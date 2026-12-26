# Reviewer's own renderer. Reads models and the fitting bodies, never saves them. All output goes to --out.
# Lights turn with the camera, so the back is lit like the front.
# --skin head (default) hides the body below the collar, as the game does under a full set; --skin full shows all of it, for single pieces.
# --pose overhead|crouch|stride bends the set (the unskinned helmet stays put, so judge those below the neck).
#   blender -b --factory-startup -P view.py -- --body <male_fit.blend> --out <prefix> [--mode clay,color,black] [--views front,three,side,back,rear3,game] <piece.glb ...>
# Skinned pieces load in the fitting pose. Unskinned head pieces are moved to the head socket (integration/CONVENTIONS.md).
import bpy, sys, os, math
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index('--') + 1:]
def opt(k, d=None):
    if k in a: i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
    return d
BODY = opt('--body'); OUT = opt('--out'); MODES = opt('--mode', 'clay').split(','); VIEWS = opt('--views', 'front,three,side,back').split(',')
H = int(opt('--h', '900')); POSE = opt('--pose'); SKIN = opt('--skin', 'head'); FOCUS = opt('--focus')          # --focus x,y,z,size gives a close view
g = 'female' if 'female' in os.path.basename(BODY) else 'male'
SOCK = dict(male=(0, -.004, 1.612), female=(0, -.027, 1.568))[g]
bpy.ops.wm.open_mainfile(filepath=BODY); sc = bpy.context.scene
body = [o for o in bpy.data.objects if o.type == 'MESH']; kit = []
for f in a:
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f); new = [o for o in bpy.data.objects if o not in old]
    skinned = any(o.type == 'ARMATURE' for o in new)
    for o in new:
        if o.type == 'MESH' and not o.name.startswith('Icosphere'): kit.append(o)
        elif o.type == 'MESH': o.hide_render = True
        if not skinned and o.parent is None: o.location += Vector(SOCK)
if SKIN == 'head':      # the game hides skin zones under a worn piece, so a full set is judged with only the head and neck showing
    import bmesh
    cut = dict(male=1.521, female=1.439)[g] - .03
    for o in body:
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if (o.matrix_world @ f.calc_center_median()).z < cut], context='FACES'); bm.to_mesh(o.data); bm.free()
X, Y = Vector((1, 0, 0)), Vector((0, 1, 0))      # stress stills: turns about world axes from the fitting pose
POSES = dict(
    overhead={'LeftArm': [(Y, -118), (X, -20)], 'RightArm': [(Y, 118), (X, -20)], 'LeftForeArm': [(X, -50)], 'RightForeArm': [(X, -50)]},
    crouch={'LeftUpLeg': [(X, -95)], 'RightUpLeg': [(X, -95)], 'LeftLeg': [(X, 105)], 'RightLeg': [(X, 105)], 'Spine': [(X, 25)]},
    stride={'LeftUpLeg': [(X, -55)], 'LeftLeg': [(X, 50)], 'RightUpLeg': [(X, 30)], 'RightLeg': [(X, 45)], 'LeftArm': [(X, 40)], 'RightArm': [(X, -40)], 'LeftForeArm': [(X, -70)], 'RightForeArm': [(X, -70)]})
if POSE:
    for ar in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
        for n, rs in POSES[POSE].items():
            pb = next((b for b in ar.pose.bones if b.name.split(':')[-1] == n), None)
            if not pb: continue
            m = (ar.matrix_world @ pb.bone.matrix_local).to_3x3().normalized(); q = Matrix.Identity(3)
            for ax, d in rs: q = Matrix.Rotation(math.radians(d), 3, ax) @ q
            pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (m.inverted() @ q @ m).to_quaternion()
def flat(name, c, rough=.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; m.diffuse_color = (*c, 1); return m
skin = flat('rev_skin', (.62, .36, .24)); clay = flat('rev_clay', (.30, .30, .30), .5)
for o in body: o.data.materials.clear(); o.data.materials.append(skin)
keep = {o: list(o.data.materials) for o in kit}
tri = sum(len(p.vertices) - 2 for o in kit for p in o.data.polygons); print('TRIS', g, tri)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
def sun(rot, e):
    l = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); l.data.energy = e; l.data.angle = .3; l.rotation_euler = rot; sc.collection.objects.link(l); return l
rig = [sun((math.radians(50), 0, math.radians(-40)), 3.0), sun((math.radians(60), 0, math.radians(70)), .5), sun((math.radians(-55), 0, math.radians(10)), .5)]
rest = [tuple(l.rotation_euler) for l in rig]
sc.render.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 88
az = dict(front=0, three=35, side=90, back=180, rear3=145, left=-90)
def aim(v):
    if v == 'game':          # the game camera: 7.5 m, 32 degrees down
        t = Vector((0, 0, .9)); y, p = math.radians(25), math.radians(32); cam.data.type = 'PERSP'; cam.data.angle = math.radians(18)
        cam.location = t + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * 7.5
    else:
        t = Vector((0, 0, .90)); s = 1.95; cam.data.type = 'ORTHO'
        if FOCUS: x, y0, z, s = map(float, FOCUS.split(',')); t = Vector((x, y0, z))
        y = math.radians(az[v]); cam.data.ortho_scale = s; cam.location = t + Vector((math.sin(y), -math.cos(y), 0)) * 6
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
sc.render.resolution_y = H; sc.render.resolution_x = int(H * (1 if FOCUS else .6))
for m in MODES:
    bg.inputs[0].default_value = (1, 1, 1, 1) if m == 'black' else (.5, .5, .52, 1); bg.inputs[1].default_value = 1 if m == 'black' else .32
    for l in rig: l.hide_render = m == 'black'
    ink = None
    if m == 'black':
        ink = bpy.data.materials.new('ink'); ink.use_nodes = True; n = ink.node_tree; n.nodes.clear(); e = n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1); q = n.nodes.new('ShaderNodeOutputMaterial'); n.links.new(e.outputs[0], q.inputs[0])
    for o in kit + body:
        o.data.materials.clear()
        for x in ([ink] if ink else [skin] if o in body else [clay] if m == 'clay' else keep[o]): o.data.materials.append(x)
    for v in VIEWS:          # the lights turn with the camera, so the back is lit as well as the front
        for l, r in zip(rig, rest): l.rotation_euler = (r[0], 0, r[2] + math.radians(az.get(v, 25)))
        aim(v); sc.render.filepath = f'{OUT}_{m}_{v}.jpg'; bpy.ops.render.render(write_still=True)
