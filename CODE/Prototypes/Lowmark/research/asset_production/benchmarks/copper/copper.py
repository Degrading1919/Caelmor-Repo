# Copper: a few plump, hammered domes tied over a leather jerkin. Reference: benchmarks/references/Plate/01 Copper.png, build brief: benchmarks/briefs/plate/01_COPPER.md.
# What makes it its own: every outline bulges and nothing ends in a point or a straight edge, most of the chest is leather round one disc, and lacing holds it together instead of rivets.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe, cord, beneath
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from slab import normal, slat, along, slim, nape
from dish import spot, round_, dish, Dome, Cap, rolled, cross
COP = ('#4e2519', '#8f4a2c', '#b8653a', '#eaa878'); HIDE = ('#20130c', '#3f2517', '#5c3a26', '#80563a'); CLOTH = ('#1b1613', '#322a24', '#4a4038', '#6b5e52'); RAW = ('#4a2c18', '#7d4d2a', '#a86f3f', '#cf9a62')
new = lambda b, n, slot: Worn(b, 'x', 'Copper ' + n, slot, 'copper', 9000, metal=COP); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}
RIM = dict(rw=.013, rise=.0055, th=.008, smooth=50); RO = dict(th=.007, smooth=54); LE = dict(role='wrap', ramp=HIDE); X = Vector((1, 0, 0)); U = Vector((0, 0, 1)); Y_ = Vector((0, 1, 0)); SP = lambda n: tuple(i / n for i in range(1, n))
wob = lambda s, k=1.: .0022 * math.sin(6.1 * s + k) + .0014 * math.sin(13.7 * s + 2 * k)      # the slightly uneven edge of hand-hammered work

def chest_hull(b):
    if b.k == 0: r = [(1.02, .143, .120, .118, 2.3), (1.09, .136, .117, .110, 2.3), (1.16, .152, .127, .134, 2.3), (1.23, .175, .139, .168, 2.4), (1.30, .184, .137, .186, 2.4), (1.36, .184, .119, .188, 2.4), (1.41, .170, .096, .174, 2.3), (1.445, .142, .072, .155, 2.2), (1.475, .110, .062, .136, 2.1)]
    else: r = [(1.05, .123, .104, .093, 2.3), (1.11, .113, .103, .079, 2.3), (1.17, .128, .117, .100, 2.3), (1.225, .149, .135, .129, 2.4), (1.28, .157, .128, .141, 2.4), (1.33, .154, .096, .135, 2.4), (1.37, .132, .072, .122, 2.3), (1.40, .104, .065, .108, 2.2), (1.425, .088, .064, .097, 2.1)]
    return Hull(r)

def torso(b):
    it = new(b, 'Jerkin and Disc', 'torso'); shirt(it, ramp=CLOTH, hem=.028, collar=.006); H = chest_hull(b); f = (1., .88)[b.k]
    hem, top = Z(b, 1.030, 1.076), Z(b, 1.462, 1.400); zw, zc = Z(b, 1.10, 1.135), Z(b, 1.265, 1.246); W = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - zw + .03) / .09))
    # leather jerkin, front over back at the sides
    k = dict(rim='', bevel='rb', edges='rb', lip=.02, th=.006, bind=W, center=True, name='jerkin', smooth=60, **LE); R = (.12, .24, .36, .47, .60, .74, .88)
    plate(it, H, 180, lambda t: 180 - curve((0, 91), (.07, 84), (.18, 68), (.34, 68), (.46, 92), (1, 96))(t), top - .010, hem, cols=SP(7), rows=R, off=lambda s, t: .0045 + .002 * (t > .9), **k)
    plate(it, H, 0, curve((0, 92), (.07, 82), (.18, 62), (.34, 63), (.46, 96), (1, 98)), curve((0, top - .050 * f), (.5, top - .018), (1, top)), hem, cols=SP(7), rows=R, off=lambda s, t: .008 + .0015 * (t > .9), **k)
    # front seam with its lacing, between the disc and the belt
    zs = Z(b, 1.108, 1.122); r = .115 * Z(b, 1, .84); cross(it, H, 0, zs, W, lift=.0095, ramp=RAW, both=False, w=.016, l=.017 * f * f)
    for s in (0,): P = [H(0, z, .0085) for z in (zc - r + .01, zs, hem + .03)]; slat(it, P, [-Y_] * 3, .0028, .0024, W, 'seam', both=False, role='wrap', ramp=('#0e0806', '#1a0f09', '#26170e', '#3a2416'), smooth=60)
    # the disc, tied from behind through the jerkin
    at = spot(H, 0., zc, .45); dish(it, at, r, r, ((0, .0385), (.10, .0372), (.155, .0325), (.180, .0283), (.32, .0275), (.56, .0240), (.76, .0180), (.86, .0135), (.885, .0195), (.945, .0215), (1.0, .0150)), CH, n=26, seat=-.004, both=False, name='disc', wob=.006)
    # tall rounded back plate, wider at the shoulders
    lo = Z(b, 1.112, 1.150); rolled(it, H, 180, lambda t: 180 - curve((0, 30), (.10, 48), (.26, 58), (.5, 50), (.8, 47), (.93, 40), (1, 26))(t), lambda s: top - .012 - .010 * s * s + wob(s), lambda s: lo + .010 * s ** 3 + wob(s, 2), 'trb', .0085, (8, 10), cols=(.2, .4, .6, .8), rows=(.12, .26, .42, .58, .74, .88), off=lambda s, t: .0095 + .008 * math.sin(math.pi * clamp(t)) * (1 - s * s), bind=CH, center=True, name='back_plate', lip=.012, edges='rb', **RO)
    collar(it, b, f); shoulders(it, b, f)
    # the jerkin's yoke: leather from inside the collar down under the edge of the jerkin, all the way round, so there is no opening at the neck
    CN = collar_hull(b); tc = Z(b, 1.505, 1.443); ez = curve((0, top - .062 * f), (35, top - .045 * f), (70, top - .030 * f), (110, top - .030 * f), (180, top - .030 * f)); m = 32; qa = lambda i: 360 * i / m; fa = lambda a: abs((a + 180) % 360 - 180)
    Y4 = [[CN(qa(i), tc - .040 * f, -.004) for i in range(m)], [CN(qa(i), tc - .062 * f, .004) for i in range(m)], [H(qa(i), ez(fa(qa(i))) + .020 * f, .001) for i in range(m)], [H(qa(i), ez(fa(qa(i))), -.005) for i in range(m)]]
    it.put([p for w in Y4 for p in w], [[r * m + i, r * m + (i + 1) % m, (r + 1) * m + (i + 1) % m, (r + 1) * m + i] for r in range(3) for i in range(m)], 'wrap', W, lambda p: Vector((p.x, p.y - CN(180, tc).y * .3, .05)), False, ramp=HIDE, closed=False, name='yoke', smooth=75)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .09, hem - .012, lambda a, z: False, share=.72, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.80, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.43, 1.37) and (a < 45 or a > 140), bind=W, share=.90); slim(it, b, 'shirt')
    N = Hull([(1.40, .116, .090, .136, 2.1), (1.525, .098, .084, .120, 2.1)] if b.k == 0 else [(1.34, .102, .085, .108, 2.1), (1.46, .087, .079, .092, 2.1)]); under(it, 'shirt', N, top - .045 * f, 2., lambda a, z: False, share=.80, wide=1.45, reach=.2)      # the shirt stays inside the collar
    for p in [q for q in it.parts if q['name'] == 'shirt']:       # what shows between collar, jerkin and cap belongs to the jerkin
        up = lambda q: sum(p['v'][x].z for x in q) / len(q) > top - .060 * f; a = [i for i, q in enumerate(p['f']) if up(q)]; c = [i for i in range(len(p['f'])) if i not in set(a)]
        it.parts.append({**p, 'v': [v.copy() for v in p['v']], 'f': [p['f'][i] for i in a], 'tone': [p['tone'][i] - .02 for i in a], 'ramp': HIDE, 'name': 'jerkin'}); p['tone'] = [p['tone'][i] for i in c]; p['f'] = [p['f'][i] for i in c]
    beneath([p for p in it.parts if p['name'] == 'shirt' or p['name'] == 'jerkin' and p is it.parts[-1]], [p for p in it.parts if p['name'] == 'yoke'], gap=.007, edge=.004, deep=.02); gore(it, b, H, W, CLOTH, zw + .02, sink=.028); return it

def collar_hull(b):
    if b.k == 0: r = [(1.42, .112, .088, .134, 2.1), (1.475, .101, .082, .124, 2.1), (1.525, .098, .084, .120, 2.1)]
    else: r = [(1.36, .100, .083, .106, 2.1), (1.412, .090, .078, .096, 2.1), (1.46, .087, .079, .092, 2.1)]
    return Hull(r)

def collar(it, b, f):
    N = collar_hull(b); t = Z(b, 1.505, 1.443); T = lambda s: t - .020 * f * (1 - soft(s / .5)); n = 20
    plate(it, N, 0, 180, T, lambda s: t - .064 * f + (.016 - .030 * soft((s - .55) / .35)) * soft(s / .6), cols=SP(9), rows=(.35, .7), off=lambda s, u: .002 + .010 * soft((u - .45) / .55), bind=CH, center=True, name='collar', rim='', bevel='b', edges='b', lip=.012, th=.007, smooth=60)
    for z, o, q in ((0, .001, .0105), (-.046 * f, .010, .0085)): cord(it, [N(360 * i / n, T(1 - abs(1 - 2 * i / n)) + z + ((.012 - .026 * soft((1 - abs(1 - 2 * i / n) - .55) / .35)) * soft((1 - abs(1 - 2 * i / n)) / .6) if z else 0), o) for i in range(n)], q, None, CH, 'collar', n=7, loop=True, role='metal', tone=.10)

def shoulders(it, b, f):
    h, e = b.J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (lambda p: (p.x, p.z))(h + (e - h) * t + o * r); r0 = (.090, .084)[b.k]; B = {'LeftArm': 1}; g = Z(b, 1., .93); y = h.y - .007
    S2 = Dome([q(.24, r0 * .96), q(.42, r0 * 1.0), q(.60, r0 * .98)], (.082 * g, .083 * g, .080 * g), (.085 * g, .085 * g, .082 * g), (0, .5, 1), y)
    # two separate rolled rings under one round cap
    for t0, t1, a, rr in ((.46, 1.0, .93, .0085), (.02, .52, .96, .0090)): o_ = .001 if t1 == 1.0 else .009; rolled(it, S2, -a, a, t0, lambda s, t1=t1: t1 + .02 * math.sin(math.pi * s), 'b', rr, (12, 4), cols=SP(8), rows=(.35, .7), off=lambda s, t, o_=o_: o_ + .004 * math.sin(math.pi * clamp(t)), edges='lr', bevel='lr', bind=B, name='shoulder_band', inside=True, th=.006, lip=.01, smooth=60)
    Cap(Vector((h.x + .022 * f, y, h.z + (-.002, -.004)[b.k])), Vector((.54, 0, .84)), (.094 * g, .131 * g, .108 * g), (84, 87, 62), .007).build(it, B, .0118 * g)

def hands(b):
    it = new(b, 'Gauntlets', 'hands'); glove(it, b, HIDE); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .017), (.05, .016), (.10, .014), (.15, .011), (L - .02, .010)))
    # leather bracer all round, a rounded half shell over it, laced on the inside
    plate(it, V, 0, 360, .020, L - .018, cols=SP(12), rows=(.35, .7), off=0., rim='', bevel='tb', edges='tb', lip=.02, th=.005, bind=B, name='bracer', smooth=60, **LE)
    rolled(it, V, lambda t: -curve((0, 88), (.3, 122), (.8, 126), (1, 112))(t), curve((0, 88), (.3, 122), (.8, 126), (1, 112)), lambda s: -.020 + .030 * abs(2 * s - 1) ** 2.2 + wob(s), L - .024, 'tblr', .0095, (12, 5), cols=SP(8), rows=(.2, .45, .7), off=lambda s, t: .005 + .011 * (1 - soft(t / .4)) + .004 * soft((t - .8) / .2), bind=B, name='shell', inside=True, lip=.01, edges='', **RO)
    for h in (.095, .155): cross(it, V, 180, h * f, B, w=.017, l=.015, lift=.003, ramp=RAW, bend=11)
    p, x, n, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, n, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012)
    dish(it, round_(M, 20, .30 * hl, .040), .050, .37 * hl, ((0, .0115), (.4, .0105), (.72, .0075), (.80, .0095), (.92, .0100), (1., .0065)), HB, n=16, seat=-.002, name='hand_plate')
    for a in (-14, 55): dish(it, round_(M, a, .82 * hl, .040), .0230, .17 * hl, ((0, .0125), (.5, .0110), (.85, .0075), (1., .0035)), HB, n=10, seat=-.002, name='knuckle')
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .95 * hl, .0045, lambda u: (u - hh).dot(n) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(n) > .008})
    V.tuck(it, 'glove', .0, L - .004, .006); return it

def hip_hull(b):
    if b.k == 0: r = [(.56, .226, .150, .190, 2.2), (.68, .222, .150, .190, 2.2), (.80, .212, .147, .184, 2.2), (.90, .191, .138, .172, 2.2), (.97, .163, .129, .147, 2.2), (1.02, .145, .121, .120, 2.3), (1.06, .138, .118, .113, 2.3)]
    else: r = [(.58, .222, .141, .182, 2.2), (.70, .219, .140, .181, 2.2), (.82, .208, .134, .175, 2.2), (.93, .184, .121, .164, 2.2), (1.01, .151, .111, .126, 2.2), (1.06, .126, .108, .097, 2.3), (1.10, .115, .105, .084, 2.3)]
    return Hull(r)

def legs(b):
    it = new(b, 'Petals', 'legs'); trousers(it, low=-.004, ramp=CLOTH); H = hip_hull(b); belt, bb = Z(b, 1.046, 1.094), Z(b, .994, 1.044); f = (1., .97)[b.k]
    BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    plate(it, H, 0, 180, lambda s: belt + wob(s) * .6, bb, cols=SP(8), rows=(.5,), off=.015, edges='tb', bevel='tb', rim='', lip=.012, th=.007, bind=BT, center=True, name='belt', smooth=60, **LE)
    for a in (0, 180): cross(it, H, a, (belt + bb) / 2, {'Spine': 1} if a == 0 else HP, w=.019, l=.015, lift=.0165, ramp=RAW, both=False)
    LR = lambda v: (lambda w: {'LeftUpLeg': w, 'RightUpLeg': 1 - w})(clamp(.5 + v.x / .16))
    lo2, lo1, tl = Z(b, .632, .652), Z(b, .820, .850), Z(b, .752, .782); UT = lambda v: (lambda w: {('LeftUpLeg' if v.x > 0 else 'RightUpLeg'): w, 'Hips': 1 - w})(.80 * (.55 + .45 * soft((bb + .015 - v.z) / .10))); drop = lambda lo, tp, p, m: (lambda s: tp + (lo - tp) * max(.12, 1 - abs((s - m) / (m if s < m else 1 - m)) ** p) ** .55)
    # leather tab in front
    plate(it, H, 0, lambda t: 21 - 4 * soft((t - .75) / .25) - 5 * t, bb + .008, lambda s: Z(b, .842, .884) + .018 * s ** 2, cols=(.33, .66), rows=(.25, .5, .75), off=lambda s, t: .002 + .006 * t, rim='', bevel='rb', edges='rb', th=.006, lip=.012, bind=LR, center=True, name='tab', smooth=60, **LE)
    # lower petal round the thigh, then the upper one, then the tail plate behind
    P2 = drop(lo2, bb - .06, 2.6, .46); rolled(it, H, lambda t: 15 + 3 * t, 166, bb - .035, P2, 'lrb', .0105, (18, 4), cols=(.06, .14, .24, .35, .46, .58, .70, .81, .91), rows=(.25, .5, .75), off=lambda s, t: -.012 + .020 * soft(t / .75) + .004 * math.sin(math.pi * clamp(s)) - .012 * soft((s - .82) / .18), bind=TH, name='petal', edges='lrb', inside=True, lip=.012, **RO)
    P1 = drop(lo1, bb + .010, 2.4, .50); rolled(it, H, 17, 148, bb + .020, P1, 'lrb', .0108, (18, 2), cols=(.06, .14, .25, .37, .5, .63, .75, .86, .94), rows=(.25, .5, .75), off=lambda s, t: -.003 + .031 * soft(t / .6) - .014 * soft((s - .74) / .2), bind=UT, name='petal', edges='lrb', inside=True, lip=.012, **RO)
    rolled(it, H, 180, 128, bb + .018, lambda s: mix(tl, bb - .035, s ** 2.6), 'rb', .0105, (12, 2), cols=(.2, .4, .58, .74, .88), rows=(.25, .5, .75), off=lambda s, t: .022 + .016 * soft(t / .40) - .006 * soft((t - .6) / .4), bind=HP, center=True, name='tail', edges='rb', inside=True, lip=.012, **RO)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); k = dict(wide=1.5); under(it, 'trousers', H, Z(b, .65, .67), Z(b, .80, .82), lambda a, z: False, share=.90, **k); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.84, **k); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.80, bind=HP, **k); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .014), (-.08, .014), (-.03, .015), (.0, .016), (.04, .016)), O)
    plate(it, K, 30, 330, hz(Z(b, .553, .565)), hz(Z(b, .527, .539)), cols=SP(8), rows=(), off=.004, rim='', edges='tb', bevel='tb', lip=.006, bind=TH, name='strap', smooth=60, **LE)
    dish(it, round_(K, 0, hz(Z(b, .530, .542)), .078), .070 * f, .070 * f, ((0, .0345), (.18, .0335), (.38, .0300), (.58, .0235), (.79, .0130), (.84, .0180), (.93, .0190), (1., .012)), KN, n=20, seat=-.003, name='knee', wob=.006)
    L = (ank - J).length; G = Limb(b, ('LeftLeg',), J, dn, FR, ((.045, .012), (.09, .012), (.15, .011), (.22, .010), (.29, .010), (L - .085, .012)), O, half=.024); hs = hz; it.shin, it.kneecap = G, K; tp, bt = hs(Z(b, .446, .458)), hs(Z(b, .150, .148))
    rolled(it, G, 180, 540, lambda s: tp - .010 * math.cos(math.tau * s) + .0022 * math.sin(math.tau * s), bt, 'tb', .0115, (16, 4), cols=SP(14), rows=(.14, .30, .5, .7, .86), off=lambda s, t: .004 + .010 * math.sin(math.pi * clamp(t * 1.15)) + .006 * soft((t - .86) / .14) + .006 * (1 - soft(t / .12)), edges='tb', bind=KN, name='shin_tube', lip=.05, **RO)
    for h in (.62,): cross(it, G, 0, mix(tp, bt, h), KN, w=.015, l=.017, lift=.0165, ramp=RAW, bend=11)

def feet(b):
    it = new(b, 'Boots', 'feet'); f = (1., .94)[b.k]; FT, TO = {'LeftFoot': 1}, {'LeftToeBase': 1}; top = Z(b, .180, .178)
    F, Q, hq, arch = shoe(it, b, HIDE, ('#120b07', '#23160e', '#38251a', '#56402f'), top, finish=True, nose=True, clean=True); D, W, d0, d1 = F.D, F.W, F.d0, F.d1; ball = d1 - .066 * f
    C = (.12, .24, .37, .5, .63, .76, .88); en = d1 + .0104; plate(it, arch, -122, 122, lambda s: ball - .010 * (1 - abs(2 * s - 1) ** 2), en, cols=C, rows=(.3, .55, .75, .9), off=lambda s, t: .0085 + .003 * math.sin(math.pi * clamp(t)), bind=TO, name='toe_cap', rim='t', edges='tlr', lip=.012, **{**RIM, 'rw': .010, 'rise': .004})
    v = [arch(a, en, .0085) for a in [-122 + 244 * c for c in (0,) + C + (1,)]]; it.put(v, [list(range(9))], 'metal', TO, lambda p: D, True, closed=False, name='toe_cap', smooth=85)
    for p in it.parts:      # the leather under the cap is never seen
        if p['name'] == 'toe': keep = [i for i, q in enumerate(p['f']) if not all(Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)).dot(D) > ball + .004 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    it.parts = [p for p in it.parts if p['f']]; return it

def head(b):
    it = new(b, 'Helmet', 'head'); M = Head(b, .013); HD = {'Head': 1}; f = (1., .96)[b.k]; rx, ry, cy = M.rx, M.ry, M.cy; br, chin, top = Z(b, 1.648, 1.600), Z(b, 1.488, 1.438), Z(b, 1.752, 1.708); fr = lambda x, y, h: Vector((x, cy - y, h)); ex, ey = rx + .012, ry + .014; dip = lambda t: -.036 * f * (.5 - .5 * math.cos(t)) + .004
    dome = lambda a, h, o=0.: (lambda t, p: Vector(((ex + o) * math.cos(p) ** .86 * math.sin(t), cy - (ey + o) * math.cos(p) ** .86 * math.cos(t), mix(br + dip(t), top, math.sin(p)) + o * math.sin(p))))(math.radians(a), h * math.pi / 2)
    plate(it, dome, 0, 180, .96, 0, cols=SP(9), rows=(.12, .28, .46, .64, .82), off=0., rim='', edges='', bind=HD, center=True, name='skull', smooth=70); close_crown(it, 'skull', dome(0, .96).lerp(dome(180, .96), .5), .018); it.stud(dome(0, .95).lerp(dome(180, .95), .5) + U * -.003, U, .013, .015, 10, 'metal', HD, False); it.stud(dome(0, .42, .001), (0, -1, .5), .0085, .006, 8, 'metal', HD, False)
    # the brim: a thick roll all the way round, a little uneven
    n = 26; E = lambda i, o, z=0.: (lambda t: Vector(((ex + o) * math.sin(t), cy - (ey + o) * math.cos(t), br + dip(t) + z + .0025 * math.sin(2 * t + 1))))(math.tau * i / n); ring = [(-.004, .018), (.012, .013), (.026, .003), (.033, -.004), (.036, -.014), (.029, -.024), (.018, -.022), (.004, -.012), (-.008, -.008)]; m = len(ring); v = [E(i, *q) for i in range(n) for q in ring]
    it.put(v, [[i * m + j, i * m + j + 1, (i + 1) % n * m + j + 1, (i + 1) % n * m + j] for i in range(n) for j in range(m - 1)], 'metal', HD, lambda p: (lambda r: p - Vector((0, cy, br)) - r * (ex + .012))(Vector((p.x, p.y - cy, 0)).normalized()), False, tone=[(.02, .02, .10, .16, .06, -.05, -.2, -.3)[j] for i in range(n) for j in range(m - 1)], closed=False, name='brim', smooth=60)
    H = Hull([(chin - .02, rx * .70, ry * Z(b, 1.00, 1.04), ry * .92, 2.1), (chin + .035, rx * .90, ry * Z(b, 1.10, 1.13), ry * .98, 2.1), (br - .05, rx * 1.03, ry * Z(b, 1.12, 1.15), ry * 1.02, 2.1), (br + .01, rx * 1.03, ry * 1.09, ry * 1.03, 2.1)], fr)
    plate(it, H, 0, 57, br + .004, chin + .030, cols=(.2, .4, .6, .8), rows=(.33, .66), off=-.004, rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=('#060504', '#0d0a08', '#15100d', '#211914'), smooth=70); face(it, H, br, chin, f, HD); drape(it, b, H, br, chin, f); return it

def face(it, H, br, chin, f, B):
    """The rounded face plate: six upright slots with rounded ends, cut right through it."""
    hw = 2.9; sl = [s * a for s in (-1, 1) for a in (8.5, 23, 38)]; xs = sorted([-64., -54., 0., 54., 64.] + [c + k for c in sl for k in (-hw, 0, hw)]); z0, z1 = br - .040 * f, br - .088 * f; m = len(xs); hole = lambda j: any(xs[j] >= c - hw - .01 and xs[j + 1] <= c + hw + .01 for c in sl); mid = lambda a: any(abs(a - c) < .01 for c in sl)
    low = lambda a: chin - .008 + .066 * (abs(a) / 64) ** 1.7; Zr = lambda i, a: (br + .002, z0 + .006 * mid(a), z1 - .006 * mid(a), mix(z1, low(a), .55), low(a))[i]; O = lambda i, a: .0055 + .003 * (i == 4) - .007 * soft((abs(a) - 48) / 16); P = lambda i, j, o: H(xs[j], Zr(i, xs[j]), O(i, xs[j]) + o); nr = 5
    v = [P(i, j, o) for o in (0., -.0065) for i in range(nr) for j in range(m)]; I = lambda o, i, j: o * nr * m + i * m + j; F = []; T = []; ref = []; solid = {(i, j) for i in range(nr - 1) for j in range(m - 1) if not (i == 1 and hole(j))}; ce = lambda q: sum((v[x] for x in q), Vector()) / len(q); ax = lambda p: Vector((p.x, p.y - H(180, p.z).y * .3, 0))
    for i, j in solid:
        q = [I(0, i, j), I(0, i + 1, j), I(0, i + 1, j + 1), I(0, i, j + 1)]; F.append(q); T.append(.08 * (i == 3)); ref.append(ax(ce(q)))
        for (di, dj), (a, c), r in (((-1, 0), ((i, j), (i, j + 1)), U), ((1, 0), ((i + 1, j), (i + 1, j + 1)), -U), ((0, -1), ((i, j), (i + 1, j)), -X), ((0, 1), ((i, j + 1), (i + 1, j + 1)), X)):
            if (i + di, j + dj) not in solid: F.append([I(0, *a), I(0, *c), I(1, *c), I(1, *a)]); T.append(.18 if i + di != 1 or i == 3 else -.2); ref.append(r)
    it.put(v, [q if (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]]).dot(r) > 0 else q[::-1] for q, r in zip(F, ref)], 'metal', B, None, False, tone=T, closed=False, name='face', smooth=44)
    cord(it, [H(a, low(a), O(4, a) - .001) for a in [-60 + 10 * i for i in range(13)]], .0062, None, B, 'face', n=6, role='metal', tone=.12)

def drape(it, b, H, br, chin, f):
    """A leather neck drape from under the brim down to the collar, open only where the face plate stands."""
    z0, wn = Z(b, 1.456, 1.400), (.089, .072)[b.k]; N = Hull([(z0, wn * 1.06, .072 * f, (.112, .092)[b.k], 2.1), (chin, wn, .076 * f, (.104, .094)[b.k], 2.1), (chin + .08, wn, .076 * f, (.104, .094)[b.k], 2.1)]); cy = b.J['Head'].y - .012
    def skin(a, z): o = Vector((0, cy, z)); d = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); h = b.tree.ray_cast(o + d * .3, -d, .3); return .3 - h[3] if h[0] is not None else .08       # from outside, so the inside of the mouth and ears is never met
    def S(a, z, o=0.):          # follows the back of the head and the nape, so nothing stands off like a tube
        z_ = max(z, z0 + .02); r = [skin(a + da, z_ + dz) for a in (a, -a) for da in (-16, -8, 0, 8, 16) for dz in (-.016, 0, .016)]; r = min(max(r) + .0065, .125); r = max(r, .06) + .007 * soft((abs(a) - 80) / 40) * (1 - soft((z - chin - .030) / .03)); d = Vector((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); p = Vector((0, cy, z)) + d * (r + o); k = soft((z - z0 - .015 - .022 * b.k) / .03); q = N(a, z, o + .012 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02)).lerp(p, k)
        return q.lerp(H(a, z, o - .006), (1 - soft((a - 62) / 34)) * soft((z - chin + .004) / .04))
    up = lambda s: mix(chin + .040, br - .034 * f * soft((s - .3) / .6), soft((s - .22) / .12))
    plate(it, S, 0, 180, up, curve((0, z0 - .030), (.32, z0 - .018), (.55, z0), (.75, z0 + Z(b, .020, .006)), (1, z0 + Z(b, .022, .000))), cols=(.10, .20, .28, .36, .46, .58, .72, .86), rows=(.16, .32, .48, .64, .82), off=lambda s, t: -.007 * b.k * soft((t - .70) / .25) * soft((s - .62) / .2), rim='', bevel='b', edges='b', th=.005, lip=.012, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, name='drape', smooth=66, **LE)

A.SETS['copper'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
