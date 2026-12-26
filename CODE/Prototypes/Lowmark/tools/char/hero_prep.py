# Hero bodies: turn an unrigged, untextured sculpted body (a Tripo3D "human 3d
# model" GLB: one closed mesh, no UVs, no skeleton, any height) into a rigged,
# painted source GLB that tools/char/import_body.py takes like any auto-rig.
#
#   blender -b --factory-startup -P tools/char/hero_prep.py -- <body.glb> --sex m|f --out .work/char/src/hero_male.glb
#       [--tris 2400] [--tex 1024] [--render dir]
#
# Steps:
#  1. import, stand it on the ground facing -Y, scale the crown to the Caelmor
#     figure height (import_body.py HEIGHT)
#  2. measure the landmarks off the mesh itself (T- or A-pose): arm line,
#     shoulders, elbows, wrists, legs, knees, ankles, toes, spine, head box
#  3. a Mixamo-named skeleton on those landmarks (import_body.py maps it)
#  4. the low copy: decimated to --tris, repaired, bound by bone heat
#  5. the painted look on a subdivided copy (skin, shirt, breeches, boots,
#     painted face), baked with ambient occlusion onto one texture through
#     smart-projected UVs (head islands at a higher texel density)
#  6. the tint mask in COLOR_0 (RGBA = skin, top, legs, feet)
# The sculpt's shape is kept as it is; only the paint and rig are new.
import bpy, bmesh, sys, os, math, argparse, array
from math import exp, sin, pi
from mathutils import Vector, noise

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('--sex', default='m')
ap.add_argument('--out', required=True)
ap.add_argument('--tris', type=int, default=2400)
ap.add_argument('--tex', type=int, default=1024)
ap.add_argument('--height', type=float, default=0)
ap.add_argument('--render', default='')
ap.add_argument('--keep', type=float, default=0, help='decimation vertex-group factor that spares the head, hands and feet (0 = off; any value above 0 leaves the head almost undecimated)')
A = ap.parse_args(argv)
FEM = A.sex.startswith('f')
HEIGHT = A.height or (1.663 if FEM else 1.705)
ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
log = lambda *a: print('[hero_prep]', *a)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
col = scene.collection
bpy.ops.import_scene.gltf(filepath=os.path.abspath(A.src))
meshes = [o for o in scene.objects if o.type == 'MESH']
dg = bpy.context.evaluated_depsgraph_get()
bm = bmesh.new()
for o in meshes:
    m = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    m.transform(o.matrix_world)
    bm.from_mesh(m); bpy.data.meshes.remove(m)
for o in list(scene.objects):
    bpy.data.objects.remove(o)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)

# ---- 1. Normalise ------------------------------------------------------------------
co = [v.co for v in bm.verts]
zmin = min(c.z for c in co); zmax = max(c.z for c in co)
cx = (min(c.x for c in co) + max(c.x for c in co)) / 2
cy = (min(c.y for c in co) + max(c.y for c in co)) / 2
k = HEIGHT / (zmax - zmin)
for v in bm.verts:
    v.co = Vector(((v.co.x - cx) * k, (v.co.y - cy) * k, (v.co.z - zmin) * k))
# Facing: the toes reach much further in front of the ankle than the heel
# behind it. Turn it round when they point +Y.
foot = [v.co for v in bm.verts if v.co.z < 0.04]
ank = [v.co for v in bm.verts if 0.07 < v.co.z < 0.1]
fy = (min(c.y for c in ank) + max(c.y for c in ank)) / 2
toe_y = min(c.y for c in foot), max(c.y for c in foot)
log('ankle y %.3f foot y %.3f..%.3f' % (fy, toe_y[0], toe_y[1]))
if abs(toe_y[1] - fy) > abs(toe_y[0] - fy):
    for v in bm.verts: v.co.x, v.co.y = -v.co.x, -v.co.y
    log('turned to face -Y')
# Re-centre on the feet and ankles (the trunk can lean in a sculpt).
low = [v.co for v in bm.verts if v.co.z < 0.12]
my = (min(c.y for c in low) + max(c.y for c in low)) / 2
for v in bm.verts: v.co.y -= my
SRC = bpy.data.meshes.new('src'); bm.to_mesh(SRC)
# Landmarks are measured on a finer sampling of the surface: a low-poly sculpt
# has whole bands with no vertex in them.
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
V = [v.co.copy() for v in bm.verts]
bm.free()
log('verts', len(V), 'tris', sum(len(p.vertices) - 2 for p in SRC.polygons), 'height', HEIGHT)


# ---- 2. Landmarks --------------------------------------------------------------------
def slab(pred):
    pts = [c for c in V if pred(c)]
    return pts


def mean(pts):
    s = Vector()
    for p in pts: s += p
    return s / max(1, len(pts))


H = HEIGHT
XMAX = max(c.x for c in V)
L = {}
# Arm line: the arm's centre in slabs across x, out from the shoulder.
def arm_at(x, s):
    pts = slab(lambda c: abs(c.x - s * x) < 0.012 and c.z > 0.6 * H)
    return mean(pts) if pts else None


# Torso half width just under the armpits: the widest trunk slab below the arms.
probe = arm_at(XMAX * 0.6, 1)
arm_z = probe.z
trunk = slab(lambda c: abs(c.z - (arm_z - 0.13 * H / 1.7)) < 0.015 and abs(c.x) < XMAX * 0.45)
half_w = max(abs(c.x) for c in trunk)
tip_x = XMAX
for kk, s in (('L', 1), ('R', -1)):
    shx = half_w * 0.88
    wrist_x = tip_x - 0.105 * H
    elbow_x = shx + (wrist_x - shx) * 0.535
    sh = arm_at(shx + 0.04, s); el = arm_at(elbow_x, s); wr = arm_at(wrist_x, s)
    kn = arm_at(tip_x - 0.055 * H, s); tp = arm_at(tip_x - 0.012, s) or kn
    # Arm direction from shoulder to wrist; the shoulder joint sits on that line.
    d = (wr - sh).normalized()
    L['shoulder' + kk] = Vector((s * shx, sh.y, sh.z - d.z * 0.04 / max(0.2, abs(d.x))))
    L['elbow' + kk] = Vector((s * elbow_x, el.y, el.z))
    L['wrist' + kk] = Vector((s * wrist_x, wr.y, wr.z))
    L['knuckle' + kk] = Vector((s * (tip_x - 0.055 * H), kn.y, kn.z))
    L['tip' + kk] = Vector((s * (tip_x - 0.005), tp.y, tp.z))
    L['clav' + kk] = Vector((s * 0.03 * H / 1.7, L['shoulder' + kk].y + 0.01, L['shoulder' + kk].z + 0.005))
    L['dir' + kk] = d
# Legs: the two leg centres in slabs up the leg.
def leg_at(z, s):
    pts = slab(lambda c: abs(c.z - z) < 0.01 and s * c.x > 0.01 and abs(c.x) < XMAX * 0.3)
    return mean(pts)


for kk, s in (('L', 1), ('R', -1)):
    th = leg_at(0.46 * H, s)
    kn = leg_at(0.285 * H, s)
    an = leg_at(0.06 * H, s)
    L['hip' + kk] = Vector((th.x * 0.92, leg_at(0.5 * H, s).y, 0.525 * H))
    L['knee' + kk] = Vector((kn.x, kn.y - 0.004, 0.285 * H))
    L['ankle' + kk] = Vector((an.x, an.y + 0.01, 0.05 * H))
    ft = slab(lambda c: c.z < 0.035 * H and s * c.x > 0.01)
    ty = min(c.y for c in ft)
    L['toetip' + kk] = Vector((an.x + s * 0.008, ty + 0.01, 0.012 * H))
    L['ball' + kk] = L['ankle' + kk].lerp(L['toetip' + kk], 0.62); L['ball' + kk].z = 0.014 * H


def mid_y(z):
    pts = slab(lambda c: abs(c.z - z) < 0.012 and abs(c.x) < 0.06)
    return (min(c.y for c in pts) + max(c.y for c in pts)) / 2 if pts else 0


for name, f in (('pelvis', 0.552), ('spine', 0.605), ('spine1', 0.663), ('chest', 0.727), ('neck', 0.838), ('head', 0.86)):
    z = f * H
    L[name] = Vector((0, mid_y(z), z))
L['crown'] = Vector((0, mid_y(H - 0.03), H))
# Head box: everything above the jaw line, for the face paint.
hv = slab(lambda c: c.z > L['head'].z + 0.01 and abs(c.x) < 0.14)
HB0 = Vector((min(c.x for c in hv), min(c.y for c in hv), min(c.z for c in hv)))
HB1 = Vector((max(c.x for c in hv), max(c.y for c in hv), max(c.z for c in hv)))
# The face front: the forward-most point near the middle of the head.
face = slab(lambda c: c.z > L['head'].z + 0.02 and abs(c.x) < 0.02)
nose_tip = min(face, key=lambda c: c.y)
chin_z = L['head'].z - 0.01
HEAD_O = Vector((0, (HB0.y + HB1.y) / 2, (chin_z + H) / 2))
HEAD_R = Vector(((HB1.x - HB0.x) / 2, (HB1.y - HB0.y) / 2, (H - chin_z) / 2))
log('arm z %.3f half width %.3f nose %.3f %.3f head %s %s' % (arm_z, half_w, nose_tip.y, nose_tip.z, tuple(round(x, 3) for x in HEAD_O), tuple(round(x, 3) for x in HEAD_R)))
log('landmarks', {k2: tuple(round(x, 3) for x in v) for k2, v in L.items() if not k2.startswith('dir')})

# ---- 3. Skeleton (Mixamo names) ------------------------------------------------------
NM = dict(hips='mixamorig:Hips', spine='mixamorig:Spine', spine1='mixamorig:Spine1', chest='mixamorig:Spine2', neck='mixamorig:Neck',
          head='mixamorig:Head', top='mixamorig:HeadTop_End', clav='mixamorig:{s}Shoulder', upper='mixamorig:{s}Arm',
          fore='mixamorig:{s}ForeArm', hand='mixamorig:{s}Hand', finger='mixamorig:{s}HandMiddle1', thigh='mixamorig:{s}UpLeg',
          shin='mixamorig:{s}Leg', foot='mixamorig:{s}Foot', toe='mixamorig:{s}ToeBase', toeend='mixamorig:{s}Toe_End')
SIDE = {'L': 'Left', 'R': 'Right'}
ad = bpy.data.armatures.new('Armature')
AR = bpy.data.objects.new('Armature', ad); col.objects.link(AR)
bpy.context.view_layer.objects.active = AR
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
for kk in 'LR':
    s = SIDE[kk]; f = lambda key: NM[key].format(s=s)
    bone(f('clav'), L['clav' + kk], L['shoulder' + kk], NM['chest'])
    bone(f('upper'), L['shoulder' + kk], L['elbow' + kk], f('clav'), connect=True)
    bone(f('fore'), L['elbow' + kk], L['wrist' + kk], f('upper'), connect=True)
    bone(f('hand'), L['wrist' + kk], L['knuckle' + kk], f('fore'), connect=True)
    bone(f('finger'), L['knuckle' + kk], L['tip' + kk], f('hand'), connect=True)
    bone(f('thigh'), L['hip' + kk], L['knee' + kk], NM['hips'])
    bone(f('shin'), L['knee' + kk], L['ankle' + kk], f('thigh'), connect=True)
    bone(f('foot'), L['ankle' + kk], L['ball' + kk], f('shin'), connect=True)
    bone(f('toe'), L['ball' + kk], L['toetip' + kk], f('foot'), connect=True)
    bone(f('toeend'), L['toetip' + kk], L['toetip' + kk] + Vector((0, -0.03, 0)), f('toe'), deform=False, connect=True)
bpy.ops.object.mode_set(mode='OBJECT')

# ---- 5a. The dense paint surface -------------------------------------------------------
HI = bpy.data.objects.new('body_hi', SRC.copy()); col.objects.link(HI)
bm = bmesh.new(); bm.from_mesh(HI.data)
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
for _ in range(2):
    es = {e for f in bm.faces if f.calc_center_median().z > L['neck'].z for e in f.edges}
    bmesh.ops.subdivide_edges(bm, edges=list(es), cuts=1, use_grid_fill=True)
bm.to_mesh(HI.data); bm.free()
log('paint surface', len(HI.data.polygons))


# ---- 4. Low copy, bound by bone heat -----------------------------------------------------
def make_low(tris):
    lo = bpy.data.objects.new('body', SRC.copy()); col.objects.link(lo)
    nt = sum(len(p.vertices) - 2 for p in lo.data.polygons)
    if tris < nt:
        dec = lo.modifiers.new('Dec', 'DECIMATE'); dec.ratio = tris / nt
        if A.keep > 0:
            # Optionally spare the head, hands and feet (in practice the head is
            # then left nearly whole and the body pays for it).
            g = lo.vertex_groups.new(name='keep')
            for v in lo.data.vertices:
                p = v.co
                w = 1.0 if p.z > L['neck'].z else 0.6 if (abs(p.x) > abs(L['wristL'].x) - 0.02 or p.z < L['ankleL'].z + 0.04) else 0.0
                if w: g.add([v.index], w, 'REPLACE')
            dec.vertex_group = 'keep'; dec.invert_vertex_group = True; dec.vertex_group_factor = A.keep
        dg = bpy.context.evaluated_depsgraph_get()
        m = bpy.data.meshes.new_from_object(lo.evaluated_get(dg))
        lo.modifiers.clear(); old = lo.data; lo.data = m; bpy.data.meshes.remove(old)
        lo.vertex_groups.clear()
    bm = bmesh.new(); bm.from_mesh(lo.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    log('head tris', sum(1 for f in bm.faces if f.calc_center_median().z > L['neck'].z))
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
    log('low tris', len(lo.data.polygons), 'weighted', weighted, 'of', len(lo.data.vertices))
    if weighted >= len(lo.data.vertices) * 0.98: return lo
    bpy.data.objects.remove(lo)
    return None


LO = None
for attempt in range(6):
    LO = make_low(A.tris + attempt * 37)
    if LO: break
if not LO:
    raise SystemExit('bone-heat weighting failed')

# ---- 5b. Regions and the painted look ------------------------------------------------------
SEGS = [('torso', L['pelvis'] + Vector((0, 0, -0.08)), L['neck'])]
for kk in 'LR':
    SEGS += [('upper', L['shoulder' + kk], L['elbow' + kk]), ('fore', L['elbow' + kk], L['wrist' + kk]), ('hand', L['wrist' + kk], L['tip' + kk]),
             ('thigh', L['hip' + kk], L['knee' + kk]), ('shin', L['knee' + kk], L['ankle' + kk]), ('foot', L['ankle' + kk], L['toetip' + kk])]
SEGS += [('neck', L['neck'], L['head']), ('head', L['head'], L['crown'])]


def nearest(p):
    best = None
    for name, a, b in SEGS:
        ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared))
        d = (a + ab * t - p).length
        if name == 'torso': d *= 0.75
        if best is None or d < best[0]: best = (d, name, t)
    return best[1], best[2]


BAND = L['pelvis'].z + 0.065 * H / 1.7          # waistband
BOOT = 0.43                                      # boot top, down the shin
NECKLINE = L['neck'].z - 0.035


def region(p):
    name, t = nearest(p)
    if name == 'torso':
        v = NECKLINE - 0.05 * exp(-((p.x / 0.05) ** 2)) * (1 if p.y < L['neck'].y else 0)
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


def head_dir(p):
    """Point -> unit direction in head space (x left, y up, z forward), the head box a sphere."""
    q = p - HEAD_O
    d = Vector((q.x / HEAD_R.x, q.z / HEAD_R.z, -q.y / HEAD_R.y))
    return d.normalized() if d.length > 1e-9 else Vector((0, 0, 1))


# Eye line and mouth from the sculpt: the eyes sit about half way up the head box.
EYE_Y = 0.08
MOUTH_Y = -0.42


def face(c, p):
    d = head_dir(p)
    ux, uy, uz = d.x, d.y, d.z
    ax = abs(ux)
    blush = Vector((0.77, 0.38, 0.29))
    ck = exp(-(((ax - 0.5) / 0.22) ** 2) - (((uy + 0.15) / 0.2) ** 2)) * max(0, uz)
    c = c.lerp(blush, 0.16 * ck + 0.1 * exp(-((ax / 0.1) ** 2) - (((uy + 0.12) / 0.08) ** 2)) * max(0, uz))
    if not FEM and uy < -0.3 and uz > -0.1:
        c = c.lerp(c * 0.84, 0.3 * ease((-0.3 - uy) / 0.3))
    # Close-cropped scalp shadow above the hairline (the hair parts go on top).
    hairline = 0.5 if uz > 0.3 else (-0.05 if uz < -0.2 else 0.5 - (0.3 - uz) * 1.05)
    if uy > hairline and not (ax > 0.8 and uy < 0.25):
        c = c.lerp(HAIRC, 0.5 * ease((uy - hairline) / 0.08))
    for s in (-1, 1):
        e = Vector((s * 0.34, EYE_Y, 0.93)).normalized()
        lat = (ux - e.x) / 0.15; ver = (uy - e.y) / 0.07
        q = lat * lat + ver * ver
        if q < 1.5: c = c.lerp(c * 0.76, ease((1.5 - q) / 0.5) * 0.55)
        if q < 1:
            c = c.lerp(Vector((0.88, 0.85, 0.8)), ease((1 - q) / 0.25))
            iris = ((ux - e.x * 0.98) / 0.065) ** 2 + ((uy - e.y) / 0.068) ** 2
            if iris < 1:
                irc = Vector((0.27, 0.2, 0.12)) if not FEM else Vector((0.22, 0.28, 0.2))
                c = c.lerp(irc, ease((1 - iris) / 0.3))
                if iris < 0.2: c = c.lerp(Vector((0.03, 0.02, 0.02)), ease((0.2 - iris) / 0.08))
            if ver > 0.45: c = c.lerp(Vector((0.08, 0.05, 0.04)), ease((ver - 0.45) / 0.3) * 0.9)
        bx = (s * ux - 0.1) / 0.4
        if 0 <= bx <= 1:
            by = EYE_Y + 0.2 + (0.03 if FEM else 0.01) * sin(bx * pi) - 0.02 * bx
            th = (0.022 if FEM else 0.032) * (1 - 0.4 * bx)
            if abs(uy - by) < th: c = c.lerp(HAIRC * 1.1, 0.85 * ease((th - abs(uy - by)) / (th * 0.6)))
    lx, ly = ux / 0.17, (uy - MOUTH_Y) / 0.055
    if lx * lx + ly * ly < 1 and uz > 0.55:
        lip = c.lerp(Vector((0.55, 0.24, 0.2)), 0.45 if FEM else 0.3)
        c = c.lerp(lip, ease((1 - lx * lx - ly * ly) / 0.4))
        if abs(uy - MOUTH_Y) < 0.009: c = c * 0.55
    return c


def paint(p):
    slot, part = region(p)
    c = CLOTH[slot].copy()
    nz = noise.noise(p * 40) * 0.5 + noise.noise(p * 120) * 0.25
    if slot == 0:
        c *= 1 + 0.05 * nz
        if part in ('head', 'neck'):
            c = face(c, p)
    elif slot == 1:
        c *= 1 + 0.06 * nz + 0.08 * noise.noise(Vector((p.x * 6, p.y * 6, p.z * 18)))
        if abs(p.z - BAND - 0.012) < 0.01: c *= 0.82
    elif slot == 2:
        c *= 1 + 0.07 * nz
        if BAND - 0.035 < p.z < BAND + 0.012 and part == 'torso':
            c = Vector((0.2, 0.13, 0.08)) * (1 + 0.1 * nz)
            if abs(p.x) < 0.022 and p.y < L['pelvis'].y: c = Vector((0.62, 0.5, 0.3))
    else:
        c *= 1 + 0.1 * nz
        boot_top = L['kneeL'].z - BOOT * (L['kneeL'].z - L['ankleL'].z)
        if part == 'shin' and p.z > boot_top - 0.035: c = c * 1.25
        if p.z < 0.025: c = Vector((0.1, 0.07, 0.05))
    return Vector([max(0, min(1, x)) for x in c])


hm = HI.data
ca = hm.color_attributes.new('paint', 'BYTE_COLOR', 'POINT')
cols = []
for v in hm.vertices:
    c = paint(v.co)
    cols.extend((c.x, c.y, c.z, 1))
ca.data.foreach_set('color_srgb', cols)
log('painted')

# ---- 6. Tint mask ------------------------------------------------------------------------
lm = LO.data
mask = lm.color_attributes.new('Color', 'BYTE_COLOR', 'POINT')
mv = []
for v in lm.vertices:
    s, _ = region(v.co)
    mv.extend([1.0 if s == i else 0.0 for i in range(4)])
mask.data.foreach_set('color', mv)

# ---- 5c. UVs and bake ----------------------------------------------------------------------
bpy.context.view_layer.objects.active = LO
for o in bpy.context.view_layer.objects: o.select_set(False)
LO.select_set(True)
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

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
img = bpy.data.images.new('albedo', A.tex, A.tex)
ao = bpy.data.images.new('ao', A.tex, A.tex)
mat_hi = bpy.data.materials.new('paint'); mat_hi.use_nodes = True
nt = mat_hi.node_tree; nt.nodes.clear()
attr = nt.nodes.new('ShaderNodeVertexColor'); attr.layer_name = 'paint'
em = nt.nodes.new('ShaderNodeEmission'); out = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(attr.outputs['Color'], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
HI.data.materials.append(mat_hi)
mat = bpy.data.materials.new('body'); mat.use_nodes = True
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
    bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.015, max_ray_distance=0.04, margin=6)


scene.cycles.samples = 1
bake('EMIT', img)
scene.cycles.samples = 48
bake('AO', ao)
n = A.tex * A.tex * 4
pa = array.array('f', [0.0]) * n; pb = array.array('f', [0.0]) * n
img.pixels.foreach_get(pa); ao.pixels.foreach_get(pb)
for i in range(0, n, 4):
    kao = 0.5 + 0.5 * pb[i]
    pa[i] *= kao; pa[i + 1] *= kao; pa[i + 2] *= kao
img.pixels.foreach_set(pa)
img.pack()
tex.image = img
bpy.data.objects.remove(HI)
log('baked')

os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(A.out), export_format='GLB', export_yup=True, export_animations=False,
                          export_vertex_color='ACTIVE', export_image_format='JPEG', export_image_quality=90,
                          export_skins=True, use_selection=False)
log('exported', A.out, os.path.getsize(A.out))
if A.render:
    os.makedirs(A.render, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.abspath(A.render), 'hero_' + ('f' if FEM else 'm') + '.blend'))
