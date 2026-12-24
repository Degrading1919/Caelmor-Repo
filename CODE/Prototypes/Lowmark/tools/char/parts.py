# Fitted parts for a Caelmor body, built against that body's own surface so
# they fit any base mesh (stand-in or Tripo): hair styles and a hood on the head,
# a cape and the hide jerkin skinned to the same skeleton.
#
#   rigid   parented to a socket bone (exported as a child node of the joint)
#   skinned the body's own weights, copied vertex for vertex (shells) or by
#           height on the trunk (the cape)
#
# Each part becomes a mesh object 'part_<id>' with one material 'part_<id>'.
# Its entry in the GLB extras (caelmor.parts) gives the socket or 'skinned', the
# look slot it is tinted from (hairColour, top or none) and its colour.
#
# Adding a hairstyle: write a function here that returns a bmesh in body space
# (see hair_shell) and list it in STYLES, or author it in Blender on a body
# imported by import_body.py (--keep) and add it under tools/char/parts/<id>.glb
# (any mesh named part_<id>, in body space; parented to socket_head for a rigid
# piece, or skinned with Caelmor bone names), which build() loads and fits.
import bpy, bmesh, os, math, glob
from math import exp, sin, cos, pi
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree

HERE = os.path.dirname(os.path.abspath(__file__))
ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)


def weights_of(body):
    names = {g.index: g.name for g in body.vertex_groups}
    out = []
    for v in body.data.vertices:
        out.append({names[g.group]: g.weight for g in v.groups if g.weight > 0})
    return out


def head_frame(arm):
    b = arm.data.bones['socket_head']
    return b.head_local.copy()


def hdir(c, p):
    """Body point -> head direction in the figure convention (x left, y up, z forward)."""
    d = (p - c)
    return Vector((d.x, d.z, -d.y)).normalized()


def shell(body, W, keep, push, thick):
    """A closed shell over the body faces whose vertices all satisfy keep(i, co),
    pushed out along the normals by push(i, co) and given thickness."""
    me = body.data
    bm = bmesh.new()
    src = bm.verts.layers.int.new('src')
    vmap = {}
    for p in me.polygons:
        if all(keep(i, me.vertices[i].co) for i in p.vertices):
            vs = []
            for i in p.vertices:
                if i not in vmap:
                    v = me.vertices[i]
                    nv = bm.verts.new(v.co + v.normal * push(i, v.co))
                    nv[src] = i
                    vmap[i] = nv
                vs.append(vmap[i])
            try: bm.faces.new(vs)
            except ValueError: pass
    # Thickness: an inner copy and walls along the open edges.
    bm.normal_update()
    if thick > 0:
        res = bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=thick)
    return bm


def to_object(bm, name, colour, rough=0.8):
    me = bpy.data.meshes.new('part_' + name)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('part_' + name, me)
    bpy.context.scene.collection.objects.link(o)
    m = bpy.data.materials.new('part_' + name)
    m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*colour, 1)
    bs.inputs['Roughness'].default_value = rough
    me.materials.append(m)
    return o


def rigid(o, arm, socket):
    """A rigid piece: wholly weighted to the socket's bone. (Bone-parented
    objects are exported relative to the bone's tail, which glTF has no notion
    of; one full weight keeps the piece exactly where it was modelled.)"""
    bone = arm.data.bones[socket].parent.name
    skin(o, arm, [{bone: 1.0}] * len(o.data.vertices))


def skin(o, arm, per_vertex):
    o.parent = arm; o.matrix_parent_inverse = Matrix.Identity(4)
    groups = {}
    for i, ws in enumerate(per_vertex):
        tot = sum(ws.values()) or 1
        for n, w in ws.items():
            g = groups.get(n) or o.vertex_groups.new(name=n); groups[n] = g
            g.add([i], w / tot, 'REPLACE')
    mod = o.modifiers.new('Armature', 'ARMATURE'); mod.object = arm


def copied_weights(o, bm_src_layer_values, W):
    return [W[i] for i in bm_src_layer_values]


# ---- Hair ---------------------------------------------------------------------------
def scalp(c, p, low=0.0):
    """Hair coverage on the head: forehead line, above the ears, down the back."""
    d = hdir(c, p); ax = abs(d.x)
    line = 0.36 if d.z > 0.3 else (-0.32 - low if d.z < -0.25 else 0.36 - (0.3 - d.z) / 0.55 * (0.68 + low))
    if ax > 0.7 and d.y < 0.25 and d.z > -0.3: return False      # ears and temples stay clear
    return d.y > line


def hair_shell(body, arm, W, off=0.012, low=0.0, thick=0.008):
    c = head_frame(arm)
    head = lambda i: W[i].get('head', 0) > 0.6
    bm = shell(body, W, lambda i, p: head(i) and scalp(c, p, low), lambda i, p: off * (1.15 if hdir(c, p).y > 0.5 else 1), 0)
    return bm, c


def ellipsoid(bm, centre, r, rot=Matrix.Identity(3), seg=14, ring=10):
    res = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=1)
    for v in res['verts']:
        v.co = centre + rot @ Vector((v.co.x * r[0], v.co.y * r[1], v.co.z * r[2]))


def style(body, arm, W, kind):
    bm, c = hair_shell(body, arm, W, off={'cropped': 0.01, 'long': 0.014, 'tied': 0.012, 'bun': 0.012}[kind], low=0.06 if kind == 'long' else 0)
    top = max(v.co.z for v in bm.verts)
    back = max(v.co.y for v in bm.verts)
    if kind == 'long':
        # A fall of hair from the back of the head to below the shoulders.
        rows, cols = 9, 11
        verts = []
        for r in range(rows):
            t = r / (rows - 1)
            z = c.z + 0.02 - t * 0.36
            row = []
            for k in range(cols):
                u = (k / (cols - 1) - 0.5) * 2
                w = 0.1 * (1 + 0.35 * t)
                x = u * w
                y = c.y + 0.07 + 0.03 * t - 0.03 * u * u + 0.03 * ease((t - 0.45) / 0.5)
                row.append(bm.verts.new((x, y, z)))
            verts.append(row)
        fall = []
        for r in range(rows - 1):
            for k in range(cols - 1):
                fall.append(bm.faces.new((verts[r][k], verts[r][k + 1], verts[r + 1][k + 1], verts[r + 1][k])))
    elif kind == 'tied':
        ellipsoid(bm, Vector((0, back + 0.01, c.z - 0.06)), (0.022, 0.03, 0.03))
        R = Matrix.Rotation(-0.5, 3, 'X')
        ellipsoid(bm, Vector((0, back + 0.035, c.z - 0.15)), (0.026, 0.026, 0.09), R)
    elif kind == 'bun':
        ellipsoid(bm, Vector((0, back - 0.01, top - 0.035)), (0.045, 0.042, 0.04), seg=16, ring=12)
    return bm


def hood(body, arm, W):
    """A deep hood over the head and a cowl on the shoulders, skinned (head, neck, chest)."""
    c = head_frame(arm)
    neck_z = arm.data.bones['neck'].head_local.z if 'neck' in arm.data.bones else arm.data.bones['head'].head_local.z

    def keep(i, p):
        w = W[i]
        hn = w.get('head', 0) + w.get('neck', 0)
        d = hdir(c, p)
        if w.get('head', 0) > 0.3:
            face = d.z > 0.2 and d.y < 0.55 and abs(d.x) < 0.78
            return not face
        cowl = (w.get('chest', 0) + hn + w.get('shoulder_L', 0) + w.get('shoulder_R', 0)) > 0.6 and p.z > neck_z - 0.11
        return cowl and not any(k.startswith('upperarm') and v > 0.3 for k, v in w.items())

    def push(i, p):
        w = W[i]
        return 0.026 if w.get('head', 0) > 0.3 else 0.016

    bm = shell(body, W, keep, push, 0)      # one surface, drawn double-sided: skinning stays exact
    return bm


def cape(body, arm, W):
    """A cape hanging from the shoulders to the knees, behind the body."""
    B = arm.data.bones
    sh = B['upperarm_L'].head_local
    top = sh.z + 0.02
    pts = [v.co for v in body.data.vertices]
    kd = KDTree(len(pts))
    for i, p in enumerate(pts): kd.insert(p, i)
    kd.balance()
    rows, cols = 12, 13
    hem = B['shin_L'].head_local.z + 0.08
    bm = bmesh.new()
    grid = []
    wts = []
    for r in range(rows):
        t = r / (rows - 1)
        z = top - (top - hem) * t
        row = []
        for k in range(cols):
            u = (k / (cols - 1) - 0.5) * 2
            half = abs(sh.x) * (0.95 + 0.4 * t)
            x = u * half
            # Back surface under this point: the furthest-back body vertex nearby.
            near = [pts[i] for (_, i, _) in kd.find_range(Vector((x, 0.1, z)), 0.16) if pts[i].y > 0]
            yb = max((p.y for p in near if abs(p.x - x) < 0.05 and abs(p.z - z) < 0.05), default=0.1)
            y = yb + 0.025 + 0.16 * ease(t * 1.1) - 0.04 * u * u * t
            if t == 0: y = yb + 0.01
            # Wrap round the shoulders at the top corners.
            if r == 0 and abs(u) > 0.6: y -= 0.06 * (abs(u) - 0.6) / 0.4
            row.append(bm.verts.new((x, y, z)))
            ch = 1 - ease((t - 0.05) / 0.4)
            wts.append({'chest': ch * 0.9 + 0.1, 'spine' if 'spine' in B else 'chest': (1 - ch) * 0.6, 'hips': (1 - ch) * 0.4 * ease((t - 0.4) / 0.4)})
        grid.append(row)
    for r in range(rows - 1):
        for k in range(cols - 1):
            bm.faces.new((grid[r][k], grid[r + 1][k], grid[r + 1][k + 1], grid[r][k + 1]))
    return bm, wts


def jerkin(body, arm, W):
    """The hide jerkin: a shell over the trunk from the hips to the collar, with short shoulder caps."""
    B = arm.data.bones
    hip_z = B['thigh_L'].head_local.z
    neck_z = (B['neck'].head_local.z if 'neck' in B else B['head'].head_local.z) - 0.035

    def keep(i, p):
        w = W[i]
        trunk = sum(v for k, v in w.items() if k in ('hips', 'spine', 'chest', 'shoulder_L', 'shoulder_R') or k.startswith(('x_Spine', 'x_spine')))
        arm_w = sum(v for k, v in w.items() if k.startswith(('upperarm', 'forearm', 'hand')))
        leg = sum(v for k, v in w.items() if k.startswith(('thigh', 'shin')))
        return trunk > 0.5 and arm_w < 0.35 and leg < 0.45 and hip_z - 0.1 < p.z < neck_z

    bm = shell(body, W, keep, lambda i, p: 0.02, 0)
    return bm


STYLES = ['cropped', 'long', 'tied', 'bun']
COLOURS = {'hair': (0.12, 0.08, 0.05), 'hood': (0.32, 0.27, 0.2), 'cape': (0.3, 0.25, 0.18), 'jerkin': (0.36, 0.22, 0.12)}


def build(body, arm, ids=None, fem=False):
    W = weights_of(body)
    out = {}
    want = lambda i: ids is None or i in ids
    for st in STYLES:
        pid = 'hair_' + st
        if not want(pid): continue
        o = to_object(style(body, arm, W, st), pid, COLOURS['hair'], 0.7)
        rigid(o, arm, 'socket_head')
        out[pid] = {'socket': 'socket_head', 'tint': 'hairColour', 'kind': 'hair', 'double': True}
    if want('hood'):
        bm = hood(body, arm, W)
        src = bm.verts.layers.int['src']
        per = [W[v[src]] for v in bm.verts]
        o = to_object(bm, 'hood', COLOURS['hood'], 0.9)
        skin(o, arm, per)
        out['hood'] = {'skinned': True, 'tint': 'top', 'kind': 'head', 'hides': ['hair'], 'double': True}
    if want('cape'):
        bm, per = cape(body, arm, W)
        o = to_object(bm, 'cape', COLOURS['cape'], 0.9)
        skin(o, arm, per)
        out['cape'] = {'skinned': True, 'tint': 'top', 'kind': 'back', 'double': True}
    if want('jerkin'):
        bm = jerkin(body, arm, W)
        src = bm.verts.layers.int['src']
        per = [W[v[src]] for v in bm.verts]
        o = to_object(bm, 'jerkin', COLOURS['jerkin'], 0.75)
        skin(o, arm, per)
        out['jerkin'] = {'skinned': True, 'tint': None, 'kind': 'body', 'item': 'hide_jerkin', 'double': True}
    # Authored parts dropped in tools/char/parts/*.glb.
    for f in sorted(glob.glob(os.path.join(HERE, 'parts', '*.glb'))):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=f, disable_bone_shape=True)
        new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            if o.type != 'MESH' or not o.name.startswith('part_'):
                bpy.data.objects.remove(o); continue
            pid = o.name[5:]
            if not want(pid) or pid in out:
                bpy.data.objects.remove(o); continue
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
            if o.vertex_groups:
                o.modifiers.clear(); o.parent = arm; o.matrix_parent_inverse = Matrix.Identity(4)
                o.modifiers.new('Armature', 'ARMATURE').object = arm
                out[pid] = {'skinned': True, 'tint': o.get('tint', 'top'), 'kind': o.get('kind', 'body')}
            else:
                rigid(o, arm, o.get('socket', 'socket_head'))
                out[pid] = {'socket': o.get('socket', 'socket_head'), 'tint': o.get('tint', 'hairColour'), 'kind': o.get('kind', 'hair')}
            # Node extras (glTF) arrive as custom properties: item, hides (comma list), double.
            if o.get('item'): out[pid]['item'] = o['item']
            if o.get('hides'): out[pid]['hides'] = [h.strip() for h in str(o['hides']).split(',') if h.strip()]
            out[pid]['double'] = bool(o.get('double', True))
            if not o.data.materials:
                o.data.materials.append(bpy.data.materials.new('part_' + pid))
            mat = o.data.materials[0]; mat.use_nodes = True
    for pid, m in out.items():
        o = bpy.data.objects['part_' + pid]
        m['tris'] = sum(len(p.vertices) - 2 for p in o.data.polygons)
        bsdf = next((n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        m['colour'] = [round(x, 3) for x in bsdf.inputs['Base Color'].default_value[:3]] if bsdf else [0.5, 0.5, 0.5]
    return out
