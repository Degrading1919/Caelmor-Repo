# Skeleton reference: read the skeleton out of shipped Caelmor body GLBs
# (kit/chars/*.glb, made by import_body.py) exactly as the runtime sees it, and
# write a reference set for artists. Reads only; changes nothing in the game.
#
#   py -3 tools/char/skeleton_ref.py kit/chars/male.glb kit/chars/female.glb --out research/character_skeleton
#
# Writes, per body:
#   <name>_skeleton.json  hierarchy, local rest TRS (glTF), world joint positions
#                         (glTF Y-up and Blender Z-up), bone lengths, sockets,
#                         clip metadata from the GLB extras
#   <name>_skeleton.glb   the same nodes with the same names, parents and rest
#                         TRS (copied verbatim), a small marker at each joint,
#                         skinned rigidly so Blender imports it as an armature
# and joints_front_side.png (front and side views of both bodies, to scale).
# Plain Python plus Pillow: the body meshes are meshopt-compressed, but nodes,
# transforms and extras are plain glTF JSON.
import json, struct, sys, os, math, argparse

ap = argparse.ArgumentParser()
ap.add_argument('glbs', nargs='+')
ap.add_argument('--out', required=True)
A = ap.parse_args()
os.makedirs(A.out, exist_ok=True)


# ---- Small 4x4 math (column-major like glTF) --------------------------------------
def mat_trs(t, r, s):
    x, y, z, w = r
    xx, yy, zz, xy, xz, yz, wx, wy, wz = x * x, y * y, z * z, x * y, x * z, y * z, w * x, w * y, w * z
    R = [[1 - 2 * (yy + zz), 2 * (xy - wz), 2 * (xz + wy)],
         [2 * (xy + wz), 1 - 2 * (xx + zz), 2 * (yz - wx)],
         [2 * (xz - wy), 2 * (yz + wx), 1 - 2 * (xx + yy)]]
    M = [[R[i][j] * s[j] for j in range(3)] + [t[i]] for i in range(3)] + [[0, 0, 0, 1]]
    return M


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


def inv(m):
    # Affine inverse (rotation-scale 3x3 plus translation).
    a = [r[:3] for r in m[:3]]
    det = (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
           + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))
    c = [[(a[(j + 1) % 3][(i + 1) % 3] * a[(j + 2) % 3][(i + 2) % 3] - a[(j + 1) % 3][(i + 2) % 3] * a[(j + 2) % 3][(i + 1) % 3]) / det
          for j in range(3)] for i in range(3)]
    t = [m[i][3] for i in range(3)]
    ti = [-sum(c[i][k] * t[k] for k in range(3)) for i in range(3)]
    return [c[i] + [ti[i]] for i in range(3)] + [[0, 0, 0, 1]]


def col_major(m):
    return [m[r][c] for c in range(4) for r in range(4)]


def node_matrix(n):
    if 'matrix' in n:
        e = n['matrix']
        return [[e[c * 4 + r] for c in range(4)] for r in range(4)]
    return mat_trs(n.get('translation', [0, 0, 0]), n.get('rotation', [0, 0, 0, 1]), n.get('scale', [1, 1, 1]))


def quat_of(m):
    # Rotation quaternion (x, y, z, w) of an orthonormal 3x3 part.
    tr = m[0][0] + m[1][1] + m[2][2]
    if tr > 0:
        s = math.sqrt(tr + 1) * 2
        return [(m[2][1] - m[1][2]) / s, (m[0][2] - m[2][0]) / s, (m[1][0] - m[0][1]) / s, 0.25 * s]
    i = max(range(3), key=lambda k: m[k][k])
    j, k = (i + 1) % 3, (i + 2) % 3
    s = math.sqrt(1 + m[i][i] - m[j][j] - m[k][k]) * 2
    q = [0, 0, 0, 0]
    q[i] = 0.25 * s; q[j] = (m[j][i] + m[i][j]) / s; q[k] = (m[k][i] + m[i][k]) / s; q[3] = (m[k][j] - m[j][k]) / s
    return q


r4 = lambda v: [round(x, 4) for x in v]
CORE = ['hips', 'spine', 'chest', 'neck', 'head', 'shoulder_L', 'upperarm_L', 'forearm_L', 'hand_L', 'shoulder_R', 'upperarm_R',
        'forearm_R', 'hand_R', 'thigh_L', 'shin_L', 'foot_L', 'toe_L', 'thigh_R', 'shin_R', 'foot_R', 'toe_R']
CHILD = {'hips': 'spine', 'spine': 'chest', 'chest': 'neck', 'neck': 'head', 'shoulder': 'upperarm', 'upperarm': 'forearm',
         'forearm': 'hand', 'thigh': 'shin', 'shin': 'foot', 'foot': 'toe'}


def read(path):
    d = open(path, 'rb').read()
    clen, = struct.unpack_from('<I', d, 12)
    return json.loads(d[20:20 + clen])


bodies = {}
for path in A.glbs:
    name = os.path.splitext(os.path.basename(path))[0]
    j = read(path)
    nodes = j['nodes']
    parent = {}
    for i, n in enumerate(nodes):
        for c in n.get('children', []): parent[c] = i
    skin = j['skins'][0]
    joints = skin['joints']
    # Every node from the armature root down: the skin joints and their ancestors.
    keep = set(joints)
    for jn in joints:
        p = parent.get(jn)
        while p is not None and p not in keep:
            keep.add(p); p = parent.get(p)
    world = {}

    def W(i):
        if i in world: return world[i]
        m = node_matrix(nodes[i])
        world[i] = mul(W(parent[i]), m) if i in parent else m
        return world[i]

    meta = None
    for n in nodes:
        ex = (n.get('extras') or {}).get('caelmor')
        if ex: meta = json.loads(ex) if isinstance(ex, str) else ex
    byname = {nodes[i]['name']: i for i in keep}
    out = {'source': path.replace('\\', '/'), 'axes': 'glTF / three.js: +Y up, the character faces +Z, its left is +X, metres. '
           'Blender: (x, -z, y) of these.', 'bones': []}
    for i in sorted(keep, key=lambda k: (k not in joints, joints.index(k) if k in joints else k)):
        n = nodes[i]; nm = n.get('name', str(i))
        wm = W(i); p = [wm[0][3], wm[1][3], wm[2][3]]
        par = nodes[parent[i]].get('name') if i in parent else None
        e = {'name': nm, 'parent': par, 'joint': i in joints,
             'kind': 'core' if nm in CORE else 'socket' if nm.startswith('socket_') else 'extra',
             'local': {'translation': r4(n.get('translation', [0, 0, 0])), 'rotation_xyzw': r4(n.get('rotation', [0, 0, 0, 1])),
                       'scale': r4(n.get('scale', [1, 1, 1]))},
             'world_gltf': r4(p), 'world_blender': r4([p[0], -p[2], p[1]]),
             'world_rotation_xyzw': r4(quat_of(wm))}
        part = nm[:-2] if nm[-2:] in ('_L', '_R') else nm
        side = nm[-2:] if nm[-2:] in ('_L', '_R') else ''
        ch = CHILD.get(part)
        if ch and (ch + side) in byname:
            q = W(byname[ch + side]); e['length_to'] = ch + side
            e['length'] = round(math.dist(p, [q[0][3], q[1][3], q[2][3]]), 4)
        out['bones'].append(e)
    # Spans.
    P = {b['name']: b['world_gltf'] for b in out['bones']}
    out['spans'] = {
        'body_mesh_height': (meta or {}).get('height'),
        'joint_extent_y': r4([min(v[1] for v in P.values()), max(v[1] for v in P.values())]),
        'shoulder_width_upperarm': round(P['upperarm_L'][0] - P['upperarm_R'][0], 4),
        'hip_width_thigh': round(P['thigh_L'][0] - P['thigh_R'][0], 4),
        'arm_reach_upperarm_to_hand': round(math.dist(P['upperarm_L'], P['hand_L']), 4),
        'leg_thigh_to_foot': round(math.dist(P['thigh_L'], P['foot_L']), 4),
    }
    if meta:
        out['extras'] = {k: meta[k] for k in meta if k in ('version', 'height', 'clips', 'tintBase', 'map', 'rig', 'sex', 'strides')}
        out['extras_keys'] = sorted(meta)
    bodies[name] = out
    json.dump(out, open(os.path.join(A.out, name + '_skeleton.json'), 'w'), indent=1)

    # ---- Skeleton-only GLB: verbatim nodes, a marker per joint, rigid skin -----------
    order = [i for i in sorted(keep)]
    idx = {o: k for k, o in enumerate(order)}
    gl_nodes = []
    for o in order:
        n = nodes[o]
        g = {'name': n.get('name')}
        for key in ('translation', 'rotation', 'scale', 'matrix'):
            if key in n: g[key] = n[key]
        ch = [idx[c] for c in n.get('children', []) if c in idx]
        if ch: g['children'] = ch
        gl_nodes.append(g)
    roots = [idx[o] for o in order if parent.get(o) not in keep]
    jl = [idx[o] for o in order]
    pos, jts, wts, ind = [], [], [], []
    oct_v = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
    oct_f = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
    for k, o in enumerate(order):
        wm = W(o); c = [wm[0][3], wm[1][3], wm[2][3]]
        r = 0.006 if nodes[o].get('name', '').startswith('socket_') else 0.012
        base = len(pos)
        for v in oct_v:
            pos.append([c[a] + v[a] * r for a in range(3)]); jts.append([k, 0, 0, 0]); wts.append([1.0, 0, 0, 0])
        for f in oct_f: ind.extend(base + x for x in f)
    ibm = [col_major(inv(W(o))) for o in order]
    blob = bytearray()

    def add(data, fmt):
        while len(blob) % 4: blob.append(0)
        off = len(blob); blob.extend(struct.pack('<%d%s' % (len(data), fmt), *data)); return off, len(blob) - off

    views, accs = [], []

    def acc(data, fmt, ctype, typ, count, target=None, mm=False):
        off, ln = add(data, fmt)
        v = {'buffer': 0, 'byteOffset': off, 'byteLength': ln}
        if target: v['target'] = target
        views.append(v)
        a = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': count, 'type': typ}
        if mm:
            a['min'] = [min(p[i] for p in pos) for i in range(3)]; a['max'] = [max(p[i] for p in pos) for i in range(3)]
        accs.append(a); return len(accs) - 1

    a_pos = acc([x for p in pos for x in p], 'f', 5126, 'VEC3', len(pos), 34962, True)
    a_j = acc([x for p in jts for x in p], 'H', 5123, 'VEC4', len(jts), 34962)
    a_w = acc([x for p in wts for x in p], 'f', 5126, 'VEC4', len(wts), 34962)
    a_i = acc(ind, 'H', 5123, 'SCALAR', len(ind), 34963)
    a_m = acc([x for m in ibm for x in m], 'f', 5126, 'MAT4', len(ibm))
    gl_nodes.append({'name': 'joint_markers', 'mesh': 0, 'skin': 0})
    gltf = {'asset': {'version': '2.0', 'generator': 'Caelmor tools/char/skeleton_ref.py'},
            'scene': 0, 'scenes': [{'nodes': roots + [len(gl_nodes) - 1]}], 'nodes': gl_nodes,
            'meshes': [{'name': 'joint_markers', 'primitives': [{'attributes': {'POSITION': a_pos, 'JOINTS_0': a_j, 'WEIGHTS_0': a_w}, 'indices': a_i}]}],
            'skins': [{'name': name + '_skeleton', 'joints': jl, 'inverseBindMatrices': a_m, 'skeleton': roots[0]}],
            'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    js = json.dumps(gltf, separators=(',', ':')).encode()
    js += b' ' * ((4 - len(js) % 4) % 4)
    while len(blob) % 4: blob.append(0)
    with open(os.path.join(A.out, name + '_skeleton.glb'), 'wb') as f:
        f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)))
        f.write(struct.pack('<II', len(js), 0x4E4F534A)); f.write(js)
        f.write(struct.pack('<II', len(blob), 0x004E4942)); f.write(blob)
    print('wrote', name, len(order), 'nodes', sum(1 for b in out['bones'] if b['kind'] == 'core'), 'core')

# ---- Front and side views, to scale ----------------------------------------------
from PIL import Image, ImageDraw, ImageFont
S = 330                       # pixels per metre
Wd, Ht, M = 1880, 760, 50
img = Image.new('RGB', (Wd, Ht), (246, 243, 236)); d = ImageDraw.Draw(img)
try:
    font = ImageFont.truetype('arial.ttf', 13); big = ImageFont.truetype('arial.ttf', 17)
except OSError:
    font = big = ImageFont.load_default()
ground = Ht - M
panels = []
x0 = M + 60
for name, out in bodies.items():
    for view in ('front', 'side'):
        panels.append((name, view, out, x0)); x0 += 590 if view == 'front' else 330
COL = {'core': (40, 40, 40), 'socket': (200, 60, 40), 'extra': (120, 120, 180)}
for name, view, out, cx in panels:
    span = 540 if view == 'front' else 280
    ox = cx + span / 2
    for gy in range(0, 19):
        y = ground - gy * 0.1 * S
        d.line([(cx, y), (cx + span, y)], fill=(225, 220, 210) if gy % 5 else (200, 195, 185))
        if gy % 5 == 0: d.text((cx - 34, y - 7), '%.1f' % (gy * 0.1), fill=(120, 110, 100), font=font)
    h = out['spans']['body_mesh_height'] or 0
    if h:
        y = ground - h * S
        d.line([(cx, y), (cx + span, y)], fill=(60, 120, 60), width=2)
        d.text((cx + 4, y - 18), 'body mesh top %.3f m' % h, fill=(60, 120, 60), font=font)
    P = {b['name']: b for b in out['bones']}
    proj = (lambda p: (ox + p[0] * S, ground - p[1] * S)) if view == 'front' else (lambda p: (ox + p[2] * S, ground - p[1] * S))
    for b in out['bones']:
        if b['parent'] in P and (b['name'] in CORE or b['name'] == 'x_Spine1' or b['kind'] == 'socket') and P[b['parent']]['kind'] != 'extra' or b['name'] == 'chest':
            if b['parent'] in P:
                d.line([proj(P[b['parent']]['world_gltf']), proj(b['world_gltf'])], fill=(150, 140, 130) if b['kind'] == 'socket' else (70, 70, 70), width=2)
    for b in out['bones']:
        if b['kind'] == 'extra' and b['name'] != 'x_Spine1': continue
        x, y = proj(b['world_gltf']); r = 3 if b['kind'] != 'core' else 5
        d.ellipse([x - r, y - r, x + r, y + r], fill=COL[b['kind']])
        nm = b['name']
        show = (view == 'front' and not nm.endswith('_R')) or (view == 'side' and not nm.endswith('_R'))
        if show and nm not in ('spine',):
            d.text((x + 7, y - 7), nm, fill=COL[b['kind']], font=font)
    d.text((cx, 14), '%s %s' % (name, view), fill=(30, 30, 30), font=big)
    d.text((cx, 34), 'facing the viewer; its left on the right' if view == 'front' else 'from its right; facing right', fill=(110, 100, 90), font=font)
d.text((M, Ht - 30), 'Grid 0.1 m. Black: the 21 core bones (joint = bone head). Red: sockets. Blue: x_Spine1 (the middle spine joint kept from the Tripo rig, between spine and chest). Positions from the shipped GLBs (kit/chars), rest pose.', fill=(80, 80, 80), font=font)
img.save(os.path.join(A.out, 'joints_front_side.png'))
print('wrote joints_front_side.png')
