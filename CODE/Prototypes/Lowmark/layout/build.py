"""Build the shared world description for the Lowmark connected client and host.

One file, .work/world.json, feeds both the browser and the authoritative host,
so rendered roads, location blocks, nav areas and quest markers come from the
same numbers. Locations are discovered from locations/*/layout.py: adding a
location adds a folder, never an edit here or in core client or host code.

World frame: Whisperflow's Landing-local metres. East = 2342+(x+z)/sqrt2,
north = 282+(x-z)/sqrt2, y=0 at the 59.65 m datum. A location frame is an
origin and an angle: x = ox + u cos a - v sin a, z = oz + u sin a + v cos a.
"""
from pathlib import Path
import importlib.util, json, math, sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
REPO = ROOT.parents[2]
W = ROOT / '.work'
W.mkdir(exist_ok=True)
K = math.sqrt(.5)
DATUM = 59.65
CONTROLS = json.loads((REPO / 'CODE/Scripts/terrain_generation/lowmark_controls.json').read_text(encoding='utf-8-sig'))
HEIGHTS = REPO / 'MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy'
MAP = (3456, 3072)


def local(e, n):
    """Map metres (east, north) to world x,z."""
    return [round((e - 2342 + n - 282) * K, 3), round((e - 2342 - n + 282) * K, 3)]


def mapped(xy):
    return local(xy[0] * MAP[0], xy[1] * MAP[1])


class Frame:
    def __init__(self, origin, angle=0.0):
        self.o, self.a = origin, angle
        self.c, self.s = math.cos(angle), math.sin(angle)

    def world(self, u, v):
        return [round(self.o[0] + u * self.c - v * self.s, 3), round(self.o[1] + u * self.s + v * self.c, 3)]

    def uv(self, x, z):
        dx, dz = x - self.o[0], z - self.o[1]
        return [dx * self.c + dz * self.s, -dx * self.s + dz * self.c]

    def json(self):
        return dict(origin=self.o, angle=self.a)


# Map-aligned settlement frame: u east, v south. Brookhollow's original frame.
def settlement_frame(e, n):
    return Frame(local(e, n), math.pi / 4)


def catmull(points, step=2.0):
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


def chaikin(line, passes=2):
    for _ in range(passes):
        line = [line[0]] + [[round(a[j] * w + b[j] * (1 - w), 3) for j in (0, 1)] for a, b in zip(line, line[1:]) for w in (.75, .25)] + [line[-1]]
        line = line[:1] + [p for k, p in enumerate(line[1:-1]) if k % 2 == 0] + line[-1:]
    return line


def route_points(rid):
    r = next(r for r in CONTROLS['routes'] if r['id'] == rid)
    return [mapped(p) for p in r['points']]


def hydro(nid):
    node = next(n for n in CONTROLS['hydrology']['nodes'] if n['id'] == nid)
    return mapped(node['xy']), node['water_level_m'] - DATUM


def reach(rid):
    r = next(r for r in CONTROLS['hydrology']['reaches'] if r['id'] == rid)
    return [mapped(p) for p in r['points']], r['half_width_m']


def length(line):
    return sum(map(math.dist, line, line[1:]))


def branch_line():
    """Greyharrow side branch centreline (world), boundary inflow to confluence."""
    line = []
    for rid in ('greyharrow_boundary_inflow', 'greyharrow_upper_branch', 'greyharrow_town_branch', 'greyharrow_lower_branch'):
        pts, _ = reach(rid)
        line += pts if not line else pts[1:]
    return catmull(line, 3.0)


class Context:
    """Helpers handed to every location layout."""
    K, DATUM = K, DATUM
    local, mapped, catmull, chaikin = staticmethod(local), staticmethod(mapped), staticmethod(catmull), staticmethod(chaikin)
    Frame, settlement_frame, route_points, hydro, reach = Frame, staticmethod(settlement_frame), staticmethod(route_points), staticmethod(hydro), staticmethod(reach)
    branch_line = staticmethod(branch_line)
    controls = CONTROLS


def heights(rows=(0, 124), cols=(262, 424)):
    import numpy as np
    grid = np.load(HEIGHTS)
    assert grid.shape == (385, 433)
    # Light Gaussian smoothing (sigma 1.1 samples) removes 8 m bilinear facets.
    k = np.array([math.exp(-(i * i) / (2 * 1.1 ** 2)) for i in range(-3, 4)])
    k /= k.sum()
    g = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 3, mode='edge'), k, 'valid'), 1, grid)
    g = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 3, mode='edge'), k, 'valid'), 0, g)
    window = g[rows[0]:rows[1], cols[0]:cols[1]]
    window.astype('<f4').tofile(W / 'world.bin')
    return dict(rows=rows[1] - rows[0], cols=cols[1] - cols[0], row0=rows[0], col0=cols[0], step=8, datum=DATUM)


def load(path):
    spec = importlib.util.spec_from_file_location('layout_' + path.parent.name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def convert(loc):
    """World-frame copies of every location-local coordinate the host needs."""
    f = Frame(loc['frame']['origin'], loc['frame']['angle'])
    loc['anchor'] = f.world(*loc.get('anchor_uv', [0, 0]))
    loc['points'] = {k: f.world(*v) for k, v in loc.get('points', {}).items()}
    loc['respawn'] = {k: f.world(*v) for k, v in loc.get('respawn', {}).items()}
    loc['waypoints'] = [[f.world(*p) for p in line] for line in loc.get('waypoints', [])]
    loc['gates'] = {k: f.world(*v) for k, v in loc.get('gates', {}).items()}
    return loc


def shim():
    """Unity-free copy of the design-folder resource node system for the host build."""
    path = REPO / 'DESIGNS/Networking & Persistence/ResourceNodeRuntimeSystem.cs'
    src = path.read_text(encoding='utf-8-sig')
    assert src.count('using UnityEngine;') == 1
    (W / path.name).write_text(src.replace('using UnityEngine;', 'using Vector3 = System.Numerics.Vector3;'), encoding='utf8')


def trunks(locations, routes, clear=.25):
    """WS2: solid verge tree trunks for host collision, exported from core/verge.js
    into layout/verge_trunks.json (see FRAMEWORK.md). Trunks that would crowd a
    quest point, gate, spawn, waypoint or route are dropped, so nothing authored
    is ever blocked. Each kept trunk is [x, z, blocking radius]."""
    path = HERE / 'verge_trunks.json'
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding='utf8'))['trunks']
    keep_pts = []
    for l in locations:
        keep_pts += list(l['points'].values()) + list(l['gates'].values()) + list(l['respawn'].values())
        keep_pts += [p for line in l['waypoints'] for p in line]
        if 'spawn' in l:
            keep_pts.append(l['spawn'])
    segs = [(a, b, r['half']) for r in routes for a, b in zip(r['line'], r['line'][1:])]

    def seg_d(p, a, b):
        ux, uz = b[0] - a[0], b[1] - a[1]
        L = ux * ux + uz * uz or 1e-6
        t = max(0.0, min(1.0, ((p[0] - a[0]) * ux + (p[1] - a[1]) * uz) / L))
        return math.dist(p, (a[0] + ux * t, a[1] + uz * t))
    out = []
    for x, z, r in raw:
        R = r + clear
        if any(math.dist((x, z), q) < R + 1.5 for q in keep_pts):
            continue
        if any(abs(x - a[0]) < 60 and abs(z - a[1]) < 60 and seg_d((x, z), a, b) < half + R + .3 for a, b, half in segs):
            continue
        out.append([round(x, 2), round(z, 2), round(R, 2)])
    return out


def write():
    import routes
    shim()
    ctx = Context()
    locations = []
    for path in sorted((ROOT / 'locations').glob('*/layout.py')):
        loc = load(path).layout(ctx)
        loc.setdefault('module', f'locations/{path.parent.name}/location.js')
        locations.append(convert(loc))
    net = routes.network(ctx, {l['id']: l for l in locations})
    world = dict(frame=dict(K=K, datum=DATUM), grid=heights(), routes=net['routes'], rivers=net['rivers'], locations=locations)
    if net.get('open'):
        world['open'] = net['open']
        world['open']['trunks'] = trunks(locations, net['routes'])
    text = json.dumps(world, separators=(',', ':'))
    (W / 'world.json').write_text(text, encoding='utf8')
    print('World: ' + '; '.join(f"{r['id']} {length(r['line']):.0f} m" for r in net['routes'])
          + f"; {len(net['rivers'])} rivers; locations " + ', '.join(f"{l['id']} ({len(l['points'])} points)" for l in locations))


if __name__ == '__main__':
    sys.path.insert(0, str(HERE))
    write()
