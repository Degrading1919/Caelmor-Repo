from pathlib import Path
import numpy as np
a=np.load('../../../MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy')
assert a.shape==(385,433)
a[8:66,262:329].astype('<f4').tofile('bend.bin')
