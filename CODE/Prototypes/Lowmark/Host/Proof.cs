using System.Diagnostics;
using System.Text.Json;
using static Content;

// Headless proofs on the real host loop: quests across all three locations,
// shared encounters, join/leave churn and spread load.
static partial class Host
{
    const string TrueLine="hear_order hear_river settle notch earth drag post_found @footing !silt1 !silt2 !silt3 !leech clear hatchet stem notch_cut seat maelin_after proof_notches proof_walk close_crossing lift1 deliver1 lift2 deliver2 lift3 deliver3 trunk_lift trunk_set !boar uphill_done TL_EVIDENCE_PLAYER TL_STONE_KEPT quest_finish";
    const string Kitchen="@fk_shelter FK_start FK_lift1 FK_deposit1 FK_lift2 FK_deposit2 FK_light_fire FK_prepare FK_resolve FK_recover1 FK_prepare FK_resolve FK_recover2 FK_cook_batch FK_feed1 FK_feed2 FK_feed3 FK_feed4 FK_crew FK_tune FK_finish_crew";
    const string BankWalk="@bw_tamsin BW_start BW_measure1 BW_measure2 BW_measure3 BW_wrack @bw_jam !BW_skitter1 !BW_skitter2 !BW_skitter3 !BW_skitter4 !BW_skitter5 BW_cut_jam ~25 BW_cord BW_repair BW_leaner_read BW_holder_read BW_old_read BW_leaner_notch BW_leaner_back ~30 BW_build BW_give_wood BW_stage1 BW_stage2 BW_finish";
    static int seq;
    static void Drive(Link lnk,string script,bool log=true,int[]? questsToShow=null){
        var p=lnk.P;
        foreach(var key in script.Split(' ',StringSplitOptions.RemoveEmptyEntries)){
            if(key[0]=='~'){for(int i=int.Parse(key[1..]);i>0;i--)Frame(true);continue;}
            bool attack=key.StartsWith('!');
            if(attack){int ei=Array.FindIndex(Data.enemies,e=>e.id==key[1..]);for(int w=0;w<200&&!p.CanFight(ei);w++)Frame(true);}
            lnk.Receive(world,new(++seq+lnk.Ack,attack?"attack":key.StartsWith('@')?"visit":"act",key.TrimStart('!','@'),0,0));
            int end=(int)world.Tick+3000;
            do{Frame(true);}
            while(world.Tick<end&&(p.Moving||p.Game.ChannelRemaining>0||attack&&p.CanFight(Array.FindIndex(Data.enemies,e=>e.id==key[1..]))));
            if(log)Console.WriteLine($"{world.Tick} {key} {p.Game.Stage(0)}/{p.Game.Stage(2)}/{p.Game.Stage(1)} {p.X:F1},{p.Z:F1} {p.Game.Health} {p.Game.Feedback.Split('\n')[0]}");
            if(lnk.Denied>0||world.Tick>=end)throw new Exception(key+" "+JsonSerializer.Serialize(p.State()));
        }
    }
    static void Walk(Link lnk,float x,float z){
        var p=lnk.P;lnk.Receive(world,new(++seq+lnk.Ack,"move","",x,z));
        int end=(int)world.Tick+6000;do{Frame(true);}while(world.Tick<end&&p.Moving);
        if(p.Dist(x,z)>1.5f)throw new Exception($"walk to {x},{z} stopped at {p.X},{p.Z}: {p.Notice}");
    }
    static (float x,float z) Gate(string loc,string gate)=>World.Locations.First(l=>l.Id==loc).Gates[gate];
    static Link Connect(Guid id){
        var l=new Link(id){Saved=Saves.Load(id,root).Result};
        waiting.Enqueue(l);
        int t=0;while(l.P==null&&t++<20)Frame(true);
        return l;
    }
    static void Proof(string[] args){
        world=new();
        Directory.CreateDirectory(root);
        switch(args[0]){
            case "spread":Spread(int.Parse(args[1]));return;
            case "coop":Coop(int.Parse(args[1]));return;
            case "churn":Churn(int.Parse(args[1]));return;
            // Many test characters for the socket soak: True Line done, waiting at the Landing,
            // so they can cross the ferry and walk the roads. Ids 00..0c000+i.
            case "seedmany":if(run is "test" or "bench"){world=new();Directory.CreateDirectory(root);int made=0;for(int i=0;i<int.Parse(args[1]);i++){var gid=Guid.ParseExact((0xc000+i).ToString("x32"),"N");if(File.Exists(Path.Combine(root,gid.ToString("N")+".save")))continue;var sl=Connect(gid);Drive(sl,TrueLine,false);Close(sl);made++;}Saves.Flush();Console.WriteLine($"seeded {made}");}return;
            case "probe":{var t=Data.targets[Index(args[1])];float r=args.Length>2?float.Parse(args[2]):8;Console.WriteLine($"{t.id} {t.x:F1},{t.z:F1}");for(float z=t.z-r;z<=t.z+r;z+=.4f){var sb=new System.Text.StringBuilder();for(float x=t.x-r;x<=t.x+r;x+=.4f)sb.Append(MathF.Abs(x-t.x)<.2f&&MathF.Abs(z-t.z)<.2f?'@':Nav.Legal(x,z)?'.':'#');Console.WriteLine(sb);}return;}
            case "graph":Console.WriteLine(Nav.Diagnose());foreach(var l in World.Locations)foreach(var w in l.Waypoints)Console.WriteLine(l.Id+": "+string.Join(" ",w.Zip(w.Skip(1).Append(w[^1])).Select(q=>{var (u,v)=l.UV(q.First.x,q.First.z);return $"({u:F0},{v:F0}){(Nav.Legal(q.First.x,q.First.z)?"":"X")}{(Nav.Sight(q.First.x,q.First.z,q.Second.x,q.Second.z)?"-":"|")}";})));foreach(var l in World.Locations)foreach(var (k,gt) in l.Gates)Console.WriteLine($"{l.Id}.{k} {gt.x:F1},{gt.z:F1} legal {Nav.Legal(gt.x,gt.z)}");foreach(var r in World.Routes){var a=r.Line[0];var b=r.Line[^1];Console.WriteLine($"{r.Id} start {Nav.Legal(a.x,a.z)} end {Nav.Legal(b.x,b.z)}");}return;
        }
        var id=Guid.NewGuid();
        bool seed=args[0]=="seed"&&run is "test" or "bench"&&args.Length>=2;
        if(seed){id=Guid.ParseExact(args[1],"N");if(File.Exists(Path.Combine(root,id.ToString("N")+".save")))throw new InvalidOperationException("test subject exists");}
        var lnk=Connect(id);var p=lnk.P;
        if(!seed)foreach(var t in Data.targets.Where(t=>Placed(t.id))){
            var q=Nav.Path(p.X,p.Z,t.x,t.z);
            if(q.Count==0&&p.Dist(t.x,t.z)>.3f)throw new Exception("unreachable "+t.id);
        }
        var sw=Stopwatch.StartNew();
        Drive(lnk,TrueLine,!seed);
        if(p.Game.Quantity("payment")<8||p.Game.Stage(0)!=11)throw new Exception("payment or stage");
        string where=args.Length>2?args[2]:seed?"":"all";
        if(where=="brook"||where=="all")Drive(lnk,where=="all"?Kitchen:"@fk_shelter",!seed);
        if(where=="grey"||where=="all"){Walk(lnk,Gate("greyharrow","road").x,Gate("greyharrow","road").z);Drive(lnk,where=="all"?BankWalk:"@bw_tamsin",!seed);}
        Close(lnk);Saves.Flush();
        var again=Connect(id);
        Console.WriteLine(JsonSerializer.Serialize(again.P.State()));
        var g=again.P.Game;
        if(g.Quantity("payment")<8)throw new Exception("restore failed");
        if(!seed){
            foreach(var q in new[]{0,1,2})if(g.CoarseState(q).ToString()!="Completed")throw new Exception(Data.quests[q].name+" incomplete");
            Console.WriteLine($"Restored {g.CoarseState(0)} / {g.CoarseState(2)} / {g.CoarseState(1)} in {sw.Elapsed.TotalSeconds:F1} s wall, {world.Tick} ticks; graph {Nav.GraphNodes} nodes; collision tiles {Nav.Resident}");
        }else Console.WriteLine("Seeded "+id.ToString("N")+" at "+again.P.X.ToString("F1")+","+again.P.Z.ToString("F1"));
        Close(again);Saves.Flush();
    }
    // N players reach the jam together; they share one health history for the
    // five skitters and every engaged player is credited exactly once.
    static void Coop(int count){
        var links=new List<Link>();
        for(int i=0;i<count;i++){var l=Connect(Guid.NewGuid());links.Add(l);}
        // Each player completes The True Line alone (personal progression), then walks to the bank.
        foreach(var l in links)Drive(l,TrueLine,false);
        var road=Gate("greyharrow","road");
        foreach(var l in links)Walk(l,road.x,road.z);
        foreach(var l in links)Drive(l,"@bw_tamsin BW_start BW_measure1 BW_measure2 BW_measure3 BW_wrack",false);
        // The party wades in together.
        foreach(var l in links)l.Receive(world,new(++seq+l.Ack,"visit","bw_jam",0,0));
        for(int w=0;w<400&&(w<3||links.Any(l=>l.P.Moving||l.P.Game.ChannelRemaining>0));w++)Frame(true);
        var history=new List<string>();int kills0=Encounters.Kills,credits0=Encounters.SharedCredits;
        int ticks=0;var hits=new Dictionary<string,int>();
        for(int k=1;k<=5;k++){
            int ei=Array.FindIndex(Data.enemies,e=>e.id=="BW_skitter"+k);
            foreach(var l in links)l.Receive(world,new(++seq+l.Ack,"attack","BW_skitter"+k,0,0));
            int end=(int)world.Tick+800;
            while(world.Tick<end&&links.Any(l=>l.P.CanFight(ei))){
                Frame(true);ticks++;
                var hp=links.Select(l=>Encounters.View(l.P,ei).health).Distinct().ToArray();
                if(hp.Length!=1)throw new Exception("divergent enemy health "+string.Join(",",hp));
                history.Add(hp[0].ToString());
            }
            if(links.Any(l=>!l.P.Game.Has(Data.enemies[ei].killFlag)))throw new Exception("missing credit for skitter "+k+" "+string.Join(" | ",links.Select(l=>{var t=Data.targets[Index(Data.enemies[ei].target)];return $"d={l.P.Dist(t.x,t.z):F1} kill={l.P.Game.Has(Data.enemies[ei].killFlag)} fight={l.P.CanFight(ei)} own={l.P.Game.Enemy(ei).health} hp={l.P.Game.Health} at {l.P.X:F1},{l.P.Z:F1} st={l.P.Game.Stage(1)} {l.P.Notice}";}))+$" tick {world.Tick} ticks {ticks} kills {Encounters.Kills}");
        }
        var stages=links.Select(l=>l.P.Game.Stage(1)).ToArray();
        var health=links.Select(l=>l.P.Game.Health).ToArray();
        // Reconnect every player and verify flags persisted without duplicates.
        var ids=links.Select(l=>l.Id).ToList();
        foreach(var l in links.ToArray())Close(l);
        Saves.Flush();
        var back=ids.Select(Connect).ToList();
        bool kept=back.All(l=>Enumerable.Range(1,5).All(k=>l.P.Game.Has("BW_skitter"+k+"_dead")));
        Console.WriteLine(JsonSerializer.Serialize(new{players=count,fightTicks=ticks,kills=Encounters.Kills-kills0,sharedCredits=Encounters.SharedCredits-credits0,
            soloEquivalentKills=5*count,stages,health,persistedAfterReconnect=kept,metrics=Metrics()}));
        if(Encounters.Kills-kills0!=5||!kept)throw new Exception("shared encounter contract failed");
    }
    // Join/leave churn with real checkpoints: K saved characters reconnect at once.
    static void Churn(int count){
        var links=new List<Link>();
        for(int i=0;i<count;i++)links.Add(new Link(Guid.NewGuid()));
        foreach(var l in links)waiting.Enqueue(l);
        while(all.Count<count)Frame(true);
        foreach(var l in all.ToArray())Close(l);Saves.Flush();
        ms.Clear();deadlines=0;worstJoinMs=0;
        var ids=links.Select(l=>l.Id).ToList();
        var loads=ids.Select(id=>Task.Run(()=>new Link(id){Saved=Saves.Load(id,root).Result})).ToArray();
        Task.WaitAll(loads);
        foreach(var t in loads)waiting.Enqueue(t.Result);
        for(int t=0;t<60;t++){
            var start=Stopwatch.GetTimestamp();Frame(false);
            double e=Stopwatch.GetElapsedTime(start).TotalMilliseconds;ms.Add(e);if(e>=100)deadlines++;
            if(t%10==5)foreach(var l in all.Take(count/4).ToArray())Close(l);   // disconnects mid-churn with saves
        }
        Saves.Flush();
        Console.WriteLine(JsonSerializer.Serialize(new{players=count,metrics=Metrics()}));
    }
    // Residents split between the three locations and both roads, each wandering
    // inside its own stretch with real move intents.
    static void Spread(int count){
        var rnd=new Random(7);
        var areas=new List<List<(float x,float z)>>();
        foreach(var loc in World.Locations){
            var pts=new List<(float,float)>();
            for(float u=loc.Area[0];u<=loc.Area[2];u+=4)for(float v=loc.Area[1];v<=loc.Area[3];v+=4){var w=loc.World(u,v);if(Nav.Legal(w.x,w.z))pts.Add(w);}
            areas.Add(pts);
        }
        foreach(var r in World.Routes.Where(r=>r.Kind=="road"))areas.Add(r.Line.Where(q=>Nav.Legal(q.x,q.z)).ToList());
        (float,float) Pick(int k){var a=areas[k%areas.Count];return a[rnd.Next(a.Count)];}
        for(int i=0;i<count;i++)waiting.Enqueue(new Link(Guid.NewGuid()));
        while(all.Count<count)Frame(true);
        for(int i=0;i<all.Count;i++){var (x,z)=Pick(i);all[i].P.X=x;all[i].P.Z=z;}
        for(int t=-30;t<300;t++){
            if(t==0){outbound=0;ms.Clear();deadlines=0;}
            var start=Stopwatch.GetTimestamp();
            if(t%20==0)for(int i=0;i<all.Count;i++){var (x,z)=Pick(i);all[i].Receive(world,new(++seq+all[i].Ack,"move","",x,z));}
            Frame(true);
            if(t>=0){double e=Stopwatch.GetElapsedTime(start).TotalMilliseconds;ms.Add(e);if(e>=100)deadlines++;}
        }
        var by=World.Locations.Select(l=>new{l.Id,count=all.Count(k=>l.Contains(k.P.X,k.P.Z))});
        Console.WriteLine(JsonSerializer.Serialize(new{residents=count,by,graph=Nav.GraphNodes,metrics=Metrics()}));
    }
}
