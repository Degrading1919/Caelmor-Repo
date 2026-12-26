# Review sheets for hair: python tools/hair_sheet.py <shots folder>
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
W = sys.argv[1]; HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = json.load(open(os.path.join(HERE, 'audit.json'))); F = lambda s, b=0: ImageFont.truetype('C:/Windows/Fonts/segoeui%s.ttf' % ('b' if b else ''), s)
V = [('front', 'Front'), ('three', 'Three-quarter'), ('left', 'Left'), ('rear', 'Back'), ('wire', 'Wireframe'), ('game', 'Game camera')]
for key, title, pick in (('male_hair', 'Male hair', lambda i: i.startswith('hair_') and i.endswith('_male')), ('female_hair', 'Female hair', lambda i: i.startswith('hair_') and i.endswith('_female')), ('facial_hair', 'Facial hair', lambda i: i.startswith('beard_'))):
    I = [i for i in D if pick(i)]; c = 250; per = 2; S = Image.new('RGB', (per * (c * 6 + 50) + 30, 110 + (len(I) + 1) // 2 * (c + 46)), (240, 239, 235)); g = ImageDraw.Draw(S); g.text((30, 18), f'{title}, first models', font=F(34), fill=(30, 32, 38))
    for p in range(per):
        for k, (_, n) in enumerate(V): g.text((40 + p * (c * 6 + 50) + k * c, 74), n, font=F(17), fill=(110, 112, 118))
    for n, i in enumerate(I):
        x, y = 30 + n % per * (c * 6 + 50), 106 + n // per * (c + 46); g.text((x, y), D[i]['name'], font=F(20, 1), fill=(30, 32, 38)); g.text((x + 260, y + 3), f"{D[i]['tris']} of {D[i]['budget']} triangles", font=F(16), fill=(110, 112, 118))
        for k, (v, _) in enumerate(V): m = Image.open(f'{W}/{i}_{v}.png').resize((c, c), 3); S.paste(m, (x + k * c, y + 32), m)
    S.save(os.path.join(HERE, 'review', key + '.jpg'), quality=86); print(key, S.size, len(I))
