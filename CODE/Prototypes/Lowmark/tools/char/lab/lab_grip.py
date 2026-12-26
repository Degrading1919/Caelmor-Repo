# EXPERIMENT (character rigging lab): fit the mitten and the weapon socket to a real haft.
#   blender -b --factory-startup -P tools/char/lab/lab_grip.py -- <name>_rig.blend <out.json> [--haft .02] [--only haft|haft_group|fist]
# Run the three in parallel with --only; --join <a.json> <b.json> ... merges them into <out.json>
# Works on the right hand of the rest pose. Searches joint angles and the haft's place
# so the haft touches skin all round and nothing goes through it. Also solves a fist and
# the same haft with one more bone for the two outer fingers ("group"), to see if it helps.
import bpy, sys, os, json, math
import numpy as np
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]; SRC, OUT = a[0], a[1]; R = float(a[a.index('--haft') + 1]) if '--haft' in a else .02
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(SRC)); b = next(o for o in bpy.data.objects if o.type == 'MESH'); ONLY = a[a.index('--only') + 1] if '--only' in a else None; arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
B = {x.name.replace('mixamorig:', ''): x for x in arm.data.bones}; P = 'RightHand'; h = lambda n: np.array(B[n].head_local)
CH = [P + s for s in ('', 'Index1', 'Index2', 'Index3', 'Thumb1', 'Thumb2')]; gn = {g.index: g.name.replace('mixamorig:', '') for g in b.vertex_groups}
co = np.array([v.co for v in b.data.vertices]); W = np.zeros((len(co), 6))
for v in b.data.vertices:
    for g in v.groups:
        n = gn[g.group]
        W[v.index, CH.index(n) if n in CH else 0] += g.weight if n in CH else (g.weight if v.co.x < 0 and n == 'RightForeArm' else 0)
near = (np.linalg.norm(co - h(P + 'Index1'), axis=1) < .16) & (W.sum(1) > .5); X = co[near]; W = W[near] / W[near].sum(1, keepdims=True); idx = np.where(near)[0]
# Denser skin samples: vertices alone are too sparse for contact.
ix = -np.ones(len(co), int); ix[idx] = range(len(idx)); S, SW = [X], [W]
for p in b.data.polygons:
    v = ix[list(p.vertices)]
    if (v < 0).any(): continue
    S.append(X[v].mean(0)[None]); SW.append(W[v].mean(0)[None])
    for i in range(len(v)): S.append(((X[v[i]] + X[v[i - 1]]) / 2)[None]); SW.append(((W[v[i]] + W[v[i - 1]]) / 2)[None])
X, W = np.concatenate(S), np.concatenate(SW)
J = [h(n) for n in CH]; tipT = np.array(B[CH[5]].tail_local); fwd = np.array([0, -1., 0])          # the channel through a standing hand runs front to back
def rot(ax, t): return np.array(Matrix.Rotation(t, 3, Vector(ax)))
y0, y1 = X[W[:, 1:4].sum(1) > .5][:, 1].min(), X[W[:, 1:4].sum(1) > .5][:, 1].max(); outer = np.clip((X[:, 1] - (y0 + y1) / 2) / ((y1 - y0) * .25) + .5, 0, 1)
tdir = tipT - J[4]; tdir /= np.linalg.norm(tdir); tside = np.cross(tdir, fwd); tside /= np.linalg.norm(tside)
def pose(q, group=0.):
    """q: finger curls 1-3, thumb close, thumb across, thumb tip."""
    M = [(np.eye(3), np.zeros(3))]
    def add(par, j, r): A, t = M[par]; A2 = A @ r; M.append((A2, A @ j + t - A2 @ j))
    add(0, J[1], rot(fwd, q[0])); add(1, J[2], rot(fwd, q[1])); add(2, J[3], rot(fwd, q[2])); add(0, J[4], rot(fwd, -q[3]) @ rot(tside, q[4])); add(4, J[5], rot(fwd, -q[5]))
    Y = sum(W[:, k:k + 1] * (X @ A.T + t) for k, (A, t) in enumerate(M))
    if group:           # one more bone at the second knuckle for the two outer fingers
        A = rot(fwd, group); A1, t1 = M[2]; j = A1 @ J[2] + t1; w = (W[:, 2:4].sum(1) * outer)[:, None]; Y = Y * (1 - w) + (((Y - j) @ A.T) + j) * w
    return Y
hand_c = X[(W[:, 1:4].sum(1) > .5)].mean(0)
def axis(u): d = fwd + np.array([u[2], 0, u[3]]); return np.array([J[1][0] + .03 + u[0], hand_c[1], J[1][2] - .02 + u[1]]), d / np.linalg.norm(d)
THUMB = float(a[a.index('--thumb') + 1]) if '--thumb' in a else 0.; SEC = 18; lim = np.array([[-.25, 1.35], [-.1, 1.5], [-.1, 1.4], [-.3, 1.4], [-1., 1.], [-.1, 1.2]])
fin, thu, f2, f3 = W[:, 2:4].sum(1) > .6, W[:, 5] > .6, W[:, 2] > .6, W[:, 3] > .6
def score(p, r, group, full=False):
    q = np.clip(p[:6], lim[:, 0], lim[:, 1]); g = max(0, p[10]) if group else 0; Y = pose(q, g); c, d = axis(p[6:10]); v = Y - c; t = v @ d; k = np.abs(t) < .052
    v = v[k] - np.outer(t[k], d); D = np.linalg.norm(v, axis=1) - r; e1 = np.cross(d, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1)
    s = ((np.arctan2(v @ e2, v @ e1) / (2 * math.pi) + .5) * SEC).astype(int) % SEC; pen = np.minimum(D, 0)
    # Gap per sector, separately for the front, middle and back of the hand, so a tilted fist cannot cheat.
    gaps = np.full((4, SEC), .03); np.minimum.at(gaps, (np.clip(((t[k] + .044) / .022).astype(int), 0, 3), s), np.clip(D, 0, .03))
    a, c2 = Y[thu], Y[fin]; dd = np.linalg.norm(a[::3, None] - c2[None, ::3], axis=2).min(1); clash = np.maximum(.007 - dd, 0).sum()
    rad = lambda m: np.percentile(np.linalg.norm((Y[m] - c) - np.outer((Y[m] - c) @ d, d), axis=1), 10) - r      # inner skin of one segment to the haft
    wrap = abs(rad(thu)) + THUMB * abs(np.percentile(np.linalg.norm((Y[thu] - c) - np.outer((Y[thu] - c) @ d, d), axis=1), 45) - r - .004); fing = abs(rad(f2)) + 1.5 * abs(rad(f3))
    loss = (wrap + fing) * 35 + gaps.mean() * 100 + (pen ** 2).sum() * 4000 + clash * 60 + .12 * (q ** 2).sum() * .3 + (np.abs(p[:6] - q)).sum() * 5 + 4 * (p[8] ** 2 + p[9] ** 2) + (.05 * g if group else 0)
    if full: return {'mean_gap_mm': round(float(gaps.mean()) * 1000, 1), 'enclosed_pct': round(float((gaps < .012).mean()) * 100), 'deepest_mm': round(float(-pen.min()) * 1000, 1)}, q, g, c, d
    return loss
def solve(r, group, seed):
    rng = np.random.default_rng(seed); m = np.array([[.3, .3, .3, .1, 0, .1, .0, .0, 0, 0, .1], [0, 1.2, .8, .1, 0, .1, 0, .01, 0, 0, .1], [.6, .6, .6, .3, 0, .3, 0, 0, 0, 0, .1], [.1, .9, .3, .5, .2, .4, -.01, 0, 0, 0, .1]])[seed % 4]; s = np.array([.35] * 6 + [.015, .015, .12, .12, .2]); best = (9e9, m)
    for g in range(45):
        C = m + rng.normal(size=(48, 11)) * s; L = np.array([score(c, r, group) for c in C]); o = L.argsort()[:10]
        if L[o[0]] < best[0]: best = (L[o[0]], C[o[0]].copy())
        m = C[o].mean(0); s = np.maximum(C[o].std(0) * 1.15, [.004] * 6 + [.0004] * 2 + [.004] * 3)
    return best
def fist():
    """The fingers roll in until their pads meet this hand's own palm; the thumb is then laid across them."""
    palm = (W[:, 0] > .8) & (X[:, 2] < J[4][2]); fg = W[:, 1:4].sum(1) > .5; lo, hi = np.array([.2, .6, .3, -.3, -1., -.1]), np.array([1.6, 1.9, 1.6, 1.4, 1., 1.3])
    def near(A, B): return np.linalg.norm(A[:, None] - B[None], axis=2).min(1)
    out = lambda Y, c, n: (Y - c) @ n
    def f(u):
        u = np.clip(u, lo, hi); Y = pose(u); d3 = near(Y[f3][::2], Y[palm]); dt = near(Y[thu][::2], Y[fg][::2]); front = Y[thu].mean(0)[1] - Y[f2].mean(0)[1]
        inn = np.maximum(.0 - (Y[f3][:, 0] - Y[palm][:, 0].min()), 0).sum()                       # nothing passes out through the back of the hand
        return (np.percentile(d3, 25) * 60 + np.maximum(.005 - d3, 0).sum() * 4 + inn * 20 + np.maximum(.008 - dt, 0).sum() * 3 + np.percentile(dt, 50) * 60 + abs(front + .01) * 12 + .04 * ((u[0] - 1.1) ** 2 + (u[1] - 1.4) ** 2 + (u[2] - 1.) ** 2) + .05 * (u[3:] ** 2).sum()), u
    best = None
    for s in range(6):
        rng = np.random.default_rng(s); m, sd = np.r_[1.1, 1.4, 1., .5, [0, .5, -.5, 0, .8, -.8][s], .5], np.array([.3] * 3 + [.4] * 3)
        for _ in range(40):
            C = m + rng.normal(size=(48, 6)) * sd; L = np.array([f(c)[0] for c in C]); o = L.argsort()[:9]
            if best is None or L[o[0]] < best[0]: best = (float(L[o[0]]), f(C[o[0]])[1])
            m, sd = C[o].mean(0), np.maximum(C[o].std(0) * 1.15, .005)
    Y = pose(best[1]); return {'loss': round(best[0], 3), 'pad_to_palm_mm': round(float(np.percentile(near(Y[f3], Y[palm]), 25)) * 1000, 1), 'thumb_to_fingers_mm': round(float(np.percentile(near(Y[thu], Y[fg]), 50)) * 1000, 1), 'q': [round(float(x), 4) for x in best[1]], 'group': 0.}


res = {'haft_radius': R}
for lab, r, grp in (('haft', R, False), ('haft_group', R, True), ('fist', .006, False)):
    if ONLY and lab != ONLY: continue
    if lab == 'fist': res[lab] = fist(); p = np.r_[res[lab]['q'], 0, 0, 0, 0, 0]; print('[lab_grip] fist', res[lab], flush=True); continue
    L, p = min((solve(r, grp, s) for s in range(6)), key=lambda x: x[0]); m, q, g, c, d = score(p, r, grp, True)
    res[lab] = {**m, 'loss': round(float(L), 3), 'q': [round(float(x), 4) for x in q], 'group': round(float(g), 3), 'at': c.round(4).tolist(), 'dir': d.round(4).tolist()}; print('[lab_grip]', lab, json.dumps(res[lab]), flush=True)
z = np.array([.0] * 6); res['rest'] = score(np.r_[z, p[6:10], 0], .006, False, True)[0]
# As bone rotations: {bone: quaternion about the bone's own axes}, both hands (mirrored).
for lab in [k for k in ('haft', 'fist') if k in res]:
    q = res[lab]['q']; Rr = {'Index1': rot(fwd, q[0]), 'Index2': rot(fwd, q[1]), 'Index3': rot(fwd, q[2]), 'Thumb1': rot(fwd, -q[3]) @ rot(tside, q[4]), 'Thumb2': rot(fwd, -q[5])}; Mx = np.diag([-1., 1, 1])
    res[lab]['world_turn'] = {'R': {k: v.tolist() for k, v in Rr.items()}, 'L': {k: (Mx @ v @ Mx).tolist() for k, v in Rr.items()}}
json.dump(res, open(OUT, 'w'), indent=1)
