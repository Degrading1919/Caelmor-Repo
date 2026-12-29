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
    static int seq,Retries;
    static void Drive(Link lnk,string script,bool log=true,int[]? questsToShow=null){
        var p=lnk.P;
        Arrive(lnk);   // WS4: a new character starts up the road and walks down to the Landing first
        foreach(var key in script.Split(' ',StringSplitOptions.RemoveEmptyEntries)){
            if(key[0]=='~'){for(int i=int.Parse(key[1..]);i>0;i--)Frame(true);continue;}
            bool attack=key.StartsWith('!');
            if(attack){int ei=Array.FindIndex(Data.enemies,e=>e.id==key[1..]);for(int w=0;w<200&&!p.CanFight(ei)&&!p.Game.Has(Data.enemies[ei].killFlag);w++)Frame(true);
                // WS2: aggressive enemies engage on sight and auto-retaliate may already have won this fight.
                if(!p.CanFight(ei)&&p.Game.Has(Data.enemies[ei].killFlag)){if(log)Console.WriteLine($"{world.Tick} {key} already defeated (aggression and auto-retaliate)");continue;}}
            int retries=0;
            again:
            var id=key.TrimStart('!','@');
            // Journal travel is gone (WS1): a scripted player walks into view of a
            // far target first, as a real player would, then interacts.
            if(key[0]=='@'){lnk.Receive(world,Visit(lnk,id));}
            else{
                var tgt=attack?Data.enemies[Array.FindIndex(Data.enemies,e=>e.id==id)].target:Data.actions[Array.FindIndex(Data.actions,a=>a.id==id)].target;
                Near(lnk,tgt);
                lnk.Receive(world,new(++seq+lnk.Ack,attack?"attack":"act",id,0,0));
            }
            int end=(int)world.Tick+3000;
            do{Frame(true);}
            while(world.Tick<end&&(p.Moving||p.Channelling||attack&&p.CanFight(Array.FindIndex(Data.enemies,e=>e.id==key[1..]))));
            // A scripted player who loses a fight does what a player would: recovers at
            // the fire, walks back and tries again (hit chance makes a fight's outcome a roll).
            if(attack&&p.Game.Feedback.StartsWith("You recovered")&&!p.Game.Has(Data.enemies[Array.FindIndex(Data.enemies,e=>e.id==key[1..])].killFlag)&&retries<2){retries++;Retries++;Console.WriteLine($"{world.Tick} {key} lost the fight; recovered and trying again");goto again;}
            if(log)Console.WriteLine($"{world.Tick} {key} {p.Game.Stage(0)}/{p.Game.Stage(2)}/{p.Game.Stage(1)} {p.X:F1},{p.Z:F1} {p.Game.Health} {p.Game.Feedback.Split('\n')[0]}");
            if(lnk.Denied>0||world.Tick>=end)throw new Exception(key+" "+JsonSerializer.Serialize(p.State()));
        }
    }
    // Walk into view (interaction needs the target within 24 m), stopping 12 m short.
    static void Near(Link l,string target){
        var p=l.P;var at=p.Game.CurrentTargetPosition(Index(target));
        if(p.Dist(at.X,at.Z)<=20)return;
        Ferry(l,at.X,at.Z);
        l.Receive(world,new(++seq+l.Ack,"move","",at.X,at.Z));int w=(int)world.Tick+6000;do{Frame(true);}while(world.Tick<w&&p.Moving&&p.Dist(at.X,at.Z)>12);
    }
    static List<Link> Near(IEnumerable<Link> ls,string target){var list=ls.ToList();foreach(var l in list){var p=l.P;var at=p.Game.CurrentTargetPosition(Index(target));if(p.Dist(at.X,at.Z)>20){Ferry(l,at.X,at.Z);}if(p.Dist(at.X,at.Z)>20)l.Receive(world,new(++seq+l.Ack,"move","",at.X,at.Z));}
        int w=(int)world.Tick+6000;do Frame(true);while(world.Tick<w&&list.Any(l=>{var at=l.P.Game.CurrentTargetPosition(Index(target));return l.P.Moving&&l.P.Dist(at.X,at.Z)>12;}));return list;}
    static Input Visit(Link l,string target){var at=l.P.Game.CurrentTargetPosition(Index(target));Ferry(l,at.X,at.Z);return new(++seq+l.Ack,"move","",at.X,at.Z);}
    static void Walk(Link lnk,float x,float z){
        var p=lnk.P;Ferry(lnk,x,z);lnk.Receive(world,new(++seq+lnk.Ack,"move","",x,z));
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
            case "cdr6":Cdr6();return;
            case "ws4":Ws4();return;
            case "savev2":SaveProof(args);return;
            case "foundation":FoundationChecks(args.Length<2||args[1]!="custody");return;
            case "relayout":{
                // A checkpoint written under an older layout (moved geography) restores progress at legal ground.
                var rid=Guid.NewGuid();var l=Connect(rid);Drive(l,TrueLine,false);var stage=l.P.Game.Stage(0);Close(l);Saves.Flush();
                var file=Path.Combine(root,rid.ToString("N")+".save");var text=File.ReadAllText(file);
                var doc=System.Text.Json.Nodes.JsonNode.Parse(text)!;doc["layout"]="older-layout";doc["x"]=-2000f;doc["z"]=-2000f;File.WriteAllText(file,doc.ToJsonString());
                var back=Connect(rid);
                bool ok=back.P!=null&&back.P.Game.Stage(0)==stage&&Nav.Legal(back.P.X,back.P.Z)&&Resident.Relocated==1;
                Console.WriteLine($"relayout restored={back.P!=null} stage={back.P?.Game.Stage(0)}/{stage} at {back.P?.X:F1},{back.P?.Z:F1} relocated={Resident.Relocated} {(ok?"PASS":"FAIL")}");
                if(!ok)throw new Exception("relayout failed");return;}
            case "churn":Churn(int.Parse(args[1]));return;
            // Many test characters for the socket soak: True Line done, waiting at the Landing,
            // so they can cross the ferry and walk the roads. Ids 00..0c000+i.
            // Review subjects for tools/eye.mjs (test runs only): "seedat <guid> chest" stops a lessons-on
            // character at the deposit chest lesson's stage (S09, food chain done); "crossed" finishes The
            // True Line and crosses; "returned" also rides Maelin's ferry back to the Landing.
            case "seedat":if(run is "test" or "bench"){world=new();Directory.CreateDirectory(root);var gid=Guid.ParseExact(args[1],"N");
                if(File.Exists(Path.Combine(root,gid.ToString("N")+".save")))throw new InvalidOperationException("test subject exists");
                var sl=Connect(gid);sl.Receive(world,new(++seq+sl.Ack,"profile","Wren",0,0,(int[])Presentation.DefaultLook.Clone()));Frame(true);
                var fy=Lessons.Crossings.First();
                if(args[2]=="chest")Drive(sl,TrueLine[..(TrueLine.IndexOf("uphill_done")+11)]+" boar_harvest timber_cut cook_meat",false);
                else{Drive(sl,TrueLine,false);Ferry(sl,fy.Far.x,fy.Far.z+10);if(args[2]=="returned")Ferry(sl,0,0);}
                Close(sl);Saves.Flush();Console.WriteLine($"seeded {args[2]} {gid:N} step {sl.P.CurrentStep} at {sl.P.X:F1},{sl.P.Z:F1}");}return;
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
        if(!seed){Ws2Checks();Ws3Checks();FoundationChecks();}
    }
    // WS2 checks on the real loop: nearest-walkable snapping, open land and the
    // unchanged ferry gate, run energy, roaming bounds, pursuit, auto-retaliate,
    // leash and return, hit-chance sanity.
    static void Ws2Checks(){
        var results=new List<string>();
        void Ok(bool c,string name){results.Add((c?"PASS ":"FAIL ")+name);if(!c)Console.WriteLine("FAIL "+name);}
        void Run(int n){for(int i=0;i<n;i++)Frame(true);}
        // 1. Hit chance: the accuracy/defence roll matches its closed form.
        foreach(var (a,d) in new[]{(24,10),(24,20),(20,24),(14,20)}){
            int hits=0,n=20000;for(int t=0;t<n;t++)if(Encounters.Roll(t,7,1000+a,a,d))hits++;
            double want=Encounters.HitChance(a,d),got=hits/(double)n;
            Ok(Math.Abs(got-want)<.015,$"hit roll {a} vs {d}: {got:P1} observed, {want:P1} expected");
        }
        // 2. A fresh character: the ferry gate still holds with open land beside the far-bank road.
        var L=Connect(Guid.NewGuid());var p=L.P;
        L.Receive(world,new(++seq+L.Ack,"move","",4,34));Run(30);
        Ok(p.Z<6.5f&&p.Notice.Contains("crossing is shut"),$"ferry gate unchanged: far bank refused before The True Line (at {p.X:F1},{p.Z:F1}, '{p.Notice}')");
        // 3. Nearest-walkable snapping: a blocked click near the player walks to the closest open point.
        (float x,float z)? blocked=null;
        for(float r=2;r<10&&blocked==null;r+=.5f)for(int k=0;k<32&&blocked==null;k++){
            float bx=p.X+MathF.Cos(k*MathF.PI/16)*r,bz=p.Z+MathF.Sin(k*MathF.PI/16)*r;
            if(!Nav.Legal(bx,bz)&&Nav.Snap(bx,bz) is {} sn&&Nav.Path(p.X,p.Z,sn.x,sn.z).Count>0)blocked=(bx,bz);
        }
        Ok(blocked!=null,"found a blocked click target near the arrival");
        if(blocked is {} b){
            var want=Nav.Snap(b.x,b.z)!.Value;
            L.Receive(world,new(++seq+L.Ack,"move","",b.x,b.z));Frame(true);Frame(true);
            var dst=p.Dst;
            int w=0;while(p.Moving&&w++<400)Frame(true);
            Ok(dst.HasValue&&p.Dist(want.x,want.z)<.35f&&p.Notice=="",$"blocked click {b.x:F1},{b.z:F1} walks to nearest walkable {want.x:F1},{want.z:F1} (stopped {p.X:F1},{p.Z:F1}, dst {(dst.HasValue?"sent":"none")})");
        }
        // 4. Open land: ground 8-30 m off the post-ferry road is walkable unless water or steep.
        var road=World.Routes.First(r=>r.Id=="brookhollow_to_landing");int open=0,samples=0,reached=0,tried=0;
        for(int i=10;i<road.Line.Length-1;i+=12){
            var (ax,az)=road.Line[i];var (cx,cz)=road.Line[i+1];float dx=cx-ax,dz=cz-az,len=MathF.Sqrt(dx*dx+dz*dz);
            foreach(var side in new[]{-1f,1f})foreach(var off in new[]{8f,16f,24f,30f}){
                float ox=ax-dz/len*side*off,oz=az+dx/len*side*off;samples++;
                if(!Nav.Legal(ox,oz))continue;open++;
                if(off==16f&&tried<6){tried++;if(Nav.Path(ax,az,ox,oz).Count>0)reached++;}
            }
        }
        Ok(open>samples/2&&reached==tried&&tried>0,$"open land beside the far-bank road: {open}/{samples} samples walkable, {reached}/{tried} reachable from the road (blocked by water {World.OpenWater}, steep {World.OpenSteep}, keep-out {World.OpenKept} samples)");
        // 4b. Tree trunks are solid, and never block a placed target, gate, spawn or route.
        int solid=0,checkedT=0;
        foreach(var r in World.Routes)for(int i=0;i<r.Line.Length;i+=3){checkedT++;if(!Nav.Legal(r.Line[i].x,r.Line[i].z)&&World.Trunk(r.Line[i].x,r.Line[i].z))solid++;}
        foreach(var t in Data.targets.Where(t=>Placed(t.id))){checkedT++;if(World.Trunk(t.x,t.z))solid++;}
        foreach(var l2 in World.Locations)foreach(var (_,gt) in l2.Gates){checkedT++;if(World.Trunk(gt.x,gt.z))solid++;}
        var wj=System.Text.Json.JsonDocument.Parse(File.ReadAllText(Path.Combine(World.Work,"world.json")));
        int inside=0,tn=0;foreach(var t in wj.RootElement.GetProperty("open").GetProperty("trunks").EnumerateArray()){if(tn++>=400)break;if(!Nav.Legal(t[0].GetSingle(),t[1].GetSingle()))inside++;}
        Ok(World.Trunks>1000&&solid==0&&inside==Math.Min(400,tn),$"{World.Trunks} tree trunks solid ({inside}/{Math.Min(400,tn)} trunk centres blocked); none on {checkedT} road, target and gate samples");
        // 5. Run energy: drains only while running, refills walking or standing, switches off at zero.
        L.Receive(world,new(++seq+L.Ack,"run","",1,0));Frame(true);
        Ok(p.Run,"run toggle accepted");
        var camp=Data.targets[Index("maelin_camp")];var home=Spawn;   // polish 7: the set-down ring moved nearer the road; Maelin's camp stand keeps the walk over 20 ticks
        void Go((float x,float z) to)=>L.Receive(world,new(++seq+L.Ack,"move","",to.x,to.z));
        float e0=p.Energy;int moving=0;Go((camp.x,camp.z));   // WS4: the walk from the moved spawn is shorter than 40 ticks; count only while it lasts
        for(int t=0;t<40&&(t<2||p.Moving);t++){float x0=p.X,z0=p.Z;Frame(true);if(p.Dist(x0,z0)>.4f)moving++;}
        Ok(moving>20&&MathF.Abs(e0-p.Energy-moving*Resident.DrainPerTick)<2*Resident.DrainPerTick+.01f,$"running drains {e0-p.Energy:F2} over {moving} running ticks ({Resident.DrainPerTick:F3}/tick)");
        p.Energy=Resident.DrainPerTick*3;bool switched=false,walking=false;
        Go((home.x,home.z));
        for(int t=0;t<40;t++){Frame(true);if(!p.Run&&!switched){switched=true;}if(switched&&p.Moving)walking=true;}
        Ok(switched&&!p.Run&&walking,"run switches off at zero energy and the player keeps walking");
        while(p.Moving)Frame(true);
        float e1=p.Energy;Run(60);
        Ok(MathF.Abs(p.Energy-e1-60*Resident.RegenPerTick)<.05f,$"standing refills {p.Energy-e1:F2} in 6 s");
        float e2=p.Energy;Go((camp.x,camp.z));int walked=0;for(int t=0;t<30;t++){float x0=p.X,z0=p.Z;Frame(true);if(p.Dist(x0,z0)>.2f)walked++;}
        Ok(walked>20&&p.Energy>e2,"walking refills energy and is never blocked");
        L.Receive(world,new(++seq+L.Ack,"cancel","",0,0));Frame(true);
        // 6. A player on The True Line's last steps meets the roaming wild boar after the quest.
        Close(L);
        var Q=Connect(Guid.NewGuid());var q=Q.P;Drive(Q,TrueLine,false);
        int wb=Array.FindIndex(Data.enemies,e=>e.id=="wild_boar");var sp=Encounters.Spawn(wb);float half=Encounters.RoamHalf(wb);
        Walk(Q,camp.x,camp.z);
        float far=0,spread=0;var first=Encounters.Pos(wb);
        for(int t=0;t<900;t++){Frame(true);var at=Encounters.Pos(wb);far=MathF.Max(far,MathF.Max(MathF.Abs(at.x-sp.x),MathF.Abs(at.z-sp.z)));spread=MathF.Max(spread,MathF.Abs(at.x-first.x)+MathF.Abs(at.z-first.z));}
        Ok(spread>.5f&&far<=half+.01f&&Encounters.ModeOf(wb)==Encounters.Mode.Idle,$"passive wild boar roams inside its {half} m box (moved {spread:F1} m, furthest {far:F2} m from spawn) and never engages");
        // 7. Pursuit: attack, then walk away; the boar follows and keeps striking.
        q.Game.HostProofHeal();
        Q.Receive(world,new(++seq+Q.Ack,"attack","wild_boar",0,0));
        int w2=0;while(Encounters.Shown(wb)==Encounters.MaxHealth(Data.enemies[wb])&&w2++<600)Frame(true);
        Ok(Encounters.TargetOf(wb)==q&&Encounters.ModeOf(wb)==Encounters.Mode.Chase,"attacked passive boar locks onto its attacker");
        var bp=Encounters.Pos(wb);float ang=MathF.Atan2(q.Z-bp.z,q.X-bp.x);
        (float x,float z) away=(sp.x+MathF.Cos(ang)*(Encounters.MaxRange(wb)-3),sp.z+MathF.Sin(ang)*(Encounters.MaxRange(wb)-3));
        away=Nav.Snap(away.x,away.z)??away;
        int strikes0=Encounters.Strikes;float maxGap=0;
        Go2(Q,away);Frame(true);int tw=0;   // the move is applied on the next tick
        while(q.Moving&&tw++<300){Frame(true);var e=Encounters.Pos(wb);if(Encounters.ModeOf(wb)==Encounters.Mode.Chase)maxGap=MathF.Max(maxGap,q.Dist(e.x,e.z));}
        var ep=Encounters.Pos(wb);
        Ok(Encounters.ModeOf(wb)==Encounters.Mode.Chase&&MathF.Sqrt((ep.x-sp.x)*(ep.x-sp.x)+(ep.z-sp.z)*(ep.z-sp.z))>3,$"boar pursues the walking player off its spawn (now {q.Dist(ep.x,ep.z):F1} m behind, widest gap {maxGap:F1} m)");
        Run(60);
        Ok(Encounters.Strikes>strikes0,$"walking away does not escape: {Encounters.Strikes-strikes0} strikes resolved during and after the walk");
        Ok(q.Fighting==wb,"auto-retaliate: the idle attacked player fights back");
        // 8. Leash: retaliate off, run far beyond the maximum range; the boar returns home and recovers.
        Q.Receive(world,new(++seq+Q.Ack,"retaliate","",0,0));Frame(true);
        Ok(!q.Retaliate,"auto-retaliate can be switched off");
        q.Game.HostProofHeal();q.Energy=Resident.EnergyMax;
        Q.Receive(world,new(++seq+Q.Ack,"run","",1,0));
        Go2(Q,(home.x,home.z));
        bool returned=false;int tl=0;
        for(;tl<900&&!(returned&&Encounters.ModeOf(wb)==Encounters.Mode.Idle);tl++){Frame(true);if(Encounters.ModeOf(wb)==Encounters.Mode.Return)returned=true;}
        var hp=Encounters.Shown(wb);var hb=Encounters.Pos(wb);
        Ok(returned&&Encounters.ModeOf(wb)==Encounters.Mode.Idle&&hp==Encounters.MaxHealth(Data.enemies[wb])&&MathF.Abs(hb.x-sp.x)+MathF.Abs(hb.z-sp.z)<.5f,$"leash: boar gives up beyond {Encounters.MaxRange(wb)} m, walks home and recovers ({hp}/{Encounters.MaxHealth(Data.enemies[wb])}) in {tl} ticks");
        Ok(Data.enemies.Select((e,i)=>(e,i)).Where(t=>Encounters.RoleOf(t.e)==Encounters.Role.Defensive).All(t=>Encounters.MaxRange(t.i)<=t.e.leash+1),"defensive enemies leash short");
        // 9. Combat sanity over the whole proof: misses happen, hits dominate at these levels.
        double miss=Encounters.PlayerSwings==0?0:Encounters.PlayerMisses/(double)Encounters.PlayerSwings;
        Ok(Encounters.PlayerSwings>50&&miss>.1&&miss<.6,$"player miss rate {miss:P0} over {Encounters.PlayerSwings} swings; enemy misses {Encounters.Misses}/{Encounters.Strikes}");
        Ok(Nav.WorstPathMs<25,$"worst path search {Nav.WorstPathMs:F1} ms (budget {Nav.SearchMs} ms), timed out {Nav.TimedOut}");
        Close(Q);Saves.Flush();
        foreach(var r in results)Console.WriteLine(r);
        Console.WriteLine($"WS2 {results.Count(r=>r.StartsWith("PASS"))}/{results.Count} passed");
        if(results.Any(r=>r.StartsWith("FAIL")))throw new Exception("WS2 checks failed");
    }
    static void Go2(Link l,(float x,float z) to)=>l.Receive(world,new(++seq+l.Ack,"move","",to.x,to.z));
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
        var history=new List<string>();int kills0=Encounters.Kills,credits0=Encounters.SharedCredits;
        foreach(var l in links)l.Receive(world,Visit(l,"bw_jam"));
        for(int w=0;w<400&&(w<3||links.Any(l=>l.P.Moving||l.P.Channelling));w++)Frame(true);
        int ticks=0;var hits=new Dictionary<string,int>();
        for(int k=1;k<=5;k++){
            int ei=Array.FindIndex(Data.enemies,e=>e.id=="BW_skitter"+k);
            foreach(var l in Near(links,"BW_skitter"+k))if(l.P.CanFight(ei))l.Receive(world,new(++seq+l.Ack,"attack","BW_skitter"+k,0,0));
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
    // CDR-6 §3.7 checks with real residents: active-step eligibility, shared kill
    // and task credit, late arrival, a partner on another step, independent
    // choices, no duplicate rewards, persistence after reconnect.
    static void Cdr6(){
        var results=new List<string>();
        void Ok(bool c,string name){results.Add((c?"PASS ":"FAIL ")+name);if(!c)Console.WriteLine("FAIL "+name);}
        int Xp(Link l)=>l.P.Game.Capture().xp.Sum(v=>v.count);
        int Items(Link l,string id)=>l.P.Game.Quantity(id);
        var A=Connect(Guid.NewGuid());var B=Connect(Guid.NewGuid());var D=Connect(Guid.NewGuid());
        Drive(A,TrueLine,false);
        int axp=Xp(A),aboar=Items(A,"boar_meat")+Items(A,"raw_boar");
        int boar=Array.FindIndex(Data.enemies,e=>e.id=="boar");
        Drive(B,TrueLine,false);   // the boar returns for B, who still needs it
        Ok(!A.P.CanFight(boar),"returned one-time quest enemy cannot be fought by a player who already holds its kill");
        Ok(Xp(A)==axp,"no XP for a player who already killed the returned enemy");
        Ok(B.P.Game.Has("lowmark.main.01_true_line")||B.P.Game.Stage(0)>=A.P.Game.Stage(0),"late arrival completes the step through their own play");
        Drive(D,TrueLine,false);
        var road=Gate("greyharrow","road");
        foreach(var l in new[]{A,B,D})Walk(l,road.x,road.z);
        foreach(var l in new[]{A,B})Drive(l,"@bw_tamsin BW_start BW_measure1 BW_measure2 BW_measure3 BW_wrack",false);
        int kills0=Encounters.Kills;
        foreach(var l in new[]{A,B,D})l.Receive(world,Visit(l,"bw_jam"));
        for(int w=0;w<600&&(w<3||new[]{A,B,D}.Any(l=>l.P.Moving));w++)Frame(true);
        for(int k=1;k<=5;k++){
            int ei=Array.FindIndex(Data.enemies,e=>e.id=="BW_skitter"+k);
            Ok(!D.P.CanFight(ei),$"skitter {k}: not offered to a partner who has not started The Bank Walk");
            foreach(var l in Near(new[]{A,B},"BW_skitter"+k))if(l.P.CanFight(ei))l.Receive(world,new(++seq+l.Ack,"attack","BW_skitter"+k,0,0));
            int end=(int)world.Tick+800;while(world.Tick<end&&(A.P.CanFight(ei)||B.P.CanFight(ei)))Frame(true);
        }
        Ok(Encounters.Kills-kills0==5,"five shared kills, not ten");
        Ok(Enumerable.Range(1,5).All(k=>A.P.Game.Has($"BW_skitter{k}_dead")&&B.P.Game.Has($"BW_skitter{k}_dead")),"both eligible partners credited for every kill");
        Ok(Enumerable.Range(1,5).All(k=>!D.P.Game.Has($"BW_skitter{k}_dead")),"partner on another step receives no credit");
        // Shared task: A cuts the jam; B, present on the same step, is credited and never channels.
        int shared0=SharedWork.Credits;int bxp=Xp(B);
        Drive(A,"BW_cut_jam ~25",false);
        Ok(B.P.Game.Has("BW_cut_jam")&&SharedWork.Credits==shared0+1,"shared jam cut credits the present partner once");
        Ok(Xp(B)>=bxp,"partner's credited work follows the action's ordinary effects");
        Ok(!D.P.Game.Has("BW_cut_jam"),"jam cut not credited to a partner who is not on that step");
        foreach(var l in new[]{A,B})Drive(l,"BW_cord BW_repair BW_leaner_read BW_holder_read BW_old_read",false);
        // Both start the same shared action together: one credit each, never two.
        shared0=SharedWork.Credits;int ax=Xp(A),bx=Xp(B);
        foreach(var l in Near(new[]{A,B},"bw_leaner"))l.Receive(world,new(++seq+l.Ack,"act","BW_leaner_notch",0,0));
        for(int w=0;w<400&&(w<3||new[]{A,B}.Any(l=>l.P.Moving||l.P.Channelling));w++)Frame(true);
        Ok(A.P.Game.Has("BW_leaner_notch")&&B.P.Game.Has("BW_leaner_notch"),"simultaneous shared action completes for both");
        Ok(Xp(A)-ax==Xp(B)-bx,"simultaneous shared action rewards both exactly once");
        Drive(A,"BW_leaner_back ~30",false);
        Ok(B.P.Game.Has("BW_leaner_back"),"leaner felling credits the present partner");
        // Independent choices: A keeps the bank, B builds the landing stage.
        Drive(A,"BW_keep",false);
        Drive(B,"BW_build BW_give_wood BW_stage1 BW_stage2",false);
        Ok(A.P.Game.Has("BW_BANK_KEPT")&&!A.P.Game.Has("BW_LANDING_BUILT"),"A's choice is A's own");
        Ok(B.P.Game.Has("BW_LANDING_BUILT")&&!B.P.Game.Has("BW_BANK_KEPT"),"B's choice is B's own");
        // Late arrival on The Bank Walk: C fights the returned skitters alone; A gets nothing more.
        var C=Connect(Guid.NewGuid());Drive(C,TrueLine,false);Walk(C,road.x,road.z);
        Drive(C,"@bw_tamsin BW_start BW_measure1 BW_measure2 BW_measure3 BW_wrack @bw_jam",false);
        ax=Xp(A);kills0=Encounters.Kills;
        Drive(C,"!BW_skitter1 !BW_skitter2 !BW_skitter3 !BW_skitter4 !BW_skitter5 BW_cut_jam ~25",false);
        Ok(Enumerable.Range(1,5).All(k=>C.P.Game.Has($"BW_skitter{k}_dead"))&&C.P.Game.Has("BW_cut_jam"),"late arrival completes the jam alone after partners finished");
        Ok(Xp(A)==ax,"earlier partner gains nothing from the late arrival's fight");
        // Leaving: B disconnects; A finishes alone from their own step.
        Close(B);
        Drive(A,"BW_finish",false);
        Ok(A.P.Game.Has("BW_choice_done"),"remaining player finishes after a partner leaves");
        var ids=new[]{A.Id,C.Id,D.Id};foreach(var l in new[]{A,C,D})Close(l);Saves.Flush();
        var back=new[]{B.Id}.Concat(ids).Select(Connect).ToArray();
        Ok(back[0].P.Game.Has("BW_LANDING_BUILT")&&back[1].P.Game.Has("BW_BANK_KEPT")&&back[2].P.Game.Has("BW_cut_jam")&&!back[3].P.Game.Has("BW_cut_jam"),"choices and credits persist per player after reconnect");
        // Shared flock: E rushes the flock while F waits at the margin on the same step.
        var E=Connect(Guid.NewGuid());var Fp=Connect(Guid.NewGuid());
        foreach(var l in new[]{E,Fp})Drive(l,TrueLine+" @fk_shelter FK_start FK_lift1 FK_deposit1 FK_lift2 FK_deposit2 FK_light_fire",false);
        int fi=0;var fd=Data.flocks[fi];var ft=Data.targets[Index(fd.target)];
        int before0=Fp.P.Game.Flock(fi).positionIndex;
        float ang=MathF.Atan2(Fp.P.Z-ft.z,Fp.P.X-ft.x);
        var (wx,wz)=(ft.x+MathF.Cos(ang)*fd.alertRadius*1.5f,ft.z+MathF.Sin(ang)*fd.alertRadius*1.5f);
        if(Nav.Legal(wx,wz))Walk(Fp,wx,wz);
        int sc0=SharedWork.Scatters;
        E.Receive(world,new(++seq+E.Ack,"sprint","",1,0));
        E.Receive(world,new(++seq+E.Ack,"move","",ft.x,ft.z));
        for(int w=0;w<400&&E.P.Game.Flock(fi).positionIndex==before0;w++)Frame(true);
        Ok(E.P.Game.Flock(fi).positionIndex!=before0,"sprinting approach scatters the flock (production rushing rule)");
        Ok(Fp.P.Game.Flock(fi).positionIndex!=before0&&SharedWork.Scatters>sc0,"one player scattering the flock scatters it for a present partner (FK.9)");
        foreach(var l in new[]{E,Fp})Close(l);
        foreach(var r in results)Console.WriteLine(r);
        Console.WriteLine($"CDR-6 {results.Count(r=>r.StartsWith("PASS"))}/{results.Count} passed; shared kills {Encounters.SharedCredits}, shared work {SharedWork.Credits}, flock scatters {SharedWork.Scatters}");
        if(results.Any(r=>r.StartsWith("FAIL")))throw new Exception("CDR-6 contract failed");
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
