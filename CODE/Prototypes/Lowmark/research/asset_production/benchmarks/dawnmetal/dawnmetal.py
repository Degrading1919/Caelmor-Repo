# Dawnmetal: the least detail and the best curves in the game. Reference: benchmarks/references/Plate/11 Dawnmetal.png, build brief: benchmarks/briefs/plate/11_DAWNMETAL.md.
# Version 2. What makes it its own: long nested leaves, each drawn in one stroke and passing over the next with an even shadow gap, over ivory cloth; one pale line from the point of the helmet down the whole body; ivory tongues through flush slots as the only fastenings.
import copy
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from hide import cord
from hide import shoe
from fur import local
from plate import close_crown, Hull, Sweep, Limb, under, gore, plate, curve, line, soft, clamp, mix, seat
from drape import raised
from slab import slim, nape
DAWN = ('#6d5530', '#a5874f', '#c9ad70', '#efdcaa'); RAY = ('#cbb98f', '#e6d9b4', '#f6eed5', '#fffbee'); UNDER = ('#2c2014', '#4a3822', '#665032', '#856b46'); IVORY = ('#8d8064', '#b9ab89', '#d6caab', '#efe6cd'); MAIL = ('#171412', '#27221e', '#39322c', '#574d44'); DARK = ('#0a0807', '#130f0d', '#1c1714', '#28211d'); GILT = ('#543d20', '#80622f', '#a07f47', '#c6a56a'); HIDE = ('#352816', '#554121', '#745b30', '#987b48'); SOLE = ('#4d3b22', '#775e36', '#96794a', '#b99c69')
new = lambda b, n, slot: Worn(b, 'x', 'Dawnmetal ' + n, slot, 'steel', 9000, metal=DAWN); Z = lambda b, m, f: (m, f)[b.k]; CH, WB, HP, TH, KN, HD = {'Spine2': 1}, {'Spine1': 1}, {'Hips': 1}, {'LeftUpLeg': 1}, {'LeftLeg': 1}, {'Head': 1}
SP = lambda n: tuple(i / n for i in range(1, n)); E = dict(rim='', bw=.0065, bd=.0030, th=.0045, smooth=66)      # no border anywhere: every edge only thins and catches the light

def ray(it, S, path, bind, n=16, hw=.0032, up=.0022, dn=1, both=True, ends=(1., 1.)):
    """The line of light: a slim inlaid band along a path of (angle, height)."""
    T = [i / (len(path) - 1) for i in range(len(path))]; A_, H_ = (curve(*[(t, p[k]) for t, p in zip(T, path)]) for k in (0, 1)); pf = ((-1.55, -.0022), (-1., up), (1., up), (1.55, -.0022)); m = 4; v = []; c = []
    for i in range(n + 1):
        t = i / n; e = .5 / n; at = local(S, A_(t), H_(t), dn); o = at(0, 0, 0); ex, ey = (at(1e-3, 0, 0) - o) * 1e3, (at(0, 1e-3, 0) - o) * 1e3; d = S(A_(min(1, t + e)), H_(min(1, t + e))) - S(A_(max(0, t - e)), H_(max(0, t - e))); x, y = d.dot(ex), d.dot(ey); L = math.hypot(x, y) or 1; x, y = x / L, y / L; w = hw * mix(ends[0], ends[1], t); c.append(at(0, 0, -.05)); v += [at(-y * w * u, x * w * u, q) for u, q in pf]
    g = (n // 2) * m + 1; way = (v[g + 1] - v[g]).cross(v[g + m] - v[g]).dot(v[g] - c[n // 2]) > 0; F = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(n) for j in range(3)]
    it.put(v, F if way else [q[::-1] for q in F], 'metal', bind, None, both, tone=.05, closed=False, name='ray', smooth=70, ramp=RAY)

def band(it, S, path, bind, n=16, hw=.0012, up=.0010, dn=1, both=True, ramp=IVORY, name='fine_line', ends=(1., 1.), width=None):
    """A flat strip along a path of (angle, height): the fine ivory line, the slots and the tongues."""
    global RAY; keep = RAY; RAY = ramp
    try:
        k = len(it.parts); ray(it, S, path, bind, n=n, hw=hw, up=up, dn=dn, both=both, ends=ends)
        for q in it.parts[k:]: q['name'] = name
    finally: RAY = keep

def tongue(it, S, a0, h0, a1, h1, bind, dn=1, w=.0070, both=True):
    """The fastening: a slim ivory tongue comes up through a flush slot, lies in the gold and slips with its tapered end under the next plate."""
    at = local(S, a0, h0, dn); o = at(0, 0, 0); ex, ey = (at(1e-3, 0, 0) - o) * 1e3, (at(0, 1e-3, 0) - o) * 1e3; n = 8; v = []; C_ = []
    P = lambda t: S(mix(a0, a1, t), mix(h0, h1, t), 0); O = lambda p: (S(a0, h0, .01) - S(a0, h0, 0)).normalized()
    for i in range(n + 1):
        t = i / n; k = w * mix(1., .42, t ** 1.3); A_, H_ = mix(a0, a1, t), mix(h0, h1, t); m = local(S, A_, H_, dn); d = P(min(1, t + .06)) - P(max(0, t - .06)); u0 = m(0, 0, 0); fx, fy = (m(1e-3, 0, 0) - u0) * 1e3, (m(0, 1e-3, 0) - u0) * 1e3; x, y = d.dot(fx), d.dot(fy); q = math.hypot(x, y); x, y = x / q, y / q; C_.append(m(0, 0, -.05))
        for u, z_ in ((-1.15, -.0012), (-.8, .0024), (0, .0032), (.8, .0024), (1.15, -.0012)): v.append(m(-y * k * u, x * k * u, z_))
        if not i: v0 = [m(x * i_ - y * j_, y * i_ + x * j_, .0009) for i_, j_ in ((-.0045, -w * 1.5), (-.0045, w * 1.5), (.0016, w * 1.5), (.0016, -w * 1.5))]
    F = [[i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j] for i in range(n) for j in range(4)]; g = 4 * 5 + 1; way = (v[g + 1] - v[g]).cross(v[g + 5] - v[g]).dot(v[g] - C_[4]) > 0
    it.put(v, F if way else [q[::-1] for q in F], 'metal', bind, None, both, tone=0., closed=False, name='tongue', smooth=60, ramp=IVORY)
    F = [0, 1, 2, 3]; way = (v0[1] - v0[0]).cross(v0[3] - v0[0]).dot(v0[0] - C_[0]) > 0; it.put(v0, [F if way else F[::-1]], 'dark', bind, None, both, closed=False, name='slot', ramp=DARK)

def ribs(it, b, bones, J, d, h0, h1, n, pad, ref, name, lift=.0042, under_='trousers', top_=1.):
    """Quilted ivory cloth in broad soft rolls round an arm or a leg."""
    L_ = Limb(b, bones, J, d, ref, [(mix(h0, h1, i / 6), pad * mix(top_, 1., soft(i / 4))) for i in range(7)], half=.018); R = SP(2 * n); plate(it, L_, -180, 180, h0, h1, cols=SP(14), rows=R, off=lambda s, t: lift * abs(math.sin(math.pi * n * t)) ** .7, rim='', edges='', bind='skin', role='wrap', ramp=IVORY, name=name, smooth=50); L_.tuck(it, under_, h0 + .004, h1 - .004, .015)
    for p in it.parts:      # the plain cloth beneath is never seen
        if p['name'] != under_: continue
        hh = lambda v: (Vector((abs(v.x), v.y, v.z)) - L_.o).dot(L_.d); q_ = lambda v: L_.o + L_.d * hh(v); near = lambda v: (Vector((abs(v.x), v.y, v.z)) - q_(v)).length < .12; gone = [near(v) and h0 + .010 < hh(v) < h1 - .010 for v in p['v']]; k_ = [i for i, q in enumerate(p['f']) if not all(gone[x] for x in q)]; p['tone'] = [p['tone'][i] for i in k_]; p['f'] = [p['f'][i] for i in k_]
    return L_

side_ = lambda a: (lambda u: (u, 0) if u <= 90 else (180 - u, 1))(abs((a + 180) % 360 - 180))
def chest_hull(b):
    f = (1., .88)[b.k]; z0 = Z(b, 1.326, 1.298)
    if b.k == 0: r = [(1.03, .136, .113, .111, 2.15), (1.08, .131, .113, .105, 2.1), (1.14, .139, .125, .117, 2.15), (1.22, .168, .144, .155, 2.35), (1.29, .188, .155, .184, 2.45), (1.35, .188, .152, .188, 2.45), (1.40, .178, .118, .179, 2.45), (1.435, .152, .076, .163, 2.3), (1.465, .117, .064, .142, 2.2), (1.49, .100, .062, .128, 2.1)]
    else: r = [(1.075, .119, .101, .086, 2.1), (1.11, .113, .103, .080, 2.1), (1.16, .124, .115, .092, 2.15), (1.205, .143, .134, .117, 2.25), (1.25, .155, .141, .134, 2.35), (1.29, .159, .134, .139, 2.4), (1.335, .153, .100, .132, 2.4), (1.37, .131, .067, .121, 2.3), (1.40, .103, .064, .107, 2.2), (1.425, .088, .066, .098, 2.1)]
    H = Hull(r); H.fork = lambda u: z0 + Z(b, .098, .072) * clamp(u / 58, 0, 1.2) ** .46
    hc = Z(b, 1.250, 1.212); pa = Z(b, .0050, .0045)
    def pec(u, h): x = h - hc - .040 * f * (u / 62) ** 2; return pa * (2 * soft((x + .024) / .048) - 1) * soft((.105 - abs(x)) / .07) * (1 - soft((u - 58) / 22))      # a firm upper plane with a hollow beneath
    def keel(a, h):      # soft ridges under the line, so the light breaks along it; between the branches the metal lies a little lower
        u, bk = side_(a); k = (.0085, -.0065)[bk]; below = soft((z0 + .02 - h) / .05); return k * math.exp(-(u / (14 if bk else 21)) ** 1.5) * below * soft((h - r[0][0]) / .06) + (0. if bk else .0065 * math.exp(-((h - H.fork(u)) / (.021 * f)) ** 2) * soft(u / 14) * (1 - soft((u - 50) / 16)) + pec(u, h))
    H.keel = keel; return H

def torso(b):
    """A full upper form that runs out in a long slim tongue lies over a second form that wraps the ribs from the spine."""
    it = new(b, 'Unbroken Plate', 'torso'); shirt(it, ramp=UNDER, hem=.028, collar=.006); nape(it, b); H = chest_hull(b); f = (1., .88)[b.k]; top, hem, m0 = Z(b, 1.462, 1.396), Z(b, 1.040, 1.084), Z(b, 1.150, 1.170)
    SB = lambda v: (lambda w: {'Spine1': 1 - w, 'Spine2': w} if 0 < w < 1 else CH if w else WB)(soft((v.z - hem) / .27)); nk = lambda u: top - .046 * f * (1 - soft(u / .85))
    sd = curve((0, 81), (.14, 70), (.30, 67), (.44, 74), (.55, 81), (.63, 75), (.70, 58), (.77, 40), (.84, 26), (.92, 15), (1, 5)); rf = curve((0, 122), (.12, 126), (.30, 122), (.44, 110), (.55, 88), (.63, 60), (.70, 42), (.77, 26), (.84, 13), (.92, 6), (1, 3)); C = (.045, .10, .17, .25, .33, .41, .46, .5, .54, .59, .67, .75, .83, .90, .955)
    ob = lambda s, t: .0160 + .0035 * soft((t - .5) / .25) * soft((abs(2 * s - 1) - .3) / .6) - .003 * soft(t / .1 - 9.); zb = lambda s: hem + .010
    plate(it, H, lambda t: rf(t), 180., top - .006, hem, cols=(.08, .18, .30, .44, .58, .72, .86, .95), rows=(.06, .13, .20, .28, .36, .44, .52, .60, .68, .76, .84, .92), off=lambda s, t: .0095 + .0070 * soft((.12 - s) / .1) * soft((.8 - t) / .2) - .0095 * soft((t - .88) / .10) + .0025 * soft((s - .86) / .12), bevel='tlr', edges='tlr', lip=.02, bind=SB, name='rib_plate', ramp=GILT, **E)
    plate(it, H, lambda t: -sd(t), lambda t: sd(t), lambda s: nk(abs(2 * s - 1)), zb, cols=C, rows=(.05, .11, .18, .25, .32, .39, .46, .53, .59, .65, .71, .77, .83, .88, .92, .955, .98), off=ob, bevel='tlr', edges='tlr', lip=.02, bind=SB, both=False, name='breast', **{**E, 'bw': .008, 'bd': .0035, 'th': .006})
    So = lambda a, h, o=0.: H(a, h, o + .0160); Sb = lambda a, h, o=0.: H(a, h, o + .0120); zf = H.fork(0)
    ray(it, So, [(0, hem + .016), (0, mix(hem, zf, .3)), (0, mix(hem, zf, .65)), (0, zf + .002)], SB, n=22, both=False, ends=(.55, 1.)); ray(it, So, [(0, zf + .002), (0, mix(zf, top, .4)), (0, nk(0) - .004)], SB, n=6, both=False, ends=(.8, .7)); ray(it, So, [(u, H.fork(u)) for u in (0, 1.2, 4, 9, 17, 27, 42, 60)], SB, n=22, ends=(1., .55))
    ray(it, Sb, [(180, hem + .012), (180, mix(hem, zf, .3)), (180, mix(hem, zf, .65)), (180, zf + .002)], SB, n=22, both=False); ray(it, Sb, [(180, zf), (180, mix(zf, top, .5)), (180, top - .016)], SB, n=7, both=False, ends=(1., .7))
    lb = curve((0, Z(b, 1.352, 1.318)), (.10, Z(b, 1.322, 1.295)), (.28, Z(b, 1.290, 1.268)), (.50, Z(b, 1.240, 1.224)), (.72, Z(b, 1.180, 1.180)), (.88, Z(b, 1.130, 1.145)), (1, Z(b, 1.090, 1.118))); plate(it, H, lambda t: mix(115, 119, t), lambda t: mix(173.5, 176.5, t), top - .010, lb, cols=(.06, .14, .24, .35, .46, .57, .68, .78, .87, .94), rows=(.07, .16, .28, .42, .56, .70, .82, .91, .96), off=lambda s, t: .0195 + .0050 * math.sin(math.pi * clamp(t * .8 + .1)) * math.sin(math.pi * clamp(s * .9 + .05)) - .003 * soft((s - .85) / .15), bevel='tblr', edges='tblr', lip=.035, bind=SB, name='back_leaf', **{**E, 'bw': .008, 'bd': .0036, 'th': .006})
    W_ = lambda t: H.w(mix(top, hem, t)) * 1.0; Se = lambda a, h, o=0.: (lambda t: H(a, h, o + ob((a / sd(t) + 1) / 2, t)))(clamp((top - h) / (top - zb(0)))); ins = lambda t: math.degrees(.013 / max(.05, H.w(mix(top, hem, t)))); band(it, Se, [(max(2.5, sd(t) - ins(t)), mix(nk(1.), zb(0), t)) for t in (.05, .14, .23, .32, .41, .50, .58, .65, .72, .79, .86, .92, .965)], SB, n=34, hw=.0013, up=.0012)
    tz = mix(top, hem, .70); tongue(it, lambda a, h, o=0.: H(a, h, o + .0097), 104, tz + .006, 58, tz - .010, SB, dn=-1, w=.0072 * f)
    collar(it, b, H, f, top); shoulders(it, b, f)
    J_, E_ = b.J['LeftArm'], b.E['LeftArm']; rw = raised(b, J_, (E_ - J_).normalized(), (E_ - J_).length, b.weights)
    it.clear(A.covers(b, 'torso'), only=('shirt',)); under(it, 'shirt', H, hem - .11, hem - .012, lambda a, z: False, share=Z(b, .70, .60), wide=2., bind=HP); under(it, 'shirt', H, hem - .012, hem + .035, lambda a, z: False, share=.79, wide=2.)
    under(it, 'shirt', H, hem + .035, Z(b, 1.45, 1.385), lambda a, z: hem + .06 < z < Z(b, 1.42, 1.36) and (a < 22 or a > 138), bind=SB, share=.88); slim(it, b, 'shirt'); gore(it, b, H, SB, UNDER, m0 - .06, off=lambda s, t: -.022 + .017 * (1 - soft((s - .12) / .25)), keep_front=62, sink=.008)
    for p in it.parts:      # behind, the cloth lies deeper, so it cannot break over the edge of the plate when an arm swings back
        if p['name'] != 'shirt': continue
        for i, v in enumerate(p['v']):
            if v.y < .02 or not m0 < v.z < Z(b, 1.465, 1.40): continue
            p.setdefault('over', {})[i] = rw(v); q = H.q(v.z); e = (abs(v.x / H.w(v.z)) ** q + abs(v.y / H.b(v.z)) ** q) ** (1 / q); m = 1 - .28 * soft((v.y - .02) / .05)
            if m < e < 1.15: p['v'][i] = Vector((v.x * m / e, v.y * m / e, v.z))
            k_ = .85 * (1 - soft((e - 1.) / .35)) * soft((v.z - Z(b, 1.21, 1.18)) / .05) * soft((v.y - .01) / .04)      # and round the shoulder blade it moves mostly with the plate
            if k_ > .01:
                o = {n: x * (1 - k_) for n, x in rw(v).items()}
                for n, x in SB(v).items(): o[n] = o.get(n, 0) + x * k_
                p.setdefault('over', {})[i] = o
    for p in it.parts:      # the shirt's hem below the waist band would stick out at the hips
        if p['name'] == 'shirt': k_ = [i for i, q in enumerate(p['f']) if min(p['v'][x].z for x in q) > hem - .030]; p['tone'] = [p['tone'][i] for i in k_]; p['f'] = [p['f'][i] for i in k_]
    return it

def collar(it, b, H, f, top):
    """One crisp curve that rises from inside the chest, higher behind and open at the throat, with an ivory lining just above the gold."""
    r = [(1.38, .140, .084, .150, 2.05), (1.425, .124, .086, .146, 2.05), (1.470, .110, .090, .137, 2.05), (1.525, .108, .102, .133, 2.05)] if b.k == 0 else [(1.32, .124, .076, .122, 2.05), (1.365, .110, .079, .112, 2.05), (1.408, .099, .084, .106, 2.05), (1.460, .096, .094, .105, 2.05)]
    N = Hull(r); N.keel = lambda a, h: .0045 * math.exp(-(((a + 180) % 360 - 180) / 16) ** 2); t = Z(b, 1.494, 1.434); up = lambda s: t - .040 * f * (1 - soft(s / .55)) + .010 * f * soft((s - .55) / .4); lw = lambda s: Z(b, 1.385, 1.325)
    plate(it, N, 0, 180, up, lw, cols=SP(14), rows=(.3, .65), off=.002, bevel='t', edges='t', bind=CH, center=True, name='collar', lip=.03, **{**E, 'bw': .006, 'bd': .0028})
    plate(it, N, 0, 180, lambda s: up(s) + .0095 * f, lambda s: up(s) - .020, cols=SP(14), rows=(.35, .7), off=lambda s, t: -.0055 + .002 * (1 - t), bevel='t', edges='t', bind=CH, center=True, name='lining', role='wrap', ramp=IVORY, lip=.02, **{**E, 'th': .004, 'bw': .003, 'bd': .0015})

def shoulders(it, b, f):
    """One long leaf from the collar down the outside of the arm, with a slimmer one beneath it that shows as an even crescent."""
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); o = Vector((-d.z, 0, d.x)).normalized(); o = o if o.x > 0 else -o; q = lambda t, r: (h + (e - h) * t + o * r); r0 = (.084, .079)[b.k]; LA = lambda v: (lambda w, S_: {S_ + 'Arm': w, S_ + 'Shoulder': 1 - w} if w < 1 else {S_ + 'Arm': 1})(mix(.12, 1., soft((abs(v.x) - h.x + .055 * f) / (.085 * f))), 'Left' if v.x > 0 else 'Right')
    P = [*Z(b, [(.112, 1.460), (.134, 1.470), (.158, 1.470)], [(.092, 1.401), (.110, 1.410), (.134, 1.409)]), (h.x + .030 * f, h.z + .087 * f), (h.x + .064 * f, h.z + .062 * f)] + [(p.x, p.z) for p in (q(.16, r0 * 1.06), q(.40, r0 * .98), q(.62, r0 * .90), q(.80, r0 * .84), q(1.0, r0 * .80))]
    G = Sweep(P, ((0, .074), (.20, .092), (.42, .090), (.7, .076), (1, .066)), ((0, .044 * f), (.12, .058 * f), (.30, .074 * f), (.5, .088 * f), (1, .074 * f)), ((0, h.y - .004), (.45, h.y - .006), (1, e.y + (h.y - e.y) * .15)))
    C = (.05, .12, .20, .29, .39, .5, .61, .71, .80, .88, .95); lf = lambda s: (max(0., 1 - abs(2 * s - 1) ** 1.75)) ** .82; ww = curve((0, 20), (.05, 36), (.14, 57), (.34, 82), (.55, 84), (.8, 74), (1, 60)); R_ = (.06, .14, .23, .33, .44, .56, .68, .80, .91)
    plate(it, G, -40, -6, .19, .40, cols=(.3, .5, .7), rows=(.25, .6), off=lambda s, t: -.060 + .036 * soft(t / .3), rim='', edges='', bind={'LeftShoulder': 1}, role='wrap', ramp=IVORY, name='pad', smooth=60)
    plate(it, G, lambda t: -ww(mix(.45, 1., t)) - 4, lambda t: ww(mix(.45, 1., t)) + 4, .44, lambda s: .475 + .475 * lf(s), cols=C, rows=(.2, .4, .6, .8), off=lambda s, t: -.0035 + .003 * t, bevel='blr', edges='blr', bind=LA, name='inner_leaf', lip=.02, inside=True, ramp=GILT, **E)
    so = lambda s, t: .0065 + .0085 * math.sin(math.pi * clamp(t * .85 + .08)); bt = lambda s: .425 + .475 * lf(s); plate(it, G, lambda t: -ww(t), lambda t: ww(t), lambda s: .050 * abs(2 * s - 1) ** 2, bt, cols=C, rows=R_, off=so, bevel='tblr', edges='tblr', bind=LA, name='leaf', lip=.025, inside=True, **{**E, 'bw': .008, 'bd': .0036})
    SG = lambda a, h, o=0.: G(a, h, o + so(.5, clamp(h / .9))); ray(it, SG, [(0, .30), (0, .48), (0, .68), (0, .875)], LA, n=12, ends=(.25, .9))
    J2, e2 = h, e; A1 = (e2 - J2); ribs(it, b, ('LeftArm', 'LeftForeArm'), J2, A1, A1.length * .43, A1.length * 1.04, 5, .0095, (1, 0, .3), 'arm_cloth', .0036, 'shirt')

def hands(b):
    it = new(b, 'Long Gauntlets', 'hands'); glove(it, b, HIDE); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm', 'LeftHand'), J, d, (1, 0, .3), ((.012, .012), (.05, .013), (.10, .0115), (.15, .0095), (L - .03, .0080), (L - .006, .0090), (L + .03, .0120))); V.keel = lambda a, h: .0055 * math.exp(-(((a + 180) % 360 - 180) / 24) ** 2)
    c_ = lambda s: math.cos(math.pi * clamp(abs(2 * s - 1), 0, 1)) * .5 + .5; tp = lambda s: .046 - .040 * f * c_(s) ** 1.4; bt = lambda s: L - .010 + .010 * c_(s); sh = lambda s, t: .001 + .003 * (1 - soft(t / .3))
    plate(it, V, -180, 180, tp, bt, cols=SP(16), rows=(.12, .32, .55, .80), off=sh, bevel='tb', edges='tb', bind=B, name='shell', lip=.03, ramp=GILT, **E)
    wl = curve((0, 14), (.07, 42), (.18, 68), (.34, 86), (.55, 84), (.75, 68), (.90, 42), (1, 14)); h0, h1 = -.026 * f, L + .020 * f; lo_ = lambda s, t: .0065 + .0060 * math.sin(math.pi * clamp(t)) + .004 * soft((t - .85) / .15)
    plate(it, V, lambda t: -wl(t), wl, h0, h1, cols=(.07, .17, .28, .39, .5, .61, .72, .83, .93), rows=(.05, .12, .21, .32, .44, .57, .70, .81, .90, .96), off=lo_, bevel='tblr', edges='tblr', bind=B, name='leaf', lip=.02, inside=True, **{**E, 'bw': .007, 'bd': .0034})
    S4 = lambda a, h, o=0.: V(a, h, o + lo_(.5, clamp((h - h0) / (h1 - h0)))); 
    p, x, n, u = hand_frame(b); hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); HB_ = {'LeftHand': 1}
    M = Limb(b, hb, hh, ht - hh, n, [(k * hl, .0085) for k in (.05, .3, .6, .85, 1.)], second=(0, 1, 0), half=.012); wk = curve((0, 34), (.3, 60), (.65, 74), (.9, 62), (1, 44))
    plate(it, M, lambda t: 22 - wk(t), lambda t: 22 + wk(t) * 1.05, -.06 * hl, lambda s: hl * (.92 - .10 * abs(2 * s - .95) ** 2), cols=(.13, .27, .42, .58, .73, .87), rows=(.15, .35, .55, .75, .9), off=lambda s, t: .0025 + .0025 * math.sin(math.pi * t), bevel='blr', edges='blr', bind=HB_, name='hand_plate', lip=.010, **{**E, 'bw': .005, 'th': .004})
    it.clear(A.covers(b, 'hands'), .002, only=('glove',)); M.tuck(it, 'glove', -.05 * hl, .93 * hl, .0050, lambda u: (u - hh).dot(n) > .0)
    for g in it.parts:
        if g['name'] == 'glove': g.setdefault('over', {}).update({j: {('Left' if v.x > 0 else 'Right') + 'Hand': 1} for j, v in enumerate(g['v']) for q in [Vector((abs(v.x), v.y, v.z)) - hh] if -.02 * hl < q.dot((ht - hh).normalized()) < .92 * hl and q.dot(n) > .008})
    V.tuck(it, 'glove', .0, L - .001, .009); return it

def hip_hull(b):
    if b.k == 0: r = [(.58, .212, .152, .186, 2.15), (.66, .214, .152, .187, 2.15), (.74, .211, .149, .185, 2.15), (.83, .200, .143, .179, 2.15), (.91, .181, .134, .165, 2.15), (.97, .157, .126, .143, 2.15), (1.02, .143, .120, .120, 2.15), (1.06, .137, .117, .111, 2.15)]
    else: r = [(.60, .212, .144, .179, 2.1), (.69, .214, .144, .180, 2.1), (.77, .211, .140, .178, 2.1), (.86, .199, .131, .170, 2.1), (.95, .175, .117, .154, 2.1), (1.01, .146, .108, .122, 2.1), (1.06, .126, .106, .096, 2.1), (1.10, .117, .104, .085, 2.1)]
    return Hull(r)

def legs(b):
    """Two long leaves on each hip, a small one between them in front, and one tapering tail plate behind."""
    it = new(b, 'Leaf Leg Armor', 'legs'); trousers(it, low=-.004, ramp=IVORY); H = hip_hull(b); f = (1., .97)[b.k]; belt = Z(b, 1.066, 1.108); bb = belt - .034; q0 = Z(b, 0., .024); z = lambda m: m + q0
    BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12)); fw = lambda v: soft((-v.y - .01) / .07); mid = lambda k_: lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(mix(k_, 1., fw(v)) * soft((bb - mix(.02, -.01, fw(v)) - v.z) / mix(.22, .14, fw(v))), clamp(.5 + v.x / mix(.16, .12, fw(v)))); B = mid(.86)
    plate(it, H, 0, 180, lambda s: belt - .014 * (1 - soft(s / .45)) - .012 * soft((s - .6) / .4), bb, cols=SP(12), rows=(.5,), off=.0120, bevel='tb', edges='tb', bind=BT, center=True, ramp=GILT, name='waist_band', **{**E, 'th': .005, 'bw': .004})
    sink = lambda t, d=.024, e=.40: -d * (1 - soft(t / e))
    BO = lambda v: (lambda w, x: {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w} if w > 0 else HP)(.97 * soft((bb + .01 - v.z) / .13), clamp(.5 + v.x / .23))
    plate(it, H, -30, 30, bb - .01, lambda s: z(.805), cols=SP(9), rows=SP(7), off=lambda s, t: -.028 + .004 * t, rim='', bevel='b', edges='b', bind=BO, both=False, role='wrap', ramp=IVORY, name='cloth', lip=.012, smooth=66)
    def BL(v):      # in front, near the middle, the leaves move with the small leaf over them; lower down and at the sides with their own thigh
        q = soft((.105 - abs(v.x)) / .05) * soft((v.z - z(.735)) / .10) * soft((-v.y - .03) / .04); m = {}
        for w, k_ in ((B(v), 1 - q), (BO(v), q)):
            for n_, g in w.items(): m[n_] = m.get(n_, 0.) + g * k_
        return {n_: g for n_, g in m.items() if g > 1e-4}
    tz = bb + .010; hc = (.04, .09, .15, .22, .29, .36, .43, .50, .57, .64, .71, .78, .85, .91, .96); hr = (.08, .17, .27, .38, .50, .62, .74, .86, .94)
    inn = curve((0, z(.905)), (.07, z(.815)), (.16, z(.725)), (.27, z(.660)), (.38, z(.632)), (.50, z(.628)), (.64, z(.650)), (.80, z(.730)), (1, z(.83)))
    plate(it, H, -3, 128, tz, inn, cols=hc[::2] , rows=hr[::2], off=lambda s, t: .0045 + sink(t, .011, .22) + .004 * t, bevel='bl', edges='bl', bind=BL, name='inner_leaf', lip=.03, ramp=GILT, **E)
    leaf = curve((0, z(.952)), (.08, z(.890)), (.18, z(.800)), (.30, z(.700)), (.42, z(.622)), (.53, z(.585)), (.63, z(.598)), (.76, z(.665)), (.88, z(.752)), (1, z(.830))); ho = lambda s, t: .0115 + sink(t, .001, .22) + .014 * t * math.sin(math.pi * clamp(s * 1.05))
    plate(it, H, 9, 162, tz, leaf, cols=hc, rows=hr, off=ho, bevel='tbl', edges='tbl', bind=BL, name='hip_leaf', lip=.03, **{**E, 'bw': .008, 'bd': .0036})
    Sh = lambda a, h, o=0.: (lambda s: H(a, h, o + ho(s, clamp((tz - h) / (tz - leaf(s))))))(clamp((a - 9) / 153)); band(it, Sh, [(mix(9, 162, s) + 3.2 * (1 - soft(s / .3)), leaf(s) + .0135) for s in (.02, .08, .14, .20, .27, .34, .41, .48, .54, .60)], BL, n=26, hw=.0013, up=.0012); ray(it, Sh, [(mix(9, 162, .535), leaf(.535) + .012), (mix(9, 162, .52), z(.68)), (mix(9, 162, .50), z(.78)), (mix(9, 162, .47), z(.90)), (mix(9, 162, .46), tz - .006)], BL, n=16, ends=(1., .5)); tongue(it, Sh, 106, z(.905), 146, z(.888), BL, dn=-1, w=.0120 * f)
    # behind, one long plate over both, hollowed along the middle
    tw = curve((0, 34), (.12, 42), (.30, 47), (.50, 43), (.70, 33), (.86, 20), (.95, 11), (1, 4)); zt = z(.545); to = lambda s, t: .0195 + sink(t, .002, .20) + .017 * t - .0065 * math.exp(-((s - .5) / .17) ** 2) * soft(t / .12)
    plate(it, H, lambda t: 180 - tw(t), lambda t: 180 + tw(t), tz, zt, cols=(.07, .16, .26, .36, .44, .5, .56, .64, .74, .84, .93), rows=(.07, .15, .24, .33, .42, .51, .60, .68, .76, .83, .89, .94, .975), off=to, bevel='tblr', edges='tblr', bind=B, both=False, name='tail', lip=.03, inside=True, **{**E, 'bw': .008, 'bd': .0036})
    St = lambda a, h, o=0.: H(a, h, o + to(.5, clamp((tz - h) / (tz - zt)))); ray(it, St, [(180, bb - .004), (180, z(.92)), (180, z(.80)), (180, z(.68)), (180, zt + .014)], B, n=24, both=False, ends=(1., .6))
    # in front a small leaf carries the tongue of the chest and its line on below the waist band
    BC = lambda v: (lambda w: {'LeftUpLeg': w, 'RightUpLeg': w, 'Hips': 1 - 2 * w} if w else HP)(.17 * soft((bb - v.z) / .10))
    ow = curve((0, 15), (.25, 17.5), (.55, 14.5), (.8, 8.5), (1, 2.)); so = lambda s, t: .0185 + sink(t, .006, .20) + .004 * t; plate(it, H, lambda t: -ow(t), ow, tz, z(.922), cols=(.1, .24, .38, .5, .62, .76, .9), rows=(.15, .3, .45, .6, .75, .88, .95), off=so, bevel='tblr', edges='tblr', bind=BC, both=False, name='center_leaf', lip=.02, inside=True, **E)
    pass
    BF = lambda v: BL(v) if v.y < 0 else B(v) if v.z < Z(b, .89, .93) else HP      # in front the trousers move with the plates over them
    knees(it, b, f)
    for p in it.parts:
        if p['name'] == 'trousers': p.setdefault('over', {}).update({i: HP for i, v in enumerate(p['v']) if v.y > .045 and v.z > Z(b, .86, .885)})
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', H, Z(b, .80, .82), 1.2, lambda a, z: False, share=.76, wide=1.5, bind=BF); under(it, 'trousers', H, bb - .004, 1.2, lambda a, z: False, share=.74, wide=1.5, bind=HP); under(it, 'trousers', H, Z(b, .89, .93), bb - .004, lambda a, z: False, share=.68, wide=1.5, bind=BF); seat(it, H, Z(b, .770, .795), bb - .004, B, share=.66); it.shin.tuck(it, 'trousers', .030, .60, .012); return it

def knees(it, b, f):
    """The shin plate rises over the knee in one leaf, and a second leaf covers the calf."""
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); dn = (ank - J).normalized(); FR, O = (0, -1, 0), (1, 0, 0); hz = lambda z: J.z - z; L = (ank - J).length; an = lambda a: (a + 180) % 360 - 180
    G = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, dn, FR, ((-.10, .020), (-.05, .017), (.0, .015), (.05, .013), (.09, .015), (.14, .017), (.20, .013), (.27, .0055), (L - .085, .0045), (L - .02, .010)), O, half=.024); G.keel = lambda a, h: .0060 * math.exp(-(an(a) / 24) ** 2); it.shin = G; bt = hz(Z(b, .146, .144)); cz = hz(Z(b, .462, .474))
    ct = lambda s: cz + .016 * abs(2 * s - 1) ** 2 - .012 * math.exp(-((s - .5) / .2) ** 2); plate(it, G, 82, 278, ct, bt - .006, cols=(.08, .18, .30, .42, .5, .58, .70, .82, .92), rows=(.12, .28, .45, .62, .78, .90), off=lambda s, t: .0005 + .004 * (1 - soft(t / .2)) + .004 * soft((t - .86) / .14), bevel='tb', edges='tb', bind=KN, name='calf', lip=.03, **E)
    kt = hz(Z(b, .542, .555)); wl = curve((0, 9), (.05, 27), (.11, 42), (.20, 58), (.30, 74), (.42, 92), (.60, 98), (1, 100)); bot = lambda s: bt - .016 + .046 * f * max(0., 1 - abs(2 * s - 1) * 1.35) ** 1.25; go = lambda s, t: .0055 + .0035 * math.sin(math.pi * clamp(t * 1.6)) + (.003 + .017 * max(0., 1 - abs(2 * s - 1) * 1.35)) * soft((t - .80) / .2)
    plate(it, G, lambda t: -wl(t), wl, kt, bot, cols=(.06, .14, .23, .32, .41, .5, .59, .68, .77, .86, .94), rows=(.035, .08, .13, .19, .26, .34, .44, .56, .69, .82, .92), off=go, bevel='tblr', edges='tblr', bind=KN, name='greave', lip=.02, inside=True, **{**E, 'bw': .0075, 'bd': .0034})
    S4 = lambda a, h, o=0.: G(a, h, o + go(.5, clamp((h - kt) / (bot(.5) - kt)))); 
    tl = mix(kt, bt, .42); tongue(it, lambda a, h, o=0.: G(a, h, o + .0012), 142, tl - .006, 92, tl + .008, KN, w=.0068 * f)
    T_ = Limb; U = (J - hip); ribs(it, b, ('LeftUpLeg', 'LeftLeg'), hip, U, U.length * .50, U.length * 1.10, 6, .0085, FR, 'leg_cloth', .0030, top_=.2)

def feet(b):
    it = new(b, 'Slim Shoes', 'feet'); f = (1., .94)[b.k]; FT = {'LeftFoot': 1}; top = Z(b, .178, .176)
    F, Q, hq, arch0 = shoe(it, b, GILT, SOLE, top, finish=True, snug=.003, grow=.0035, nose=True); D, W_, d0, d1 = F.D, F.W, F.d0, F.d1; toe = d1 - .078 * f
    cw = curve(*[(d, (arch0(88, d).dot(W_) + arch0(-88, d).dot(W_)) / 2) for d in [mix(d0 + .06, d1, i / 8) for i in range(9)]]); nar = lambda p: p - W_ * (p.dot(W_) - cw(p.dot(D))) * (.10 * soft((p.dot(D) - d0 - .06) / .08) + .12 * soft((p.dot(D) - d1 + .10) / .10))      # slimmer than the foot rule asks
    def arch(a, d, o=0.): p = nar(arch0(a, d, o + .0075)); p.z = max(p.z, .0172); return p
    x0, x1 = d0 + .075 * f, d1 - .004; fo = lambda s, t: .0035 * soft((t - .82) / .16) + .0035 * soft((1 - t) / .25) + .0035 * soft((.55 - t) / .2)
    def fb(v): w = soft((Vector((abs(v.x), v.y, v.z)).dot(D) - toe + .030) / .050); n = 'Left' if v.x > 0 else 'Right'; return {k: x for k, x in ((n + 'ToeBase', w), (n + 'Foot', 1 - w)) if x > 0}
    # one long leaf from the ankle to the toe, with a visible edge over the bronze shoe
    fw_ = curve((0, 34), (.12, 58), (.35, 78), (.6, 80), (.80, 70), (.92, 52), (1, 34)); plate(it, arch, lambda t: -fw_(t), fw_, x0, x1, cols=(.08, .18, .28, .39, .5, .61, .72, .82, .92), rows=(.07, .16, .28, .42, .55, .67, .78, .87, .94), off=fo, bevel='tblr', edges='tblr', bind=fb, name='foot_plate', lip=.012, **{**E, 'smooth': 75, 'bw': .006, 'bd': .003})
    pass
    for p in it.parts:
        if p['name'] in ('toe', 'vamp'): p['bind'] = fb; p.pop('over', None)      # the shoe bends exactly as the plate on it
        if p['name'] in ('toe', 'vamp'): p['v'] = [(lambda q: Vector((math.copysign(q.x, v.x), q.y, v.z)))(nar(Vector((abs(v.x), v.y, v.z)))) for v in p['v']]
        if p['name'] == 'sole': p['v'] = [(lambda q: Vector((math.copysign(q.x, v.x), q.y, v.z)))(nar(Vector((abs(v.x), v.y, v.z)))) for v in p['v']]; p.setdefault('over', {}).update({i: {('Left' if v.x > 0 else 'Right') + 'Foot': 1} for i, v in enumerate(p['v']) if Vector((abs(v.x), v.y, v.z)).dot(D) < d0 + .10})
        if p['name'] != 'quarter': continue
        for i, v in enumerate(p['v']):      # it ends well inside the plate
            q = Vector((abs(v.x), v.y, v.z)); t = soft((q.dot(D) - d0 - .085) / .03) * soft((.11 - v.z) / .03)
            if t: q = q - W_ * (q.dot(W_) - cw(q.dot(D))) * .22 * t; p['v'][i] = Vector((math.copysign(q.x, v.x), q.y, q.z))
        LR = 'Left' if sum(v.x for v in p['v']) > 0 else 'Right'; w = lambda v: soft((v.z - .108) / (top - .118)); p.setdefault('over', {}).update({i: {LR + 'Foot': 1 - w(v), LR + 'Leg': w(v)} if 0 < w(v) < 1 else {LR + ('Leg' if w(v) else 'Foot'): 1} for i, v in enumerate(p['v'])})
    return it

def head(b):
    """An egg that narrows toward the top. The shell runs down over the nape in one long leaf, a slimmer leaf shows beneath it, and a brow leaf comes to a soft point between the eyes."""
    TL = .024; it = new(b, 'Dawn Helm', 'head'); M = Head(b, .011); f = (1., .95)[b.k]; eye, chin, ap = Z(b, 1.592, 1.552), Z(b, 1.488, 1.438), Z(b, 1.738, 1.696); rx, rf, cy = M.rx * 1.01, M.ry * 1.01, M.cy; fr = lambda x, y, h: Vector((x, cy - y, h)); z0 = eye + .022; tip = Z(b, 1.508, 1.454)
    dome = [(z0 + (ap - z0) * u, q * (.985 - .13 * u), q * 1.04, q * 1.09, 2.1 - .1 * u) for u in (0., .25, .47, .66, .82, .93, .985) for q in [(1 - u ** 2.0) ** .52]]
    H = Hull([(z, w * rx, a * rf, c * rf, k) for z, w, a, c, k in sorted([(chin - .03, .50, .84, .90, 2.0), (chin + .035, .76, .99, .95, 2.05), (eye - .02, .95, 1.06, 1.06, 2.1), (ap, .001, .001, .001, 2.)] + dome)], fr); cg = lambda a: (lambda u: min(u, 180 - u))(abs((a + 180) % 360 - 180)); bk = lambda a: 180 - abs((a + 180) % 360 - 180)
    tl = curve((tip - .02, 1.1), (tip, 1.), (tip + .030, .62), (tip + .070, .22), (tip + .110, .0)); wd = lambda h: 52
    KL = lambda k_: lambda a, h: .0050 * math.exp(-(cg(a) / 13) ** 2) * soft((h - eye + .02) / .05) * soft((ap - h) / .02) + (.013 * math.exp(-(a / 26) ** 2) * soft((eye + .03 - h) / .05) if abs((a + 180) % 360 - 180) < 90 else 0.) + k_ * TL * tl(h) * math.exp(-(bk(a) / wd(h)) ** 2)
    K1 = KL(1.); H.keel = lambda a, h: K1(a, h) + .050 * f * math.exp(-(bk(a) / 17) ** 2) * soft((h - eye + .075) / .125) * (1 - .5 * soft((h - eye - .055) / .06)); H0 = copy.copy(H); H0.keel = KL(0.)      # behind, the bronze shell sweeps out to carry the tip of the crown leaf
    br = lambda s: eye + .017 - .024 * f * (1 - soft(s / .30)); edge = curve((.36, br(.36)), (.42, eye + .006), (.48, eye - .014), (.55, eye - .036), (.63, eye - .054), (.72, eye - .064), (.84, mix(eye - .064, tip, .35)), (.93, mix(eye - .064, tip, .75)), (1., tip))
    lo = lambda s: br(s) if s < .36 else edge(s); so = lambda s, t: .004 + .004 * soft((t - .55) / .4) + .003 * soft((s - .45) / .4) * soft((t - .55) / .45) ** 1.5
    plate(it, H, 0, 180, lambda s: eye + .085 + .028 * soft((s - .72) / .2), lo, cols=(.04, .09, .14, .20, .27, .34, .42, .48, .54, .60, .67, .75, .82, .88, .93, .97), rows=(.25, .45, .62, .76, .88), off=lambda s, t: so(s, mix(.5, 1., t)), ramp=GILT, bevel='b', edges='b', bind=HD, center=True, name='skull', lip=.014, **{**E, 'th': .006, 'bw': .007})
    il = lambda s: edge(mix(.52, 1., s)) - .015 * f * math.sin(math.pi * clamp(s * 1.02)) ** .7 + .004 * soft((s - .9) / .1); plate(it, H, 93.6, 180, lambda s: il(s) + .045, il, cols=(.10, .22, .35, .48, .61, .74, .87, .95), rows=(.4, .75), off=lambda s, t: -.0035 + .003 * t - .006 * (1 - soft(s / .2)), bevel='b', edges='b', bind=HD, center=True, name='nape_leaf', lip=.012, ramp=GILT, **E)
    # the crown: one long leaf from a soft point between the eyes back over the ear to the nape, a clear step above the bronze shell
    ze = eye + .050
    def HC(a, h, o=0.):      # the skull's surface with a low keel, drawn out behind into a free tip that keeps the height of the crown
        w = math.exp(-(bk(a) / 17) ** 2) * clamp((ap - h) / (ap - ze), 0, 1.15) ** 1.25; p = H0(a, h, o + .017 * f * math.exp(-(cg(a) / 8) ** 2) * soft((h - eye - .03) / .05)); return Vector((p.x * (1 - .45 * w), p.y + .070 * f * w, p.z + f * (.100 * w - .046 * w * w)))
    ce = curve((0, eye - .008 * f), (.035, eye + .008), (.09, eye + .030), (.18, eye + .046), (.32, eye + .050), (.46, eye + .046), (.60, eye + .036), (.74, eye + .032), (.87, eye + .040), (.95, eye + .048), (1, ze)); lo2 = lambda s, t: .0125 - .0055 * soft((t - .80) / .20) * (1 - soft(s / .09)) + .007 * math.exp(-((s - .5) / .17) ** 2) * t ** 2
    plate(it, HC, 0, 180, ap, ce, cols=(.018, .04, .07, .11, .16, .22, .29, .36, .44, .52, .60, .68, .76, .83, .89, .94, .975), rows=(.06, .13, .22, .32, .43, .54, .66, .78, .89, .95), off=lo2, bevel='b', edges='b', bind=HD, center=True, name='crown', lip=.030, inside=True, **{**E, 'th': .007, 'bw': .007, 'bd': .0036})
    close_crown(it, 'crown', Vector((0, cy, ap + .0015)), .016, dz=.02); dk = lambda a, h, o=0.: H(a, h, o - .006); plate(it, dk, 0, 150, eye + .032, lambda s: chin + .006 + .060 * f * soft((s * 150 - 6) / 95) ** 1.1, cols=(.1, .25, .45, .72, .89), rows=(.2, .45, .75), off=0., rim='', edges='', bind=HD, center=True, name='slit', role='dark', ramp=DARK, smooth=60)
    ct = lambda s: br(.56 * s) - .0115 * f - .0125 * f * math.sin(math.pi * clamp(s / .80)) ** 1.3; cb = lambda s: chin - .012 * f + .060 * f * soft((s - .05) / .9) ** 1.1
    plate(it, H, lambda t: mix(4.2, 2.4, t), 108, ct, cb, cols=(.07, .16, .27, .40, .54, .70, .86), rows=(.2, .45, .72), off=lambda s, t: .0020 + .002 * t - .009 * soft((s - .62) / .20), bevel='tbl', edges='tblr', bind=HD, name='cheek', lip=.012, **{**E, 'th': .006})
    cf = lambda a, h, o=0.: HC(a, h, o + lo2(0., clamp((ap - h) / (ap - ce(0.))))); cb_ = lambda a, h, o=0.: HC(a, h, o + lo2(1., .5)); zb = ce(1.); ray(it, cf, [(0, ce(0.) + .006), (0, eye + .045), (0, mix(eye, ap, .62)), (0, mix(eye, ap, .86)), (0, ap - .004)], HD, n=18, both=False, ends=(.6, 1.)); ray(it, cb_, [(180, ap - .004), (180, mix(zb, ap, .86)), (180, mix(zb, ap, .60)), (180, mix(zb, ap, .30)), (180, mix(zb, ap, .12)), (180, zb + .004)], HD, n=22, both=False)
    cord(it, [cf(0, ap - d, -.0012) for d in (.034, .025, .017, .011, .0065, .003, .001)] + [Vector((0, cy, ap + .0030))] + [cb_(180, ap - d, -.0012) for d in (.001, .003, .0065, .011, .017, .025, .034)], .0042, RAY, HD, 'ray', n=7, up=lambda p: (1, 0, 0))      # closes the crown
    aventail(it, b, H0, chin, f); return it

def aventail(it, b, H, chin, f):
    """Mail from the helmet's rim down into the collar."""
    z1, z0 = chin + .055, Z(b, 1.452, 1.398); wn = (.086, .074)[b.k]; N = Hull([(z0, wn * 1.02, .066 * f, (.106, .094)[b.k], 2.1), (chin, wn, .074 * f, (.104, .092)[b.k], 2.1)]); zi = chin + .030; chn = lambda a, z: .016 * b.k * soft(1 - abs(a) / 45) * soft((z - chin + .025) / .02); drape = lambda a, z, o=0.: N(a, z, o + chn(a, z)).lerp(H(a, z, o - .0075), soft((z - chin + .004) / (zi - chin + .004)))
    plate(it, drape, 0, 180, lambda s: z1 + .045 * soft((s - .35) / .2), curve((0, z0), (.32, z0 + .006), (.52, mix(z0, chin, .8)), (.70, chin - .034), (1, chin - .042)), cols=(.08, .18, .30, .42, .55, .68, .84), rows=(.27, .44, .58, .76), off=0., rim='', bevel='b', edges='b', th=.005, lip=.01, bind=lambda v: (lambda w: {'Head': w, 'Neck': 1 - w} if w > 0 else {'Neck': 1})(clamp((v.z - chin + .01) / .04)), center=True, role='wrap', ramp=IVORY, name='aventail', smooth=60)

A.SETS['dawnmetal'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
