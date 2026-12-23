"""Schema check run by tools/build.ps1: the production quest content the host
loads must validate against the approved GameplayContent schema before any
build. The host's in-memory placement overlay is prototype layout, not content.
Then cross-reference checks for the foundation fields (combat skills, equipment,
enemy stat blocks, quest rewards, banks, death rules) that JSON Schema cannot
express."""
import json, sys, pathlib
import jsonschema
root = pathlib.Path(__file__).resolve().parents[4]
schema = json.loads((root / 'DESIGNS/Templates & Schemas/GameplayContent.schema.json').read_text(encoding='utf-8'))
data = json.loads((root / '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json').read_text(encoding='utf-8'))
errors = sorted(jsonschema.Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.path))
for e in errors[:20]: print('schema:', '/'.join(map(str, e.path)), e.message[:160])
print(f'LowmarkGameplay.json against GameplayContent.schema.json: {len(errors)} errors')
refs = []
def need(ok, msg):
    if not ok: refs.append(msg)
if not errors:
    skills = {s['id']: s for s in data['skills']}
    targets = {t['id'] for t in data['targets']}
    quests = {q['id']: q for q in data['quests']}
    flags = {f for a in data['actions'] for f in a['flags']}
    for s in skills.values():
        need(('style' in s) == (s.get('combatRole') == 'style'), f"skill {s['id']}: style is set exactly when combatRole is style")
    styles = [s['style'] for s in skills.values() if s.get('combatRole') == 'style']
    need(len(styles) == len(set(styles)), 'one skill per combat style')
    if 'combat' in data:
        for role in ('defence', 'vitality'):
            need(sum(s.get('combatRole') == role for s in skills.values()) == 1, f'exactly one {role} skill')
        for st in data['combat'].get('stances', []):
            need(abs(st['styleShare'] + st['defenceShare'] - 1) < 1e-9, f"stance {st['id']}: shares sum to 1")
    ammo = {i['equipment'].get('ammunitionFamily') for i in data['items'] if 'equipment' in i}
    for i in data['items']:
        eq = i.get('equipment')
        if not eq: continue
        for r in eq.get('requirements', []): need(r['skill'] in skills, f"item {i['id']}: requirement skill {r['skill']}")
        weapon = 'style' in eq
        need(weapon == ('attackTicks' in eq), f"item {i['id']}: weapons and only weapons carry style and attackTicks")
        need(not weapon or eq['slot'] == 'main_hand', f"item {i['id']}: weapons go in main_hand")
        need(('ammunitionFamily' in eq) == (eq['slot'] == 'ammunition'), f"item {i['id']}: ammunition slot has a family")
        need('ammunition' not in eq or eq['ammunition'] in ammo, f"item {i['id']}: fires a known ammunition family")
        need(not (i.get('quest') and i.get('stackable')), f"item {i['id']}: quest items never stack")
    for e in data['enemies']:
        st, b = e.get('stats'), e.get('behaviour')
        if b:
            need(b.get('maxRange', e['leash']) >= e['leash'], f"enemy {e['id']}: maxRange is at least the authored leash")
            need(b['role'] != 'passive' or b.get('threatRadius', 0) == 0, f"enemy {e['id']}: passive enemies have no threat radius")
        need(st is None or st['maxHit'] <= st['vitality'] * 4, f"enemy {e['id']}: implausible max hit")
    for q in quests.values():
        stages = [s['id'] for s in q['stages']]
        for x in q.get('xpRewards', []):
            need(x['skill'] == 'combat' or x['skill'] in skills, f"quest {q['id']}: reward skill {x['skill']}")
            need('afterStage' not in x or x['afterStage'] in stages, f"quest {q['id']}: afterStage {x.get('afterStage')}")
    tut = data.get('tutorial')
    if tut:
        need(tut['quest'] in quests, 'tutorial quest exists')
        need(tut['completeFlag'] in flags, 'tutorial completeFlag is set by an action')
    for q in quests.values():
        if tut and q['id'] != tut['quest']:
            need(not any('afterStage' in x for x in q.get('xpRewards', [])), f"quest {q['id']}: step awards are for the tutorial quest only (D6)")
    for bk in data.get('banks', []):
        need(bk.get('availability', 'always') == 'always' or tut is not None, f"bank {bk['id']}: tutorial-relative availability needs a tutorial block")
        need('target' not in bk or bk['target'] in targets, f"bank {bk['id']}: target")
    for p in data.get('death', {}).get('protections', []):
        need(tut is not None, f"death protection {p['id']}: needs the tutorial block")
        need('recoverAt' not in p or p['recoverAt'] in targets, f"death protection {p['id']}: recoverAt target")
    for r in refs: print('reference:', r)
    print(f'Foundation cross-references: {len(refs)} errors')
sys.exit(1 if errors or refs else 0)
