# Which concept function builds which game item, plus hand adjustments (TUNE) where the automatic
from mathutils import Vector
# reduction is not good enough. Anchors are metres from the grip origin (Blender axes).
ENTRIES = []; TUNE = {}
def E(id, name, cat, set, module, fn, **k): ENTRIES.append(dict(id=id, name=name, cat=cat, set=set, module=module, call=lambda m, f=fn: getattr(m, f)(), **k))
def short_grip(it, d=.015):
    """Bring the pommel up to the hand: the character thread saw the longer grip graze the wrist."""
    for p in it.parts: p['v'] = [Vector((v.x, v.y, v.z + d * min(1, max(0, (-.045 - v.z) / .012)))) for v in p['v']]
def deep_string(it, d=.02):
    """Bend the limbs a little further back so the resting string clears the wrist (x .15 instead of .13)."""
    top = max(abs(v.z) for p in it.parts for v in p['v'] if p['node'] == 'string')
    for p in it.parts: p['v'] = [Vector((v.x + d * (1 if p['node'] == 'string' else min(1.1, abs(v.z) / top) ** 2), v.y, v.z)) for v in p['v']]
SHAFT = ('haft', 'grip_wrap', 'lower', 'column', 'core', 'ivory')
def big_head(it, k=1.18):
    """Review note: spear heads read small at game size. Enlarge everything above the shaft from the point where it sits on the shaft."""
    P = [p for p in it.parts if p['name'] not in SHAFT and min(v.z for v in p['v']) > .5]; z0 = min(v.z for p in P for v in p['v'])
    for p in P: p['v'] = [Vector((v.x * k, v.y * (1 + (k - 1) * .5), z0 + (v.z - z0) * k)) for v in p['v']]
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
E('iron_sword', 'Iron Sword', 'sword', fn='iron_sword', post=short_grip, anchors={'tip': (0, 0, .776)}, **P)
E('steel_greatsword', 'Steel Greatsword', 'greatsword', fn='steel_greatsword', post=two_hand_ring, anchors={'grip_L': (0, 0, -.18), 'tip': (0, 0, 1.28)}, **P)
E('timber_bow', 'Timber Bow', 'bow', fn='timber_bow', post=deep_string, anchors={'string_top': (.15, 0, .65), 'string_bot': (.15, 0, -.65), 'nock': (.15, 0, 0)}, **P)
E('iron_shield', 'Iron Shield', 'shield', fn='iron_shield', post=lambda it: it.shield_back(), **P)
TUNE['*'] = dict(coils=6)
TUNE['skirl_warhammer'] = dict(fin_tol=.0036, drop=('butt_short',))
TUNE['mirewrought_dagger'] = dict(tol=.0040, haft_sides=5, fin_tol=.0055)
TUNE['iron_shield'] = dict(rivet_sides=4)
TUNE['timber_bow'] = dict(tol=.0018, coils=5)

# ---- metal families: every category method in concepts/tools/families.py, for all eleven metals ----
METALS = ['copper', 'iron', 'steel', 'cinderbrand', 'stillsilver', 'skirl', 'mirewrought', 'ashsteel', 'hollowglass', 'deepwrought', 'dawnmetal']
CATS = {   # category: (display name, maximum triangles, left hand height or None)
 'battleaxe': ('Battleaxe', 1000, .18), 'warhammer': ('Warhammer', 1000, .18), 'greatsword': ('Greatsword', 1000, -.18), 'sword': ('Sword', 1000, None), 'curved_sword': ('Curved Sword', 1000, None),
 'dagger': ('Dagger', 500, None), 'mace': ('Mace', 1000, None), 'hatchet': ('Hatchet', 1000, None), 'pickaxe': ('Pickaxe', 1000, None), 'spear': ('Spear', 1000, .35), 'polearm': ('Polearm', 1000, .35)}
def family(f, c):
    def go(m):
        import lowkit
        F = m.ALL[f](); lowkit.start(f'{f}_{c}'); getattr(F, c)()
    return go
def finish_item(it):
    """Anchors measured from the finished mesh, and the arm fittings a shield needs."""
    if it.cat in ('sword', 'curved_sword'): short_grip(it)
    if it.cat == 'spear': big_head(it)
    top = max((v for p in it.parts for v in p['v']), key=lambda v: v.z); it.empties['tip'] = (0, 0, top.z); g = CATS[it.cat][2]
    if isinstance(g, float): it.empties['grip_L'] = (0, 0, g)
    if it.cat == 'greatsword' and any(p['name'] == 'grip_wrap' for p in it.parts): two_hand_ring(it)
for c, (nm, mx, g) in CATS.items():
    for f in METALS:
        if f'{f}_{c}' in ('iron_sword', 'skirl_warhammer', 'steel_greatsword'): continue      # the approved prototypes are these three
        ENTRIES.append(dict(id=f'{f}_{c}', name=f'{f.capitalize()} {nm}', cat=c, set=c, module='weapons', call=family(f, c), budget=mx, family=f, post=finish_item))
TUNE.update({
 'stillsilver_battleaxe': dict(tol=.0030, fin_tol=.0052, sides={'swirl': 3}),
})
for c in CATS: TUNE.setdefault(f'stillsilver_{c}', {}).update(sides={'swirl': 3}); TUNE.setdefault(f'cinderbrand_{c}', {}).update(fin_tol=.0045)
for c in CATS: TUNE.setdefault(f'mirewrought_{c}', {}).update(stroke_w=2.4)
TUNE['mirewrought_dagger'].update(sides={'stone': 5})

# ---- ranged, magic, shields and gathering tools: concepts/tools/ranged.py and gathering.py ----
WOODS = {'timber': 'Common Timber', 'goatwillow': 'Goatwillow', 'riverash': 'Riverash', 'stillwillow': 'Stillwillow', 'stormwood': 'Stormwood', 'bogoak': 'Bog Oak', 'ventpine': 'Ventpine', 'glasswood': 'Glasswood', 'firstwood': 'Firstwood'}
def ranged(kind, k):
    def go(m):
        import lowranged as R
        R.patch(m); R.begin(f'{k}_{kind}'); q = {'bow': m.Bow, 'staff': m.Staff}[kind]() if kind in ('bow', 'staff') else {'shield': m.Shield, 'crossbow': m.Crossbow}[kind](k); getattr(q, k)(); R.flush()
    return go
def tool(k):
    def go(m):
        import lowranged as R
        R.patch(m); R.begin(f'{k}_tool'); m.ITEMS[k](); R.flush()
    return go
def fitted(it):
    import lowranged as R
    getattr(R, 'fit_' + it.cat)(it)
for k, n in WOODS.items():
    for c in ('bow', 'staff'):
        if (k, c) != ('timber', 'bow'): ENTRIES.append(dict(id=f'{k}_{c}', name=f'{n} {c.capitalize()}', cat=c, set=c, module='ranged', call=ranged(c, k), family=k, post=fitted))
for k in METALS:
    for c in ('shield', 'crossbow'):
        if (k, c) != ('iron', 'shield'): ENTRIES.append(dict(id=f'{k}_{c}', name=f'{k.capitalize()} {c.capitalize()}', cat=c, set=c, module='ranged', call=ranged(c, k), family=k, post=fitted))
for k, n in dict(knife='Knife', sickle='Sickle', rod='Fishing Rod', net='Hand Net', prybar='Pry Bar', hammer='Hammer').items(): ENTRIES.append(dict(id=f'{k}_tool', name=n, cat='tool', set='tools', module='gathering', call=tool(k), family='iron', budget=1000, post=fitted))
TUNE['*']['rivet_sides'] = 5
TUNE['copper_shield'] = dict(sides={'rolled_rim': 5}, rivet_sides=5)
TUNE['rod_tool'] = dict(sides={'eye': 3})
TUNE['net_tool'] = dict(sides={'hoop': 5})
TUNE['stillwillow_staff'] = dict(limb_tol=.28)
