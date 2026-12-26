"""Check delivered armor GLBs against the reviewed ones: py verify.py <glb folder with sources> [names]. Every triangle corner must carry the same position, normal, joints and weights, and every map must be the right size."""
import sys, os, io, glob; import numpy as np; from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import finish, importlib
bad = 0; fs = [f for f in sorted(glob.glob(H + '/out/*.glb')) if len(sys.argv) < 3 or any(k in f for k in sys.argv[2:])]
for f in fs:
    n = os.path.basename(f)[:-4]; a, A = finish.read(f'{sys.argv[1]}/{n}.glb'); b, B = finish.read(f); p, q = a['meshes'][0]['primitives'][0], b['meshes'][0]['primitives'][0]; ia, ib = finish.acc(a, A, p['indices'])[:, 0].astype(int), finish.acc(b, B, q['indices'])[:, 0].astype(int); e = []
    for k, i in p['attributes'].items():
        if k == 'COLOR_0': continue
        if not np.array_equal(finish.acc(a, A, i)[ia], finish.acc(b, B, q['attributes'][k])[ib]): e.append(k)
    for i in a.get('skins', []):
        if not np.array_equal(finish.acc(a, A, i['inverseBindMatrices']), finish.acc(b, B, b['skins'][0]['inverseBindMatrices'])) or i['joints'] != b['skins'][0]['joints']: e.append('skin')
    if a['nodes'] != b['nodes']: e.append('nodes')
    im = Image.open(f'{H}/out/{n}_packed.png'); S = importlib.import_module(n.split('_')[0]).SIZE[n.split('_')[1]]; uv = finish.acc(b, B, q['attributes']['TEXCOORD_0'])
    if im.size != (S, S) or im.mode != 'RGBA': e.append('map')
    if uv.min() < 0 or uv.max() > 1: e.append('uv')
    bad += bool(e); print(n, 'attributes', len(p['attributes']), 'triangles', len(ib) // 3, 'vertices', len(finish.acc(b, B, q['attributes']['POSITION'])), 'KB', os.path.getsize(f) // 1024, e or 'same')
print('BAD', bad, 'of', len(fs))
