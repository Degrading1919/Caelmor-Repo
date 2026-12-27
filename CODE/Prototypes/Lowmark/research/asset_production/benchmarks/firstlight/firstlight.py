# Firstlight vestments: one pale column with one line of light. Reference: benchmarks/references/Mage/08 Firstlight vestments.png, build brief: benchmarks/briefs/mage/08_FIRSTLIGHT_VESTMENTS.md.
# What makes it its own: no waist. Body and skirt are cut from one surface with the same panels and the same weights, so they meet flush without a belt; one gold line runs from the collar to the hem.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, cord, shoe, seam
from drape import cape_bind, cape_sleeve, pressed
from robe import Robe, robe_bind, high_low
from shell import shell, ring, tight
from mathutils.kdtree import KDTree
CLOTH = ('#8a7c66', '#b3a58c', '#d6cab1', '#eee5d0'); SHADE = ('#6f6250', '#948670', '#b8aa91', '#d6cab1'); GOLD = ('#a8782a', '#d9a846', '#f3cf74', '#fff0b8'); SLEEVE = ('#7d6f5a', '#a4957c', '#c8baa0', '#e2d7c0'); SHOE = ('#7a6c57', '#a09179', '#c4b69b', '#ddd1b9'); SOLE = ('#55493a', '#75674f', '#968770', '#b3a58c'); INK = ('#3a3228', '#51473a', '#6b5f4e', '#85775f')
new = lambda b, n, slot: Worn(b, 'x', 'Firstlight ' + n, slot, 'steel', 9000, metal=GOLD, wrap=CLOTH); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n))
ZS = lambda b: Z(b, 1.030, 1.080)          # here the body piece ends and the skirt piece goes on

def column(b):
    """The one surface of the robe, from the chest to the hem: follows the chest, narrows a little, then widens steadily."""
    if b.k == 0: r = [(.08, .345, .268, .354, 2.2), (.30, .300, .238, .316, 2.35), (.50, .260, .218, .282, 2.35), (.70, .229, .198, .236, 2.35), (.85, .205, .172, .203, 2.35), (.97, .177, .143, .180, 2.2), (1.07, .166, .138, .149, 2.15), (1.16, .165, .138, .149, 2.2), (1.22, .172, .137, .160, 2.3), (1.29, .178, .134, .178, 2.4), (1.35, .178, .112, .180, 2.4), (1.42, .160, .080, .166, 2.3)]
    else: r = [(.08, .336, .258, .346, 2.25), (.30, .290, .230, .308, 2.35), (.50, .250, .209, .276, 2.35), (.70, .219, .187, .240, 2.35), (.83, .205, .164, .216, 2.4), (.93, .178, .138, .194, 2.4), (1.03, .160, .125, .138, 2.15), (1.10, .146, .122, .114, 2.15), (1.17, .143, .127, .109, 2.2), (1.22, .149, .133, .116, 2.3), (1.265, .151, .131, .125, 2.35), (1.31, .146, .108, .126, 2.35), (1.38, .120, .068, .112, 2.2)]
    return Robe(r, ZS(b), .10, deep=0., pinch=0., hand=(.55, .75)[b.k])

EDGE = curve((.08, .172), (.5, .124), (.80, .088), (1.05, .066), (1.18, .066), (1.38, .080))          # half the width of the front panel by height
def fall(b):
    """One set of weights for body and skirt: the hips at the join, the legs below, the chest above."""
    zs = ZS(b); hang = lambda s: robe_bind(b, zs - .03, b.J['LeftUpLeg'].z - .20, front=(0., Z(b, .14, .12)), back=(0., .07), low=(0., Z(b, .23, .19)), even=True, side=(.17, .12, s), knee_z=.06); low = high_low(hang(.08), hang(.62), .38, .62); up = calm(b)
    ease = curve((0, 0), (.9, .71), (1.5, 1.21), (2.8, 2.8), (9, 9))
    def leg(p):          # in front the cloth passes slowly from one leg to the other: any faster and the panel turns over on itself when the legs close
        e = EDGE(p.z) * (1., .93)[b.k]; k = soft((-p.y - .02) / .06) * soft((zs - p.z) / .20); x = abs(p.x); return low(Vector((math.copysign(mix(x, ease(x / e) * e, k), p.x), p.y, p.z)))
    def w(p):
        u = soft((p.z - zs) / .16); o = {}
        for m, q in ((leg(p), 1 - u), (up(p), u)):
            for n, x in m.items(): o[n] = o.get(n, 0) + x * q
        return {n: x for n, x in o.items() if x > 1e-4}
    return w

def panels(b, C, top, hem, skirt=False):
    """Layers for tools/shell.py between two heights: the robe with its long folds, a wide panel in front and behind, and the line of light in its groove. The body and the skirt call it with their own heights and get the same edges."""
    f = C.f; zs = ZS(b); g = lambda z: soft((Z(b, 1.14, 1.18) - z) / .85); lap = (lambda z: -.0008 - .009 * soft((z - zs - .004) / .004)) if skirt else (lambda z: 0.); X = EDGE; f_ = (1., .93)[b.k]
    fa = lambda z: C.at(X(z) * f_, z); ba = lambda z: C.at(X(z) * f_ * 1.05, z, back=True)
    deep = lambda z: soft((.70 - z) / .48); F = ((50, 14, .020), (84, 9, -.034), (106, 14, .018), (132, 10, -.024))          # long folds: angle, half width, depth at the hem
    wo = lambda z: 1.5 + 15. * soft((1.20 - z) / .75)          # width of the shaded bottom of the two deep folds, in degrees: opens toward the hem
    def folds(a, z): q = abs(a); return deep(z) * sum(k * math.exp(-((q - c) / w) ** 2) for c, w, k in F) - (.012 * soft((1.14 - z) / .2) + .034 * soft((.84 - z) / .45)) * (1 - soft((q - fa(z) - wo(z)) / 15)) - (.006 * soft((1.12 - z) / .2) + .034 * soft((.72 - z) / .40)) * (1 - soft((ba(z) - q - wo(z)) / 15))          # beside each panel the cloth drops into one deep fold
    tz = top if callable(top) else (lambda a: top); hz = [hem + .0, *[h for h in (.16, .24, .32, .40, .46, .52, .58, .64, .70, .76, .82, .88, .94, 1.0, 1.08, 1.16, 1.24, 1.31) if hem + .03 < h]]
    def ends(): t = tz(nrm(e[-1])); return [(a, hem) for a in e] + [(e[-1], h) for h in hz if hem + .01 < h < t - .02] + [(a, tz(nrm(a))) for a in e[::-1]]          # the upright end needs points too, or the cloth cannot bend there and shows a slit
    def strip(a0, a1, zt): H = [h for h in hz if h < zt - .02] + [zt]; return [(a0(h), h) for h in H[::-1]] + [((a0(hem) + a1(hem)) / 2, hem)] + [(a1(h), h) for h in H]
    q = [-180 + 7.5 * i for i in range(48)]; e = [a - 360 for a in q if a > 140] + q + [a + 360 for a in q if a < -140]; nrm = lambda a: (a + 180) % 360 - 180
    MC = (38, 44, 50, 56, 61, 66, 70, 74, 77, 80, 83, 86, 90, 94, 100, 106, 113, 119.5, 125.3, 130.7, 136.4, 143.2, 151); FC = MC if skirt else (50, 80, 106, 132); mark = [[(a, h) for a in sorted({-180, -165, -20, -10, 0, 10, 20, 165, 180, *MC, *[-c for c in MC]})] for h in ((zs - .035, zs - .012, zs, zs + .004, zs + .008) if skirt else (zs, zs + .012, zs + .035))]          # both pieces have the same points along the join
    zt = min(tz(0), Z(b, 1.36, 1.31)); wide = lambda a, z: (C(a + .5, z) - C(a - .5, z)).length
    def runs(c, s):          # an upright guide line, broken where it would touch a fold: a line along a layer's edge leaves a slit in the cloth
        o = [[]]
        for h in hz:
            if h >= min(tz(c), 1.2): break
            if fa(h) + wo(h) + 2.5 < c < ba(h) - wo(h) - 2.5: o[-1].append((s * c, h))
            elif o[-1]: o.append([])
        return [r for r in o if len(r) > 1]
    down = [r for c in FC for s in (1, -1) for r in runs(c, s)]
    edge_ = CLOTH; o0 = lambda z: -.013 * soft((.68 - z) / .45) + lap(z); o1 = lambda z: .007 + .024 * g(z) + lap(z); L = [dict(name='robe', path=ends(), off=o0, relief=folds, lines=mark + down + [[(fn(h) * k_, h) for h in hz if h < zt - .02] for fn in (fa,) for k_ in (.2, .4, .6, .8, -.2, -.4, -.6, -.8)] + [[(s * (180 - (180 - ba(h)) * k_), h) for h in hz if h < zt - .02] for s in (1, -1) for k_ in (.25, .5, .75)], plain=skirt, ramp=CLOTH, smooth=50), dict(name='front', path=strip(lambda z: -fa(z), fa, zt), off=o1, ramp=CLOTH, wall_ramp=edge_, smooth=45), dict(name='back', path=strip(ba, lambda z: 360 - ba(z), zt), off=o1, ramp=CLOTH, wall_ramp=edge_, smooth=45)]
    for a0, a1 in ((fa, lambda z: fa(z) + wo(z)), (lambda z: -fa(z) - wo(z), lambda z: -fa(z)), (lambda z: ba(z) - wo(z), ba), (lambda z: -ba(z), lambda z: -ba(z) + wo(z))): L.insert(1, dict(name='fold', path=strip(a0, a1, zt - .03), off=o0, relief=folds, ramp=INK, wall_ramp=edge_, smooth=60))
    for c in (0, 180):
        for n, w_, o, r in (('groove', .0088, -.0025, SHADE), ('light', .0042, .0025, GOLD)): L.append(dict(name=n, path=strip(lambda z: c - w_ / wide(c, z), lambda z: c + w_ / wide(c, z), zt), off=lambda z, o=o: o1(z) + o, ramp=r, smooth=45))
    def lining(a, z): q = abs(nrm(a)); return (o1(z) if q < fa(z) - .4 or q > ba(z) + .4 else o0(z) + folds(a, z)) - .011          # the inside follows the cloth, so the hem is thin when a foot lifts it
    return L, lining

def cape(b):
    if b.k == 0: return Cape([(.092, 1.472), (.148, 1.464), (.212, 1.446), (.267, 1.408), (.305, 1.342), (.329, 1.255), (.340, 1.17)], [(.106, 1.430), (.142, 1.388), (.172, 1.344), (.193, 1.302), (.204, 1.262), (.211, 1.200), (.214, 1.12)], [(.068, 1.494), (.094, 1.454), (.121, 1.398), (.142, 1.325), (.152, 1.255), (.157, 1.175), (.160, 1.10)], .060, q=2.15)
    return Cape([(.078, 1.420), (.122, 1.410), (.176, 1.394), (.224, 1.360), (.258, 1.304), (.281, 1.224), (.291, 1.15)], [(.089, 1.379), (.123, 1.341), (.160, 1.300), (.181, 1.266), (.188, 1.236), (.190, 1.190), (.191, 1.12)], [(.042, 1.440), (.064, 1.404), (.082, 1.351), (.097, 1.293), (.105, 1.242), (.110, 1.180), (.112, 1.11)], .045, q=2.15)
def level(it, b):
    """The shared painter lightens each piece from bottom to top. Body and skirt are one robe, so both get the gradient of the whole."""
    V = [v.z for p in it.parts for v in p['v']]; lo, hi = min(V), max(V); g0, g1 = .10, Z(b, 1.51, 1.45)
    for p in it.parts: p['vt'] = [.10 * ((v.z - g0) / (g1 - g0) - (v.z - lo) / (hi - lo)) for v in p['v']]
    return it
def calm(b, k=1., far=.035):
    """Cloth on the trunk: most of the pull of the arms goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m; return o
    return w
def press(ps, high, gap, reach=5):
    """Press layers down below the cape, and let the dent run out over the neighbouring points, so no notch is left at the cape's edge. All layers go down together, so none opens beside the next."""
    v0 = [v.copy() for p in ps for v in p['v']]
    for p in ps: beneath([p], high, gap=gap, edge=.012, deep=.015 + gap)
    D = [a - b for a, b in zip([v for p in ps for v in p['v']], v0)]; nb = [set() for _ in v0]; n = 0
    for p in ps:
        for q in p['f']:
            for i, x in enumerate(q): nb[n + x].add(n + q[i - 1]); nb[n + q[i - 1]].add(n + x)
        n += len(p['v'])
    T = KDTree(len(v0))
    for i, v in enumerate(v0): T.insert(v, i)
    T.balance(); near = [[j for _, j, _ in T.find_range(v, .009)] for v in v0]
    for i, g in enumerate(near): nb[i].update(g)
    for _ in range(reach): D = [max([d] + [D[j] * (.72 if (v0[i] - v0[j]).length > .009 else 1.) for j in nb[i]], key=lambda q: q.length) for i, d in enumerate(D)]
    D = [d * (1 - .85 * (1 - soft((abs(v.x) - .05) / .05)) * soft((-v.y - .02) / .04)) for d, v in zip(D, v0)]          # in front there is room under the yoke; pressed deeper, the chest would come through
    n = 0
    for p in ps: p['v'] = [a + d for a, d in zip(v0[n:], D[n:n + len(p['v'])])]; n += len(p['v'])
def torso(b):
    it = new(b, 'Robe', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); C = column(b); H = C.H; zs = ZS(b); K_ = cape(b); CN = Norm(K_); J, e = b.J['LeftArm'], b.E['LeftArm']; vb = calm(b); cb0 = cape_bind(b, K_, arm=.44, back=.56, start=.125)
    def cb(p):          # in front the yoke stays more with the chest, or it folds over itself when an arm crosses
        x = abs(p.x); t = .66 * soft((x - .01) / .07) * (1 - soft((p.y - K_.cy + .02) / .08)) * (1 - soft((x - J.x - .03) / .09)); t += .75 * soft((p.y - K_.cy - .02) / .08) * (1 - soft((x - .13) / .10)); o = {n: q * (1 - t) for n, q in cb0(p).items()}; o['Spine2'] = o.get('Spine2', 0) + t; return {n: q for n, q in o.items() if q > 1e-4}
    cb = pressed(CN, cb, u1=1.25)
    # the body: the upper end of the one robe
    top = lambda a: Z(b, 1.285, 1.240) + .100 * f * abs(math.cos(rad(a))) ** .9
    n0 = len(it.parts); shell(it, C, fall(b), Z(b, 1.40, 1.35), panels(b, C, top, zs)[0], step=(7.5, .045), inner_to=-1., seg_=.06); body = it.parts[n0:]
    # yoke: one smooth piece that dips to a soft point in front and behind and flows down over the shoulders
    def low(zf):
        def g(a):
            u, w = 0., 1.2
            for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > zf(a) else (u, m)
            return u
        return g
    HU = .30; CP = lambda a, h, o=0.: CN(a % 360, -h / HU, o); hm = curve((0, Z(b, 1.250, 1.254)), (8, Z(b, 1.258, 1.260)), (26, Z(b, 1.286, 1.280)), (48, Z(b, 1.300, 1.289)), (70, Z(b, 1.270, 1.272)), (90, Z(b, 1.240, 1.254)), (110, Z(b, 1.262, 1.268)), (134, Z(b, 1.286, 1.272)), (156, Z(b, 1.276, 1.270)), (172, Z(b, 1.258, 1.262)), (180, Z(b, 1.250, 1.254)))
    g_ = low(lambda a: hm(min(abs(a), 360 - abs(a)))); hem = lambda a: -HU * g_(abs(a)); wd = lambda c, h: (CP(c + .5, h) - CP(c - .5, h)).length; LG = []; pts = {-180 + 8. * i for i in range(45)}; oy = lambda h: .009 + .005 * soft(-h / .25)
    for c in (0, 180):
        hs = [-.012, -.04, -.08, -.12, -.16, -.20, -.24]; hs = [h for h in hs if h > hem(c) + .012 and (c or h < -.05)]
        for n, w_, o, r in (('groove', .0088, -.0025, SHADE), ('light', .0042, .0025, GOLD)):
            k = w_ / wd(c, hem(c)); pts |= {-k, k} if c == 0 else {-180 + k, 180 - k}; q = lambda h: w_ / wd(c, h); LG.append(dict(name='yoke_' + n, path=[(c - q(h), h) for h in hs] + [(c - k, hem(k if c == 0 else 180 - k)), (c, hem(c)), (c + k, hem(k if c == 0 else 180 - k))] + [(c + q(h), h) for h in hs[::-1]], off=lambda h, o=o: oy(h) + o, ramp=r, smooth=60))
    shell(it, CP, cb, -.012, [dict(name='yoke', path=ring(hem, -.012, pts=sorted(pts)), off=oy, ramp=CLOTH, smooth=60)] + LG, step=(8, .04), inner=lambda h: .0, inner_ramp=CLOTH, inner_to=9., seg_=.05)
    # collar: grows out of the yoke in one soft curve, stands low and is open in front; the line of light forks along its two edges
    tz = curve((0, Z(b, 1.488, 1.430)), (40, Z(b, 1.500, 1.442)), (110, Z(b, 1.506, 1.448)), (180, Z(b, 1.514, 1.456))); w, d0, d1 = Z(b, .106, .094), Z(b, .100, .088), Z(b, .112, .092); cy = Z(b, .012, .000)
    def bez(a, h, o=0.):
        q = min(abs((a + 180) % 360 - 180), 180); r = rad(a); B, M = K_(a, .26), K_(a, .03); dd = mix(d0, d1, soft(.5 - .5 * math.cos(r))); T = Vector((w * math.sin(r), cy - dd * math.cos(r), tz(q))); M = M.lerp(Vector((T.x * .97, T.y, M.z)), .45); t = 1 - h; p = B * (1 - t) ** 2 + M * 2 * t * (1 - t) + T * t * t; n = Vector((math.sin(r), -math.cos(r), .4)).normalized(); return p + n * o
    CS = Norm(bez, lambda p: Vector((0, cy, p.z - .06))); op = curve((0, 30), (.35, 19), (.7, 5.5), (.9, 1.6), (1, .7))
    plate(it, CS, 180, op, 0, 1, cols=(.08, .18, .30, .42, .54, .66, .78, .88, .95), rows=(.15, .32, .5, .68, .85), off=lambda s, t: mix(.006, .0165, soft((t - .45) / .55)) + .006 * math.sin(math.pi * clamp((t - .4) / .6)), rim='r', rw=.0065, rise=.0022, bev=.0014, edges='tr', bevel='', th=.007, lip=.03, center=True, bind=cb, role='wrap', ramp=GOLD, rim_tone=0., fill=('wrap', dict(ramp=CLOTH)), back=('wrap', dict(ramp=SHADE)), name='collar', smooth=66)
    k_ = lambda t: 1.75; plate(it, CS, lambda t: 180 - k_(t), lambda t: 180 + k_(t), .01, 1, cols=(.5,), rows=(.2, .4, .6, .8), off=lambda s, t: mix(.006, .0155, soft((t - .45) / .55)) + .0025, rim='', bevel='', edges='', both=False, bind=cb, role='wrap', ramp=GOLD, name='light')
    if b.k == 0: r = [(1.42, .104, .084, .124, 2.1), (1.47, .090, .080, .118, 2.1), (1.525, .080, .076, .104, 2.1)]
    else: r = [(1.36, .088, .074, .092, 2.1), (1.41, .078, .073, .086, 2.1), (1.462, .070, .076, .078, 2.1)]
    t0 = Z(b, 1.488, 1.430); NH = Hull(r); plate(it, NH, 0, 180, curve((0, t0 - .075 * f), (.14, t0 - .046 * f), (.34, t0 - .010), (.6, t0), (1, t0 + .004)), t0 - .10 * f, cols=SP(8), rows=(.4,), off=.003, rim='', bevel='t', edges='t', th=.006, lip=.05, bind='skin', center=True, role='wrap', ramp=SHADE, name='under_collar', smooth=66)
    # sleeves: slim at the top, full and round below the elbow, gathered in on the forearm
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; n_ = 16; wb, sb = cape_sleeve(b, vb, cb, J, d, cut)
    def raised(w):          # the cloth under the arm goes with the arm, so it does not hang down as a pocket when the arm is raised
        def g(p):
            q = Vector((abs(p.x), p.y, p.z)) - J; h = q.dot(d); r = q - d * h; k = .85 * soft((-r.z - .005) / .03) * soft((h - .01) / .05) * soft((abs(p.x) - J.x + .02) / .04); o = {n: x * (1 - k) for n, x in w(p).items()}; n = 'LeftArm' if p.x > 0 else 'RightArm'
            if h > .5 * L: return w(p)
            o[n] = o.get(n, 0) + k; return o
        return g
    wb, sb = raised(wb), raised(sb)
    st = [('LeftArm', t) for t in (.32, .42, .54, .66, .78, .90)] + [('LeftForeArm', t) for t in (.0, .10, .20, .29, .36, .41, .45)]; gr = (.008, .010, .012, .015, .017, .023, .029, .036, .043, .048, .043, .022, .005)
    tube(it, b, st, n_, lambda i, a, u: (gr[i] + .12 * gr[i] * math.cos(rad(a)) - .0030 * (i in (10, 11)) * (round(a / 22.5) % 2)) * f, 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5, smooth=70, bind=sb)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, n_, wb); it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, zs - .09, Z(b, 1.285, 1.245), lambda a, z: zs + .03 < z < Z(b, 1.23, 1.19), share=.84, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # nothing under the lower body, and the shoulder sits lower under the yoke
        if p['name'] == 'shirt': keep = [i for i, q in enumerate(p['f']) if not all(p['v'][x].z < zs + .07 and abs(p['v'][x].x) < .21 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('yoke'); gore(it, b, H, vb, CLOTH, Z(b, 1.225, 1.190), off=lambda s, t: -.014 - .022 * soft((t - .35) / .4), wide=Z(b, 1.07, 1.12), much=.7, covered=lambda a, z: zs + .01 < z < Z(b, 1.265, 1.222) + .100 * f * abs(math.cos(rad(a))) ** .9); beneath(N('gore'), cp, gap=.052, edge=.012, deep=.060); beneath(N('shirt'), cp, gap=.050, edge=.012, deep=.064)
    press(body, cp, .046, 2)
    for p in N('shirt', 'gore'): p['ao'] = .15          # it shows under a raised arm
    join(); return level(it, b)

def hands(b):
    """The lower sleeve: smooth and fitted from the gather to the palm, with two faint folds. The fingers are bare, so the skin that is not covered has to stay visible."""
    it = new(b, 'Lower Sleeves', 'hands'); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.055, .0115), (.09, .0105), (.13, .0090), (L - .06, .0070), (L - .006, .0062))); W = dict(role='wrap', rim='', keep=True, ramp=SLEEVE, smooth=70, bind='skin'); h0 = .060 * f; fo = lambda s, t: sum(.0020 * math.exp(-((t - c - .06 * math.sin(rad(s * 360 + ph))) / .060) ** 2) for c, ph in ((.52, 40), (.74, 200)))
    plate(it, V, -180, 180, h0, L + .010, cols=SP(14), rows=(.12, .25, .36, .44, .52, .60, .68, .76, .84, .92), off=0., relief=fo, bevel='t', edges='tb', th=.004, lip=.02, name='lower_sleeve', **W)
    hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); m = hand_frame(b)[2]; M = Limb(b, hb, hh, ht - hh, m, [(k * hl, .0050 + .0036 * (k > .6)) for k in (.06, .2, .45, .70, .95)], second=(0, 1, 0), half=.012)
    plate(it, M, -180, 180, -.06 * hl, lambda s: hl * (.66 + .05 * math.cos(rad(s * 360))), cols=SP(14), rows=(.12, .25, .5, .75), off=lambda s, t: -.0055 * (1 - soft((t - .10) / .10)), bevel='b', edges='b', th=.0035, lip=.012, name='palm', **W); return it

def legs(b):
    """The lower part of the same robe: the panels go on from the body without a break."""
    it = new(b, 'Robe Skirt', 'legs'); C = column(b); zs = ZS(b); top = zs + .045
    L, lining = panels(b, C, top, Z(b, .100, .100), skirt=True); shell(it, C, fall(b), top, L, step=(6., .050), under=lining, inner_ramp=CLOTH, seg_=.06)
    # trousers: they follow the leg itself, in the color of the cloth, so a raised thigh that presses against the robe reads as cloth lying tight over the leg
    tight(it, b, lambda n, r: trousers(it, off=.004, low=-.002, ramp=r), ((SHADE, 0., .26), (CLOTH, .26, zs - .01)), A.covers(b, 'legs'), slim=lambda z: .013 - .010 * soft((z - .42) / .12))
    for p in it.parts:
        if p['name'] == 'trousers': p['ao'] = .06          # where they show, they read as the robe
    return level(it, b)

def feet(b):
    it = new(b, 'Pale Shoes', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, SHOE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0060, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), [(q, .0036) for q in (L - .200, L - .150, L - .110, L - .075, L - .040)], (1, 0, 0), half=.022); plate(it, G, 270, 630, hs(Z(b, .240, .236)), hs(Z(b, .146, .144)), cols=SP(14), rows=(.2, .4, .6, .8), off=lambda s, t: .004 + .002 * (1 - t), rim='', bevel='tb', edges='tb', th=.007, lip=.04, name='shaft', bind=KN, role='wrap', ramp=SHOE, smooth=70)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1.01, .965)[b.k]; pt = Z(b, 1.742, 1.690); cy = Z(b, .006, -.016); z = lambda m: pt - (1.736 - m) * (1.01, .985)[b.k]
    # smooth and tall: wide where it rests on the shoulders, one even curve up to the point
    r = [(z(1.462), Z(b, .114, .106), Z(b, .086, .074), Z(b, .124, .112), 2.1), (z(1.480), Z(b, .134, .126), Z(b, .104, .094), Z(b, .146, .132), 2.1), (z(1.505), Z(b, .147, .139), Z(b, .118, .111), Z(b, .160, .147), 2.1), (z(1.535), .148, .126, Z(b, .164, .154), 2.1), (z(1.57), .140, .131, Z(b, .159, .152), 2.1), (z(1.61), .125, .133, .150, 2.1), (z(1.645), .106, .131, .137, 2.1), (z(1.675), .085, .121, .119, 2.05), (z(1.702), .061, .100, .096, 2.), (z(1.724), .034, .066, .064, 2.), (pt, .0004, .0006, .0008, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.462)
    op = curve((bo, 46), (z(1.480), 54), (z(1.505), 60), (z(1.55), 57), (z(1.60), 47), (z(1.64), 34), (z(1.660), 20), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.724, 1.702, 1.6751, 1.659, 1.64, 1.615, 1.59, 1.565, 1.54, 1.515, 1.490, 1.475))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, bo, cols=(.10, .22, .35, .50, .64, .78, .90), rows=T, off=.004, keep=True, rim='', edges='b', th=.007, lip=.012, bind=HD, center=True, role='wrap', ramp=CLOTH, smooth=72, name='hood')
    # the line of light goes over the crown to the lower edge behind
    cord(it, [S(0, z(q), .0040) for q in (1.679, 1.690, 1.702, 1.714, 1.724)] + [S(180, pt - .0008, .0045)] + [S(180, z(q), .0040) for q in (1.724, 1.714, 1.702, 1.688, 1.675, 1.66, 1.645, 1.61, 1.57, 1.535, 1.505, 1.490, 1.480, 1.464)], .0036, GOLD, HD, 'light', n=6, up=lambda p: p - Vector((0, cy, z(1.60))), tone=0.)
    hs = [bo, z(1.473), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0062 * f, CLOTH, HD, 'hood_rim', n=7, up=lambda p: p - Vector((0, cy, p.z)), tone=.0)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); close_crown(it, 'hood', S(0, pt), .012); return it

A.SETS['firstlight'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
