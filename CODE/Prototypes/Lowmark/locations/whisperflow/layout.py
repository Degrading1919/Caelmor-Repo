"""Whisperflow Landing: the reviewed Whisperflow art panel and LandingLive gameplay
placements, unchanged. Landing-local metres are also the world frame."""


def layout(L):
    points = {
        'arrival': (-3.7, -2), 'maelin': (-2, -6), 'hollis': (.75, -5.6), 'nan': (-12.5, -9),
        'wynn': (-6.9, -8), 'tovin': (-11.6, -6.5), 'dace': (15, -9), 'false_post': (-1.5, -1.25),
        'old_post': (32, -2), 'footing': (46, -.8), 'maelin_footing': (43, -2), 'coppice': (-33, -19),
        'timber': (-35, -20), 'skiff': (-15.4, -2), 'grain': (-9, -9), 'trunk': (-12, -7.5), 'stores_sacks': (-20.5, -17.5),
        'camp': (-23, -27), 'fire': (-24, -26), 'maelin_camp': (-22, -28), 'hollis_camp': (-21, -26),
        'nan_camp': (-26.5, -25), 'tovin_camp': (-24, -28), 'ansel': (-20, -27), 'chalk_ring': (-22, -25),
        'crossing': (3, -1), 'silt1': (43, -1), 'silt2': (49, 0), 'silt3': (45, -5), 'leech': (50, -5),
        'goose1': (25, -3), 'goose2': (28, -4), 'boar': (-14, -23), 'wild_boar': (-37, -38),
        'wreck1': (-18, -2), 'wreck2': (-16, -5), 'wreck3': (-19, -6), 'maelin_return': (-2, -6),
        'dace_camp': (-25, -29), 'wynn_camp': (-22, -30), 'true_post': (46, -.6)}
    # Polish 6 (blind playtest 5: "Nan stands in the flames"): her camp stand was 1 m from the fire's
    # centre, inside the stone ring; it is now 2.7 m out on the west side, her trunk behind her.
    return dict(
        id='whisperflow', name='Whisperflow Landing', frame=L.Frame([0, 0], 0).json(),
        area=[-123, -98, 123, 22], residency='panel',
        quests=['lowmark.main.01_true_line'],
        present=['quest_done', 'TL_STONE_KEPT', 'TL_STONE_PUBLIC', 'post_found', 'trunk_done', 'crossing_closed', 'sack1_done', 'sack2_done', 'sack3_done'],   # polish 6: the writ comes down, delivered sacks stay
        # LandingLive's baked 20 cm walk mask. Inside the claim box the mask alone decides.
        nav=dict(kind='mask', file='../LandingLive/walkable.bin', cols=521, rows=336, x0=-52, z0=-59, cell=.2, claim=[-52.1, -59.1, 52.1, 6]),
        points={k: list(v) for k, v in points.items()},
        respawn={'_default': [13, -10]},
        spawn=[-14, -15],   # WS4: up the road from the high landing, so the first lesson is walking down to the argument
        waypoints=[[[-23, -27], [-14, -15], [-6, -6.5], [-3.7, -2], [2.5, .4], [4, 4.5], [4, 6]],
                   [[46, -.8], [32, -2.5], [18, -2], [8, -1], [4, 1.5]]],
        gates={'ferry': [4, 6]},
        # The Landing after The True Line (the quest's end: the river falls by
        # morning, Maelin takes the player across first, then the grain). Once
        # the flag is presented the waiting carts and their horses have gone over
        # (yard actors 0-7), most of the queue has gone with them, and the few who
        # stay keep a settled camp at the high landing fire.
        client=dict(panel=dict(x=123, z0=-98, z1=98, blend=24),
                    settled=dict(flag='quest_done', gone=[0, 1, 2, 3, 4, 5, 6, 7],
                                 # yard bystanders (actor index) -> new home at the camp; the rest have crossed
                                 stay={14: [-20.2, -24.2], 17: [-27.4, -25.2], 19: [-19.8, -30.6]},
                                 bedrolls=[[-26.9, -28.7, .4], [-20.3, -29.6, -.9], [-27.6, -24.1, 1.9], [-25.4, -30.9, 1.2]],
                                 bundles=[[-27.2, -27.7, .3], [-19.5, -28.7, 1.1], [-24.3, -31.2, 2.2]],
                                 sacks=[[-29.4, -25.6, 1.3]])))
