"""Art file for Goat leather: a warm padded coat with rolls of fleece at every opening. Matte tan and brown goat hide, soft cushions between stitched valleys, thick cream fleece, polished horn toggles. Left is the wearer's."""
from softs import *; import kit
TAN = ('#22170d', '#573e24', '#94744a', '#c0a176', '#e6d0ab'); BROWN = ('#140d08', '#33241a', '#5c4533', '#8a6d54', '#bfa287'); WOOL = ('#40352a', '#857662', '#b9ab93', '#ddd2bd', '#f7f0e2'); DARK = ('#0f0a07', '#271c15', '#443328', '#6e5747', '#a28a76'); CLOTH = ('#0e0b09', '#231c17', '#3f342c', '#645549', '#968576'); HORN = ('#2b2016', '#6b5640', '#a8926f', '#d6c4a0', '#f5ead0'); STEEL = ('#17191b', '#3c4043', '#6e7376', '#a5a9aa', '#dddedc'); SOLE = ('#0b0807', '#1d1510', '#362820', '#5c4a3e', '#8c7768')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open goat hide', '#5c4533')
HIDE_IDS = dict(torso=[7, 20, 21], legs=[7, 8], hands=[2, 3, 6, 7, 12, 13], feet=[8, 9], head=[0])
B = lambda b=0., **k: lambda p: hide(p, BROWN, b, **k); D = lambda b=0., **k: lambda p: hide(p, DARK, b, **k); W = lambda b=0.: lambda p: fleece(p, WOOL, b); T = lambda p: horn(p, HORN); C = lambda p: cloth(p, CLOTH, folds=.5); M = lambda p: metal(p, STEEL)
def belt(s, p, c):
    from steel import holes; return holes(p, c)
dirt = lambda s, p, c: mud(p, c)

TORSO = {'front': [('glow', .8, 60, (0, .30)), ('light', .5, 7, (-.5, .60), (-.35, .68)), ('dusk', .6, 45, (0, .97))], 'back': [('glow', .6, 60, (0, .5)), ('dusk', .5, 45, (0, .97))], 'cape': [('glow', .7, 60, (.55, .45)), ('glow', .7, 60, (-.55, .45)), ('light', .5, 14, (.45, .62), (.62, .70)), ('dark', .4, 10, (-.70, .75), (-.55, .80)), ('cut', .6, 1.4, (-.45, .50), (-.36, .62))]}
LEGS = {'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('light', .5, 4, (-.7, .3), (-.5, .35)), ('dark', .8, 6, (.12, .15), (.12, .85)), ('dark', .8, 6, (-.12, .15), (-.12, .85))], 'side_l': [('glow', .7, 55, (0, .45)), ('dusk', .5, 40, (0, .95))], 'side_r': [('glow', .7, 55, (0, .45)), ('light', .5, 9, (-.2, .5), (0, .6)), ('dusk', .5, 40, (0, .95))]}
HANDS = {'guard': [('light', .7, 9, (-.2, .3), (.2, .35)), ('cut', .7, 1.3, (-.2, .6), (.1, .72))], 'strap': [('light', .6, 4, (-.4, .5), (.3, .5))]}
FEET = {'shaft_l': [('light', .6, 14, (.5, .3), (.55, .5)), ('dusk', .5, 35, (0, .95)), ('cut', .6, 1.3, (.45, .55), (.6, .66))], 'shaft_r': [('light', .6, 14, (-.5, .3), (-.55, .5)), ('dusk', .5, 35, (0, .95))], 'panel': [('glow', .8, 30, (0, .35)), ('light', .6, 6, (-.2, .5), (.1, .62))], 'toe': [('light', .9, 10, (-.2, .42), (.2, .45)), ('dark', .5, 5, (-.5, .6), (-.3, .75))], 'vamp': [('light', .5, 8, (-.3, .5), (.3, .5))]}
HEAD = {'hood': [('glow', .7, 45, (.2, .3)), ('light', .5, 8, (-.5, .4), (-.4, .55))]}


def plates(s):
    two = lambda a: (a, a + 1); Q = lambda pal, b=0.: lambda p: quilted(s, p, pal, b)
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([22], [23])}); 
        yield from kit.rows(s, L, TORSO, [('shirt', [0, 1], 'body', 'R', C), ('gore', two(26), 'body', 'S', B(-.05)), ('chest', 2, 'body', 'R', B(-.02)), ('front', 3, 'body', 'F', Q(TAN)), ('back', 4, 'body', 'B', Q(TAN, -.01)), ('side', two(5), 'body', 'S', B(-.05)), ('cape', 7, 'body', 'R', lambda p: hide(p, BROWN, .04, crease=1.2, stitch=True)), ('hem', two(8), 'body', 'N', W()), ('roll', 10, 'body', 'R', W(-.02)), ('roll', 11, 'body', 'R', W(.02)), ('neck', 12, 'body', 'R', B(-.06)), ('toggle', 13, 'body', 'F', T), *(('loop', i, 'body', 'N', D(.04)) for i in (14, 15, 16, 17)), ('sleevetop', two(18), 'arm', 'S', B(-.03)), ('sleeve', two(20), 'arm', 'S', Q(BROWN, .02)), ('fleece', two(22), 'arm', 'S', W()), ('under', two(24), 'arm', 'S', C)])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([1, 16], [2, 17])}); yield from under(s, L, C, trousers=0)
        yield from kit.rows(s, L, LEGS, [('leg', two(1), 'leg', 'R', C), ('mid', 3, 'body', 'F', Q(TAN)), ('cord', 4, 'body', 'F', B(.06)), ('mid', 5, 'body', 'B', Q(TAN)), ('cord', 6, 'body', 'B', B(.06)), ('side', two(7), 'body', 'S', Q(BROWN, .02)), ('hem', two(9), 'body', 'N', W()), ('inner', two(11), 'body', 'S', D(-.05)), ('belt', 13, 'body', 'R', lambda p: leather(p, DARK), belt), ('buckle', 14, 'body', 'F', M), ('tongue', 15, 'body', 'F', M), ('breeches', two(16), 'leg', 'R', lambda p: cloth(p, CLOTH, .02, folds=.7, across=.10))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 2, DARK), [])]
        yield from kit.rows(s, L, HANDS, [('sleeve', two(2), 'arm', 'R', B(-.02)), ('guard', two(4), 'arm', 'S', lambda p: hide(p, TAN, 0., stitch=True)), *(('strap', two(i), 'arm', 'S', D(.05)) for i in (6, 12)), *(('toggle', two(i), 'arm', 'N', T) for i in (8, 14)), *(('loop', two(i), 'arm', 'N', D(.05)) for i in (10, 16)), ('cuff', two(18), 'arm', 'S', W())])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])})
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', B(.04), dirt), ('heel', two(2), 'foot', 'R', B(-.01), dirt), ('vamp', two(4), 'along', 'U', B(.02, stitch=True), dirt), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('shaft', two(8), 'foot', 'R', B(0.)), ('panel', two(10), 'foot', 'F', lambda p: hide(p, TAN, 0., stitch=True)), ('strap', two(12), 'foot', 'R', D(.05)), ('buckle', two(14), 'foot', 'F', M), ('tongue', two(16), 'foot', 'F', M), ('ankle', two(18), 'foot', 'R', D(.04)), ('fleece', two(20), 'foot', 'R', W())])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('hood', 0, 'head', 'R', Q(BROWN, .03)), ('tab', 1, 'head', 'F', B(.05)), ('cord', 2, 'head', 'B', B(.02)), ('cord', 3, 'head', 'U', B(.05)), ('rim', 4, 'head', 'F', W()), ('roll', 5, 'head', 'B', W()), ('lining', 6, 'head', 'R', D(-.08))])
