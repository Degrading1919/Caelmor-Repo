"""Art file for Copper: a few plump, hammered domes tied over a leather jerkin. Broad thumb-sized dimples, polished rolled rims, a little verdigris only where water sits. Marks as in steel.py; left is the wearer's."""
from kit import *; import kit
COPPER = ('#25110b', '#653423', '#a9623f', '#dc9b70', '#f7d6b4'); VERD = ('#142019', '#2d473b', '#567a68', '#87a795', '#bfd2c3'); JERKIN = ('#140b06', '#30190d', '#5a3620', '#8a5d3f', '#c0946f'); RAW = ('#2a180d', '#61401f', '#a07844', '#cfac74', '#efdcae'); QUILT = ('#0f0c0a', '#27211c', '#463d35', '#6f645a', '#a59a8d'); SOLE = ('#0f0a07', '#23180f', '#3f2e22', '#69533f', '#9a8370')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open copper', '#a9623f')
HIDE_IDS = dict(torso=[6, 7, 8, 9, 13, 14, 17, 18, 21, 22], legs=[7, 8, 11, 12, 15, 20, 21, 22, 23], hands=[8, 9, 18, 19], feet=[8, 9], head=[0, 3, 5])


def copper(p, base=0., grad=.15, dimple=1., size=.030, rim=.6, m=.80):
    """Hammered copper: shallow dimples, each darker at its top and lit at its bottom, with soft bright ridges between; warm and only half polished."""
    d1, b2, rnd, w = cells(P3(p.u / size + .25 * noise(P3(p.u / .05, p.v / .05, p.k), 14), p.v / (size * .92), p.k), 5, .7); big = p.brush(.06, .08, 3); keep = dimple * step(.004, .016, p.d) * step(-.2, .3, .45 + big)
    v = .53 + base + grad * (.45 - p.t) + .11 * p.N[:, 2] + .040 * big + .010 * p.brush(.004, .005, 5) + keep * (-.200 * w[:, 1] * step(.70, .15, d1) + .050 * (rnd - .5) + .018 * gauss(b2, .22) - .035 * step(.55, .0, d1))
    v += rim * p.fade * (.15 * gauss(p.d, .0020) + .05 * step(.008, .003, p.d)) - .04 * rim * gauss(p.d - .011, .0035) - .14 * gauss(p.dc, .0024) - shade(p, .36, .22)
    r = .50 + .05 * big + .18 * (1 - p.al); return v, COPPER, np.maximum(r, .50 + .14 * step(.2, .85, p.N[:, 2])), np.full(len(v), m, F)
def roll(p, base=.06):
    """A rolled edge: rubbed smooth and bright on top of the curve, dirt where it meets the plate."""
    v = .56 + base + .16 * p.N[:, 2] + .05 * noise(P3(p.along / 3., p.along * 0, p.k), 8) + .03 * noise(p.P / .03, 9) - shade(p, .50, .22); return v, COPPER, np.maximum(.42 + .06 * noise(p.P / .04, 10) + .2 * (1 - p.al), .42 + .14 * step(.3, .9, p.N[:, 2])), np.full(len(v), .82, F)
def green(amt=1.):
    """Verdigris: thin, cool, only in laps and beside the rolls."""
    def f(s, p):
        n = noise(p.P / .020, 23) + .6 * noise(p.P / .007, 24); return amt * .50 * step(.16, .70, .95 * (1 - p.al) + .55 * (1 - p.ao) + .30 * step(.014, .004, p.d) + .26 * n - .30)
    return stain(f, .50, VERD, .88, .15)
def inside(s, p, c): k = step(.13, .09, s.K[p.i][:, 0]); return c[0] - .24 * k, c[1], c[2] + .2 * k, c[3]
def quilt(p, w=.030):
    """Padded cloth: upright channels with a stitched groove between, a little puckered."""
    a = p.u / w + .06 * noise(P3(p.u / .04, p.v / .05, p.k), 21); f = np.abs(a - np.round(a)) * 2; st = p.v / .009; st = np.abs(st - np.round(st)) * 2; v = .50 + .10 * p.N[:, 2] + .09 * step(0, .8, f) - .20 * gauss(f, .13) + .05 * gauss(f, .30) * (st - .5) + .05 * p.brush(.05, .10, 4) + .014 * p.brush(.004, .004, 9) - shade(p, .34, .24); return v, QUILT, np.full(len(v), .93, F), np.zeros(len(v), F)
def hide(p, base=0., stitch=False): c = leather(p, JERKIN, stitch, .66); return c[0] + base, *c[1:]
def raw(p): v = .56 + .16 * p.N[:, 2] + .10 * np.sin(p.along * 55) * .3 + .05 * noise(p.P / .008, 6) - shade(p, .45, .2); return v, RAW, np.full(len(v), .78, F), np.zeros(len(v), F)
def seams(xs):
    """Jerkin panels: a sewn seam at each place across."""
    def f(s, p, c):
        v, pal, r, m = c
        for x in xs: d = np.abs(p.u - x * p.w); a = p.v / .010; a = a - np.floor(a); v = v - .15 * gauss(d, .0014) + .06 * gauss(d - .0035, .0018) + .17 * gauss(d - .0062, .0011) * step(.1, .2, a) * step(.72, .62, a)
        return v, pal, r, m
    return f

TORSO = {
 'disc': [('glow', .9, 40, (.25, .25)), ('light', .7, 7, (-.15, .82), (.20, .84)), ('cut', .8, 1.2, (-.50, .34), (-.20, .52)), ('dent', .7, 9, (.38, .66))], 'back': [('glow', .9, 60, (0, .28)), ('light', .8, 14, (-.45, .35), (-.32, .58)), ('light', .8, 14, (.45, .35), (.32, .56)), ('cut', .7, 1.3, (.10, .48), (.34, .58)), ('dusk', .6, 50, (0, .95))],
 'front': [('light', .7, 16, (-.62, .40), (-.55, .62)), ('light', .7, 16, (.62, .40), (.55, .60)), ('dark', .7, 10, (-.35, .55), (.35, .55)), ('cut', .5, 1.2, (.45, .70), (.32, .80)), ('dusk', .6, 45, (0, .97))], 'rear': [('dusk', .6, 45, (0, .95)), ('light', .6, 14, (-.3, .82), (.2, .84))],
 'cap_l': [('glow', .9, 45, (0, .30)), ('dent', 1., 14, (.25, .55)), ('light', .8, 10, (-.3, .35), (0, .28))], 'cap_r': [('glow', .9, 45, (0, .30)), ('cut', 1., 1.5, (-.30, .40), (.05, .58)), ('light', .8, 10, (.1, .28), (.35, .36)), ('dent', .7, 9, (.3, .7))], 'collar': [('light', .6, 6, (-.3, .5), (.3, .5))],
}
LEGS = {
 'belt': [('light', .6, 5, (-.6, .4), (-.35, .45)), ('light', .6, 5, (.3, .4), (.6, .4)), ('dark', .7, 8, (-.05, .2), (.05, .8))], 'tab': [('dusk', .8, 30, (0, .95)), ('light', .5, 6, (0, .4), (.05, .7)), ('cut', .5, 1.2, (-.3, .5), (.1, .6))],
 'pet2_l': [('cut', .9, 1.5, (-.15, .60), (.22, .72)), ('glow', .7, 50, (.1, .62)), ('light', .7, 10, (-.2, .88), (.15, .90))], 'pet2_r': [('glow', .7, 50, (-.1, .62)), ('dent', .9, 14, (.18, .72)), ('light', .7, 10, (-.15, .90), (.2, .88))], 'pet1_l': [('glow', .8, 50, (0, .45)), ('dent', .8, 12, (-.25, .66))], 'pet1_r': [('glow', .8, 50, (0, .45)), ('cut', .8, 1.4, (-.25, .55), (.05, .68))],
 'tail': [('glow', .9, 60, (0, .35)), ('light', .9, 18, (-.35, .58), (-.10, .68)), ('light', .8, 18, (.12, .66), (.38, .56)), ('cut', .6, 1.3, (.30, .30), (.48, .42))], 'knee_l': [('light', 1., 10, (-.15, .42), (.15, .45)), ('cut', .8, 1.3, (.2, .58), (.45, .68))], 'knee_r': [('light', 1., 10, (-.1, .45), (.2, .42)), ('dent', .8, 8, (-.35, .62))],
 'shin_l': [('glow', .7, 40, (0, .25)), ('light', .7, 7, (-.05, .30), (0, .55)), ('dent', .8, 11, (.25, .55)), ('dusk', .7, 40, (0, .97))], 'shin_r': [('glow', .7, 40, (0, .28)), ('light', .7, 7, (.05, .25), (.02, .5)), ('cut', .8, 1.4, (-.25, .45), (0, .52)), ('dusk', .7, 40, (0, .97))],
}
HANDS = {'fore_l': [('glow', .8, 40, (0, .35)), ('dent', .9, 11, (.2, .5)), ('light', .7, 9, (-.2, .25), (.1, .3))], 'fore_r': [('glow', .8, 40, (0, .35)), ('cut', 1., 1.5, (-.2, .35), (.15, .52)), ('light', .7, 9, (-.1, .28), (.2, .25))], 'back_l': [('light', .8, 7, (-.2, .4), (.2, .45))], 'back_r': [('light', .8, 7, (-.2, .4), (.2, .45)), ('cut', .7, 1.1, (-.2, .6), (.15, .7))]}
HEAD = {'dome': [('glow', .9, 45, (.1, .32)), ('dent', .8, 10, (-.35, .5)), ('cut', .8, 1.2, (.25, .55), (.45, .66)), ('light', .7, 9, (.70, .45), (.85, .52))], 'brim': [('light', .8, 6, (-.4, .5), (-.1, .55)), ('light', .8, 6, (.4, .5), (.6, .5))], 'face': [('light', .8, 6, (0, .12), (0, .3)), ('dent', .6, 8, (-.4, .72)), ('cut', .7, 1., (.25, .66), (.45, .76)), ('dusk', .5, 25, (0, .1))], 'drape': [('dusk', .6, 40, (0, .95))]}
FEET = {'toe_l': [('light', 1., 9, (-.2, .4), (.2, .42)), ('dent', .7, 8, (.3, .6))], 'toe_r': [('light', 1., 9, (-.2, .42), (.2, .4)), ('cut', .9, 1.4, (-.25, .55), (.2, .62))], 'boot_l': [('light', .6, 8, (-.1, .45), (.2, .5)), ('dusk', .7, 30, (0, .95))], 'boot_r': [('light', .6, 8, (-.2, .5), (.1, .45)), ('dusk', .7, 30, (0, .95))]}
dirt = lambda s, p, c: mud(p, c)


def plates(s):
    two = lambda a: (a, a + 1); rolls = lambda ids, line: [('roll', i, line, 'N', roll, green(.8)) for i in ids]
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([21], [22])}); yield from under(s, L, quilt, shirt=0, gore=(28, 29))
        yield from kit.rows(s, L, TORSO, [('rear', 1, 'body', 'B', hide, seams((-.55, .55))), ('front', 2, 'body', 'F', lambda p: (soft(p, .7), hide(p, .02))[1], seams((-.50, .50))), ('raw', 3, 'body', 'F', raw), ('raw', 4, 'body', 'F', raw), ('seam', 5, 'body', 'F', lambda p: hide(p, -.25)), ('disc', 6, 'body', 'F', lambda p: copper(p, .02, .10, size=.026), green(.9)), ('back', 7, 'body', 'B', lambda p: (soft(p, .75), copper(p, .02))[1], green()), *rolls((8, 9), 'body'), ('collar', 10, 'body', 'R', lambda p: copper(p, 0., .06, size=.024), green()), *rolls((11, 12), 'body'),
            ('lame', two(13), 'arm', 'C', lambda p: copper(p, -.02, .05, .7, .024), inside, green()), ('lame', two(17), 'arm', 'C', lambda p: copper(p, -.02, .05, .7, .024), inside, green()), ('cap', two(21), 'arm', 'C', lambda p: copper(p, .02, .18), green(.9)), ('lining', two(23), 'arm', 'N', lambda p: copper(p, -.26, 0., .3, rim=0.)), *(('roll', two(i), 'arm', 'N', roll, green(.8)) for i in (15, 19, 25)), ('yoke', 27, 'body', 'R', lambda p: hide(p, -.04))])
    elif s.slot == 'legs':
        L = Lines(s, {'leg': ([22], [23])}); yield from under(s, L, quilt, trousers=0)
        yield from kit.rows(s, L, LEGS, [('belt', 1, 'body', 'R', lambda p: hide(p, .02, True)), *(('raw', i, 'body', 'F' if i < 4 else 'B', raw) for i in (2, 3, 4, 5)), ('tab', 6, 'body', 'F', lambda p: hide(p, 0., True)), ('pet2', two(7), 'body', 'S', copper, inside, green()), ('pet1', two(11), 'body', 'S', lambda p: copper(p, .015), inside, green()), ('tail', 15, 'body', 'B', lambda p: copper(p, .02), inside, green(.9)), *rolls((9, 10, 13, 14, 16, 17), 'body'),
            ('strap', two(18), 'leg', 'B', hide), ('knee', two(20), 'leg', 'N', lambda p: copper(p, .03, .16, size=.024), green()), ('shin', two(22), 'leg', 'R', lambda p: copper(p, .0, .14), green()), *(('roll', two(i), 'leg', 'N', roll, green(.8)) for i in (24, 26)), *(('raw', two(i), 'leg', 'N', raw) for i in (28, 30))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([2], [3])})
        for k in (0, 1): p = Plate(s, [k], L.get('arm', k), ((1, -1)[k], .15, 0), 'round'); yield p, [(None, glove(s, p, k, (18, 20, 22), JERKIN), [])]
        yield from kit.rows(s, L, HANDS, [('bracer', two(2), 'arm', 'S', hide), ('fore', (4, 6), 'arm', 'S', lambda p: copper(p, .01, size=.026), green()), ('inner', (5, 7), 'arm', 'S', lambda p: copper(p, -.26, 0., .3, rim=0.)), ('roll', two(8), 'arm', 'N', roll, green(.8)), *(('raw', two(i), 'arm', 'N', raw) for i in (10, 12, 14, 16)), ('back', two(18), 'arm', 'S', lambda p: copper(p, .02, .1, size=.022), green(.8)), *(('knuckle', two(i), 'arm', 'S', lambda p: copper(p, .05, .1, .4)) for i in (20, 22))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2, 4], [3, 5])})
        yield from kit.rows(s, L, FEET, [('shoe', two(0), 'foot', 'R', hide), ('shoe', two(2), 'foot', 'R', hide), ('boot', two(4), 'foot', 'R', lambda p: hide(p, .01, True), dirt), ('sole', two(6), 'foot', 'R', lambda p: sole(p, SOLE)), ('toe', two(8), 'along', 'U', lambda p: copper(p, .01, .06, size=.022), dirt, green())])
    else:
        L = Lines(s, {})
        yield from kit.rows(s, L, HEAD, [('dome', 0, 'head', 'F', lambda p: (soft(p, .8), copper(p, .02, .14, size=.027))[1], green(.8)), ('knob', 1, 'head', 'N', roll), ('knob', 2, 'head', 'N', roll), ('brim', 3, 'head', 'R', lambda p: roll(p, .02), green()), ('slit', 4, 'head', 'F', slit), ('face', 5, 'head', 'F', lambda p: copper(p, .0, .10, size=.022), green(.8)), ('jaw', 6, 'head', 'F', roll, green(.8)), ('drape', 7, 'head', 'R', lambda p: hide(p, -.03))])
