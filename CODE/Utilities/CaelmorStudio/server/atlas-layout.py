"""Inspect the repository's trusted Lowmark layout modules without building the game."""
import ast
import json
import math
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
root = Path(sys.argv[1])
low = root / "CODE/Prototypes/Lowmark"
sys.path.insert(0, str(low / "layout"))
import build
import routes

def literal(source, name):
    if not source.is_file():
        return []
    match = re.search(r"export const " + name + r"\s*=\s*(\[.*?\]);", source.read_text(encoding="utf-8"), re.S)
    if not match:
        return []
    # These presentation exports are data literals. Never evaluate JS from Studio.
    text = re.sub(r"(?<=[{,])\s*(\w+)\s*:", lambda key: repr(key[1]) + ":", match[1])
    try:
        return ast.literal_eval(text)
    except (SyntaxError, ValueError):
        return []


ctx = build.Context()
locations = []
authored = {}
for name in ("brookhollow", "greyharrow", "whisperflow"):
    module = build.load(low / "locations" / name / "layout.py")
    loc = module.layout(ctx)
    authored[name] = loc["points"]
    buildings, features = [], []
    if name == "brookhollow":
        for kind, u, v, rot, hw, hd, seed, lean, turn in loc["client"]["buildings"]:
            twist = 0 if kind in module.SPECIAL else turn + ((seed * 7919) % 7 - 3) * .004
            w, d = module.SIZE[kind]
            buildings.append([kind, u, v, w / 2, d / 2, rot * math.pi / 2 - twist, seed])
        line = loc["client"]["line"]
        features.append(["high-street", "High street", "Routes", "polygon",
                         [[u, v - half] for u, v, half, _ in line] +
                         [[u, v + half] for u, v, half, _ in reversed(line)], "layout.py", None])
        features.append(["revetment", "Revetment line", "Collision", "line",
                         [[u, revet] for u, _, _, revet in line], "layout.py", None])
    if name == "greyharrow":
        for kind, u, v, angle, w, d, floors, style, seed in loc["client"]["buildings"]:
            buildings.append([kind, u, v, w / 2, d / 2, -math.radians(angle), seed])
        plan = low / "locations/greyharrow/plan.js"
        for street in literal(plan, "STREETS"):
            features.append([street["id"], street["id"].capitalize() + " street trace", "Routes",
                             "line", street["pts"], "plan.js", street["half"] * 2])
        features.append(["basin", "Dock basin", "Hydrology", "polygon", literal(plan, "BASIN"), "plan.js", None])
    if name == "whisperflow":
        source = root / "CODE/Prototypes/Whisperflow/land.js"
        buildings = [[kind, u, v, hw, hd, 0, kind] for kind, u, v, hw, hd in literal(source, "lots")]
        for i, line in enumerate(literal(source, "roads")):
            features.append([str(i), "Landing road trace " + str(i + 1), "Routes", "line", line, "land.js", None])
    loc["atlasFeatures"] = features
    loc["atlasBuildings"] = buildings
    locations.append(build.convert(loc))

network = routes.network(ctx, {loc["id"]: loc for loc in locations})
print(json.dumps(dict(locations=locations, authored=authored, routes=network["routes"], rivers=network["rivers"],
                      frame=dict(K=build.K, datum=build.DATUM, origin=build.local(0, 0), extent=build.MAP)),
                 separators=(",", ":")))
