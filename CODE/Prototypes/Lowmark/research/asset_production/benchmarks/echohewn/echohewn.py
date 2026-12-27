# Echohewn Mantle benchmark: a stiff mantle, collar and apron over a light split robe. Reference: benchmarks/references/Mage/04 Echohewn mantle.png, build brief: benchmarks/briefs/03_ECHOHEWN.md.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
from plate import Hull, Limb, under, plate, curve, line, soft, clamp, mix
from hide import Norm, Cape, beneath, tube, fold, cord, strip, shoe, seam
ROBE = ('#4a4058', '#6f6286', '#9788b0', '#b9add0'); DARK = ('#332c41', '#4d4362', '#6b5e85', '#8b7ea6'); INNER = ('#241f2f', '#393148', '#50466a', '#6b5e85')
CREAM = ('#85795f', '#b9ac8d', '#e6dcc2', '#f6f0df'); LINING = ('#6d634e', '#9b8f74', '#c9bd9f', '#e6dcc2'); BROWN = ('#2a1c13', '#4a3323', '#6b4b34', '#8f6a4c'); HORN = ('#6a5c44', '#a3936f', '#d8c9a2', '#f3e9cb'); SHADE = ('#17131f', '#221d2d', '#2f283d', '#3f3651')
new = lambda b, n, slot: Worn(b, 'x', 'Echohewn ' + n, slot, 'steel', 12000, metal=HORN, wrap=ROBE); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians
edged = lambda ramp=ROBE, tone=.03: dict(ramp=CREAM, fill=('wrap', dict(ramp=ramp)), rim_tone=tone)
SPLIT = lambda n: tuple(i / n for i in range(1, n))

def on_surface(w, pts, soft_r=0.):
    """Weights w taken at the nearest place on one surface, so both faces of a layer and the layers above and below it move alike."""
    T = KDTree(len(pts))
    for i, g in enumerate(pts): T.insert(g, i)
    T.balance()
    if soft_r:              # even blend over a small area, so painted marks stay straight
        def f(p):
            q = T.find_n(p, 28); d0 = q[0][2]; o = {}; m = 0
            for g, _, d in q:
                k = math.exp(-((d * d - d0 * d0) / soft_r ** 2)); m += k
                for n, x in w(g).items(): o[n] = o.get(n, 0) + x * k
            return {n: x / m for n, x in o.items()}
        return f
    def f(p): q = [(g, 1 / (d + 1e-4) ** 2) for g, _, d in T.find_n(p, 4)]; return w(sum((g * k for g, k in q), Vector()) / sum(k for _, k in q))
    return f

# ---- skirt ----
class Cloth:
    """The skirt surface: a hull with folds that start at the belt or grow toward the hem. All layers share it, so they keep their distance and move alike."""
    def __init__(s, b):
        if b.k == 0: r = [(.14, .350, .206, .376, 2.1), (.25, .334, .194, .344, 2.1), (.36, .312, .181, .304, 2.1), (.50, .276, .164, .252, 2.1), (.64, .240, .154, .214, 2.15), (.76, .216, .146, .190, 2.2), (.86, .194, .138, .177, 2.2), (.94, .168, .130, .157, 2.2), (1.00, .150, .126, .130, 2.2), (1.06, .146, .126, .116, 2.2)]
        else: r = [(.14, .344, .196, .360, 2.1), (.25, .328, .184, .330, 2.1), (.36, .306, .171, .292, 2.1), (.50, .272, .154, .242, 2.1), (.64, .240, .145, .206, 2.1), (.77, .217, .136, .182, 2.15), (.87, .200, .126, .168, 2.15), (.96, .172, .112, .146, 2.15), (1.03, .140, .108, .114, 2.15), (1.10, .124, .110, .090, 2.15)]
        s.H = Hull(r); s.top = Z(b, 1.0, 1.05); s.f = (1., .97)[b.k]
        s.F = [(47, 9, .75), (72, 11, 1.), (101, 12, 1.15), (126, 10, .9), (150, 11, 1.2), (171, 7, .8)]      # hem folds: angle, half width, strength
        s.G = [(118, 5, 1.), (136, 6, 1.3), (157, 5, 1.1), (172, 4, .8), (84, 6, .6)]                          # gathers below the belt that die out by mid thigh
    def drop(s, z): return clamp((s.top - z) / (s.top - .16), 0, 1.1)
    def wave(s, a, z):
        q = abs((a + 180) % 360 - 180); t = s.drop(z); up = 1.35 * t ** 1.7; g = soft(t / .06) * (1 - soft((t - .10) / .38))
        return s.f * (.030 * up * sum(k * math.exp(-((q - c) / w) ** 2) for c, w, k in s.F) + .0100 * g * sum(k * math.exp(-((q - c) / w) ** 2) for c, w, k in s.G))
    def __call__(s, a, z, o=0.): return s.H(a, z, o + s.wave(a, z))
    def at(s, x, z):
        """Angle on the front where the surface is x metres from the middle."""
        lo, hi = 0., 80.
        for _ in range(24):
            m = (lo + hi) / 2
            if s(m, z).x < x: lo = m
            else: hi = m
        return lo

def skirt_bind(b, zt, zb):
    """Skirt cloth hangs from the hips. The middle is carried by both legs together, so the apron and the cream panel keep their width; the sides go with their own leg. The bend at the knee is long and soft, so the layers fold without crossing."""
    kz = b.J['LeftLeg'].z
    def w(p):
        a = .92 * soft((zt - p.z) / (zt - zb)); r = soft((p.y + .03) / .06); lo = soft((zt - .35 - p.z) / .35); s = soft((abs(p.x) - mix(.045 + .040 * lo, .010, r)) / mix(.115, .15, r)); s = .5 + .5 * math.copysign(s, p.x); g = KNEE * soft((kz + .16 - p.z) / .42)
        o = {'Hips': 1 - a, 'LeftUpLeg': a * s * (1 - g), 'LeftLeg': a * s * g, 'RightUpLeg': a * (1 - s) * (1 - g), 'RightLeg': a * (1 - s) * g}; return {k: v for k, v in o.items() if v > 1e-4}
    return w
KNEE = .85
roll = curve((0, 0), (.25, .13), (.5, .42), (.68, .80), (.80, .98), (.87, 1.), (.94, .88), (1, .66), (1.1, .30))      # how far the outer sweep stands off toward its hem: out in a round curve, then in again at the edge

def legs(b):
    it = new(b, 'Robe Skirt', 'legs'); trousers(it, low=-.002, ramp=BROWN); C = Cloth(b); f = C.f; HP = {'Hips': 1}; belt, bb = Z(b, 1.046, 1.094), Z(b, .985, 1.035); top = Z(b, 1.012, 1.062)
    raw = skirt_bind(b, bb - .03, b.J['LeftUpLeg'].z - .20); bd = raw; out = lambda o: (lambda z: .0045 + (o - .0045) * soft((top - .03 - z) / .16)); U_, T_, W0, Y_ = (out(o) for o in (-.030, -.008, .010, .020)); W_ = lambda z: W0(z) + .014 * soft((Z(b, .82, .84) - z) / .25) + .058 * roll((Z(b, .64, .66) - z) / .27); u0 = U_; U_ = lambda z: u0(z) - .020 * soft((Z(b, .70, .72) - z) / .30); LO = .16
    def sheet(a0, a1, zt, zb, o, z=None, **k):
        """A cloth panel: o(z) is the distance from the shared surface, taken at the real height of each point."""
        t0 = zt if callable(zt) else (lambda s: zt); t1 = zb if callable(zb) else (lambda s: zb); S = lambda a, h, q=0.: C(a, h, o(h) + q); k.setdefault('smooth', 62); k.setdefault('th', .004); k.setdefault('bind', bd); return plate(it, S, a0, a1, t0, t1, role='wrap', keep=True, **k)
    RW = (.10, .22, .35, .48, .60, .72, .84, .93)
    # underskirt: a pleated cream panel in front between violet sides, a violet panel with a cream line behind
    pl = line((0, -.012), (.10, .004), (.40, .006), (.46, -.008), (.54, .003), (.90, .004), (1, -.004))
    xw = lambda t: mix(.050, .098 * f, soft(t * 1.1)); zf = lambda t: mix(top, LO, t)
    ca = lambda t: C.at(xw(t), zf(t))
    sheet(0, ca, top, lambda s: LO + .030 * s ** 1.2, U_, cols=(.10, .40, .46, .54, .90), rows=RW, rim='', bevel='b', edges='b', lip=.007, center=True, ramp=CREAM, name='under_front', relief=lambda s, t: soft(t / .12) * pl(s) * (.45 + .95 * t), inside=False)
    sheet(ca, lambda t: 62, top, lambda s: LO + .030 + .055 * s, U_, cols=(.33, .67), rows=RW, rim='', bevel='b', edges='b', lip=.02, ramp=ROBE, name='under_side', relief=lambda s, t: -.003)
    sheet(180, lambda t: 128, top, lambda s: LO + .010 + .075 * s, U_, cols=(.035, .2, .4, .6, .8), rows=RW, rim='', bevel='b', edges='b', lip=.02, center=True, ramp=ROBE, name='under_back', relief=lambda s, t: .004 * (s < .036) - .020 * soft((s - .30) / .2) * soft(t / .3) * (1 - soft((t - .55) / .25)))
    ub = [p for p in it.parts if p['name'] == 'under_back']; uv = [Vector(v) for p in ub for v in p['v']]; uf = []; n0 = 0
    for p in ub: uf += [[n0 + i for i in q] for q in p['f']]; n0 += len(p['v'])
    BV = BVHTree.FromPolygons(uv, uf)
    def over_back(p):           # behind, the tail takes the weights of the underskirt right below it, so the two cannot cross
        k = (.5, .78)[b.k] * soft((p.y - .02) / .06); o = {}; g, _, i, _ = BV.find_nearest(p); q = uf[i]
        for m, x in [(raw(p), 1 - k)] + [(raw(uv[j]), k * c) for j, c in zip(q, poly_3d_calc([uv[j] for j in q], g))]:
            for n, y in m.items(): o[n] = o.get(n, 0) + x * y
        return o
    # coat tail: from a front edge beside the apron round to the rear split
    zs = Z(b, .80, .84); ts = lambda t: mix(top, .22, t); front = lambda t: C.at(mix(.072, .150, soft(t)) * f, ts(t)); rear = lambda t: 179.6 - 19.5 * clamp((zs - ts(t)) / (zs - .24)) ** .9
    hem = curve((0, LO), (.10, .185), (.30, .235), (.55, .225), (.80, .185), (.90, .20), (1, .27)); n = 13
    sheet(front, rear, top, hem, T_, cols=(.05, .12, .20, .29, .38, .47, .56, .65, .74, .83, .91, .96), rows=RW, rim='rb', rw=.0165, rise=.0016, bev=.002, taper=lambda u: .45 + .75 * soft(u * 1.2), edges='lbr', bevel='l', lip=.03, inside=2, back=('wrap', dict(ramp=LINING)), name='tail', th=.007, bind=over_back, **edged())
    # outer sweep: the front edge falls from the belt to a corner, then curves out and back; its rear end runs up into the back
    zc, zl = Z(b, .62, .64), .37; sw = lambda t: C.at(mix(.066, .118, t) * f, mix(top, zc, t)); so = curve((0, zc), (.10, zc - .045), (.25, zc - .110), (.42, zl + .080), (.55, zl + .022), (.67, zl), (.78, zl + .018), (.89, zl + .125), (1, zl + .36))
    sheet(sw, lambda t: 150, top, so, W_, cols=(.105, .19, .28, .38, .47, .55, .63, .71, .79, .87, .94), rows=(.12, .25, .40, .55, .69, .80, .90), rim='lb', rw=.021, rise=.0018, bev=.002, taper=lambda u: .40 + .75 * math.sin(math.pi * clamp(u * .55 + .22)), edges='lbr', bevel='r', lip=.03, inside=2, back=('wrap', dict(ramp=LINING)), name='sweep', th=.007, bind=over_back, **edged())
    # hip yoke: a short layer whose edge runs from the belt down to the hip and up again behind
    yk = lambda s: top - .030 - Z(b, .175, .170) * math.sin(math.pi * clamp(s)) ** 1.15; sheet(26, 148, top, yk, Y_, cols=(.07, .16, .27, .38, .5, .62, .73, .84, .93), rows=(.4, .75), rim='b', rw=.0085, rise=.0016, taper=lambda u: .5 + .6 * math.sin(math.pi * clamp(u)), edges='b', lip=.03, name='yoke', **edged())
    # apron: stiff, with a center flute, tucked behind the belt
    zt, zp = top, Z(b, .59, .60); wd = lambda t: mix(.056, .070, soft(t * 1.3)) * f; ap = lambda t: C.at(wd(t), mix(zt, zp + .045, t)); sheet(0, ap, zt, lambda s: zp + .062 * s, out(.007), cols=(.10, .45, .72), rows=(.2, .4, .6, .8), rim='rb', rw=.0062, rise=.0022, edges='rb', th=.006, lip=.02, center=True, inside=2, back=('wrap', dict(ramp=DARK)), name='apron', relief=lambda s, t: -.0035 * (s < .09) * soft(t / .1) * (t < .86), **edged(DARK), smooth=40)
    # belt: two wrapped layers and a square horn buckle
    B = Hull([(z, C.H.w(z), C.H.f(z), C.H.b(z), C.H.q(z)) for z in (bb - .02, (belt + bb) / 2, belt + .02)]); m = (belt + bb) / 2; q = dict(role='wrap', ramp=DARK, bind=HP, both=False, rim='', smooth=60, th=.006, lip=.012, keep=True); wrap = lambda s, t: .0045 * math.sin(math.pi * clamp(t))
    plate(it, B, -4, 356, belt, lambda s: m - .006 - .010 * math.sin(rad(s * 360)), cols=SPLIT(18), rows=(.33, .67), off=.0140, relief=wrap, bevel='tb', edges='tb', name='belt', **q)
    plate(it, B, -4, 356, lambda s: m + .008 - .010 * math.sin(rad(s * 360)), bb, cols=SPLIT(18), rows=(.33, .67), off=.0175, relief=wrap, bevel='tb', edges='tb', name='belt', **q)
    y = B(0, m, .0255).y; P = [Vector((.036 * f * math.copysign(abs(math.cos(a)) ** .35, math.cos(a)), y - .003, m + .031 * f * math.copysign(abs(math.sin(a)) ** .35, math.sin(a)))) for a in [math.tau * (i + .5) / 16 for i in range(16)]]
    cord(it, P, .0066, HORN, HP, 'buckle', loop=True, n=6, up=lambda p: (0, -1, 0), role='metal'); cord(it, [Vector((-.034 * f, y - .005, m)), Vector((.036 * f, y - .010, m))], .0038, HORN, HP, 'buckle', n=5, role='metal')
    # trousers move with the cloth above the hem, so a raised knee cannot come through
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', C.H, Z(b, .66, .66), 1.2, lambda a, z: False, share=(.74, .66)[b.k], wide=1.6)
    for p in it.parts:
        if p['name'] == 'trousers':
            def tb(v):
                k = soft((v.z - .29) / .16); o = {}
                for w, m in ((raw(v), k), (b.weights(v), 1 - k)):
                    for n, x in w.items(): o[n] = o.get(n, 0) + x * m
                return o
            p['bind'] = tb
    return it

# ---- body ----
def trunk_hull(b):
    if b.k == 0: r = [(1.00, .147, .124, .122, 2.2), (1.05, .141, .121, .110, 2.2), (1.10, .139, .122, .112, 2.2), (1.16, .150, .127, .133, 2.3), (1.22, .166, .131, .156, 2.4), (1.29, .176, .131, .180, 2.5), (1.35, .178, .112, .182, 2.5), (1.42, .160, .080, .168, 2.4)]
    else: r = [(1.03, .139, .107, .100, 2.15), (1.08, .121, .106, .084, 2.15), (1.12, .117, .108, .081, 2.15), (1.17, .128, .119, .093, 2.25), (1.22, .142, .131, .110, 2.35), (1.265, .148, .128, .124, 2.4), (1.31, .146, .106, .127, 2.4), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)
def calm(b, k=1., far=.035):
    """Cloth on the trunk: most of the pull of arms and shoulders goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m; return o
    return w
def cape(b):
    if b.k == 0: return Cape([(.086, 1.478), (.144, 1.468), (.206, 1.457), (.262, 1.424), (.302, 1.352), (.334, 1.268)], [(.104, 1.430), (.142, 1.385), (.176, 1.340), (.199, 1.295), (.208, 1.255), (.208, 1.212)], [(.066, 1.492), (.094, 1.452), (.124, 1.390), (.153, 1.315), (.164, 1.235), (.168, 1.140)], .060)
    return Cape([(.074, 1.424), (.120, 1.412), (.172, 1.399), (.220, 1.370), (.256, 1.308), (.286, 1.236)], [(.088, 1.378), (.124, 1.338), (.164, 1.296), (.186, 1.260), (.190, 1.230), (.186, 1.200)], [(.040, 1.438), (.064, 1.402), (.084, 1.346), (.102, 1.286), (.108, 1.225), (.108, 1.150)], .045)
def drape_bind(b):
    """Mantle cloth: chest near the neck, shoulder bone over the shoulder, and up to a third upper arm at the hem."""
    x0 = b.J['LeftArm'].x; cy = Z(b, .060, .045); CP = cape(b)
    def w(p):
        x = abs(p.x); r = soft((p.y - cy + .03) / .14); q = mix(soft((x - .068) / .135) if b.k == 0 else soft((x - .062) / .150), clamp((x - .02) / (x0 + .09)) ** 1.2, r); u = mix(.80, .50, r) * soft((x - x0 + .01 + .03 * r) / (.13 + .05 * r)); S = 'Left' if p.x > 0 else 'Right'; o = {'Spine2': 1 - q, S + 'Shoulder': q * (1 - u), S + 'Arm': q * u}; return {k: v for k, v in o.items() if v > 1e-4}
    return on_surface(w, [CP(a * 4, h / 24) for a in range(90) for h in range(27)], (0., .028)[b.k])

def torso(b):
    it = new(b, 'Mantle', 'torso'); shirt(it, ramp=ROBE, hem=.028, collar=.002); f = (1., .9)[b.k]; H = trunk_hull(b); hem = Z(b, 1.006, 1.056); CP = cape(b); CN = Norm(CP); J, e = b.J['LeftArm'], b.E['LeftArm']
    # fitted robe body, joined behind; its front edges frame a cream panel
    cap = lambda a: Z(b, 1.268, 1.222) + .085 * f * abs(math.cos(rad(a))) ** 1.1; wp = curve((0, .068 * f), (.45, .056 * f), (1, .044 * f)); xa = lambda x, z: math.degrees(math.atan2(x, H.f(z) * .985)) if 0 else next(a for a in range(0, 80) if H(a, z).x >= x)
    fr = curve(*[(t, xa(wp(t), mix(cap(20), hem, t))) for t in (0, .2, .4, .6, .8, 1)]); q = dict(role='wrap', keep=True, bind=calm(b), smooth=62)
    plate(it, H, 180, lambda t: fr(t) - 1.5, lambda s: cap(180 - s * 160) - .045 * f * soft((s - .72) / .2), hem, cols=(.09, .2, .32, .44, .56, .68, .8, .9), rows=(.2, .4, .6, .8), off=lambda s, t: .0095 - .0050 * soft((t - .74) / .16) * soft((s - .35) / .3) - .0075 * (1 - soft((t - .20) / .22)), relief=lambda s, t: -.0035 * sum(max(0, 1 - abs(s - c) / .03) for c in (.32, .80)), rim='r', rw=.0065, rise=.0014, edges='rb', bevel='b', th=.005, lip=.012, center=True, name='robe', **edged(), **q)
    plate(it, H, 0, lambda t: (fr(t) + 4) * mix(.40, 1, soft((t - .06) / .16)), Z(b, 1.390, 1.340), hem - .004, cols=(.05, .30, .62), rows=(.12, .24, .4, .6, .8), off=lambda s, t: .0045 - .010 * (1 - soft(t / .2)), relief=lambda s, t: -.0035 * (s < .049), rim='', edges='b', th=.005, lip=.012, center=True, ramp=CREAM, name='front_panel', **q)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = calm(b)
    zt, zb = Z(b, 1.445, 1.385), Z(b, 1.27, 1.225)
    for p in it.parts:          # the shirt lies well under the mantle
        if p['name'] == 'shirt':
            for v in p['v']:
                if abs(v.x) < J.x + .03 and zb - .03 < v.z < zt: k = (.018 + .007 * (v.y < CP.cy) + .015 * soft((v.y - CP.cy) / .03) * (1 - soft((abs(v.x) - .092) / .04))) * soft((zt - v.z) / .02) * soft((v.z - zb + .03) / .03); c = Vector((0, CP.cy, v.z)); v -= (v - c).normalized() * k
    for p in [p for p in it.parts if p['name'] == 'shirt']:
        nz = Z(b, 1.47, 1.405); up = [i for i, q in enumerate(p['f']) if all(p['v'][x].z > (nz - .035 if p['v'][x].y > CP.cy - .05 else nz - .15) and abs(p['v'][x].x) < (.125 if p['v'][x].y > CP.cy - .05 else .09) for x in q)]
        it.put(p['v'], [p['f'][i] for i in up], 'wrap', p['bind'], None, False, ramp=CREAM, name='neck', closed=False, smooth=60, tone=-.05); keep = [i for i in range(len(p['f'])) if i not in up]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    for p in it.parts:          # the nape under the collar moves with the collar
        if p['name'] in ('shirt', 'neck'):
            for i, v in enumerate(p['v']):
                if Z(b, 1.39, 1.33) < v.z < Z(b, 1.485, 1.42) and v.y > CP.cy - .01 and abs(v.x) < .13 * f: p.setdefault('over', {})[i] = {'Spine2': 1}; p['v'][i] = v + Vector((-v.x * .10, -.020, 0))
    db = drape_bind(b); sb = calm(b)
    def under_back(v):          # behind, the shirt under the mantle moves with it
        k = soft((v.y - CP.cy + .010) / .04) * soft((v.z - zb) / .05) * (1 - soft((abs(v.x) - J.x - .010) / .05)); o = {}
        for m, q in ((sb(v), 1 - k), (db(v), k)):
            for n, x in m.items(): o[n] = o.get(n, 0) + x * q
        return o
    for p in it.parts:
        if p['name'] in ('shirt', 'robe'): p['bind'] = under_back
    mantle(it, b, f, CP, CN); sleeves(it, b, f)
    d = (e - J).normalized(); cut = .32 * (e - J).length
    for p in it.parts:
        if p['name'] == 'shirt': g = lambda q: all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q); keep = [i for i, q in enumerate(p['f']) if not g(q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 13, calm(b)); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.27, 1.225), lambda a, z: hem - .01 < z < Z(b, 1.21, 1.17), share=.90)
    for p in it.parts:
        if p['name'] == 'shirt': keep = [i for i, q in enumerate(p['f']) if not all(p['v'][x].z < hem + .06 and abs(p['v'][x].x) < .21 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    for p in it.parts:          # the top and back of the shoulder sit lower, so they stay under the mantle when the arm swings
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * (.014 + .008 * (r.y > 0)) * soft((abs(v.x) - J.x + (.055 if r.y < 0 else .085)) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + ((.005, .035)[b.k == 0] if r.y < 0 else .045)) / .025)
    if b.k == 0: beneath([p for p in it.parts if p['name'] == 'shirt'], [p for p in it.parts if p['name'] == 'mantle'], gap=.032, edge=.012, deep=.03)      # on the man the shirt came through the mantle's front in casting
    join(); return it

def mantle(it, b, f, CP, CN):
    bd = drape_bind(b); SP = {'Spine2': 1}
    # one stiff piece, joined behind: closed at the toggle, opening again to a point each side, a deep point at the back
    hm = line((13, .985), (30, .90), (52, .845), (75, .90), (95, .945), (120, .915), (150, .875), (165, .92), (180, 1.0)); fe = line((0, 12), (.42, 1.6), (.50, 1.6), (1, 13)); s_a = lambda s: 180 - s * 167
    plate(it, CN, 180, fe, .06, lambda s: hm(s_a(s)), cols=(.05, .12, .20, .28, .36, .44, .52, .60, .68, .76, .84, .92), rows=(.12, .24, .36, .48, .60, .72, .84, .93), off=lambda s, t: .006 + .004 * t + .007 * soft((s - .72) / .2) * soft((t - .35) / .3), rim='rb', rw=.0088, rise=.0018, bev=.002, taper=lambda u: 1.05, edges='rb', th=.009, lip=.030, inside=2, hollow=.40, back=('wrap', dict(ramp=INNER)), bind=bd, role='wrap', center=True, keep=True, name='mantle', smooth=44, **edged(DARK))
    # collar: stands on the neck base and leans out like two wings
    N = 16; h0 = lambda a: curve((0, .20), (40, .16), (90, .07), (180, .09))(a); zt = lambda a: curve((0, Z(b, 1.500, 1.460)), (32, Z(b, 1.532, 1.490)), (75, Z(b, 1.506, 1.464)), (130, Z(b, 1.530, 1.486)), (180, Z(b, 1.504, 1.460)))(a); cy = Z(b, .030, .012)
    def CS(a, h, o=0.):
        q = abs((a + 180) % 360 - 180); base = CP(a, h0(q)); r = rad(a); w, d = Z(b, .148, .136), (Z(b, .152, .140) if math.cos(r) > 0 else mix(Z(b, .152, .140), Z(b, .140, .135), soft(-math.cos(r)))); tip = Vector((w * math.sin(r), cy - d * math.cos(r), zt(q))); p = base.lerp(tip, 1 - h); n = Vector((math.sin(r), -math.cos(r), -.35)).normalized(); return p + n * (o - .010 * soft((math.cos(r) + .9) / .9) * math.sin(math.pi * clamp(h)))
    ce = curve((0, 37), (.35, 25), (.7, 11), (1, 2)); plate(it, CS, 180, ce, 0, .99, cols=(.12, .25, .38, .5, .62, .74, .87), rows=(.3, .62), off=.010, rim='tr', rw=.0070, rise=.0016, edges='tr', th=.006, lip=0, bind=SP, role='wrap', center=True, name='collar', smooth=44, **edged(DARK))
    A_ = [mix(ce(t), 360 - ce(t), 0) for t in (0,)]; R = [[CS(mix(ce(h) + 1.5, 358.5 - ce(h), j / N), h, .0032) for j in range(N + 1)] for h in (.0, .3, .62, 1.)]; it.put([p for r in R for p in r], [[i * (N + 1) + j, i * (N + 1) + j + 1, (i + 1) * (N + 1) + j + 1, (i + 1) * (N + 1) + j] for i in range(3) for j in range(N)], 'wrap', SP, lambda p: Vector((0, cy, p.z)) - p, False, ramp=INNER, closed=False, name='collar_inner', smooth=60)
    # a small cream collar that follows the neck
    r = [(1.42, .104, .084, .124, 2.1), (1.47, .090, .080, .118, 2.1), (1.525, .080, .076, .104, 2.1)] if b.k == 0 else [(1.36, .088, .074, .092, 2.1), (1.41, .078, .073, .086, 2.1), (1.462, .070, .076, .078, 2.1)]; t = Z(b, 1.505, 1.446)
    plate(it, Hull(r), 0, 180, curve((0, t - .070 * f), (.10, t - .046 * f), (.26, t - .006), (.6, t), (1, t + (.004, .030)[b.k])), t - .10 * f, cols=(.08, .18, .3, .42, .56, .7, .85), rows=(.45,), off=.003, rim='', bevel='t', edges='t', th=.006, lip=.04, bind='skin', center=True, role='wrap', ramp=CREAM, name='under_collar', smooth=66)
    # horn stays: thick end behind the shoulder's crown, tip on the front of the mantle, held by two leather loops
    SB = {'LeftShoulder': 1}; A_, H_ = curve((0, 100), (.35, 80), (.7, 53), (1, 36)), curve((0, .60), (.3, .53), (.7, .56), (1, .70)); rr = lambda t: f * curve((0, .0020), (.07, .0095), (.18, .0185), (.36, .0255), (.58, .0210), (.8, .0125), (1, .0030))(t); n = 14; P = []
    for i in range(n): t = i / (n - 1); P.append(CN(A_(t), H_(t), .007 + rr(t) * .55 + .030 * f * max(0, 1 - t / .26) ** 2) + Vector((0, 0, .010 * f * max(0, 1 - t / .26) ** 2)))
    d0 = (P[0] - P[1]).normalized(); P = [P[0] + d0 * .002 * f] + P; cord(it, P, lambda t: rr(max(0, t * n - 1) / (n - 1)) * (.5 if t == 0 else 1), HORN, SB, 'horn', n=8, both=True, role='metal', tone=.04, up=lambda p: p - Vector((p.x * .5, CP.cy, p.z - .1)))
    for i in (5, 9):
        c = P[i]; d = (P[i + 1] - P[i - 1]).normalized(); x = d.orthogonal().normalized(); y = d.cross(x); R = rr((i - 1) / (n - 1)) + .0022; m = 8; v = [c + d * s * .0065 * f + (x * math.cos(math.tau * j / m) + y * math.sin(math.tau * j / m)) * (R + k) for s, k in ((-1, -.002), (-1, .0018), (1, .0018), (1, -.002)) for j in range(m)]; it.put(v, [[r_ * m + j, r_ * m + (j + 1) % m, (r_ + 1) * m + (j + 1) % m, (r_ + 1) * m + j] for r_ in range(3) for j in range(m)], 'wrap', SB, lambda p, c=c: p - c, True, ramp=BROWN, closed=False, name='stay', smooth=40)
    # toggle and loop
    zc = Z(b, 1.350, 1.310); c = min((CN(0, h / 100, .016) for h in range(10, 90)), key=lambda q: abs(q.z - zc)); cord(it, [c + Vector((x * f, -.002 * (1 - abs(x) / .024), 0)) for x in (-.024, -.017, 0, .017, .024)], lambda t: .0072 * f * (.55 + .45 * math.sin(math.pi * clamp(t)) ** .6), HORN, SP, 'toggle', n=7, role='metal'); cord(it, [c + Vector((.011 * f * math.cos(a), -.004, .017 * f * math.sin(a))) for a in [math.tau * i / 10 for i in range(10)]], .0030, CREAM, SP, 'toggle_loop', loop=True, n=5)

def sleeves(it, b, f):
    J, e, w = b.J['LeftArm'], b.E['LeftArm'], b.E['LeftForeArm']
    F = [fold(.70, .013 * f, 200, .045, -.06), fold(.86, .016 * f, 30, .040, .05)]
    st = [('LeftArm', t) for t in (.32, .40, .50, .62, .76, .89)] + [('LeftForeArm', t) for t in (.0, .12, .24, .36, .48, .58, .66, .72)]; full = curve((0, .004), (.25, .012), (.45, .019), (.62, .026), (.78, .034), (.90, .038), (.96, .030), (1, .010))
    tube(it, b, st, 13, lambda i, a, u: full(u) * f + .014 * f * math.exp(-((u - .88) / .10) ** 2) * (1 - math.cos(rad(a - 0))) * .5 + sum(q(a, u) for q in F), 'sleeve', ROBE, cap=Z(b, .066, .060))
    # turned cream cuff
    d = (w - b.J['LeftForeArm']).normalized(); L = (w - b.J['LeftForeArm']).length; V = Limb(b, ('LeftForeArm',), b.J['LeftForeArm'], d, (1, 0, .3), [(k * L, .012) for k in (.58, .68, .78, .88)]); q = dict(bind={'LeftForeArm': 1}, role='wrap', ramp=CREAM, smooth=60)
    plate(it, V, -180, 180, .64 * L, lambda s: (.835 + .02 * math.cos(rad(s * 360))) * L, cols=SPLIT(14), rows=(.2, .42, .62, .82), off=lambda s, t: .008 + .009 * soft(t / .35) - .017 * clamp((t - .35) / .65), relief=lambda s, t: .0045 * math.sin(math.pi * clamp(t)), keep=True, rim='', bevel='tb', edges='tb', th=.006, lip=.030, name='cuff', **q)
    # stiff outer flap that ends in a point near the elbow
    up = (e - J).normalized(); M = (e - J).length; S = Limb(b, ('LeftArm', 'LeftForeArm'), J, up, (1, 0, .3), [(k * M, .012) for k in (.25, .42, .60, .78, .92, 1.08, 1.20)]); W = lambda t: mix(44, 80, t ** .8)
    plate(it, S, lambda t: -W(t), lambda t: W(t), .42 * M, lambda s: (.84 + .38 * (1 - abs(2 * s - 1)) ** .85) * M, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.2, .4, .6, .8), off=lambda s, t: .004 * f + .032 * f * t, rim='b', bevel='lr', rw=.0065, rise=.0018, edges='lrb', th=.006, lip=.02, bind='skin', role='wrap', keep=True, name='flap', smooth=44, **edged())

# ---- hands, feet, hood ----
def hands(b):
    it = new(b, 'Hand Wraps', 'hands'); ro = dict(ramp=CREAM, smooth=56); zc = b.cut['wrist']; J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), [(L - q, .0045) for q in (.075, .050, .025, .006)]); W = dict(role='wrap', rim='', keep=True, **ro)
    plate(it, V, -180, 180, L - .066, L + .012, cols=SPLIT(12), rows=(.35, .7), off=0., bevel='tb', edges='tb', th=.0035, lip=.02, bind='skin', name='wrap_wrist', **W)
    plate(it, V, -180, 180, lambda s: L - .040 + .012 * math.sin(rad(s * 360)), lambda s: L - .014 + .012 * math.sin(rad(s * 360)), cols=SPLIT(12), rows=(.5,), off=.0030, relief=lambda s, t: .0015, bevel='tb', edges='tb', th=.0035, lip=.01, bind='skin', name='wrap_band', **W)
    hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); n = hand_frame(b)[2]; M = Limb(b, hb, hh, ht - hh, n, [(k * hl, .0046 + .0040 * (k > .6)) for k in (.06, .2, .45, .70, .95)], second=(0, 1, 0), half=.012)
    plate(it, M, -180, 180, -.06 * hl, lambda s: hl * (.86 + .04 * math.cos(rad(s * 360))), cols=SPLIT(14), rows=(.12, .25, .5, .75), off=lambda s, t: -.0055 * (1 - soft((t - .10) / .10)), bevel='b', edges='b', th=.0035, lip=.012, bind='skin', name='wrap_palm', **W)
    plate(it, M, -180, 180, lambda s: hl * (.40 + .20 * math.sin(rad(s * 360))), lambda s: hl * (.64 + .20 * math.sin(rad(s * 360))), cols=SPLIT(14), rows=(.5,), off=.0028, relief=lambda s, t: .0012, bevel='tb', edges='tb', th=.0035, lip=.01, bind='skin', name='wrap_band', **W); return it

def feet(b):
    it = new(b, 'Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, BROWN, ('#1c120c', '#2f1f15', '#463020', '#5f4430'), Z(b, .175, .173), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), [(q, .0105) for q in (L - .200, L - .150, L - .110, L - .075, L - .040)], (1, 0, 0), half=.022); cs = SPLIT(14); k = dict(bind=KN, role='wrap', ramp=BROWN, smooth=62)
    zt = Z(b, .262, .262); plate(it, G, 270, 630, hs(zt), hs(Z(b, .150, .148)), cols=cs, rows=(.35, .7), off=.001, rim='', bevel='', edges='', name='shaft', **k)
    plate(it, G, 270, 630, hs(zt + .006), lambda s: hs(Z(b, .198, .198) - .010 * math.cos(rad(s * 360))), cols=cs, rows=(.2, .5, .8), off=lambda s, t: .008 + .005 * soft(t / .6) - .007 * soft((t - .65) / .35), relief=lambda s, t: .004 * math.sin(math.pi * clamp(t)), keep=True, rim='', bevel='tb', edges='tb', th=.007, lip=.035, name='boot_cuff', **k)
    # a strap over the instep, with a small horn toggle on the outside
    d = F.d0 + Z(b, .112, .106); strip(it, lambda a, h, o=0.: arch(a, h, o), -112, 112, d, d, .020, ('#1c120c', '#38251a', '#553a28', '#80593d'), {'LeftFoot': 1}, off=.0085, n=11, th=.005); c = arch(58, d, .0135); it.stud(c, c - arch(58, d, .0), .0085, .006, 7, 'metal', {'LeftFoot': 1}, ramp=HORN)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .95)[b.k]; pt = Z(b, 1.742, 1.702); cy = Z(b, .006, -.016); z = lambda m: pt - (1.742 - m) * (1., .985)[b.k]; lean = lambda h: .048 * f * clamp((h - z(1.575)) / (pt - z(1.575))) ** 1.4
    r = [(z(1.462), Z(b, .080, .074), Z(b, .078, .064), .080, 2.1), (z(1.480), Z(b, .095, .088), Z(b, .088, .076), .090, 2.1), (z(1.505), Z(b, .121, .115), Z(b, .107, .100), Z(b, .122, .106), 2.1), (z(1.55), .145, .122, Z(b, .142, .134), 2.1), (z(1.60), .126, .126, .134, 2.1), (z(1.64), .103, .130, .114, 2.05), (z(1.677), .076, .118, .090, 2.), (z(1.708), .047, .096, .058, 2.), (z(1.728), .023, .052, .034, 2.), (pt, .002, .002, .016, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy + lean(h) - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.677); bo = z(1.462)
    op = curve((bo, 52), (z(1.480), 60), (z(1.505), 66), (z(1.55), 60), (z(1.60), 49), (z(1.64), 35), (z(1.662), 19), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.728, 1.708, 1.6771, 1.661, 1.64, 1.61, 1.58, 1.545, 1.505, 1.480))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: mix(z(1.490), bo, soft((s - .30) / .5)), cols=(.025, .10, .22, .36, .50, .64, .78, .90), rows=T, off=.004, relief=lambda s, t: (-.003 * (s < .02) * soft(t / .2) + .006 * math.exp(-((s - .12) / .10) ** 2) * soft((t - .55) / .3)), keep=True, rim='', edges='b', th=.006, lip=.012, bind=HD, center=True, role='wrap', ramp=ROBE, smooth=62, name='hood')
    tp = [S(360 * i / 8, z(1.7395), .0045) for i in range(8)]; it.put(tp + [Vector((0, tp[0].lerp(tp[4], .5).y, pt + .006))], [[i, (i + 1) % 8, 8] for i in range(8)], 'wrap', HD, lambda p: p - Vector((0, cy + lean(pt), pt - .1)), False, ramp=ROBE, closed=False, name='hood_tip', smooth=70)
    hs = [bo, z(1.470), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.665), z(1.6769)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0078 * f, CREAM, HD, 'hood_rim', n=6, up=lambda p: p - Vector((0, cy, p.z)))
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.665), 34), (ap, 0))      # dark lining back to the hairline, and behind the jaw
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=SHADE, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.506), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['echohewn'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
