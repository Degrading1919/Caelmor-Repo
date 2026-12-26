"""TRIAL, step 3: use the generated picture only as a detail layer. py mix.py <work> <name> <tag> <amount>
Colour and broad light stay from METHOD2. Only lightness detail smaller than about 28 mm comes from the generated map."""
import sys, os; A = sys.argv; sys.argv = [A[0], A[1], A[2], 'none']; import numpy as np
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/trial.py', encoding='utf8').read().split("\nif CMD == 'paint'")[0])
tag, amt = A[3], float(A[4]); m2, ai = oklab(take(f'{W}/{name}_m2_c.png')), oklab(take(f'{W}/{name}_{tag}_c.png'))
def soft(v, mm):
    """Mean over small cubes in space, inside each part, smoothed by three shifted grids."""
    out = np.zeros(len(v))
    for s in (0, .33, .67): k = np.floor(P / (mm * .001) + s).astype(np.int64) + 5000; key = (k[:, 0] * 10007 + k[:, 1]) * 10007 + k[:, 2] + C.astype(np.int64) * 10 ** 13; _, i, n = np.unique(key, return_inverse=True, return_counts=True); out += (np.bincount(i, v) / n)[i] / 3
    return out
d = ai[:, 0] - m2[:, 0]; steel = np.array([kind(c) == 'steel' for c in range(len(info))])[C]; hp = d - soft(d, 28); hp = np.clip(hp, -.10, .10); L = m2.copy(); L[:, 0] += amt * hp * np.where(steel, 1, .5); put(unoklab(L), f'{W}/{name}_mix_c.png'); print('mix: mean detail', np.abs(hp).mean().round(4), 'steel mean', L[steel].mean(0).round(3))
