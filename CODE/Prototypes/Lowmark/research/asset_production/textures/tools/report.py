"""Time per item, memory per family and a shared-atlas test. py report.py <work folder> [atlas out.png family]"""
import sys, os, re, json, glob, ast
from collections import defaultdict
from PIL import Image
W = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); M = HERE + '/../maps/'; G = HERE + '/../glb/'
METALS = 'copper iron steel cinderbrand stillsilver skirl mirewrought ashsteel hollowglass deepwrought dawnmetal'.split(); fam = lambda i: 'iron armor' if i.endswith('male') else i.split('_')[0] if i.split('_')[0] in METALS else 'tools' if i.endswith('_tool') else 'bows and staves'
T = {}; R = defaultdict(list)
for g in sorted(glob.glob(G + '*.glb')):
    i = os.path.basename(g)[:-4]; L = f'{W}/{i}.log'; P = f'{W}/{i}.p.log'; prep = paint = 0; ov = 0
    if os.path.exists(L):
        m = re.search(r'^PREP (\{.*\})', open(L, errors='ignore').read(), re.M)
        if m: d = ast.literal_eval(m[1]); prep = d['t_uv'] + d['t_raster'] + d['t_ao']; ov = d['overlap_texels']
    if os.path.exists(P):
        m = re.findall(r"^\S+ (\{.*\})", open(P, errors='ignore').read(), re.M)
        if m: d = ast.literal_eval(m[-1]); paint = d['B'] + d['load']
    w, h = Image.open(f'{M}{i}_basecolor_512.png').size; R[fam(i)].append((i, prep, paint, w * h * 4 * 4 / 3 / 1e6, os.path.getsize(g) / 1e3, ov))
print('| Family | Items | Prepare, seconds each | Paint, seconds each | Graphics memory, MB | GLB files, MB |\n|---|---|---|---|---|---|')
A = []
for f, r in R.items():
    A += r; med = lambda k: sorted(x[k] for x in r)[len(r) // 2]
    print(f'| {f[0].upper() + f[1:]} | {len(r)} | {med(1):.0f} ({min(x[1] for x in r):.0f} to {max(x[1] for x in r):.0f}) | {med(2):.0f} ({min(x[2] for x in r):.0f} to {max(x[2] for x in r):.0f}) | {sum(x[3] for x in r):.1f} | {sum(x[4] for x in r) / 1e3:.1f} |')
print(f'| **All** | {len(A)} | | | {sum(x[3] for x in A):.1f} | {sum(x[4] for x in A) / 1e3:.1f} |'); print('overlaps', [(x[0], x[5]) for x in A if x[5]])
if len(sys.argv) > 3:      # shelf packing of whole sheets: shows what one texture per family would cost
    out, f = sys.argv[2:4]; I = [(x[0], Image.open(f'{M}{x[0]}_basecolor_512.png').convert('RGB')) for x in R[f]]; I.sort(key=lambda t: -t[1].width); S = 2048
    im = Image.new('RGB', (S, S)); x = y = 0; place = {}
    for i, a in I:
        if x + a.width > S: x = 0; y += 512
        im.paste(a, (x, y)); place[i] = [x / S, y / S, a.width / S, a.height / S]; x += a.width
    used = y + 512; H = 2 ** (used - 1).bit_length(); im = im.crop((0, 0, S, H)); im.save(out, optimize=True); json.dump(place, open(out[:-4] + '.json', 'w'), indent=0); px = sum(a.width * a.height for _, a in I); print('ATLAS', f, len(I), 'items', im.size, f'{S * H * 16 / 3 / 1e6:.1f} MB against {px * 16 / 3 / 1e6:.1f} MB separate, filled {px / S / H:.0%}, png {os.path.getsize(out) / 1e6:.1f} MB')
