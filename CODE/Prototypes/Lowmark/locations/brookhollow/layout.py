"""Brookhollow at its mapped centre (2680, 203). Town frame: u east, v south.

The dry high street runs along u; the revetment at v 22.4 holds the street
above the flooded low lanes; the quay and reed margin lie beyond v 58."""

import math

SIZE = dict(shelter=(14, 10), glass=(9, 8), lamb=(13, 10), mender=(9, 8), home=(8, 7), trade=(11, 8), narrow=(6, 7), wide=(12, 7))
# type, centre (u,v), quarter turns[, lean-to: 2 back, +-1 gable side]. Working facades face +v at 0.
# Setbacks step in and out along the street; lean-tos break the backs and the low-lane gables.
BACK = None   # back-lane parcels follow the bent lane below


def back_lane(u):
    """The back lane bows north between the gardens: centre line v(u) and its slope."""
    return -28.5 + 4.2 * math.sin(u / 26 + .6), 4.2 / 26 * math.cos(u / 26 + .6)


# Turn off the street line (degrees), so rows read as built over time. Quest
# buildings stay square; the overlap pass below trims any turn that crowds a neighbour.
TURN = [0, 0, 0, -7, 9, -12, 6, 11, -8, 0, 13, -9, 8, -10, 12, -6, 9, 10, -13, 7, -9, 14, -11, 8, -12, 0, 9, -13, 11, -8, 12, -10]


PARCELS = [
    ('shelter', 0, -10, 0), ('glass', -16, -9.4, 0), ('mender', 15, -8.6, 0),
    ('trade', -30.5, -6.6, 0), ('narrow', -40.5, -4.6, 0), ('home', -48.5, -3.2, 0, 2), ('wide', -60.5, -2.8, 0),
    ('home', -72, .2, 0, 2), ('trade', -82, 1.4, 0), ('narrow', 25.5, -9.4, 0), ('home', 33.5, -11.4, 0, 2), ('trade', 45, -8.5, 0),
    ('trade', -19, 12.6, 2), ('narrow', -29.5, 13, 2), ('home', -37.5, 15.4, 2), ('wide', -49, 16.8, 2), ('home', -61, 17.6, 2),
    ('home', 18.5, 11.2, 2), ('trade', 31, 12, 2), ('narrow', 41, 11.6, 2), ('home', 49.5, 13.4, 2),
    ('home', -10, 28, 1), ('home', 11, 27.4, -1), ('narrow', -23.5, 30.2, 0), ('home', 28, 28.6, 0, 1),
    ('lamb', -13, 46, 0), ('trade', 11, 45.2, 0), ('home', -31, 47.4, 0, -1), ('narrow', -42, 48.2, 0),
    ('home', 26, 45.4, 0, -1), ('wide', 41, 46.6, 0), ('home', 55, 45.2, 0, 1),
    ('home', -38, BACK, 0, 2), ('wide', -22.5, BACK, 0), ('home', -9, BACK, 1), ('narrow', 4, BACK, 0),
    ('home', 19, BACK, 0, 2), ('home', 32, BACK, -1), ('wide', 48, BACK, 0, 2), ('home', -57, BACK, 1)]

TARGETS = dict(shelter=(0, -2), nan=(-1, -3.4), hearth=(2.4, -2.3), loft_crates=(-6, -3), flood_wall=(-4.8, -4.2),
               wet_wood=(5, -3), stores=(6, -2), water_step=(0, 21),
               household1=(-7, 2), household2=(-4, 4), household3=(3, 4), household4=(6, 3), crew=(8, 2), family=(9, 3.5),
               feeding_traces=(26, 60), cover=(28, 62), sentinel=(33, 63), flock_far=(38, 65), recovery=(35, 66),
               nesting=(48, 64), stakes=(45, 64), deep_water=(40, 67),
               lanes_clearing=(8, 0), extra_night=(7, 1), all_fed=(7, 0), shelter_post1=(-6, -4), shelter_post2=(6, -4),
               shelter_post3=(-7, 1), shelter_post4=(7, 1),
               nest_north=(48, 61), nest_east=(51, 64), nest_south=(48, 67), nest_west=(45, 64))

# Ambient residents: role, home point (u,v), loop radius. Presentation only.
# Roles: dock, wader (lane crew carrying belongings up), pole (skiff poled door to
# door), street, carry (to and fro between the lane stairs and the shelter), queue
# (for the kitchen), door, sit / stand (displaced households at braziers and piles),
# back, slip (watching the water), bay (inside the shelter).
PEOPLE = [('dock', -15, 61, 2), ('dock', -3, 64, 1.5), ('dock', 3, 72, 1.5), ('dock', -27, 63, 2),
          ('wader', -6, 40, 6), ('wader', 6, 52, 5), ('wader', -31, 38, 3), ('wader', 18, 38, 4), ('wader', -36, 40, 4), ('wader', 34, 39, 4),
          ('pole', -1, 37, 11), ('pole', 21, 37.4, 8),
          ('street', -24, 2, 9), ('street', -48, 6, 8), ('street', 22, 1, 9), ('street', 36, 3, 7), ('street', -62, 9, 6),
          ('street', 52, 4, 6), ('street', -74, 6, 5),
          ('carry', -27.5, 19, 0), ('carry', 23.75, 19, 0), ('carry', -50.5, 19, 0), ('carry', 0, 18, 0),
          ('queue', 4.7, -1.5, 0), ('queue', 5.7, -.8, 0), ('queue', 6.8, -.2, 0), ('queue', 7.9, .4, 0), ('queue', 9.1, .7, 0), ('queue', 10.3, 1.3, 0), ('queue', 11.4, 1.6, 0),
          ('door', -16, -3.6, 0), ('door', 15, -3.4, 0), ('door', -30, -1.2, 0), ('door', -19, 7.2, 0), ('door', 31, 6.8, 0),
          ('sit', -10.4, 6.6, 0), ('sit', -7.6, 8.9, 0), ('sit', -9.9, 8.7, 0), ('stand', -7.2, 6.4, 0),
          ('sit', 22.8, 4.3, 0), ('sit', 20.1, 4.2, 0), ('stand', 22.5, 1.9, 0),
          ('sit', -41.1, 9.6, 0), ('sit', -38.6, 9.9, 0), ('sit', -40.6, 7.3, 0), ('stand', -38.4, 7.4, 0),
          ('sit', -53.6, 9.6, 0), ('stand', -51.2, 7.3, 0), ('stand', 28.4, 5.2, 0), ('sit', 45.6, 8.4, 0), ('stand', -71, 8.3, 0),
          ('back', -30, -20, 5), ('back', 12, -22, 5), ('back', 40, -20, 4),
          ('slip', -4.5, 17.5, 0), ('slip', 3.6, 18.4, 0), ('slip', 7.4, 16.2, 0),
          ('slip', -2.4, 60.6, 0), ('slip', 1.6, 61.3, 0), ('slip', 2.8, 60.1, 0), ('slip', -6.2, 60.9, 0), ('stand', 6.4, 61.2, 0), ('sit', -4.3, 59.2, 0),
          ('bay', -1.5, -7.9, 0), ('bay', 1.6, -8.4, 0), ('bay', 1.2, -6.8, 0)]

# Revetment runs (u from, u to); the client draws the same runs.
REVETMENT = [(-92, -52), (-49, -29), (-26, -12.6), (12.6, 22.1), (25.4, 92)]

# Braziers where the displaced households sit (presentation; the first two are light requests).
BRAZIERS = [(-8.8, 7.6), (-39.8, 8.6), (21.5, 3.1), (-52.4, 8.4)]
# Street lantern posts (u, v), loaded handcarts (u, v, yaw) and carts left in the flood (u, v, yaw).
LANTERNS = [(-23, -2.4), (-53.5, 1.2), (38.5, -3.8), (-12.2, 6.4), (12.2, 6.4), (-42.3, 10.6), (37.3, 7.4), (-75.5, 4.2), (60, 3.8)]
HANDCARTS = [(-27.2, 5.2, .3), (33.4, 5.4, 2.9), (-64, 8.2, 1.4)]
WRECKS = [(-16.5, 36.6, .12), (17.5, 54.2, 1.68)]


def layout(L):
    buildings = []
    blocks = [[-16, 63, 5, .92], [-28, 65, 4.6, .96], [11, 63, 4.7, .92]]   # drying trestles
    def box(u, v, hw, hd, yaw, m=.46):
        c, s_ = abs(math.cos(yaw)), abs(math.sin(yaw))
        return [u, v, hw * c + hd * s_ + m, hw * s_ + hd * c + m]
    plan = []
    for i, (kind, u, v, r, *more) in enumerate(PARCELS):
        w0, d0 = SIZE[kind]
        w, d = (d0, w0) if r % 2 else (w0, d0)
        if v is None:
            v, slope = back_lane(u)
            v -= d / 2 + 1.5                      # set back from the bent lane
            yaw = -math.atan(slope) + math.radians(TURN[i % len(TURN)] * .4)
        else:
            yaw = math.radians(TURN[i] if i < len(TURN) else 0)
        plan.append([kind, u, v, r, w, d, yaw, more[0] if more else 0])
    # Trim turns that would crowd a neighbour or cover a quest point.
    pts = list(TARGETS.values())
    for _ in range(12):
        moved = False
        for a in plan:
            if not a[6]:
                continue
            A = box(a[1], a[2], a[4] / 2, a[5] / 2, a[6], .6)
            hit = any(b is not a and abs(A[0] - b[1]) < A[2] + b[4] / 2 + .2 and abs(A[1] - b[2]) < A[3] + b[5] / 2 + .2 for b in plan)
            hit = hit or any(abs(A[0] - x) < A[2] and abs(A[1] - z) < A[3] for x, z in pts)
            O = box(a[1], a[2], a[4] / 2, a[5] / 2, 0, .6)    # never push a front further into the street than .7 m
            hit = hit or (-20 < a[2] < 0 and A[1] + A[3] > O[1] + O[3] + .7) or (0 < a[2] < 22.4 and (A[1] + A[3] > 22 or A[1] - A[3] < O[1] - O[3] - .7))
            if hit:
                a[6] *= .6 if abs(a[6]) > .04 else 0
                moved = True
        if not moved:
            break
    for i, (kind, u, v, r, w, d, yaw, lean) in enumerate(plan):
        w0, d0 = SIZE[kind]
        buildings.append([kind, u, v, r, w / 2, d / 2, 101 + i, lean, yaw])
        blocks.append(box(u, v, w / 2, d / 2, yaw))
        if lean:
            # Lean-to footprint in house-local metres, turned like the house (rotation.y = -r * 90deg + yaw).
            lx, lz, hx, hz = (0, -d0 / 2 - 1, w0 * .31 + .9, 1.3) if lean == 2 else (lean * (w0 / 2 + 1), 0, 1.3, d0 * .36 + .6)
            for _ in range(r % 4):
                lx, lz, hx, hz = -lz, lx, hz, hx
            c, s_ = math.cos(yaw), math.sin(yaw)
            blocks.append(box(u + lx * c + lz * s_, v - lx * s_ + lz * c, hx - .46, hz - .46, yaw))
    blocks.extend([[2.5, -4, 1.2, 1.2], [-13, 51, 6.5, 1.8]])               # well, Lamb river door stage
    # Salvage stacks and evacuee furniture along the dry street edge (presentation in location.js).
    salvage = [[-35, 6.4, 1.1, .7], [-52, 8.6, 1.3, .7], [27, 6.2, 1.1, .7], [44, 7, .9, .6], [-70, 9.6, 1, .6]]
    blocks.extend(salvage)
    blocks.extend([[x, z, .55, .55] for x, z in BRAZIERS])
    # Revetment between the dry street and the flooded low lanes. Gaps carry the
    # central slip (u -12.6..12.6) and three lane stairs (u -50.5, -27.5, 23.75).
    for a, b in REVETMENT:
        blocks.append([(a + b) / 2, 22.4, (b - a) / 2, .35])
    blocks.extend([[u, v, .25, .25] for u, v in LANTERNS])
    blocks.extend([[u, v, 1.3 if abs(math.cos(a)) > .7 else .8, .8 if abs(math.cos(a)) > .7 else 1.3] for u, v, a in HANDCARTS])
    blocks.extend([[u, v, 2.6 if abs(math.cos(a)) > .7 else 1.1, 1.1 if abs(math.cos(a)) > .7 else 2.6] for u, v, a in WRECKS])
    markers = {'fk_' + k: list(v) for k, v in TARGETS.items()}
    markers.update(FK_goose1=[43, 60], FK_goose2=[46, 59], FK_leech=[39, 66])
    return dict(
        id='brookhollow', name='Brookhollow', frame=L.settlement_frame(2680, 203).json(),
        area=[-112, -82, 112, 100], anchor_uv=[0, 20],
        residency=dict(build=330, show=245, park=290, drop=400),
        quests=['lowmark.side.flood_kitchen'],
        # Quest flags the client shows in the world (fire, fed households).
        present=['FK_started', 'FK_fire_lit', 'FK_meal_cooked', 'FK_household1_fed', 'FK_household2_fed', 'FK_household3_fed', 'FK_household4_fed', 'FK_done'],
        nav=dict(kind='areas', envelope=[-90, -65, 90, 85], walk=[[0, 1, 90, 66], [0, 75.5, 3.45, 8.5]], blocks=blocks),
        points=markers, respawn={'fk_shelter': [0, 1]},
        waypoints=[[[-88, 9.5], [-60, 4.5], [-30, 3], [0, 3], [30, 3.5], [60, 4.5], [88, 6]],
                   [[0, 3], [0, 17], [0, 40], [0, 62]]],
        gates={'west': [-88, 9.5], 'east': [88, 6]},
        client=dict(buildings=buildings, people=PEOPLE, salvage=salvage, braziers=BRAZIERS, lanterns=LANTERNS,
                    handcarts=HANDCARTS, wrecks=WRECKS, revetment=REVETMENT, street=1.45, lanes=-.45, flood=-.05))
