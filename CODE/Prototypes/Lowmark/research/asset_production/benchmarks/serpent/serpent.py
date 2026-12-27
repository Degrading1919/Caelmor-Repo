# Stillwater Serpent benchmark: broad hide scales over dark cloth. Reference: benchmarks/references/Ranged/04 Stillwater serpent.png, build brief: benchmarks/briefs/02_STILLWATER_SERPENT.md.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix
from hide import beneath, Norm, Cape, leaf, scale, tube, fold, cord, strip, strap, land, shoe
HIDE = ('#13282b', '#1e4346', '#2c5f60', '#4b8580'); DEEP = ('#0f2023', '#183639', '#234c4e', '#3b6c69'); PALE = ('#5c6a54', '#8c9d80', '#b9c9a8', '#dde7cd'); BELLY = ('#4d5b47', '#728268', '#97a885', '#b9c9a8')
LIT = ('#2c5f60', '#4b8580', '#6b9f96', '#94bdb2'); CLOTH = ('#101314', '#1b2021', '#282f2e', '#414a47'); BROWN = ('#1c120c', '#38251a', '#553a28', '#80593d'); REED = ('#46321a', '#76582f', '#a3824c', '#ccb07a'); SILVER = ('#4a5358', '#7f8b90', '#aeb9bc', '#e0e6e6'); GLASS = ('#2f5a4a', '#5d927a', '#93c3a5', '#d3eeda')
new = lambda b, n, slot: Worn(b, 'x', 'Stillwater Serpent ' + n, slot, 'steel', 12000, metal=SILVER); Z = lambda b, m, f: (m, f)[b.k]
pale = lambda ramp=HIDE: dict(ramp=PALE, fill=('wrap', dict(ramp=ramp)), rim_tone=.04)

def cape(b):
    if b.k == 0: return Cape([(.092, 1.478), (.145, 1.462), (.200, 1.447), (.243, 1.405), (.272, 1.345), (.292, 1.275)], [(.107, 1.430), (.143, 1.385), (.180, 1.340), (.206, 1.290), (.214, 1.240), (.208, 1.190)], [(.066, 1.492), (.086, 1.455), (.112, 1.405), (.125, 1.345), (.128, 1.275), (.112, 1.195)], .060)
    return Cape([(.080, 1.424), (.122, 1.406), (.164, 1.390), (.203, 1.352), (.230, 1.302), (.250, 1.245)], [(.091, 1.378), (.126, 1.338), (.169, 1.296), (.191, 1.255), (.192, 1.210), (.183, 1.165)], [(.040, 1.438), (.056, 1.404), (.068, 1.356), (.076, 1.306), (.074, 1.255), (.058, 1.195)], .045)

def trunk_hull(b):
    if b.k == 0: r = [(1.00, .147, .124, .122, 2.2), (1.05, .141, .121, .110, 2.2), (1.10, .139, .122, .112, 2.2), (1.16, .150, .127, .133, 2.3), (1.22, .166, .131, .156, 2.4), (1.29, .176, .131, .180, 2.5), (1.35, .178, .112, .182, 2.5), (1.42, .160, .080, .168, 2.4)]
    else: r = [(1.03, .139, .107, .100, 2.15), (1.08, .121, .106, .084, 2.15), (1.12, .117, .108, .081, 2.15), (1.17, .128, .119, .093, 2.25), (1.22, .142, .131, .110, 2.35), (1.265, .148, .128, .124, 2.4), (1.31, .146, .106, .127, 2.4), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)

def calm(b, k=1., far=.035):
    """Weights for cloth on the trunk: most of the pull of arms and shoulders goes to the chest, so the vest does not wrinkle or tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m; return o
    return w

def torso(b):
    it = new(b, 'Body Armor', 'torso'); shirt(it, ramp=CLOTH, hem=.028, collar=.004); f = (1., .9)[b.k]; H = trunk_hull(b); hem = Z(b, 1.040, 1.082); C = cape(b); CN = Norm(C)
    # vest: strips that climb round the trunk toward the left, each laid over the one below
    k = .00158 * f; swell = lambda a: .5 + .5 * math.cos(rad(a - 14)); helix = lambda c, w=0.: (lambda a: c + k * a + .010 * f * math.sin(rad(2 * a)) + w * f * swell(a)); z0 = Z(b, 1.040, 1.082); cap = lambda a: Z(b, 1.278, 1.232) + (.142 if math.cos(rad(a)) > 0 else .085) * f * abs(math.cos(rad(a))) ** .9; turn = k * 360
    E = [c * f + z0 for c in (.085, .190, .290, .365, .475)]; E.append(E[0] + turn); W = (-.014, .020, .010, .050, -.050, -.014); over = .016
    VS = []
    for i in range(5):
        nv = len(it.parts); lo, hi = helix(E[i], W[i]), helix(E[i + 1], W[i + 1]); L = lambda a: max(lo(a), hem + .013); T = lambda a: min(hi(a) + (.034 if b.k == 0 and i == 1 else over), cap(a)); ok = [a for a in range(-540, 541, 5) if min(hi(a) + over, cap(a)) - L(a) > .022]; a0, a1 = min(ok), max(ok); n = max(4, round((a1 - a0) / 20)); ramp = BELLY if i == 0 else DEEP if i == 2 else HIDE
        seg = [(a0, a1, ramp)] if i != 3 else [(a0, -96, BELLY), (-96, a1, HIDE)]      # the pale band comes round the back and narrows under the arm
        for s0, s1, rp in seg:
            if s1 - s0 < 25: continue
            n = max(4, round((s1 - s0) / (14 if b.k == 0 and i == 0 else 20))); at = lambda s, s0=s0, s1=s1: mix(s0, s1, s); edge = False
            plate(it, H, s0, s1, lambda s: T(at(s)), lambda s: L(at(s)), cols=tuple(q / n for q in range(1, n)), rows=(.2, .4, .6, .8), off=lambda s, t: .0025 + .0080 * t - .012 * b.k * soft((-math.cos(rad(at(s))) - .80) / .14) * soft((mix(T(at(s)), L(at(s)), t) - 1.225) / .025), relief=lambda s, t: .0012 * math.sin(math.pi * clamp(t)), keep=True, rim='b' if edge else '', bevel='' if edge else 'b', edges='b', th=.0065, lip=.012, rw=.007, rise=.0025, bind=calm(b), role='wrap', both=False, name='vest', smooth=64, **(pale() if edge else dict(ramp=rp)))
        VS.append(it.parts[nv:])
    for lo, hi in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0)): beneath(VS[lo], VS[hi], gap=.0085, edge=.001, deep=.012)      # the hidden top of a strip stays under the lapped edge above it
    plate(it, H, 0, 180, lambda s: hem + (.026 + .006 * math.cos(rad(s * 360))) * f, hem - .022, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.4, .7), off=lambda s, t: .0165 - .0165 * soft((t - .30) / .45), relief=lambda s, t: .002, rim='', bevel='t', edges='tb', lip=.012, th=.006, bind='skin', center=True, role='wrap', ramp=HIDE, name='waistband', smooth=60)      # a hide band above the belt
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = calm(b)
    zt, zb = Z(b, 1.445, 1.385), Z(b, 1.27, 1.225); J_x = b.J['LeftArm'].x
    for p in it.parts:          # the shirt lies well under the layer below the mantle
        if p['name'] == 'shirt':
            for v in p['v']:
                if abs(v.x) < b.J['LeftArm'].x + .03 and zb - .03 < v.z < zt: k = .020 * soft((zt - v.z) / .02) * soft((v.z - zb + .03) / .03) * (1 - soft((abs(v.x) - J_x + .045) / .05)); c = Vector((0, C.cy, v.z)); v -= (v - c).normalized() * k
    mantle(it, b, f, C, CN); cowl(it, b, f, C, CN)
    # sleeves with modeled folds
    J, e = b.J['LeftArm'], b.E['LeftArm']; F = [fold(.30, .008 * f, 200, .055, .05), fold(.50, .013 * f, 20, .050, .06), fold(.63, .011 * f, 190, .045, -.05), fold(.76, .010 * f, 30, .045, .05)]
    st = [('LeftArm', t) for t in (.32, .40, .48, .57, .67, .78, .88)] + [('LeftForeArm', t) for t in (.0, .10, .20, .30, .42, .56)]; tube(it, b, st, 10, lambda i, a, u: .009 + .004 * math.sin(math.pi * min(1, u * 1.2)) + sum(q(a, u) for q in F) - .004 * soft((u - .82) / .18), 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5)
    d = (e - J).normalized(); cut = .32 * (e - J).length
    for p in it.parts:
        if p['name'] == 'shirt': g = lambda q: all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q); keep = [i for i, q in enumerate(p['f']) if not g(q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    seam = weld(it, 'sleeve', 'shirt', J, d, cut); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve')); zu = Z(b, 1.285, 1.245); under(it, 'shirt', H, hem - .09, zu, lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.86, wide=1.5, reach=J_x + (.005, .014)[b.k]); under(it, 'shirt', H, zu, Z(b, 1.40, 1.345), lambda a, z: z < Z(b, 1.33, 1.28), share=.86, wide=1.5, reach=J_x - (.004, .008)[b.k])
    for p in it.parts:
        if p['name'] == 'shirt': keep = [i for i, q in enumerate(p['f']) if not all(p['v'][x].z < hem + .012 and abs(p['v'][x].x) < .21 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    for p in it.parts:          # the top of the shoulder sits a little lower, so it stays under the scales when the arm swings back
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * (.016 + (.008, .0)[b.k] * (r.y > 0)) * soft((abs(v.x) - J.x + (.055 if r.y < 0 else .085)) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + (.005 if r.y < 0 else (.025, .008)[b.k])) / .025)
    beneath([p for p in it.parts if p['name'] in ('shirt', 'undermantle')], it.front, gap=.015, edge=.012); beneath([p for p in it.parts if p['name'] == 'vest'], it.rear, gap=.024, edge=.012, deep=.02); beneath([p for p in it.parts if p['name'] == 'cowl'], LO_UP(it), gap=.008, deep=.0045)      # the cloth stays below the front scales
    for p, S, L in seam:
        for i, k in enumerate(L): p['v'][i] = S['v'][k].copy()
    return it

def weld(it, a, b, J, d, cut, n=10):
    """The first ring of the sleeve takes the exact points of the shirt's armhole edge, in order, so the two read as one cloth with no slit."""
    out = []; at = lambda v: (Vector((abs(v.x), v.y, v.z)) - J).dot(d) - cut; E = {}; S = [p for p in it.parts if p['name'] == b][0]
    for q in S['f']:
        for x, y in zip(q, q[1:] + q[:1]): k = (min(x, y), max(x, y)); E[k] = E.get(k, 0) + 1
    rim = {x for k, c in E.items() if c == 1 for x in k}
    for p in it.parts:
        if p['name'] != a: continue
        side = 1 if p['v'][0].x > 0 else -1; T = sorted((i for i in rim if S['v'][i].x * side > J.x - .06), key=lambda i: abs(at(S['v'][i])))[:n]
        R = p['v'][:n]; g3 = S['v']; c = sum((g3[i] for i in T), Vector()) / n; u = (R[0] - c).normalized(); w = u.cross(Vector((d.x * side, d.y, d.z))).normalized(); T.sort(key=lambda v: math.atan2((g3[v] - c).dot(w), (g3[v] - c).dot(u)))
        best = min((sum((R[i] - g3[T[(g * i + o) % n]]).length for i in range(n)), g, o) for g in (1, -1) for o in range(n)); out.append((p, S, [T[(best[1] * i + best[2]) % n] for i in range(n)]))
    return out

def mantle(it, b, f, C, CN):
    SH = lambda a: 'Left' if math.sin(rad(a)) > 0 else 'Right'
    def bone(a, h):          # share of chest, shoulder and arm at an angle; h runs 0 at the neck to 1 at the hem. It changes slowly, so neighbours and layers stay together. In front the chest leads.
        q, c = abs(math.sin(rad(a))), math.cos(rad(a)); k = soft(c / .4); w = mix(soft((q - mix(.28, .34, h)) / .70), .70 * soft((q - .55) / .45), k); u = mix(.10, mix(.50, .12, k), h) * soft((q - .80) / .20); o = {'Spine2': 1 - w, SH(a) + 'Shoulder': w * (1 - u), SH(a) + 'Arm': w * u}; return {n: x for n, x in o.items() if x > .02}
    ub = lambda p: bone(math.degrees(math.atan2(p.x, C.cy - p.y)), soft((Z(b, 1.445, 1.39) - p.z) / .10))
    for p in it.parts:          # behind, the shirt under the mantle moves with it, so it stays under the scales
        if p['name'] == 'shirt':
            sb = calm(b)
            def under_back(v):
                k = soft((v.y - C.cy + .010) / .04) * soft((v.z - Z(b, 1.27, 1.225)) / .05) * (1 - soft((abs(v.x) - b.J['LeftArm'].x - .010) / .05)); o = {}
                for m, q in ((sb(v), 1 - k), (ub(v), k)):
                    for n, x in m.items(): o[n] = o.get(n, 0) + x * q
                return o
            p['bind'] = under_back
    # flexible layer under the scales
    N = 32; fr = lambda a: mix(.50, 1, soft((abs((a + 180) % 360 - 180) - 25) / 55)) * (1 - .10 * soft((abs((a + 180) % 360 - 180) - 70) / 35)); R = [[CN(360 * j / N, h * fr(360 * j / N), o) for j in range(N)] for h, o in ((.06, -.008), (.20, -.010), (.34, -.010), (.48, -.013), (.60, -.020), (.72, -.036))]; c = Vector((0, C.cy, Z(b, 1.25, 1.21))); it.grid(R, 'wrap', lambda p: p - c, ub, True, .004, False, name='undermantle', ramp=HIDE, smooth=64); it.clear(A.covers(b, 'torso'), .004, only=('undermantle',))
    fold_a = lambda a: abs((a + 180) % 360 - 180)
    low = curve((0, .52), (30, .60), (60, .84), (90, .90), (110, .81), (130, .81), (150, .82), (165, .88), (180, 1.02)); up = curve((0, .40), (45, .50), (90, .66), (135, .60), (180, .60)); sl, su = C.share(.72), C.share(.42)
    sweep = lambda a: 20 * (1 - soft((fold_a(a) - 45) / 95)) * (1 if math.sin(rad(a)) > 0 else -1); out = lambda q, a, k=1.: (lambda t: q + k * sweep(a) * t ** 1.15); pointed = leaf(.24, 1.75, 1.35)
    def tucked(a, e, h):     # the edge of a shoulder scale that lies under its neighbour in front (middle a, outer edge e) moves with that neighbour, so it cannot come through it
        def w(p):
            k = 1 - soft((abs(math.degrees(math.atan2(p.x, C.cy - p.y))) - fold_a(e) - 6) / 22); o = {}
            for m, q in ((bone(a, h), k), (ub(p), 1 - k)):
                for n, x in m.items(): o[n] = o.get(n, 0) + x * q
            return o
        return w
    LO, UP = {}, {}; FINE = (.05, .13, .24, .37, .5, .63, .76, .87, .95)
    for i in range(1, 11):
        t = .5 + (i - 5) * .0845; w = .056 + .010 * (i == 5); near = i in (3, 4, 6, 7); a0, a1, a = sl(t - w), sl(t + w), sl(t); d = 0 if i == 5 else 1 if i < 5 else -1; tip = low(fold_a(a)) if i else .40
        n0 = len(it.parts); scale(it, CN, out(a0, a), out(a1, a), .04 if i in (0, 1, 10) else .34, tip, tucked(sl(t - .0845), sl(t - .0845 + w), 1) if i == 2 and b.k else tucked(sl(t + .0845), sl(t + .0845 - w), 1) if i == 8 and b.k else ub if 2 <= i <= 8 else bone(a, 1), HIDE, PALE, shape=pointed if i in (0, 1, 9, 10) else leaf(.20, 2., 1.7), belly=.007, lift=(.001, .015 + .003 * (i == 5) - .003 * near), both=near, twist=.008 * d, rw=.0085, rise=.003, off=.003 * (i == 5) + .004 * (i == 0), lip=0 if i in (1, 9, 10) else .022, tuck=.012 * (i in (0, 1, 9, 10)), cols=FINE); LO[i] = it.parts[n0:]
    for i in range(10):
        t = .5 + (i - 4.5) * .0905; w = .058; a0, a1, a = su(t - w), su(t + w), su(t); d = 1 if i < 5 else -1
        if i < 2: continue                    # the large scale by the brooch takes this place
        n0 = len(it.parts); scale(it, CN, out(a0, a, .8), out(a1, a, .8), .10 if 2 <= i <= 7 else .03, up(fold_a(a)), tucked(su(t + .0905), su(t + .0905 - w), 0) if i == 7 and b.k else ub if 2 <= i <= 7 else bone(a, 0), HIDE, LIT, shape=pointed if i in (1, 9) else leaf(.22, 2., 1.7), belly=.007, rw=.0046, rise=.0016, lift=(.012, .020) if i < 8 else (.015, .027 - .003 * b.k), lip=0 if i > 7 else .022, twist=.007 * d, cols=FINE); UP[i] = it.parts[n0:]
    n0 = len(it.parts); a0, a1 = su(.012) - 4, su(.135); scale(it, CN, lambda t: a0 + 22 * t ** 1.15, lambda t: a1 + 20 * t ** 1.15, .02, .60, {'Spine2': 1}, HIDE, PALE, shape=leaf(.24, 1.75, 1.35, .1), belly=.009, lift=(.017, .029), twist=.002, tuck=.020, lip=0, rw=.0075, rows=(.25, .5, .75))
    # Every hidden edge goes down below the scale over it. In the lower row each scale lies over the one behind it, and the middle one lies over both neighbours; the upper row lies on the lower; the scale by the brooch is on top.
    top = it.parts[n0:]
    it.rear = sum((LO[k] for k in range(3, 8)), []); it.front = LO[1] + LO[2] + LO[9] + LO[10] + UP[8] + UP[9]; beneath(UP[2], LO[1], gap=.015); beneath(UP[2][2:], LO[1], gap=.018, edge=.03); beneath(UP[8], UP[9], gap=.012, edge=.001)
    for lo, hi in ((7, 8), (6, 7), (3, 2), (4, 3), (5, 4), (5, 6)): beneath(UP[lo], UP[hi])
    for i in range(2, 9):
        for k in range(2, 9): beneath(LO[i], UP[k])
    for lo, hi in ((3, 2), (4, 3), (7, 8), (6, 7), (4, 5), (6, 5)): beneath(LO[lo], LO[hi])

def LO_UP(it): return it.front[:2] + it.front[-2:]      # the two front scales the neck folds slip under

def cowl(it, b, f, C, CN):
    # a standing inner collar, then three soft folds that gather at the brooch; the right end crosses over the left
    if b.k == 0: r = [(1.42, .108, .086, .128, 2.1), (1.47, .097, .082, .126, 2.1), (1.525, .088, .080, .112, 2.1)]
    else: r = [(1.36, .092, .076, .096, 2.1), (1.41, .083, .076, .092, 2.1), (1.462, .076, .080, .084, 2.1)]
    N = Hull(r); t = Z(b, 1.516, 1.452); plate(it, N, 0, 180, curve((0, t - .085 * f), (.14, t - .055 * f), (.34, t - .010), (.6, t), (1, t + (.004, .030)[b.k])), t - .10 * f, cols=(.08, .18, .3, .42, .56, .7, .85), rows=(.4,), off=lambda s, t: .004 + .004 * (1 - t), rim='', bevel='t', edges='t', th=.007, lip=.05, bind='skin', center=True, role='wrap', ramp=DEEP, name='collar', smooth=66)
    g = lambda a: curve((0, .30), (28, .52), (70, .95), (110, 1.), (180, 1.12))(abs(a)); mid = lambda a: curve((0, .135), (40, .07), (90, .0), (180, -.01))(abs(a)); B = [(-.02, .085), (.06, .165), (.135, .255)]
    for i, (h0, h1) in enumerate(B):
        a0, a1 = 6, 370          # both ends gather behind the brooch
        gt = lambda s: max(1 - soft(s / .045), soft((s - .955) / .045)); hb = (.20, .24)[b.k] + .014 * (i - 1)
        w = lambda s: (lambda a: a if a <= 180 else a - 360)(mix(a0, a1, s)); n = 18; end = lambda s: .004 * gt(s)
        plate(it, CN, a0, a1, lambda s: mix(mid(w(s)) + h0 * g(w(s)), hb - .035, gt(s)), lambda s: mix(mid(w(s)) + h1 * g(w(s)), hb + .035, gt(s)), cols=(.02, .045) + tuple(q / n for q in range(1, n)) + (.965, .985), rows=(.2, .5, .8), off=lambda s, t: .012 - .002 * i + end(s) + .005 * t, relief=lambda s, t: (1 - .6 * gt(s)) * (.011 - .001 * i) * math.sin(math.pi * clamp(t)) ** .8, keep=True, rim='', bevel='b', edges='tblr' if i == 0 else 'blr', th=.006, lip=.012, bind=calm(b), role='wrap', ramp=HIDE if i % 2 == 0 else DEEP, both=False, name='cowl', smooth=70)
    # brooch
    zc = Z(b, 1.402, 1.346); p = min((CN(9, h / 100, .034) for h in range(0, 40)), key=lambda q: abs(q.z - zc)); n = (CN(9, .12, .05) - CN(9, .12, 0)).normalized(); n = (n + Vector((0, -.5, 0))).normalized(); x = (X - n * X.dot(n)).normalized(); u = n.cross(x); u = u if u.z > 0 else -u; m = 14; q = lambda r, o: [p + x * .033 * f * r * math.cos(math.tau * i / m) + u * .023 * f * r * math.sin(math.tau * i / m) + n * o for i in range(m)]
    BR = {'Spine2': 1}; ring_ = [q(1.0, -.012), q(1.04, 0), q(.98, .006), q(.80, .007), q(.76, .003)]; it.put([a for r in ring_ for a in r], [[k * m + i, k * m + (i + 1) % m, (k + 1) * m + (i + 1) % m, (k + 1) * m + i] for k in range(4) for i in range(m)], 'metal', BR, lambda a: a - (p - n * .01), False, tone=.1, smooth=50, name='brooch', closed=False)
    v = q(.77, .003) + q(.50, .010) + [p + n * .0125]; it.put(v, [[i, (i + 1) % m, m + (i + 1) % m, m + i] for i in range(m)] + [[m + i, m + (i + 1) % m, 2 * m] for i in range(m)], 'wrap', BR, lambda a: a - (p - n * .02), False, ramp=GLASS, tone=.1, smooth=70, name='brooch_glass', closed=False)

def hands(b):
    it = new(b, 'Bracers', 'hands'); glove(it, b, BROWN, 240); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.012, .014), (.05, .013), (.10, .011), (.15, .010), (L - .02, .009))); k = dict(bind=B, smooth=64, role='wrap')
    top = lambda s: .052 * f - .012 * math.cos(rad((s - .5) * 360)); n = 14; plate(it, V, -180, 180, top, L - .010, cols=tuple(q / n for q in range(1, n)), rows=(.3, .65), off=0., rim='', bevel='t', edges='t', lip=.02, ramp=DEEP, name='bracer', **k)
    for i, (pk, c, w, bt, o) in enumerate(((-.030, 0, 100, .115, .004), (.048, 34, 92, .165, .009), ((L - .042) / f - .060, -22, 96, L - .016, .013))):      # peaks point to the elbow; each lower scale lies over the one above
        rise = (.082, .070, .060)[i] * f; tp = lambda s, pk=pk, rise=rise: pk * f + rise * abs(2 * s - 1) ** 1.5
        plate(it, V, c - w, c + w, tp, lambda s, bt=bt: bt * (f if bt < .17 else 1), cols=(.1, .22, .34, .44, .5, .56, .66, .78, .9), rows=(.3, .6), off=lambda s, t, o=o, i=i: o + .004 * (1 - t) + .006 * (1 - soft(t / .4)) * (i == 0) * (1 - abs(2 * s - 1)), relief=lambda s, t: .004 * (1 - (2 * s - 1) ** 2), keep=True, rim='tlr' if i == 0 else 't', edges='tlr', th=.0065, lip=.022, rw=(.0085, .0055, .0055)[i], rise=(.003, .0022, .0022)[i], fade=lambda s, t: .4 + .6 * soft((1 - abs(2 * s - 1)) / .7), name='bracer_scale', inside=i == 0, **pale(HIDE), **k) if i == 0 else plate(it, V, c - w, c + w, tp, lambda s, bt=bt: bt * (f if bt < .17 else 1), cols=(.1, .22, .34, .44, .5, .56, .66, .78, .9), rows=(.35, .7), off=lambda s, t, o=o, i=i: o + .003 * (1 - t) - .0055 * (i == 2) * soft((abs(2 * s - 1) - .7) / .3), relief=lambda s, t: .004 * (1 - (2 * s - 1) ** 2), keep=True, rim='', bevel='tlr', edges='tlrb' if i == 2 else 'tlr', th=.006, lip=.010, ramp=HIDE, name='bracer_scale', **k)
    x0, x1 = .058 * f, .150 * f; plate(it, V, -180, 180, L - .034, L - .006, cols=tuple(q / n for q in range(1, n)), rows=(.45,), off=lambda s, t: .0050 - .0015 * t, rim='b', rw=.0085, rise=.0028, edges='tb', bevel='t', lip=.02, th=.005, name='wrist_band', **pale(), **k)      # the pale rim is the turned end of the bracer
    for sg in (20, -20): strap(it, V, -180, 180, lambda s, sg=sg: (mix(x0, x1, .5 - .5 * math.cos(rad(s * 360 + 20))) if sg > 0 else mix(x1, x0, .5 - .5 * math.cos(rad(s * 360 - 20)))), .0165 * f, REED, B, n=23, loop=True, base=.001, lift=.003, close=True)
    strap(it, V, -180, 180, lambda s: L - .046, .0150 * f, REED, B, n=19, loop=True, base=.001, lift=.003, close=True)
    hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); n = hand_frame(b)[2]
    M = Limb(b, hb, hh, ht - hh, n, [(h * hl, .0075) for h in (.12, .4, .7, 1.)], second=(0, 1, 0), half=.012); g = leaf(.42, 2., 1.8, .1); plate(it, M, -48, 98, -.13 * hl, lambda s: hl * (-.02 + 1.0 * g(s)), cols=(.17, .325, .48, .66, .84), rows=(.35, .7), off=lambda s, t: -.0035 + .0075 * soft(t / .5), relief=lambda s, t: .003 * (1 - (2 * s - 1) ** 2), keep=True, rim='', bevel='blr', edges='blr', th=.005, lip=.010, bind={'LeftHand': 1}, role='wrap', ramp=HIDE, name='hand_scale', smooth=62)
    V.tuck(it, 'glove', .0, L - .004, .004); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .196, .134, .176, 2.2), (.66, .212, .140, .184, 2.2), (.74, .214, .142, .186, 2.2), (.83, .200, .138, .180, 2.2), (.91, .180, .131, .166, 2.2), (.97, .158, .126, .142, 2.2), (1.02, .148, .126, .124, 2.2), (1.06, .146, .126, .116, 2.2)]
    else: r = [(.60, .200, .130, .172, 2.15), (.69, .214, .134, .178, 2.15), (.77, .215, .132, .178, 2.15), (.86, .202, .124, .170, 2.15), (.95, .178, .112, .152, 2.15), (1.01, .146, .107, .120, 2.15), (1.06, .127, .109, .095, 2.15), (1.10, .123, .110, .088, 2.15)]
    return Hull(r)

def legs(b):
    it = new(b, 'Leg Armor', 'legs'); trousers(it, low=-.002, ramp=CLOTH); Limb(b, ('LeftLeg',), b.J['LeftLeg'], (b.J['LeftFoot'] - b.J['LeftLeg']).normalized(), (0, -1, 0), ((.03, .012), (.12, .011), (.30, .010)), (1, 0, 0), half=.022).tuck(it, 'trousers', .13, .60, .008); H = hip_hull(b); f = (1., .97)[b.k]; HP, LT, RT = {'Hips': 1}, {'LeftUpLeg': 1}, {'RightUpLeg': 1}; belt, bb = Z(b, 1.040, 1.088), Z(b, .990, 1.040); SW = panel_bind(b, bb, b.J['LeftUpLeg'].z - .16)
    plate(it, H, 0, 180, belt, bb, cols=(.12, .26, .38, .5, .62, .74, .88), rows=(.5,), off=.0095, relief=lambda s, t: .002, rim='', bevel='tb', edges='tb', lip=.008, th=.006, bind=HP, center=True, role='wrap', ramp=BROWN, name='belt', smooth=50)
    zc = (belt + bb) / 2; y = H(0, zc, .0125).y; P = [Vector((.034 * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)), y - .008, zc + .0275 * math.copysign(abs(math.sin(a)) ** .5, math.sin(a)))) for a in [math.tau * i / 16 for i in range(16)]]
    cord(it, P, .0058, SILVER, HP, 'buckle', loop=True, n=6, up=lambda p: (0, -1, 0)); cord(it, [Vector((-.032, y - .010, zc)), Vector((.034, y - .014, zc))], .0035, SILVER, HP, 'buckle', n=5)
    plate(it, H, 16, 46, zc + .020, zc - .020, cols=(.33, .66), rows=(.5,), off=.0165, rim='', bevel='tbr', edges='tbr', lip=0, th=.005, bind=HP, both=False, role='wrap', ramp=BROWN, name='belt_end', smooth=50)
    A1 = Limb(b, ('LeftLeg',), b.J['LeftLeg'], (b.J['LeftFoot'] - b.J['LeftLeg']).normalized(), (0, -1, 0), [((b.J['LeftFoot'] - b.J['LeftLeg']).length - q, o) for q, o in ((.125, .008), (.095, .0095), (.065, .010), (.040, .010))], (1, 0, 0), half=.02); LA = (b.J['LeftFoot'] - b.J['LeftLeg']).length
    plate(it, A1, 262, 638, LA - .118, LA - .040, cols=tuple(q / 16 for q in range(1, 16)), rows=(.35, .7), off=lambda s, t: .0015 * (s > .9), rim='', bevel='b', edges='b', lip=.01, th=.004, bind='skin', role='wrap', ramp=CLOTH, name='cuff', smooth=60)      # a clean trouser hem
    # front and back: a large scale from one hip laps a smaller one from the other; a short one covers the split at the belt
    for back in (0, 1):
        q = 180 * back; at = lambda a: a + q; zl = Z(b, .730, .750); FL, FR = (LT, RT) if not back else (RT, LT)
        ln = dict(role='wrap', both=False, smooth=62, th=.0065, lip=.022, relief=lambda s, t: .006 * math.sin(math.pi * clamp(s)) * soft(t / .4 + .2), keep=True, edges='blr')
        plate(it, H, at(46), at(-14), bb - .015, lambda s: zl + .030 * f + (1 - math.cos(rad(s * 90))) * .135 * f, cols=(.15, .3, .45, .6, .75, .88), rows=(.25, .5, .75), off=lambda s, t: -.006 + .004 * t, rim='', bevel='bl', bind=SW, ramp=DEEP, name='front_scale' if not back else 'back_scale', **ln)
        plate(it, H, at(-48), at(26), bb + .004, lambda s: zl + (.150 * s ** 2.1 + .10 * soft((s - .72) / .28)) * f, cols=(.12, .25, .38, .5, .62, .74, .84, .92), rows=(.25, .5, .75), off=lambda s, t, back=back: .002 + .006 * t + .008 * back * soft((t - .4) / .35), rim='b', rw=.0062, rise=.0024, taper=lambda u: 1.15 - .7 * u, bind=SW, name='front_scale' if not back else 'back_scale', **{**ln, **pale()})
        plate(it, H, at(42), at(-40), bb + .010, lambda s: bb - .012 - .105 * f * math.sin(rad(s * 90)) ** 1.3, cols=(.15, .3, .45, .6, .75, .88), rows=(.2, .45, .75), off=lambda s, t: -.0010 + (.0150 + .007 * back) * soft(t / .9), rim='', bevel='b', bind=SW, ramp=HIDE, name='front_scale' if not back else 'back_scale', **ln)
    # three curved tiers on each side, longest at the hip
    for i, (z, a0, a1, o) in enumerate(((Z(b, .870, .910), 24, 158, .028), (Z(b, .730, .760), 27, 153, .0190), (Z(b, .610, .630), 31, 149, .0100))):
        lo = lambda s, z=z: z + (bb - .012 - z) * abs(2 * s - 1) ** (2.5, 2.7, 2.9)[i]; st = dict(rim='b', rw=(.0058, .0062, .0092)[i], rise=(.0024, .0026, .0033)[i], taper=lambda u: .55 + .6 * math.sin(math.pi * clamp(u)), **pale()) if i == 2 else dict(rim='b', rw=.0046, rise=.0018, taper=lambda u: .4 + .8 * math.sin(math.pi * clamp(u)), ramp=LIT, fill=('wrap', dict(ramp=HIDE)), rim_tone=.04)
        plate(it, H, a0, a1, bb + (.018, .012, -.03)[i], lambda s: min(lo(s), bb + (.004, -.004, -.045)[i]), cols=(.08, .17, .27, .38, .5, .62, .73, .83, .92), rows=((.16, .5), (.10, .35, .7), (.35, .7))[i], off=lambda s, t, o=o, i=i: mix(-.0030, o + .006, soft((t - (.10, .05, 0)[i]) * (.80, .88, 1.)[i] / .66)) - (.012 * soft((t - .6) / .4) if i == 2 else 0), relief=lambda s, t: .005 * math.sin(math.pi * clamp(s)), keep=True, edges='blr', th=.0068, lip=.03, bind=SW, role='wrap', name='skirt_scale', smooth=62, **st)
    for back in (0, 1):          # woven straps, laid on top of the finished skirt
        for sg in (-1, 1):
            zt = Z(b, .700, .720) - .008 * back; c = 180 * back + sg * 32; w = 5.; Ld = land(it, H, .07); G = [max([x for x in (Ld(c + q * w, mix(bb + .006, zt, (r + e) / 8)) for q in (-1.1, -.5, 0, .5, 1.1) for e in (-.75, -.5, -.25, 0, .25, .5, .75)) if x is not None] + [.002]) for r in range(9)]; G = [max(G[max(0, r - 1)], G[r], G[min(8, r + 1)]) for r in range(9)]; G[0] = min(G[0], .012); lay = line(*[(r / 8, x + .0012 + .0025 * back * soft((r - 3) / 3)) for r, x in enumerate(G)])
            plate(it, H, c - w, c + w, bb + .006, lambda s, sg=sg: zt + .024 * (s if sg > 0 else 1 - s), cols=(.5,), rows=(.12, .25, .4, .55, .7, .85), off=lambda s, t, lay=lay: lay(t), rim='', bevel='blr', edges='blr', th=.0035, lip=.01, bind=SW, role='wrap', ramp=REED, both=False, name='reed', smooth=50)
    # trouser legs with folds, gathered into the boots
    F = [fold(.42, .007, 60, .09, .05), fold(.58, .009, 100, .075, .05), fold(.71, .011, 70, .070, -.045), fold(.83, .011, 120, .060, .04)]
    st = [('LeftUpLeg', t) for t in (.42, .52, .62, .71, .79, .87, .94)] + [('LeftLeg', t) for t in (.0, .055, .11, .165, .23)]; tube(it, b, st, 16, lambda i, a, u: .011 + .006 * math.sin(math.pi * clamp(u)) + sum(q(a, u) for q in F) - .013 * soft((u - .86) / .14), 'leg', CLOTH, ref=(-1, 0, 0), cap=.13, minx=.004)
    kz = b.J['LeftLeg'].z
    for p in it.parts:
        if p['name'] == 'trousers': g = lambda q: all(kz - .06 < p['v'][x].z < kz + .20 for x in q); keep = [i for i, q in enumerate(p['f']) if not g(q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    it.clear(A.covers(b, 'legs'), only=('trousers', 'leg')); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.90, wide=1.5)
    def tb(v):          # behind the skirt the trousers move with it, so a lifted knee does not come through
        t = soft((v.z - Z(b, .66, .68)) / .10); o = {n: x * (1 - t) for n, x in b.weights(v).items()}
        for n, x in SW(v).items(): o[n] = o.get(n, 0) + x * t
        return o
    for p in it.parts:
        if p['name'] in ('trousers', 'leg'): p['bind'] = tb
    return it

def feet(b):
    it = new(b, 'Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, CLOTH, BROWN, Z(b, .165, .163), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), ((.03, .012), (.07, .0115), (.12, .011), (.18, .010), (.24, .010), (.30, .010), (L - .075, .0105)), (1, 0, 0), half=.022); k = dict(bind=KN, role='wrap', smooth=64); n = 14; cs = tuple(q / n for q in range(1, n)); out = lambda s: .5 + .5 * math.sin(rad(s * 360 + 270))      # 1 on the outside of the leg, 0 inside
    slope = lambda zo, zi, bow=0.: (lambda s: hs(mix(zi, zo, out(s)) + bow * math.cos(rad(s * 360)) ** 2)); bt = hs(Z(b, .136, .134))
    for p in it.parts:          # the shoe goes in under the ankle rim
        if p['name'] in ('vamp', 'quarter'):
            for i, v in enumerate(p['v']):
                q = Vector((abs(v.x), v.y, v.z)) - G.o; h = q.dot(G.d)
                if h > bt + .031: continue
                x, y = q.dot(G.x) - G.cx(h), q.dot(G.y) - G.cy(h); r = math.hypot(x, y); m = G.rad(math.degrees(math.atan2(y, x)), h) + mix(.001, .034, soft((h - bt - .007) / .024)) - .0065 * (p['name'] == 'quarter')
                if r > m: w = G.o + G.d * h + G.x * (G.cx(h) + x * m / r) + G.y * (G.cy(h) + y * m / r); p['v'][i] = Vector((math.copysign(w.x, v.x), w.y, w.z))
    plate(it, G, 270, 630, hs(Z(b, .428, .438)), bt, cols=cs, rows=(.14, .3, .46, .62, .8), off=lambda s, t: .003 + .004 * (1 - t) - .004 * soft((t - .8) / .2), rim='', bevel='t', edges='t', lip=.05, ramp=DEEP, name='shaft', **k)
    e1, e2 = slope(Z(b, .455, .465), Z(b, .335, .343)), slope(Z(b, .262, .264), Z(b, .182, .182))
    plate(it, G, 270, 630, e1, lambda s: e2(s) + .035, cols=cs, rows=(.25, .5, .75), off=lambda s, t: .0105 + .004 * (1 - soft(t / .3)), relief=lambda s, t: .003 * math.sin(math.pi * clamp(t)), keep=True, rim='t', edges='t', rw=.0092, rise=.0032, taper=lambda u: .75 + .45 * math.sin(math.tau * u - math.pi / 2), th=.007, lip=.04, name='boot_wrap', **pale(), **k)
    e3 = slope(Z(b, .232, .235), Z(b, .172, .172), .0); plate(it, G, 270, 630, lambda s: e3(s) if 1 else 0, bt, cols=cs, rows=(.3, .6), off=lambda s, t: mix(.0125, .0072, soft((t - .25) / .75)) + .003 * (1 - soft(t / .3)), rim='b', rw=.0095, rise=.0030, bevel='t', edges='tb', th=.007, lip=.02, name='boot_wrap', **pale(), **k)
    e4 = slope(Z(b, .335, .337), Z(b, .235, .237)); strap(it, G, 270, 630, e4, .019, REED, KN, n=19, loop=True)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .95)[b.k]; pt = Z(b, 1.742, 1.702); cy = Z(b, .004, -.018); z = lambda m: pt - (1.742 - m) * (1., .985)[b.k]
    r = [(z(1.462), .106, .096, .112, 2.1), (z(1.480), .132, .110, .126, 2.1), (z(1.505), .147, .120, .137, 2.1), (z(1.55), .137, .122, .135, 2.1), (z(1.60), .116, .124, .126, 2.1), (z(1.64), .099, .122, .114, 2.05), (z(1.677), .077, .110, .096, 2.), (z(1.708), .050, .076, .072, 2.), (z(1.728), .026, .040, .046, 2.), (pt, .002, .002, .016, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.677); bo = z(1.462)
    op = curve((bo, 57), (z(1.480), 63), (z(1.505), 66), (z(1.55), 60), (z(1.60), 49), (z(1.64), 35), (z(1.662), 19), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.
    ed = curve((bo, 118), (z(1.50), 142), (z(1.54), 168), (z(1.58), 190), (z(1.62), 206), (z(1.66), 214), (z(1.70), 212), (z(1.725), 202), (pt, 188)); hh = lambda t: mix(pt, bo, t); T = [(pt - z(q)) / (pt - bo) for q in (1.728, 1.708, 1.6771, 1.661, 1.64, 1.61, 1.58, 1.545, 1.505, 1.480)]; cs = (.08, .2, .34, .48, .62, .76, .88)
    q = dict(bind=HD, both=False, role='wrap', smooth=66, name='hood', rows=tuple(T))
    plate(it, S, lambda t: ed(hh(t)) - 26, lambda t: 360 - A0(hh(t)), pt, bo, cols=cs, off=.004, rim='', edges='b', th=.006, lip=0, ramp=HIDE, **q)
    plate(it, S, lambda t: A0(hh(t)), lambda t: ed(hh(t)), pt, bo, cols=cs, off=lambda s, t: .004 + .011 * soft((s - .30) / .7) * soft(t / .08), rim='r', rw=.0065, rise=.0022, edges='br', th=.007, lip=.02, taper=lambda u: .5 + .7 * math.sin(math.pi * clamp(u)), **pale(), **q)
    close_crown(it, 'hood', Vector((0, cy, pt + .003)), .022, .009, k=.06)
    # rolled pale rim along the opening
    hs = [bo, z(1.470), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.665), z(1.6769)]; P = [S(A0(h), h, .002) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, lambda t: .0088 * f * (.75 + .5 * abs(math.sin(math.tau * t)) ** 1.), PALE, HD, 'hood_rim', n=7, up=lambda p: p - Vector((0, cy, p.z)))
    # dark lining: from the rim back to the hairline, closing in at the temples, and down behind the jaw
    K = Head(b, .007); V = []; m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.665), 34), (ap, 0)); c = Vector((0, cy, 0))
    def skin(a, h):
        o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    mid = lambda p, s, k: p.lerp(s, k); hz = [min(h, z(1.655)) for h in hs]; I = [skin(hl(h), g) for h, g in zip(hs, hz)]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]
    rows = [Q, [mid(p, i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, ramp=('#070a0b', '#0c1112', '#131a1b', '#1c2526'), closed=False, name='lining', smooth=80)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (bo, z(1.505), z(1.56), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, ramp=('#070a0b', '#0c1112', '#131a1b', '#1c2526'), closed=False, name='lining', smooth=80); return it

rad = math.radians
A.SETS['stillwaterserpent'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
