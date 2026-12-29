# Ashsteel: pale stone columns split by one ember seam. Reference: benchmarks/references/Plate/08 Ashsteel.png, build brief: benchmarks/briefs/plate/08_ASHSTEEL.md.
# What makes it its own: upright six-sided tower shoulders, large flat facets that meet at firm angles, one seam down the middle, and a body that leans forward at brow, chest and toes.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe, strap
from plate import Hull, Limb, under, gore, plate, curve, line, soft, clamp, mix, seat
from slab import Flat, normal, slim, nape
from fur import local
ASH = ('#38302a', '#6a5d53', '#93857a', '#c4b6a8'); EMBER = ('#5c260b', '#a84a15', '#d56a22', '#f0a060'); CHAR = ('#141110', '#221d1a', '#322b27', '#4a413b'); MAIL = ('#191716', '#2a2725', '#3d3936', '#5b5551'); HIDE = ('#2a1a11', '#442b1c', '#5f3f2a', '#866046')
new = lambda b, n, slot: Worn(b, 'x', 'Ashsteel ' + n, slot, 'steel', 9000, metal=ASH); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN, HD = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}, {'Head': 1}
SP = lambda n: tuple(i / n for i in range(1, n)); PL = dict(rim='', bevel='tblr', edges='tblr', smooth=7, bw=.0055, bd=.0035); HV = dict(bw=.0095, bd=.0060, th=.0090)      # plain firm bevels; HV only on the edges that lead the eye
G = .0042      # half the width of the seam

def seam(it, S, z0, z1, bind, name='seam', a=0., n=6, half=None, o=0.):
    """The one ember seam: a narrow floor lying in the gap between two plates."""
    w = half or (lambda h: 2.6); plate(it, S, lambda t: a - w(mix(z0, z1, t)), lambda t: a + w(mix(z0, z1, t)), z0, z1, cols=(.5,), rows=SP(n), off=o - .005, rim='', edges='', bind=bind, both=False, role='wrap', ramp=EMBER, name=name, smooth=60)

class Net:
    """Large planes given by their corners: A[column][row] are angles, Z[column][row] heights on the hull. Every plane is one cell, so its edges stay hard."""
    def __init__(s, H, A, Z, ext=0.): s.H, s.A, s.Z, s.e, s.n, s.m = H, A, Z, ext, len(A), len(A[0])
    def p(s, i, j, o): return s.H(s.A[i][j], s.Z[i][j], o + s.e)
    def __call__(s, a, h, o=0.):
        x, y = a / 100, -h / .1; i, j = max(0, min(s.n - 2, int(x))), max(0, min(s.m - 2, int(y))); u, w = x - i, y - j
        return s.p(i, j, o).lerp(s.p(i + 1, j, o), u).lerp(s.p(i, j + 1, o).lerp(s.p(i + 1, j + 1, o), u), w)
    def line(s, i):      # the edge down the middle, read by height, for the seam; angles become millimetres
        def S(a, z, o=0.):
            j = 0
            while j < s.m - 2 and z < s.Z[i][j + 1]: j += 1
            q, r = s.p(i, j, o), s.p(i, j + 1, o); return Vector((a * .001, mix(q.y, r.y, (z - q.z) / (r.z - q.z)), z))
        return S
    def plate(s, it, **k): return plate(it, s, 0, 100 * (s.n - 1), 0, -.1 * (s.m - 1), cols=SP(s.n - 1), rows=SP(s.m - 1), **k)

def chest_hull(b):
    if b.k == 0: r = [(1.03, .146, .124, .118, 2.5), (1.12, .150, .130, .128, 2.5), (1.225, .176, .150, .168, 2.6), (1.255, .182, .170, .176, 2.6), (1.36, .186, .142, .188, 2.6), (1.41, .172, .100, .178, 2.4), (1.445, .146, .076, .160, 2.3), (1.475, .114, .064, .140, 2.1)]
    else: r = [(1.075, .124, .108, .092, 2.4), (1.145, .126, .118, .095, 2.4), (1.225, .150, .138, .128, 2.5), (1.255, .156, .156, .137, 2.6), (1.325, .156, .112, .135, 2.5), (1.37, .132, .076, .122, 2.3), (1.40, .104, .066, .108, 2.2), (1.425, .088, .066, .098, 2.1)]
    return Hull(r)

def torso(b):
    it = new(b, 'Faceted Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, hem, wt, bk = Z(b, 1.460, 1.394), Z(b, 1.046, 1.090), Z(b, 1.120, 1.145), Z(b, 1.240, 1.243); m0 = Z(b, 1.172, 1.186); up = Z(b, 1.36, 1.325)
    SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - m0) / .08))
    # belly: a flat plane falling back from the break, with a side facet cut off by a slanting edge
    zb = [bk + .030, bk - .016, wt, hem]; four = lambda *a: [list(x) for x in a]; dip = lambda s, t: .002 - .007 * (1 - soft(t / .3)); sm = lambda z: 5.2; dg = lambda a, z, k=1.: math.degrees(math.asin(min(.9, (G / H.w(z)) ** (H.q(z) / 2)))) if a == 0 else 180 - math.degrees(math.asin(min(.9, (G / H.w(z)) ** (H.q(z) / 2))))
    front = Net(H, four([dg(0, z) for z in zb], (58, 53, 44, 40)), [zb, zb]); front.plate(it, off=dip, bind=WB, name='belly', **{**PL, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.02)
    Net(H, four((52, 48, 40, 36), (76, 74, 70, 68), (97,) * 4), [zb] * 3, .002).plate(it, off=lambda s, t: dip(s, t) - .006, bind=WB, name='belly_side', **{**PL, 'bevel': 'b', 'edges': 'b'}, lip=.02)
    seam(it, front.line(0), bk + .03, hem + .002, WB, half=sm, o=.002)
    # chest: one block that juts forward and ends in a hard break, lowest in the middle
    nk = lambda s: top - .052 * f * (1 - soft(s / .7)) - .022 * soft((s - .7) / .3); lo = lambda s: bk + .024 * f * s; zc = [[nk(s), up, lo(s)] for s in (0., .46, 1.)]
    chest = Net(H, four([dg(0, z) for z in zc[0]], (34,) * 3, (80, 71, 82)), zc); chest.plate(it, off=lambda s, t: .010 + .004 * t, bind=CH, name='breast', **{**PL, **HV, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.03)
    seam(it, chest.line(0), nk(0) + .002, bk + .004, CH, half=sm, o=.011)
    # back: the same break, four large facets and the seam down the spine
    zr = [[top - .006 - .028 * soft((s - .3) / .4), up, bk + .030 * f * (1 - s) - .012 * f * s] for s in (0., .54, 1.)]; back = Net(H, four((100, 109, 98), (142,) * 3, [dg(1, z) for z in zr[2]]), zr); back.plate(it, off=lambda s, t: .010 + .003 * t, bind=CH, name='back', **{**PL, **HV, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.03)
    low = Net(H, four((88,) * 4, (108,) * 4, (142,) * 4, [dg(1, z) for z in zb]), [zb] * 4); low.plate(it, off=lambda s, t: dip(s, t) - .005, bind=WB, name='belly_back', **{**PL, 'bevel': 'rb', 'edges': 'rb'}, lip=.02)
    seam(it, back.line(2), zr[2][0] + .002, bk - .004, CH, half=sm, o=.011); seam(it, low.line(3), bk + .03, hem + .002, WB, half=sm, o=-.003)
    collar(it, b, f); shoulders(it, b, f)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.76, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 58 or a > 136), bind=SB, share=.84); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, m0 - .04, off=-.025, a=(34, 156), keep_front=62, sink=.006); return it

def collar(it, b, f):
    """Six-sided, open at the throat, on a sloped base."""
    r = [(1.405, .150, .116, .160, 2.2), (1.452, .112, .098, .136, 2.2), (1.520, .113, .104, .134, 2.2)] if b.k == 0 else [(1.345, .130, .098, .130, 2.2), (1.392, .098, .090, .106, 2.2), (1.458, .098, .094, .104, 2.2)]
    N = Flat(Hull(r), (0, 48, 90, 132, 180), [q[0] for q in r], True); t = r[2][0] - .008; m = r[1][0]
    plate(it, N, line((0, 17), (.55, 7), (1, 3)), 180, lambda s: t - .012 * f * (1 - soft(s / .3)), lambda s: r[0][0] + .004 - .020 * f * (1 - soft(s / .3)), cols=(.24, .48, .73), rows=(.30, .585), off=.004, bind=CH, name='collar', **{**PL, **HV, 'bevel': 'tlb', 'edges': 'tlb'}, lip=.05)

class Tower:
    """An upright six-sided column. a: 0 front, 90 outward, 180 back, -90 toward the neck; u runs down through the rows (length along the axis, half width, half depth)."""
    K = ((-90, -.84, 0.), (-30, -.50, -.90), (30, .52, -1.), (90, 1., 0.), (150, .52, 1.), (210, -.50, .94), (270, -.84, 0.))
    def __init__(s, c0, c1, rows): s.c0, s.d, s.rows = Vector(c0), (Vector(c1) - Vector(c0)).normalized(), rows; s.x = Vector((-s.d.z, 0, s.d.x)).normalized()
    def __call__(s, a, u, o=0.):
        i = min(len(s.rows) - 2, max(0, int(u))); l, w, d = (mix(p, q, u - i) for p, q in zip(s.rows[i], s.rows[i + 1])); a = (a + 90) % 360 - 90 if a != 270 else 270; j = min(5, int((a + 90) // 60)); k = (a + 90) / 60 - j; x, y = (mix(s.K[j][n], s.K[j + 1][n], k) for n in (1, 2)); return s.c0 + s.d * l + s.x * (x * (w + o)) + Vector((0, 1, 0)) * (y * (d + o))

def shoulders(it, b, f):
    """Tower: a cap, a wide ledge and a column with a foot rim, all on the upper arm; one small plate beneath."""
    LA = {'LeftArm': 1}; w, d = Z(b, .094, .074), Z(b, .131, .097); y = Z(b, .048, .037); c0, c1 = Z(b, ((.188, y, 1.482), (.236, y, 1.246)), ((.150, y, 1.426), (.190, y, 1.206))); L = (Vector(c1) - Vector(c0)).length
    R = [(.000, .42 * w, .40 * d), (.007, .50 * w, .48 * d), (.028, .52 * w, .50 * d), (.029, .47 * w, .45 * d), (.036, .50 * w, .50 * d), (.068 * f, 1.18 * w, 1.13 * d), (.084 * f, 1.20 * w, 1.15 * d), (.092 * f, 1.00 * w, 1.00 * d)]; T = Tower(c0, c1, R); n = len(R) - 1; six = tuple(k / 6 for k in range(1, 6)); k_ = dict(rim='', bevel='', smooth=20, bind=LA)
    plate(it, T, -90, 270, 0, n, cols=six, rows=tuple(i / n for i in range(1, n)), off=0., edges='', name='tower_cap', **k_); it.put([T(a, 0) for a, *_ in T.K[:6]], [list(range(6))], 'metal', LA, lambda p: -T.d, True, closed=False, name='tower_cap', smooth=20)
    lid = [T(a, 5, -.004) for a, *_ in T.K[:6]]; it.put(lid, [list(range(6))], 'metal', LA, lambda p: T.d, True, closed=False, name='tower_cap', smooth=20, tone=[-.4])      # closes the roof from below
    R2 = [(.080 * f, .97 * w, .97 * d), (L - .030 * f, .95 * w, .95 * d), (L - .024 * f, 1.07 * w, 1.06 * d), (L, 1.07 * w, 1.06 * d)]; T2 = Tower(c0, c1, R2); m = len(R2) - 1
    plate(it, T2, -42, 222, 0, m, cols=tuple((a + 42) / 264 for a in (-30, 30, 90, 150, 210)), rows=tuple(i / m for i in range(1, m)), off=0., edges='blr', inside=True, th=.010, lip=.02, name='tower', **k_)
    # the small plate below lies along the arm
    h, e = b.J['LeftArm'], b.E['LeftArm']; U0 = Limb(b, ('LeftArm',), h, e - h, (1, 0, .4), [(q, .012) for q in (.10, .14, .18, .22)]); k = (e - h).length; U1 = Flat(U0, (-80, -30, 30, 80), (.36 * k, .72 * k), True)
    plate(it, U1, -64, 64, .40 * k, lambda s: .70 * k - .012 * abs(2 * s - 1), cols=(.297, .703), rows=(.5,), off=lambda s, t: .004 + .006 * t, bind=LA, name='arm_plate', inside=True, **{**PL, 'bevel': 'blr', 'edges': 'blr'})

def hands(b):
    it = new(b, 'Column Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V0 = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .012), (.05, .012), (.10, .012), (.15, .011), (L - .02, .010))); V = Flat(V0, (-150, -90, -30, 30, 90, 150), (-.045, .060, L - .030), True); A6 = (-150, 150)
    # a long six-sided plate, wide at the elbow
    plate(it, V, -150, 150, lambda s: -.030 + .040 * soft((abs(2 * s - 1) - .35) / .5), L - .040 * f, cols=(.2, .4, .6, .8), rows=(.36, .7), off=lambda s, t: .002 + .016 * (1 - t) ** 1.6, bind=B, name='forearm', inside=True, **{**PL, **HV, 'bevel': 'tb', 'edges': 'tblr'})
    W = Flat(V0, (-180, -120, -60, 0, 60, 120, 180), (L - .06, L), True); plate(it, W, -180, 180, L - .046 * f, L - .008, cols=SP(6), rows=(), off=.0075, bind=B, name='wrist_ring', lip=.02, **{**PL, 'th': .009, 'bevel': 'tb', 'edges': 'tb'})
    p, x, nn, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M0 = Limb(b, hb, hh, ht - hh, nn, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); M = Flat(M0, (-70, -22, 22, 66, 112), (-.05 * hl, .45 * hl, .95 * hl), True)
    plate(it, M, -62, 106, -.06 * hl, lambda s: hl * (.62 + .05 * (1 - abs(2 * s - 1))), cols=(.238, .5, .762), rows=(.5,), off=.004, bind=HB_, name='hand_plate', lip=.012, **PL)
    for a0, a1 in ((-60, 16), (24, 104)): plate(it, M, a0, a1, .64 * hl, .92 * hl, cols=(.5,), rows=(.5,), off=lambda s, t: .0085 + .0035 * (1 - abs(2 * t - 1)), bind=HB_, name='knuckle', lip=.010, **PL)
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M0.tuck(it, 'glove', -.05 * hl, .95 * hl, .0050, lambda u: (u - hh).dot(nn) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(nn) > .008})
    V0.tuck(it, 'glove', .0, L - .004, .006); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .226, .176, .204, 2.4), (.68, .222, .170, .200, 2.4), (.78, .212, .160, .192, 2.4), (.88, .190, .146, .178, 2.4), (.96, .160, .131, .152, 2.3), (1.02, .146, .123, .125, 2.3), (1.06, .140, .120, .113, 2.3)]
    else: r = [(.60, .224, .166, .195, 2.35), (.70, .220, .160, .191, 2.35), (.80, .210, .149, .183, 2.35), (.90, .187, .133, .168, 2.35), (.98, .158, .118, .146, 2.3), (1.04, .136, .110, .113, 2.3), (1.08, .124, .107, .092, 2.3), (1.11, .118, .106, .086, 2.3)]
    return Hull(r)

def legs(b):
    it = new(b, 'Column Leg Armor', 'legs'); trousers(it, low=-.004, ramp=MAIL); H = hip_hull(b); f = (1., .97)[b.k]; belt = Z(b, 1.076, 1.118); bb = belt - .050; BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    fw = lambda v: soft((-v.y - .01) / .07)      # in front the strips go fully with the thigh, or it comes through them in the run
    mid = lambda k_: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(mix(k_, 1., fw(v)) * soft((bb - mix(.02, -.01, fw(v)) - v.z) / mix(.22, .13, fw(v))), clamp(.5 + v.x / mix(.16, .11, fw(v))))
    plate(it, H, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=lambda s, t: .016 + .002 * t, rim='', bevel='tb', edges='tb', lip=.014, th=.007, bind=BT, center=True, role='wrap', ramp=HIDE, name='belt', smooth=50)
    zc = (belt + bb) / 2; y = H(0, zc, .018).y; w, h = .043 * f, .036 * f; ho = lambda k, d: [Vector((w * k * x, y - d, zc + h * k * z)) for x, z in ((-1, 0), (-.55, -1), (.55, -1), (1, 0), (.55, 1), (-.55, 1))]      # plain six-sided buckle
    v = ho(1., 0.) + ho(1., .006) + ho(.90, .010) + ho(.66, .010) + ho(.60, .002); it.put(v, [q for r in range(4) for i in range(6) for q in [[r * 6 + (i + 1) % 6, r * 6 + i, r * 6 + 6 + i, r * 6 + 6 + (i + 1) % 6][::-1]]], 'metal', {'Spine': 1}, None, False, closed=False, name='buckle', smooth=20)
    it.block((w * .1, y - .008, zc), (w * .72, .0045, .0042), None, 'metal', .3, {'Spine': 1}, False, name='buckle')
    stiff = lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(.60 * soft((bb - .02 - v.z) / .22), clamp(.5 + v.x / .60))
    # upright strips side by side, cut to different lengths like broken columns; every second one stands forward
    def strip(a0, a1, top, z, o, k_, cut=0., tip=.5, name='column', rows=(.22, .48, .75)):
        F = Flat(H, (a0, a1), (z - .02, mix(z, top, .45), mix(z, top, .8), top)); e = line((0, z + .020 + cut), (.24, z + cut * .5), (.76, z - cut * .5), (1, z + .020 - cut)); am, ah = (a0 + a1) / 2, (a1 - a0) / 2; hw_ = lambda t: ah * (H.w(z) / H.w(mix(top, z, t))) ** .7; sag = H.w(z) * (1 - math.cos(math.radians(a1 - a0) / 2))
        plate(it, F, lambda t: am - hw_(t), lambda t: am + hw_(t), top, e, cols=(.24, .76), rows=rows, off=lambda s, t: o + sag * .8 - .010 * (max(0., abs(2 * s - 1) - .68) / .32) - .026 * (1 - soft(t / .30)), bind=mid(k_), name=name, **{**PL, **HV, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.03)
    z1, z2, z3, z4 = Z(b, (.950, .820, .690, .625), (.985, .850, .715, .645))
    strip(75, 113, bb + .01, z4, .004, .86); strip(150, 176, bb + .01, z3 + .02, -.012, .86, -.006)
    # the two inner plates meet in the middle below the short plate and form its point; each goes with its own thigh, so the gap opens only when a leg is raised
    def own(v):
        w = .90 * soft((bb - .02 - v.z) / .25); k_ = .78 + .22 * soft(abs(v.x) / .05); me, he = ('LeftUpLeg', 'RightUpLeg') if v.x > 0 else ('RightUpLeg', 'LeftUpLeg'); return {n_: q for n_, q in {me: w * k_, he: w * (1 - k_), 'Hips': 1 - w}.items() if q > 1e-4}
    zi = Z(b, .722, .746)
    zu = Z(b, .925, .955)          # they begin just above the lower edge of the short plate, so nothing rises over the belt
    plate(it, Flat(H, (0, 22, 46), (zi - .01, mix(zi, zu, .5), zu + .01)), lambda t: math.degrees((.0022 + Z(b, .021, .016) * soft(t)) / H.w(mix(zu, zi, t))), lambda t: mix(40, 45, t), zu, lambda s: zi + .085 * s, cols=(.25, .5, .75), rows=(.22, .48, .75), off=lambda s, t: .004 - .006 * (1 - soft(t / .30)), bind=own, name='inner_plate', **{**PL, **HV, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.03)
    plate(it, Flat(H, (0, 22, 46), (zu - .06, zu, bb + .01)), 6, 45, bb + .01, zu - .045, cols=(.4, .75), rows=(.5,), off=-.012, bind=HP, name='inner_top', **{**PL, **HV, 'bevel': '', 'edges': ''}, lip=.02)          # fixed to the hips, closes the space between belt and inner plate
    strip(41, 79, bb + .01, z3, .011, .86, .004); strip(109, 153, bb + .01, z3 - .022, .011, .86, -.004)
    for a0, a1, z in ((24, 52, z1), (56, 96, z1 - .035), (100, 138, z1 - .010)): strip(a0, a1, bb + .014, z, .024, .86, name='hip_tab', rows=(.45,))
    # the long middle plates, in front and behind, each split by the seam
    for back in (0, 1):
        tip = Z(b, .876, .904) if not back else Z(b, .725, .745); gz = lambda z: math.degrees(math.asin(min(.9, (G / H.w(z)) ** (H.q(z) / 2)))) if not back else 0.; hf = (.050, .060) if not back else (.060, .096); T_ = bb + .012
        def C(x, z, o=0., back=back):      # drawn across by width in metres, flat from the seam to each side
            q = H(8 if not back else 172, z, o); sg = 1 if not back else -1; return Vector((x, q.y + sg * .30 * max(0., abs(x) - .012) + sg * .0, z))
        wd = lambda t, hf=hf: mix(hf[0], hf[1], soft(t / .75)); lo = lambda s, tip=tip, back=back: tip + (.060 * s if back else .030 * max(0., s - .40) / .60); MB = mid(.86) if back else stiff
        for under_ in ((0,) if not back else (1, 0)):
            dz = -.045 * under_; o = .020 if not back else .030 - .010 * under_; plate(it, C, G, lambda t, u=under_: wd(t) * (1 + .22 * u) * f, T_, lambda s, dz=dz, lo=lo: lo(s) + dz, cols=(.45, .8), rows=(.2, .45, .75), off=lambda s, t, o=o: o + .010 * soft(t / .6) - .012 * (1 - soft(t / .25)), bind=MB, name='middle_plate', **{**PL, **HV, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.03)
        plate(it, lambda x, z, o=0.: C(x, z, o), -.007, .007, T_, tip + .012, cols=(.5,), rows=SP(5), off=lambda s, t, o=(.020 if not back else .030): o + .010 * soft(t / .6) - .012 * (1 - soft(t / .25)) - .005, rim='', edges='', bind=MB, both=False, role='wrap', ramp=EMBER, name='seam', smooth=60)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .60, .62), Z(b, .80, .82), lambda a, z: False, share=.90, wide=1.5); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.82, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.76, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); seat(it, H, Z(b, .770, .795), bb - .004, mid(.86)); it.shin.tuck(it, 'trousers', .030, .60, .008); it.kneecap.tuck(it, 'trousers', -.09, .10, .012); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length
    K0 = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .014), (-.08, .015), (-.03, .017), (.0, .018), (.04, .018)), O); zt, zb = Z(b, .604, .616), Z(b, .464, .476)
    G0 = Limb(b, ('LeftLeg',), J, dn, FR, ((.02, .006), (.09, .007), (.15, .010), (.22, .010), (.29, .010), (L - .085, .012)), O, half=.024); it.shin, it.kneecap = G0, K0; top, bt = hz(Z(b, .452, .464)), hz(Z(b, .142, .140)); F = Flat(G0, (-180, -118, -52, 0, 52, 118, 180), (top - .02, hz(.33), bt), True)
    # the knee: a large upright wedge. A flat six-sided front, a ridge above and below it, and a foot that laps over the collar on the shin
    zt, zb = Z(b, .628, .638), Z(b, .436, .449); zm = (zt + zb) / 2 + .004; hh = (zt - zb) / 2; Q = lambda a, z, o: (K0 if z > J.z - .02 else G0)(a, hz(z), o)
    out = [(0, 1., .012), (44, .62, .010), (64, .02, .010), (48, -.74, .020), (0, -1., .026), (-40, -.74, .020), (-50, .02, .010), (-36, .62, .010)]; n = len(out); O0 = [Q(a, zm + hh * z, -.004) for a, z, o in out]; O1 = [Q(a, zm + hh * z, o) for a, z, o in out]
    yf = min(p.y for p in O1) - .016; x0 = Q(0, zm, 0.).x; fw, fh = .026 * f, .036 * f; FF = [Vector((x0 + fw * x, yf + .004 * abs(z), zm + fh * z)) for x, z in ((0, 1.), (1, .45), (1, -.45), (0, -1.), (-1, -.45), (-1, .45))]; fm = sum(FF, Vector()) / 6; sx = 1 if O1[2].x > x0 else -1
    if sx < 0: FF = [FF[0]] + FF[1:][::-1]
    near = [0, 1, None, 2, 3, 4, None, 5]; O2 = [p.lerp(FF[q] if q is not None else (FF[1] + FF[2]) / 2 if i == 2 else (FF[4] + FF[5]) / 2, .10) + Vector((0, -.0035, 0)) for i, (p, q) in enumerate(zip(O1, near))]; c = Q(0, zm, -.05); I = lambda r, i: r * n + i % n; F_ = lambda i: 3 * n + i % 6
    it.put(O0 + O1 + O2 + FF, [[I(r, i), I(r, i + 1), I(r + 1, i + 1), I(r + 1, i)] for r in (0, 1) for i in range(n)] + [[I(2, 0), I(2, 1), F_(1), F_(0)], [I(2, 1), I(2, 2), F_(1)], [I(2, 2), F_(2), F_(1)], [I(2, 2), I(2, 3), F_(2)], [I(2, 3), I(2, 4), F_(3), F_(2)], [I(2, 4), I(2, 5), F_(4), F_(3)], [I(2, 5), I(2, 6), F_(4)], [I(2, 6), F_(5), F_(4)], [I(2, 6), I(2, 7), F_(5)], [I(2, 7), I(2, 0), F_(0), F_(5)], [F_(i) for i in range(6)]], 'metal', KN, lambda p: p - c, True, tone=[-.05] * n + [.22] * n + [.03, 0., 0., 0., -.03, -.03, 0., 0., 0., .03, .10], closed=False, name='knee', smooth=7)
    for sg in (1, -1):      # the shin in two halves with the seam between
        plate(it, F, *((3.6, 180) if sg > 0 else (-180, -3.6)), top, bt - .010, cols=((.27, .648) if sg > 0 else (.352, .73)), rows=(.16, .38, .66), off=lambda s, t: -.003 * (1 - soft(t / .12)) + .008 * soft(t / .16) * (1 - soft((t - .16) / .6)), bind=KN, name='greave', lip=.02, **{**PL, 'bevel': 'l' if sg > 0 else 'r', 'edges': 'tl' if sg > 0 else 'tr'})
    plate(it, F, -4.6, 4.6, top, bt, cols=(.5,), rows=SP(6), off=lambda s, t: -.005 - .003 * (1 - soft(t / .12)) + .008 * soft(t / .16) * (1 - soft((t - .16) / .6)), rim='', edges='', bind=KN, role='wrap', ramp=EMBER, name='seam', smooth=60)
    C = Flat(G0, (-80, -46, 0, 46, 80), (top - .03, top + .05), True); plate(it, C, -72, 72, lambda s: top - .012 + .010 * abs(2 * s - 1), lambda s: top + .040 - .026 * abs(2 * s - 1), cols=(.2, .5, .8), rows=(.5,), off=lambda s, t: (.017 - .006 * t) * (1 - .7 * soft((abs(2 * s - 1) - .6) / .4)), bind=KN, name='shin_collar', inside=True, **{**PL, **HV})
    R = Flat(G0, (-180, -120, -60, 0, 60, 120, 180), (bt - .05, bt + .01), True); plate(it, R, -180, 180, lambda s: bt - .036 - .006 * math.cos(math.tau * (s - .5)), lambda s: bt + .002, cols=SP(6), rows=(), off=.0095, bind=KN, name='ankle_ring', lip=.02, **{**PL, 'th': .009, 'bevel': 'tb', 'edges': 'tb'})

def feet(b):
    it = new(b, 'Wedge Boots', 'feet'); f = (1., .94)[b.k]; FT = {'LeftFoot': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, ASH, CHAR, top, finish=True, snug=.004, grow=.0060); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .080 * f
    # the toe: a wedge of a few flat planes from the ball of the foot to a square, blunt end
    def low(a, d, o=0.): p = arch0(a, d, o + .0065); p.z = max(p.z, .0172); return p
    xb, dE = toe - .012, d1 + .010; WD = (low(90, xb) - low(-90, xb)); hw = WD.length / 2; WD.normalize(); cb = (low(90, xb) + low(-90, xb)) / 2; cb.z = .017; zT = low(0, xb).z - .017
    def arch(a, d, o=0.):
        p = low(a, min(d, xb), o)
        if d <= xb: return p
        k_ = (d - xb) / (dE - xb); q = p - cb; q = q - D * q.dot(D); e = cb + D * (dE - xb) + WD * q.dot(WD) * .82 + U * q.z * (.026 / zT); return (cb + D * (p - cb).dot(D) + q).lerp(e, k_)
    it.parts = [p for p in it.parts if p['name'] != 'toe']; TF = Flat(arch, (-120, -84, -40, 40, 84, 120), (xb - .016, dE)); KT = [-120, -84, -40, 40, 84, 120]; TB = {'LeftToeBase': 1}
    v = [TF(a, d) for d in (xb - .016, dE - .006) for a in KT] + [TF(a, dE).lerp(TF(0, dE), .10) for a in KT]; it.put(v, [[r * 6 + i, r * 6 + i + 1, r * 6 + i + 7, r * 6 + i + 6] for r in (0, 1) for i in range(5)] + [list(range(12, 18))], 'wrap', TB, lambda p: p - cb - D * .03 - U * .01, True, ramp=ASH, tone=[0.] * 5 + [.2] * 5 + [.04], closed=False, name='toe', smooth=7)
    for p in it.parts:      # the sole ends square under it
        if p['name'] != 'sole': continue
        for i, v in enumerate(p['v']):
            u = Vector((abs(v.x), v.y, v.z)); d = u.dot(D)
            if d < toe: continue
            q = u - cb; s_ = 1 if q.dot(WD) > 0 else -1; dn_, cut = (dE + .006, .009) if d > d1 + .0065 else (dE - .003, 0.) if d > d1 - .003 else (d, 0.); w_ = hw * (1 - .18 * (dn_ - xb) / (dE - xb)) + .006 - cut; m = cb + D * (dn_ - cb.dot(D)) + WD * s_ * w_; p['v'][i] = Vector((m.x if v.x > 0 else -m.x, m.y, v.z))
    S = Flat(arch, (-88, -44, 0, 44, 88), (d0 + .08 * f, d0 + .115 * f, xb, dE)); ri = lambda s: .009 * (1 - s)
    for i, (x0, x1) in enumerate(((toe - .020 * f, toe + .050 * f), (toe - .078 * f, toe - .002 * f), (d0 + .085 * f, toe - .056 * f))):
        for sg in (1, -1):
            o = lambda s, t, i=i, sg=sg: (lambda k: ri(k) + -.028 * (i == 2) * (1 - soft(t / .5)) + .0012 + .0046 * i + .0035 * t - .016 * soft((k - .72) / .28))(s if sg > 0 else 1 - s)
            plate(it, S, *((4.2, 86) if sg > 0 else (-86, -4.2)), x0, lambda s, x1=x1, sg=sg: x1 - .014 * f * (s if sg > 0 else 1 - s), cols=((.487, .75) if sg > 0 else (.25, .513)), rows=(.25, .55) if i == 2 else (.5,), off=o, bind=FT, name='foot_plate', lip=.018, inside=True, **{**PL, 'th': .006, 'bevel': 'bl' if sg > 0 else 'br', 'edges': 'bl' if sg > 0 else 'br'})
    plate(it, S, -5.5, 5.5, d0 + .10 * f, toe + .046 * f, cols=(.5,), rows=SP(8), off=lambda s, t: .0075 + .0092 * (1 - soft((t - .25) / .5)) * soft((t + .1) / .3), rim='', edges='', bind=FT, role='wrap', ramp=EMBER, name='seam', smooth=60)
    # the toe rises a little and closes like a wedge
    for p in it.parts:
        for i, v in enumerate(p['v']): u = Vector((abs(v.x), v.y, v.z)); q = soft((u.dot(D) - toe + .02) / .11); p['v'][i] = Vector((v.x, v.y, v.z + .010 * q))
        if p['name'] == 'sole': p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['name'] != 'quarter': continue
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .108) / (top - .118)); p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
    return it

def slot(it, S, a, h, l, w, tilt, bind, off=0.):
    """A six-sided slot: a bevelled lip round a dark floor."""
    at = local(S, a, h, 1); r = math.radians(tilt); co, si = math.cos(r), math.sin(r); m = 6; P = ((-1, 0), (-.8, -1), (.8, -1), (1, 0), (.8, 1), (-.8, 1)); ring_ = lambda g, z: [at(x * co - y * si, x * si + y * co, off + z) for p, q in P for x, y in [((l + g) * p, (w + g) * q)]]; I = lambda k, i: k * m + i % m; c = at(0, 0, -.05)
    it.put(ring_(.0040, -.0010) + ring_(.0022, .0016) + ring_(0., .0004), [[I(k, i), I(k, i + 1), I(k + 1, i + 1), I(k + 1, i)] for k in (0, 1) for i in range(m)], 'metal', bind, lambda p: p - c, True, tone=.06, closed=False, name='slot_lip', smooth=20)
    it.put(ring_(.0004, .0007), [list(range(m))], 'dark', bind, lambda p: p - c, True, ramp=CHAR, closed=False, name='slot', smooth=20)
    for p in it.parts:
        if p['name'] in ('slot', 'slot_lip'): p['ghost'] = True

def head(b):
    it = new(b, 'Faceted Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.748, 1.700); rx, rf, cy = M.rx * 1.04, M.ry * 1.01, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h))
    H = Hull([(chin - .03, rx * .92, rf * .96, rf * .96, 2.3), (chin + .04, rx * .98, rf * 1.03, rf * 1.02, 2.3), (eye, rx * 1.02, rf * 1.06, rf * 1.08, 2.3), (eye + .055 * f, rx * 1.00, rf * 1.04, rf * 1.06, 2.2), (ap - .052 * f, rx * .72, rf * .74, rf * .80, 2.1), (ap - .006, rx * .10, rf * .10, rf * .14, 2.), (ap, .004, .004, .004, 2.)], fr)
    nb = chin + Z(b, .046, .028); br = eye + .036 * f; F = Flat(H, (0, 42, 88, 136, 180), (chin - .02, nb + .02, br, eye + .072 * f, ap - .048 * f, ap - .003), True); ge = lambda z: 42 * G / max(.012, F(42, z).x); gr = lambda z: 180 - 44 * G / max(.012, F(136, z).x)
    lo = lambda s: mix(br - .010, nb + .018, soft((s - .42) / .10)); zz = lambda t: mix(ap - .003, eye + .03, t)
    zf = [ap - .003, ap - .048 * f, eye + .072 * f, br - .010]; zk = zf[:3] + [nb + .018]
    Net(F, [[min(30, ge(z)) for z in zf], [42] * 4, [88] * 4], [zf] * 3).plate(it, off=0., bind=HD, name='skull', **{**PL, 'bevel': 'l', 'edges': 'lb'}, lip=.012)
    Net(F, [[88] * 4, [136] * 4, [max(150, gr(z)) for z in zk]], [zk] * 3).plate(it, off=0., bind=HD, name='skull', **{**PL, 'bevel': 'r', 'edges': 'rb'}, lip=.012)
    for a, z in ((0, br), (180, nb + .02)): hw = lambda t, z=z, g=(ge if a == 0 else lambda q: 180 - gr(q)): 1.8 * min(30, g(mix(ap - .003, z, t))); plate(it, F, lambda t, a=a: a - hw(t), lambda t, a=a: a + hw(t), ap - .001, z, cols=(.5,), rows=SP(9), off=lambda s, t: -.005 + .004 * (1 - soft(t / .12)), rim='', edges='', bind=HD, both=False, role='wrap', ramp=EMBER, name='seam', smooth=60)
    c = Vector((0, cy, ap - .040)); r_ = [Vector((q.x * g, q.y, q.z)) for a, g in ((0, 0), (45, 1), (90, 1), (135, 1), (180, 0), (135, -1), (90, -1), (45, -1)) for q in [F(a, ap - .006, .0025)]]; tp = sum(r_, Vector()) / 8 + Vector((0, 0, .0085)); it.put(r_ + [tp], [[i, (i + 1) % 8, 8] for i in range(8)], 'metal', HD, lambda p: p - c, False, closed=False, name='peak', smooth=20, tone=[.1] * 8)
    # the brow hangs forward over the eyes like a roof
    sl = lambda s: eye + .006 - .010 * f * (1 - soft(s / .45)); plate(it, F, 0, 84, br + .022 * f, sl, cols=(.25, .5, .78), rows=(.5,), off=lambda s, t: .001 + .036 * f * t * (1 - .78 * soft(s / .95)), bind=HD, center=True, name='brow', lip=.016, **{**PL, **HV, 'bevel': 'b', 'edges': 'tbr'})
    dk = lambda a, h, o=0.: F(a, h, o - .003); plate(it, dk, 0, 90, eye + .030, chin + .006, cols=(.2, .467, .72, .89), rows=(.25, .6), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=CHAR, smooth=60)
    zb = chin - .020 * f; fo = lambda s, t: .007 + .020 * f * t * (1 - soft(s / .9)); ft = lambda s: sl(s) - .0135 * f * (1 - soft((s - .74) / .12)); fb = lambda s: zb + .046 * f * s
    plate(it, F, 0, 88, ft, fb, cols=(.24, .477, .74), rows=(.3, .65), off=fo, bind=HD, center=True, name='face', lip=.012, **{**PL, **HV, 'bevel': 'trb', 'edges': 'tbr'})
    def on(a, h, o=0.): s = a / 88; t = clamp((ft(s) - h) / (ft(s) - fb(s))); return F(a, h, o + fo(s, t))
    for a in (10, 19, 28, 37): slot(it, on, a, eye - .050 * f + .010 * a / 37, .0200 * f, .0036 * f, 90, HD)
    # six-sided boss at the temple, and a flared guard in flat panels behind
    c = F(88, eye + .012, .004); r_ = .023 * f; hx = lambda k, d: [c + Vector((d, r_ * k * math.cos(math.radians(60 * i)), r_ * k * math.sin(math.radians(60 * i)))) for i in range(6)]; it.put(hx(1., -.004) + hx(1., .008) + hx(.74, .0125), [[r * 6 + i, r * 6 + (i + 1) % 6, r * 6 + 6 + (i + 1) % 6, r * 6 + 6 + i] for r in (0, 1) for i in range(6)] + [list(range(12, 18))], 'metal', HD, lambda p: p - c + Vector((.02, 0, 0)), True, closed=False, name='boss', smooth=20)
    plate(it, F, 86, 180, nb + .036, lambda s: nb - .014 * f + .010 * (1 - s), cols=(.27, .53, .8), rows=(.45,), off=lambda s, t: .001 + .026 * f * t * soft((s + .15) / .5), bind=HD, center=False, name='neck_guard', lip=.022, **{**PL, **HV, 'bevel': 'b', 'edges': 'tbl'})
    aventail(it, b, H, chin, f); return it

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['ashsteel'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
