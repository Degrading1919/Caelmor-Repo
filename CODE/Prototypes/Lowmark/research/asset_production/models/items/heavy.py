# Common build for the heavier metal sets, on the pattern that passed the movement test with Iron. Each set adds its own signature shapes.
import armour as A
from plates import *
from wear import Worn, shirt, trousers
ax0 = lambda p: Vector((p.x, p.y - .03, 0))
def flat(T, n): return [t for t in T for _ in range(n)]

class Body:
    """Shirt, breastplate, collar and waist outline, with the measures the other plates need."""
    def __init__(s, it, b, cloth, z0, off, sq, rd=(0,) * 5, tone=(-.04, 0, .03, .05, -.14, .08, .06), smooth=45, sleeve=2.6, neck=.006, ctop=.012, wide=0.):
        s.it, s.b = it, b; shirt(it, ramp=cloth, hem=.028, collar=neck); J = b.J; s.w0, hi = b.cut['waist'], J['LeftArm'].z + .022; s.arm = J['LeftArm'].z; s.sp = b.spine(); S = trunk(b); s.f = (1., .88)[b.k]
        s.Z = [mix(s.w0 + z0, hi, k) for k in (0, .22, .46, .72, 1.)]; s.q = q = [S(z) for z in s.Z]; up = lambda p: Vector((p.x, p.y - .03, max(0, (p.z - hi + .01) * 2.2))); R = [ring(c, o, 3, g, rd=r, w=.42) for c, o, r, g in zip(q, off, rd, sq)] + yoke_rings(b, hi, q[-1])
        it.grid(R, 'metal', up, s.sp, True, .007, False, sides='b', name='breast', smooth=smooth, tone=flat(tone, len(R[0]))); collar(it, b, top=ctop, wide=wide); s.W = waist_ring(b, [s.w0 + z for z in (.074, .048, .020, -.008, -.034, -.054)], sq[0]); s.land = onto(it, 'breast')
        h, t = J['LeftArm'], b.E['LeftArm']; d = (t - h).normalized(); s.at = lambda k, o: wear.box_ring(b.sect(('LeftArm',), h.lerp(t, k), d, .02), o, 3, sleeve); s.al = axis(b, 'LeftArm'); s.L = {'LeftArm': 1}
    def waist(s, rows, tone=0., smooth=40, name='lame', role='metal', **k):
        R = [s.W(s.w0 + z, o) for z, o in rows]; s.it.grid(R, role, ax0, s.sp, True, .006, False, tone=flat(tone, len(R[0])) if isinstance(tone, (list, tuple)) else tone, name=name, smooth=smooth, **k); return R
    def sleeve(s, rows, smooth=45): s.it.grid([s.at(k, o) for k, o in rows], 'metal', s.al, s.L, True, .006, True, back=True, name='arm_band', smooth=smooth)
    def done(s, low=('lame',)): dress(s.it, s.b, s.w0, low=low, top={}); return s.it

def visor(it, H, b, br, lo, rd=(.012, .017)):
    B = H.B; v = (4, 176); it.grid([H.r(br - .020, .985, .0075, a=v, rd=rd[0]), H.r(br - .010, 1., .0085, a=v, rd=rd[0]), H.r(br + .015, 1., .0085, a=v, rd=rd[0])], 'metal', H.ax, B, False, .006, False, tone=.05, name='visor_brow', smooth=34)
    it.grid([H.r(br + .035, 1., .010, a=v, rd=rd[1]), H.r(.156, .985, .009, a=v, rd=rd[1]), H.r(lo, .84, .006, a=v, rd=rd[1] * .6)], 'metal', H.ax, B, False, .006, False, name='visor', smooth=34); it.clear(lambda p, d: d == 'Head' and p.y < H.cy, .004, only=('visor',)); it.grid([H.r(br + .010, 1., .002, a=v), H.r(br + .040, 1., .002, a=v)], 'dark', H.ax, B, False, 0, False, tone=-.35, name='slit', smooth=60)

def legs(it, b, cloth, strap, hip, thigh_, sq=2.6, g=(-34, 104), rd=0., krd=(.004, .010, .014, .010, .002), hs=30, wave=None, role='wrap', knee_role='wrap', both=(.34, .60), point=0., closed=False, knee=True):
    """Trousers, hip band, one hinged plate each side, thigh plate and knee. hip and thigh_ are rows of (share of the thigh, offset)."""
    trousers(it, low=-.004, ramp=cloth); J = b.J; L = {'LeftUpLeg': 1}; hip_band(it, b, sq=sq); T = thigh(b, sq); s = .045 * b.k; ax = axis(b, 'LeftUpLeg'); hip = [(k - s if i == 0 else k, o) for i, (k, o) in enumerate(hip)]; zt, zb = (A.limb(b, 'LeftUpLeg', q)[0].z for q in (hip[0][0], hip[-1][0])); R = [T(k, o, g) for k, o in hip]
    if point: n = len(R[-1]); R[-1] = [p - U * point * math.sin(j / (n - 1) * math.pi) for j, p in enumerate(R[-1])]
    if wave: n = len(R[-1]); R[-1] = [p + U * wave * math.sin(j / (n - 1) * math.pi * 1.5 + .4) for j, p in enumerate(R[-1])]
    it.grid(R, 'metal', ax, hang(b, zt, zb), False, .0065, True, back=True, name='hip_plate', smooth=hs, tone=flat([.04, .02, .06, .08][:len(R) - 1], len(R[0]) - 1)); a = (-22, 202); it.grid([T(k, o, None if closed else a, rd) for k, o in thigh_], 'metal', ax, L, closed, .0065, True, back=True, name='thigh_plate', smooth=45); [back_strap(it, b, q, strap) for q in both]
    if not knee: return
    kz = J['LeftLeg'].z; K = knee_ring(b, sq); kb = knee_bind(b); it.grid([K(z, o, rd=r) for z, o, r in zip((.064, .034, 0, -.034, -.062), (.0125, .0190, .0210, .0190, .0125), krd)], 'metal', leg_axis(b, kz, up=.4), kb, False, .006, True, back=True, name='knee', smooth=40); knee_strap(it, b, strap, role=knee_role)
def neckcloth(it, b, ramp, up=(.056, .058)):
    """Dark cloth from inside the collar to the jaw, so no skin shows under a closed helm. It bends with the neck."""
    z0 = b.cut['neck']; c = Vector((0, b.J['Neck'].y - .010, 0)); R = []
    for k in (-.018, .14, .5, 1.):
        z = z0 + (k if k < 0 else k * up[b.k]); r = []
        for i in range(14): a = i * TAU / 14; o = Vector((math.cos(a), -math.sin(a), 0)); h = b.tree.ray_cast(c + U * z, o, .2)[0]; r.append((h if h else c + U * z + o * .055) + o * (.0065 + .016 * (b.k == 0) * max(0, math.sin(a)) ** 2))
        R.append([(r[i - 1] + r[i] * 2 + r[(i + 1) % 14]) / 4 for i in range(14)])
    it.grid(R[::-1], 'dark', lambda p: Vector((p.x, p.y - c.y, 0)), 'skin', True, .004, False, sides='t', back=True, ramp=ramp, name='neckcloth', smooth=75)
def legs_done(it, b, closed=False): it.clear(A.covers(b, 'legs'), only=('trousers',)); it.tuck('trousers', ('knee',), .012, .04); it.tuck('trousers', ('hip_band',), .009); under_hip(it); under_hip(it, 'thigh_plate', .007) if closed else it.tuck('trousers', ('thigh_plate',), .006, bind=False); return it
def superdisc(it, O, N, up, a, c, rows, sq, bind, role='metal', n=12, seams=(), rust=None, smooth=30, name='terrace', **k):
    """Stack of rounded-square steps along N; rows are (share of the size, height). seams lists rows whose ledge carries an inlay."""
    N = Vector(N).normalized(); u = Vector(up); u = (u - N * u.dot(N)).normalized(); v = N.cross(u); se = lambda q, e: math.copysign(abs(q) ** (2 / sq), q); P = lambda s, h: [O + N * h + u * a * s * se(math.cos(t), 0) + v * c * s * se(math.sin(t), 0) for t in [(i + .5) * TAU / n for i in range(n)]]
    R = [P(*r) for r in rows]; out = lambda p: (p - O) + N * .02; it.grid(R, role, out, bind, True, 0, True, tone=flat([(.10 if rows[i + 1][0] / rows[i][0] < .93 else -.02) for i in range(len(rows) - 1)], n), name=name, smooth=smooth, **k); it.put(R[-1], [list(range(n))], role, bind, lambda p: N, True, tone=[.14], closed=False, name=name, smooth=smooth, **k)
    for i in seams: s0, h = rows[i]; it.grid([P(s0 * 1.10, h + .0015), P(s0 * 1.005, h + .0025)], 'accent', out, bind, True, 0, True, tone=.05, name='seam', smooth=40, ramp=rust)
TAU = math.tau
