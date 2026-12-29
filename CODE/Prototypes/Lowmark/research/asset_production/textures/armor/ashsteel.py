"""Art file for Ashsteel: pale burnt stone-gray metal in a few large flat planes, split by one ember seam. Each plane holds one quiet tone; the light sits on the arris between planes; the seam is dull orange between charcoal banks. Left is the wearer's."""
from kit import *; import kit
ASH = ('#1b1714', '#4a413a', '#83786e', '#b9aea2', '#e9e1d6'); EMBER = ('#2c0f07', '#6b3017', '#9c532c', '#c07a4a', '#e2ae80'); CHAR = '#1a1412'; STRAP = ('#120b08', '#2b1c14', '#50382a', '#80604c', '#b99c86'); AMAIL = ('#0c0a09', '#201c19', '#403933', '#7c7168', '#b8ada2'); GLOVE_ = ('#0b0908', '#1f1a17', '#3a322d', '#665a52', '#9d9087'); SOLE = ('#0c0908', '#201a17', '#3d3430', '#6a5d55', '#a09188')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open ashsteel', '#83786e')
HIDE_IDS = dict(torso=[1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 15, 16, 17, 20, 21, 22, 23], legs=[*range(4, 24), 25, 26, 27, 28, 30, 31, 32, 33, 34, 35, 38, 39, 40, 41], hands=[*range(2, 12)], feet=[0, 1, 2, 3, *range(6, 20)], head=[0, 1, 5, 7, 24, 25, 26])
SEAM = dict(torso=[5, 8, 13, 14], legs=[24, 29, 36, 37], feet=[20, 21], head=[2, 3], hands=[])


def near(s, P):
    """Distance to the ember seam, from a thinned set of its points."""
    q = s.P[np.isin(s.C, SEAM[s.slot])]
    if not len(q): return np.full(len(P), 1., F)
    q = q[:: max(1, len(q) // 700)]; return np.concatenate([np.sqrt(((a[:, None] - q[None]) ** 2).sum(-1).min(1)) for a in np.array_split(P, max(1, len(P) // 20000))])
def ash(p, base=0., grad=.10, rim=1., m=.66):
    """One tone to a plane: every facet a small step lighter or darker by the way it faces, dry mineral grain, clean pale arris with chipped corners."""
    face = np.round(p.N / .22); h = np.sin(face @ np.array([12.99, 78.23, 37.72])) * 43758.5; h = h - np.floor(h); big = p.brush(.07, .09, 4); grain = noise(p.P / .0035, 71); speck = step(.80, 1.15, noise(p.P / .0050, 72)); v = .53 + base + grad * (.45 - p.t) + .10 * p.N[:, 2] + .045 * (h - .5) + .030 * big + .013 * grain - .050 * speck
    brk = step(-.75, .35, noise(P3(p.along * .4, p.along * 0, p.k), 8)); chip = step(.45, .9, noise(p.P / .011, 73)) * step(.006, .0025, p.d) * p.fade
    v += rim * p.fade * (.19 * gauss(p.d, .0018) * (.45 + .55 * brk) + .050 * step(.0080, .0035, p.d)) - rim * p.fade * .040 * gauss(p.d - .0110, .0030) - .13 * chip * rim - .13 * gauss(p.dc, .0024) - shade(p, .36, .24)
    return v, ASH, np.maximum(.56 + .05 * big + .10 * speck - .08 * gauss(p.d, .003) * rim + .14 * (1 - p.al), .54 + .16 * step(.10, .7, p.N[:, 2])), np.full(len(v), m, F)
def banks(s, p, c):
    """Charcoal either side of the seam, a little burnt outward; no glow."""
    d = near(s, p.P); n = noise(p.P / .045, 75); k = step(.017, .004, d + .0022 * n) * .88; return [(k, (.40 + .3 * (c[0] - .5), ('#080606', '#16110f', '#2b2320', '#4a3f3a', '#6f625b'), np.full(len(d), .92, F), np.full(len(d), .1, F)), [])]
def ember(p): n = noise(P3(p.u / .010, p.v / .035, p.k), 76) + .5 * noise(p.P / .006, 77); v = .47 + .13 * n + .04 * p.N[:, 2] - shade(p, .10, .06); return v, EMBER, np.full(len(v), .78, F), np.zeros(len(v), F)
chain = lambda p: (lambda c: (c[0], AMAIL, c[2] + .05, c[3]))(mail(p)); hide = lambda p: leather(p, STRAP, True, .66); frame = lambda p: (lambda c: (c[0] - .04, *c[1:]))(ash(p, rim=1.2))
def belt(s, p, c):
    from steel import holes; return holes(p, c)

TORSO = {
 'chest': [('light', .8, 7, (-.55, .97), (-.25, .985)), ('light', .8, 7, (.25, .985), (.55, .97)), ('dent', .8, 13, (.42, .45)), ('cut', .8, 1.4, (-.50, .55), (-.26, .70))], 'belly': [('cut', .6, 1.2, (.22, .42), (.42, .55)), ('dusk', .5, 45, (0, .97))], 'back': [('light', .8, 15, (-.45, .5), (-.36, .7)), ('light', .8, 15, (.45, .5), (.36, .7)), ('dent', .7, 13, (.3, .4)), ('light', .7, 7, (-.5, .97), (-.2, .98))], 'loin': [('cut', .6, 1.2, (-.4, .4), (-.2, .52))], 'collar': [('light', .6, 5, (-.4, .3), (.4, .3)), ('dent', .5, 8, (.5, .6))],
 'ledge_l': [('light', .9, 6, (-.5, .9), (.5, .9)), ('dent', .7, 10, (.2, .4))], 'ledge_r': [('light', .9, 6, (-.5, .9), (.5, .9)), ('cut', .7, 1.3, (-.2, .3), (.1, .45))], 'column_l': [('dent', .8, 12, (.2, .5)), ('light', .7, 6, (-.3, .93), (.3, .93))], 'column_r': [('cut', .9, 1.5, (-.30, .35), (.05, .55)), ('light', .7, 6, (-.3, .93), (.3, .93))], 'foot': [('light', .7, 5, (-.3, .9), (.3, .9))],
}
LEGS = {
 'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('dark', .8, 6, (.12, .15), (.12, .85)), ('dark', .8, 6, (-.12, .15), (-.12, .85)), ('light', .5, 4, (-.7, .3), (-.5, .35))], 'mid': [('light', .8, 6, (-.2, .93), (.2, .93))], 'tail': [('light', .8, 6, (-.2, .93), (.2, .93)), ('cut', .7, 1.3, (.3, .4), (.55, .52))], 'long_l': [('light', .8, 6, (-.4, .97), (.4, .97)), ('dent', .8, 12, (.1, .6))], 'long_r': [('light', .8, 6, (-.4, .97), (.4, .97)), ('cut', .8, 1.4, (-.3, .5), (.1, .62))], 'strip_l': [('light', .8, 6, (-.4, .97), (.4, .97)), ('cut', .6, 1.3, (0, .62), (.3, .7))], 'strip_r': [('light', .8, 6, (-.4, .97), (.4, .97)), ('dent', .7, 11, (0, .7))], 'short': [('light', .8, 5, (-.4, .95), (.4, .95))],
 'knee_l': [('dent', .8, 9, (0, .45)), ('light', .8, 5, (-.3, .3), (.3, .3))], 'knee_r': [('cut', .9, 1.4, (-.3, .4), (.2, .52)), ('light', .8, 5, (-.3, .3), (.3, .3))], 'shin_l': [('dent', .7, 11, (.4, .5)), ('dusk', .5, 40, (0, .97))], 'shin_r': [('cut', .7, 1.3, (-.6, .4), (-.3, .52)), ('dusk', .5, 40, (0, .97))], 'cuff': [('light', .7, 5, (-.4, .4), (.4, .4))],
}
HANDS = {'fore_l': [('dent', .8, 11, (.2, .5)), ('light', .7, 11, (-.1, .25), (.1, .35))], 'fore_r': [('cut', .9, 1.4, (-.2, .3), (.14, .45)), ('light', .7, 11, (-.1, .62), (.1, .7))], 'ring': [('light', .8, 5, (-.4, .5), (.4, .5))], 'block': [('light', .9, 5, (-.4, .5), (.4, .5))]}
HEAD = {'skull': [('dent', .7, 10, (-.4, .55)), ('cut', .7, 1.1, (.3, .45), (.5, .55))], 'brow': [('light', .9, 4, (-.4, .9), (.4, .9))], 'face': [('light', .8, 4, (-.3, .93), (.3, .93)), ('cut', .5, .9, (.1, .2), (.25, .3))], 'guard': [('light', .7, 5, (-.4, .88), (.4, .88)), ('dent', .5, 8, (.3, .4))]}
FEET = {'toe': [('light', .9, 7, (-.3, .5), (.3, .5)), ('dent', .7, 7, (.3, .3))], 'heel': [('light', .6, 8, (-.2, .5), (.1, .55))], 'bar': [('light', .7, 5, (-.3, .5), (.3, .5))]}
dirt = lambda s, p, c: mud(p, c)


def plates(s):
    two = lambda a: (a, a + 1); A = ash
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([20], [21])}); yield from under(s, L, chain, shirt=0, gore=(24, 25))
        yield from kit.rows(s, L, TORSO, [('belly', [1, 2], 'body', 'F', lambda p: A(p, -.02), banks), ('side', two(3), 'body', 'S', lambda p: A(p, -.05)), ('chest', [6, 7], 'body', 'F', lambda p: (soft(p, .75), A(p, .015, .14))[1], banks), ('back', [9, 10], 'body', 'B', lambda p: (soft(p, .75), A(p, .01, .12))[1], banks), ('loin', [11, 12], 'body', 'B', lambda p: A(p, -.02), banks), ('seam', [5, 8], 'body', 'F', ember), ('seam', [13, 14], 'body', 'B', ember), ('collar', 15, 'body', 'R', lambda p: A(p, .02)),
            ('ledge', two(16), 'arm', 'C', lambda p: A(p, .03, .06)), ('seat', two(18), 'arm', 'C', lambda p: A(p, -.12)), ('column', two(20), 'arm', 'C', lambda p: A(p, 0., .16)), ('foot', two(22), 'arm', 'C', lambda p: A(p, -.02))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([32, 34], [33, 35])}); yield from under(s, L, chain, trousers=0)
        yield from kit.rows(s, L, LEGS, [('belt', 1, 'body', 'R', lambda p: leather(p, STRAP), belt), ('buckle', 2, 'body', 'F', frame), ('tongue', 3, 'body', 'F', frame), ('long', two(4), 'body', 'S', lambda p: A(p, -.03, .14)), ('strip', two(6), 'body', 'B', lambda p: A(p, -.02, .12), banks), ('strip', two(8), 'body', 'F', lambda p: A(p, -.02, .12)), ('top', two(10), 'body', 'F', lambda p: A(p, -.04)), ('long', two(12), 'body', 'N', lambda p: A(p, 0., .14)), ('long', two(14), 'body', 'N', lambda p: A(p, 0., .14)), *(('short', two(i), 'body', 'N', lambda p: A(p, .03)) for i in (16, 18, 20)), ('mid', [22, 23], 'body', 'F', lambda p: A(p, .03), banks), ('seam', 24, 'body', 'F', ember), ('tail2', [25, 26], 'body', 'B', lambda p: A(p, -.02), banks), ('tail', [27, 28], 'body', 'B', lambda p: A(p, .02), banks), ('seam', 29, 'body', 'B', ember),
            ('knee', two(30), 'leg', 'F', lambda p: A(p, .04, .12)), ('shin', ([32, 34], [33, 35]), 'leg', 'R', lambda p: A(p, 0., .10), banks), ('seam', two(36), 'leg', 'F', ember), ('neck', two(38), 'leg', 'F', lambda p: A(p, .01)), ('cuff', two(40), 'leg', 'R', lambda p: A(p, .02), banks)])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 6, GLOVE_), [])]
        yield from kit.rows(s, L, HANDS, [('fore', two(2), 'arm', 'S', lambda p: A(p, .01, .13)), ('ring', two(4), 'arm', 'S', lambda p: A(p, .03)), ('back', two(6), 'arm', 'S', A), ('block', two(8), 'arm', 'S', lambda p: A(p, .03)), ('block', two(10), 'arm', 'S', lambda p: A(p, .02))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])})
        yield from kit.rows(s, L, FEET, [('shoe', two(0), 'along', 'U', lambda p: A(p, -.03), dirt), ('heel', two(2), 'foot', 'R', lambda p: A(p, 0., .10), dirt), ('sole', two(4), 'foot', 'R', lambda p: sole(p, SOLE)), ('toe', two(6), 'along', 'U', lambda p: A(p, .01), dirt), *(('bar', ([i, i + 2], [i + 1, i + 3]), 'along', 'U', lambda p: A(p, .01), dirt, banks) for i in (8, 12, 16)), ('seam', two(20), 'along', 'U', ember)])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('skull', [0, 1], 'head', 'F', lambda p: (soft(p, .75), A(p, 0., .10))[1], banks), ('seam', [2, 3], 'head', 'F', ember), ('tip', 4, 'head', 'F', lambda p: A(p, .06)), ('brow', 5, 'head', 'F', lambda p: A(p, .03)), ('slit', 6, 'head', 'F', slit), ('face', 7, 'head', 'F', lambda p: A(p, 0., .12)), *(('lip', i, 'head', 'N', lambda p: A(p, .05, .04, .5)) for i in (8, 9, 12, 13, 16, 17, 20, 21)), *(('slot', i, 'head', 'N', slit) for i in (10, 11, 14, 15, 18, 19, 22, 23)), ('boss', (24, 25), 'head', 'N', lambda p: A(p, .04)), ('guard', 26, 'head', 'B', lambda p: A(p, .0, .10)), ('chain', 27, 'head', 'R', chain)])
