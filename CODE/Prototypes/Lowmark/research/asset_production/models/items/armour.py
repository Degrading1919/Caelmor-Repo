# Worn sets. 'base' holds the fitted soft layers that every family can wear under its plates.
import math
from mathutils import Vector
import wear
from wear import Worn, mix, shirt, trousers
CLOTH = ('#2b2119', '#54412f', '#75593f', '#a58763')
LEATHER = ('#1d130c', '#3a2618', '#553a26', '#86603f')

def covers(b, slot):
    """Which skin a piece hides: the zones from integration/CONVENTIONS.md."""
    c = b.cut; arm = lambda d: any(k in d for k in ('Arm', 'Hand')); leg = lambda d: any(k in d for k in ('Leg', 'Foot', 'Toe'))
    return {'torso': lambda v, d: (c['waist'] < v.z < c['neck'] and not arm(d) and d != 'Head') or (arm(d) and v.z > c['wrist']),
            'legs': lambda v, d: not arm(d) and c['ankle'] < v.z <= c['waist'], 'hands': lambda v, d: arm(d) and v.z <= c['wrist'], 'feet': lambda v, d: not arm(d) and v.z <= c['ankle'], 'head': lambda v, d: False}[slot]

def done(b, it): it.clear(covers(b, it.cat)); return it
def base_torso(b): it = Worn(b, 'x', 'Fitted Shirt', 'torso', 'iron', 3500); shirt(it, ramp=CLOTH); return done(b, it)
def base_legs(b): it = Worn(b, 'x', 'Fitted Trousers', 'legs', 'iron', 2500); trousers(it, ramp=LEATHER); return done(b, it)
SETS = {'base': dict(torso=base_torso, legs=base_legs)}
