"""Build disposable host bindings without editing the game or art study."""
from pathlib import Path
work=Path('.work')
work.mkdir(exist_ok=True)
path=Path('../../../DESIGNS/Networking & Persistence/ResourceNodeRuntimeSystem.cs')
src=path.read_text(encoding='utf-8-sig')
assert src.count('using UnityEngine;')==1
(work/path.name).write_text(src.replace('using UnityEngine;', 'using Vector3 = System.Numerics.Vector3;'),encoding='utf8')

src=Path('../Whisperflow/world.js').read_text(encoding='utf-8-sig')
def splice(start,end,value):
    global src
    assert src.count(start)==1 and src.count(end)==1
    a,b=src.index(start),src.index(end)
    assert b>a
    src=src[:a]+value+src[b:]
splice('function legal(', 'function visit(', """
import { connect } from './client.js';
player.position.set(-3.7,seat(-3.7,-2),-2);
const live=connect({scene,player,seat,make,district,cam,follow:()=>{plate=null;inspecting=false;$('info').hidden=true}});
function go(x,z){live.send('move','',x,z)}
""")
splice('player.position.set(x,seat(x,z),z);','yaw=a;zoom=d;', 'go(x,z);')
splice(' if(route.length)', 'ticks.forEach(fn=>', ''' live.animate(t,dt,dx,dz);
 ''')
src=src.replace('Explore jumps','Explore routes').replace('visit(0);overview();','').replace('go,legal,poi','go,live,poi')
src=src.replace('cam.updateMatrixWorld();','cam.updateMatrixWorld();live.labels();')
src="import {divide} from './cells.js';\n"+src.replace('let player=make',"""if(q.has('cells'))window.cells=divide(plants);
let player=make""")
src=src.replace("p.z,zoom,yaw,pitch,58","p.z,zoom,yaw,live.combat?max(53,pitch):pitch,58")
(work/'world.js').write_text(src,encoding='utf8')
