using System.Collections.Concurrent;
using System.Diagnostics;
using System.Net.WebSockets;
using System.Text.Json;
using System.Threading.Channels;
using System.Security.Cryptography;
using Caelmor.Runtime.Gameplay;
using Caelmor.Runtime.InterestManagement;
using Caelmor.Runtime.Tick;
using static Content;

record Input(int n,string op,string key,float x,float z,int[]? a=null);   // a: WS1 profile look
sealed class Link(Guid id)
{
    public readonly Guid Id=id;
    public Resident P;
    public Resident.Checkpoint? Saved;
    public readonly Channel<Input> Inbox=Channel.CreateBounded<Input>(12);
    public readonly Channel<byte[]> Outbox=Channel.CreateBounded<byte[]>(new BoundedChannelOptions(5){FullMode=BoundedChannelFullMode.Wait});
    public volatile bool Closed;
    public bool Catalogued;
    readonly Dictionary<int,int> looks=new();
    public int Ack,Denied;
    string prior="";long viewTick=-1000;int sx=int.MinValue,sz=int.MinValue;long full=-1000;
    readonly Dictionary<int,(int x,int z)> sent=new();
    // WS2 replication state.
    int lastE=-1,lastRn=-1,lastHp=-1,lastMax=-1,lastCl=-1;string lastDst="";
    readonly Dictionary<string,string> enemies=new();
    readonly Dictionary<string,(int x,int z)> walkers=new();   // WS3 roaming people sent
    public void Receive(Authority host,Input c){
        if(c.n<=Ack||c.op==null){Denied++;return;}
        Ack=c.n;
        bool Send(int type,int a=0,int b=0)=>host.Submit(P,type,a,b);
        bool Move(float x,float z)=>float.IsFinite(x)&&float.IsFinite(z)&&Math.Abs(x)<=2900&&Math.Abs(z)<=2900&&Send(1,(int)Math.Round(x*1000),(int)Math.Round(z*1000));
        int i;
        // Interactions need the target in view (24 m, the interest radius): an
        // entity is clicked in the world, never travelled to from the journal.
        bool InView(string target){var at=P.Game.CurrentTargetPosition(Index(target));return P.Dist(at.X,at.Z)<=24;}
        bool Refuse(string notice){P.Notice=notice;return false;}
        // WS4: on the ferry (a crossing cutscene) only the scene, lessons and settings are heard.
        if(P.OnFerry&&c.op is not ("scene" or "learn" or "lessons" or "save" or "retaliate" or "run" or "sprint" or "slot" or "stance")){P.Notice="You are on the ferry.";Denied++;return;}
        if(c.op!="sprint"&&c.op!="run"&&c.op!="retaliate"&&c.op!="examine"&&c.op!="save"&&c.op!="learn"&&c.op!="scene"&&c.op!="lessons")P.Talking=-1;
        if(c.op!="cross"&&c.op!="learn"&&c.op!="lessons"&&c.op!="scene")P.CrossAsk=null;
        // Things a player did, for the instruction steps (Host/Lessons.cs).
        switch(c.op){case "move":P.Learn("walk");break;case "examine":P.Learn("examine");break;case "talk":P.Learn("talk");break;case "eat":P.Learn("eat");break;
            // An eat option at a fire (a consume action) is eating too, for the eating lesson.
            case "act" or "use" when Array.FindIndex(Data.actions,a=>a.id==c.key) is var ea&&ea>=0&&Data.actions[ea].kind=="consume":P.Learn("eat");break;
            case "equip":P.Learn("equip");break;case "stance":P.Learn("stance");break;case "bank":P.Learn("bank");break;case "run" or "sprint":if(c.x>0)P.Learn("run");break;}
        string? Did(string? refusal){if(refusal!=null){P.Notice=refusal;return null;}P.SaveRequested=true;return "";}
        int Count(float v)=>v>=1&&v<=int.MaxValue&&v==MathF.Floor(v)?(int)v:0;
        // Walk to a point, then act on arrival (bank, pack, keeper): at once when already there.
        bool Reach(int kind,string key,float x,float z){
            P.ArriveAt(kind,key,x,z);
            if(P.Dist(x,z)<=2.3f&&!P.Moving)return true;
            return Send(11,(int)Math.Round(x*1000),(int)Math.Round(z*1000));
        }
        bool accepted=c.op switch{
            "move"=>Move(c.x,c.z),
            "act" or "use"=>(i=Array.FindIndex(Data.actions,a=>a.id==c.key))>=0&&Data.actions[i].kind!="enter"&&P.Offered(i)&&InView(Data.actions[i].target)&&(P.Missing(i) is not {} miss||Refuse(miss))&&Send(c.op=="act"?2:7,i),
            "attack"=>(i=Array.FindIndex(Data.enemies,e=>e.id==c.key))>=0&&P.CanFight(i)&&InView(Data.enemies[i].target)&&Send(3,i),
            "talk"=>Placed(c.key??"")&&(i=Index(c.key))>=0&&Data.targets[i].kind=="npc"&&P.Game.TargetVisible(i)&&InView(c.key)&&Talk(i),
            "examine"=>(c.key!=null&&c.key.StartsWith("ferry:")?P.FerryExamine(c.key):Presentation.Examine(c.key??"")) is {Length:>0} ex&&(P.Notice=ex)!=null,
            // WS4: lessons, cutscenes and crossings (Host/Lessons.cs).
            "learn"=>Lessons.ClientEvents.Contains(c.key??"")&&Learned(c.key!),
            "lessons"=>c.x==0&&P.TutorialActive&&Skipped(),
            "scene"=>P.EndScene()||true,
            "cross"=>Lessons.Crossings.FirstOrDefault(x=>x.id==c.key) is {} cr&&(c.x<0?(P.CrossAsk=null)==null:CrossAt(cr,c.x>0)),
            "slot"=>c.x==MathF.Floor(c.x)&&c.z==MathF.Floor(c.z)&&P.Swap((int)c.x,(int)c.z),
            "profile"=>Presentation.Check(c.key,c.a) is {} pr&&P.SetProfile(pr),
            // Foundation: equipment, stance, banks, recovery packs (contract .work/sys/contract.md).
            "equip"=>Did(P.Equip(c.key??""))!=null,
            "unequip"=>Did(P.Unequip(c.key??""))!=null,
            "stance"=>P.SetStance(c.key??""),
            "bank"=>Data.banks?.FirstOrDefault(b=>b.id==c.key) is {} bk&&(P.BankAvailable(bk)||Refuse("That is not open to you yet."))&&Resident.BankPoint(bk) is var bp&&P.Dist(bp.x,bp.z)<=24&&Reach(1,bk.id,bp.x,bp.z),
            "deposit"=>Did(P.Deposit(c.key??"",Count(c.x)))!=null&&Learned("deposit"),
            "withdraw"=>Did(P.Withdraw(c.key??"",Count(c.x)))!=null&&Learned("withdraw"),
            "closebank"=>(P.OpenBank=null)==null,
            "pack"=>P.Packs.FirstOrDefault(pk=>"pack:"+pk.id==c.key) is {} pk&&P.Dist(pk.x,pk.z)<=24&&Reach(2,pk.id.ToString(),pk.x,pk.z),
            "reclaim"=>P.Keeper.Count>0&&Resident.KeeperPoints().FirstOrDefault(k=>k.id==c.key) is {id:not null} kp&&P.Dist(kp.x,kp.z)<=24&&Reach(3,kp.id,kp.x,kp.z),
            "drop"=>Refuse("You keep hold of it."),
            // Food pacing (CPF §3.2): one item per 1.8 s; eating delays the next attack by 1.2 s.
            "eat"=>(i=Array.FindIndex(Data.items,m=>m.id==c.key&&m.heal>0))>=0&&(P.FoodWait<=0||Refuse("You are still eating."))&&Send(5,i)&&Ate(),
            // WS2: run toggle (sprint kept as its name); refused at zero energy.
            "sprint" or "run"=>(c.x<=0||P.Energy>0)&&Send(8,c.x>0?1:0),
            "retaliate"=>Send(10,c.x>0?1:0),
            "cancel"=>Send(4),
            "save"=>Send(6),
            _=>false
        };
        if(!accepted)Denied++;
        // WS5d: an answer keeps the conversation open (pre-EoC RuneScape returns to the
        // person's options), so a step that takes several answers is one conversation.
        else if(c.op=="act"&&Array.FindIndex(Data.actions,a=>a.id==c.key) is var ai&&ai>=0&&Presentation.Topic(Data.actions[ai])&&Index(Data.actions[ai].target) is var ti&&ti>=0&&Data.targets[ti].kind=="npc"){P.Talking=ti;P.TalkKept=true;}
        bool Ate(){P.FoodWait=Resident.FoodTicks;P.AttackWait+=Resident.FoodAttackDelay;return true;}
        bool Learned(string ev){P.Learn(ev);return true;}
        bool Skipped(){P.LessonsOff=true;P.SaveRequested=true;P.Notice="Lessons are off. Every tab is open; your journal still shows what comes next.";return true;}
        bool CrossAt(Lessons.Crossing cr,bool confirm){
            var r=P.Cross(cr.id,confirm);
            if(r==null){var at=P.Offer(cr)==true?cr.Near:cr.Far;return Reach(4,cr.id,at.x,at.z);}
            if(r.Length>0)P.Notice=r;
            return r.Length==0;
        }
        bool Talk(int t){
            // pt3: the person's options always show on the first Talk-to, a single one included
            // (pre-EoC RuneScape: Talk-to opens the conversation, then you pick what to say),
            // so a step that says "pick a reply" has a reply to pick at once.
            var topics=P.Topics(t).ToArray();
            P.Talking=t;P.TalkKept=false;return Send(9,t,topics.Length==0?1:0);
        }
    }
    // Delta replication: centimetre integers, peers only when they enter, move or
    // leave the 24 m interest radius, a full refresh every 5 s, and the journal
    // only when it changes.
    public byte[] Frame(Authority host,ZoneSpatialIndex index,List<EntityHandle> found){
        var p=P;long tick=host.Tick;
        bool refresh=tick-full>=50;if(refresh){full=tick;sent.Clear();}
        found.Clear();
        index.Query(new ZoneInterestQuery(Authority.Zone,Host.Cell(p),25),found);
        List<int[]>? moved=null;List<int>? gone=null;List<object[]>? people=null;
        var seen=new HashSet<int>();
        foreach(var e in found){
            if(e.Equals(p.Key))continue;var o=host.World[e];
            if(p.Dist(o.X,o.Z)>24)continue;
            int k=o.Key.Value,x=(int)MathF.Round(o.X*100),z=(int)MathF.Round(o.Z*100);seen.Add(k);
            // Art pass B5: the 4th entry is the item in the peer's main hand ("" for none), so others see it wielded; a change of it resends the entry.
            string wield=o.Gear.TryGetValue("main_hand",out var wg)?wg.id:"";int lk=HashCode.Combine(o.ProfileVersion,wield);
            if(!looks.TryGetValue(k,out var lv)||lv!=lk||refresh){looks[k]=lk;(people??=new()).Add(new object[]{k,o.Profile?.name??"",o.Profile?.look??Presentation.DefaultLook,wield});}
            if(sent.TryGetValue(k,out var q)&&q.x==x&&q.z==z)continue;
            sent[k]=(x,z);(moved??=new()).Add(new[]{k,x,z});
        }
        foreach(var k in sent.Keys)if(!seen.Contains(k))(gone??=new()).Add(k);
        if(gone!=null)foreach(var k in gone){sent.Remove(k);looks.Remove(k);}
        var v=new Dictionary<string,object?>{["journal"]=p.State(),["near"]=p.Nearby()};
        p.Extra(v);
        var view=JsonSerializer.Serialize(v,Content.Json);
        bool update=view!=prior||tick-viewTick>=100;
        if(update){prior=view;viewTick=tick;}
        int mx=(int)MathF.Round(p.X*100),mz=(int)MathF.Round(p.Z*100);
        bool self=mx!=sx||mz!=sz||refresh;sx=mx;sz=mz;
        var game=p.Game;
        var frame=new Dictionary<string,object>{["t"]=tick,["a"]=Ack};
        if(Denied>0)frame["d"]=Denied;
        if(self){frame["me"]=p.Key.Value;frame["x"]=mx;frame["z"]=mz;}
        if(p.Moving)frame["m"]=1;
        // Polish 5 (r2_53..57): an interrupted channel leaves the session's remaining count behind
        // (channel -1, remaining > 0); the spinner stayed over the head to the crossing. Only a live channel counts.
        if(p.Channelling)frame["w"]=game.ChannelRemaining;
        int rise=game.Presentation(0).remaining;if(rise>0)frame["r"]=rise;
        if(refresh)frame["f"]=1;
        if(moved!=null)frame["p"]=moved;
        if(gone!=null)frame["g"]=gone;
        if(people!=null)frame["pl"]=people;
        if(update)frame["v"]=view;
        // WS2 fields (.work/ws2/contract.md section 2).
        int en0=(int)MathF.Floor(p.Energy);if(en0!=lastE||refresh){lastE=en0;frame["e"]=en0;}
        int rn=p.Run?1:0;if(rn!=lastRn||refresh){lastRn=rn;frame["rn"]=rn;}
        int hp=game.Health,hmax=game.MaxHealth;if(hp!=lastHp||hmax!=lastMax||refresh){lastHp=hp;lastMax=hmax;frame["hp"]=new[]{hp,hmax};}
        // Foundation: level-ups, XP drops, combat level, quest-complete scroll (contract §2).
        if(game.LevelUps.Count>0)frame["lv"]=game.LevelUps.Select(u=>new object[]{Data.skills[u.skill].id,u.level}).ToArray();
        if(p.DeathEvent is {} dd){frame["dd"]=dd;p.DeathEvent=null;}
        if(p.SceneEvent is {} cs){frame["cs"]=cs;p.SceneEvent=null;}   // WS4 cutscene, once
        if(game.XpGains.Count>0)frame["xp"]=game.XpGains.Select(u=>new object[]{Data.skills[u.skill].id,u.amount}).ToArray();
        int cl=p.CombatLevel;if(cl!=lastCl||refresh){lastCl=cl;frame["cl"]=cl;}
        foreach(var q in game.QuestsCompleted){var qd=Data.quests[q];
            frame["qc"]=new{qd.id,qd.name,qp=qd.questPoints,xp=game.QuestXpPaid.Where(x=>x.quest==q).GroupBy(x=>x.skill).Select(g=>new object[]{Data.skills[g.Key].id,g.Sum(x=>x.amount)}).ToArray(),rewards=qd.presentation?.rewards??Array.Empty<string>()};}
        var dst=p.Dst is {} dq?$"{(int)MathF.Round(dq.x*100)},{(int)MathF.Round(dq.z*100)}":"";
        if(dst!=lastDst||refresh&&dst!=""){lastDst=dst;frame["dst"]=p.Dst is {} d2?new[]{(int)MathF.Round(d2.x*100),(int)MathF.Round(d2.z*100)}:Array.Empty<int>();}
        List<object[]>? hits=null;
        foreach(var h in Encounters.Hits)if(p.Dist((float)h[4],(float)h[5])<=24)(hits??=new()).Add(new[]{h[0],h[1],h[2],h[3]});
        if(hits!=null)frame["hits"]=hits;
        if(refresh)enemies.Clear();
        List<object[]>? en=null;var seenE=new HashSet<string>();
        foreach(var row in Encounters.Seen(p)){
            var id=(string)row[0];seenE.Add(id);var sig=string.Join(",",row.Skip(1));
            if(enemies.TryGetValue(id,out var old)&&old==sig)continue;
            enemies[id]=sig;(en??=new()).Add(row);
        }
        List<string>? eg=null;
        foreach(var id in enemies.Keys)if(!seenE.Contains(id))(eg??=new()).Add(id);
        if(eg!=null)foreach(var id in eg)enemies.Remove(id);
        if(en!=null)frame["en"]=en;
        if(eg!=null)frame["eg"]=eg;
        // WS3 roaming people: [id, x, z] on change and on a full refresh; ids that left.
        if(refresh)walkers.Clear();
        List<object[]>? np=null;var seenW=new HashSet<string>();
        foreach(var row in Wander.Seen(p)){
            var id=(string)row[0];seenW.Add(id);var at=((int)row[1],(int)row[2]);
            if(walkers.TryGetValue(id,out var old)&&old==at)continue;
            walkers[id]=at;(np??=new()).Add(row);
        }
        List<string>? ng=null;
        foreach(var id in walkers.Keys)if(!seenW.Contains(id))(ng??=new()).Add(id);
        if(ng!=null)foreach(var id in ng)walkers.Remove(id);
        if(np!=null)frame["np"]=np;
        if(ng!=null)frame["ng"]=ng;
        return JsonSerializer.SerializeToUtf8Bytes(frame,Content.Json);
    }
}
// Checkpoint publication off the world thread, one ordered queue. A rejoin
// waits for its own pending write before its checkpoint is read.
static class Saves
{
    static readonly BlockingCollection<(Guid id,string file,string text,Action<string> validate)> queue=new();
    static readonly ConcurrentDictionary<Guid,int> pending=new();
    public static long Written,Failed;public static double WorstMs;
    static Saves(){new Thread(()=>{
        foreach(var (id,file,text,validate) in queue.GetConsumingEnumerable()){
            var t=Stopwatch.GetTimestamp();
            try{new AtomicTextCheckpoint(file).Write(text,validate);Interlocked.Increment(ref Written);}
            catch(Exception ex){Interlocked.Increment(ref Failed);Console.Error.WriteLine("Save failed "+ex.Message);}
            WorstMs=Math.Max(WorstMs,Stopwatch.GetElapsedTime(t).TotalMilliseconds);
            pending.AddOrUpdate(id,0,(_,n)=>n-1);
        }}){IsBackground=true,Name="checkpoint writer"}.Start();}
    public static int Depth=>queue.Count;
    public static void Put(Resident p,long tick){
        var text=p.Capture(tick);var r=p;
        pending.AddOrUpdate(p.Id,1,(_,n)=>n+1);
        queue.Add((p.Id,p.File,text,r.Validate));
    }
    public static async Task<Resident.Checkpoint?> Load(Guid id,string root){
        while(pending.TryGetValue(id,out var n)&&n>0)await Task.Delay(5);
        var file=new AtomicTextCheckpoint(Path.Combine(root,id.ToString("N")+".save"));
        return file.Exists?Resident.Parse(file.Read(_=>{})):null;
    }
    public static void Flush(){while(queue.Count>0||pending.Values.Any(n=>n>0))Thread.Sleep(5);}
}
static partial class Host
{
    static readonly ConcurrentQueue<Link> waiting=new();
    static readonly List<Link> all=new();
    static readonly ZoneSpatialIndex grid=new(12);
    static readonly string run=Environment.GetEnvironmentVariable("TRIAL_RUN") switch{"test"=>"test","bench"=>"bench",_=>"local"};
    static readonly string root=Path.Combine(World.Work,run);
    static string lastRefusal="";
    static long inbound,outbound;
    static readonly List<double> ms=new();
    static int deadlines,joinsThisRun;static double worstJoinMs;
    static Authority world;
    const int MaxJoinsPerTick=6;
    static readonly JsonSerializerOptions wire=new(){UnmappedMemberHandling=System.Text.Json.Serialization.JsonUnmappedMemberHandling.Disallow};
    static readonly List<EntityHandle> scratch=new();
    public static ZonePosition Cell(Resident p)=>new((int)Math.Floor(p.X),(int)Math.Floor(p.Z));
    static void Close(Link l,bool save=true){
        if(save)try{Saves.Put(l.P,world.Tick);}catch(Exception ex){Console.Error.WriteLine("Disconnect save failed "+ex.Message);}
        grid.Remove(l.P.Key);world.Leave(l.P);l.Outbox.Writer.TryComplete();all.Remove(l);
    }
    static void Frame(bool bench=false){
        foreach(var l in all.ToArray()){
            if(l.Closed){Close(l,!bench);continue;}
            if(l.Inbox.Reader.TryRead(out var c))l.Receive(world,c);
        }
        int joins=0;
        while(joins<MaxJoinsPerTick&&waiting.TryDequeue(out var link)){
            if(link.Closed||all.Any(l=>l.Id==link.Id)){link.Outbox.Writer.TryComplete();continue;}
            var t=Stopwatch.GetTimestamp();
            try{link.P=world.Join(link.Id,root,link.Saved);all.Add(link);joins++;joinsThisRun++;}
            catch(Exception ex){lastRefusal=ex.Message;Console.Error.WriteLine("Join failed "+ex.Message);link.Outbox.Writer.TryComplete();}
            worstJoinMs=Math.Max(worstJoinMs,Stopwatch.GetElapsedTime(t).TotalMilliseconds);
        }
        Resident.Budget.Restart();
        world.Step();
        Phase[0]=Math.Max(Phase[0],Resident.Budget.Elapsed.TotalMilliseconds);
        Nav.Stream(all.Select(l=>(l.P.X,l.P.Z)));
        Phase[1]=Math.Max(Phase[1],Resident.Budget.Elapsed.TotalMilliseconds);
        foreach(var l in all){
            grid.Upsert(l.P.Key,Authority.Zone,Cell(l.P));
            // Periodic checkpoints are staggered by entity so they never arrive together.
            if(!bench&&(l.P.SaveRequested||world.Tick%300==l.P.Key.Value%300))
                try{Saves.Put(l.P,world.Tick);}catch(Exception ex){l.P.SaveRequested=false;l.P.Notice="Save failed";Console.Error.WriteLine(ex.Message);}
        }
        var fstart=Resident.Budget.Elapsed.TotalMilliseconds;
        foreach(var l in all){
            // WS1: the static catalogue goes once, ahead of the first frame.
            if(!l.Catalogued){l.Catalogued=true;if(bench)outbound+=Presentation.Catalogue.Length;else if(!l.Outbox.Writer.TryWrite(Presentation.Catalogue))l.Closed=true;}
            var bytes=l.Frame(world,grid,scratch);
            FrameTap?.Invoke(l,bytes);
            if(bench)outbound+=bytes.Length;
            else if(!l.Outbox.Writer.TryWrite(bytes))l.Closed=true;
        }
        Phase[2]=Math.Max(Phase[2],Resident.Budget.Elapsed.TotalMilliseconds-fstart);
    }
    public static readonly double[] Phase=new double[3];
    public static Action<Link,byte[]>? FrameTap;   // proofs only
    static object Metrics(){
        var t=ms.Order().ToArray();
        double at(double p)=>t.Length==0?0:t[(int)((t.Length-1)*p)];
        using var proc=Process.GetCurrentProcess();
        return new{tick=world.Tick,clients=all.Count,samples=t.Length,p50=at(.5),p95=at(.95),p99=at(.99),max=at(1),deadlines,
            collision=Nav.Resident,loads=Nav.Loads,drops=Nav.Drops,joins=joinsThisRun,worstJoinMs,saves=Saves.Written,saveFailures=Saves.Failed,saveWorstMs=Saves.WorstMs,saveDepth=Saves.Depth,
            kills=Encounters.Kills,sharedCredits=Encounters.SharedCredits,deferredPlans=Resident.Deferred,phaseStep=Phase[0],phaseStream=Phase[1],phaseFrames=Phase[2],paths=Nav.Paths,pathMs=Nav.PathMs,worstPathMs=Nav.WorstPathMs,worstPath=Nav.WorstPath,
            workingSet=proc.WorkingSet64,cpu=proc.TotalProcessorTime.TotalSeconds,heap=GC.GetTotalMemory(false),
            gen0=GC.CollectionCount(0),gen2=GC.CollectionCount(2),inbound,outbound};
    }
    static void Run(CancellationToken stop){
        world=new();
        var timer=Stopwatch.StartNew();
        double due=0;
        while(!stop.IsCancellationRequested){
            var start=timer.Elapsed.TotalMilliseconds;
            Frame();
            ms.Add(timer.Elapsed.TotalMilliseconds-start);
            if(ms.Count>36000)ms.RemoveRange(0,6000);
            if(world.Tick%50==0)Console.WriteLine(JsonSerializer.Serialize(Metrics()));
            due+=100;
            var left=due-timer.Elapsed.TotalMilliseconds;
            if(left<=0){deadlines++;if(left< -500)due=timer.Elapsed.TotalMilliseconds;}
            else stop.WaitHandle.WaitOne((int)Math.Ceiling(left));
        }
        foreach(var l in all.ToArray())Close(l);
        Saves.Flush();
    }
    static async Task Socket(HttpContext ctx,Guid id){
        using var ws=await ctx.WebSockets.AcceptWebSocketAsync();
        using var cancel=CancellationTokenSource.CreateLinkedTokenSource(ctx.RequestAborted);
        var l=new Link(id);
        // Checkpoint read and parse happen here, off the world thread.
        try{l.Saved=await Saves.Load(id,root);}catch(Exception ex){Console.Error.WriteLine("Checkpoint unreadable "+ex.Message);return;}
        waiting.Enqueue(l);
        async Task Read(){
            byte[] buf=new byte[512];
            while(true){
                var r=await ws.ReceiveAsync(new ArraySegment<byte>(buf),cancel.Token);
                if(r.MessageType!=WebSocketMessageType.Text||!r.EndOfMessage)break;
                Interlocked.Add(ref inbound,r.Count);
                var c=JsonSerializer.Deserialize<Input>(buf.AsSpan(0,r.Count),wire);
                if(c==null||!l.Inbox.Writer.TryWrite(c))break;
            }
        }
        async Task Write(){
            await foreach(var frame in l.Outbox.Reader.ReadAllAsync(cancel.Token)){
                await ws.SendAsync(new ArraySegment<byte>(frame),WebSocketMessageType.Text,true,cancel.Token);
                Interlocked.Add(ref outbound,frame.Length);
            }
        }
        var read=Read();var write=Write();
        await Task.WhenAny(read,write);
        l.Closed=true;cancel.Cancel();
        try{await Task.WhenAll(read,write);}
        catch(Exception e)when(e is WebSocketException or OperationCanceledException or JsonException){}
    }
    // Static client files: an allow-list of folders and extensions, so a new
    // location folder is served without any host change.
    static string? Asset(string path){
        string Under(string baseDir,string rel){var f=Path.GetFullPath(Path.Combine(baseDir,rel));return f.StartsWith(Path.GetFullPath(baseDir)+Path.DirectorySeparatorChar)?f:"";}
        var whisper=Path.Combine(World.Root,"../Whisperflow");
        string f=path switch{
            "/"=>Path.Combine(World.Root,"index.html"),
            "/world.json" or "/world.bin"=>Path.Combine(World.Work,path[1..]),
            "/bend.bin"=>Path.Combine(whisper,"bend.bin"),
            _ when path.StartsWith("/whisperflow/")&&path.EndsWith(".js")&&!path[13..].Contains('/')=>Under(whisper,path[13..]),
            _ when path.StartsWith("/core/")||path.StartsWith("/locations/")||path.StartsWith("/kit/")||path.StartsWith("/node_modules/three/")=>Under(World.Root,path[1..]),
            _=>""
        };
        var ext=Path.GetExtension(f);
        return f!=""&&File.Exists(f)&&(path=="/"||ext is ".js" or ".json" or ".bin" or ".png" or ".jpg" or ".glb")?f:null;
    }
    public static void Main(string[] args){
        Console.WriteLine(Identity+" "+Layout+" graph "+Nav.GraphNodes);
        SaveV2.Backup(root,World.Work);   // save v2: copy pre-v2 saves before any can migrate
        if(args.Length>0){Proof(args);return;}
        Directory.CreateDirectory(root);
        string secretFile=Path.Combine(root,"secret");
        if(!File.Exists(secretFile))File.WriteAllBytes(secretFile,RandomNumberGenerator.GetBytes(32));
        var secret=File.ReadAllBytes(secretFile);
        string Sign(Guid id)=>Convert.ToHexString(HMACSHA256.HashData(secret,id.ToByteArray()));
        string url="http://"+(Environment.GetEnvironmentVariable("LOWMARK_BIND")??"127.0.0.1")+":"+(Environment.GetEnvironmentVariable("LOWMARK_PORT")??(run switch{"test"=>"4217","bench"=>"4218",_=>"4216"}));
        var builder=WebApplication.CreateBuilder();
        builder.Logging.ClearProviders();
        var app=builder.Build();
        app.Urls.Add(url);app.UseWebSockets();
        string origin=Environment.GetEnvironmentVariable("LOWMARK_ORIGIN")??url;
        // The same port reached as localhost (or [::1]) is the same page: accept those loopback origins too.
        string port=url[(url.LastIndexOf(':')+1)..];
        bool Loopback(string o)=>o=="http://localhost:"+port||o=="http://[::1]:"+port||o=="http://127.0.0.1:"+port;
        app.Run(async ctx=>{
            var path=ctx.Request.Path.Value??"/";
            var token=(ctx.Request.Cookies["lowmark"]??"").Split('.');
            Guid id=default;
            bool known=token.Length==2&&Guid.TryParseExact(token[0],"N",out id)&&Sign(id)==token[1];
            if(path=="/live"){
                var o=ctx.Request.Headers.Origin.ToString();
                if(!known||o!=url&&o!=origin&&!Loopback(o)||!ctx.WebSockets.IsWebSocketRequest){ctx.Response.StatusCode=403;return;}
                await Socket(ctx,id);return;
            }
            var f=Asset(path);
            if(f==null){ctx.Response.StatusCode=404;return;}
            if(path=="/"&&!known){
                id=Guid.NewGuid();
                ctx.Response.Cookies.Append("lowmark",id.ToString("N")+"."+Sign(id),new CookieOptions{HttpOnly=true,SameSite=SameSiteMode.Strict,MaxAge=TimeSpan.FromDays(30)});
            }
            ctx.Response.ContentType=Path.GetExtension(f) switch{".html"=>"text/html; charset=utf-8",".json"=>"application/json",".bin"=>"application/octet-stream",".png"=>"image/png",".jpg"=>"image/jpeg",".glb"=>"model/gltf-binary",_=>"text/javascript; charset=utf-8"};
            ctx.Response.Headers.CacheControl=path.StartsWith("/node_modules/")?"public, max-age=86400":"no-cache";
            await ctx.Response.SendFileAsync(f);
        });
        Console.WriteLine(url);
        var owner=new Thread(()=>Run(app.Lifetime.ApplicationStopping)){Name="world owner"};
        owner.Start();
        try{app.Run();}finally{app.Lifetime.StopApplication();owner.Join();}
    }
}
