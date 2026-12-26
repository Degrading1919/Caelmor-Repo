# Hairstyles and facial hair. Each function takes a fitting body and returns a Hair item.
# Azimuth is positive toward the character's left. 'tousled', 'low_bun' and 'short_beard' follow the green-tunic character concepts.
import math
from mathutils import Vector
from hairkit import Hair, lane

def tousled(b):
    """Collin's male concept: parted on the left, big locks thrown across to the right, flicked ends, layered nape."""
    it = Hair(b, 'x', 'Tousled', col='brown'); it.cap(vol=lambda a, t: .014 - .006 * t, groove=.003, pole=(170, 72)); L = it.lock
    # crown and back: a teardrop panel with layers falling either side to a V at the nape
    L([(180, 74, .000), (180, 42, .008), (180, 14, .008), (180, -8, .004)], .036, .014, 4, root=.5, tip=.05)
    for q in (-1, 1): L([(150 * q, 72, .000), (142 * q, 40, .007), (152 * q, 10, .009), (172 * q, -12, .005)], .032, .014, 4, root=.6); L([(118 * q, 60, .001), (114 * q, 34, .007), (124 * q, 8, .010), (142 * q, -14, .012)], .030, .014, 4, root=.6); L([(150 * q, -4, .000), (156 * q, -24, .004), (168 * q, -44, .006)], .024, .010, 3, root=.7)
    L([(180, -14, .000), (180, -30, .004), (180, -46, .004)], .024, .010, 3, root=.7)
    # left of the parting: swept back over the ear
    L([(26, 48, -.002), (50, 42, .008), (80, 34, .012), (108, 18, .012)], .028, .014, 5, root=.55); L([(44, 34, -.003), (66, 28, .006), (92, 20, .012), (118, 2, .013)], .024, .012, 4, root=.6);
    # right: the thrown fringe and stacked side locks with flicked ends
    L([(28, 44, -.002), (12, 60, .018), (-14, 54, .024), (-26, 36, .018), (-22, 22, .013)], .026, .014, 6, root=.7, tip=.05); L([(30, 54, .000), (4, 72, .018), (-36, 60, .026), (-54, 38, .030), (-60, 24, .036)], .030, .015, 6, root=.6)
    L([(60, 66, .002), (-20, 80, .016), (-70, 60, .024), (-82, 36, .026), (-80, 18, .034)], .032, .015, 6, root=.5); L([(-60, 34, .000), (-84, 26, .012), (-104, 10, .018), (-112, -8, .026)], .026, .013, 4); L([(-98, 40, .001), (-116, 20, .010), (-128, -2, .014), (-134, -20, .022)], .026, .013, 4);
    for a, e, x, z in ((-30, 72, -.045, .030), (-66, 58, -.050, .024)): p = it.on(a, e, .016); L([p + Vector((.03, 0, -.004)), p + Vector((0, 0, .006)), p + Vector((x * .55, -.004, z * .55)), p + Vector((x * .75, -.006, z * 1.25))], .015, .009, 4, free=True, tip=.05, root=.8)
    return it

def low_bun(b):
    """Collin's female concept: deep side part, one long wave over the right cheek, everything else gathered into a low bun."""
    it = Hair(b, 'x', 'Low Bun', 3500, col='red'); it.cap(vol=lambda a, t: .014 - .005 * t, groove=.003, pole=(180, -6)); L = it.lock; c = it.at((180, -30), .030)
    for a0, e0, a1, e1, a2, e2, w in ((178, 80, 180, 50, 180, 14, .030), (120, 74, 150, 44, 170, 10, .030), (-120, 74, -150, 44, -170, 10, .030), (74, 58, 116, 34, 158, 0, .028), (-74, 58, -116, 34, -158, 0, .028)): L([(a0, e0, .000), (a1, e1, .010), ((a1 + a2) / 2, (e1 + e2) / 2, .010), (a2, e2, .003)], w, .013, 4, root=.7, tip=.35)
    for q in (-1, 1): L([(52 * q, 34, -.003), (84 * q, 26, .010), (120 * q, 6, .012), (156 * q, -16, .006)], .027, .013, 5, root=.6, tip=.35); L([(106 * q, 8, -.002), (124 * q, -8, .006), (146 * q, -24, .006), (162 * q, -30, .004)], .020, .010, 3, root=.6, tip=.4)
    L([(20, 46, -.002), (46, 50, .012), (84, 44, .014), (124, 24, .008)], .028, .014, 5, root=.6, tip=.3)
    L([(18, 44, -.002), (4, 62, .013), (-40, 66, .013), (-90, 44, .013), (-134, 18, .010)], .032, .015, 6, root=.6, tip=.3)
    p = lambda a, e, o: it.on(a, e, o)
    q = p(-66, 0, .030); L([p(20, 42, -.002), p(8, 56, .016), p(-26, 48, .022), p(-52, 24, .024), q, q + Vector((.012, -.004, -.050)), q + Vector((.004, -.010, -.085)), q + Vector((-.004, -.006, -.105))], .024, .012, 10, free=True, root=.7, tip=.04, peak=.35)
    for a in (74, -74): L([(a, 8, -.002), (a, -6, .003), (a * .98, -22, .004)], .009, .005, 2, tip=.2)
    it.ball(c, .052, 12, 5, .80, .13, axis=(0, .55, .85)); return it

def short_beard(b):
    """Collin's male concept: a full, close beard joined to the moustache, clear under the lip."""
    return beard(b, 'Short Beard', drop=.006)

def beard(b, name, drop=.005, col='dark'):
    it = Hair(b, 'x', name, 1500, col=col, slot='beard'); at = lambda a, e, o: it.at((a, e), o); mz = {'male': -30, 'female': -28}[b.g]
    # jaw mass: columns from the left sideburn round the chin to the right
    top = lane([(0, mz - 13), (13, mz - 9), (24, mz + 1), (36, mz - 1), (52, mz - 3), (66, mz + 9), (78, mz + 26)]); low = lane([(0, -64), (20, -62), (40, -56), (60, -50), (78, -42)]); A = [-78, -66, -52, -38, -25, -13, 0, 13, 25, 38, 52, 66, 78]; R, T = [], []
    for k, (t, o) in enumerate(((0, -.002), (.12, .0045), (.5, drop + .002), (.86, drop + .002), (1., -.003))): R.append([at(a, top(a) + (low(a) - top(a)) * t, o - (.002 if i % 2 else 0)) for i, a in enumerate(A)]); T += [(-.10 if i % 2 else .02) - (.12 if k in (0, 4) else 0) for i in range(len(A))]
    g = it.grid(R, 'metal', lambda q: q - it.C, {'Head': 1}, both=False, ramp=it.col, vtone=T, smooth=70, name='jaw')
    def under(v, d): w = v - it.C; az = math.degrees(math.atan2(w.x, -w.y)); e = math.degrees(math.asin(max(-1, min(1, w.z / w.length)))); return d == 'Head' and abs(az) < 76 and low(az) + 4 < e < top(az) - 3
    it.clear(under, .0025, 14, ('jaw',))
    for q in (-1, 1): it.vol = lambda a, t: 0; it.lock([it.at((1.5 * q, mz + 6), .001), it.at((11 * q, mz + 6), .003), it.at((22 * q, mz + 1), .004), it.at((27 * q, mz - 10), .003)], .0085, .0055, 4, root=.7, tip=.5, free=True, name='moustache')
    return g and it

HAIR = {'male': dict(tousled=tousled, short_beard=short_beard), 'female': dict(low_bun=low_bun)}
