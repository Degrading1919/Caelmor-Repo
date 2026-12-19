"""Run from the study directory. All derived assets stay in .work."""
from pathlib import Path
import numpy as np
p=Path('.work')
p.mkdir(exist_ok=True)
f=Path('../../../DESIGNS/Networking & Persistence/ResourceNodeRuntimeSystem.cs')
src=f.read_text(encoding='utf-8-sig')
assert src.count('using UnityEngine;')==1
(p/f.name).write_text(src.replace('using UnityEngine;', 'using Vector3 = System.Numerics.Vector3;'),encoding='utf8')
a=np.load('../../../MEDIA/Maps/Lowmark_Terrain/Local_Refinement/composite_regional_height.npy')
assert a.shape==(385,433)
# Southwest origin (1920,0), including both far edges of F01 and G01.
a[:49,240:337].astype('<f4').tofile(p/'terrain.bin')
