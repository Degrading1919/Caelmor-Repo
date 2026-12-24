# The Caelmor character rig: bone names, hierarchy, sockets, canonical bone
# frames and the name mapping that turns any humanoid skeleton (Tripo auto-rig,
# Mixamo, Unreal, Rigify DEF-, plain "L_UpperArm" styles) into it.
# Shared by standin.py, import_body.py, clips.py and parts.py. Blender-side only
# (mathutils); documented in FRAMEWORK.md, "Character pipeline".
#
# Axes (Blender, Z up): the character faces -Y (glTF +Z after export), its left
# is +X. Every Caelmor bone follows one frame convention so that any clip moves
# any body the same way:
#   Y  along the bone (head to tail)
#   Z  the character's forward (-Y), or up (+Z) for bones that point forward
#      (feet, toes)
#   X  = Y x Z
# A rotation of +a about a bone's X swings its tail toward its Z (forward: hip
# flexion, arm raised forward, spine leaning forward; up for feet and toes).
import re
from mathutils import Vector, Matrix, Quaternion

VERSION = 1
UP, FWD, LEFT = Vector((0, 0, 1)), Vector((0, -1, 0)), Vector((1, 0, 0))

# Core deform bones, parent first.
BONES = [
    ('hips', None), ('spine', 'hips'), ('chest', 'spine'), ('neck', 'chest'), ('head', 'neck'),
    ('shoulder_L', 'chest'), ('upperarm_L', 'shoulder_L'), ('forearm_L', 'upperarm_L'), ('hand_L', 'forearm_L'),
    ('shoulder_R', 'chest'), ('upperarm_R', 'shoulder_R'), ('forearm_R', 'upperarm_R'), ('hand_R', 'forearm_R'),
    ('thigh_L', 'hips'), ('shin_L', 'thigh_L'), ('foot_L', 'shin_L'), ('toe_L', 'foot_L'),
    ('thigh_R', 'hips'), ('shin_R', 'thigh_R'), ('foot_R', 'shin_R'), ('toe_R', 'foot_R'),
]
PARENT = dict(BONES)
NAMES = [b for b, _ in BONES]
# A body may lack these (no toes, no clavicles): clips skip them.
OPTIONAL = {'toe_L', 'toe_R', 'shoulder_L', 'shoulder_R', 'neck'}
# Attachment sockets: non-deforming bones exported as nodes.
SOCKETS = {
    'socket_head': 'head',      # skull centre: hair, hoods, helmets
    'socket_hand_R': 'hand_R',  # grip: the main-hand item (core/wield.js)
    'socket_hand_L': 'hand_L',  # grip: off-hand item, shield
    'socket_back': 'chest',     # between the shoulder blades: slung tools, quivers
    'socket_hips': 'hips',      # belt: pouches, sheaths
}
# Look tint slots: vertex colour channels of the body mask and the slot each
# part takes its tint from. Order is the RGBA order of COLOR_0.
TINTS = ['skin', 'top', 'legs', 'feet']


def side_of(name):
    return 'L' if name.endswith('_L') else 'R' if name.endswith('_R') else ''


# Canonical standing direction and frame reference of each bone (the pose all
# clip angles are measured from): spine straight up, legs straight down, arms
# hanging, feet and toes forward, clavicles outward.
def canonical_dir(name):
    s = side_of(name)
    out = LEFT if s == 'L' else -LEFT
    if name in ('hips', 'spine', 'chest', 'neck', 'head'):
        return UP.copy()
    if name.startswith('shoulder'):
        return out.copy()
    if name.startswith(('upperarm', 'forearm', 'hand', 'thigh', 'shin')):
        return -UP
    if name.startswith('foot'):
        return (FWD * 0.86 - UP * 0.5).normalized()
    if name.startswith('toe'):
        return FWD.copy()
    return UP.copy()


def frame_ref(name, direction):
    """Z reference for a bone pointing along `direction`."""
    if abs(direction.normalized().dot(FWD)) > 0.7:
        return UP.copy()
    return FWD.copy()


def frame(direction, ref):
    """Rotation matrix (3x3) of the convention frame: Y along direction, Z toward ref."""
    y = direction.normalized()
    z = (ref - y * ref.dot(y))
    if z.length < 1e-6:
        z = UP - y * UP.dot(y)
    z.normalize()
    x = y.cross(z).normalized()
    return Matrix((x, y, z)).transposed()


def canonical_frame(name):
    d = canonical_dir(name)
    return frame(d, frame_ref(name, d))


# Bones whose standing direction is fixed by the rig (the arms hang, the legs
# stand straight) whatever the body's bind pose (T-pose, A-pose). Every other
# bone stands as the body was modelled (its spine curve, clavicles, feet).
POSED = ('upperarm', 'forearm', 'hand', 'thigh', 'shin')


def standing_frame(name, rest):
    """Rotation (3x3) of a bone in the standing pose that clip angles are measured
    from. `rest` is the bone's rest rotation in armature space (re-rolled to the
    convention by import_body.py)."""
    if name.startswith(POSED):
        return canonical_frame(name)
    return rest.copy()


# ---- Mapping any humanoid skeleton onto the Caelmor names --------------------
_STRIP = re.compile(r'^(mixamorig\d*[:_]|def[-_]|org[-_]|bip\d*[ _]|j_bip_[a-z]_|cc_base_|b_|bn_|bone_|rig[:_])', re.I)


def _side(n):
    low = n.lower()
    if re.search(r'(^|[^a-z])(l|left)([^a-z]|$)', low) or low.startswith('left') or re.search(r'left', low):
        return 'L'
    if re.search(r'(^|[^a-z])(r|right)([^a-z]|$)', low) or low.startswith('right') or re.search(r'right', low):
        return 'R'
    return ''


def _key(n):
    low = _STRIP.sub('', n).lower()
    low = re.sub(r'left|right', ' ', low)
    low = re.sub(r'(^|[^a-z])(l|r)(?=[^a-z]|$)', ' ', low)
    return re.sub(r'[^a-z0-9]+', '', low)


# Part keyword tests on the normalised key (side words removed), most specific first.
_PART = [
    ('toe', re.compile(r'toe|ball')),
    ('foot', re.compile(r'foot|ankle')),
    ('forearm', re.compile(r'forearm|lowerarm|elbow')),
    ('hand', re.compile(r'hand$|hand\d*$|wrist|^hand')),
    ('shin', re.compile(r'shin|calf|lowerleg|knee|^leg\d*$|^leg$')),
    ('thigh', re.compile(r'upleg|thigh|upperleg|^hip$')),
    ('shoulder', re.compile(r'shoulder|clavicle|collar')),
    ('upperarm', re.compile(r'upperarm|^arm\d*$|^arm$|uparm')),
]
_FINGER = re.compile(r'thumb|index|middle|ring|pinky|little|finger|digit|metacarpal|carpal')


def map_skeleton(bones, override=None):
    """bones: {name: parent_name or None} (any order).
    Returns {source_name: caelmor_name} for the core bones it recognises, the
    rest unmapped (kept as extras). Raises ValueError with the bone list when a
    required bone cannot be found; pass override={source: caelmor} to fix it."""
    override = dict(override or {})
    m = {}
    children = {}
    for b, p in bones.items():
        children.setdefault(p, []).append(b)

    def ancestors(b):
        out = []
        while bones.get(b):
            b = bones[b]
            out.append(b)
        return out

    for b in bones:
        if b in override:
            continue
        k, s = _key(b), _side(b)
        if 'end' in k[-4:] or k.endswith('nub') or _FINGER.search(k):
            continue
        if any(_FINGER.search(_key(a)) for a in ancestors(b)):
            continue
        if s:
            for part, rx in _PART:
                if rx.search(k):
                    m[b] = part + '_' + s
                    break
        else:
            if re.fullmatch(r'neck\d*', k) and 'neck' not in m.values():
                m[b] = 'neck'
            elif re.fullmatch(r'head', k):
                m[b] = 'head'
            elif re.fullmatch(r'hips?|pelvis', k):
                m[b] = 'hips'
    # One source bone per Caelmor name: keep the one nearest the root.
    seen = {}
    for b in sorted(m, key=lambda x: len(ancestors(x))):
        if m[b] in seen:
            del m[b]
        else:
            seen[m[b]] = b
    m.update(override)
    inv = {v: k for k, v in m.items()}
    # Hips: the common ancestor of both thighs when not named.
    if 'hips' not in inv and 'thigh_L' in inv and 'thigh_R' in inv:
        a = ancestors(inv['thigh_L'])
        b = set(ancestors(inv['thigh_R']))
        common = next((x for x in a if x in b), None)
        if common:
            m[common] = 'hips'
            inv['hips'] = common
    # Spine chain: bones from hips to neck (or head). First is spine, last chest.
    top = inv.get('neck') or inv.get('head')
    if top and 'hips' in inv:
        chain = []
        b = bones.get(top)
        while b and b != inv['hips']:
            chain.append(b)
            b = bones.get(b)
        chain.reverse()
        # Middle bones of a longer chain stay extras (they follow the spine).
        if len(chain) == 1 and 'chest' not in inv:
            m[chain[0]] = 'chest'
        elif len(chain) > 1:
            if 'spine' not in inv:
                m[chain[0]] = 'spine'
            if 'chest' not in inv:
                m[chain[-1]] = 'chest'
    inv = {v: k for k, v in m.items()}
    missing = [n for n in NAMES if n not in inv and n not in OPTIONAL | {'spine'}]
    if missing:
        raise ValueError('cannot find Caelmor bones %s in skeleton %s; pass --map with {"source": "caelmor"}'
                         % (missing, sorted(bones)))
    return m
