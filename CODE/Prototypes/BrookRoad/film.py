"""Encode the Playwright tab recordings in .work/film to MP4 evidence.
Frames are the browser's own screencast of the live page; nothing is generated."""
import subprocess, sys
from pathlib import Path
sys.path.insert(0, '.work/py')
from imageio_ffmpeg import get_ffmpeg_exe
out = Path('Evidence'); out.mkdir(exist_ok=True)
for name, title in [('journey', 'Landing_to_Brookhollow'), ('kitchen', 'Flood_Kitchen_opening')]:
    src = Path('.work/film') / (name + '.webm')
    if not src.exists():
        continue
    subprocess.run([get_ffmpeg_exe(), '-loglevel', 'error', '-y', '-i', str(src), '-c:v', 'libx264', '-preset', 'veryfast',
                    '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out / (title + '.mp4'))], check=True)
    print('encoded', title)
