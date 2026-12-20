"""Encode the two real CDP tab recordings. Input clocks are UTC milliseconds.
The long journey runs at 3x, joined at the process restart. No generated gameplay frames.
"""
import json,subprocess,sys
from pathlib import Path
from bisect import bisect_right
sys.path.insert(0,'.work/py')
from imageio_ffmpeg import get_ffmpeg_exe
root=Path(json.loads(Path('.work/journey.json').read_text(encoding='utf8'))['root'])
clips=Path('Evidence')
clips.mkdir(exist_ok=True)
def times(tag):
    a=sorted(int(p.stem[2:]) for p in root.glob(tag+'-*.jpg'))
    if not a:raise ValueError(tag)
    return a
def track(tag,t):
    return (root/f'{tag}-{t}.jpg').resolve().as_posix()
def movie(name,layers,rate):
    cmd=[get_ffmpeg_exe(),'-loglevel','error','-y']
    for j,segments in enumerate(layers):
        lines=['ffconcat version 1.0']
        for tag,start,end in segments:
            frames=times(tag)
            for i in range(int((end-start)*rate/1000)+1):
                tick=start+1000*i/rate
                lines.append("file '"+track(tag,frames[max(0,bisect_right(frames,tick)-1)])+"'")
        filename=Path(f'.work/{name}{j}.txt')
        filename.write_text('\n'.join(lines)+'\n',encoding='utf8')
        cmd+=['-f','concat','-safe','0','-r','12','-i',str(filename)]
    if len(layers)>1:cmd+=['-filter_complex','[0:v]scale=800:450[l];[1:v]scale=800:450[r];[l][r]hstack=inputs=2']
    subprocess.run(cmd+['-c:v','libx264','-preset','veryfast','-threads','4','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(clips/(name+'.mp4'))],check=True)
a,b=times('a'),times('b')
start,end=max(a[0],b[0]),min(a[-1],b[-1])
if 'duo' in sys.argv:movie('Travellers',[[('a',start,end)],[('b',start,end)]],12)
else:
    c=times('c')
    movie('TrueLine',[[('a',a[0],a[-1]),('c',c[0],c[-1])]],4)
