# Stand-in base bodies, built from primitives in headless Blender, rigged and
# exported as a Tripo-like source GLB (Y up, one painted texture, auto-rig
# skeleton with a foreign naming scheme, no clips), so tools/char/import_body.py
# is exercised exactly as it will be for the Tripo3D files. Original work: no
# downloaded assets. The male uses Mixamo-style bone names in a T-pose, the
# female plain "L_UpperArm" names in an A-pose and is exported at unit height,
# so the importer's renaming, posing and scaling paths all run.
#
#   blender -b --factory-startup -P tools/char/standin.py -- --sex m --out .work/char/src/male.glb [--render dir]
#
# Method: a skin-modifier armature of the figure (torso, arms, legs) plus shaped
# primitives (the Caelmor head of kit/figure.js, hands, feet, glutes, chest)
# joined and voxel-remeshed into one closed surface; a decimated copy carries
# the UVs; the painted look (skin, shirt, breeches, boots, face) is painted on
# the dense surface and baked with ambient occlusion onto one texture; the
# region mask goes in COLOR_0; automatic (heat) weights bind it to the rig.
import bpy, bmesh, sys, os, math, argparse
from math import sin, cos, exp, atan2, hypot, pi, sqrt
from mathutils import Vector, Matrix, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('--sex', default='m')
ap.add_argument('--out', required=True)
ap.add_argument('--render', default='')
ap.add_argument('--tex', type=int, default=1024)
ap.add_argument('--tris', type=int, default=9000)
ap.add_argument('--voxel', type=float, default=0.0042)
A = ap.parse_args(argv)
FEM = A.sex.startswith('f')
ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)


def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)


clear()
scene = bpy.context.scene
col = scene.collection

# ---- Landmarks (metres, Blender axes: x = character's left, -y forward, z up) ----
hf = 0.968 if FEM else 1.0
Z = lambda z: z * hf
ARM_DROP = math.radians(42 if FEM else 0)       # A-pose for the female, T-pose for the male
SH = 0.16 if FEM else 0.178                      # shoulder joint half-width
HIPX = 0.096 if FEM else 0.092
L = {
    'pelvis': Vector((0, 0.0, Z(0.95))), 'spine': Vector((0, 0.006, Z(1.04))), 'spine1': Vector((0, 0.008, Z(1.14))),
    'chest': Vector((0, 0.0, Z(1.25))), 'neck': Vector((0, 0.012, Z(1.45))), 'head': Vector((0, 0.006, Z(1.465 if FEM else 1.475))),
    'crown': Vector((0, 0.0, Z(1.72))),
}
for k, s in (('L', 1), ('R', -1)):
    d = Vector((s * cos(ARM_DROP), 0, -sin(ARM_DROP)))
    L['clav' + k] = Vector((s * 0.03, 0.004, Z(1.405)))
    L['shoulder' + k] = Vector((s * SH, 0.012, Z(1.40) - (0.01 if FEM else 0)))
    L['elbow' + k] = L['shoulder' + k] + d * (0.272 if FEM else 0.29)
    L['wrist' + k] = L['elbow' + k] + d * (0.235 if FEM else 0.252)
    L['knuckle' + k] = L['wrist' + k] + d * (0.088 if FEM else 0.095)
    L['tip' + k] = L['knuckle' + k] + d * (0.078 if FEM else 0.085)
    L['hip' + k] = Vector((s * HIPX, 0.0, Z(0.9)))
    L['knee' + k] = Vector((s * (HIPX + 0.006), -0.006, Z(0.49)))
    L['ankle' + k] = Vector((s * (HIPX + 0.01), 0.028, Z(0.085)))
    L['ball' + k] = Vector((s * (HIPX + 0.016), -0.088, Z(0.022)))
    L['toetip' + k] = Vector((s * (HIPX + 0.018), -0.155, Z(0.02)))
    L['dir' + k] = d


# ---- Skin-modifier body ---------------------------------------------------------
verts, edges, radii = [], [], []


SHRINK = 1.32   # the skin hull shrinks under subdivision: radii are given as the final size


def vtx(p, r, link=None):
    r = r if isinstance(r, tuple) else (r, r)
    verts.append(Vector(p)); radii.append((r[0] * SHRINK, r[1] * SHRINK))
    i = len(verts) - 1
    if link is not None:
        edges.append((link, i))
    return i


torso = ([(0.855, .14, .095, .012), (0.92, .178, .112, .016), (1.0, .158, .098, .008), (1.065, .124, .085, 0.0), (1.14, .134, .09, -.002),
          (1.22, .15, .094, -.004), (1.29, .152, .09, -.002), (1.38, .132, .074, .008), (1.415, .044, .043, .012), (1.45, .04, .04, .006)]
         if FEM else
         [(0.86, .135, .095, .01), (0.93, .163, .106, .012), (1.0, .152, .098, .005), (1.07, .138, .094, 0.0), (1.16, .156, .1, -.003),
          (1.25, .178, .108, -.008), (1.33, .182, .1, -.004), (1.405, .148, .082, .008), (1.455, .05, .048, .012), (1.5, .045, .045, .006)])
prev = None
ids = []
for z, rx, ry, yo in torso:
    prev = vtx((0, yo, Z(z)), (rx, ry), prev)
    ids.append(prev)
crotch, shoulder_top = ids[0], ids[7]
vtx(L['head'] + Vector((0, 0.0, 0.08)), 0.04, ids[-1])     # the neck runs up into the skull
for k, s in (('L', 1), ('R', -1)):
    d = L['dir' + k]
    a = vtx(L['clav' + k] + Vector((0, 0, -0.02)), 0.05, shoulder_top)
    sh = L['shoulder' + k]
    b = vtx(sh + Vector((0, 0, 0.005)), (0.052, 0.06) if not FEM else (0.046, 0.052), a)
    el, wr = L['elbow' + k], L['wrist' + k]
    arm = [(0.22, .05 if not FEM else .044), (0.5, .045 if not FEM else .039), (0.8, .039 if not FEM else .034), (1.0, .035 if not FEM else .031)]
    p = b
    for t, r in arm:
        p = vtx(sh.lerp(el, t), r, p)
    for t, r in [(0.2, .041 if not FEM else .036), (0.55, .035 if not FEM else .031), (1.0, .027 if not FEM else .024)]:
        p = vtx(el.lerp(wr, t), (r, r * 0.8), p)
    p = vtx(wr + d * 0.035, (0.03, 0.016), p)          # into the palm
    hp, kn, an = L['hip' + k], L['knee' + k], L['ankle' + k]
    hr = 1.05 if FEM else 1.0
    q = vtx(hp + Vector((0, 0.004, -0.03)), 0.09 * hr, crotch)
    for t, r, yo in [(0.25, .082 * hr, .004), (0.55, .07 * hr, .0), (0.85, .056, .0), (1.0, .05, -.004)]:
        q = vtx(hp.lerp(kn, t) + Vector((0, yo, 0)), r, q)
    for t, r, yo in [(0.16, .052, .006), (0.34, .058 if not FEM else .054, .018), (0.58, .045, .008), (0.82, .036, .002), (1.0, .033, 0)]:
        q = vtx(kn.lerp(an, t) + Vector((0, yo, 0)), r, q)

me = bpy.data.meshes.new('skin')
me.from_pydata([tuple(v) for v in verts], edges, [])
skin_obj = bpy.data.objects.new('skin', me)
col.objects.link(skin_obj)
mod = skin_obj.modifiers.new('Skin', 'SKIN')
mod.use_smooth_shade = True
for i, (rx, ry) in enumerate(radii):
    me.skin_vertices[0].data[i].radius = (rx, ry)
me.skin_vertices[0].data[ids[0]].use_root = True
skin_obj.modifiers.new('Sub', 'SUBSURF').levels = 2


# ---- Primitives -------------------------------------------------------------------
def ellipsoid(name, c, r, rot=(0, 0, 0), seg=24, ring=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m); bm.free()
    o = bpy.data.objects.new(name, m)
    col.objects.link(o)
    o.scale = r; o.rotation_euler = rot; o.location = c
    return o


# The Caelmor head (kit/figure.js headShape and nose), sized to a real head.
HC = 0.142
HS = 0.86 if FEM else 0.9
L['crown'] = L['head'] + Vector((0, 0, (HC + 0.136) * HS))


def head_shape(ux, uy, uz):
    RX = (0.104 if FEM else 0.11) * (1 if FEM else 1.03)
    RY, RZ = 0.136, 0.122
    jaw, chin, NS = (0.32, 0.02, 0.82) if FEM else (0.2, 0.045, 1.0)
    x, y, z = ux, uy, uz
    if y < 0:
        t = -y; x *= 1 - jaw * t * t
        if z > 0: z *= 1 - 0.1 * t * t
    z = z * 0.9 if z > 0 else z * 1.07
    cheek = exp(-(((y + 0.05) / 0.28) ** 2)) * max(0, z); x *= 1 + 0.07 * cheek
    if y < -0.62 and z > 0.25: z += chin * (-0.62 - y) * 3
    if z > 0.5 and 0.1 < y < 0.44: z += 0.035 * sin((y - 0.1) / 0.34 * pi) * max(0, 1 - abs(x) * 1.5)
    if y > 0.6: x *= 1 - 0.12 * (y - 0.6)
    return Vector((x * RX, HC + y * RY, z * RZ + nose(ux, uy, uz) * NS))


def nose(x, y, z):
    if z <= 0.3: return 0
    ax = abs(x); g = ease((z - 0.3) / 0.4); t = min(1, max(0, (0.36 - y) / 0.44))
    below = exp(-(((y + 0.08) / 0.05) ** 2)) if y < -0.08 else 1
    ridge = (0.004 + 0.021 * t ** 1.5) * below * exp(-((ax / (0.08 + 0.1 * t)) ** 2))
    wing = 0.009 * exp(-(((ax - 0.13) / 0.065) ** 2) - (((y + 0.085) / 0.055) ** 2))
    bulb = 0.006 * exp(-((ax / 0.1) ** 2) - (((y + 0.045) / 0.055) ** 2))
    return (ridge + wing + bulb) * g


HEAD_O = L['head'].copy()


def fig_to_world(p):
    """Figure head space (x lateral left? x, y up, z forward) to Blender world."""
    # Figure: +x is the figure's left (three.js, facing +z). Blender: left +x, forward -y.
    return HEAD_O + Vector((p.x, -p.z, p.y)) * HS


def world_to_dir(v):
    """Blender world point to the figure head direction (ux, uy, uz)."""
    q = (v - HEAD_O) / HS
    p = Vector((q.x, q.z - HC, -q.y))
    return p.normalized() if p.length > 1e-9 else Vector((0, 0, 1))


bm = bmesh.new()
bmesh.ops.create_uvsphere(bm, u_segments=72, v_segments=52, radius=1)
for v in bm.verts:
    # Blender sphere (x, y, z) -> figure direction (x, z, -y)
    ux, uy, uz = v.co.x, v.co.z, -v.co.y
    v.co = fig_to_world(head_shape(ux, uy, uz))
hm = bpy.data.meshes.new('head'); bm.to_mesh(hm); bm.free()
head_obj = bpy.data.objects.new('head', hm); col.objects.link(head_obj)
parts = [skin_obj, head_obj]
# Ears: flat rims set into the sides of the head, tilted back.
for s in (1, -1):
    d = Vector((s, 0.05, -0.13)).normalized()
    p = fig_to_world(head_shape(d.x, d.y, d.z)) + Vector((s * 0.004, 0, 0))
    parts.append(ellipsoid('ear', p, (0.008, 0.016, 0.027), (math.radians(-10), 0, math.radians(s * 12)), 16, 12))

for k, s in (('L', 1), ('R', -1)):
    d = L['dir' + k]
    rot = (0, ARM_DROP * s, 0)
    wr, kn, tp = L['wrist' + k], L['knuckle' + k], L['tip' + k]
    w = 0.9 if FEM else 1.0
    parts.append(ellipsoid('palm', wr.lerp(kn, 0.5) + Vector((0, 0.0, -0.004)), (0.056 * w, 0.044 * w, 0.017 * w), rot))
    parts.append(ellipsoid('fingers', kn.lerp(tp, 0.42) + Vector((0, -0.002, -0.01)), (0.05 * w, 0.041 * w, 0.0125 * w), (0, ARM_DROP * s - s * 0.25, 0)))
    th = wr.lerp(kn, 0.45) + Vector((0, -0.04 * w, -0.012))
    parts.append(ellipsoid('thumb', th, (0.034 * w, 0.014 * w, 0.012 * w), (0, ARM_DROP * s, s * -0.7)))
    # Feet: heel, instep and toes.
    an, ba, tt = L['ankle' + k], L['ball' + k], L['toetip' + k]
    parts.append(ellipsoid('heel', an + Vector((0, 0.01, -0.035)), (0.036, 0.045, 0.04)))
    parts.append(ellipsoid('instep', an.lerp(ba, 0.5) + Vector((0, 0, -0.005)), (0.042, 0.07, 0.036), (0.25, 0, 0)))
    parts.append(ellipsoid('toes', ba.lerp(tt, 0.45) + Vector((0, 0, 0.004)), (0.043, 0.045, 0.021)))
    # Glutes and chest.
    parts.append(ellipsoid('glute', Vector((s * 0.068, 0.055 if not FEM else 0.062, Z(0.895))), (0.08, 0.06 if not FEM else 0.068, 0.09)))
    if FEM:
        parts.append(ellipsoid('breast', Vector((s * 0.074, -0.062, Z(1.225))), (0.072, 0.05, 0.062), (0.35, 0, s * 0.2)))
    else:
        parts.append(ellipsoid('pec', Vector((s * 0.07, -0.058, Z(1.295))), (0.09, 0.024, 0.052), (0.1, 0, s * 0.2)))
    # Shoulder cap (deltoid) and calf.
    parts.append(ellipsoid('deltoid', L['shoulder' + k] + d * 0.03 + Vector((0, 0, 0.004)), (0.06 if not FEM else 0.05, 0.056 if not FEM else 0.048, 0.052 if not FEM else 0.045), rot))

# Join, remesh into one closed surface, smooth.
dg = bpy.context.evaluated_depsgraph_get()
bm = bmesh.new()
for o in parts:
    ev = o.evaluated_get(dg)
    m = bpy.data.meshes.new_from_object(ev)
    m.transform(o.matrix_world)
    bm.from_mesh(m)
    bpy.data.meshes.remove(m)
hi = bpy.data.meshes.new('body_hi'); bm.to_mesh(hi); bm.free()
for o in parts:
    bpy.data.objects.remove(o)
HI = bpy.data.objects.new('body_hi', hi); col.objects.link(HI)
r = HI.modifiers.new('Remesh', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = A.voxel; r.adaptivity = 0
sm = HI.modifiers.new('Smooth', 'SMOOTH'); sm.factor = 0.7; sm.iterations = 8
dg = bpy.context.evaluated_depsgraph_get()
m = bpy.data.meshes.new_from_object(HI.evaluated_get(dg))
HI.modifiers.clear(); old = HI.data; HI.data = m; bpy.data.meshes.remove(old)
# Keep only the outer surface: the voxel remesh leaves small inner shells where
# primitives enclose a pocket, and those make bone-heat weighting fail.
bm = bmesh.new(); bm.from_mesh(HI.data)
seen, islands = set(), []
for v in bm.verts:
    if v in seen: continue
    stack, isl = [v], []
    seen.add(v)
    while stack:
        x = stack.pop(); isl.append(x)
        for e in x.link_edges:
            y = e.other_vert(x)
            if y not in seen: seen.add(y); stack.append(y)
    islands.append(isl)
islands.sort(key=len, reverse=True)
print('surface islands', [len(i) for i in islands[:6]])
bmesh.ops.delete(bm, geom=[v for isl in islands[1:] for v in isl], context='VERTS')
bm.to_mesh(HI.data); bm.free()
# Finer paint on the face: the dense surface is subdivided twice above the neck.
for _ in range(2):
    bm = bmesh.new(); bm.from_mesh(HI.data)
    es = {e for f in bm.faces if f.calc_center_median().z > L['neck'].z + 0.04 for e in f.edges}
    bmesh.ops.subdivide_edges(bm, edges=list(es), cuts=1, use_grid_fill=True)
    bm.to_mesh(HI.data); bm.free()
print('high', len(HI.data.polygons))

# ---- Rig ------------------------------------------------------------------------
if FEM:
    NM = dict(hips='Pelvis', spine='Spine_01', spine1='Spine_02', chest='Spine_03', neck='Neck_01', head='Head', top='Head_End',
              clav='{s}_Clavicle', upper='{s}_UpperArm', fore='{s}_Forearm', hand='{s}_Hand', finger='{s}_Finger_01',
              thigh='{s}_Thigh', shin='{s}_Calf', foot='{s}_Foot', toe='{s}_Toe', toeend='{s}_Toe_End')
    SIDE = {'L': 'L', 'R': 'R'}
else:
    NM = dict(hips='mixamorig:Hips', spine='mixamorig:Spine', spine1='mixamorig:Spine1', chest='mixamorig:Spine2', neck='mixamorig:Neck',
              head='mixamorig:Head', top='mixamorig:HeadTop_End', clav='mixamorig:{s}Shoulder', upper='mixamorig:{s}Arm',
              fore='mixamorig:{s}ForeArm', hand='mixamorig:{s}Hand', finger='mixamorig:{s}HandMiddle1', thigh='mixamorig:{s}UpLeg',
              shin='mixamorig:{s}Leg', foot='mixamorig:{s}Foot', toe='mixamorig:{s}ToeBase', toeend='mixamorig:{s}Toe_End')
    SIDE = {'L': 'Left', 'R': 'Right'}
ad = bpy.data.armatures.new('Armature')
AR = bpy.data.objects.new('Armature', ad); col.objects.link(AR)
bpy.context.view_layer.objects.active = AR
for o in bpy.context.view_layer.objects: o.select_set(False)
AR.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = ad.edit_bones


def bone(name, head, tail, parent=None, deform=True, connect=False):
    b = eb.new(name); b.head = head; b.tail = tail
    if parent: b.parent = eb[parent]; b.use_connect = connect
    b.use_deform = deform
    return b


bone(NM['hips'], L['pelvis'], L['spine'])
bone(NM['spine'], L['spine'], L['spine1'], NM['hips'], connect=True)
bone(NM['spine1'], L['spine1'], L['chest'], NM['spine'], connect=True)
bone(NM['chest'], L['chest'], L['neck'], NM['spine1'], connect=True)
bone(NM['neck'], L['neck'], L['head'], NM['chest'], connect=True)
bone(NM['head'], L['head'], L['crown'], NM['neck'], connect=True)
bone(NM['top'], L['crown'], L['crown'] + Vector((0, 0, 0.05)), NM['head'], deform=False, connect=True)
for k in 'LR':
    s = SIDE[k]; f = lambda key: NM[key].format(s=s)
    bone(f('clav'), L['clav' + k], L['shoulder' + k], NM['chest'])
    bone(f('upper'), L['shoulder' + k], L['elbow' + k], f('clav'), connect=True)
    bone(f('fore'), L['elbow' + k], L['wrist' + k], f('upper'), connect=True)
    bone(f('hand'), L['wrist' + k], L['knuckle' + k], f('fore'), connect=True)
    bone(f('finger'), L['knuckle' + k], L['tip' + k], f('hand'), connect=True)
    bone(f('thigh'), L['hip' + k], L['knee' + k], NM['hips'])
    bone(f('shin'), L['knee' + k], L['ankle' + k], f('thigh'), connect=True)
    bone(f('foot'), L['ankle' + k], L['ball' + k], f('shin'), connect=True)
    bone(f('toe'), L['ball' + k], L['toetip' + k], f('foot'), connect=True)
    bone(f('toeend'), L['toetip' + k], L['toetip' + k] + Vector((0, -0.03, 0)), f('toe'), deform=False, connect=True)
bpy.ops.object.mode_set(mode='OBJECT')


# Low copy: decimated, repaired, weighted to the rig by bone heat. Heat
# weighting fails outright on some decimations (a degenerate patch), so a
# failure retries at a slightly different triangle count.
def make_low(tris):
    lo = bpy.data.objects.new('body', HI.data.copy()); col.objects.link(lo)
    dec = lo.modifiers.new('Dec', 'DECIMATE'); dec.ratio = min(1, tris / (2 * len(HI.data.polygons)))
    dg = bpy.context.evaluated_depsgraph_get()
    m = bpy.data.meshes.new_from_object(lo.evaluated_get(dg))
    lo.modifiers.clear(); old = lo.data; lo.data = m; bpy.data.meshes.remove(old)
    bm = bmesh.new(); bm.from_mesh(lo.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    # Decimation leaves a few non-manifold edges: cut the faces round them out and close the holes.
    for _ in range(4):
        bad = [e for e in bm.edges if not e.is_manifold]
        if not bad: break
        bmesh.ops.delete(bm, geom=list({f for e in bad for f in e.link_faces}), context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(lo.data); bm.free()
    lo.data.validate()
    for p in lo.data.polygons: p.use_smooth = True
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects: o.select_set(False)
    lo.select_set(True); AR.select_set(True)
    bpy.context.view_layer.objects.active = AR
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    weighted = sum(1 for v in lo.data.vertices if len(v.groups))
    print('low tris', len(lo.data.polygons), 'weighted', weighted, 'of', len(lo.data.vertices))
    if weighted >= len(lo.data.vertices) * 0.98: return lo
    bpy.data.objects.remove(lo)
    return None


LO = None
for attempt in range(6):
    LO = make_low(A.tris + attempt * 53)
    if LO: break
if not LO:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('.work/char/fail.blend'))
    raise SystemExit('bone-heat weighting failed')


# ---- Regions and the painted look -----------------------------------------------
SEGS = [('torso', L['pelvis'] + Vector((0, 0, -0.08)), L['neck'])]
for k in 'LR':
    SEGS += [('upper', L['shoulder' + k], L['elbow' + k]), ('fore', L['elbow' + k], L['wrist' + k]), ('hand', L['wrist' + k], L['tip' + k]),
             ('thigh', L['hip' + k], L['knee' + k]), ('shin', L['knee' + k], L['ankle' + k]), ('foot', L['ankle' + k], L['toetip' + k])]
SEGS += [('neck', L['neck'], L['head']), ('head', L['head'], L['crown'])]


def nearest(p):
    best = None
    for name, a, b in SEGS:
        ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared))
        d = (a + ab * t - p).length
        if name == 'torso': d *= 0.75          # the trunk is wide: prefer it near the joins
        if best is None or d < best[0]: best = (d, name, t)
    return best[1], best[2]


BAND = Z(1.0 if FEM else 1.01)                   # waistband height
BOOT = 0.43                                      # boot top, as a fraction down the shin


def region(p):
    """Tint slot index (0 skin, 1 top, 2 legs, 3 feet) and the part name."""
    name, t = nearest(p)
    if name == 'torso':
        neckline = Z(1.37) if FEM else Z(1.415)
        v = neckline - 0.05 * exp(-((p.x / 0.05) ** 2)) * (1 if p.y < 0 else 0)   # a small V at the front
        if p.z > v: return 0, name
        return (1 if p.z > BAND else 2), name
    if name == 'upper': return (1 if t < 0.5 else 0), name
    if name == 'thigh': return 2, name
    if name == 'shin': return (2 if t < BOOT else 3), name
    if name == 'foot': return 3, name
    return 0, name


SKIN = Vector((0.80, 0.60, 0.47)) if not FEM else Vector((0.83, 0.64, 0.52))
CLOTH = [SKIN, Vector((0.72, 0.66, 0.54)), Vector((0.42, 0.35, 0.27)), Vector((0.30, 0.21, 0.14))]
HAIRC = Vector((0.16, 0.11, 0.08))


def srgb(c):
    return Vector([max(0, min(1, x)) for x in c])


def paint(p, n):
    slot, part = region(p)
    c = CLOTH[slot].copy()
    nz = noise.noise(p * 40) * 0.5 + noise.noise(p * 120) * 0.25
    if slot == 0:
        c *= 1 + 0.05 * nz
        # Warmer at knuckles, elbows and knees of skin; face features.
        if part == 'head' or part == 'neck':
            d = world_to_dir(p)
            ux, uy, uz = d.x, d.y, d.z
            ax = abs(ux)
            blush = Vector((0.77, 0.38, 0.29))
            ck = exp(-(((ax - 0.55) / 0.22) ** 2) - (((uy + 0.12) / 0.2) ** 2)) * max(0, uz)
            c = c.lerp(blush, 0.18 * ck + 0.14 * exp(-((ax / 0.1) ** 2) - (((uy + 0.05) / 0.07) ** 2)) * max(0, uz))
            c = c.lerp(c * 0.62, 0.55 * exp(-(((ax - 0.075) / 0.045) ** 2) - (((uy + 0.125) / 0.03) ** 2)) * max(0, uz))
            if not FEM and uy < -0.25 and uz > -0.1:
                c = c.lerp(c * 0.82, 0.35 * ease((-0.25 - uy) / 0.3))      # shaved jaw shadow
            # Scalp: a close-cropped shadow under the hair line.
            hairline = 0.42 if uz > 0.3 else (-0.05 if uz < -0.2 else 0.42 - (0.3 - uz) * 0.9)
            if uy > hairline and not (ax > 0.75 and uy < 0.2):
                c = c.lerp(HAIRC, 0.55 * ease((uy - hairline) / 0.08))
            # Eyes.
            for s in (-1, 1):
                e = Vector((s * 0.35, 0.17, 0.92)).normalized()
                du = Vector((ux, uy, uz))
                ang = du.angle(e)
                lat = (ux - e.x) / 0.16; ver = (uy - e.y) / 0.075
                q = lat * lat + ver * ver
                if q < 1.4:
                    lid = c * 0.78
                    c = c.lerp(lid, ease((1.4 - q) / 0.4) * 0.6)
                if q < 1:
                    white = Vector((0.88, 0.85, 0.8))
                    c = c.lerp(white, ease((1 - q) / 0.25))
                    iris = ((ux - e.x * 0.98) / 0.07) ** 2 + ((uy - e.y) / 0.072) ** 2
                    if iris < 1:
                        irc = Vector((0.27, 0.2, 0.12)) if not FEM else Vector((0.22, 0.28, 0.2))
                        c = c.lerp(irc, ease((1 - iris) / 0.3))
                        if iris < 0.2: c = c.lerp(Vector((0.03, 0.02, 0.02)), ease((0.2 - iris) / 0.08))
                    # Upper lash line.
                    if ver > 0.45: c = c.lerp(Vector((0.08, 0.05, 0.04)), ease((ver - 0.45) / 0.3) * 0.9)
                # Brows.
                bx = (s * ux - 0.1) / 0.42
                if 0 <= bx <= 1:
                    by = (0.4 + (0.035 if FEM else 0.012) * sin(bx * pi)) - 0.03
                    th = (0.022 if FEM else 0.034) * (1 - 0.4 * bx)
                    if abs(uy - by) < th: c = c.lerp(HAIRC * 1.1, 0.85 * ease((th - abs(uy - by)) / (th * 0.6)))
            # Lips.
            lx, ly = ux / 0.15, (uy + 0.37) / 0.05
            if lx * lx + ly * ly < 1 and uz > 0.6:
                lip = c.lerp(Vector((0.55, 0.24, 0.2)), 0.45 if FEM else 0.3)
                c = c.lerp(lip, ease((1 - lx * lx - ly * ly) / 0.4))
                if abs(uy + 0.37) < 0.008: c = c * 0.55
    elif slot == 1:
        c *= 1 + 0.06 * nz + 0.08 * noise.noise(Vector((p.x * 6, p.y * 6, p.z * 18)))
        hem = abs(p.z - BAND - 0.012)
        if hem < 0.01: c *= 0.82
        if part == 'upper':
            pass
    elif slot == 2:
        c *= 1 + 0.07 * nz
        # Belt and buckle at the waistband; a seam down the outside of each leg.
        if BAND - 0.035 < p.z < BAND + 0.012 and part == 'torso':
            c = Vector((0.2, 0.13, 0.08)) * (1 + 0.1 * nz)
            if abs(p.x) < 0.022 and p.y < 0: c = Vector((0.62, 0.5, 0.3))
        if part == 'thigh' and abs(abs(p.x) - (HIPX + 0.09)) < 0.006: c *= 0.8
    else:
        c *= 1 + 0.1 * nz
        # Boot cuff turned over at the top, and a dark sole.
        if part == 'shin':
            if (p.z > Z(0.27)): c = c * 1.25
        if p.z < 0.025: c = Vector((0.1, 0.07, 0.05))
    return srgb(c)


# Paint the dense surface.
hm = HI.data
ca = hm.color_attributes.new('paint', 'BYTE_COLOR', 'POINT')
cols = []
for v in hm.vertices:
    c = paint(v.co, v.normal)
    cols.extend((c.x, c.y, c.z, 1))
ca.data.foreach_set('color_srgb', cols)
print('painted')

# Mask on the low surface: RGBA = skin, top, legs, feet.
lm = LO.data
mask = lm.color_attributes.new('Color', 'BYTE_COLOR', 'POINT')
mv = []
for v in lm.vertices:
    s, _ = region(v.co)
    mv.extend([1.0 if s == i else 0.0 for i in range(4)])
mask.data.foreach_set('color', mv)

# UVs.
bpy.context.view_layer.objects.active = LO
for o in bpy.context.view_layer.objects: o.select_set(False)
LO.select_set(True)
# The head gets its own islands at 2.4 times the texel density of the body.
HEADZ = L['neck'].z + 0.03
for p in LO.data.polygons: p.select = p.center.z > HEADZ
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.004)
bpy.ops.mesh.select_all(action='INVERT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004)
bpy.ops.object.mode_set(mode='OBJECT')
uv = LO.data.uv_layers.active.data
for p in LO.data.polygons:
    if p.center.z > HEADZ:
        for li in p.loop_indices: uv[li].uv *= 2.4
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.select_all(action='SELECT')
bpy.ops.uv.pack_islands(margin=0.004, rotate=True, scale=True)
bpy.ops.object.mode_set(mode='OBJECT')

# ---- Bake the painted look and its ambient occlusion -------------------------------
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 64
scene.render.bake.margin = 6
img = bpy.data.images.new('albedo', A.tex, A.tex)
ao = bpy.data.images.new('ao', A.tex, A.tex)
mat_hi = bpy.data.materials.new('paint')
mat_hi.use_nodes = True
nt = mat_hi.node_tree; nt.nodes.clear()
attr = nt.nodes.new('ShaderNodeVertexColor'); attr.layer_name = 'paint'
em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(attr.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
HI.data.materials.append(mat_hi)
mat = bpy.data.materials.new('body')
mat.use_nodes = True
nt = mat.node_tree
bsdf = nt.nodes['Principled BSDF']
tex = nt.nodes.new('ShaderNodeTexImage')
nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
bsdf.inputs['Roughness'].default_value = 0.85
LO.data.materials.append(mat)
world = bpy.data.worlds.new('w'); scene.world = world
world.light_settings.distance = 0.12


def bake(kind, image):
    tex.image = image
    nt.nodes.active = tex
    for o in bpy.context.view_layer.objects: o.select_set(False)
    HI.select_set(True); LO.select_set(True)
    bpy.context.view_layer.objects.active = LO
    bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.012, max_ray_distance=0.03, margin=6)


scene.cycles.samples = 1
bake('EMIT', img)
scene.cycles.samples = 48
bake('AO', ao)
import array
n = A.tex * A.tex * 4
pa = array.array('f', [0.0]) * n; pb = array.array('f', [0.0]) * n
img.pixels.foreach_get(pa); ao.pixels.foreach_get(pb)
for i in range(0, n, 4):
    k = 0.5 + 0.5 * pb[i]
    pa[i] *= k; pa[i + 1] *= k; pa[i + 2] *= k
img.pixels.foreach_set(pa)
img.pack()
tex.image = img
bpy.data.objects.remove(HI)
print('baked')

# ---- Export as a Tripo-like source ------------------------------------------------
if FEM:
    # Unit height, as generators often deliver.
    k = 1 / L['crown'].z
    for o in (AR,):
        o.scale = (k, k, k)
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(A.out), export_format='GLB', export_yup=True, export_animations=False,
                          export_vertex_color='ACTIVE', export_image_format='JPEG', export_image_quality=90,
                          export_skins=True, use_selection=False)
print('exported', A.out, os.path.getsize(A.out))

if A.render:
    os.makedirs(A.render, exist_ok=True)
    tag = 'f' if FEM else 'm'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(A.render), 'standin_' + tag + '.blend'))
