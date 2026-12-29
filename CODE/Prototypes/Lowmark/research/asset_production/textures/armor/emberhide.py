"""Art file for Ember-hardened hide: boiled leather plates, curled by heat and pinned on with iron. One flat tone per facet under a dark lacquer; the last centimeter of each curled edge is burnt and holds a dull ember orange that fades inward. Left is the wearer's."""
from softs import *; import kit
PLATE = ('#160a06', '#3b1e13', '#6e412c', '#a06d50', '#d6aa8c'); EDGE = ('#1a0a05', '#4d2614', '#8a532f', '#b98152', '#e2b98a'); CAPE = ('#0c0a0b', '#1f1a1b', '#352e2f', '#584f4f', '#8b8180'); OLIVE = ('#0d0d08', '#232217', '#424031', '#69674f', '#a19e81'); DARK = ('#0e0806', '#241712', '#3f2c25', '#675046', '#9c857a'); CLOTH = ('#0d0908', '#221815', '#3d2e29', '#62504a', '#958178'); IRON = ('#111112', '#2f2f31', '#59595b', '#8d8d8e', '#cbcac7'); SOLE = ('#0c0806', '#211712', '#3d2d25', '#655045', '#97806f')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open boiled hide', '#6e412c')
WOMAN = dict(torso=lambda i: 2 if i == 31 else i - (i > 31))      # her left sleeve is a part of its own; his belongs to the shirt
HIDE_IDS = dict(torso=[4, 5, 11, 12], legs=[5, 6, 9, 10, 13, 14, 22, 23], hands=[4, 5, 6, 7, 16, 17, 18, 19], feet=[10, 11, 20, 21], head=[0])


def boiled(p, base=0., grad=.12, r=.46):
    """Leather boiled hard and lacquered: a flat tone per facet, fine crackle in the lacquer, a crisp arris."""
    face = np.round(p.N / .20); h = np.sin(face @ np.array([12.99, 78.23, 37.72])) * 43758.5; h = h - np.floor(h); big = p.brush(.05, .07, 4); d1, b, _, _ = cells(P3(p.u / .016, p.v / .012, p.k), 81); crack = step(.055, .0, b) * step(0., .7, noise(P3(p.u / .05, p.v / .05, p.k), 82)); v = .52 + base + grad * (.45 - p.t) + .09 * p.N[:, 2] + .075 * (h - .5) + .028 * big + .010 * noise(p.P / .003, 83) - .055 * crack
    v += p.fade * .15 * gauss(p.d, .0020) - .12 * gauss(p.dc, .0024); return v - shade(p, .36, .26), PLATE, np.maximum(full(p, r) + .06 * big + .12 * crack, r + .16 * step(.1, .8, p.N[:, 2])), full(p, 0)
def ember(low=.35, amt=1.):
    """Burnt band, then dull orange in the last centimeter, strongest on lower edges and corners."""
    def f(s, p, c):
        n = noise(P3(p.along * .5, p.along * 0, p.k), 84) + .5 * noise(p.P / .008, 85); k = p.fade * (.22 + .78 * step(low, .85, p.t)) * amt; w = .0085 + .0022 * n; burn = k * step(w * 2.9, w * 1.1, p.d); glow = k * step(w, w * .15, p.d)
        return [(burn * .75, (c[0] - .17, c[1], c[2] + .12, c[3]), []), (glow * .9, (.40 + .20 * step(.006, .0, p.d) + .4 * (c[0] - .5), EDGE, full(p, .74), full(p, 0)), [])]
    return f
P = lambda b=0., **k: lambda p: boiled(p, b, **k); D = lambda b=0., **k: lambda p: hide(p, DARK, b, **{**dict(crease=.8, r=.66), **k}); ST = lambda b=.0: lambda p: hide(p, PLATE, b, crease=.5, r=.58); O = lambda p: cloth(p, OLIVE, .01, folds=.7, across=.09); C = lambda p: cloth(p, CLOTH, .02, folds=.6, across=.10); M = lambda p: metal(p, IRON, .02, .54, .7); K_ = lambda b=0.: lambda p: hide(p, CAPE, b, crease=.8, rub=.5, r=.70)
def draped(f, amt=.10):
    """Broad gathered folds running toward the pin on the left collarbone."""
    def g(p):
        v, pal, r, m = f(p); q = p.P - np.array([.08, -.12, 1.40]); a = np.arctan2(q[:, 2], q[:, 0] + .35 * q[:, 1]); d = np.linalg.norm(q, axis=1); w = noise(p.P / .12, 86); amt_ = amt * step(.10, -.02, p.P[:, 1]) * (np.abs(p.N[:, 1]) + .4).clip(0, 1); return v + amt_ * np.sin(a * 11 + 2.2 * w) * step(.03, .12, d) * step(.55, .15, d) * (.5 + .5 * step(-.5, .5, noise(p.P / .10, 87))), pal, r, m
    return g
def belt(s, p, c):
    from steel import holes; return holes(p, c)
dirt = lambda s, p, c: mud(p, c)

TORSO = {'upper': [('glow', .8, 50, (.2, .35)), ('cut', .8, 1.4, (-.5, .35), (-.28, .5)), ('light', .8, 13, (.35, .55), (.5, .65))], 'lower': [('glow', .6, 45, (0, .4)), ('cut', .7, 1.3, (.2, .5), (.42, .62)), ('light', .7, 11, (-.4, .4), (-.3, .55))], 'upper_b': [('glow', .7, 50, (0, .35)), ('light', .8, 14, (-.4, .4), (-.3, .6)), ('light', .8, 14, (.4, .4), (.3, .6))], 'lower_b': [('cut', .7, 1.3, (-.3, .45), (0, .55))], 'cape': [('glow', .6, 60, (.5, .45)), ('glow', .6, 60, (-.5, .45))]}
LEGS = {'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('light', .5, 4, (-.7, .3), (-.5, .35)), ('dark', .8, 6, (.12, .15), (.12, .85)), ('dark', .8, 6, (-.12, .15), (-.12, .85))], 'row3_l': [('light', .7, 11, (-.2, .6), (0, .7)), ('cut', .8, 1.5, (.2, .55), (.42, .72))], 'row3_r': [('cut', .8, 1.5, (-.3, .55), (-.05, .75)), ('light', .7, 11, (.2, .6), (.35, .7))], 'row2': [('light', .6, 10, (-.2, .7), (.1, .75))], 'row1': [('light', .6, 9, (-.2, .6), (.2, .65))], 'cloth': [('dusk', .6, 50, (0, .97))], 'knee_l': [('light', .9, 7, (-.2, .4), (.2, .4)), ('cut', .8, 1.3, (.1, .5), (.35, .65))], 'knee_r': [('light', .9, 7, (-.2, .4), (.2, .4)), ('dent', .8, 9, (-.2, .55))]}
HANDS = {'wedge': [('light', .7, 7, (-.2, .3), (.1, .4)), ('cut', .7, 1.3, (-.1, .55), (.2, .7))], 'elbow': [('light', .9, 7, (-.2, .3), (.2, .35))], 'back': [('light', .7, 5, (-.3, .5), (.3, .5))]}
FEET = {'shin_l': [('glow', .6, 30, (0, .3)), ('cut', .8, 1.4, (-.2, .45), (.15, .58))], 'shin_r': [('glow', .6, 30, (0, .3)), ('light', .8, 10, (.1, .5), (.25, .65))], 'toe': [('light', .9, 10, (-.2, .42), (.2, .45)), ('cut', .6, 1.3, (.2, .6), (.4, .7))], 'vamp': [('light', .5, 8, (-.3, .5), (.3, .5))], 'ankle': [('light', .7, 6, (-.2, .4), (.2, .4))]}
HEAD = {'hood': [('glow', .7, 45, (.2, .3)), ('light', .5, 10, (-.45, .45), (-.36, .6))]}


def plates(s):
    two = lambda a: (a, a + 1); E = ember()
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([32], [33])})
        yield from kit.rows(s, L, TORSO, [('shirt', [0, 1, 2], 'body', 'R', O), ('vest', 3, 'body', 'F', D()), ('vest', 10, 'body', 'B', D()), ('gore', two(34), 'body', 'S', O), ('lower', 4, 'body', 'F', P(-.01), E), ('upper', 5, 'body', 'F', P(.02), E), ('lower_b', 11, 'body', 'B', P(-.01), E), ('upper_b', 12, 'body', 'B', P(.02), E), *(('strap', two(i), 'body', 'S', ST(-.02)) for i in (17, 21)), *(('pin', i, 'body', 'N', M) for i in (6, 7, 8, 9, 13, 14, 15, 16, 19, 20, 23, 24)), ('neck', 25, 'body', 'R', O), ('cape', 26, 'body', 'R', draped(K_(-.01), .06), ember(.6)), ('cape', 27, 'body', 'R', draped(K_(.02)), ember(.6)), ('cowl', 28, 'body', 'R', draped(K_(.02), .07)), ('clasp', 29, 'body', 'F', M), ('clasp', 30, 'body', 'F', P(.05)), ('sleeve', 31, 'body', 'N', O), ('under', two(32), 'arm', 'S', C)])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([1, 20], [2, 21])}); yield from under(s, L, C, trousers=0)
        yield from kit.rows(s, L, LEGS, [('leg', two(1), 'leg', 'R', C), ('cloth', 3, 'body', 'B', O), ('cloth', 4, 'body', 'F', O), ('row3', two(5), 'body', 'S', P(-.01), E), ('row2', two(9), 'body', 'S', P(.01), E), ('row1', two(13), 'body', 'S', P(.03), E), *(('pin', two(i), 'body', 'N', M) for i in (7, 11, 15)), ('belt', 17, 'body', 'R', lambda p: leather(p, PLATE), belt), ('buckle', 18, 'body', 'F', M), ('tongue', 19, 'body', 'F', M), ('breeches', two(20), 'leg', 'R', C), ('knee', two(22), 'leg', 'F', P(.03), ember(.5, .8)), ('strap', two(24), 'leg', 'B', ST(-.02))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 18, DARK), [])]
        yield from kit.rows(s, L, HANDS, [('sleeve', two(2), 'arm', 'R', D(.02)), ('wedge', two(4), 'arm', 'S', P(0.), E), ('elbow', two(6), 'arm', 'S', P(.03), ember(.5, .9)), *(('strap', two(i), 'arm', 'S', ST(0.)) for i in (8, 12)), *(('pin', two(i), 'arm', 'N', M) for i in (10, 14)), ('back', two(16), 'arm', 'S', P(.01), E), ('back', two(18), 'arm', 'S', P(.02), ember(.5, .7))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', D(.04), dirt), ('heel', two(2), 'foot', 'R', D(0.), dirt), ('vamp', two(4), 'along', 'U', D(.02, stitch=True), dirt), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('shaft', two(8), 'foot', 'R', D(.0)), ('shin', two(10), 'foot', 'F', P(.01), E), *(('strap', two(i), 'foot', 'R', ST(0.)) for i in (12, 16)), *(('pin', two(i), 'foot', 'N', M) for i in (14, 18)), ('ankle', two(20), 'foot', 'F', P(.0), ember(.4, .9))])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('hood', 0, 'head', 'R', K_(.03)), ('seam', 1, 'head', 'N', K_(.07)), ('rim', 2, 'head', 'F', lambda p: hide(p, EDGE, -.10, crease=.6, r=.76)), ('lining', 3, 'head', 'R', D(-.08)), ('lining', 4, 'head', 'R', D(-.08))])
