# Hollowglass: plain black plate with one fractured pane of thick red glass over the chest and left shoulder, held by hammered clips (concepts/sheets/hollowglass_armor.png, revision 4).
from heavy import *
SOOT = ('#19161a', '#282429', '#343036', '#5a545c'); CORD = ('#5b5850', '#8f8b80', '#b6b2a6', '#dad7cd'); GLASS = ('#3d0b12', '#661320', '#8e1c29', '#9c4446')
new = lambda b, n, slot, t: Worn(b, 'x', 'Hollowglass ' + n, slot, 'hollowglass', t)
G = dict(role='accent', ramp=GLASS, smooth=14)

def torso(b):
    it = new(b, 'Body Armor', 'torso', 3500); s = Body(it, b, SOOT, .050, (.013, .016, .018, .018, .014), (2.8, 2.8, 3., 3.8, 4.), smooth=55, sleeve=2.4, ctop=(.012, .034)[b.k]); f = s.f; w0, z = s.w0, s.arm; s.waist([(.066, .0165), (.020, .0185), (.016, .0225), (-.040, .0245)], [.04, -.2, .06], 50); roll(it, s.W(w0 + .010, .0225), .0085, ax0, s.sp, 'wrap', False, name='cord', ramp=CORD)
    O, ww, dd, cap = round_cap(it, b, ((-.84, .044, .002, .90), (-.30, .056, -.026, 1.0), (.36, .052, -.044, 1.04), (.86, .028, -.060, 1.0), (1.06, -.014, -.074, .88)), smooth=60); s.sleeve([(.19, .0135), (.40, .0180), (.60, .0170)], 60); s.done()
    # the pane: a rough dark bed, four shards with open cracks between them, clips over the rim
    land = onto(it, 'breast', 'yoke'); k = (1.30, 1.06)[b.k]; e = 1.17 * f; pt = lambda L: [(x * e, z + .012 + y * k) for x, y in L]; shard(it, pt([(-.132, .000), (-.060, .006), (.040, .002), (.138, .022), (.130, -.060), (.106, -.116), (.080, -.148), (.040, -.172), (-.034, -.164), (-.096, -.118), (-.128, -.066)]), land, .0055, bind=s.sp, tone=-.18, edge=.05, name='pane_bed', smooth=30)
    for L, h, t in (([(-.122, -.012), (-.012, -.006), (-.030, -.066), (-.090, -.100), (-.118, -.062)], .0165, .04), ([(-.002, -.007), (.070, -.010), (.050, -.062), (.006, -.080), (-.020, -.064)], .0195, .12), ([(.080, -.005), (.130, .010), (.118, -.056), (.100, -.108), (.080, -.118), (.060, -.066)], .0170, .0), ([(-.024, -.075), (.004, -.091), (.052, -.073), (.072, -.122), (.040, -.158), (-.030, -.152), (-.084, -.108)], .0180, .08)): shard(it, pt(L), land, h, bind=s.sp, inset=.0075, tone=t, name='pane', **G)
    for x, y, a in ((-.126, -.030, 0), (-.050, .000, 90), (.088, .000, 90), (-.070, -.138, 50), (.010, -.166, 90), (.100, -.112, 140)):
        a = math.radians(a); d = Vector((math.cos(a), math.sin(a))); q = Vector((-d.y, d.x)); c = Vector((x * e, z + .012 + y * k)); shard(it, [c + d * .013 + q * .0055, c - d * .013 + q * .0065, c - d * .013 - q * .0055, c + d * .013 - q * .0065], land, .0230, bind=s.sp, inset=.003, tone=.14, name='clip', smooth=20)
    # shoulder glass, left side only
    SG = Vector((-.012, 0, -.024))
    B = cap(O + Vector((ww * .3, 0, .05))); plate = lambda pts, c, n, u, th=.019, t=.05, nm='shoulder_glass': plaque(it, [(a * f * 1.28, d * f * 1.28) for a, d in pts], O + SG + Vector(c) * f, (Vector(u).cross(Vector(n)), n, Vector(u)), th, 'accent', B, False, inset=.006, tone=t, name=nm, ramp=GLASS, smooth=14)
    plate([(-4.6, -4.4), (-5.0, 1.8), (-1.2, 6.6), (3.8, 3.4), (4.4, -4.8)], (.034, -.030, .074), (.34, -.90, .28), (0, .28, .96), t=.10); plate([(-4.2, -4.6), (-3.6, 2.6), (.6, 5.0), (4.6, 1.4), (3.8, -5.0)], (.030, .040, .070), (.30, .92, .26), (0, -.26, .96), t=.0)
    plate([(-5.4, 3.4), (4.6, 4.2), (5.4, -.6), (2.2, -5.6), (-3.4, -4.4)], (.078, -.006, -.002), (.88, -.12, .46), (-.46, 0, .88), t=.06); plate([(-3.2, 3.6), (3.4, 3.0), (2.6, -3.4), (-.6, -5.2)], (.050, .072, -.010), (.34, .92, .1), (0, 0, 1), .014, -.02)
    for c, n, u in (((.036, -.058, .036), (.40, -.88, .25), (0, 0, 1)), ((.034, .064, .032), (.36, .90, .22), (0, 0, 1)), ((.088, -.050, .008), (.80, -.50, .33), (-.3, 0, .95))): plaque(it, [(-.8, 1.9), (.8, 1.7), (.7, -1.9), (-.7, -1.7)], O + SG + Vector(c) * f, (Vector(u).cross(Vector(n)), n, u), .0150, bind=B, both=False, inset=.003, tone=.14, name='clip')
    neckcloth(it, b, SOOT); return it

def hands(b):
    it = new(b, 'Gauntlets', 'hands', 1000); glove(it, b, SOOT); at = fore(b, 2.4); it.grid([at(.40, .0265), at(.64, .0200), at(.97, .0155)], 'metal', axis(b, 'LeftForeArm'), {'LeftForeArm': 1}, True, .006, True, deep=(.03, .02), name='cuff', smooth=60); p, x, n, u = hand_frame(b); plaque(it, [(-2.5, 2.7), (2.5, 2.7), (2.3, -2.8), (-2.3, -2.8)], p + n * .0055, (x, n, u), .0050, bind={'LeftHand': 1}, curve=1.6, name='hand_plate'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Helmet', 'head', 1500); H = Head(b, .010); br = .078; low = (.200, .212)[b.k]; H.dome(it, [H.r(d, q, 0, 3, 2.3) for d, q in ((br + .010, 1.), (.042, .985), (.006, .84), (-.014, .52))], -.021, smooth=60); H.guard(it, [lambda o, d=d, q=q: H.r(d, q, .003 + o, 3, 2.4, (118, 422)) for d, q in ((br + .002, 1.), (.145, 1.), (low, 1.05))], smooth=55); visor(it, H, b, br, (.198, .214)[b.k], (.003, .003))
    x, y, t = H.rx, H.cy, H.top; n = Vector((.56, -.72, .40)).normalized(); u = (U - n * n.z).normalized(); C = Vector((x * .56, y - H.ry * .72, t - .030)); r = u.cross(n); plaque(it, [(-4.6, 2.0), (-1.6, 3.4), (3.0, 3.0), (5.0, -.6), (4.4, -3.4), (-4.0, -3.2)], C + n * .001, (r, n, u), .0130, 'accent', H.B, False, inset=.006, curve=3.2, tone=.06, name='temple_glass', ramp=GLASS, smooth=14)
    fin(it, [C + n * .004 + u * .026, C + n * .034 + u * .040, C + n * .016 + u * .058, C - n * .020 + u * .058], r, lambda q: .0075 - .002 * q, lambda q: .0045, H.B, False, 6, name='clip', tone=.14, smooth=40); plaque(it, [(-.7, 1.5), (.7, 1.5), (.7, -1.5), (-.7, -1.5)], C - r * .042 - n * .008, (r, n, u), .020, bind=H.B, both=False, inset=.003, tone=.14, name='clip'); return it

def leg(b):
    it = new(b, 'Leg Armor', 'legs', 2500); legs(it, b, SOOT, CORD, ((-.028, .0195), (.10, .0270), (.29, .0330)), ((.22, .0065), (.42, .0120), (.62, .0125), (.77, .0105)), 2.5, g=(-34, 100), hs=60, krd=(0, .002, .003, .002, 0)); a, e, u, o = front_tab(b); h = (a - e).length * 50; w = 6.0 * (1, .92)[b.k]; plaque(it, [(-w, h), (w, h), (w * .96, -h * .8), (0, -h - .8), (-w * .96, -h * .8)], (a + e) / 2 + o * .003, (X, o, u), .0060, bind={'Hips': 1}, both=False, curve=.5, name='tab', tone=.04); return legs_done(it, b)

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, SOOT); S = f.shin(2.4); t = f.top; it.grid([S(t + .042, .0190), S(t - .03, .0170), S(.140, .0145)], 'metal', f.ax(), f.LG, False, .006, True, back=True, name='shin_plate', smooth=60); d, C = f.d1, f.cross; f.toe(.128, ((.022, .10), (.036, .42), (.043, .78)), sq=2.6, n=7, smooth=50, o=.0130, tone=(.02, .03, .04, .10, .16)); f.sole(SOOT); it.tuck('boot', ('shin_plate',), .010, .04); it.tuck('boot', ('toe_cap',), .010, .045); return it
A.SETS['hollowglass'] = dict(head=head, torso=torso, hands=hands, legs=leg, feet=feet)
