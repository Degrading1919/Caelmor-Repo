# Deepwrought: large worn blocks in staggered courses, one brass keystone, a plain slit helm, dark leather between (concepts/sheets/deepwrought_armor.png, revision 3).
from heavy import *
STONE = ('#232225', '#38363b', '#47444b', '#706d75'); LEATHER = ('#1c130c', '#35261a', '#4a3524', '#7a5c42'); BRASS = ('#5e4720', '#8d6d34', '#b08a45', '#e0c07c')
new = lambda b, n, slot, t: Worn(b, 'x', 'Deepwrought ' + n, slot, 'deepwrought', t)

def torso(b):
    it = new(b, 'Body Armor', 'torso', 3500); s = Body(it, b, STONE, .050, (.011, .013, .014, .015, .013), (3.2, 3.2, 3.4, 4., 4.), smooth=40, sleeve=2.8, ctop=(.012, .034)[b.k], tone=(-.32, -.34, -.34, -.28, -.08, .02, .04)); f = s.f; w0, z = s.w0, s.arm; g = .004; mid = mix(z + .004, w0 + .066, .50); lo = w0 + .066
    s.waist([(.070, .0150), (.062, .0215), (.054, .0190), (-.024, .0215), (-.032, .0250), (-.042, .0225)], [.10, -.1, 0, .10, -.05], 50, role='wrap', ramp=LEATHER, name='belt')
    for land, x1 in ((s.land, .044), (onto(it, 'breast', d=-F), -.040)):      # staggered courses, front and back
        rows = [((-.142, -.044 if land is s.land else -.004), (.044, .142)), ((-.124, x1 - g), (x1 + g, .124))]; rows[0] = rows[0] if land is s.land else ((-.142, .016 - g), (.016 + g, .142))
        for (cols, a, e, n) in ((rows[0], z + .004, mid + g, .015), (rows[1], mid - g, lo, .014)):
            for i, (p, q) in enumerate(cols): tp = .010 if a < z else 0; shard(it, [(p * f, a), (q * f, a), ((q - tp * (q > .1)) * f, e), ((p + tp * (p < -.1)) * f, e)], land, n, bind=s.sp, inset=.0065, tone=.02 + .05 * (i ^ (a < z)), name='block', smooth=26)
    ky = lambda k, d: [(-.040 * k * f, z + .008 - d), (.040 * k * f, z + .008 - d), (.028 * k * f, mid - .002 + d), (-.028 * k * f, mid - .002 + d)]; shard(it, ky(1, 0), s.land, .0190, 'accent', s.sp, inset=.005, tone=0, ramp=BRASS, name='keystone', smooth=20); shard(it, ky(.62, .013), s.land, .0060, 'accent', s.sp, off=.0180, inset=.003, tone=.12, ramp=BRASS, name='keystone', smooth=20)
    O, ww, dd, cap = cap_bind(b); superdisc(it, b.J['LeftArm'] + Vector((.018 * f, 0, .008)), (.50, 0, .87), F, .086 * f, .088 * f, ((1., -.020), (1., .012), (.92, .021), (.66, .023), (.63, .037), (.54, .043)), 4., cap, smooth=28, name='pauldron')
    s.sleeve([(.19, .0150), (.36, .0190), (.42, .0170)], 45); [tie(it, s.at, k, .034, 'wrap', s.al, s.L, .0070, .0150, ramp=LEATHER, name='coil') for k in (.475, .565, .655)]; s.done(('belt',)); neckcloth(it, b, STONE); return it

def hands(b):
    it = new(b, 'Gauntlets', 'hands', 1000); glove(it, b, LEATHER); at = fore(b, 2.6); it.grid([at(.40, .0310), at(.44, .0340), at(.90, .0190), at(.95, .0150)], 'metal', axis(b, 'LeftForeArm'), {'LeftForeArm': 1}, True, .010, True, tone=flat([.14, 0, -.14], 8), deep=(.03, .022), name='cuff', smooth=40); p, x, n, u = hand_frame(b); plaque(it, [(-2.2, 2.6), (2.2, 2.6), (2.2, -2.6), (-2.2, -2.6)], p + n * .0055, (x, n, u), .0085, bind={'LeftHand': 1}, curve=1.4, inset=.004, name='hand_plate'); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Helmet', 'head', 1500); H = Head(b, .012); br = .092; low = (.203, .212)[b.k]; R = lambda d, q, o: H.r(d, q, o, 3, 3.3); H.dome(it, [R(br, 1., .001), R(br - .006, 1., .009), R(.022, 1., .009), R(.002, .95, .004), R(-.012, .74, 0)], -.018, smooth=42, tone=[.10, .06, .02, -.02, -.12]); m = lambda p: Vector((p.x, p.y - H.cy, 0))
    it.grid([R(br - .004, 1., .002), R(br + .018, 1., .002)], 'dark', m, H.B, True, 0, False, tone=-.35, name='slit', smooth=60); it.grid([R(br + .013, 1., .001), R(br + .019, 1., .009), R(low - .012, 1., .010), R(low, 1., .004)], 'metal', m, H.B, True, .006, False, tone=flat([.12, .02, -.14], 12), name='visor', smooth=42); it.clear(lambda p, d: d == 'Head', .004, only=('visor', 'slit')); return it

def leg(b):
    it = new(b, 'Leg Armor', 'legs', 2500); legs(it, b, STONE, LEATHER, ((-.028, .0230), (.10, .0350), (.25, .0400)), ((.24, .0090), (.29, .0170), (.58, .0170), (.70, .0110)), 2.9, g=(-36, 72), hs=36, krd=(0, .002, .002, .002, 0)); a, e, u, o = front_tab(b); f = (1, .92)[b.k]; L = (a - e).length
    hb = next(p for p in it.parts if p['name'] == 'hip_band'); hb['mat'] = it.zone('wrap', LEATHER); m = 13; w = .108 * f; row = lambda k, s_: [a + (e - a) * k + X * (w * s_ * (2 * j / (m - 1) - 1)) - o * (.007 + 1.6 * (w * (2 * j / (m - 1) - 1)) ** 2 - (.0045 if j % 2 else 0)) - U * (.010 * k * (j % 2)) for j in range(m)]; it.grid([row(0, 1.), row(1.02, 1.10)], 'wrap', lambda p: Vector((p.x * .3, p.y - .1, 0)), {'Hips': 1}, False, .004, False, tone=[(.06 if j % 2 else -.12) for j in range(m - 1)], ramp=LEATHER, name='strips', smooth=20)
    plaque(it, [(-4.4 * f, L * 48), (4.4 * f, L * 48), (4.6 * f, -L * 46), (-4.6 * f, -L * 46)], (a + e) / 2 + o * .003, (X, o, u), .0110, bind={'Hips': 1}, both=False, inset=.005, name='tab', tone=.06); return legs_done(it, b)

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, LEATHER); lv = lambda z, o: wear.box_ring(A.level(b, f.leg, z, .016), o, 2, 2.8); t = f.top; it.grid([lv(t + .028, .0230), lv(.172, .0165), lv(.160, .0130)], 'metal', f.ax(), f.LG, True, .007, True, back=True, tone=flat([.03, -.12], 8), name='shin_plate', smooth=45); roll(it, lv(t + .030, .0235), .0085, f.ax(), f.LG, 'wrap', n=4, ramp=LEATHER, name='leather_roll')
    f.toe(.092, ((.020, .08), (.034, .36), (.040, .72)), sq=3., n=7, smooth=45, o=.0140, tone=(.03, .04, .05, .10, .16)); f.sole(LEATHER); it.tuck('boot', ('shin_plate',), .010, .04); it.tuck('boot', ('toe_cap',), .010, .045); return it
A.SETS['deepwrought'] = dict(head=head, torso=torso, hands=hands, legs=leg, feet=feet)
