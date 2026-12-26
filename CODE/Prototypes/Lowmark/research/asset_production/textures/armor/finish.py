"""Armor textures, last step (plain Python): put UVs and textures into a COPY of the reviewed GLB. Positions, normals, weights, joints and every other attribute are copied bit for bit.
finish.put(src.glb, uv.npy, dst.glb, color=png bytes or None, orm=png bytes or None, strip=False)      strip drops the skeleton, for still pictures"""
import json, struct
import numpy as np
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}


def read(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); return j, b[28 + n:]
def acc(j, B, i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(CT[a['componentType']]); k = NC[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', t.itemsize * k)
    return np.ndarray((a['count'], k), t, B, o, (s, t.itemsize)).copy()
def put(src, uvf, dst, color=None, orm=None, strip=False):
    j, B = read(src); uv = np.load(uvf).reshape(-1, 2) if isinstance(uvf, str) else uvf; pr = [(m, p) for m in j['meshes'] for p in m['primitives']]; assert len(pr) == 1; p = pr[0][1]; ix = acc(j, B, p['indices'])[:, 0].astype(np.int64); assert len(ix) == len(uv), (len(ix), len(uv))
    key = np.concatenate([ix[:, None], np.round(uv * 1e6).astype(np.int64)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); order = np.argsort(first); rank = np.empty_like(order); rank[order] = np.arange(len(order)); first = first[order]; inv = rank[inv]; keep = ix[first]
    out, views, n = [], [], 0
    def add(raw, **k):
        nonlocal n; raw += b'\0' * (-len(raw) % 4); views.append(dict(buffer=0, byteOffset=n, byteLength=len(raw), **k)); out.append(raw); n += len(raw); return len(views) - 1
    drawn = {p['indices'], *p['attributes'].values()}; assert not p.get('targets')
    for i, a in enumerate(j['accessors']):
        d = acc(j, B, i)
        if i == p['indices']: t = np.uint16 if len(keep) < 65535 else np.uint32; d = inv.astype(t)[:, None]; a['componentType'] = 5123 if t is np.uint16 else 5125
        elif i in drawn: d = d[keep]
        a['count'] = len(d); a.pop('byteOffset', None); k = d.shape[1] * d.dtype.itemsize; tight = k % 4
        raw = d.tobytes() if not (tight and i in drawn and i != p['indices']) else np.pad(np.ascontiguousarray(d).view(np.uint8).reshape(len(d), k), ((0, 0), (0, 4 - tight))).tobytes(); a['bufferView'] = add(raw, **({'byteStride': k + 4 - tight} if tight and i in drawn and i != p['indices'] else {}))
    q = uv[first].astype(np.float32).copy(); q[:, 1] = 1 - q[:, 1]; j['accessors'].append(dict(bufferView=add(q.tobytes()), componentType=5126, count=len(q), type='VEC2')); p['attributes']['TEXCOORD_0'] = len(j['accessors']) - 1
    p['attributes'].pop('COLOR_0', None)      # placeholder colours would tint the texture
    m = dict(name=j['meshes'][0].get('name', 'armor'), doubleSided=False, pbrMetallicRoughness=dict(metallicFactor=1. if orm else 0., roughnessFactor=1. if orm else .62)); j.pop('images', None); j.pop('textures', None); j['samplers'] = [dict(magFilter=9729, minFilter=9987)]
    for img, slot in ((color, 'baseColorTexture'), (orm, 'metallicRoughnessTexture')):
        if img: j.setdefault('images', []).append(dict(bufferView=add(img), mimeType='image/png')); j.setdefault('textures', []).append(dict(sampler=0, source=len(j['images']) - 1)); m['pbrMetallicRoughness'][slot] = dict(index=len(j['textures']) - 1)
    m['doubleSided'] = j.get('materials', [{}])[p.get('material', 0)].get('doubleSided', False); j['materials'] = [m]; p['material'] = 0
    if strip:
        for x in j['nodes']: x.pop('skin', None)
        j.pop('skins', None)
    j['bufferViews'] = views; j['buffers'] = [dict(byteLength=n)]; h = json.dumps(j, separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4); body = b''.join(out); open(dst, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(h) + len(body)) + struct.pack('<II', len(h), 0x4E4F534A) + h + struct.pack('<II', len(body), 0x004E4942) + body); return len(keep), len(np.unique(ix))
