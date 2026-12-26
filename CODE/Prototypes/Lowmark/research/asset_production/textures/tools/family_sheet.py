"""One labelled strip per check folder. py family_sheet.py <out.jpg> <title> <view> <y0> <y1> <folder=Label>..."""
import sys
from PIL import Image, ImageDraw, ImageFont
out, title, view, y0, y1 = *sys.argv[1:4], int(sys.argv[4]), int(sys.argv[5]); ft = lambda s: ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf', s); R = [q.split('=') for q in sys.argv[6:]]; h = y1 - y0
S = Image.new('RGB', (1920, 80 + len(R) * (h + 6)), '#fff'); d = ImageDraw.Draw(S); d.text((20, 16), title, font=ft(36), fill='#2b3140')
for k, (f, n) in enumerate(R): y = 80 + k * (h + 6); S.paste(Image.open(f'{f}/{view}.png').convert('RGB').crop((0, y0, 1920, y1)), (0, y)); d.text((20, y + 12), n, font=ft(30), fill='#2b3140')
S.save(out, quality=86, optimize=True); print(out, S.size)
