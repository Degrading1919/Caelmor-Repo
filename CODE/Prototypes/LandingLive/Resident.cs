using Caelmor.Runtime.Gameplay;
using Caelmor.Runtime.Sessions;
using Caelmor.Runtime.Tick;
using Caelmor.Runtime.Onboarding;
using PlayerHandle=Caelmor.Runtime.Players.PlayerHandle;
using System.Text.Json;
using System.Security.Cryptography;
using System.Text;

static class Landing
{
    public static readonly JsonSerializerOptions Json=new(){IncludeFields=true};
    public static readonly GameplayContent Data;
    public static readonly string Identity,Layout;
    public static int Index(string id)=>Array.FindIndex(Data.targets,t=>t.id==id);
    public static readonly Dictionary<string,(float,float)> Map=new(){
        ["arrival"]=(-3.7f,-2),["maelin"]=(-2,-6),["hollis"]=(.75f,-5.6f),["nan"]=(-12.5f,-9),
        ["wynn"]=(-6.9f,-8),["tovin"]=(-11.6f,-6.5f),["dace"]=(15,-9),["false_post"]=(-1.5f,-1.25f),
        ["old_post"]=(32,-2),["footing"]=(46,-.8f),["maelin_footing"]=(43,-2),["coppice"]=(-33,-19),
        ["timber"]=(-35,-20),["skiff"]=(-15.4f,-2),["grain"]=(-9,-9),["trunk"]=(-12,-7.5f),
        ["camp"]=(-23,-27),["fire"]=(-24,-26),["maelin_camp"]=(-22,-28),["hollis_camp"]=(-21,-26),
        ["nan_camp"]=(-25,-26),["tovin_camp"]=(-24,-28),["ansel"]=(-20,-27),["chalk_ring"]=(-22,-25),
        ["crossing"]=(3,-1),["silt1"]=(43,-1),["silt2"]=(49,0),["silt3"]=(45,-5),["leech"]=(50,-5),
        ["goose1"]=(25,-3),["goose2"]=(28,-4),["boar"]=(-14,-23),["wild_boar"]=(-34,-32),
        ["wreck1"]=(-18,-2),["wreck2"]=(-16,-5),["wreck3"]=(-19,-6),["maelin_return"]=(-2,-6),
        ["dace_camp"]=(-25,-29),["wynn_camp"]=(-22,-30),["true_post"]=(46,-.6f)
    };
    static Landing(){
        var raw=File.ReadAllText("../../../04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json");
        Identity="lowmark_playable:"+Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(raw)));
        Data=JsonSerializer.Deserialize<GameplayContent>(raw,Json);
        Data.Validate();
        if(Data.quests[0].id!="lowmark.main.01_true_line"||Map.Keys.Any(id=>Index(id)<0))throw new InvalidDataException();
        foreach(var t in Data.targets){
            if(Map.TryGetValue(t.id,out var p))(t.x,t.z)=Nav.Nearest(p.Item1,p.Item2);
            else t.x+=400; // keep other regions outside the playable bounds
        }
        (Data.tuning.respawnX,Data.tuning.respawnZ)=Nav.Nearest(13,-10);
        Data.Validate();
        Layout=Convert.ToHexString(SHA256.HashData(JsonSerializer.SerializeToUtf8Bytes(Data,Json)));
    }
}
sealed class Resident
{
    static GameplayContent D=>Landing.Data;
    public readonly Guid Id;
    public readonly EntityHandle Key;
    public readonly SessionId Session;
    public readonly PlayerHandle Handle;
    public readonly GameplaySession Game;
    public float X=-3.7f,Z=-2;
    public long Last,Saved;
    public bool SaveRequested;
    public string Notice="";
    public ZonePoint Place=>new(X,Z);
    public record struct ZonePoint(float x,float z);
    public float Dist(float x,float z)=>MathF.Sqrt((x-X)*(x-X)+(z-Z)*(z-Z));
    readonly AtomicTextCheckpoint file;
    record Checkpoint(Guid owner,string layout,float x,float z,GameplaySave state);
    Checkpoint initial;
    public Resident(Guid id,EntityHandle key,SessionId session,PlayerHandle handle,Func<bool> active,string path){
        Id=id;Key=key;Session=session;Handle=handle;
        Game=new GameplaySession(D,Landing.Identity,handle,active);
        file=new(Path.Combine(path,id.ToString("N")+".save"));
    }
    Checkpoint Validate(string text){
        var s=JsonSerializer.Deserialize<Checkpoint>(text,Landing.Json);
        if(s.owner!=Id||s.layout!=Landing.Layout||!Nav.Legal(s.x,s.z))throw new InvalidDataException();
        Game.ValidateSave(s.state);
        return s;
    }
    public void Read(){ if(file.Exists)file.Read(s=>initial=Validate(s)); }
    public void Activate(){
        if(initial==null)return;
        Game.Restore(initial.state); X=initial.x; Z=initial.z; initial=null;
    }
    public void Save(long tick){
        var text=JsonSerializer.Serialize(new Checkpoint(Id,Landing.Layout,X,Z,Game.Capture()),Landing.Json);
        file.Write(text,s=>Validate(s));Saved=tick;SaveRequested=false;
    }

    Queue<(float x,float z)> path=new();
    GameplayRequest? pending;
    int approach=-1;
    public bool Moving=>path.Count!=0;
    bool Visible(int i){
        var p=Game.CurrentTargetPosition(i);
        return Nav.Sight(X,Z,p.X,p.Z);
    }
    public void Intent(int type,int a,int b){
        Notice="";
        if(type==6){SaveRequested=true;return;}
        pending=null;approach=-1;path.Clear();
        if(type==1){
            path=Nav.Path(X,Z,a/1000f,b/1000f);
            if(!Moving)Notice="Blocked · choose open ground";
            return;
        }
        var kind=type switch{3=>GameplayRequestKind.Attack,4=>GameplayRequestKind.Cancel,5=>GameplayRequestKind.Consume,_=>GameplayRequestKind.Action};
        pending=new GameplayRequest(kind,a);
        if(type!=2&&type!=3)return; // type 7 requests immediate use, still checked by GameplaySession
        approach=Landing.Index(type==3?D.enemies[a].target:D.actions[a].target);
        var point=Game.CurrentTargetPosition(approach);
        path=Nav.Path(X,Z,point.X,point.Z);
    }
    public void Prepare(long tick){
        float remaining=.55f;
        while(remaining>.00001f&&path.TryPeek(out var p)){
            if(approach>=0){
                var point=Game.CurrentTargetPosition(approach);
                float reach=pending?.Kind==GameplayRequestKind.Attack?1.48f:1.15f;
                var gap=Dist(point.X,point.Z);
                if(Visible(approach)){
                    if(gap<=reach+.001f){path.Clear();break;}
                    remaining=MathF.Min(remaining,gap-reach);
                }
            }
            var distance=Dist(p.x,p.z);
            if(distance<=remaining){X=p.x;Z=p.z;path.Dequeue();remaining-=distance;}
            else {X+=(p.x-X)*remaining/distance;Z+=(p.z-Z)*remaining/distance;remaining=0;}
        }
        GameplayRequest[] requests=null;
        if(!Moving&&pending.HasValue){requests=new[]{pending.Value};pending=null;approach=-1;}
        Game.PrepareTick(tick,X,Z,requests,Visible,remaining<.55f);
        if(Game.PendingRespawn){X=Game.PendingRespawnX;Z=Game.PendingRespawnZ;path.Clear();pending=null;}
        else if(Nav.Sight(X,Z,X+Game.PendingPushX,Z+Game.PendingPushZ)){X+=Game.PendingPushX;Z+=Game.PendingPushZ;}
        if(!Nav.Legal(X,Z))throw new InvalidOperationException("illegal position");
    }
    public bool CanFight(int i){
        var e=D.enemies[i];
        return Landing.Map.ContainsKey(e.target)&&e.all.All(Game.Has)&&!e.none.Any(Game.Has)&&Game.Enemy(i).health>0;
    }
    public bool Offered(int i){
        var a=D.actions[i];
        return Landing.Map.ContainsKey(a.target)&&Game.Available(i)&&Game.TargetVisible(Landing.Index(a.target));
    }
    public object State(){
        var g=Game;
        var stage=g.Stage(0);
        var objective=D.quests[0].stages.ElementAtOrDefault(stage)?.objective??"The True Line complete";
        var menu=new List<object>();
        for(int i=0;i<D.actions.Length;i++)if(Offered(i)){
            var a=D.actions[i];var t=D.targets[Landing.Index(a.target)];
            if(a.kind=="enter"&&g.ChannelAction==i)continue;
            menu.Add(new {op=a.kind=="enter"?"visit":"act",key=a.kind=="enter"?t.id:a.id,t.name,label=a.kind=="enter"?"Approach":a.label,target=t.id});
        }
        for(int i=0;i<D.enemies.Length;i++)if(CanFight(i)){
            var e=D.enemies[i]; var t=D.targets[Landing.Index(e.target)];
            menu.Add(new {op="attack",key=e.id,t.name,label="Attack",target=t.id});
        }
        var bag=D.items.Where(i=>g.Quantity(i.id)>0).Select(i=>new{i.id,i.name,i.heal,count=g.Quantity(i.id)});
        return new{stage,objective,menu,bag,hp=g.Health,carry=g.Carry,text=g.Feedback,status=g.CoarseState(0).ToString(),
            activity=g.ChannelAction<0?"":D.actions[g.ChannelAction].label,notice=Notice,saved=Saved};
    }
    public IEnumerable<object> Nearby(){
        foreach(var t in D.targets){
            if(Dist(t.x,t.z)>24||!Game.TargetVisible(Landing.Index(t.id)))continue;
            int i=Array.FindIndex(D.enemies,e=>e.target==t.id);
            if(i>=0&&!CanFight(i))continue;
            var e=i<0?null:Game.Enemy(i);
            yield return new{t.id,t.name,t.kind,t.x,t.z,hp=e?.health,wind=e?.windup};
        }
    }
}
