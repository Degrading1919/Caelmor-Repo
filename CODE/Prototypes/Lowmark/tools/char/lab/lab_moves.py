# EXPERIMENT (character rigging lab): original weapon-handling clips, keyed as a few poses and baked per body.
#   Called by lab_import.py. Every move is a table of keys; between keys all channels follow a
#   curve that settles at turning points and flows through the rest (monotone cubic).
# RuneScape reference for the grouping only: weapon categories share attack styles (stab, slash, crush)
# and one set of animations (oldschool.runescape.wiki/w/Combat_Options). The moves are Caelmor's own.
#
# Positions are (right, forward, up) in metres on the 1.705 m male, from the middle of the shoulders, and
# scale with arm length. Directions use the same axes. A key holds only what changes.
#   R   main grip      dir  haft or blade toward its tip      edge  the way the knuckles face
#   on  left hand's place along the haft (None: free)         L, Ldir, Ledge  the free left hand
#   hip (right, forward, up) shift    turn  hips, chest yaw to the left    lean  forward, to the right
#   fL, fR  feet (right, forward, yaw to the left)            lift  (left, right) heel height
import math
import bpy
from mathutils import Matrix, Quaternion, Vector
from lab_clips import Rig, frame, elbow, turn, rot

Z = Vector((0, 0, 1))
HAFT_MIN, ROLL = math.radians(42), math.radians(35); COLLAR = .28
W = lambda v: Vector((-v[0], -v[1], v[2]))
STAND = dict(R=(.30, .16, -.42), dir=(-.1, .75, .65), edge=(0, .7, -.7), on=None, L=(-.27, .08, -.50), Ldir=(.15, 1, .1), Ledge=(0, .15, -1), hip=(0, 0, -.035), turn=(-12, -12), lean=(3, 0), fL=(-.12, .13, 5), fR=(.14, -.12, -38), lift=(0, 0), look=0)
TWO = dict(STAND, R=(.19, .27, -.40), dir=(-.38, .35, .85), edge=(-.2, .9, -.3), on=.18, hmin=30)
GREAT = dict(STAND, R=(.10, .38, -.26), dir=(-.12, .35, .93), edge=(-.05, .93, -.35), on=-.18)
SPEAR = dict(STAND, R=(.24, .00, -.46), dir=(-.20, .95, .20), edge=(-.35, .3, -.9), on=.35, pole=1, turn=(-28, -32), fL=(-.10, .20, 0), fR=(.13, -.20, -60))

# Crossbow: the right hand holds an upright trigger grip, the bolt leaves past the knuckles (`edge`), the left hand cups the fore-end.
PICK = dict(TWO, R=(.20, .27, -.42), dir=(-.40, .56, .73), edge=(-.2, .78, -.6))  # the back point of a pick needs room by the cheek
XBOW = dict(STAND, R=(.15, .24, -.36), dir=(.10, .45, .88), edge=(-.35, .82, -.42), on=0, xbow=(.27, .055), turn=(-24, -34), pv=(.75, .5, -.55))

# Gathering tools. RuneScape reference for the grouping only: one looping action per tool while the player gathers. The moves are Caelmor's own.
ROD = dict(TWO, R=(.15, .34, -.33), dir=(-.02, .80, .60), edge=(0, .60, -.80), on=-.20, turn=(-10, -8), lean=(3, 0))
NET = dict(TWO, R=(0.12, 0.36, -.34), dir=(-.10, .92, .32), edge=(-0.95, 0, 0.2), on=-0.18, turn=(-14, -14), lean=(6, 0), hip=(0, 0, -.06))

MOVES = {
 'crossbow': dict(base=XBOW, end=1.35, impact=.62, keys=[
   (0, {}), (.40, dict(R=(.12, .30, -.07), dir=(.02, -.06, 1), edge=(-.08, 1, .05), turn=(-30, -42), lean=(3, 0), hip=(0, 0, -.05))),
   (.60, dict(R=(.12, .30, -.07))), (.67, dict(R=(.12, .25, -.05), dir=(.02, -.16, .98), edge=(-.08, .98, .16), lean=(0, 0))), (.86, dict(R=(.12, .29, -.08), dir=(.02, -.06, 1), edge=(-.08, 1, .02), lean=(3, 0))), (1.35, 'base')]),
 'slash_1h': dict(base=STAND, end=1.15, impact=.50, keys=[
   (0, {}), (.32, dict(R=(.40, -.02, .10), dir=(.25, -.55, .80), edge=(.45, .45, .5), turn=(-26, -44), lean=(-2, 4), hip=(.03, -.05, -.05), L=(-.24, .30, -.22), Ledge=(.2, .8, .3))),
   (.50, dict(R=(.10, .52, -.10), dir=(.25, .92, .05), edge=(-.85, .25, -.45), turn=(-4, 4), lean=(8, 0), hip=(-.01, .06, -.07), L=(-.30, .12, -.36))),
   (.64, dict(R=(-.24, .34, -.30), dir=(-.75, .55, -.25), edge=(-.6, -.5, -.55), turn=(8, 30), lean=(9, -4), L=(-.34, .04, -.44), Ledge=(0, -.3, -1))),
   (.80, dict(R=(-.20, .30, -.32), dir=(-.72, .6, -.1))), (1.15, STAND)]),
 'impact_1h': dict(base=dict(STAND, pv=(.9, .45, .1)), end=1.2, impact=.56, keys=[
   (0, {}), (.36, dict(R=(.30, -.02, .22), dir=(.12, -.75, .62), edge=(0, .65, .75), turn=(-24, -34), lean=(-5, 3), hip=(.02, -.05, -.03), L=(-.22, .34, -.16), Ledge=(.2, .85, .2))),
   (.48, dict(R=(.20, .36, .16), dir=(.02, .45, .88), edge=(-.05, .9, -.4), turn=(-8, -6), lean=(6, 0), hip=(0, .04, -.05))),
   (.56, dict(R=(.25, .33, -.38), dir=(-.18, .97, .05), edge=(0, .05, -1), turn=(0, 10), lean=(15, 0), hip=(0, .07, -.09), L=(-.30, .16, -.36))),
   (.72, dict(R=(.25, .31, -.41), dir=(-.18, .97, -.04))), (1.2, 'base')]),
 'slash_2h': dict(base=GREAT, end=1.45, impact=.66, keys=[
   (0, {}), (.44, dict(R=(.27, .10, .00), dir=(.32, -.45, .83), edge=(.6, .5, .3), turn=(-30, -52), lean=(-2, 5), hip=(.04, -.06, -.06))),
   (.66, dict(R=(.08, .46, -.20), dir=(.22, .96, .02), edge=(-.93, .2, -.2), turn=(-4, 2), lean=(9, 0), hip=(-.01, .07, -.10))),
   (.84, dict(R=(.03, .50, -.24), dir=(-.38, .92, .06), edge=(-.85, -.30, -.35), turn=(12, 38), lean=(8, -5), hip=(-.04, .06, -.09))),
   (1.02, dict(R=(.05, .47, -.27), dir=(-.36, .84, .40), edge=(-.75, -.1, -.5))), (1.45, GREAT)]),
 'impact_2h': dict(base=dict(TWO, pv=(.9, .45, .1)), end=1.6, impact=.76, keys=[
   (0, {}), (.48, dict(R=(.17, .20, -.06), dir=(.22, -.42, .88), edge=(.1, .85, .45), on=.18, turn=(-32, -56), lean=(-5, 4), hip=(.03, -.06, -.03))),
   (.64, dict(R=(.10, .42, .04), dir=(.08, .30, .95), edge=(0, .95, -.3), turn=(-8, -10), lean=(6, 0), hip=(0, .03, -.06))),
   (.76, dict(R=(.25, .26, -.46), dir=(-.24, .95, -.10), edge=(0, -.1, -1), on=.16, turn=(-2, -10), lean=(20, 0), hip=(0, .05, -.14))),
   (.98, dict(R=(.25, .25, -.48), dir=(-.24, .95, -.14))), (1.6, dict(TWO, on=.18))]),
 'thrust': dict(base=SPEAR, end=1.2, impact=.52, keys=[
   (0, {}), (.32, dict(R=(.28, -.12, -.44), dir=(-.18, .97, .14), turn=(-36, -46), lean=(0, 2), hip=(.02, -.10, -.06))),
   (.52, dict(R=(.17, .22, -.44), dir=(-.12, .98, .12), turn=(-14, -6), lean=(12, 0), hip=(-.01, .12, -.13), on=.27, fL=(-.10, .34, 0))),
   (.66, dict(R=(.18, .20, -.45))), (1.2, SPEAR)]),
 'stab': dict(base=dict(STAND, pv=(.9, .45, .1), R=(.25, .20, -.38), dir=(-.18, .93, .3), edge=(-.1, .3, -.95), L=(-.20, .26, -.32), Ledge=(.35, .75, .3)), end=.85, impact=.36, keys=[
   (0, {}), (.20, dict(R=(.31, .02, -.34), dir=(-.14, .95, .25), turn=(-26, -40), lean=(0, 2), hip=(.02, -.05, -.05))),
   (.36, dict(R=(.14, .44, -.27), dir=(-.10, .96, .26), edge=(-.1, .26, -.96), turn=(-4, 14), lean=(9, 0), hip=(0, .10, -.10), L=(-.30, .17, -.32), fL=(-.12, .24, 5))),
   (.46, dict(R=(.07, .51, -.14))), (.85, 'base')]),
 'block': dict(base=dict(STAND, L=(-.08, .34, -.24), Ldir=(0, .1, 1), Ledge=(.95, .3, 0), shield=1), end=.9, impact=.18, keys=[
   (0, {}), (.18, dict(L=(.08, .37, -.21), Ldir=(.05, .02, 1), Ledge=(.97, .22, 0), turn=(-20, -26), lean=(6, 0), hip=(.01, -.05, -.10), R=(.34, -.04, -.36))),
   (.30, dict(L=(.08, .31, -.23), hip=(.01, -.08, -.11), lean=(3, 0))), (.52, dict(L=(.07, .34, -.23), hip=(.01, -.06, -.10))), (.9, 'base')]),
 'mine': dict(base=dict(PICK, on=.30, pv=(.9, .45, .1)), end=1.5, impact=.72, loop=True, keys=[
   (0, {}), (.46, dict(R=(.16, .14, -.04), dir=(.20, -.50, .84), edge=(.05, .85, .5), on=.24, turn=(-20, -28), lean=(-4, 3), hip=(.02, -.05, -.03))),
   (.62, dict(R=(.10, .30, -.06), dir=(.05, .35, .93), edge=(0, .94, -.35), on=.18, turn=(-8, -8), lean=(6, 0), hip=(0, .02, -.06))),
   (.72, dict(R=(.17, .30, -.38), dir=(-.12, .95, .20), edge=(0, .2, -.98), on=.16, turn=(-2, 2), lean=(18, 0), hip=(0, .05, -.11))),
   (.88, dict(R=(.17, .29, -.39), dir=(-.12, .95, .16))), (1.5, 'base')]),
 'rod_cast': dict(base=ROD, end=1.6, impact=.74, keys=[
   (0, {}), (.46, dict(R=(.20, .16, -.02), dir=(.16, -.50, .85), edge=(.05, .85, .5), turn=(-22, -30), lean=(-4, 3), hip=(.02, -.05, -.03))),
   (.62, dict(R=(.14, .36, -.02), dir=(.06, .40, .92), edge=(0, .92, -.40), turn=(-10, -10), lean=(4, 0), hip=(0, .02, -.05))),
   (.74, dict(R=(.14, .44, -.20), dir=(0, .90, .42), edge=(0, .42, -.90), turn=(-6, -4), lean=(9, 0), hip=(0, .05, -.08))),
   (.92, dict(R=(.14, .42, -.24), dir=(0, .93, .36), edge=(0, .36, -.93))), (1.6, 'base')]),
 'rod_wait': dict(base=ROD, end=3.0, impact=0, loop=True, keys=[
   (0, {}), (.9, dict(R=(.15, .36, -.32), hip=(0, .01, -.055))), (1.9, dict(R=(.15, .34, -.33), dir=(-.02, .78, .62))), (2.15, dict(R=(.15, .32, -.29), dir=(-.02, .68, .73), edge=(0, .73, -.68), lean=(0, 0))), (2.45, dict(R=(.15, .34, -.33), dir=(-.02, .80, .60))), (3.0, 'base')]),
 'net_scoop': dict(base=NET, end=1.9, impact=.80, loop=True, keys=[
   (0, {}), (.42, dict(R=(0.14, 0.32, -.32), dir=(-.08, .97, .05), turn=(-18, -22), lean=(8, 0), hip=(.02, -.03, -.08))),
   (.80, dict(R=(0.10, 0.44, -.42), dir=(-.08, .84, -.54), turn=(-10, -6), lean=(24, 0), hip=(0, .06, -.16))),
   (1.05, dict(R=(0.09, 0.48, -.40), dir=(-.10, .92, -.36), lean=(24, 0))),
   (1.35, dict(R=(0.11, 0.40, -.29), dir=(-.10, .90, .40), turn=(-12, -10), lean=(8, 0), hip=(0, .01, -.08))), (1.9, 'base')]),
 'reap': dict(base=dict(STAND, pv=(.9, .45, .1), R=(.34, .30, -.50), dir=(.10, .95, -.10), edge=(-.85, .1, -.5), L=(-.16, .42, -.52), Ldir=(.5, .8, 0), Ledge=(.5, -.2, -.8), lean=(20, 0), hip=(0, .02, -.14)), end=1.3, impact=.56, loop=True, keys=[
   (0, {}), (.32, dict(R=(.46, .20, -.50), dir=(.55, .82, -.10), edge=(-.80, .55, -.2), turn=(-20, -28), lean=(18, 3))),
   (.56, dict(R=(.18, .46, -.60), dir=(-.15, .97, -.16), edge=(-.98, -.13, -.1), turn=(-6, 4), lean=(26, 0), hip=(0, .05, -.17))),
   (.72, dict(R=(.00, .38, -.58), dir=(-.62, .76, -.14), edge=(-.76, -.62, -.1), turn=(2, 14), L=(-.22, .36, -.46))), (1.3, 'base')]),
 'cast_staff': dict(base=dict(STAND, R=(.30, .26, -.30), dir=(-.05, .12, .99), edge=(-.25, .95, 0)), end=1.5, impact=.72, keys=[
   (0, {}), (.42, dict(R=(.26, .14, -.06), dir=(.10, -.25, .96), turn=(-24, -34), lean=(-4, 2), hip=(.02, -.05, -.04), L=(-.16, .36, -.14), Ldir=(.6, 0, .8), Ledge=(.1, .95, .3))),
   (.72, dict(R=(.20, .48, -.08), dir=(-.12, .40, .91), edge=(-.1, .91, -.40), turn=(-4, 8), lean=(8, 0), hip=(0, .07, -.07), L=(-.32, .10, -.28))),
   (.98, dict(R=(.20, .47, -.09))), (1.5, 'base')]),
}
# Standing loops. `carry_*` keeps only the arm tracks, to lay over any walk or run.
READY = {'ready_1h': STAND, 'ready_2h': TWO, 'ready_great': GREAT, 'ready_spear': SPEAR, 'ready_dagger': MOVES['stab']['base'], 'ready_shield': MOVES['block']['base'], 'ready_staff': MOVES['cast_staff']['base'], 'ready_xbow': XBOW, 'ready_pick': PICK}
LEVEL = dict(turn=(0, 0), lean=(0, 0), hip=(0, 0, 0), fL=(-.12, 0, 5), fR=(.12, 0, -5))
CARRY = {'carry_2h': dict(TWO, **LEVEL, R=(.20, .16, -.44), dir=(-.52, .22, .82), edge=(-.2, .95, -.2)), 'carry_pick': dict(PICK, **LEVEL, R=(.20, .20, -.45), dir=(-.44, .50, .75), edge=(-.2, .82, -.5)), 'carry_1h': dict(STAND, **LEVEL, R=(.36, .12, -.55), dir=(.12, .80, .58), edge=(.05, .58, -.8)), 'carry_great': dict(GREAT, **LEVEL, R=(.12, .41, -.20), dir=(.22, -.05, .97), edge=(-.1, .95, .2)),
 'carry_spear': dict(SPEAR, **LEVEL, R=(.24, .10, -.44), dir=(-.45, .72, .52), edge=(-.35, .35, -.85)), 'carry_staff': dict(STAND, **LEVEL, R=(.30, .20, -.34), dir=(-.04, .10, 1), edge=(-.2, .98, 0)),
 'carry_xbow': dict(XBOW, **LEVEL, R=(.17, .22, -.36), dir=(.05, .30, .95), edge=(-.55, .76, -.30)), 'carry_shield': dict(STAND, **LEVEL, shield=1, L=(-.25, .27, -.34), Ldir=(0, .15, 1), Ledge=(.80, .6, 0))}
ARMS = {s: ['shoulder_' + s, 'upperarm_' + s, 'forearm_' + s, 'hand_' + s] for s in 'LR'}


def curve(ts, ys, t):
    """Monotone cubic through (ts, ys): no overshoot, flat at turning points and at both ends."""
    n = len(ts)
    if t <= ts[0]: return ys[0]
    if t >= ts[-1]: return ys[-1]
    h = [ts[i + 1] - ts[i] for i in range(n - 1)]; d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]; m = [0.] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0: a, b = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i])
    i = max(k for k in range(n - 1) if ts[k] <= t); s = (t - ts[i]) / h[i]
    return ys[i] * (1 + 2 * s) * (1 - s) ** 2 + h[i] * m[i] * s * (1 - s) ** 2 + ys[i + 1] * s * s * (3 - 2 * s) + h[i] * m[i + 1] * s * s * (s - 1)


def channels(base, keys):
    """Resolved keys as flat numbers; hand frames as quaternions so they turn the short way."""
    out, cur = [], dict(base)
    for t, k in keys:
        cur = dict(cur, **(base if k == 'base' else k)); c = {n: list(cur[n]) for n in ('R', 'L', 'hip', 'turn', 'lean', 'fL', 'fR', 'lift')}; c['on'] = [cur['on'] or 0.]
        for n, a, b in (('qR', 'edge', 'dir'), ('qL', 'Ledge', 'Ldir')):
            d = W(cur[b]).normalized(); e = W(cur[a]); q = frame(e, d).to_quaternion()
            if out and Quaternion(out[-1][1][n]).dot(q) < 0: q.negate()
            c[n] = list(q)
        out.append((t, c))
    return out


def bake(arm, lab, inv, clips, name, base, keys, end, impact=0, loop=False, only=None, breathe=0.):
    r = Rig(arm, lab); H, B = r.H, r.B; fps = clips.FPS; act = bpy.data.actions.new(name); arm.animation_data.action = act; two = base['on'] is not None; K = channels(base, keys); ts = [t for t, _ in K]
    par = {b.name: b.parent.name if b.parent else None for b in B}; order = [b.name for b in clips._order(B)]; mid0 = (H['upperarm_L'] + H['upperarm_R']) / 2
    ln = lambda a, b: (H[a] - H[b]).length; arm_l = ln('upperarm_R', 'forearm_R') + ln('forearm_R', 'hand_R'); S = arm_l / .496; rest = {s: frame(r.R['hand_' + s] @ Vector((0, 1, 0)), r.dir[s]) for s in 'LR'}; fin = {s: r.finger(s, 'haft', inv) for s in 'LR'}
    rep = {'second_hand_cm': 0., 'main_hand_cm': 0., 'foot_cm': 0., 'wrist_deg': [0, 0]}; ax = lambda a, b: (H[b] - H[a]).normalized(); cut = set(sum((ARMS[s] for s in only), [])) if only else None; I = Matrix.Identity(3)
    for i in range(round(end * fps) + 1):
        t = i / fps; g = lambda n: [curve(ts, [c[n][j] for _, c in K], t) for j in range(len(K[0][1][n]))]; br = breathe * math.sin(2 * math.pi * t / end)
        hy, cy = g('turn'); lf, lr = g('lean'); hip = W(g('hip')) * S; D = {}; X = {}
        D['hips'] = rot(hy, 'Z') @ rot(lf * .3, 'X'); D['spine'] = rot(hy + (cy - hy) * .45, 'Z') @ rot(lf * .65, 'X') @ rot(lr * .5, 'Y'); D['chest'] = rot(cy, 'Z') @ rot(lf + br, 'X') @ rot(lr, 'Y'); D['neck'] = rot(cy * .5, 'Z') @ rot(lf * .5, 'X'); D['head'] = rot(cy * .12, 'Z') @ rot(lf * .25 + 2, 'X')
        for n in order:
            p = par[n]; X[n] = X[p] + D[p] @ (H[n] - H[p]) if p else H[n] + hip
            if n not in D: D[n] = D[p] if p else I
        # Legs: the feet stay where the key puts them.
        for s, sg, foot, lift in (('L', 1, g('fL'), g('lift')[0]), ('R', -1, g('fR'), g('lift')[1])):
            th, sh, fo = 'thigh_' + s, 'shin_' + s, 'foot_' + s; T = Vector((-foot[0] * S, H[fo].y - foot[1] * S, H[fo].z + lift)); Fy = rot(foot[2], 'Z'); kn, an = elbow(X[th], T, ln(th, sh), ln(sh, fo), Fy @ Vector((sg * .12, -1, 0))); rep['foot_cm'] = max(rep['foot_cm'], 100 * (an - T).length)
            base_t = rot(foot[2] * .6 + hy * .3, 'Z'); D[th] = turn((base_t @ ax(th, sh)).normalized(), (kn - X[th]).normalized()) @ base_t; bs = rot(foot[2] * .9, 'Z'); D[sh] = turn((bs @ ax(sh, fo)).normalized(), (an - kn).normalized()) @ bs; D[fo] = Fy
            if 'toe_' + s in D: D['toe_' + s] = Fy
        # Hands.
        mid = mid0 + hip * .5; at = {'R': mid + W(g('R')) * S, 'L': mid + W(g('L')) * S}; Q = {s: Quaternion(g('q' + s)).normalized().to_matrix() for s in 'LR'}; d = Q['R'] @ Z
        for s in 'RL':
            ua, fa, ha = 'upperarm_' + s, 'forearm_' + s, 'hand_' + s; sg = 1 if s == 'L' else -1; q, F = at[s], Q[s]; sh = 'shoulder_' + s
            aim_ = ((grip + d * g('on')[0] if s == 'L' and two else q) - X[ua]).normalized(); was = (D['chest'] @ ax(ua, fa)).normalized(); an_ = was.angle(aim_, 0); up_ = aim_.z > was.z or aim_.dot(D['chest'] @ Vector((-sg, 0, 0))) > .3
            if an_ > 1e-3: D[sh] = Matrix.Rotation(min(an_ * COLLAR, math.radians(24 if up_ else 6)), 3, was.cross(aim_).normalized()) @ D['chest']; X[ua] = X[sh] + D[sh] @ (H[ua] - H[sh])
            Sp = X[ua]
            onhaft = s == 'L' and two; pole = Vector((sg * .55, .75, .25)) if base.get('pole') and s == 'R' else Vector((1, .25, -.25)) if base.get('shield') and s == 'L' else Vector((sg * base['pv'][0], base['pv'][1], base['pv'][2])) if base.get('pv') and s == 'R' else Vector((sg * .55, -.55, -.60)) if onhaft else Vector((sg * .55, .45, -.75)); lo_, ro_ = (math.radians(80), math.radians(1)) if base.get('shield') and s == 'L' else (math.radians(76), math.radians(14)) if s == 'L' and not two else (math.radians(base.get('hmin', 42)), ROLL); q = (grip + (gy * base['xbow'][0] + d * base['xbow'][1]) * S if base.get('xbow') else grip + d * g('on')[0]) if onhaft else q; ld = (gy if base.get('xbow') else d) if onhaft else F @ Z; y0 = F @ Vector((0, 1, 0)); fd = (q - Sp).normalized()
            # A wrist has limits: the haft keeps an angle to the forearm, and the hand rolls round it only so far.
            for _ in range(24):
                if s == 'L' and not two and not base.get('shield'): ld = turn((D['chest'] @ ax(fa, ha)).normalized(), fd) @ D['chest'] @ r.dir[s]; y0 = fd   # a free hand simply follows its forearm
                h_ = ld
                if not onhaft:
                    an_ = ld.angle(fd)
                    if an_ < lo_: h_ = Matrix.Rotation(lo_ - an_, 3, fd.cross(ld).normalized()) @ ld
                    elif an_ > math.pi - lo_: h_ = Matrix.Rotation(math.pi - lo_ - an_, 3, fd.cross(ld).normalized()) @ ld
                y = (fd - h_ * fd.dot(h_)).normalized()
                if not onhaft: w_ = y0 - h_ * y0.dot(h_); ro = y.angle(w_, 0) * (1 if y.cross(w_).dot(h_) > 0 else -1); y = Matrix.Rotation(max(-ro_, min(ro_, ro)), 3, h_) @ y
                F = frame(y, h_); Hd = F @ rest[s].transposed(); off = Hd @ (r.at[s] - H[ha]); E, Wr = elbow(Sp, q - off, ln(ua, fa), ln(fa, ha), pole); fd = fd.lerp((Wr - E).normalized(), .4).normalized()
            got = Wr + off
            if s == 'R' and impact and abs(t - impact) < .5 / fps: rep['edge_off_at_hit_deg'] = round(math.degrees((F @ Vector((0, 1, 0))).angle(y0)))
            if s == 'R': rep['haft_turned_deg'] = max(rep.get('haft_turned_deg', 0), round(math.degrees(d.angle(h_)))); d = h_
            if s == 'R': gy = F @ Vector((0, 1, 0)); grip = got; rep['main_hand_cm'] = max(rep['main_hand_cm'], 100 * (got - q).length)
            elif two: ms = 100 * (got - q).length; rep['worst_s'] = round(t, 2) if ms > max(.1, rep['second_hand_cm']) else rep.get('worst_s', 0); rep['second_hand_cm'] = max(rep['second_hand_cm'], ms)
            # The arm itself must stay out of the trunk (an oval round the spine): 1 is the skin, less is inside.
            cb = D['chest'].transposed(); tr = 1.
            for k_ in range(1, 11):
                v_ = cb @ (E.lerp(Wr, k_ / 10) - X['chest']); z_ = (H['neck'] - H['chest']).length
                if -.25 * S < v_.z < z_ * .8: tr = min(tr, math.hypot(v_.x / (.150 * S), (v_.y - .01) / (.105 * S)))
            if tr < rep.get('arm_vs_trunk', 1): rep['arm_vs_trunk'] = round(tr, 2); rep['trunk_at'] = s + ' %.2fs' % t
            ud, fd = (E - Sp).normalized(), (Wr - E).normalized(); U = turn((D['shoulder_' + s] @ ax(ua, fa)).normalized(), ud) @ D['shoulder_' + s]; f = turn((U @ ax(fa, ha)).normalized(), fd) @ U
            def twist(f): a, b = f @ r.dir[s], Hd @ r.dir[s]; a -= fd * a.dot(fd); b -= fd * b.dot(fd); return a.angle(b, 0) * (1 if a.cross(b).dot(fd) > 0 else -1)
            U = Matrix.Rotation(twist(f) * .4, 3, ud) @ U; f = turn((U @ ax(fa, ha)).normalized(), fd) @ U; f = Matrix.Rotation(twist(f) * .7, 3, fd) @ f; D[ua], D[fa], D[ha] = U, f, Hd
            j = 'RL'.index(s); wd = round(math.degrees(fd.angle(Hd @ (r.R[ha] @ Vector((0, 1, 0)))))); rep.setdefault('wrist_at', [0, 0]); rep['wrist_at'][j] = round(t, 2) if wd > rep['wrist_deg'][j] else rep['wrist_at'][j]; rep['wrist_deg'][j] = max(rep['wrist_deg'][j], wd)
        for n in order:
            if n in clips.rig.NAMES and (cut is None or n in cut): r.key(n, D[n], D[par[n]] if par[n] else I, i)
        if not cut: pb = arm.pose.bones['hips']; pb.location = r.R['hips'].transposed() @ hip; pb.keyframe_insert('location', frame=i)
        for s in (only or 'LR'):
            held = s == 'R' or two or 'shield' in name or name == 'block'
            for b, m in fin[s].items():
                R = r.R[b]; pb = arm.pose.bones[b]; pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (R.transposed() @ m @ R).to_quaternion() if held else Quaternion(); pb.keyframe_insert('rotation_quaternion', frame=i)
    clips.push(arm, act, name)
    for pb in arm.pose.bones: pb.rotation_quaternion = Quaternion(); pb.location = (0, 0, 0)
    print('[lab_moves]', name, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in rep.items()}, flush=True)
    return {'loop': loop, 'duration': round(end * fps) / fps, **({'impact': impact / end} if impact else {}), **({'secondHand': True} if two else {})}


def build(arm, lab, inv, clips, meta):
    for n, m in MOVES.items():
        ks = [(t, 'base' if k is m['base'] or k in (STAND, GREAT, SPEAR, XBOW) else k) for t, k in m['keys']]; meta[n] = bake(arm, lab, inv, clips, n, m['base'], ks, m['end'], m['impact'], m.get('loop', False))
    for n, b in READY.items(): meta[n] = bake(arm, lab, inv, clips, n, b, [(0, {}), (1.5, dict(hip=tuple(x + y for x, y in zip(b['hip'], (0, 0, -.006))))), (3., 'base')], 3., loop=True, breathe=.7)
    for n, b in CARRY.items(): meta[n] = bake(arm, lab, inv, clips, n, b, [(0, {}), (.2, 'base')], .2, loop=True, only='L' if n == 'carry_shield' else 'R' if n == 'carry_staff' else 'LR')
