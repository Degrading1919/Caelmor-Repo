"""Art file for Skirl: storm-blue plate drawn back by the wind. Every tone runs along the sweep, back and up, in long pale streaks; the flutes are a lit edge beside a dark groove. Warm, matte horn: the crest is the lightest thing, the blades a step darker. Close dark mail beneath, narrow blue cloth between. Left is the wearer's."""
from softs import *; import kit
from steel import knee
BLUE = ('#121a26', '#38506d', '#6d88ab', '#a9bed5', '#eaf1f7'); DEEP = ('#0d141e', '#26374f', '#4a6385', '#7a93b3', '#bccbdc'); CLOTH = ('#0b1119', '#1a2c42', '#2f4a6b', '#527192', '#8fa9c2'); HORN = ('#3a2c1e', '#8a7355', '#cdbb98', '#ece0c5', '#fbf6e8'); MAIL = ('#0b0d10', '#1f2329', '#3b4149', '#69717b', '#aab2ba'); GLOVE_ = ('#0a0c10', '#191e27', '#2f3746', '#4e596c', '#7d8a9d'); SOLE = ('#0a0a0b', '#1b1a1b', '#302e2e', '#4c4947', '#77736e')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open storm blue', '#6d88ab')
HIDE_IDS = dict(torso=[1, 2, 10, 17, 18], legs=[8, 9, 30, 31, 38, 39], hands=[2, 3, 12, 13], feet=[8, 9, 10, 11, 12, 13], head=[0, 3, 12])


def swept(p, base=0., grad=.20, rim=1., pal=BLUE, m=.62, slant=.45, streak=1., r0=.40):
    """Wind-drawn metal: long streaks that lean outward as they rise, a clear light and dark, a thin worn lip."""
    x = p.u + slant * np.sign(p.u + 1e-6) * p.v; w = noise(P3(p.u / .10, p.v / .16, p.k), 14); a = noise(P3(x / .020 + .5 * w, p.v / .30, p.k), 15); b = noise(P3(x / .0065, p.v / .16, p.k), 16); big = p.brush(.10, .13, 4)
    v = .53 + base + grad * (.42 - p.t) + .17 * p.N[:, 2] + .035 * big + streak * (.040 * a + .095 * step(.35, .95, b) * step(-.2, .7, a) - .040 * step(-.35, -.95, b))
    v += rim * p.fade * (.17 * gauss(p.d, .0019) * (.5 + .5 * step(-.6, .4, a)) + .035 * step(.007, .003, p.d) - .04 * step(.026, .010, p.d) * step(.006, .010, p.d)) - .16 * gauss(p.dc, .0026)
    r = r0 + .05 * a + .03 * big + .18 * (1 - p.al); return v - shade(p, .46, .32), pal, np.maximum(r, r0 + .16 * step(.2, .85, p.N[:, 2])), full(p, m)
def fluted(p, base=.12): v, pal, r, m = swept(p, base + .06, .04, .6); return v + .12 * step(-.2, .5, p.N[:, 2]) - .20 * step(.55, .15, p.al), pal, r, m
def groove(s, near, reach=.0095, amt=.34):
    """The dark groove beside each flute: painted on the plate around the raised rib."""
    E = s.E[np.isin(s.E[:, 7].astype(int), near) & (s.E[:, 8] > 0) & (s.E[:, 6] > 0)].copy(); E[:, 7] = 0
    def f(s_, p, c): d = np.minimum(edge_distance(p.P, np.zeros(len(p.i), int), E)[0], .03); v, pal, r, m = c; return v - amt * step(reach, .0010, d) + .05 * gauss(d - reach - .002, .0018), pal, r, m
    return f
def bone(p, base=0., root='low', amt=.34):
    """Horn: dark at the root, pale to the edge, faint bands that follow its growth. Matte."""
    b = noise(P3(p.u / .05, p.v / .0045, p.k), 51); c = noise(P3(p.u / .004, p.v / .06, p.k), 52); g = {'low': .5 - p.t, 'high': p.t - .5, 'z': 0 * p.t}[root]
    v = .55 + base + amt * g + .10 * p.N[:, 2] + .020 * b + .022 * c + .10 * p.fade * gauss(p.d, .0018) - .10 * step(-.45, -1., c); return v - shade(p, .34, .24), HORN, full(p, .74), full(p, 0)
def rings(p): v, pal, r, m = mail(p, .0082); return v, MAIL, r, full(p, .35)
def felt(p): v, pal, r, m = cloth(p, CLOTH, .0, folds=.7, across=.045); return v + .10 * (.4 - p.t) + .10 * p.fade * gauss(p.d - .0035, .0014), pal, r, m
S_ = lambda b=0., **k: lambda p: swept(p, b, **k); D = lambda b=0., **k: S_(b, **{**dict(pal=DEEP, streak=.7), **k}); smooth = lambda f, k=.7: lambda p: (soft(p, k), f(p))[1]; dirt = lambda s, p, c: mud(p, c); H = lambda b=0., root='low', amt=.34: lambda p: bone(p, b, root, amt)

TORSO = {'breast': [('glow', .9, 60, (-.42, .24)), ('glow', .6, 50, (.45, .28)), ('dusk', .7, 50, (0, .98)), ('light', 1., 11, (-.18, .72), (-.36, .46), (-.52, .30)), ('light', .8, 9, (.16, .78), (.38, .5), (.55, .32)), ('cut', .5, 1.1, (.30, .62), (.48, .50))], 'back': [('glow', .8, 60, (-.4, .25)), ('glow', .6, 55, (.42, .25)), ('dusk', .7, 50, (0, .98)), ('light', .9, 11, (-.18, .7), (-.42, .4)), ('light', .8, 10, (.2, .74), (.44, .45))], 'cap': [('glow', .8, 35, (0, .3)), ('light', .8, 7, (-.4, .7), (-.1, .4))], 'low': [('light', .6, 6, (-.3, .5), (.3, .5))]}
LEGS = {'hip': [('glow', .8, 65, (.1, .25)), ('dusk', .7, 60, (0, .97)), ('light', 1., 11, (-.45, .75), (-.1, .35)), ('light', .8, 9, (.2, .8), (.5, .45))], 'hip_r': [('glow', .8, 65, (-.1, .25)), ('dusk', .7, 60, (0, .97)), ('light', 1., 11, (.45, .75), (.1, .35)), ('cut', .5, 1.2, (-.4, .5), (-.15, .38))], 'greave': [('glow', .7, 40, (0, .2)), ('dusk', .6, 40, (0, .9)), ('light', .8, 7, (-.25, .8), (-.35, .3))], 'cop': [('glow', .8, 26, (0, .32))]}
HANDS = {'shell': [('glow', .7, 32, (0, .3)), ('dusk', .5, 30, (0, .96)), ('light', .8, 7, (-.3, .8), (-.15, .3))]}
FEET = {'plate': [('light', .7, 6, (-.3, .5), (.3, .5))]}
HEAD = {'skull': [('glow', .8, 40, (-.4, .4)), ('glow', .8, 40, (.4, .4)), ('light', .7, 7, (-.3, .7), (-.5, .35))], 'face': [('light', .8, 6, (-.25, .7), (-.5, .35)), ('cut', .5, 1., (.2, .55), (.42, .4))]}


def plates(s):
    two = lambda a: (a, a + 1)
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([17], [18])}); yield from raised(under(s, L, rings, shirt=0, gore=(21, 22)), .30)
        yield from kit.rows(s, L, TORSO, [('breast', 1, 'body', 'F', smooth(S_(.0)), groove(s, [3, 4, 5])), ('back', 2, 'body', 'B', smooth(S_(.0)), groove(s, [6, 7, 8])), *(('flute', i, 'body', 'F', fluted) for i in (3, 4, 5)), *(('flute', i, 'body', 'B', fluted) for i in (6, 7, 8)), ('waist', 9, 'body', 'R', felt), ('gorget', 10, 'body', 'R', S_(.03, grad=.08)), ('lining', 11, 'body', 'R', D(-.06, grad=.05)), ('collar', 12, 'body', 'R', S_(.02, grad=.08)), ('strap', two(13), 'arm', 'R', rings), ('low', two(15), 'arm', 'C', D(.06)), ('cap', two(17), 'arm', 'C', S_(.03)), ('fin', two(19), 'body', 'S', H(-.05))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([30], [31])}); W = [i for i in range(14, 30) if (i - 14) % 4 < 2]; K = [i for i in range(14, 30) if (i - 14) % 4 > 1]
        yield from kit.rows(s, L, LEGS, [('mail', 0, 'body', 'R', rings), ('front', 1, 'body', 'F', felt), ('tail', two(2), 'body', 'B', felt), ('edge', two(4), 'body', 'B', H(-.04, 'z')), ('inner', two(6), 'body', 'S', D(.02)), ('hip', two(8), 'body', 'S', smooth(S_(.02)), groove(s, W, .005, .14)), ('edge', two(10), 'body', 'F', H(-.02, 'z')), ('edge', two(12), 'body', 'S', H(-.02, 'z')), *(('lip', i, 'body', 'N', lambda p: swept(p, .10, .0, 1., streak=.3)) for i in W), *(('slot', i, 'body', 'N', slit) for i in K), ('greave', two(30), 'leg', 'F', S_(.0), groove(s, [32, 33, 34, 35])), ('flute', two(32), 'leg', 'F', fluted), ('flute', two(34), 'leg', 'F', fluted), ('blade', two(36), 'leg', 'S', H(-.05)), ('cop', two(38), 'leg', 'F', S_(.03, grad=.12), lambda s, p, c: knee(p, c))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 12, GLOVE_), [])]
        yield from kit.rows(s, L, HANDS, [('shell', two(2), 'arm', 'S', S_(.0), groove(s, [4, 5])), ('flute', two(4), 'arm', 'S', fluted), ('blade', two(6), 'arm', 'S', H(-.05)), ('knuckle', two(8), 'arm', 'S', S_(.0, grad=.06), lambda s, p, c: between(p, c)), ('knuckle', two(10), 'arm', 'S', S_(.02, grad=.06), lambda s, p, c: between(p, c)), ('hand', two(12), 'arm', 'S', S_(.02, grad=.10))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([4], [5])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', S_(.0), dirt), ('heel', two(2), 'foot', 'R', D(.0), dirt), ('shaft', two(4), 'foot', 'R', S_(-.02)), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), *(('plate', two(i), 'along', 'U', S_(.02, grad=.08), dirt) for i in (8, 10, 12))])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('skull', 0, 'head', 'F', S_(.02, grad=.10), groove(s, [13], .006, .22)), ('brow', 1, 'head', 'F', D(.04, grad=.06)), ('slit', 2, 'head', 'F', slit), ('face', 3, 'head', 'F', S_(.02, grad=.14)), *(('lip', i, 'head', 'N', lambda p: swept(p, .08, .0, 1., streak=.3)) for i in (4, 5, 8, 9)), *(('slot', i, 'head', 'N', slit) for i in (6, 7, 10, 11)), ('nape', 12, 'head', 'B', S_(-.02, grad=.10)), ('crest', 13, 'head', 'S', H(.10, amt=.30)), ('tail', 14, 'head', 'R', rings)])
