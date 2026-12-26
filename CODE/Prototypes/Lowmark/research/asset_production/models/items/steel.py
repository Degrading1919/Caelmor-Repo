# Steel: fitted, straight and exact. Ridged closed helmet, tapered breastplate, even bands, pointed plates (concepts/sheets/steel_armor.png, revision 3).
import armour as A
from plates import *
from wear import Worn, shirt, trousers
NAVY = ('#10151e', '#222c3d', '#33415a', '#5f7190'); BOOT = ('#1d130c', '#3a2618', '#553a26', '#86603f'); BRASS = ('#4a3216', '#8a6630', '#b08a45', '#e2c485')
V_ = lambda w, h, t: [[(-w, h), (-w / 2, h / 2), (0, 0), (w / 2, h / 2), (w, h)], [(-w, h - t), (-w / 2, h / 2 - t), (0, -t), (w / 2, h / 2 - t), (w, h - t)]]      # slim chevron as two rows of points

def torso(b):
    it = Worn(b, 'x', 'Steel Body Armor', 'torso', 'steel', 3500); shirt(it, ramp=NAVY, hem=.028, collar=.006); J = b.J; w0, hi = b.cut['waist'], J['LeftArm'].z + .022; sp = b.spine(); S = trunk(b); Z = [mix(w0 + .034, hi, k) for k in (0, .22, .46, .72, 1.)]
    ax = lambda p: Vector((p.x, p.y - .03, 0)); up = lambda p: Vector((p.x, p.y - .03, max(0, (p.z - hi + .01) * 2.2))); q = [S(z) for z in Z]; T = [-.04, 0, .03, .06, -.30, .10, .06]
    R = [ring(s, o, 3, g, rd=r, w=.42) for s, o, r, g in zip(q, (.013, .014, .017, .018, .014), (.006, .012, .017, .016, .006), (3.2, 3.2, 3.6, 4.4, 4.4))] + yoke_rings(b, hi, q[-1]); it.grid(R, 'metal', up, sp, True, .007, False, sides='b', name='breast', smooth=34, tone=[t for t in T for _ in range(len(R[0]))]); collar(it, b)
    zc = J['LeftArm'].z - .060; f = (1., .86)[b.k]; decal(it, [[(x * f, zc + z) for x, z in r] for r in V_(.046, .026, .015)], onto(it, 'breast'), 'accent', sp, .0055, name='chevron')
    W = waist_ring(b, [w0 + z for z in (.066, .040, .014, -.012, -.036)]); lames(it, lambda k, o: W(w0 + k, o, .010), (.070, .036, .002, -.034), 'metal', ax, sp, o=(.0165, .0195), e=.003, lip=.006, both=False, name='lame')
    # one shoulder cap, then two bands and a plain plate on the arm in one stepped sleeve
    O, ww, dd, cap = round_cap(it, b, ((-.86, .050, .004, .90), (-.30, .058, -.026, 1.0), (.36, .052, -.040, 1.04), (.84, .030, -.054, 1.0), (1.08, -.012, -.070, .88))); it.stud(O + Vector((ww * .62, 0, .0445)), (.45, 0, 1), .0095, .006, 6, 'accent', cap, ramp=BRASS)
    h, t = J['LeftArm'], b.E['LeftArm']; d = (t - h).normalized(); at = lambda k, o: wear.box_ring(b.sect(('LeftArm',), h.lerp(t, k), d, .02), o, 3, 2.9); lames(it, at, (.215, .37, .53, .70), 'metal', axis(b, 'LeftArm'), {'LeftArm': 1}, o=(.0135, .0185), e=.014, back=True, name='arm_band', step=-.0005)
    dress(it, b, w0, top={}); return it

def hands(b):
    it = Worn(b, 'x', 'Steel Gauntlets', 'hands', 'steel', 1000); glove(it, b, NAVY); at = fore(b, 3.); L = {'LeftForeArm': 1}
    lames(it, at, (.40, .60, .79, .97), 'metal', axis(b, 'LeftForeArm'), L, o=(.0225, .0205), e=.014, lip=.006, step=-.0035, deep=(.03, .020), name='cuff')
    p, x, n, u = hand_frame(b); P = lambda w, a, c, z: [(-w, a), (w, a), (w * .92, c), (0, z), (-w * .92, c)]; H = {'LeftHand': 1}
    plaque(it, P(2.7, 1.2, -1.6, -3.4), p + n * .004 - u * .010, (x, n, u), .0048, bind=H, curve=1.6, name='hand_plate'); plaque(it, P(2.9, 2.6, -.4, -2.1), p + n * .0075 + u * .016, (x, n, u), .0050, bind=H, curve=1.6, tone=.12, name='hand_plate'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = Worn(b, 'x', 'Steel Helmet', 'head', 'steel', 1500); H = Head(b, .010); B = H.B; k = b.k; br = .078; low = (.186, .198)[k]
    H.dome(it, [H.r(d, q, 0, rd=r, both=True) for d, q, r in ((br + .010, 1., .008), (.045, .985, .010), (.012, .84, .010), (-.010, .56, .008))], -.021, smooth=30); it.stud(H.C + U * (H.top + .0195), U, .011, .006, 6, bind=B, both=False)
    a = (118, 422); H.guard(it, [lambda o, d=d, q=q: H.r(d, q, .003 + o, a=a) for d, q in ((br + .002, 1.), (.145, 1.), (low, 1.06))])
    # hinged visor: brow plate, straight eye slit, ridged lower plate
    v = (4, 176); it.grid([H.r(br - .020, .985, .0075, a=v, rd=.012), H.r(br - .010, 1., .0085, a=v, rd=.014), H.r(br + .015, 1., .0085, a=v, rd=.014)], 'metal', H.ax, B, False, .006, False, tone=.05, name='visor_brow', smooth=30)
    lo = (.198, .194)[k]; it.grid([H.r(br + .035, 1., .010, a=v, rd=.017), H.r(.156, .985, .009, a=v, rd=.019), H.r(lo, .84, .006, a=v, rd=.010)], 'metal', H.ax, B, False, .006, False, name='visor', smooth=30); it.clear(lambda p, d: d == 'Head' and p.y < H.cy, .004, only=('visor',))
    it.grid([H.r(br + .010, 1., .002, a=v), H.r(br + .040, 1., .002, a=v)], 'dark', H.ax, B, False, 0, False, tone=-.35, name='slit', smooth=60)
    land = onto(it, 'visor')
    for i in range(2): z = H.top - .152 - i * .014; decal(it, [[(.017, z + .002), (.038, z + .002)], [(.017, z - .002), (.038, z - .002)]], land, 'dark', B, .0028, True, tone=-.2, name='breath')
    for s in (-1, 1): it.stud(H.C + X * s * (H.rx + .010) - F * .012 + U * (H.top - br - .016), X * s, .0105, .006, 6, 'accent', B, False, ramp=BRASS)
    return it

def legs(b):
    it = Worn(b, 'x', 'Steel Leg Armor', 'legs', 'steel', 2500); trousers(it, low=-.004, ramp=NAVY); J = b.J; Hp = {'Hips': 1}; L = {'LeftUpLeg': 1}; hip_band(it, b)
    a, e, u, o = front_tab(b); m = (a + e) / 2; h = (a - e).length * 50; plaque(it, [(-5.2, h), (5.2, h), (4.7, -h * .30), (0, -h - .8), (-4.7, -h * .30)], m, ((1, 0, 0), o, u), .0065, bind=Hp, both=False, name='tab')
    it.grid([[m + o * .0095 + X * x + u * (z - .014) for x, z in r] for r in V_(.026, .026, .014)], 'accent', lambda p: o, Hp, False, .004, False, name='chevron')
    T = thigh(b); s = .045 * b.k; zt, zb = (A.limb(b, 'LeftUpLeg', q)[0].z for q in (-.028 - s, .31)); sw = hang(b, zt, zb); ax = axis(b, 'LeftUpLeg'); g = (-34, 104)
    it.grid([T(-.028 - s, .020, g), T(.15, .0315, g), T(.165, .0265, g), T(.31, .0375, g)], 'metal', ax, sw, False, .006, True, tone=[t for t in (.05, -.32, .02) for _ in range(len(T(0, 0, g)) - 1)], back=True, name='hip_plate', smooth=34)
    g = (-22, 202); it.grid([T(.265, .0065, g, .004), T(.42, .0115, g, .008), T(.60, .0120, g, .009), T(.77, .0100, g, .007)], 'metal', ax, L, False, .0065, True, back=True, name='thigh_plate', smooth=30); [back_strap(it, b, q, NAVY) for q in (.34, .60)]
    kz = J['LeftLeg'].z; K = knee_ring(b, 2.8); kb = knee_bind(b); it.grid([K(.064, .0125, rd=.004), K(.034, .0195, rd=.011), K(.0, .0215, rd=.018), K(-.034, .0195, rd=.011), K(-.062, .0125, rd=.002)], 'metal', leg_axis(b, kz, up=.4), kb, False, .006, True, back=True, name='knee', smooth=30); knee_strap(it, b, NAVY)
    c, x, y, q = A.level(b, ('LeftUpLeg', 'LeftLeg'), kz); plaque(it, [(0, 3.4), (2.6, 0), (0, -3.4), (-2.6, 0)], c + x * (q[1] + .0225) + y * .012, (y, x, U), .005, bind=kb, name='knee_wing')
    it.clear(A.covers(b, 'legs'), only=('trousers',)); it.tuck('trousers', ('knee',), .012, .04); it.tuck('trousers', ('hip_band',), .009); under_hip(it); it.tuck('trousers', ('thigh_plate',), .006, bind=False); return it

def feet(b):
    it = Worn(b, 'x', 'Steel Boots', 'feet', 'steel', 1200); f = Foot(it, b, BOOT); S = f.shin(); t = f.top; it.grid([S(t + .040, .0165, rd=.008), S(t - .02, .0175, rd=.012), S(.215, .0165, rd=.010), S(.158, .0140, rd=.005)], 'metal', f.ax(), f.LG, False, .006, True, back=True, name='shin_plate', smooth=30)
    c = (176, 364); it.grid([S(t + .012, .0195, c), S(.262, .0225, c), S(.205, .0215, c)], 'metal', f.ax(), f.LG, False, .005, True, back=True, tone=-.05, name='calf_plate', smooth=40)
    d = f.d1; C = f.cross; R = [C(d - .160, .0120, .064), C(d - .122, .0150, .046), C(d - .118, .0118, .044), C(d - .078, .0150, .022)]; it.grid(R, 'metal', f.over, f.FT, False, .005, True, tone=[q for q in (.02, -.32, .05) for _ in range(5)], back=True, name='instep', smooth=30)
    f.toe(taper=((.020, .10), (.036, .46), (.042, .80))); f.sole(BOOT, .7); it.tuck('boot', ('shin_plate', 'calf_plate'), .010, .04); it.tuck('boot', ('instep', 'toe_cap'), .005, .03); return it
A.SETS['steel'] = dict(head=head, torso=torso, hands=hands, legs=legs, feet=feet)
