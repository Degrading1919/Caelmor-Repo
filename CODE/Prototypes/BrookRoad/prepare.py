"""Specialise the reviewed LandingLive host and Whisperflow renderer for the
connected Brookhollow trial without editing either baseline. Every binding must
match exactly once, so a changed baseline fails loudly instead of drifting."""
from pathlib import Path
import district
district.write()
lab = Path('../LandingLive')
work = Path('.work')
art = Path('../Whisperflow')


def read(p):
    return p.read_text(encoding='utf-8-sig')


def save(name, s):
    (work / name).write_text(s, encoding='utf8')


def bind(src, pairs):
    for old, new in pairs:
        if src.count(old) != 1:
            raise ValueError(old)
        src = src.replace(old, new)
    return src


# LandingLive's own preparation writes .work/world.js and the Unity-free
# ResourceNodeRuntimeSystem copy relative to this directory.
exec(compile(read(lab / 'prepare.py'), str(lab / 'prepare.py'), 'exec'), {})

save('Resident.cs', bind(read(lab / 'Resident.cs'), [
    ('static Landing(){', '''static Landing(){
        foreach(var (id,place) in Plan.Points)Map.Add(id,place);'''),
    ('Data.Validate();\n        Layout=', '''foreach(var r in Data.respawnRegions)if(r.target=="fk_shelter")(r.x,r.z)=Plan.World(0,1);
        Data.Validate();
        Layout='''),
    # Walk, rather than sprint, when approaching a flock action. PlayableHost
    # reports rushing only while sprinting; the trial previously always sprinted.
    ('float remaining=.55f;', '''bool careful=pending is {} q&&q.Kind==GameplayRequestKind.Action&&!string.IsNullOrEmpty(D.actions[q.Index].flock);
        float stride=careful?.3f:.55f,remaining=stride;'''),
    ('if(Visible(approach)){', 'if(gap<=reach+remaining+.001f&&Visible(approach)){'),
    ('Game.PrepareTick(tick,X,Z,requests,Visible,remaining<.55f);', 'Game.PrepareTick(tick,X,Z,requests,Visible,!careful&&remaining<stride);'),
    # Maelin's crossing opens with The True Line's completion flag.
    ('''        if(type==1){
            path=Nav.Path(X,Z,a/1000f,b/1000f);
            if(!Moving)Notice="Blocked · choose open ground";
            return;
        }''', '''        if(type==1){
            path=Nav.Path(X,Z,a/1000f,b/1000f);
            if(Shut(path)){path.Clear();Notice="The crossing is shut until the true post reads clear";return;}
            if(!Moving)Notice="Blocked · choose open ground";
            return;
        }'''),
    ('''        path=Nav.Path(X,Z,point.X,point.Z);
    }''', '''        path=Nav.Path(X,Z,point.X,point.Z);
        if(Shut(path)){path.Clear();pending=null;approach=-1;Notice="The crossing is shut until the true post reads clear";}
    }
    bool Shut(Queue<(float x,float z)> route){
        if(Game.Has("quest_done"))return false;
        float x=X,z=Z;
        foreach(var (a,b) in route){
            int n=1+(int)(MathF.Max(MathF.Abs(a-x),MathF.Abs(b-z))*2);
            for(int i=0;i<=n;i++)if(Nav.Ferry(x+(a-x)*i/n,z+(b-z)*i/n))return true;
            (x,z)=(a,b);
        }
        return false;
    }'''),
    ('var stage=g.Stage(0);', '''int page=g.Has("quest_done")&&Plan.UV(X,Z).u> -150&&Z>40?2:0;
        var stage=g.Stage(page);'''),
    ('D.quests[0].stages.ElementAtOrDefault(stage)?.objective??"The True Line complete"', 'D.quests[page].stages.ElementAtOrDefault(stage)?.objective??(D.quests[page].name+" complete")'),
    ('return new{stage,objective,menu', 'return new{title=D.quests[page].name,trueLine=g.Stage(0),kitchen=g.Stage(2),lit=g.Has("FK_fire_lit"),stage,objective,menu'),
    ('if(Dist(t.x,t.z)>24||!Game.TargetVisible(Landing.Index(t.id)))continue;', '''var pos=Game.CurrentTargetPosition(Landing.Index(t.id));
            if(Dist(pos.X,pos.Z)>24||!Game.TargetVisible(Landing.Index(t.id)))continue;'''),
    ('t.kind,t.x,t.z,hp', 't.kind,x=pos.X,z=pos.Z,hp'),
    ('var a=D.actions[i];var t=D.targets[Landing.Index(a.target)];', '''var a=D.actions[i];var t=D.targets[Landing.Index(a.target)];
            if((t.id.StartsWith("fk_"))!=(page==2))continue;''')
]))
save('Trial.cs', bind(read(lab / 'Trial.cs'), [
    ('Math.Abs(x)<=100&&Math.Abs(z)<=100', 'Math.Abs(x)<=400&&Math.Abs(z)<=450'),
    ('world.Step();', '''world.Step();
        Nav.Stream(all.Select(l=>(l.P.X,l.P.Z)));'''),
    ('new{tick=world.Tick', 'new{collision=Nav.Resident,loads=Nav.Loads,drops=Nav.Drops,tick=world.Tick'),
    ('4197', '4207'), ('4196', '4206'), ('Cookies["landing"]', 'Cookies["brookroad"]'), ('Cookies.Append("landing"', 'Cookies.Append("brookroad"'),
    ('assets["/cells.js"]="cells.js";', '''foreach(var name in new[]{"plan.js","client.js","vale.bin","world.js","grove.js"})assets["/"+name]=".work/"+name;
        foreach(var name in new[]{"vale.js","verge.js","town.js","buildings.js","quay.js"})assets["/"+name]=name;
        assets["/cells.js"]="../LandingLive/cells.js";
        '''),
    ('assets["/client.js"]="client.js";', ''),
]))
save('Proof.cs', bind(read(lab / 'Proof.cs'), [
    # Connected-world load: residents split between the Landing, the road and
    # Brookhollow, each wandering inside its own stretch with real move intents.
    ('if(args[0]=="bench"){', '''if(args[0]=="spread"){
            int count=int.Parse(args[1]);var rnd=new Random(7);
            var town=new List<(float x,float z)>();var road=Plan.Route.Skip(2).ToArray();
            for(int u=-80;u<=80;u+=4)for(int v=-4;v<=16;v+=4){var w=Plan.World(u,v);if(Nav.Path(road[^1].x,road[^1].z,w.x,w.z).Count>0)town.Add(w);}
            (float,float) Raw(int k)=>(k%3) switch{0=>(rnd.NextSingle()*30-18,rnd.NextSingle()*30-30),1=>road[rnd.Next(road.Length)],_=>town[rnd.Next(town.Count)]};
            (float,float) Pick(int k){for(int tries=0;;tries++){var q=Raw(k);if(Nav.Legal(q.Item1,q.Item2)||tries>200)return q;}}
            for(int i=0;i<count;i++)waiting.Enqueue(new Link(Guid.NewGuid()));
            Frame(true);
            for(int i=0;i<all.Count;i++){var (x,z)=Pick(i);all[i].P.X=x;all[i].P.Z=z;}
            bool InT(Resident p){var (u,v)=Plan.UV(p.X,p.Z);return Plan.InTown(u,v);}bool InTL(Link l)=>InT(l.P);
            int seq=0;
            for(int t=-30;t<300;t++){
                if(t==0){outbound=0;ms.Clear();deadlines=0;}
                var start=Stopwatch.GetTimestamp();
                if(t%20==0){seq++;for(int i=0;i<all.Count;i++){var (x,z)=Pick(i);all[i].Receive(world,new(seq,"move","",x,z));}}
                Frame(true);
                if(t>=0){double elapsed=Stopwatch.GetElapsedTime(start).TotalMilliseconds;ms.Add(elapsed);if(elapsed>=100)deadlines++;}
            }
            Console.WriteLine(JsonSerializer.Serialize(new{residents=count,landing=all.Count(l=>l.P.Z<22),road=all.Count(l=>l.P.Z>=22&&!InT(l.P)),town=all.Count(InTL),metrics=Metrics()}));return;
        }
        if(args[0]=="bench"){'''),
    ('var id=Guid.NewGuid();', '''var id=Guid.NewGuid();
        bool seed=args[0]=="seed"&&root.EndsWith("test")&&args.Length>=2;
        if(seed){
            id=Guid.ParseExact(args[1],"N");
            if(File.Exists(Path.Combine(root,id.ToString("N")+".save")))throw new InvalidOperationException("test subject exists");
        }'''),
    ('int n=0;', '''if(seed&&args.Length>2)quest+=" @fk_shelter";
        if(!seed)quest+=" @fk_shelter FK_start FK_lift1 FK_deposit1 FK_lift2 FK_deposit2 FK_light_fire FK_prepare FK_resolve FK_recover1 FK_prepare FK_resolve FK_recover2 FK_cook_batch FK_feed1 FK_feed2 FK_feed3 FK_feed4 FK_crew FK_tune FK_finish_crew";
        int n=0;'''),
    ('{p.Game.Stage(0)}', '{p.Game.Stage(0)}/{p.Game.Stage(2)} {p.X:F1},{p.Z:F1}'),
    ('p.Game.Quantity("payment")!=8', 'p.Game.Quantity("payment")<8'),
    ('all[0].P.Game.Quantity("payment")!=8', 'all[0].P.Game.Quantity("payment")<8'),
    ('throw new Exception("restore failed");', '''throw new Exception("restore failed");
        if(!seed&&all[0].P.Game.CoarseState(2).ToString()!="Completed")throw new Exception("kitchen incomplete");
        Console.WriteLine($"Restored {all[0].P.Game.CoarseState(0)} / {all[0].P.Game.CoarseState(2)}");
        if(seed){Directory.CreateDirectory(root);all[0].P.Save(world.Tick);Console.WriteLine("Seeded "+id.ToString("N"));}''')
]))
save('client.js', bind(read(lab / 'client.js'), [
    ("'The True Line  ·  '+j.stage", "(j.title||'The True Line')+'  ·  '+j.stage"),
    ("a.id.endsWith('_camp')", "a.id.startsWith('fk_')||a.id.endsWith('_camp')"),
    ("if(enemy||a.kind==='npc'", "if(enemy||a.kind==='flock'||a.kind==='npc'"),
    ("const o=enemy?creature(a.id):make", "const o=enemy?creature(a.id):a.kind==='flock'?creature('goose'):make"),
    ("actors.get(a.id).visible=true", "actors.get(a.id).visible=true;actors.get(a.id).position.set(a.x,seat(a.x,a.z),a.z)"),
]))
# Sink only the far-bank plants that would stand on the new road or ferry slip.
# Random draws are unchanged, so every other Whisperflow plant keeps its place.
save('grove.js', bind(read(art / 'grove.js'), [
    ("import * as T from 'three';", "import * as T from 'three';\nimport {road as __road} from './vale.js';\nconst __on=(x,z,w)=>z>18&&(Math.abs(x-4)<2.4&&z<30||__road.near(x,z,w+1).d<w);"),
    ('let base=H(x,z)-.12', 'let base=H(x,z)-.12-(__on(x,z,4.4)?80:0)'),
    ('let y=H(x,z)-.047;', 'let y=H(x,z)-.047-(__on(x,z,2.6)?80:0);'),
    ('let y=H(x,z)-.07;', 'let y=H(x,z)-.07-(__on(x,z,1.8)?80:0);'),
]))


def world():
    src = read(work / 'world.js')
    src = bind(src, [
        ("import {divide}", "import {trail,ground,outside,onFerry} from './vale.js';\nimport {divide}"),
        ("powerPreference:'high-performance'", "powerPreference:q.has('eco')?'low-power':'high-performance'"),
        ('let player=make', '''const panel=new T.Group();panel.name='Whisperflow panel';for(const o of [...scene.children])if(![sun,hemi,sun.target].includes(o))panel.add(o);
scene.add(panel);
// Lights stay at scene level: hiding them would change the light count and recompile every program.
{const lights=[];panel.traverse(o=>{if(o.isLight)lights.push(o)});lights.forEach(l=>scene.attach(l))}
let player=make'''),
        ('function seat(x,z){', '''function seat(x,z){
 if(outside(x,z)>0)return ground(x,z);
 if(onFerry(x,z)&&z>7.1&&z<24.6)return .545;'''),
        ('function go(x,z){', '''const road=trail({scene,cam,player,seat,panel,live,sun,plants,panelFloor:floor,go,make,renderer:r});
function go(x,z){'''),
        ('let point=ray.intersectObject(floor)[0]?.point;', 'let point=ray.intersectObjects(road.floors,false)[0]?.point;'),
        ('function overview(){', '''function overview(){
 if(outside(player.position.x,player.position.z)>0){const p=player.position;plate=[p.x,p.y+1,p.z,30,-.74,44,50];return}'''),
        ('function info(help){', '''function info(help){
 if(!help&&(outside(player.position.x,player.position.z)>0||player.position.z>22)){road.inspect();return}'''),
        ('live.animate(t,dt,dx,dz);', 'live.animate(t,dt,dx,dz);road.update(t,dt);'),
        ('cam.fov=l;', 'road.clearLens(focus,!!plate);cam.fov=l;'),
        ('sun.position.set(-37,49,22);sun.target.position.set(0,0,-8);', 'if(!(outside(p.x,p.z)>0||p.z>22)){sun.position.set(-37,49,22);sun.target.position.set(0,0,-8);}'),
        ('reflect(r,cam,t,still%2===0);', 'if(panel.visible&&!lab.noReflect)reflect(r,cam,t,still%2===0);'),
        ('window.lab={r,', 'window.lab={road,panel,seat,r,'),
    ])
    save('world.js', src)


world()
print('Bindings written to .work')
