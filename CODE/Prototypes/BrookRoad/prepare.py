"""Specialise the reviewed host and renderer without editing either baseline."""
from pathlib import Path
import district
district.write()
lab=Path('../LandingLive')
work=Path('.work')
art=Path('../Whisperflow')
def read(p):return p.read_text(encoding='utf-8-sig')
def save(name,s):(work/name).write_text(s,encoding='utf8')
def bind(src,pairs):
    for old,new in pairs:
        if src.count(old)!=1:raise ValueError(old)
        src=src.replace(old,new)
    return src
exec(compile(read(lab/'prepare.py'),str(lab/'prepare.py'),'exec'),{})
save('Resident.cs',bind(read(lab/'Resident.cs'),[
    ('static Landing(){','''static Landing(){
        foreach(var (id,place) in Plan.Points)Map.Add(id,place);'''),
    ('Data.Validate();\n        Layout=', '''foreach(var r in Data.respawnRegions)if(r.target=="fk_shelter")(r.x,r.z)=Plan.World(0,1);
        Data.Validate();
        Layout='''),
    ('if(Visible(approach)){','if(gap<=reach+remaining+.001f&&Visible(approach)){'),
    ('var stage=g.Stage(0);','''int page=g.Has("quest_done")&&Plan.UV(X,Z).u> -95?2:0;
        var stage=g.Stage(page);'''),
    ('D.quests[0].stages.ElementAtOrDefault(stage)?.objective??"The True Line complete"','D.quests[page].stages.ElementAtOrDefault(stage)?.objective??(D.quests[page].name+" complete")'),
    ('return new{stage,objective,menu','return new{title=D.quests[page].name,trueLine=g.Stage(0),kitchen=g.Stage(2),lit=g.Has("FK_fire_lit"),stage,objective,menu'),
    ('if(Dist(t.x,t.z)>24||!Game.TargetVisible(Landing.Index(t.id)))continue;', '''var pos=Game.CurrentTargetPosition(Landing.Index(t.id));
            if(Dist(pos.X,pos.Z)>24||!Game.TargetVisible(Landing.Index(t.id)))continue;'''),
    ('t.kind,t.x,t.z,hp','t.kind,x=pos.X,z=pos.Z,hp'),
    ('var a=D.actions[i];var t=D.targets[Landing.Index(a.target)];','''var a=D.actions[i];var t=D.targets[Landing.Index(a.target)];
            if((t.id.StartsWith("fk_"))!=(page==2))continue;''')
]))
save('Trial.cs',bind(read(lab/'Trial.cs'),[
    ('Math.Abs(x)<=100&&Math.Abs(z)<=100','Math.Abs(x)<=400&&Math.Abs(z)<=450'),
    ('world.Step();','''world.Step();
        Nav.Stream(all.Select(l=>(l.P.X,l.P.Z)));'''),
    ('new{tick=host.Tick','new{collision=Nav.Resident,loads=Nav.Loads,drops=Nav.Drops,tick=host.Tick'),
    ('4197','4207'),('4196','4206'),('Cookies["landing"]','Cookies["brookroad"]'),('Cookies.Append("landing"','Cookies.Append("brookroad"'),
    ('assets["/cells.js"]="cells.js";','''foreach(var name in new[]{"plan.js","client.js","vale.bin","world.js","land.js","grove.js"})assets["/"+name]=".work/"+name;
        foreach(var name in new[]{"vale.js","buildings.js","quay.js","cells.js","verge.js"})assets["/"+name]=name=="cells.js"?"../LandingLive/cells.js":name;
        '''),
    ('assets["/client.js"]="client.js";',''),
    ('if(args.Length>0){Proof(args);return;}','''if(args.Length>0){Proof(args);return;}''')
]))
save('Proof.cs',bind(read(lab/'Proof.cs'),[
    ('var id=Guid.NewGuid();','''var id=Guid.NewGuid();
        bool seed=args[0]=="seed"&&root.EndsWith("test")&&args.Length==2;
        if(seed){
            id=Guid.ParseExact(args[1],"N");
            if(File.Exists(Path.Combine(root,id.ToString("N")+".save")))throw new InvalidOperationException("test subject exists");
        }'''),
    ('int n=0;','''if(!seed)quest+=" @fk_shelter FK_start FK_lift1 FK_deposit1 FK_lift2 FK_deposit2 FK_light_fire FK_prepare FK_resolve FK_recover1 FK_prepare FK_resolve FK_recover2 FK_cook_batch FK_feed1 FK_feed2 FK_feed3 FK_feed4 FK_crew FK_tune FK_finish_crew";
        int n=0;'''),
    ('{p.Game.Stage(0)}','{p.Game.Stage(0)}/{p.Game.Stage(2)}'),
    ('p.Game.Quantity("payment")!=8','p.Game.Quantity("payment")<8'),
    ('all[0].P.Game.Quantity("payment")!=8','all[0].P.Game.Quantity("payment")<8'),
    ('throw new Exception("restore failed");','''throw new Exception("restore failed");
        if(!seed&&all[0].P.Game.CoarseState(2).ToString()!="Completed")throw new Exception("kitchen incomplete");
        Console.WriteLine($"Restored {all[0].P.Game.CoarseState(0)} / {all[0].P.Game.CoarseState(2)}");''')
]))
save('client.js',bind(read(lab/'client.js'),[
 ("'The True Line  ·  '+j.stage","j.title+'  ·  '+j.stage"),
 ("a.id.endsWith('_camp')","a.id.startsWith('fk_')||a.id.endsWith('_camp')"),
 ("if(enemy||a.kind==='npc'","if(enemy||a.kind==='flock'||a.kind==='npc'"),
 ("const o=enemy?creature(a.id):make","const o=enemy?creature(a.id):a.kind==='flock'?creature('goose'):make"),
 ("actors.get(a.id).visible=true","actors.get(a.id).visible=true;actors.get(a.id).position.set(a.x,seat(a.x,a.z),a.z)"),
 ("if(!packet)return;","if(!packet)return;")
]))
# Preserve the near bank. Reshape the outer shore only where the road leaves the art panel.
save('land.js',bind(read(art/'land.js'),[
 ('return val;', '''if(z>24 && z<=32 && Math.abs(x-4)<4){
  val+=(.44+.045*(z-24)-val)*(1-smooth(1.6,4,abs(x-4)))*smooth(24,27,z)
 }
 return val;'''),
 ('p.setX(i,x);p.setZ(i,z);','z=Math.min(z,32);p.setX(i,x);p.setZ(i,z);')
]))
save('grove.js',bind(read(art/'grove.js'),[
 ('tree(x,z,R(6,15),0)','''tree(x,z,R(6,15),0)'''),
 ('let base=H(x,z)-.12', '''let base=H(x,z)-.12-(z>31||z>22&&abs(x-4)<6?80:0)'''),
 ('let y=H(x,z)-.047;', 'let y=H(x,z)-.047-(z>32?80:0);')
]))
def world():
    src=read(work/'world.js')
    src=bind(src,[
    ("import {divide}", "import {trail,ground,project} from './vale.js';\nimport {divide}"),
    ("powerPreference:'high-performance'", "powerPreference:q.has('eco')?'low-power':'high-performance'"),
    ('let player=make', '''const panel=new T.Group();for(const o of [...scene.children])if(![sun,hemi,sun.target].includes(o))panel.add(o);
scene.add(panel);
let player=make'''),
    ('function seat(x,z){','''function seat(x,z){
 if(z>32)return ground(x,z);
 if(z>=6&&z<=27&&Math.abs(x-4)<1.45)return .54;'''),
    ('function go(x,z){','''const road=trail({scene,cam,player,seat,panel,live,sun,plants,floor,go,setView:(a,d,t)=>{yaw=a;zoom=d;pitch=t;plate=null}});
function go(x,z){'''),
    ('let point=ray.intersectObject(floor)[0]?.point;', 'let point=ray.intersectObjects(road.floors,false)[0]?.point;'),
    ('function overview(){','''function overview(){
 if(player.position.z>48){plate=[player.position.x,player.position.y+1,player.position.z,32,-.74,46,53];return}'''),
    ('function info(help){','''function info(help){
 if(!help&&player.position.z>32){road.inspect();return}'''),
    ('live.animate(t,dt,dx,dz);','live.animate(t,dt,dx,dz);road.update(t,dt);'),
    ('cam.fov=l;', 'road.clearLens(focus,!!plate);cam.fov=l;'),
    ('sun.position.set(-37,49,22);sun.target.position.set(0,0,-8);','''const sx=p.z<22?0:Math.round(p.x/8)*8,sz=p.z<22?-8:Math.round(p.z/8)*8;
 sun.position.set(sx-37,49,sz+30);sun.target.position.set(sx,0,sz);'''),
    ('reflect(r,cam,t,still%2===0);','if(panel.visible)reflect(r,cam,t,still%2===0);'),
    ('window.lab={r,','window.lab={road,r,'),
    ("$('place').textContent=poi[i][0]","$('place').textContent=poi[i][0]")
    ])
    save('world.js',src)
world()
