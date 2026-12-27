# Iron: flat bars and slabs, bolted and strapped together. Reference: benchmarks/references/Plate/02 Iron.png, build brief: benchmarks/briefs/plate/02_IRON.md.
# What makes it its own: every outline is cut square (flat-topped helmet, box shoulders, square knees and toes), and the straps, blocks and dome rivets that hold it together are the ornament.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe
from plate import Hull, Limb, under, gore, plate, curve, line, soft, clamp, mix
from slab import Flat, normal, rivet, slat, along, slim, nape
IRON = ('#26282b', '#4b4e52', '#6c7074', '#9a9ea1'); HIDE = ('#2a1a10', '#4d311e', '#6f4a2f', '#94694a'); MAIL = ('#17181b', '#26282c', '#383b40', '#565a61')
new = lambda b, n, slot: Worn(b, 'x', 'Iron ' + n, slot, 'steel', 9000, metal=IRON); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}
PL = dict(rim='', bevel='tblr', edges='tblr', smooth=22); HV = dict(bw=.0085, bd=.0050, th=.0085); LE = dict(role='wrap', ramp=HIDE)
cutc = lambda c, k: line((0, k), (c, 0), (1 - c, 0), (1, k))      # an edge with its two corners cut off

def chest_hull(b):
    if b.k == 0: r = [(1.02, .139, .118, .114, 2.6), (1.118, .151, .124, .132, 2.7), (1.236, .176, .142, .172, 2.8), (1.292, .188, .149, .191, 2.9), (1.36, .186, .118, .191, 2.8), (1.41, .172, .090, .179, 2.5), (1.445, .142, .068, .157, 2.3), (1.475, .110, .060, .138, 2.1)]
    else: r = [(1.065, .119, .104, .090, 2.5), (1.142, .127, .117, .096, 2.6), (1.232, .152, .140, .131, 2.8), (1.264, .160, .143, .141, 2.8), (1.33, .156, .092, .134, 2.7), (1.37, .132, .069, .123, 2.4), (1.40, .104, .064, .110, 2.2), (1.425, .088, .064, .098, 2.1)]
    return Hull(r)

def torso(b):
    it = new(b, 'Slab Armor', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]
    hem, wt, fold, top = Z(b, 1.034, 1.080), Z(b, 1.118, 1.142), Z(b, 1.292, 1.264), Z(b, 1.462, 1.398); mid = Z(b, 1.36, 1.325)
    AF = (0, 43, 80, 103, 146, 180); HS = (hem - .01, wt, fold, mid, top); F = Flat(H, AF, HS); S = lambda a, h, o=0.: (lambda p: Vector((p.x, mix(F(43, h, o).y - .002 * (1 - abs(a) / 43), p.y, soft((h - fold - .11) / .06)), p.z)) if abs(a) < 43 else p)(F(a, h, o))      # one flat plane in front
    # waist: a level band in two halves, under the chest slab
    for back in (0, 1):
        w = lambda q: 180 - q if back else q
        plate(it, F, w(0), w(86 if back else 90), wt + .020, hem, cols=(.38,), rows=(.30, .65), off=lambda s, t, o=.0035 * (1 - back): o + .005 - .017 * (1 - soft(t / .26)) - .010 * soft((t - .82) / .18), bind=WB, center=True, name='waist', **{**PL, 'bevel': 'b', 'edges': 'br' if not back else 'b'})
        side = line((0, 80), (.22, 68), (.52, 62), (.80, 70), (1, 74)) if not back else line((0, 80), (.22, 70), (.52, 64), (.80, 72), (1, 76)); d = (.050, .010)[back] * f
        V = lambda u, h, o=0., side=side: (lambda e: S((lambda q: 43 * q / .6 if q <= .6 else mix(43, e, (q - .6) / .4))(abs(u) / 100) * (1 if u >= 0 else -1), h, o))(side(clamp((top - h) / (top - wt))))      # a column on the fold between front and side
        plate(it, V if not back else F, w(0), (lambda t, side=side: w(side(t))) if back else 100, curve((0, top - d), (.5, top - d * .4), (1, top)), wt, cols=(.25, .5, .75) if back else (.3, .6, .8), rows=(.2, .4, .6, .8), off=lambda s, t: .0085 - .0045 * soft((t - .55) / .45), bind=CH, center=True, name='breast', **{**PL, 'smooth': 14, **HV, 'bevel': 'rb', 'edges': 'rb'}, lip=.03)
        if back: plate(it, F, 180, line((0, 147), (.6, 147), (1, 160)), top - .004, top - .125 * f, cols=(.4, .75), rows=(.5,), off=.0145, bind=CH, center=True, name='yoke', **{**PL, 'bevel': 'rb', 'edges': 'rb'}); [rivet(it, F, a, z, .0145, CH) for a, z in ((151, top - .040 * f), (163, top - .112 * f))]
    # patch plate, only on the wearer's left
    zp = Z(b, 1.352, 1.318); a0, a1 = 15, 35; pz = .058 * f; plate(it, S, a0, a1, zp + pz / 2, zp - pz / 2, cols=(.5,), rows=(.5,), off=.0125, bind=CH, both=False, name='patch', **PL)
    for a, z in ((20, zp + .013), (30, zp + .013), (25, zp - .013)): rivet(it, S, a, z, .0125, CH, r=.0068, both=False)
    # leather straps close the sides, with an iron block at each end
    for z in (Z(b, 1.165, 1.178), Z(b, 1.215, 1.218)):
        P, N = along(F, 66, 114, z, z, 7, .0115); slat(it, P, N, .0095, .0045, CH, 'strap', **LE, smooth=50)
        for a in (69, 111): n = normal(F, a, z); p = F(a, z) + n * .0125; it.block(p, (.0095, .0085, .0125), (U.cross(n), n, U), 'metal', .3, CH, True, name='block')
    collar(it, b, f); shoulders(it, b, f)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .09, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.43, 1.37) and (a < 45 or a > 140), bind=(SB := lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - wt + .02) / .08))), share=.88); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, wt + .01, off=-.022, a=(28, 156), keep_front=62, sink=.010)
    for p in it.parts:      # the shirt stays behind the flat front plane
        if p['name'] == 'shirt':
            for v in p['v']:
                if hem < v.z < top - .03 and v.y < 0 and abs(v.x) < H.w(v.z) * .90: v.y = max(v.y, F(43, v.z).y + .012)
    return it

def collar(it, b, f):
    if b.k == 0: r = [(1.41, .112, .096, .136, 2.3), (1.475, .106, .094, .128, 2.3), (1.525, .108, .100, .128, 2.3)]
    else: r = [(1.35, .100, .090, .108, 2.3), (1.412, .094, .088, .100, 2.3), (1.46, .095, .092, .099, 2.3)]
    N = Flat(Hull(r), (0, 26, 68, 112, 154, 180), [r[0][0], r[-1][0]], True); t = Z(b, 1.508, 1.446)
    plate(it, N, 0, 180, lambda s: t - .020 * f * (1 - soft(s / .16)), lambda s: t - .096 * f + .022 * f * soft((s - .3) / .4), cols=(.144, .378, .622, .856), rows=(), off=0., bind=CH, center=True, name='collar', **{**PL, 'bw': .006, 'bd': .004, 'th': .008, 'bevel': 't', 'edges': 't'}, lip=.05)
    plate(it, N, 14, 84, lambda s: t - .010, lambda s: t - .072 * f + .012 * s, cols=(.159, .46, .768), rows=(.5,), off=.0065, bind=CH, name='collar_slab', **PL)
    for a, o in ((28, .0065), (66, .0065), (160, 0.)): rivet(it, N, a, t - .036 * f, o, CH, r=.0072)

class Box:
    """A square shoulder: a flat top that runs out from the neck and turns down over the arm, with a flat face in front and behind.
    P is the outer profile and Q the lower edge of the two faces, both as (x, z) points; a runs -1 (front lower edge) to 1 (back lower edge)."""
    def __init__(s, P, Q, T, d, y, cut=.62): s.P = [line(*[(t, p[i]) for t, p in zip(T, P)]) for i in (0, 1)]; s.Q = [line(*[(t, p[i]) for t, p in zip(T, Q)]) for i in (0, 1)]; s.d, s.y, s.c = line(*d), line(*y), cut
    def __call__(s, a, h, o=0.):
        p, q = Vector((s.P[0](h), 0, s.P[1](h))), Vector((s.Q[0](h), 0, s.Q[1](h))); m = (p - q).normalized(); d, y = s.d(h) + o, s.y(h); k = abs(a); c = s.c; g = 1 if a > 0 else -1; i = .020
        # top, a narrow cut corner, then the face
        if k <= c: r = p + m * o; r.y = y + g * (d - i) * k / c
        elif k <= c + .10: u = (k - c) / .10; r = (p + m * o).lerp(p + m * (o - i), u); r.y = y + g * (d - i + i * u)
        else: u = (k - c - .10) / (.90 - c); r = (p + m * (o - i)).lerp(q, u); r.y = y + g * (d + .004 * u)
        return r

def shoulders(it, b, f):
    h, e = b.J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (lambda p: (p.x, p.z))(h + (e - h) * t + o * r); r0 = (.090, .084)[b.k]; B = {'LeftArm': 1}; g = Z(b, 1., .93)
    y = ((0, h.y - .006), (1, h.y - .008)); T = (0, .46, 1)
    S2 = Box([q(.26, r0 * .96), q(.50, r0 * .93), q(.70, r0 * .90)], [q(.26, -.020), q(.50, -.020), q(.70, -.022)], T, ((0, .080 * g), (1, .074 * g)), y)
    S1 = Box([Z(b, (.112, 1.474), (.088, 1.408)), (h.x + .080 * f, h.z + .086 * f), q(.45, r0 * 1.19)], [Z(b, (.140, 1.388), (.110, 1.336)), (h.x + .010, h.z - .022 * f), q(.46, -.030)], T, ((0, .083 * g), (1, .097 * g)), y)
    C = (.095, .145, .5, .855, .905)      # the two cut corners on each side fall on these columns
    SA = lambda s: 2 * s - 1; W = lambda S: (lambda a, t, o=0.: S(a, t, o)); cc = (.14, .19, .5, .81, .86)
    plate(it, W(S2), -1, 1, 0, 1, cols=cc, rows=(.5,), off=0., bind=B, name='pauldron', inside=True, **PL, **HV)
    plate(it, W(S1), -1, 1, 0, 1, cols=cc, rows=(.25, .46, .73), off=0., bind=B, name='pauldron', inside=True, **PL, **HV)
    for a, t in ((-.86, .88), (-.86, .30), (.86, .88)): rivet(it, S1, a, t, 0., B)
    rivet(it, S2, -.86, .82, 0., B, r=.0070)

def hands(b):
    it = new(b, 'Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V0 = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .012), (.05, .012), (.10, .012), (.15, .011), (L - .02, .010))); V0.keel = lambda a, h: .0045 * max(0, 1 - abs((a + 180) % 360 - 180) / 40); K = (-160, -112, -56, 0, 56, 112, 160); V = Flat(V0, K, (-.040, .055, L - .035), True)
    # flat faces round the forearm, folded along the middle, with cut corners at the elbow
    plate(it, V, -160, 160, line((0, .030), (.15, .018), (.325, -.022), (.675, -.022), (.85, .018), (1, .030)), L - .046, cols=(.15, .325, .5, .675, .85), rows=(.35, .7), off=lambda s, t: .006 * (1 - soft(t / .4)) + .001, bind=B, name='cuff', inside=True, **PL, **HV)
    P, N = along(V0, -178, 178, L - .030, L - .030, 13, .004); slat(it, P, N, .0135, .006, B, 'strap', **LE, smooth=50)
    n = normal(V0, 0, L - .03); p = V0(0, L - .030) + n * .008; it.block(p, (.021 * f, .010, .0185), (d.cross(n), n, -d), 'metal', .22, B, True, name='block'); it.stud(p + n * .010, n, .0078, .005, 7, 'metal', B, True)
    p, x, n, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB = {'LeftHand': 1}
    M0 = Limb(b, hb, hh, ht - hh, n, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); M = Flat(M0, (-70, -28, 30, 75, 112), (-.05 * hl, .45 * hl, .95 * hl), True)
    plate(it, M, -62, 104, -.03 * hl, .66 * hl, cols=(.205, .56, .83), rows=(.5,), off=.004, bind=HB, name='hand_plate', lip=.012, **PL)
    plate(it, M, -66, 108, .63 * hl, .93 * hl, cols=(.22, .55, .81), rows=(.5,), off=.0095, bind=HB, name='knuckle_bar', lip=.010, **PL); [rivet(it, M, a, .78 * hl, .0095, HB, r=.0062, k=.0045) for a in (-48, 90)]
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M0.tuck(it, 'glove', -.05 * hl, .95 * hl, .0050, lambda u: (u - hh).dot(n) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(n) > .008})
    V0.tuck(it, 'glove', .0, L - .004, .006); return it

def hip_hull(b):
    if b.k == 0: r = [(.56, .230, .156, .196, 2.7), (.68, .225, .152, .193, 2.7), (.80, .210, .146, .185, 2.6), (.90, .189, .136, .172, 2.5), (.97, .162, .128, .146, 2.4), (1.02, .145, .121, .120, 2.4), (1.06, .137, .116, .111, 2.4)]
    else: r = [(.58, .226, .146, .186, 2.6), (.70, .221, .142, .183, 2.6), (.82, .206, .132, .175, 2.5), (.93, .182, .120, .164, 2.4), (1.01, .150, .111, .126, 2.4), (1.06, .125, .107, .096, 2.4), (1.10, .114, .103, .082, 2.3)]
    return Hull(r)

def legs(b):
    it = new(b, 'Slab Skirt', 'legs'); trousers(it, low=-.004, ramp=MAIL); H0 = hip_hull(b); belt, bb = Z(b, 1.040, 1.088), Z(b, .988, 1.038); f = (1., .97)[b.k]
    kh = [Z(b, .56, .58), Z(b, .80, .82), Z(b, .92, .955), bb, belt + .02]; H = Flat(H0, (0, 22, 60, 118, 158, 180), kh, True)
    BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    plate(it, H0, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=.013, edges='tb', bevel='tb', rim='', lip=.012, th=.006, bind=BT, center=True, name='belt', smooth=50, **LE)
    zc = (belt + bb) / 2; y = H0(0, zc, .013).y; w, h, t = .037, .033, .0095
    for x0, x1, z0, z1 in ((-w, w, h - t, h), (-w, w, -h, -h + t), (-w, -w + t, -h + t, h - t), (w - t, w, -h + t, h - t)): it.block(((x0 + x1) / 2, y - .003, zc + (z0 + z1) / 2), ((x1 - x0) / 2, .0065, (z1 - z0) / 2), None, 'metal', .3, {'Spine': 1}, False, name='buckle')
    it.block((-.012, y - .005, zc), (.022, .005, .0036), None, 'metal', .3, {'Spine': 1}, False, name='buckle')
    # mail tabs between the slabs
    k = dict(role='wrap', ramp=MAIL, rim='', name='mail', edges='br', lip=.012, off=-.014); k['bind'] = lambda v: (lambda w: {'LeftUpLeg': w, 'RightUpLeg': 1 - w})(clamp(.5 + v.x / .16)); plate(it, H0, -1.5, 27, bb + .004, Z(b, .690, .718), cols=(.06, .5), rows=(.2, .45, .72), **k)
    k['bind'] = lambda v: (lambda w: {'LeftUpLeg' if v.x > 0 else 'RightUpLeg': w, 'Hips': 1 - w})(max(.02, .4 * clamp((bb - .05 - v.z) / .20))); plate(it, H0, 181, 152, bb - .05, Z(b, .690, .718), cols=(.5,), rows=(.25, .5, .75), **{**k, 'off': lambda s, t: -.020 - .010 * t})
    lo2, lo1, hp, ce = Z(b, .612, .632), Z(b, .664, .690), Z(b, .812, .842), Z(b, .846, .880); SL = {**PL, 'bevel': 'lrb', 'edges': 'lrb'}; tuck = lambda k, u=.36: (lambda s, t: k - .034 * (1 - soft(t / u)) * soft((s if k is not None else 1) + .4))
    # second layer, then the long front and rear slabs, all hung on the thighs
    plate(it, H, 30, 146, bb - .10, lambda s: lo2 + cutc(.06, .010)(s), cols=(.259, .5, .759), rows=(.33, .66), off=lambda s, t: -.010 - .026 * (1 - soft(t / .45)), bind=TH, name='under_slab', **SL)
    plate(it, H, line((0, 13), (1, 15)), 72, bb - .010, lambda s: lo1 + cutc(.10, .016)(s), cols=(.15, .48, .80), rows=(.2, .4, .7), off=lambda s, t: .002 - .024 * (1 - soft(t / .34)), bind=TH, name='slab', **SL)
    plate(it, H, 112, line((0, 160), (1, 163)), bb - .08, lambda s: lo1 + cutc(.10, .016)(s), cols=(.13, .5, .85), rows=(.3, .65), off=lambda s, t: .002 - .030 * (1 - soft(t / .40)), bind=TH, name='slab', **SL)
    for a in (24, 62): rivet(it, H, a, lo1 + .030, .002, TH)
    # hip slabs, then the center plates in front and behind with cut corners
    plate(it, H, 25, 152, bb + .022, lambda s: hp + cutc(.09, .022)(s), cols=(.275, .5, .73), rows=(.22, .5), off=lambda s, t: -.002 + .026 * soft((t - .10) / .22), bind={'LeftUpLeg': .78, 'Hips': .22}, name='hip_slab', **SL)
    for a0, a1, z0 in ((0, 31, ce), (180, 146, hp)): plate(it, H, a0, a1, bb + .022, line((0, z0), (.62, z0), (1, z0 + .036)), cols=(.40, .70), rows=(.22, .5), off=lambda s, t: .002 + .031 * soft((t - .08) / .22), bind=HP, center=True, name='center_slab', **{**SL, 'bevel': 'rb', 'edges': 'rb'})
    # straps from the belt carry the slabs
    for a in (38, 140):
        P = [H(a, bb + .024, .003), H(a, bb + .012, .008), H(a, bb - .006, .023), H(a, bb - .040, .034), H(a, bb - .078, .034)]; n = normal(H, a, bb - .05); N = [n] * 5; B = {'LeftUpLeg': .78, 'Hips': .22}; slat(it, P, N, .0150, .0050, B, 'hanger', **LE, smooth=50); p = P[4] + (P[3] - P[4]).normalized() * .016 + n * .005; it.stud(p, n, .0085, .0055, 7, 'metal', B, True)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H0, Z(b, .64, .66), Z(b, .80, .82), lambda a, z: False, share=.88, wide=1.5); under(it, 'trousers', H0, Z(b, .80, .82), 1.2, lambda a, z: False, share=.82, wide=1.5); under(it, 'trousers', H0, bb - .004, 1.2, lambda a, z: False, share=.78, wide=1.5, bind=HP); under(it, 'trousers', H0, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); it.shin.tuck(it, 'trousers', .030, .60, .019); it.kneecap.tuck(it, 'trousers', -.06, .05, .010); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z
    K0 = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .014), (-.08, .015), (-.03, .017), (.0, .018), (.04, .018)), O); zt, zb = Z(b, .592, .604), Z(b, .462, .474); K = Flat(K0, (-80, -58, -30, 30, 58, 80), (hz(zt + .01), hz((zt + zb) / 2 - .008), hz(zb - .01)), True)
    plate(it, K0, 40, 320, hz(Z(b, .546, .558)), hz(Z(b, .516, .528)), cols=(.12, .28, .5, .72, .88), rows=(), off=.010, rim='', edges='tb', bevel='tb', lip=.006, bind=TH, name='strap', smooth=60, **LE)
    e = line((0, 56), (.16, 66), (.84, 66), (1, 56)); plate(it, K, lambda t: -e(t), e, hz(zt), hz(zb), cols=(.24, .5, .76), rows=(.16, .5, .84), off=lambda s, t: .008 + .004 * t, bind=KN, name='knee', inside=True, **PL)
    for a in (-50, 50):
        for z in (zt - .026, zb + .026): rivet(it, K, a, hz(z), .0105, KN, r=.0072, both=True)
    L = (ank - J).length; G0 = Limb(b, ('LeftLeg',), J, dn, FR, ((.045, .012), (.09, .012), (.15, .011), (.22, .010), (.29, .010), (L - .085, .012)), O, half=.024); hs = lambda z: J.z - z; it.shin, it.kneecap = G0, K0; top, bt = hs(Z(b, .450, .462)), hs(Z(b, .150, .148)); k = [top - .02, hs(.36), bt + .01]
    plate(it, G0, 0, 360, lambda s: top + .012 * math.cos(math.tau * s), bt + .012, cols=SPLIT(14), rows=(.12, .35, .65), off=lambda s, t: .004 * (1 - soft(t / .2)), rim='', bevel='tb', edges='tb', lip=.05, bind=KN, name='shin_tube', smooth=50)
    G = Flat(G0, (-80, -50, -30, 30, 50, 80), k, True); plate(it, G, lambda t: -mix(50, 44, t), lambda t: mix(50, 44, t), top + .004, bt - .006, cols=(.18, .5, .82), rows=(.33, .66), off=.0085, bind=KN, name='shin_bar', th=.017, lip=.004, **PL)
    for z in (Z(b, .400, .412), Z(b, .205, .203)):
        P, N = along(G0, 40, 320, hs(z), hs(z), 13, .003); slat(it, P, N, .0115, .0045, KN, 'strap', **LE, smooth=50)
        for a in (47, 313): n = normal(G0, a, hs(z)); p = G0(a, hs(z)) + n * .008; it.block(p, (.0125, .0085, .0145), (dn.cross(n), n, -dn), 'metal', .28, KN, True, name='block')
SPLIT = lambda n: tuple(i / n for i in range(1, n))

def feet(b):
    it = new(b, 'Boots', 'feet'); f = (1., .94)[b.k]; FT, TO = {'LeftFoot': 1}, {'LeftToeBase': 1}; top = Z(b, .176, .174)
    F, Q, hq, arch0 = shoe(it, b, MAIL, ('#100d0b', '#241b14', '#3a2b1f', '#5a4532'), top, finish=True, snug=.004, grow=.0105, nose=True); D, W, d0, d1 = F.D, F.W, F.d0, F.d1; ball = d1 - .072 * f; end = d1 + .009
    # a square foot: the cross-section at the ball of the foot runs straight on to a flat toe
    def sq(a, d, o=0.):
        q = min(d, ball); p = arch0(a, q, o + .006); c = arch0(0, q); u = clamp((d - ball) / (end - ball)); m = (arch0(90, q) + arch0(-90, q)) / 2; r = p + D * (d - q); w = (r - m).dot(W); hw, hh = abs((arch0(90, q) - m).dot(W)), max(.02, c.z - .0165); x, y = w / hw, (r.z - .0165) / hh; k = 1 + (min(1.36, math.hypot(x, y) / max(abs(x), abs(y), .01)) - 1) * soft((d - d0 - .09) / .06) if y > -.2 else 1; r = r + W * w * (k - 1) * .75; up = max(0, .070 * f - hh) * soft((d - ball + .03) / .03); r.z = .0165 + max(0, r.z - .0165) * k * (hh + up) / hh; r.z -= .010 * clamp((r.z - .035) / .02) * clamp((d - end + .014) / .014); return r
    A5 = (-118, -80, -42, 42, 80, 118); S = Flat(sq, A5, (d0 + .07, d0 + .115, ball, end - .014, end)); C = (.161, .322, .5, .678, .839)
    toe = ball - .010; plate(it, S, -118, 118, toe, end, cols=C, rows=(.4, .82), off=.002, bind=TO, name='toe', lip=.012, **{**PL, 'edges': 'tlr', 'bevel': 't'}); v = [S(a, end, .002) for a in A5]; it.put(v, [list(range(6))], 'metal', TO, lambda p: D, True, tone=[.03], closed=False, name='toe', smooth=22)
    for i, (x0, x1) in enumerate(((toe - .040 * f, toe + .012), (toe - .082 * f, toe - .030 * f))): plate(it, S, -112, 112, x0, x1, cols=C, rows=(.5,), off=.0060 + .0035 * i, bind=FT, name='foot_bar', inside=True, **PL)
    # heel slab and a plain ankle strap
    HQ = Flat(Q, (30, 75, 125, 180, 235, 285, 330), (hq(.010), hq(.055), hq(.100)), True); plate(it, HQ, 34, 326, hq(.096), hq(.014), cols=(.14, .31, .5, .69, .86), rows=(.5,), off=.006, bind=FT, name='heel', lip=.014, **PL)
    # a flat sole with square corners
    O = [sq(s * 118, d) + W * s2 * .005 for s, s2, ds in ((1, 1, (d0 + .10, d0 + .16, ball, end + .004)), (-1, -1, (end + .004, ball, d0 + .16, d0 + .10))) for d in ds]; sg = 1 if sq(118, ball).dot(W) > sq(-118, ball).dot(W) else -1; O = [sq(s * 118, min(d, end)) + D * max(0, d - end) + W * s * sg * .005 for s, ds in ((1, (d0 + .10, d0 + .16, ball, end + .005)), (-1, (end + .005, ball, d0 + .16, d0 + .10))) for d in ds]
    sN = 1 if Q(90, hq(.03)).dot(W) > Q(-90, hq(.03)).dot(W) else -1; O += [Q(-sg * sN * a, hq(.030), .0105) for a in (118, 142, 164)] + [Q(sg * sN * a, hq(.030), .0105) for a in (164, 142, 118)]; n = len(O); G = sum(O, Vector()) / n
    old = [p for p in it.parts if p['name'] == 'sole']; ramp = ('#100d0b', '#241b14', '#3a2b1f', '#5a4532'); it.parts = [p for p in it.parts if p['name'] != 'sole']; lift = lambda p: .0045 * soft((p.dot(D) - d0 - .085) / .012) * (1 - soft((p.dot(D) - d0 - .125) / .03))
    v = [Vector((p.x, p.y, .017)) for p in O] + [Vector((p.x, p.y, -.002 + lift(p))) for p in O]; bd = lambda p: TO if Vector((abs(p.x), p.y, p.z)).dot(D) > ball + .01 else FT
    it.put(v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n)), list(range(n, 2 * n))], 'wrap', lambda p: {k if p.x > 0 else k.replace('Left', 'Right'): x for k, x in bd(p).items()}, lambda p: p - Vector((G.x, G.y, .007)), True, ramp=ramp, smooth=30, name='sole', closed=False)
    for p in it.parts:      # the soft shoe under the slabs: hidden faces go, the rest turns from foot to shin at the ankle
        if p['role'] != 'wrap' or p['name'] not in ('toe', 'vamp', 'quarter'): continue
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .100) / (top - .110)); far = lambda v: Vector((abs(v.x), v.y, v.z)).dot(D)
        if p['name'] == 'quarter': p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
        hid = lambda q: p['name'] == 'toe' or (p['name'] == 'vamp' and all(far(p['v'][x]) > toe - .070 * f for x in q)) or (p['name'] == 'quarter' and all(p['v'][x].z < .085 and far(p['v'][x]) < d0 + .10 for x in q))
        keep = [i for i, q in enumerate(p['f']) if not hid(q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    it.parts = [p for p in it.parts if p['f']]; return it

def head(b):
    it = new(b, 'Helmet', 'head'); M = Head(b, .013); HD = {'Head': 1}; f = (1., .96)[b.k]; rx, ry, cy = M.rx, M.ry, M.cy; eye, chin, top = Z(b, 1.592, 1.552), Z(b, 1.486, 1.436), Z(b, 1.718, 1.677); fr = lambda x, y, h: Vector((x, cy - y, h))
    fr_ = Z(b, 1.03, 1.07); gw = Z(b, 1.09, 1.04); H = Hull([(chin - .02, rx * gw * 1.10, ry * fr_, ry * 1.12, 2.4), (chin + .045, rx * gw * 1.01, ry * fr_, ry * 1.04, 2.4), (eye - .01, rx * gw, ry * (fr_ + .02), ry * 1.03, 2.4), (top + .02, rx * gw * 1.03, ry * 1.02, ry * 1.01, 2.4)], fr); R = SPLIT(9); z1 = eye + .012; ch = .009
    # straight wall, a small chamfer, and a flat lid
    plate(it, H, 0, 180, top - ch, z1, cols=R, rows=(.5,), off=0., rim='', bevel='', edges='', bind=HD, center=True, name='skull', smooth=30)
    lb = chin + Z(b, .028, -.002); plate(it, H, 180, 62, z1, lb + .006, cols=SPLIT(9), rows=(.35, .7), off=0., rim='', bevel='b', edges='b', bind=HD, center=True, name='skull', smooth=30, lip=.02)
    n = 18; ring = [[H(360 * i / n, z, o) for i in range(n)] for z, o in ((top - ch, 0.), (top, -ch))]; it.put(ring[0] + ring[1], [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n, 2 * n))], 'metal', HD, lambda p: p - Vector((0, cy, top - .06)), False, tone=[.14] * n + [.02], closed=False, name='skull', smooth=24)
    # brow band and the bar over the top
    zb, zt = z1 - .001, z1 + .040 * f; plate(it, H, 0, 180, zt, zb, cols=R, rows=(), off=.0055, bind=HD, center=True, name='brow', **{**PL, 'bevel': 'tb', 'edges': 'tb'}, lip=.01)
    fy = lambda a, z, o: H(a, z, o).y; w = .0195 * f; P = [Vector((0, fy(0, z1 + .002, -.001), z1 + .002)), Vector((0, fy(0, zt, -.001), zt)), Vector((0, fy(0, top - .010, -.001), top - .010)), Vector((0, fy(0, top, -.012), top - .003)), Vector((0, fy(180, top, -.012), top - .003)), Vector((0, fy(180, top - .010, -.001), top - .010)), Vector((0, fy(180, zt, -.001), zt)), Vector((0, fy(180, chin + .050, -.001), chin + .050))]
    s2 = (U - Y_).normalized(); N = [-Y_, -Y_, s2, s2, (U + Y_).normalized(), (U + Y_).normalized(), Y_, Y_]; slat(it, P, N, w, .0125, HD, 'top_bar', both=False)
    for p, m in ((P[1] - U * .018, -Y_), (P[2] - U * .012, -Y_), (P[6] - U * .018, Y_), (P[7] + U * .020, Y_), (P[5] - U * .012, Y_), (P[3] * .72 + P[4] * .28, U)): it.stud(p + m * .0120, m, .0080, .0055, 7, 'metal', HD, False)
    c = H(90, (zb + zt) / 2, .0065); it.block(c, (.013, .0045, .015), ((0, 1, 0), (1, 0, 0), (0, 0, 1)), 'metal', .28, HD, True, name='block'); it.stud(c + X * .0045, X, .0072, .005, 7, 'metal', HD, True)
    # dark behind the eye gap and the slots
    FS = visor(H, eye - .043); dk = lambda a, h, o=0.: FS(a / 100, h, o - .0105); plate(it, dk, 0, 74, z1 + .006, chin + .034, cols=(.45, .89), rows=(.5,), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=('#060607', '#0b0c0e', '#121317', '#1b1d22'), smooth=50)
    face(it, H, eye - .013, chin, f, HD)
    # a flat band closes the lower edge behind
    plate(it, H, 180, 87, lb + .034, lb, cols=SPLIT(8), rows=(), off=.0075, bind=HD, center=True, name='neck_guard', **{**PL, 'bevel': 'trb', 'edges': 'trb'}, lip=.02)
    for a in (98, 150): rivet(it, H, a, lb + .017, .0075, HD, r=.0068)
    aventail(it, b, H, chin, f); return it
Y_ = Vector((0, 1, 0))

KN_ = .66      # where the face plate turns back toward the ears
def visor(H, z0):
    """The face plate's surface: two flat faces that meet in the middle, then a flat cheek on each side that runs back and lies on the wall of the helmet."""
    C, K = H(0, z0, .024), H(47, z0, .017); cy = H(180, z0).y * .3
    def S(s, z, o=0.):
        E = H(84, z or z0, .0060); u = abs(s); a, b, t = (C, K, u / KN_) if u <= KN_ else (K, E, (u - KN_) / (1 - KN_)); p = a.lerp(b, t); d = b - a; n = Vector((-d.y, d.x, 0)).normalized(); n = n if n.dot(Vector((p.x, p.y - cy, 0))) > 0 else -n; m = Vector((K.x - C.x, K.y - C.y, 0)); p = p + n * o; return Vector((math.copysign(p.x, s) if abs(s) > 1e-6 else 0., p.y, z))
    return S

def face(it, H, zt, zb, f, B):
    """Bent once down the middle, with five square slots cut right through it. Its cheeks rise to the brow band, so the helmet is closed all round."""
    S = visor(H, zt - .03); g = .74; low = lambda s: zb + .030 * min(1, abs(s) / KN_); top = lambda s: zt if abs(s) < g - .01 else zt + .030
    sl = (-.42, -.21, 0, .21, .42); hw = .044; xs = sorted([q for c in sl for q in ((c - hw, c, c + hw) if c == 0 else (c - hw, c + hw))] + [k * s for s in (-1, 1) for k in (KN_, g, g + .012, 1.)]); slot = lambda i, j: i == 1 and 0 <= j < len(xs) - 1 and any(abs((xs[j] + xs[j + 1]) / 2 - c) < hw for c in sl)
    P = lambda i, j, o: S(xs[j], (top(xs[j]), zt - .024 * f, zt - .066 * f, low(xs[j]))[i], o); m = len(xs); v = [P(i, j, o) for o in (0., -.0065) for i in range(4) for j in range(m)]; I = lambda o, i, j: o * 4 * m + i * m + j; F = []; T = []; ref = []; ax = lambda i, j: (S((xs[j] + xs[j + 1]) / 2, 0, .01) - S((xs[j] + xs[j + 1]) / 2, 0))
    solid = {(i, j) for i in range(3) for j in range(m - 1) if not slot(i, j)}
    for i, j in solid:
        F.append([I(0, i, j), I(0, i + 1, j), I(0, i + 1, j + 1), I(0, i, j + 1)]); T.append(0.); ref.append(ax(i, j))
        for (di, dj), (a, c), r in (((-1, 0), ((i, j), (i, j + 1)), U), ((1, 0), ((i + 1, j), (i + 1, j + 1)), -U), ((0, -1), ((i, j), (i + 1, j)), -X), ((0, 1), ((i, j + 1), (i + 1, j + 1)), X)):
            if (i + di, j + dj) not in solid: F.append([I(0, *a), I(0, *c), I(1, *c), I(1, *a)]); T.append(.16 if not slot(i + di, j + dj) else -.25); ref.append(r if 0 <= j + dj < m - 1 else S(xs[c[1]], zt) - S(xs[c[1]] * .9, zt))
    G = [q if (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]]).dot(r) > 0 else q[::-1] for q, r in zip(F, ref)]; it.put(v, G, 'metal', B, None, False, tone=T, closed=False, name='face', smooth=20)
    for s, z in ((.60, zt - .012 * f), (.90, zt + .010), (.90, zb + .042)):
        for k in (-1, 1): p = S(s * k, z); it.stud(p, S(s * k, z, .01) - p, .0062, .0045, 7, 'metal', B, False)
X = Vector((1, 0, 0))

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down to the collar."""
    z1, z0 = chin + .060, Z(b, 1.452, 1.398); wn = (.088, .076)[b.k]; N = Hull([(z0, wn * 1.06, .068 * f, (.114, .104)[b.k], 2.1), (chin, wn, .074 * f, (.108, .098)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0125), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - (.006, .014)[b.k]), (1, chin - (.008, .016)[b.k])), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['iron'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
