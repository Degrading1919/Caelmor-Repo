"""Step 2b (Blender, background): read the small painted marks off the concept sources, so every item gets its own without hand placing.

blender -b --factory-startup -P marks.py -- <out json> <ids with commas>
The models leave these marks out on purpose (`painted_later` in models/audit.json). Each becomes an outline in centimetres, side view.
"""
import bpy, sys, os, json
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); D = ROOT + '/concepts/blend/'
KIND = {'flute': 'groove', 'ripple': 'groove', 'cut_mark': 'groove', 'joint': 'groove', 'charcoal': 'dark', 'edge_light': 'light', 'ground_edge': 'light', 'glint': 'light', 'rust': 'patch', 'verdigris': 'patch', 'dimple': 'dimple', 'butt_patch': 'dark'}
SET = {'groove': dict(depth=.32), 'dark': dict(strength=.34), 'light': dict(strength=.30), 'patch': dict(strength=.8), 'dimple': {}}


def source(id):
    if id == 'skirl_warhammer': return 'skirl_warhammer'
    if id in ('iron_sword', 'iron_shield'): return 'iron_sword_shield'
    if id in ('steel_greatsword', 'timber_bow'): return 'steel_greatsword_timber_bow'
    k = id.split('_', 1)[1]; return {'bow': 'bows', 'staff': 'staves', 'shield': 'shields', 'crossbow': 'crossbows', 'tool': 'gathering_tools', 'gather': 'gathering_tools', 'battleaxe': 'battleaxes'}.get(k, id.split('_')[0] + '_weapons')
def outlines(o):
    """Outer loop of every front-side patch of a decal, as x,z in centimetres."""
    me = o.data; M = o.matrix_world; co = np.array([M @ v.co for v in me.vertices]) * 100; F = [f for f in me.polygons if (M.to_3x3() @ f.normal).y < -.3]; par = {}
    def f(a):
        while par.setdefault(a, a) != a: a = par[a]
        return a
    for p in F:
        for v in p.vertices[1:]: par[f(v)] = f(p.vertices[0])
    G = {}
    for p in F: G.setdefault(f(p.vertices[0]), []).append(p)
    for g in G.values():
        E = {}
        for p in g:
            for a, b in zip(p.vertices, list(p.vertices[1:]) + [p.vertices[0]]): E[a, b] = 1
        nxt = {a: b for a, b in E if (b, a) not in E}
        if not nxt: continue
        s = next(iter(nxt)); L = [s]
        while nxt.get(L[-1], s) != s and len(L) < 400: L.append(nxt[L[-1]])
        if len(L) > 2: yield co[L][:, [0, 2]], float(co[L][:, 1].mean())


if __name__ == '__main__':
    A = sys.argv[sys.argv.index('--') + 1:]; out = A[0]; todo = {}; res = json.load(open(out, encoding='utf8')) if os.path.exists(out) else {}
    for id in A[1].split(','): todo.setdefault(source(id), []).append(id)
    for src, ids in todo.items():
        if not os.path.exists(D + src + '.blend'): print('NO SOURCE', src); continue
        bpy.ops.wm.open_mainfile(filepath=D + src + '.blend')
        for id in ids:
            c = bpy.data.collections.get(id) or bpy.data.collections.get(id.replace('_tool', '_gather')); L = []
            if not c: print('NO CONCEPT', id); continue
            for o in c.all_objects:
                n = o.name.split('.')[0]; mat = o.material_slots[0].name.split('.')[0] if o.type == 'MESH' and o.material_slots else ''
                if n not in KIND or o.type != 'MESH' or mat == 'bogrust': continue
                for q, y in outlines(o):
                    lo, hi = q.min(0), q.max(0); k = KIND[n]; m = dict(type=k, name=n, **SET[k])
                    if k in ('dimple', 'patch'): m.update(at=((lo + hi) / 2).round(2).tolist(), r=((hi - lo) / 2).round(2).tolist())
                    else: m['outline'] = q.round(2).tolist()
                    if k == 'patch': m['mat'] = mat; m['r'] = [round(x * 1.1, 2) for x in m['r']]
                    if n == 'glint': m['strength'] = .6; m['zone'] = 3
                    L.append((float(np.prod(hi - lo)), (lo + hi) / 2, m))
            L.sort(key=lambda x: -x[0]); keep = []
            for a, mid, m in L:      # a dimple's inner highlight and doubled faces are already part of the bigger mark
                if m['type'] in ('dimple', 'patch') and any(k['type'] == m['type'] and np.hypot(*(np.array(k['at']) - mid)) < max(k['r']) * .8 for k in keep): continue
                if 'outline' in m and any('outline' in k and np.hypot(*(np.mean(k['outline'], 0) - np.mean(m['outline'], 0))) < .05 for k in keep): continue
                keep.append(m)
            if keep: res[id] = keep
            print('MARKS', id, {t: sum(k['name'] == t for k in keep) for t in {k['name'] for k in keep}})
    open(out, 'w', encoding='utf8', newline='\n').write('{\n' + ',\n'.join(f' {json.dumps(k)}: {json.dumps(v)}' for k, v in sorted(res.items())) + '\n}\n')
