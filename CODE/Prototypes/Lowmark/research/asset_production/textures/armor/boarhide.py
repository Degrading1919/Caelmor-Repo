"""Art file for Boarhide: a few thick slabs of hide joined with stitches as big as a hand. Broad creases, scuffed faces, pale cut edges, stiff yellow-brown bristles; the stitches are the brightest thing on it. Left is the wearer's."""
from softs import *; import kit
HIDE_ = ('#150d08', '#33221a', '#614637', '#8f6f59', '#c0a48c'); RAW = ('#3d2b1c', '#735a40', '#a08463', '#c6ad88', '#e8d8ba'); LACE = ('#3a2a18', '#7d6442', '#b4986c', '#dac59c', '#f6ead0'); BRIST = ('#1a120b', '#463524', '#7d6446', '#b3976d', '#e2cfa8'); GREEN = ('#0c0e09', '#1f2219', '#3b3f31', '#62674f', '#979b80'); DARK = ('#0f0a07', '#271c15', '#443328', '#6e5747', '#a28a76'); CLOTH = ('#0e0a08', '#231a15', '#3f3129', '#645045', '#968172'); COPPER = ('#1f0f08', '#532e1c', '#945f40', '#c79068', '#f0c7a4'); SOLE = ('#0b0807', '#1d1510', '#362820', '#5c4a3e', '#8c7768')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open boarhide', '#614637')
WOMAN = dict(torso=lambda i: i + (i > 0))      # her shirt is one part where his is two: his numbers from the second part on
HIDE_IDS = dict(torso=[2, 5, 10], legs=[6, 7], hands=[4, 5, 10, 11, 12, 13], feet=[8, 9], head=[0])
H = lambda b=0., **k: lambda p: hide(p, HIDE_, b, **{**dict(crease=1.3, rub=.7, r=.70), **k}); D = lambda b=0., **k: lambda p: hide(p, DARK, b, **k); X = lambda p: hide(p, LACE, .06, grain=.6, crease=.4, rub=.9, r=.80); G = lambda p: cloth(p, GREEN, .01, folds=.7, across=.07); C = lambda p: cloth(p, CLOTH, .02, folds=.7, across=.10); M = lambda p: metal(p, COPPER); E = cut_edge(RAW)
def lost(s, p, c):
    """Behind the shoulder blades the shirt can come through the cape in casting: there it wears the cape's color."""
    k = step(.03, .06, p.P[:, 1]) * step(1.17, 1.20, p.P[:, 2]) * step(.24, .20, np.abs(p.P[:, 0])); v, pal, r, m = hide(p, HIDE_, .03, crease=0., rub=0.); return [(k, (np.maximum(v, .47), pal, r, m), [])]
def belt(s, p, c):
    from steel import holes; return holes(p, c)
def pull(at, r=.030):
    """Hide drawn in around a big stitch: short dark folds pointing at it."""
    def f(s, p, c):
        v, pal, ro, m = c
        for x, y in at: dx, dy = p.u - x * p.w, p.v - y * p.h; d = np.hypot(dx, dy); a = np.arctan2(dy, dx); v = v - ~p.back * step(r * 1.6, r * .7, d) * (.05 + .06 * np.sin(a * 7 + 2 * noise(p.P / .02, 67)))
        return v, pal, ro, m
    return f
dirt = lambda s, p, c: mud(p, c)

TORSO = {'front': [('glow', .8, 60, (.1, .25)), ('light', .8, 16, (-.55, .40), (-.40, .55)), ('cut', .9, 1.8, (.30, .30), (.52, .44)), ('cut', .6, 1.4, (.36, .27), (.55, .39)), ('dusk', .6, 45, (0, .97))], 'back': [('glow', .7, 60, (0, .5)), ('cut', .7, 1.6, (-.4, .5), (-.2, .62))], 'cape': [('glow', .7, 60, (.50, .45)), ('glow', .7, 60, (-.50, .45)), ('light', .8, 16, (.42, .60), (.56, .70)), ('light', .8, 16, (-.60, .66), (-.46, .60)), ('cut', .9, 1.8, (-.36, .52), (-.28, .70)), ('cut', .8, 1.6, (.20, .55), (.27, .68))]}
LEGS = {'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('light', .5, 4, (-.7, .3), (-.5, .35)), ('dark', .8, 6, (.12, .15), (.12, .85)), ('dark', .8, 6, (-.12, .15), (-.12, .85))], 'slab_l': [('glow', .7, 50, (0, .4)), ('light', .8, 15, (-.3, .65), (-.1, .75)), ('cut', .9, 1.7, (.1, .45), (.35, .62))], 'slab_r': [('glow', .7, 50, (0, .4)), ('cut', .9, 1.8, (-.3, .40), (-.05, .66)), ('light', .8, 15, (.2, .55), (.35, .70))]}
HANDS = {'slab_l': [('glow', .7, 35, (0, .4)), ('cut', .8, 1.5, (-.2, .3), (.05, .5))], 'slab_r': [('glow', .7, 35, (0, .4)), ('light', .7, 11, (.1, .5), (.25, .7))], 'collar': [('light', .7, 7, (-.3, .3), (.3, .3)), ('cut', .7, 1.4, (.1, .4), (.3, .6))], 'back': [('light', .7, 6, (-.2, .5), (.2, .5))]}
FEET = {'shaft_l': [('glow', .6, 35, (0, .3)), ('light', .8, 14, (-.5, .4), (-.4, .55)), ('cut', .8, 1.6, (.45, .45), (.62, .60)), ('dusk', .6, 35, (0, .96))], 'shaft_r': [('glow', .6, 35, (0, .3)), ('cut', .8, 1.6, (-.5, .5), (-.3, .62)), ('light', .8, 14, (.45, .4), (.55, .55)), ('dusk', .6, 35, (0, .96))], 'toe': [('light', 1., 11, (-.2, .42), (.2, .45)), ('cut', .7, 1.4, (.2, .6), (.4, .72))], 'vamp': [('light', .6, 8, (-.3, .5), (.3, .5))]}
HEAD = {'hood': [('glow', .7, 45, (.2, .3)), ('light', .7, 11, (-.45, .4), (-.36, .55)), ('cut', .8, 1.4, (.35, .45), (.5, .62))]}


def plates(s):
    two = lambda a: (a, a + 1)
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([160], [161])}); yield bristles(s, range(14, 86), BRIST, (0, .04, 1.45), base=-.03); yield bristles(s, range(86, 154), BRIST, (0, .04, 1.45), base=.05)
        yield from kit.rows(s, L, TORSO, [('shirt', [0, 1], 'body', 'R', G, lost), ('back', 2, 'body', 'B', H(0.), E), ('side', two(3), 'body', 'S', H(-.07), E), ('front', 5, 'body', 'F', H(.02), pull([(0, .39), (0, .72)]), E), *(('lace', i, 'body', 'N', X) for i in (6, 7, 8, 9, 11, 12, 158, 159)), ('cape', 10, 'body', 'R', H(.03), E), ('bed', 13, 'body', 'R', lambda p: hide(p, BRIST, -.14, crease=.3)), ('neck', 154, 'body', 'R', H(-.05)), ('cowl', 155, 'body', 'R', H(-.04)), ('tab', 156, 'body', 'F', H(.02)), ('tabrim', 157, 'body', 'F', lambda p: hide(p, RAW, .02, crease=.4)), ('sleeve', two(160), 'arm', 'S', G, lost), ('under', two(162), 'arm', 'S', C)])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([1, 19], [2, 20])}); yield from under(s, L, C, trousers=0)
        yield from kit.rows(s, L, LEGS, [('leg', two(1), 'leg', 'R', C), ('skirt', 3, 'body', 'R', G), ('tab', 4, 'body', 'F', H(-.02), E), ('tab', 5, 'body', 'B', H(-.02), E), ('slab', two(6), 'body', 'S', H(.02), E), *(('lace', i, 'body', 'N', X) for i in range(8, 16)), ('belt', 16, 'body', 'R', lambda p: leather(p, HIDE_), belt), ('buckle', 17, 'body', 'F', M), ('tongue', 18, 'body', 'F', M), ('breeches', two(19), 'leg', 'R', C)])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 22, DARK), [])]
        yield from kit.rows(s, L, HANDS, [('sleeve', two(2), 'arm', 'R', C), ('slab', two(4), 'arm', 'S', H(.0), E), *(('strap', two(i), 'arm', 'N', D(.03)) for i in (6, 8)), ('collar', two(10), 'arm', 'S', H(.03), E), ('collar', two(12), 'arm', 'S', H(.03), E), *(('lace', two(i), 'arm', 'N', X) for i in (14, 16, 18, 20)), ('back', two(22), 'arm', 'S', H(.02), E)])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])}); yield bristles(s, [*range(22, 52), *range(82, 110)], BRIST, (.15, .05, .45), out=2.5); yield bristles(s, [*range(52, 82), *range(110, 138)], BRIST, (-.15, .05, .45), out=2.5)
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', H(.03), dirt), ('heel', two(2), 'foot', 'R', H(0.), dirt), ('vamp', two(4), 'along', 'U', H(.01), dirt), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('shaft', two(8), 'foot', 'R', H(.01), E), *(('lace', two(i), 'foot', 'N', X) for i in (10, 12, 14, 16)), ('ankle', two(18), 'foot', 'R', D(.04)), ('bed', two(20), 'foot', 'R', lambda p: hide(p, BRIST, -.14, crease=.3))])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('hood', 0, 'head', 'R', H(.02)), ('seam', 1, 'head', 'N', H(.04)), *(('lace', i, 'head', 'N', X) for i in (2, 3, 4, 5)), ('rim', 6, 'head', 'F', lambda p: hide(p, RAW, -.02, crease=.5)), ('lining', 7, 'head', 'R', D(-.08)), ('lining', 8, 'head', 'R', D(-.08))])
