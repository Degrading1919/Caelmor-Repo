"""Assemble a deployable bundle in .work/deploy: the published host, the client
files it serves and the production quest data, at the same relative paths the
host resolves in the repository. Usage: py tools/stage.py [publish dir]"""
import shutil, sys
from pathlib import Path

LOW = Path(__file__).resolve().parents[1]
REPO = LOW.parents[2]
OUT = LOW / '.work' / 'deploy'
pub = Path(sys.argv[1]) if len(sys.argv) > 1 else LOW / '.work' / 'publish' / 'linux'
if OUT.exists():
    shutil.rmtree(OUT)
dst = OUT / 'CODE' / 'Prototypes' / 'Lowmark'


def put(src, rel):
    target = OUT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, target)


core_modules = sorted((LOW / 'core').rglob('*.js'))
for p in [LOW / 'index.html', *LOW.glob('layout/*.py'), *core_modules, *LOW.glob('kit/*.js'), *LOW.glob('kit/chars/*.glb'), *LOW.glob('kit/chars/clips/*'), *LOW.glob('kit/items/*.glb'),
          *LOW.glob('locations/*/*.js'), *LOW.glob('locations/*/*.py'), LOW / '.work/world.json', LOW / '.work/world.bin']:
    put(p, p.relative_to(REPO))
for sub in ['build/three.module.js', 'build/three.core.js']:
    put(LOW / 'node_modules/three' / sub, (LOW / 'node_modules/three' / sub).relative_to(REPO))
WF = LOW.parent / 'Whisperflow'
# Only the Three.js addons the client imports (and what they import in turn).
import re
todo = {m for f in [*core_modules, *LOW.glob('kit/*.js'), *LOW.glob('locations/*/*.js'), *WF.glob('*.js')]
        for m in re.findall(r"three/addons/([\w/.]+\.js)", f.read_text(encoding='utf-8'))}
done = set()
while todo:
    rel = todo.pop(); done.add(rel)
    src = LOW / 'node_modules/three/examples/jsm' / rel
    put(src, src.relative_to(REPO))
    for m in re.findall(r"from '(\.[^']+)'", src.read_text(encoding='utf-8')):
        nxt = (Path(rel).parent / m).as_posix()
        nxt = str(Path(nxt)).replace('\\', '/')
        if nxt not in done and not nxt.startswith('..'):
            todo.add(nxt)
for p in [*WF.glob('*.js'), WF / 'bend.bin']:
    put(p, p.relative_to(REPO))
# Navigation masks named by layouts (the Landing's authored walk mask).
import json
for loc in json.loads((LOW / '.work/world.json').read_text(encoding='utf-8'))['locations']:
    m = loc.get('nav', {}).get('file')
    if m:
        src = (LOW / m).resolve()
        put(src, src.relative_to(REPO))
q = REPO / '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json'
put(q, q.relative_to(REPO))
for p in pub.iterdir():
    if p.suffix != '.pdb':
        put(p, (dst / 'bin' / p.name).relative_to(OUT))
for p in (LOW / 'deploy').iterdir():
    put(p, p.name)
size = sum(f.stat().st_size for f in OUT.rglob('*') if f.is_file())
count = sum(1 for f in OUT.rglob('*') if f.is_file())
print(f'Staged {count} files, {size / 1048576:.1f} MB at {OUT}')
