"""Brookhollow at its mapped centre (2680, 203). Town frame: u east, v south.

The dry high street runs along u; the revetment at v 22.4 holds the street
above the flooded low lanes; the quay and reed margin lie beyond v 58."""

SIZE = dict(shelter=(14, 10), glass=(9, 8), lamb=(13, 10), mender=(9, 8), home=(8, 7), trade=(11, 8), narrow=(6, 7), wide=(12, 7))
# type, centre (u,v), quarter turns, footprint jitter (du, dv). Working facades face +v at 0.
PARCELS = [
    ('shelter', 0, -10, 0), ('glass', -16, -9.4, 0), ('mender', 15, -8.6, 0),
    ('trade', -30.5, -7.2, 0), ('narrow', -40.5, -5.2, 0), ('home', -48.5, -3.8, 0), ('wide', -60.5, -2.2, 0),
    ('home', -72, -.6, 0), ('trade', -82, .8, 0), ('narrow', 25.5, -9.8, 0), ('home', 33.5, -10.4, 0), ('trade', 45, -9.1, 0),
    ('trade', -19, 12.2, 2), ('narrow', -29.5, 13.6, 2), ('home', -37.5, 14.8, 2), ('wide', -49, 16.4, 2), ('home', -61, 18.2, 2),
    ('home', 18.5, 10.4, 2), ('trade', 31, 11.4, 2), ('narrow', 41, 12.2, 2), ('home', 49.5, 12.6, 2),
    ('home', -10, 28, 1), ('home', 11, 27.4, -1), ('narrow', -23.5, 30.2, 0), ('home', 28, 28.6, 0),
    ('lamb', -13, 46, 0), ('trade', 11, 45.2, 0), ('home', -31, 47.4, 0), ('narrow', -42, 48.2, 0),
    ('home', 26, 45.4, 0), ('wide', 41, 46.6, 0), ('home', 55, 45.2, 0),
    ('home', -38, -25.4, 0), ('wide', -22.5, -27.6, 0), ('home', -9, -31.2, 0), ('narrow', 4, -29.6, 0),
    ('home', 19, -28.4, 0), ('home', 32, -29.2, 0), ('wide', 48, -27.4, 0), ('home', -57, -29.6, 0)]

TARGETS = dict(shelter=(0, -2), nan=(-1, -3.4), hearth=(2.4, -2.3), loft_crates=(-6, -3), flood_wall=(-4.8, -4.2),
               wet_wood=(5, -3), stores=(6, -2), water_step=(0, 21),
               household1=(-7, 2), household2=(-4, 4), household3=(3, 4), household4=(6, 3), crew=(8, 2), family=(9, 3.5),
               feeding_traces=(26, 60), cover=(28, 62), sentinel=(33, 63), flock_far=(38, 65), recovery=(35, 66),
               nesting=(48, 64), stakes=(45, 64), deep_water=(40, 67),
               lanes_clearing=(8, 0), extra_night=(7, 1), all_fed=(7, 0), shelter_post1=(-6, -4), shelter_post2=(6, -4),
               shelter_post3=(-7, 1), shelter_post4=(7, 1),
               nest_north=(48, 61), nest_east=(51, 64), nest_south=(48, 67), nest_west=(45, 64))

# Ambient residents: role, home point (u,v), loop radius. Presentation only.
PEOPLE = [('dock', -15, 61, 2), ('dock', -3, 64, 1.5), ('dock', 3, 72, 1.5), ('dock', -27, 63, 2), ('dock', 12, 61, 2),
          ('wader', -6, 40, 6), ('wader', 6, 52, 5), ('wader', -22, 37, 5), ('wader', 18, 38, 4),
          ('street', -24, 2, 9), ('street', -48, 6, 8), ('street', 22, 1, 9), ('street', 36, 3, 7), ('street', -62, 9, 6),
          ('street', -8, 5, 4), ('street', 52, 4, 6), ('street', -74, 6, 5),
          ('queue', 10, 5, .6), ('queue', 12, 6, .6), ('queue', 14, 5.5, .6), ('queue', 16, 6.4, .6), ('queue', 18, 5.6, .6),
          ('door', -16, -3.6, .4), ('door', 15, -3.4, .4), ('door', -30, -1.8, .4), ('door', -19, 6.6, .4),
          ('carry', -40, 3, 10), ('carry', 30, 4, 8), ('carry', -4, 9, 6),
          ('sit', -9, 7.6, .2), ('sit', -6.4, 8.2, .2), ('sit', 21.5, 6.8, .2), ('sit', -55.5, 9.4, .2), ('sit', -66, 10.6, .2),
          ('back', -30, -20, 5), ('back', 12, -22, 5), ('back', 40, -20, 4),
          ('slip', -4, 15, 3), ('slip', 5, 17, 3), ('slip', 1, 12, 2)]


def layout(L):
    buildings = []
    blocks = [[-16, 63, 5, .92], [-28, 65, 4.6, .96], [11, 63, 4.7, .92]]   # drying trestles
    for i, (kind, u, v, r) in enumerate(PARCELS):
        w, d = SIZE[kind]
        if r % 2:
            w, d = d, w
        buildings.append([kind, u, v, r, w / 2, d / 2, 101 + i])
        blocks.append([u, v, w / 2 + .46, d / 2 + .46])
    blocks.extend([[2.5, -4, 1.2, 1.2], [-13, 51, 6.5, 1.8]])               # well, Lamb river door stage
    # Salvage stacks and evacuee furniture along the dry street edge (presentation in location.js).
    salvage = [[-35, 6.4, 1.1, .7], [-52, 8.6, 1.3, .7], [27, 6.2, 1.1, .7], [44, 7, .9, .6], [-70, 9.6, 1, .6]]
    blocks.extend(salvage)
    # Revetment between the dry street and the flooded low lanes. Gaps carry the
    # central slip (u -12..12) and two lane stairs.
    for a, b in [(-90, -64), (-56, -52), (-41, -37.5), (-26, -14), (14, 21), (38, 43), (52, 90)]:
        blocks.append([(a + b) / 2, 22.4, (b - a) / 2, .35])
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
        client=dict(buildings=buildings, people=PEOPLE, salvage=salvage, street=1.45, lanes=-.27, flood=-.05))
