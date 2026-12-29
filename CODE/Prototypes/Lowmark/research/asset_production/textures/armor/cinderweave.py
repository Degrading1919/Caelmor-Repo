"""Art file for Cinderweave silk: black tailoring in tight, smooth silk, pressed flat, with one dull orange thread drawn down each pleat and a rust-brown underskirt. Near-black that keeps its form: cool light on the flats, warm dark in the folds. Left is the wearer's."""
from softs import *; import kit
SILK = ('#0e0d0e', '#201e20', '#353234', '#5b5658', '#9a9393'); PRESS = ('#100e0f', '#252223', '#3f3b3d', '#676163', '#a59e9d'); THREAD = ('#2a1007', '#6a2f13', '#a5572a', '#cf8550', '#efb98b'); RUST = ('#130a07', '#2f1b14', '#553629', '#7f5845', '#b38b75'); STRAP = ('#120b08', '#2f1f17', '#543a2b', '#806049', '#b39278'); PIN = ('#2b2723', '#6b645a', '#a69d8e', '#cfc7b8', '#f0eadf'); BOOT = ('#120c09', '#332219', '#5b4132', '#876854', '#b89a84')
SIZE = dict(legs=1024, torso=1024, hands=512, feet=512, head=512); TARGET = ('open black silk', '#3f3c3e'); STEEL_IDS = dict(legs=[0], torso=[10], hands=[0], feet=[0], head=[0])


def silk(p, base=0., pal=SILK, sheen=1., press=1.):
    """Tight silk, pressed: flat planes, a long soft light along the fall, hardly any weave; darker beside each hem."""
    long = noise(P3(p.u / .020, p.v / .30, p.k), 151); broad = p.brush(.05, .12, 152); fine = noise(P3(p.u / .0018, p.v / .03, p.k), 153); v = .50 + base + .12 * p.N[:, 2] + .05 * sheen * long + .035 * broad + .012 * fine + .10 * p.fade * gauss(p.d, .0020) - .05 * press * p.fade * gauss(p.d - .0075, .0018); return v - shade(p, .36, .26), pal, full(p, .66) - .08 * sheen * long, full(p, 0)
def masks(s, p):
    K = s.K[p.i]; q = K[:, 0] / K[:, 2].clip(1e-4); o = step(6., 10., q) * step(.03, .08, K[:, 0]); return o, step(1.7, 2.3, q) * (1 - o)
def thread(s, p, c):
    o, _ = masks(s, p); tw = np.sin((p.P[:, 2] + .4 * p.P[:, 0]) / .0042 * 2 * np.pi); v = .47 + .10 * p.N[:, 2] + .06 * noise(p.P / .05, 154) + .030 * tw - .7 * shade(p, .30, .2); return [(o, (v, THREAD, full(p, .72), full(p, 0)), [])]
def corded(p): tw = np.sin((p.P[:, 2] + .5 * p.P[:, 1]) / .0040 * 2 * np.pi); return .47 + .08 * p.N[:, 2] + .06 * noise(p.P / .05, 155) + .03 * tw - .7 * shade(p, .30, .2), THREAD, full(p, .72), full(p, 0)
def skirt(s, p):
    """Pleats: every flat face takes its own even tone, light toward the pressed fold, so the ruler-straight steps read from far."""
    a = np.arctan2(p.P[:, 0], -(p.P[:, 1] - .03)); z = p.P[:, 2]; v, pal, r, m = silk(p, .02); face = noise(P3(a / .09, 0 * a, 0 * a), 156); v = v + .05 * face + .04 * step(.95, .25, z) * noise(P3(a / .05, z / .5, 0 * a), 157) + .03; o = step(.10, .45, p.ao); v = (.41 + .3 * (v - .41)) * (1 - o) + v * o
    _, b = masks(s, p); w = np.sin(a * 22 + 1.8 * noise(P3(a / .4, z / .3, 0 * a), 158)); u = .47 + .07 * p.N[:, 2] + .07 * w * step(.9, .3, z) + .03 * p.brush(.05, .1, 159) - .06 * step(.13, .10, z) - .8 * shade(p, .34, .24); return (v, PRESS, r, m), b, (u, RUST, full(p, .88), full(p, 0))


TORSO = {'collar': [('glow', .5, 50, (.4, .4)), ('light', .5, 10, (-.5, .3), (-.3, .4))], 'body': [('glow', .5, 50, (0, .35))]}
LEGS = {'belt': [('light', .7, 5, (.2, .3), (.4, .35)), ('light', .5, 4, (-.7, .3), (-.5, .36)), ('cut', .6, 1.3, (.5, .45), (.6, .7))]}
FEET = {'toe': [('light', .9, 10, (-.2, .42), (.2, .45)), ('cut', .6, 1.3, (-.3, .6), (-.1, .72))], 'vamp': [('light', .5, 8, (-.3, .5), (.3, .5))]}


def plates(s):
    two = lambda a: (a, a + 1); S = lambda b=0., pal=SILK, **k: lambda p: silk(p, b, pal, **k); B = lambda b=0., st=True: lambda p: hide(p, STRAP, b, crease=.6, stitch=st, r=.64); M = lambda p: metal(p, PIN, .02, .42, .35); dust = lambda s, p, c: mud(p, c)
    if s.slot == 'torso':
        L = Lines(s, {'arm': ([14, 16], [15, 17])})
        yield from kit.rows(s, L, TORSO, [('shirt', [0, 1, 2], 'body', 'R', kit.calm(S(.03))), ('body', 3, 'body', 'R', S(.03)), *(('seam', i, 'body', 'N', corded) for i in range(4, 10)), ('collar', 10, 'body', 'R', S(.01, PRESS)), ('neck', 11, 'body', 'R', S(-.05)), ('stand', 12, 'body', 'R', S(.05, PRESS)), ('pin', 13, 'body', 'F', M), ('sleeve', two(14), 'arm', 'R', S(.04)), ('fore', two(16), 'arm', 'R', S(.02)), ('gore', two(18), 'body', 'S', S(.02))])
    elif s.slot == 'legs':
        p = Plate(s, [0], BODY, (0, -1, 0), 'round'); a, k, b = skirt(s, p); yield p, [(None, a, []), (k, b, []), *thread(s, p, a)]
        yield from kit.rows(s, Lines(s, {}), LEGS, [('belt', 1, 'body', 'R', B()), ('strap', 2, 'body', 'R', B(.03)), ('pin', 3, 'body', 'F', M), ('tab', 4, 'body', 'F', B(.03)), ('tab', 5, 'body', 'F', B(.03)), ('stud', 6, 'body', 'N', M), ('stud', 7, 'body', 'N', M), ('seat', 8, 'body', 'R', kit.calm(S(.04, PRESS)))])
    elif s.slot == 'hands':
        L = Lines(s, {'arm': ([0], [1])}); yield from kit.rows(s, L, {}, [('sleeve', two(0), 'arm', 'R', S(.02)), *(('strap', two(i), 'arm', 'R', B((.0, .04, -.02, .02, .05, .03)[i // 2 - 1], i > 9)) for i in (2, 4, 6, 8, 10, 12)), ('hand', two(14), 'arm', 'R', S(.02))])
    elif s.slot == 'feet':
        L = Lines(s, {'foot': ([2], [3])}); H = lambda b, **k: lambda p: hide(p, BOOT, b, crease=.8, **k)
        yield from kit.rows(s, L, FEET, [('toe', two(0), 'along', 'U', H(.03), dust), ('heel', two(2), 'foot', 'R', H(0.), dust), ('vamp', two(4), 'along', 'U', H(.02, stitch=True), dust), ('sole', two(6), 'foot', 'R', lambda p: sole(p, STRAP)), ('shaft', two(8), 'foot', 'R', H(-.02)), ('strap', two(10), 'foot', 'R', B(-.02))])
    else:
        yield from kit.rows(s, Lines(s, {}), {}, [('hood', 0, 'head', 'R', S(.04)), ('thread', 1, 'head', 'N', corded), ('rim', 2, 'head', 'F', S(.05, PRESS)), ('lining', 3, 'head', 'R', S(-.04)), ('lining', 4, 'head', 'R', S(-.04))])
