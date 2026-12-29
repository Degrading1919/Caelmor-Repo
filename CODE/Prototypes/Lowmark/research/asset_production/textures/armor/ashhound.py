"""Art file for Ash hound pelt: one ragged gray pelt thrown over a lean, strapped hunter. Fur in big pointed clumps, nearly black at the root and pale at the tip; ash lying on upper surfaces only; close dark leather and a few dull iron plates. Left is the wearer's."""
from softs import *; import kit
PELT = ('#100e0d', '#35312e', '#6b6560', '#a49d95', '#dcd6cc'); VEST = ('#0b0908', '#1f1b19', '#3a3330', '#625853', '#978c85'); STRAP = ('#120b08', '#2b1e17', '#513c30', '#7e6353', '#b39a89'); HOOD = ('#0c0b0b', '#23211f', '#413e3b', '#6b6762', '#a09b94'); CLOTH = ('#0d0a09', '#211b18', '#3b332e', '#5f544d', '#91857d'); SLATE = ('#0a0c0c', '#1c201f', '#353c3a', '#5a6260', '#8d9592'); IRON = ('#161514', '#3a3836', '#6a6763', '#a09c96', '#d8d4cc'); ASH = ('#3a3734', '#6b6660', '#99938b', '#c0bab0', '#e2ddd4'); GLOVE_ = ('#0f0a07', '#271a13', '#453125', '#6f5545', '#a28875'); SOLE = ('#0b0807', '#1d1510', '#362820', '#5c4a3e', '#8c7768')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open ash hound leather', '#3a3330')
WOMAN = dict(torso=lambda i: i + (i > 0))      # her shirt is one part where his is two: his numbers from the second part on
HIDE_IDS = dict(torso=[2, 3], legs=[7, 9], hands=[2, 3], feet=[8, 9], head=[0])
V = lambda b=0., **k: lambda p: hide(p, VEST, b, **{**dict(crease=.8, r=.66), **k}); S = lambda b=0., **k: lambda p: hide(p, STRAP, b, **{**dict(crease=.6, r=.66), **k}); C = lambda b=0.: lambda p: cloth(p, CLOTH, b, folds=.6, across=.10); I = lambda p: metal(p, IRON, 0., .60, .62); B = lambda p: metal(p, IRON, .06, .50, .7)
settle = wear(lambda s, p: .34 * step(.30, .95, p.N[:, 2] + .25 * noise(p.P / .060, 71)) * step(.35, .7, p.al), ASH, .52, .97)
def pelt(s, down=(0., 0., -1.), amt=.42, base=0.):
    def f(p): v, pal, r, m = fur(p, PELT, base, .045, down, .5); return v + tips(s, p, amt), pal, r, m
    return f
def knee(p):
    """The plate's top rim faces the sun when the knee bends: kept dark and dull there."""
    v, pal, r, m = I(p); k = step(.35, .75, p.N[:, 2]); return v - .30 * k, pal, r + .25 * k, m * (1 - .8 * k)
def belt(s, p, c):
    from steel import holes; return holes(p, c)
dirt = lambda s, p, c: mud(p, c)

TORSO = {'front': [('glow', .6, 50, (.35, .40)), ('light', .6, 13, (-.3, .72), (-.2, .82)), ('cut', .7, 1.4, (.40, .55), (.52, .66)), ('dusk', .5, 45, (0, .97))], 'back': [('glow', .5, 50, (0, .7))], 'over': [('light', .6, 9, (-.2, .4), (.1, .5))]}
LEGS = {'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('light', .5, 4, (-.7, .3), (-.5, .35)), ('dark', .8, 6, (.12, .15), (.12, .85)), ('dark', .8, 6, (-.12, .15), (-.12, .85))], 'slant': [('light', .7, 5, (.3, .5), (.45, .6)), ('light', .6, 5, (-.6, .3), (-.4, .4))], 'panel': [('glow', .6, 40, (0, .35)), ('cut', .6, 1.4, (.1, .4), (.3, .5))], 'tab': [('light', .6, 6, (-.3, .5), (-.1, .7))]}
HANDS = {'sleeve': [('light', .5, 9, (-.1, .4), (.1, .55))], 'plate_l': [('light', .8, 5, (-.3, .3), (.2, .35)), ('dent', .7, 8, (.1, .6))], 'plate_r': [('cut', .8, 1.3, (-.2, .3), (.15, .55)), ('light', .8, 5, (-.2, .8), (.3, .8))], 'back': [('light', .6, 6, (-.2, .5), (.2, .5))]}
FEET = {'shaft_l': [('light', .6, 12, (-.5, .5), (-.45, .65)), ('dusk', .5, 35, (0, .96))], 'shaft_r': [('cut', .7, 1.4, (.4, .5), (.55, .62)), ('dusk', .5, 35, (0, .96))], 'plate_l': [('light', .8, 7, (-.2, .3), (.1, .4)), ('dent', .8, 9, (.2, .6)), ('cut', .6, 1.2, (-.3, .6), (-.1, .72))], 'plate_r': [('light', .8, 7, (-.1, .3), (.2, .4)), ('cut', .9, 1.4, (-.2, .45), (.2, .66))], 'toe': [('light', .9, 10, (-.2, .42), (.2, .45)), ('cut', .6, 1.3, (.2, .6), (.4, .7))], 'vamp': [('light', .6, 8, (-.3, .5), (.3, .5))]}
HEAD = {'hood': [('glow', .7, 45, (.2, .3)), ('light', .5, 9, (-.45, .45), (-.38, .58))]}


def plates(s):
    two = lambda a: (a, a + 1)
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([15], [16])})
        yield from kit.rows(s, L, TORSO, [('shirt', [0, 1], 'body', 'R', C()), ('back', 2, 'body', 'B', V()), ('front', 3, 'body', 'F', V(.02)), *(('seam', i, 'body', 'F', V(.06)) for i in (4, 5, 6)), ('mantle', 7, 'body', 'R', pelt(s, base=-.12), settle), ('neck', 8, 'body', 'R', lambda p: cloth(p, HOOD, -.05)), ('cowl', 9, 'body', 'R', lambda p: cloth(p, HOOD, .02, folds=.8), settle), ('knot', [10, 11], 'body', 'F', S(.03)), ('tail', 12, 'body', 'F', S()), ('tail', 13, 'body', 'F', S()), ('strap', 14, 'body', 'F', S(.02, stitch=True)), ('sleeve', two(15), 'arm', 'S', C(.02)), ('over', (17, None), 'arm', 'S', V(.03, stitch=True))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([1, 15], [2, 16])}); yield from under(s, L, C(), trousers=0); P = pelt(s, amt=.45, base=-.04)
        yield from kit.rows(s, L, LEGS, [('leg', two(1), 'leg', 'R', C()), ('cloth', 3, 'body', 'F', lambda p: cloth(p, SLATE, folds=.6)), ('tab', 4, 'body', 'F', V(.03, stitch=True)), ('cloth', 5, 'body', 'B', lambda p: cloth(p, SLATE, folds=.6)), ('tab', 6, 'body', 'B', V(.03, stitch=True)), ('panel', (7, 9), 'body', 'S', V(.01)), ('fur', (8, 10), 'body', 'S', P), ('belt', 11, 'body', 'R', lambda p: leather(p, STRAP), belt), ('buckle', 12, 'body', 'F', B), ('tongue', 13, 'body', 'F', B), ('slant', 14, 'body', 'R', S(.02, stitch=True)), ('breeches', two(15), 'leg', 'R', C(.02))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 20, GLOVE_), [])]
        yield from kit.rows(s, L, HANDS, [('sleeve', two(2), 'arm', 'R', V(.02)), ('plate', two(4), 'arm', 'S', I), ('plate', two(6), 'arm', 'S', I), *(('strap', two(i), 'arm', 'S', S(.03)) for i in (8, 14)), *(('buckle', two(i), 'arm', 'N', B) for i in (10, 12, 16, 18)), ('back', two(20), 'arm', 'S', V(.03, stitch=True))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', S(-.01), dirt), ('heel', two(2), 'foot', 'R', S(-.04), dirt), ('vamp', two(4), 'along', 'U', S(-.02, stitch=True), dirt), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('shaft', two(8), 'foot', 'R', V(.02)), ('seam', two(10), 'foot', 'B', V(.07)), ('plate', two(12), 'foot', 'F', knee), *(('strap', two(i), 'foot', 'R', S(.02)) for i in (14, 16, 26)), *(('buckle', two(i), 'foot', 'N', B) for i in (18, 20, 22, 24))])
    else:
        L = Lines(s, {}); lin = lambda p: cloth(p, HOOD, -.12)
        yield from kit.rows(s, L, HEAD, [('hood', 0, 'head', 'R', lambda p: cloth(p, HOOD, .02, folds=.35, across=.12), settle), ('seam', 1, 'head', 'N', lambda p: cloth(p, HOOD, .06, folds=0)), ('rim', 2, 'head', 'F', lambda p: cloth(p, HOOD, .04, folds=.2)), ('lining', 3, 'head', 'R', lin), ('lining', 4, 'head', 'R', lin)])
