# The shared Caelmor clip set, authored procedurally and baked onto any body on
# the Caelmor rig (tools/char/rig.py): idle, walk, run, attack (a one-hand chop),
# hit (a recoil, played additively), guard.
#
# Retargeting is built in: poses are bone orientations in the rig's frame
# convention (rig.py), computed by forward kinematics from the canonical
# standing frames, and the legs are solved per body with its own thigh, shin,
# ankle and foot lengths. So the same clip moves a T-posed or A-posed body,
# long- or short-legged, with the feet planted.
#
# Gait: a port of core/anim.js gait() and legs(). A cycle covers two steps; a
# foot in stance moves back at exactly the ground speed. walk is authored at
# 3 m/s and run at 5.5 m/s (the host's speeds); each clip is one cycle, and the
# runtime (kit/body.js) advances its phase by speed / stride, with the stride
# stored in the GLB, so the feet stay planted at any speed. The run is upright:
# hip near standing height, half the cycle airborne (duty 0.25), the heel kicking
# up behind before the knee drives through, arms pumping against the legs.
#
# Used by import_body.py:  clips.bake(arm_obj, names)
import math
from math import sin, cos, exp, pi, sqrt, atan2, acos, asin
from mathutils import Vector, Matrix, Quaternion
import rig

TAU = 2 * pi
ease = lambda x: 0 if x <= 0 else 1 if x >= 1 else x * x * (3 - 2 * x)
mix = lambda a, b, t: a + (b - a) * t
clamp = lambda x, a, b: a if x < a else b if x > b else x

FPS = 60
WALK_V, RUN_V = 3.0, 5.5


# ---- Gait (core/anim.js) --------------------------------------------------------
def step_length(v):
    run = ease((v - 3.6) / 1.6)
    return min(1.6, mix(0.38 + 0.155 * v, 0.5 + 0.19 * v, run))


def gait(v):
    run = ease((v - 3.6) / 1.6); L = step_length(v); S = 2 * L
    duty = mix(0.47, 0.25, run); sweep = duty * S
    return dict(S=S, duty=duty, sweep=sweep, run=run, front=mix(0.33, 0.28, run) * sweep,
                lift=mix(0.085, 0.34, run), hip=mix(0.855, 0.85, run), bob=mix(0.012, 0.014, run))


# ---- Body measurements ----------------------------------------------------------
def measure(arm):
    B = arm.data.bones
    h = lambda n: B[n].head_local.copy()
    M = {}
    M['stand'] = (h('thigh_L').z + h('thigh_R').z) / 2
    M['thigh'] = (h('shin_L') - h('thigh_L')).length
    M['shin'] = (h('foot_L') - h('shin_L')).length
    M['sole'] = h('foot_L').z
    toe = h('toe_L') if 'toe_L' in B else B['foot_L'].tail_local
    M['ball'] = max(0.08, (toe - h('foot_L')).length * 0.85)
    M['hipx'] = abs(h('thigh_L').x)
    return M


# ---- Leg solve (core/anim.js legs()) --------------------------------------------
def leg(M, G, q, hip, g=1.0):
    """Angles for one leg at foot phase q in [-0.5, 0.5): (thigh, knee, foot) pitch
    in the rig convention (+ forward / toe up) and the ankle's forward offset."""
    THIGH, SHIN, SOLE, BALL = M['thigh'], M['shin'], M['sole'], M['ball']
    REACH = (THIGH + SHIN) * 0.997
    half = G['duty'] / 2
    lift = pitch = 0.0
    back = G['front'] - G['sweep']
    if abs(q) <= half:
        toe = G['front'] - (q + half) / G['duty'] * G['sweep']
    else:
        a = ((q - half) if q > 0 else (q + 1 - half)) / (1 - G['duty'])
        k = ease(mix(a, a * a * (1.6 - 0.6 * a), G['run']))
        toe = back + (G['front'] - back) * k
        lift = G['lift'] * sin(pi * a ** mix(1, 0.7, G['run']))
        pitch = G['run'] * 0.55 * sin(pi * min(1, a * 1.6)) - (1 - G['run']) * 0.18 * ease((a - 0.7) / 0.3)
    toe *= g; lift *= g
    roll = 0.0
    hh = hip - SOLE - lift
    if toe * toe + hh * hh > REACH * REACH:
        if toe < 0:
            e = min(BALL * 0.95, hh - sqrt(max(0, REACH * REACH - toe * toe)))
            hh -= e; roll = asin(clamp(e / BALL, -1, 1)); pitch += roll
        else:
            toe = sqrt(max(0, REACH * REACH - hh * hh))
    dx = sqrt(hh * hh + toe * toe)
    bend = acos(clamp((dx * dx - THIGH * THIGH - SHIN * SHIN) / (2 * THIGH * SHIN), -1, 1))
    swing = -atan2(toe, hh) - atan2(SHIN * sin(bend), THIGH + SHIN * cos(bend))
    # anim.js (three.js axes) -> rig convention: thigh = -swing, knee = -bend,
    # foot = -(foot.rotation.x) relative to the shin = swing + bend - pitch.
    return -swing, -bend, swing + bend - pitch * g, roll * g


# ---- Poses ------------------------------------------------------------------------
# A pose: {'off': Vector (world offset of the hips, metres), bone: (x, y, z) angles}.
def stand_pose(M):
    return {'off': Vector((0, 0, 0))}


def arms_rest(P, abd=0.15, bend=0.24, back=0.06):
    for s, k in (('L', 1), ('R', -1)):
        P['upperarm_' + s] = (-back, 0, k * abd)
        P['forearm_' + s] = (bend, 0, 0)
        P['hand_' + s] = (0.05, 0, 0)


def standing_legs(P, M, hip, g=0.0):
    G = gait(1.0)
    for s in 'LR':
        th, kn, ft, _ = leg(M, G, 0.0, hip, g)
        P['thigh_' + s] = (th, 0, 0); P['shin_' + s] = (kn, 0, 0); P['foot_' + s] = (ft, 0, 0)


def idle(M, t):
    """t in seconds over two breaths (5.71 s)."""
    b = t * 2.2
    P = stand_pose(M)
    rise = 0.004 * sin(b)
    hip = M['stand'] - 0.006 + rise
    P['off'] = Vector((0, 0, hip - M['stand']))
    standing_legs(P, M, hip)
    sway = 0.5 * sin(t * TAU / 5.712)
    P['hips'] = (0.02, 0.0, 0.0)
    P['spine'] = (0.01 - 0.006 * sin(b), 0.02 * sway, 0.01 * sway)
    P['chest'] = (-0.012 * sin(b), 0.01 * sway, 0)
    P['neck'] = (0.03, 0, 0)
    P['head'] = (0.03 + 0.02 * cos(b * 0.74), -0.12 * sway, 0)
    arms_rest(P, 0.16, 0.26 + 0.02 * sin(b), 0.04 - 0.02 * sin(b))
    P['shoulder_L'] = (0, 0, 0.02 * sin(b)); P['shoulder_R'] = (0, 0, -0.02 * sin(b))
    return P


def locomotion(M, c, v):
    """Gait at cycle phase c in [0, 1) and authored speed v."""
    G = gait(v)
    run = G['run']
    sprint = ease((v - 3.9) / 1.4)
    k = M['stand'] / 0.861
    feet = []
    for s, kk in (('L', 1), ('R', -1)):
        ph = (c + (0 if kk > 0 else 0.5)) % 1
        feet.append((s, kk, ph - 1 if ph > 0.5 else ph))
    half = G['duty'] / 2
    sup = 0
    for _, _, q in feet:
        if abs(q) <= half: sup = max(sup, cos(pi / 2 * q / half))
    stride = G['hip'] + G['bob'] * mix(2 * sup - 1.2, 0.7 - 1.7 * sup, run)
    hip = M['stand'] - (0.861 - stride) * k
    P = {'off': Vector((0, 0, hip - M['stand']))}
    u = c * TAU
    for s, kk, q in feet:
        th, kn, ft, roll = leg(M, G, q, hip)
        P['thigh_' + s] = (th, 0, 0); P['shin_' + s] = (kn, 0, 0); P['foot_' + s] = (ft, 0, 0)
        P['toe_' + s] = (roll, 0, 0)          # the toes stay on the ground as the heel lifts
        # Arms swing against the legs: this side's arm is furthest back as this foot lands.
        A = mix(0.32, 0.72, run); sw = A * cos(TAU * (q + half)); fwd = max(0, -sw / A)
        P['upperarm_' + s] = (-(sw - 0.04 - 0.1 * run), 0, kk * mix(0.15, 0.1, run))
        P['forearm_' + s] = (mix(0.26, 1.38, run) + mix(0.18, 0.32, run) * fwd, 0, 0)
        P['hand_' + s] = (mix(0.05, 0.15, run), 0, 0)
    lean = mix(0.05, 0.04, run) + 0.1 * sprint
    P['hips'] = (lean * 0.6, 0, 0)
    P['spine'] = (lean * 0.3, 0.06 * sin(u), 0.012 * sin(u))
    P['chest'] = (lean * 0.15, 0.05 * sin(u), 0)
    P['neck'] = (0.02 - 0.04 * sprint, -0.04 * sin(u), 0)
    P['head'] = (0.03 - 0.05 * sprint, -0.04 * sin(u), 0)
    return P, G


def attack(M, a):
    """One-hand overhead chop with the right hand, a in [0, 1] over 0.5 s (anim.js strike)."""
    up = ease(a / 0.38) if a < 0.38 else 1 - ease((a - 0.38) / 0.25)
    down = 0 if a < 0.38 else ease((a - 0.38) / 0.2) * (1 - ease((a - 0.7) / 0.3))
    P = {}
    yaw = -0.32 * (up - down)
    P['spine'] = (0.1 * down - 0.04 * up, yaw * 0.55, 0)
    P['chest'] = (0.08 * down - 0.04 * up, yaw * 0.45, 0)
    P['neck'] = (0.02, -yaw * 0.3, 0)
    P['head'] = (0.06 * down, -yaw * 0.4, 0)
    P['upperarm_R'] = (2.35 * up - 0.55 * down + 0.5 * down * (1 - up), 0, -0.25 * up - 0.12)
    P['forearm_R'] = (0.5 * up + 0.2 + 0.9 * up * (1 - down), 0, 0)
    P['hand_R'] = (-0.3 * up + 0.35 * down, 0, 0)
    P['upperarm_L'] = (0.35 * up + 0.1, 0, 0.18)
    P['forearm_L'] = (0.7 + 0.3 * up, 0, 0)
    P['hand_L'] = (0.05, 0, 0)
    P['shoulder_R'] = (0, 0, 0.08 * up)
    return P


def hit(M, t):
    """Recoil when struck, t seconds (0.6 s); played additively over the current clip."""
    k = exp(-t * 7) * sin(min(pi, t * 14))
    P = {}
    P['spine'] = (-0.2 * k, 0, 0.04 * k)
    P['chest'] = (-0.14 * k, 0, 0)
    P['neck'] = (-0.1 * k, 0, 0)
    P['head'] = (-0.16 * k, 0.05 * k, 0)
    for s, kk in (('L', 1), ('R', -1)):
        P['upperarm_' + s] = (0.25 * k, 0, kk * 0.15 * k)
        P['forearm_' + s] = (0.35 * k, 0, 0)
    return P


def guard(M, t):
    b = t * 2.6
    P = {}
    hip = M['stand'] - 0.04 + 0.004 * sin(b)
    P['off'] = Vector((0, 0, hip - M['stand']))
    standing_legs(P, M, hip)
    P['hips'] = (0.06, 0, 0)
    P['spine'] = (0.05, -0.1, 0); P['chest'] = (0.03, -0.06, 0); P['head'] = (-0.06, 0.16, 0)
    for s, kk in (('L', 1), ('R', -1)):
        P['upperarm_' + s] = (0.55 + 0.02 * sin(b), 0, kk * 0.2)
        P['forearm_' + s] = (1.05, 0, 0)
        P['hand_' + s] = (0.1, 0, 0)
    return P


# ---- FK and baking ------------------------------------------------------------------
def delta(e):
    x, y, z = e
    return Matrix.Rotation(x, 3, 'X') @ Matrix.Rotation(y, 3, 'Y') @ Matrix.Rotation(z, 3, 'Z')


def cparent(arm, name):
    p = rig.PARENT.get(name)
    while p and p not in arm.data.bones:
        p = rig.PARENT.get(p)
    return p


def orientations(arm, P):
    """Armature-space rotation (3x3) of each Caelmor bone for pose P."""
    Q = {}
    S = standing(arm)
    for name in rig.NAMES:
        if name not in S: continue
        d = delta(P.get(name, (0, 0, 0)))
        par = cparent(arm, name)
        if par is None or name.startswith('thigh'):
            # The root, and the thighs: in the world frame (legs do not follow the pelvis lean).
            Q[name] = S[name] @ d
        else:
            Q[name] = Q[par] @ S[par].transposed() @ S[name] @ d
    return Q


_standing = {}


def standing(arm):
    key = arm.name
    if key not in _standing:
        _standing[key] = {n: rig.standing_frame(n, arm.data.bones[n].matrix_local.to_3x3()) for n in rig.NAMES if n in arm.data.bones}
    return _standing[key]


def bake_pose(arm, P, frame, keyed):
    """Key the Caelmor bones of `arm` (basis transforms) for pose P at `frame`."""
    bones = arm.data.bones
    Q = orientations(arm, P)
    rest = {b.name: b.matrix_local.to_3x3() for b in bones}
    posed = {}
    for b in _order(bones):
        R = rest[b.name]
        pr = b.parent
        if b.name in Q:
            posed[b.name] = Q[b.name]
        else:
            posed[b.name] = (posed[pr.name] @ rest[pr.name].transposed() @ R) if pr else R
        if b.name not in keyed: continue
        if pr:
            Bm = R.transposed() @ rest[pr.name] @ posed[pr.name].transposed() @ posed[b.name]
        else:
            Bm = R.transposed() @ posed[b.name]
        pb = arm.pose.bones[b.name]
        q = Bm.to_quaternion()
        if pb.rotation_quaternion.dot(q) < 0: q.negate()
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = q
        pb.keyframe_insert('rotation_quaternion', frame=frame, group=b.name)
        if pr is None:
            off = P.get('off', Vector((0, 0, 0)))
            pb.location = R.transposed() @ off
            pb.keyframe_insert('location', frame=frame, group=b.name)


def _order(bones):
    out = []
    def walk(b):
        out.append(b)
        for c in b.children: walk(c)
    for b in bones:
        if b.parent is None: walk(b)
    return out


UPPER = ['spine', 'chest', 'neck', 'head', 'shoulder_L', 'shoulder_R', 'upperarm_L', 'forearm_L', 'hand_L', 'upperarm_R', 'forearm_R', 'hand_R']


def bake(arm, names=('idle', 'walk', 'run', 'attack', 'hit', 'guard')):
    """Author each clip as an action in its own NLA track. Returns clip metadata."""
    import bpy
    M = measure(arm)
    M['has'] = set(b.name for b in arm.data.bones)
    have = [n for n in rig.NAMES if n in arm.data.bones]
    ad = arm.animation_data or arm.animation_data_create()
    meta = {}
    scene = bpy.context.scene
    scene.render.fps = FPS
    for name in names:
        act = bpy.data.actions.new(name)
        ad.action = act
        # Keys on whole frames; a loop's last frame repeats its first, so the
        # clip's duration is exactly one cycle.
        if name in ('walk', 'run'):
            v = WALK_V if name == 'walk' else RUN_V
            G = gait(v)
            n = max(24, round(G['S'] / v * FPS))
            for i in range(n + 1):
                P, _ = locomotion(M, (i % n) / n, v)
                bake_pose(arm, P, i, have)
            meta[name] = {'loop': True, 'duration': n / FPS, 'speed': v, 'stride': G['S']}
        else:
            fn, dur, loop, keyed, step = {
                'idle': (idle, 5.712, True, have, 4),
                'guard': (guard, 2.416, True, have, 4),
                'attack': (lambda M, t: attack(M, t / 0.5), 0.5, False, [b for b in UPPER if b in have], 1),
                'hit': (hit, 0.6, False, [b for b in UPPER if b in have], 1),
            }[name]
            n = round(dur * FPS)
            for i in list(range(0, n, step)) + [n]:
                t = (i % n if loop else i) / FPS
                bake_pose(arm, fn(M, t), i, keyed)
            meta[name] = {'loop': loop, 'duration': n / FPS}
            if name == 'attack': meta[name]['upper'] = True
            if name == 'hit': meta[name]['additive'] = True
        push(arm, act, name)
    # Leave the rig in its rest pose.
    for pb in arm.pose.bones:
        pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    return meta


def push(arm, act, name):
    ad = arm.animation_data
    for fc in _fcurves(act):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    tr = ad.nla_tracks.new(); tr.name = name
    st = tr.strips.new(name, int(act.frame_range[0]), act)
    st.name = name
    tr.mute = False
    ad.action = None


def _fcurves(act):
    if hasattr(act, 'fcurves') and not hasattr(act, 'layers'):
        return list(act.fcurves)
    out = []
    for layer in getattr(act, 'layers', []):
        for strip in layer.strips:
            for cb in getattr(strip, 'channelbags', []):
                out.extend(cb.fcurves)
    if not out and hasattr(act, 'fcurves'):
        out = list(act.fcurves)
    return out
