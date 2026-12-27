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
SP = lambda n: tuple(i / n for i in range(1, n)); PL = dict(rim='', bevel='tblr', edges='tblr', smooth=20, bw=.0055, bd=.0035); HV = dict(bw=.0095, bd=.0060, th=.0090)      # plain firm bevels; HV only on the edges that lead the eye
G = .0042      # half the width of the seam

def seam(it, S, z0, z1, bind, name='seam', a=0., n=6, half=None, o=0.):
    """The one ember seam: a narrow floor lying in the gap between two plates."""
    w = half or (lambda h: 2.6); plate(it, S, lambda t: a - w(mix(z0, z1, t)), lambda t: a + w(mix(z0, z1, t)), z0, z1, cols=(.5,), rows=SP(n), off=o - .005, rim='', edges='', bind=bind, both=False, role='wrap', ramp=EMBER, name=name, smooth=60)

def chest_hull(b):
    if b.k == 0: r = [(1.03, .146, .124, .118, 2.5), (1.12, .150, .130, .128, 2.5), (1.225, .176, .150, .168, 2.6), (1.255, .182, .170, .176, 2.6), (1.36, .186, .142, .188, 2.6), (1.41, .172, .100, .178, 2.4), (1.445, .146, .076, .160, 2.3), (1.475, .114, .064, .140, 2.1)]
    else: r = [(1.075, .124, .108, .092, 2.4), (1.145, .126, .118, .095, 2.4), (1.225, .150, .138, .128, 2.5), (1.255, .156, .156, .137, 2.6), (1.325, .156, .112, .135, 2.5), (1.37, .132, .076, .122, 2.3), (1.40, .104, .066, .108, 2.2), (1.425, .088, .066, .098, 2.1)]
    return Hull(r)

def torso(b):
    it = new(b, 'Faceted Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, hem, wt, bk = Z(b, 1.460, 1.394), Z(b, 1.046, 1.090), Z(b, 1.120, 1.145), Z(b, 1.240, 1.243); m0 = Z(b, 1.172, 1.186); up = Z(b, 1.36, 1.325)
    F = Flat(H, (0, 34, 72, 104, 142, 180), (hem - .01, wt, bk - .016, bk + .012, up, top)); g_ = lambda z: math.degrees(0) + 34 * G / max(.02, F(34, z).x); gb = lambda z: 180 - 38 * G / max(.02, F(142, z).x)
    SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - m0) / .08))
    # belly: a flat plane falling back from the break, with a side facet cut off by a slanting edge
    q = lambda t: mix(bk + .030, hem, t); plate(it, F, lambda t: g_(q(t)), line((0, 58), (.45, 44), (1, 40)), bk + .030, hem, cols=(.35, .75), rows=(.22, .60), off=lambda s, t: .002 - .007 * (1 - soft(t / .2)), bind=WB, name='belly', **{**PL, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.02)
    plate(it, F, line((0, 52), (.45, 40), (1, 36)), 97, bk + .030, hem + .004, cols=(.34, .62), rows=(.22, .60), off=lambda s, t: -.005 - .003 * (1 - soft(t / .2)), bind=WB, name='belly_side', **{**PL, 'bevel': 'b', 'edges': 'b'}, lip=.02)
    seam(it, F, bk + .03, hem + .002, WB, half=lambda h: 1.25 * g_(h), o=.002)
    # chest: one block that juts forward and ends in a hard break, lowest in the middle
    side = line((0, 80), (.22, 74), (.55, 70), (.82, 74), (1, 84)); nk = lambda s: top - .052 * f * (1 - soft(s / .7)) - .022 * soft((s - .7) / .3); lo = lambda s: bk + .024 * f * s
    plate(it, F, lambda t: g_(mix(top, bk, t)), side, nk, lo, cols=(.23, .46, .72), rows=(.22, .45, .66, .88), off=lambda s, t: .010 + .004 * t, bind=CH, name='breast', **{**PL, **HV, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.03)
    seam(it, F, top - .05 * f, bk + .004, CH, half=lambda h: 1.25 * g_(h), o=.011)
    # back: the same break, four large facets and the seam down the spine
    sb = line((0, 100), (.22, 106), (.55, 110), (.82, 106), (1, 96)); plate(it, F, sb, lambda t: gb(mix(top, bk, t)), lambda s: top - .006 - .028 * soft((s - .3) / .4), lambda s: bk + .030 * f * (1 - s) - .012 * f * s, cols=(.28, .54, .80), rows=(.22, .45, .66, .88), off=lambda s, t: .010 + .003 * t, bind=CH, name='back', **{**PL, **HV, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.03)
    plate(it, F, 88, lambda t: gb(q(t)), bk + .030, hem, cols=(.17, .58, .8), rows=(.22, .60), off=lambda s, t: -.003 - .012 * (1 - soft(t / .2)), bind=WB, name='belly_back', **{**PL, 'bevel': 'rb', 'edges': 'rb'}, lip=.02)
    for z0, z1, B, o in ((top - .04, bk - .004, CH, .011), (bk + .03, hem + .002, WB, -.003)): seam(it, F, z0, z1, B, a=180, half=lambda h: 1.25 * (180 - gb(h)), o=o)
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
    mid = lambda k_: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(k_ * soft((bb - .02 - v.z) / .22), clamp(.5 + v.x / .16))
    plate(it, H, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=lambda s, t: .016 + .002 * t, rim='', bevel='tb', edges='tb', lip=.014, th=.007, bind=BT, center=True, role='wrap', ramp=HIDE, name='belt', smooth=50)
    zc = (belt + bb) / 2; y = H(0, zc, .018).y; w, h = .043 * f, .036 * f; ho = lambda k, d: [Vector((w * k * x, y - d, zc + h * k * z)) for x, z in ((-1, 0), (-.55, -1), (.55, -1), (1, 0), (.55, 1), (-.55, 1))]      # plain six-sided buckle
    v = ho(1., 0.) + ho(1., .006) + ho(.90, .010) + ho(.66, .010) + ho(.60, .002); it.put(v, [q for r in range(4) for i in range(6) for q in [[r * 6 + (i + 1) % 6, r * 6 + i, r * 6 + 6 + i, r * 6 + 6 + (i + 1) % 6][::-1]]], 'metal', {'Spine': 1}, None, False, closed=False, name='buckle', smooth=20)
    it.block((w * .1, y - .008, zc), (w * .72, .0045, .0042), None, 'metal', .3, {'Spine': 1}, False, name='buckle')
    # upright strips side by side, cut to different lengths like broken columns; every second one stands forward
    def strip(a0, a1, top, z, o, k_, cut=0., tip=.5, name='column', rows=(.22, .48, .75)):
        F = Flat(H, (a0, a1), (z - .02, mix(z, top, .45), mix(z, top, .8), top)); e = line((0, z + .022 + cut), (tip, z), (1, z + .022 - cut)); sag = H.w(z) * (1 - math.cos(math.radians(a1 - a0) / 2))
        plate(it, F, a0, a1, top, e, cols=(.16, tip, .84), rows=rows, off=lambda s, t: o + sag * .8 - .010 * (max(0., abs(2 * s - 1) - .68) / .32) - .026 * (1 - soft(t / .30)), bind=mid(k_), name=name, **{**PL, **HV, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.03)
    z1, z2, z3, z4 = Z(b, (.950, .820, .690, .625), (.985, .850, .715, .645))
    strip(75, 113, bb + .01, z4, .004, .86); strip(150, 176, bb + .01, z3 + .02, -.012, .86, -.006)
    strip(17, 45, bb + .01, z2 - .035, .000, .86, .006); strip(41, 79, bb + .01, z3, .011, .86, .004); strip(109, 153, bb + .01, z3 - .022, .011, .86, -.004)
    for a0, a1, z in ((24, 52, z1), (56, 96, z1 - .035), (100, 138, z1 - .010)): strip(a0, a1, bb + .014, z, .024, .86, name='hip_tab', rows=(.45,))
    # the long middle plates, in front and behind, each split by the seam
    for back in (0, 1):
        tip = Z(b, .735, .755) - (0. if not back else .01); gz = lambda z: math.degrees(math.asin(min(.9, (G / H.w(z)) ** (H.q(z) / 2)))) if not back else 0.; hf = (.052, .076) if not back else (.060, .096); T_ = bb + .012
        def C(x, z, o=0., back=back):      # drawn across by width in metres, flat from the seam to each side
            q = H(8 if not back else 172, z, o); sg = 1 if not back else -1; return Vector((x, q.y + sg * .30 * max(0., abs(x) - .012) + sg * .0, z))
        wd = lambda t, hf=hf: mix(hf[0], hf[1], soft(t / .75)); lo = lambda s, tip=tip: tip + .060 * s ** 1.0
        for under_ in ((0,) if not back else (1, 0)):
            dz = -.045 * under_; o = .020 if not back else .030 - .010 * under_; plate(it, C, G, lambda t, u=under_: wd(t) * (1 + .22 * u) * f, T_, lambda s, dz=dz, lo=lo: lo(s) + dz, cols=(.45, .8), rows=(.2, .45, .75), off=lambda s, t, o=o: o + .010 * soft(t / .6) - .012 * (1 - soft(t / .25)), bind=mid(.86), name='middle_plate', **{**PL, **HV, 'bevel': 'lrb', 'edges': 'lrb'}, lip=.03)
        plate(it, lambda x, z, o=0.: C(x, z, o), -.007, .007, T_, tip + .012, cols=(.5,), rows=SP(5), off=lambda s, t, o=(.020 if not back else .030): o + .010 * soft(t / .6) - .012 * (1 - soft(t / .25)) - .005, rim='', edges='', bind=mid(.86), both=False, role='wrap', ramp=EMBER, name='seam', smooth=60)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .60, .62), Z(b, .80, .82), lambda a, z: False, share=.90, wide=1.5); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.82, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.76, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); seat(it, H, Z(b, .770, .795), bb - .004, mid(.86)); it.shin.tuck(it, 'trousers', .030, .60, .012); it.kneecap.tuck(it, 'trousers', -.09, .10, .012); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length
    K0 = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .014), (-.08, .015), (-.03, .017), (.0, .018), (.04, .018)), O); zt, zb = Z(b, .604, .616), Z(b, .464, .476)
    # a wedge cut from a few large planes, with a flat front
    P = [(0, 1.10), (44, .86), (66, .04), (38, -.84), (0, -1.10), (-30, -.84), (-46, .04), (-34, .86)]; hh = (zt - zb) / 2; zm = (zt + zb) / 2; n = len(P)
    rg = lambda k, o, kz=None: [K0(a * k, hz(zm + hh * z * (kz or k)), o) for a, z in P]; v = rg(1., -.004) + rg(1., .012) + rg(.90, .0185) + rg(.30, .040, .42); c = K0(0, hz(zm), -.03)
    it.put(v, [[r * n + i, r * n + (i + 1) % n, r * n + n + (i + 1) % n, r * n + n + i] for r in range(3) for i in range(n)] + [list(range(3 * n, 4 * n))], 'metal', KN, lambda p: p - c, True, tone=[-.05] * n + [.20] * n + [0.] * n + [.06], closed=False, name='knee', smooth=14)
    G0 = Limb(b, ('LeftLeg',), J, dn, FR, ((.02, .013), (.09, .013), (.15, .012), (.22, .010), (.29, .010), (L - .085, .012)), O, half=.024); it.shin, it.kneecap = G0, K0; top, bt = hz(Z(b, .452, .464)), hz(Z(b, .142, .140)); F = Flat(G0, (-180, -118, -52, 0, 52, 118, 180), (top - .02, hz(.33), bt), True)
    for sg in (1, -1):      # the shin in two halves with the seam between
        plate(it, F, *((3.6, 180) if sg > 0 else (-180, -3.6)), top, bt - .010, cols=((.27, .648) if sg > 0 else (.352, .73)), rows=(.16, .38, .66), off=lambda s, t: .011 * soft(t / .16) * (1 - soft((t - .16) / .6)), bind=KN, name='greave', lip=.02, **{**PL, 'bevel': 'l' if sg > 0 else 'r', 'edges': 'tl' if sg > 0 else 'tr'})
    plate(it, F, -4.6, 4.6, top, bt, cols=(.5,), rows=SP(6), off=lambda s, t: -.005 + .011 * soft(t / .16) * (1 - soft((t - .16) / .6)), rim='', edges='', bind=KN, role='wrap', ramp=EMBER, name='seam', smooth=60)
    C = Flat(G0, (-80, -46, 0, 46, 80), (top - .03, top + .05), True); plate(it, C, -72, 72, lambda s: top - .012 + .010 * abs(2 * s - 1), lambda s: top + .040 - .026 * abs(2 * s - 1), cols=(.2, .5, .8), rows=(.5,), off=lambda s, t: (.017 - .006 * t) * (1 - .7 * soft((abs(2 * s - 1) - .6) / .4)), bind=KN, name='shin_collar', inside=True, **{**PL, **HV})
    R = Flat(G0, (-180, -120, -60, 0, 60, 120, 180), (bt - .05, bt + .01), True); plate(it, R, -180, 180, lambda s: bt - .036 - .006 * math.cos(math.tau * (s - .5)), lambda s: bt + .002, cols=SP(6), rows=(), off=.0095, bind=KN, name='ankle_ring', lip=.02, **{**PL, 'th': .009, 'bevel': 'tb', 'edges': 'tb'})

def feet(b):
    it = new(b, 'Wedge Boots', 'feet'); f = (1., .94)[b.k]; FT = {'LeftFoot': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, ASH, CHAR, top, finish=True, snug=.004, grow=.0060); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .080 * f
    def arch(a, d, o=0.): p = arch0(a, d, o + .0065); p.z = max(p.z, .0172); return p
    S = Flat(arch, (-88, -44, 0, 44, 88), (d0 + .08 * f, d0 + .115 * f, toe - .02, toe + .035 * f, d1 - .012)); ri = lambda s: .009 * (1 - s)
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
    plate(it, F, lambda t: min(30, ge(zz(t))), lambda t: max(150, gr(zz(t))), ap - .003, lo, cols=(.22, .36, .489, .60, .756), rows=(.18, .36, .55, .78), off=0., bind=HD, name='skull', **{**PL, 'bevel': 'lr', 'edges': 'lrb'}, lip=.012)
    for a, z in ((0, br), (180, nb + .02)): hw = lambda t, z=z, g=(ge if a == 0 else lambda q: 180 - gr(q)): 1.2 * min(30, g(mix(ap - .003, z, t))); plate(it, F, lambda t, a=a: a - hw(t), lambda t, a=a: a + hw(t), ap - .001, z, cols=(.5,), rows=SP(9), off=lambda s, t: -.005 + .004 * (1 - soft(t / .12)), rim='', edges='', bind=HD, both=False, role='wrap', ramp=EMBER, name='seam', smooth=60)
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
