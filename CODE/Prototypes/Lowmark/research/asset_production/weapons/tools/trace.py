# Measure a drawn weapon: simplified outline and openings in sheet pixels. The numbers guide the hand-written shapes; no picture data goes into a model.
# py -I tools/trace.py sheet.png x0 y0 x1 y1 [tolerance]   (pixels of a 1672 px wide sheet)
import sys, math
import numpy as np
from PIL import Image
def rdp(P, tol):
    if len(P) < 3: return P
    (ax, ay), (bx, by) = P[0], P[-1]; L = math.hypot(bx - ax, by - ay) or 1e-9
    d = [abs((bx - ax) * (ay - y) - (ax - x) * (by - ay)) / L if L > 1e-6 else math.hypot(x - ax, y - ay) for x, y in P]; i = max(range(len(P)), key=d.__getitem__)
    return rdp(P[:i + 1], tol)[:-1] + rdp(P[i:], tol) if d[i] > tol else [P[0], P[-1]]
def loops(M):
    """Boundary loops of a mask as pixel-corner chains, solid on the left."""
    H, W = M.shape; nxt = {}
    for y, x in zip(*np.nonzero(M)):
        for dx, dy, a, b in ((0, -1, (x, y), (x + 1, y)), (1, 0, (x + 1, y), (x + 1, y + 1)), (0, 1, (x + 1, y + 1), (x, y + 1)), (-1, 0, (x, y + 1), (x, y))):
            u, v = x + dx, y + dy
            if not (0 <= u < W and 0 <= v < H and M[v, u]): nxt.setdefault(a, []).append(b)
    out = []
    while nxt:
        s = next(iter(nxt)); P = [s]; p = s
        while True:
            q = nxt[p].pop()
            if not nxt[p]: del nxt[p]
            if q == s: break
            P.append(q); p = q
        out.append(P)
    return sorted(out, key=len, reverse=True)
def trace(fp, box, tol=2.2, thr=34):
    im = Image.open(fp).convert('RGB'); k = im.width / 1672; x0, y0, x1, y1 = box; a = np.asarray(im.crop([round(v * k) for v in box])).astype(int); bg = np.array([25, 15, 22]); M = np.abs(a - bg).sum(2) > thr; out = []
    for P in loops(M)[:8]:
        if len(P) < 40: continue
        n = len(P); far = max(range(n), key=lambda i: (P[i][0] - P[0][0]) ** 2 + (P[i][1] - P[0][1]) ** 2); Q = rdp(P[:far + 1], tol * k)[:-1] + rdp(P[far:] + [P[0]], tol * k)[:-1]; out.append([(round(x / k + x0), round(y / k + y0)) for x, y in Q])
    return out
if __name__ == '__main__':
    a = sys.argv[1:]
    for i, P in enumerate(trace(a[0], [float(v) for v in a[1:5]], float(a[5]) if len(a) > 5 else 2.2)): print('outline' if i == 0 else 'opening', len(P), ' '.join(f'{x},{y}' for x, y in P))
