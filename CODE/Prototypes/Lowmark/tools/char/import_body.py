# Character pipeline: turn a rigged humanoid GLB (a Tripo3D body, a stand-in
# from standin.py, any auto-rig) into a Caelmor body at kit/chars/<name>.glb.
#
#   blender -b --factory-startup -P tools/char/import_body.py -- <source.glb> --name male --sex m
#       [--height 1.705] [--map map.json] [--mask auto|vertex|<mask.png>] [--clips auto|shared|source]
#       [--parts all|none|id,id] [--tex 1024] [--compress meshopt|none] [--out kit/chars/male.glb]
#       [--take idle=idle:loop,walk=walk,run=run,chop=chop:24-120:impact=52,hit=hit_to_body_01,fall=fall:root]
#
# --take picks source clips by action name: an optional source frame range, `loop`
# (find the best seamless loop of 3 to 6 s inside it), `root` (keep the root
# motion, as for a death fall), `impact=F` (the source frame of the blow, for
# strikes). Without --take, clips are picked by keyword (idle, walk, run, attack).
#
# Steps (FRAMEWORK.md, "Character pipeline"):
#  1. import; join the skinned meshes; record any source clips in armature space
#  2. map the skeleton onto the Caelmor rig names (rig.py); other bones stay as x_<name>
#  3. normalise: face -Y in Blender (+Z in three.js), crown at the Caelmor figure
#     height (kit/figure.js), feet at 0, hips over the origin
#  4. re-roll every bone to the rig's frame convention (Y along the bone, Z forward)
#  5. add the sockets (socket_head, socket_hand_R, socket_hand_L, socket_back, socket_hips)
#  6. one material, one painted texture; the tint mask in COLOR_0 (RGBA = skin,
#     top, legs, feet); the mean texture colour under each slot goes in the extras
#  7. clips: the source's idle/walk/run/attack where present (re-keyed onto the
#     new rest), the shared set (clips.py) for the rest
#  8. fitted parts (parts.py): hair styles and hood on socket_head, cape and jerkin
#     skinned to the same skeleton
#  9. export GLB (meshopt-compressed when available, decoded by the vendored
#     three/examples/jsm/libs/meshopt_decoder.module.js)
import bpy, bmesh, sys, os, json, math, argparse, array, re
from mathutils import Vector, Matrix, Quaternion

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig, clips  # noqa: E402

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ap = argparse.ArgumentParser()
ap.add_argument('src')
ap.add_argument('--name', required=True)
ap.add_argument('--sex', default='m')
ap.add_argument('--height', type=float, default=0)
ap.add_argument('--map', default='')
ap.add_argument('--mask', default='auto')
ap.add_argument('--clips', default='auto')
ap.add_argument('--parts', default='all')
ap.add_argument('--tex', type=int, default=1024)
ap.add_argument('--compress', default='meshopt')
ap.add_argument('--out', default='')
ap.add_argument('--keep', default='', help='also save the processed .blend here')
ap.add_argument('--take', default='', help='source clips to keep: kind=action[:f0-f1][:loop][:root][:impact=F], comma separated')
A = ap.parse_args(argv)
FEM = A.sex.startswith('f')
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.abspath(A.out or os.path.join(ROOT, 'kit', 'chars', A.name + '.glb'))
# Crown heights of the Caelmor figure (kit/figure.js human(): body at 0.882,
# head at +0.545, skull top HC + RY = 0.278 above it; the female figure is
# scaled 0.975).
HEIGHT = A.height or (1.663 if FEM else 1.705)
log = lambda *a: print('[import_body]', *a)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.abspath(A.src), disable_bone_shape=True, guess_original_bind_pose=True)
arms = [o for o in scene.objects if o.type == 'ARMATURE']
if len(arms) != 1:
    raise SystemExit('expected one armature, found %d' % len(arms))
ARM = arms[0]
meshes = [o for o in scene.objects if o.type == 'MESH' and any(m.type == 'ARMATURE' and m.object == ARM for m in o.modifiers)]
if not meshes:
    raise SystemExit('no mesh skinned to the armature')


def select(objs, active=None):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[0]


# ---- 1. Join and record source clips ---------------------------------------------
if len(meshes) > 1:
    select(meshes, meshes[0]); bpy.ops.object.join()
BODY = meshes[0]
BODY.name = 'body'
BODY.data.name = 'body'
for o in list(scene.objects):
    if o.type == 'MESH' and o is not BODY:
        bpy.data.objects.remove(o)

src_clips = {}
ad = ARM.animation_data
acts = []
if ad:
    acts = [s.action for t in ad.nla_tracks for s in t.strips if s.action]
    if ad.action and ad.action not in acts: acts.append(ad.action)
acts += [a for a in bpy.data.actions if a not in acts and a.users and a.name.lower().find(ARM.name.lower()) >= 0]
KEYS = {'idle': ('idle', 'stand', 'breath'), 'walk': ('walk',), 'run': ('run', 'jog', 'sprint'),
        'attack': ('attack', 'chop', 'slash', 'swing', 'strike', 'punch'), 'hit': ('hit', 'hurt', 'damage', 'react')}
TAKES = {}
for spec in [x for x in A.take.split(',') if x.strip()]:
    kind, rest = spec.split('=', 1)
    bits = rest.split(':')
    t = {'action': bits[0], 'range': None, 'loop': False, 'root': False, 'impact': None}
    for b in bits[1:]:
        if re.match(r'^\d+-\d+$', b): t['range'] = tuple(int(x) for x in b.split('-'))
        elif b == 'loop': t['loop'] = True
        elif b == 'root': t['root'] = True
        elif b.startswith('impact='): t['impact'] = float(b[7:])
    TAKES[kind.strip()] = t
SRC_FPS = scene.render.fps / scene.render.fps_base
if A.clips != 'shared' and acts:
    ad = ARM.animation_data
    for t in ad.nla_tracks: t.mute = True
    by_name = {a.name: a for a in bpy.data.actions}
    plan = []
    if TAKES:
        for kind, t in TAKES.items():
            if t['action'] not in by_name: raise SystemExit('--take: no source action %r (have %s)' % (t['action'], sorted(by_name)))
            plan.append((kind, by_name[t['action']], t))
    else:
        for act in acts:
            low = act.name.lower()
            kind = next((k for k, words in KEYS.items() if any(w in low for w in words)), None)
            if kind and kind not in [p[0] for p in plan]: plan.append((kind, act, {'range': None, 'loop': False, 'root': False, 'impact': None}))
    for kind, act, t in plan:
        ad.action = act
        if hasattr(ad, 'action_slot') and getattr(act, 'slots', None): ad.action_slot = act.slots[0]
        f0, f1 = t['range'] or [int(round(x)) for x in act.frame_range]
        frames = []
        for f in range(f0, f1 + 1):
            scene.frame_set(f)
            frames.append({pb.name: pb.matrix.copy() for pb in ARM.pose.bones})
        src_clips[kind] = {'frames': frames, 'fps': SRC_FPS, 'from': '%s[%d-%d]' % (act.name, f0, f1), 'take': t, 'f0': f0}
        log('source clip', act.name, '->', kind, len(frames), 'frames')
    ad.action = None
if ARM.animation_data:
    for t in list(ARM.animation_data.nla_tracks): ARM.animation_data.nla_tracks.remove(t)
    ARM.animation_data.action = None
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
for pb in ARM.pose.bones:
    pb.matrix_basis = Matrix.Identity(4)

# ---- 2. Map the skeleton ------------------------------------------------------------
override = json.load(open(A.map)) if A.map else None
tree = {b.name: (b.parent.name if b.parent else None) for b in ARM.data.bones}
mapping = rig.map_skeleton(tree, override)
log('mapping', json.dumps(mapping))
rest_old = {b.name: b.matrix_local.copy() for b in ARM.data.bones}
rename = {}
for b in ARM.data.bones:
    rename[b.name] = mapping.get(b.name) or ('x_' + re.sub(r'[^A-Za-z0-9_]+', '_', re.sub(r'^mixamorig\d*[:_]', '', b.name)))
for old, new in rename.items():
    ARM.data.bones[old].name = new           # vertex groups follow the bone names
src_clips = {k: dict(v, frames=[{rename[n]: m for n, m in f.items()} for f in v['frames']]) for k, v in src_clips.items()}
rest_old = {rename[n]: m for n, m in rest_old.items()}
B = ARM.data.bones

# ---- 3. Normalise ---------------------------------------------------------------------
Wa, Wm = ARM.matrix_world.copy(), BODY.matrix_world.copy()
pts = [Wm @ v.co for v in BODY.data.vertices]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
jw = lambda n: Wa @ B[n].head_local
up = jw('head') - jw('hips')
if up.z <= 0 or abs(up.z) < 0.5 * up.length:
    raise SystemExit('the body is not upright after import (head not above the hips): check the source up axis')
left = jw('upperarm_L') - jw('upperarm_R'); left.z = 0
fwd = left.normalized().cross(Vector((0, 0, 1)))
ang = -math.atan2(fwd.x, -fwd.y)          # rotate fwd onto -Y
R = Matrix.Rotation(ang, 4, 'Z')
s = HEIGHT / (hi.z - lo.z)
N = Matrix.Scale(s, 4) @ R
hp = N @ jw('hips')
N = Matrix.Translation((-hp.x, -hp.y, -s * lo.z)) @ N      # R turns about Z, so the lowest point stays lowest
BODY.parent = None
BODY.data.transform(N @ Wm)
ARM.data.transform(N @ Wa)
BODY.matrix_world = Matrix.Identity(4); ARM.matrix_world = Matrix.Identity(4)
BODY.parent = ARM; BODY.matrix_parent_inverse = Matrix.Identity(4)
NW = N @ Wa
for k, v in src_clips.items():
    v['frames'] = [{n: NW @ m for n, m in f.items()} for f in v['frames']]
rest_old = {n: NW @ m for n, m in rest_old.items()}
pts = [v.co.copy() for v in BODY.data.vertices]
lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
log('normalised: height %.3f (scale %.4f, turn %.1f deg), feet %.3f' % (hi.z - lo.z, s, math.degrees(ang), lo.z))

# ---- 4. Re-roll to the frame convention, 5. sockets ------------------------------------
select([ARM], ARM)
bpy.ops.object.mode_set(mode='EDIT')
E = ARM.data.edit_bones
has = lambda n: n in E
first = lambda *ns: next((E[n] for n in ns if n in E), None)
crown = Vector((E['head'].head.x, E['head'].head.y, hi.z))


def tail_for(n):
    e = E[n]
    if n == 'hips': return first('spine', 'chest').head
    if n == 'spine': return E['chest'].head
    if n == 'chest': return first('neck', 'head').head
    if n == 'neck': return E['head'].head
    if n == 'head': return crown
    side = rig.side_of(n)
    nxt = {'shoulder': 'upperarm', 'upperarm': 'forearm', 'forearm': 'hand', 'thigh': 'shin', 'shin': 'foot', 'foot': 'toe'}
    part = n[:-2]
    if part in nxt and has(nxt[part] + '_' + side):
        return E[nxt[part] + '_' + side].head
    if part == 'hand':
        kids = [c.head for c in e.children if not c.name.startswith('socket')]
        d = (e.head - E['forearm_' + side].head).normalized()
        if kids:
            c = sum(kids, Vector()) / len(kids)
            if (c - e.head).normalized().dot(d) > 0.5: return e.head + (c - e.head) * 1.6
        return e.head + d * 0.085
    if part == 'foot':
        return Vector((e.head.x, e.head.y - 0.12, 0.02))
    if part == 'toe':
        return e.head + Vector((0, -0.06, 0))
    return e.tail


for n in rig.NAMES:
    if not has(n): continue
    e = E[n]; e.use_connect = False
for n in rig.NAMES:
    if not has(n): continue
    e = E[n]
    t = tail_for(n)
    if (t - e.head).length < 0.01: t = e.head + (e.tail - e.head).normalized() * 0.05
    e.tail = t
    e.align_roll(rig.frame_ref(n, (e.tail - e.head).normalized()))
for e in E:
    if e.name not in rig.NAMES:
        e.use_connect = False
        e.align_roll(rig.frame_ref(e.name, (e.tail - e.head).normalized()))
# Sockets.
back_y = max((p.y for p in pts if abs(p.x) < 0.05 and abs(p.z - E['chest'].head.z - 0.06) < 0.04), default=0.12)


def socket(name, parent, head, tail):
    b = E.new(name); b.head = head; b.tail = tail; b.parent = E[parent]; b.use_deform = False
    b.align_roll(rig.FWD if abs((tail - head).normalized().z) > 0.7 else rig.UP)


hd = E['head']
socket('socket_head', 'head', hd.head.lerp(crown, 0.45), hd.head.lerp(crown, 0.45) + Vector((0, 0, 0.1)))
for sd in 'LR':
    h = E['hand_' + sd]
    g = h.head.lerp(h.tail, 0.52)
    socket('socket_hand_' + sd, 'hand_' + sd, g, g + (h.tail - h.head).normalized() * 0.06)
cz = E['chest'].head.z + 0.06
socket('socket_back', 'chest', Vector((0, back_y + 0.02, cz)), Vector((0, back_y + 0.02, cz + 0.1)))
socket('socket_hips', 'hips', E['hips'].head.copy(), E['hips'].head + Vector((0, 0, 0.1)))
bpy.ops.object.mode_set(mode='OBJECT')
B = ARM.data.bones
rest_new = {b.name: b.matrix_local.copy() for b in B}

# ---- 6. Material, texture and tint mask ------------------------------------------------
me = BODY.data
mats = [m for m in me.materials if m]


def base_image(m):
    if not m or not m.node_tree: return None
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            stack = [n.inputs['Base Color']]
            while stack:
                sock = stack.pop()
                for l in sock.links:
                    f = l.from_node
                    if f.type == 'TEX_IMAGE' and f.image: return f.image
                    stack.extend(i for i in f.inputs if i.is_linked)
    return None


SLOT_WORDS = {1: ('top', 'shirt', 'tunic', 'torso', 'cloth', 'vest', 'jacket'), 2: ('leg', 'pant', 'trouser', 'breech'), 3: ('foot', 'feet', 'boot', 'shoe')}
poly_slot = []
for p in me.polygons:
    nm = (me.materials[p.material_index].name.lower() if me.materials and me.materials[p.material_index] else '')
    poly_slot.append(next((k for k, w in SLOT_WORDS.items() if any(x in nm for x in w)), 0))
images = {base_image(m) for m in mats} - {None}


def normal_image(m):
    if not m or not m.node_tree: return None
    for n in m.node_tree.nodes:
        if n.type == 'NORMAL_MAP':
            for l in n.inputs['Color'].links:
                if l.from_node.type == 'TEX_IMAGE' and l.from_node.image: return l.from_node.image
    return None


nimg = normal_image(mats[0]) if len(mats) == 1 else None
if len(mats) > 1 or len(images) > 1:
    # Several materials: one new UV layout and one baked texture.
    log('baking %d materials into one texture' % len(mats))
    uv_new = me.uv_layers.new(name='bake')
    me.uv_layers.active = uv_new
    select([BODY], BODY)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004)
    bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new('albedo', A.tex, A.tex)
    for m in mats:
        nd = m.node_tree.nodes.new('ShaderNodeTexImage'); nd.image = img; m.node_tree.nodes.active = nd
    scene.render.engine = 'CYCLES'; scene.cycles.samples = 1
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'COLOR'}, margin=6)
    for l in list(me.uv_layers):
        if l != uv_new: me.uv_layers.remove(l)
    img.pack()
else:
    img = next(iter(images), None)
    if img is None:
        img = bpy.data.images.new('albedo', 64, 64); img.pixels.foreach_set([0.8] * (64 * 64 * 4)); img.pack()
def fresh(im, size, data=False):
    """A new image of the scaled pixels (the exporter would otherwise write the
    source file's original bytes)."""
    if max(im.size) <= size: return im
    im.scale(size, size)
    px = array.array('f', [0.0]) * (size * size * 4); im.pixels.foreach_get(px)
    out = bpy.data.images.new(im.name + '_s', size, size, alpha=False, float_buffer=False, is_data=data)
    if data: out.colorspace_settings.name = 'Non-Color'
    out.pixels.foreach_set(px); out.pack()
    return out


img = fresh(img, A.tex)
img.name = A.name + '_albedo'
mat = bpy.data.materials.new('caelmor_body')
mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
tn = mat.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = img
mat.node_tree.links.new(tn.outputs['Color'], bsdf.inputs['Base Color'])
if nimg:
    # The source's normal map is kept (same UVs, one size down to --tex).
    nimg = fresh(nimg, A.tex, data=True)
    nimg.name = A.name + '_normal'; nimg.colorspace_settings.name = 'Non-Color'
    nt = mat.node_tree.nodes.new('ShaderNodeTexImage'); nt.image = nimg
    nm = mat.node_tree.nodes.new('ShaderNodeNormalMap')
    mat.node_tree.links.new(nt.outputs['Color'], nm.inputs['Color'])
    mat.node_tree.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
bsdf.inputs['Roughness'].default_value = 0.85
bsdf.inputs['Metallic'].default_value = 0.0

def auto_mask():
    """Tint regions from the bones and the painted colours: each vertex's
    strongest bone allows some slots (head and hands skin; arms skin or top;
    trunk top or skin; hips top or legs; thighs legs or top; shins legs or feet;
    feet feet). Reference colours are sampled where the slot is unambiguous
    (face, chest, thighs above the knee, feet) and each vertex takes the
    allowed slot nearest its texel colour. Texels far from every allowed slot
    (belts, buckles, eyes, painted hair) stay untinted (all zero)."""
    W, H = img.size
    px = array.array('f', [0.0]) * (W * H * 4); img.pixels.foreach_get(px)
    uvl = me.uv_layers.active.data
    col = [[0.0, 0.0, 0.0, 0] for _ in range(nv)]
    for l in me.loops:
        u, v = uvl[l.index].uv
        x = min(W - 1, max(0, int(u * W))); y = min(H - 1, max(0, int(v * H))); o = (y * W + x) * 4
        c = col[l.vertex_index]; c[0] += px[o]; c[1] += px[o + 1]; c[2] += px[o + 2]; c[3] += 1
    col = [Vector((c[0], c[1], c[2])) / max(1, c[3]) for c in col]
    gi = {g.index: g.name for g in BODY.vertex_groups}
    def region(vtx):
        best = max(vtx.groups, key=lambda g: g.weight, default=None)
        n = gi.get(best.group, '') if best else ''
        if n in ('head', 'neck') or n.startswith('x_Head'): return 'head'
        if n.startswith('hand') or 'Hand' in n: return 'hand'
        if n.startswith(('upperarm', 'forearm', 'shoulder')): return 'arm'
        if n in ('spine', 'chest'): return 'trunk'
        if n == 'hips': return 'hips'
        if n.startswith('thigh'): return 'thigh'
        if n.startswith('shin'): return 'shin'
        if n.startswith(('foot', 'toe')) or 'Toe' in n: return 'foot'
        return 'trunk'
    reg = [region(v) for v in me.vertices]
    knee = sum(B['shin_L'].head_local.z for _ in [0]) if 'shin_L' in B else 0.5
    def ref(sel):
        cs = sorted((col[i] for i in range(nv) if sel(i)), key=lambda c: c.length)
        return cs[len(cs) // 2] if cs else None
    head_z = B['head'].head_local.z
    R = {0: ref(lambda i: reg[i] == 'head' and me.vertices[i].co.z > head_z + 0.03 and me.vertices[i].co.y < -0.03),
         1: ref(lambda i: reg[i] == 'trunk' and me.vertices[i].co.y < 0),
         2: ref(lambda i: reg[i] == 'thigh' and knee + 0.05 < me.vertices[i].co.z < knee + 0.15),
         3: ref(lambda i: reg[i] == 'foot')}
    log('auto mask references', {k: [round(x, 3) for x in v] if v else None for k, v in R.items()})
    allow = {'head': (0,), 'hand': (0,), 'arm': (0, 1), 'trunk': (1, 0), 'hips': (1, 2), 'thigh': (2, 1), 'shin': (2, 3), 'foot': (3, 2)}
    out = []
    for i in range(nv):
        m4 = [0.0, 0.0, 0.0, 0.0]
        opts = [k for k in allow[reg[i]] if R[k] is not None]
        if opts:
            k = min(opts, key=lambda k: (col[i] - R[k]).length)
            if (col[i] - R[k]).length < 0.22 or reg[i] == 'hand': m4[k] = 1.0
        out.append(m4)
    # Soften seams: average with neighbours once.
    nb = [[] for _ in range(nv)]
    for e in me.edges:
        a, b = e.vertices; nb[a].append(b); nb[b].append(a)
    soft = []
    for i in range(nv):
        acc = list(out[i]); n = 1
        for j in nb[i]:
            for k in range(4): acc[k] += out[j][k]
            n += 1
        soft.append([x / n for x in acc] if any(out[i]) else out[i])
    return soft


# Mask per vertex: RGBA = skin, top, legs, feet (all zero: untinted).
nv = len(me.vertices)
mask = [[0.0, 0.0, 0.0, 0.0] for _ in range(nv)]
srcmask = None
if A.mask == 'vertex':
    srcmask = next((c for c in me.color_attributes), None)
    if not srcmask: raise SystemExit('--mask vertex: the source has no vertex colours')
    vals = [0.0] * (len(srcmask.data) * 4); srcmask.data.foreach_get('color', vals)
    if srcmask.domain == 'POINT':
        for i in range(nv): mask[i] = vals[i * 4:i * 4 + 4]
    else:
        for l in me.loops: mask[l.vertex_index] = vals[l.index * 4:l.index * 4 + 4]
elif A.mask not in ('auto', 'none'):
    mi = bpy.data.images.load(os.path.abspath(A.mask)); W, H = mi.size
    px = array.array('f', [0.0]) * (W * H * 4); mi.pixels.foreach_get(px)
    uvl = me.uv_layers.active.data
    for l in me.loops:
        u, v = uvl[l.index].uv
        x = min(W - 1, max(0, int(u * W))); y = min(H - 1, max(0, int(v * H))); o = (y * W + x) * 4
        mask[l.vertex_index] = list(px[o:o + 4])
elif any(poly_slot) or A.mask == 'none':
    for p, sl in zip(me.polygons, poly_slot):
        for vi in p.vertices: mask[vi][sl] = 1.0
else:
    mask = auto_mask()
for c in list(me.color_attributes): me.color_attributes.remove(c)
tint = me.color_attributes.new('tint', 'BYTE_COLOR', 'POINT')
flat = []
for m4 in mask:
    flat.extend([min(1.0, x) for x in m4])
tint.data.foreach_set('color', flat)
me.color_attributes.active_color = tint
me.materials.clear(); me.materials.append(mat)

# Mean texture colour under each slot (linear), so the runtime can retint any
# painted texture: colour = texel * tint / base.
W, H = img.size
px = array.array('f', [0.0]) * (W * H * 4); img.pixels.foreach_get(px)
lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
uvl = me.uv_layers.active.data
acc = [[0.0, 0.0, 0.0, 0.0] for _ in range(4)]
for l in me.loops:
    u, v = uvl[l.index].uv
    x = min(W - 1, max(0, int(u * W))); y = min(H - 1, max(0, int(v * H))); o = (y * W + x) * 4
    c = [lin(px[o]), lin(px[o + 1]), lin(px[o + 2])] if img.colorspace_settings.name == 'sRGB' else list(px[o:o + 3])
    w = flat[l.vertex_index * 4:l.vertex_index * 4 + 4]
    for k in range(4):
        if w[k] > 0:
            for j in range(3): acc[k][j] += c[j] * w[k]
            acc[k][3] += w[k]
tint_base = {rig.TINTS[k]: [round(acc[k][j] / acc[k][3], 4) for j in range(3)] if acc[k][3] else [1, 1, 1] for k in range(4)}
log('tint base', tint_base)

# ---- 7. Clips -----------------------------------------------------------------------------
meta = {}
# Source clips keep their own frame rate (24 for Tripo); the shared clips are
# authored at the same rate so every clip samples alike.
if src_clips and A.clips != 'shared':
    clips.FPS = int(round(SRC_FPS))
want = ['idle', 'walk', 'run', 'attack', 'hit', 'guard']
ARM.animation_data_create()
scene.render.fps = clips.FPS; scene.render.fps_base = 1


def best_loop(frames, fps, lo=3.0, hi=6.0):
    """The seamless loop inside a long clip: the pair of frames, lo to hi seconds
    apart, whose poses (main bones, armature space) differ least."""
    names = [n for n in rig.NAMES if n in frames[0]]
    def diff(a, b):
        d = 0.0
        for n in names:
            d += a[n].to_quaternion().rotation_difference(b[n].to_quaternion()).angle
        d += 4 * (a['hips'].translation - b['hips'].translation).length
        return d
    best = (1e9, 0, len(frames) - 1)
    n = len(frames)
    for i in range(0, n, 2):
        for j in range(i + int(lo * fps), min(n, i + int(hi * fps) + 1), 2):
            d = diff(frames[i], frames[j])
            if d < best[0]: best = (d, i, j)
    return best


def rekey(kind, data):
    """Re-key a recorded source clip onto the new rest frames (root motion removed
    unless the take keeps it)."""
    act = bpy.data.actions.new(kind); ARM.animation_data.action = act
    frames = data['frames']
    take = data.get('take') or {}
    if take.get('loop'):
        d, i, j = best_loop(frames, data['fps'])
        log('loop', kind, 'frames %d-%d of the take (pose gap %.3f)' % (i + data.get('f0', 0), j + data.get('f0', 0), d))
        frames = frames[i:j + 1]
        data['from'] += ' loop %d-%d' % (i + data.get('f0', 0), j + data.get('f0', 0))
    root = next(b for b in B if b.parent is None and b.name in rest_old)
    p0, p1 = frames[0][root.name].translation, frames[-1][root.name].translation
    drift = p1 - p0; drift.z = 0
    if take.get('root'): drift = Vector((0, 0, 0))
    base = p0 - rest_old[root.name].translation; base.z = 0      # a clip that starts away from the origin
    order = clips._order(B)
    step = clips.FPS / data['fps']
    for i, f in enumerate(frames):
        k = i / max(1, len(frames) - 1)
        posed = {}
        for b in order:
            if b.name in f and b.name in rest_old:
                Aold = f[b.name]
                D = Aold @ rest_old[b.name].inverted()
                Am = Matrix.Translation(-drift * k - base) @ D @ rest_new[b.name]      # in place: no root motion
            else:
                pr = b.parent
                Am = posed[pr.name] @ rest_new[pr.name].inverted() @ rest_new[b.name] if pr else rest_new[b.name]
            posed[b.name] = Am
            if b.name.startswith('socket') or b.name not in f: continue
            Bm = (rest_new[b.parent.name].inverted() @ rest_new[b.name]).inverted() @ posed[b.parent.name].inverted() @ Am if b.parent else rest_new[b.name].inverted() @ Am
            pb = ARM.pose.bones[b.name]; pb.rotation_mode = 'QUATERNION'
            loc, rot, _ = Bm.decompose()
            if pb.rotation_quaternion.dot(rot) < 0: rot.negate()
            pb.rotation_quaternion = rot; pb.keyframe_insert('rotation_quaternion', frame=i * step)
            if b.parent is None or loc.length > 0.002:
                pb.location = loc; pb.keyframe_insert('location', frame=i * step)
    clips.push(ARM, act, kind)
    dur = (len(frames) - 1) / data['fps']
    out = {'loop': kind in ('idle', 'walk', 'run', 'chop'), 'duration': dur, 'from': data['from']}
    if take.get('impact') is not None:
        out['impact'] = (take['impact'] - data.get('f0', 0)) / max(1, len(frames) - 1)
    if kind in ('walk', 'run') and drift.length > 0.1:
        # Root motion: one cycle covers the drift.
        out['stride'] = drift.length
        out['speed'] = drift.length / dur
    elif kind in ('walk', 'run'):
        # Stride: the planted foot's backward speed times the cycle time.
        speeds = []
        for i in range(1, len(frames)):
            fl = min(('foot_L', 'foot_R'), key=lambda n: frames[i][n].translation.z)
            dy = frames[i][fl].translation.y - frames[i - 1][fl].translation.y
            speeds.append(dy * data['fps'] * s)
        speeds.sort()
        u = speeds[len(speeds) // 2] if speeds else 1
        out['stride'] = abs(u) * dur
        out['speed'] = abs(u)
    if kind == 'hit': out['additive'] = True
    return out


if A.clips != 'shared':
    for kind, data in src_clips.items():
        meta[kind] = rekey(kind, data)
        log('kept source clip', kind, meta[kind])
missing = [k for k in want if k not in meta]
if src_clips and A.clips != 'shared':
    # With a source rig's own motion, fill only what play needs: the runtime
    # uses the chop for strikes and idle for guard.
    if 'chop' in meta and 'attack' in missing: missing.remove('attack')
    if 'guard' in missing: missing.remove('guard')
if A.clips == 'source' and missing:
    log('source lacks', missing, '- using the shared clips for them')
meta.update(clips.bake(ARM, missing))


def grip(side='R', curl=1.35):
    """A closed fist on one hand's finger bones (one-frame action 'grip_<side>'),
    played over every clip while an item is held. Each finger joint turns about
    the axis across the palm so its tip moves toward the palm (palms face down
    in the T- or A-pose bind)."""
    hand = B.get('hand_' + side)
    if not hand: return None
    fingers = [b for b in hand.children_recursive if b.name.startswith('x_') and 'Hand' in b.name and not b.name.endswith('4')]
    if not fingers: return None
    d = (hand.tail_local - hand.head_local).normalized()
    heads = {b.name: b.head_local for b in fingers}
    idx = next((heads[n] for n in heads if 'Index1' in n), None); pky = next((heads[n] for n in heads if 'Pinky1' in n), None)
    if idx is None or pky is None: return None
    across = (pky - idx).normalized()
    palm = across.cross(d).normalized()
    if palm.z > 0: palm = -palm
    act = bpy.data.actions.new('grip_' + side); ARM.animation_data.action = act
    for b in fingers:
        bd = (b.tail_local - b.head_local).normalized()
        thumb = 'Thumb' in b.name
        ax = bd.cross(palm).normalized()
        ang = curl * (0.45 if thumb else 1.0) * (0.8 if b.name.endswith('1') else 1.0)
        local_ax = b.matrix_local.to_3x3().inverted() @ ax
        pb = ARM.pose.bones[b.name]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Quaternion(local_ax, ang)
        for f in (0, 1): pb.keyframe_insert('rotation_quaternion', frame=f)
    clips.push(ARM, act, 'grip_' + side)
    for b in fingers: ARM.pose.bones[b.name].rotation_quaternion = Quaternion()
    return {'loop': True, 'duration': 1 / clips.FPS, 'pose': True}


g = grip('R')
if g: meta['grip_R'] = g


def contact_left(name, dur):
    """Fraction of a locomotion cycle where the left foot touches down."""
    act = bpy.data.actions.get(name)
    if not act: return 0.0
    ad = ARM.animation_data
    tr = next((t for t in ad.nla_tracks if any(st.action == act for st in t.strips)), None)
    for t in ad.nla_tracks: t.mute = t is not tr
    n = max(2, int(round(dur * clips.FPS)))
    zs = []
    for i in range(n):
        scene.frame_set(i)
        zs.append((ARM.matrix_world @ ARM.pose.bones['foot_L'].head).z)
    for t in ad.nla_tracks: t.mute = False
    lo = min(zs); down = [z < lo + 0.015 for z in zs]
    for i in range(n):
        if down[i] and not down[i - 1]: return i / n
    return 0.0


ARM.animation_data.action = None
for k in ('walk', 'run'):
    if k in meta: meta[k]['contactL'] = round(contact_left(k, meta[k]['duration']), 4)
log('clips', {k: round(v['duration'], 3) for k, v in meta.items()})

# ---- 8. Parts --------------------------------------------------------------------------------
parts_meta = {}
if A.parts != 'none':
    import parts
    ids = None if A.parts == 'all' else A.parts.split(',')
    parts_meta = parts.build(BODY, ARM, ids, FEM)
    log('parts', list(parts_meta))

# ---- 9. Extras and export ----------------------------------------------------------------
M = clips.measure(ARM)
extras = {
    'rig': rig.VERSION, 'name': A.name, 'sex': 'f' if FEM else 'm', 'height': round(hi.z - lo.z, 4),
    'source': os.path.basename(A.src), 'tints': rig.TINTS, 'tintBase': tint_base,
    'clips': {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in v.items()} for k, v in meta.items()},
    'sockets': list(rig.SOCKETS), 'parts': parts_meta,
    # Caelmor bone -> source bone, for clips dropped in later (kit/body.js retargets them).
    'map': {new: old for old, new in rename.items()},
    'measure': {k: round(v, 4) for k, v in M.items() if isinstance(v, float)},
}
ARM['caelmor'] = json.dumps(extras)
ARM.name = A.name
ARM.data.name = A.name
for m in [x for x in bpy.data.materials if x.users == 0]: bpy.data.materials.remove(m)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
select([ARM] + [o for o in scene.objects if o.type == 'MESH'], ARM)
opts = dict(filepath=OUT, export_format='GLB', export_yup=True, use_selection=True, export_extras=True,
            export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True,
            export_optimize_animation_size=True, export_def_bones=False, export_leaf_bone=False,
            export_vertex_color='NAME', export_vertex_color_name='tint', export_all_vertex_colors=False, export_image_format='JPEG', export_image_quality=88,
            export_skins=True, export_morph=False, export_apply=False, export_rest_position_armature=True)
if A.compress == 'meshopt':
    opts.update(export_meshopt_compression_enable=True)
elif A.compress == 'draco':
    opts.update(export_draco_mesh_compression_enable=True)
bpy.ops.export_scene.gltf(**opts)
log('wrote', OUT, os.path.getsize(OUT), 'bytes;', len(me.polygons), 'tris;', len(B), 'bones')
if A.keep:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.keep))
