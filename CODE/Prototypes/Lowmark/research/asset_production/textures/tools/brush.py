"""Paint helpers in plain numpy: repeatable noise, tone ramps, edge distance, relief and padding. No Blender needed."""
import numpy as np
F = np.float32


def rng(*k): return np.random.default_rng(abs(hash(tuple(int(x) for x in k))) % 2**32)
_g = np.random.default_rng(11).normal(size=(256, 3)); _g = (_g / np.linalg.norm(_g, axis=1, keepdims=True)).astype(F)


def noise(p, seed=0):
    """Gradient noise, about -1..1, at points p (n, 3)."""
    p = np.asarray(p, F); i = np.floor(p).astype(np.int32); f = p - i; u = f * f * f * (f * (f * 6 - 15) + 10); out = np.zeros(len(p), F)
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); q = (i + o).astype(np.uint32); h = q[:, 0] * np.uint32(374761393) + q[:, 1] * np.uint32(668265263) + q[:, 2] * np.uint32(2147483647) + np.uint32(seed * 1274126177 & 0xffffffff); h = (h ^ (h >> 13)) * np.uint32(1274126177); h ^= h >> 16
        w = np.prod(np.where(o, u, 1 - u), axis=1); out += w * np.einsum('ij,ij->i', _g[h & 255], f - o.astype(F))
    return out * 1.7
def fbm(p, seed=0, n=3, gain=.5):
    a, s, r = 1., 0., 0.
    for k in range(n): r = r + a * noise(p * 2.03 ** k, seed + k * 17); s += a; a *= gain
    return r / s
def cells(p, seed=0, jitter=.85):
    """Nearest cell: distance to its centre, distance to its border, a random number, and the offset vector."""
    p = np.asarray(p, F); i = np.floor(p).astype(np.int32); n = len(p); d1 = np.full(n, 9., F); d2 = d1.copy(); r1 = np.zeros(n, F); v1 = np.zeros((n, 3), F)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                c = i + np.array([x, y, z]); q = c.astype(np.uint32); h = q[:, 0] * np.uint32(73856093) ^ q[:, 1] * np.uint32(19349663) ^ q[:, 2] * np.uint32(83492791) ^ np.uint32(seed * 7919 + 13); h = (h ^ (h >> 15)) * np.uint32(2246822519); h ^= h >> 13
                j = np.stack([(h & 1023), (h >> 10 & 1023), (h >> 20 & 1023)], 1).astype(F) / 1023 - .5; v = c + .5 + j * jitter - p; d = np.sqrt((v * v).sum(1)); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); r1 = np.where(m, (h % 997) / 997, r1); v1 = np.where(m[:, None], v, v1); d1 = np.where(m, d, d1)
    return d1, d2 - d1, r1, v1


def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * (t[:, None] if getattr(a, 'ndim', 1) == 2 or getattr(b, 'ndim', 1) == 2 else t)
def to_lin(c): c = np.asarray(c, F); return np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
def to_srgb(c): c = np.clip(c, 0, 1); return np.where(c > .0031308, 1.055 * c ** (1 / 2.4) - .055, c * 12.92)
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)
_A = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]], F); _B = np.array([[.2104542553, .793617785, -.0040720468], [1.9779984951, -2.428592205, .4505937099], [.0259040371, .7827717662, -.808675766]], F); _Ai, _Bi = np.linalg.inv(_A), np.linalg.inv(_B)
def oklab(srgb): return np.cbrt(to_lin(srgb) @ _A.T) @ _B.T
def unoklab(l): return to_srgb((np.asarray(l) @ _Bi.T) ** 3 @ _Ai.T).astype(F)
def ramp(v, stops, pos):
    """Tone 0..1 to OKLab through a palette ramp: even steps to the eye, no grey middles."""
    L = np.stack([oklab(hexc(s)) for s in stops]); return np.stack([np.interp(v, pos, L[:, k]) for k in range(3)], 1).astype(F)


def edge_distance(P, comp, E, convex=True, need_sharp=False):
    """Distance from every texel to the nearest firm edge of its own part, that edge's strength, up-facing share and position along it."""
    n = len(P); D = np.full(n, 1., F); S = np.zeros(n, F); U = np.zeros(n, F); T = np.zeros(n, F)
    E = E[((E[:, 6] > 0) if convex else (E[:, 6] < 0)) & (E[:, 8] > 0)]
    for c in np.unique(comp):
        e = E[E[:, 7] == c]; ix = np.nonzero(comp == c)[0]
        if not len(e): continue
        a, b = e[:, :3], e[:, 3:6]; ab = b - a; L2 = (ab * ab).sum(1).clip(1e-12); st = np.clip((np.abs(e[:, 6]) - 6) / 34, .12, 1)
        for k in range(0, len(ix), 40000):
            j = ix[k:k + 40000]; p = P[j]; t = ((p @ ab.T) - (a * ab).sum(1)) / L2; t = t.clip(0, 1); d2 = np.zeros_like(t)
            for x in range(3): d2 += (p[:, x:x + 1] - a[:, x] - t * ab[:, x]) ** 2
            d = np.sqrt(d2); w = d + (1 - st) * .0009; m = w.argmin(1); r = np.arange(len(j)); D[j] = d[r, m]; S[j] = st[m]; U[j] = e[m, 11]; T[j] = m * 3.7 + t[r, m] * np.sqrt(L2[m]) * 100
    return D, S, U, T


def corners(P, comp, E):
    """Distance to the nearest real corner of the same part (firm outer edges that meet at an angle), and the angle of the nearest outer edge."""
    D = np.full(len(P), 1., F); K = np.zeros(len(P), F); E = E[(E[:, 6] > 14) & (E[:, 8] > 0)]
    for c in np.unique(comp):
        e = E[E[:, 7] == c]; ix = np.nonzero(comp == c)[0]
        if not len(e): continue
        at = {}
        for q in e:
            for a, b in ((q[:3], q[3:6]), (q[3:6], q[:3])): at.setdefault(tuple(np.round(a, 5)), []).append((b - a) / max(np.linalg.norm(b - a), 1e-9))
        v = np.array([k for k, d in at.items() if len(d) > 2 or len(d) == 2 and d[0] @ d[1] > -.80], F).reshape(-1, 3); a, ab = e[:, :3], e[:, 3:6] - e[:, :3]; L2 = (ab * ab).sum(1).clip(1e-12)
        for k in range(0, len(ix), 40000):
            j = ix[k:k + 40000]; p = P[j]
            if len(v): D[j] = np.sqrt(sum((p[:, x:x + 1] - v[None, :, x]) ** 2 for x in range(3)).min(1))
            t = (((p @ ab.T) - (a * ab).sum(1)) / L2).clip(0, 1); K[j] = e[sum((p[:, x:x + 1] - a[:, x] - t * ab[:, x]) ** 2 for x in range(3)).argmin(1), 6]
    return D, K


def slope(H, P, N, C):
    """Tilt the normals by a painted height field (metres). Works in UV space with real 3D texel steps, inside each part only."""
    S = H.shape[0]; g = np.zeros_like(P)
    basis = []
    for ax in (1, 0):
        f, b = np.roll(H, -1, ax), np.roll(H, 1, ax); pf, pb = np.roll(P, -1, ax), np.roll(P, 1, ax); d = pf - pb; L = np.sqrt((d * d).sum(2)); ok = (np.roll(C, -1, ax) == C) & (np.roll(C, 1, ax) == C) & (C >= 0) & (L > 1e-7) & (L < .006); t = np.where(ok[..., None], d / np.maximum(L, 1e-7)[..., None], 0); s = np.where(ok, (f - b) / np.maximum(L, 1e-7), 0); g += t * np.clip(s, -1.5, 1.5)[..., None]; basis.append(t)
    n = N - g; n /= np.sqrt((n * n).sum(2, keepdims=True)).clip(1e-6); return n, basis


def pad(img, mask, passes=None):
    """Fill everything outside the islands from the nearest island colour (mip pyramid), so no seam shows at any mip."""
    lv = [(img * mask[..., None], mask.astype(F))]
    while min(lv[-1][1].shape) > 1:
        c, w = lv[-1]; s, t = w.shape[0] // 2, w.shape[1] // 2; lv.append((c.reshape(s, 2, t, 2, -1).sum((1, 3)), w.reshape(s, 2, t, 2).sum((1, 3))))
        c, w = lv[-1]; k = w > 0; c[k] /= w[k][:, None]; lv[-1] = (c * k[..., None], k.astype(F))
    up, w = lv[-1]; up = np.where((w > 0)[..., None], up, up[w > 0].mean(0))
    for c, w in lv[-2::-1]: up = np.repeat(np.repeat(up, 2, 0), 2, 1); up = np.where((w > 0)[..., None], c, up)
    return up
def grow(img, mask, px):
    """Exact dilation for the first few texels round every island."""
    img, m = img.copy(), mask.copy()
    for _ in range(px):
        acc = np.zeros_like(img); w = np.zeros(m.shape, F)
        for ax in (0, 1):
            for s in (1, -1): q = np.roll(m, s, ax); acc += np.roll(img, s, ax) * q[..., None]; w += q
        new = ~m & (w > 0); img[new] = acc[new] / w[new][:, None]; m |= new
    return img, m
def shrink(img, k): s, t = img.shape[0] // k, img.shape[1] // k; return img.reshape(s, k, t, k, -1).mean((1, 3))
