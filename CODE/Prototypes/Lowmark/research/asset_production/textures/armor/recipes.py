"""Armor textures: the painting recipes (METHOD2), second version. Each takes a Plate and returns tone, palette, roughness and metal, so later layers can change tone without repainting.
Changed since the samples: mail is drawn as interlinked rings, leather is less orange, borders follow the plates' real hard edges, steel sits closer to the standard's #9aa5ae."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); from brush import *
gauss = lambda x, w: np.exp(-(x / w) ** 2)
P3 = lambda u, v, k=0: np.stack([u, v, np.full(len(u), k, F)], 1)
STEEL = ('#232a34', '#5a6673', '#97a2ab', '#ccd5da', '#f2f7f9'); MAIL = ('#0b0d12', '#20242b', '#474e57', '#8a939b', '#cfd7dc'); NAVY = ('#0b0f16', '#1c232e', '#2f3a4a', '#566477', '#93a0b2'); HIDE = ('#0d0e12', '#1f2127', '#353941', '#5d636c', '#93999f'); TAN = ('#14110f', '#2e2620', '#51453a', '#7f7162', '#b3a594')
POS = [.03, .27, .53, .82, 1.]
def tone(v, stops, warm=.008): L = ramp(v.clip(0, 1), stops, POS); L[:, 2] += warm * (v - .5) * 2; return L      # shadows lean blue, lights lean warm
def shade(p, s=.32, l=.20): return s * (1 - p.ao) ** 1.15 + l * (1 - p.al)


def steel(p, rim=1., ridge=0., base=.0, grad=.17, worn=.35):
    """rim: strength of the pale edge. ridge: strength of the centre crease. worn: how broken the edge light is."""
    st = p.brush(.028, .20, 3); fine = p.brush(.0045, .10, 5); v = .555 + base + grad * (.45 - p.t) + .11 * p.N[:, 2] + .040 * step(-.6, .7, st) - .02 + .012 * fine
    brk = step(-.55, .35, noise(P3(p.along * .55, p.along * 0, p.k), 8) + .9 - 1.6 * worn); point = .55 + .45 * step(.55, 1., p.reach)
    v += rim * p.fade * (.20 * gauss(p.d, .0017) * (.45 + .55 * brk) + .075 * step(.0085, .0035, p.d)) * point - rim * p.fade * .050 * gauss(p.d - .0105, .0030) - .17 * gauss(p.dc, .0022)
    if ridge: v += ridge * p.fade * (.16 * gauss(p.dr, .0020) + .055 * gauss(p.dr, .012) - .030 * gauss(p.dr - .0075, .004))
    v -= shade(p); r = .40 + .05 * st - .09 * gauss(p.d, .004) * rim - .07 * gauss(p.dr, .004) * (ridge > 0) + .18 * (1 - p.al) + .10 * gauss(p.dc, .003); return v, STEEL, r, np.full(len(v), .85, F)


def mail(p, pitch=.0125, row=.0105):
    """Mail the way painters abbreviate it: rows of slanted links that lean the other way on every second row, each lit on its upper end and tucked under the row above. No holes, so it never reads as punched sheet."""
    y = p.v / row + .06 * noise(P3(p.u / .05, p.v / .05, p.k), 21); r0 = np.floor(y); fy = y - r0 - .5; lean = np.where(r0 % 2 > 0, 1., -1.); x = p.u / pitch - lean * fy * .62 + .25 * (r0 % 2); c = np.floor(x); fx = x - c - .5
    link = (1 - (np.abs(fx) / .47) ** 2.4).clip(0) * (1 - (np.abs(fy) / .60) ** 4).clip(0); side = -fx * lean; big = p.brush(.07, .09, 4)
    tip = gauss(fx * lean + .10, .16) * gauss(fy + .16, .22); v = .20 + .33 * link + .12 * link * (-fy * 1.6) + .20 * tip + .07 * link * side * 2 - .08 * step(-.32, -.5, fy) + .06 * big + .11 * p.N[:, 2] - shade(p, .30, .26); return v, MAIL, .44 + .30 * (1 - link) + .05 * big - .08 * tip, np.full(len(v), .80, F)


def leather(p, stops=NAVY, stitch=True, sheen=.60, edge=1.):
    v = .50 + .09 * (.5 - p.t) + .11 * p.N[:, 2] + .075 * step(-.7, .8, p.brush(.045, .07, 3)) - .037 + .018 * p.brush(.006, .012, 9); burn = gauss(p.d, .0055); v += edge * (-.13 * burn + .19 * gauss(p.d, .0011)); d1, b2, _, _ = cells(P3(p.u / .005, p.v / .005, p.k), 7); v -= .022 * (1 - step(0, .18, b2))
    cre = gauss(noise(P3(p.u / .034, p.v / .010, p.k), 12), .07) * step(.0, .5, noise(P3(p.u / .06, p.v / .05, p.k), 13)) * step(.006, .014, p.d); v -= .07 * cre; r = np.full(len(v), sheen, F) - .10 * step(.45, .7, v)
    if stitch: a = p.along * .01 / .0095; a = a - np.floor(a); th = gauss(p.d - .0085, .0013) * step(.06, .14, a) * step(.80, .72, a); v += .20 * th - .11 * gauss(p.d - .0085, .0032); r += .2 * th
    return v - shade(p), stops, r, np.zeros(len(v), F)
