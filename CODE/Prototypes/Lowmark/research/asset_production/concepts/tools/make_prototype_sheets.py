import sys, os
from sheets import *
src, base = sys.argv[1], os.path.dirname(os.path.dirname(os.path.abspath(__file__))); only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
J = [
 ('skirl_warhammer', 'skirl', 'Skirl Warhammer', 'Resonant band, air tradition', 2, [('Wool', '#e6dcc2'), ('Stormwood', '#a3abb0')], ["Sol's face, solid neck, laced collar and straight haft", 'Two real tapering openings; swept tail, upper fin longer', 'Head 49% of length, haft 5%, narrowing under both hands', 'Flutes are painted, not modeled', 'Skirl, Stormwood haft, cream wool'], 1.0, (-.135, .24)),
 ('iron_sword', 'iron', 'Iron Sword', 'Ordinary band', 1, [('Leather', '#70482f'), ('Rust', '#8a5a3c')], ['Slab blade with a separate ground edge strip', 'Lower plate stepped and held by three rivets', 'Square guard, one end repaired and slightly longer', 'Rust sits only in the joint', 'Iron, common timber core, brown strap leather'], .95, (-.082, .066)),
 ('steel_greatsword', 'steel', 'Steel Greatsword', 'Ordinary band', 1, [('Leather', '#34425a'), ('Enamel', '#2f3a4a')], ['Two even bevels meet in one clean ridge', 'Pointed lower plate carries one slim chevron', 'Straight, symmetrical guard with a small guild stamp', 'Ring marks the gap between the two hands', 'Steel, Riverash core, navy-brown leather'], 1.55, (-.226, .12)),
 ('timber_bow', 'timber', 'Common Timber Bow', 'Ordinary band', 1, [('Leather', '#70482f'), ('Rawhide', '#d9bf8c'), ('Horn', '#e6dcc2')], ['Straight in the middle; the outer limbs bend', 'Grain runs along each limb', 'Rawhide bindings where the limb is spliced', 'Horn nocks hold the string', 'Common timber, brown leather, rawhide, horn'], 1.33, (-.076, .076)),
 ('iron_shield', 'iron', 'Iron Shield', 'Ordinary band', 1, [('Timber', '#956a42'), ('Leather', '#70482f')], ['Four uneven planks, gently curved', 'Two riveted bands and two side rims', 'Square block in place of a round boss', 'One patch plate, off centre', 'Iron, common timber, leather hand grip'], .62, None)]
if __name__ == '__main__':
    for n, fam, t, sub, rev, ex, ln, L, g in J:
        if only and n not in only: continue
        item_sheet(src, n, fam, t, sub, f'{base}/sheets/{n}.png', rev, ex, ln, L, g)
