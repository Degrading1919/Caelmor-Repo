# Which concept function builds which game item, plus hand adjustments (TUNE) where the automatic
# reduction is not good enough. Anchors are metres from the grip origin (Blender axes).
ENTRIES = []; TUNE = {}
def E(id, name, cat, set, module, fn, **k): ENTRIES.append(dict(id=id, name=name, cat=cat, set=set, module=module, call=lambda m, f=fn: getattr(m, f)(), **k))
def two_hand_ring(it):
    """One unbroken wrap for both fists, the ring in the gap between them (hands at 0 and -.18), and a blade at least 9.8 cm wide."""
    w = [p for p in it.parts if p['name'] == 'grip_wrap']; z = [v.z for p in w for v in p['v']]; r = max(abs(v.y) for p in w for v in p['v']); m = w[0]['mat']; ring = [v.z for p in it.parts if p['name'] == 'mid_ring' for v in p['v']]
    if len(w) > 1:
        it.parts = [p for p in it.parts if p not in w]; a, b = min(z), max(z); it.tube([(0, a), (0, a + .006), (0, b - .006), (0, b)], [(r * f * 1.05, r * f) for f in (.93, 1, 1, .93)], n=6, role='wrap', cap=(False, False), smooth=62, name='grip_wrap'); it.parts[-1]['mat'] = m
    if ring: it.move((0, 0, -.075 - (min(ring) + max(ring)) / 2), ['mid_ring'])
    for p in it.parts:
        if p['name'] == 'blade':
            k = max(1, .098 / (max(v.x for v in p['v']) - min(v.x for v in p['v'])))
            for v in p['v']: v.x *= k
            it.blade_k = k
    for p in it.parts:
        if p['name'] in ('ricasso', 'chevron'):
            for v in p['v']: v.x *= getattr(it, 'blade_k', 1)
P = dict(set='prototypes', module='prototypes')
E('skirl_warhammer', 'Skirl Warhammer', 'warhammer', fn='skirl_warhammer', anchors={'grip_L': (0, 0, .18), 'tip': (0, 0, .725)}, **P)
E('iron_sword', 'Iron Sword', 'sword', fn='iron_sword', anchors={'tip': (0, 0, .776)}, **P)
E('steel_greatsword', 'Steel Greatsword', 'greatsword', fn='steel_greatsword', post=two_hand_ring, anchors={'grip_L': (0, 0, -.18), 'tip': (0, 0, 1.28)}, **P)
E('timber_bow', 'Timber Bow', 'bow', fn='timber_bow', anchors={'string_top': (.13, 0, .65), 'string_bot': (.13, 0, -.65), 'nock': (.13, 0, 0)}, **P)
E('iron_shield', 'Iron Shield', 'shield', fn='iron_shield', post=lambda it: it.shield_back(), **P)
TUNE['*'] = dict(coils=6)
TUNE['skirl_warhammer'] = dict(fin_tol=.0036, drop=('butt_short',))
TUNE['iron_shield'] = dict(rivet_sides=4)
TUNE['timber_bow'] = dict(tol=.0018, coils=5)

# ---- metal families: every category method in concepts/tools/families.py, for all eleven metals ----
METALS = ['copper', 'iron', 'steel', 'cinderbrand', 'stillsilver', 'skirl', 'mirewrought', 'ashsteel', 'hollowglass', 'deepwrought', 'dawnmetal']
CATS = {   # category: (display name, maximum triangles, left hand height or None)
 'battleaxe': ('Battleaxe', 1000, .18), 'warhammer': ('Warhammer', 1000, .18), 'greatsword': ('Greatsword', 1000, -.18), 'sword': ('Sword', 1000, None), 'curved_sword': ('Curved Sword', 1000, None),
 'dagger': ('Dagger', 500, None), 'mace': ('Mace', 1000, None), 'hatchet': ('Hatchet', 1000, None), 'pickaxe': ('Pickaxe', 1000, None), 'spear': ('Spear', 1000, .35), 'polearm': ('Polearm', 1000, .35),
 'crossbow': ('Crossbow', 1000, 'fore'), 'shield': ('Shield', 1000, None)}
def family(f, c):
    def go(m):
        import lowkit
        F = m.ALL[f](); lowkit.start(f'{f}_{c}'); getattr(F, c)()
    return go
def finish_item(it):
    """Anchors measured from the finished mesh, and the arm fittings a shield needs."""
    if it.cat == 'shield': it.shield_back(); return
    top = max((v for p in it.parts for v in p['v']), key=lambda v: v.z); it.empties['tip'] = (0, 0, top.z); g = CATS[it.cat][2]
    if isinstance(g, float): it.empties['grip_L'] = (0, 0, g)
    if it.cat == 'greatsword': two_hand_ring(it)
for c, (nm, mx, g) in CATS.items():
    for f in METALS: ENTRIES.append(dict(id=f'{f}_{c}', name=f'{f.capitalize()} {nm}', cat=c, set=c, module='families', call=family(f, c), budget=mx, family=f, post=finish_item))
TUNE.update({
})
