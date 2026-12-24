"""Save v2 proof (Director ruling D13). Runs the built host headless in separate
processes, each against one content file, and checks that:
  1. a v1 save migrates and restores (quest flags, stages, bag, profile, slots,
     energy, run, retaliate kept);
  2. a save survives an edit to a dialogue line;
  3. a save survives adding a new item (and, separately, a new action inserted
     at the front, which shifts every positional array);
  4. incompatible content is refused cleanly and the save file is untouched;
  5. the real pre-v2 saves under .work/local and .work/test restore read-only;
  6. saves already past Maelin's crossing (v2 and pre-WS4) stay crossed, keep the
     tutorial over and can take the ferry back; old 7-entry looks are filled.
Usage: py tools/saveproof.py [bin dir, default .work/bin]
Pre-v2 saves in the run directory are backed up by the host before it starts."""
import json, os, pathlib, subprocess, sys, uuid
here = pathlib.Path(__file__).resolve().parents[1]
repo = here.parents[2]
content = repo / '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json'
work = here / '.work/found/variants'
work.mkdir(parents=True, exist_ok=True)
bin_dir = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else here / '.work/bin').resolve()
sdk = 'C:/Program Files/Unity/Hub/Editor/6000.5.5f1/Editor/Data/DotNetSdk'
base = json.loads(content.read_text(encoding='utf-8'))

def variant(name, edit):
    d = json.loads(json.dumps(base))
    edit(d)
    p = work / f'{name}.json'
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding='utf-8')
    return str(p)

def dialogue(d):
    a = next(a for a in d['actions'] if a['id'] == 'hear_order')
    a['text'] += ' (edited line for the save proof)'
    next(t for t in d['targets'] if t['id'] == 'hollis')['examine'] = 'Edited examine text.'
def new_item(d):
    d['items'].append({'id': 'proof_new_item', 'name': 'Proof item', 'heal': 0, 'quest': False, 'tags': [], 'stackable': True})
def new_action(d):
    a = json.loads(json.dumps(next(a for a in d['actions'] if a['id'] == 'hear_order')))
    a.update(id='proof_new_action', once='', flags=[], quest='', minStage=0, maxStage=-1, label='Proof')
    d['actions'].insert(0, a)
    new_item(d)
def stage_gone(d):   # the player's current True Line stage is renamed away
    q = d['quests'][0]
    s = next(s for s in q['stages'] if s['id'] == 'S06_seat_post'); s['id'] = 'S06_seat_post_rewritten'
    for x in q.get('xpRewards', []):
        if x.get('afterStage') == 'S06_seat_post': x['afterStage'] = s['id']
def other_game(d):
    d['id'] = 'some_other_content'
def item_gone(d):    # a held item (the marker stem) is renamed out of the content
    def walk(o):
        if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
        if isinstance(o, list): return [walk(v) for v in o]
        return 'marker_stem_renamed' if o == 'marker_stem' else o
    d.update(walk(d))

def host(*args, content_file=None):
    env = dict(os.environ, DOTNET_ROOT=sdk, TRIAL_RUN='test', LOWMARK_ROOT=str(here))
    env.pop('LOWMARK_CONTENT', None)
    if content_file: env['LOWMARK_CONTENT'] = content_file
    r = subprocess.run([f'{sdk}/dotnet.exe', str(bin_dir / 'LowmarkHost.dll'), 'savev2', *args], cwd=here, env=env, capture_output=True, text=True, timeout=600)
    out = '\n'.join(l for l in (r.stdout + r.stderr).splitlines() if l.startswith(('PASS', 'FAIL', 'legacy', 'Backed up', 'Join failed', 'Unhandled')) or 'Exception' in l)
    return r.returncode, out

results = []
def step(title, *args, content_file=None, expect_ok=True):
    code, out = host(*args, content_file=content_file)
    ok = (code == 0) == expect_ok
    results.append((ok, title))
    print(f"--- {title}: {'PASS' if ok else 'FAIL'} (exit {code})\n{out}")

files = {n: variant(n, f) for n, f in [('dialogue', dialogue), ('new_item', new_item), ('new_action', new_action), ('stage_gone', stage_gone), ('other_game', other_game), ('item_gone', item_gone)]}
subjects = {}
def fresh(tag):
    g = uuid.uuid4().hex; subjects[tag] = g
    step(f'write v2 save ({tag})', 'write', g)
    return g

g = fresh('v1'); step('rewrite as v1', 'tov1', g); step('v1 save migrates and restores', 'read', g)
# Saves already past Maelin's crossing (one v2 with lessons, one pre-WS4 copy without), each with a 7-entry look.
g, o = uuid.uuid4().hex, uuid.uuid4().hex
step('write saves past the crossing (v2 and pre-WS4)', 'crossed', g, o)
step('saves past the crossing restore on the far bank, tutorial over, ferry back open', 'readcrossed', g, o)
g = fresh('dialogue'); step('save survives a dialogue edit', 'read', g, content_file=files['dialogue'])
g = fresh('item'); step('save survives a new item', 'read', g, content_file=files['new_item'])
g = fresh('action'); step('save survives a new action at the front (positional shift)', 'read', g, content_file=files['new_action'])
for name in ('stage_gone', 'other_game', 'item_gone'):
    g = fresh(name); step(f'incompatible content ({name}) refused cleanly', 'refuse', g, content_file=files[name])
    step(f'same save still restores under the original content ({name})', 'read', g)
def snapshot(d):
    # Copy the saves to a scratch folder first, so a host using .work/<d> (another
    # engineer's, or the Director's) never collides with the read-only restore.
    import shutil, time
    src, dst = here / '.work' / d, here / '.work' / 'saveproof-snapshot' / d
    shutil.rmtree(dst, ignore_errors=True); dst.mkdir(parents=True)
    skipped = 0
    for f in (src.rglob('*') if src.exists() else []):
        if not f.is_file(): continue
        t = dst / f.relative_to(src); t.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(5):
            try: shutil.copy2(f, t); break
            except OSError: time.sleep(0.2)
        else: skipped += 1
    if skipped: print(f'(snapshot of .work/{d}: {skipped} files locked by a running host were skipped)')
    return dst
for d in ('local', 'test'):
    snap = snapshot(d)
    step(f'real pre-v2 saves in .work/{d} (read-only, from a snapshot)', 'legacy', str(snap))
import shutil; shutil.rmtree(here / '.work' / 'saveproof-snapshot', ignore_errors=True)
print('\nSUMMARY')
for ok, t in results: print(('PASS ' if ok else 'FAIL ') + t)
sys.exit(0 if all(ok for ok, _ in results) else 1)
