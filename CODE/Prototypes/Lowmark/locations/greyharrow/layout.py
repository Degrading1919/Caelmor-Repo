"""Greyharrow (P05) at its mapped provisional core (3134, 751). Town frame: u east,
v south. The side branch wraps the core on its west and south; the town bridge,
gatehouse, bell tower (P25), docks and winter boom face that water, and The Bank
Walk's stretch of bank (M04) lies downstream of the docks.

Placement notes (trial presentation, recorded in the report):
  * The controls file flags the road's branch crossing but builds none. A timber
    town bridge stands 28 m east of the flagged point, on the straight reach.
  * Tower, docks and boom have no approved XY; they follow POI P05/P25 rules
    (tower louvres overlook side-branch water, boom across the dock mouth).
  * Scope (TC-19) stays open: 30 roofs, inside the 25-40 compact-core proposal.
  * The Bank Walk targets move from their greybox compression to this bank.
"""
import math

# kind, u, v, angle (deg, 0 = facade faces +v), w, d, floors, style, seed
# styles: 'stone' fieldstone ground floor with rendered timber above, 'render'
# limewashed timber frame on a plinth, 'store' plank and stone working building.
BUILDINGS = [
    ('gatehouse', -50, 43.5, 0, 7.5, 5.2, 3, 'stone', 1),
    ('tower', 0, 45, 0, 5.4, 5.4, 6, 'stone', 2),
    ('barracks', -24, 14, 90, 13, 7.5, 2, 'stone', 3),      # militia house, roster wall facing the square
    ('house', -6, 1, 2, 9.5, 7, 2, 'render', 4),            # tally house, north side of the square
    ('house', 9.5, 2, -3, 7, 6.5, 2, 'render', 5),
    ('house', 22, 16, -90, 10, 7.5, 2, 'stone', 6),         # Sayer house, east side of the square
    ('house', 22.5, 29, -86, 7, 6, 2, 'render', 7),
    ('house', -44.5, 29.7, 25, 7, 6, 2, 'render', 8),       # Gate Street, north side
    ('house', -36, 25.4, 22, 6.5, 6, 2, 'stone', 9),
    ('house', -31.7, 39.4, -154, 6.5, 5.5, 1, 'render', 10),  # Gate Street, south side
    ('house', -21.5, 34.6, -157, 7, 5.5, 2, 'stone', 11),
    ('house', -12, 44.5, 178, 6, 5, 1, 'render', 12),
    ('house', 13.5, 44.5, -176, 6, 5.5, 1, 'render', 13),
    ('store', 41, 43, -92, 9, 6.5, 1, 'store', 14),         # Coombe ice house above the dock basin
    ('house', 40, 25, -84, 7, 6, 2, 'render', 15),
    ('house', 36.5, 9, -78, 7.5, 6.5, 2, 'stone', 16),
    ('house', 28, -8, -40, 7, 6, 2, 'render', 17),
    ('house', -8.5, -9, 88, 7, 6, 2, 'stone', 18),          # North Street
    ('house', 11, -11, -92, 7, 6, 1, 'render', 19),
    ('house', -9, -23, 93, 7.5, 6, 2, 'render', 20),
    ('house', 11.5, -25, -86, 6.5, 6, 2, 'stone', 21),
    ('house', -8, -37, 85, 6.5, 5.5, 1, 'render', 22),
    ('house', 10.5, -38, -90, 7, 6, 2, 'render', 23),
    ('house', -34, -2, 20, 7, 6, 2, 'stone', 24),           # back lane
    ('house', -47, 8, 40, 6.5, 6, 1, 'render', 25),
    ('house', -52, -13, 52, 7, 6, 2, 'render', 26),
    ('house', 36, -24, -30, 7, 6, 1, 'render', 27),
    ('store', 24, -29, -12, 9, 6, 1, 'store', 28),
]

_BANK = []


def bank(t, h):
    """The Bank Walk stretch: station t metres downstream along the real branch
    centreline from its point nearest (19, 76), h metres from the centreline
    towards the town."""
    line = _BANK
    i0 = min(range(len(line)), key=lambda i: (line[i][0] - 19) ** 2 + (line[i][1] - 76) ** 2)
    s, i = 0.0, i0
    while i + 1 < len(line):
        a, b = line[i], line[i + 1]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if s + L >= t:
            f = (t - s) / L
            d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            n = (d[1], -d[0])          # left of the downstream direction: the town side
            return [round(a[0] + f * (b[0] - a[0]) + h * n[0], 2), round(a[1] + f * (b[1] - a[1]) + h * n[1], 2)]
        s += L
        i += 1
    raise ValueError(t)


def _branch_dist(u, v):
    best = 1e9
    for (a, b), (c, d) in zip(_BANK, _BANK[1:]):
        x, y = c - a, d - b
        L2 = x * x + y * y
        t = max(0.0, min(1.0, ((u - a) * x + (v - b) * y) / L2)) if L2 else 0.0
        best = min(best, math.hypot(u - a - x * t, v - b - y * t))
    return best


def _chain(pts, gap=None, step=1.6, half=.35):
    out = []
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L = math.hypot(c - a, d - b)
        n = max(1, math.ceil(L / step))
        for i in range(n):
            t = (i + .5) / n
            u, v = a + (c - a) * t, b + (d - b) * t
            if gap and math.hypot(u - gap[0][0], v - gap[0][1]) < gap[1] + .6:
                continue
            hu = abs(c - a) / n / 2 + half
            hv = abs(d - b) / n / 2 + half
            out.append([round(u, 2), round(v, 2), round(hu, 2), round(hv, 2)])
    return out


def _revetment_blocks(half=7.2, k=2.15):
    pts = []
    u = -66.0
    while u <= 7.5:
        hi = None
        if abs(u + 50) >= 2.7 and abs(u + 5.2) >= 1.3:
            for vv in range(30, 92):
                if _branch_dist(u, vv) - half < k:
                    hi = float(vv)
                    break
        if hi is None:
            pts.append(None)
        else:
            lo = hi - 1
            for _ in range(22):
                m = (lo + hi) / 2
                if _branch_dist(u, m) - half > k:
                    lo = m
                else:
                    hi = m
            pts.append((u, lo))
        u += .8
    out, run = [], []
    for p in pts + [None]:
        if p is not None and len(run) < 3:
            run.append(p)
            continue
        if run:
            (u0, v0), (u1, v1) = run[0], run[-1]
            out.append([round((u0 + u1) / 2 + .4, 2), round((v0 + v1) / 2 - .35, 2), round((u1 - u0) / 2 + .55, 2), round(abs(v1 - v0) / 2 + .35, 2)])
        run = [p] if p is not None else []
    return out


def layout(L):
    frame = L.settlement_frame(3134, 751)
    _BANK[:] = [frame.uv(*p) for p in L.branch_line()]
    BW = dict(bw_tamsin=bank(22, 14.5), bw_stake=bank(24, 10.6), bw_measure1=bank(14, 10.1), bw_measure2=bank(30, 10.2),
              bw_measure3=bank(44, 10.1), bw_wrack=bank(9, 16.5), bw_repair=bank(36, 9.4), bw_restaked=bank(36, 9.4),
              bw_jam=bank(52, 7.2), bw_old_cord=bank(48.5, 9.6), bw_leaner=bank(60, 11.6), bw_leaner_fallen=bank(60, 11.6),
              bw_holder=bank(66.5, 10.4), bw_holder_stump=bank(66.5, 10.4), bw_old_tree=bank(73, 12.5),
              bw_upper=bank(38, 25.5), bw_lower=bank(62, 18.5), bw_stage=bank(63.5, 8.6),
              BW_skitter1=bank(50.5, 6.6), BW_skitter2=bank(53.8, 6.4), BW_skitter3=bank(51.2, 8.4), BW_skitter4=bank(54.6, 8.2), BW_skitter5=bank(52.8, 5.8))
    blocks = []
    for kind, u, v, a, w, d, floors, style, seed in BUILDINGS:
        if kind in ('gatehouse', 'tower'):
            continue
        # Rotated footprints are blocked by their bounding box, slightly shrunk.
        r = math.radians(a)
        hw = abs(w / 2 * math.cos(r)) + abs(d / 2 * math.sin(r))
        hd = abs(w / 2 * math.sin(r)) + abs(d / 2 * math.cos(r))
        k = .86 if a % 90 else 1
        blocks.append([u, v, round(hw * k + .4, 2), round(hd * k + .4, 2)])
    # Bank Walk cottages above the bank, the jam's driftroot mass and the old trees.
    up, lo = bank(38, 29), bank(62, 22.5)
    blocks += [[up[0], up[1], 3.4, 3.4], [lo[0], lo[1], 3, 3]]
    for p in (bank(73, 12.5), bank(66.5, 11.6)):
        blocks.append([p[0], p[1], .6, .6])
    # North palisade with its gate gap at u -4..4; gatehouse passage left open.
    for a, b in [(-64, -4), (4, 58)]:
        blocks.append([(a + b) / 2, -46, (b - a) / 2, .3])
    blocks.append([-55.6, 43.5, 1.6, 2.6]); blocks.append([-44.4, 43.5, 1.6, 2.6])   # gatehouse piers
    blocks.append([0, 45, 3.1, 3.1])                                                # tower
    # West and east flank palisades on the rampart (the north front is above).
    blocks.append([-65, -9.5, .35, 36.5]); blocks.append([57.5, -5, .8, 41.5])
    blocks.append([3, 25.5, 1.5, 1.5])                                               # market cross
    blocks.append([-65.25, 37.5, .45, 10.6])                                        # west flank to the revetment
    # South-east run from the east flank round the dock quarter to the basin,
    # open at the bank postern (44, 52.6) where the bank path leaves the town.
    blocks += _chain([[57, 36.5], [50, 47], [42, 54.5], [38.6, 55.4]], gap=([44, 52.6], 1.7))
    # Retaining wall between the upper town and the low dock quarter, open at
    # the dock lane's cutting (u 22.4-29.6 on the v = 39 run).
    blocks += [[8.0, 50, .45, 11], [15.0, 39.45, 7.5, .45], [31.3, 39.45, 1.75, .45], [34, 37.8, 1.05, 1.2], [46, 36.95, 11, .45]]
    # Crenellated breastwork on the river face, along the revetment line (the
    # client finds the same line: 2.15 m back from the branch's water edge),
    # open at the bridge and the water stair below the tower.
    blocks += _revetment_blocks()
    jam = bank(52, 6.8)
    return dict(
        id='greyharrow', name='Greyharrow', frame=L.settlement_frame(3134, 751).json(),
        area=[-140, -110, 140, 165], anchor_uv=[0, 20],
        residency=dict(build=340, show=250, park=300, drop=420),
        quests=['lowmark.side.bank_walk'],
        # Quest flags the client shows in the world (jam, leaner, stage, bank choice).
        present=['BW_started', 'BW_jam_cut', 'BW_JAM_SWUNG', 'BW_LEANER_FALLEN', 'BW_wood_given', 'BW_stage1_done', 'BW_LANDING_BUILT', 'BW_BANK_KEPT', 'BW_BANK_CUT'],
        # Walkable everywhere inside the envelope except blocks and river water;
        # decks are the bridge, the dock jetties and the shallows at the jam.
        nav=dict(kind='areas', envelope=[-130, -95, 120, 150], walk=[[-5, 27.5, 125, 122.5]], blocks=blocks, water=True,
                 decks=[[-50, 61, 1.5, 15.5], [26, 59, .9, 5], [36, 58.5, .9, 4.5], [jam[0], jam[1], 3.4, 2.2]]),
        points=BW,
        respawn={},
        # Prototype proposal, not production data: The Bank Walk's bank-top recovery
        # point "awaits zone composition" (LowmarkGameplay_Integration.md).
        # Radius covers the bank itself only (was 160 m, most of the town).
        recovery=[dict(id='greyharrow_bank_recovery', target='bw_tamsin', at=bank(26, 22), radius=40, all=['BW_started'])],
        # Shared work (CDR-6 §3.7 item 2a; Work_and_Skills BW.8): one cut credits
        # every present partner whose own step offers it. Prototype list: this
        # belongs as an additive content-schema field owned by Schema & Content.
        shared=['BW_cut_jam', 'BW_leaner_notch', 'BW_leaner_back'],
        waypoints=[[[-50, 77], [-50, 61], [-50, 46], [-50, 39], [-40, 35], [-28, 29.5], [-16, 24], [0, 22]],
                   [[0, 22], [2, 8], [2, -4], [2, -14], [1, -30], [0, -44], [0, -52]],
                   [[0, 22], [10, 34], [18, 36.5], [26, 39], [31, 44], [40, 49.5], [44, 52.6], [47, 55], bank(20, 20), bank(40, 17), bank(60, 15), bank(74, 18)]],
        gates={'road': [-50, 77]},
        client=dict(buildings=BUILDINGS, bank=dict(origin=[19, 76], dir=[60, 55]), plateau=4.45, quay=3.75))
