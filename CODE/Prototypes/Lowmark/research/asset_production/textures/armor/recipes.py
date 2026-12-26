"""Armor textures: the painting recipes (METHOD2), third version, after texture review 1. Each takes a Plate and returns tone, palette, roughness and metal, so later layers can change tone without repainting.
Steel aims at the approved standard, #929ca5. Mail is small round links in offset rows. Navy is bluer than the standard's #2f3a4a so that it still looks navy in warm game light. Broad upward steel is never glossy enough to burn white."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools')); from brush import *
gauss = lambda x, w: np.exp(-(x / w) ** 2)
P3 = lambda u, v, k=0: np.stack([u, v, np.full(len(u), k, F)], 1)
STEEL = ('#20272f', '#535e6a', '#8f99a2', '#c5ced4', '#eff4f7'); MAIL = ('#0b0d12', '#20242b', '#474e57', '#8a939b', '#cfd7dc'); NAVY = ('#0b101c', '#19263f', '#2c3f62', '#536e97', '#93a8c6'); BELT = ('#0b0d14', '#1a2030', '#2d384c', '#66748a', '#b4bcc8'); HIDE = ('#090a0c', '#17181b', '#292a2e', '#55565b', '#8f8f93'); TAN = ('#14110f', '#2e2620', '#51453a', '#7f7162', '#b3a594')
POS = [.03, .27, .53, .82, 1.]
def tone(v, stops, warm=.008): L = ramp(v.clip(0, 1), stops, POS); L[:, 2] += warm * (v - .5) * 2; return L      # shadows lean blue, lights lean warm
def shade(p, s=.32, l=.20): return s * (1 - p.ao) ** 1.15 + l * (1 - p.al)


def steel(p, rim=1., ridge=0., base=.0, grad=.17, worn=.35, inner=.17, planes=0., occ=1.):
    """rim: strength of the pale edge. ridge: strength of the centre crease. worn: how broken the edge light is. planes: how much the sides fall away from the centre. occ: strength of the dark in overlaps."""
    st = p.brush(.028, .20, 3); fine = p.brush(.0045, .10, 5); v = .555 + base + grad * (.45 - p.t) + .11 * p.N[:, 2] + .040 * step(-.6, .7, st) - .02 + .012 * fine
    brk = step(-.55, .35, noise(P3(p.along * .55, p.along * 0, p.k), 8) + .9 - 1.6 * worn); point = .42 + .58 * step(.35, 1., p.reach)
    v += rim * p.fade * (.20 * gauss(p.d, .0017) * (.45 + .55 * brk) + .075 * step(.0085, .0035, p.d)) * point - rim * p.fade * .050 * gauss(p.d - .0105, .0030) - inner * gauss(p.dc, .0022)
    if ridge: v += ridge * p.fade * (.16 * gauss(p.dr, .0020) + .055 * gauss(p.dr, .012) - .030 * gauss(p.dr - .0075, .004))
    if planes: v += planes * (.055 * gauss(p.b, .28) - .15 * step(.10, .75, np.abs(p.b)))
    v -= occ * shade(p); r = .45 + .05 * st - .09 * gauss(p.d, .004) * rim - .07 * gauss(p.dr, .004) * (ridge > 0) + .18 * (1 - p.al) + .10 * gauss(p.dc, .003); r = np.maximum(r, .43 + .17 * step(.15, .8, p.N[:, 2])); return v, STEEL, r, np.full(len(v), .85, F)


def mail(p, pitch=.0082, row=.0066):
    """Mail as linked rings in offset rows: a dark center, a round wire that is lit along its top, and rows that lap over the one below. Away from the light the rings sink into one quiet dark tone."""
    y = p.v / row + .10 * noise(P3(p.u / .05, p.v / .05, p.k), 21); r0 = np.floor(y); fy = y - r0 - .5; x = p.u / pitch + .5 * (r0 % 2); fx = x - np.floor(x) - .5
    big = p.brush(.08, .11, 4); lit = (.62 + .55 * p.N[:, 2] + .22 * big).clip(.52, 1.) * (.45 + .55 * p.al.clip(0, 1)); d = np.hypot(fx, fy * .96); wire = gauss(d - .36, .10); hole = step(.27, .10, d); up = step(.40, -.40, fy)
    v = .24 + lit * (wire * (.40 + .20 * up) - .16 * hole) + .05 * big + .10 * p.N[:, 2] - shade(p, .30, .24); return v, MAIL, .50 + .26 * (1 - wire) + .05 * big, np.full(len(v), .80, F)


def cloth(p, stops=NAVY, folds=1.):
    """Heavy matte cloth: broad soft folds that run down, a darker hem, no shine and no leather grain."""
    f = noise(P3(p.u / .038 + .5 * noise(P3(p.u / .09, p.v / .12, p.k), 14), p.v / .30, p.k * 2.3), 15); v = .50 + .09 * (.45 - p.t) + .10 * p.N[:, 2] + folds * (.085 * f + .05 * step(.2, .8, f)) + .012 * p.brush(.004, .006, 9) - .07 * gauss(p.d, .007) + .05 * gauss(p.d, .0012)
    return v - shade(p), stops, np.full(len(v), .90, F), np.zeros(len(v), F)


def leather(p, stops=BELT, stitch=True, sheen=.50, edge=1.):
    v = .50 + .09 * (.5 - p.t) + .11 * p.N[:, 2] + .075 * step(-.7, .8, p.brush(.045, .07, 3)) - .037 + .018 * p.brush(.006, .012, 9); burn = gauss(p.d, .0055); v += edge * (-.13 * burn + .27 * gauss(p.d, .0015)); d1, b2, _, _ = cells(P3(p.u / .005, p.v / .005, p.k), 7); v -= .022 * (1 - step(0, .18, b2))
    cre = gauss(noise(P3(p.u / .034, p.v / .010, p.k), 12), .07) * step(.0, .5, noise(P3(p.u / .06, p.v / .05, p.k), 13)) * step(.006, .014, p.d); v -= .07 * cre; r = np.full(len(v), sheen, F) - .10 * step(.45, .7, v)
    if stitch: a = p.along * .01 / .0095; a = a - np.floor(a); th = gauss(p.d - .0085, .0013) * step(.06, .14, a) * step(.80, .72, a); v += .20 * th - .11 * gauss(p.d - .0085, .0032); r += .2 * th
    return v - shade(p), stops, r, np.zeros(len(v), F)
