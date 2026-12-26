# Shared pieces for the armour sets after Iron: ridged rings, overlapping bands, flat plaques, boots and shoulder caps.
import math
from mathutils import Vector
import wear, armour as A
from wear import mix
X, F, U = Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1))
clamp = lambda t, a=0., b=1.: max(a, min(b, t))

def ring(sec, off, n=3, sq=3., a=None, rd=0., w=.5):
    """box_ring with a raised centre line at the front: rd at 90 degrees, fading to nothing over w of the half width."""
    R = wear.box_ring(sec, off, n, sq, a=a); c, x, y, e = sec
    if rd: m, h, f = (e[0] + e[1]) / 2, (e[1] - e[0]) / 2, (e[2] + e[3]) / 2; R = [p + y * rd * max(0, 1 - abs((p - c).dot(x) - m) / (h * w)) if (p - c).dot(y) > f else p for p in R]
    return R
def lames(it, at, K, role, axis, bind, loop=True, o=(.013, .017), e=.004, lip=.005, both=True, tone=0., back=False, name='lame', smooth=34, step=0., **k):
    """Overlapping bands in one sheet, so they can never cut each other. at(k, off) gives a ring; each band flares, then a small ledge drops to the next."""
    R, T = [], []
    for i, (a, b) in enumerate(zip(K, K[1:])):
        s = 1 if b > a else -1; d = step * i
        if i: T.append(-.34)
        R += [at(a + (e * s if i else 0), o[0] + d), at(b, o[1] + d)]; T.append(tone + .03 * (i % 2))
    m = len(R[0]) - (0 if loop else 1); return it.grid(R, role, axis, bind, loop, lip, both, tone=[t for t in T for _ in range(m)], back=back, name=name, smooth=smooth, **k)
def plaque(it, pts, c, axes, th, role='metal', bind='skin', both=True, inset=.0022, curve=0., tone=.08, scale=.01, **k):
    """A flat shape with a chamfered edge. pts are (right, up) in centimetres; curve bends the sides back."""
    x, o, u = [Vector(q).normalized() for q in axes]; c = Vector(c); P = [Vector((a * scale, b * scale)) for a, b in pts]; n = len(P); m = sum(P, Vector((0, 0))) / n
    at = lambda p, h: c + x * p.x + u * p.y + o * (h - curve * p.x * p.x)
    I = []
    for i in range(n):                                   # inset along the corner bisector
        a, b, d = P[i - 1], P[i], P[(i + 1) % n]; e, f = (b - a).normalized(), (d - b).normalized(); q = Vector((-e.y - f.y, e.x + f.x)); s = 1 if sum(P[j].cross(P[(j + 1) % n]) for j in range(n)) > 0 else -1; q = q.normalized() * s; g = clamp(1 / max(.35, abs(q.dot(Vector((-e.y, e.x))))), 1, 2.2); I.append(b + q * inset * g)
    v = [at(p, 0) for p in P] + [at(p, th * .62) for p in P] + [at(p, th) for p in I]; f = [list(range(2 * n, 3 * n))] + [[r * n + i, r * n + (i + 1) % n, r * n + n + (i + 1) % n, r * n + n + i] for r in (0, 1) for i in range(n)]
    k.setdefault('smooth', 24); return it.put(v, f, role, bind, lambda p: p - (c - o * .05), both, tone=[tone] + [tone - .06] * n + [tone + .2] * n, closed=False, **k)
def shard(it, pts, land, th, role='metal', bind='skin', off=.001, inset=.005, both=False, seg=.07, tone=.06, name='slab', edge=.16, smooth=24, **k):
    """A slab laid on a curved plate: (x, z) corners in metres, chamfered edge, and a middle point so the face follows the plate."""
    P = [Vector(p) for p in pts]; P = [a.lerp(b, i / n) for a, b in zip(P, P[1:] + P[:1]) for n in [max(1, round((b - a).length / seg))] for i in range(n)]; n = len(P); m = sum(P, Vector((0, 0))) / n; I = [p + (m - p).normalized() * inset * 1.25 for p in P]
    v = [land(*p, off - .003) for p in P] + [land(*p, off + th * .6) for p in P] + [land(*p, off + th) for p in I] + [land(*m, off + th)]; o = sum((v[i] for i in range(n)), Vector()) / n; d = (land(*m, .1) - land(*m, 0.)).normalized(); t = sum(v[2 * n:3 * n], Vector()) / n; v[-1] += d * max(0, (t - v[-1]).dot(d) + .002)      # never hollow
    f = [[r * n + i, r * n + (i + 1) % n, r * n + n + (i + 1) % n, r * n + n + i] for r in (0, 1) for i in range(n)] + [[2 * n + i, 2 * n + (i + 1) % n, 3 * n] for i in range(n)]
    return it.put(v, f, role, bind, lambda p: p - (o - d.normalized() * .05), both, tone=[tone - .16] * n + [tone + edge] * n + [tone] * n, closed=False, name=name, smooth=smooth, **k)
def onto(it, *name, d=F, far=.6):
    """Function that lands (x, z) on the front of a named part."""
    T = [A.BVH(it, q) for q in name]
    def f(x, z, o=0.): h = [q for q in (t.ray_cast(Vector((x, 0, z)) + d * far, -d)[0] for t in T) if q]; return (max(h, key=lambda p: p.dot(d)) if h else Vector((x, 0, z)) + d * .1) + d * o
    return f
def decal(it, rows, land, role, bind, off=.0025, both=False, **k):
    """A thin inlay laid on a plate: rows of (x, z)."""
    return it.grid([[land(x, z, off) for x, z in r] for r in rows], role, lambda p: F, bind, False, off + .001, both, **k)
def axis(b, bn): h, d = b.J[bn], (b.E[bn] - b.J[bn]).normalized(); return lambda p: p - (h + d * (p - h).dot(d))

# ---- trunk ----
def trunk(b, lim=(.172, .140)):
    """Smoothed trunk sections by height. The width leaves the arms out; the depth covers the whole chest up to that width."""
    top, L = b.J['LeftArm'].z + .022, lim[b.k]; keep = [v for v, d in zip(b.V, b.dom) if d not in ('Head', 'Neck') and 'Hand' not in d and 'ForeArm' not in d and 'Leg' not in d and abs(v.x) < L * .9]
    def one(z): c, x, y, e = A.slice_(b, min(z, top), lim=L); q = [v.y for v in keep if abs(v.z - z) < .02] or [c.y - e[2], c.y - e[3]]; return c, x, y, (e[0], e[1], min(e[2], c.y - max(q)), max(e[3], c.y - min(q)))
    def at(z): q = [one(z + d) for d in (-.03, 0, .03)]; return (*q[1][:3], tuple((q[0][3][i] + 2 * q[1][3][i] + q[2][3][i]) / 4 for i in range(4)))
    return at
def solid(b, c, e):
    """Adds what a ray finds at the middle and sides, where the mesh has too few points for a thin slice."""
    r = lambda d: b.ray(c, d, .3) or 0; return min(e[0], -min(r((-1, 0, 0)), .2)), max(e[1], min(r((1, 0, 0)), .2)), min(e[2], -r((0, 1, 0))), max(e[3], r((0, -1, 0)))
def waist_ring(b, zs, sq=3.4, n=3):
    """Outline for waist bands, as ring(z, off): each height clears everything above it, so the bands widen downward over the hips."""
    zs = sorted(zs, reverse=True); q = [A.slice_(b, z, lim=.3 if z < b.cut['waist'] + .01 else .2, h=.022, bones=wear.TORSO + ('LeftUpLeg', 'RightUpLeg')) for z in zs]; q = [(c_, x, y, solid(b, c_, e)) for c_, x, y, e in q]; c = q[0][0]; E = [tuple((min, max, min, max)[i](v[3][i] for v in q[:j + 1]) for i in range(4)) for j in range(len(q))]
    def at(z, off, rd=0.):
        if z >= zs[0]: e = E[0]
        elif z <= zs[-1]: e = E[-1]
        else: j = next(i for i in range(len(zs)) if zs[i + 1] <= z); t = (zs[j] - z) / (zs[j] - zs[j + 1]); e = tuple(mix(x, y, t) for x, y in zip(E[j], E[j + 1]))
        return ring((Vector((c.x, c.y, z)), X, F, e), off, n, sq, rd=rd, w=.45)
    return at
def yoke_rings(b, hi, S, off=.013, sq=3.4, n=3):
    """Closes the breastplate over the shoulder slope up to the neck."""
    neck = b.cut['neck']; nk = (.072, .062)[b.k]; ny = b.J['Neck'].y - .010; w, y0, y1 = S[3][1], S[3][2], S[3][3]; box = lambda z, kx, ky, cy, o: wear.box_ring((Vector((0, cy, z)), X, F, (-w * kx, w * kx, y0 * ky, y1 * ky)), o, n, sq)
    return [box(hi + .004, 1., .985, .030, off + .005), box(hi + .036, .90, .86, .036, off + .004), wear.box_ring((Vector((0, mix(.036, ny, .7), neck - .055)), X, F, (-nk * 1.3, nk * 1.3, -nk * 1.3, nk * 1.25)), .012, n, 2.3)]
def collar(it, b, role='metal', top=.012, **k):
    neck = b.cut['neck']; nk = (.072, .062)[b.k]; ny = b.J['Neck'].y - .010; c = Vector((0, mix(ny, b.E['Neck'].y, .15), 0)); k.setdefault('tone', .06)
    return it.grid([wear.box_ring((c + U * (neck - .062), X, F, (-nk * 1.14, nk * 1.14, -nk * 1.08, nk * 1.08)), .012, 2, 2.5), A.throat(b, neck + top, rise=.017 * b.k)], role, lambda p: p - Vector((0, ny, p.z)), {'Spine2': 1}, True, .007, False, deep=(.02, .012), name='collar', smooth=40, **k)
def cap_bind(b, ww=None, dd=None):
    """Shoulder caps: the inner edge stays with the shoulder and the outer edge follows the arm (tested on the Iron set)."""
    h = b.J['LeftArm']; O = h + Vector((.004, -.004, .020)); ww = ww or (.078, .066)[b.k]; dd = dd or (.082, .072)[b.k]
    def cap(p):
        t = clamp((abs(p.x) - O.x + .040) / (ww + .030)); q = 'Left' if p.x > 0 else 'Right'; g = .45 * (1 - t) * clamp((p.y - O.y) / dd); t = (.10 + .55 * t) * (1 - g); return {q + 'Shoulder': 1 - t - g, q + 'Arm': t, 'Spine2': g}
    return O, ww, dd, cap
def round_cap(it, b, rows, role='metal', m=7, name='pauldron', lip=.006, smooth=50, sq=2.3, **k):
    """Domed cap: rows of (x, top z, bottom z, half depth), in shares of the cap size, each an arch of m points."""
    O, ww, dd, cap = cap_bind(b); R = []
    for x, zt, zb, kd in rows:
        r = []
        for j in range(m):
            a = math.pi * j / (m - 1); c, s = math.cos(a), math.sin(a); r.append(O + Vector((x * ww, -dd * kd * math.copysign(abs(c) ** (2 / sq), c), zb + (zt - zb) * abs(s) ** (2 / sq))))
        R.append(r)
    R[0] = [p + Vector((.024, 0, 0)) * (p.y > O.y) for p in R[0]]
    it.grid(R, role, lambda p: p - (O + Vector((-.02, 0, -.05))), cap, False, lip, True, back=True, name=name, smooth=smooth, **k); return O, ww, dd, cap
def yoke_top(it, b, role='metal', low=.050, wide=.030, lift=.003, name='yoke', arm=0., **k):
    """The top of the shirt becomes the plate over the shoulder slope: same surface, same weights, so nothing can push through it."""
    h = b.J['LeftArm']; ad = (b.E['LeftArm'] - h).normalized(); p = next(q for q in it.parts if q['name'] == 'shirt'); neck = b.cut['neck']
    up = lambda q: (lambda c: c.z > h.z - low and abs(c.x) < h.x + wide and c.z < neck - .004 or (arm and abs(c.x) > h.x - .05 and (Vector((abs(c.x), c.y, c.z)) - h).dot(ad) < arm))(sum((p['v'][i] for i in q), Vector()) / len(q)); hit = [up(q) for q in p['f']]; ix = {}; v = []; f = []
    for q, y in zip(p['f'], hit):
        if y: f.append([ix.setdefault(i, len(ix)) for i in q])
    v = [None] * len(ix)
    for i, j in ix.items(): v[j] = p['v'][i].copy()
    n = [Vector() for _ in v]
    for q in f:
        w = (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]])
        for i in q: n[i] += w
    edge = {i for q, y in zip(p['f'], hit) if not y for i in q}; back = {j: i for i, j in ix.items()}; v = [q + m.normalized() * (0 if back[j] in edge else lift) for j, (q, m) in enumerate(zip(v, n))]
    p['f'] = [q for q, y in zip(p['f'], hit) if not y]; p['tone'] = [t for t, y in zip(p['tone'], hit) if not y]; k.setdefault('smooth', 60); o = it.add(v, f, role, name=name, closed=False, **k); o['bind'] = 'skin'; o['over'] = {ix[i]: w for i, w in p.get('over', {}).items() if i in ix}; return o
def dress(it, b, waist, front=('breast',), low=('lame',), edge=(.146, .150), top=None):
    """Tucks the shirt behind the plates and drops the faces nobody can see."""
    e = edge[b.k]; it.clear(A.covers(b, 'torso'), only=('shirt',)); it.tuck('shirt', front + low, .015, where=lambda p: abs(p.x) < e or p.z < waist + .09); it.tuck('shirt', front, .002, bind=False, where=lambda p: abs(p.x) >= e and p.z >= waist + .09); it.tuck('shirt', ('arm_band', 'pauldron', 'collar'), .005, bind=False); it.cull('shirt', front + low, .06, 1)
    for p in it.parts:      # the neck ring stays with the collar, so a raised shoulder cannot push it through
        if p['name'] == 'shirt':
            for i, v in enumerate(p['v']):
                if v.z > b.cut['neck'] - .050 and abs(v.x) < (.092, .082)[b.k]: p.setdefault('over', {})[i] = {'Spine2': 1}
    if top is not None: yoke_top(it, b, **top)

# ---- hands ----
def glove(it, b, ramp, tris=215): it.limb_copy(lambda v, d: v.x > 0 and (d.startswith('LeftHand') or (d == 'LeftForeArm' and v.z < b.cut['wrist'] + .045)), .0045, tris, 'wrap', 'glove', ramp=ramp, smooth=60)
def fore(b, sq=3., n=2): h, t = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (t - h).normalized(); return lambda k, o, a=None: wear.box_ring(b.sect(('LeftForeArm',), h.lerp(t, k), d, .02), o, n, sq, a=a)
def hand_frame(b, k=.52):
    """Point on the back of the hand, and its (side, out, up) directions following the slope of the skin."""
    hh, ht = b.J['LeftHand'], b.E['LeftHand']; a = (hh - ht).normalized(); hs = tuple(q for q in set(b.dom) if q.startswith('LeftHand')); m = hh.lerp(ht, k); o = (X - a * X.dot(a)).normalized(); r, r0, r1 = [max((v - m).dot(o) for v, d in zip(b.V, b.dom) if d in hs and abs((v - m).dot(a) - q) < .014) for q in (0, -.026, .026)]; tilt = (a + o * (r1 - r0) / .052).normalized(); x = a.cross(o); n = tilt.cross(x); n = n if n.dot(o) > 0 else -n; return m + o * max(r, (r0 + r1) / 2), x, n, tilt

# ---- legs ----
def hang(b, zt, zb):
    """Hinged at the hip, swings out with the thigh."""
    def f(p): t = .35 + .6 * clamp((zt + .02 - p.z) / (zt - zb)); return {('Left' if p.x > 0 else 'Right') + 'UpLeg': t, 'Hips': 1 - t}
    return f
def knee_bind(b):
    kz = b.J['LeftLeg'].z
    def f(p): t = .15 + .7 * clamp((kz + .055 - p.z) / .11); s = 'Left' if p.x > 0 else 'Right'; return {s + 'UpLeg': 1 - t, s + 'Leg': t}
    return f
HB = ('Hips', 'Spine', 'LeftUpLeg', 'RightUpLeg')
def hip_band(it, b, role='metal', sq=3., off=.0125, tone=.04, **k):
    w = b.cut['waist']; q = [A.slice_(b, w + z, .015, .3, HB) for z in (.010, .80 * (b.J['LeftUpLeg'].z - w))]; return it.grid([wear.box_ring(s, off, 3, sq) for s in q], role, lambda p: Vector((p.x, p.y - .02, 0)), {'Hips': 1}, True, .006, False, tone=tone, deep=(.008, .008), name='hip_band', smooth=40, **k)
def under_hip(it, plate='hip_plate', gap=.012):
    """Trousers behind a hip plate swing with it and stay inside, so a raised thigh cannot show through."""
    q = next(p for p in it.parts if p['name'] == plate); T = [wear.BVHTree.FromPolygons(p['v'], [(f[0], f[i], f[i + 1]) for f in p['f'] for i in range(1, len(f) - 1)]) for p in it.parts if p['name'] == plate]; t = next(p for p in it.parts if p['name'] == 'trousers'); ax = axis(it.b, 'LeftUpLeg')
    for i, v in enumerate(t['v']):
        o = ax(Vector((abs(v.x), v.y, v.z))); o = Vector((math.copysign(o.x, v.x * o.x) if o.x else 0, o.y, o.z)).normalized()
        for tree in T:
            h = tree.ray_cast(v - o * .05, o, .16)[0]
            if h and (h.x > 0) == (v.x > 0): t.setdefault('over', {})[i] = q['bind']; g = (h - v).dot(o); t['v'][i] = v - o * max(0, gap - g); break
def front_tab(b, top=.070, low=.200, off=.026):
    """Middle and directions of the plate that hangs from the front of the hip band."""
    w = b.cut['waist']; y = [min(v.y for v, d in zip(b.V, b.dom) if d in HB and abs(v.x) < .06 and abs(v.z - z) < .02) for z in (w - .07, w - .19)]; a, e = Vector((0, y[0] - off, w - top)), Vector((0, min(y) - off + .006, w - low)); u = (a - e).normalized(); o = X.cross(u); o = o if o.y < 0 else -o; return a, e, u, o
def thigh(b, sq=3., n=3): return lambda k, o, a=None, rd=0.: ring(A.limb(b, 'LeftUpLeg', k), o, n, sq, a=a, rd=rd)
def knee_ring(b, sq=3., n=3, bones=('LeftUpLeg', 'LeftLeg')): kz = b.J['LeftLeg'].z; return lambda z, o, a=(-12, 192), rd=0.: ring(A.level(b, bones, kz + z, .014), o, n, sq, a=a, rd=rd, w=.75)
def leg_axis(b, z, bones=('LeftUpLeg', 'LeftLeg'), up=0.): c = A.level(b, bones, z)[0]; return lambda p: Vector((p.x - c.x, p.y - c.y, (p.z - z) * up))
def back_strap(it, b, k, ramp, w=.06): t = thigh(b, 3.2); it.grid([t(k, .0135, (196, 344)), t(k + w, .0135, (196, 344))], 'wrap', axis(b, 'LeftUpLeg'), {'LeftUpLeg': 1}, False, .003, True, ramp=ramp, sides='tb', name='strap', smooth=40)
def knee_strap(it, b, ramp, zs=(.018, -.012), role='wrap', off=.0135, a=(180, 360), **k): r = knee_ring(b, 3.2); it.grid([r(z, off, a) for z in zs], role, leg_axis(b, b.J['LeftLeg'].z), knee_bind(b), False, .003, True, ramp=ramp, sides='tb', name='strap', smooth=40, **k)

# ---- feet ----
class Foot:
    """Boot on the left foot, mirrored: leather copy of the foot, a sole, and rings across the foot for plates."""
    LG, FT, TOE = {'LeftLeg': 1}, {'LeftFoot': 1}, {'LeftToeBase': 1}
    def __init__(s, it, b, ramp, top=None, tris=170):
        s.it, s.b = it, b; s.top = top or b.cut['shin'] + .062; s.fb = ('LeftFoot', 'LeftToeBase'); it.limb_copy(lambda v, d: v.x > 0 and (d in s.fb or (d == 'LeftLeg' and v.z < s.top)), .0095, tris, 'wrap', 'boot', ramp=ramp, smooth=60)
        s.P = P = [v for v, d in zip(b.V, b.dom) if d in s.fb]; ft, tt = b.J['LeftFoot'], b.E['LeftToeBase']; s.D = Vector((tt.x - ft.x, tt.y - ft.y, 0)).normalized(); s.W = Vector((-s.D.y, s.D.x, 0)); s.d1, s.d0 = max(p.dot(s.D) for p in P), min(p.dot(s.D) for p in P); s.mid = ft.dot(s.W); s.leg = ('LeftLeg', 'LeftFoot')
    def shin(s, sq=3., n=3): return lambda z, o, a=(-8, 188), rd=0.: ring(A.level(s.b, s.leg, z, .016), o, n, sq, a=a, rd=rd, w=.55)
    def ax(s): return leg_axis(s.b, .22, ('LeftLeg',))
    def over(s, p): return p - (s.D * p.dot(s.D) + s.W * s.mid + U * .015)
    def cross(s, dd, o, zl, zcap=.10, sq=None, n=6):
        """Arch over the foot at distance dd, from the outer edge to the inner one."""
        q = [p for p in s.P if abs(p.dot(s.D) - dd) < .016]; a, e = min(p.dot(s.W) for p in q), max(p.dot(s.W) for p in q); zt = min(max(p.z for p in q), zcap) + o; m, r = (a + e) / 2, (e - a) / 2 + o; B = s.D * dd; S = ((-1, 0), (-1, .70), (-.70, 1), (.70, 1), (1, .70), (1, 0)) if not sq else [(-math.copysign(abs(math.cos(t)) ** (2 / sq), math.cos(t)), abs(math.sin(t)) ** (2 / sq)) for t in [math.pi * i / (n - 1) for i in range(n)]]
        return [B + s.W * (m + r * k) + U * (zl + (zt - zl) * z) for k, z in S]
    def toe(s, start=.080, taper=((.024, .06), (.030, .20)), role='metal', o=.0095, sq=None, n=6, tone=(0, .0, .05, .18), smooth=30, name='toe_cap', high=.034, **k):
        """Closed toe cup that moves with the toes; taper = (forward, how far the ring closes) for the last rings."""
        d1, D = s.d1, s.D; C = lambda dd, oo: s.cross(dd, oo, .010, sq=sq, n=n); e = C(d1 - .020, o - .001); top = max(p.z for p in e); e = [p + U * (max(0, high + .010 - top) if p.z > .012 else 0) for p in e]; ct = sum(e, Vector()) / n; ct.z = e[0].z + (ct.z - e[0].z) * .8
        rows = [C(d1 - start, o), C(d1 - (start + .010) / 2, o), e] + [[p.lerp(ct, q) + D * d for p in e] for d, q in taper]; v = [p for r in rows for p in r]; m = len(rows); f = [[i * n + j, i * n + j + 1, i * n + j + n + 1, i * n + j + n] for i in range(m - 1) for j in range(n - 1)] + [list(range((m - 1) * n, m * n)), list(range(n))[::-1]]
        T = [tone[min(i, len(tone) - 1)] for i in range(m - 1) for _ in range(n - 1)] + [.02, -.5]; s.it.put(v, f, role, s.TOE, lambda p: p - (D * min(p.dot(D), d1 - .01) + s.W * s.mid + U * .015), True, tone=T, smooth=smooth, name=name, **k)
    def sole(s, ramp, point=1.):
        so = []; d0, d1, D, W, P = s.d0, s.d1, s.D, s.W, s.P
        for dd in (d0 - .006, d0 + .03, d0 + .10, d1 - .08, d1 - .015, d1 + .006):
            q = [p for p in P if abs(p.dot(D) - max(d0 + .012, min(d1 - .015, dd))) < .022 and p.z < .06]; a, e = min(p.dot(W) for p in q) - .0065, max(p.dot(W) for p in q) + .0065; m, r = (a + e) / 2, (e - a) / 2 * (point if dd > d1 else 1); i = .006 if dd in (d0 - .006, d1 + .006) else 0; a, e = m - r, m + r; so.append([D * dd + W * (a + i) - U * .002, D * dd + W * (e - i) - U * .002, D * dd + W * (e - i) + U * .014, D * dd + W * (a + i) + U * .014])
        v = [p for r in so for p in r]; f = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(5) for j in (0, 1, 3)] + [[0, 1, 2, 3], [20, 21, 22, 23]]; s.it.put(v, f, 'dark', 'skin', lambda p: p - (D * max(d0 + .02, min(d1 - .02, p.dot(D))) + W * s.mid + U * .008), True, ramp=ramp, shift=-.1, smooth=30, name='sole')

# ---- head ----
class Head:
    """Measures the head and gives rings round it; heights count down from the top of the skull."""
    B = {'Head': 1}
    def __init__(s, b, pad=.009):
        s.b = b; s.top = t = max(v.z for v in b.V); H = [v for v, d in zip(b.V, b.dom) if d == 'Head']; q = [v for v in H if v.z > t - .09]; y0, y1 = min(v.y for v in q), max(v.y for v in q); s.cy = (y0 + y1) / 2; s.rx = max(max(abs(v.x) for v in q), max(abs(v.x) for v in H if v.z > t - (.182, .200)[b.k] + .02) - .004) + pad; s.ry = (y1 - y0) / 2 + pad + .002; s.C = Vector((0, s.cy, 0))
    def r(s, d, k=1., o=0., n=3, sq=2.5, a=None, rd=0., dy=0., both=False):
        c = (s.C + U * (s.top - d) + Vector((0, dy, 0)), X, F, (-s.rx * k, s.rx * k, -s.ry * k, s.ry * k)); R = ring(c, o, n, sq, a, rd, .4)
        return [p - F * rd * max(0, 1 - abs(p.x) / (s.rx * k * .4)) if both and p.y > s.cy + dy else p for p in R]
    def ax(s, p): return Vector((p.x, p.y - s.cy, 0))
    def dome(s, it, rows, tip, role='metal', tone=None, smooth=40, name='skull', dy=0., **k):
        """Closed crown from ready rings, lowest first, ending in one point."""
        n = len(rows[0]); rows = rows[::-1]; v = [s.C + U * (s.top - tip) + Vector((0, dy, 0))] + [p for r in rows for p in r]; f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + n * r + i, 1 + n * r + (i + 1) % n, 1 + n * (r + 1) + (i + 1) % n, 1 + n * (r + 1) + i] for r in range(len(rows) - 1) for i in range(n)]
        t = tone or [.10, .06, .02, 0, -.03]; low = min(p.z for p in rows[-1]); it.put(v, f, role, s.B, lambda p: p - (s.C + U * low), False, tone=[t[min(i, len(t) - 1)] for i in range(len(rows)) for _ in range(n)], smooth=smooth, name=name, **k)
    def guard(s, it, rows, role='metal', name='guard', lip=.006, tone=-.02, sides='blr', smooth=40, thin=.006, **k):
        """Open neck guard with a dark inner side; rows are functions of the extra offset."""
        it.grid([q(0) for q in rows], role, s.ax, s.B, False, lip, False, tone=tone, sides=sides, name=name, smooth=smooth, **k); it.grid([q(-thin) for q in rows], role, lambda p: -s.ax(p), s.B, False, 0, False, tone=-.45, name=name + '_inner', smooth=smooth, **k)

# ---- round and swept shapes for Copper and Skirl ----
def lathe(it, C, N, prof, n=14, role='metal', bind='skin', both=True, up=None, tone=None, smooth=40, sx=1., sy=1., **k):
    """Turned shape: prof is a list of (radius, height); a last radius of 0 closes it in a point. sx and sy stretch it."""
    N = Vector(N).normalized(); u = Vector(up) if up is not None else (U if abs(N.z) < .8 else F); u = (u - N * u.dot(N)).normalized(); r = u.cross(N); C = Vector(C); v, f, t = [], [], []; rows = [q for q in prof if q[0] > 0]; tip = prof[-1][0] == 0
    for a, h in rows: v += [C + N * h + (r * math.cos(TAU * i / n) * sx + u * math.sin(TAU * i / n) * sy) * a for i in range(n)]
    for i in range(len(rows) - 1): f += [[i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j] for j in range(n)]; t += [(tone or [0] * 9)[i]] * n
    if tip: m = len(v); v.append(C + N * prof[-1][1]); b = (len(rows) - 1) * n; f += [[b + j, b + (j + 1) % n, m] for j in range(n)]; t += [(tone or [0] * 9)[len(rows) - 1]] * n
    return it.put(v, f, role, bind, lambda p: p - (C - N * .06), both, tone=t, closed=False, smooth=smooth, **k)
TAU = 2 * math.pi
def disc(it, C, N, r, dish=.020, boss=.3, rim=.007, bind='skin', both=True, n=14, up=None, **k):
    """Dished disc with a rolled rim, and a round boss when boss is above 0."""
    P = [(r * .97, -rim * 1.3), (r + rim * .6, -.004), (r + rim * .9, rim * .55), (r + rim * .1, rim * 1.25), (r - rim * 1.1, rim * .30), (r * .62, dish * .72)]; T = [-.3, -.12, .16, .02, -.12, .02]
    P += [(r * boss * 1.15, dish * .98), (r * boss * .85, dish * 1.30), (r * boss * .45, dish * 1.62), (0, dish * 1.75)] if boss else [(r * .28, dish * .97), (0, dish)]; T += [-.10, .14, .18, .22] if boss else [.05, .08]
    return lathe(it, C, N, P, n, 'metal', bind, both, up, T, **k)
def tie(it, at, k, dk, role, ax, bind, h=.0045, off=.0125, loop=True, both=True, name='tie', **q):
    """A cord bound round a limb: three rows, highest in the middle."""
    return it.grid([at(k - dk, off - .003), at(k - dk * .35, off + h), at(k + dk * .35, off + h), at(k + dk, off - .003)][::1], role, ax, bind, loop, 0, both, tone=[t for t in (-.12, .10, -.12) for _ in range(len(at(k, off)) - (0 if loop else 1))], name=name, smooth=70, **q)
def roll(it, R, r, ax, bind='skin', role='metal', both=True, loop=True, n=5, name='roll', tone=.12, **k):
    """Rolled edge along a ring: a thin tube, its hidden side left out."""
    m = len(R); rows = []
    for i in range(n):
        a = math.radians(-115 + 230 * i / (n - 1)); row = []
        for j, p in enumerate(R):
            o = ax(p).normalized(); d = (R[(j + 1) % m] - R[j - 1]) if loop else R[min(m - 1, j + 1)] - R[max(0, j - 1)]; w = o.cross(d).normalized(); w = w if w.z > 0 else -w; row.append(p + o * r * math.cos(a) + w * r * math.sin(a))
        rows.append(row)
    return it.grid(rows, role, ax, bind, loop, 0, both, tone=tone, name=name, smooth=70, **k)
def ribbon(it, land, P, w, role, bind, off=.004, both=True, name='strap', n=5, lip=.004, w1=None, crest=0., **k):
    """A strip laid on a plate along (x, z) points; w1 tapers the end and crest raises the middle into a ridge."""
    Q = [Vector(p) for p in P]; S = []
    for i in range(n):
        t = i / (n - 1) * (len(Q) - 1); j = min(len(Q) - 2, int(t)); S.append(Q[j].lerp(Q[j + 1], t - j))
    rows = [[], [], []] if crest else [[], []]
    for i, p in enumerate(S):
        d = (S[min(n - 1, i + 1)] - S[max(0, i - 1)]).normalized(); q = Vector((-d.y, d.x)); h = mix(w, w if w1 is None else w1, i / (n - 1)); A_ = [(1, off), (0, off + crest * (1 - .6 * i / (n - 1))), (-1, off)] if crest else [(1, off), (-1, off)]
        for r, (s, o) in zip(rows, A_): r.append(land(*(p + q * h * s), o))
    c = sum((p for r in rows for p in r), Vector()) / sum(map(len, rows)); return it.grid(rows, role, lambda p: F, bind, False, lip, both, name=name, **k)
swell = lambda w, a=.10, b=.88, p=.9: (lambda t: w * max(0, math.sin(math.pi * min(1, a + t * b))) ** p + .001)
def bez(P):
    P = [Vector(p) for p in P]; return lambda t: P[0] * (1 - t) ** 3 + P[1] * 3 * (1 - t) ** 2 * t + P[2] * 3 * (1 - t) * t * t + P[3] * t ** 3
def fin(it, P, W, w, th, bind, both=True, n=7, role='metal', name='fin', tone=.06, smooth=30, **k):
    """Swept fin with a diamond section, ending in a point. W is its broad direction; w(t) and th(t) are half sizes."""
    f = bez(P); W = Vector(W).normalized(); v, q, T = [], [], []
    for i in range(n - 1):
        t = i / (n - 1); c = f(t); d = (f(min(1, t + .02)) - f(max(0, t - .02))).normalized(); a = (W - d * W.dot(d)).normalized(); b = d.cross(a); v += [c + a * w(t), c + b * th(t), c - a * w(t), c - b * th(t)]
    v.append(f(1)); m = len(v) - 1
    for i in range(n - 2): q += [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for j in range(4)]; T += [tone, tone - .05, tone - .05, tone]
    q += [[m - 4 + j, m - 4 + (j + 1) % 4, m] for j in range(4)] + [[3, 2, 1, 0]]; T += [tone] * 5; cs = [f(i / 24) for i in range(25)]
    return it.put(v, q, role, bind, lambda p: p - min(cs, key=lambda c: (c - p).length), both, tone=T, name=name, smooth=smooth, **k)

def boxed(sec, off, g, sq):
    """One point of a rounded box at g degrees (0 side, 90 front)."""
    c, x, y, e = sec; rx, ry = (e[1] - e[0]) / 2 + off, (e[3] - e[2]) / 2 + off; q, d = math.cos(math.radians(g)), math.sin(math.radians(g)); return c + x * ((e[0] + e[1]) / 2 + rx * math.copysign(abs(q) ** (2 / sq), q)) + y * ((e[2] + e[3]) / 2 + ry * math.copysign(abs(d) ** (2 / sq), d))


# ---- hide and cloth ----
def cross(it, P, N, up, w=.015, h=.012, bind='skin', both=True, ramp=None, role='accent', t=.0034, name='stitch'):
    """Wide cross stitch: two thin strips, slightly raised where they meet."""
    N = Vector(N).normalized(); u = Vector(up); u = (u - N * u.dot(N)).normalized(); r = u.cross(N); P = Vector(P)
    for d in (-1, 1): g = (r * w + u * d * h); l = g.length; g = g / l; q = N.cross(g); it.grid([[P + g * a * l + q * e + N * (.0035 if a == 0 else 0) for a in (-1, 0, 1)] for e in (-t, t)], role, lambda p: N, bind, False, 0, both, ramp=ramp, tone=.08, name=name)
def halves(R, g=.014, s=.012):
    """Splits full 12-point rings into an open left front slab and a back slab, with a gap down the front and at the sides."""
    g = g if callable(g) else (lambda i, q=g: q); f = [[r[0] + F * s, r[1], r[2], Vector((g(i), r[3].y, r[3].z))] for i, r in enumerate(R)]; k = [[r[6] - F * s, *r[7:12], r[0] - F * s] for r in R]; return f, k
def skirt_bind(b, w0, top=.03, deep=.10, share=.55):
    """Short skirt under a belt: rigid at the belt, then the outer parts swing with the thighs."""
    sp = b.spine()
    def f(p):
        if p.z > w0 - top: return sp(p)
        t = share * clamp((w0 - top - p.z) / deep) * clamp(abs(p.x) / .08); return {'Hips': 1 - t, ('Left' if p.x > 0 else 'Right') + 'UpLeg': t}
    return f
def panel_bind(b, zt, zb):
    """Long front or back panel: hangs from the hips, each half carried by its own leg, and falls again below the knee."""
    kz = b.J['LeftLeg'].z
    def f(p):
        a = clamp((zt - p.z) / (zt - zb)); a = .92 * a * a * (3 - 2 * a); g = .75 * clamp((kz + .06 - p.z) / .14); s = .5 + .5 * clamp(p.x / .09, -1, 1); w = {'Hips': 1 - a, 'LeftUpLeg': a * s * (1 - g), 'LeftLeg': a * s * g, 'RightUpLeg': a * (1 - s) * (1 - g), 'RightLeg': a * (1 - s) * g}; return {k: v for k, v in w.items() if v > 0}
    return f
