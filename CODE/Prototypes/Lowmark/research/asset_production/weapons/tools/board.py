# Clay or colour board of one family from the pictures clay.py leaves: py tools/board.py dir out.jpg id,id,... [views]
import sys, os
from PIL import Image, ImageDraw
d, out, ids = sys.argv[1:4]; V = (sys.argv[4] if len(sys.argv) > 4 else 'front,three,side').split(','); H = 560; rows = []
for i in ids.split(','):
    im = [Image.open(os.path.join(d, f'{i}_{v}.png')).convert('RGB') for v in V]; im = [x.resize((round(x.width * H / x.height), H)) for x in im]; t = Image.new('RGB', (sum(x.width for x in im), H)); X = 0
    for x in im: t.paste(x, (X, 0)); X += x.width
    ImageDraw.Draw(t).text((6, 4), i, fill='white'); rows.append(t)
W = 2000; L = [[]]
for t in rows:
    if sum(x.width for x in L[-1]) + t.width > W and L[-1]: L.append([])
    L[-1].append(t)
S = Image.new('RGB', (max(sum(x.width for x in l) for l in L), H * len(L)))
for j, l in enumerate(L):
    X = 0
    for x in l: S.paste(x, (X, j * H)); X += x.width
S.save(out, quality=90)
