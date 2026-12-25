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
        need(bk.get('withdraw', 'always') != 'duringTutorial' or tut is not None, f"bank {bk['id']}: duringTutorial withdrawals need a tutorial block")
    for p in data.get('death', {}).get('protections', []):
        need(tut is not None, f"death protection {p['id']}: needs the tutorial block")
        need('recoverAt' not in p or p['recoverAt'] in targets, f"death protection {p['id']}: recoverAt target")
    for r in refs: print('reference:', r)
    print(f'Foundation cross-references: {len(refs)} errors')
    # WS4: instruction sets, cutscenes and crossings (onboarding; FRAMEWORK.md "Instructions").
    n0 = len(refs)
    known = flags | {a['once'] for a in data['actions'] if a.get('once')} | {e['killFlag'] for e in data['enemies']}
    banks = {b['id'] for b in data.get('banks', [])}
    scenes = {c['id'] for c in data.get('cutscenes', [])}
    crossings = {c['id'] for c in data.get('crossings', [])}
    content_ids = {a['id'] for a in data['actions']} | targets | set(quests)
    EVENTS = {'tab', 'walk', 'examine', 'talk', 'eat', 'equip', 'run', 'stance', 'bank', 'deposit', 'withdraw', 'level', 'cross', 'camera', 'zoom', 'minimap', 'journal'}
    def cond(c, where, quest):
        q = quests.get(c.get('quest', quest))
        need(q is not None or not ('stageFrom' in c or 'stageTo' in c), f'{where}: stage window needs a quest in content')
        if q:
            ids = [s['id'] for s in q['stages']] + ['#complete']
            for k in ('stageFrom', 'stageTo'):
                need(k not in c or c[k] in ids, f'{where}: {k} {c.get(k)} is a stage of {q["id"]}')
        for k in ('flags', 'none', 'any'):
            for fl in c.get(k, []): need(fl in known, f'{where}: flag {fl} is set by content')
        ev = c.get('event')
        if ev: need(ev.split(':')[0] in EVENTS and (not ev.startswith('tab:') or ev[4:] in ('combat', 'skills', 'quests', 'inventory', 'equipment', 'settings')), f'{where}: event {ev}')
        for it in c.get('items', []): need(any(i['id'] == it['id'] for i in data['items']), f'{where}: item {it["id"]}')
        for w in c.get('worn', []): need(any(i['id'] == w and 'equipment' in i for i in data['items']) or w in ('main_hand', 'off_hand', 'head', 'body', 'legs', 'hands', 'feet', 'ammunition'), f'{where}: worn {w}')
        need('bankAvailable' not in c or c['bankAvailable'] in banks, f'{where}: bank {c.get("bankAvailable")}')
        need('crossed' not in c or c['crossed'] in crossings, f'{where}: crossing {c.get("crossed")}')
        for i, sub in enumerate(c.get('anyOf', [])): cond(sub, f'{where}.anyOf[{i}]', quest)
    for s in data.get('instructions', []):
        need(s['quest'] in quests, f"instructions {s['id']}: quest exists")
        ids = [st['id'] for st in s['steps']]
        need(len(ids) == len(set(ids)), f"instructions {s['id']}: step ids are unique")
        for st in s['steps']:
            w = f"instructions {s['id']}.{st['id']}"
            for k in ('when', 'done', 'until', 'quiet'):
                if k in st: cond(st[k], w + '.' + k, s['quest'])
            for i, va in enumerate(st.get('variants', [])):
                cond(va['when'], f'{w}.variants[{i}]', s['quest'])
                need('text' in va or 'task' in va, f'{w}.variants[{i}]: replaces the text or the task')
            for fl in st.get('progress', {}).get('flags', []): need(fl in known, f'{w}: progress flag {fl}')
            for ar in st.get('arrow', []):
                need(sum(k in ar for k in ('target', 'tab', 'orb', 'bank', 'crossing')) == 1, f'{w}: an arrow names exactly one thing')
                need('target' not in ar or ar['target'] in targets, f'{w}: arrow target {ar.get("target")}')
                need('bank' not in ar or ar['bank'] in banks, f'{w}: arrow bank')
                need('crossing' not in ar or ar['crossing'] in crossings, f'{w}: arrow crossing')
                for fl in ar.get('unless', []): need(fl in known, f'{w}: arrow flag {fl}')
            need(s.get('tutorial') or 'reveal' not in st, f'{w}: only a tutorial set reveals tabs')
        for r in s.get('reminders', []):
            need(r['target'] in targets and next(t for t in data['targets'] if t['id'] == r['target'])['kind'] == 'npc' if r['target'] in targets else False, f"instructions {s['id']}: reminder target {r['target']} is a person")
            need(':' in r['text'].split('\n')[0], f"instructions {s['id']}: reminder for {r['target']} is 'Name: line' dialogue")
            cond(r['when'], f"instructions {s['id']}: reminder {r['target']}", s['quest'])
    for c in data.get('cutscenes', []):
        if 'trigger' in c: cond(c['trigger'], f"cutscene {c['id']}: trigger", c.get('quest'))
        for sh in c['shots']:
            at = sh.get('at', 'player')
            need(at in ('player', 'scene') or at in targets, f"cutscene {c['id']}: shot anchor {at}")
    for cr in data.get('crossings', []):
        need(cr['outbound']['cutscene'] in scenes, f"crossing {cr['id']}: outbound cutscene")
        need('return' not in cr or cr['return']['cutscene'] in scenes, f"crossing {cr['id']}: return cutscene")
        cond(cr['outbound']['when'], f"crossing {cr['id']}: outbound", None)
        need(not tut or cr['location'] != tut['location'] or tut['completeFlag'] in cr['outbound']['when'].get('flags', []), f"crossing {cr['id']}: leaving the tutorial location waits for the tutorial")
        for a in cr['access']:
            built = a.get('quest') in quests if 'quest' in a else True
            if built and 'quest' in a:
                ids = [s['id'] for s in quests[a['quest']]['stages']]
                need(all(a.get(k) in ids for k in ('fromStage', 'untilStage') if k in a), f"crossing {cr['id']}: access {a['id']} stage window")
            for fl in a.get('flags', []): need(fl in known, f"crossing {cr['id']}: access {a['id']} flag {fl}")
            reserved = not built or any(x not in content_ids for x in a.get('requiresContent', []))
            print(f"access {cr['id']}.{a['id']}: {'reserved (content not built, stays closed)' if reserved else 'live'}")
    print(f'Onboarding cross-references: {len(refs) - n0} errors')
    for r in refs[n0:]: print('reference:', r)
sys.exit(1 if errors or refs else 0)
