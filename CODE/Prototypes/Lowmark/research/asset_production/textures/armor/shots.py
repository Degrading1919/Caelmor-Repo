"""Pictures of painted pieces: py shots.py <out.png> <pieces,comma> <views,comma> <climate:mode,...> [size] [close: x,y,z,dist]      run from the textures folder; needs node"""
import sys, json, subprocess, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import steel
from PIL import Image
out, pcs, vs, ms = sys.argv[1:5]; S = int(sys.argv[5]) if len(sys.argv) > 5 else 0; cl = [float(x) for x in sys.argv[6].split(',')] if len(sys.argv) > 6 else [0, .6, 0, 3.4]; T = {'front': 0, 'three': .7, 'side': 1.5708, 'rear3': 2.4, 'back': 3.1416, 'sideR': -1.5708, 'threeR': -.7}; R = '../../../'; J = []; vs = vs.split(','); ms = ms.split(','); t = os.path.basename(out)[:-4]
for m in ms:
    c, mode = m.split(':')
    for v in vs: J.append(dict(name=f'{t}_{c}{mode}_{v}', climate=c, cam=[cl[0], cl[1] + .10 * cl[3], cl[3], cl[0], cl[1], 0, 21], list=[dict(id=p, x=0, y=(1.568 if 'female' in p else 1.612) if 'head' in p else 0, turn=T[v], size=S or steel.SIZE[p.split('_')[1]], mode=mode) for p in pcs.split(',')]))
json.dump(J, open(R + f'.work/tex/smp/{t}.json', 'w')); r = subprocess.run(['node', 'research/asset_production/textures/samples/view.mjs', '.work/tex/smp/v', f'.work/tex/smp/{t}.json'], cwd=R, capture_output=True, text=True); print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if '404' not in l))
w, h = 640, 860; O = Image.new('RGB', (w * len(vs), h * len(ms)))
for k, j in enumerate(J): O.paste(Image.open(R + f'.work/tex/smp/v/{j["name"]}.png').convert('RGB').crop((558, 0, 1362, 1080)).resize((w, h), 1), (k % len(vs) * w, k // len(vs) * h))
O.save(out)
