"""Before and after contact sheet for several items. py set_sheet.py <render folder> <out.jpg> <title> <subtitle> <row height> <id=Name,...> [more rows...]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
R, out, title, sub, h = *sys.argv[1:5], int(sys.argv[5]); ft = lambda s, b=0: ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib.ttf' if b else 'segoeui.ttf'), s); rows = []
for spec in sys.argv[6:]:
    cells = []
    for q in spec.split(','):
        id, name = q.split('='); ims = []
        for v, w, cap in (('O', 'side', 'Concept'), ('M', 'side', 'Before'), ('B', 'side', 'Painted'), ('B', 'three', ''), ('B', 'rear', '')):
            fp = f'{R}/{id}_{v}_{w}_unlit.png'
            if os.path.exists(fp): ims.append((cap, Image.open(fp).convert('RGBA')))
        ref = next(i for c, i in ims if c == 'Painted').height; ims = [(c, i.resize((max(1, round(i.width * ref / i.height)), ref), Image.LANCZOS) if c == 'Concept' and i.height != ref else i) for c, i in ims]; k = h / max(i.height for _, i in ims); cells.append((name, [(c, i.resize((max(1, round(i.width * k)), max(1, round(i.height * k))), Image.LANCZOS)) for c, i in ims]))
    rows.append(cells)
gap, big = 34, 90; width = lambda cells: sum(sum(max(i.width, 96) + gap for _, i in ims) + big for _, ims in cells); W = max(width(c) for c in rows) + 40; S = Image.new('RGB', (W, 130 + len(rows) * (h + 110)), '#fff'); d = ImageDraw.Draw(S); d.text((40, 20), title, font=ft(42, 1), fill='#2b3140'); d.text((40, 76), sub, font=ft(23), fill='#6d7480'); y = 140
for cells in rows:
    x = 40
    for name, ims in cells:
        d.text((x, y), name, font=ft(26, 1), fill='#2b3140')
        for c, i in ims: w = max(i.width, 96); d.text((x + w / 2, y + 40), c, font=ft(19), fill='#6d7480', anchor='ma'); S.paste(i, (x + (w - i.width) // 2, y + 74 + (h - i.height) // 2), i); x += w + gap
        x += big
    y += h + 110
S.save(out, quality=90, optimize=True); print(out, S.size)
