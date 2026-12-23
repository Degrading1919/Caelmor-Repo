"""Roads and river connectors between locations.

Roads follow the mapped controls routes. Only location gate points are added
where a mapped trace would run through a house row. The controls file flags
water crossings but invents none ("no bridge, ford or runtime navigation
invented"); the presentation structures here are PROVISIONAL prototype
placements, not approved geography: Maelin's ferry and the far-bank start of
the Brookhollow road (open under TC-13) and the Greyharrow town bridge, 28 m
east of the flagged crossing. No mapped point is moved. See PROVISIONAL.md.
"""
import math
from build import branch_line, catmull, chaikin, route_points, reach, hydro, length


def stations(line):
    s = [0.0]
    for a, b in zip(line, line[1:]):
        s.append(s[-1] + math.dist(a, b))
    return s


def nearest_station(line, p):
    s = stations(line)
    return s[min(range(len(line)), key=lambda i: math.dist(line[i], p))]


def network(ctx, loc):
    wf, bh, gh = loc['whisperflow'], loc['brookhollow'], loc['greyharrow']
    routes = []
    # Maelin's ferry lane: the Landing dock end to the far-bank slip. Shut until
    # The True Line's completion flag. The host enforces the gate.
    ferry = [[4, 6.0], [4, 24.6]]
    routes.append(dict(id='ferry', kind='ferry', name="Maelin's ferry", line=ferry, half=.36,
                       gate=dict(flag='quest_done', notice='The crossing is shut until the true post reads clear', box=[3.4, 7.6, 4.6, 24.2])))
    # Landing to Brookhollow: identical controls to the Brook Road trial.
    m = route_points('brookhollow_to_landing')            # Brookhollow first
    controls = [[4, 24.6], [2.5, 31], [-6, 40], m[3], m[2], m[1], bh['gates']['west']]
    road = chaikin(catmull(controls, 2.0))
    routes.append(dict(id='brookhollow_to_landing', kind='road', name='Brookhollow road', line=road, half=4.2))
    # Brookhollow to Greyharrow: the mapped trace between the two centres, from
    # Brookhollow's east gate to the south abutment of the Greyharrow bridge.
    g = route_points('brookhollow_to_greyharrow')         # Brookhollow first
    controls = [bh['gates']['east'], g[1], g[2], g[3], g[4], gh['gates']['road']]
    road = chaikin(catmull(controls, 2.0))
    routes.append(dict(id='brookhollow_to_greyharrow', kind='road', name='Greyharrow road', line=road, half=4.2))

    rivers = []
    # Whisperflow's art river continued downstream past Brookhollow's quay to the
    # Greyharrow confluence and the region exit (trial presentation, not hydrology).
    brook, _ = reach('brookhollow_to_grey_confluence')
    exit_, _ = reach('confluence_to_region_exit')
    down = catmull([[-123, 46.8], [-140, 61], [-148, 86], [-133, 113], [-98, 136], [-50, 161], [0, 196], [45, 251], [95, 318]]
                   + brook + exit_[1:], 4.0)
    conf, conf_level = hydro('grey_confluence')
    sc = nearest_station(down, conf)
    rivers.append(dict(id='whisperflow_down', line=down, half=[[0, 2.4], [110, 13.5]],
                       level=[[0, 0], [460, -.05], [700, -.13], [sc, conf_level + .02], [length(down), conf_level - .3]], silt=.3))
    up = catmull([[123, 52.2], [140, 60], [163, 52], [180, 24], [192, -20], [200, -80], [205, -140]], 4.0)
    rivers.append(dict(id='whisperflow_up', line=up, half=[[0, 5.9], [60, 8.5]], level=[[0, 0]], silt=.3))
    # Greyharrow side branch from the boundary inflow round the town to the confluence.
    branch = branch_line()
    levels = []
    for nid in ('grey_in', 'grey_up', 'grey_town_water', 'grey_lower', 'grey_confluence'):
        p, lv = hydro(nid)
        levels.append([round(nearest_station(branch, p), 1), round(lv, 3)])
    rivers.append(dict(id='greyharrow_branch', line=branch, half=[[0, 7.2]], level=levels, silt=.45))
    return dict(routes=routes, rivers=rivers)
