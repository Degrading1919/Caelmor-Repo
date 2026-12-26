# Worn sets. 'base' holds the fitted soft layers that every family can wear under its plates.
import math
from mathutils import Vector
import wear
from wear import Worn, mix, shirt, trousers
CLOTH = ('#2b2119', '#54412f', '#75593f', '#a58763')
WOAD = ('#1a232c', '#2f4152', '#48627a', '#7f9bb0')
LEATHER = ('#1d130c', '#3a2618', '#553a26', '#86603f')

def covers(b, slot):
    """Which skin a piece hides: the zones from integration/CONVENTIONS.md."""
    c = b.cut; arm = lambda d: any(k in d for k in ('Arm', 'Hand')); leg = lambda d: any(k in d for k in ('Leg', 'Foot', 'Toe'))
    return {'torso': lambda v, d: (c['waist'] < v.z < c['neck'] and not arm(d) and d != 'Head') or (arm(d) and v.z > c['wrist']),
            'legs': lambda v, d: not arm(d) and c['ankle'] < v.z <= c['waist'], 'hands': lambda v, d: arm(d) and v.z <= c['wrist'], 'feet': lambda v, d: not arm(d) and v.z <= c['ankle'], 'head': lambda v, d: False}[slot]

def done(b, it): it.clear(covers(b, it.cat)); return it
def base_torso(b): it = Worn(b, 'x', 'Fitted Shirt', 'torso', 'iron', 3500); shirt(it, ramp=CLOTH); return done(b, it)
def base_legs(b): it = Worn(b, 'x', 'Fitted Trousers', 'legs', 'iron', 2500); trousers(it, ramp=LEATHER); return done(b, it)
SETS = {'base': dict(torso=base_torso, legs=base_legs)}

# ---- Iron: boxy plates, square shoulders, strapped square cuffs (concepts/sheets/iron_armor.png) ----
TRUNK = wear.TORSO; BUCKLE = ('#17130f', '#3e2a1b', '#5f3f29', '#91694a')
def slice_(b, z, h=.018, lim=.2, bones=TRUNK): c, x, y, e = b.sect(bones, (0, .03, z), (0, 0, 1), h); m = min(lim, max(-e[0], e[1])); return c, x, y, (-m, m, e[2], e[3])
def straps(it, sec, name='strap', w=.0095, off=.0, n=2, role='wrap', bind='skin', **k):
    """A leather strap: two rings with a thin lip."""
    return it.grid([wear.box_ring(q, off, n, 3.4) for q in sec], role, lambda p: p - (sec[0][0] + sec[1][0]) / 2, bind, True, .005, name=name, ramp=BUCKLE, **k)
def iron_torso(b):
    it = Worn(b, 'x', 'Iron Body Armor', 'torso', 'iron', 3500); shirt(it, ramp=WOAD, hem=.028, collar=.006); J = b.J; waist, neck, top = b.cut['waist'], b.cut['neck'], J['LeftArm'].z; sp = b.spine(); X, F, U = Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)); f = b.k
    lo, hi = waist + .105, top + .022; Z = [mix(lo, hi, t) for t in (0, .35, .70, 1)]; S = [slice_(b, z, lim=(.172, .140)[f]) for z in Z]; w = max(q[3][1] for q in S); y0, y1 = min(q[3][2] for q in S), max(q[3][3] for q in S)
    ax = lambda p: Vector((p.x, p.y - .03, 0)); box = lambda z, kx, ky, off=.015, n=3, cy=.03, sq=4.6: wear.box_ring((Vector((0, cy, z)), X, F, (-w * kx, w * kx, y0 * ky, y1 * ky)), off, n, sq)
    # breast and back in one shell, with the shoulder slope folded in at the top
    R = [box(lo, .94, .94), box(Z[1], 1, .99), box(Z[2], 1, 1), box(hi, .93, .93), box(hi + .032, .78, .84, cy=.036)]; nk = (.072, .062)[f]; ny = J['Neck'].y - .010
    R.append(wear.box_ring((Vector((0, mix(.036, ny, .7), neck - .055)), X, F, (-nk * 1.35, nk * 1.35, -nk * 1.3, nk * 1.25)), .012, 3, 3.4)); up = lambda p: Vector((p.x, p.y - .03, max(0, (p.z - hi + .01) * 2.2)))
    it.grid(R, 'metal', up, sp, True, .007, False, sides='b', name='breast', smooth=34, tone=[t for t in (-.05, .0, .03, .10, .05) for _ in range(len(R[0]))])
    c = Vector((0, mix(ny, b.E['Neck'].y, .15), 0)); it.grid([wear.box_ring((c + U * (neck - .062), X, F, (-nk * 1.14, nk * 1.14, -nk * 1.08, nk * 1.08)), .012, 2, 3.6), throat(b, neck + .012, rise=.017 * f)], 'metal', lambda p: p - Vector((0, ny, p.z)), {'Spine2': 1}, True, .007, False, tone=.06, deep=(.02, .012), name='collar', smooth=34)
    # riveted front plate with its mended patch
    front = lambda z, x=0.: (lambda h: h[0].y if h[0] else -w)(BVH(it, 'breast').ray_cast(Vector((x, -.6, z)), Vector((0, 1, 0))))
    m, hh = mix(Z[1], Z[3], .50), (Z[3] - Z[1]) * .47; a, d = m - hh, m + hh; fa, fd = Vector((0, front(a), a)), Vector((0, front(d - .01), d)); u = (fd - fa).normalized(); o = X.cross(u); o = o if o.y < 0 else -o; q = (fa + fd) / 2
    it.block(q + o * .006, (w * .82, .0075, (fd - fa).length / 2), (X, o, u), 'metal', .10, sp, False, name='chest_plate')
    for x in (-1, 1):
        for z in (-1, 1): it.stud(q + o * .0134 + X * x * (w * .82 - .017) + u * z * ((fd - fa).length / 2 - .017), o, .0085, .005, bind=sp, both=False)
    pk = (1., .78)[f]; pc = q + X * w * .34 - u * .020 + o * .0155; it.block(pc, (.033 * pk, .004, .025 * pk), ((1, 0, .05), o, u), 'metal', .16, sp, False, name='patch', shift=-.10)
    for x, z in ((-.022, .015), (.022, .017), (.021, -.016)): it.stud(pc + X * x * pk + u * z * pk + o * .0036, o, .0055 * pk, .0035, 4, bind=sp, both=False)
    # two waist bands under the breast, then the belt
    wid = lambda z, off, n=3, sq=4.2: wear.box_ring(slice_(b, z, lim=.2), off, n, sq)
    for i in range(2): z0, z1 = lo + .012 - .050 * i, lo - .052 - .050 * i; it.grid([wid(z0, .0165 - .003 * i), wid(z1, .0175 - .003 * i)], 'metal', ax, sp, True, .006, False, sides='b', tone=-.02 - .03 * i, name='lame', smooth=34)
    z = waist - .011; q = [slice_(b, z + k, lim=.2) for k in (.024, .005, -.022)]; e = tuple((min, max, min, max)[i](v[3][i] for v in q) for i in range(4)); wid = lambda z, off, *_: wear.box_ring((q[1][0] * 1 + U * (z - q[1][0].z), X, F, e), off, 3, 3.8)
    it.grid([wid(z + .021, .0175), wid(z - .021, .0185)], 'wrap', ax, sp, True, .008, False, ramp=BUCKLE, name='belt', smooth=40)
    y = min(p.y for p in wid(z, .022)); it.block((0, y - .002, z), (.030, .0055, .023), None, 'metal', .2, sp, False, name='buckle'); it.block((0, y - .0070, z), (.016, .002, .011), None, 'dark', .1, sp, False, name='buckle_in')
    # square shoulders: a box cap that follows the shoulder half way, and one band on the arm
    h, t = J['LeftArm'], b.E['LeftArm']; ww, dd = (.078, .066)[f], (.082, .072)[f]; O = h + Vector((.004, -.004, .020))
    def cap(p):                                    # the inner edge stays with the shoulder, the outer edge follows the arm
        t = max(0, min(1, (abs(p.x) - O.x + .040) / (ww + .030))); q = 'Left' if p.x > 0 else 'Right'; g = .45 * (1 - t) * max(0, min(1, (p.y - O.y) / dd)); t = (.10 + .55 * t) * (1 - g); return {q + 'Shoulder': 1 - t - g, q + 'Arm': t, 'Spine2': g}      # the inner back corner rides on the back plate
    def arch(x, zt, zb, k): e = .012; return [O + Vector((x, s * dd * k * m, z)) for s, m, z in ((-1, 1, zb), (-1, 1, zt - e), (-1, .84, zt), (1, .84, zt), (1, 1, zt - e), (1, 1, zb))]
    it.grid([[p + Vector((.024, 0, 0)) * (p.y > O.y) for p in arch(-.070, .050, .004, .92)], arch(-.004, .050, -.028, 1.0), arch(ww * .5, .046, -.040, 1.05), arch(ww - .006, .036, -.054, 1.05), arch(ww + .004, .026, -.060, 1.), [O + Vector((ww + .010, s * dd * m, z)) for s, m, z in ((-1, .98, -.080), (-1, .98, -.05), (-1, .82, -.05), (1, .82, -.05), (1, .98, -.05), (1, .98, -.080))]], 'metal', lambda p: p - (O + Vector((-.02, 0, -.05))), cap, False, .007, True, back=True, name='pauldron', smooth=30)
    for s in (-1, 1): it.stud(O + Vector((ww * .5, s * dd * 1.05, -.018)), (0, s, 0), .0075, .0045, bind=cap)
    it.stud(O + Vector((ww + .009, 0, -.055)), (1, 0, .1), .0075, .0045, bind=cap); A = (t - h).normalized()
    s1, s2 = [b.sect(('LeftArm',), h.lerp(t, k), A, .02) for k in (.225, .47)]; it.grid([wear.box_ring(s1, .0145, 3, 4.4), wear.box_ring(s2, .014, 3, 4.4)], 'metal', lambda p: p - (h + A * (p - h).dot(A)), {'LeftArm': 1}, True, .006, True, tone=-.03, back=True, name='arm_band', smooth=34)
    it.clear(covers(b, 'torso'), only=('shirt',)); edge = (.146, .150)[f]; it.tuck('shirt', ('breast', 'lame', 'belt'), .015, where=lambda p: abs(p.x) < edge or p.z < waist + .09); it.tuck('shirt', ('breast',), .002, bind=False, where=lambda p: abs(p.x) >= edge and p.z >= waist + .09); it.tuck('shirt', ('arm_band', 'pauldron', 'collar'), .005, bind=False); it.cull('shirt', ('breast', 'lame', 'belt'), .06, 1); neck_stays(it, b); return it
def neck_stays(it, b):
    """The shirt's neck ring stays with the collar, so a raised shoulder cannot push it through."""
    for p in it.parts:
        if p['name'] == 'shirt':
            for i, v in enumerate(p['v']):
                if v.z > b.cut['neck'] - .050 and abs(v.x) < (.092, .082)[b.k]: p.setdefault('over', {})[i] = {'Spine2': 1}
def throat(b, z, off=.0125, dip=.024, rise=0.):
    """Collar rim round the neck, lower at the front so the chin stays free."""
    n, h = b.J['Neck'], b.E['Neck']; c = Vector((0, mix(n.y, h.y, max(0, min(1, (z - n.z) / (h.z - n.z)))), z)); r = [min(b.ray(c, d, .12) or .06, m) for d, m in ((Vector((1, 0, 0)), .075), (Vector((0, -1, 0)), .066), (Vector((0, 1, 0)), .080))]
    R = wear.box_ring((c, Vector((1, 0, 0)), Vector((0, -1, 0)), (-r[0], r[0], -r[2], r[1])), off, 2, 3.4); return [p + Vector((0, 0, rise * max(0, min(1, (p.y - c.y) / r[2])) - dip * max(0, min(1, (c.y + .02 - p.y) / r[1])))) for p in R]
def BVH(it, name):
    v, t = [], []
    for p in it.parts:
        if p['name'] == name: n = len(v); v += p['v']; t += [(n + q[0], n + q[i], n + q[i + 1]) for q in p['f'] for i in range(1, len(q) - 1)]
    return wear.BVHTree.FromPolygons(v, t)

GLOVE = ('#1b110a', '#3c2617', '#5c3c27', '#8c6446')
def iron_hands(b):
    it = Worn(b, 'x', 'Iron Gauntlets', 'hands', 'iron', 1000); h, t = b.J['LeftForeArm'], b.E['LeftForeArm']; A = (t - h).normalized(); wr = b.cut['wrist']; fore = ('LeftForeArm',); at = lambda k: b.sect(fore, h.lerp(t, k), A, .02)
    it.limb_copy(lambda v, d: v.x > 0 and (d.startswith('LeftHand') or (d == 'LeftForeArm' and v.z < wr + .045)), .0045, 215, 'wrap', 'glove', ramp=GLOVE, smooth=60)
    bind = {'LeftForeArm': 1}; ax = lambda p: p - (h + A * (p - h).dot(A)); R = lambda k, o: wear.box_ring(at(k), o, 2, 5)
    it.grid([R(.42, .026), R(.50, .021), R(.72, .0165), R(.96, .014)], 'metal', ax, bind, True, .006, True, tone=[.16] * 8 + [0] * 16, deep=(.03, .022), name='cuff', smooth=34)
    it.grid([R(.66, .0205), R(.77, .0190)], 'wrap', ax, bind, True, .004, True, ramp=BUCKLE, name='strap', smooth=34)
    c, x, y, e = at(.715); u = -A; it.block(c + x * (e[0] + e[1]) / 2 + y * (e[3] + .0235), (.015, .004, .0135), (x, y, u), 'metal', .2, bind, name='buckle'); c, x, y, e = at(.90)
    for k in (-.018, .018): it.stud(c + x * ((e[0] + e[1]) / 2 + k) + y * (e[3] + .0150), y, .0058, .004, 4, bind=bind)
    hh, ht = b.J['LeftHand'], b.E['LeftHand']; a = (hh - ht).normalized(); hs = tuple(k for k in set(b.dom) if k.startswith('LeftHand')); m = hh.lerp(ht, .52); o = Vector((1, 0, 0)); o = (o - a * o.x).normalized(); r, r0, r1 = [max((v - m).dot(o) for v, d in zip(b.V, b.dom) if d in hs and abs((v - m).dot(a) - k) < .014) for k in (0, -.030, .030)]; tilt = (a + o * (r1 - r0) / .060).normalized(); r = max(r, (r0 + r1) / 2)
    it.block(m + o * (r + .0125), (.029, .0055, .036), (a.cross(o), tilt.cross(a.cross(o)) * (1 if tilt.cross(a.cross(o)).dot(o) > 0 else -1), tilt), 'metal', .14, {'LeftHand': 1}, name='hand_plate'); it.clear(covers(b, 'hands'), .002, only=('glove',)); return it

def iron_head(b):
    """Flat crown with two crossed straps, brow band, nose bar, square cheeks open at the face."""
    it = Worn(b, 'x', 'Iron Helmet', 'head', 'iron', 1500); top = max(v.z for v in b.V); X, F, U = Vector((1, 0, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)); low = top - (.182, .200)[b.k]; Hd = {'Head': 1}
    q = [v for v, d in zip(b.V, b.dom) if d == 'Head' and v.z > top - .09]; y0, y1 = min(v.y for v in q), max(v.y for v in q); cy = (y0 + y1) / 2; rx = max(max(abs(v.x) for v in q), max(abs(v.x) for v, d in zip(b.V, b.dom) if d == 'Head' and v.z > low + .02) - .004) + .009; ry = (y1 - y0) / 2 + .011; C = Vector((0, cy, 0)); ax = lambda p: Vector((p.x, p.y - cy, 0))
    R = lambda z, k=1., o=0., n=4, a=None: wear.box_ring((C + U * z, X, F, (-rx * k, rx * k, -ry * k, ry * k)), o, n, 3.3, a=a); brow = top - .076; tp = top + .012
    rows = [R(tp, .55), R(tp - .002, .90), R(tp - .020, .985), R(brow, 1.)]; n = len(rows[0]); v = [C + U * (tp + .001)] + [p for r in rows for p in r]; f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + n * r + i, 1 + n * r + (i + 1) % n, 1 + n * (r + 1) + (i + 1) % n, 1 + n * (r + 1) + i] for r in range(3) for i in range(n)]
    it.put(v, f, 'metal', Hd, lambda p: p - (C + U * (brow - .02)), False, tone=[.08] * (2 * n) + [.12] * n + [0] * n, smooth=34, name='skull')
    it.grid([R(brow + .021, 1, .007), R(brow - .014, 1, .008)], 'metal', ax, Hd, True, .007, False, tone=.05, deep=(.01, .006), deep_side='b', name='brow_band', smooth=34)
    A = (128, 412); m = mix(brow, low, .55); it.grid([R(brow - .002, 1., .002, 4, A), R(m, 1., .003, 4, A), R(low, 1.02, .005, 4, A)], 'metal', ax, Hd, False, .006, False, tone=-.02, sides='blr', name='guard', smooth=34)
    back = [R(brow - .002, 1., -.004, 4, A), R(m, 1., -.003, 4, A), R(low, 1.02, -.001, 4, A)]; it.grid(back, 'metal', lambda p: -ax(p), Hd, False, 0, False, tone=-.45, name='guard_inner', smooth=34)
    yf = cy - ry; it.block((0, yf - .011, brow - .030), (.0095, .0052, .034), None, 'metal', .22, Hd, False, name='nose_bar')
    for D, S, L in ((F, X, ry), (X, F, rx)):
        P = [(-L - .0085, brow + .014), (-L * .985 - .0055, tp - .021), (-L * .90 - .002, tp + .005), (L * .90 + .002, tp + .005), (L * .985 + .0055, tp - .021), (L + .0085, brow + .014)]; k = .017
        it.grid([[C + D * d + S * s * k + U * z for d, z in P] for s in (-1, 1)], 'metal', lambda p: p - (C + U * (brow - .01)), Hd, False, .0055, False, tone=.03 if D is F else 0, sides='tb', name='strap', smooth=20)
        for s in (-1, 1): it.stud(C + D * s * (L + .0080) + U * (brow + .036), D * s, .0075, .005, bind=Hd, both=False)
    it.stud(C + U * (tp + .0055), U, .011, .006, 6, bind=Hd, both=False)
    for s in (-1, 1): it.stud(C + X * (rx + .0078) + F * s * .045 + U * (brow + .003), X, .006, .004, 4, bind=Hd)
    return it

def limb(b, bn, k, half=.02, bones=None): h, t = b.J[bn], b.E[bn]; return b.sect(bones or (bn,), h.lerp(t, k), t - h, half)
def level(b, bones, z, half=.018):
    """Horizontal slice through the left leg."""
    q = [v for v, d in zip(b.V, b.dom) if d in bones and abs(v.z - z) < half]; c = Vector(((min(v.x for v in q) + max(v.x for v in q)) / 2, (min(v.y for v in q) + max(v.y for v in q)) / 2, z)); return b.sect(bones, c, (0, 0, 1), half)
def iron_legs(b):
    it = Worn(b, 'x', 'Iron Leg Armor', 'legs', 'iron', 2500); trousers(it, low=-.004, ramp=LEATHER); J, E = b.J, b.E; waist = b.cut['waist']; U = Vector((0, 0, 1)); hipz = J['LeftUpLeg'].z; H = {'Hips': 1}; hb = ('Hips', 'Spine', 'LeftUpLeg', 'RightUpLeg'); up, lg = ('LeftUpLeg',), ('LeftLeg',)
    ax0 = lambda p: Vector((p.x, p.y - .02, 0)); q = [slice_(b, waist + z, .015, .3, hb) for z in (.010, .80 * (hipz - waist))]; it.grid([wear.box_ring(q[0], .0125, 3, 3.6), wear.box_ring(q[1], .0125, 3, 3.6)], 'metal', ax0, H, True, .006, False, tone=.04, deep=(.008, .008), name='hip_band', smooth=34)
    for s in (-1, 1):                                  # front and back tabs hang from the band
        y = [min(v.y for v, d in zip(b.V, b.dom) if d in hb and abs(v.x) < .06 and abs(v.z - z) < .02) if s < 0 else max(v.y for v, d in zip(b.V, b.dom) if d in hb and abs(v.x) < .06 and abs(v.z - z) < .02) for z in (waist - .07, waist - .19)]
        a, e = Vector((0, y[0] + s * .026 + (s > 0) * (.004 + .008 * b.k), waist - .070)), Vector((0, (y[1] if s > 0 else min(y)) + s * .020 + (s > 0) * (.009 + .010 * b.k), waist - .200)); u = (a - e).normalized(); o = Vector((1, 0, 0)).cross(u); o = o if o.y * s > 0 else -o; it.block((a + e) / 2, ((.050 if s > 0 else (.064, .070)[b.k]), .006, (a - e).length / 2), (Vector((-s, 0, 0)), o, u), 'metal', .12, H, False, name='tab'); it.stud(a - u * .016 + o * .0055, o, .0075, .0045, bind=H, both=False)
    zt, zb = (limb(b, 'LeftUpLeg', k)[0].z for k in (-.028 - .045 * b.k, .31))
    def hang(p): t = .35 + .6 * max(0, min(1, (zt + .02 - p.z) / (zt - zb))); return {('Left' if p.x > 0 else 'Right') + 'UpLeg': t, 'Hips': 1 - t}      # hinged at the hip, swings out with the thigh
    T = lambda k, o, a, sq=3.7: wear.box_ring(limb(b, 'LeftUpLeg', k), o, 3, sq, a=a); axis = lambda bn: (lambda p, h=J[bn], d=(E[bn] - J[bn]).normalized(): p - (h + d * (p - h).dot(d))); L = {'LeftUpLeg': 1}
    it.grid([T(.265, .0060, (-28, 208)), T(.46, .0118, (-28, 208)), T(.72, .0115, (-28, 208))], 'metal', axis('LeftUpLeg'), L, False, .0065, True, back=True, name='thigh_plate', smooth=34)
    it.grid([T(-.028 - .045 * b.k, .020, (-34, 104)), T(.13, .0275, (-34, 104)), T(.31, .0370, (-34, 104))], 'metal', axis('LeftUpLeg'), hang, False, .006, True, tone=.05, back=True, name='hip_plate', smooth=34)
    for k in (.34, .60): it.grid([T(k, .0135, (196, 344), 3.2), T(k + .06, .0135, (196, 344), 3.2)], 'wrap', axis('LeftUpLeg'), L, False, .003, True, ramp=BUCKLE, sides='tb', name='strap', smooth=40)
    for k, x in ((.32, -.55), (.32, .55), (.66, -.55), (.66, .55)):
        c, xx, y, e = limb(b, 'LeftUpLeg', k)
        if k > .5 or x < 0: it.stud(c + xx * ((e[0] + e[1]) / 2 + x * (e[1] - e[0]) / 2) + y * (e[3] * .985 + .0120), y, .0075, .0050, 4, bind=L)
    kn = J['LeftLeg']; kz = kn.z; both = up + lg
    def knee(p): t = max(0, min(1, (kz + .055 - p.z) / .11)); t = .15 + .7 * t; s = 'Left' if p.x > 0 else 'Right'; return {s + 'UpLeg': 1 - t, s + 'Leg': t}
    K = lambda z, o: wear.box_ring(level(b, both, kz + z, .014), o, 3, 5.2, a=(-12, 192)); kx = level(b, both, kz)[0]; axk = lambda p: Vector((p.x - kx.x, p.y - kx.y, 0)); it.grid([K(.064, .0115), K(.052, .0200), K(.002, .0215), K(-.046, .0190), K(-.060, .0115)], 'metal', lambda p: axk(p) + U * (p.z - kz) * .4, knee, False, .006, True, back=True, tone=[.16] * (len(K(0, 0)) - 1) + [0] * (2 * len(K(0, 0)) - 2) + [-.06] * (len(K(0, 0)) - 1), name='knee', smooth=30)
    it.grid([wear.box_ring(level(b, both, kz + z, .014), .0135, 3, 3.2, a=(180, 360)) for z in (.018, -.012)], 'wrap', axk, knee, False, .003, True, ramp=BUCKLE, sides='tb', name='strap', smooth=40)
    c, x, y, e = level(b, both, kz); it.stud(c + x * (e[0] + e[1]) / 2 + y * (e[3] + .0215), y, .010, .006, bind=knee)
    it.clear(covers(b, 'legs'), only=('trousers',)); it.tuck('trousers', ('knee',), .012, .04); it.tuck('trousers', ('hip_band', 'thigh_plate'), .006, bind=False); return it

BOOT = ('#1b110a', '#3a2517', '#583a27', '#87603f')
def iron_feet(b):
    it = Worn(b, 'x', 'Iron Boots', 'feet', 'iron', 1200); J, E = b.J, b.E; top = b.cut['shin'] + .062; foot = ('LeftFoot', 'LeftToeBase'); leg = ('LeftLeg',); U = Vector((0, 0, 1)); Lg = {'LeftLeg': 1}
    it.limb_copy(lambda v, d: v.x > 0 and (d in foot or (d == 'LeftLeg' and v.z < top)), .0095, 170, 'wrap', 'boot', ramp=LEATHER, smooth=60)
    S = lambda z, o, a, sq=5.: wear.box_ring(level(b, leg + foot[:1], z, .016), o, 3, sq, a=a); cx = level(b, leg, .22)[0]; ax = lambda p: Vector((p.x - cx.x, p.y - cx.y, 0))
    it.grid([S(top + .040, .0165, (-8, 188)), S(top - .006, .0205, (-8, 188)), S(top - .05, .0205, (-8, 188)), S(mix(top - .05, .158, .5), .0180, (-8, 188)), S(.158, .0140, (-8, 188))], 'metal', ax, Lg, False, .006, True, back=True, name='shin_plate', smooth=34)
    it.grid([S(top + .004, .0125, (180, 360), 3.2), S(top - .028, .0125, (180, 360), 3.2)], 'wrap', ax, Lg, False, .004, True, ramp=BUCKLE, sides='tb', name='strap', smooth=40)
    for z in (top + .018, .182):
        c, x, y, e = level(b, leg + foot[:1], z, .016)
        for k in (-.45, .45): it.stud(c + x * ((e[0] + e[1]) / 2 + k * (e[1] - e[0]) / 2) + y * (e[3] + .0148), y, .0062, .004, 4, bind=Lg)
    P = [v for v, d in zip(b.V, b.dom) if d in foot]; ft, tt = J['LeftFoot'], E['LeftToeBase']; D = Vector((tt.x - ft.x, tt.y - ft.y, 0)).normalized(); W = Vector((-D.y, D.x, 0)); d1 = max(p.dot(D) for p in P); d0 = min(p.dot(D) for p in P)
    def cross(dd, o, zl, zcap=.10):
        q = [p for p in P if abs(p.dot(D) - dd) < .016]; a, e = min(p.dot(W) for p in q), max(p.dot(W) for p in q); zt = min(max(p.z for p in q), zcap) + o; m, r = (a + e) / 2, (e - a) / 2 + o; B = D * dd; return [B + W * (m + r * k) + U * z for k, z in ((-1, zl), (-1, zl + (zt - zl) * .70), (-.70, zt), (.70, zt), (1, zl + (zt - zl) * .70), (1, zl))]
    mv = lambda R, d, k=0.: [p.lerp(sum(R, Vector()) / 6, k) + D * d for p in R]; c0 = D * (d1 - .06) + W * ft.dot(W) + U * .02; e = cross(d1 - .020, .0085, .010); e[1:5] = [p + U * max(0, .034 - e[2].z + .010) for p in e[1:5]]
    cap = [cross(d1 - .080, .0095, .010), cross(d1 - .045, .0095, .010), e, mv(e, .024, .06), mv(e, .030, .20)]; toe = {'LeftToeBase': 1}
    v = [p for r in cap for p in r]; f = [[i * 6 + j, i * 6 + j + 1, i * 6 + j + 7, i * 6 + j + 6] for i in range(4) for j in range(5)] + [[24, 25, 26, 27, 28, 29], [5, 4, 3, 2, 1, 0]]; it.put(v, f, 'metal', toe, lambda p: p - (D * min(p.dot(D), d1 - .01) + W * c0.dot(W) + U * .015), True, tone=[0] * 10 + [.05] * 5 + [.18] * 5 + [.02, -.5], smooth=30, name='toe_cap')
    it.grid([cross(d1 - .138, .0135, .060), cross(d1 - .108, .0130, .036), cross(d1 - .074, .0130, .020)], 'metal', lambda p: p - (D * p.dot(D) + W * c0.dot(W) + U * .015), {'LeftFoot': 1}, False, .005, True, tone=-.03, back=True, name='instep', smooth=30)
    so = []
    for dd in (d0 - .006, d0 + .03, d0 + .10, d1 - .08, d1 - .015, d1 + .006):
        q = [p for p in P if abs(p.dot(D) - max(d0 + .012, min(d1 - .015, dd))) < .022 and p.z < .06]; a, e = min(p.dot(W) for p in q) - .0065, max(p.dot(W) for p in q) + .0065; i = .006 if dd in (d0 - .006, d1 + .006) else 0; so.append([D * dd + W * (a + i) - U * .002, D * dd + W * (e - i) - U * .002, D * dd + W * (e - i) + U * .014, D * dd + W * (a + i) + U * .014])
    v = [p for r in so for p in r]; f = [[i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j] for i in range(5) for j in (0, 1, 3)] + [[0, 1, 2, 3], [20, 21, 22, 23]]; cc = D * (d0 + d1) / 2 + W * c0.dot(W) + U * .008; it.put(v, f, 'dark', 'skin', lambda p: p - (D * max(d0 + .02, min(d1 - .02, p.dot(D))) + W * cc.dot(W) + U * .008), True, ramp=LEATHER, shift=-.1, smooth=30, name='sole'); it.tuck('boot', ('shin_plate',), .010, .03); it.tuck('boot', ('instep', 'toe_cap'), .005, .03); return it
SETS['iron'] = dict(head=iron_head, torso=iron_torso, hands=iron_hands, legs=iron_legs, feet=iron_feet)

import steel, copper, skirl, boarhide, homespun, cinderbrand, stillsilver, mirewrought, ashsteel, dawnmetal, hollowglass, deepwrought, goatleather, ridgewool      # later sets live in their own files and add themselves to SETS
