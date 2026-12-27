# Cinderbrand: black enforcers' armor, clamped shut like shackles. Reference: benchmarks/references/Plate/04 Cinderbrand.png, build brief: benchmarks/briefs/plate/04_CINDERBRAND.md.
# What makes it its own: every edge is scooped out between points, the points hook backward or down, and a heavy collar and wrist cuffs close it like shackles.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe, cord
from fur import local
from plate import Hull, Sweep, Limb, crease, under, gore, plate, curve, line, soft, clamp, mix
from slab import normal, rivet, slat, along, slim, nape
BLACK = ('#1d1c20', '#35333a', '#47444c', '#77737c'); BRAND = ('#2e1511', '#5b2b21', '#7d3f31', '#9a5a49'); MAIL = ('#121215', '#1e1e22', '#2c2c31', '#45454b'); BOOT = ('#131215', '#222126', '#323036', '#4a474e'); SOLE = ('#0e0d0f', '#1a191c', '#28262a', '#3c393f')
new = lambda b, n, slot: Worn(b, 'x', 'Cinderbrand ' + n, slot, 'steel', 9000, metal=BLACK); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}
PL = dict(rim='', smooth=30, bw=.0085, bd=.0048); X, Y_ = Vector((1, 0, 0)), Vector((0, 1, 0)); RIMS = dict(breast=(.0115, .0048), back_plate=(.0100, .0042), belly=(.0100, .0042), yoke=(.0095, .0040), waist=(.0105, .0046), pauldron=(.0115, .0050), panel=(.0095, .0040), tasset=(.0100, .0042), middle=(.0105, .0044), tail=(.0105, .0044), rear=(.0105, .0044), cuff=(.0085, .0036), knee=(.0105, .0050), shield=(.0085, .0038), foot_plate=(.0075, .0032), toe_plate=(.0075, .0032), brow=(.0070, .0030), neck_guard=(.0075, .0034), shackle=(.0125, .0060))
flat_plate = plate
def plate(it, S, *a, **k):
    """Every main plate carries a raised, beveled rim along its free edges."""
    if k.get('name') in RIMS and k.get('bevel'): k['rim'] = k.pop('bevel'); k['rw'], k['rise'] = RIMS[k['name']]; k.pop('bw', None); k.pop('bd', None)
    return flat_plate(it, S, *a, **k)
SP = lambda n: tuple(i / n for i in range(1, n))
jaw = lambda s, c, e, k: mix(c, e, abs(s)) + k * math.sin(math.pi * min(1, abs(s))) ** .9      # an edge scooped out between a point at s = 0 (height c) and one at s = 1 (height e)

def brand(it, S, a, h, w, bind, off, dn=-1, both=True):
    """A square brand: a flat frame with its middle sunk 3 mm."""
    at = local(S, a, h, dn); q = lambda k, o: [at(x * w * k, y * w * k, off + o) for x, y in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))]
    v = q(1., -.002) + q(.95, .0032) + q(.55, .0032) + q(.50, .0002) + [at(0, 0, off + .0002)]; c = at(0, 0, off - .06); I = lambda r, i: r * 8 + i % 8
    it.put(v, [[I(r, i), I(r, i + 1), I(r + 1, i + 1), I(r + 1, i)] for r in range(3) for i in range(8)] + [[I(3, i), I(3, i + 1), 32] for i in range(8)], 'metal', bind, lambda p: p - c, both, tone=[.12] * 8 + [0.] * 8 + [-.3] * 8 + [-.12] * 8, ramp=BRAND, closed=False, name='brand', smooth=20)
def clamp_(it, S, a, z0, z1, off, bind):
    """A flat clamp from one plate to the next, with a rivet."""
    P, N = along(S, a, a, z0, z1, 3, off); slat(it, P, N, .0125, .0065, bind, 'clamp', bev=.003); m = (z0 + z1) / 2; n = normal(S, a, m); it.stud(S(a, m) + n * (off + .0065), n, .0060, .0040, 7, 'metal', bind, True, ramp=BRAND)

def chest_hull(b):
    if b.k == 0: r = [(1.02, .140, .121, .114, 2.3), (1.08, .137, .120, .110, 2.3), (1.14, .150, .131, .128, 2.4), (1.22, .176, .148, .168, 2.6), (1.29, .190, .152, .191, 2.7), (1.35, .191, .134, .192, 2.7), (1.40, .180, .100, .181, 2.5), (1.435, .153, .076, .165, 2.4), (1.465, .118, .064, .143, 2.2), (1.49, .100, .062, .128, 2.1)]
    else: r = [(1.06, .122, .105, .090, 2.2), (1.10, .114, .105, .080, 2.2), (1.15, .123, .116, .092, 2.3), (1.20, .145, .136, .119, 2.5), (1.245, .157, .143, .137, 2.6), (1.29, .161, .128, .141, 2.6), (1.335, .154, .090, .133, 2.4), (1.37, .131, .066, .121, 2.3), (1.40, .103, .064, .107, 2.2), (1.425, .088, .066, .098, 2.1)]
    H = Hull(r); H.keel = lambda a, h: .012 * max(0, 1 - abs(a) / 15) + .008 * max(0, 1 - abs(180 - a) / 13); return H

def torso(b):
    it = new(b, 'Shackled Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, tip, hem = Z(b, 1.462, 1.396), Z(b, 1.150, 1.166), Z(b, 1.050, 1.094); C = (.08, .20, .34, .48, .62, .76, .88)
    for back in (0, 1):
        w = (lambda q: 180 - q) if back else (lambda q: q)
        # the belly: side plates that tuck under the chest, with a sunken line where they meet it
        plate(it, H, w(0), w(92 if not back else 90), lambda s: tip + (.055 + .075 * s) * f, lambda s, back=back: jaw(s, *((Z(b, 1.068, 1.102), Z(b, 1.112, 1.140)) if not back else (Z(b, 1.084, 1.114), Z(b, 1.110, 1.138))), .010), cols=C, rows=(.22, .45, .72), off=lambda s, t, o=.0025 * (1 - back): o - .014 * (1 - soft(t / .34)) + .0085 * soft((t - .55) / .4), bevel='b', edges='br' if not back else 'b', lip=.03, bind=WB, center=True, name='belly', **PL)
        # chest: scooped armholes, and a lower edge scooped from the armpit to a deep point
        if not back:
            side = curve((0, 80), (.18, 64), (.42, 63), (.66, 68), (.88, 78), (1, 90)); lo = lambda s: jaw(s, tip, tip + .100 * f, .024 * f)
            plate(it, H, 0, side, curve((0, top - .066 * f), (.35, top - .046 * f), (.75, top - .010), (1, top)), lo, cols=C, rows=(.14, .30, .46, .62, .78, .90), off=lambda s, t: .0095 + .004 * soft((t - .8) / .2), bevel='rbt', edges='rbt', bind=CH, center=True, name='breast', lip=.03, th=.007, **PL)
        else:
            side = curve((0, 82), (.18, 68), (.42, 58), (.66, 62), (.88, 78), (1, 89)); m = tip + .045 * f
            plate(it, H, 180, lambda t: 180 - side(t), curve((0, top - .010), (1, top)), lambda s: m + .030 * f * s, cols=C, rows=(.16, .34, .52, .70, .86), off=.0080, bevel='rb', edges='rb', bind=CH, center=True, name='back_plate', lip=.03, th=.007, **PL)
            # yoke with two scoops and a raised middle
            yo = lambda s: top - (.080 + .070 * soft(1 - s / .16) + .075 * soft((s - .16) / .84) - .062 * math.sin(math.pi * clamp((s - .10) / .90)) ** .8) * f
            plate(it, H, 180, curve((0, 99), (1, 112)), curve((0, top + .004), (1, top + .006)), yo, cols=(.06, .14, .26, .40, .55, .70, .85), rows=(.35, .7), off=.0150, bevel='rb', edges='rb', bind=CH, center=True, name='yoke', lip=.02, **PL)
    # waist: one scooped band with a point in front, so chest and waist close like two jaws
    wt = Z(b, 1.108, 1.136); pt = Z(b, .982, 1.014); BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12)); WH = Hull([(z, w_, q, r, 2.3) for z, w_, q, r in (Z(b, ((.96, .170, .140, .154), (1.02, .149, .133, .124), (1.06, .140, .128, .113), (1.12, .146, .131, .122)), ((1.00, .150, .121, .130), (1.05, .129, .117, .097), (1.09, .117, .112, .082), (1.15, .122, .118, .090))))]); WH.keel = H.keel
    plate(it, WH, 0, 180, lambda s: wt - .006, lambda s: jaw(clamp(s / .5), pt, wt - .070 * f, .012 * f), cols=(.05, .11, .19, .28, .38, .5, .62, .75, .88), rows=(.3, .62), off=lambda s, t: -.004 + .012 * soft(t / .6), bevel='b', edges='b', bind=BT, center=True, name='waist', lip=.016, th=.007, **PL)
    for z in (Z(b, 1.136, 1.160), Z(b, 1.176, 1.190)):      # two clamps a side hold front and back together
        P, N = along(H, 73, 107, z, z, 6, .0060); slat(it, P, N, .0115, .0065, WB if z < Z(b, 1.17, 1.18) else WB, 'clamp', bev=.003)
        for a in (77, 103): n = normal(H, a, z); it.stud(H(a, z) + n * .0125, n, .0060, .0040, 7, 'metal', WB, True, ramp=BRAND)
    brand(it, H, 0, Z(b, 1.325, 1.290), .031 * f, CH, .0100, both=False)
    collar(it, b, H, f, top); shoulders(it, b, f); SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - tip) / .08))
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 20 or (a > 138 and not tip - .05 < z < tip + .19 * f)), bind=SB, share=.88); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, tip + .02, off=lambda s, t: -.022 + .017 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.028); return it

def collar(it, b, H, f, top):
    # a plain gorget closes the neck, the shackle lies round it
    plate(it, H, 0, 180, curve((0, top + .004), (.3, top + .016), (1, top + .022)), curve((0, top - .100 * f), (.2, top - .078 * f), (.45, top - .052 * f), (1, top - .040 * f)), cols=(.1, .22, .36, .5, .64, .8), rows=(.5,), off=.0035, bevel='', edges='', bind=CH, center=True, name='gorget', **PL)
    if b.k == 0: r = [(1.41, .132, .114, .152, 2.1), (1.475, .125, .109, .148, 2.1), (1.525, .122, .109, .146, 2.1)]
    else: r = [(1.35, .119, .105, .125, 2.1), (1.412, .112, .102, .118, 2.1), (1.46, .109, .102, .115, 2.1)]
    N = Hull(r); t = Z(b, 1.504, 1.442); d = .068 * f; tp = lambda s: t - .014 * f * (1 - soft(s / .3)); C = (.09, .2, .32, .44, .56, .68, .80, .91)
    plate(it, N, 0, 180, tp, lambda s: tp(s) - d, cols=C, rows=(.5,), off=.002, bevel='tb', edges='tb', bind=CH, center=True, name='shackle', th=.012, lip=.02, smooth=34)
    P = lambda a, z, o: N(a, z, o); mz = lambda a: tp(a / 180) - d / 2
    for a in (8,):      # two hinge leaves meet at one pin in front
        q, n = along(N, a, a + 17, mz(a), mz(a), 3, .0010); slat(it, q, n, .0185 * f, .0085, CH, 'hinge', bev=.003); m = normal(N, a + 11, mz(a)); it.stud(N(a + 11, mz(a)) + m * .0095, m, .0058, .0038, 7, 'metal', CH, True, ramp=BRAND)
    c = N(0, mz(0), .0085); cord(it, [c + U * z for z in (-.036 * f, -.034 * f, .034 * f, .036 * f)], lambda u: .0085 * f, None, CH, 'pin', n=8, role='metal')
    # behind: a staple, and a ring that lies on the yoke
    c = N(180, mz(180), .004); cord(it, [c + X * (.0165 * f * math.cos(q)) + Y_ * (.027 * math.sin(q)) - U * .004 for q in [math.pi * i / 6 for i in range(7)]], .0080, None, CH, 'staple', n=6, role='metal')
    rz = Z(b, 1.352, 1.342) + .027 * f; hi = c - U * .004 + Y_ * .017; R = .0300 * f; rz = hi.z - R; ring = [Vector((R * math.sin(q), 0, rz + R * math.cos(q))) for q in [math.tau * i / 16 for i in range(16)]]
    for p in ring: s_ = soft((p.z - rz - .010) / .03); p.y = max(H(180, p.z, .0270).y, mix(hi.y, H(180, p.z, .0270).y, 1 - s_))
    cord(it, ring, .0088 * f, None, CH, 'ring', n=8, loop=True, role='metal', up=lambda p: Y_)

def shoulders(it, b, f):
    """One large plate. Its lower edge is scooped between two hooks that turn down over the arm."""
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (h + (e - h) * t + o * r); r0 = (.090, .085)[b.k]
    P = [*Z(b, [(.108, 1.486), (.128, 1.490), (.158, 1.482)], [(.090, 1.424), (.106, 1.428), (.132, 1.420)]), (h.x + .032 * f, h.z + .094 * f), (h.x + .070 * f, h.z + .068 * f)] + [(p.x, p.z) for p in (q(.16, r0 * 1.10), q(.40, r0 * 1.06), q(.62, r0 * 1.04), q(.80, r0 * 1.04))]
    G = Sweep(P, ((0, .084), (.25, .096), (.5, .094), (1, .086)), ((0, .040 * f), (.12, .054 * f), (.30, .078 * f), (.5, .096 * f), (1, .092 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .3)))
    A_ = {'LeftArm': 1}; plate(it, G, -50, 50, .12, .40, cols=(.3, .5, .7), rows=(.25, .6), off=lambda s, t: -.060 + .036 * soft(t / .3), rim='', edges='', bind={'LeftShoulder': 1}, role='wrap', ramp=MAIL, name='pad', smooth=60)
    hk = .82; bot = line((0, .50), (.10, .59), (.17, .69), (.235, hk), (.29, .72), (.38, .665), (.5, .65), (.62, .665), (.71, .72), (.765, hk), (.83, .69), (.90, .59), (1, .50)); C = (.055, .11, .17, .205, .235, .262, .30, .38, .5, .62, .70, .738, .765, .795, .83, .89, .945)
    hook = lambda s: max(0, 1 - min(abs(s - .235), abs(s - .765)) / .09)
    plate(it, G, line((0, -44), (.16, -60), (.5, -92), (1, -92)), line((0, 44), (.16, 60), (.5, 92), (1, 92)), 0., bot, cols=C, rows=(.10, .28, .48, .66, .82, .92), off=lambda s, t: .004 + .012 * (1 - soft(t / .13)) + .006 * soft((t - .55) / .45) - .010 * hook(s) * soft((t - .8) / .2), bevel='tblr', edges='tblr', bind=A_, name='pauldron', th=.007, lip=.025, relief=lambda s, t: .006 * max(0, 1 - abs(s - .5) / .06) * soft((t - .15) / .2) * (1 - soft((t - .85) / .15)), keep=True, **PL)

def hands(b):
    it = new(b, 'Shackle Gauntlets', 'hands'); glove(it, b, BOOT); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .015), (.05, .014), (.10, .012), (.15, .011), (L - .02, .0095))); V.keel = lambda a, h: .006 * max(0, 1 - abs((a + 180) % 360 - 180) / 22)
    # the elbow edge is scooped from a point outside to the inner side
    tp = lambda s: (lambda u: -.022 + .066 * soft(u / .62) ** .75 - .010 * soft((u - .62) / .38))(abs(2 * s - 1)); C = (.06, .14, .22, .30, .38, .445, .5, .555, .62, .70, .78, .86, .94)
    plate(it, V, -180, 180, tp, L - .030, cols=C, rows=(.14, .28, .55), off=lambda s, t: .013 * (1 - soft(t / .32)) * (.4 + .6 * math.cos(math.pi * (s - .5))) + .001, bevel='t', edges='t', bind=B, name='cuff', lip=.03, **PL)
    sz0, sz1 = L - .056 * f, L - .004; SC = SP(16); plate(it, V, 0, 360, sz0, sz1, cols=SC, rows=(.5,), off=lambda s, t: .0110 + .004 * t, bevel='tb', edges='tb', bind=B, name='shackle', th=.010, inside=False, lip=.016, smooth=34)
    zm = (sz0 + sz1) / 2; brand(it, V, 66, zm, .0165 * f, B, .0150, dn=1)
    # the ring lies flat on the back of the cuff, its pin beside it
    at = local(V, 0, zm, 1); cord(it, [at(.0195 * f * math.cos(q), .0165 * f * math.sin(q), .0195) for q in [math.tau * i / 14 for i in range(14)]], .0058, None, B, 'ring', n=6, loop=True, role='metal', both=True, up=lambda p: p - at(0, 0, -.03)); cord(it, [at(-.0195 * f, z, .0195) for z in (-.019 * f, -.017 * f, .017 * f, .019 * f)], .0060, None, B, 'pin', n=7, role='metal', both=True)
    p, x, n, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, n, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); M.keel = crease(16, .0035); cc = (.13, .27, .42, .5, .58, .73, .87)
    for i, (h0, h1, o) in enumerate(((.60, .93, .0010), (.40, .70, .0045), (-.10, .50, .0080))):      # two knuckle plates under a split hand plate, each edge scooped between points
        plate(it, M, -64, 108, h0 * hl, (lambda s, h1=h1: hl * (h1 + (.030 if h1 > .55 else .055) * (1 - 2 * math.sin(math.pi * 2 * clamp(s * 1.0)) ** 2) * (1 if h1 > .55 else 1))), cols=cc, rows=(.5,), off=lambda s, t, o=o: o + .002 * t, bevel='blr', edges='blr', bind=HB_, name='hand_plate', lip=.010, th=.0045, **{**PL, 'bw': .004, 'bd': .0022})
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .95 * hl, .0050, lambda u: (u - hh).dot(n) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(n) > .008})
    V.tuck(it, 'glove', .0, L - .004, .005); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .236, .154, .198, 2.4), (.66, .234, .153, .197, 2.4), (.74, .227, .150, .194, 2.4), (.83, .211, .143, .186, 2.4), (.91, .188, .134, .170, 2.4), (.97, .160, .126, .145, 2.3), (1.02, .144, .121, .120, 2.3), (1.06, .136, .117, .110, 2.2)]
    else: r = [(.60, .233, .145, .190, 2.3), (.69, .231, .144, .189, 2.3), (.77, .225, .140, .186, 2.3), (.86, .208, .130, .176, 2.3), (.95, .180, .116, .158, 2.3), (1.01, .146, .108, .122, 2.3), (1.06, .125, .107, .095, 2.2), (1.10, .115, .104, .083, 2.15)]
    return Hull(r)

def legs(b):
    it = new(b, 'Hooked Leg Armor', 'legs'); trousers(it, low=-.004, ramp=MAIL); H = hip_hull(b); f = (1., .97)[b.k]; belt, bb = Z(b, 1.052, 1.098), Z(b, 1.000, 1.046); BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    plate(it, H, 0, 180, belt, bb - .010, cols=SP(8), rows=(.5,), off=-.012, bevel='t', edges='t', bind=BT, center=True, name='belt', lip=.012, **PL)
    k = dict(role='wrap', ramp=MAIL, rim='', name='mail', edges='br', lip=.012, off=-.016); k['bind'] = lambda v: (lambda w: {'LeftUpLeg': w, 'RightUpLeg': 1 - w})(clamp(.5 + v.x / .16)); plate(it, H, -1.5, 27, bb + .004, Z(b, .700, .728), cols=(.06, .5), rows=(.2, .45, .72), **k)
    k['bind'] = lambda v: (lambda w: {'LeftUpLeg' if v.x > 0 else 'RightUpLeg': w, 'Hips': 1 - w})(max(.02, .4 * clamp((bb - .05 - v.z) / .20))); plate(it, H, 181, 152, bb - .05, Z(b, .715, .742), cols=(.5,), rows=(.25, .5, .75), **{**k, 'off': lambda s, t: -.022 - .010 * t})
    r1, r2, lp = Z(b, (.872, .762, .655), (.905, .792, .680)); TL = dict(edges='lrb', bevel='lrb', lip=.03, **PL)
    # long panels in front: straight inside, the lower edge scooped to a point at the inner corner
    plate(it, H, line((0, 14), (1, 17)), line((0, 48), (1, 58)), bb, lambda s: jaw(s, lp, lp + .062, -.0) + .020 * math.sin(math.pi * s), cols=(.12, .3, .5, .7, .88), rows=(.2, .4, .6, .8), off=lambda s, t: -.004 - .022 * (1 - soft(t / .30)), bind=TH, name='panel', **TL)
    plate(it, H, 112, line((0, 143), (1, 151)), bb - .08, lambda s: jaw(1 - s, lp + .012, lp + .070, 0) + .020 * math.sin(math.pi * s), cols=(.14, .32, .5, .7, .88), rows=(.25, .5, .75), off=lambda s, t: -.006 - .030 * (1 - soft(t / .42)), bind=TH, name='panel', **TL)
    # two rows a side, each lower edge scooped between a front and a rear point
    sc = lambda s, z, k_: z + k_ * math.sin(math.pi * s) ** .85 + .012 * s; C = (.07, .17, .30, .43, .57, .70, .83, .93)
    plate(it, H, 33, 127, r1 + .050, lambda s: sc(s, r2 - .006, .042), cols=C, rows=(.35, .7), off=lambda s, t: .0045 - .030 * (1 - soft(t / .40)) + .008 * t ** 2, bind={'LeftUpLeg': .85, 'Hips': .15}, name='tasset', **TL)
    plate(it, H, 27, 146, bb + .010, lambda s: sc(s, r1 - .006, .042), cols=C, rows=(.25, .5, .78), off=lambda s, t: -.004 + .026 * soft(t / .50) + .008 * t ** 2, bind={'LeftUpLeg': .50, 'Hips': .50}, name='tasset', **TL)
    # the middle: a point in front, and behind it a pointed plate over a long tail with the brand
    R = hip_hull(b); R.keel = lambda a, h: (.010 * max(0, 1 - abs(a) / 12) + .012 * max(0, 1 - abs(180 - a) / 11)) * clamp((bb - h) / .04)
    plate(it, R, 0, 36, bb + .010, lambda s: jaw(s, r1 - .004, r1 + .088, .008), cols=(.12, .3, .5, .7, .87), rows=(.25, .5, .78), off=lambda s, t: .000 + .030 * soft(t / .45), bind=HP, center=True, name='middle', **{**TL, 'edges': 'rb', 'bevel': 'rb'})
    tz = Z(b, .672, .702); plate(it, R, 180, line((0, 150), (1, 153)), r1 + .050, lambda s: jaw(s, tz, tz + .062, .006), cols=(.14, .34, .56, .78), rows=(.25, .5, .75), off=lambda s, t: .002 + .016 * t, bind=HP, center=True, name='tail', **{**TL, 'edges': 'rb', 'bevel': 'rb'})
    plate(it, R, 180, 131, bb + .010, lambda s: jaw(s, r1 - .006, r1 + .082, .008), cols=(.12, .3, .5, .7, .87), rows=(.25, .5, .78), off=lambda s, t: .001 + .033 * soft(t / .45), bind=HP, center=True, name='rear', **{**TL, 'edges': 'rb', 'bevel': 'rb'})
    brand(it, R, 180, Z(b, .772, .806), .027 * f, HP, .0125, both=False)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.84, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.78, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.74, wide=1.5, bind=HP); it.shin.tuck(it, 'trousers', .030, .60, .019); it.kneecap.tuck(it, 'trousers', -.09, .06, .012); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .013), (-.08, .014), (-.03, .017), (.0, .019), (.04, .020)), O); K.keel = crease(20, .010); kt, kb, ks, hk = Z(b, .626, .638), Z(b, .492, .504), Z(b, .546, .558), Z(b, .458, .470)
    L = (ank - J).length; G = Limb(b, ('LeftLeg',), J, dn, FR, ((.02, .013), (.09, .012), (.15, .011), (.22, .010), (.29, .010), (L - .085, .012)), O, half=.024); G.keel = crease(18, .009); hs = hz; it.shin, it.kneecap = G, K
    # smooth ridged shin, open edge behind, scooped over the instep
    bt = hs(Z(b, .150, .148)); C = (.08, .17, .26, .36, .44, .5, .56, .64, .74, .83, .92)
    plate(it, G, -180, 180, hs(Z(b, .452, .464)), lambda s: bt - .020 * soft(1 - abs(s - .5) / .14) - .004, cols=C, rows=(.12, .35, .62, .85), off=lambda s, t: -.004 + .006 * soft(t / .2) + .007 * soft((t - .82) / .18), bevel='b', edges='b', bind=KN, name='greave', lip=.03, **PL)
    # the pointed shield belongs to the shin; the hooked cap lies over it and stays with the thigh
    pt, sd = hs(Z(b, .352, .364)), hs(Z(b, .420, .432)); u_ = lambda s: abs(2 * s - 1); SC = (.10, .22, .34, .43, .5, .57, .66, .78, .90)
    plate(it, G, line((0, -66), (.55, -58), (1, -72)), line((0, 66), (.55, 58), (1, 72)), hs(Z(b, .538, .550)), lambda s: jaw(u_(s), pt, sd, 0) - .020 * math.sin(math.pi * u_(s)), cols=SC, rows=(.35, .68), off=lambda s, t: .0085 + .012 * t ** 1.5, bevel='lrb', edges='lrb', bind=KN, name='shield', lip=.02, **PL)
    top = lambda s: hz(mix(kt, ks, u_(s) ** 1.25)); w_ = .76; hkp = lambda s: soft(1 - abs(u_(s) - w_) / .30)
    bot = lambda s: hz(line((0, kb), (.20, kb + .012), (.40, kb + .018), (.56, kb + .004), (w_, hk), (.90, kb - .002), (1, kb + .024))(u_(s))); KC = tuple(sorted([.5] + [.5 + g * q / 2 for q in (.12, .28, .44, .58, .67, w_, .84, .92) for g in (-1, 1)]))
    inn = lambda s: soft((.36 - s) / .26); bot0 = bot; bot = lambda s: mix(bot0(s), hz(line((0, kb + .024), (.14, kb + .002), (.26, kb - .004), (.44, kb + .017), (.5, kb))(clamp(s))), soft((.47 - s) / .05))      # the inner side is flat with a short hook, so the caps pass each other
    plate(it, K, line((0, -62), (.5, -78), (1, -80)), line((0, 72), (.5, 100), (1, 104)), top, bot, cols=KC, rows=(.22, .48, .74, .90), off=lambda s, t: .012 + .019 * math.sin(math.pi * clamp(t * .8 + .1)) + .012 * hkp(s) * soft((t - .45) / .3) - .010 * hkp(s) * soft((t - .82) / .18) - .021 * inn(s), bevel='tblr', edges='tblr', bind=TH, name='knee', lip=.018, th=.0065, inside=True, **PL)
    plate(it, K, 84, 276, hz(ks - .002), hz(ks - .030), cols=SP(6), rows=(), off=.006, edges='tb', lip=.006, bind=TH, role='wrap', ramp=BOOT, name='strap', smooth=60, rim='')
    brand(it, G, 0, hs(Z(b, .232, .230)), .0215 * f, KN, .0085, dn=1)

def feet(b):
    it = new(b, 'Heavy Boots', 'feet'); f = (1., .94)[b.k]; ank, J = b.J['LeftFoot'], b.J['LeftLeg']; FT, TO = {'LeftFoot': 1}, {'LeftToeBase': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, BOOT, SOLE, top, finish=True, snug=.004, grow=.0115, nose=True); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .078 * f; kd = line((d0 + .09, .004), (d0 + .15, .008), (d1 - .03, .008), (d1 + .012, .004))
    def arch(a, d, o=0.): p = arch0(a, d, o + .0085); p.z = max(p.z, .0172) + 2.0 * kd(d) * max(0, 1 - abs(a) / 40); return p
    C = (.08, .18, .29, .40, .5, .60, .71, .82, .92); u_ = lambda s: abs(2 * s - 1)
    # two foot plates, each scooped between a point on the instep and one at each side
    for i, (x0, x1) in enumerate(((toe - .055 * f, toe + .022 * f), (d0 + .088 * f, toe - .036 * f))):
        plate(it, arch, -112, 112, x0, lambda s, x1=x1: x1 - .024 * f * math.sin(math.pi * u_(s)) ** .8 - .004 * u_(s), cols=C, rows=(.35, .7), off=lambda s, t, i=i: (.0015 + .0045 * i + .004 * t) * (1 - soft((u_(s) - .66) / .3)) - .003 * soft((u_(s) - .8) / .2), bevel='b', edges='b', bind=FT, name='foot_plate', lip=.018, inside=True, **PL)
    plate(it, arch, -100, 100, lambda s: toe + .004 + .020 * f * math.sin(math.pi * u_(s)) ** .8, d1 + .004, cols=C, rows=(.4, .7, .9), off=lambda s, t: .0012, bevel='t', edges='t', bind=TO, name='toe_plate', lip=.012, inside=False, **PL)
    zh = Z(b, .112, .108); plate(it, Q, line((0, 40), (1, 22)), line((0, 320), (1, 338)), lambda s: hq(zh - .022 * math.sin(math.pi * u_(s)) ** .8), hq(.014), cols=C, rows=(.35, .7), off=.0075, bevel='tlr', edges='tlr', bind=FT, name='heel', lip=.014, **PL)
    for p in it.parts:
        if p['name'] == 'sole': p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['name'] != 'quarter': continue
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .108) / (top - .118)); p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
    return it

def head(b):
    it = new(b, 'Hooked Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; HD = {'Head': 1}; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.738, 1.698); rx, rf, cy = M.rx, M.ry, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .030
    dome = [(z0 + (ap - z0) * u, q, q * 1.03, q * 1.04, 2.2 - .2 * u) for u in (0., .25, .47, .66, .82, .93) for q in [math.sqrt(1 - u * u)]]
    r = sorted([(chin, .84, .92, .90, 2.2), (chin + .04, .93, 1.0, .98, 2.2), (eye - .02, .99, 1.04, 1.03, 2.2), (ap, .001, .001, .001, 2.)] + dome); H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in r], fr); H.keel = lambda a, h: (.012 * max(0, 1 - abs(a) / 13) + .012 * max(0, 1 - abs(180 - a) / 12)) * clamp((ap - h) / .04)
    sl = eye + .011; C = (.045, .10, .18, .28, .39, .50, .61, .72, .82, .90, .955); nb = chin + Z(b, .052, .032)
    plate(it, H, 0, 180, ap, lambda s: mix(sl, nb + .02, soft((s - .38) / .12)), cols=C, rows=(.07, .15, .25, .38, .54, .72, .87), off=0., bevel='', edges='', bind=HD, center=True, name='skull', smooth=32, rim='')
    # brow plate, scooped up between a point over the nose and the temples
    plate(it, H, 0, 80, lambda s: sl + (.062 - .034 * math.sin(math.pi * s) ** .8 - .018 * s) * f, lambda s: sl - .002 - .008 * (1 - soft(s / .3)), cols=(.12, .28, .48, .70, .88), rows=(.5,), off=.0065, bevel='tbr', edges='tbr', bind=HD, center=True, name='brow', lip=.010, **PL); brand(it, H, 0, sl + .034 * f, .0135 * f, HD, .0085, both=False)
    FS = visor(H, eye - .045); dk = lambda a, h, o=0.: FS(a / 100, h, o - .0105).lerp(H(a * .84, h, o - .001), soft((h - sl + .030 * f) / (.022 * f))); plate(it, dk, 0, 98, sl + .010, chin + .004, cols=(.2, .45, .72, .89), rows=(.10, .25, .6), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=('#060607', '#0b0c0e', '#121317', '#1b1d22'), smooth=50)
    face(it, H, sl - .017 * f, chin - .020 * f, f, HD)
    # flared neck guard
    plate(it, H, 180, 84, nb + .070, lambda s: nb - (.012, .002)[b.k] + .012 * s - .010 * math.sin(math.pi * s), cols=(.10, .25, .42, .58, .74, .88), rows=(.3, .55, .8), off=lambda s, t: .0085 + .028 * f * soft((t - .25) / .75) ** 1.2, bevel='tbr', edges='tbr', bind=HD, center=True, name='neck_guard', lip=.03, **PL)
    # two hooks: from the temples back along the skull, lifting only at the tip
    tz = Z(b, 1.728, 1.684); P = [H(34, eye + .036, -.003), H(52, eye + .041, .003), H(74, eye + .053, .008), H(96, eye + .068, .013), H(114, eye + .086, .020), H(128, eye + .108, .029)]; q = P[-1]; P.append(Vector((q.x - .004, q.y + .008, tz))); P = catmull(P, 3); cord(it, P, lambda u: .0255 * f * (1 - u ** 1.6) * (.30 + .70 * soft(u / .34)) + .0014, None, HD, 'hook', n=8, role='metal', both=True, flat=.44, up=lambda p: Vector((p.x, p.y - cy, .3 * (p.z - eye))))
    aventail(it, b, H, chin, f); return it

def catmull(P, m):
    Q = [P[0]]
    for i in range(len(P) - 1):
        a, b_, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for j in range(1, m + 1): t = j / m; Q.append(((b_ * 2) + (c - a) * t + (a * 2 - b_ * 5 + c * 4 - d) * t * t + (b_ * 3 - a - c * 3 + d) * t ** 3) * .5)
    return Q
def disc_(it, c, n, r, bind):
    x = n.cross(U).normalized(); y = n.cross(x); m = 10; v = [c + (x * math.cos(q) + y * math.sin(q)) * r * k + n * o for k, o in ((1.05, -.006), (1., .004), (.80, .0075)) for q in [math.tau * i / m for i in range(m)]] + [c + n * .0085]
    it.put(v, [[k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i] for k in (0, 1) for i in range(m)] + [[2 * m + i, 2 * m + (i + 1) % m, 3 * m] for i in range(m)], 'metal', bind, lambda p: p - c + n * .02, True, closed=False, name='boss', smooth=34)

KS = .70      # where the face plate turns back toward the ears
def visor(H, z0):
    """The face plate: two long faces that meet in a sharp line in front, then a cheek that runs back onto the helmet."""
    C, K = H(0, z0, .030), H(46, z0, .012); cy = H(180, z0).y * .3
    def S(s, z, o=0.):
        E = H(86, z or z0, .0060); u = abs(s); a, b, t = (C, K, u / KS) if u <= KS else (K, E, (u - KS) / (1 - KS)); p = a.lerp(b, t); d = b - a; n = Vector((-d.y, d.x, 0)).normalized(); n = n if n.dot(Vector((p.x, p.y - cy, 0))) > 0 else -n; tuck = .020 * soft((z0 - z) / .09) * (1 - u) if z else 0.; p = p + n * o; return Vector((math.copysign(p.x, s) if abs(s) > 1e-6 else 0., p.y + tuck, z))
    return S
def face(it, H, zt, zb, f, B):
    """Long and pointed below, its lower edge scooped from the point to the cheeks, with three narrow upright slots a side cut right through."""
    S = visor(H, zt - .03); low = lambda s: zb + .062 * f * abs(s) ** .8 - .006 * math.sin(math.pi * abs(s)); top = lambda s: zt - .010 * f * max(0, 1 - abs(s) / .5) + (.030 if abs(s) > .80 else 0.); sl = (.17, .33, .49); hw = .026
    xs = sorted({round(g * q, 4) for c in sl for q in (c - hw, c + hw) for g in (-1, 1)} | {0., KS, -KS, .80, -.80, .815, -.815, 1., -1.}); slot = lambda i, j: i == 1 and any(abs(abs((xs[j] + xs[j + 1]) / 2) - c) < hw * .5 for c in sl)
    sb = lambda s: mix(low(s), zt, .20); P = lambda i, j, o: S(xs[j], (top(xs[j]), zt - .018 * f, sb(xs[j]), low(xs[j]))[i], o); m = len(xs); v = [P(i, j, o) for o in (0., -.0060) for i in range(4) for j in range(m)]; I = lambda o, i, j: o * 4 * m + i * m + j; F = []; T = []; ref = []; ax = lambda j: S((xs[j] + xs[j + 1]) / 2, zt - .03, .01) - S((xs[j] + xs[j + 1]) / 2, zt - .03)
    solid = {(i, j) for i in range(3) for j in range(m - 1) if not slot(i, j)}
    for i, j in solid:
        F.append([I(0, i, j), I(0, i + 1, j), I(0, i + 1, j + 1), I(0, i, j + 1)]); T.append(0.); ref.append(ax(j))
        for (di, dj), (a, c), r in (((-1, 0), ((i, j), (i, j + 1)), U), ((1, 0), ((i + 1, j), (i + 1, j + 1)), -U), ((0, -1), ((i, j), (i + 1, j)), -X), ((0, 1), ((i, j + 1), (i + 1, j + 1)), X)):
            if (i + di, j + dj) not in solid: F.append([I(0, *a), I(0, *c), I(1, *c), I(1, *a)]); T.append(.16 if not slot(i + di, j + dj) or not 0 <= j + dj < m - 1 else -.25) if 0 <= j + dj < m - 1 else T.append(.16); ref.append(r if 0 <= j + dj < m - 1 else Vector((0, 1, 0)))
    G = [q if (v[q[1]] - v[q[0]]).cross(v[q[2]] - v[q[0]]).dot(r) > 0 else q[::-1] for q, r in zip(F, ref)]; it.put(v, G, 'metal', B, None, False, tone=T, closed=False, name='face', smooth=24)

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .060, Z(b, 1.452, 1.398); wn = (.088, .076)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.108, .098)[b.k], 2.1), (chin, wn, .074 * f, (.106, .096)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0125), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['cinderbrand'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
