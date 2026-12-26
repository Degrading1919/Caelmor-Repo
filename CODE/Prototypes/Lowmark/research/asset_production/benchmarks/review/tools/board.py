# Board: rows of equal-height pictures.  py -3 board.py out.jpg height "a.jpg,b.jpg" "c.jpg,d.jpg"
import sys
from PIL import Image
o, H = sys.argv[1], int(sys.argv[2]); rows = []
for r in sys.argv[3:]:
    im = [Image.open(f).convert('RGB') for f in r.split(',')]; im = [i.resize((max(1, i.width * H // i.height), H), Image.LANCZOS) for i in im]
    c = Image.new('RGB', (sum(i.width for i in im), H)); x = 0
    for i in im: c.paste(i, (x, 0)); x += i.width
    rows.append(c)
b = Image.new('RGB', (max(r.width for r in rows), H * len(rows)), (30, 30, 34)); y = 0
for r in rows: b.paste(r, (0, y)); y += H
b.save(o, quality=86); print(b.size)
