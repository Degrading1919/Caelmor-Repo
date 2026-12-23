"""Schema check run by tools/build.ps1: the production quest content the host
loads must validate against the approved GameplayContent schema before any
build. The host's in-memory placement overlay is prototype layout, not content."""
import json, sys, pathlib
import jsonschema
root = pathlib.Path(__file__).resolve().parents[4]
schema = json.loads((root / 'DESIGNS/Templates & Schemas/GameplayContent.schema.json').read_text(encoding='utf-8'))
data = json.loads((root / '04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json').read_text(encoding='utf-8'))
errors = sorted(jsonschema.Draft202012Validator(schema).iter_errors(data), key=lambda e: list(e.path))
for e in errors[:20]: print('schema:', '/'.join(map(str, e.path)), e.message[:160])
print(f'LowmarkGameplay.json against GameplayContent.schema.json: {len(errors)} errors')
sys.exit(1 if errors else 0)
