# Mirewrought: low, broad and heavy. Terraced shoulders with rust in the seams and one stepped belt; the rest is plain (concepts/sheets/mirewrought_armor.png, revision 2).
from heavy import *
BOG = ('#15171a', '#2a2e33', '#40464d', '#6b737b'); PEAT = ('#1c130d', '#3a281c', '#533b2a', '#7f624a'); MUD = ('#4a3f35', '#6d5f51', '#8d7a68', '#b8a793'); RUST = ('#5a2a16', '#8c4425', '#b85c34', '#dd8a5c')
new = lambda b, n, slot, t: Worn(b, 'x', 'Mirewrought ' + n, slot, 'mirewrought', t)

def torso(b):
    it = new(b, 'Body Armor', 'torso', 3500); s = Body(it, b, BOG, .050, (.018, .020, .021, .020, .015), (3.3, 3.3, 3.6, 4.2, 4.2), smooth=45, sleeve=2.8, wide=.006 * b.k); f = s.f; w0 = s.w0; s.waist([(.070, .0205), (.036, .0215), (.034, .0285), (-.004, .0295), (-.006, .0365), (-.050, .0385)], [.0, .14, .02, .14, .03], 30)
    y = min(p.y for p in s.W(w0 + .010, .0290)); c = Vector((0, y + .001, w0 + .012)); lathe(it, c, F, [(.0400, 0), (.0390, .0085), (.0320, .0095)], 10, 'metal', s.sp, False, tone=[.05, .16], smooth=30, sy=.90, up=U, name='stone_band'); lathe(it, c + F * .006, F, [(.0325, 0), (.0240, .0100), (0, .0135)], 10, 'accent', s.sp, False, tone=[0, .12], smooth=60, sy=.90, up=U, ramp=MUD, name='mudstone')
    O, ww, dd, cap = cap_bind(b); superdisc(it, b.J['LeftArm'] + Vector((.022 * f, 0, .004)), (.50, 0, .87), F, .102 * f, .104 * f, ((1., -.022), (.98, .016), (.80, .019), (.78, .041), (.58, .044), (.55, .062)), 3.2, cap, seams=(2, 4), rust=RUST, name='pauldron')
    s.sleeve([(.215, .0140), (.40, .0195), (.62, .0235)], 40); return s.done()

def hands(b):
    it = new(b, 'Gauntlets', 'hands', 1000); glove(it, b, PEAT); at = fore(b, 2.9); it.grid([at(.40, .0205), at(.68, .0205), at(.97, .0275)], 'metal', axis(b, 'LeftForeArm'), {'LeftForeArm': 1}, True, .008, True, deep=(.03, .022), name='cuff', smooth=45); p, x, n, u = hand_frame(b); plaque(it, [(-2.4, 2.6), (2.4, 2.6), (3.0, -2.6), (-3.0, -2.6)], p + n * .0055, (x, n, u), .0070, bind={'LeftHand': 1}, curve=1.4, inset=.003, name='hand_plate'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Helmet', 'head', 1500); H = Head(b, .010); br = .076; low = (.182, .198)[b.k]; H.dome(it, [H.r(d, q, o, 3, 2.7) for d, q, o in ((br, 1., .018), (br - .022, 1., .015), (.022, .99, .004), (.000, .87, 0), (-.013, .58, 0))], -.017, smooth=40); lo = H.r(br, 1., .018, 3, 2.7); it.grid([lo, H.r(br, 1., .002, 3, 2.7)], 'metal', lambda p: Vector((0, 0, -1)), H.B, True, 0, False, tone=-.35, name='brim', smooth=40)
    H.guard(it, [lambda o, d=d, q=q: H.r(d, 1., q + o, 3, 2.7, (124, 416)) for d, q in ((br - .004, .006), (.140, .012), (low, .026))], lip=.008, smooth=45, thin=.008); return it

def leg(b):
    it = new(b, 'Leg Armor', 'legs', 2500); legs(it, b, BOG, PEAT, ((-.028, .0205), (.10, .0300), (.35, .0430)), ((.26, .0065), (.44, .0120), (.62, .0130), (.77, .0115)), 2.9, g=(-26, 102), hs=45, krd=(0, .002, .004, .004, .003)); a, e, u, o = front_tab(b); L = (a - e).length; m = (a + e) / 2; f = (1, .92)[b.k]
    for i, w in ((1, 6.4), (0, 5.4)): plaque(it, [(-w * f, L * 27), (w * f, L * 27), ((w + .8) * f, -L * 27), (-(w + .8) * f, -L * 27)], m + u * L * (.25 - .52 * i) + o * (.006 * (1 - i)), (X, o, u), .0070, bind={'Hips': 1}, both=False, curve=.4, inset=.003, name='tab', tone=.04 + .05 * i)
    return legs_done(it, b)

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, PEAT); S = f.shin(2.9); t = f.top; it.grid([S(t + .040, .0170), S(.245, .0175), S(.150, .0215)], 'metal', f.ax(), f.LG, False, .007, True, back=True, name='shin_plate', smooth=45); a = (176, 364); it.grid([S(t + .012, .0150, a), S(.262, .0165, a), S(.170, .0140, a)], 'wrap', f.ax(), f.LG, False, .004, True, back=True, ramp=PEAT, tone=.05, name='boot_back', smooth=60); d, C = f.d1, f.cross; it.grid([C(d - .160, .0140, .050, sq=3., n=7), C(d - .118, .0155, .038, sq=3., n=7), C(d - .078, .0165, .022, sq=3., n=7)], 'metal', f.over, f.FT, False, .006, True, back=True, name='instep', smooth=45)
    f.toe(.080, ((.020, .08), (.034, .36), (.039, .74)), sq=3.2, n=7, smooth=45, o=.0130, tone=(.03, .03, .08, .16)); f.sole(PEAT); it.tuck('boot', ('shin_plate', 'boot_back'), .010, .04); it.tuck('boot', ('instep', 'toe_cap'), .010, .045); return it
A.SETS['mirewrought'] = dict(head=head, torso=torso, hands=hands, legs=leg, feet=feet)
