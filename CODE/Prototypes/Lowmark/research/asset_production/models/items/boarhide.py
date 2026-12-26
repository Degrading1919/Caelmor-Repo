# Boarhide: a few large slabs with pale raw edges, wide cross stitches, toggles and a bristle ridge (concepts/sheets/boarhide_armor.png, revision 2).
import armour as A
from plates import *
from wear import Worn, shirt, trousers
BOAR = ('#2a1a11', '#4e3221', '#6b4630', '#a5764f'); POND = ('#1a2628', '#30464a', '#48656a', '#7c9a9d'); SOFT = ('#1d130c', '#3a2618', '#553a26', '#86603f'); DARK = ('#120c08', '#261a12', '#3b2a1e', '#5f4936'); THREAD = ('#6b5636', '#a78a5c', '#c9ab7c', '#ead4aa'); BRISTLE = ('#0d0805', '#1d120b', '#2f1f14', '#6f5238'); TIMBER = ('#3f2b1a', '#6b4b2e', '#8a6440', '#b98f63'); COPPER = ('#4e2519', '#8f4a2c', '#b8653a', '#eaa878')
EDGE = dict(ramp=BOAR, lip_tone=.62, smooth=55)
new = lambda b, n, slot, t: Worn(b, 'x', 'Boarhide ' + n, slot, 'iron', t, metal=BOAR, wrap=BOAR, accent=THREAD, dark=BRISTLE)

def torso(b):
    it = new(b, 'Vest', 'torso', 3500); shirt(it, ramp=POND, hem=.028, collar=.012); J = b.J; f = (1., .88)[b.k]; w0, hi = b.cut['waist'], J['LeftArm'].z + .022; sp = b.spine(); S = trunk(b); Z = [mix(w0 + .026, hi, k) for k in (0, .22, .46, .72, 1.)]; ax = lambda p: Vector((p.x, p.y - .03, 0)); up = lambda p: Vector((p.x, p.y - .03, max(0, (p.z - hi + .01) * 2.2))); q = [S(z) for z in Z]
    full = lambda o: [[p - U * (.036 if e == 0 else 0) for p in ring(s, o + e, 3, g)] for s, e, g in zip(q, (0, .001, .002, .003, .001), (2.8, 2.8, 3.2, 4., 4.))]; R = full(.0100) + yoke_rings(b, hi, q[-1], .006); it.grid(R, 'wrap', up, sp, True, 0, False, ramp=SOFT, tone=-.25, name='breast', smooth=60)
    fr, bk = halves(full(.0175)); Y = yoke_rings(b, hi, q[-1], .0150); yf, yb = halves(Y, lambda i: (.014, .018, .030)[i], .010); it.grid(fr, 'wrap', ax, sp, False, .009, True, name='front_slab', **EDGE); it.grid(bk, 'wrap', ax, sp, False, .009, False, name='back_slab', **EDGE); it.grid(yf, 'wrap', up, sp, False, .008, True, tone=.05, name='front_slab', **EDGE); it.grid(yb, 'wrap', up, sp, False, .008, False, tone=.05, name='back_slab', **EDGE)
    land = onto(it, 'front_slab')
    for i in (.10, .38, .66): z = mix(Z[0], Z[-1], i); y = land(.02, z).y; it.block((0, y - .001, z), (.034, .0035, .0036), None, 'accent', .1, sp, False, name='loop'); it.block((0, y - .0045, z), (.0235, .0065, .0065), None, 'wood', .5, sp, False, ramp=TIMBER, name='toggle')
    for i in (0, 1, 2, 3): p = full(.0165); c = (p[i][0] + p[i + 1][0]) / 2; cross(it, c, X, U, .020, .015, sp)
    # belt with a copper buckle, and the vest hanging past it as a short split skirt
    W = waist_ring(b, [w0 + z for z in (.020, .0, -.02, -.04, -.07, -.10, -.135)], 3.); sb = skirt_bind(b, w0); L = [W(w0 + z, o) for z, o in ((-.012, .0165), (-.070, .0205), (-.135, .0265))]; lf, lb = halves(L, lambda i: .012 + .004 * i, .010); it.grid(lf, 'wrap', ax, sb, False, .007, True, back=True, name='front_skirt', **EDGE); it.grid(lb, 'wrap', ax, sb, False, .007, False, back=True, name='back_skirt', **EDGE); cross(it, (L[1][0] + L[2][0]) / 2 + X * .001, X, U, .020, .014, sb)
    it.grid([W(w0 + .014, .0205), W(w0 + .010, .0245), W(w0 - .026, .0255), W(w0 - .030, .0215)], 'wrap', ax, sp, True, .004, False, ramp=SOFT, tone=[t for t in (.2, 0, -.2) for _ in R[0]], name='belt', smooth=50); y = min(p.y for p in W(w0 - .008, .0255)); it.block((0, y - .002, w0 - .008), (.028, .006, .023), None, 'metal', .2, sp, False, ramp=COPPER, name='buckle'); it.block((0, y - .0075, w0 - .008), (.015, .002, .011), None, 'metal', .1, sp, False, ramp=COPPER, shift=-.2, name='buckle')
    O, ww, dd, cap = round_cap(it, b, ((-.84, .046, .004, .90), (-.30, .054, -.026, 1.02), (.36, .050, -.040, 1.06), (.86, .030, -.054, 1.02), (1.06, -.008, -.068, .92)), 'wrap', sq=3., lip=.008, ramp=BOAR, lip_tone=.62, smooth=50)
    for i in range(5): t = -1 + i * .5; B0 = O + Vector((ww * .30, dd * .66 * t, .049 - .012 * t * t)); g = (.034 + .006 * (i % 2)) * f; fin(it, [B0 - U * .006, B0 + Vector((.004, .008, g * .5)), B0 + Vector((.008, .018, g * .9)), B0 + Vector((.012, .034, g))], X, lambda t: .0165 * (1 - t) ** .55 + .001, lambda t: .0125 * (1 - t) ** .6 + .001, cap(B0), n=4, role='dark', name='bristle', tone=-.05)
    h, t = J['LeftArm'], b.E['LeftArm']; d = (t - h).normalized(); at = lambda k, o: wear.box_ring(b.sect(('LeftArm',), h.lerp(t, k), d, .02), o, 3, 2.7); it.grid([at(.215, .0125), at(.38, .0160), at(.54, .0190)], 'wrap', axis(b, 'LeftArm'), {'LeftArm': 1}, True, .008, True, back=True, name='arm_band', **EDGE)
    dress(it, b, w0, front=('breast',), low=('belt',), top=dict(role='wrap', ramp=BOAR)); return it

def hands(b):
    it = new(b, 'Bracers', 'hands', 1000); glove(it, b, SOFT); at = fore(b, 2.8); L = {'LeftForeArm': 1}; al = axis(b, 'LeftForeArm'); it.grid([at(.38, .0245), at(.64, .0185), at(.95, .0150)], 'wrap', al, L, True, .007, True, deep=(.03, .02), name='cuff', **EDGE)
    h, t = b.J['LeftForeArm'], b.E['LeftForeArm']; d = (t - h).normalized(); c, x, y, e = b.sect(('LeftForeArm',), h.lerp(t, .64), d, .02); cross(it, c + x * (e[0] + e[1]) / 2 + y * (e[3] + .0205), y, d, .017, .014, L); p, x, n, u = hand_frame(b); it.block(p + n * .007, (.027, .0050, .027), (x, n, u), 'wrap', .25, {'LeftHand': 1}, ramp=BOAR, name='hand_slab'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Cap', 'head', 1500); H = Head(b, .010); B = H.B; br = .066; low = (.170, .166)[b.k]; D = ((br, 1.), (.038, .985), (.008, .84), (-.010, .54), (-.016, .22)); P = lambda o: [H.r(d, q, o, 3, 2.5) for d, q in D]
    H.dome(it, P(-.004)[:4], -.012, 'wrap', ramp=SOFT, smooth=60, tone=[-.3] * 5, name='lining'); R = P(.004); g = .011
    it.grid([[Vector((g, r[3].y, r[3].z)), r[2], r[1], r[0], r[11], r[10], Vector((g, r[9].y, r[9].z))] for r in R], 'wrap', lambda p: p - (H.C + U * (H.top - br - .01)), B, False, .008, True, name='slab', **EDGE)
    for j, s in ((3, F), (9, -F)):
        for a, c, k in ((0, 1, .5), (1, 2, .5)): p = R[a][j].lerp(R[c][j], k); n = (s + U * (.25 + .9 * a)).normalized(); cross(it, p + n * .003, n, U if a == 0 else -s, .016, .012, B, False)
    cross(it, H.C + U * (H.top + .0185), U, F, .017, .013, B, False)
    a = (-85, 40); K = lambda o: [H.r(d, q, .006 + o, 3, 2.5, a) for d, q in ((br - .010, .995), (.115, .995), (low, 1.))]; it.grid(K(0), 'wrap', H.ax, B, False, .007, True, name='flap', **EDGE); it.grid(K(-.007), 'wrap', lambda p: -H.ax(p), B, False, 0, True, tone=-.45, ramp=BOAR, name='flap_inner', smooth=60)
    for d in (.094, .138): y = H.r(d, 1., .009, 3, 2.5)[9].y; cross(it, (0, y, H.top - d), -F, U, .017, .012, B, False)
    return it

def legs(b):
    it = new(b, 'Leggings', 'legs', 2500); trousers(it, low=-.004, ramp=SOFT); L = {'LeftUpLeg': 1}; hip_band(it, b, 'wrap', 2.8, .0125, -.1, ramp=SOFT); T = thigh(b, 2.7); a = (14, 166); it.grid([T(.34, .0165, a), T(.50, .0160, a), T(.72, .0140, a)], 'wrap', axis(b, 'LeftUpLeg'), L, False, .008, True, back=True, name='thigh_slab', **EDGE); [back_strap(it, b, k, DARK, .05) for k in (.42, .60)]
    P = next(p for p in it.parts if p['name'] == 'trousers'); it.clear(A.covers(b, 'legs'), only=('trousers',)); it.tuck('trousers', ('hip_band',), .009); it.tuck('trousers', ('thigh_slab',), .006, bind=False); tr = wear.BVHTree.FromPolygons(P['v'], [(q[0], q[i], q[i + 1]) for q in P['f'] for i in range(1, len(q) - 1)])
    for bn, k in [('LeftUpLeg', q) for q in (.22, .42, .56, .70, .88)] + [('LeftLeg', q) for q in (.16, .32)]: c = b.J[bn].lerp(b.E[bn], k); h = tr.ray_cast(c + X * .3, -X); p = h[0] if h[0] else c; cross(it, p + X * .0035, X, U, .017, .014, 'skin')
    return it

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, DARK); S = f.shin(2.7); t = f.top; a = (-26, 206); it.grid([S(t + .030, .0215, a), S(t - .04, .0170, a), S(.150, .0145, a)], 'wrap', f.ax(), f.LG, False, .007, True, back=True, name='shin_slab', **EDGE); a = (176, 364); it.grid([S(t + .012, .0150, a), S(.262, .0165, a), S(.170, .0140, a)], 'wrap', f.ax(), f.LG, False, .004, True, back=True, ramp=SOFT, tone=-.05, name='boot_back', smooth=60); c, x, y, e = A.level(b, f.leg, .262, .016); cross(it, c + x * (e[0] + e[1]) / 2 + y * (e[3] + .0185), y, U, .018, .014, f.LG)
    f.toe(.098, ((.022, .10), (.036, .42), (.040, .78)), 'wrap', .0120, sq=3., n=7, smooth=55, tone=(.03, 0, .05, .10, .15), ramp=BOAR); roll(it, f.cross(f.d1 - .100, .0125, .010, sq=3., n=7), .0045, f.over, f.TOE, 'accent', loop=False, n=4, ramp=('#4e3221', '#75513a', '#946a49', '#bd9468')); f.sole(DARK); it.tuck('boot', ('shin_slab', 'boot_back'), .008, .03); it.tuck('boot', ('toe_cap',), .008, .04); return it
A.SETS['boarhide'] = dict(head=head, torso=torso, hands=hands, legs=legs, feet=feet)
