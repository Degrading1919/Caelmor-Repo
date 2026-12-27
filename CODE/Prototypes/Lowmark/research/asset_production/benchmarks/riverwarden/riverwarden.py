# Riverwarden linen: layers that run round the body like water round a stone. Reference: benchmarks/references/Mage/03 Riverwarden linen.png, build brief: benchmarks/briefs/mage/03_RIVERWARDEN_LINEN.md.
# What makes it its own: every hem is one long wave that turns over in real folds, all layers fall toward the right side, a braided green sash is knotted at the left, and the sleeves end in long drops.
import armour as A, wear
from wear import Worn, shirt, trousers
from plates import *
from plate import Hull, Limb, under, plate, curve, line, soft, clamp, mix, gore
from hide import Norm, Cape, beneath, tube, fold, cord, strip, shoe, seam, strap
from drape import cape_bind, ride
from robe import Robe, robe_bind, layer, behind
RIVER = ('#1c2a3a', '#2f465e', '#446381', '#6a8aa6'); PALE = ('#24374a', '#3b5872', '#557896', '#7f9fb8'); DEEP = ('#131c29', '#1f2e41', '#2d425a', '#456079'); LINE = ('#4c5a64', '#74848e', '#9dabb2', '#c9d3d6'); SASH = ('#2b3318', '#4a5628', '#6b7a3c', '#94a35a')
WRAP = ('#17191d', '#282c33', '#3d434c', '#5a616b'); SHOE = ('#14161a', '#24282f', '#373d46', '#525a65'); SOLE = ('#0e0f12', '#191b20', '#282c33', '#3b414a'); GLASS = ('#1f5a55', '#3b8c82', '#6fbfae', '#c9f1e4'); SILVER = ('#4b5257', '#7f888d', '#b4bcbf', '#eef2f1'); INK = ('#090c11', '#10161e', '#19222d', '#26323f')
new = lambda b, n, slot: Worn(b, 'x', 'Riverwarden ' + n, slot, 'steel', 9000, metal=SILVER, wrap=RIVER); Z = lambda b, m, f: (m, f)[b.k]; rad = math.radians; SP = lambda n: tuple(i / n for i in range(1, n)); fa = lambda a: abs((a + 180) % 360 - 180)
hemmed = lambda ramp, rim='b', **k: dict(role='wrap', rim=rim, rw=.0036, rise=.0012, bev=.0014, ramp=LINE, rim_tone=.04, fill=('wrap', dict(ramp=ramp)), back=('wrap', dict(ramp=ramp)), **k)      # a thin pale line along the edge

def cape(b):
    if b.k == 0: return Cape([(.088, 1.478), (.144, 1.467), (.202, 1.454), (.250, 1.416), (.279, 1.340), (.294, 1.250)], [(.104, 1.430), (.140, 1.385), (.172, 1.340), (.192, 1.295), (.198, 1.245), (.196, 1.190)], [(.066, 1.492), (.090, 1.452), (.116, 1.392), (.136, 1.325), (.143, 1.265), (.142, 1.205)], .060)
    return Cape([(.076, 1.424), (.120, 1.411), (.168, 1.397), (.208, 1.363), (.236, 1.303), (.250, 1.232)], [(.088, 1.378), (.122, 1.338), (.160, 1.296), (.182, 1.262), (.187, 1.232), (.182, 1.196)], [(.040, 1.438), (.060, 1.402), (.078, 1.346), (.091, 1.290), (.097, 1.245), (.096, 1.200)], .045)
def trunk_hull(b):
    if b.k == 0: r = [(1.00, .150, .126, .126, 2.15), (1.05, .149, .127, .118, 2.15), (1.10, .151, .130, .124, 2.15), (1.16, .158, .133, .140, 2.2), (1.22, .169, .133, .158, 2.3), (1.29, .177, .132, .178, 2.4), (1.35, .178, .112, .180, 2.4), (1.42, .160, .080, .166, 2.3)]
    else: r = [(1.03, .140, .110, .106, 2.1), (1.08, .130, .112, .096, 2.1), (1.12, .130, .116, .094, 2.1), (1.17, .137, .123, .101, 2.2), (1.22, .147, .131, .114, 2.3), (1.265, .150, .129, .124, 2.35), (1.31, .146, .106, .126, 2.35), (1.38, .120, .066, .112, 2.2)]
    return Hull(r)
def calm(b, k=1., far=.035):
    """Cloth on the trunk: most of the pull of the arms goes to the chest, so it does not tear at the armhole."""
    def w(p):
        o = dict(b.weights(p)); q = k * (1 - soft((abs(p.x) - b.J['LeftArm'].x + .01) / far)); m = sum(o[n] for n in o if 'Arm' in n or 'Shoulder' in n) * q
        o = {n: x * (1 - q) if 'Arm' in n or 'Shoulder' in n else x for n, x in o.items()}; o['Spine2'] = o.get('Spine2', 0) + m; return o
    return w
def press(p, high, gap, reach=5):
    """Press a layer down below the cape, and let the dent run out over the neighbouring points, so no notch is left at the cape's edge."""
    v0 = [v.copy() for v in p['v']]; beneath([p], high, gap=gap, edge=.012, deep=.015 + gap); D = [a - b for a, b in zip(p['v'], v0)]; nb = [set() for _ in v0]
    for q in p['f']:
        for i, x in enumerate(q): nb[x].add(q[i - 1]); nb[q[i - 1]].add(x)
    at = {}
    for i, v in enumerate(v0): at.setdefault(tuple(round(c, 4) for c in v), []).append(i)
    for g in at.values():
        for x in g: nb[x].update(g)
    for _ in range(reach): D = [max([d] + [D[j] * (.72 if (v0[i] - v0[j]).length > .002 else 1.) for j in nb[i]], key=lambda q: q.length) for i, d in enumerate(D)]
    p['v'] = [a + d for a, d in zip(v0, D)]
class Ripple:
    """A surface whose lower edge turns over in folds. folds: (angle, half width in degrees, how far out, lean). With a lean above 1.2 the crest hangs over its own foot, so the inside shows."""
    def __init__(s, S, hem, folds, reach=.24, near=1.8): s.S, s.hem, s.F, s.r, s.p = S, hem, folds, reach, near          # near: the higher, the closer to the hem the folds turn over
    def __call__(s, a, h, o=0.):
        e = clamp(1 - (h - s.hem(a)) / s.r); d = 0.
        for c, w, k, l in s.F: g = math.exp(-((a - c) / w) ** 2); o += k * g * e ** 1.4; d += l * w * g * e ** s.p
        return s.S(a + d, h, o)
def cols_for(a0, a1, folds, step=9.):
    """Columns that lie close together where the edge folds."""
    q = [a0]; 
    while q[-1] < a1: q.append(q[-1] + min([step] + [max(.42 * w, step * soft((abs(q[-1] - c) / w - 1.0) / 1.4)) for c, w, *_ in folds]))
    return tuple((x - a0) / (a1 - a0) for x in q[1:-1] if a1 - x > 1.5)

def torso(b):
    it = new(b, 'Robe', 'torso'); f = (1., .9)[b.k]; shirt(it, ramp=RIVER, hem=.028, collar=.004); H = trunk_hull(b); hem = Z(b, 1.044, 1.090); C = cape(b); CN = Norm(C); J, e = b.J['LeftArm'], b.E['LeftArm']; vb = calm(b); cb = cape_bind(b, C, arm=.42, back=.60, start=.115); SPN = {'Spine2': 1}
    # slim linen body, two fronts that cross: the right one lies on top
    top = lambda a: Z(b, 1.285, 1.240) + .115 * f * abs(math.cos(rad(a))) ** .9; k = dict(role='wrap', bind=vb, smooth=68, th=.004); R = (.16, .32, .48, .62, .74, .85, .93); tw = Z(b, .78, .655); bl = lambda t: (.008 * soft((t - tw + .28) / .25) - .030 * soft((t - tw) / .16)) * f
    plate(it, H, 66, 180, lambda s: top(mix(66, 180, s)), hem, cols=SP(8), rows=R, off=lambda s, t: .002 + bl(t), rim='', edges='', center=True, ramp=DEEP, name='coat', **k)
    # the two fronts share one slanting edge and overlap only there, so they cannot come through each other; long folds run from each shoulder into the sash
    eR = lambda t: mix(44, -4, t ** .85); fo = lambda a, t, sg: .0150 * f * (.5 + .5 * math.cos(math.tau * (a + sg * 46 * t + 14) / 33)) ** 1.5 * (1 - soft((t - tw + .04) / .16)) * soft((78 - abs(a)) / 14); R2 = Z(b, (.12, .24, .36, .47, .57, .66, .74, .82, .90, .95), (.12, .24, .35, .45, .54, .62, .69, .76, .84, .92))
    plate(it, H, 80, lambda t: eR(t) - 16, lambda s: top(mix(80, 28, s)) - .003, hem, cols=SP(12), rows=R2, off=lambda s, t: .0105 + bl(t) - .0055 * soft((s - .68) / .14), relief=lambda s, t: (lambda a: fo(a, t, 1) * soft((a - eR(t) - 3) / 12))(mix(80, eR(t) - 16, s)), keep=True, rim='', edges='', both=False, ramp=PALE, name='front', **k)
    plate(it, H, -80, eR, lambda s: top(mix(-80, 44, s)) - .003, hem, cols=SP(18), rows=R2, off=lambda s, t: .0105 + bl(t) + .003 * soft((s - .85) / .15), relief=lambda s, t: fo(mix(-80, eR(t), s), t, -1), keep=True, rim='', bevel='r', edges='r', both=False, ramp=RIVER, name='front', **{**k, 'lip': .008})
    # cape, lower layer: from the middle over the left breast and round the back to the right, where it is cut away in a long slant
    tp = lambda a, h: h + .20 * math.exp(-(min(a % 360, 360 - a % 360) / 32) ** 2)          # in front the layers start under the neck folds
    c0, c1 = lambda t: mix(2, -6, soft(t)), lambda t: mix(362, 312, soft((t - .1) / .9)); lo = curve((-8, .985), (12, 1.0), (40, .985), (75, .925), (105, .955), (140, .99), (170, .955), (200, .975), (235, .945), (262, .92), (290, .965), (312, .955), (365, .90)); F1 = [(28, 10, .014, .5), (118, 13, .016, .6), (205, 13, .014, -.6), (292, 11, .015, -.6)]
    class CR:           # the same turning folds, on the cape
        def __init__(s, lo, F, r=.40): s.lo, s.F, s.r = lo, F, r
        def __call__(s, a, h, o=0.):
            e = clamp(1 - (s.lo(a) - h) / s.r); d = 0.
            for c, w, k_, l in s.F: g = math.exp(-((a - c) / w) ** 2); o += k_ * f * g * e ** 1.4; d += l * w * g * e ** 1.8
            return CN(a + d, h, o)
    cs = cols_for(-6, 312, F1, 13.); plate(it, CR(lo, F1), c0, c1, lambda s: tp(mix(-6, 312, s), .06), lambda s: lo(mix(-6, 312, s)), cols=cs, rows=(.2, .4, .6, .78, .90), off=lambda s, t: .009 + .004 * t + .007 * (1 - soft(s / .06)), both=False, bind=cb, name='cape', smooth=68, th=.005, lip=.022, edges='blr', **hemmed(PALE, 'blr'))
    # upper layer: a short yoke that crosses the other way
    y0, y1 = lambda t: mix(4, 40, t ** 1.3), lambda t: mix(366, 380, soft(t)); ly = curve((38, .47), (62, .55), (95, .62), (130, .57), (165, .60), (200, .55), (235, .61), (268, .635), (300, .57), (330, .55), (358, .60), (384, .60)); F2 = [(95, 14, .009, .5), (250, 14, .010, -.5), (330, 11, .009, -.5)]
    cs = cols_for(40, 380, F2, 14.); plate(it, CR(ly, F2, .3), y0, y1, lambda s: tp(mix(4, 366, s), .04), lambda s: ly(mix(40, 380, s)), cols=cs, rows=(.3, .55, .76, .90), off=lambda s, t: .019 + .004 * t + .006 * soft((s - .92) / .06), both=False, bind=cb, name='yoke', smooth=68, th=.005, lip=.020, edges='blr', **hemmed(RIVER, 'blr'))
    # collar and one slack fold of the hood round the neck
    if b.k == 0: r = [(1.42, .108, .086, .128, 2.1), (1.47, .097, .082, .126, 2.1), (1.525, .088, .080, .112, 2.1)]
    else: r = [(1.36, .092, .076, .096, 2.1), (1.41, .083, .076, .092, 2.1), (1.462, .076, .080, .084, 2.1)]
    t0 = Z(b, 1.506, 1.442); plate(it, Hull(r), 0, 180, curve((0, t0 - .078 * f), (.14, t0 - .050 * f), (.34, t0 - .010), (.6, t0), (1, t0 + (.004, .030)[b.k])), t0 - .10 * f, cols=SP(8), rows=(.4,), off=lambda s, t: .004 + .004 * (1 - t), rim='', bevel='t', edges='t', th=.007, lip=.05, bind='skin', center=True, role='wrap', ramp=DEEP, name='collar', smooth=66)
    mid = curve((0, .19), (30, .10), (90, .0), (180, -.01)); g = curve((0, .60), (30, .74), (90, 1.), (180, 1.25))
    for i, (h0, h1, am, o) in enumerate(((.10, .30, .010, .024), (-.03, .17, .015, .026))):
        plate(it, CN, 0, 180, lambda s, h0=h0: mid(180 * s) + h0 * g(180 * s), lambda s, h1=h1: mid(180 * s) + h1 * g(180 * s), cols=SP(12), rows=(.18, .42, .68, .88), off=o, relief=lambda s, t, am=am: am * f * (1 + .25 * s) * math.sin(math.pi * clamp(t)) ** .75, keep=True, rim='', bevel='b', edges='b', th=.006, lip=.014, center=True, bind=lambda p: SPN, role='wrap', ramp=RIVER, name='cowl', smooth=74)
    # the clasp: a drop of Riverglass in a silver setting
    pc = CN(0, .40, .040); n = (CN(0, .40, .05) - CN(0, .40, 0)).normalized(); ux = Vector((1, 0, 0)); uy = n.cross(ux).normalized(); uy = uy if uy.z > 0 else -uy; dr = lambda a: (.0195 * math.sin(a) * (1 - .42 * math.cos(a)), .036 * math.cos(a) + .004)      # pointed above, round below
    ring = lambda k_, o, m=14: [pc + ux * dr(math.tau * i / m)[0] * k_ * f + uy * dr(math.tau * i / m)[1] * k_ * f + n * o for i in range(m)]; m = 14; V = ring(1.18, -.012) + ring(1.18, .003) + ring(.92, .005)
    it.put(V, [[r_ * m + i, r_ * m + (i + 1) % m, (r_ + 1) * m + (i + 1) % m, (r_ + 1) * m + i] for r_ in (0, 1) for i in range(m)], 'metal', SPN, lambda p: p - pc + n * .012, False, ramp=SILVER, closed=False, name='clasp', smooth=40)
    V = ring(.92, .004) + ring(.62, .011) + ring(.25, .0145) + [pc + n * .0152]; it.put(V, [[r_ * m + i, r_ * m + (i + 1) % m, (r_ + 1) * m + (i + 1) % m, (r_ + 1) * m + i] for r_ in (0, 1) for i in range(m)] + [[2 * m + i, 2 * m + (i + 1) % m, 3 * m] for i in range(m)], 'metal', SPN, lambda p: n, False, ramp=GLASS, closed=False, name='riverglass', smooth=80)
    # sleeves: narrow above with one lapped layer, then opening into a long drop, lowest at the back
    # Under the cape the sleeve and the armhole take the weights of the cape itself, so neither can come through it when an arm crosses the chest.
    d = (e - J).normalized(); L = (e - J).length; cut = .32 * L; n_ = 16
    def wb(p):
        q = soft((abs(p.x) - J.x + .07) / .05); o = {}
        for a, m_ in ((vb(p), 1 - q), (cb(p), q)):
            for k_, x in a.items(): o[k_] = o.get(k_, 0) + x * m_
        return {k_: x for k_, x in o.items() if x > 1e-4}
    def sb(p):
        s = 'Left' if p.x > 0 else 'Right'; h = (Vector((abs(p.x), p.y, p.z)) - J).dot(d); u = soft((h - L + .07) / .14); lag = .40 * soft((((Vector((abs(p.x), p.y, p.z)) - J) - d * h).length - .11) / .16); u *= 1 - lag; w = {s + 'Arm': 1 - u, s + 'ForeArm': u}; q = soft((h - cut) / .16); o = {}
        for a, m_ in ((wb(p), 1 - q), (w, q)):
            for k_, x in a.items(): o[k_] = o.get(k_, 0) + x * m_
        return {k_: x for k_, x in o.items() if x > 1e-4}
    st = [('LeftArm', t) for t in (.32, .42, .52, .62, .645, .76, .89)] + [('LeftForeArm', t) for t in (.0, .12, .25, .38, .50, .60)]; gr = (.002, .003, .008, .014, .008, .013, .021, .026, .032, .038, .044, .049, .052)
    tube(it, b, st, n_, lambda i, a, u: (gr[i] + .003 * math.sin(rad(a * 2 + 40)) * soft(u * 2)) * f, 'sleeve', RIVER, cap=Z(b, .062, .060), start=.5, smooth=72, bind=sb); sl = it.parts[-2:]; m = len(st); down = Vector((.06, .34, -1)).normalized(); DP = Z(b, .275, .245)
    for p in sl:
        sx = 1 if p['v'][0].x > 0 else -1; dn = Vector((down.x * sx, down.y, down.z)); ax = Vector((d.x * sx, d.y, d.z)); dq = (dn - ax * dn.dot(ax)).normalized()
        for i, k_ in ((2, .35), (3, 1.), (4, 1.), (5, .35)):
            g_ = [p['v'][i * n_ + j] for j in range(n_)]; c = sum(g_, Vector()) / n_; oq = (Vector((sx, -.6, .5)) - ax * Vector((sx, -.6, .5)).dot(ax)).normalized()
            for j, v in enumerate(g_): p['v'][i * n_ + j] = v + ax * .026 * f * k_ * (v - c).normalized().dot(oq)
        for i in range(5, m):
            g_ = [p['v'][i * n_ + j] for j in range(n_)]; c = sum(g_, Vector()) / n_; u = (i - 5) / (m - 6)
            dq = max(((v - c).normalized() for v in g_), key=lambda e_: e_.dot(dq)) if i == 5 else dq          # the lowest point lies on one column, so the drop ends in a tip
            sd = ax.cross(dq)
            for j, v in enumerate(g_): q = max(0., 1 - math.acos(clamp((v - c).normalized().dot(dq), -1., 1.)) / rad(118)) ** 1.9; p['v'][i * n_ + j] = v + dn * DP * u ** 1.6 * q - sd * (v - c).dot(sd) * .35 * u * soft(q * 1.6)
    G = sl[0]['v'] if sl[0]['v'][-1].x > 0 else sl[1]['v']; last = [G[(m - 1) * n_ + j].copy() for j in range(n_)]; cc_ = sum(last, Vector()) / n_
    cord(it, last, .0034, LINE, sb, 'sleeve_line', n=6, loop=True, both=True); cord(it, [G[3 * n_ + j].copy() for j in range(n_)], .0028, LINE, sb, 'sleeve_line', n=5, loop=True, both=True)
    rows = []
    for i in range(m - 1, 5, -1): g_ = [G[i * n_ + j] for j in range(n_)]; c = sum(g_, Vector()) / n_; rows.append([p.lerp(c, .05 + .035 * (m - 1 - i)) for p in g_])
    cc = [sum(g_, Vector()) / n_ for g_ in rows]; k_ = len(rows); I = lambda r_, j: r_ * n_ + j % n_; it.put([p for g_ in rows for p in g_], [[I(r_, j), I(r_, j + 1), I(r_ + 1, j + 1), I(r_ + 1, j)] for r_ in range(k_ - 1) for j in range(n_)], 'wrap', sb, lambda p: min(cc, key=lambda c: (c - p).length) - p, True, ramp=DEEP, closed=False, name='sleeve_lining', smooth=80)
    tube(it, b, [('LeftForeArm', t) for t in (.04, .12, .20, .28, .36)], 12, lambda i, a, u: .0055 - .003 * (i == 4), 'undersleeve', WRAP, cap=Z(b, .062, .060), bind=sb)
    for p in it.parts:
        if p['name'] == 'shirt': p['bind'] = wb; keep = [i for i, q in enumerate(p['f']) if not all((Vector((abs(p['v'][x].x), p['v'][x].y, p['v'][x].z)) - J).dot(d) > cut - .008 and abs(p['v'][x].x) > J.x - .05 for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    join = seam(it, 'sleeve', 'shirt', J, d, cut, n_, wb); it.clear(A.covers(b, 'torso'), only=('shirt', 'undersleeve')); under(it, 'shirt', H, hem - .09, Z(b, 1.285, 1.245), lambda a, z: hem + .03 < z < Z(b, 1.23, 1.19), share=.84, wide=1.5, reach=J.x + .008)
    for p in it.parts:          # the shoulder sits lower under the cape
        if p['name'] in ('shirt', 'sleeve'):
            for v in p['v']: q = Vector((abs(v.x), v.y, v.z)) - J; h = q.dot(d); r = q - d * h; v -= Vector((math.copysign(r.x, v.x * r.x), r.y, r.z)).normalized() * .012 * soft((abs(v.x) - J.x + .07) / .035) * (1 - soft((h - cut) / .055)) * soft((r.z + .02) / .025)
    gore(it, b, H, vb, DEEP, Z(b, 1.225, 1.190), off=-.014, wide=1.12, much=0.7, covered=lambda a, z: hem + .01 < z < Z(b, 1.265, 1.222) + .115 * f * abs(math.cos(rad(a))) ** .9); beneath([p for p in it.parts if p['name'] == 'gore'], [p for p in it.parts if p['name'] == 'cape'], gap=0.041, edge=.012, deep=0.049)
    cp = [p for p in it.parts if p['name'] == 'cape']; beneath([p for p in it.parts if p['name'] == 'shirt'], cp, gap=.031, edge=.012, deep=.045)
    for p, g_, n__ in zip([p for n__ in ('coat', 'front') for p in it.parts if p['name'] == n__], [.030] * sum(p['name'] == 'coat' for p in it.parts) + [.030, .026, .026], [2] * 9): press(p, cp, g_, n__ if p['name'] == 'coat' else 5)
    join(); return it

def hands(b):
    """Gray cloth wound round forearm and palm; the fingers are bare, so the skin that is not under a wrap has to stay visible."""
    it = new(b, 'Wraps', 'hands'); J, e = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (e - J).normalized(); L = (e - J).length; hh, ht = b.J['LeftHand'], b.E['LeftHand']; hl = (ht - hh).length; f = (1., .9)[b.k]
    V = Limb(b, ('LeftForeArm',), J, d, (1, 0, .3), ((.055, .0100), (.09, .0095), (.13, .0080), (L - .06, .0060), (L - .006, .0052))); W = dict(role='wrap', rim='', keep=True, ramp=WRAP, smooth=60, bind='skin'); n = 6; h0, h1 = .056 * f, L - .004; w = (h1 - h0) / n
    plate(it, V, -180, 180, h0 + .006, L + .010, cols=SP(12), rows=(.25, .5, .75), off=0., bevel='t', edges='tb', th=.004, lip=.02, name='wrap', **W)
    for i in range(n): q = lambda s, i=i: h0 + w * i + .013 * f * math.sin(rad(s * 360 + 70 * (i % 2) + 20 * i)) + .006; plate(it, V, -180, 180, q, lambda s, q=q: q(s) + w * 1.12, cols=SP(12), rows=(.5,), off=lambda s, t: .0025 + .0028 * t, bevel='b', edges='b', th=.004, lip=.01, name='wrap', **W)
    hb = tuple(q for q in set(b.dom) if q.startswith('LeftHand') and 'Thumb' not in q); m = hand_frame(b)[2]; M = Limb(b, hb, hh, ht - hh, m, [(k * hl, .0046 + .0040 * (k > .6)) for k in (.06, .2, .45, .70, .95)], second=(0, 1, 0), half=.012)
    plate(it, M, -180, 180, -.06 * hl, lambda s: hl * (.80 + .04 * math.cos(rad(s * 360))), cols=SP(14), rows=(.12, .25, .5, .75), off=lambda s, t: -.0055 * (1 - soft((t - .10) / .10)), bevel='b', edges='b', th=.0035, lip=.012, name='wrap', **W)
    plate(it, M, -180, 180, lambda s: hl * (.36 - .17 * math.sin(rad(s * 360))), lambda s: hl * (.62 - .17 * math.sin(rad(s * 360))), cols=SP(14), rows=(.5,), off=.003, relief=lambda s, t: .0012, bevel='tb', edges='tb', th=.004, lip=.01, name='wrap', **W); return it

def skirt(b):
    if b.k == 0: r = [(.10, .345, .256, .300, 2.05), (.24, .325, .240, .288, 2.05), (.36, .300, .214, .270, 2.05), (.50, .266, .184, .244, 2.1), (.64, .238, .163, .216, 2.1), (.76, .215, .149, .192, 2.15), (.86, .194, .139, .176, 2.2), (.94, .168, .130, .156, 2.2), (1.00, .151, .126, .130, 2.2), (1.05, .149, .127, .119, 2.2), (1.13, .154, .132, .132, 2.2)]
    else: r = [(.10, .336, .244, .288, 2.05), (.24, .316, .228, .276, 2.05), (.36, .292, .202, .258, 2.05), (.50, .260, .172, .234, 2.1), (.64, .235, .152, .207, 2.1), (.77, .214, .138, .182, 2.15), (.87, .197, .127, .167, 2.15), (.96, .172, .113, .145, 2.15), (1.03, .140, .110, .114, 2.15), (1.10, .129, .113, .094, 2.15), (1.18, .139, .124, .103, 2.15)]
    return Robe(r, Z(b, 1.03, 1.08), .14, F=((56, 12, .8), (92, 12, 1.), (128, 12, .8), (160, 10, .7)), G=((66, 6, 1.), (92, 6, 1.), (120, 6, 1.), (150, 6, 1.)), f=(1., .97)[b.k], deep=.030, pinch=.011)

def legs(b):
    it = new(b, 'Skirts', 'legs'); trousers(it, low=-.002, ramp=SHOE); C = skirt(b); f = C.f; belt, bb = Z(b, 1.108, 1.154), Z(b, 1.018, 1.066); top = Z(b, 1.040, 1.088); y = Z(b, 0., .012); bd = robe_bind(b, bb - .03, b.J['LeftUpLeg'].z - .20, front=(-.04, .24), back=(-.02, .23), low=(0., Z(b, .168, .155)), even=True, side=(.20, .16, .42)); out = lambda o, g=.002: (lambda z: g + (o - g) * soft((top - .02 - z) / .18))
    U0 = out(-.034, -.003); U_ = lambda z: U0(z) + .046 * soft((.25 - z) / .13); L_, R_, Q_ = out(-.002, .001), out(.017, .006), out(.032, .010); swing = lambda c_, F: (lambda a: c_(a) - sum(.034 * math.exp(-((a - c - 4 * (1 if l > 0 else -1)) / (w * 1.15)) ** 2) for c, w, k_, l in F)); lay = lambda o: (lambda p: bd(Vector((p.x, p.y, 0)) * (1 + o * soft((.01 - p.y) / .06) / max(.05, math.hypot(p.x, p.y))) + U * p.z)); k = dict(smooth=68, th=.0045, both=False)
    def cloth(a0, a1, hem, folds, o, ramp, name, sh, rows=(.12, .25, .38, .5, .62, .73, .83, .92), step=9., rim='blr', A0=None, A1=None, tuck=lambda a: 0.):
        s_ = Ripple(lambda a, h, x=0.: C(a, h, o(h) + x - tuck(a) * soft((top - .05 - h) / .15)), hem, folds, .24 if name == 'swag' else .46, 4.5 if name == 'right_layer' else 1.8); return plate(it, s_, A0 or a0, A1 or a1, top, lambda s: hem(mix(a0, a1, s)), cols=cols_for(a0, a1, folds, step), rows=rows, bind=lay(sh) if name != 'left_layer' else (lambda p: lay(.034 * soft((38 - math.degrees(math.atan2(p.x, -p.y))) / 28))(p)), name=name, lip=.02, inside=True, paired=True, in_tone=-.12, hollow={"left_layer": .45}.get(name, .8), edges=rim, **k, **hemmed(ramp, rim))
    # under-robe, all round, with a wave-cut hem
    uh = lambda a: Z(b, .128, .132) + .024 * math.sin(rad(a * 5 + 30)) + .008 * math.sin(rad(a * 8)); U1, G = behind(C, lambda u, h: 360 * u, U_, L_, top, push=Z(b, .032, .028), wide=(.24, .07))
    US = lambda u, h, x=0.: U1(u, h, x - .045 * math.exp(-((360 * u - 296) / 13) ** 2) * soft((h - .20) / .08) * soft((.60 - h) / .15) - .040 * soft((360 * u - 225) / 30) * soft((325 - 360 * u) / 30) * soft((h - .20) / .14) * soft((.80 - h) / .20) + .016 * math.sin(rad(360 * u * 9 + 40)) * soft((.26 - h) / .14))
    plate(it, US, 0, 1, top, lambda s: uh(360 * s), cols=tuple(a_ / 360 for a_ in (*range(4, 45, 4), *[44 + 272 * i / 28 for i in range(1, 28)], *range(316, 360, 4))), rows=(.12, .25, .38, .5, .6, .7, .8, .88, .95), bind=layer(C, 0, 0, bd, 0, 0, G), role='wrap', rim='', bevel='b', edges='', ramp=DEEP, name='under_robe', **k)
    # left layer: a shorter sweep of its own; its back end lies hidden under the right layer
    hl = curve((-10, .60 + y), (14, .58 + y), (30, .50 + y), (44, .41 + y), (58, .365), (74, .285), (92, .250), (112, .262), (130, .325), (150, .43), (185, .52)); FL = [(36, 8, .044, 1.45), (68, 9, .054, 1.5), (102, 9, .052, 1.45), (134, 9, .034, -1.3)]; cloth(Z(b, 15, 7), 182, swing(hl, FL), FL, L_, RIVER, 'left_layer', 0., tuck=lambda a: .030 * soft((38 - a) / 28))
    # right layer: from left of the middle in front, round the right side to a high corner at the back left
    hr = curve((140, .625 + y), (158, .625 + y), (170, .575 + y), (180, .49 + y), (198, .435), (212, .405), (224, .325), (244, .265), (268, .250), (290, .268), (306, .345), (322, .400), (338, .435), (347, .495 + y), (360, .545 + y), (377, .575 + y))
    # the under-robe stays open where the right layer always hides it: between the legs the cloth turns so far that what lies behind would come out in front
    hid = lambda v: (lambda a: 240 < a < 311 and hr(a) + .012 + .040 * soft((a - 291) / 5) < v.z < .68)(math.degrees(math.atan2(v.x, -v.y)) % 360)
    for p in it.parts:
        if p['name'] == 'under_robe': keep = [i for i, q in enumerate(p['f']) if not all(hid(p['v'][x]) for x in q)]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    ea = lambda x0, x1, z1, back: (lambda t: C.at(mix(x0, x1, soft(t)) * f, mix(top, z1, t), back)); FR = [(176, 8, .048, 1.45), (208, 9, .056, 1.5), (240, 9, .050, 1.4), (284, 9, .054, -1.45), (314, 9, .058, -1.5), (345, 7, .044, -1.4)]; cloth(146, 374, swing(hr, FR), FR, step=6.5, o=R_, ramp=PALE, name='right_layer', sh=0., A0=ea(.050, .150, .625, True), A1=lambda t: 360 + ea(.050, .058, .575, False)(t))
    # a short swag over the right hip
    hs = curve((170, bb - .03), (195, .90 + y), (225, .77 + y), (252, .69 + y), (275, .665 + y), (298, .70 + y), (325, .80 + y), (350, .92 + y), (374, bb - .03)); cloth(172, 372, hs, [(240, 12, .016, .9), (300, 12, .016, -.9)], Q_, RIVER, 'swag', -.012, rows=(.25, .45, .62, .78, .90), step=11., rim='b')
    # the sash: three bands plaited round the waist over a plain one
    def hp(p): u = .5 * soft((p.z - bb - .02) / .10); return {'Hips': 1 - u, 'Spine': u}
    mz = (belt + bb) / 2; hw = (belt - bb) / 2; sk = dict(role='wrap', ramp=SASH, rim='', both=False, bind=hp)
    plate(it, C.H, 0, 360, belt, bb, cols=SP(20), rows=(), off=lambda s, t: .012, bevel='tb', edges='tb', lip=.012, th=.007, name='sash', smooth=60, **sk)
    for i in range(3): th = lambda s, i=i: math.tau * (2 * s + i / 3); z = lambda s, th=th: mz + hw * .55 * math.sin(th(s)); plate(it, C.H, 0, 360, lambda s, z=z: z(s) + hw * .47, lambda s, z=z: z(s) - hw * .47, cols=SP(24), rows=(.5,), off=lambda s, t, th=th: .0180 + .0045 * math.sin(2 * th(s)), relief=lambda s, t: .0015 * math.sin(math.pi * t), keep=True, bevel='tb', edges='tb', lip=.006, th=.005, name='sash_band', smooth=60, tone=.03 * (i - 1), **sk)
    # knot at the left, two tails that widen and end in slanting waves, and one glass drop
    xk = .092 * f; ak = C.at(xk, mz); kc = C(ak, mz, .036); n = C(ak, mz, .05) - C(ak, mz, 0); n.z = 0; n.normalize(); x = U.cross(n).normalized(); x = x if x.x > 0 else -x; KH = {'Hips': .8, 'Spine': .2}
    m = 14; V = [kc + (x * math.cos(q) + U * math.sin(q)) * .033 * f * r + n * o for r, o in ((.72, -.016), (1.0, -.002), (.92, .012), (.55, .021)) for q in [math.tau * i / m for i in range(m)]] + [kc + n * .023]; it.put(V, [[r * m + i, r * m + (i + 1) % m, (r + 1) * m + (i + 1) % m, (r + 1) * m + i] for r in range(3) for i in range(m)] + [[3 * m + i, 3 * m + (i + 1) % m, 4 * m] for i in range(m)], 'wrap', KH, lambda p: p - kc + n * .02, False, ramp=SASH, closed=False, name='knot', smooth=70)
    for sg in (-1, 1): cord(it, [kc + (x * (sg * .30 + .5 * math.sin(u * 2.2) * sg) + U * u) * .034 * f + n * (.024 - .020 * u * u) for u in (-.95, -.6, -.2, .2, .6, .95)], lambda t: .0085 * f * (.5 + .5 * math.sin(math.pi * t)), SASH, KH, 'knot', n=6, tone=.10, flat=.7, up=lambda p: n)
    zt = mz - .016
    def tail(x0, x1, w0, w1, zi, zo, o, name, ph):
        hz = lambda s: mix(zi, zo, soft(s)) + .018 * math.sin(math.tau * s); X = lambda s, t: (mix(x0, x1, t ** .8) + (2 * s - 1) * mix(w0, w1, soft(t * 1.15))) * f
        def T(s, t, q=0.): z = mix(zt, hz(s), t); fo = .013 * soft(t * 1.6) * (1.3 + math.sin(math.tau * (1.25 * s + ph))); return C(C.at(X(s, t) + .010 * soft(t) * math.cos(math.tau * (1.25 * s + ph)), z), z, max(R_(z), .020) + .018 + o + fo + q)
        plate(it, T, 0, 1, 0, 1, cols=SP(9), rows=(.08, .18, .3, .42, .54, .66, .78, .9), off=0., rim='', bevel='lrb', edges='lrb', inside=True, th=.004, lip=.006, both=False, bind=lay(-.05), role='wrap', ramp=SASH, name=name, smooth=64)
    tail(.080, .056, .015, .052, Z(b, .735, .755), Z(b, .615, .635), 0., 'sash_tail', .1); tail(.102, .130, .017, .062, Z(b, .610, .630), Z(b, .455, .475), .012, 'sash_tail', .45)
    zd = Z(b, .925, .960); ad = C.at(.106 * f, zd); q0 = C(C.at(.100 * f, bb), bb, .060); q1 = C(ad, zd + .030, .070); q2 = C(ad, zd - .030, .066); w_ = lay(-.05)(q1); cord(it, [q0, q0.lerp(q1, .5), q1], .0026, SILVER, w_, 'drop_cord', n=5, role='metal'); cord(it, [q1 + U * .004, q1, q1 - U * .010], lambda t: (.004, .0085, .0095)[round(t * 2)] * f, SILVER, w_, 'drop_cap', n=9, role='metal'); cord(it, [q1.lerp(q2, t) for t in (.10, .25, .42, .60, .76, .90, 1.)], lambda t: (.0070, .0095, .0130, .0160, .0160, .0110, .0030)[round(t * 6)] * f, GLASS, w_, 'riverglass', n=10, role='metal', flat=.8, up=lambda p: n)
    # trousers move with the cloth above the hem, so a raised knee cannot come through
    it.clear(A.covers(b, 'legs'), only=('trousers',)); under(it, 'trousers', C.H, Z(b, .66, .66), 1.2, lambda a, z: False, share=(.68, .62)[b.k], wide=1.6)
    def tb(v):
        q = soft((v.z - .25) / .13); o = {}
        for w, m_ in ((bd(Vector((v.x * 1.1, v.y * 1.4, v.z))), q), (b.weights(v), 1 - q)):
            for n_, x_ in w.items(): o[n_] = o.get(n_, 0) + x_ * m_
        return o
    for p in it.parts:
        if p['name'] == 'trousers': p['bind'] = tb; keep = [i for i, q in enumerate(p['f']) if max(p['v'][i_].z for i_ in q) < bb]; p['tone'] = [p['tone'][i] for i in keep]; p['f'] = [p['f'][i] for i in keep]
    return it

def feet(b):
    it = new(b, 'Soft Boots', 'feet'); J, ank = b.J['LeftLeg'], b.J['LeftFoot']; dn = (ank - J).normalized(); L = (ank - J).length; KN = {'LeftLeg': 1}; F, N, hz, arch = shoe(it, b, SHOE, SOLE, Z(b, .175, .173), finish=True, nose=True, grow=.0085, clean=True); hs = lambda z: (J.z - z) / -dn.z
    G = Limb(b, ('LeftLeg',), J, dn, (0, -1, 0), [(q, .0050) for q in (L - .200, L - .150, L - .110, L - .075, L - .040)], (1, 0, 0), half=.022); plate(it, G, 270, 630, lambda s: hs(Z(b, .236, .232) + .006 * math.sin(math.tau * s)), hs(Z(b, .146, .144)), cols=SP(14), rows=(.2, .4, .6, .8), off=lambda s, t: .004 + .003 * math.sin(math.tau * (s + t)) * soft(t * 4), rim='', bevel='tb', edges='tb', th=.007, lip=.04, name='shaft', bind=KN, role='wrap', ramp=SHOE, smooth=66)
    plate(it, G, 270, 630, lambda s: hs(Z(b, .216, .214) + .012 * math.sin(math.tau * s)), lambda s: hs(Z(b, .194, .192) + .012 * math.sin(math.tau * s)), cols=SP(14), rows=(.5,), off=.0075, rim='', bevel='tb', edges='tb', th=.004, lip=.006, name='strap', bind=KN, role='wrap', ramp=WRAP, smooth=50); return it

def head(b):
    it = new(b, 'Hood', 'head'); HD = {'Head': 1}; f = (1., .95)[b.k]; pt = Z(b, 1.752, 1.694); cy = Z(b, .006, -.016); z = lambda m: pt - (1.736 - m) * (1.01, .985)[b.k]
    r = [(z(1.462), Z(b, .080, .074), Z(b, .078, .064), .092, 2.1), (z(1.480), Z(b, .100, .093), Z(b, .090, .078), .118, 2.1), (z(1.505), Z(b, .130, .123), Z(b, .112, .105), Z(b, .150, .134), 2.1), (z(1.535), .144, .124, Z(b, .162, .152), 2.1), (z(1.57), .139, .128, Z(b, .157, .150), 2.1), (z(1.61), .121, .131, .148, 2.1), (z(1.645), .099, .130, .134, 2.1), (z(1.675), .080, .118, .116, 2.1), (z(1.702), .058, .095, .092, 2.05), (z(1.724), .034, .060, .060, 2.), (pt, .0004, .0006, .0008, 2.)]
    r = [(h, w * f, a * f, c * f, q) for h, w, a, c, q in r]; S = Norm(Hull(r, lambda x, y, h: Vector((x, cy - y, h))), lambda p: Vector((0, cy, min(p.z - .001, z(1.60)))), dh=.004); ap = z(1.675); bo = z(1.462)
    op = curve((bo, 50), (z(1.480), 58), (z(1.505), 64), (z(1.55), 60), (z(1.60), 49), (z(1.64), 34), (z(1.660), 19), (ap, 0)); A0 = lambda h: op(h) if h < ap else 0.; hh = lambda t: mix(pt, bo, t); T = tuple((pt - z(q)) / (pt - bo) for q in (1.724, 1.702, 1.6751, 1.659, 1.64, 1.615, 1.59, 1.565, 1.54, 1.515, 1.490, 1.475))
    sag = lambda s, t: .010 * math.exp(-((hh(t) - z(1.512) - .050 * s) / .016) ** 2) * (1 - soft((s - .55) / .35))
    plate(it, S, 180, lambda t: A0(hh(t)), pt, lambda s: mix(z(1.478), bo, soft((s - .30) / .5)), cols=(.10, .22, .35, .50, .64, .78, .90), rows=T, off=.004, relief=lambda s, t: sag(s, t), keep=True, rim='', edges='b', th=.006, lip=.012, bind=HD, center=True, role='wrap', ramp=RIVER, smooth=70, name='hood')
    cord(it, [S(0, z(q), .0045) for q in (1.680, 1.702, 1.722)] + [S(180, pt - .001, .004)] + [S(180, z(1.724), .0045)], .0034, RIVER, HD, 'hood_seam', n=5, up=lambda p: p - Vector((0, cy, z(1.60))), tone=-.06)
    q_ = lambda i: mix(1.728, 1.500, i / 17); wv = lambda m: 34 * math.sin(math.pi * 2 * clamp((1.728 - m) / .228)) * soft((1.728 - m) / .05); cord(it, [S(180 + wv(q_(i)), z(q_(i)), .0055 + sag(abs(wv(q_(i))) / 130, (pt - z(q_(i))) / (pt - bo))) for i in range(18)], .0032, LINE, HD, 'wave_seam', n=5, up=lambda p: p - Vector((0, cy, z(1.60))))      # one long wave down the back
    hs = [bo, z(1.470), z(1.482), z(1.505), z(1.53), z(1.56), z(1.595), z(1.625), z(1.648), z(1.664), z(1.6749)]; P = [S(A0(h), h, .003) for h in hs]; P[-1].x = 0; Q = P + [Vector((-p.x, p.y, p.z)) for p in P[-2::-1]]; cord(it, Q, .0052 * f, LINE, HD, 'hood_rim', n=6, up=lambda p: p - Vector((0, cy, p.z)), tone=.02)
    m = len(Q); hl = curve((bo, 98), (z(1.505), 98), (z(1.55), 92), (z(1.60), 78), (z(1.64), 56), (z(1.663), 34), (ap, 0))
    def skin(a, h): o = Vector((0, Z(b, -.004, -.028), h)); d = Vector((math.sin(rad(a)), -math.cos(rad(a)), .0)); x = b.ray(o, d) or .08; return o + d * (min(x, .1) + .005)
    I = [skin(hl(h), min(h, z(1.655))) for h in hs]; I[-1].x = 0; I = I + [Vector((-p.x, p.y, p.z)) for p in I[-2::-1]]; rows = [Q, [p.lerp(i, .5) + (p - Vector((0, cy, p.z))).normalized() * .006 for p, i in zip(Q, I)], I]; ln = dict(ramp=INK, closed=False, name='lining', smooth=80)
    it.put([p for w in rows for p in w], [[k * m + i, k * m + i + 1, (k + 1) * m + i + 1, (k + 1) * m + i] for k in (0, 1) for i in range(m - 1)], 'wrap', HD, lambda p: Vector((0, cy - .5, p.z)) - p + Vector((-p.x * 2, 0, 0)), False, **ln)
    n = 13; B = [[S(mix(op(h), 360 - op(h), j / n), h, -.004) for j in range(n + 1)] for h in (z(1.500), z(1.53), z(1.57), z(1.62))]; it.put([p for w in B for p in w], [[k * (n + 1) + j, k * (n + 1) + j + 1, (k + 1) * (n + 1) + j + 1, (k + 1) * (n + 1) + j] for k in range(3) for j in range(n)], 'wrap', HD, lambda p: Vector((0, cy, p.z)) - p, False, **ln); return it

A.SETS['riverwarden'] = dict(torso=torso, hands=hands, legs=legs, feet=feet, head=head)
