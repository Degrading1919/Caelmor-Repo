"""Box-reduce painted maps to 1024, 512 and 256 px on the long side. py reduce.py <work folder> <asset id> <variants>"""
import sys
from PIL import Image
W, id, vs = sys.argv[1:4]
for v in vs.split(','):
    a = Image.open(f'{W}/{id}_{v}.png')
    for s in (1024, 512, 256): k = max(a.size) // s; a.resize((a.width // k, a.height // k), Image.BOX).save(f'{W}/{id}_{v}_{s}.png')
