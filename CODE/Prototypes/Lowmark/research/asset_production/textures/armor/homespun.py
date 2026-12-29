"""Art file for Homespun: the poorest robe in the game, oatmeal linen gone soft with washing, darker olive wool under it, a rope for a belt. Hems are frayed and dirty, the patch is a different cloth and its stitches are not even. The weave shows only where the light is low. Left is the wearer's."""
from softs import *; import kit
OAT = ('#1a150e', '#443c2e', '#827760', '#b1a68e', '#ded6c3'); OLIVE = ('#110f09', '#2b271b', '#504938', '#7b725c', '#aea790'); PATCH = ('#10130b', '#282d1c', '#484f35', '#70775a', '#a4a98e'); LINEN = ('#2c281f', '#635b4b', '#9b917d', '#c8c0ac', '#ece7d8'); ROPE = ('#1d150b', '#4b3a22', '#87704a', '#b9a27a', '#e3d3b0'); WOOD = ('#190d07', '#3e291d', '#6d4d39', '#9c7a62', '#cfb49d'); WRAP = ('#0f0c0a', '#28211c', '#463d35', '#6d6156', '#a19486'); BOOT = ('#120b08', '#322218', '#5a4131', '#856751', '#b69780'); SOLE = ('#0b0705', '#1f140e', '#3a291f', '#61493b', '#947a68')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open oatmeal cloth', '#7a6d57')
WOMAN = dict(torso=lambda i: 1 if i == 2 else i - (i > 2))      # her shirt comes in three parts, his in two
HIDE_IDS = dict(torso=[4, 5], legs=[1], hands=[0], feet=[0], head=[0])


def spun(p, base=0., pal=OAT, folds=.8, across=.10, coarse=1.):
    """Uneven hand-spun cloth: washed-out patches, a few thick threads, the weave seen only in half shadow."""
    v, pal, r, m = cloth(p, pal, base, weave=.0032, folds=folds, across=across, seed=171, slub=.35); wash = noise(p.P / .070, 172) + .5 * noise(p.P / .022, 173); th = step(1.0, 1.35, noise(P3(p.u / .0030, p.v / .045, p.k), 174)) + step(1.0, 1.35, noise(P3(p.u / .045, p.v / .0030, p.k), 175)); g = np.sin(p.u / .0034 * 2 * np.pi) * np.sin(p.v / .0034 * 2 * np.pi); dim = step(.60, .38, v) * step(.12, .30, v); return v + .032 * wash + coarse * (.030 * th + .040 * g * dim), pal, r, m
def fray(dirt=1.):
    """Torn hems: a pale frayed line, loose cross threads above it, road dirt that has climbed the cloth."""
    def f(s, p, c):
        v, pal, r, m = c; low = p.fade * step(.55, .9, p.t); n = noise(P3(p.along * 1.6, p.along * 0, p.k), 176); e = p.d + .0022 * n; v = v + low * (.15 * step(.0055, .0015, e) - .07 * gauss(e - .0085, .0028) + .05 * step(.018, .004, e) * step(.1, .8, noise(P3(p.u / .0032, p.v / .02, p.k), 177))); k = dirt * step(.075, .0, p.d + .022 * noise(p.P / .05, 178)) * low * step(.75, .35, p.P[:, 2]); return v - .13 * k, pal, r, m
    return f
def fall(s, p, c):
    """Straight heavy fall from the rope: broad uneven folds, gathered tight at the top."""
    a = np.arctan2(p.P[:, 0], -(p.P[:, 1] - .02)); z = p.P[:, 2]; w = noise(P3(np.sin(a) / .45, np.cos(a) / .45, z / .40), 179); f = np.sin(a * 11 + 2.2 * w) * step(1.0, .72, z) * (.4 + .6 * step(-.4, .5, noise(P3(np.sin(a) / .2, np.cos(a) / .2, z / .30), 180))); short = np.sin(a * 34 + 3 * w) * step(.84, .99, z); v, pal, r, m = c; o = step(.10, .45, p.ao); v = v + .095 * f + .055 * short; return np.maximum(v, .38 + .3 * (v - .4)) * (1 - o) + v * o, pal, r, m
def rope(p, base=0.):
    """Hemp: every strand round, fine fibers along it, a few broken ends."""
    fib = noise(P3((p.u + p.v) / .0060, (p.u - p.v) / .0016, p.k), 181); return .53 + base + .15 * p.N[:, 2] + .055 * fib + .05 * noise(p.P / .02, 182) + .10 * step(1.0, 1.4, noise(p.P / .0035, 183)) + .05 * p.fade * gauss(p.d - .004, .004) - shade(p, .44, .30), ROPE, full(p, .93), full(p, 0)
def patch(s, p, c):
    """A square of better wool, its edge turned under and drawn in at each stitch."""
    v, pal, r, m = c; g = np.sin(p.u / .0052 * 2 * np.pi) * .5 + np.sin(p.v / .0052 * 2 * np.pi) * .5; return v + .035 * g - .10 * p.fade * gauss(p.d - .0075, .0018) + .05 * p.fade * step(.006, .002, p.d), pal, r, m
O = lambda b=0., **k: lambda p: spun(p, b, **k); V = lambda b=0., **k: lambda p: spun(p, b, OLIVE, **k); W = lambda b: lambda p: cloth(p, WRAP, b, weave=.0020, folds=.5, across=.02, slub=1.6); B = lambda b=0., **k: lambda p: hide(p, BOOT, b, **{**dict(crease=1.1), **k}); R = lambda b=0.: lambda p: rope(p, b); T = lambda p: cloth(p, LINEN, .06, folds=0.)

TORSO = {'front': [('dark', .35, 22, (.15, .55), (.25, .62))], 'cape': [('glow', .5, 60, (.4, .4)), ('dark', .35, 18, (-.45, .6), (-.35, .66))]}
FEET = {'toe': [('light', .9, 10, (-.2, .42), (.2, .45)), ('cut', .6, 1.3, (.2, .6), (.4, .7))], 'vamp': [('light', .5, 8, (-.3, .5), (.3, .5))]}


def plates(s):
    two = lambda a: (a, a + 1); wet = lambda s, p, c: mud(p, c); F_ = fray()
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([12], [13])})
        yield from kit.rows(s, L, TORSO, [('shirt', 0, 'body', 'R', kit.calm(O(.0))), ('shirt', 1, 'body', 'R', V(.0)), ('side', two(2), 'body', 'S', V(.01)), ('front', 4, 'body', 'F', O(.0)), ('back', 5, 'body', 'B', O(.0)), ('cape', 6, 'body', 'R', V(.05), fray(0.)), ('neck', 7, 'body', 'R', V(-.03)), ('cowl', 8, 'body', 'R', V(.03, across=.06)), ('cowl', 9, 'body', 'R', V(.06, across=.06)), ('sleeve', two(10), 'arm', 'S', O(.0), fray(0.)), ('roll', two(12), 'arm', 'S', V(.03, across=.035, folds=1.1)), ('under', two(14), 'arm', 'S', lambda p: spun(p, -.08, LINEN)), ('gore', two(16), 'body', 'S', V(.0))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([0], [0])})
        yield from kit.rows(s, L, {}, [('leg', 0, 'body', 'R', lambda p: spun(p, 0., WRAP)), ('outer', 1, 'body', 'R', O(.01, folds=0.), fall, F_), ('robe', 2, 'body', 'R', lambda p: (setattr(p, 'fade', p.fade * step(.285, .255, p.P[:, 2])), spun(p, .02, OLIVE, folds=0.))[1], fall, F_), ('flap', two(3), 'body', 'S', V(.04, folds=.6), fray(.4)), ('patch', 5, 'body', 'F', lambda p: spun(p, .02, PATCH, folds=0., coarse=.4), patch), *(('stitch', i, 'body', 'N', T) for i in range(6, 14)), ('rope', 14, 'body', 'R', R(.02)), ('rope', 15, 'body', 'R', R(-.02)), ('knot', 16, 'body', 'F', R(-.03)), ('knot', 17, 'body', 'F', R(.05)), *(('rope', i, 'body', 'F', R(.02)) for i in (18, 21)), *(('bead', i, 'body', 'F', lambda p: horn(p, WOOD)) for i in (19, 22)), *(('tuft', i, 'body', 'F', R(.08)) for i in (20, 23))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([0], [1])})
        yield from kit.rows(s, L, {}, [('sleeve', two(0), 'arm', 'R', W(-.05)), *(('wrap', two(i), 'arm', 'R', W((.03, -.02, .05, .0, .03, -.01, .04)[i // 2 - 1])) for i in (2, 4, 6, 8, 10, 12, 14)), ('hand', two(16), 'arm', 'R', W(-.04)), ('hand', two(18), 'arm', 'R', W(.0)), ('hand', two(20), 'arm', 'R', W(.04))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', B(.04), wet), ('heel', two(2), 'foot', 'R', B(-.01), wet), ('vamp', two(4), 'along', 'U', B(.02, stitch=True), wet), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('shaft', two(8), 'foot', 'R', B(.0))])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, {}, [('hood', 0, 'head', 'R', V(.04, across=.07)), ('seam', 1, 'head', 'N', V(-.03)), ('rim', 2, 'head', 'F', V(.09, folds=.2)), ('lining', 3, 'head', 'R', V(-.08)), ('lining', 4, 'head', 'R', V(-.08))])
