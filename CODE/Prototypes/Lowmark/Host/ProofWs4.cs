using System.Text.Json;
using System.Text.Json.Nodes;
using static Content;

// WS4 proof on the real host loop: a scripted new player from character creation to
// the crossing, through every instruction step in order (Host/Lessons.cs), with the tab
// reveals, the cutscenes, a protected death, conditional dialogue, the skip path, the
// point-of-no-return warning, the far bank, the closed Landing and a content condition
// that reopens it. Usage: tools/host.ps1 -Run test ws4
static partial class Host
{
    // A scripted player completes the Landing's arrival (an enter volume) before acting.
    static void Arrive(Link l){
        var p=l.P;var tut=Data.tutorial;if(tut==null)return;
        int q=Quest(tut.quest);if(q<0||p.Game.Stage(q)!=0)return;
        for(int i=0;i<Data.actions.Length;i++){
            var a=Data.actions[i];
            if(a.kind!="enter"||a.quest!=tut.quest||a.minStage!=0||!p.Offered(i))continue;
            var at=p.Game.CurrentTargetPosition(Index(a.target));
            l.Receive(world,new(++seq+l.Ack,"move","",at.X,at.Z));
            int w=(int)world.Tick+3000;do Frame(true);while(world.Tick<w&&(p.Moving||p.Game.Stage(q)==0));
            return;
        }
    }
    // A scripted player whose way leads across a crossing takes it, as a player would:
    // walk to the steps, accept the warning, ride the cutscene out.
    static void Ferry(Link l,float x,float z){
        var p=l.P;
        foreach(var c in Lessons.Crossings){
            bool inside=p.InCrossingLocation(c),there=World.At(x,z)?.Id==c.location;
            if(inside==there||p.Offer(c) is null)continue;
            var at=inside?c.Near:c.Far;
            l.Receive(world,new(++seq+l.Ack,"cross",c.id,0,0));
            int w=(int)world.Tick+3000;
            do Frame(true);while(world.Tick<w&&p.CrossAsk==null&&!p.OnFerry);
            if(p.CrossAsk!=null)l.Receive(world,new(++seq+l.Ack,"cross",c.id,1,0));
            w=(int)world.Tick+3000;
            do Frame(true);while(world.Tick<w&&(p.OnFerry||p.CrossAsk!=null));
            if(p.InCrossingLocation(c)==inside)throw new Exception($"crossing {c.id} did not land: {p.Notice} at {p.X:F1},{p.Z:F1}");
        }
    }
    static void Ws4(){
        var results=new List<string>();
        void Ok(bool c,string name){results.Add((c?"PASS ":"FAIL ")+name);if(!c)Console.WriteLine("FAIL "+name);}
        // Every frame of the watched player: the latest view and every cutscene event.
        Guid? watched=null;JsonNode? view=null;var scenes=new List<JsonNode>();var stepsSeen=new List<string>();var flashes=new List<string>();var quietSeen=false;
        FrameTap=(lk,bytes)=>{
            if(lk.Id!=watched)return;
            var f=JsonNode.Parse(bytes)!;
            if(f["cs"] is {} cs)scenes.Add(cs.DeepClone());
            if(f["v"] is {} v){
                view=JsonNode.Parse(v.GetValue<string>());
                var ls=view!["lessons"];
                if(ls?["step"]?["id"]?.GetValue<string>() is {} sid&&(stepsSeen.Count==0||stepsSeen[^1]!=sid))stepsSeen.Add(sid);
                if(ls?["flash"]?.GetValue<string>() is {} fl&&(flashes.Count==0||flashes[^1]!=fl))flashes.Add(fl);
                if(ls?["quiet"]?.GetValue<bool>()==true)quietSeen=true;
            }
        };
        string[] Tabs()=>view?["lessons"]?["tabs"]?.AsArray().Select(t=>t!.GetValue<string>()).ToArray()??Array.Empty<string>();
        string? Step()=>view?["lessons"]?["step"]?["id"]?.GetValue<string>();
        void Settle(int n=3){for(int i=0;i<n;i++)Frame(true);}
        var tl=Quest(Data.tutorial!.quest);
        var ferry=Lessons.Crossings.First();

        // ---- 1. A new player, from character creation ----------------------------
        var id=Guid.NewGuid();watched=id;var L=Connect(id);var p=L.P;Settle();
        Ok(view?["me"]?["create"]?.GetValue<bool>()==true&&scenes.Count==0,"a new player meets character creation first; no cutscene plays behind it");
        Ok(Tabs().SequenceEqual(new[]{"settings"})&&view?["lessons"]?["teaching"]?.GetValue<bool>()==true,$"a new player sees only the Settings tab while the lessons run (tabs: {string.Join(",",Tabs())})");
        L.Receive(world,new(++seq+L.Ack,"profile","Wren",0,0,Presentation.DefaultLook));Settle(4);
        Ok(scenes.Any(s=>s["id"]?.GetValue<string>()=="landing_arrival"),"the arrival cutscene plays once the character is made (the argument at the tollpost)");
        Ok(Step()=="camera"&&!Spawned(p),$"the first instruction is the camera, and the player starts up the road, away from the arrival ({p.X:F1},{p.Z:F1})");
        Ok(view?["lessons"]?["skip"]?["confirm"]!=null,"a skip prompt is offered to experienced players");
        Op(L,"learn","camera");Settle();
        Ok(Step()=="walk"&&view?["lessons"]?["arrow"]?["target"]?.GetValue<string>()=="arrival","after the camera comes walking, with an arrow to the arrival");
        Drive(L,"",false);   // Arrive: walk down to the Landing
        Settle();
        Ok(p.Game.Has("arrived")&&Step()=="run"&&view?["lessons"]?["orbs"]?.AsArray().Any(o=>o!.GetValue<string>()=="run")==true,"walking down to the Landing completes the walk lesson; running comes next and reveals the run orb (WS5)");
        Op(L,"run","",1);Settle();
        Ok(Step()=="talk","running learned, talking comes next");
        // Conditional dialogue before talk: nothing yet. Talk to both sides.
        Drive(L,"hear_river hear_order settle",false);Settle();
        Ok(Step()=="journal"&&Tabs().Contains("quests")&&view?["lessons"]?["flash"]?.GetValue<string>()=="quests","the Quest tab appears and flashes when the journal is taught");
        Op(L,"learn","journal");Settle();
        Ok(Step()=="examine","examining follows the journal");
        // A person with nothing new to say restates the task (conditional dialogue).
        Op(L,"talk","maelin");for(int i=0;i<60&&(p.Moving||view?["say"]==null);i++)Frame(true);
        var said=view?["say"]?["lines"]?[0]?["text"]?.GetValue<string>()??"";
        Ok(said.Contains("Go and look at that post"),$"Maelin restates the task when she has nothing new to say ('{said}')");
        Op(L,"examine","false_post");Settle();
        Ok(Step()=="inspect"&&view?["lessons"]?["step"]?["count"]?["of"]?.GetValue<int>()==3,"examining the post moves to the closer look, with a 0/3 tracker");
        Drive(L,"notch earth drag",false);Settle();
        Ok(Step()=="trail","the three checks done, the trail lesson follows");
        Drive(L,"post_found",false);Settle();
        Ok(Step()=="inventory"&&Tabs().Contains("inventory"),"finding the old post reveals the pack");
        Op(L,"learn","tab:inventory");Settle();
        Ok(Step()=="stance"&&Tabs().Contains("combat"),"combat options are revealed before the first fight");
        Op(L,"learn","tab:combat");Settle();
        Ok(Step()=="fight","then the fight");
        // A protected death while learning: recovered at the crew fire with everything carried.
        Drive(L,"@footing",false);
        var owned0=p.Owned();int d0=Resident.Deaths;
        p.Game.HostHit(p.Game.Health+5);for(int i=0;i<5&&Resident.Deaths==d0;i++)Frame(true);Settle();
        var fire=Data.targets[Index("fire")];
        Ok(Resident.Deaths==d0+1&&p.Owned().OrderBy(k=>k.Key).SequenceEqual(owned0.OrderBy(k=>k.Key))&&p.Dist(fire.x,fire.z)<6&&view?["lessons"]?["fell"]?["title"]!=null,
            $"a death while learning is recovered at the crew fire with nothing lost, and a hint explains it (at {p.X:F1},{p.Z:F1})");
        Drive(L,"@footing !silt1 !silt2 !silt3 !leech",false);Settle();
        Ok(Step()=="clear","the creatures defeated, clearing the footing follows");
        Drive(L,"clear",false);Settle();
        Ok(Step()=="skills"&&Tabs().Contains("skills"),$"the first fight's levels reveal the Skills tab (levels: {string.Join(",",Data.skills.Select((k,i)=>k.id+" "+p.Game.Level(i)))})");
        Op(L,"learn","tab:skills");Settle();
        Ok(Step()=="equip"&&Tabs().Contains("equipment"),"wielding is taught with the Worn equipment tab");
        Drive(L,"hatchet",false);Op(L,"equip","crew_hatchet");Settle();
        Ok(Step()=="gather","wielding the hatchet moves to woodcutting");
        Drive(L,"stem",false);Settle();
        Ok(Step()=="seat","the stem cut, setting the post follows");
        Drive(L,"notch_cut seat",false);
        for(int i=0;i<40;i++)Frame(true);
        Ok(quietSeen,"the hint panel and arrows hide during the discovery at the stone (TL §8: no interface)");
        Drive(L,"maelin_after",false);Settle();
        Ok(Step()=="prove","then the proof for Hollis");
        Drive(L,"proof_notches proof_walk close_crossing",false);Settle();
        Ok(Step()=="carry","after the proof, moving the camp follows");
        Drive(L,"lift1 deliver1 lift2 deliver2 lift3",false);Settle();
        Ok(Step()=="boar",$"the boar in the grain takes over the hint (step {Step()}, boar {p.CanFight(Array.FindIndex(Data.enemies,e=>e.id=="boar"))}, dead {p.Game.Has("boar_dead")})");
        Drive(L,"deliver3 trunk_lift trunk_set !boar",false);Settle();
        Ok(Step()=="uphill",$"the camp settled next (step {Step()}, flags {string.Join(",",new[]{"sack1_done","sack2_done","sack3_done","trunk_done","boar_dead","people_uphill"}.Where(p.Game.Has))})");
        Drive(L,"uphill_done",false);Settle();
        Ok(Step()=="harvest"&&view?["lessons"]?["step"]?["optional"]?.GetValue<bool>()==true&&view?["lessons"]?["step"]?["next"]?.GetValue<string>()=="A choice","the optional hunting chain is offered, naming the next required step");
        Drive(L,"boar_harvest",false);Settle();
        Ok(Step()=="firewood","harvested, then firewood");
        Drive(L,"timber_cut",false);Settle();
        Ok(Step()=="cook","then cooking at the fire");
        Drive(L,"cook_meat",false);Settle();
        Ok(Step()=="eat","then eating");
        p.Game.HostProofHeal();Op(L,"eat","dried_game_strips");Settle();
        Ok(Step()=="choose"&&(view?["journal"]?["text"]?.GetValue<string>()??"").Contains("not hurt"),$"trying to eat at full health is explained in plain words, and the lesson moves on (step {Step()}, hp {p.Game.Health}/{p.Game.MaxHealth}, text '{view?["journal"]?["text"]}')");
        Drive(L,"TL_EVIDENCE_PLAYER TL_STONE_KEPT",false);Settle(4);
        Ok(scenes.Any(s=>s["id"]?.GetValue<string>()=="landing_nightfall"&&s["atmosphere"]?.GetValue<string>()=="nightcamp"),"nightfall is a cutscene with its own atmosphere (no clock trigger; the open world keeps its light)");
        Ok(Step()=="night","the night lesson follows the choice");
        Drive(L,"feed_camp quest_finish",false);for(int i=0;i<200&&!scenes.Any(s=>s["id"]?.GetValue<string>()=="landing_first_light");i++)Frame(true);Settle();
        Ok(p.Game.CoarseState(tl).ToString()=="Completed"&&scenes.Any(s=>s["id"]?.GetValue<string>()=="landing_first_light"),$"saying good night completes The True Line and first light plays as a cutscene ({p.Game.CoarseState(tl)}, scenes {string.Join(",",scenes.Select(s=>s["id"]))})");
        Ok(Step()=="bank","the deposit chest is taught after the quest, because banks[landing_deposit_chest].availability allows it then");
        Op(L,"bank","landing_deposit_chest");for(int i=0;i<80&&(p.Moving||p.OpenBank==null);i++)Frame(true);Op(L,"closebank","");Settle();
        Ok(Step()=="cross"&&view?["lessons"]?["arrow"]?["target"]?.GetValue<string>()=="ferry:"+ferry.id,"the last lesson is the crossing, with an arrow to Maelin's ferry");
        // Walking the lane is never the way across.
        L.Receive(world,new(++seq+L.Ack,"move","",ferry.Far.x,ferry.Far.z+4));Settle(5);
        Ok(p.InCrossingLocation(ferry)&&p.Notice==ferry.laneText,$"walking onto the ferry lane is refused: '{p.Notice}'");
        // The point of no return: warned first, then the cutscene, then the far bank.
        int seen0=scenes.Count;
        Op(L,"cross",ferry.id);for(int i=0;i<600&&p.CrossAsk==null;i++)Frame(true);Settle();
        Ok(view?["lessons"]?["cross"]?["title"]!=null&&!p.OnFerry,"asking to cross shows the point-of-no-return warning first");
        Op(L,"cross",ferry.id,1);Settle();
        var cs=scenes.Skip(seen0).FirstOrDefault(s=>s["id"]?.GetValue<string>()==ferry.outbound.cutscene);
        Ok(p.OnFerry&&cs?["ferry"]?["pilot"]?.GetValue<string>()=="maelin","confirming plays the crossing cutscene with Maelin poling the ferry");
        bool refused=false;{int d=L.Denied;L.Receive(world,new(++seq+L.Ack,"move","",0,0));refused=L.Denied>d;L.Denied=d;}
        Ok(refused,"no walking on the ferry while it crosses");
        for(int i=0;i<400&&p.OnFerry;i++)Frame(true);Settle();
        Ok(!p.InCrossingLocation(ferry)&&p.Dist(ferry.Far.x,ferry.Far.z)<.5f&&p.Crossed.Contains(ferry.id),$"the crossing ends on the far bank ({p.X:F1},{p.Z:F1})");
        Ok(view?["lessons"]?["teaching"]?.GetValue<bool>()==false&&Tabs().Length==6&&Step()==null,"after the crossing the Landing lessons are over and every tab is open");
        Ok(stepsSeen.SequenceEqual(new[]{"camera","walk","run","talk","journal","examine","inspect","trail","inventory","stance","fight","clear","skills","equip","gather","seat","prove","carry","boar","uphill","harvest","firewood","cook","eat","choose","night","bank","cross"}),
            "every instruction step was reached, in order: "+string.Join(" > ",stepsSeen));
        Ok(flashes.SequenceEqual(new[]{"quests","inventory","combat","skills","equipment"}),"tabs were revealed one at a time, in teaching order: "+string.Join(", ",flashes));
        // ---- 2. The Landing is closed afterwards -------------------------------
        var camp=Data.targets[Index("camp")];
        L.Receive(world,new(++seq+L.Ack,"move","",camp.x,camp.z));Settle(6);
        Ok(!p.InCrossingLocation(ferry),$"walking back to the Landing is refused ('{p.Notice}')");
        {int d=L.Denied;L.Receive(world,new(++seq+L.Ack,"cross",ferry.id,0,0));Settle();bool shut=L.Denied>d&&p.Notice==ferry.closedText;L.Denied=d;
         Ok(shut&&p.Offer(ferry)==null,$"Maelin does not take anyone back without a reason: '{p.Notice}'");}
        Ok(view?["near"]?.AsArray().FirstOrDefault(e=>e?["id"]?.GetValue<string>()=="ferry:"+ferry.id)?["opts"]?.AsArray().All(o=>o?["o"]?.GetValue<string>()!="Cross")==true,"the far slip offers no Cross option while the Landing is closed");
        p.Game.HostHit(p.Game.Health+5);for(int i=0;i<5&&p.Game.Health<=0;i++)Frame(true);Settle();
        Ok(!p.InCrossingLocation(ferry),$"a death after crossing never wakes the player back at the Landing (at {p.X:F1},{p.Z:F1})");
        p.Game.HostProofHeal();
        // Reconnect: crossed, lessons off, position kept.
        Close(L);Saves.Flush();view=null;L=Connect(id);p=L.P;Settle(4);
        Ok(p.Crossed.Contains(ferry.id)&&!p.InCrossingLocation(ferry)&&!p.TutorialActive&&Tabs().Length==6,"after reconnecting the crossing, the closed Landing and the open tabs persist");
        // Every access entry in the content is reserved until its content exists.
        Ok(ferry.access.Length>0&&!p.AccessOpen(ferry,out _),$"production access: {ferry.access.Length} entries ({string.Join(", ",ferry.access.Select(a=>a.id))}), all closed until their content is built");
        // ---- 3. A content condition reopens it (ME01 built, after MQ1) ----------
        Lessons.ProofBuilt.Add("ME01_watch");
        bool open=p.AccessOpen(ferry,out var why);
        Ok(open&&why=="me01_safe_bank_game","once ME01's content exists its access entry holds and the Landing opens");
        if(ferry.Far is var fb&&p.Dist(fb.x,fb.z)>3)Walk(L,fb.x,fb.z);
        seen0=scenes.Count;
        Op(L,"cross",ferry.id);for(int i=0;i<600&&p.OnFerry;i++)Frame(true);Settle();
        Ok(p.InCrossingLocation(ferry)&&scenes.Skip(seen0).Any(s=>s["id"]?.GetValue<string>()=="crossing_back"),$"Maelin takes the player back across with its cutscene ({p.X:F1},{p.Z:F1})");
        Ok(!p.TutorialActive&&Step()==null,"the Landing lessons do not repeat on a return visit");
        Op(L,"cross",ferry.id);for(int i=0;i<600&&p.OnFerry;i++)Frame(true);Settle();
        Ok(!p.InCrossingLocation(ferry)&&p.CrossAsk==null,"crossing out again needs no second warning");
        Lessons.ProofBuilt.Clear();
        Close(L);watched=null;
        // ---- 4. The skip path ---------------------------------------------------
        var sid=Guid.NewGuid();watched=sid;view=null;var S=Connect(sid);var sp=S.P;Settle();
        S.Receive(world,new(++seq+S.Ack,"profile","Ashe",0,0,Presentation.DefaultLook));Settle(3);
        Op(S,"lessons","",0);Settle();
        Ok(Tabs().Length==6&&view?["lessons"]?["teaching"]?.GetValue<bool>()==false&&Step()==null&&sp.Game.Stage(tl)==0,"skipping turns the lessons off and opens every tab; The True Line itself is untouched");
        Drive(S,TrueLine,false);Settle();
        Ok(sp.Game.CoarseState(tl).ToString()=="Completed"&&Step()==null,"a player who skipped still plays The True Line to the end");
        Ferry(S,ferry.Far.x,ferry.Far.z+10);
        Ok(!sp.InCrossingLocation(ferry)&&sp.Crossed.Contains(ferry.id),"a player who skipped crosses the same way");
        Close(S);watched=null;
        // ---- 5. Saves from before WS4 -------------------------------------------
        var oid=Guid.NewGuid();var O=Connect(oid);Drive(O,TrueLine,false);Close(O);Saves.Flush();
        var file=Path.Combine(root,oid.ToString("N")+".save");var doc=JsonNode.Parse(File.ReadAllText(file))!;
        doc["extras"]!.AsObject().Remove("lessons");File.WriteAllText(file,doc.ToJsonString());
        O=Connect(oid);var op=O.P;Frame(true);
        Ok(op.InCrossingLocation(ferry)&&!op.Crossed.Contains(ferry.id)&&op.ScenesSeen.Contains("landing_first_light")&&op.SceneEvent==null,"an older save that finished The True Line at the Landing keeps the crossing ahead, without replaying first light");
        Close(O);Saves.Flush();
        doc=JsonNode.Parse(File.ReadAllText(file))!;doc["extras"]!.AsObject().Remove("lessons");doc["x"]=ferry.Far.x;doc["z"]=ferry.Far.z+3;File.WriteAllText(file,doc.ToJsonString());
        O=Connect(oid);op=O.P;
        Ok(op.Crossed.Contains(ferry.id)&&!op.InCrossingLocation(ferry),"an older save already past the river counts as crossed (the Landing stays closed)");
        Close(O);Saves.Flush();FrameTap=null;
        foreach(var r in results)Console.WriteLine(r);
        Console.WriteLine($"WS4 {results.Count(r=>r.StartsWith("PASS"))}/{results.Count} passed; crossings {Resident.Crossings}, returns {Resident.Returns}, cutscenes {Resident.ScenesPlayed}, protected deaths {Resident.ProtectedDeaths}");
        if(results.Any(r=>r.StartsWith("FAIL")))throw new Exception("WS4 onboarding proof failed");
    }
    static bool Spawned(Resident p){var a=Data.targets[Index("arrival")];return p.Dist(a.x,a.z)<6;}
}
