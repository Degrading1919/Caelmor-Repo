"""Contact sheet from the Three.js check. py game_sheet.py <out.jpg> <title> <check folder of the whole row> <names, comma separated> <close folder=names>..."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, title, whole, names = sys.argv[1:5]; ft = lambda s, b=1: ImageFont.truetype('C:/Windows/Fonts/' + ('segoeuib.ttf' if b else 'segoeui.ttf'), s); W = 2400; tiles = []
def strip(fp, box): a = Image.open(fp).convert('RGB').crop(box); return a.resize((W, round(a.height * W / a.width)), Image.LANCZOS)
def span(n): gap = min(.62, 6 / n); return gap
for q in sys.argv[5:]:
    d, nm = q.split('='); tiles.append((None, strip(d + '/row_close.png', (0, 90, 1920, 990)), nm.split(',')))
play = (530, 440, 1390, 630)
for cap, f in (('Play distance, grass', 'row_play'), ('Play distance, road', 'row_play_road'), ('Play distance, Brookhollow storm light', 'row_play_storm')): tiles.append((cap, strip(f'{whole}/{f}.png', play), None))
H = 100 + sum(i.height + 46 for _, i, _ in tiles); S = Image.new('RGB', (W, H), '#fff'); d = ImageDraw.Draw(S); d.text((24, 22), title, font=ft(42), fill='#2b3140'); y = 100
for cap, i, nm in tiles:
    if nm:
        for k, n in enumerate(nm): d.text((W * (.5 + (k - (len(nm) - 1) / 2) / len(nm) * .94), y + 6), n, font=ft(26), fill='#2b3140', anchor='ma')
    else: d.text((24, y + 6), cap, font=ft(26), fill='#2b3140')
    S.paste(i, (0, y + 46)); y += i.height + 46
S.save(out, quality=88, optimize=True); print(out, S.size)
