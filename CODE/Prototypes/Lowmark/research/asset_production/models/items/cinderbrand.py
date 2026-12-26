# Cinderbrand: black one-piece plates, a hook over each shoulder that turns down and back, one square brand (concepts/sheets/cinderbrand_armor.png, revision 1).
from heavy import *
CLOTH = ('#17141a', '#2d2831', '#453e49', '#726a76'); HIDE = ('#120c08', '#261a12', '#3b2a1e', '#5f4936'); BONE = ('#5e574c', '#938a7b', '#bdb4a3', '#ddd6c8')
new = lambda b, n, slot, t: Worn(b, 'x', 'Cinderbrand ' + n, slot, 'cinderbrand', t)

def torso(b):
    it = new(b, 'Body Armor', 'torso', 3500); s = Body(it, b, CLOTH, .050, (.013, .016, .018, .018, .014), (3., 3., 3.2, 4., 4.), (.002, .006, .009, .007, .002)); f = s.f; s.waist([(.066, .0165), (.016, .0185), (.012, .0225), (-.036, .0245)], [.02, -.25, .05])
    c = Vector((0, max(-s.land(x, s.arm - .070 + z).y for x in (-.03, 0, .03) for z in (-.03, .03)) * -1 - .001, s.arm - .070)); r = 3.7 * f; sq = lambda w, h=None: [(-w, h or w), (w, h or w), (w, -(h or w)), (-w, -(h or w))]; axs = (X, F, U)
    plaque(it, sq(r), c, axs, .0080, bind=s.sp, both=False, name='brand_frame', tone=.10, inset=.004); plaque(it, sq(r - .95), c + F * .0080, axs, .0012, 'accent', s.sp, False, inset=.0008, name='brand'); [plaque(it, sq(1.75 * f, .36), c + F * .0092 + U * d * f, axs, .0010, 'dark', s.sp, False, inset=.0004, tone=-.2, name='brand_mark') for d in (.0095, -.0095)]
    nk = (.072, .062)[b.k]; ny = b.J['Neck'].y - .010; zn = b.cut['neck'] - .034; roll(it, [Vector((nk * 1.16 * math.cos(a), ny - nk * 1.15 * math.sin(a), zn)) for a in [i * TAU / 14 for i in range(14)]], .0115, lambda p: Vector((p.x, p.y - ny, 0)), {'Spine2': 1}, 'metal', False, n=5, name='collar'); it.block((0, ny - nk * 1.15 - .011, zn), (.011, .006, .016), None, 'metal', .15, {'Spine2': 1}, False, name='collar_pin')
    O, ww, dd, cap = round_cap(it, b, ((-.84, .046, .004, .90), (-.30, .056, -.024, 1.0), (.36, .052, -.038, 1.04), (.86, .030, -.052, 1.0), (1.06, -.010, -.066, .88)), smooth=60)
    B0 = O + Vector((ww * .22, 0, .040)); P = [B0 - F * -.004, B0 + Vector((.034, .006, .058)) * f, B0 + Vector((.108, .056, .040)) * f, B0 + Vector((.098, .108, -.058)) * f]; fin(it, P, F, lambda t: .046 * f * (1 - t) ** .65 + .001, lambda t: .018 * f * (1 - t) ** .6 + .0015, cap(B0), n=9, name='shoulder_hook', tone=.08, smooth=36)
    s.sleeve([(.215, .0130), (.42, .0175), (.67, .0170)]); tie(it, s.at, .725, .022, 'wrap', s.al, s.L, .0055, .0125, ramp=BONE); return s.done()

def hands(b):
    it = new(b, 'Gauntlets', 'hands', 1000); glove(it, b, HIDE); at = fore(b, 2.6); L = {'LeftForeArm': 1}; al = axis(b, 'LeftForeArm')
    it.grid([at(k, o) for k, o in ((.385, .0225), (.40, .0320), (.475, .0310), (.49, .0205), (.84, .0165), (.855, .0260), (.93, .0250), (.945, .0150))], 'metal', al, L, True, .004, True, deep=(.02, .015), tone=flat([.1, .08, -.2, 0, .1, .08, -.2], 8), name='cuff', smooth=50); tie(it, at, .665, .030, 'wrap', al, L, .005, .0205, ramp=BONE)
    p, x, n, u = hand_frame(b); plaque(it, [(-2.7, 3.2), (2.7, 3.2), (2.3, -2.2), (0, -3.6), (-2.3, -2.2)], p + n * .0055, (x, n, u), .0055, bind={'LeftHand': 1}, curve=1.6, name='hand_plate'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Helmet', 'head', 1500); H = Head(b, .010); br = .078; low = (.186, .198)[b.k]; H.dome(it, [H.r(d, q, 0, 3, 2.4) for d, q in ((br + .010, 1.), (.042, .985), (.008, .84), (-.014, .54))], -.021, smooth=50); H.guard(it, [lambda o, d=d, q=q: H.r(d, q, .003 + o, 3, 2.4, (118, 422)) for d, q in ((br + .002, 1.), (.145, 1.), (low, 1.06))], smooth=50); visor(it, H, b, br, (.198, .196)[b.k], (.012, .013))
    x, y, z = H.rx + .006, H.cy, H.top - br; fin(it, [(x, y - H.ry * .62, z + .004), (x + .014, y - H.ry * .1, z + .040), (x + .018, y + H.ry * .7, z + .048), (x + .010, y + H.ry + .050, z + .004)], U, lambda t: .020 * (1 - t) ** .75 + .001, lambda t: .0085 * (1 - t) + .0012, H.B, True, 8, name='brow_hook', tone=.10); return it

def leg(b):
    it = new(b, 'Leg Armor', 'legs', 2500); legs(it, b, CLOTH, BONE, ((-.028, .0195), (.10, .0265), (.27, .0310)), ((.24, .0065), (.42, .0120), (.60, .0125), (.77, .0105)), 2.5, krd=(.002, .006, .008, .006, .001)); a, e, u, o = front_tab(b); h = (a - e).length * 50; plaque(it, [(-4.4, h), (4.4, h), (4.1, -h * .1), (1.3, -h * .5), (0, -h - 2.), (-1.3, -h * .5), (-4.1, -h * .1)], (a + e) / 2, (X, o, u), .0065, bind={'Hips': 1}, both=False, name='tab'); return legs_done(it, b)

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, HIDE); lv = lambda z, o: wear.box_ring(A.level(b, f.leg, z, .016), o, 3, 2.6); t = f.top; it.grid([lv(t + .040, .0205), lv(t - .03, .0180), lv(.158, .0145)], 'metal', f.ax(), f.LG, True, .006, True, back=True, name='shin_plate', smooth=50)
    d, C = f.d1, f.cross; it.grid([C(d - .160, .0130, .050, sq=2.6, n=7), C(d - .118, .0140, .038, sq=2.6, n=7), C(d - .078, .0150, .022, sq=2.6, n=7)], 'metal', f.over, f.FT, False, .005, True, back=True, name='instep', smooth=45); f.toe(.080, ((.024, .10), (.038, .44), (.043, .80)), sq=2.6, n=7, smooth=45, tone=(.03, .03, .08, .16)); f.sole(HIDE); it.tuck('boot', ('shin_plate',), .010, .04); it.tuck('boot', ('instep', 'toe_cap'), .010, .045); return it
A.SETS['cinderbrand'] = dict(head=head, torso=torso, hands=hands, legs=leg, feet=feet)
