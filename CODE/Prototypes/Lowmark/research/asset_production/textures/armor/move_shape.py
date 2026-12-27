"""Carry a reviewed shape change that only MOVED points into the painted pieces, keeping texture layout and paint: py armor/move_shape.py <old glb folder> <new glb folder> <pieces...>      run from the textures folder
Stops if faces, order, or anything but position and normal changed; such a change needs prep_armor.py and paint_armor.py instead."""
import sys, os, json, struct; import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from finish import read, acc
old, new = sys.argv[1:3]
for n in sys.argv[3:]:
    f = f'{H}/out/{n}.glb'; (a, A), (c, C), (b, B) = read(f'{old}/{n}.glb'), read(f'{new}/{n}.glb'), read(f); p, r, q = (x['meshes'][0]['primitives'][0] for x in (a, c, b)); ia, ic, ib = (acc(j, D, x['indices'])[:, 0].astype(int) for j, D, x in ((a, A, p), (c, C, r), (b, B, q)))
    assert np.array_equal(ia, ic) and len(ia) == len(ib) and a['nodes'] == c['nodes'], n + ': faces or nodes changed'; B = bytearray(B); moved = 0
    for k, i in p['attributes'].items():
        if k == 'COLOR_0': continue
        o, w, v = acc(a, A, i), acc(c, C, r['attributes'][k]), acc(b, B, q['attributes'][k]); assert np.array_equal(v[ib], o[ia]), f'{n}: painted piece does not match the old shape in {k}'
        if np.array_equal(o, w): continue
        assert k in ('POSITION', 'NORMAL') and v.dtype == np.float32, f'{n}: {k} changed'; t = v.copy(); t[ib] = w[ic]; assert np.array_equal(t[ib], w[ic]), f'{n}: {k} needs new vertices'
        s = b['accessors'][q['attributes'][k]]; u = b['bufferViews'][s['bufferView']]; assert 'byteStride' not in u; at = u.get('byteOffset', 0) + s.get('byteOffset', 0); B[at:at + t.nbytes] = t.tobytes()
        if k == 'POSITION': s['min'], s['max'] = t.min(0).tolist(), t.max(0).tolist(); moved = int((t != v).any(1).sum())
    h = json.dumps(b, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); open(f, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(h) + len(B)) + struct.pack('<II', len(h), 0x4E4F534A) + h + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); print(n, 'moved', moved, 'painted vertices')
