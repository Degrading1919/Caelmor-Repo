# Firstlight vestments, version 2: a tall ivory robe in deep fanning folds, opening like a leaf over soft gold. Reference: benchmarks/references/Mage/08 Firstlight vestments.png, build brief: benchmarks/briefs/mage/08_FIRSTLIGHT_VESTMENTS.md.
# What makes it its own: no waist and no fastening. The outer robe parts at the collar in one long almond, and one line of light runs down the inner robe in front and from the peak of the hood down the back.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, cord, shoe, seam
from drape import cape_bind, cape_sleeve, pressed
from robe import Robe, robe_bind, high_low
from shell import shell, ring, tight
from mathutils.kdtree import KDTree
CLOTH = ('#8a7c66', '#b3a58c', '#d6cab1', '#eee5d0'); SHADE = ('#6f6250', '#948670', '#b8aa91', '#d6cab1'); GOLD = ('#a8782a', '#d9a846', '#f3cf74', '#fff0b8'); SLEEVE = ('#7d6f5a', '#a4957c', '#c8baa0', '#e2d7c0'); SHOE = ('#3d2c20', '#5b4433', '#7a5f49', '#9a7f66'); SOLE = ('#241a14', '#3a2b21', '#524034', '#6b574a'); WRAP = ('#4a3a2c', '#6b5743', '#8b755d', '#ab957b'); INNER = ('#7d6a4a', '#a38f69', '#c6b38b', '#dfd0ab'); EARTH = ('#5e4a30', '#86704e', '#ab9470', '#c9b592'); INK = ('#3a3228', '#51473a', '#6b5f4e', '#85775f')
new = lambda b, n, slot: Worn(b, 'x', 'Firstlight ' + n, slot, 'steel', 9000, metal=GOLD, wrap=CLOTH); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n))
ZS = lambda b: Z(b, 1.030, 1.080)          # here the body piece ends and the skirt piece goes on

def column(b):
    """The one surface of the robe, from the chest to the hem: follows the chest, narrows a little, then widens steadily."""
    if b.k == 0: r = [(.08, .328, .268, .250, 2.2), (.30, .284, .241, .240, 2.3), (.50, .254, .222, .230, 2.35), (.70, .220, .198, .218, 2.35), (.85, .197, .170, .200, 2.35), (.97, .172, .143, .175, 2.2), (1.07, .161, .137, .146, 2.15), (1.16, .165, .138, .149, 2.2), (1.22, .172, .137, .160, 2.3), (1.29, .178, .134, .178, 2.4), (1.35, .178, .112, .180, 2.4), (1.42, .160, .080, .166, 2.3)]
    else: r = [(.08, .318, .258, .240, 2.25), (.30, .274, .231, .230, 2.3), (.50, .246, .212, .222, 2.35), (.70, .213, .187, .212, 2.35), (.83, .199, .162, .204, 2.4), (.93, .180, .138, .184, 2.4), (1.03, .160, .125, .149, 2.2), (1.10, .146, .122, .121, 2.15), (1.17, .143, .127, .109, 2.2), (1.22, .149, .133, .116, 2.3), (1.265, .151, .131, .125, 2.35), (1.31, .146, .108, .126, 2.35), (1.38, .120, .068, .112, 2.2)]
    return Robe(r, ZS(b), .10, deep=0., pinch=0., hand=(.55, .75)[b.k])

EDGE = curve((.08, .172), (.5, .124), (.80, .088), (1.05, .066), (1.18, .066), (1.38, .080))          # half the width of the front panel by height
def fall(b):
    """One set of weights for body and skirt: the hips at the join, the legs below, the chest above."""
    zs = ZS(b); hang = lambda s, k=.85, kz=.06: robe_bind(b, zs - .03, b.J['LeftUpLeg'].z - .20, front=(0., Z(b, .14, .12)), back=(0., .07), low=(0., Z(b, .23, .19)), even=True, side=(.17, .12, s), knee_z=kz, knee=k, knee_f=.85); lf, lb = high_low(hang(.08), hang(.62), .38, .62), hang(.0, 1., .16); up = calm(b)
    def low(p):          # behind, the cloth goes further with its own leg: the calf of a running leg swings up into it
        q = soft((p.y - .055) / .10); o = {}
        for m, k in ((lf(p), 1 - q), (lb(p), q)):
            for n, x in m.items(): o[n] = o.get(n, 0) + x * k
        return o
    ease = curve((0, 0), (.9, .71), (1.5, 1.21), (2.8, 2.8), (9, 9))
    def leg(p):          # in front the cloth passes slowly from one leg to the other: any faster and the panel turns over on itself when the legs close
        e = EDGE(p.z) * (1., .93)[b.k]; k = soft((-p.y - .02) / .06) * soft((zs - p.z) / .20); x = abs(p.x); return low(Vector((math.copysign(mix(x, ease(x / e) * e, k), p.x), p.y, p.z)))
    def w(p):
        u = soft((p.z - zs) / .16); o = {}
        for m, q in ((leg(p), 1 - u), (up(p), u)):
            for n, x in m.items(): o[n] = o.get(n, 0) + x * q
        return {n: x for n, x in o.items() if x > 1e-4}
    return w

PH = curve((0, .25), (.045, .50), (.13, -.95), (.24, 1.), (.355, -.90), (.47, 1.), (.585, -.90), (.70, 1.), (.815, -1.45), (.885, .20), (.94, .50), (1., .62))          # the folds round one half of the robe, from the opening (0) to the middle of the back (1)
OW = curve((.17, .012), (.24, .016), (.34, .032), (.50, .054), (.66, .068), (.80, .068), (.95, .056), (1.10, .040), (1.22, .027), (1.31, .018), (1.40, .010))          # half the width of the almond opening
class Cloth:
    """Both robes as surfaces S(share round one half, height, offset). The folds hang on the shares, so they run from the ribs to the hem and spread as the opening narrows."""
    def __init__(s, b):
        s.b, s.C = b, column(b); s.k = Z(b, 1., .955); zs = [.06 + .02 * i for i in range(70)]; E = [s.C.at(OW(z / s.k) * Z(b, 1., .92), z) for z in zs]; s.e = line(*zip(zs, E))
        s.A = lambda z: .0045 * soft((1.19 * s.k - z) / .14) + .0390 * clamp((1.12 * s.k - z) / (1.02 * s.k)) ** 1.05
    def up(s, x): return .45 * soft((x - .05) / .1) * (1 - soft((x - .72) / .1))          # the valleys stay clear of the thighs
    def angle(s, x, z): return mix(s.e(z), 180, x)
    def staff(s, p):          # Vector moved in toward the body where the lower end of a staff stands; both sides alike, the robe is drawn as one half and mirrored
        a = math.degrees(math.atan2(abs(p.x), -p.y)); k = soft((a - 6) / 46) * soft((118 - a) / 34) * soft((.86 - p.z) / .26); q = Vector((p.x, p.y, 0)); return p - q.normalized() * .040 * k if q.length > .1 else p
    def outer(s, x, z, o=0.): return s.staff(s.C.H(s.angle(x, z), z, o + s.A(z) * (PH(x) + s.up(x)) + .004 * soft((1.15 - z) / .3)))
    def hem(s, x): return mix(.165, .092, soft(x / .8)) - .016 * PH(x) * (1 - .5 * soft((x - .8) / .1))
    def inner(s, a, z, o=0.):          # slim, with three long folds; the line of light lies on the middle one
        q = s.C.H(a, z, 0.); xx = abs(q.x); f = .0135 * soft((1.24 * s.k - z) / .7); w = math.cos(math.tau * min(xx, .16) / .088) * f; back = soft((a - 60) / 50)
        return s.staff(s.C.H(a, z, o + w * (1 - back) - .010 - .016 * soft((1.0 - z) / .4) - .040 * back * soft((.95 - z) / .5) - .03 * soft((.45 - z) / .3) * (1 - back)))
CX = sorted({*[q for q in (.02, .045, .087, .13, .165, .20, .24, .28, .32, .355, .39, .43, .47, .51, .55, .585, .62, .66, .70, .74, .78, .815, .85, .885, .94, .97)]})
def robes(it, b, K, z0, z1, bind, skirt):
    """Both robes between two heights; body and skirt call it with their own and meet flush."""
    n = 13 if skirt else 6; rw = (.016, *SP(n)) if skirt else (*SP(n), .955);          # one close row at the join, so both sides carry the same shading there
    hem = K.hem if skirt else (lambda x: z1); kw = dict(role='wrap', rim='', center=True, bind=bind)
    zt = z0 if callable(z0) else (lambda x: z0)
    plate(it, K.outer, 0, 1, zt, hem, cols=tuple(CX), rows=rw, off=0., edges='b' if skirt else '', bevel='', th=.007, lip=.10, ramp=CLOTH, back=('wrap', dict(ramp=SHADE)), smooth=66, name='robe', **kw)
    # the edge of the opening rolls outward and shows the golden inside
    wd = lambda x, z: x * .026 * (OW(z / K.k) / .12) ** .55 * 57.3 / max(.10, K.C.H(K.e(z), z).xy.length)
    F = lambda x, z, o=0.: K.staff(K.C.H(K.e(z) + wd(x, z) - .4 * (1 - x), z, o + K.A(z) * (lambda q: PH(q) + K.up(q))(wd(x, z) / (180 - K.e(z))) + .004 * soft((1.15 - z) / .3) + .0135 * math.sin(math.pi * min(1., .10 + x * .90)) ** .7 * (.5 + .5 * OW(z / K.k) / .12) + .001))
    for s in (1,): plate(it, F, 0, 1, min(zt(0), Z(b, 1.345, 1.295)), K.hem(0) if skirt else z1, cols=(.12, .3, .5, .7, .88), rows=rw, off=0., role='wrap', rim='', bevel='', edges='', bind=bind, ramp=INNER, smooth=70, name='roll')
    zi = z1 if not skirt else Z(b, .120, .116); ti = z0 if skirt else Z(b, 1.425, 1.375); plate(it, K.inner, 0, (100 if skirt else 60), ti, zi, cols=((.054, .108, .162, .216, .27, .342, .432, .54, .67, .81) if skirt else (.09, .18, .27, .36, .45, .57, .72, .86)), rows=rw, off=0., edges='b' if skirt else '', bevel='', th=.006, lip=.08, ramp=INNER, smooth=66, name='inner_robe', **kw)
    light(it, lambda x, z, o: K.inner(0, z, o) + Vector((x, 0, 0)), ti - (0 if skirt else .045), zi - .001, bind, n)
    top = zt(1); light(it, lambda x, z, o: K.outer(1, z, o) + Vector((x, 0, 0)), top, K.hem(1) - .001 if skirt else z1, bind, n)
def calm_shade(it):          # body and skirt are shaded apart; the less of it they carry, the less the join shows
    for p in it.parts:
        if p['name'] in ('robe', 'inner_robe', 'roll'): p['ao'] = .08
        if p['name'] in ('shirt', 'gore', 'sleeve'): p['ao'] = .10          # the armpit opens when an arm is raised: deep shade there would show as a black scrap

def light(it, S, z0, z1, bind, n):
    """The line of light: a slim raised core in a shallow shaded groove."""
    for w, o, r, nm in ((.0080, .0012, EARTH, 'groove'), (.0044, .0034, GOLD, 'light')): plate(it, lambda x, z, e=0.: S(x * w, z, o + e), -1, 1, z0, z1, cols=(), rows=SP(n), off=0., role='wrap', rim='', bevel='', edges='', both=False, bind=bind, ramp=r, smooth=70, name=nm)

def cape(b):
    if b.k == 0: return Cape([(.092, 1.472), (.148, 1.464), (.212, 1.446), (.267, 1.408), (.294, 1.342), (.309, 1.255), (.314, 1.17)], [(.106, 1.430), (.142, 1.388), (.172, 1.344), (.193, 1.302), (.204, 1.262), (.211, 1.200), (.214, 1.12)], [(.068, 1.494), (.094, 1.454), (.121, 1.398), (.142, 1.325), (.152, 1.255), (.157, 1.175), (.160, 1.10)], .060, q=2.15)
    return Cape([(.078, 1.420), (.122, 1.410), (.176, 1.394), (.224, 1.360), (.249, 1.304), (.263, 1.224), (.268, 1.15)], [(.089, 1.379), (.123, 1.341), (.160, 1.300), (.181, 1.266), (.188, 1.236), (.190, 1.190), (.191, 1.12)], [(.042, 1.440), (.064, 1.404), (.082, 1.351), (.097, 1.293), (.105, 1.242), (.110, 1.180), (.112, 1.11)], .045, q=2.15)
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
    it = new(b, 'Robe', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); K = Cloth(b); C = K.C; H = C.H; zs = ZS(b); K_ = cape(b); CN = Norm(K_); J, e = b.J['LeftArm'], b.E['LeftArm']; vb = calm(b); cb = cape_bind(b, K_, arm=.44, back=.56, start=Z(b, .125, .070))
    top = lambda x: Z(b, 1.285, 1.240) + .100 * f * abs(math.cos(rad(K.angle(x, 1.3)))) ** .9
    robes(it, b, K, top, zs, fall(b), False); body = [p for p in it.parts if p['name'] in ('robe', 'roll', 'inner_robe', 'groove', 'light')]
    # where the mantle parts behind, the line runs on from the robe up to the collar on one smooth strip
    zu, zl = Z(b, 1.462, 1.410), Z(b, 1.350, 1.300); ex = line(*sorted((CN(180, i / 60).z, i / 60) for i in range(-6, 40))); ST = lambda a, z, o=0.: CN(a, ex(z), o + .004).lerp(H(a, z, o + .006), soft((zu - .035 - z) / .06)); plate(it, ST, 150, 180, zu, zl, cols=(.4, .8), rows=SP(6), off=0., rim='', edges='', bind=cb, center=True, role='wrap', ramp=CLOTH, name='strip', smooth=70); light(it, lambda x, z, o: ST(180, z, o) + Vector((x, 0, 0)), zu, zl, cb, 4)
    # mantle: two halves of one smooth fold over the shoulders. Each falls to a soft point beside the opening in front and beside the line behind
    hm = curve((0, 1.190), (25, 1.202), (55, 1.236), (90, 1.256), (125, 1.236), (155, 1.202), (180, 1.190)); dz = Z(b, 0., .006)
    def low(a):
        u, w = 0., 1.2; z = hm(a) + dz
        for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > z else (u, m)
        return u
    LW = line(*[(a, low(a)) for a in range(0, 181, 4)]); g0 = curve((0, 7), (.35, 9), (.7, 15), (1., 25)); g1 = curve((0, 176.5), (.4, 175), (.75, 171), (1., 163))
    dr = lambda s, t: Z(b, .0060, .0045) * soft((t - .38) / .45) * (1 - .55 * soft((t - .75) / .2)) * math.cos(math.tau * 4 * (s - .5)) * (.35 + .65 * min(1., abs(s - .5) / .22))          # broad soft folds that run from the collar to the points
    plate(it, CN, g0, g1, lambda s: mix(.25, .16, soft(s / .30)), lambda s: LW(mix(25, 163, s)), cols=(.025, .05, .08, *[.115 + .0515 * i for i in range(16)], .92, .95, .975), rows=(.12, .26, .40, .54, .66, .76, .84, .90, .95), off=lambda s, t: .012 + .006 * t + .0125 * max(math.exp(-((1 - t) / .060) ** 2) * soft(t * 4), math.exp(-(min(s, 1 - s) / .035) ** 2) * soft((t - .62) / .2)) - .008 * (1 - soft((t - .45) / .2)) - .004 * (t > .999 or s < .001 or s > .999), relief=dr, keep=True, rim='', edges='lrb', th=.009, lip=.05, bind=cb, role='wrap', ramp=CLOTH, rim_tone=.02, back=('wrap', dict(ramp=SHADE)), name='mantle', smooth=66)
    # upper layer: one short closed fold over the first, with a point in front and a point behind; the line of light runs down over both
    hu = curve((0, 1.205), (14, 1.262), (30, 1.322), (55, 1.372), (90, 1.392), (125, 1.372), (150, 1.322), (166, 1.262), (180, 1.200))
    def ends(a):
        u, w = 0., 1.2; z = hu(a) - Z(b, 0., .046)
        for _ in range(24): m = (u + w) / 2; u, w = (m, w) if CN(a, m).z > z else (u, m)
        return u
    UW = line(*[(a / 180, ends(a)) for a in range(0, 181, 4)]); t0u = lambda s: mix(.20, .13, soft(s / .30)); ou = lambda s, t: .026 + .008 * t + .006 * math.exp(-((1 - t) / .07) ** 2) - .004 * (t > .999)
    plate(it, CN, 0, 180, t0u, UW, cols=(.03, .06, .10, .15, .21, .28, .36, .44, .52, .60, .68, .75, .81, .86, .90, .94, .97), rows=(.15, .32, .50, .68, .82, .92), off=ou, relief=lambda s, t: .006 * soft((t - .3) / .5) * math.cos(math.tau * 3 * s), keep=True, center=True, rim='', edges='b', th=.009, lip=.05, bind=cb, role='wrap', ramp=CLOTH, rim_tone=.02, back=('wrap', dict(ramp=SHADE)), name='mantle_upper', smooth=66)
    for a, s in ((0, 0.), (180, 1.)): light(it, lambda x, q, o, a=a, s=s: CN(a, q, ou(s, (q - t0u(s)) / (UW(s) - t0u(s))) + .006 * soft(((q - t0u(s)) / (UW(s) - t0u(s)) - .3) / .5) + o + .001) + Vector((x, 0, 0)), t0u(s), UW(s), cb, 6)
    # collar: grows out of the yoke in one soft curve, stands low and is open in front; the line of light forks along its two edges
    tz = curve((0, Z(b, 1.488, 1.430)), (40, Z(b, 1.500, 1.442)), (110, Z(b, 1.506, 1.448)), (180, Z(b, 1.514, 1.456))); w, d0, d1 = Z(b, .106, .094), Z(b, .100, .088), Z(b, .112, .092); cy = Z(b, .012, .000)
    def bez(a, h, o=0.):
        q = min(abs((a + 180) % 360 - 180), 180); r = rad(a); B, M = K_(a, .26), K_(a, .03); dd = mix(d0, d1, soft(.5 - .5 * math.cos(r))); T = Vector((w * math.sin(r), cy - dd * math.cos(r), tz(q))); M = M.lerp(Vector((T.x * .97, T.y, M.z)), .45); t = 1 - h; p = B * (1 - t) ** 2 + M * 2 * t * (1 - t) + T * t * t; n = Vector((math.sin(r), -math.cos(r), .4)).normalized(); return p + n * o
    CS = Norm(bez, lambda p: Vector((0, cy, p.z - .06)))          # the cloth itself stands up as the collar, low in front; the line of light divides at the throat, follows its edge and closes behind
    CT = curve((0, .92), (.08, .74), (.18, .56), (.30, .47), (1, .42)); co = lambda s: mix(.0225, .0130, soft(s / .35))
    plate(it, CS, 0, 180, CT, 1.03, cols=(.04, .08, .13, .18, .24, .31, .40, .52, .66, .82), rows=(.35, .7), off=lambda s, t: co(s) + .003 * math.sin(math.pi * t), rim='', edges='t', th=.008, lip=.03, center=True, bind=cb, role='wrap', ramp=CLOTH, rim_tone=.02, name='collar', smooth=60)
    ce = [CS(180 * q, CT(q), co(q) + .001) for q in [j / 26 for j in range(27)]]; ce[0].x = ce[-1].x = 0
    for m in (1, -1): cord(it, [Vector((q.x * m, q.y, q.z)) for q in ce], .0032, GOLD, cb, 'light', n=6, up=lambda p: Vector((0, 0, 1)), tone=0.)
    if b.k == 0: r = [(1.42, .104, .084, .124, 2.1), (1.47, .090, .080, .118, 2.1), (1.525, .080, .076, .104, 2.1)]
    else: r = [(1.36, .088, .074, .092, 2.1), (1.41, .078, .073, .086, 2.1), (1.462, .070, .076, .078, 2.1)]
    t0 = Z(b, 1.488, 1.430); NH = Hull(r); plate(it, NH, 0, 180, curve((0, t0 - .075 * f), (.14, t0 - .062 * f), (.34, t0 - .046 * f), (.6, t0 - .036 * f), (1, t0 - .030 * f)), t0 - .10 * f, cols=SP(8), rows=(.4,), off=.003, rim='', bevel='t', edges='t', th=.006, lip=.05, bind='skin', center=True, role='wrap', ramp=INNER, name='under_collar', smooth=66)
    # sleeves: slim at the top, full and round below the elbow, gathered in on the forearm
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; n_ = 28; wb, sb = cape_sleeve(b, vb, cb, J, d, cut)
    def raised(w):          # the cloth under the arm goes with the arm, so it does not hang down as a pocket when the arm is raised
        def g(p):
            q = Vector((abs(p.x), p.y, p.z)) - J; h = q.dot(d); r = q - d * h; k = .85 * soft((-r.z - .005) / .03) * soft((h - .01) / .05) * soft((abs(p.x) - J.x + .02) / .04); o = {n: x * (1 - k) for n, x in w(p).items()}; n = 'LeftArm' if p.x > 0 else 'RightArm'
            if h > .5 * L: return w(p)
            o[n] = o.get(n, 0) + k; return o
        return g
    wb, sb = raised(wb), raised(sb)
    st = [('LeftArm', t) for t in (.32, .42, .54, .66, .78, .90)] + [('LeftForeArm', t) for t in (.0, .10, .20, .30, .39, .46, .50)]; gr = (.006, .010, .015, .020, .024, .028, .032, .035, .036, .034, .028, .015, .002)
    tube(it, b, st, n_, lambda i, a, u: (gr[i] * (.78 + .42 * math.cos(rad(a))) - (.0095 + .003 * math.sin(rad(2 * a + 50))) * soft(i / 6) * (1 if i < 9 else (.55, .2, 0., 0.)[i - 9]) * (.5 + .5 * math.cos(rad(7 * a))) ** 2.2) * f, 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5, smooth=70, bind=sb)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, n_, wb); it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, zs - .09, Z(b, 1.285, 1.245), lambda a, z: zs + .03 < z < Z(b, 1.23, 1.19), share=.84, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # nothing under the lower body, and the shoulder sits lower under the yoke
        if p['name'] == 'shirt': keep = [i for i, q in enumerate(p['f']) if not all(p['v'][x].z < zs + .07 and abs(p['v'][x].x) < .21 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    for p in it.parts:          # no shirt below the armpit: the robe and the piece behind the armhole close it, and a raised arm would pull its folds out as scraps
        if p['name'] == 'shirt': keep = [i for i, q in enumerate(p['f']) if not all(p['v'][x].z < J.z - .045 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('mantle'); gore(it, b, H, vb, CLOTH, Z(b, 1.225, 1.190), off=lambda s, t: -.014 - .022 * soft((t - .35) / .4), wide=Z(b, 1.07, 1.12), much=.7, covered=lambda a, z: zs + .01 < z < Z(b, 1.265, 1.222) + .100 * f * abs(math.cos(rad(a))) ** .9); beneath(N('gore'), cp, gap=.052, edge=.012, deep=.060); beneath(N('shirt'), cp, gap=.050, edge=.012, deep=.064)
    press([p for p in body if p['name'] in ('robe',)], cp, .020, 2)
    calm_shade(it)
    for p in N('shirt', 'gore'): p['ao'] = .15          # it shows under a raised arm
    join(); it = level(it, b)
    for p in it.parts:          # the underside of the sleeve faces up into view when the arm is raised, so it is not as dark as its place at rest suggests
        if p['name'] in ('sleeve', 'shirt'):
            for i, v in enumerate(p['v']): q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; p['vt'][i] += .30 * soft((-r.z + .01) / .04) * (1 - soft((h - cut) / .10))
    return it

def hands(b):
    """Forearms wound in one long, even strip from under the sleeve to the palm, every turn slanting the same way. The fingers are bare, so the skin that is not covered has to stay visible."""
    it = new(b, 'Arm Wraps', 'hands'); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.055, .0100), (.09, .0095), (.13, .0085), (L - .06, .0065), (L - .006, .0055))); W = dict(role='wrap', rim='', keep=True, ramp=WRAP, smooth=60, bind='skin'); n = 6; h0, h1 = .076 * f, L - .004; w = (h1 - h0) / n
    plate(it, V, -180, 180, h0 + .012, L + .010, cols=SP(14), rows=(.12, .25, .37, .5, .62, .75, .88), off=0., bevel='t', edges='tb', th=.004, lip=.02, name='lower_sleeve', **W)
    for i in range(n - 1, -1, -1): c = h0 + w * i + .004; sl = lambda s: .011 * f * math.cos(rad(s * 360 + 25)); plate(it, V, -180, 180, lambda s, c=c: c + sl(s), lambda s, c=c: c + w * 1.14 + sl(s), cols=SP(14), rows=(.5,), off=lambda s, t: .0052 - .0032 * t, bevel='t', edges='t', th=.0045, lip=.01, name='wrap', **W)
    hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); m = hand_frame(b)[2]; M = Limb(b, hb, hh, ht - hh, m, [(k * hl, .0048 + .0038 * (k > .6)) for k in (.06, .2, .45, .70, .95)], second=(0, 1, 0), half=.012)
    plate(it, M, -180, 180, -.06 * hl, lambda s: hl * (.72 + .05 * math.cos(rad(s * 360))), cols=SP(14), rows=(.12, .25, .5, .75), off=lambda s, t: -.0055 * (1 - soft((t - .10) / .10)), bevel='b', edges='b', th=.0035, lip=.012, name='palm', **W)
    plate(it, M, -180, 180, lambda s: hl * (.24 + .12 * math.sin(rad(s * 360))), lambda s: hl * (.50 + .12 * math.sin(rad(s * 360))), cols=SP(14), rows=(.5,), off=.0030, bevel='tb', edges='tb', th=.0035, lip=.01, name='wrap', **W); return it

def legs(b):
    """The lower part of the same robe: the panels go on from the body without a break."""
    it = new(b, 'Robe Skirt', 'legs'); C = column(b); zs = ZS(b); top = zs
    robes(it, b, Cloth(b), top, None, fall(b), True); calm_shade(it)
    # trousers: they follow the leg itself, in the color of the cloth, so a raised thigh that presses against the robe reads as cloth lying tight over the leg
    tight(it, b, lambda n, r: trousers(it, off=.004, low=-.002, ramp=r), ((SHADE, 0., .26), (CLOTH, .26, zs - .01)), A.covers(b, 'legs'), slim=lambda z: .013 - .010 * soft((z - .50) / .10))
    for p in it.parts:
        if p['name'] == 'trousers': p['ao'] = .06          # where they show, they read as the robe
    return level(it, b)

def feet(b):
    it = new(b, 'Pale Shoes', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, SHOE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0060, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), [(q, .0036) for q in (L - .200, L - .150, L - .110, L - .075, L - .040)], (1, 0, 0), half=.022); plate(it, G, 270, 630, hs(Z(b, .240, .236)), hs(Z(b, .146, .144)), cols=SP(14), rows=(.2, .4, .6, .8), off=lambda s, t: .004 + .002 * (1 - t), rim='', bevel='tb', edges='tb', th=.007, lip=.04, name='shaft', bind=KN, role='wrap', ramp=SHOE, smooth=70)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1.01, .965)[b.k]; pt = Z(b, 1.766, 1.707); p0 = Z(b, 1.742, 1.690); cy = Z(b, .006, -.016); z = lambda m: p0 - (1.736 - m) * (1.01, .985)[b.k]
    # smooth and tall: wide where it rests on the shoulders, one even curve up to the point
    r = [(z(1.462), Z(b, .138, .128), Z(b, .100, .088), Z(b, .142, .128), 2.1), (z(1.480), Z(b, .144, .134), Z(b, .108, .098), Z(b, .152, .138), 2.1), (z(1.505), Z(b, .147, .139), Z(b, .118, .111), Z(b, .160, .147), 2.1), (z(1.535), .145, .126, Z(b, .163, .153), 2.1), (z(1.57), .137, .131, Z(b, .159, .152), 2.1), (z(1.61), .125, .133, .150, 2.1), (z(1.645), .103, .131, .137, 2.1), (z(1.675), .079, .118, .119, 2.05), (z(1.702), .054, .092, .098, 2.), (z(1.728), .030, .056, .070, 2.), (z(1.746), .013, .026, .040, 2.), (pt, .0004, .0006, .0008, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.462)
    op = curve((bo, 46), (z(1.480), 54), (z(1.505), 60), (z(1.55), 57), (z(1.60), 47), (z(1.64), 34), (z(1.660), 20), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.746, 1.728, 1.702, 1.6751, 1.659, 1.64, 1.615, 1.59, 1.565, 1.54, 1.515, 1.490, 1.475))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, bo, cols=(.10, .22, .35, .50, .64, .78, .90), rows=T, off=.004, keep=True, rim='', edges='b', th=.007, lip=.012, bind=HD, center=True, role='wrap', ramp=CLOTH, smooth=72, name='hood')
    # the line of light goes over the crown to the lower edge behind
    cord(it, [S(180, pt - .0008, .0045)] + [S(180, z(q), .0040) for q in (1.746, 1.728, 1.714, 1.702, 1.688, 1.675, 1.66, 1.645, 1.61, 1.57, 1.535, 1.505, 1.490, 1.480, 1.464)], .0036, GOLD, HD, 'light', n=6, up=lambda p: p - Vector((0, cy, z(1.60))), tone=0.)
    hs = [bo, z(1.473), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0095 * f, CLOTH, HD, 'hood_rim', n=8, up=lambda p: p - Vector((0, cy, p.z)), tone=.0)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); close_crown(it, 'hood', S(0, pt), .012); return it

A.SETS['firstlight'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
