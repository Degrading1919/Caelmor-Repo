"""Shared layout for the connected Whisperflow-Brookhollow trial.

One plan feeds the browser (plan.js) and the authoritative host (plan.tsv), so
the rendered road, town blocks and collision come from the same numbers.

Frames
  Landing local (x,z): Whisperflow's art frame. East = 2342+(x+z)/sqrt2,
                       north = 282+(x-z)/sqrt2. Y=0 at the 59.65 m datum.
  Town (u,v):          metres east and south of Brookhollow's mapped centre
                       (2680,203). x = 183.14+(u-v)K, z = 294.86+(u+v)K.

Geography decisions (trial only, recorded in the report):
  * Brookhollow stays at its mapped centre. The road follows the mapped
    brookhollow_to_landing trace; only a town gate point is added where the
    trace would run through a house row.
  * The road meets the river at the Landing, as mapped. The crossing is
    Maelin's ferry (POI R1), opened by the existing quest_done flag.
  * The Landing art panel is a compact restaging with its own river line. A
    visual connector channel carries that river round to the mapped lower
    reach past Brookhollow. It is not a hydrology change.
"""
from pathlib import Path
import math, json
W = Path('.work')
W.mkdir(exist_ok=True)
K = math.sqrt(.5)
CONTROLS = Path('../../Scripts/terrain_generation/lowmark_controls.json')
HEIGHTS = Path('../../../MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy')
data = json.loads(CONTROLS.read_text(encoding='utf-8-sig'))

def local(e, n):
    return [round((e - 2342 + n - 282) * K, 3), round((e - 2342 - n + 282) * K, 3)]

def town(u, v):
    return [round(183.141 + (u - v) * K, 3), round(294.863 + (u + v) * K, 3)]

def catmull(points, step=2.0):
    """Uniform Catmull-Rom through the control points, resampled every ~step metres."""
    p = [points[0]] + points + [points[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        n = max(1, int(math.dist(b, c) / step))
        for k in range(n):
            t = k / n
            out.append([round(.5 * ((2 * b[j]) + (-a[j] + c[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                        + (-a[j] + 3 * b[j] - 3 * c[j] + d[j]) * t ** 3), 3) for j in (0, 1)])
    out.append(points[-1])
    return out

# ---- Road -----------------------------------------------------------------
source = next(r for r in data['routes'] if r['id'] == 'brookhollow_to_landing')
mapped = [local(x * 3456, y * 3072) for x, y in source['points']]   # Brookhollow first
# Ferry: the Landing dock end (4,7.3) to the far-bank slip (4,24.6). Then the
# far-bank clearing, then the mapped trace from (2365,217) to the town gate.
FERRY = [[4, 7.1], [4, 24.6]]
gate_outer, gate = town(-112, 17), town(-88, 9.5)
controls = [[4, 24.6], [2.5, 31], [-6, 40], mapped[3], mapped[2], mapped[1], gate]
road = catmull(controls, 2.0)
for _ in range(2):   # Chaikin passes soften the joins between control spans
    road = [road[0]] + [[round(a[j] * w + b[j] * (1 - w), 3) for j in (0, 1)] for a, b in zip(road, road[1:]) for w in (.75, .25)] + [road[-1]]
    road = road[:1] + [p for k, p in enumerate(road[1:-1]) if k % 2 == 0] + road[-1:]
route = FERRY + road          # host corridor polyline, ferry lane first

# ---- River connector -------------------------------------------------------
# The art river narrows and curves towards +z at both panel edges. Continue it
# downstream from the west edge to the mapped lower reach (brook_reach 2680,114)
# and upstream from the east edge back towards the north.
reach = local(2680, 114)
river_down = catmull([[-123, 46.8], [-140, 61], [-148, 86], [-133, 113], [-98, 136], [-50, 161],
                      [0, 196], [45, 251], [95, 318], reach, [160, 412], [222, 474], [300, 560]], 4.0)
river_up = catmull([[123, 52.2], [140, 60], [163, 52], [180, 24], [192, -20], [200, -80], [205, -140]], 4.0)

# ---- Brookhollow -----------------------------------------------------------
size = dict(shelter=(14, 10), glass=(9, 8), lamb=(13, 10), mender=(9, 8), home=(8, 7), trade=(11, 8))
# type, centre (u,v), quarter turns. Working facades face +v at 0.
parcels = [
    ('shelter', 0, -10, 0), ('glass', -16, -9, 0), ('mender', 15, -9, 0),
    ('trade', -30, -7, 0), ('home', -43, -4, 0), ('home', -54, -2, 0),
    ('home', -66, 0, 0), ('trade', -80, 1, 0), ('home', 28, -10, 0), ('trade', 41, -9, 0),
    ('trade', -19, 12, 2), ('home', -33, 14, 2), ('home', -45, 17, 2), ('home', -60, 19, 2),
    ('home', 18, 10, 2), ('trade', 31, 11, 2), ('home', 47, 12, 2),
    ('home', -10, 28, 1), ('home', 11, 27, -1), ('home', -24, 30, 0), ('home', 28, 28, 0),
    ('lamb', -13, 46, 0), ('trade', 11, 45, 0), ('home', -31, 47, 0), ('home', -44, 48, 0),
    ('home', 26, 45, 0), ('home', 40, 46, 0), ('home', 55, 45, 0),
    ('home', -38, -25, 0), ('home', -22, -27, 0), ('home', -9, -31, 0), ('home', 6, -29, 0),
    ('home', 19, -28, 0), ('home', 32, -29, 0), ('home', 48, -27, 0), ('home', -57, -29, 0)]
buildings = []
blocks = [[-16, 63, 5, .92], [-28, 65, 4.6, .96], [11, 63, 4.7, .92]]   # drying trestles
for i, (kind, u, v, r) in enumerate(parcels):
    w, d = size[kind]
    if r % 2:
        w, d = d, w
    buildings.append([kind, u, v, r, w / 2, d / 2, 101 + i])
    blocks.append([u, v, w / 2 + .46, d / 2 + .46])
blocks.extend([[2.5, -4, 1.2, 1.2], [-13, 51, 6.5, 1.8]])               # well, Lamb river door stage
# Revetment between the dry street and the flooded low lanes. Gaps carry the
# central slip (u -12..12) and two lane stairs.
for a, b in [(-90, -64), (-56, -52), (-41, -37.5), (-26, -14), (14, 21), (38, 43), (52, 90)]:
    blocks.append([(a + b) / 2, 22.4, (b - a) / 2, .35])

targets = dict(shelter=(0, -2), nan=(-1, -3.4), hearth=(2.4, -2.3), loft_crates=(-6, -3), flood_wall=(-4.8, -4.2),
               wet_wood=(5, -3), stores=(6, -2), water_step=(0, 21),
               household1=(-7, 2), household2=(-4, 4), household3=(3, 4), household4=(6, 3), crew=(8, 2), family=(9, 3.5),
               feeding_traces=(26, 60), cover=(28, 62), sentinel=(33, 63), flock_far=(38, 65), recovery=(35, 66),
               nesting=(48, 64), stakes=(45, 64), deep_water=(40, 67),
               lanes_clearing=(8, 0), extra_night=(7, 1), all_fed=(7, 0), shelter_post1=(-6, -4), shelter_post2=(6, -4),
               shelter_post3=(-7, 1), shelter_post4=(7, 1),
               nest_north=(48, 61), nest_east=(51, 64), nest_south=(48, 67), nest_west=(45, 64))
markers = {'fk_' + k: v for k, v in targets.items()}
markers.update(FK_goose1=(43, 60), FK_goose2=(46, 59), FK_leech=(39, 66))

# Ambient residents: role, home point (u,v), loop radius. Presentation only.
people = [('dock', -15, 61, 2), ('dock', -3, 64, 1.5), ('dock', 3, 72, 1.5), ('dock', -27, 63, 2), ('dock', 12, 61, 2),
          ('wader', -6, 40, 6), ('wader', 6, 52, 5), ('wader', -22, 37, 5), ('wader', 18, 38, 4),
          ('street', -24, 2, 9), ('street', -48, 6, 8), ('street', 22, 1, 9), ('street', 36, 3, 7), ('street', -62, 9, 6),
          ('street', -8, 5, 4), ('queue', 10, 5, .6), ('queue', 12, 6, .6), ('queue', 14, 5.5, .6),
          ('door', -16, -3.6, .4), ('door', 15, -3.4, .4), ('door', -30, -1.8, .4), ('door', -19, 6.6, .4),
          ('back', -30, -20, 5), ('back', 12, -22, 5), ('back', 40, -20, 4),
          ('slip', -4, 15, 3), ('slip', 5, 17, 3), ('slip', 1, 12, 2)]


def heights():
    import numpy as np
    grid = np.load(HEIGHTS)
    assert grid.shape == (385, 433)
    # Light Gaussian smoothing (sigma 1.1 samples) removes 8 m bilinear facets.
    k = np.array([math.exp(-(i * i) / (2 * 1.1 ** 2)) for i in range(-3, 4)])
    k /= k.sum()
    g = grid.copy()
    g = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 3, mode='edge'), k, 'valid'), 1, g)
    g = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode='edge'), k, 'valid'), 0, g)
    window = g[0:72, 262:376]          # north 0-568, east 2096-2992
    window.astype('<f4').tofile(W / 'vale.bin')
    return dict(rows=72, cols=114, row0=0, col0=262, step=8, datum=59.65)


def write():
    grid = heights()
    plan = dict(frame=dict(K=K, town=[183.141, 294.863]), grid=grid, ferry=FERRY, road=road, route=route,
                river=[river_down, river_up], buildings=buildings, people=people, blocks=blocks, markers=markers)
    (W / 'plan.js').write_text('export default ' + json.dumps(plan, separators=(',', ':')), encoding='utf8')
    rows = [('path', p) for p in route] + [('block', b) for b in blocks] + list(markers.items())
    (W / 'plan.tsv').write_text(''.join(' '.join(map(str, [k, *v])) + '\n' for k, v in rows), encoding='utf8')
    length = sum(map(math.dist, road, road[1:]))
    print(f'Road {len(road)} samples {length:.0f} m; ferry {math.dist(*FERRY):.1f} m; '
          f'river {len(river_down)}+{len(river_up)} samples; {len(buildings)} buildings; {len(blocks)} blocks')


if __name__ == '__main__':
    write()
