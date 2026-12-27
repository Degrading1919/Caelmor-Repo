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


# ---- Stillwater Serpent: hide, belly, reed. Colors follow Collin's review of 27 December 2026: darker and grayer than the standard's #2c5f60, close to the concept sheet, with an olive belly panel (BELLY) and warm horn-colored edges (TRIM).
SERPENT = ('#0b1516', '#1a2c2e', '#2c484b', '#567375', '#a3b9b3'); BELLY = ('#23271d', '#545a43', '#858b6f', '#abb090', '#d2d5bb'); TRIM = ('#2f271b', '#706248', '#ac9d80', '#d0c2a4', '#eee6d2'); REED = ('#1f170e', '#453521', '#6f5a3b', '#a08c64', '#cfc09a'); BOOT = ('#0b0f0d', '#19211d', '#2d3630', '#4c574d', '#7f887a'); PEWTER = ('#28221b', '#5c5244', '#978a76', '#c8bca6', '#f0e8d8'); LINING = ('#06080a', '#0e1316', '#1a2327', '#34424a', '#5a6a70')
CHARCOAL = ('#0a0b08', '#171912', '#282b23', '#484b3f', '#787b6d'); GLOVE = ('#120b08', '#251811', '#3e2b20', '#614736', '#94775f'); BROWN = ('#130d08', '#291b10', '#443021', '#73593f', '#a68c6d'); GLASS = ('#12302f', '#2b5b55', '#588d81', '#93bbab', '#d3e6da')
def rows(f, c, size, grade=0., reach=.2, wander=.10):
    """Turn metres along the flow (f) and across it (c) into scale units, so that scales get smaller along the flow. grade: how much smaller they are after `reach` metres."""
    k = grade / reach; g = (1 - k * np.clip(f, -reach, reach * 1.6)).clip(.35, 1.6); F_ = np.where(k > 0, -np.log(g) / max(k, 1e-6), f) / size; C_ = c / (size * g); q = P3(F_ * .35, C_ * .35, 3.3)
    return F_ + wander * noise(q, 51), C_ + wander * noise(q, 52)
def scales(fc, seed=0, turns=None):
    """Large scales in flowing rows: every scale points down the flow, laps the row below it, and differs a little in size and place. turns: number of scales round a closed limb, so the rows meet.
    Returns the light on each scale's lower lip, the shadow it drops on the next row, a tone of its own, and the place from root 0 to lip 1."""
    f, c = fc; n = len(f); i0 = np.floor(f); lip = np.zeros(n, F); cast = np.zeros(n, F); own = np.zeros(n, F); along = np.zeros(n, F); done = np.zeros(n, bool)
    for di in (-1, 0, 1):      # the row nearer the root lies on top
        r = i0 + di; odd = .5 * (r % 2); j0 = np.floor(c - odd)
        for dj in (-1, 0, 1):
            j = j0 + dj; w = j % turns if turns else j; h = lambda m: noise(P3(r * 1.37 + .31, w * 1.71 + .17, m + seed), 77)
            big = 1 + .16 * h(1.5); x = (c - odd - j - .5 - .10 * h(2.5)) / big; y = (f - r - .08 * h(3.5)) / (1.42 * big); half = .60 * np.sqrt((1 - np.clip((y - .42) / .58, 0, 1) ** 2.2).clip(0)) * step(-.35, .25, y); e = np.where(y < 1, np.abs(x) - half, np.hypot(x, (y - 1) * 1.2)); inside = (e < 0) & (y > -.3) & (y < 1)
            edge = np.minimum(-e, (1 - y) * .9); new = inside & ~done; lip = np.where(new, step(.17, .03, edge) * step(.35, .75, y), lip); own = np.where(new, h(4.5), own); along = np.where(new, y.clip(0, 1), along); done |= new
            cast = np.maximum(cast, ~inside * ~new * step(.20, .0, np.maximum(e, 0)) * step(.45, .8, y) * step(1.25, 1.0, y) * ~done)
    return lip, cast, own, along


def serpent(p, fc=None, show=0., base=0., grad=.17, streak=None, lift=1., seed=0, turns=None):
    """Serpent hide: a quiet teal form first. Scales only where show (0..1) asks for them, in rows given by fc = rows(...). streak: 0..1 mask of one long soft highlight, painted rather than shiny. Hide, so no metal and no center ridge."""
    big = noise(p.P / .10, 3) + .4 * noise(p.P / .04, 4); v = .52 + base + grad * (.45 - p.t) + .13 * p.N[:, 2] + .030 * big; r = .40 + .04 * big + .16 * (1 - p.al)
    if fc is not None: lip, cast, own, along = scales(fc, seed, turns); k = lift * show; v += k * (.085 * lip - .130 * cast + .040 * own + .060 * (along - .5)); r += k * (.08 * cast - .04 * lip)
    if streak is not None: v += .25 * streak; r -= .05 * streak
    return v - shade(p, .42, .28), SERPENT, r.clip(.33, .9), np.zeros(len(v), F)


def belly(p, along, base=0., seg=.017, pal=None):
    """Belly skin on a rolled edge: pale and matte, crossed by soft uneven folds like the plates under a snake. along: metres along the edge."""
    a = along / seg + .8 * noise(P3(along / .05, along * 0, p.k), 61); f = np.abs(a - np.floor(a) - .5) * 2; v = .56 + base + .15 * p.N[:, 2] - .10 * step(.80, 1., f) + .05 * noise(P3(along / .045, along * 0, p.k), 62) + .02 * p.brush(.006, .006, 9)
    return v - shade(p, .34, .22), pal or TRIM, .58 + .12 * step(.8, 1., f), np.zeros(len(v), F)


def reed(p, along, across, half, strand=.0105):
    """Flat diagonal weave: two sets of straight split-reed strands passing over and under each other, between two thin bound edges. Flat light, so it never turns into rope."""
    e = np.abs(across) / half; a, b = (along + across) / strand, (along - across) / strand; i, j = np.floor(a), np.floor(b); over = (i + j) % 2 < 1; d = np.where(over, np.abs(a - i - .5), np.abs(b - j - .5)) * 2; rnd = np.where(over, noise(P3(i * .73, i * 0, 1.5), 71), noise(P3(j * .73, j * 0, 7.5), 71))
    v = .47 + .05 * p.N[:, 2] + .06 * rnd + .09 * over - .24 * step(.62, 1., d); bound = step(.62, .74, e); v = v * (1 - bound) + (.68 + .05 * p.N[:, 2]) * bound - .16 * gauss(e - .62, .07)
    return v - shade(p, .30, .18), REED, np.full(len(v), .80, F), np.zeros(len(v), F)
