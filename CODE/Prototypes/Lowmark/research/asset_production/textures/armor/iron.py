"""Art file for Iron: flat bars and slabs, bolted and strapped, mended more than once. Dark forge skin, bright only where edges wear, rust in the corners. Marks as in steel.py; left is the wearer's."""
from kit import *; import kit
IRON = ('#141517', '#36383b', '#64676b', '#9c9d9c', '#d6d2ca'); RUST = ('#1c0f09', '#432414', '#74411f', '#a0673a', '#c79a6c'); STRAP = ('#130c08', '#2c1c12', '#513626', '#836047', '#bb9c80'); DMAIL = ('#0a0a0b', '#1b1c1e', '#3a3b3e', '#737477', '#b0afac'); GLOVE_ = ('#0a0908', '#1a1715', '#302b27', '#574e47', '#8c8076'); SOLE = ('#0f0b08', '#251b14', '#43342a', '#6f5b4b', '#a08c78')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open iron', '#64676b')
HIDE_IDS = dict(torso=[1, 2, 3, 4, 5, 26, 35, 36, 37, 38], legs=[10, 11, 12, 13, 18, 19, 20, 21, 32, 33, 42, 43, 44, 45], hands=[2, 3, 10, 11, 12, 13], feet=[4, 5, 6, 7, 8, 9, 10, 11], head=[0, 1, 2, 14, 21])


def iron(p, base=0., grad=.13, rim=1., flats=1., m=.72):
    """Bar iron worked flat: uneven dull hammer flats and patches of black forge scale; light only on the arrises, broken where nothing rubs."""
    big = p.brush(.055, .075, 3); d1, b2, rnd, _ = cells(P3(p.u / .034, p.v / .040, p.k), 5); flat = step(.02, .22, b2); scale = step(-.1, .9, noise(P3(p.u / .075, p.v / .085, p.k * 1.9), 17) + .25 * noise(P3(p.u / .020, p.v / .020, p.k), 18)) * step(.75, .2, p.N[:, 2]); fine = p.brush(.004, .005, 5)
    v = .52 + base + grad * (.45 - p.t) + .05 * p.N[:, 2] + .035 * big + flats * (.030 * (rnd - .5) - .022 * (1 - flat)) - .075 * scale + .012 * fine
    brk = step(-.75, .45, noise(P3(p.along * .45, p.along * 0, p.k), 8)); point = .60 + .40 * step(.45, 1., p.t)
    v += rim * p.fade * point * (.23 * gauss(p.d, .0016) * (.30 + .70 * brk) + .060 * step(.0075, .0030, p.d) * brk) - rim * p.fade * .045 * gauss(p.d - .0100, .0030) - .15 * gauss(p.dc, .0022) - shade(p, .34, .22)
    r = .56 + .05 * big + .12 * scale - .12 * gauss(p.d, .0035) * brk * rim + .14 * (1 - p.al); return v, IRON, np.maximum(r, .54 + .20 * step(.10, .6, p.N[:, 2])), np.full(len(v), m, F) * (1 - .35 * scale)
def rusty(amt=1., low=.5):
    """Rust starts in corners, under laps and along lower edges, and never covers a whole face."""
    def f(s, p):
        n = noise(P3(p.u / .016, p.v / .013, p.k * 2.7), 23) + .6 * noise(P3(p.u / .005, p.v / .005, p.k), 24); where = .75 * (1 - p.al) + .45 * step(.022, .003, p.d) * step(low, 1., p.t) + .55 * step(.022, .006, p.d) * step(.62, .95, np.abs(p.b)) - .26; return amt * .62 * step(.10, .62, where + .34 * n - .12)
    return stain(f, .44, RUST, .90, .12)
stud = lambda p: (lambda c: (c[0] + .12 + .10 * p.N[:, 2], *c[1:]))(iron(p, rim=.2, flats=0., grad=.18))
block = lambda p: iron(p, base=.03, rim=1.1, flats=.3)
chain = lambda p: (lambda c: (c[0], DMAIL, c[2] + .06, c[3]))(mail(p)); hide = lambda p: leather(p, STRAP, False, .68); shoe = lambda p: leather(p, GLOVE_, False, .72)
def belt(s, p, c):
    from steel import holes; return holes(p, c)
def weld(pts, w=2.2):
    """A mend: a forge-welded crack, slightly raised and duller, crossed by a few filed strokes."""
    def f(s, p, c):
        v, pal, r, m = c; k = stroke(p, 77, pts, w * 1.6); e = stroke(p, 77, [(x + .012, y + .012) for x, y in pts], w * 1.6); return v + .10 * k - .11 * e * (1 - k), pal, r + .1 * k, m
    return f

TORSO = {
 'chest': [('glow', .8, 60, (.05, .22)), ('dent', .9, 14, (.34, .30)), ('cut', .8, 1.5, (.30, .52), (.02, .62)), ('light', .8, 14, (-.55, .50), (-.48, .66)), ('light', .8, 14, (.56, .48), (.50, .66)), ('dusk', .6, 55, (0, .95)), ('cut', .5, 1.2, (-.18, .74), (-.06, .86))],
 'back': [('glow', .8, 65, (0, .42)), ('light', .9, 16, (-.40, .44), (-.30, .66)), ('light', .9, 16, (.40, .44), (.32, .64)), ('dent', .9, 15, (.16, .62)), ('cut', .7, 1.4, (-.24, .56), (-.05, .72)), ('dusk', .6, 55, (0, .96))],
 'belly': [('light', .6, 6, (-.25, .55), (.10, .60)), ('dent', .6, 10, (.38, .5))], 'loin': [('light', .7, 12, (-.30, .5), (-.12, .62)), ('dent', .6, 10, (.3, .45))],
 'yoke': [('light', .7, 12, (-.30, .30), (.12, .26)), ('cut', .6, 1.3, (.10, .52), (.42, .60)), ('glow', .5, 40, (0, .4))], 'patch': [('light', .8, 4, (-.4, .15), (.3, .12)), ('dent', .6, 8, (.1, .6))],
 'collar': [('light', .6, 5, (-.3, .5), (.3, .5))], 'slab_l': [('light', .7, 5, (-.4, .4), (.2, .35))], 'slab_r': [('dent', .7, 8, (0, .5))],
 'box_l': [('dent', 1., 14, (.20, .55)), ('dent', .8, 9, (-.30, .70)), ('light', .9, 12, (-.20, .28), (.25, .30)), ('cut', .7, 1.4, (-.10, .78), (.22, .70)), ('glow', .6, 45, (0, .35))],
 'box_r': [('cut', 1., 1.7, (-.36, .42), (.14, .60)), ('cut', .7, 1.3, (-.20, .60), (.10, .74)), ('light', .9, 12, (-.25, .30), (.20, .28)), ('dent', .8, 10, (.36, .52)), ('glow', .6, 45, (0, .35))],
 'low_l': [('light', .7, 6, (-.2, .80), (.2, .82)), ('dent', .7, 10, (.3, .62))], 'low_r': [('light', .7, 6, (-.2, .82), (.2, .80)), ('cut', .7, 1.3, (-.3, .55), (-.02, .66))], 'strap': [('light', .5, 4, (-.4, .5), (.2, .5))],
}
LEGS = {
 'belt': [('light', .7, 5, (.16, .30), (.30, .34)), ('dark', .8, 6, (.10, .15), (.10, .85)), ('dark', .8, 6, (-.10, .15), (-.10, .85)), ('cut', .5, 1.2, (-.32, .40), (-.27, .62)), ('light', .5, 4, (-.7, .3), (-.5, .35))],
 'front_l': [('light', .8, 14, (-.25, .40), (-.15, .62)), ('cut', .8, 1.5, (-.05, .30), (.24, .50)), ('light', .8, 6, (-.4, .95), (.2, .955)), ('dent', .8, 12, (.25, .74))], 'front_r': [('light', .8, 14, (.10, .35), (.22, .60)), ('dent', .9, 13, (-.20, .60)), ('light', .8, 6, (-.1, .955), (.4, .95)), ('cut', .5, 1.2, (.20, .74), (.40, .82))],
 'rear_l': [('light', .8, 14, (-.2, .55), (.1, .72)), ('dent', .8, 13, (.3, .6)), ('light', .7, 6, (-.3, .95), (.3, .95))], 'rear_r': [('light', .8, 14, (.2, .5), (-.05, .70)), ('cut', .7, 1.4, (-.3, .62), (-.05, .70)), ('light', .7, 6, (-.3, .95), (.3, .95))],
 'hip_l': [('cut', .9, 1.5, (-.15, .44), (.20, .62)), ('light', .8, 7, (-.3, .92), (.3, .92)), ('glow', .6, 50, (0, .4)), ('dent', .7, 11, (.42, .55))], 'hip_r': [('dent', .9, 14, (.10, .55)), ('light', .8, 7, (-.3, .92), (.3, .92)), ('glow', .6, 50, (0, .4))],
 'lap': [('light', .8, 6, (-.4, .94), (.3, .95)), ('dent', .8, 13, (-.30, .60)), ('cut', .6, 1.3, (.15, .45), (.32, .62)), ('glow', .5, 45, (0, .5))], 'seat': [('light', .9, 18, (-.35, .60), (-.12, .68)), ('light', .8, 18, (.15, .64), (.36, .58)), ('light', .8, 6, (-.5, .95), (.5, .95)), ('dent', .8, 13, (.45, .40))],
 'knee_l': [('dent', 1., 12, (-.15, .45)), ('cut', .8, 1.3, (.10, .30), (.35, .52)), ('light', .8, 8, (-.2, .6), (.2, .66))], 'knee_r': [('light', 1., 10, (-.15, .42), (.2, .55)), ('cut', .9, 1.4, (-.35, .62), (-.05, .74)), ('dent', .7, 9, (.3, .35))],
 'bar_l': [('dent', .9, 11, (.10, .34)), ('light', .7, 8, (-.1, .55), (.05, .75)), ('cut', .7, 1.3, (-.35, .46), (.25, .52))], 'bar_r': [('cut', .9, 1.4, (-.3, .28), (.3, .36)), ('light', .7, 8, (.1, .5), (0, .72)), ('dent', .7, 10, (-.1, .80))],
 'tube_l': [('light', .6, 14, (-.2, .25), (-.1, .42)), ('dent', .7, 12, (.3, .4)), ('dusk', .7, 40, (0, .95))], 'tube_r': [('light', .6, 14, (.2, .25), (.15, .45)), ('dent', .7, 12, (-.35, .6)), ('dusk', .7, 40, (0, .95))],
}
HANDS = {'fore_l': [('light', .8, 11, (-.1, .2), (.1, .4)), ('dent', .9, 11, (.2, .55))], 'fore_r': [('cut', .9, 1.4, (-.2, .30), (.14, .45)), ('cut', .6, 1.2, (-.05, .52), (.2, .62)), ('dent', .7, 9, (-.25, .66))], 'back_l': [('light', .7, 7, (-.2, .5), (.2, .55))], 'back_r': [('cut', .8, 1.2, (-.2, .3), (.1, .5)), ('dent', .6, 7, (.25, .6))], 'bar': [('light', .9, 5, (-.6, .5), (.5, .5))]}
HEAD = {'pot': [('glow', .7, 45, (0, .3)), ('dent', .9, 11, (-.42, .30)), ('cut', .8, 1.1, (.28, .22), (.50, .32)), ('light', .6, 8, (.7, .3), (.85, .36)), ('dent', .7, 11, (.92, .55))], 'band': [('light', .7, 4, (.2, .4), (.4, .45)), ('dent', .5, 7, (-.35, .5))], 'spine': [], 'face': [('cut', .8, 1., (.30, .60), (.62, .78)), ('light', .8, 4, (-.3, .93), (.3, .93)), ('dent', .6, 8, (-.55, .62)), ('glow', .4, 25, (.2, .8))], 'guard': [('light', .6, 5, (-.4, .8), (-.1, .84)), ('dent', .6, 9, (.35, .5))]}
FEET = {'toe_l': [('light', .9, 8, (-.2, .4), (.2, .45)), ('dent', .7, 9, (.3, .6))], 'toe_r': [('light', 1., 8, (-.25, .45), (.1, .4)), ('cut', .9, 1.4, (-.2, .55), (.3, .68))], 'bar1': [('light', .7, 5, (-.3, .4), (.3, .4))], 'bar2': [('light', .6, 5, (-.2, .4), (.2, .4))], 'heel_l': [('light', .7, 7, (-.2, .5), (.1, .55))], 'heel_r': [('dent', .8, 9, (.2, .5))]}
dirt = lambda s, p, c: mud(p, c)


def plates(s):
    two = lambda a: (a, a + 1); st = lambda *ids: [i for i in ids]
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([35], [36])}); yield from under(s, L, chain, shirt=0, gore=(47, 48))
        yield from kit.rows(s, L, TORSO, [
            ('belly', 1, 'body', 'F', lambda p: iron(p, grad=.05), rusty()), ('loin', 3, 'body', 'B', lambda p: iron(p, grad=.05), rusty()), ('chest', 2, 'body', 'F', lambda p: (soft(p, .70), iron(p, .015, .16))[1], weld([(.70, .16), (.58, .25), (.52, .30), (.41, .37)]), rusty(.9)), ('back', 4, 'body', 'B', lambda p: (soft(p, .70), iron(p, .015, .14))[1], weld([(-.52, .74), (-.40, .80), (-.36, .90)]), rusty(.9)), ('yoke', 5, 'body', 'B', lambda p: iron(p, .035), rusty(.8)),
            ('patch', 10, 'body', 'F', lambda p: iron(p, -.055, .10, 1.2), rusty(1.2, .2)), ('collar', 26, 'body', 'R', lambda p: iron(p, .01, .08), rusty(.8)), ('slab', two(27), 'body', 'N', lambda p: iron(p, .04), rusty()),
            ('strap', two(14), 'body', 'S', hide), ('strap', two(20), 'body', 'S', hide), *(('block', two(i), 'body', 'S', block) for i in (16, 18, 22, 24)), *(('stud', i, 'body', 'N', stud) for i in (6, 7, 8, 9, 11, 12, 13, *range(29, 35))),
            ('low', two(35), 'arm', 'C', lambda p: iron(p, -.01), rusty(1.1)), ('box', two(37), 'arm', 'C', lambda p: iron(p, .01, .16), rusty(1.1)), *(('stud', two(i), 'arm', 'N', stud) for i in (39, 41, 43, 45))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([42], [43])}); yield from under(s, L, chain, trousers=0)
        yield from kit.rows(s, L, LEGS, [('belt', 1, 'body', 'R', lambda p: leather(p, STRAP), belt), ('buckle', st(2), 'body', 'F', block), ('tongue', 3, 'body', 'F', block), *(('skirt', i, 'body', 'N', chain) for i in (4, 5, 6, 7)), ('inner', two(8), 'body', 'S', lambda p: iron(p, -.06), rusty(1.3)), ('front', two(10), 'body', 'N', iron, rusty(1.1)), ('rear', two(12), 'body', 'N', iron, rusty(1.1)),
            ('hip', two(18), 'body', 'S', lambda p: iron(p, .01, .15), rusty()), ('lap', 20, 'body', 'F', lambda p: iron(p, .02), rusty()), ('seat', 21, 'body', 'B', lambda p: iron(p, .02), weld([(.55, .25), (.62, .42), (.56, .56)]), rusty()), ('hanger', two(22), 'body', 'N', lambda p: leather(p, STRAP, True, .64)), ('hanger', two(26), 'body', 'N', lambda p: leather(p, STRAP, True, .64)), *(('stud', two(i), 'body', 'N', stud) for i in (14, 16, 24, 28)),
            ('strap', two(30), 'leg', 'B', hide), ('knee', two(32), 'leg', 'N', lambda p: iron(p, .025), rusty()), *(('stud', two(i), 'leg', 'N', stud) for i in (34, 36, 38, 40)), ('tube', two(42), 'leg', 'B', lambda p: iron(p, -.02), rusty(1.1)), ('bar', two(44), 'leg', 'F', lambda p: iron(p, .03), rusty()), ('strap', two(46), 'leg', 'B', hide), ('strap', two(52), 'leg', 'B', hide), *(('block', two(i), 'leg', 'N', block) for i in (48, 50, 54, 56))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, 12, GLOVE_), [])]
        yield from kit.rows(s, L, HANDS, [('fore', two(2), 'arm', 'S', lambda p: iron(p, .01, .14), rusty()), ('strap', two(4), 'arm', 'S', hide), ('block', two(6), 'arm', 'S', block), ('back', two(10), 'arm', 'S', iron, rusty(.8)), ('bar', two(12), 'arm', 'S', lambda p: iron(p, .03), rusty(.7)), *(('stud', two(i), 'arm', 'N', stud) for i in (8, 14, 16))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([4, 10], [5, 11])})
        yield from kit.rows(s, L, FEET, [('shoe', two(0), 'foot', 'R', shoe), ('shoe', two(2), 'foot', 'R', chain), ('toe', two(4), 'along', 'U', lambda p: iron(p, .01), dirt, rusty()), ('bar1', two(6), 'along', 'U', iron, dirt, rusty()), ('bar2', two(8), 'along', 'U', iron, dirt, rusty()), ('heel', two(10), 'foot', 'B', iron, dirt, rusty()), ('sole', two(12), 'foot', 'R', lambda p: sole(p, SOLE))])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('pot', 0, 'head', 'F', lambda p: (soft(p, .75), iron(p, 0., .12))[1], rusty(.8)), ('band', 1, 'head', 'R', lambda p: iron(p, .035, .05), rusty(.8)), ('spine', 2, 'head', 'N', lambda p: iron(p, .045, .08), rusty(.6)), ('lug', (9, 10), 'head', 'N', block), ('slit', 13, 'head', 'F', slit), ('face', 14, 'head', 'F', lambda p: iron(p, .02, .15), rusty(.8)), ('guard', 21, 'head', 'B', lambda p: iron(p, .0, .10), rusty()), ('chain', 26, 'head', 'R', chain), *(('stud', i, 'head', 'N', stud) for i in (3, 4, 5, 6, 7, 8, 11, 12, *range(15, 21), *range(22, 26)))])
