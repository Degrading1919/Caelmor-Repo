# EXPERIMENT (character rigging lab): two clip repairs, baked per body by lab_import.py.
#   second_hand(): closes the left hand onto the haft wherever a two-handed swing means it to
#                  be there, and lets go where the source take does.
#   bow_draw():    an original standing bow shot (raise, draw to the jaw, hold, loose, lower).
#                  It replaces Tripo's `shoot`, which is a kneeling rifle pose.
# Blender axes: Z up, the body faces -Y, its left is +X. Positions in metres, armature space.
import math
import bpy
from mathutils import Matrix, Quaternion, Vector

Z = Vector((0, 0, 1))
ease = lambda x: (lambda c: c * c * (3 - 2 * c))(min(1.0, max(0.0, x)))
turn = lambda a, b: a.rotation_difference(b).to_matrix()
rot = lambda deg, ax: Matrix.Rotation(math.radians(deg), 3, ax)


def frame(along, thumb):
    """A hand's frame: Z exactly along the haft channel toward the thumb, Y along the hand."""
    z = thumb.normalized(); y = (along - z * along.dot(z)).normalized(); return Matrix((y.cross(z), y, z)).transposed()


def elbow(S, W, a, c, pole):
    """Two-bone solve: the elbow, and the wrist pulled inside the arm's reach."""
    to = W - S; D = min(to.length, (a + c) * .995); u = to.normalized(); W = S + u * D
    p = pole - u * pole.dot(u); p.normalize(); x = (a * a - c * c + D * D) / (2 * D)
    return S + u * x + p * math.sqrt(max(0, a * a - x * x)), W


class Rig:
    def __init__(self, arm, lab):
        self.arm = arm; self.B = arm.data.bones; self.lab = lab; self.R = {b.name: b.matrix_local.to_3x3() for b in self.B}; self.H = {b.name: b.head_local.copy() for b in self.B}
        at, d = Vector(lab['haft']['at']), Vector(lab['haft']['dir'])
        self.at = {'R': Vector((-abs(at.x), at.y, at.z)), 'L': Vector((abs(at.x), at.y, at.z))}; self.dir = {'R': d, 'L': Vector((-d.x, d.y, d.z))}

    def finger(self, side, pose, inv):
        return {inv[('Right' if side == 'R' else 'Left') + 'Hand' + k]: Matrix(m) for k, m in self.lab[pose]['world_turn'][side].items()}

    def key(self, name, D, Dp, f):
        """Key one bone from its world turn D and its parent's Dp (both relative to rest)."""
        R = self.R[name]; pb = self.arm.pose.bones[name]; pb.rotation_mode = 'QUATERNION'; q = (R.transposed() @ Dp.transposed() @ D @ R).to_quaternion()
        if pb.rotation_quaternion.dot(q) < 0: q.negate()
        pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f)


def second_hand(arm, lab, inv, name, along=.115, near=.17, far=.30, log=print):
    r = Rig(arm, lab); sc = bpy.context.scene; ad = arm.animation_data; act = bpy.data.actions.get(name)
    if not act: return None
    mute = [(t, t.mute) for t in ad.nla_tracks]
    for t, _ in mute: t.mute = True
    ad.action = act
    if getattr(act, 'slots', None): ad.action_slot = act.slots[0]
    f0, f1 = (int(round(x)) for x in act.frame_range); names = ('shoulder_L', 'upperarm_L', 'forearm_L', 'hand_L', 'hand_R'); F = []; fin = r.finger('L', 'haft', inv)
    for f in range(f0, f1 + 1):
        sc.frame_set(f); P = {n: arm.pose.bones[n].matrix.copy() for n in names}; D = {n: P[n].to_3x3().normalized() @ r.R[n].transposed() for n in names}; X = {n: P[n].translation.copy() for n in names}
        p = X['hand_R'] + D['hand_R'] @ (r.at['R'] - r.H['hand_R']); d = (D['hand_R'] @ r.dir['R']).normalized(); g = X['hand_L'] + D['hand_L'] @ (r.at['L'] - r.H['hand_L']); v = g - p; off = (v - d * v.dot(d)).length
        F.append({'f': f, 'D': D, 'X': X, 'p': p, 'd': d, 'off': off, 'q': {n: arm.pose.bones[n].rotation_quaternion.copy() for n in fin}})
    n = len(F); w = [1 - ease((x['off'] - near) / (far - near)) for x in F]; k = max(2, round(.07 * sc.render.fps))
    for _ in range(2): w = [sum(w[max(0, i - k):i + k + 1]) / len(w[max(0, i - k):i + k + 1]) for i in range(n)]
    solid = [i for i in range(n) if F[i]['off'] < near]; lo, hi = (solid[0], solid[-1]) if solid else (0, -1)
    w = [1.0 if lo <= i <= hi else x for i, x in enumerate(w)]
    for i in range(n):                                  # ramps into and out of the held stretch
        if i < lo: w[i] = max(w[i], ease(1 - (lo - i) / (4 * k)))
        elif i > hi: w[i] = max(w[i], ease(1 - (i - hi) / (4 * k)))
    a, c = (r.H['forearm_L'] - r.H['upperarm_L']).length, (r.H['hand_L'] - r.H['forearm_L']).length

    def solve(x, wt, phi):
        D, X = x['D'], x['X']; G = turn((D['hand_L'] @ r.dir['L']).normalized(), x['d']) @ D['hand_L']; G = Matrix.Rotation(phi, 3, x['d']) @ G
        Hd = D['hand_L'].to_quaternion().slerp(G.to_quaternion(), wt).to_matrix(); goal = x['p'] + x['d'] * along; W = X['hand_L'].lerp(goal - G @ (r.at['L'] - r.H['hand_L']), wt)
        S = X['upperarm_L']; E, W = elbow(S, W, a, c, X['forearm_L'] - S); U = turn((X['forearm_L'] - S).normalized(), (E - S).normalized()) @ D['upperarm_L']
        f = U @ D['upperarm_L'].transposed() @ D['forearm_L']; f = turn((f @ (r.H['hand_L'] - r.H['forearm_L'])).normalized(), (W - E).normalized()) @ f
        miss = (W + Hd @ (r.at['L'] - r.H['hand_L']) - goal).length; bend = (W - E).angle(Hd @ (r.R['hand_L'] @ Vector((0, 1, 0)))); return U, f, Hd, miss, bend
    held = [i for i in range(n) if w[i] > .99]; best = min((sum(solve(F[i], 1, math.radians(p))[4] ** 2 for i in held[::4]) + .1 * math.radians(p) ** 2 * len(held[::4]), p) for p in range(-90, 91, 10))[1] if held else 0
    miss, bend = [], []
    for i, x in enumerate(F):
        U, f, Hd, ms, bd = solve(x, w[i], math.radians(best)); fr = x['f']
        r.key('upperarm_L', U, x['D']['shoulder_L'], fr); r.key('forearm_L', f, U, fr); r.key('hand_L', Hd, f, fr)
        for b, m in fin.items():
            R = r.R[b]; q = x['q'][b].slerp((R.transposed() @ m @ R).to_quaternion(), w[i]); pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=fr)
        if w[i] > .99: miss.append(ms); bend.append(math.degrees(bd))
    ad.action = None
    for t, m in mute: t.mute = m
    for pb in arm.pose.bones: pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0)
    before = [F[i]['off'] * 100 for i in held]; rep = {'held_s': [round(held[0] / sc.render.fps, 2), round(held[-1] / sc.render.fps, 2)], 'off_haft_cm_before': [round(sum(before) / len(before), 1), round(max(before), 1)], 'after_cm_mean_max': [round(100 * sum(miss) / len(miss), 1), round(100 * max(miss), 1)], 'wrist_bend_deg_max': round(max(bend)), 'roll_deg': best} if held else None
    log('[lab_clips] second hand', name, rep); return rep


# Seconds: bow up, start of draw, full draw, loose, start lowering, end.
BOW = (.34, .30, .95, 1.25, 1.5, 2.0)


def bow_draw(arm, lab, inv, clips, name='bow', log=print):
    r = Rig(arm, lab); H, B = r.H, r.B; ad = arm.animation_data; act = bpy.data.actions.new(name); ad.action = act; fps = clips.FPS; up, d0, d1, loose, low, end = BOW
    fin = {s: r.finger(s, 'haft', inv) for s in 'LR'}; fist = r.finger('R', 'fist', inv); par = {b.name: b.parent.name if b.parent else None for b in B}; order = [b.name for b in clips._order(B)]; fwd = Vector((0, -1, 0)); rep = {}
    rest = {s: frame(r.R['hand_' + s] @ Vector((0, 1, 0)), r.dir[s]) for s in 'LR'}; ax = {b: (H[c] - H[b]).normalized() for s in 'LR' for b, c in (('upperarm_' + s, 'forearm_' + s), ('forearm_' + s, 'hand_' + s))}
    for i in range(round(end * fps) + 1):
        t = i / fps; raised = ease(t / up) * (1 - ease((t - low) / (end - low))); draw = ease((t - d0) / (d1 - d0)) if t < loose else 0; after = ease((t - loose) / .07) * (1 - ease((t - low) / .3)); breath = .4 * math.sin(math.pi * min(1, t / loose))
        yaw = -62 - 14 * raised; D = {n: None for n in order}
        D['hips'] = rot(-55, 'Z'); D['spine'] = rot((yaw - 55) / 2, 'Z') @ rot(2, 'X'); D['chest'] = rot(yaw - 3 * draw, 'Z') @ rot(-2 * draw + breath, 'X'); D['neck'] = rot(-34, 'Z') @ rot(3, 'X'); D['head'] = rot(-10, 'Z') @ rot(7 * (1 - raised) + 1, 'X')
        for s, k, fy in (('L', 1, -30), ('R', -1, -80)):                       # feet apart along the line of the shot
            D['thigh_' + s] = rot(-55, 'Z') @ rot(-11 * k, 'Y') @ rot(-7, 'X'); D['shin_' + s] = rot((fy - 55) / 2, 'Z') @ rot(-11 * k, 'Y') @ rot(7, 'X'); D['foot_' + s] = rot(fy, 'Z')
            if 'toe_' + s in B: D['toe_' + s] = D['foot_' + s]
        D['shoulder_L'] = D['chest'] @ rot(-3 * raised, 'Y'); D['shoulder_R'] = D['chest'] @ rot(-5 * draw, 'Z')
        X = {}
        def place(off):
            for n in order:
                p = par[n]
                if D[n] is None: D[n] = D[p] if p else Matrix.Identity(3)
                X[n] = X[p] + D[p] @ (H[n] - H[p]) if p else H[n] + off
        fixed = dict(D); place(Vector()); foot = [(X['foot_' + s] - H['foot_' + s]).z for s in 'LR']; mid = (X['foot_L'] + X['foot_R']) / 2; off = Vector((-mid.x, H['foot_L'].y - mid.y, -min(foot))); D.update(fixed); place(off)
        for n in ('spine1', 'spine2'):
            if n in B and D[n] is None: D[n] = D['spine']
        # The string hand's anchor: fist against the right side of the jaw.
        A = X['head'] + D['head'] @ Vector((-.08, -.075, -.022)); S = X['upperarm_L']; arm_l = (H['forearm_L'] - H['upperarm_L']).length + (H['hand_L'] - H['forearm_L']).length; wr = (rest['L'].transposed() @ (r.at['L'] - H['hand_L']))
        lift = frame(fwd, Z); u = (Vector((S.x * .5 + A.x * .5, S.y - 1.2, A.z)) - A).normalized(); tilt = 1 - raised
        aim = frame(u, Z); hand = aim @ wr; lo2, hi2 = .2, 1.2
        for _ in range(24): m = (lo2 + hi2) / 2; lo2, hi2 = (m, hi2) if (A + u * m - hand - S).length < arm_l * .965 else (lo2, m)
        Gup = A + u * lo2; down = Vector((.1, -.80, -.60)).normalized(); Glow = S + Vector((-.10, -.30, -.42)); al = down.lerp(u, raised).normalized(); th = Vector((-.35, -.45, .82)).lerp(Z, raised); F = frame(al, th); G = Glow.lerp(Gup, raised)
        goal = {'L': (G, F)}; brace = G - al * .19; end_draw = Gup - u * lo2 + -u * .05 * after
        R_ = brace.lerp(A, draw) if t < loose else A.lerp(A - u * .06 + Vector((-.03, 0, -.01)), after) if t < low else (A - u * .06 + Vector((-.03, 0, -.01))).lerp(brace, ease((t - low) / (end - low)))
        goal['R'] = (R_, frame(al.lerp(u, draw), th))
        for s in 'LR':
            q, Fr = goal[s]; Hd = Fr @ rest[s].transposed(); W = q - Hd @ (r.at[s] - H['hand_' + s]); ua, fa, ha = 'upperarm_' + s, 'forearm_' + s, 'hand_' + s; S = X[ua]
            pole = Vector((.45, .1, -.6)) if s == 'L' else Vector((-.55, .55, -.5)).lerp(Vector((-.45, 1, .35)), max(draw, after)); E, W = elbow(S, W, (H[fa] - H[ua]).length, (H[ha] - H[fa]).length, pole); ud, fd = (E - S).normalized(), (W - E).normalized()
            U = turn((D['shoulder_' + s] @ ax[ua]).normalized(), ud) @ D['shoulder_' + s]; f = turn((U @ ax[fa]).normalized(), fd) @ U
            a0, b0 = f @ r.dir[s], Hd @ r.dir[s]; a0 -= fd * a0.dot(fd); b0 -= fd * b0.dot(fd); tw = a0.angle(b0) * (1 if a0.cross(b0).dot(fd) > 0 else -1)
            U = Matrix.Rotation(tw * .45, 3, ud) @ U; f = turn((U @ ax[fa]).normalized(), fd) @ U; a0 = f @ r.dir[s]; a0 -= fd * a0.dot(fd); tw = a0.angle(b0) * (1 if a0.cross(b0).dot(fd) > 0 else -1); f = Matrix.Rotation(tw * .7, 3, fd) @ f
            D[ua], D[fa], D[ha] = U, f, Hd
            if abs(t - (d1 + .1)) < .5 / fps: rep[s] = {'elbow_deg': round(math.degrees(math.pi - ud.angle(fd))), 'wrist_bend_deg': round(math.degrees(fd.angle(Hd @ (r.R[ha] @ Vector((0, 1, 0)))))), 'miss_cm': round(100 * (W + Hd @ (r.at[s] - H[ha]) - q).length, 1)}
        opened = ease((t - loose) / .06) * (1 - ease((t - low) / .35))
        for n in order:
            if n in D and (n in clips.rig.NAMES):
                r.key(n, D[n], D[par[n]] if par[n] else Matrix.Identity(3), i)
        pb = arm.pose.bones['hips']; pb.location = r.R['hips'].transposed() @ off; pb.keyframe_insert('location', frame=i)
        for s in 'LR':
            for b, m in fin[s].items():
                R = r.R[b]; g = (R.transposed() @ m @ R).to_quaternion()
                if s == 'R': g = g.slerp((R.transposed() @ fist[b] @ R).to_quaternion(), .45) if b in fist else g; g = Quaternion().slerp(g, 1 - .85 * opened)
                pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = g; pb.keyframe_insert('rotation_quaternion', frame=i)
        if abs(t - (d1 + .1)) < .5 / fps: rep['draw_cm'] = round(100 * (G - goal['R'][0]).length)
    clips.push(arm, act, name)
    for pb in arm.pose.bones: pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0)
    log('[lab_clips] bow', rep); return {'loop': False, 'duration': round(end * fps) / fps, 'impact': loose / end}
