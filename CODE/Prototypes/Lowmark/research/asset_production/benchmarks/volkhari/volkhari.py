# Volkhari flameward leather: one long supple band, wrapped around the body and tied. Reference: benchmarks/references/Ranged/09 Volkhari flameward leather.png, build brief: benchmarks/briefs/ranged/09_VOLKHARI_FLAMEWARD.md.
# The route of the band: up from the right ribs over the left shoulder, down the back to the right ribs, round the waist in three turns, tied at the left hip, and the end hangs down as the sash. No plates, no buckles.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore, seat
from hide import Norm, Cape, beneath, tube, fold, cord, shoe, seam
from slab import normal
from drape import cape_bind, cape_sleeve, pressed
SATIN = ('#260d0f', '#48191c', '#672628', '#934540'); WINE = ('#1e0b0e', '#391619', '#512123', '#773b39'); BAND = ('#381415', '#692a29', '#90433d', '#bd6f63'); CLOTH = ('#1a0e10', '#2f1a1d', '#46292c', '#654447'); DARK = ('#160e0d', '#291b19', '#3e2b28', '#5c443f'); PANTS = ('#140f0e', '#261c1a', '#392b28', '#54433f'); SOLE = ('#170f0c', '#2d1d18', '#453028', '#644a3e'); EMBER = ('#6a1f0c', '#a83c18', '#d8622a', '#f0a060'); ASH = ('#574c45', '#8f8276', '#bfb2a2', '#e2d8c8'); INK = ('#0b0606', '#140c0c', '#201414', '#312020')
new = lambda b, n, slot: Worn(b, 'x', 'Volkhari ' + n, slot, 'steel', 9000, metal=SATIN); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); U = Vector((0, 0, 1))
HH = lambda b, h: h if b.k == 0 else curve_z(h)      # heights are given for the man; on the woman the same places lie here
def curve_z(h):
    K = ((.40, .42), (.68, .71), (.95, .99), (1.032, 1.076), (1.16, 1.170), (1.285, 1.240), (1.48, 1.426))
    for (a, x), (c, y) in zip(K, K[1:]):
        if h <= c: return x + (y - x) * (h - a) / (c - a)
    return h - .054

def spline(P, loop=False):
    """A smooth curve through points, t from 0 to 1."""
    n = len(P); g = (lambda i: P[i % n]) if loop else (lambda i: P[max(0, min(n - 1, i))]); m = n if loop else n - 1
    def at(t):
        u = clamp(t) * m; i = min(int(u), m - 1); u -= i; a, c, d, e = g(i - 1), g(i), g(i + 1), g(i + 2); return (c * 2 + (d - a) * u + (a * 2 - c * 5 + d * 4 - e) * u * u + (c * 3 - a - d * 3 + e) * u ** 3) * .5
    return at

PROFILE = ((0., .0), (.035, .72), (.12, 1.), (.24, .62), (.5, .70), (.76, .62), (.88, 1.), (.965, .72), (1., .0))      # both long edges are folded over, so they stand a little higher than the middle
FLAT = ((0., .1), (.05, 1.), (.95, 1.), (1., .1))      # a thin flat turn
def ribbon(it, E1, E2, out, bind, name, ramp, n=32, th=.008, loop=False, both=False, bulge=0., tone=0., folds=None, PROFILE=PROFILE):
    """A flat band between two edge curves E1 and E2 (t to point), closed all round. out(p): a direction away from the body."""
    m = len(PROFILE) + 1; v = []; k = n if loop else n + 1
    for i in range(k):
        t = i / n; a, c = E1(t), E2(t); w = c - a; dt = .5 / n; q = (E1(min(1, t + dt)) + E2(min(1, t + dt))) - (E1(max(0, t - dt)) + E2(max(0, t - dt)))
        if loop: q = (E1((t + dt) % 1) + E2((t + dt) % 1)) - (E1((t - dt) % 1) + E2((t - dt) % 1))
        N = q.cross(w).normalized(); N = N if N.dot(out((a + c) / 2)) > 0 else -N
        for s, h in PROFILE: v.append(a + w * s + N * (th * h + (bulge(t) if callable(bulge) else bulge) * 4 * s * (1 - s) + (folds(s, t) if folds else 0.)))
        v.append(a + w * .5 + N * ((bulge(t) if callable(bulge) else bulge) - .002))
    f = [[i * m + j, i * m + (j + 1) % m, ((i + 1) % k) * m + (j + 1) % m, ((i + 1) % k) * m + j] for i in range(n) for j in range(m)]
    if not loop: f += [[j for j in range(m)][::-1], [(k - 1) * m + j for j in range(m)]]
    return it.put(v, f, 'wrap', bind, None, both, ramp=ramp, name=name, smooth=58, tone=tone)
def edges(S, path, half, off, loop=False, r=.15):
    """Edge curves of a band of half width `half` along points of (angle, height) on a surface S."""
    A_ = spline([Vector((rad(a) * r, h, 0)) for a, h in path], loop); hw = half if callable(half) else (lambda t: half); of = off if callable(off) else (lambda t: off)
    def side(k):
        def at(t):
            d = (A_(min(1, t + .01)) - A_(max(0, t - .01))).normalized(); p = A_(t) + Vector((-d.y, d.x, 0)) * hw(t) * k; return S(math.degrees(p.x / r), p.y, of(t))
        return at
    return side(1), side(-1)
def part(E1, E2, s): return lambda t: E1(t) + (E2(t) - E1(t)) * s
def turned(it, E1, E2, out, bind, w=.012, n=32, loop=False, both=False, lift=0., first=False, th=.0035, name='lining_edge'):
    """The pale lining, turned out as a narrow strip along the second edge of a band (first: along the first edge)."""
    a, c = (E2, E1) if first else (E1, E2); far = lambda t: c(t) + (c(t) - a(t)).normalized() * w; ribbon(it, part(a, c, .72), far, out, bind, name, ASH, n=n, th=th, loop=loop, both=both, folds=lambda s, t: lift, PROFILE=FLAT)
def spiral(it, S, h0, h1, turns, bind, out, o=.006, start=0., n=13):
    """One long band wound round a limb in even turns; every turn lies over the edge of the one before."""
    p = (h1 - h0) / (turns + .25); hc = lambda t: h0 + p * .62 + (h1 - h0 - p * 1.24) * t; an = lambda t: start + 360 * turns * t
    wd = lambda t: p * .62 * (.12 + .88 * soft(min(t, 1 - t) / .06)); ribbon(it, lambda t: S(an(t), hc(t) - wd(t), o + .0050), lambda t: S(an(t), hc(t) + wd(t), o), out, bind, 'spiral', SATIN, n=int(n * turns), th=.0045, both=True, PROFILE=FLAT)
def bead(it, c, r, bind, both=True):
    n, R = 7, (.42, .86, 1., .86, .42); H_ = (.90, .52, 0., -.52, -.90); v = [c + Vector((math.cos(math.tau * j / n) * q * r, math.sin(math.tau * j / n) * q * r, h * r)) for q, h in zip(R, H_) for j in range(n)]; f = [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(4) for j in range(n)] + [[j for j in range(n)], [4 * n + j for j in range(n)][::-1]]
    it.put(v, f, 'wrap', bind, None, both, ramp=EMBER, name='bead', smooth=80)

def cape(b):
    if b.k == 0: return Cape([(.088, 1.480), (.146, 1.472), (.208, 1.460), (.262, 1.424), (.300, 1.350), (.346, 1.215)], [(.104, 1.432), (.142, 1.388), (.176, 1.342), (.199, 1.300), (.210, 1.262), (.214, 1.215)], [(.066, 1.496), (.092, 1.456), (.120, 1.398), (.142, 1.325), (.152, 1.255), (.156, 1.175)], .060)
    return Cape([(.076, 1.426), (.121, 1.415), (.174, 1.402), (.220, 1.368), (.255, 1.311), (.298, 1.214)], [(.088, 1.380), (.124, 1.340), (.164, 1.298), (.186, 1.264), (.193, 1.236), (.192, 1.200)], [(.040, 1.442), (.062, 1.406), (.081, 1.351), (.097, 1.293), (.105, 1.242), (.108, 1.185)], .045)
def trunk_hull(b):
    if b.k == 0: r = [(1.00, .147, .124, .122, 2.2), (1.05, .142, .121, .111, 2.3), (1.10, .142, .123, .114, 2.3), (1.16, .151, .127, .133, 2.3), (1.22, .167, .132, .156, 2.4), (1.29, .177, .132, .180, 2.5), (1.35, .178, .113, .182, 2.5), (1.42, .160, .080, .168, 2.4)]
    else: r = [(1.03, .137, .107, .100, 2.2), (1.08, .121, .106, .084, 2.2), (1.12, .118, .108, .081, 2.2), (1.17, .130, .119, .093, 2.3), (1.22, .144, .131, .110, 2.4), (1.265, .149, .129, .124, 2.4), (1.31, .146, .107, .127, 2.4), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)
def calm(b, k=1., far=.035):
    """Weights for the bodice: most of the pull of the arms goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m
        t = soft((p.z - Z(b, 1.20, 1.17)) / .08) * soft((p.y - .02) / .05)      # high on the back it moves as the cape does
        if t: o = {n: x * (1 - t) for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + t
        return o
    return w

def torso(b):
    it = new(b, 'Crossed Wraps', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.032, 1.076); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; cb0 = cape_bind(b, C, arm=.44, back=.56, start=.125); vb = calm(b); W = dict(role='wrap', smooth=62)
    SB = lambda v: (lambda w: {n: x for n, x in {'Spine1': 1 - w, 'Spine2': w}.items() if x > 1e-4})(soft((v.z - hem) / .27))      # the plates bend with the back only, spread over the whole height
    def cb(p):      # along the spine the cloth stays with the chest
        t = (1 - soft((abs(p.x) - .055) / .075)) * soft((p.y - C.cy) / .05); t = max(t, .62 * soft((p.x - .02) / .08) * (1 - soft((p.y - C.cy + .02) / .08)) * (1 - soft((p.x - J.x - .03) / .09))); o = {n: x * (1 - t) for n, x in cb0(p).items()}; o['Spine2'] = o.get('Spine2', 0) + t; return {n: x for n, x in o.items() if x > 1e-4}
    cb = pressed(CN, cb)       # all cloths on the shoulders bend as one
    tp, ny = b.cut['neck'] + .006, b.J['Neck'].y
    for p in it.parts:
        for v in p['v']:
            if abs(v.z - tp) < .002 and v.y > ny - .06: v.z += .050 * soft((v.y - ny + .06) / .10); v.y += .003
    # dark undershirt, smooth, with the bands lying on it
    top = lambda a: Z(b, 1.285, 1.240) + .120 * f * abs(math.cos(rad(a))) ** .9; y = lambda h: HH(b, h); P = lambda *q: [(a, y(h)) for a, h in q]; out = lambda p: Vector((p.x, p.y, 0))
    for q, sg in ((0, 1), (180, -1)): plate(it, H, q, q + sg * 93, lambda s: top(93 * s) - (.050 * f * (1 - soft(s / .6)) if q else 0), hem, cols=SP(8), rows=SP(7), off=.003, rim='', bevel='', edges='b', th=.005, lip=.012, bind=SB, center=True, name='vest', ramp=CLOTH, **W)
    r = Z(b, .165, .142); k = dict(r=r)
    for q in (0, 180):      # lowest: a narrow turn that runs down into the waist
        E = edges(H, P((q - 88, 1.170), (q - 45, 1.140), (q, 1.102), (q + 45, 1.066), (q + 84, 1.050)), .026 * f, .0045, **k); ribbon(it, *E, out, SB, 'wrap_low', SATIN, n=16, th=.007)
    E = edges(H, P((-40, 1.425), (-18, 1.345), (8, 1.255), (40, 1.180), (74, 1.138), (106, 1.138), (140, 1.180), (172, 1.255), (198, 1.345), (220, 1.425)), .034 * f, .0085, **k); ribbon(it, *E, out, SB, 'wrap_cross', SATIN, n=34, th=.006)
    cloak(it, b, f, C, CN, cb)
    # the wide band: from the right ribs over the left shoulder and back, one closed turn
    def at(a, z, o):
        u, w = 0., 1.12
        for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > z else (u, m)
        return CN(a, u, o)
    hp = lambda a, h, o=.0155: H(a, y(h), o); cp_ = lambda a, h, o=.034: at(a, y(h), o)
    E1 = spline([hp(-95, 1.198), hp(-62, 1.222), hp(-30, 1.280), hp(3, 1.352, .020), cp_(30, 1.408, .028), cp_(58, 1.432, .026), cp_(90, 1.452, .028), cp_(122, 1.446, .030), cp_(150, 1.420, .028), cp_(178, 1.360, .032), hp(208, 1.288, .026), hp(242, 1.222)], True)
    E2 = spline([hp(-95, 1.105), hp(-60, 1.128), hp(-22, 1.185), hp(14, 1.258, .020), cp_(41, 1.332), cp_(64, 1.346, .026), cp_(90, 1.350, .026), cp_(116, 1.346, .026), cp_(140, 1.328, .028), hp(168, 1.258, .030), hp(202, 1.185, .018), hp(240, 1.128)], True)
    def BB(p): t = soft((p.x + .02) / .07) * soft((p.z - y(1.17)) / .10); o = {n: x * (1 - t) for n, x in SB(p).items()}; [o.__setitem__(n, o.get(n, 0) + x * t) for n, x in cb(p).items()]; return o
    # under the band each cape layer ends, the upper one below its top edge and the lower one above its bottom edge, so nothing can cut through it
    ang = lambda p: math.degrees(math.atan2(p.x, C.cy - p.y)); tab = lambda E: sorted((ang(q), q.z) for q in (E(i / 400) for i in range(400)) if q.x > 0); T1, T2 = tab(E1), tab(E2); zat = lambda T, a: min(T, key=lambda q: abs(q[0] - a))[1]
    for p in it.parts:
        if p['name'] in ('wrap_cross', 'lining_cross'):
            gone = lambda v: v.x > .03 and ang(v) < 160 and v.z > zat(T2, ang(v)) + .012 * f; keep = [i for i, q in enumerate(p['f']) if not all(gone(p['v'][x]) for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
        if p['name'] in ('layer', 'cloak'):
            up = p['name'] == 'cloak'; gone = lambda v: v.x > .03 and 20 < ang(v) < 160 and (v.z < zat(T1, ang(v)) - (.002 if ang(v) < 75 else .014) * f if up else v.z > zat(T2, ang(v)) + (.002 if ang(v) < 125 else .014) * f or (v.x > .03 and p['name'] == 'layer' and ang(v) < 156))
            keep = [i for i, q in enumerate(p['f']) if not all(gone(p['v'][x]) for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    # three flat folds, each lying over the next, the inner ones told apart by their shadow; only the outermost edge turns out the pale lining
    ob = lambda p: Vector((p.x, p.y, max(0, p.z - y(1.33)) * 2)); lift = lambda q: (lambda s, t: q * f + .006 * f * soft((t - .27) / .10) * (1 - soft((t - .68) / .10)) * 4 * s * (1 - s))
    for i, (s0, s1, l_) in enumerate(((.56, .96, .0045), (.24, .66, .0110), (.0, .33, .0175))):
        a_, c_ = part(E1, E2, s0), part(E1, E2, s1); ribbon(it, a_, c_, ob, BB, 'band', BAND, n=40, th=.0060, loop=True, folds=lift(l_), PROFILE=FLAT)
        if i == 0: turned(it, a_, c_, ob, BB, w=.0120 * f, n=40, loop=True, lift=l_ * f, th=.0045)
    # behind, the band is gathered into one flat fold in the shape of a flame
    hy_ = y(1.10); hy = [y(1.10 + .05 * i) for i in range(7)]; ys = [max(H(180, h, mix(.012, .033, soft((h - hy_) / .08))).y, at(180, h, .022).y if h > y(1.22) else -9) for h in hy]; uy = lambda h: (h - hy[0]) / (hy[-1] - hy[0]); cd = lambda h: mix(ys[0], ys[-1], uy(h)); up_ = max(0., max((v_ - cd(h)) / (4 * uy(h) * (1 - uy(h))) for h, v_ in list(zip(hy, ys))[1:-1])); Y_ = lambda h: cd(h) + up_ * 4 * uy(h) * (1 - uy(h))      # one even curve, close at both ends
    def FS(a, h, o): p_ = H(a, h, 0.); return Vector((p_.x, Y_(h) + o - .0375 - 1.6 * p_.x ** 2, p_.z))      # a calm surface behind band and cape
    FC = curve((0, 168), (.15, 174), (.32, 183), (.55, 189), (.8, 185), (1, 178)); FW = curve((0, .5), (.15, 6), (.34, 14), (.55, 23), (.70, 25), (.86, 16), (1, 1))
    plate(it, FS, lambda t: FC(t) - FW(t) * .74, lambda t: FC(t) + FW(t) * .74, y(1.385), y(1.112), cols=(.5,), rows=(.12, .3, .5, .7, .88), off=.0360, rim='', bevel='', edges='tblr', th=.030, lip=.004, bind=SB, both=False, name='flame', ramp=WINE, role='wrap', smooth=50)      # the gathered cloth beneath, so no light shows behind the fold
    for i, (k_, zt, zb, o_, rp) in enumerate(((1., 1.400, 1.098, .0375, ASH), (.84, 1.400, 1.098, .0405, BAND), (.46, 1.400, 1.098, .0435, SATIN))):
        plate(it, FS, lambda t, k_=k_: FC(t) - FW(t) * k_, lambda t, k_=k_: FC(t) + FW(t) * k_, y(zt), y(zb), cols=(.25, .5, .75), rows=(.1, .22, .35, .48, .6, .72, .84, .93), off=lambda s, t, o_=o_, zt=zt, zb=zb: o_, relief=lambda s, t, i=i: (0., .0015, .0025)[i] * (1 - abs(2 * s - 1)), keep=True, rim='', bevel='lr', edges='tblr', th=.006, lip=.016, bw=.003, bd=.002, bind=SB, both=False, name='flame', ramp=rp, role='wrap', smooth=40)
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; wb, sb = cape_sleeve(b, vb, cb, J, d, cut); F = [fold(.42, .008 * f, 200, .06, .05), fold(.58, .011 * f, 30, .06, .05), fold(.72, .009 * f, 220, .05, .04)]
    tube(it, b, [('LeftArm', t) for t in (.32, .42, .52, .62, .70, .76)], 12, lambda i, a, u: (.012, .015, .017, .020, .022, .013)[i] * f + sum(q(a, u) for q in F[:1]) * soft(u * 6), 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5, bind=sb)
    tube(it, b, [('LeftArm', t) for t in (.62, .72, .82, .92)] + [('LeftForeArm', t) for t in (.0, .08, .18, .32, .50)], 12, lambda i, a, u: (.008, .010, .011, .011, .011, .009, .007, .005, .004)[i] * f + sum(q(a, u) for q in (fold(.30, .007 * f, 220, .07, .04), fold(.48, .008 * f, 30, .07, -.04))), 'undersleeve', WINE, cap=Z(b, .062, .060), bind=sb)
    # a ball of the same cloth on the arm's axis fills the armhole, so no light shows between shirt and sleeve
    c = J + (e - J).normalized() * .055 * f; q_ = [(p_, j) for p_ in (-68, -30, 10, 50, 80) for j in range(8)]; it.put([c + Vector((math.cos(rad(p_)) * math.cos(rad(45 * j)), math.cos(rad(p_)) * math.sin(rad(45 * j)), math.sin(rad(p_)))) * .044 * f for p_, j in q_], [[k * 8 + j, k * 8 + (j + 1) % 8, k * 8 + 8 + (j + 1) % 8, k * 8 + 8 + j] for k in range(4) for j in range(8)], 'wrap', sb, lambda p_: p_ - c, True, ramp=CLOTH, tone=-.10, closed=False, name='armhole', smooth=80)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 12, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve', 'undersleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.79, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    gore(it, b, H, vb, CLOTH, Z(b, 1.225, 1.190), off=-.014, wide=Z(b, 1.07, 1.12), much=.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.268, 1.224) + .100 * f * abs(math.cos(rad(a))) ** .9)
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('layer', 'cloak'); sv = [(v, v.copy()) for p in cp for v in p["v"] if v.x < .02 and v.y < C.cy]; beneath(cp, N("band"), gap=.021, edge=.006, deep=.045); [setattr(v, "xyz", o) for v, o in sv]; beneath(N('gore'), cp, gap=.050, edge=.012, deep=.060); beneath(N('shirt'), cp, gap=.042, edge=.012, deep=.050); beneath(N('vest'), cp, gap=.026, edge=.010, deep=.035); join(); return it

def cloak(it, b, f, C, CN, cb):
    if b.k == 0: r = [(1.42, .110, .088, .130, 2.1), (1.47, .099, .084, .128, 2.1), (1.525, .092, .083, .118, 2.1)]
    else: r = [(1.36, .094, .078, .098, 2.1), (1.41, .085, .078, .094, 2.1), (1.462, .080, .083, .090, 2.1)]
    t = Z(b, 1.508, 1.446); plate(it, Hull(r), 0, 180, curve((0, t - .040 * f), (.14, t - .028 * f), (.34, t - .008), (.6, t), (1, t + (.006, .026)[b.k])), t - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, u: .003 + .005 * (1 - u), rim='', bevel='t', edges='t', th=.007, lip=.05, bind=b.weights, center=True, inside=2, paired=True, role='wrap', ramp=CLOTH, name='collar', smooth=66)
    def low(zf):
        def g(a):
            u, w = 0., 1.12
            for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > zf(a) else (u, m)
            return u
        return line(*[(a, g(a)) for a in range(-180, 541, 6)])
    W = dict(role='wrap', both=False, bind=cb, rim='', bevel='b', keep=True); dw = lambda a, c, w: math.exp(-(((a - c + 180) % 360 - 180) / w) ** 2)
    # thin second layer over both arms
    K = [(40, 1.330), (62, 1.240), (90, 1.188), (118, 1.236), (150, 1.290), (180, 1.300), (210, 1.290), (242, 1.232), (270, 1.170), (298, 1.236), (320, 1.330)]; g2 = low(line(*[(a, HH(b, h)) for a, h in [(a - 360, h) for a, h in K] + K + [(a + 360, h) for a, h in K]])); a2 = lambda s: 128 + 194 * s
    plate(it, CN, 128, 322, .30, lambda s: g2(a2(s)), cols=tuple((a - 128) / 194 for a in (138, 148, 164, 180, 196, 212, 229, 243, 254, 263, 270, 277, 285, 294, 303, 312)), rows=(.3, .55, .80), off=lambda s, t: -.004 + .010 * soft((t - .3) / .6), relief=lambda s, t: .007 * f * soft((t - .3) / .4) * (dw(a2(s), 72, 8) + dw(a2(s), 108, 9) + dw(a2(s), 252, 9) + dw(a2(s), 288, 8)), edges='blr', th=.006, lip=.02, name='layer', ramp=WINE, smooth=66, **W)
    # the upper layer covers the right shoulder and runs in under the band on both sides
    K = [(0, 1.378), (30, 1.350), (60, 1.322), (90, 1.306), (120, 1.322), (150, 1.320), (180, 1.316), (205, 1.322), (240, 1.270), (270, 1.232), (300, 1.262), (330, 1.330), (360, 1.378)]; g1 = low(line(*[(a, HH(b, h)) for a, h in [(a - 360, h) for a, h in K[:-1]] + K + [(a + 360, h) for a, h in K[1:]]])); a1 = lambda s: 360 * s
    plate(it, CN, 0, 360, .04, lambda s: g1(a1(s)), cols=SP(28), rows=(.2, .38, .55, .70, .85), off=.016, relief=lambda s, t: f * soft((t - .1) / .3) * (.011 * math.exp(-((t - .50 - .22 * math.cos(rad(a1(s) - 250))) / .10) ** 2) + .009 * math.exp(-((t - .74 - .16 * math.cos(rad(a1(s) - 250))) / .08) ** 2)), edges='b', th=.008, lip=.018, ramp=SATIN, name='cloak', smooth=70, **W)
    # scarf: two thick turns that cross under the chin, the upper one dips to the right
    for c0, d0, w0, o0, h0 in ((-24., .20, .25, .020, .020), (22., .27, .20, .034, .017)):
        dip = lambda a, c0=c0: dw(a, c0, 38); m = lambda a, d0=d0, dip=dip: -.05 + d0 * dip(a) + .02 * dw(a, c0 + 180, 60); w = lambda a, w0=w0, dip=dip: w0 - .05 * dip(a)
        plate(it, CN, c0 - 180, c0 + 180, lambda s, m=m, c0=c0: m(c0 - 180 + 360 * s), lambda s, m=m, w=w, c0=c0: m(c0 - 180 + 360 * s) + w(c0 - 180 + 360 * s), cols=SP(22), rows=(.12, .28, .46, .64, .80, .92), off=o0, relief=lambda s, u, h0=h0, c0=c0: f * (h0 * math.sin(math.pi * clamp(u)) ** .75 - .005 * math.exp(-((u - .5 - .14 * math.sin(rad(2 * (360 * s) + 40))) / .09) ** 2)), edges='tb', th=.008, lip=.014, ramp=SATIN, name='cloak_fold', smooth=74, **W)
    # the collar is wrapped too: two flat turns round the neck, open at the throat
    for c0, z0, o_ in ((-30., .052, .010), (28., .030, .015)):
        q = lambda s, c0=c0, z0=z0: t - z0 * f - .030 * f * dw(c0 - 180 + 360 * s, c0, 60) + Z(b, .004, .018) * dw(c0 - 180 + 360 * s, 180, 70); plate(it, Hull(r), c0 - 180, c0 + 180, q, lambda s, q=q: q(s) - .034 * f, cols=SP(14), rows=(.5,), off=o_, rim='', bevel='tb', edges='tb', th=.006, lip=.012, bind=b.weights, both=False, role='wrap', ramp=SATIN, name='collar_turn', smooth=66)

def hands(b):
    it = new(b, 'Wrapped Bracers', 'hands'); glove(it, b, DARK); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.015, .014), (.05, .0135), (.10, .0115), (.15, .0095), (L - .02, .009))); k = dict(bind=B, role='wrap', smooth=66)
    plate(it, V, 0, 360, .016, L - .008, cols=SP(14), rows=(.25, .5, .75), off=.000, rim='', bevel='tb', edges='tb', lip=.02, th=.005, ramp=DARK, name='bracer', **k)
    # one band wound from the elbow to the wrist in even turns, and a folded cuff at the elbow
    ov = lambda p: p - (J + d * (p - J).dot(d)); spiral(it, V, .064 * f, L - .006 * f, 5, B, ov, o=.0055, start=40.)
    h0, h1 = .012 * f, .060 * f; wv_ = lambda s: .006 * math.sin(math.tau * s)
    plate(it, V, 0, 360, lambda s: h1 - .020 * f + wv_(s), lambda s: h1 + .010 * f + wv_(s), cols=SP(14), rows=(), off=.0105, rim='', bevel='b', edges='b', th=.004, lip=.010, ramp=ASH, name='lining_edge', **k)
    plate(it, V, 0, 360, lambda s: h0 + wv_(s), lambda s: h1 + wv_(s), cols=SP(14), rows=(.15, .5, .85), off=.0140, rim='', bevel='tb', edges='tb', th=.005, lip=.010, ramp=BAND, name='fold', **k)
    V.tuck(it, 'glove', .0, L - .004, .006); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def hip_hull(b):
    if b.k == 0: r = [(.60, .226, .168, .208, 2.3), (.70, .222, .164, .204, 2.3), (.80, .210, .155, .196, 2.3), (.89, .193, .143, .176, 2.3), (.96, .165, .131, .148, 2.3), (1.02, .148, .126, .124, 2.3), (1.07, .143, .124, .113, 2.3)]
    else: r = [(.62, .224, .158, .198, 2.3), (.73, .220, .153, .195, 2.3), (.83, .210, .142, .188, 2.3), (.93, .190, .125, .165, 2.25), (1.00, .155, .111, .128, 2.2), (1.06, .127, .109, .095, 2.2), (1.11, .121, .108, .085, 2.2)]
    return Hull(r)

def wrap_ring(S, zc, ph, am, hf, o):
    """The two edges of a turn round the waist: a ring of constant width that rises and falls once."""
    z = lambda a: zc + am * math.sin(rad(a + ph)); return (lambda t: S(360 * t, z(360 * t) + hf, o)), (lambda t: S(360 * t, z(360 * t) - hf, o))

def legs(b):
    it = new(b, 'Wrapped Skirt', 'legs'); trousers(it, low=-.002, ramp=PANTS); H = hip_hull(b); f = (1., .97)[b.k]; HP = {'Hips': 1}; belt = Z(b, 1.066, 1.110); bb = Z(b, .985, 1.026); W = dict(role='wrap', smooth=64); inner = dict(inside=2, paired=True)
    BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    fw = lambda v: soft((-v.y - .01) / .07); B = lambda v: (lambda w, x: {n: y for n, y in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if y > 1e-4})(mix(.90, 1., fw(v)) * soft((bb + mix(-.01, .01, fw(v)) - v.z) / mix(.21, .15, fw(v))), clamp(.5 + v.x / mix(.18, .15, fw(v))))
    sink = lambda t, d, l: -d * (1 - soft(t * l / .05))       # every layer goes in under the belt over the same 5 cm
    M = lambda v: (lambda w, x: {n: y for n, y in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if y > 1e-4})(mix(.90, 1., fw(v)) * soft((bb + mix(-.01, .01, fw(v)) - v.z) / mix(.21, .15, fw(v))), clamp(.5 + v.x / mix(.26, .15, fw(v))))      # the middle shares both thighs, so the bands stay flat when one leg moves
    out = lambda p: Vector((p.x, p.y, 0)); y = lambda h: HH(b, h); K = dict(rim='', both=False, bind=M, lip=.016, **W)
    # dark inner panel behind the opening
    plate(it, H, line((0, -34), (.7, -30), (1, 4)), line((0, 58), (.7, 54), (1, 22)), bb + .014, y(.700), cols=SP(8), rows=SP(6), off=lambda s, t: -.012 + sink(t, .008, .3), bevel='b', edges='blr', th=.006, ramp=DARK, name='inner', **K)
    # wrapped skirt, right side over left; each side has a slanting second fold from the waist
    wv = lambda s, t: .010 * f * soft((t - .3) / .5) * math.sin(math.tau * (3.2 * s + .15)); lf = lambda t: 34 + 12 * t; hemL = lambda s: y(curve((0, .815), (.3, .735), (.7, .665), (1, .640))(s)); hemR = lambda s: y(curve((0, .625), (.25, .590), (.5, .580), (.72, .600), (.88, .670), (1, .770))(s)); hem_ = lambda a0_, a1_, hm, o_, nc: plate(it, H, a0_, a1_, lambda s: hm(s) + .016, lambda s: hm(s) - .013 * f, cols=SP(nc), rows=(), off=o_, relief=lambda s, t: wv(s, 1.), keep=True, bevel='b', edges='blr', th=.005, ramp=ASH, name='lining_edge', **K)
    plate(it, H, lf, 196, bb + .010, hemL, cols=SP(16), rows=(.14, .30, .48, .66, .84), off=lambda s, t: -.002 + sink(t, .012, .30) + .004 * t, relief=wv, keep=True, bevel='bl', edges='blr', th=.008, ramp=SATIN, name='skirt', **K); hem_(46, 196, hemL, -.0040, 16)
    rf = lambda t: 26 - 30 * t ** 1.2
    plate(it, H, -178, rf, bb + .010, hemR, cols=SP(18), rows=(.12, .26, .42, .58, .74, .88), off=lambda s, t: .004 + sink(t, .012, .30) + .009 * t, relief=wv, keep=True, bevel='br', edges='blr', th=.008, ramp=SATIN, name='skirt', **K); hem_(-178, -4, hemR, .0070, 18)
    plate(it, H, -176, lambda t: 24 - 40 * t, bb + .010, lambda s: y(.735 + .185 * s ** 1.4), cols=SP(16), rows=(.18, .38, .60, .82), off=lambda s, t: .017 + sink(t, .020, .20) + .003 * t, bevel='br', edges='blr', th=.008, ramp=WINE, name='over_fold', **K)
    for a0_, a1_, zA, zB, o_ in ((96, 226, .712, .800, .012), (140, 262, .860, .722, .022)):         # behind: two flat panels, one over the other, each with a slanting hem
        plate(it, H, lambda t, a0_=a0_, q=(1 if zA < zB else 1): a0_ + 10 * t, lambda t, a1_=a1_: a1_ - 34 * t, bb + .010, lambda s, zA=zA, zB=zB: y(mix(zA, zB, s)), cols=SP(10), rows=(.2, .4, .6, .8), off=lambda s, t, o_=o_: o_ + sink(t, .018, .20) + .008 * t + .010 * math.exp(-(((mix(120, 240, s)) - 180) / 24) ** 2) * soft((t - .2) / .4), bevel='blr', edges='blr', th=.008, ramp=WINE if o_ > .02 else SATIN, name='back_panel', **K)
    # three turns round the waist, each on its own slant
    for zc, ph, am, hf, o in ((.980, 200, .010, .024, .0165), (1.050, 20, .008, .026, .0170), (1.016, 110, .013, .028, .0235)):
        E = edges(H, [(a, y(zc) + am * f * math.sin(rad(a + ph))) for a in range(0, 360, 24)], hf * f, o); E = (lambda g: tuple(spline([g_(i / 30) for i in range(30)], True) for g_ in g))(wrap_ring(H, y(zc), ph, am * f, hf * f, o)); ribbon(it, *E, out, BT, 'waist', BAND if zc == 1.016 else SATIN, n=30, th=.007, loop=True); turned(it, *E, out, BT, n=30, loop=True, w=.008 * f, lift=-.001) if zc != .980 else None
    # the knot at the left hip, and the long end that follows the left thigh
    ak = 27; c = H(ak, y(1.012), .034); n = normal(H, ak, y(1.012)); X = U.cross(n).normalized(); kb = BT(c); KB = lambda v: kb; R = .021 * f; KS = 1.60 * f
    # flat and folded: the band comes in from both sides, one wide fold lies slanting over it, and the end comes out below
    kp = lambda x, z_, o: c + X * x * KS + U * z_ * KS + n * (o * KS - 1.3 * x * x)
    ribbon(it, spline([kp(-.066, .016, -.004), kp(-.036, .021, .006), kp(0, .023, .012), kp(.036, .021, .006), kp(.066, .016, -.004)]), spline([kp(-.066, -.024, -.004), kp(-.036, -.016, .006), kp(0, -.015, .012), kp(.036, -.016, .006), kp(.066, -.024, -.004)]), lambda p: n, KB, 'knot', SATIN, n=10, th=.008)
    ribbon(it, spline([kp(-.036, .030, -.006), kp(-.031, .026, .010), kp(-.026, .004, .017), kp(-.016, -.024, .010), kp(-.012, -.036, -.010)]), spline([kp(.010, .040, -.006), kp(.015, .034, .010), kp(.024, .008, .017), kp(.032, -.018, .010), kp(.034, -.032, -.010)]), lambda p: n, KB, 'knot', BAND, n=10, th=.009)
    bl = spline([kp(-.010, .033, .016), kp(-.0085, .021, .0235), kp(-.001, .006, .0265), kp(.0075, -.011, .0225), kp(.011, -.025, .013)])
    for i in range(7): bead(it, bl(i / 6), .0082 * f, KB, False)      # seven ember beads bind it
    zs = c.z - .012
    def front(x, z, o):      # a point in front of the skirt at x; below the hem it hangs straight down
        q, w = 0., 80.; h = max(z, y(.74))
        for _ in range(22): m = (q + w) / 2; q, w = (m, w) if H(m, h).x < x else (q, m)
        p = H(q, h, o); return Vector((x, p.y + .20 * (h - z), z))
    zb = (y(.490), y(.420)); cx = lambda t: mix(c.x + .002, c.x + .026 * f, soft(t * 1.4)); hw = lambda t: f * curve((0, .016), (.10, .032), (.28, .060), (.6, .070), (1, .050))(t)
    e1 = lambda t: front(cx(t) - hw(t), mix(zs, zb[1], t), .024 + .006 * math.sin(math.pi * t)); e2 = lambda t: front(cx(t) + hw(t), mix(zs, zb[0], t), .024 + .004 * math.sin(math.pi * t))
    def SA(v): t = soft((zs - .02 - v.z) / .20); o = {n_: q * (1 - t) for n_, q in kb.items()}; u_ = soft((y(.585) - v.z) / .13); o['LeftUpLeg'] = o.get('LeftUpLeg', 0) + t * (1 - u_); o['LeftLeg'] = t * u_; return {n_: q for n_, q in o.items() if q > 1e-4}
    ribbon(it, e1, e2, lambda p: Vector((.15, -1, 0)), SA, 'sash', BAND, n=18, th=.007, folds=lambda s, t: .010 * f * (1 - soft(t / .55)) * math.cos(math.tau * 1.5 * (s - .5))); turned(it, lambda t: e1(.40 + .60 * t), lambda t: e2(.40 + .60 * t), lambda p: Vector((.15, -1, 0)), SA, w=.011 * f, n=16, lift=-.001)
    # a shorter end behind
    def rear(a, z, o): p = H(a, max(z, y(.70)), o); return Vector((p.x, p.y + .10 * (z - max(z, y(.70))), z))
    BS = lambda v: (lambda w, u_: {n_: q for n_, q in {'Hips': 1 - w, 'LeftUpLeg': w * (1 - u_) * .5, 'RightUpLeg': w * (1 - u_) * .5, 'LeftLeg': w * u_ * .5, 'RightLeg': w * u_ * .5}.items() if q > 1e-4})(.92 * soft((bb - .02 - v.z) / .20), .5 * soft((y(.56) - v.z) / .14)); gw = curve((0, 5), (.2, 10), (.5, 16), (.75, 17), (1, 11))
    g1 = lambda t: rear(182 - gw(t), mix(y(.990), y(.380), t), .014 + .040 * soft(t / .12)); g2 = lambda t: rear(182 + gw(t), mix(y(.990), y(.450), t), .014 + .040 * soft(t / .12)); ribbon(it, g1, g2, lambda p: Vector((0, 1, 0)), BS, 'sash_back', BAND, n=16, th=.007); turned(it, lambda t: g1(.30 + .70 * t), lambda t: g2(.30 + .70 * t), lambda p: Vector((0, 1, 0)), BS, w=.011 * f, n=14, lift=-.001)
    # full trousers with soft folds above the boot
    F = [fold(.52, .008, 60, .08, .05), fold(.68, .012, 100, .060, .05), fold(.83, .016, 60, .055, -.05)]; st = [('LeftUpLeg', t) for t in (.24, .33, .42, .52, .62, .71, .79, .87, .94)] + [('LeftLeg', t) for t in (.0, .055, .11, .165, .23)]
    tube(it, b, st, 16, lambda i, a, u: .0035 + .0055 * soft(u / .34) + .006 * soft((u - .3) / .4) + 1.1 * sum(q(a, u) for q in F) - .010 * soft((u - .84) / .16), 'leg', PANTS, ref=(-1, 0, 0), cap=.13, minx=.004)
    kz = b.J['LeftLeg'].z; Limb(b, ('LeftLeg',), b.J['LeftLeg'], (b.J['LeftFoot'] - b.J['LeftLeg']).normalized(), (0, -1, 0), ((.03, .010), (.12, .009), (.30, .008)), (1, 0, 0), half=.022).tuck(it, 'trousers', .13, .60, .012)
    for p in it.parts:
        if p['name'] == 'trousers': keep = [i for i, q in enumerate(p['f']) if not kz - .06 < sum(p['v'][x].z for x in q) / len(q) < kz + .232]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    it.clear(A.covers(b, 'legs'), only=('trousers', 'leg')); under(it, 'trousers', H, Z(b, .76, .79), 1.2, lambda a, z: False, share=.86, wide=1.5)
    def tb(v):          # near the belt the trousers move with the coat
        t = soft((v.z - Z(b, .74, .77)) / .10); o = {n: x * (1 - t) for n, x in b.weights(v).items()}
        for n, x in B(v).items(): o[n] = o.get(n, 0) + x * t
        return o
    for p in it.parts:
        if p['name'] in ('trousers', 'leg'): p['bind'] = tb
    return it

def feet(b):
    it = new(b, 'Soft Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; f = (1., .94)[b.k]; F, N, hz, arch = shoe(it, b, DARK, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0095, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), ((.03, .013), (.07, .013), (.12, .013), (.18, .013), (.24, .0125), (.30, .012), (L - .075, .0115)), (1, 0, 0), half=.022); k = dict(bind=KN, role='wrap', smooth=62)
    plate(it, G, 180, 540, hs(Z(b, .415, .428)), hs(Z(b, .142, .140)), cols=SP(16), rows=(.15, .3, .45, .6, .75, .9), off=lambda s, t: .001 + .005 * soft((t - .85) / .15), rim='', bevel='b', edges='tb', th=.007, lip=.03, name='shaft', ramp=DARK, **k)
    # a folded cuff, and one band wound in even turns from the knee to the ankle
    ol = lambda p: p - (J + dn * (p - J).dot(dn)); spiral(it, G, hs(Z(b, .392, .408)), hs(Z(b, .150, .148)), 5, KN, ol, o=.0060, start=200., n=14); zt, zb = Z(b, .432, .452), Z(b, .374, .390); plate(it, G, 180, 540, hs(zb) - .012, lambda s: hs(zb) + .011 * f + .008 * math.sin(math.tau * s + 1), cols=SP(16), rows=(), off=.0115, rim='', bevel='b', edges='b', th=.004, lip=.02, ramp=ASH, name='lining_edge', **k)
    plate(it, G, 180, 540, lambda s: hs(zt) + .004 * math.sin(math.tau * s), lambda s: hs(zb) + .008 * math.sin(math.tau * s + 1), cols=SP(16), rows=(.12, .32, .55, .78, .92), off=lambda s, t: .0135 + .003 * t, relief=lambda s, t: .0038 * f * soft((t - .44 - .10 * math.sin(math.tau * s)) / .10), keep=True, rim='', bevel='tb', edges='tb', th=.006, lip=.03, ramp=SATIN, name='cuff', **k)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .98)[b.k]; pt = Z(b, 1.738, 1.692); cy = Z(b, .006, -.016); z = lambda m: pt - (Z(b, 1.745, 1.742) - m) * (1., .985)[b.k]
    # soft leather, close to the head; the tip sinks back and the sides fall in folds onto the scarf
    r = [(z(1.455), Z(b, .150, .141), Z(b, .096, .082), Z(b, .150, .136), 2.0), (z(1.480), Z(b, .145, .137), Z(b, .108, .097), Z(b, .150, .136), 2.0), (z(1.510), Z(b, .138, .132), .118, Z(b, .152, .140), 2.0), (z(1.55), .129, .126, .154, 2.0), (z(1.60), .117, .134, .152, 2.0), (z(1.64), .104, .136, .144, 2.0), (z(1.675), .087, .119, .124, 2.0), (z(1.704), .063, .086, .088, 1.95), (z(1.726), .034, .044, .047, 1.9), (pt, .004, .004, .012, 1.9)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y + .016 * soft((h - z(1.64)) / .10), h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.680); bo = z(1.455)
    op = curve((bo, 60), (z(1.480), 66), (z(1.510), 68), (z(1.55), 62), (z(1.60), 48), (z(1.64), 31), (z(1.662), 17), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.720, 1.702, 1.6801, 1.664, 1.64, 1.61, 1.58, 1.545, 1.510, 1.480))
    ct = Vector((0, cy + .016, pt + .003)); fd = lambda s, t: .010 * f * soft((t - .10) / .18) * (math.exp(-((s - .30 - .30 * t) / .08) ** 2) + .8 * math.exp(-((s - .04 - .30 * t) / .07) ** 2)) + .010 * f * math.exp(-((s - .78) / .055) ** 2) * soft((t - .35) / .2)
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: mix(z(1.462), bo, soft((s - .30) / .5)), cols=(.06, .14, .23, .32, .41, .50, .59, .68, .77, .86, .94), rows=T, off=.004, relief=fd, keep=True, rim='', edges='b', th=.008, lip=.012, bind=HD, center=True, role='wrap', ramp=SATIN, smooth=70, name='hood')
    close_crown(it, 'hood', ct, .018)
    hs = [bo] + [z(q) for q in (1.480, 1.510, 1.545, 1.58, 1.61, 1.64, 1.664, 1.6800)]; P = [S(A0(h), h, .006) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0125 * f, SATIN, HD, 'hood_rim', n=8, flat=.7, up=lambda p: p - Vector((0, cy, p.z)))
    HF = edges(lambda a, h, o=0.: S(a, h, o), [(12, z(1.700)), (34, z(1.714)), (84, z(1.716)), (132, z(1.704)), (154, z(1.668)), (163, z(1.605)), (166, z(1.540)), (168, z(1.478))], lambda t: .017 * f * curve((0, .75), (.3, 1), (.8, 1), (1, .8))(t), .0070, r=.10); oh = lambda p: p - Vector((0, cy, z(1.58)))
    ribbon(it, *HF, oh, HD, 'hood_fold', BAND, n=20, th=.0060, both=True, PROFILE=FLAT); pr = [q + (q - Vector((0, cy, q.z))).normalized() * .003 + Vector((0, .013 * f, .002)) for q in Q]; cord(it, pr, .0062 * f, ASH, HD, 'rim_lining', n=5)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))      # dark lining back to the hairline, and behind the jaw
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * -.006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.010) for j in range(n + 1)] for h in (z(1.480), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['volkhari'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
