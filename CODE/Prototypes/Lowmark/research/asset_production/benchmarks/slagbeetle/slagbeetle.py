# Slag beetle plate: whole glossy beetle shells wired over black hide. Reference: benchmarks/references/Ranged/08 Slag beetle plate.png, build brief: benchmarks/briefs/ranged/08_SLAG_BEETLE_PLATE.md.
# What makes it its own: a carapace. Swollen shells that part along a middle line on chest, shoulders, hips, knees, shins and back, lapped belly bands, a collar shield, and low ridges fanning over hood, chest and back.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import close_crown, Hull, Limb, Sweep, under, plate, curve, line, soft, clamp, mix, gore, seat
from hide import Norm, Cape, beneath, tube, fold, cord, strap, shoe, seam
from slab import slat, normal, rivet
from drape import cape_bind, cape_sleeve
from fur import buckle
SHELL = ('#1b181f', '#3b3643', '#5d5768', '#958ea2'); DEEP = ('#121014', '#26232a', '#3b3741', '#5a5563'); HIDE = ('#110f0f', '#232020', '#35302f', '#514a48'); CLOTH = ('#0e0e10', '#1d1d20', '#2c2c30', '#45454b'); DARK = ('#14110f', '#28221e', '#3b332e', '#574c45'); PANTS = ('#120f0e', '#231e1c', '#342d2a', '#4e4540')
WIRE = ('#0e0d0e', '#1c1a1b', '#2e2b2c', '#4a4646'); BELT = ('#17110d', '#2d2019', '#443128', '#655045'); IRON = ('#1a191b', '#363438', '#565359', '#87838b'); SOLE = ('#15100d', '#29201a', '#3e3129', '#5b4b40'); INK = ('#08080a', '#0f0f12', '#18181c', '#26262b')
new = lambda b, n, slot: Worn(b, 'x', 'Slag Beetle ' + n, slot, 'steel', 9000, metal=SHELL); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); U = Vector((0, 0, 1))
CASE = dict(rim='', bw=.0040, bd=.0020, th=.0080, smooth=58, role='metal', ramp=SHELL)      # one polished shell: a swollen curve with a plain blunt lip
HARD = {**CASE, 'th': .0055, 'bw': .0028, 'bd': .0014, 'smooth': 44}      # a thinner, harder lip
swell = lambda k: (lambda s, t: k * (math.sin(math.pi * clamp(s, .01, .99)) * math.sin(math.pi * clamp(t, .01, .99))) ** .62)
arc = lambda s, p=2.6: 1 - abs(2 * s - 1) ** p
rn = lambda s, p=2.2: math.sqrt(max(0., 1 - abs(2 * s - 1) ** p))
cleft = lambda s, w=.05, c=.5: math.exp(-(abs(s - c) / w) ** 1.2)      # the split down the middle of a shell
lip = lambda it, P, bind, r=.0045, both=True: cord(it, P, r, DEEP, bind, 'lip', n=5, both=both, role='metal')      # the rolled dark edge
wire = lambda it, P, bind, both=True: cord(it, P, .0028, WIRE, bind, 'wire', n=4, both=both)

class Lie:
    """The visible face of a plate as a surface: angle and height in, a point on the finished shell out."""
    def __init__(s, S, a0, a1, top, bot, off, rel): s.S, s.a0, s.a1, s.top, s.bot, s.off, s.rel = S, a0, a1, top, bot, off, rel
    def __call__(s, a, h, o=0.):
        t = .5
        for _ in range(4): u = clamp((a - s.a0(t)) / (s.a1(t) - s.a0(t)) if s.a1(t) != s.a0(t) else .5); t = clamp((h - s.top(u)) / (s.bot(u) - s.top(u)))
        return s.S(a, h, s.off(u, t) + s.rel(u, t) + o)

def vein(it, S, path, bind, w=.0125, up=.0070, n=14, both=True, ends=(.80, .12), ramp=SHELL):
    """A low rounded ridge that swells and runs out, laid on the shell along points of (angle, height)."""
    T = [i / (len(path) - 1) for i in range(len(path))]; A_, H_ = (curve(*[(t, p[k]) for t, p in zip(T, path)]) for k in (0, 1)); P = [S(A_(i / n), H_(i / n)) for i in range(n + 1)]; v = []; m = 5
    for i in range(n + 1):
        t = i / n; d = (P[min(n, i + 1)] - P[max(0, i - 1)]).normalized(); N = normal(S, A_(t), H_(t)); x = d.cross(N).normalized(); g = mix(ends[0], 1., soft(t / .3)) * mix(ends[1], 1., soft((1 - t) / .4)); v += [P[i] + x * w * g * q + N * (up * g * k if k > 0 else k) for q, k in ((-1., -.0025), (-.42, .72), (0., 1.), (.42, .72), (1., -.0025))]
    it.put(v, [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(n) for j in range(m - 1)], 'metal', bind, (lambda p: normal(S, A_(.5), H_(.5))), both, tone=.06, closed=False, name='vein', smooth=70, ramp=ramp)

def cape(b):
    if b.k == 0: return Cape([(.088, 1.480), (.146, 1.472), (.208, 1.460), (.262, 1.424), (.306, 1.356), (.364, 1.232)], [(.104, 1.432), (.142, 1.388), (.176, 1.342), (.199, 1.300), (.210, 1.262), (.214, 1.215)], [(.066, 1.496), (.092, 1.456), (.120, 1.398), (.142, 1.325), (.152, 1.255), (.156, 1.175)], .060)
    return Cape([(.076, 1.426), (.121, 1.415), (.174, 1.402), (.220, 1.368), (.259, 1.315), (.312, 1.228)], [(.088, 1.380), (.124, 1.340), (.164, 1.298), (.186, 1.264), (.193, 1.236), (.192, 1.200)], [(.040, 1.442), (.062, 1.406), (.081, 1.351), (.097, 1.293), (.105, 1.242), (.108, 1.185)], .045)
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
    it = new(b, 'Wing Cases', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=CLOTH, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.032, 1.076); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; cb0 = cape_bind(b, C, arm=.66, back=.62, start=.125); vb = calm(b); W = dict(role='wrap', smooth=62)
    SB = lambda v: (lambda w: {n: x for n, x in {'Spine1': 1 - w, 'Spine2': w}.items() if x > 1e-4})(soft((v.z - hem) / .27))      # the plates bend with the back only, spread over the whole height
    def cb(p):      # along the spine the cloth stays with the chest
        t = (1 - soft((abs(p.x) - .055) / .075)) * soft((p.y - C.cy) / .05); o = {n: x * (1 - t) for n, x in cb0(p).items()}; o['Spine2'] = o.get('Spine2', 0) + t; return {n: x for n, x in o.items() if x > 1e-4}
    tp, ny = b.cut['neck'] + .006, b.J['Neck'].y
    for p in it.parts:
        for v in p['v']:
            if abs(v.z - tp) < .002 and v.y > ny - .06: v.z += .050 * soft((v.y - ny + .06) / .10); v.y += .003
    # black hide underneath; in front one shell that narrows to the belt, behind a pair of wing cases that meet at the spine
    top = lambda a: Z(b, 1.285, 1.240) + .120 * f * abs(math.cos(rad(a))) ** .9; zb = Z(b, 1.074, 1.117)
    for q, sg in ((0, 1), (180, -1)): plate(it, H, q, q + sg * 93, lambda s: top(93 * s) - (.050 * f * (1 - soft(s / .6)) if q else 0), hem, cols=SP(8), rows=SP(7), off=.003, rim='', bevel='', edges='b', th=.005, lip=.012, bind=SB, center=True, name='vest', ramp=CLOTH, **W)
    # two shell halves meet in a split down the front and wrap under the arms; three bands beneath them, each tucked under the one above
    z = lambda m, w: Z(b, m, w); up = top(0) - .012; lo = z(1.108, 1.144); a0 = curve((0, .8), (.9, .8), (1, 2)); a1 = curve(*Z(b, ((0, 42), (.15, 53), (.28, 68), (.40, 80), (.50, 79), (.64, 63), (.80, 41), (.92, 22), (1, 9)), ((0, 40), (.15, 50), (.28, 64), (.40, 78), (.50, 77), (.64, 61), (.80, 39), (.92, 21), (1, 9))))
    ct = lambda s: up - .030 * f * s ** 1.6; cb_ = lambda s: lo + .006 * s; co = lambda s, t: .0135 - .016 * (1 - soft(t / .30)) + .005 * soft((t - .86) / .14)
    cr = lambda s, t: (Z(b, .022, .017) * (1 - s ** 2.6) ** .7 * (1 - .55 * math.exp(-(s / .10) ** 1.2)) + .002) * curve((0, .15), (.18, .7), (.38, 1), (.60, .9), (.85, .55), (1, .3))(t)
    plate(it, H, a0, a1, ct, cb_, cols=(.05, .12, .24, .38, .53, .68, .82, .93), rows=(.10, .22, .34, .45, .56, .68, .80, .91), off=co, relief=cr, keep=True, bevel='blr', edges='blr', bind=SB, name='chest', lip=.016, **CASE)
    F = Lie(H, a0, a1, ct, cb_, co, cr); at = lambda s, t, o=0.: H(mix(a0(t), a1(t), s), mix(ct(s), cb_(s), t), co(s, t) + cr(s, t) + o)
    lip(it, [at(.0, t, -.001) for t in (.30, .45, .60, .75, .88)] + [at(.02, .97, -.001)] + [at(s, 1., -.001) for s in (.12, .28, .45, .62, .80, .94)] + [at(1., t, -.001) for t in (.92, .80, .66, .52)], SB)
    ED = dict(ends=(.55, .03), n=10, w=.0125, up=.0052); vein(it, F, [(5, z(1.135, 1.164)), (12, z(1.180, 1.196)), (21, z(1.230, 1.230)), (33, z(1.276, 1.262)), (z(50, 47), z(1.306, 1.284))], SB, **ED); vein(it, F, [(4, z(1.200, 1.212)), (7, z(1.245, 1.242)), (12, z(1.285, 1.270)), (z(20, 19), z(1.325, 1.303))], SB, **ED)
    zs = [z(1.205, 1.216), z(1.160, 1.182), z(1.113, 1.146), zb - .008]; wd = (76, 66, 54)
    for i in (2, 1, 0):
        o = (.0125, .0090, .0055)[i]; t_, b_ = zs[i] + .022, zs[i + 1]; w0, w1 = wd[i] + 5, wd[i] - 5; bb_ = lambda s, b_=b_: b_ - .006 * (1 - s ** 2) + .012 * s ** 3; a_ = lambda t, w0=w0, w1=w1: mix(w0, w1, t); of = lambda s, t, o=o: o - .006 * (1 - soft(t / .4)) + .003 * soft((t - .75) / .25); re = lambda s, t: .0055 * (1 - s ** 3) * math.sin(math.pi * clamp(t * .8 + .1))
        plate(it, H, lambda t: 0., a_, t_, bb_, cols=(.2, .42, .64, .85), rows=(.35, .75), off=of, relief=re, keep=True, bevel='br', edges='br', bind=SB, center=True, name='belly', lip=.012, **CASE)
    # one curved collar shell over the top of the chest, like the shield behind a beetle's head; its upper edge goes in under the cloth
    kb = lambda s: .575 - .06 * s + .135 * math.exp(-(s / .17) ** 1.1); kw = curve((0, 46), (.5, 47), (.85, 43), (1, 36))
    plate(it, CN, lambda t: 0., kw, .33, kb, cols=(.035, .08, .15, .26, .42, .60, .78, .92), rows=(.25, .5, .75), off=lambda s, t: .004 + .020 * soft(t / .45) + .005 * soft((t - .8) / .2), relief=lambda s, t: .006 * (1 - s ** 4) * math.sin(math.pi * clamp(t * .9 + .05)) * (1 - 1.5 * math.exp(-(s / .06) ** 1.2)), keep=True, bevel='br', edges='br', bind=SB, center=True, name='collar', lip=.014, **CASE)
    ho = curve(*Z(b, ((0, 46), (.20, 60), (.45, 66), (.68, 58), (.86, 42), (.95, 30), (1, 20)), ((0, 42), (.20, 55), (.45, 61), (.68, 55), (.86, 40), (.95, 29), (1, 20)))); hi = curve((0, .5), (.70, .5), (.90, 1.5), (1, 3)); ub = top(0) + .012 * f; a0, a1 = (lambda t: 180 - ho(t)), (lambda t: 180 - hi(t)); wz = Z(b, .972, 1.014)
    wt = lambda s: ub - .040 * f * (1 - s) ** 1.6; wb_ = lambda s: wz + .006 * abs(2 * s - 1) ** 2; wo = lambda s, t: .010 - .012 * (1 - soft(t / .30)) + .024 * soft((t - .60) / .16); wr = lambda s, t: .015 * f * math.sin(math.pi * clamp(s * .84 + .10, .02, .98)) * math.sin(math.pi * clamp(t * .90 + .05)) ** .7
    plate(it, H, a0, a1, wt, wb_, cols=(.10, .24, .40, .56, .72, .88), rows=(.10, .22, .34, .46, .58, .68, .78, .88, .95), off=wo, relief=wr, keep=True, bevel='blr', edges='blr', bind=SB, name='wing_case', lip=.014, **CASE)
    K = Lie(H, a0, a1, wt, wb_, wo, wr); vein(it, K, [(160, z(1.365, 1.322)), (157, z(1.290, 1.268)), (Z(b, 156, 158), z(1.210, 1.210)), (Z(b, 158, 160), z(1.135, 1.158)), (163, z(1.090, 1.128))], SB, ends=(.1, .1), n=14, w=.0105, up=.0052)
    # charred wire laced across the open sides
    for zc in Z(b, (1.196, 1.128), (1.204, 1.150)):
        for sg in (-1, 1): wire(it, [H(mix(82 if zc > Z(b, 1.16, 1.18) else 46, Z(b, 137, 141), i / 9), zc + sg * .014 * f * (1 - 2 * i / 9), .0085 + .004 * (abs(i - 4.5) > 4) + (.0012 if sg > 0 else -.0008)) for i in range(10)], SB)
    shoulders(it, b, f)
    cowl(it, b, f, C, CN, cb)
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; wb, sb = cape_sleeve(b, vb, cb, J, d, cut); F = [fold(.42, .008 * f, 200, .06, .05), fold(.58, .011 * f, 30, .06, .05), fold(.72, .009 * f, 220, .05, .04)]
    tube(it, b, [('LeftArm', t) for t in (.32, .42, .52, .62, .72, .82, .92)] + [('LeftForeArm', t) for t in (.0, .08, .18, .32, .50)], 12, lambda i, a, u: (.011, .013, .015, .017, .017, .016, .015, .014, .012, .009, .006, .004)[i] * f + sum(q(a, u) for q in F) * soft(u * 6), 'sleeve', CLOTH, cap=Z(b, .064, .062), start=.5, bind=sb)
    # a ball of the same cloth on the arm's axis fills the armhole, so no light shows between shirt and sleeve
    c = J + (e - J).normalized() * .055 * f; q_ = [(p_, j) for p_ in (-68, -30, 10, 50, 80) for j in range(8)]; it.put([c + Vector((math.cos(rad(p_)) * math.cos(rad(45 * j)), math.cos(rad(p_)) * math.sin(rad(45 * j)), math.sin(rad(p_)))) * .044 * f for p_, j in q_], [[k * 8 + j, k * 8 + (j + 1) % 8, k * 8 + 8 + (j + 1) % 8, k * 8 + 8 + j] for k in range(4) for j in range(8)], 'wrap', sb, lambda p_: p_ - c, True, ramp=CLOTH, tone=-.10, closed=False, name='armhole', smooth=80)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, 12, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'sleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.79, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    gore(it, b, H, SB, CLOTH, Z(b, 1.225, 1.190), off=.006, wide=Z(b, 1.13, 1.12), much=.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.268, 1.224) + .100 * f * abs(math.cos(rad(a))) ** .9)
    if b.k == 0:            # the shirt in front of the man's armpit steps back behind the side panel, or its edge lies over the dome when the arm crosses
        for p in it.parts:
            if p['name'] == 'shirt':
                for v in p['v']: v.y += .040 * soft((abs(v.x) - .075) / .04) * soft((1.450 - v.z) / .04) * soft((-v.y - .005) / .045)
    N = lambda *n: [p for p in it.parts if p['name'] in n]; cp = N('cowl'); beneath(N('gore'), cp, gap=.050, edge=.012, deep=.060); beneath(N('shirt'), cp, gap=.042, edge=.012, deep=.050); beneath(N('vest'), cp, gap=.026, edge=.010, deep=.035); join(); return it

class Bowl:
    """A round bowl over the shoulder. The pole looks away from the arm; angle 0 runs down the arm, 180 to the neck; h is the share from the pole to the rim."""
    def __init__(s, c, u, d, r, rim, neck=0., cut=0.): s.neck, s.cut = neck, cut; s.c, s.u, s.d, s.r, s.rim = c, u, d, r, rim
    def __call__(s, a, h, o=0.):
        q = rad(a); w = rad(s.rim(abs((a + 180) % 360 - 180)) - s.cut * math.exp(-(((a % 360) - 245) / 42) ** 2)) * h; ru, rd, ry = (x + o for x in s.r); return s.c + s.u * ru * math.cos(w) + s.d * rd * (1 + s.neck * max(0., -math.cos(q)) ** 1.5) * math.sin(w) * math.cos(q) + Vector((0, 1, 0)) * ry * math.sin(w) * math.sin(q)

def shoulders(it, b, f):
    """Three long shells over each shoulder, lapped down the arm; the top one is split like a pair of wing cases. They follow the upper arm; the cloth covers the end at the neck."""
    J = b.J; h, e = J['LeftArm'], b.E['LeftArm']; d = (e - h).normalized(); u = Vector((-d.z, 0, d.x)).normalized(); u = u if u.x > 0 else -u; LA = {'LeftArm': 1}; g = (1., .90)[b.k]; c = h + Vector((0, -.004, 0))
    q = rad(15); d1, u1 = d * math.cos(q) + u * math.sin(q), u * math.cos(q) - d * math.sin(q)  # the shells sit flatter than the arm hangs, so they stand out over it
    # three shells, each reaching further down the arm than the one above and tucked under its flaring lip; the top one is split along the middle
    for i, (x, h_, ru, rd, ry, rm) in enumerate(((.062, -.022, .072, .188, .112, 61), (.046, -.008, .092, .172, .124, 60))):
        S_ = Bowl(c + (d1 * x + u1 * h_) * g, u1, d1, (ru * g, rd * g, ry * g), curve((0, rm), (50, 68), (100, 78)), cut=Z(b, 12, 4)); m_ = (94, 104)[i]
        plate(it, S_, -m_, m_, .42, lambda s: .86 + .14 * arc(s, 2.6), cols=(.10, .24, .38, .5, .62, .76, .90), rows=(.4, .75), off=lambda s, t: .007 * soft((t - .72) / .28), relief=lambda s, t: .004 * math.sin(math.pi * clamp(t)), keep=True, bevel='blr', edges='blr', bind=LA, name=('low_shell', 'mid_shell')[i], lip=.02, inside=True, **CASE)
    B1 = Bowl(c + (d1 * .030 + u1 * .012) * g, u1, d1, (.118 * g, .138 * g, .138 * g), curve((0, 58), (45, 66), (90, 82), (130, 72), (155, 68), (180, 68)), neck=.18, cut=Z(b, 14, 5)); da = lambda s: abs((360 * s + 180 + 180) % 360 - 180); near = lambda s: min(da(s), 180 - da(s))
    sw = lambda s, t: .013 * g * soft(t / .35) * (min(1., near(s) / 42) ** .55 - .75); bt = lambda s: 1 - .09 * math.exp(-(da(s) / 9) ** 1.4)
    plate(it, B1, 180, 540, .03, bt, cols=(.012, .035, .08, .14, .20, .26, .32, .38, .43, .468, .489, .5, .511, .532, .57, .62, .68, .74, .80, .86, .92, .965, .988), rows=(.16, .32, .48, .64, .80, .92), off=lambda s, t: .009 * soft((t - .74) / .26), relief=sw, keep=True, bevel='b', edges='b', bind=LA, name='dome', lip=.022, inside=True, **CASE); p = B1(0, 0); [close_crown(it, 'dome', Vector((x, p.y, p.z)), .014) for x in (p.x, -p.x)]
    cl = lambda a, h: B1(a, h, sw(((a - 180) % 360) / 360, h) + .009 * soft((h - .74) / .26) + .0004); cord(it, [cl(180, h) for h in (.8, .6, .4, .2)] + [B1(0, 0, .0)] + [cl(0, h) for h in (.2, .4, .6, .78, .895)], .0030, INK, LA, 'split', n=4)

def cowl(it, b, f, C, CN, cb):
    if b.k == 0: r = [(1.42, .110, .088, .130, 2.1), (1.47, .101, .086, .130, 2.1), (1.525, .096, .086, .122, 2.1)]
    else: r = [(1.36, .094, .078, .098, 2.1), (1.41, .087, .080, .096, 2.1), (1.462, .084, .086, .094, 2.1)]
    t = Z(b, 1.512, 1.450); plate(it, Hull(r), 0, 180, curve((0, t - .050 * f), (.14, t - .036 * f), (.34, t - .010), (.6, t), (1, t + (.006, .026)[b.k])), t - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, u: .004 + .006 * (1 - u), rim='', bevel='t', edges='t', th=.008, lip=.05, bind=b.weights, center=True, inside=2, paired=True, role='wrap', ramp=CLOTH, name='cowl_inner', smooth=66)
    # heavy cloth folded round the shoulders: a wide lower layer, and a thick fold over it that dips in front
    g_ = lambda a: min(a, 360 - a); dip = lambda a, w: math.exp(-(g_(a) / w) ** 2)
    hem = lambda a: .40 + .10 * dip(a, 34) - .02 * math.exp(-((g_(a) - 62) / 22) ** 2) + .08 * math.exp(-((g_(a) - 180) / 34) ** 2); a_ = lambda s: 360 * s
    fo = lambda s, u: .012 + .008 * math.sin(math.pi * clamp(u * 1.0)) ; rl = lambda s, u: f * soft(u / .25) * (.009 * math.exp(-((u - .55 - .10 * math.cos(rad(a_(s)))) / .13) ** 2) + .006 * math.exp(-((u - .84) / .10) ** 2))
    plate(it, CN, 0, 360, .02, lambda s: hem(a_(s)), cols=SP(28), rows=(.18, .36, .5, .62, .75, .88), off=fo, relief=rl, keep=True, rim='', bevel='b', edges='b', th=.008, lip=.016, bind=cb, both=False, role='wrap', ramp=CLOTH, name='cowl', smooth=74)
    m = lambda a: -.06 + .27 * dip(a, 34) + .02 * math.sin(rad(2 * a)); w = lambda a: .24 - .04 * dip(a, 30)
    plate(it, CN, 0, 360, lambda s: m(a_(s)), lambda s: m(a_(s)) + w(a_(s)), cols=SP(28), rows=(.12, .28, .46, .64, .80, .92), off=.018, relief=lambda s, u: f * (.018 * math.sin(math.pi * clamp(u)) ** .75 + .005 * math.exp(-((u - .62 + .12 * math.sin(rad(a_(s) * 1.5))) / .10) ** 2)), keep=True, rim='', bevel='b', edges='tb', th=.008, lip=.014, bind=cb, both=False, role='wrap', ramp=CLOTH, name='cowl_fold', smooth=74)

def hands(b):
    it = new(b, 'Shell Bracers', 'hands'); glove(it, b, DARK); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; B = {'LeftForeArm': 1}; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.015, .014), (.05, .0135), (.10, .0115), (.15, .0095), (L - .02, .009)))
    plate(it, V, 0, 360, .016, L - .008, cols=SP(12), rows=(.35, .7), off=-.002, rim='', bevel='tb', edges='tb', lip=.02, th=.005, ramp=HIDE, name='bracer', bind=B, role='wrap', smooth=62)
    # one swollen shell from a smooth point at the elbow to the wrist, with a single ridge
    w = curve((0, 7), (.10, 34), (.26, 55), (.50, 62), (.80, 53), (1, 42)); ht, hl_ = -.066 * f, L + .002; a0, a1 = (lambda t: -w(t)), w; tp, bt = (lambda s: ht), (lambda s: hl_ - .008 * abs(2 * s - 1) ** 2); of = lambda s, t: .0080 + .010 * (1 - soft(t / .30)); rl = lambda s, t: .013 * f * (rn(s) * math.sin(math.pi * clamp(t * .92 + .06)) ** .7)
    plate(it, V, a0, a1, tp, bt, cols=(.07, .2, .35, .5, .65, .8, .93), rows=(.08, .19, .32, .46, .60, .74, .87, .95), off=of, relief=rl, keep=True, bevel='tblr', edges='tblr', bind=B, name='arm_shell', lip=.012, **CASE)
    vein(it, Lie(V, a0, a1, tp, bt, of, rl), [(0, ht + .030), (-13, .030 * f), (-17, .5 * L), (3, L - .030)], B, w=.0085, up=.0055, n=12)
    for h in (.080 * f, .100 * f, L - .058 * f): wire(it, [V(a, h + .010 * f * math.sin(rad(a * 1.0 - 60)) * (1 if h < .5 * L else -1), .0030 + .002 * (a in (42, 318))) for a in (42, 74, 106, 143, 180, 217, 254, 286, 318)], B)
    hh, ht_ = b.J['LeftHand'], b.E['LeftHand']; hl = (ht_ - hh).length; n = hand_frame(b)[2]; hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); M = Limb(b, hb, hh, ht_ - hh, n, [(q * hl, .0085) for q in (.05, .3, .6, .9)], second=(0, 1, 0), half=.012)
    plate(it, M, -44, 78, .05 * hl, lambda s: hl * (.36 + .19 * rn(s)), cols=(.12, .3, .5, .7, .88), rows=(.35, .7), off=.0005, relief=lambda s, t: .006 * rn(s), keep=True, bevel='tblr', edges='tblr', bind={'LeftHand': 1}, name='hand_shell', lip=.008, **{**CASE, 'th': .006, 'bw': .004})
    V.tuck(it, 'glove', .0, L - .004, .006); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def hip_hull(b):
    if b.k == 0: r = [(.60, .226, .168, .208, 2.3), (.70, .222, .164, .204, 2.3), (.80, .210, .155, .196, 2.3), (.89, .193, .143, .176, 2.3), (.96, .165, .131, .148, 2.3), (1.02, .148, .126, .124, 2.3), (1.07, .143, .124, .113, 2.3)]
    else: r = [(.62, .224, .158, .198, 2.3), (.73, .220, .153, .195, 2.3), (.83, .210, .142, .188, 2.3), (.93, .190, .125, .165, 2.25), (1.00, .155, .111, .128, 2.2), (1.06, .127, .109, .095, 2.2), (1.11, .121, .108, .085, 2.2)]
    return Hull(r)

def knees(it, b, f):
    """A smooth egg over the knee, held by one band."""
    J, hip, ank = b.J['LeftLeg'], b.J['LeftUpLeg'], b.J['LeftFoot']; up = (J - hip).normalized(); KN = {'LeftLeg': 1}; TH = {'LeftUpLeg': 1}
    K = Limb(b, ('LeftUpLeg', 'LeftLeg'), J, up, (0, -1, 0), ((-.12, .014, 2.1), (-.09, .015, 2.1), (-.07, .016, 2.1), (-.03, .018, 2.1), (.0, .020, 2.1), (.03, .020, 2.1), (.07, .020, 2.1)), (1, 0, 0)); it.kneecap = K; hz = lambda z: J.z - z; zt, zb = Z(b, .598, .618), Z(b, .446, .462); zm = (zt + zb) / 2; w = curve((0, 14), (.14, 38), (.36, 57), (.55, 58), (.80, 38), (1, 11))
    plate(it, K, lambda t: -w(t), w, hz(zt), hz(zb), cols=(.08, .22, .34, .42, .47, .5, .53, .58, .66, .78, .92), rows=(.10, .24, .40, .56, .72, .88), off=.010, relief=lambda s, t: .024 * f * rn(s) * math.sin(math.pi * clamp(t * .94 + .03)) ** .6 * (1 - .52 * cleft(s, .07)), keep=True, edges='tblr', bevel='tblr', bind=KN, name='knee', lip=.018, **CASE)
    plate(it, K, 50, 310, hz(zm + .013), hz(zm - .015), cols=(.14, .32, .5, .68, .86), rows=(), off=.002, rim='', edges='tb', lip=.006, bind=TH, role='wrap', ramp=BELT, name='strap', smooth=60)

def legs(b):
    it = new(b, 'Hip Shells', 'legs'); trousers(it, low=-.002, ramp=PANTS); H = hip_hull(b); f = (1., .97)[b.k]; HP = {'Hips': 1}; belt = Z(b, 1.066, 1.110); bb = belt - .046; W = dict(role='wrap', smooth=64); inner = dict(inside=2, paired=True)
    BT = lambda v: (lambda w: {'Spine': w, 'Hips': 1 - w} if 0 < w < 1 else {'Spine': 1} if w else HP)(1 - soft((v.y + .03) / .12))
    fw = lambda v: soft((-v.y - .01) / .07); B = lambda v: (lambda w, x: {n: y for n, y in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if y > 1e-4})(mix(.90, 1., fw(v)) * soft((bb + mix(-.01, .01, fw(v)) - v.z) / mix(.21, .15, fw(v))), clamp(.5 + v.x / mix(.18, .15, fw(v))))
    sink = lambda t, d, l: -d * (1 - soft(t * l / .05))       # every layer goes in under the belt over the same 5 cm
    M = lambda v: (lambda w, x: {n: y for n, y in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if y > 1e-4})(mix(.90, 1., fw(v)) * soft((bb + mix(-.01, .01, fw(v)) - v.z) / mix(.21, .15, fw(v))), clamp(.5 + v.x / .28))      # the middle shares both thighs, so the bands stay flat when one leg moves
    # a pointed tab of hide in front, one smooth shell behind
    MT = lambda v: (lambda w, x: {n: y for n, y in {'LeftUpLeg': w * x, 'RightUpLeg': w * (1 - x), 'Hips': 1 - w}.items() if y > 1e-4})(.72 * soft((bb - .015 - v.z) / .19), clamp(.5 + v.x / .55))
    plate(it, H, curve((0, -23), (.3, -21), (.75, -18), (1, -14)), curve((0, 23), (.3, 21), (.75, 18), (1, 14)), bb + .010, lambda s: Z(b, .794, .826) + .034 * abs(2 * s - 1) ** 1.2, cols=(.1, .26, .40, .47, .5, .53, .60, .74, .9), rows=(.14, .3, .47, .64, .8, .92), off=lambda s, t: .004 + sink(t, .018, .27) + .026 * soft(t / .6), relief=lambda s, t: (.013 * rn(s) * math.sin(math.pi * clamp(t * .8 + .12)) - .0085 * cleft(s, .06)) * soft(t / .2), keep=True, bevel='blr', edges='blr', lip=.014, bind=MT, both=False, name='tab', **HARD)
    plate(it, H, curve((0, 138), (.22, 144), (.5, 151), (.80, 157), (1, 170)), curve((0, 222), (.22, 216), (.5, 209), (.80, 203), (1, 190)), bb + .010, Z(b, .770, .802), cols=(.08, .24, .42, .58, .76, .92), rows=(.16, .34, .54, .74, .9), off=lambda s, t: .008 + sink(t, .016, .22) + .003 * t, relief=lambda s, t: .002 * rn(s) * soft(t / .4) + .008 * math.exp(-(abs(s - .5) / .06) ** 1.3) * (1 - .6 * t) - .008 * t * t, keep=True, bevel='blr', edges='blr', bind=MT, both=False, name='tail_shell', lip=.018, **inner, **CASE)
    # two round shells on each hip, the upper over the lower; their edges fall in one long curve from the belt
    for i, (zl, o, a_, k_) in enumerate(((Z(b, .722, .752), .001, 24, .011), (Z(b, .845, .880), .0125, 21, .012))):
        z0 = bb + .010 if i else Z(b, .972, 1.012); h_ = bb + .010 - zl; bot = lambda s, zl=zl, h_=h_, i=i: zl + (.44, .55)[i] * h_ * (.75 * abs(2 * s - 1) ** 3 + .25 * abs(2 * s - 1))
        plate(it, H, lambda t, a_=a_: a_ + 6 * t, lambda t, i=i: (150, 142)[i] - (4, 10)[i] * t, z0, bot, cols=(.06, .15, .27, .39, .46, .5, .54, .61, .73, .85, .94), rows=((.12, .28, .44, .60, .76, .90), (.20, .42, .64, .85))[i], off=lambda s, t, o=o, i=i: o + (sink(t, .022, .17) if i else -.004 * (1 - soft(t / .3))) + .003 * t, relief=lambda s, t, k_=k_, i=i: k_ * (1 - .75 * soft((s - .50) / .40)) * rn(s) ** .8 * math.sin(math.pi * clamp((t if i else .35 + .65 * t) * .80 + .02)) ** .8 - .0085 * i * cleft(s, .045) * soft(t / .3), keep=True, edges='blr', bevel='blr', bind=B, name='hip_shell', lip=.014, **inner, **HARD)
    zc = (belt + bb) / 2; plate(it, H, 0, 180, belt, bb, cols=SP(10), rows=(.5,), off=.022, rim='', bevel='tb', edges='tb', lip=.014, th=.009, bw=.006, bd=.0025, bind=BT, center=True, ramp=BELT, name='belt', **W); buckle(it, H, 0, zc, {'Spine': 1}, IRON, .029, .031, .0305, r=.0056, dn=-1, both=False)
    # full trousers with soft folds above the boot
    F = [fold(.52, .008, 60, .08, .05), fold(.68, .012, 100, .060, .05), fold(.83, .016, 60, .055, -.05)]; st = [('LeftUpLeg', t) for t in (.24, .33, .42, .52, .62, .71, .79, .87, .94)] + [('LeftLeg', t) for t in (.0, .055, .11, .165, .23)]
    tube(it, b, st, 16, lambda i, a, u: .0035 + .0055 * soft(u / .34) + .006 * soft((u - .3) / .4) + .7 * sum(q(a, u) for q in F) - .010 * soft((u - .84) / .16), 'leg', PANTS, ref=(-1, 0, 0), cap=.13, minx=.004)
    kz = b.J['LeftLeg'].z; Limb(b, ('LeftLeg',), b.J['LeftLeg'], (b.J['LeftFoot'] - b.J['LeftLeg']).normalized(), (0, -1, 0), ((.03, .010), (.12, .009), (.30, .008)), (1, 0, 0), half=.022).tuck(it, 'trousers', .13, .60, .012)
    for p in it.parts:
        if p['name'] == 'trousers': keep = [i for i, q in enumerate(p['f']) if not kz - .06 < sum(p['v'][x].z for x in q) / len(q) < kz + .232]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    knees(it, b, f)
    it.clear(A.covers(b, 'legs'), only=('trousers', 'leg')); under(it, 'trousers', H, Z(b, .76, .79), 1.2, lambda a, z: False, share=.86, wide=1.5); under(it, 'trousers', H, Z(b, .80, .83), 1.2, lambda a, z: False, share=.78, wide=1.5, reach=.06)
    def tb(v):          # near the belt the trousers move with the coat
        t = soft((v.z - Z(b, .74, .77)) / .10); o = {n: x * (1 - t) for n, x in b.weights(v).items()}
        for n, x in B(v).items(): o[n] = o.get(n, 0) + x * t
        return o
    for p in it.parts:
        if p['name'] in ('trousers', 'leg'): p['bind'] = tb
    it.kneecap.tuck(it, 'leg', -.10, .10, .016); return it

def feet(b):
    it = new(b, 'Shell Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; f = (1., .94)[b.k]; F, N, hz, arch = shoe(it, b, DARK, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0095, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), ((.03, .013), (.07, .013), (.12, .013), (.18, .013), (.24, .0125), (.30, .012), (L - .075, .0115)), (1, 0, 0), half=.022); k = dict(bind=KN, role='wrap', smooth=62)
    plate(it, G, 180, 540, hs(Z(b, .415, .428)), hs(Z(b, .142, .140)), cols=SP(16), rows=(.15, .3, .45, .6, .75, .9), off=lambda s, t: .001 + .005 * soft((t - .85) / .15), rim='', bevel='b', edges='tb', th=.007, lip=.03, name='shaft', ramp=DARK, **k)
    # one curved shin shell with two sweeping ridges, wired behind
    w = curve((0, 86), (.22, 90), (.55, 70), (.85, 58), (1, 62)); a0, a1 = (lambda t: -w(t)), w; zt, zb = hs(Z(b, .395, .406)), hs(Z(b, .150, .148)); tp = lambda s: zt - .014 * f * (1 - abs(2 * s - 1) ** 1.6); bt = lambda s: zb + .012 * (1 - abs(2 * s - 1)) - .006
    of = lambda s, t: .0050 + .008 * soft((.16 - t) / .16) + .008 * soft((t - .82) / .18); rl = lambda s, t: .013 * f * rn(s) * math.sin(math.pi * clamp(t * .80 + .10)) ** .8 * (1 - .8 * cleft(s, .045))
    plate(it, G, a0, a1, tp, bt, cols=(.06, .18, .30, .42, .5, .58, .70, .82, .94), rows=(.08, .20, .36, .52, .68, .82, .92), off=of, relief=rl, keep=True, edges='tblr', bevel='tblr', bind=KN, name='shin_shell', lip=.014, **CASE)
    Q = Lie(G, a0, a1, tp, bt, of, rl); L_ = zb - zt
    for s0, s1, s2 in ((-58, -18, 4), (58, 22, 8)): vein(it, Q, [(s0, zt + .10 * L_), (s1 * 1.5, zt + .30 * L_), (s1 * .7, zt + .55 * L_), (s2 + math.copysign(9, s1), zt + .86 * L_)], KN, w=.0085, up=.0055, n=12)
    for z in (Z(b, .345, .355), Z(b, .328, .338), Z(b, .226, .230), Z(b, .210, .214)): wire(it, [G(a, hs(z + .010 * math.sin(rad(a))), .0030 + .003 * (a in (74, 286))) for a in [74 + 212 * i / 8 for i in range(9)]], KN)
    return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .98)[b.k]; pt = Z(b, 1.732, 1.684); cy = Z(b, .006, -.016); z = lambda m: pt - (Z(b, 1.732, 1.730) - m) * (1., .985)[b.k]
    # one smooth shell, round as a bowl on top, flaring at the lower edge like a beetle's shield
    r = [(z(1.452), Z(b, .152, .143), Z(b, .100, .086), Z(b, .160, .146), 2.1), (z(1.480), Z(b, .147, .139), Z(b, .111, .100), Z(b, .154, .140), 2.1), (z(1.510), Z(b, .141, .135), .121, Z(b, .150, .139), 2.1), (z(1.55), .134, .131, .150, 2.1), (z(1.60), .125, .140, .148, 2.1), (z(1.64), .113, .140, .139, 2.1), (z(1.670), .097, .125, .122, 2.1), (z(1.694), .076, .099, .098, 2.05), (z(1.712), .053, .070, .069, 2.), (z(1.724), .030, .040, .040, 2.), (pt, .001, .0014, .0014, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.662); bo = z(1.452)
    op = curve((bo, 62), (z(1.480), 66), (z(1.510), 67), (z(1.55), 63), (z(1.60), 53), (z(1.632), 41), (z(1.652), 25), (z(1.659), 13), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.724, 1.708, 1.688, 1.6621, 1.650, 1.632, 1.605, 1.575, 1.545, 1.510, 1.480)); bk = lambda s: mix(z(1.496), bo, soft((s - .40) / .36))
    brow = lambda a, h: .010 * soft((h - z(1.600)) / .05) * soft((92 - abs(a)) / 60) * (1 - soft((h - ap) / .045))      # the shell stands about 1 cm forward over the face, no more
    so = lambda s, t: brow(mix(180, A0(hh(t)), s), hh(t)) + .006 + .012 * soft((t - .80) / .20) * (1 - soft((s - .55) / .3)); plate(it, S, 180, lambda t: A0(hh(t)), pt, bk, cols=(.10, .22, .34, .46, .58, .70, .82, .92), rows=T, off=so, rim='', bevel='b', edges='b', bind=HD, center=True, lip=.014, name='hood', **{k_: v_ for k_, v_ in CASE.items() if k_ != 'rim'}); close_crown(it, 'hood', Vector((0, cy, pt + .005)), .014)
    hs = [bo] + [z(q) for q in (1.480, 1.510, 1.545, 1.575, 1.605, 1.632, 1.650, 1.6620)]; P = [S(A0(h), h, .007 + brow(A0(h), h)) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0092 * f, SHELL, HD, 'hood_lip', n=8, up=lambda p: p - Vector((0, cy, p.z)))
    # three low ridges fan out from the brow: one over the crown, one curving back on each side
    SO = lambda a, h, o=0.: S(a, h, .006 + brow(a, h) + o); fr = [S(0, h, .0035 + brow(0, h)) for h in (z(1.672), z(1.688), z(1.706), z(1.722))] + [Vector((0, cy, pt + .0035))] + [S(180, h, .0035) for h in (z(1.722), z(1.706), z(1.685), z(1.65), z(1.61), z(1.57), z(1.545))]; cord(it, fr, lambda t: .0120 * curve((0, .5), (.25, 1), (.7, .9), (1, .3))(t), SHELL, HD, 'vein', n=7, up=lambda p: (1, 0, 0), role='metal')
    vein(it, SO, [(26, z(1.668)), (48, z(1.686)), (90, z(1.690)), (126, z(1.672)), (150, z(1.625)), (160, z(1.565))], HD, w=.0150, up=.0058, n=16)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.652), 34), (ap, 0))      # dark lining back to the hairline, and behind the jaw
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.645))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.010) for j in range(n + 1)] for h in (z(1.480), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['slagbeetle'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
