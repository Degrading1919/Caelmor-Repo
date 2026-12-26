# EXPERIMENT: contact sheets from lab_test.py shots.  py -3 sheet.py <dir> <out prefix> name=label,...
import sys, ast, re, os
from PIL import Image, ImageDraw, ImageFont
d, out, who = sys.argv[1], sys.argv[2], [x.split('=') for x in sys.argv[3].split(',')]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lab_test.py')).read()
P = re.findall(r"\('([^']+)', (?:'\w+'|\w+), ", src.split('POSES = [')[1].split('\n\n')[0]); C = [x for x in re.findall(r", '([^']+)'\)", src.split('CLOSE = [')[1].split("if __name__")[0])]
F = ImageFont.truetype('arial.ttf', 22)
def sheet(kind, labs, idx, path, w, h):
    im = Image.new('RGB', (150 + w * len(idx), 40 + h * len(who)), (24, 24, 27)); g = ImageDraw.Draw(im)
    for r, (n, l) in enumerate(who):
        g.multiline_text((10, 40 + h * r + h // 2 - 30), l.replace('_', '\n'), font=F, fill=(235, 230, 220))
        for c, i in enumerate(idx):
            im.paste(Image.open(f'{d}/{n}_{kind}{i:02d}.png').convert('RGB').resize((w, h), Image.LANCZOS), (150 + w * c, 40 + h * r))
            if not r: g.text((156 + w * c, 8), labs[i], font=F, fill=(235, 230, 220))
    im.save(path); print(path, im.size)
n = len(P); sheet('p', P, range(0, 8), out + '_poses1.png', 323, 450); sheet('p', P, range(8, n), out + '_poses2.png', 323, 450)
sheet('c', C, range(0, 5), out + '_close1.png', 420, 420); sheet('c', C, range(5, len(C)), out + '_close2.png', 420, 420)
