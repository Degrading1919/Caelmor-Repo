"""Brookhollow at its mapped centre (2680, 203). Town frame: u east, v south.

A working river town on the inside of the bend. The dry high street follows
the bend in a long S (street()), pinching between jettied fronts and opening
into a market place before the old grain warehouse, which is tonight's flood
shelter. Frontages are packed along the curve house by house, with alleys,
yards and set-back plots, so no two rows line up. South of the street a
revetment wall (revet()) holds the street above the flooded low lanes, where
houses stand at their own angles on raised plinths; the quay and reed margin
lie beyond v 58. Quest target points are unchanged from the reviewed layout."""

import math

SIZE = dict(shelter=(14, 10), glass=(9, 8), lamb=(13, 10), mender=(9, 8), home=(8, 7), trade=(11, 8), narrow=(6, 7), wide=(12, 7))
SPECIAL = {'shelter', 'glass', 'mender', 'lamb'}


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# High street centre line (u, v): it follows the river's bend and passes the
# two gates; flat through the market so the shelter, glass shop and mender's
# square fronts face it.
CTRL = [(-112, 13.5), (-88, 9.5), (-72, 8.8), (-56, 5.2), (-40, 1.0), (-25, .2), (-14, 2.4), (0, 3.0), (14, 2.6),
        (28, -.4), (44, -2.0), (60, .4), (76, 4.4), (88, 6.0), (112, 8.6)]


def street(u):
    """Centre line v(u): Catmull-Rom through CTRL in u."""
    P = CTRL
    i = max(1, min(len(P) - 3, next((k for k in range(len(P) - 1) if P[k + 1][0] > u), len(P) - 2)))
    (u0, a), (u1, b), (u2, c), (u3, d) = P[i - 1], P[i], P[i + 1], P[i + 2]
    t = max(0.0, min(1.0, (u - u1) / (u2 - u1)))
    m1, m2 = (c - a) / (u2 - u0) * (u2 - u1), (d - b) / (u3 - u1) * (u2 - u1)
    t2, t3 = t * t, t * t * t
    return (2 * t3 - 3 * t2 + 1) * b + (t3 - 2 * t2 + t) * m1 + (-2 * t3 + 3 * t2) * c + (t3 - t2) * m2


def slope(u):
    return (street(u + .5) - street(u - .5))


def half(u):
    """Half width: pinches west and east of the market, opens into the market place."""
    h = 3.4 - .8 * math.exp(-((u + 37) / 9) ** 2) - .7 * math.exp(-((u - 41) / 9) ** 2) - .3 * math.exp(-((u + 68) / 7) ** 2)
    return h + 4.6 * smooth(-19, -12, u) * (1 - smooth(14, 20, u))


def revet(u):
    """Revetment line: square to the slip, wandering a little along the lanes."""
    a = abs(u)
    return 22.4 + smooth(12.6, 22, a) * (1.3 * math.sin(u / 19 + 1.2) + .45 * math.sin(u / 7.7))


def back_lane(u):
    """The back lane bows north between the gardens: centre line v(u) and its slope."""
    return -28.5 + 4.2 * math.sin(u / 26 + .6), 4.2 / 26 * math.cos(u / 26 + .6)


# One alley through the north row, kinked 25 degrees halfway up toward the back lane:
# (u at the street, v offset of the street edge, length of each leg, kink).
ALLEY_U, ALLEY_LEGS, ALLEY_KINK = -35.8, (4.6, 9.0), math.radians(25)


def alley():
    """Alley centre line from the north street edge: three points (u, v)."""
    u0, v0 = ALLEY_U, street(ALLEY_U) - half(ALLEY_U) + .4
    u1, v1 = u0, v0 - ALLEY_LEGS[0]
    return [(u0, v0), (u1, v1), (u1 - math.sin(ALLEY_KINK) * ALLEY_LEGS[1], v1 - math.cos(ALLEY_KINK) * ALLEY_LEGS[1])]


def alley_boxes(w=2.8):
    P = alley()
    out = []
    for (a, b), (c, d) in zip(P, P[1:]):
        L = math.hypot(c - a, d - b)
        out.append(obb((a + c) / 2, (b + d) / 2, w, L + 1.2, math.atan2(-(c - a), -(d - b))))
    return out


STAIRS = [-50.5, -27.5, 23.75]          # lane stairs down the revetment
SLIP = 12.6                             # the slip between |u| < SLIP

# Frontage runs, packed outward from the market buildings along the curve:
# (gap before, kind, setback from the street edge, lean-to). Gaps are alleys
# (1.5-3 m), yards (4 m and more) or party walls (.3 m).
NORTH_W = [(1.4, 'trade', .3, 0), (.3, 'narrow', 0, 0), (2.4, 'home', 1.4, 2), (.3, 'wide', .2, 0), (4.8, 'home', 2.6, 2),
           (.3, 'trade', 0, 0), (.3, 'narrow', .7, 0), (3.0, 'home', .2, 2), (.3, 'trade', 1.6, 0), (2.2, 'narrow', .4, 0), (.3, 'home', 1.0, 0)]
NORTH_E = [(.4, 'narrow', .2, 0), (2.2, 'home', -1.4, 2), (.3, 'trade', .1, 0), (4.2, 'wide', 1.9, 2), (.3, 'home', .2, 0),
           (2.6, 'trade', .7, 0), (.3, 'narrow', 0, 0), (3.4, 'home', 1.5, 2)]
SOUTH_W = [(.8, 'trade', .2, 0), (.3, 'narrow', .5, 0), (2.0, 'home', 0, 0), (.3, 'wide', 1.3, 0), (2.6, 'home', .4, 0),
           (3.6, 'narrow', 1.1, 0), (.3, 'trade', .2, 0), (2.0, 'home', .8, 0), (.3, 'narrow', 0, 0)]
SOUTH_E = [(.8, 'home', .4, 0), (2.0, 'trade', .1, 0), (.3, 'narrow', .9, 0), (3.2, 'home', .3, 0), (.3, 'wide', 1.0, 0), (2.4, 'home', .2, 0)]
# Fixed market buildings (kind, u, v): quest-facing and kept square.
FIXED = [('shelter', 0, -10), ('glass', -16, -9.4), ('mender', 15, -8.6)]
# The low lanes: houses stand on their plots at their own angles (kind, u, v,
# quarter turns, lean-to, turn degrees). v is pushed clear of the revetment.
LANE_HOUSES = [('home', -10, 28.4, 1, 0, 6), ('home', 11.5, 27.8, -1, 0, -5), ('narrow', -21.5, 31, 0, 0, 11), ('home', 30, 29.8, 0, 1, -14),
               ('trade', 46, 34.5, 0, 0, 9), ('narrow', -39, 35.6, 1, 0, -12), ('home', -64, 33.6, 0, 2, 16),
               ('lamb', -13, 46, 0, 0, 0), ('trade', 11, 43.4, 0, 0, -7), ('home', -30, 48.4, 0, -1, 13), ('narrow', -45, 51.5, 0, 0, -9),
               ('home', 27, 48.6, 0, -1, 12), ('wide', 42, 45.4, 0, 0, -6), ('home', 59, 46.6, 0, 1, 18), ('home', -57, 44.8, 1, 0, -15)]
# Back-lane parcels (kind, u, quarter turns, lean-to, turn degrees): set back from the bent lane.
BACK = [('home', -38, 0, 2, 5), ('wide', -22.5, 0, 0, -4), ('home', -9, 1, 0, 7), ('narrow', 4, 0, 0, -6),
        ('home', 19, 0, 2, 3), ('home', 32, -1, 0, -8), ('wide', 48, 0, 2, 6), ('home', -57, 1, 0, -5)]

TARGETS = dict(shelter=(0, -2), nan=(-1, -3.4), hearth=(2.4, -2.3), loft_crates=(-6, -3), flood_wall=(-4.8, -4.2),
               wet_wood=(5, -3), stores=(6, -2), water_step=(0, 21),
               household1=(-7, 2), household2=(-4, 4), household3=(3, 4), household4=(6, 3), crew=(8, 2), family=(9, 3.5),
               feeding_traces=(26, 60), cover=(28, 62), sentinel=(33, 63), flock_far=(38, 65), recovery=(35, 66),
               nesting=(48, 64), stakes=(45, 64), deep_water=(40, 67),
               lanes_clearing=(8, 0), extra_night=(7, 1), all_fed=(7, 0), shelter_post1=(-6, -4), shelter_post2=(6, -4),
               shelter_post3=(-7, 1), shelter_post4=(7, 1),
               nest_north=(48, 61), nest_east=(51, 64), nest_south=(48, 67), nest_west=(45, 64))


def on_street(u, off):
    """A point `off` metres south of the street centre line."""
    return [round(u, 2), round(street(u) + off, 2)]


# Braziers where the displaced households sit (the first two are light requests),
# street lanterns, loaded handcarts and household heaps along the street edges.
BRAZIERS = [(-8.8, 7.6), on_street(-40, 2.0), (21.5, 3.1), on_street(-62, -.8), on_street(46, 1.6)]
LANTERNS = [on_street(-23, -4.2), on_street(-53.5, -3.6), on_street(38.5, -3.4), (-12.2, 6.4), (12.2, 6.4), on_street(-44, 3.2),
            on_street(34, 3.4), on_street(-77, 3.4), on_street(60, -3.6), on_street(-88, -3.6), on_street(70, 3.2)]
HANDCARTS = [on_street(-27.5, 2.0) + [.3], on_street(32, 2.2) + [2.9], on_street(-65, 1.6) + [1.4], on_street(52, -1.9) + [.1]]
SALVAGE = [on_street(-34, 2.6) + [1.1, .7], on_street(-51, 2.2) + [1.3, .7], on_street(27, 2.6) + [1.1, .7], on_street(44, -2.4) + [.9, .6], on_street(-71, 2.0) + [1, .6]]
WRECKS = [(-16.5, 36.6, .12), (17.5, 54.2, 1.68)]
# Work on the slip (kind, u, v, yaw): a net rack, stacked eel traps, a skiff
# upturned on trestles; and a drowned post-and-rail fence at the reed margin.
SLIP_DRESS = [('rack', -6.8, 16.4, .1), ('traps', 5.0, 16.6, 0), ('upturned', 8.6, 13.4, .25), ('nets', -8.4, 13.2, -.2)]
FENCE = [(18.5, 55.6), (24.5, 54.8), (31, 55.3)]


def people():
    """Ambient residents: role, home point (u, v), loop radius, pose. Presentation only.

    Roles: dock, wader, pole (skiff poled door to door), street, carry, queue
    (for the kitchen), door, sit / ground / stand / kneel (displaced households
    at braziers and heaps), back, slip (watching the water), bay (inside the
    shelter), child. The client poses and dresses each one."""
    P = [('dock', -15, 61, 2), ('dock', -3, 64, 1.5), ('dock', 3, 72, 1.5), ('dock', -27, 63, 2),
         ('wader', -6, 40, 6), ('wader', 6, 52, 5), ('wader', -33, 39, 3), ('wader', 19, 38.5, 4), ('wader', -48, 39, 4), ('wader', 36, 39.5, 4),
         ('pole', -1, 37, 11), ('pole', 21, 37.4, 8)]
    for u, off, rad in [(-24, -.6, 9), (-48, .8, 8), (24, -.4, 9), (38, .6, 7), (-63, 1.2, 6), (54, .4, 6), (-77, .2, 5), (8, -.5, 3)]:
        P.append(('street', *on_street(u, off), rad))
    for c in STAIRS:
        P.append(('carry', c, revet(c) - 3.4, 0))
    P.append(('carry', 0, 18, 0))
    # The kitchen queue curls from the hearth along the market's edge.
    for i, (u, v) in enumerate([(4.7, -1.5), (5.8, -.7), (6.6, .3), (7.9, .7), (9.0, 1.5), (10.0, 2.4), (10.6, 3.6), (11.7, 4.2)]):
        P.append(('queue', u, v, i))
    P += [('door', -16, -3.6, 0), ('door', 15, -3.4, 0)]
    # Households round the market braziers and along the street heaps.
    P += [('sit', -10.4, 6.6, 0), ('ground', -7.6, 8.9, 0), ('sit', -9.9, 8.9, 0), ('stand', -7.2, 6.4, 0), ('child', -6.6, 7.1, 0),
          ('sit', 22.8, 4.3, 0), ('ground', 20.1, 4.2, 0), ('stand', 22.5, 1.9, 0), ('kneel', 20.6, 1.8, 0)]
    for (u, v), roles in zip(BRAZIERS[1:2] + BRAZIERS[3:], [('sit', 'ground', 'stand', 'child'), ('sit', 'stand'), ('ground', 'stand', 'sit')]):
        for i, role in enumerate(roles):
            a = 1.3 + i * 1.7
            P.append((role, round(u + 1.5 * math.cos(a), 2), round(v + 1.4 * math.sin(a), 2), 0))
    for u, v, *_ in SALVAGE:
        P.append(('kneel', round(u + 1.4, 2), round(v - .6, 2), 0))
    P += [('kneel', -5.6, 15.0, 0), ('slip', 3.9, 15.2, 0), ('child', 6.4, 15.0, 0), ('slip', -9.9, 14.6, 0),
          ('back', -30, -21, 5), ('back', 12, -22, 5), ('back', 40, -20, 4),
          ('slip', -4.5, 17.5, 0), ('slip', 3.6, 18.4, 0), ('child', 4.4, 18.9, 0), ('slip', 7.4, 16.2, 0),
          ('slip', -2.4, 60.6, 0), ('slip', 1.6, 61.3, 0), ('slip', 2.8, 60.1, 0), ('slip', -6.2, 60.9, 0), ('stand', 6.4, 61.2, 0), ('sit', -4.3, 59.2, 0),
          ('bay', -1.5, -7.9, 0), ('bay', 1.6, -8.4, 0), ('bay', 1.2, -6.8, 0), ('bayground', -2.2, -6.4, 0), ('bayground', 2.6, -7.4, 0)]
    return P


# Carry paths: from each lane stair up into the street and on to the shelter.
def carry_paths():
    out = []
    for c in STAIRS:
        r = revet(c)
        out.append([[c, r + 2.6], [c, r - 1.2], [c + (2 if c < 0 else .3), r - 4.6], on_street(c + (2 if c < 0 else .3), 0)[::1], [-6 if c < 0 else 8.5, .5 if c < 0 else 2]])
    out.append([[0, 31], [0, 18], [0, 6], [3.5, .5]])
    return out


def obb(u, v, w, d, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    ax = [(c, -s), (s, c)]             # local X and Z in (u, v)
    pts = [(u + x * c + z * s, v - x * s + z * c) for x, z in [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]]
    return pts, ax


def overlap(A, B, pad=.25):
    for ax in A[1] + B[1]:
        pa = [p[0] * ax[0] + p[1] * ax[1] for p in A[0]]
        pb = [p[0] * ax[0] + p[1] * ax[1] for p in B[0]]
        if max(pa) + pad <= min(pb) or max(pb) + pad <= min(pa):
            return False
    return True


def blocks_for(u, v, hw, hd, yaw, m=.46):
    """Axis-aligned nav blocks for a turned footprint: slices along its long side so corners do not overreach."""
    c, s = math.cos(yaw), math.sin(yaw)
    if abs(yaw) < .035:
        return [[u, v, hw * abs(c) + hd * abs(s) + m, hw * abs(s) + hd * abs(c) + m]]
    long_x = hw >= hd
    L = hw if long_x else hd
    n = max(2, math.ceil(L * 2 / 2.4))
    out = []
    for i in range(n):
        t = -L + (i + .5) * 2 * L / n
        x, z = (t, 0) if long_x else (0, t)
        sw, sd = (L / n, hd) if long_x else (hw, L / n)
        cu, cv = u + x * c + z * s, v - x * s + z * c
        out.append([round(cu, 3), round(cv, 3), round(sw * abs(c) + sd * abs(s) + m, 3), round(sw * abs(s) + sd * abs(c) + m, 3)])
    return out


def plan_buildings():
    placed = []                         # [kind, u, v, r, w, d, yaw, lean, footprint]
    pts = list(TARGETS.values())

    def foot(u, v, w, d, yaw, lean):
        # Include the lean-to so neighbours keep clear of it.
        if lean == 2:
            c, s = math.cos(yaw), math.sin(yaw)
            return obb(u - 1.1 * s, v - 1.1 * c, w, d + 2.2, yaw)
        return obb(u, v, w + (2.2 if lean else 0), d, yaw)

    lanes = alley_boxes()

    def free(F, kind):
        if any(overlap(F, p[8]) for p in placed) or any(overlap(F, A, .1) for A in lanes):
            return False
        if kind not in SPECIAL and any(overlap(F, ([(x - .7, z - .7), (x + .7, z - .7), (x + .7, z + .7), (x - .7, z + .7)], [(1, 0), (0, 1)]), 0) for x, z in pts):
            return False
        return True

    def add(kind, u, v, r, yaw, lean):
        w0, d0 = SIZE[kind]
        w, d = (d0, w0) if r % 2 else (w0, d0)
        F = foot(u, v, w, d, yaw, lean)
        if not free(F, kind):
            return False
        placed.append([kind, u, v, r, w, d, yaw, lean, F])
        return True

    for kind, u, v in FIXED:
        add(kind, u, v, 0, 0, 0)
    jit = [0, 1.5, -2, 1, -1.5, 2, -1, 1.5, -2, .5]
    # North and south frontages along the curve.
    for runs, side, start, dirn in [(NORTH_W, -1, -20.5, -1), (NORTH_E, -1, 19.5, 1), (SOUTH_W, 1, -13.4, -1), (SOUTH_E, 1, 13.4, 1)]:
        cur, i, n = start, 0, 0
        while n < 40:
            gap, kind, back, lean = runs[i % len(runs)]
            i += 1; n += 1
            w0, d0 = SIZE[kind]
            for tries in range(14):
                uc = cur + dirn * (gap + w0 / 2 + tries * .5)
                if side > 0 and any(abs(uc - c) < w0 / 2 + 2.0 for c in STAIRS):
                    continue
                if abs(uc) > (86 if side < 0 else 74):
                    break
                yaw = -math.atan(slope(uc)) + math.radians(jit[(n * 7 + i) % len(jit)])
                edge = street(uc) + side * (half(uc) + back)
                vc = edge + side * d0 / 2
                if side > 0 and vc + d0 / 2 > revet(uc) - 2.7:          # keep the revetment walk open
                    break
                if add(kind, uc, vc, 0 if side < 0 else 2, yaw, lean if side < 0 else 0):
                    cur = uc + dirn * w0 / 2
                    break
            else:
                cur += dirn * (gap + w0)
            if abs(cur) > (84 if side < 0 else 72):
                break
    for kind, u, v, r, lean, turn in LANE_HOUSES:
        w0, d0 = SIZE[kind]
        d = w0 if r % 2 else d0
        v = max(v, revet(u) + d / 2 + 1.9)
        add(kind, u, v, r, math.radians(turn), lean)
    for kind, u, r, lean, turn in BACK:
        w0, d0 = SIZE[kind]
        d = w0 if r % 2 else d0
        v, sl = back_lane(u)
        add(kind, u, v - d / 2 - 1.5, r, -math.atan(sl) + math.radians(turn), lean)
    return placed


def yards(placed):
    """Working yards in the gaps and behind the frontages: (u, v, yaw, kind). Deterministic."""
    out, n = [], 0
    feet = [p[8] for p in placed]
    for i in range(52):
        u = -84 + i * 3.1
        for side in (-1, 1):
            n += 1
            h = (n * 2654435761 >> 7) % 1000 / 1000
            if h > .62:
                continue
            if abs(u) < 14 or any(abs(u - c) < 2.6 for c in STAIRS):
                continue
            for off in (3.2, 10.5, 13.5, 7.5):
                v = street(u) + side * (half(u) + off + ((n * 40503 >> 5) % 100) / 100)
                if side > 0 and v > revet(u) - 3.6:
                    continue
                box = ([(u - 1.3, v - .7), (u + 1.3, v - .7), (u + 1.3, v + .7), (u - 1.3, v + .7)], [(1, 0), (0, 1)])
                if not (any(overlap(box, f, .3) for f in feet) or any(abs(u - y[0]) < 3 and abs(v - y[1]) < 2 for y in out)):
                    break
            else:
                continue
            out.append((round(u, 2), round(v, 2), round(-math.atan(slope(u)), 3), ['hurdle', 'butt', 'wood', 'line', 'coop'][n % 5]))
    return out


def layout(L):
    buildings = []
    blocks = [[-16, 63, 5, .92], [-28, 65, 4.6, .96], [11, 63, 4.7, .92]]   # drying trestles
    placed = plan_buildings()
    yard = yards(placed)
    blocks.extend([[u, v, 1.3 if k in ('hurdle', 'line') else .7, .55] for u, v, a, k in yard])
    for i, (kind, u, v, r, w, d, yaw, lean, _) in enumerate(placed):
        buildings.append([kind, round(u, 3), round(v, 3), r, w / 2, d / 2, 101 + i, lean, round(yaw, 4)])
        blocks.extend(blocks_for(u, v, w / 2, d / 2, yaw))
        if lean:
            w0, d0 = SIZE[kind]
            # Lean-to footprint in house-local metres, turned like the house (rotation.y = -r * 90deg + yaw).
            lx, lz, hx, hz = (0, -d0 / 2 - 1, w0 * .31 + .9, 1.3) if lean == 2 else (lean * (w0 / 2 + 1), 0, 1.3, d0 * .36 + .6)
            for _ in range(r % 4):
                lx, lz, hx, hz = -lz, lx, hz, hx
            c, s_ = math.cos(yaw), math.sin(yaw)
            blocks.extend(blocks_for(u + lx * c + lz * s_, v - lx * s_ + lz * c, hx - .46, hz - .46, yaw))
    blocks.extend([[2.5, -4, 1.2, 1.2], [-13, 51, 6.5, 1.8]])               # well, Lamb river door stage
    blocks.extend([[u, v, hw, hd] for u, v, hw, hd in SALVAGE])
    blocks.extend([[u, v, .55, .55] for u, v in BRAZIERS])
    # Revetment between the dry street and the flooded low lanes, following its
    # line in 3 m courses. Gaps carry the central slip and the three lane stairs.
    runs, a = [], -94.0
    for c in sorted(STAIRS + [0]):
        b = c - (SLIP if c == 0 else 1.6)
        runs.append((a, b)); a = c + (SLIP if c == 0 else 1.6)
    runs.append((a, 94.0))
    for a, b in runs:
        n = max(1, math.ceil((b - a) / 3))
        for k in range(n):
            x0, x1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            blocks.append([round((x0 + x1) / 2, 3), round(revet((x0 + x1) / 2), 3), round((x1 - x0) / 2, 3), .5])
    blocks.extend([[u, v, .25, .25] for u, v in LANTERNS])
    blocks.extend([[u, v, 1.3, .8] for k, u, v, a in SLIP_DRESS])
    blocks.extend([[u, v, 1.3 if abs(math.cos(a)) > .7 else .8, .8 if abs(math.cos(a)) > .7 else 1.3] for u, v, a in HANDCARTS])
    blocks.extend([[u, v, 2.6 if abs(math.cos(a)) > .7 else 1.1, 1.1 if abs(math.cos(a)) > .7 else 2.6] for u, v, a in WRECKS])
    markers = {'fk_' + k: list(v) for k, v in TARGETS.items()}
    markers.update(FK_goose1=[43, 60], FK_goose2=[46, 59], FK_leech=[39, 66])
    # Training boars (Director ruling 2026-12-24 14:43Z: "retain the training boars as
    # naturally situated wildlife away from the road"). A small group of three rooting in
    # the field margin under the tree line south-east of the Brookhollow road, 22-28 m off
    # the road and about 40 m short of the west gate: world (103, 209.5), (107, 206),
    # (103.5, 204), in this frame's u, v. Each roams its passive box (Host/Encounters.cs)
    # and respawns. Placement is provisional geography (PROVISIONAL.md, TC-19 (b)).
    markers.update(verge_boar1=[-117.03, -3.69], verge_boar2=[-116.68, -9.0], verge_boar3=[-120.57, -7.94])
    line = [[u, round(street(u), 3), round(half(u), 3), round(revet(u), 3)] for u in range(-112, 113, 2)]
    street_wp = [[u, round(street(u), 2)] for u in (-88, -74, -60, -46, -32, -18, 0, 18, 32, 46, 60, 74, 88)]
    return dict(
        id='brookhollow', name='Brookhollow', frame=L.settlement_frame(2680, 203).json(),
        area=[-112, -82, 112, 100], anchor_uv=[0, 20],
        residency=dict(build=330, show=245, park=290, drop=400),
        quests=['lowmark.side.flood_kitchen'],
        # Quest flags the client shows in the world (fire, fed households).
        present=['FK_started', 'FK_fire_lit', 'FK_meal_cooked', 'FK_household1_fed', 'FK_household2_fed', 'FK_household3_fed', 'FK_household4_fed', 'FK_done'],
        nav=dict(kind='areas', envelope=[-90, -65, 90, 85], walk=[[0, 1, 90, 66], [0, 75.5, 3.45, 8.5]], blocks=blocks),
        points=markers, respawn={'fk_shelter': [0, 1]},
        waypoints=[street_wp, [[0, 3], [0, 17], [0, 40], [0, 62]]],
        gates={'west': [-88, 9.5], 'east': [88, 6]},
        client=dict(buildings=buildings, people=people(), yards=yard, salvage=SALVAGE, braziers=BRAZIERS, lanterns=LANTERNS,
                    handcarts=HANDCARTS, wrecks=WRECKS, slip_dress=SLIP_DRESS, fence=FENCE, alley=[[round(a, 2), round(b, 2)] for a, b in alley()], stairs=STAIRS, slip=SLIP, line=line, carry=carry_paths(),
                    street=1.45, lanes=-.45, flood=-.05))


if __name__ == '__main__':
    # Plan check: print the parcels and draw a quick ASCII map.
    pb = plan_buildings()
    print(len(pb), 'buildings')
    for p in pb:
        print(p[0], round(p[1], 1), round(p[2], 1), p[3], round(math.degrees(p[6]), 1), p[7])
