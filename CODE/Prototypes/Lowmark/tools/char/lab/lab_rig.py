# EXPERIMENT (character rigging lab): not part of the shipped pipeline.
# Rig an unrigged A-posed humanoid mesh without touching its topology, or take a
# mesh that is already rigged (Tripo), put the same animation library on it, and
# write a source GLB that the unchanged tools/char/import_body.py can read.
#
#   blender -b --factory-startup -P tools/char/lab/lab_rig.py -- <mesh.fbx> --out <dir>/<name>
#       [--rigged] [--height 1.705] [--lib a.glb,b.glb] [--no-clean]
# Writes <name>_rig.blend (original polygons, armature, weights), <name>_src.glb
# (triangles, clips) and <name>_rig.json (joints and weight statistics).
import bpy, sys, os, re, json, math, argparse
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.kdtree import KDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import rig
ap = argparse.ArgumentParser()
ap.add_argument('src'); ap.add_argument('--out', required=True); ap.add_argument('--rigged', action='store_true')
ap.add_argument('--height', type=float, default=1.705); ap.add_argument('--lib', default='')
ap.add_argument('--joints', default='', help='study: JSON of joint heads to use instead, {"LeftArm": [x,y,z]}, left side, mirrored')
ap.add_argument('--weights-from', default='', help='study: another _rig.blend on the same vertices whose body weights replace ours')
ap.add_argument('--cuts', action='store_true', help='close small holes and level the modular cut lines (lab_topo.py)')
ap.add_argument('--smooth', type=int, default=40)
ap.add_argument('--no-clean', dest='clean', action='store_false')
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
H = A.height; log = lambda *a: print('[lab_rig]', *a, flush=True)
R_ = {'source': os.path.basename(A.src)}

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; sc.render.fps = 24
(bpy.ops.import_scene.gltf if A.src.lower().endswith('.glb') else bpy.ops.import_scene.fbx)(filepath=os.path.abspath(A.src))
BODY = next(o for o in sc.objects if o.type == 'MESH')
ARM = next((o for o in sc.objects if o.type == 'ARMATURE'), None)


def sel(objs, act=None):
    bpy.context.view_layer.update()
    for o in [o for o in bpy.context.view_layer.objects if o]: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = act or objs[0]


def coords(o):
    a = np.zeros(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)


# ---- Normalise: height, feet at 0, facing -Y, centred ---------------------------------
W0 = BODY.matrix_world.copy()
P = coords(BODY) @ np.array(W0.to_3x3()).T + np.array(W0.translation)
lo, hi = P.min(0), P.max(0); s = H / (hi[2] - lo[2])
foot = P[P[:, 2] < lo[2] + .03 * (hi[2] - lo[2])]; ank = P[(P[:, 2] > lo[2] + .07 * (hi[2] - lo[2])) & (P[:, 2] < lo[2] + .10 * (hi[2] - lo[2]))]
ay = ank[:, 1].mean(); turn = 0 if ay - foot[:, 1].min() > foot[:, 1].max() - ay else math.pi
N = Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(s, 4) @ Matrix.Translation((-(lo[0] + hi[0]) / 2, 0, -lo[2]))
topo0 = [tuple(p.vertices) for p in BODY.data.polygons]
R_['faces'] = {str(k): sum(1 for p in topo0 if len(p) == k) for k in {len(p) for p in topo0}}; R_['tris'] = sum(len(p) - 2 for p in topo0)
native = {}
if A.rigged:
    for a in list(bpy.data.actions):
        ARM.animation_data_create(); ARM.animation_data.action = a
        if getattr(a, 'slots', None): ARM.animation_data.action_slot = a.slots[0]
        f0, f1 = (int(round(x)) for x in a.frame_range); fr = []
        for f in range(f0, f1 + 1):
            sc.frame_set(f); fr.append({b.name: N @ ARM.matrix_world @ b.matrix for b in ARM.pose.bones})
        native['tripo_' + re.sub(r'.*\||\.\d+$', '', a.name)] = fr
    ARM.animation_data_clear()
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    for b in ARM.pose.bones: b.matrix_basis = Matrix.Identity(4)
    WA = N @ ARM.matrix_world
    BODY.parent = None; BODY.data.transform(N @ W0); BODY.matrix_world = Matrix.Identity(4)
    ARM.data.transform(WA); ARM.matrix_world = Matrix.Identity(4)
    BODY.parent = ARM
else:
    BODY.data.transform(N @ W0); BODY.matrix_world = Matrix.Identity(4)
BODY.name = BODY.data.name = 'body'
co = coords(BODY); nv = len(co)

# ---- A-pose landmarks ------------------------------------------------------------------
def dense():
    """Surface samples (the mesh is sparse on the torso): every face subdivided three times."""
    m = BODY.copy(); m.data = BODY.data.copy(); m.modifiers.clear(); m.parent = None; sc.collection.objects.link(m)
    md = m.modifiers.new('s', 'SUBSURF'); md.subdivision_type = 'SIMPLE'; md.levels = 3
    ev = m.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()
    a = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', a); ev.to_mesh_clear(); bpy.data.objects.remove(m)
    return a.reshape(-1, 3)


def split_x(b, gap=.012):
    """Clusters of a horizontal band along x, inner first."""
    b = b[np.argsort(b[:, 0])]; cut = np.where(np.diff(b[:, 0]) > gap)[0] + 1
    return np.split(b, cut)


mid = lambda q: (q.min(0) + q.max(0)) / 2


def side_landmarks(D):
    """Landmarks of the +x side, from surface samples D."""
    J = {}; D = D[D[:, 0] > -.002]
    band = lambda z, t=.006: D[np.abs(D[:, 2] - z) < t]
    # Crotch: the lowest band whose inner cluster reaches the midline.
    z = .3 * H
    while band(z)[:, 0].min() > .0035: z += .003
    crotch = z
    # The arm: outer cluster of every band that has one, up to the armpit.
    arm = []; top = 0
    for z in np.arange(.38 * H, .85 * H, .006):
        c = split_x(band(z, .004))
        body = [k for k in range(len(c)) if c[k][:, 0].min() < .16]
        out = c[max(body) + 1:] if body else c
        if out: arm.append(np.concatenate(out)); top = z
        elif arm and z > .6 * H: break
    armpit = top; pts = np.concatenate(arm)
    # Shoulder: along the upper arm's own line, to 6 cm under the deltoid's top.
    up = np.array([mid(a) for a in arm[-22:]]); c0 = up.mean(0); d = np.linalg.svd(up - c0)[2][0]; d *= np.sign(d[2])
    q = c0.copy()
    while True:
        col = D[(np.abs(D[:, 0] - q[0]) < .012) & (np.abs(D[:, 1] - q[1]) < .02)]
        if q[2] > armpit + .02 and col[:, 2].max() - q[2] < .062 or q[2] > .9 * H: break
        q += d * .004
    dz = D[np.abs(D[:, 2] - q[2]) < .01]; q[0] = max(q[0], dz[:, 0].max() - .07)      # the humeral head sits 7 cm inside the deltoid
    J['upperarm'] = q.copy()
    # Down the arm: sections across the shoulder-to-hand line.
    tip = pts[pts[:, 2].argmin()]; hand_c = pts[pts[:, 2] < tip[2] + .16].mean(0)
    ax = hand_c - q; L = np.linalg.norm(ax); ax /= L; t = (pts - q) @ ax
    ts = np.arange(max(.12, t.min() + .05), t.max() - .02, .008); C, Rr = [], []
    for u in ts:
        k = pts[np.abs(t - u) < .008]; c = mid(k); C.append(c); r = k - c; r -= np.outer(r @ ax, ax); Rr.append(np.percentile(np.linalg.norm(r, axis=1), 80))
    C, Rr = np.array(C), np.array(Rr)
    w = np.where((ts > .62 * t.max()) & (ts < .86 * t.max()))[0]; iw = w[Rr[w].argmin()]; J['hand'] = C[iw]
    a, b = J['upperarm'], C[iw]; ab = (b - a) / np.linalg.norm(b - a); f = (C - a) @ ab / np.linalg.norm(b - a)
    dev = np.linalg.norm((C - a) - np.outer((C - a) @ ab, ab), axis=1); m = np.where((f > .44) & (f < .6))[0]
    ie = m[dev[m].argmax()] if dev[m].max() > .012 else m[len(m) // 2]; J['forearm'] = C[ie]
    # Hand: the thumb is the inner cluster below its web; the fingers curl round the opening.
    hp = pts[pts[:, 2] < J['hand'][2] - .015]; th, web = [], None
    for z in np.arange(J['hand'][2] - .02, hp[:, 2].min(), -.004):
        c = split_x(hp[np.abs(hp[:, 2] - z) < .003], .006) if (np.abs(hp[:, 2] - z) < .003).sum() > 4 else []
        if len(c) > 1:
            if web is None: web = z; wx = (c[0][:, 0].max() + c[1][:, 0].min()) / 2
            th.append(c[0])
        elif web is not None: break
    log('wrist', C[iw].round(3), 'web', wx, web, 'tip', tip.round(3))
    J['web'] = np.array([wx, 0, web]); tp = np.concatenate(th); tt = tp[tp[:, 2] < tp[:, 2].min() + .012].mean(0)
    inner = hp[(np.abs(hp[:, 2] - (web + .02)) < .006)]
    t1 = inner[inner[:, 0] < np.percentile(inner[:, 0], 30)].mean(0) + np.array([.012, 0, 0])
    J['thumb1'] = t1; J['thumb2'] = tp[tp[:, 2] > np.median(tp[:, 2])].mean(0); J['thumb_tip'] = tt
    fin = hp[hp[:, 2] < web + .012]; fin = fin[~(fin[:, None, 0] < wx - .0)[:, 0] | (fin[:, 2] < tp[:, 2].min() - .004)]
    cz = tp[:, 2].min(); cc = np.array([min(wx, tt[0] + .02), (web + cz) / 2 - .004])
    ang = np.arctan2(-(fin[:, 2] - cc[1]), fin[:, 0] - cc[0]); a0, a1 = -.15, np.percentile(ang, 98)
    for i, (u, v) in enumerate(((-.1, .1), (.28, .46), (.6, .78), (.92, 1.02))):
        k = fin[(ang > a0 + (a1 - a0) * u) & (ang < a0 + (a1 - a0) * v)]; J['finger%d' % (i + 1)] = mid(k) if len(k) else J['finger%d' % i]
    J['knuckle_front'] = np.array([J['finger1'][0], fin[:, 1].min() + .012, J['finger1'][2]]); J['knuckle_back'] = np.array([J['finger1'][0], fin[:, 1].max() - .012, J['finger1'][2]])
    # Leg: centres of its sections.
    legc = lambda z: mid(split_x(band(z))[0]) if z > .36 * H else mid(band(z))
    za = .055 * H; zh = crotch + .062 * H; J['foot'] = mid(band(.075 * H)); J['foot'][2] = za
    J['foot'][1] += .004
    zk = (za + zh) * .505; J['shin'] = legc(zk); J['shin'][2] = zk; J['shin'][1] += .004
    th_c = legc(crotch - .02); J['thigh'] = np.array([th_c[0] * .86, th_c[1] + .008, zh])
    fp = D[D[:, 2] < .035]; toe, heel = fp[:, 1].min(), fp[:, 1].max(); yb = heel + (toe - heel) * .70
    ball = mid(fp[np.abs(fp[:, 1] - yb) < .012]); J['toe'] = np.array([ball[0], yb, .028]); tp2 = fp[fp[:, 1] < toe + .02]; J['toe_end'] = np.array([mid(tp2)[0], toe, .024])
    J['_'] = np.array([crotch, armpit, arm[-1][:, 0].min()])
    return J


def trunk(D, J):
    band = lambda z, w=.09: D[(np.abs(D[:, 2] - z) < .008) & (np.abs(D[:, 0]) < w)]
    zs = np.arange(.82 * H, .92 * H, .004)
    wid = [np.ptp(D[np.abs(D[:, 2] - z) < .005][:, 0]) for z in zs]; zn = zs[int(np.argmin(wid))]
    def at(z, back=.18):
        b = band(z); m, y1 = mid(b)[1], b[:, 1].max(); return np.array([0, m + (y1 - m) * back, z])
    zh = J['thigh'][2]; zc = J['upperarm'][2]
    T = {'hips': at(zh + .025), 'neck': at(zc + .075, .3), 'head': at(zn + .03, .1), 'crown': np.array([0, at(zn + .03, .1)[1], H])}
    chest = zc - .07
    for k, u in (('spine', .2), ('spine1', .58), ('chest', 1.0)): T[k] = at(T['hips'][2] + (chest - T['hips'][2]) * u, .3)
    T['hips'][1] = J['thigh'][1]
    return T


MIX = {'hips': 'Hips', 'spine': 'Spine', 'spine1': 'Spine1', 'chest': 'Spine2', 'neck': 'Neck', 'head': 'Head'}
LIMB = {'shoulder': 'Shoulder', 'upperarm': 'Arm', 'forearm': 'ForeArm', 'hand': 'Hand', 'thigh': 'UpLeg', 'shin': 'Leg', 'foot': 'Foot', 'toe': 'ToeBase'}

if not A.rigged:
    D = dense(); JL = side_landmarks(D); M = D * np.array([-1, 1, 1]); JR = side_landmarks(M)
    asym = max(np.linalg.norm(JL[k] - JR[k]) for k in LIMB if k in JL)
    J = {k: (JL[k] + JR[k]) / 2 for k in JL}; T = trunk(D, J)
    log('crotch %.3f armpit %.3f; largest left/right joint difference before averaging %.1f mm' % (J['_'][0], J['_'][1], asym * 1000))
    R_['asym_mm'] = round(float(asym) * 1000, 1)
    OV = json.load(open(A.joints)) if A.joints else {}
    for k_, n_ in list({**{a: 'Left' + b for a, b in LIMB.items()}}.items()):
        if n_ in OV and k_ != 'shoulder': J[k_] = np.array(OV[n_], float)
    for k_, n_ in MIX.items():
        if n_ in OV: T[k_] = np.array(OV[n_], float) * [0, 1, 1]
    if A.cuts:
        import lab_topo
        n_, left_ = lab_topo.close_holes(BODY); R_['holes_filled'] = n_; R_['open_edges_left'] = left_
        R_['cuts'] = lab_topo.set_cuts(BODY, {**{k: list(map(float, v)) for k, v in J.items()}, **{k: list(map(float, v)) for k, v in T.items()}}, log); log('cuts', R_['cuts'])
        topo0 = [tuple(p.vertices) for p in BODY.data.polygons]; co = coords(BODY)
    ad = bpy.data.armatures.new('Armature'); ARM = bpy.data.objects.new('Armature', ad); sc.collection.objects.link(ARM)
    sel([ARM]); bpy.ops.object.mode_set(mode='EDIT'); E = ad.edit_bones

    def bone(n, h, t, par=None, deform=True):
        b = E.new('mixamorig:' + n); b.head, b.tail = Vector(h), Vector(t); b.use_deform = deform
        if par: b.parent = E['mixamorig:' + par]
        b.align_roll(rig.frame_ref('x', (b.tail - b.head).normalized())); return b

    bone('Hips', T['hips'], T['spine']); bone('Spine', T['spine'], T['spine1'], 'Hips'); bone('Spine1', T['spine1'], T['chest'], 'Spine')
    bone('Spine2', T['chest'], T['neck'], 'Spine1'); bone('Neck', T['neck'], T['head'], 'Spine2'); bone('Head', T['head'], T['crown'], 'Neck')
    for sd, k in (('Left', 1), ('Right', -1)):
        S = lambda n: J[n] * np.array([k, 1, 1])
        sh = np.array([k * .032, (T['neck'][1] + J['upperarm'][1]) / 2 - .02, J['upperarm'][2] + .012])
        if 'LeftShoulder' in OV: sh = np.array(OV['LeftShoulder']) * [k, 1, 1]
        bone(sd + 'Shoulder', sh, S('upperarm'), 'Spine2'); bone(sd + 'Arm', S('upperarm'), S('forearm'), sd + 'Shoulder')
        bone(sd + 'ForeArm', S('forearm'), S('hand'), sd + 'Arm'); bone(sd + 'Hand', S('hand'), S('finger1'), sd + 'ForeArm')
        # Mitten: one three-joint chain for the four fingers, two joints for the thumb.
        for i in (1, 2, 3): bone('%sHandIndex%d' % (sd, i), S('finger%d' % i), S('finger%d' % (i + 1)), sd + ('Hand' if i == 1 else 'HandIndex%d' % (i - 1)))
        bone(sd + 'HandThumb1', S('thumb1'), S('thumb2'), sd + 'Hand'); bone(sd + 'HandThumb2', S('thumb2'), S('thumb_tip'), sd + 'HandThumb1')
        # Zero-weight knuckle marker: import_body.py grip() reads the palm's width from Index1 to Pinky1.
        kb = S('knuckle_back'); bone(sd + 'HandPinky1', kb, kb + (S('finger2') - S('finger1')), sd + 'Hand', False)
        bone(sd + 'UpLeg', S('thigh'), S('shin'), 'Hips'); bone(sd + 'Leg', S('shin'), S('foot'), sd + 'UpLeg')
        bone(sd + 'Foot', S('foot'), S('toe'), sd + 'Leg'); bone(sd + 'ToeBase', S('toe'), S('toe_end'), sd + 'Foot')
    bpy.ops.object.mode_set(mode='OBJECT')

    # ---- Weights: bone heat, on the mesh itself where it solves, else a sealed proxy -----
    def heat(o):
        o.vertex_groups.clear(); sel([o, ARM], ARM); bpy.ops.object.parent_set(type='ARMATURE_AUTO')
        g = {i: x.name for i, x in enumerate(o.vertex_groups)}; W = np.zeros((len(o.data.vertices), len(bn)))
        for v in o.data.vertices:
            for x in v.groups:
                if g[x.group] in bi: W[v.index, bi[g[x.group]]] = x.weight
        return W
    bn = [b.name for b in ad.bones if b.use_deform]; bi = {n: i for i, n in enumerate(bn)}
    try: W = heat(BODY)
    except RuntimeError as e: log('heat:', e); W = np.zeros((nv, len(bn)))
    miss = W.sum(1) < .05; R_['heat_missed'] = int(miss.sum()); log('bone heat: %d of %d vertices got no weight on the original mesh' % (miss.sum(), nv))
    if miss.any():
        px = BODY.copy(); px.data = BODY.data.copy(); px.modifiers.clear(); px.parent = None; sc.collection.objects.link(px)
        md = px.modifiers.new('r', 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .008; sel([px]); bpy.ops.object.modifier_apply(modifier='r')
        Wp = heat(px); cp = coords(px); kd = KDTree(len(cp))
        for i, c in enumerate(cp):
            if Wp[i].sum() > .05: kd.insert(c, i)
        kd.balance()
        for i in np.where(miss)[0]:
            r = kd.find_n(co[i], 4); w = sum(Wp[j] / (d + 1e-4) for _, j, d in r); W[i] = w / w.sum()
        R_['proxy_verts'] = len(cp); bpy.data.objects.remove(px)
    raw = W.copy(); R_['raw_max_influences'] = int((raw > .001).sum(1).max()); R_['raw_over4'] = int(((raw > .001).sum(1) > 4).sum())

    # ---- Cleanup -----------------------------------------------------------------------
    seg = [(np.array(ad.bones[n].head_local), np.array(ad.bones[n].tail_local)) for n in bn]
    def sdist(p, a, b):
        ab = b - a; t = np.clip((p - a) @ ab / (ab @ ab), 0, 1); return np.linalg.norm(p - a - np.outer(t, ab), axis=1)
    DB = np.stack([sdist(co, a, b) for a, b in seg], 1)
    ed = np.array([e.vertices[:] for e in BODY.data.edges])
    if A.clean:
        near = DB.argmin(1); hops = np.full((len(bn),) * 2, 99)
        for n in bn:
            q = [(n, 0)]; seen = {n}
            while q:
                x, k = q.pop(0)
                if x in bi: hops[bi[n], bi[x]] = k
                b = ad.bones[x]
                for y in [c.name for c in b.children] + ([b.parent.name] if b.parent else []):
                    if y not in seen: seen.add(y); q.append((y, k + 1))
        bad = hops[W.argmax(1)] > 2; R_['pruned_far'] = int(((W > .01) & bad).sum()); W[bad] = 0
        # Hand geometry: palm, mitten and thumb are told apart by the web, not by heat alone.
        for sd, k in (('Left', 1), ('Right', -1)):
            webz, wx, wz = J['web'][2], J['web'][0], J['hand'][2]; x = co[:, 0] * k
            hand = (x > .2) & (co[:, 2] < webz + .01) & (W[:, [bi[n] for n in bn if n.startswith('mixamorig:%sHand' % sd)]].sum(1) > .5)
            thumb = hand & (x < wx) & (co[:, 2] > J['thumb_tip'][2] - .008); fing = hand & ~thumb
            ti = [bi['mixamorig:%sHandThumb%d' % (sd, i)] for i in (1, 2)]; fi = [bi['mixamorig:%sHandIndex%d' % (sd, i)] for i in (1, 2, 3)]
            W[np.ix_(thumb, fi)] = 0; W[np.ix_(fing, ti)] = 0
            for m, ks in ((thumb, ti), (fing, fi)):
                z = m & (W.sum(1) < .05); W[np.where(z)[0], np.array(ks)[DB[z][:, ks].argmin(1)]] = 1
        W /= W.sum(1, keepdims=True)
        # Seams between unwelded islands move as one: average across coincident borders.
        cnt = {}
        for p in topo0:
            for a, b in zip(p, p[1:] + p[:1]): e = (min(a, b), max(a, b)); cnt[e] = cnt.get(e, 0) + 1
        bd = sorted({v for e, c in cnt.items() if c == 1 for v in e}); kd = KDTree(max(1, len(bd)))
        for i in bd: kd.insert(co[i], i)
        kd.balance(); pairs = [(i, j) for i in bd for _, j, d in kd.find_range(co[i], .006) if j > i and (min(i, j), max(i, j)) not in cnt]
        R_['border_verts'] = len(bd); R_['border_pairs'] = len(pairs)
        ee = np.concatenate([ed, np.array(pairs)]) if pairs else ed
        # Smooth the blends at the big joints (shoulder, armpit, elbow, groin, knee, neck).
        jn = [np.array(ad.bones['mixamorig:' + n].head_local) for n in ('LeftArm', 'RightArm', 'LeftForeArm', 'RightForeArm', 'LeftUpLeg', 'RightUpLeg', 'LeftLeg', 'RightLeg', 'Neck', 'Head')]
        rad = [.20, .20, .08, .08, .17, .17, .09, .09, .10, .08]; gain = [1, 1, .4, .4, .5, .5, .4, .4, .5, .4]
        mk = np.max([g * np.clip(1.4 - np.linalg.norm(co - c, axis=1) / r, 0, 1) for c, r, g in zip(jn, rad, gain)], 0)[:, None]
        # Edges count by 1 / length. Counting them equally left abrupt jumps across the tiny
        # edges of the armpit fold, which is what stretched when the arm rose.
        le = 1 / np.maximum(np.linalg.norm(co[ee[:, 0]] - co[ee[:, 1]], axis=1), .002)[:, None]
        deg = np.zeros((nv, 1)); np.add.at(deg, ee[:, 0], le); np.add.at(deg, ee[:, 1], le)
        for _ in range(round(A.smooth * nv / 5337)):      # the same reach in metres on any mesh density
            S_ = np.zeros_like(W); np.add.at(S_, ee[:, 0], W[ee[:, 1]] * le); np.add.at(S_, ee[:, 1], W[ee[:, 0]] * le); W = W + (S_ / np.maximum(deg, 1e-9) - W) * .5 * mk
        # Left and right weights match where the mesh is mirrored.
        mirror = [bi[n.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')] for n in bn]; kd = KDTree(nv)
        for i, c in enumerate(co): kd.insert(c, i)
        kd.balance(); W2 = W.copy(); hit = 0
        for i, c in enumerate(co):
            _, j, d = kd.find((-c[0], c[1], c[2]))
            if d < .004: W2[i] = (W[i] + W[j][mirror]) / 2; hit += 1
        W = W2; R_['mirrored'] = round(hit / nv, 3)
        for i, j in pairs: W[i] = W[j] = (W[i] + W[j]) / 2
    if A.weights_from:
        with bpy.data.libraries.load(os.path.abspath(A.weights_from)) as (s_, d_): d_.objects = ['body']
        ob = d_.objects[0]; gn = {g.index: g.name for g in ob.vertex_groups}; fold = lambda n: re.sub(r'Hand(Middle|Ring|Pinky)(\d)', r'HandIndex\2', n)
        assert len(ob.data.vertices) == nv
        keep = W[:, [i for n, i in bi.items() if re.search('Hand', n)]].sum(1) > .3
        for v in ob.data.vertices:
            if keep[v.index]: continue
            w = np.zeros(len(bn))
            for g in v.groups:
                n = fold(gn[g.group]); n = n if n in bi else {'mixamorig:HeadTop_End': 'mixamorig:Head'}.get(n, n)
                if n in bi: w[bi[n]] += g.weight
            if w.sum() > .5: W[v.index] = w / w.sum()
        bpy.data.objects.remove(ob)
    o = np.argsort(-W, 1)[:, 4:]; np.put_along_axis(W, o, 0, 1); W[W < .012] = 0; W /= W.sum(1, keepdims=True)
    BODY.vertex_groups.clear()
    for n, i in bi.items():
        g = BODY.vertex_groups.new(name=n)
        for v in np.where(W[:, i] > 0)[0]: g.add([int(v)], float(W[v, i]), 'REPLACE')
    assert [tuple(p.vertices) for p in BODY.data.polygons] == topo0
    R_['joints'] = {b.name[10:]: [round(x, 4) for x in b.head_local] for b in ad.bones}
else:
    R_['joints'] = {b.name[10:]: [round(x, 4) for x in b.head_local] for b in ARM.data.bones}

# ---- UVs (none in the source) and the original-polygon file --------------------------------
if not BODY.data.uv_layers:
    BODY.data.uv_layers.new(name='UVMap'); sel([BODY]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
for p in BODY.data.polygons: p.use_smooth = True
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(A.out + '_rig.blend'))

# ---- The animation library, by bone direction -----------------------------------------------
# Arms, legs and fingers copy the source bone's own direction and roll, so a T-posed
# source drives an A-posed body; every other bone copies its turn from rest.
def main_child(b):
    k = [c for c in b.children]
    for w in ('Spine', 'Neck', 'HeadTop'):
        for c in k:
            if w in c.name: return c
    f = [c for c in k if 'Hand' in c.name]
    return f if 'Hand' in b.name and f and not re.search(r'\d$', b.name) else (k[0] if k else None)


def conv(arm, b):
    """Convention frame of a rest bone (Y along it, Z forward) in world axes."""
    Wm = arm.matrix_world; c = main_child(b); h = Wm @ b.head_local
    if isinstance(c, list): c = [x for x in c if 'Thumb' not in x.name]; t = sum((Wm @ x.head_local for x in c), Vector()) / len(c)
    elif c: t = Wm @ c.head_local
    else: t = h + (h - Wm @ b.parent.head_local)
    d = (t - h).normalized(); return rig.frame(d, rig.frame_ref('x', d))


ABS = re.compile(r'(Arm|ForeArm|UpLeg|Leg|Hand|Hand(Index|Middle|Ring|Pinky|Thumb)\d)$')
key = lambda n: n.replace('.', ':').split(':')[-1].replace('mixamorig', '')
rot = lambda m: m.to_3x3().normalized()
order = []
def walk(b): order.append(b); [walk(c) for c in b.children]
[walk(b) for b in ARM.data.bones if not b.parent]
restT = {b.name: b.matrix_local.copy() for b in order}; convT = {b.name: conv(ARM, b) for b in order}
ARM.animation_data_create()


def put(name, frames, S):
    """frames: [{key: world matrix}] of a source whose rest is S = {key: (rest world 3x3, convention 3x3)}, hips rest S['_h']."""
    act = bpy.data.actions.new(name); act.use_fake_user = True; ARM.animation_data.action = act
    hipT = restT[order[0].name].translation; k = hipT.z / S['_h'].z; last = {}
    for i, f in enumerate(frames):
        posed = {}
        for b in order:
            n = key(b.name); pr = b.parent; rel = restT[pr.name].inverted() @ restT[b.name] if pr else restT[b.name]
            M_ = posed[pr.name] @ rel if pr else rel.copy()
            if n in S and n in f:
                D_ = rot(f[n]) @ S[n][0].transposed()
                Q = (D_ @ S[n][1] @ convT[b.name].transposed() if ABS.search(n) else D_) @ rot(restT[b.name])
                loc = M_.translation.copy() if pr else hipT + (f[n].translation - S['_h']) * k
                M_ = Matrix.Translation(loc) @ Q.to_4x4()
            posed[b.name] = M_; pb = ARM.pose.bones[b.name]; B_ = (posed[pr.name] @ rel).inverted() @ M_ if pr else rel.inverted() @ M_
            q = B_.to_quaternion(); pb.rotation_mode = 'QUATERNION'
            if b.name in last and last[b.name].dot(q) < 0: q.negate()
            last[b.name] = q; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=i)
            if not pr: pb.location = B_.translation; pb.keyframe_insert('location', frame=i)
    ARM.animation_data.action = None


def rest_of(arm):
    S = {key(b.name): (rot(arm.matrix_world @ b.matrix_local), conv(arm, b)) for b in arm.data.bones}
    S['_h'] = next(arm.matrix_world @ b.head_local for b in arm.data.bones if key(b.name) == 'Hips'); return S


for f in [x for x in A.lib.split(',') if x]:
    had = set(sc.objects); ha = set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=os.path.abspath(f), guess_original_bind_pose=True)
    new = [o for o in sc.objects if o not in had]; src = next(o for o in new if o.type == 'ARMATURE')
    ad_ = src.animation_data or src.animation_data_create(); [setattr(t, 'mute', True) for t in ad_.nla_tracks]
    # Tripo sources can face any way: turn the source so its shoulder line points left (+X).
    at = {key(b.name): src.matrix_world @ b.head_local for b in src.data.bones}; ln = at['LeftArm'] - at['RightArm']
    turn_ = -math.atan2(ln.y, ln.x); src.matrix_world = Matrix.Rotation(turn_, 4, 'Z') @ src.matrix_world; bpy.context.view_layer.update()
    log('source turned %.0f deg' % math.degrees(turn_)); S = rest_of(src)
    for a in [a for a in bpy.data.actions if a not in ha]:
        nm = re.sub(r'\.\d+$', '', a.name); ad_.action = a
        if getattr(a, 'slots', None): ad_.action_slot = a.slots[0]
        fr = []
        for i in range(int(round(a.frame_range[0])), int(round(a.frame_range[1])) + 1):
            sc.frame_set(i); fr.append({key(b.name): src.matrix_world @ b.matrix for b in src.pose.bones})
        if nm == 'dig': continue
        put('L_' + nm, fr, S); log('library clip', nm, len(fr), 'frames')
    ad_.action = None
    for a in [a for a in bpy.data.actions if a not in ha and not a.name.startswith('L_')]: bpy.data.actions.remove(a)
    for o in new: bpy.data.objects.remove(o)
if native:
    S = rest_of(ARM)
    for n, fr in native.items(): put(n, [{key(k): m for k, m in f.items()} for f in fr], S); log('native clip', n, len(fr))
for b in ARM.pose.bones: b.matrix_basis = Matrix.Identity(4)
sc.frame_set(0)
for a in bpy.data.actions:
    t = ARM.animation_data.nla_tracks.new(); t.name = a.name; st = t.strips.new(a.name, 0, a); st.name = a.name
sel([ARM, BODY], ARM)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(A.out + '_src.glb'), export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS',
                          export_force_sampling=True, export_skins=True, export_rest_position_armature=True, export_def_bones=False)
json.dump(R_, open(A.out + '_rig.json', 'w'), indent=1)
log('done', A.out, {k: v for k, v in R_.items() if k != 'joints'})
