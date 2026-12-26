"""TRIAL, step 2 (plain Python): paint the piece with METHOD2, then let the local StableProjectorz backend (Forge, 127.0.0.1:7860) repaint matched views and project them back.

py trial.py <work> <name> paint                         METHOD2 map: <name>_m2_c.png, <name>_m2_r.png
py trial.py <work> <name> gen <tag> <clay|m2> <denoise> [seed]      two sheets of four views, projected to <name>_<tag>_c.png
The same idea as StableProjectorz (paint matched views, project back, blend), in my own script. Nothing in its window or project is touched. Pictures are not saved on the Forge side.
"""
import sys, os, json, time, base64, io, urllib.request
import numpy as np
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D + '/../tools', D + '/../samples']; from brush import *; import paint2 as M
W, name, CMD = sys.argv[1:4]; URL = 'http://127.0.0.1:7860'
Z = np.load(f'{W}/{name}.npz'); info = json.loads(str(Z['info']))['parts']; mask = Z['tri'] >= 0; P, N, C = Z['P'][mask], Z['N'][mask], Z['C'][mask].astype(int); S = mask.shape[0]
KIND = {0: 'mail', 1: 'mail', 3: 'navy', 6: 'navy', 8: 'navy', 9: 'navy', 12: 'navy', 13: 'navy', 18: 'hide', 19: 'hide'}; kind = lambda c: KIND.get(c) or ('buckle' if info[c]['n'] == 18 else 'steel')
CLAY = {'steel': '#9aa5ae', 'mail': '#3d4249', 'navy': '#2f3a4a', 'hide': '#46382f', 'buckle': '#c5ccd2'}
save = lambda a, f: Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8)).save(f)
load = lambda f: np.asarray(Image.open(f).convert('RGB'), F) / 255


def flow():
    U = np.zeros((len(P), 2), F)
    for c, p in enumerate(info):
        k = C == c; q = P[k]
        if c == 1 or p['lo'][0] > .12 or p['hi'][0] < -.12:
            sd = np.sign(q[:, 0]); d = np.array([.40, 0, -.92]); a = np.stack([np.abs(q[:, 0]) - .20, q[:, 1] - .04, q[:, 2] - 1.42], 1); al = a @ d; w = a - al[:, None] * d; u, v = np.arctan2(w[:, 0], -w[:, 1]) * .07, al
            if c == 1: body = np.abs(q[:, 0]) < .20; u = np.where(body, np.arctan2(q[:, 0], -(q[:, 1] - .02)) * .16, u); v = np.where(body, 1.55 - q[:, 2], v)
            elif p['n'] > 100: u, v = q[:, 1] - .06, al      # shoulder plates run outward and down
            else: u, v = q[:, 1], p['hi'][2] - q[:, 2]
        else: back = p['lo'][1] > -.0 and p['hi'][1] > .1; y = (q[:, 1] - .02) * (1 if back else -1); u, v = np.arctan2(q[:, 0], y) * .16, p['hi'][2] - q[:, 2]
        U[k] = np.stack([u, v - v.min()], 1); p['h'] = float(np.ptp(v)) + 1e-6; p['w'] = 2 * float(np.abs(u).max()) + 1e-6
        p['name'] = 'breast' if c in (4, 7, 2, 5) else 'plate'
    return U


def paint():
    s = M.Sample.__new__(M.Sample); s.info = info; s.mask = mask; s.shape = mask.shape; s.P2, s.N2, s.C2 = Z['P'], Z['N'], np.where(mask, Z['C'].astype(int), -1); s.P, s.N, s.G, s.C = P, N, Z['G'][mask], C; s.U = flow(); s.ao, s.al = Z['ao_s'][mask].clip(0, 1), Z['ao_l'][mask].clip(0, 1); s.n = len(P); e = Z['edges']; s.dx, s.sx, _, s.tx = edge_distance(P, C, e[e[:, 6] > 52], True); lab = np.zeros((s.n, 3), F); R = np.full(s.n, .8, F); Me = np.zeros(s.n, F)
    for c in range(len(info)):
        p = M.Plate(s, c)
        if not len(p.i): continue
        k = kind(c); L, r, h, m = {'steel': lambda: M.steel(p, s), 'mail': lambda: M.mail(p, s), 'navy': lambda: M.leather(p, s, M.NAVY, info[c]['n'] == 28, .6), 'hide': lambda: M.leather(p, s, M.DARKHIDE), 'buckle': lambda: M.steel(p, s)}[k](); lab[p.i], R[p.i], Me[p.i] = L, r, m
    put(unoklab(lab), f'{W}/{name}_m2_c.png'); put(np.stack([R * 0 + 1, R.clip(.12, 1), Me], 1), f'{W}/{name}_m2_r.png'); np.save(f'{W}/{name}_flow.npy', s.U)
def put(v, f):
    o = np.zeros((*mask.shape, 3), F); o[mask] = v; o, g = grow(o, mask, 6); save(pad(o, g)[::-1], f)
def take(f): return load(f)[::-1][mask]


# ---- matched views: orthographic, drawn here so that each picture and each texel agree exactly
VIEWS = [[(0, 8), (180, 8), (90, 8), (270, 8)], [(45, 35), (225, 35), (135, 35), (315, 35)]]; CW, CH, PX = 640, 512, 700.
MID = np.array([0, .02, 1.215])
def camera(yaw, el): a, e = np.radians([yaw, el]); f = np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)]); r = np.array([np.cos(a), np.sin(a), 0]); return r, np.cross(f, r), f      # right, up, toward the camera
def raster(yaw, el):
    """Per-pixel triangle, barycentrics and depth for one view."""
    r, u, f = camera(yaw, el); q = Z['CO'] - MID; X = np.stack([q @ r * PX + CW / 2, CH / 2 - q @ u * PX, q @ f], 1); D = np.full((CH, CW), -9., F); T = np.full((CH, CW), -1, int); B = np.zeros((CH, CW, 3), F)
    for i, t in enumerate(Z['T']):
        a, b, c = X[t]; x0, y0 = np.floor(X[t][:, :2].min(0)).astype(int).clip(0); x1, y1 = np.ceil(X[t][:, :2].max(0)).astype(int) + 1; x1, y1 = min(x1, CW), min(y1, CH); de = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(de) < 1e-6 or x0 >= x1 or y0 >= y1: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); v = ((gx - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (gy - a[1])) / de; w = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / de; d = a[2] + v * (b[2] - a[2]) + w * (c[2] - a[2]); s = D[y0:y1, x0:x1]; ok = (v >= -.001) & (w >= -.001) & (v + w <= 1.001) & (d > s); s[ok] = d[ok]; T[y0:y1, x0:x1][ok] = i; B[y0:y1, x0:x1][ok] = np.stack([1 - v - w, v, w], 2)[ok]
    return D, T, B, X
def picture(yaw, el, img):
    """The piece in this view. img None: clay in the standard's colours with soft even light. Else: the given map, unlit."""
    D, T, B, _ = raster(yaw, el); hit = T >= 0; o = np.full((CH, CW, 3), .5, F); t = T[hit]; b = B[hit]
    if img is None:
        n = (Z['CN'][t] * b[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True); r, u, f = camera(yaw, el); base = np.stack([hexc(CLAY[kind(c)]) for c in range(len(info))])[Z['TC'][t]]; o[hit] = (base * (.55 + .30 * (n @ f).clip(0)[:, None] + .25 * (n[:, 2:3] * .5 + .5))).clip(0, 1)
    else: uv = (Z['UV'][t] * b[..., None]).sum(1); x = (uv[:, 0] * S).astype(int).clip(0, S - 1); y = ((1 - uv[:, 1]) * S).astype(int).clip(0, S - 1); k = 1; o[hit] = img[y, x]
    return o, hit, D


PROMPT = 'game texture reference sheet, medieval steel plate cuirass over chainmail, orthographic front back and side views, hand painted stylized fantasy armor, cool light gray polished steel, clean bevelled edges with pale rims, navy blue leather band and straps, dark gray chainmail sleeves, soft even flat lighting, plain gray background, detailed'
NEG = 'person, face, head, hands, text, watermark, logo, gold, rust, blood, strong shadows, dramatic lighting, spotlight, background scenery, blurry, photo grain, scratches, dirt, extra objects'
def call(path, body): return json.loads(urllib.request.urlopen(urllib.request.Request(URL + path, json.dumps(body).encode(), {'Content-Type': 'application/json'}), timeout=900).read())
def b64(a): b = io.BytesIO(); Image.fromarray((a.clip(0, 1) * 255 + .5).astype(np.uint8)).save(b, 'PNG'); return base64.b64encode(b.getvalue()).decode()
def sheet(v): return np.vstack([np.hstack(v[:2]), np.hstack(v[2:])])
def generate(tag, src, den, seed):
    col = np.zeros((len(P), 3)); wt = np.zeros(len(P)); base = None if src == 'clay' else load(f'{W}/{name}_m2_c.png'); secs = 0
    for g, vs in enumerate(VIEWS):
        pic = [picture(y, e, base) for y, e in vs]; init = sheet([p[0] for p in pic])
        if g:      # the second sheet starts from what the first already painted, as StableProjectorz does
            cur = np.where((wt > .02)[:, None], col / wt.clip(1e-6)[:, None], 0); put(np.where((wt > .02)[:, None], cur, take(f'{W}/{name}_m2_c.png') if base is not None else np.stack([hexc(CLAY[kind(c)]) for c in range(len(info))])[C]), f'{W}/{name}_tmp.png'); init = sheet([picture(y, e, load(f'{W}/{name}_tmp.png'))[0] for y, e in vs])
        t = time.time(); r = call('/sdapi/v1/img2img', dict(init_images=[b64(init)], prompt=PROMPT, negative_prompt=NEG, denoising_strength=den * (1 if not g else .8), seed=seed, steps=28, cfg_scale=6, sampler_name='DPM++ 2M', scheduler='karras', width=CW * 2, height=CH * 2, resize_mode=0, save_images=False, do_not_save_samples=True, do_not_save_grid=True)); secs += time.time() - t
        out = np.asarray(Image.open(io.BytesIO(base64.b64decode(r['images'][0]))).convert('RGB'), F) / 255; save(np.hstack([init, out]), f'{W}/{name}_{tag}_sheet{g}.png')
        for i, (y, e) in enumerate(vs):
            r_, u, f = camera(y, e); q = P - MID; px, py, d = q @ r_ * PX + CW / 2, CH / 2 - q @ u * PX, q @ f; D = pic[i][2]; xi, yi = px.astype(int).clip(1, CW - 2), py.astype(int).clip(1, CH - 2); see = np.max([d - D[yi + a, xi + b] for a in (-1, 0, 1) for b in (-1, 0, 1)], 0) > -.004; vis = (np.abs(d - D[yi, xi]) < .006)
            fc = (N @ f).clip(0); w = vis * step(.18, .55, fc) * fc ** 4 * (1 if not g else .35); cell = out[(i // 2) * CH:(i // 2 + 1) * CH, (i % 2) * CW:(i % 2 + 1) * CW]; x, yy = (px - .5).clip(0, CW - 1.01), (py - .5).clip(0, CH - 1.01); a, b = x.astype(int), yy.astype(int); fx, fy = (x - a)[:, None], (yy - b)[:, None]; c = (cell[b, a] * (1 - fx) + cell[b, a + 1] * fx) * (1 - fy) + (cell[b + 1, a] * (1 - fx) + cell[b + 1, a + 1] * fx) * fy; col += c * w[:, None]; wt += w
    done = wt > .02; back = take(f'{W}/{name}_m2_c.png') if base is not None else np.stack([hexc(CLAY[kind(c)]) for c in range(len(info))])[C]; res = np.where(done[:, None], col / wt.clip(1e-6)[:, None], back); put(res, f'{W}/{name}_{tag}_c.png'); seen = Z['ao_l'][mask] > .15
    k = np.array([kind(c) == 'steel' for c in range(len(info))])[C] & done; L = oklab(res[k]); half = P[k][:, 0]; print(tag, 'seconds generating', round(secs, 1), 'covered', round(float(done.mean()), 3), 'covered where open', round(float(done[seen].mean()), 3), 'steel mean Lab', L.mean(0).round(3).tolist(), 'left minus right lightness', round(float(L[half > .03, 0].mean() - L[half < -.03, 0].mean()), 3), flush=True)


if CMD == 'paint': paint(); k = np.array([kind(c) == 'steel' for c in range(len(info))])[C]; print('METHOD2 steel mean Lab', oklab(take(f'{W}/{name}_m2_c.png')[k]).mean(0).round(3), 'standard #9aa5ae', oklab(hexc('#9aa5ae')).round(3))
else: generate(sys.argv[4], sys.argv[5], float(sys.argv[6]), int(sys.argv[7]) if len(sys.argv) > 7 else 7)
