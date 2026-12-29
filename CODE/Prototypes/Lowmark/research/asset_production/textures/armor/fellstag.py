"""Art file for Fell Stag: a runner's long coat of russet hide, laced down the front and the spine. Thin pale cut edges, broad folds blown back on the cape, and one pale swirl to each large panel, brushed on by hand. Plain gray plates on forearm and shin only. Left is the wearer's."""
from softs import *; import kit
RUS = ('#140805', '#37180f', '#6a3626', '#9a6049', '#cf9d85'); CUT = ('#2f2317', '#6d563e', '#ab9172', '#d4bf9f', '#f1e4ca'); DARK = ('#0e0806', '#241712', '#3f2c25', '#685147', '#9d877b'); CREAM = ('#3c3226', '#80725d', '#b7a98f', '#dbd0b9', '#f6eedd'); HORN = ('#2a1c12', '#6a523a', '#a88d6a', '#d8c39c', '#f6e9cd'); BROWN = ('#120a06', '#301e14', '#573c2b', '#846551', '#b99c86'); CORD = ('#33291d', '#75664f', '#ab9c80', '#d3c7ac', '#f3ead4'); SKIRL_ = ('#131417', '#34363b', '#64676d', '#9b9ea2', '#d6d7d7'); BRASS = ('#171006', '#3f2f15', '#75602f', '#a89058', '#dcca97'); LINING = ('#0d0705', '#21120c', '#3d241b', '#634538', '#957667'); SOLE = ('#0b0705', '#1f140e', '#3a291f', '#61493b', '#947a68')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open stag hide', '#6a3626')
WOMAN = dict(torso=lambda i: 2 if i == 45 else i - (i > 45))      # her left sleeve is a part of its own; his belongs to the shirt
HIDE_IDS = dict(torso=[4, 5, 21, 22, 37, 38], legs=[11, 12], hands=[4, 5], feet=[12, 13], head=[0])
H = lambda b=0., **k: lambda p: hide(p, RUS, b, **{**dict(crease=.7, r=.70), **k}); D = lambda b=0., **k: lambda p: hide(p, DARK, b, **k); BR = lambda b=0., **k: lambda p: hide(p, BROWN, b, **{**dict(crease=.8), **k}); ST = lambda b=0.: lambda p: leather(p, BROWN, True, .64); LC = lambda p: hide(p, CORD, .02, crease=.2, rub=.6); M = lambda p: metal(p, BRASS, .0, .52, .65); C = lambda p: cloth(p, CREAM, .0, folds=1.1, across=.030, weave=.0030)


def cut(s, p, c):
    """The pale core of the hide where it was cut: a thin plain edge, uneven in tone, never gilded."""
    K = s.K[p.i]; k = step(7.0, 5.2, K[:, 0] / K[:, 2].clip(1e-4)) * step(.05, .10, K[:, 1]); n = noise(p.P / .020, 101) + .5 * noise(p.P / .005, 102); return [(k, (.52 + .10 * p.N[:, 2] + .05 * n - shade(p, .34, .24), CUT, full(p, .84), full(p, 0)), [])]
def coat(s, p, c):
    """The dark inner face of the coat, and long folds that run back and down on the outside."""
    K = s.K[p.i]; inner = step(.050, .030, K[:, 1]); w = noise(P3(p.P[:, 0] / .12, p.P[:, 1] / .12, p.P[:, 2] / .35), 103); a = np.arctan2(p.P[:, 0], -(p.P[:, 1] - .02)); f = np.sin(np.abs(a) * 9 + 5.5 * p.P[:, 2] + 2. * w) * step(.98, .72, p.P[:, 2]); v, pal, r, m = c; return [(None, (v + .055 * f, pal, r, m), []), (inner, (.50 + .06 * w + .5 * (v - .52), LINING, full(p, .86), full(p, 0)), [])]
def blown(s, p, c):
    """Broad folds from the throat out to the points over each arm: light along the ridge, dark under it."""
    q = p.P - np.array([0, -.10, 1.44]); a = np.arctan2(q[:, 2], np.hypot(q[:, 0], .0) + 1e-4); d = np.linalg.norm(q, axis=1); w = noise(p.P / .13, 104); y = np.arctan2(np.abs(q[:, 0]), -q[:, 1] + .02); f = np.sin(y * 7.5 + 2.4 * w + 2 * a); v, pal, r, m = c; return v + .13 * f * step(.05, .16, d) * (.55 + .45 * step(-.5, .4, noise(p.P / .10, 105))), pal, r, m
def marks(sy, *L):
    def f(s, p, c):
        up = 0. if s.body == 'male' else .02; out = []
        for x, z, h, w in L:
            for sx in (1, -1):
                for q in swirl((sx * x, z + up), h, sx): out += line_at(s, p, q, w, sy, CUT, .58)
        return out
    return f
SWEEP = lambda p: (lambda c: (c[0] + p.fade * .10 * gauss(p.dr, .0024), *c[1:]))(metal(p, SKIRL_, .02, .54, .68))
def belt(s, p, c):
    from steel import holes; return holes(p, c)
dirt = lambda s, p, c: mud(p, c)

TORSO = {'cape': [('glow', .5, 60, (.4, .4)), ('glow', .5, 60, (-.4, .4)), ('cut', .5, 1.4, (.3, .55), (.42, .66))], 'front': [('dusk', .5, 40, (0, .97))], 'horn': [('light', .9, 4, (0, .2), (.1, .6))]}
LEGS = {'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('light', .5, 4, (-.7, .3), (-.5, .35)), ('dark', .8, 6, (.12, .15), (.12, .85)), ('dark', .8, 6, (-.12, .15), (-.12, .85))], 'coat_l': [('cut', .5, 1.5, (.1, .35), (.25, .48))], 'flap': [('light', .5, 8, (-.2, .5), (.1, .6))]}
HANDS = {'plate_l': [('light', .8, 9, (-.1, .25), (.1, .42)), ('dent', .7, 9, (.2, .6))], 'plate_r': [('cut', .8, 1.4, (-.18, .35), (.14, .50)), ('light', .8, 9, (-.1, .6), (.1, .7))]}
FEET = {'shin_l': [('light', .7, 9, (-.1, .25), (.0, .45)), ('cut', .7, 1.3, (-.2, .45), (.10, .56))], 'shin_r': [('light', .7, 9, (.1, .25), (.0, .45)), ('dent', .7, 9, (.1, .6))], 'toe': [('light', .9, 10, (-.2, .42), (.2, .45)), ('cut', .6, 1.3, (.2, .6), (.4, .7))], 'vamp': [('light', .5, 8, (-.3, .5), (.3, .5))]}
HEAD = {'hood': [('glow', .6, 45, (.2, .3)), ('light', .4, 9, (-.5, .4), (-.4, .55))]}


def plates(s):
    two = lambda a: (a, a + 1); F_ = marks(-1, (.088, 1.215, .125, .0040)); 
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([46], [47])}); sl = D(.0, crease=1.1)
        yield from kit.rows(s, L, TORSO, [('shirt', [0, 1, 2], 'body', 'R', sl), ('sleeve', 45, 'body', 'R', sl), ('gore', two(48), 'body', 'S', D(-.02)), ('gap', 3, 'body', 'F', D(-.10)), ('gap', 20, 'body', 'B', D(-.10)), ('front', two(4), 'body', 'F', H(.0), cut, F_), *(('rib', two(i), 'body', 'F', H(.05), cut, F_) for i in (6, 8)), ('front', two(21), 'body', 'B', H(-.01), cut), *(('rib', two(i), 'body', 'B', H(.05), cut) for i in (23, 25)), *(('lace', i, 'body', 'N', LC) for i in (*range(10, 20), *range(27, 37))), ('cape', 37, 'body', 'R', H(.02), blown, cut), ('cape', 38, 'body', 'R', H(.02), blown, cut), ('neck', 39, 'body', 'R', C), ('scarf', 40, 'body', 'R', C), ('scarf', 41, 'body', 'R', C), ('knot', 42, 'body', 'F', C), ('bind', 43, 'body', 'F', BR(.0)), ('horn', 44, 'body', 'F', lambda p: horn(p, HORN)), ('point', two(46), 'arm', 'S', H(.0), cut)])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([1, 26], [2, 27])}); yield from under(s, L, D(.0), trousers=0)
        yield from kit.rows(s, L, LEGS, [('leg', two(1), 'leg', 'R', D(.0)), ('strip', two(3), 'body', 'F', H(.02), cut), *(('lace', i, 'body', 'N', LC) for i in (*range(5, 11), *range(13, 21))), ('coat', two(11), 'body', 'S', H(.0), coat, cut, marks(-1, (.150, .775, .150, .0044)), marks(1, (.105, .545, .25, .0062))), ('flap', two(21), 'body', 'S', H(.03), cut), ('belt', 23, 'body', 'R', ST(), belt), ('buckle', 24, 'body', 'F', M), ('tongue', 25, 'body', 'F', M), ('breeches', two(26), 'leg', 'R', D(.02, crease=1.2))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 2, DARK), [])]
        yield from kit.rows(s, L, HANDS, [('sleeve', two(2), 'arm', 'R', BR(-.02)), ('plate', two(4), 'arm', 'S', SWEEP), *(('strap', two(i), 'arm', 'S', H(.02)) for i in (6, 12)), *(('buckle', two(i), 'arm', 'N', M) for i in (8, 14)), *(('tongue', two(i), 'arm', 'N', M) for i in (10, 16))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', BR(.04), dirt), ('heel', two(2), 'foot', 'R', BR(-.01), dirt), ('vamp', two(4), 'along', 'U', BR(.02, stitch=True), dirt), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('shaft', two(8), 'foot', 'R', BR(.0)), ('seam', two(10), 'foot', 'B', BR(.05)), ('shin', two(12), 'foot', 'F', SWEEP), *(('strap', two(i), 'foot', 'R', H(.02)) for i in (14, 20)), *(('buckle', two(i), 'foot', 'N', M) for i in (16, 22)), *(('tongue', two(i), 'foot', 'N', M) for i in (18, 24))])
    else:
        L = Lines(s, {}); hk = lambda s, p, c: [x for q in swirl((-.015, .0), .165, 1) for x in line_at(s, p, q, .0044, 1, CUT, .58)]
        yield from kit.rows(s, L, HEAD, [('hood', 0, 'head', 'R', H(.02), cut, hk), ('seam', 1, 'head', 'N', H(.0), hk), ('rim', 2, 'head', 'R', H(-.02), cut), ('rim', 3, 'head', 'F', H(-.02), cut), ('lining', 4, 'head', 'R', lambda p: hide(p, LINING, -.06)), ('lining', 5, 'head', 'R', lambda p: hide(p, LINING, -.06))])
