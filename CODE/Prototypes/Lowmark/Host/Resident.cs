using Caelmor.Runtime.Onboarding;
using Caelmor.Runtime.Gameplay;
using Caelmor.Runtime.Sessions;
using Caelmor.Runtime.Tick;
using PlayerHandle=Caelmor.Runtime.Players.PlayerHandle;
using System.Text.Json;
using static Content;

sealed class Resident
{
    static GameplayContent D=>Data;
    public readonly Guid Id;
    public readonly EntityHandle Key;
    public readonly SessionId Session;
    public readonly PlayerHandle Handle;
    public readonly GameplaySession Game;
    public float X=Spawn.x,Z=Spawn.z;
    public long Last,Saved;
    public bool SaveRequested;
    public string Notice="";
    public int Page;
    public Location? Here;
    public float Dist(float x,float z)=>MathF.Sqrt((x-X)*(x-X)+(z-Z)*(z-Z));
    public readonly string File;
    public static int Relocated;
    public record Checkpoint(Guid owner,string layout,float x,float z,GameplaySave state);
    Checkpoint? initial;
    public Resident(Guid id,EntityHandle key,SessionId session,PlayerHandle handle,Func<bool> active,string path){
        Id=id;Key=key;Session=session;Handle=handle;
        Game=new GameplaySession(D,Identity,handle,active);
        File=Path.Combine(path,id.ToString("N")+".save");
    }
    // Parsing happens on the loader thread; validation that touches the session
    // happens here, on the world thread, during the restore callback.
    public static Checkpoint? Parse(string? text)=>text==null?null:JsonSerializer.Deserialize<Checkpoint>(text,Json);
    public void Read(Checkpoint? s){
        if(s==null)return;
        if(s.owner!=Id)throw new InvalidDataException("checkpoint");
        Game.ValidateSave(s.state);   // content identity and progress are authoritative
        // A layout edit (moved prop, retuned route) never locks a player out: their
        // progress stands and they resume at the nearest legal ground, or at the
        // location's anchor when that ground is gone.
        if(s.layout!=Layout||!Nav.Legal(s.x,s.z)){
            var loc=World.At(s.x,s.z)??World.Locations.OrderBy(l=>MathF.Sqrt((l.Anchor.x-s.x)*(l.Anchor.x-s.x)+(l.Anchor.z-s.z)*(l.Anchor.z-s.z))).First();
            (float,float) p;
            if(Nav.Legal(s.x,s.z))p=(s.x,s.z);
            else{try{p=Nav.Nearest(s.x,s.z);}catch(InvalidDataException){p=(float.NaN,float.NaN);}}
            if(float.IsNaN(p.Item1)||!Nav.Legal(p.Item1,p.Item2)||MathF.Abs(p.Item1-s.x)+MathF.Abs(p.Item2-s.z)>11)p=Nav.Nearest(loc.Anchor.x,loc.Anchor.z);
            s=s with{layout=Layout,x=p.Item1,z=p.Item2};Relocated++;
        }
        initial=s;
    }
    public void Activate(){
        if(initial==null)return;
        Game.Restore(initial.state);X=initial.x;Z=initial.z;initial=null;
    }
    // Serialise on the world thread; the writer publishes and validates off it.
    public string Capture(long tick){Saved=tick;SaveRequested=false;return JsonSerializer.Serialize(new Checkpoint(Id,Layout,X,Z,Game.Capture()),Json);}
    public void Validate(string text){var s=Parse(text)!;if(s.owner!=Id||s.layout!=Layout)throw new InvalidDataException();Game.ValidateSave(s.state);}

    Queue<(float x,float z)> path=new();
    GameplayRequest? pending;
    int approach=-1;
    // Path planning is deferred to Prepare and shares a per-tick budget, so a crowd
    // that clicks at once spreads its A* over a few ticks instead of one.
    (float x,float z)? plan;
    public static readonly System.Diagnostics.Stopwatch Budget=new();
    public const double BudgetMs=12;
    public static int Deferred;
    public bool Moving=>path.Count!=0||plan.HasValue;
    public bool Sprinting;
    bool Visible(int i){var p=Game.CurrentTargetPosition(i);return Nav.Sight(X,Z,p.X,p.Z);}
    Gate? Shut(Queue<(float x,float z)> route){
        foreach(var r in World.Routes){
            if(r.Gate==null||Game.Has(r.Gate.Flag))continue;
            var b=r.Gate.Box;float x=X,z=Z;
            foreach(var (a,c) in route){
                int n=1+(int)(MathF.Max(MathF.Abs(a-x),MathF.Abs(c-z))*2);
                for(int i=0;i<=n;i++){float px=x+(a-x)*i/n,pz=z+(c-z)*i/n;if(px>=b[0]&&pz>=b[1]&&px<=b[2]&&pz<=b[3])return r.Gate;}
                (x,z)=(a,c);
            }
        }
        return null;
    }
    public void Intent(int type,int a,int b){
        // Sprint is a held state (production SprintCommand): it changes speed and
        // never clears the current route or action.
        if(type==8){Sprinting=a==1;return;}
        Notice="";
        if(type==6){SaveRequested=true;return;}
        pending=null;approach=-1;path.Clear();
        plan=null;
        if(type==1){plan=(a/1000f,b/1000f);return;}
        var kind=type switch{3=>GameplayRequestKind.Attack,4=>GameplayRequestKind.Cancel,5=>GameplayRequestKind.Consume,_=>GameplayRequestKind.Action};
        pending=new GameplayRequest(kind,a);
        if(type!=2&&type!=3)return;
        approach=Index(type==3?D.enemies[a].target:D.actions[a].target);
        var point=Game.CurrentTargetPosition(approach);
        plan=(point.X,point.Z);
    }
    void Plan(){
        if(plan is not {} goal)return;
        if(Budget.Elapsed.TotalMilliseconds>BudgetMs){Deferred++;return;}
        plan=null;
        path=Nav.Path(X,Z,goal.x,goal.z);
        if(Shut(path) is {} gate){path.Clear();pending=null;approach=-1;Notice=gate.Notice;return;}
        if(path.Count==0&&approach<0&&Dist(goal.x,goal.z)>.3f)Notice="Blocked · choose open ground";
    }
    public void Prepare(long tick){
        // Production PlayableHost speeds: walk 3 m/s, sprint 5.5 m/s while the
        // player holds sprint. The flock warns only on a sprinting approach, so
        // sprint is reported exactly as the player chose it.
        float x0=X,z0=Z;
        Plan();
        float stride=Sprinting?.55f:.3f,remaining=stride;
        while(remaining>.00001f&&path.TryPeek(out var p)){
            if(approach>=0){
                var point=Game.CurrentTargetPosition(approach);
                float reach=pending?.Kind==GameplayRequestKind.Attack?1.48f:1.15f;
                var gap=Dist(point.X,point.Z);
                if(gap<=reach+remaining+.001f&&Visible(approach)){
                    if(gap<=reach+.001f){path.Clear();break;}
                    remaining=MathF.Min(remaining,gap-reach);
                }
            }
            var distance=Dist(p.x,p.z);
            if(distance<=remaining){X=p.x;Z=p.z;path.Dequeue();remaining-=distance;}
            else{X+=(p.x-X)*remaining/distance;Z+=(p.z-Z)*remaining/distance;remaining=0;}
        }
        GameplayRequest[]? requests=null;
        if(!Moving&&pending.HasValue&&!plan.HasValue){requests=new[]{pending.Value};pending=null;approach=-1;}
        Encounters.Before(this);
        Game.PrepareTick(tick,X,Z,requests,Visible,Sprinting&&remaining<stride);
        Encounters.After(this);
        if(Game.PendingRespawn){X=Game.PendingRespawnX;Z=Game.PendingRespawnZ;path.Clear();pending=null;}
        else if(Nav.Sight(X,Z,X+Game.PendingPushX,Z+Game.PendingPushZ)){X+=Game.PendingPushX;Z+=Game.PendingPushZ;}
        if(!Nav.Legal(X,Z))throw new InvalidOperationException($"illegal position {X:F2},{Z:F2} from {x0:F2},{z0:F2} respawn={Game.PendingRespawn} push={Game.PendingPushX:F2},{Game.PendingPushZ:F2} path={path.Count}");
    }
    public bool CanFight(int i){
        var e=D.enemies[i];
        return Placed(e.target)&&e.all.All(Game.Has)&&!e.none.Any(Game.Has)&&Encounters.Health(this,i)>0;
    }
    public bool Offered(int i){
        var a=D.actions[i];
        return Placed(a.target)&&Game.Available(i)&&Game.TargetVisible(Index(a.target));
    }
    // The journal follows the location the walker stands in; on the road it keeps
    // the last location's page.
    void Locate(){
        var at=World.At(X,Z);if(at!=null)Here=at;
        if(Here==null)return;
        foreach(var q in Here.Quests){int i=Quest(q);if(Game.QuestAvailable(i)){Page=i;return;}}
        Page=0;
    }
    public object State(){
        var g=Game;Locate();
        var quest=D.quests[Page];var stage=g.Stage(Page);
        var objective=quest.stages.ElementAtOrDefault(stage)?.objective??(quest.name+" complete");
        var menu=new List<object>();
        for(int i=0;i<D.actions.Length;i++)if(Offered(i)){
            var a=D.actions[i];var t=D.targets[Index(a.target)];
            if(Owner[t.id]!=Here)continue;
            if(a.kind=="enter"&&g.ChannelAction==i)continue;
            menu.Add(new{op=a.kind=="enter"?"visit":"act",key=a.kind=="enter"?t.id:a.id,t.name,label=a.kind=="enter"?"Approach":a.label,target=t.id});
        }
        for(int i=0;i<D.enemies.Length;i++)if(CanFight(i)&&Owner[D.enemies[i].target]==Here){
            var e=D.enemies[i];var t=D.targets[Index(e.target)];
            menu.Add(new{op="attack",key=e.id,t.name,label="Attack",target=t.id});
        }
        var bag=D.items.Where(i=>g.Quantity(i.id)>0).Select(i=>new{i.id,i.name,i.heal,count=g.Quantity(i.id)});
        var stages=Enumerable.Range(0,D.quests.Length).Select(i=>g.QuestAvailable(i)?g.Stage(i):-1);
        var flags=World.Locations.SelectMany(l=>l.Present).Distinct().Where(g.Has).ToArray();
        var done=Enumerable.Range(0,D.quests.Length).Where(i=>g.CoarseState(i).ToString()=="Completed").Select(i=>D.quests[i].id);
        var page=D.quests[Page].id;
        return new{title=quest.name,page,done,here=Here?.Id,stage,objective,menu,bag,stages,flags,hp=g.Health,carry=g.Carry,text=g.Feedback,status=g.CoarseState(Page).ToString(),
            activity=g.ChannelAction<0?"":D.actions[g.ChannelAction].label,notice=Notice,saved=Saved};
    }
    public IEnumerable<object> Nearby(){
        foreach(var t in D.targets){
            if(!Placed(t.id))continue;
            int ti=Index(t.id);var pos=Game.CurrentTargetPosition(ti);
            if(Dist(pos.X,pos.Z)>24||!Game.TargetVisible(ti))continue;
            int i=Array.FindIndex(D.enemies,e=>e.target==t.id);
            if(i>=0&&!CanFight(i))continue;
            var e=i<0?null:Encounters.View(this,i);
            yield return new{t.id,t.name,t.kind,x=MathF.Round(pos.X,2),z=MathF.Round(pos.Z,2),hp=e?.health,wind=e?.windup};
        }
    }
}
