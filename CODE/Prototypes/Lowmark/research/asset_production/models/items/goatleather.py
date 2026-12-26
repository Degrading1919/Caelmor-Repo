# Goat Leather: padded coat with a full fleece collar, horn toggles and fleece edges (concepts/sheets/goatleather_armor.png, revision 2). The quilting lines are left to the texture.
import armour as A
from heavy import neckcloth
from plates import *
from wear import Worn, shirt, trousers
GOAT = ('#4f3a21', '#8d6b40', '#b8935f', '#dfc08e'); FLEECE = ('#8f8670', '#c9bfa6', '#ece2cc', '#fffaf0'); BELT = ('#1d130c', '#35220f', '#4f3521', '#80603f'); NIGHT = ('#17181a', '#2b2d30', '#3d3f43', '#65686e'); HORN = ('#8a805f', '#bdb28f', '#e6dcc2', '#fffbe9'); IRON = ('#33363a', '#5b6066', '#7f858b', '#b4babf')
CL = dict(ramp=GOAT, smooth=75); FL = dict(role='accent', ramp=FLEECE)
new = lambda b, n, slot, t: Worn(b, 'x', 'Goat Leather ' + n, slot, 'iron', t, metal=GOAT, wrap=GOAT, accent=FLEECE, dark=BELT)
fl = lambda it, R, r, ax, bind, both=True, n=5, name='fleece': roll(it, R, r, ax, bind, 'accent', both, n=n, name=name, ramp=FLEECE)

def torso(b):
    it = new(b, 'Coat', 'torso', 3500); shirt(it, ramp=NIGHT, hem=.028, collar=.012); J = b.J; w0, hi = b.cut['waist'], J['LeftArm'].z + .022; sp = b.spine(); S = trunk(b); Z = [mix(w0 + .070, hi, k) for k in (0, .33, .68, 1.)]; ax = lambda p: Vector((p.x, p.y - .03, 0)); up = lambda p: Vector((p.x, p.y - .03, max(0, (p.z - hi + .01) * 2.2))); q = [S(z) for z in Z]; sb = skirt_bind(b, w0, .03, .10, .75)
    W = waist_ring(b, [w0 + z for z in (.030, .010, -.01, -.03, -.06, -.09, -.125, -.150)], 2.8); R = [W(w0 - .150, .0390), W(w0 - .078, .0315), W(w0 - .030, .0200), W(w0 + .002, .0165), W(w0 + .032, .0205)] + [ring(s, o, 3, g) for s, o, g in zip(q, (.0245, .0235, .0215, .0165), (2.7, 2.8, 3.3, 3.8))] + yoke_rings(b, hi, q[-1], .012); R[-3] = [p.lerp(r, .5) for p, r in zip(R[-3], R[-4])]
    it.grid(R, 'wrap', up, sb, True, .006, False, sides='b', tone=[t for t in (.02, -.02, -.10, -.10, -.03, 0, .03, .04, .04, .05, .05) for _ in R[0]], name='breast', **CL); fl(it, W(w0 - .153, .0390), .0095, ax, sb, False, name='hem')
    it.grid([W(w0 + .022, .0190), W(w0 + .018, .0275), W(w0 - .020, .0310), W(w0 - .024, .0200)], 'wrap', ax, sp, True, 0, False, ramp=BELT, tone=[t for t in (.2, 0, -.2) for _ in R[0]], name='belt', smooth=50); y = min(p.y for p in W(w0 - .001, .0290)); it.block((0, y - .002, w0 - .001), (.021, .006, .020), None, 'metal', .25, sp, False, ramp=IRON, name='buckle')
    land = onto(it, 'breast')      # three horn toggles down the front
    for i in (.20, .46, .72): z = mix(w0 + .040, hi, i); c = land(0, z); it.block(c + F * .0010, (.033, .0040, .0042), None, 'wrap', .1, sp, False, ramp=BELT, name='loop'); it.block(c + F * .0060, (.024, .0065, .0068), None, 'accent', .5, sp, False, ramp=HORN, name='toggle')
    h, t = J['LeftArm'], b.E['LeftArm']; d = (t - h).normalized(); at = lambda k, o: wear.box_ring(b.sect(('LeftArm',), h.lerp(t, k), d, .02), o, 3, 2.4); f = (1, .9)[b.k]; it.grid([at(.10, .0165), at(.38, .0225 * f), at(.60, .0270 * f), at(.80, .0290 * f)], 'wrap', axis(b, 'LeftArm'), {'LeftArm': 1}, True, .007, True, back=True, tone=[t for t in (.02, 0, -.03) for _ in R[0]], name='arm_band', **CL)
    dress(it, b, w0, low=(), top=dict(role='wrap', ramp=GOAT, arm=.10, low=.062, lift=.005)); nk, neck = (.072, .062)[b.k], b.cut['neck']; ny = J['Neck'].y - .010      # the full fleece collar, two soft rolls
    for k, z, r, dz in ((1.42, -.040, .0230, .020), (1.16, -.004, .0190, .010)): roll(it, [Vector((nk * k * math.cos(a), ny - nk * k * math.sin(a), neck + z - dz * max(0, math.sin(a)))) for a in [i * TAU / 14 for i in range(14)]], r, lambda p: Vector((p.x, p.y - ny, .02)), {'Spine2': 1}, 'accent', False, n=6, name='collar', ramp=FLEECE)
    neckcloth(it, b, NIGHT); return it

def hands(b):
    it = new(b, 'Bracers', 'hands', 1000); glove(it, b, BELT); at = fore(b, 2.4); L = {'LeftForeArm': 1}; al = axis(b, 'LeftForeArm'); it.grid([at(.40, .0215), at(.66, .0185), at(.96, .0145)], 'wrap', al, L, True, .006, True, deep=(.03, .02), name='cuff', **CL); fl(it, at(.40, .0225), .0095, al, L); it.clear(A.covers(b, 'hands'), .002, only=('glove',)); return it

def head(b):
    it = new(b, 'Cap', 'head', 1500); H = Head(b, .010); br = .066; low = (.172, .180)[b.k]; H.dome(it, [H.r(d, q, .004, 3, 2.4) for d, q in ((br, 1.02), (.036, 1.05), (.004, .90), (-.014, .56))], -.022, 'wrap', tone=[.10, .06, .02, -.02], **CL)
    H.guard(it, [lambda o, d=d, q=q: H.r(d, q, .004 + o, 3, 2.5, (133, 407)) for d, q in ((br - .008, 1.), (.120, 1.01), (low, 1.02))], 'wrap', name='flap', ramp=GOAT, smooth=70); roll(it, H.r(br, 1., .0060, 4, 2.4), .0125, H.ax, H.B, 'accent', False, n=6, name='brow', ramp=FLEECE); return it

def legs(b):
    it = new(b, 'Leggings', 'legs', 2500); trousers(it, low=-.004, ramp=NIGHT); hip_band(it, b, 'wrap', 2.8, .0125, -.1, ramp=BELT); T = thigh(b, 2.5); a = (-8, 200); it.grid([T(k, o, a) for k, o in ((.02, .0120), (.32, .0165), (.56, .0165), (.82, .0140))], 'wrap', axis(b, 'LeftUpLeg'), {'LeftUpLeg': 1}, False, .008, True, back=True, name='thigh_slab', **CL); [back_strap(it, b, k, BELT, .05) for k in (.30, .56)]
    it.clear(A.covers(b, 'legs'), only=('trousers',)); it.tuck('trousers', ('hip_band',), .009); under_hip(it, 'thigh_slab', .007); return it

def feet(b):
    it = new(b, 'Boots', 'feet', 1200); f = Foot(it, b, BELT); S = lambda z, o: wear.box_ring(A.level(b, f.leg, z, .016), o, 3, 2.4); t = f.top; ax = f.ax(); it.grid([S(t + .012, .0215), S(t - .050, .0195), S(.165, .0170)], 'wrap', ax, f.LG, True, .006, True, back=True, deep=(.02, .012), tone=[.03] * 12 + [-.02] * 12, name='fold', **CL); fl(it, S(t + .012, .0225), .0105, ax, f.LG)
    f.toe(.112, ((.024, .10), (.040, .42), (.046, .80)), 'wrap', .0125, sq=2.4, n=7, smooth=70, tone=(.02, .02, .05, .10, .15), ramp=GOAT); f.sole(BELT); it.tuck('boot', ('fold',), .012, .045); it.tuck('boot', ('toe_cap',), .012, .055); return it
A.SETS['goatleather'] = dict(head=head, torso=torso, hands=hands, legs=legs, feet=feet)
