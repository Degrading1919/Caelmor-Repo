import time,sys
from pathlib import Path
start=time.perf_counter()
sys.path.insert(0,str(Path.cwd()))
from finish import *
pot='--pot' in sys.argv
for entry in json.loads((tmp/('pot.json' if pot else 'yard.json')).read_text()):
    add(*entry)
objects=assemble()
print('AUTHOR B',time.perf_counter()-start,len(objects),sum(len(o.data.polygons) for o in objects))
save_source(root/'B'/('Kettle_B.blend' if pot else 'Crew_B.blend'))
