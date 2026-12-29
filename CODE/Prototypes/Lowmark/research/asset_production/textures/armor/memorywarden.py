"""Art file for the Memorywarden wrap: thick damp wool in terraces, deep mossy green, with broad bindings of dull ochre. Cut marks come in plain threes, low on the center panels, on the shoulders and on the hood band: woven slots, never a count or a letter. Left is the wearer's."""
from softs import *; import kit
MOSS = ('#0c110d', '#1c271d', '#37473a', '#5c6d5a', '#93a08b'); PALE = ('#10160f', '#273324', '#4a5a43', '#6f7f63', '#a3ae93'); OCHRE = ('#13100a', '#342c17', '#605331', '#8c7d51', '#beaf85'); BELT = ('#0f0a07', '#281b13', '#463427', '#705845', '#a58b75'); CLAY = ('#160c08', '#3a251b', '#674636', '#926d58', '#c4a48e'); WRAP = ('#0f0c0a', '#28211c', '#463d35', '#6d6156', '#a19486'); BOOT = ('#120b08', '#322218', '#5a4131', '#856751', '#b69780'); IRON = ('#111314', '#303335', '#5b5f61', '#8f9394', '#cccfce')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open green wool', '#435340'); STEEL_IDS = dict(legs=[0], torso=[6], hands=[0], feet=[0], head=[0])
CUTS = dict(male=[(-.01, .600, -1), (0, .600, 1)], female=[(-.01, .618, -1), (0, .618, 1)])


def ratio(s, p): K = s.K[p.i]; return K[:, 0] / K[:, 2].clip(1e-4)
def pale(s, p): K = s.K[p.i]; return step(.030, .055, K[:, 1])
def wool(p, base=0., pal=MOSS, folds=.7, across=.12, heavy=1.):
    """Fulled wool, thick as felt: few broad folds, a damp soft light on top, matted patches."""
    v, pal, r, m = cloth(p, pal, base, folds=folds, across=across, slub=.8, seed=141); mat = noise(p.P / .045, 142) + .5 * noise(p.P / .014, 143); return v + heavy * .030 * mat - .03 * step(.5, 1.1, mat), pal, r - .10 * step(.2, .9, p.N[:, 2]), m
def bound(s, p, c):
    """The ochre binding: a separate folded strip, rubbed along its edge, with a dark step and a line of stitches beside it."""
    q = ratio(s, p); k = step(2.0, 3.0, q); n = noise(p.P / .030, 144); v = .50 + .09 * p.N[:, 2] + .05 * n + .018 * noise(p.P / .0028, 145) + .06 * p.fade * gauss(p.d, .002) - .05 * step(.4, 1., noise(p.P / .05, 146)) - shade(p, .34, .22); return [(k, (v, OCHRE, full(p, .90), full(p, 0)), [])]
def cuts(s, p, c):
    """Three short slots side by side: dark, with a lit lower lip."""
    v, pal, r, m = c; v = v.copy()
    for x0, z0, sy in CUTS[s.body]:
        on = p.N[:, 1] * sy > .4
        for j in (-1, 0, 1): x = p.P[:, 0] - x0 - j * .021; z = p.P[:, 2] - z0 - .003 * j; d = np.maximum(np.abs(x) - .0042, np.abs(z) - .022); v += on * (-.24 * step(.0010, -.0012, d) + .08 * gauss(d - .0022, .0012) * (x + z < 0))
    return v, pal, r, m
def shoulder(s, p, c):
    v, pal, r, m = c; v = v.copy(); z0 = 1.325 if s.body == 'male' else 1.315; x0 = .235 if s.body == 'male' else .205
    for sx in (1, -1):
        on = (p.P[:, 0] * sx > .1) & (p.P[:, 1] < .02) & (p.N[:, 1] < -.1)
        for j in (-1, 0, 1): x = p.P[:, 0] * sx - x0 - j * .020; z = p.P[:, 2] - z0 + .005 * j; d = np.maximum(np.abs(x + .25 * z) - .0040, np.abs(z) - .019); v += on * (-.24 * step(.0010, -.0012, d) + .08 * gauss(d - .0022, .0012) * (x + z < 0))
    return v, pal, r, m
def robe(s, p):
    """One coat for the stepped shell: the pale panels and the dark tiers share the wool, the folds follow the flare, the inside keeps the outside's middle tone."""
    a = np.arctan2(p.P[:, 0], -(p.P[:, 1] - .02)); z = p.P[:, 2]; k = pale(s, p); w = noise(P3(a / .6, z / .35, 0 * a), 147); f = np.sin(a * 13 + 2.4 * w) * step(1.02, .60, z) * (.4 + .6 * step(-.4, .5, noise(P3(a / .35, z / .30, 0 * a), 148))); short = noise(P3(a / .10, z / .12, 0 * a), 149) * step(.80, 1.02, z)
    v, pal, r, m = wool(p, .0, folds=0.); v = v + .10 * f * (1 - .4 * k) + .06 * short; o = step(.10, .45, p.ao); v = np.maximum(v, .40 + .3 * (v - .4)) * (1 - o) + v * o; return [(None, (v, MOSS, r, m)), (k, (v + .02, PALE, r, m))]


TORSO = {'cape': [('glow', .6, 60, (.5, .4)), ('glow', .6, 60, (-.5, .4)), ('dusk', .5, 50, (0, .95))], 'wrap': [('dark', .5, 5, (-.2, .3), (.2, .8))]}
LEGS = {'belt': [('light', .7, 6, (.2, .3), (.4, .35)), ('light', .5, 5, (-.7, .3), (-.5, .36)), ('cut', .6, 1.4, (.5, .5), (.62, .7))]}
FEET = {'toe': [('light', .9, 10, (-.2, .42), (.2, .45)), ('cut', .6, 1.3, (.2, .6), (.4, .7))], 'vamp': [('light', .5, 8, (-.3, .5), (.3, .5))]}


def plates(s):
    two = lambda a: (a, a + 1); W = lambda b=0., **k: lambda p: wool(p, b, **k); PW = lambda b=0., **k: lambda p: wool(p, b, PALE, **k); C = lambda p: horn(p, CLAY); wet = lambda s, p, c: mud(p, c)
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([14], [15])})
        yield from kit.rows(s, L, TORSO, [('shirt', [0, 1, 2], 'body', 'R', kit.calm(W(.0))), ('back', 3, 'body', 'B', W(-.01)), ('front', 4, 'body', 'F', W(-.02)), ('wrap', 5, 'body', 'F', W(.02), bound), ('cape', 6, 'body', 'R', PW(.0, folds=.8), shoulder, bound), ('toggle', 7, 'body', 'F', C), ('cord', 8, 'body', 'F', lambda p: leather(p, BELT, False)), ('toggle', 9, 'body', 'F', C), ('cord', 10, 'body', 'F', lambda p: leather(p, BELT, False)), ('neck', 11, 'body', 'R', W(-.05)), ('cowl', 12, 'body', 'R', W(.02, across=.09)), ('cowl', 13, 'body', 'R', W(.04, across=.09)), ('sleeve', two(14), 'arm', 'R', W(.0, across=.09)), ('cuff', two(16), 'arm', 'R', W(.0)), ('cuff', two(18), 'arm', 'R', PW(.02)), ('band', two(20), 'arm', 'R', W(.0), bound), ('inside', two(22), 'arm', 'R', W(-.04)), ('under', two(24), 'arm', 'R', lambda p: cloth(p, WRAP)), ('gore', two(26), 'body', 'S', W(.0))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([9, 11], [10, 12])}); p = Plate(s, [0], BODY, (0, -1, 0), 'round'); (_, a), (k, b) = robe(s, p); yield p, [(None, cuts(s, p, a), []), (k, cuts(s, p, b), []), *bound(s, p, a)]
        yield from kit.rows(s, L, LEGS, [('belt', 1, 'body', 'R', lambda p: leather(p, BELT)), ('strap', 2, 'body', 'R', lambda p: leather(p, BELT)), ('buckle', 3, 'body', 'F', lambda p: metal(p, IRON)), ('tongue', 4, 'body', 'F', lambda p: metal(p, IRON)), *(('toggle', i, 'body', 'F', C) for i in (5, 7)), *(('cord', i, 'body', 'F', lambda p: leather(p, BELT, False)) for i in (6, 8)), ('leg', two(9), 'leg', 'R', W(.0)), ('leg', two(11), 'leg', 'R', W(.0)), ('seat', 13, 'body', 'R', kit.calm(W(.0)))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([0], [1])}); G = lambda b: lambda p: cloth(p, WRAP, b, weave=.0020, folds=.5, across=.02, slub=1.6)
        yield from kit.rows(s, L, {}, [('sleeve', two(0), 'arm', 'R', G(-.05)), *(('wrap', two(i), 'arm', 'R', G((.03, -.02, .05, .0, .02)[i // 2 - 1])) for i in (2, 4, 6, 8, 10)), ('hand', two(12), 'arm', 'R', G(-.01)), ('hand', two(14), 'arm', 'R', G(.03))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])}); H = lambda b, **k: lambda p: hide(p, BOOT, b, crease=.8, **k)
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', H(.03), wet), ('heel', two(2), 'foot', 'R', H(0.), wet), ('vamp', two(4), 'along', 'U', H(.02, stitch=True), wet), ('sole', two(6), 'foot', 'R', lambda p: sole(p, BELT)), ('shaft', two(8), 'foot', 'R', H(-.02)), ('wrap', two(10), 'foot', 'R', lambda p: cloth(p, WRAP))])
    else:
        L = Lines(s, {})
        def slots(s, p, c):
            v, pal, r, m = c; v = v.copy(); on = (p.N[:, 1] > .3)
            for j in (-1, 0, 1): x = p.P[:, 0] - j * .015; z = p.P[:, 2] - .045; d = np.maximum(np.abs(x) - .0032, np.abs(z) - .017); v += on * (-.24 * step(.0010, -.0012, d) + .08 * gauss(d - .0020, .0011) * (x + z < 0))
            return v, pal, r, m
        yield from kit.rows(s, L, {}, [('hood', 0, 'head', 'R', W(.02, across=.09)), ('band', 1, 'head', 'N', PW(.03, folds=.2), slots), ('rim', 2, 'head', 'F', lambda p: cloth(p, OCHRE, -.03, folds=.2)), ('lining', 3, 'head', 'R', W(-.06)), ('lining', 4, 'head', 'R', W(-.06))])
