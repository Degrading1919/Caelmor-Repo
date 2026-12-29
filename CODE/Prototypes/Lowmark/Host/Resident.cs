using Caelmor.Runtime.Onboarding;
using Caelmor.Runtime.Gameplay;
using Caelmor.Runtime.Sessions;
using Caelmor.Runtime.Tick;
using PlayerHandle=Caelmor.Runtime.Players.PlayerHandle;
using System.Text.Json;
using static Content;

sealed partial class Resident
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
    // profile and slots are additive (WS1): absent in older saves, which load
    // as a character that still has to be created, with slots in content order.
    public record Checkpoint(Guid owner,string layout,float x,float z,GameplaySave state){
        public Presentation.Profile? profile{get;init;}
        public string?[]? slots{get;init;}
        // WS2 (additive): run energy and the two movement/combat settings.
        public float? energy{get;init;}
        public bool? run{get;init;}
        public bool? retaliate{get;init;}
        // Save v2 (D13, Host/SaveV2.cs): format, content id@schema, and each quest's
        // current stage id. Absent in v1 saves, which migrate on load.
        public int? v{get;init;}
        public string? content{get;init;}
        public Dictionary<string,string>? stageIds{get;init;}
        // Foundation (additive within v2): worn gear, bank, recovery packs, keeper, stance.
        public Extras? extras{get;init;}
    }
    // ---- WS2 run energy and combat state ----------------------------------
    // Run energy 0-100 (Phase 1.3 §1, amended 23 Dec 2026): drains only on ticks
    // the player moves while running, refills while walking or standing, run
    // switches off at zero, walking is never blocked. PROVISIONAL values.
    public const float EnergyMax=100,DrainPerTick=100f/900,RegenPerTick=100f/600,LoadDrain=1.5f;
    public float Energy=EnergyMax;
    public bool Run,Retaliate=true;
    public int Fighting=-1;
    public int AttackWait;
    (float x,float z) fightGoal;long replanAt;
    public (float x,float z)? Dst;
    public bool Idle=>Fighting<0&&!Moving&&!pending.HasValue&&!Channelling&&Talking<0;
    // A channel in progress. The session keeps a stale remaining count after an interruption.
    public bool Channelling=>Game.ChannelAction>=0&&Game.ChannelRemaining>0;
    // Auto-retaliate: an attacked idle player fights back (setting on by default).
    public void Attacked(int enemy){
        if(!Retaliate||!Idle||!CanFight(enemy))return;
        Fighting=enemy;approach=Index(D.enemies[enemy].target);AttackWait=0;
    }
    Checkpoint? initial;
    public Presentation.Profile? Profile;
    public int ProfileVersion;
    string?[] slots=new string?[Presentation.BagSize];
    public int Talking=-1;public bool TalkKept;
    public int Asked=-1;
    string lastFeedback="";int sayN;object? say;
    public bool SetProfile(Presentation.Profile p){if(Profile!=null)return false;Profile=p;ProfileVersion++;SaveRequested=true;return true;}
    public bool Swap(int a,int b){
        if(a<0||b<0||a>=slots.Length||b>=slots.Length||a==b)return false;
        (slots[a],slots[b])=(slots[b],slots[a]);return true;
    }
    // Slots follow the bag: an item keeps its slot while held; a new item takes
    // the first free slot. The bag itself (GameplaySession inventory) is unchanged.
    void SyncSlots(){
        for(int i=0;i<slots.Length;i++)if(slots[i]!=null&&Game.Quantity(slots[i]!)<=0)slots[i]=null;
        foreach(var m in D.items){
            if(Game.Quantity(m.id)<=0||Array.IndexOf(slots,m.id)>=0)continue;
            int free=Array.IndexOf(slots,null);
            if(free<0){Array.Resize(ref slots,slots.Length+1);free=slots.Length-1;}
            slots[free]=m.id;
        }
    }
    public Resident(Guid id,EntityHandle key,SessionId session,PlayerHandle handle,Func<bool> active,string path){
        Id=id;Key=key;Session=session;Handle=handle;
        Game=new GameplaySession(D,Identity,handle,active);
        Game.Worn=id=>Gear.Values.Any(g=>g.id==id);
        Game.CombatQuestSplit=QuestSplit;   // B6: combat quest XP by the disciplines fought with in that quest
        File=Path.Combine(path,id.ToString("N")+".save");
    }
    // Parsing happens on the loader thread; validation that touches the session
    // happens here, on the world thread, during the restore callback.
    public static Checkpoint? Parse(string? text)=>text==null?null:JsonSerializer.Deserialize<Checkpoint>(text,Json);
    public void Read(Checkpoint? s){
        if(s==null)return;
        if(s.owner!=Id)throw new InvalidDataException("checkpoint");
        // Save v2: re-key by stable ids (refusing truly incompatible content), then
        // the session's own validation stays authoritative.
        try{s=SaveV2.Migrate(s,D,Identity);Game.ValidateSave(s.state);CheckExtras(s.extras);}
        catch(InvalidOperationException ex){SaveV2.Refused++;throw new SaveIncompatible(ex.Message);}
        catch(SaveIncompatible){SaveV2.Refused++;throw;}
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
        if(initial==null){RestoreExtras(null);return;}
        Game.Restore(initial.state);X=initial.x;Z=initial.z;
        // An older look (7 entries, before facial hair) is stored filled in, so the next save holds the full look.
        if(Presentation.Check(initial.profile?.name,initial.profile?.look) is {} pr){Profile=pr;ProfileVersion++;if(pr.look.Length!=initial.profile!.look.Length)SaveRequested=true;}
        if(initial.slots!=null){
            var known=new HashSet<string>(D.items.Select(m=>m.id));
            var s=initial.slots.Select(v=>v!=null&&known.Contains(v)?v:null).Take(Math.Max(Presentation.BagSize,D.items.Length)).ToArray();
            if(s.Length<Presentation.BagSize)Array.Resize(ref s,Presentation.BagSize);
            // A duplicated id keeps its first slot only.
            for(int i=0;i<s.Length;i++)if(s[i]!=null&&Array.IndexOf(s,s[i])<i)s[i]=null;
            slots=s;
        }
        if(initial.energy is float en&&float.IsFinite(en))Energy=Math.Clamp(en,0,EnergyMax);
        if(initial.run is bool rn)Run=rn&&Energy>0;
        if(initial.retaliate is bool rt)Retaliate=rt;
        RestoreExtras(initial.extras);
        RestoreLessons(initial.extras?.lessons);
        initial=null;SyncSlots();
    }
    // Serialise on the world thread; the writer publishes and validates off it.
    public string Capture(long tick){Saved=tick;SaveRequested=false;SyncSlots();return JsonSerializer.Serialize(new Checkpoint(Id,Layout,X,Z,Game.Capture()){profile=Profile,slots=(string?[])slots.Clone(),energy=MathF.Round(Energy,2),run=Run,retaliate=Retaliate,
        v=SaveV2.Format,content=SaveV2.ContentKey(D),stageIds=SaveV2.StageIds(D,Game),extras=CaptureExtras()},Json);}
    public void Validate(string text){var s=Parse(text)!;if(s.owner!=Id||s.layout!=Layout||s.v!=SaveV2.Format||s.content!=SaveV2.ContentKey(D))throw new InvalidDataException();Game.ValidateSave(s.state);}

    Queue<(float x,float z)> path=new();
    GameplayRequest? pending;
    int approach=-1;
    // WS3: where an approached target was when the walk was planned; a roaming
    // person who moved since is walked to again (bounded) before the action fires.
    (float x,float z) approachAt;int approachReplans;
    public int Approach=>approach;
    public int Working=>Game.ChannelAction<0?-1:Index(D.actions[Game.ChannelAction].target);
    // Path planning is deferred to Prepare and shares a per-tick budget, so a crowd
    // that clicks at once spreads its A* over a few ticks instead of one.
    (float x,float z)? plan;int retries;
    public static readonly System.Diagnostics.Stopwatch Budget=new();
    public const double BudgetMs=12;
    public static int Deferred;
    public bool Moving=>path.Count!=0||plan.HasValue;
    public bool Running=>Run&&Energy>0;
    bool Visible(int i){var p=Game.CurrentTargetPosition(i);return Nav.Sight(X,Z,p.X,p.Z);}
    // WS4: a crossing's lane is shut to walking for everyone (Host/Lessons.cs LaneNotice).
    string? Shut(Queue<(float x,float z)> route){
        foreach(var r in World.Routes){
            if(r.Gate==null||LaneNotice(r) is not {} notice)continue;
            var b=r.Gate.Box;float x=X,z=Z;
            foreach(var (a,c) in route){
                int n=1+(int)(MathF.Max(MathF.Abs(a-x),MathF.Abs(c-z))*2);
                for(int i=0;i<=n;i++){float px=x+(a-x)*i/n,pz=z+(c-z)*i/n;if(px>=b[0]&&pz>=b[1]&&px<=b[2]&&pz<=b[3])return notice;}
                (x,z)=(a,c);
            }
        }
        return null;
    }
    public void Intent(int type,int a,int b){
        // Sprint is a held state (production SprintCommand): it changes speed and
        // never clears the current route or action.
        // WS2: 8 is now the run toggle (persisted); 10 the auto-retaliate setting.
        if(type==8){Run=a==1&&Energy>0;return;}
        if(type==10){Retaliate=a==1;return;}
        Notice="";
        // 11: walk to a point for an arrival action (bank, pack, keeper); everything else cancels it.
        if(type!=11)ClearArrival();
        if(type==11){pending=null;approach=-1;path.Clear();Dst=null;Fighting=-1;retries=0;plan=(a/1000f,b/1000f);return;}
        if(type==6){SaveRequested=true;return;}
        pending=null;approach=-1;path.Clear();
        plan=null;Dst=null;Fighting=-1;retries=0;backRetries=0;
        if(type==1){plan=(a/1000f,b/1000f);return;}
        // 9: walk to a target and stop at reach (Talk-to), with no action.
        approachReplans=0;
        if(type==9){approach=a;var at=Game.CurrentTargetPosition(a);plan=(at.X,at.Z);approachAt=plan.Value;return;}
        // WS2: attacking locks on in the host (Encounters); the session's own
        // anchored melee is never asked to attack.
        if(type==3){Game.ClearTransient();Fighting=a;AttackWait=Math.Max(0,AttackWait);approach=Index(D.enemies[a].target);var at=Game.CurrentTargetPosition(approach);plan=(at.X,at.Z);fightGoal=plan.Value;return;}
        // WS5: Escape stops a channel or a fight but keeps a carried load (only setting it down ends a carry).
        if(type==4){Game.ClearTransient();return;}
        var kind=type switch{3=>GameplayRequestKind.Attack,4=>GameplayRequestKind.Cancel,5=>GameplayRequestKind.Consume,_=>GameplayRequestKind.Action};
        pending=new GameplayRequest(kind,a);
        if(type!=2&&type!=3)return;
        approach=Index(type==3?D.enemies[a].target:D.actions[a].target);
        var point=Game.CurrentTargetPosition(approach);
        plan=(point.X,point.Z);approachAt=plan.Value;
    }
    int backRetries;
    void Plan(){
        if(plan is not {} goal)return;
        if(Budget.Elapsed.TotalMilliseconds>BudgetMs){Deferred++;return;}
        plan=null;
        var g=goal;
        // WS2: a click on blocked ground walks to the nearest walkable point.
        if(approach<0){
            // WS5d: nothing walkable near the click (a far minimap click into thicket): walk
            // to the walkable point nearest the click back along the line towards the player,
            // as RuneScape walks as close as it can.
            var snapped=Nav.Snap(g.x,g.z);
            if(snapped==null){
                float L=Dist(g.x,g.z);
                for(float d=6;d<L&&snapped==null&&Budget.Elapsed.TotalMilliseconds<BudgetMs;d+=6){float t=d/L;snapped=Nav.Snap(g.x+(X-g.x)*t,g.z+(Z-g.z)*t);}
            }
            if(snapped is not {} sn){Dst=null;Notice="Nothing walkable there";return;}
            g=sn;
        }
        path=Nav.Path(X,Z,g.x,g.z);
        // A search cut by the time budget (cold collision tiles) is retried on later
        // ticks: the tiles it loaded stay cached, so each retry gets further.
        if(path.Count==0&&Nav.LastTimedOut&&retries<8){retries++;plan=goal;Deferred++;return;}
        retries=0;
        if(path.Count==0&&approach<0&&Dist(g.x,g.z)>.3f){
            // Nearest point unreachable (e.g. across water): fall back along the
            // click line towards the player, a bounded number of tries.
            // pt3: a far minimap click into the woods moved only about 2 m: a fallback search
            // cut by the time budget was taken as unreachable, and three tries ran out near the
            // player. A timed-out try now resumes on a later tick (like the main search), and
            // up to eight points back along the line are tried, farthest first.
            float L=Dist(goal.x,goal.z);int tries=0;
            for(float d=1;d<L&&tries<8&&path.Count==0&&Budget.Elapsed.TotalMilliseconds<BudgetMs;d+=MathF.Max(1,L/10)){
                float t=d/L,cx=goal.x+(X-goal.x)*t,cz=goal.z+(Z-goal.z)*t;
                if(!Nav.Legal(cx,cz))continue;
                tries++;path=Nav.Path(X,Z,cx,cz);if(path.Count>0)g=(cx,cz);
                else if(Nav.LastTimedOut&&backRetries<8){backRetries++;plan=goal;Deferred++;return;}
            }
        }
        if(path.Count>0)backRetries=0;
        if(Shut(path) is {} gate){path.Clear();pending=null;approach=-1;Fighting=-1;Dst=null;Notice=gate;return;}
        if(path.Count==0&&approach<0&&Dist(g.x,g.z)>.3f)Notice="Cannot reach there";
        Dst=path.Count>0?path.Last():null;
    }
    public void Prepare(long tick){
        // Production PlayableHost speeds: walk 3 m/s, sprint 5.5 m/s while the
        // player holds sprint. The flock warns only on a sprinting approach, so
        // sprint is reported exactly as the player chose it.
        float x0=X,z0=Z;
        Pursue(tick);
        Plan();
        bool running=Running;
        float stride=running?.55f:.3f,remaining=stride;
        while(remaining>.00001f&&path.TryPeek(out var p)){
            if(approach>=0){
                var point=Game.CurrentTargetPosition(approach);
                float reach=Fighting>=0?Encounters.PlayerStop(this,Fighting):1.15f;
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
        bool moved=remaining<stride-.00001f;
        // Run energy: drain while actually running (more with a carried load), refill otherwise.
        if(running&&moved){Energy-=DrainPerTick*(Game.Carry.Length>0?LoadDrain:1);if(Energy<=0){Energy=0;Run=false;}}
        else Energy=MathF.Min(EnergyMax,Energy+RegenPerTick);
        // Polish 7 (blind playtest 6: "I stepped into the ring and nothing happened"): a walk that ends
        // inside the drop ring of the load being carried sets it down, as a RuneScape click on a spot
        // completes its action on arrival; the ring is the place, so arriving there is the request.
        if(moved&&!Moving&&approach<0&&!pending.HasValue&&Fighting<0&&Game.Carry.Length>0&&DropHere() is int drop)Intent(2,drop,0);
        if(!Moving&&Dst.HasValue&&approach<0)Dst=null;
        if(!Moving&&approach>=0&&Fighting<0&&approachReplans<4){
            var now=Game.CurrentTargetPosition(approach);
            float drift=MathF.Sqrt((now.X-approachAt.x)*(now.X-approachAt.x)+(now.Z-approachAt.z)*(now.Z-approachAt.z));
            if(drift>.25f&&Dist(now.X,now.Z)>1.2f){plan=(now.X,now.Z);approachAt=plan.Value;approachReplans++;}
        }
        GameplayRequest[]? requests=null;
        if(!Moving&&pending.HasValue&&!plan.HasValue){requests=new[]{pending.Value};if(pending.Value.Kind==GameplayRequestKind.Action)Asked=pending.Value.Index;pending=null;approach=-1;}
        Encounters.Before(this);
        // pt3 blocker: the session reads the walker's position for its enter volumes; a quest
        // that starts on arrival is also met by reaching one of its people (QuestMeet).
        var (tx,tz)=requests==null&&QuestMeet() is {} meet?meet:(X,Z);
        Game.PrepareTick(tick,tx,tz,requests,Visible,running&&moved);
        if(Game.PendingRespawn){Fighting=-1;Dst=null;}
        else Encounters.Strike(this,tick,Visible);

        if(Game.PendingRespawn){deathAt=(X,Z);X=Game.PendingRespawnX;Z=Game.PendingRespawnZ;path.Clear();pending=null;}
        else if(Nav.Sight(X,Z,X+Game.PendingPushX,Z+Game.PendingPushZ)){X+=Game.PendingPushX;Z+=Game.PendingPushZ;}
        if(!Nav.Legal(X,Z))throw new InvalidOperationException($"illegal position {X:F2},{Z:F2} from {x0:F2},{z0:F2} respawn={Game.PendingRespawn} push={Game.PendingPushX:F2},{Game.PendingPushZ:F2} path={path.Count}");
    }
    // WS2 lock-on: follow the enemy as it moves; stop inside reach; re-plan when
    // it has moved more than a metre from the last goal (at most every 3 ticks).
    void Pursue(long tick){
        if(Fighting<0)return;
        if(!CanFight(Fighting)){Fighting=-1;if(pending==null){approach=-1;path.Clear();plan=null;Dst=null;}return;}
        int ti=Index(D.enemies[Fighting].target);approach=ti;
        var at=Game.CurrentTargetPosition(ti);
        if(Dist(at.X,at.Z)<=Encounters.PlayerStop(this,Fighting)+.001f&&Visible(ti)){path.Clear();plan=null;Dst=null;return;}
        float moved=MathF.Sqrt((at.X-fightGoal.x)*(at.X-fightGoal.x)+(at.Z-fightGoal.z)*(at.Z-fightGoal.z));
        if(!plan.HasValue&&(path.Count==0||moved>1f)&&tick>=replanAt){plan=(at.X,at.Z);fightGoal=plan.Value;replanAt=tick+3;}
    }
    public const float DropRadius=1.8f;   // polish 7: the drawn set-down ring (core/feedback.js)
    public int? DropHere(){
        for(int i=0;i<D.actions.Length;i++){
            var a=D.actions[i];if(a.kind!="deliver"||a.requiresCarry!=Game.Carry||!Offered(i))continue;
            var p=Game.CurrentTargetPosition(Index(a.target));if(Dist(p.X,p.Z)<=DropRadius)return i;
        }
        return null;
    }
    public bool CanFight(int i){
        var e=D.enemies[i];
        return Placed(e.target)&&e.all.All(Game.Has)&&!e.none.Any(Game.Has)&&Encounters.Health(this,i)>0;
    }
    public bool Offered(int i){
        var a=D.actions[i];
        return Placed(a.target)&&Game.Available(i)&&Game.TargetVisible(Index(a.target));
    }
    // Polish 5 (r2_46): a make or use action asked for without its inputs is refused with what is
    // missing ("You need some common timber for that."), not the session's generic line.
    public string? Missing(int i){
        var a=D.actions[i];if(a.kind!="craft"&&a.kind!="consume")return null;
        var miss=a.inputs.Where(x=>Game.Quantity(x.id)<x.count).Select(x=>D.items.FirstOrDefault(m=>m.id==x.id)?.name.ToLowerInvariant()??x.id).ToArray();
        return miss.Length==0?null:"You need some "+string.Join(" and some ",miss)+" for that.";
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
            // Enter volumes fire on arrival; the journal no longer offers travel to them (WS1).
            if(a.kind=="enter")continue;
            menu.Add(new{op="act",key=a.id,t.name,label=a.label,target=t.id});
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
        return new{title=quest.name,page,done,here=Here?.Id,stage,objective,menu,bag,stages,flags,hp=g.Health,carry=g.Carry,text=g.Feedback==Hush?"":Presentation.Friendly(g.Feedback),status=g.CoarseState(Page).ToString(),
            activity=g.ChannelAction<0?"":D.actions[g.ChannelAction].label,notice=Notice,saved=Saved};
    }
    // WS1 view additions (.work/ws1/contract.md section 4).
    public void Extra(Dictionary<string,object?> v){
        var g=Game;SyncSlots();Speech();
        v["me"]=new{name=Profile?.name??"",look=Profile?.look??Presentation.DefaultLook,create=Profile==null,cb=CombatLevel,
            run=Run,energy=(int)MathF.Floor(Energy),retaliate=Retaliate,fighting=Fighting>=0?D.enemies[Fighting].id:"",
            stance=StanceId,qp=g.QuestPoints,style=Style,reach=Reach>0?Reach:1.65f,speed=Speed,food=FoodWait};
        v["skills"]=D.skills.Select((k,i)=>{int n=g.NextThreshold(i);int lv=g.Level(i);var th=D.skills[i].thresholds;return new{k.id,level=lv,xp=g.Xp(i),prev=lv>=1&&lv<=th.Length?th[lv-1]:0,next=n<0?(int?)null:n};}).ToArray();
        v["bag"]=slots.Select(id=>id==null?null:(object)new{id,count=g.Quantity(id)}).ToArray();
        v["gear"]=Gear.ToDictionary(kv=>kv.Key,kv=>(object)new{kv.Value.id,kv.Value.count});
        string[] styles={"melee","ranged","magic"};
        v["bonus"]=new{accuracy=styles.ToDictionary(s=>s,s=>Bonus("accuracy",s)),power=styles.ToDictionary(s=>s,s=>Bonus("power",s)),defence=styles.ToDictionary(s=>s,s=>Bonus("defence",s))};
        if(OpenBankDef is {} bk)v["bank"]=new{bk.id,bk.name,bk.kind,items=Bank.OrderBy(kv=>Array.FindIndex(D.items,m=>m.id==kv.Key)).Select(kv=>new{id=kv.Key,count=kv.Value}).ToArray(),used=Bank.Count,capacity=D.bankRules?.capacity??400,withdraw=CanWithdraw(bk)};
        v["packs"]=Packs.Select(pk=>new{id="pack:"+pk.id,x=MathF.Round(pk.x,2),z=MathF.Round(pk.z,2),pk.left,items=pk.items.Select(kv=>new{id=kv.Key,count=kv.Value}).ToArray()}).ToArray();
        v["keeper"]=Keeper.Select(kv=>new{id=kv.Key,count=kv.Value}).ToArray();
        v["quests"]=D.quests.Select((q,i)=>{
            int st=g.Stage(i);bool open=g.QuestAvailable(i);
            string status=st>=q.stages.Length?"complete":open&&st>0?"in_progress":"not_started";
            return new{q.id,status,stage=st,of=q.stages.Length,objective=status=="in_progress"?q.stages[st].objective:""};
        }).ToArray();
        if(Talking>=0&&!Moving&&!pending.HasValue){
            var at=g.CurrentTargetPosition(Talking);
            var topics=Topics(Talking).Select(i=>new{key=D.actions[i].id,label=D.actions[i].label}).ToArray();
            if(Dist(at.X,at.Z)<=2.3f&&topics.Length>0)v["talk"]=new{id=D.targets[Talking].id,name=D.targets[Talking].name,topics};
        }
        LessonView(v);
        if(say!=null)v["say"]=say;
    }
    // pt3 blocker (blind playtest 3): The True Line starts at stage 0 with an enter volume, the
    // arrival point the walking lesson's arrow leads to (2.3 m reach, GameplaySession.CanUse).
    // With the lessons skipped nothing leads there, and Talk-to Maelin, Hollis, Wynn, Nan or
    // Tovin stops at the person, never within reach of the point: every person then had
    // nothing to say and the quest could not start. RuneScape starts a quest by talking to
    // its people (pre-EoC quest start: "Speak to ..."), so a player standing at one of the
    // quest's people, in conversation, meets the quest's own arrival as if they had walked
    // onto it. The enter action, its flags and its stage rules are the content's, unchanged;
    // only the point the session measures from is the volume's own for that one tick.
    (float x,float z)? QuestMeet(){
        if(Talking<0||Moving||pending.HasValue||Fighting>=0||Game.ChannelAction>=0||Game.Carry.Length>0)return null;
        if(D.targets[Talking].kind!="npc")return null;
        var who=Game.CurrentTargetPosition(Talking);if(Dist(who.X,who.Z)>2.3f)return null;
        for(int i=0;i<D.actions.Length;i++){
            var a=D.actions[i];
            if(a.kind!="enter"||a.minStage!=0||a.maxStage!=0||string.IsNullOrEmpty(a.quest)||!Offered(i))continue;
            int q=Quest(a.quest);if(q<0||!Game.QuestAvailable(q)||Game.Stage(q)!=0)continue;
            if(!Presentation.Actions(Talking).Any(k=>D.actions[k].quest==a.quest))continue;
            int ti=Index(a.target);if(!Visible(ti))continue;
            var p=Game.CurrentTargetPosition(ti);return (p.X,p.Z);
        }
        return null;
    }
    public IEnumerable<int> Topics(int target)=>Presentation.Actions(target).Where(i=>Presentation.Topic(D.actions[i])&&Offered(i));
    // Latest dialogue, split by speaker: from the action this player chose, or
    // any new feedback that is authored dialogue (shared work, enter scenes).
    void Speech(){
        var f=Game.Feedback;int a=Asked;Asked=-1;
        bool fresh=f!=lastFeedback;lastFeedback=f;
        if(!fresh&&(a<0||D.actions[a].text!=f))return;
        int owner=a>=0&&D.actions[a].text==f?a:Presentation.Owner(f);
        if(owner<0)return;
        var lines=Presentation.Lines(f,owner);if(lines==null)return;
        var first=lines.FirstOrDefault(l=>l.who!="")??lines[0];
        say=new{n=++sayN,first.who,first.name,first.head,lines};
    }
    public List<object> Options(int ti){
        var t=D.targets[ti];var o=new List<object>();
        int ei=Array.FindIndex(D.enemies,e=>e.target==t.id);
        if(ei>=0&&CanFight(ei))o.Add(new{o="Attack",op="attack",key=D.enemies[ei].id});
        if(t.kind=="npc")o.Add(new{o="Talk-to",op="talk",key=t.id});
        foreach(var i in Presentation.Actions(ti)){
            var a=D.actions[i];
            if(t.kind=="npc"&&Presentation.Topic(a)||!Offered(i))continue;
            // Polish 4 (playtest 3): a fire offered "Cook dried game strips" before the player had
            // anything to cook. Pre-EoC RuneScape cooks by using the food on the fire, so the choice
            // only exists once you hold the food. A make or use action with inputs is listed once the
            // player holds at least one of them; a missing other input is then explained on refusal.
            // Polish 5 (blind playtest 4, r2_45): holding only the fuel (timber) listed "Cook" at the
            // fire with no food in the pack. The first input is the thing worked (the raw food, as
            // RuneScape's "Use Raw X -> Fire"); the choice shows only while that is held.
            if((a.kind=="craft"||a.kind=="consume")&&a.inputs.Length>0&&Game.Quantity(a.inputs[0].id)<=0)continue;
            // WS5: an enter volume is offered as a walk onto the spot ("Wade into the shallows"):
            // arriving there starts it, as before. A first-time player had nothing to click.
            if(a.kind=="enter"){if(string.IsNullOrEmpty(a.label))continue;var at=Game.CurrentTargetPosition(ti);o.Add(new{o=a.label,op="move",key="",x=MathF.Round(at.X,2),z=MathF.Round(at.Z,2)});continue;}
            o.Add(new{o=a.label,op="act",key=a.id});
        }
        o.Add(new{o="Examine",op="examine",key=t.id});
        return o;
    }
    public IEnumerable<object> Nearby(){
        foreach(var t in D.targets){
            if(!Placed(t.id))continue;
            int ti=Index(t.id);var pos=Game.CurrentTargetPosition(ti);
            if(Dist(pos.X,pos.Z)>24||!Game.TargetVisible(ti))continue;
            // WS3: a roaming person is listed at their post (the view stays still);
            // the live position goes in the frame's fast path (`np`).
            if(Wander.Roams(ti)){var h=Wander.Home(ti);pos=new GameplayPoint(h.x,h.z);}
            int i=Array.FindIndex(D.enemies,e=>e.target==t.id);
            // WS5: a slain creature with something to take from it (a harvest) stays listed
            // as a corpse until that is done, so the player can click it; others vanish.
            if(i>=0&&!CanFight(i)){
                if(!Presentation.Actions(ti).Any(a=>D.actions[a].kind!="enter"&&Offered(a)))continue;
                yield return new{t.id,t.name,t.kind,x=MathF.Round(pos.X,2),z=MathF.Round(pos.Z,2),dead=true,opts=Options(ti)};
                continue;
            }
            var e=i<0?null:Encounters.View(this,i);
            yield return new{t.id,t.name,t.kind,x=MathF.Round(pos.X,2),z=MathF.Round(pos.Z,2),hp=e?.health,max=i<0?(int?)null:Encounters.MaxHealth(D.enemies[i]),wind=e?.windup,lvl=i<0?(int?)null:Presentation.EnemyLevel(D.enemies[i]),calm=i>=0&&Encounters.RoleOf(D.enemies[i])==Encounters.Role.Passive?true:(bool?)null,opts=Options(ti)};   // polish 7 (additive): passive creatures, never taken for a lesson's foe
        }
        // Foundation pseudo-entities: banks, your own recovery packs, the recovery keeper.
        foreach(var b in D.banks??Array.Empty<BankDefinition>()){
            var at=BankPoint(b);if(Dist(at.x,at.z)>24||!BankAvailable(b))continue;
            yield return new{id="bank:"+b.id,b.name,kind="bank",x=MathF.Round(at.x,2),z=MathF.Round(at.z,2),opts=new object[]{new{o=b.kind=="deposit_chest"?(CanWithdraw(b)?"Open":"Deposit"):"Bank",op="bank",key=b.id},new{o="Examine",op="examine",key="bank:"+b.id}}};
        }
        foreach(var pk in Packs){
            if(Dist(pk.x,pk.z)>24)continue;
            yield return new{id="pack:"+pk.id,name="Your pack",kind="pack",x=MathF.Round(pk.x,2),z=MathF.Round(pk.z,2),opts=new object[]{new{o="Take-all",op="pack",key="pack:"+pk.id}}};
        }
        if(Keeper.Count>0)foreach(var (id,kx,kz) in KeeperPoints()){
            if(Dist(kx,kz)>24)continue;
            yield return new{id,name="Recovery keeper",kind="keeper",x=MathF.Round(kx,2),z=MathF.Round(kz,2),opts=new object[]{new{o="Reclaim",op="reclaim",key=id}}};
        }
        foreach(var f in FerryEntities())yield return f;
    }
}
