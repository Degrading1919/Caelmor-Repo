# Weights for short capes and shoulder cloth, and tufts of bristle or fur. Works together with plate.py and hide.py.
import math
from mathutils import Vector
from mathutils.kdtree import KDTree
from plate import plate, soft, clamp, mix, line

def on_surface(w, pts):
    """Weights w taken at the nearest place on one surface, so both faces of a layer and the layers above and below it move alike."""
    T = KDTree(len(pts))
    for i, g in enumerate(pts): T.insert(g, i)
    T.balance()
    def f(p): q = [(g, 1 / (d + 1e-4) ** 2) for g, _, d in T.find_n(p, 4)]; return w(sum((g * k for g, k in q), Vector()) / sum(k for _, k in q))
    return f

def cape_bind(b, C, arm=.60, back=.45):
    """A short cape: chest near the neck, shoulder over the shoulder, and part upper arm at the hem. arm and back: the arm's share at the hem in front and behind."""
    x0 = b.J['LeftArm'].x
    def w(p):
        x = abs(p.x); r = soft((p.y - C.cy + .03) / .14); q = mix(soft((x - .065) / .140), clamp((x - .02) / (x0 + .09)) ** 1.2, r); u = mix(arm, back, r) * soft((x - x0 + .01 + .03 * r) / (.13 + .05 * r)); S = 'Left' if p.x > 0 else 'Right'
        return {k: v for k, v in {'Spine2': 1 - q, S + 'Shoulder': q * (1 - u), S + 'Arm': q * u}.items() if v > 1e-4}
    return on_surface(w, [C(a * 4, h / 24) for a in range(90) for h in range(27)])

def tufts(it, S, A, top, tip, bind, ramp, n, name='bristle', teeth=3, lift=(.004, .016), fat=.008, over=.18, both=True, sweep=0., jit=1., **k):
    """A row of thick, pointed tufts lying on a surface. A(s): the angle along the row. top(s), tip(s): where they start and end. Each tuft ends in a few uneven teeth and lies partly over the last one."""
    rnd = lambda i, q: (math.sin(i * 12.9898 + q * 78.233) * 43758.5453) % 1
    for i in range(n):
        s0, s1 = (i - over) / n, (i + 1 + over) / n; m = 2 * teeth; pts = [(j / m, (.70 + .10 * rnd(i, j)) if j % 2 == 0 else 1. - .16 * jit * rnd(i, j + 9)) for j in range(m + 1)]; pts[0] = (0, .45); pts[-1] = (1, .45); z = line(*pts); c = (i + .5) / n
        lo = lambda s, z=z, c=c: mix(top(c), tip(c), z(s)); up = .0035 * (i % 2)
        plate(it, S, lambda t, s0=s0: A(s0) + sweep * t, lambda t, s1=s1: A(s1) + sweep * t, lambda s, c=c: top(c), lo, cols=tuple(j / m for j in range(1, m)), rows=(.45,), off=lambda s, t, up=up: up + mix(*lift, t), relief=lambda s, t: fat * (1 - (2 * s - 1) ** 2) * (1 - .55 * t) * soft(t / .2 + .15), keep=True, rim='', bevel='', edges='blr', th=.005, lip=.012, bind=bind, role='wrap', ramp=ramp, both=both, name=name, smooth=34, tone=.10 * (rnd(i, 5) - .5), **k)
