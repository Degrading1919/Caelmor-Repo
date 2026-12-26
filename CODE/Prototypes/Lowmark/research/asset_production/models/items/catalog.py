# Which concept function builds which game item, plus hand adjustments (TUNE) where the automatic
# reduction is not good enough. Anchors are metres from the grip origin (Blender axes).
ENTRIES = []; TUNE = {}
def E(id, name, cat, set, module, fn, **k): ENTRIES.append(dict(id=id, name=name, cat=cat, set=set, module=module, call=lambda m, f=fn: getattr(m, f)(), **k))
def two_hand_ring(it):
    """One unbroken wrap for both fists, with the ring in the gap between them (hands at 0 and -.15)."""
    w = [p for p in it.parts if p['name'] == 'grip_wrap']; z = [v.z for p in w for v in p['v']]; r = max(abs(v.y) for p in w for v in p['v']); m = w[0]['mat']
    it.parts = [p for p in it.parts if p not in w]; it.wrap(min(z), max(z), r / 1.06, 9, 6, tilt=.007, puff=1.06, oval=1.06, name='grip_wrap'); it.parts[-1]['mat'] = m; it.move((0, 0, .045), ['mid_ring'])
P = dict(set='prototypes', module='prototypes')
E('skirl_warhammer', 'Skirl Warhammer', 'warhammer', fn='skirl_warhammer', anchors={'grip_L': (0, 0, .18), 'tip': (0, 0, .725)}, **P)
E('iron_sword', 'Iron Sword', 'sword', fn='iron_sword', anchors={'tip': (0, 0, .776)}, **P)
E('steel_greatsword', 'Steel Greatsword', 'greatsword', fn='steel_greatsword', post=two_hand_ring, anchors={'grip_L': (0, 0, -.15), 'tip': (0, 0, 1.28)}, **P)
E('timber_bow', 'Timber Bow', 'bow', fn='timber_bow', anchors={'string_top': (.13, 0, .65), 'string_bot': (.13, 0, -.65), 'nock': (.13, 0, 0)}, **P)
E('iron_shield', 'Iron Shield', 'shield', fn='iron_shield', post=lambda it: it.shield_back(), **P)
TUNE['*'] = dict(coils=6)
TUNE['skirl_warhammer'] = dict(fin_tol=.0036, coils=6)
TUNE['iron_shield'] = dict(rivet_sides=4)
TUNE['timber_bow'] = dict(tol=.0018, coils=5)
