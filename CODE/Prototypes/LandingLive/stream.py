"""Pack the actual 8 m composite in overlapping sector tiles, no artificial detail."""
from pathlib import Path
import numpy as np
a=np.load('../../../MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy')
assert a.shape==(385,433) and np.isfinite(a).all()
tiles=Path('.work/tiles')
tiles.mkdir(exist_ok=True,parents=True)
for y in range(8):
    for x in range(9):
        a[48*y:48*y+49,48*x:48*x+49].astype('<f4').tofile(tiles/f'{x}-{y}.bin')
