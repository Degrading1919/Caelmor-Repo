# Skirl: light, narrow armor with horn fins swept back, as if standing in a high wind. Reference: benchmarks/references/Plate/06 Skirl.png, build brief: benchmarks/briefs/plate/06_SKIRL.md.
# What makes it its own: thin pale blades that lean back from crown, shoulders, elbows and shins, flutes that fan up the chest, slotted hips cut away in front, and a split tail.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import shoe
from fur import local
from plate import Hull, Sweep, Limb, crease, under, gore, plate, curve, line, soft, clamp, mix, seat
from slab import slim, nape
STORM = ('#27323f', '#43546a', '#5f738c', '#9fb0c2'); HORN = ('#6d614e', '#a3967c', '#cdc1a5', '#ebe3cf'); CLOTH = ('#1b2533', '#2b3a50', '#3a4d69', '#5a708d'); MAIL = ('#16191e', '#23282f', '#333a43', '#4e5762'); DARK = ('#0a0d11', '#10151b', '#171e26', '#222b35'); SOLE = ('#26303d', '#3a4859', '#4d5e73', '#6d8097')
new = lambda b, n, slot: Worn(b, 'x', 'Skirl ' + n, slot, 'steel', 9000, metal=STORM); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN, HD = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}, {'Head': 1}
X, Y_ = Vector((1, 0, 0)), Vector((0, 1, 0)); SP = lambda n: tuple(i / n for i in range(1, n))
R1 = dict(rw=.0105, rise=.0036, bev=.0040, smooth=40); R2 = dict(rw=.0075, rise=.0028, bev=.0034, smooth=40); R3 = dict(rw=.0050, rise=.0020, bev=.0024, smooth=40)

def fin(it, R, E, th, bind, both=True, thin=.0013, name='fin', ramp=HORN):
    """A flat horn blade between a root line R and an outer edge E: thick at the root, thin at the edge, sharp at both ends."""
    n = len(R); v = []; N = []
    for i in range(n): t = R[min(n - 1, i + 1)] - R[max(0, i - 1)]; d = E[i] - R[i]; N.append(t.cross(d).normalized() if d.length > .002 else None)
    good = [i for i in range(n) if N[i]]; N = [N[min(good, key=lambda g: abs(g - i))] for i in range(n)]
    for i in range(1, n): N[i] = N[i] if N[i].dot(N[i - 1]) > 0 else -N[i]
    for i in range(n):
        h = th / 2 * (.30 + .70 * math.sin(math.pi * clamp(i / (n - 1), .04, .96)) ** .6); w = N[i]; a, e = R[i], E[i]; m = a.lerp(e, .55)
        v += [a + w * h, m + w * h * .85, e + w * thin, e - w * thin, m - w * h * .85, a - w * h]
    F = [[i * 6 + j, i * 6 + (j + 1) % 6, (i + 1) * 6 + (j + 1) % 6, (i + 1) * 6 + j] for i in range(n - 1) for j in range(6)] + [[5, 4, 3, 2, 1, 0], [(n - 1) * 6 + j for j in range(6)]]
    way = sum((v[k * 6 + 2] - v[k * 6]).cross(v[k * 6 + 6] - v[k * 6]).dot(N[k]) for k in range(n - 1)) > 0
    it.put(v, F if way else [q[::-1] for q in F], 'metal', bind, None, both, ramp=ramp, tone=.04, closed=False, name=name, smooth=34)

def blunt(R, E, T, r=.006, bow=None, n=3, late=.8):
    """Run a blade on from its last row to the point T and close it with a round end of radius r."""
    a, e = R[-1], E[-1]; w0 = (e - a).length; m = a.lerp(e, .5); B = bow or m.lerp(T, .5); s = (e - a).normalized(); dr = (T - B).normalized(); s1 = (s - dr * s.dot(dr)).normalized(); g = 1 - r / (T - m).length
    for i in range(1, n + 1): q = g * i / n; c = m * (1 - q) ** 2 + B * 2 * q * (1 - q) + T * q * q; w = mix(w0, 2 * r, (i / n) ** late) / 2; u = s.lerp(s1, i / n).normalized(); R.append(c - u * w); E.append(c + u * w)
    c = R[-1].lerp(E[-1], .5)
    for p in (40, 72): x = math.radians(p); R.append(c - s1 * r * math.cos(x) + dr * r * math.sin(x)); E.append(c + s1 * r * math.cos(x) + dr * r * math.sin(x))

def rib(it, S, path, w, high, bind, both=True, n=9, ramp=None, name='flute', off=0., flat=0., dn=1):
    """A slim sharp rib along a path of (angle, height), running out at both ends. flat: share of the width that stays level, for a border."""
    T = [i / (len(path) - 1) for i in range(len(path))]; A_, H_ = (curve(*[(t, p[k]) for t, p in zip(T, path)]) for k in (0, 1)); U_ = (-1, -flat, flat, 1) if flat else (-1, 0, 1); m = len(U_); v = []; c = []
    for i in range(n + 1):
        t = i / n; at = local(S, A_(t), H_(t), dn); o = at(0, 0, 0); ex, ey = (at(1e-3, 0, 0) - o) * 1e3, (at(0, 1e-3, 0) - o) * 1e3; e = .5 / n; d = S(A_(min(1, t + e)), H_(min(1, t + e))) - S(A_(max(0, t - e)), H_(max(0, t - e))); x, y = d.dot(ex), d.dot(ey); L = math.hypot(x, y) or 1; x, y = x / L, y / L; c.append(at(0, 0, -.05))
        for u in U_: v.append(at(-y * w(t) * u, x * w(t) * u, off + (high * min(1., w(t) / .003) if abs(u) < 1 else -.0012)))
    g = n // 2 * m; way = (v[g + 1] - v[g]).cross(v[g + m] - v[g]).dot(v[g] - c[n // 2]) > 0; F = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(n) for j in range(m - 1)]
    it.put(v, F if way else [q[::-1] for q in F], 'metal', bind, None, both, tone=.10, closed=False, name=name, smooth=30, **(dict(ramp=ramp) if ramp else {}))
    for p in it.parts:
        if p['name'] == name: p['ghost'] = True

def slot(it, S, a, h, l, w, tilt, bind, both=True, dn=1, off=0., m=12):
    """A narrow slot: a raised lip round a dark, sunken lens."""
    at = local(S, a, h, dn); q0 = math.radians(tilt); co, si = math.cos(q0), math.sin(q0)
    def ring_(g, z): return [at(x * co - y * si, x * si + y * co, off + z) for i in range(m) for q in [math.tau * i / m] for x, y in [((l + g) * math.copysign(abs(math.cos(q)) ** 1.2, math.cos(q)), (w + g) * math.sin(q))]]
    I = lambda k, i: k * m + i % m; c = at(0, 0, -.05)
    it.put(ring_(.0050, -.0012) + ring_(.0026, .0026) + ring_(0., .0010), [[I(k, i), I(k, i + 1), I(k + 1, i + 1), I(k + 1, i)] for k in (0, 1) for i in range(m)], 'metal', bind, lambda p: p - c, both, tone=.06, closed=False, name='slot_lip', smooth=40)
    it.put(ring_(.0004, .0012), [list(range(m))], 'dark', bind, lambda p: p - c, both, ramp=DARK, closed=False, name='slot', smooth=40)
    for p in it.parts:
        if p['name'] in ('slot', 'slot_lip'): p['ghost'] = True

def chest_hull(b):
    if b.k == 0: r = [(1.02, .134, .118, .114, 2.1), (1.08, .128, .118, .109, 2.1), (1.14, .136, .129, .124, 2.1), (1.22, .164, .150, .161, 2.2), (1.30, .188, .158, .188, 2.3), (1.36, .188, .138, .190, 2.4), (1.40, .179, .104, .181, 2.4), (1.435, .152, .078, .165, 2.3), (1.465, .118, .065, .143, 2.2), (1.49, .100, .062, .128, 2.1)]
    else: r = [(1.06, .121, .102, .090, 2.1), (1.10, .113, .104, .080, 2.1), (1.15, .121, .117, .090, 2.1), (1.20, .142, .138, .116, 2.2), (1.250, .156, .147, .137, 2.3), (1.29, .160, .132, .141, 2.4), (1.335, .153, .093, .133, 2.4), (1.37, .131, .067, .121, 2.3), (1.40, .103, .064, .107, 2.2), (1.425, .088, .066, .098, 2.1)]
    H = Hull(r); hi = Z(b, 1.40, 1.335); H.keel = lambda a, h: .007 * max(0., 1 - abs((a + 180) % 360 - 180) / 15) * soft((hi - h) / .07); return H

def torso(b):
    it = new(b, 'Finned Plate', 'torso'); shirt(it, ramp=MAIL, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, hem = Z(b, 1.462, 1.396), Z(b, 1.050, 1.094); low, m0 = Z(b, 1.094, 1.128), Z(b, 1.172, 1.186)
    SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - m0) / (.10 * f)))      # one long plate that gives a little in the waist, like the shirt beneath it
    side = curve((0, 81), (.16, 69), (.36, 67), (.54, 74), (.72, 85), (.86, 90), (1, 90)); sideb = curve((0, 84), (.16, 74), (.36, 69), (.54, 75), (.72, 86), (.86, 90.5), (1, 90.5)); nk = lambda s: top - .058 * f * (1 - soft(s / .80)); C = (.10, .20, .32, .45, .58, .72, .86); Rw = (.10, .20, .31, .42, .53, .64, .75, .87)
    hm = lambda s: low - .040 * f * (1 - s) ** 2.2 + .006 * s
    plate(it, H, 0, side, nk, hm, cols=C, rows=Rw, off=lambda s, t: .0085 + .003 * soft((t - .88) / .12), rim='br', edges='br', bind=SB, center=True, name='breast', lip=.03, th=.007, **R1)
    plate(it, H, 180, lambda t: 180 - sideb(t), top - .006, lambda s: low - .012 * f * (1 - s) ** 2, cols=C, rows=Rw, off=lambda s, t: .0085 + .003 * soft((t - .88) / .12), rim='br', edges='br', bind=SB, center=True, name='back_plate', lip=.03, th=.007, **R1)
    # three even ribs fan up from above the bend of the waist, in front and, longer, behind
    S9 = lambda a, h, o=0.: H(a, h, o + .0090); w_ = lambda k: (lambda t: k * math.sin(math.pi * clamp(t, .02, .98)) ** .55); z0 = m0 + .040 * f
    for c, zt, a1, a2 in ((0, top - .100 * f, 5.5, 27), (180, top - .055 * f, 6, 29)):
        rib(it, S9, [(c, z0 - .012 * f), (c, mix(z0, zt, .5)), (c, zt)], w_(.0100), .0072, SB, both=False, n=8, name='flute' if not c else 'spine')
        sg = 1 if not c else -1; rib(it, S9, [(c + sg * mix(a1, a2, q), mix(z0, zt - .006, q)) for q in (0, .25, .5, .75, 1.)], w_(.0100), .0068, SB, n=8)
    # a dark band follows the point of the plate
    wt = low + .012; BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12)); WH = Hull([(z, w_, q, r, 2.1) for z, w_, q, r in (Z(b, ((.96, .168, .139, .152), (1.02, .143, .132, .124), (1.06, .134, .127, .114), (1.12, .137, .129, .121)), ((1.00, .148, .120, .128), (1.05, .128, .115, .096), (1.09, .118, .110, .083), (1.15, .122, .116, .089))))])
    plate(it, WH, 0, 180, wt, lambda s: low - (.062 + .034 * (1 - soft(s / .30))) * f, cols=(.05, .11, .18, .27, .38, .5, .62, .74, .87), rows=(.35, .7), off=lambda s, t: -.006 + .010 * soft(t / .5) + .006 * t, rim='b', edges='b', bind=BT, center=True, name='belt', ramp=CLOTH, lip=.016, th=.006, **R2)
    collar(it, b, H, f, top); shoulders(it, b, f)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=.70, wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 20 or a > 138), bind=SB, share=.88); slim(it, b, 'shirt'); gore(it, b, H, SB, MAIL, m0 - .04, off=lambda s, t: -.022 + .017 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.010); return it

def collar(it, b, H, f, top):
    """High and narrow, two thin layers, each with a dip in front."""
    if b.k == 0: r = [(1.40, .134, .112, .152, 2.05), (1.47, .108, .095, .133, 2.05), (1.535, .104, .098, .132, 2.05)]
    else: r = [(1.34, .121, .104, .126, 2.05), (1.405, .097, .089, .107, 2.05), (1.47, .093, .091, .104, 2.05)]
    N = Hull(r); t = Z(b, 1.520, 1.458); dip = lambda s, d, w: d * f * (1 - soft(s / w))
    plate(it, H, 0, 180, curve((0, top - .004), (.3, top + .016), (1, top + .022)), curve((0, top - .110 * f), (.12, top - .084 * f), (.40, top - .062 * f), (.7, top - .056 * f), (1, top - .044 * f)), cols=(.08, .16, .28, .42, .56, .70, .85), rows=(.5,), off=lambda s, t: .0095 + .003 * t + .003 * soft((s - .5) / .2), rim='b', edges='b', bind=CH, center=True, name='gorget', th=.005, **R2)
    plate(it, N, 0, 180, lambda s: t - dip(s, .034, .36), lambda s: mix(t - .085 * f, top + .019, soft((s - .35) / .25)), cols=SP(9), rows=(.3, .62), off=.001, rim='t', edges='tb', bind=CH, center=True, name='collar', th=.006, lip=.02, **R2)
    plate(it, N, 0, 180, lambda s: t - .022 * f - dip(s, .036, .40), lambda s: mix(t - .095 * f, top + .019, soft((s - .35) / .25)), cols=SP(9), rows=(.4,), off=.0085, rim='t', edges='t', bind=CH, center=True, name='collar', th=.005, **R3)

def shoulders(it, b, f):
    """A small cap, one light plate beneath, and a long blade that grows from the cap's inner edge and leans back."""
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (h + (e - h) * t + o * r); r0 = (.086, .081)[b.k]; LA = {'LeftArm': 1}
    P = [*Z(b, [(.114, 1.480), (.134, 1.486), (.160, 1.480)], [(.096, 1.418), (.112, 1.424), (.136, 1.418)]), (h.x + .032 * f, h.z + .093 * f), (h.x + .068 * f, h.z + .066 * f)] + [(p.x, p.z) for p in (q(.16, r0 * 1.08), q(.40, r0 * 1.01), q(.62, r0 * .96), q(.80, r0 * .94))]
    G = Sweep(P, ((0, .078), (.25, .093), (.5, .092), (1, .082)), ((0, .040 * f), (.12, .056 * f), (.30, .080 * f), (.5, .095 * f), (1, .088 * f)), ((0, h.y - .004), (.5, h.y - .006), (1, e.y + (h.y - e.y) * .3)))
    plate(it, G, -44, 44, .19, .40, cols=(.3, .5, .7), rows=(.25, .6), off=lambda s, t: -.060 + .036 * soft(t / .3), rim='', edges='', bind={'LeftShoulder': 1}, role='wrap', ramp=MAIL, name='pad', smooth=60)
    C = (.09, .20, .31, .41, .5, .59, .69, .80, .91); pt = lambda s, k: max(0., 1 - abs(2 * s - 1 - k) / (1 + abs(k)))
    plate(it, G, -76, 76, .36, lambda s: .575 + .135 * pt(s, .22), cols=C, rows=(.35, .7), off=lambda s, t: Z(b, -.004, .002) + .008 * t, rim='blr', edges='blr', bind=LA, name='arm_plate', th=.005, lip=.02, **R2)
    K = lambda a, h_, o_=0.: G(a, h_, o_ + .006 * max(0., 1 - abs(a - 8) / 22) * soft((h_ - .12) / .1))
    plate(it, K, line((0, -40), (.2, -60), (.6, -82), (1, -74)), line((0, 40), (.2, 60), (.6, 84), (1, 76)), .02, lambda s: .385 + .115 * pt(s, .22), cols=C, rows=(.10, .28, .48, .68, .85), off=lambda s, t: .007 + .003 * (1 - soft(t / .15)) + .007 * soft((t - .55) / .45), rim='tblr', edges='tblr', bind=LA, name='cap', th=.006, lip=.025, **R1)
    # the fin: one broad blade seated along the top of the cap from front to back, swept on past it, with a round end
    al, hl = curve((0, -40), (.5, 4), (1, 46)), curve((0, .30), (1, .345)); m = 9; hi = curve((0, .003), (.35, .020), (.7, .036), (1, .042)); R, E = [], []; base = lambda t: K(al(t), hl(t), .006)
    for i in range(m): t = i / (m - 1); g = (base(min(1, t + .05)) - base(max(0, t - .05))).normalized(); w = Vector((.38, .10, .92)); w = (w - g * w.dot(g) * .8).normalized(); R.append(base(t)); E.append(base(t) + w * hi(t) * f)
    e_ = E[-1]; rear = max(K(a, hl(1), .010).y for a in (60, 70, 76)); T_ = Vector((e_.x + .012 * f, rear + .054 * f, e_.z - .014 * f)); m_ = R[-1].lerp(e_, .5); g_ = Vector((0, 1, -.12)); blunt(R, E, T_, .0070, bow=m_ + g_ * (T_ - m_).length * .5, n=6, late=1.25)
    fin(it, R, E, .018, LA, thin=.0020, name='shoulder_fin')

def hands(b):
    it = new(b, 'Swift Gauntlets', 'hands'); glove(it, b, MAIL); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .014), (.05, .014), (.10, .011), (.15, .0095), (L - .03, .0080), (L - .006, .0095))); V.keel = lambda a, h: .004 * max(0., 1 - abs((a - 40 + 180) % 360 - 180) / 26)
    tp = lambda s: -.012 + .050 * soft(abs(2 * s - .92) / .62); lo = lambda s: L - .006 - .012 * math.cos(math.tau * (s - .5)) ** 2; sh = lambda s, t: .0025 + .009 * (1 - soft(t / .30)) + .005 * soft((t - .86) / .14)
    plate(it, V, -180, 180, tp, lo, cols=SP(14), rows=(.12, .32, .55, .78, .9), off=sh, rim='tb', edges='tb', bind=B, name='shell', lip=.03, **R2)
    S4 = lambda a, h, o=0.: V(a, h, o + .0035); rib(it, S4, [(48, .050), (44, .5 * L), (36, L - .045 * f)], lambda t: .0040 * math.sin(math.pi * clamp(t, .03, .97)) ** .7, .0040, B, n=7)
    # the blade: along the outer back edge, highest at the elbow, its point just past it
    n = 11; hh_ = lambda t: mix(L - .020 * f, .010, t); hi = curve((0, .004), (.3, .012), (.7, .022 * f), (1, .030 * f)); R = [V(-24, hh_(i / 8), .004 + .007 * soft((i / 8 - .75) / .25)) for i in range(9)]; E = [V(-26, hh_(i / 8) - .012 * soft(i / 8), .006 + hi(i / 8)) for i in range(9)]; blunt(R, E, V(-28, .010, .028 * f) - d * .032 * f, .0060)
    fin(it, R, E, .011, B, thin=.0018, name='elbow_fin')
    p, x, nn, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, nn, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); M.keel = lambda a, h: .003 * max(0., 1 - abs(a - 20) / 30); cc = (.13, .27, .42, .5, .58, .73, .87)
    for h0, h1, a0, a1, o_ in ((.66, .98, -48, 92, .0008), (.48, .80, -54, 98, .0036), (-.12, .62, -62, 106, .0066)):
        plate(it, M, lambda t: a0 + 12 * t, lambda t: a1 - 12 * t, h0 * hl, lambda s: hl * (h1 - .16 * abs(2 * s - 1) ** 1.2), cols=cc, rows=(.4, .75), off=lambda s, t: o_ + .0022 * t, rim='blr', edges='blr', bind=HB_, name='hand_plate', lip=.010, th=.0042, **R3)
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .95 * hl, .0050, lambda u: (u - hh).dot(nn) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(nn) > .008})
    V.tuck(it, 'glove', .0, L - .004, .005); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .218, .154, .188, 2.15), (.66, .220, .153, .189, 2.15), (.74, .217, .150, .188, 2.15), (.83, .206, .144, .182, 2.2), (.91, .186, .135, .167, 2.2), (.97, .161, .126, .145, 2.2), (1.02, .145, .120, .121, 2.2), (1.06, .137, .116, .111, 2.2)]
    else: r = [(.60, .216, .146, .181, 2.15), (.69, .219, .145, .182, 2.15), (.77, .217, .141, .180, 2.15), (.86, .205, .132, .173, 2.15), (.95, .179, .117, .156, 2.15), (1.01, .147, .108, .123, 2.15), (1.06, .126, .106, .096, 2.15), (1.10, .116, .103, .084, 2.15)]
    return Hull(r)

def legs(b):
    it = new(b, 'Split-Tail Leg Armor', 'legs'); trousers(it, low=-.004, ramp=MAIL); H = hip_hull(b); f = (1., .97)[b.k]; bb = Z(b, 1.030, 1.074)
    sk = lambda k_, z0: lambda v: (lambda w: {('Left' if v.x > 0 else 'Right') + 'UpLeg': w, 'Hips': 1 - w} if w > 0 else HP)(k_ * soft((z0 - v.z) / .15)); mid = lambda k_: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(k_ * soft((bb - .02 - v.z) / .22), clamp(.5 + v.x / .16))
    # cloth in front, one narrow pointed length
    tb = Z(b, .610, .630); plate(it, H, 0, lambda t: 21 - 1.5 * t, bb + .004, lambda s: tb + .085 * s, cols=(.3, .6), rows=(.12, .28, .45, .62, .80), off=lambda s, t: -.002 - .022 * (1 - soft(t / .30)) + .003 * math.cos(math.pi * s), rim='br', edges='br', bind=mid(.9), center=True, name='tabard', role='wrap', ramp=CLOTH, lip=.03, th=.0045, **R2)
    # two long tails behind, points toward the middle, sky between them
    tl = Z(b, .600, .620); tz = lambda s: tl + .150 * (1 - s) ** 1.1 + .035 * soft((s - .86) / .14); ta0, ta1 = line((0, 146), (1, 139)), line((0, 178), (.3, 176), (1, 167))
    plate(it, H, ta0, ta1, bb - .05, tz, cols=(.2, .4, .6, .75, .88), rows=(.2, .4, .6, .8), off=lambda s, t: -.012 - .016 * (1 - soft(t / .35)) + .012 * t * t, rim='lrb', edges='lrb', bind=sk(.92, bb - .05), name='tail', role='wrap', ramp=CLOTH, lip=.03, th=.005, inside=True, **R2)
    ST = lambda a, h, o=0.: H(a, h, o - .012 + .016 * soft((bb - .1 - h) / .3)); zt = lambda a: tz(clamp((a - 139) / 28)); rib(it, ST, [(141, zt(141) + .003), (150, zt(150) + .003), (158, zt(158) + .003), (163, zt(163) + .004)], lambda t: .0065, .0062, sk(.92, bb - .05), n=6, ramp=HORN, name='tail_tip', flat=.55)
    # lower hip plate, then the tall slotted one, cut away steeply in front
    lz = Z(b, .620, .640); plate(it, H, line((0, 47), (1, 54)), line((0, 150), (1, 128)), Z(b, .83, .86), line((0, lz + .110), (.58, lz), (1, lz + .085)), cols=(.15, .3, .45, .58, .72, .86), rows=(.3, .65), off=lambda s, t: -.005 + .006 * t - .024 * (1 - soft(t / .40)), rim='lrb', edges='lrb', bind=sk(.95, bb - .04), name='low_plate', lip=.03, th=.006, **R2)
    hz_ = Z(b, .700, .720); a0, a1 = line((0, 15), (.42, 20), (1, 45)), line((0, 179), (.45, 175), (1, 146)); bot = line((0, hz_ + .105), (.52, hz_), (1, hz_ + .075)); K = lambda a, h, o=0.: H(a, h, o + .006 * max(0., 1 - abs(a - 92) / 40) * soft((bb - .06 - h) / .10)); hb = sk(.80, bb - .02)
    of = lambda s, t: .012 - .030 * (1 - soft(t / .40)) + .012 * t * t; plate(it, K, a0, a1, bb + .012, bot, cols=(.08, .17, .27, .38, .52, .64, .75, .85, .94), rows=(.12, .27, .44, .62, .82), off=of, rim='lrb', edges='lrb', bind=hb, name='hip_plate', lip=.03, th=.007, **R1)
    def on(a, h, o=0.):      # the finished face of the hip plate
        s, t = .5, .5
        for _ in range(5): s = clamp((a - a0(t)) / (a1(t) - a0(t))); t = clamp((bb + .012 - h) / (bb + .012 - bot(s)))
        return K(a, h, o + of(s, t))
    fe = []      # horn on the front edge only
    for i in range(8): t = .10 + .90 * i / 7; fe.append((a0(t) + 1.6, mix(bb + .012, bot(0), t) + .004 * (i == 7)))
    rib(it, lambda a, h, o=0.: on(a, h, o + .0025), fe, lambda t: .0070 * mix(.6, 1., soft(t / .3)), .0050, hb, n=9, ramp=HORN, name='hip_horn', flat=.5); rib(it, lambda a, h, o=0.: on(a, h, o + .0025), [(mix(a0(1), a1(1), s) , bot(s) + .005) for s in (0., .13, .26, .39, .50)], lambda t: .0070 * (1 - .75 * t), .0050, hb, n=7, ramp=HORN, name='hip_horn', flat=.5)
    for a, z, ti in ((41, .872, 64), (54, .862, 64), (126, .858, 116), (139, .868, 116)): slot(it, on, a, Z(b, z, z + .030), .036 * f, .0062 * f, ti, hb)
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.82, wide=1.5); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.76, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.72, wide=1.5, bind=HP); seat(it, H, Z(b, .770, .795), bb - .004, sk(.80, bb - .02)); it.shin.tuck(it, 'trousers', .030, .60, .010); it.kneecap.tuck(it, 'trousers', -.09, .10, .014); return it

def knees(it, b, f):
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, FR, ((-.12, .011), (-.08, .012), (-.03, .015), (.0, .016), (.04, .016)), O); K.keel = lambda a, h: .009 * max(0., 1 - abs((a + 180) % 360 - 180) / 40)
    G = Limb(b, ('LeftLeg',), J, dn, FR, ((.02, .010), (.09, .011), (.15, .010), (.22, .008), (.29, .007), (L - .085, .010)), O, half=.024); G.keel = lambda a, h: .006 * max(0., 1 - abs((a + 180) % 360 - 180) / 30); it.shin, it.kneecap = G, K; bt = hz(Z(b, .150, .148)); C = SP(14)
    plate(it, G, -180, 180, lambda s: hz(Z(b, .470, .482)) + .040 * (1 - math.cos(math.tau * (s - .5))) * .5 - .012 * max(0., 1 - abs(2 * s - 1) / .22), lambda s: bt - .004 + .016 * abs(math.cos(math.pi * s)), cols=C, rows=(.12, .32, .55, .76, .9), off=lambda s, t: -.002 + .005 * soft(t / .2) + .007 * soft((t - .84) / .16), rim='tb', edges='tb', bind=KN, name='greave', lip=.03, **R2)
    S3 = lambda a, h, o=0.: G(a, h, o + .0030)
    for g in (-1, 1): rib(it, S3, [(g * 9, hz(Z(b, .235, .238))), (g * 17, hz(Z(b, .330, .336))), (g * 27, hz(Z(b, .415, .424)))], lambda t: .0040 * math.sin(math.pi * clamp(t, .03, .97)) ** .7, .0042, KN, n=8)
    def blade(a, z0, z1, high, tip, name):      # shin blades: root climbs the side, the edge leans back and ends in a point above it
        z = lambda t: hz(mix(z0, z1, t)); n = 9; hi = curve((0, .002), (.35, high * .45), (.8, high), (1, high)); back = Vector((0, 1, 0)); R = [G(a, z(i / 8), .003) for i in range(n)]; E = [G(a, z(i / 8), .004 + hi(i / 8)) + back * hi(i / 8) * 1.0 for i in range(n)]; P = E[-1] - dn * tip + back * tip * .5 + (E[-1] - R[-1]).normalized() * tip * .15
        blunt(R, E, P, .0060); fin(it, R, E, .010, KN, thin=.0018, name=name)
    blade(92, Z(b, .200, .200), Z(b, .430, .440), .017 * f, .036 * f, 'shin_fin')
    kt, kb = Z(b, .628, .640), Z(b, .435, .447); w = line((0, 9), (.40, 50), (1, 3)); inn = lambda s: soft((.34 - s) / .30)
    plate(it, K, lambda t: -.78 * w(t), w, hz(kt), hz(kb), cols=(.14, .30, .44, .58, .76, .90), rows=(.10, .25, .40, .55, .72, .88), off=lambda s, t: .010 + .009 * math.sin(math.pi * clamp(t * .9 + .05)) ** .8 - .008 * inn(s), rim='tblr', edges='tblr', bind=TH, name='knee', lip=.018, th=.006, inside=True, **R2)

def feet(b):
    it = new(b, 'Slender Shoes', 'feet'); f = (1., .94)[b.k]; FT = {'LeftFoot': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, STORM, SOLE, top, finish=True, snug=.002, grow=.0060, nose=True); D, d0, d1 = F.D, F.d0, F.d1; toe = d1 - .074 * f
    def arch(a, d, o=0.): p = arch0(a, d, o + .0055 + .004 * max(0., 1 - abs(a) / 40)); p.z = max(p.z, .0172); return p
    C = (.1, .22, .34, .5, .66, .78, .9); u_ = lambda s: abs(2 * s - 1)
    for i, (x0, x1) in enumerate(((toe - .040 * f, toe + .022 * f), (toe - .082 * f, toe - .016 * f), (d0 + .085 * f, toe - .056 * f))):
        plate(it, arch, -96, 96, x0, lambda s, x1=x1: x1 + .020 * f * (1 - u_(s)) - .006 * f, cols=C, rows=(.5,), off=lambda s, t, i=i: (.0008 + .0034 * i + .0035 * t) * (1 - soft((u_(s) - .66) / .3)) - .003 * soft((u_(s) - .8) / .2), rim='b', edges='b', bind=FT, name='foot_plate', lip=.018, inside=True, **R3)
    for p in it.parts:
        if p['name'] == 'sole': p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['name'] != 'quarter': continue
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .108) / (top - .118)); p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
    return it

def head(b):
    it = new(b, 'Blade Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.738, 1.698); rx, rf, cy = M.rx * Z(b, .985, 1.015), M.ry, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .026
    dome = [(z0 + (ap - z0) * u, q, q * 1.03, q * 1.06, 2.0) for u in (0., .25, .47, .66, .82, .93) for q in [(1 - u ** 2.0) ** .56]]
    r = sorted([(chin - .02, .72, .90, .88, 2.0), (chin + .04, .88, 1.00, .98, 2.0), (eye - .02, .99, 1.03, 1.04, 2.1), (ap, .001, .001, .001, 2.)] + dome); H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in r], fr)
    H.keel = lambda a, h: (.024 * max(0., 1 - abs(a) / 40) ** 1.3 * soft((eye + .085 - h) / .08) if abs(a) < 90 else 0.) + .005 * max(0., 1 - abs(abs(a) - 180) / 24) * soft((ap - .03 - h) / .05)
    sl = lambda s: eye - .006 + .020 * soft(s / .75); nb = chin + Z(b, .040, .022); C = (.06, .13, .22, .32, .43, .54, .65, .76, .88)
    plate(it, H, 0, 180, ap, lambda s: mix(sl(s * 2), nb + .02, soft((s - .38) / .12)), cols=C, rows=(.07, .15, .25, .38, .54, .72, .87), off=0., rim='', edges='', bind=HD, center=True, name='skull', smooth=52)
    plate(it, H, 0, 84, lambda s: sl(s) + (.052 * (1 - s) ** 1.5 + .012) * f, lambda s: sl(s) - .001, cols=SP(7), rows=(.5,), off=lambda s, t: .0050 - .0035 * soft((s - .6) / .4), rim='b', edges='tbr', bind=HD, center=True, name='brow', lip=.010, **R3)
    dk = lambda a, h, o=0.: H(a, h, o - .0045); plate(it, dk, 0, 92, lambda s: sl(s) + .012, chin + .006, cols=(.2, .45, .72, .89), rows=(.12, .3, .6), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=DARK, smooth=60)
    # the face runs forward to a sharp keel; its upper edge drops toward the nose and closes there and at the temple
    gp = lambda s: .0165 * f * soft((s - .055) / .09) * (1 - soft((s - .74) / .10)); fc = lambda s, t: .0072 - .003 * s; zb = chin - .020 * f; bt = lambda s: zb + .058 * f * s ** 1.3
    plate(it, H, 0, 88, lambda s: sl(s) - gp(s) + .004 * (gp(s) < .001), bt, cols=(.05, .09, .15, .24, .36, .48, .60, .72, .80, .88), rows=(.14, .36, .60, .82), off=fc, rim='b', edges='tbr', bind=HD, center=True, name='face', lip=.012, th=.005, **R3)
    SF = lambda a, h, o=0.: H(a, h, o + .0068 - .003 * a / 88)
    for a, z in ((30, .050), (43, .043)): slot(it, SF, a, eye - z * f, .0190 * f, .0034 * f, 74, HD)
    plate(it, H, 180, 80, nb + .080, lambda s: nb - (.012, .002)[b.k] + .014 * s - .008 * (1 - soft(s / .2)), cols=SP(7), rows=(.3, .55, .8), off=lambda s, t: .0020 + .0045 * (1 - soft((s - .7) / .3)) * soft(t / .3) + .020 * f * soft((t - .25) / .75) ** 1.4 * (1 - .75 * soft((s - .55) / .45)), rim='b', edges='tbr', bind=HD, center=True, name='neck_guard', lip=.03, **R2)
    # the crest: one tall blade on the center line, highest just behind the crown, running down to the nape
    c = Vector((0, cy, z0)); n = 17; R, E = [], []; pk = Z(b, 1.792, 1.750) - ap; hi = line((0, .004), (.1875, .020 * f), (.375, .048 * f), (.5, .070 * f), (.5625, .080 * f), (.625, .052 * f), (.6875, .026 * f), (.8125, .014 * f), (1, .002)); bk_ = line((0, 0), (.1875, .004), (.375, .020), (.5, .044), (.5625, .066), (.625, .036), (.6875, .006), (1, 0))
    for i in range(n):
        t = i / (n - 1); q = mix(math.radians(-68), math.radians(112), t); u = Vector((0, math.sin(q), math.cos(q))); lo_, hi_ = 0., .4
        for _ in range(24):      # where this ray leaves the skull
            m_ = (lo_ + hi_) / 2; p = c + u * m_; g = H.keel(0 if p.y < cy else 180, p.z); inside = p.z < ap and abs(p.y - cy) < (H.f(p.z) if p.y < cy else H.b(p.z)) + g; lo_, hi_ = (m_, hi_) if inside else (lo_, m_)
        R.append(c + u * (lo_ - .004)); E.append(c + u * (lo_ + hi(t)) + Vector((0, 1, .10)) * bk_(t) * f)
    fin(it, R, E, .0300, HD, both=False, name='crest'); aventail(it, b, H, chin, f); return it

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, z1, curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=MAIL, name='aventail', smooth=60)

A.SETS['skirl'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
