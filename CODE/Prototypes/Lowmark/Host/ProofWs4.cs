using System.Text.Json;
using System.Text.Json.Nodes;
using static Content;

// WS4 proof on the real host loop: a scripted new player from character creation to
// the crossing, through every instruction step in order (Host/Lessons.cs), with the tab
// reveals, the cutscenes, a protected death, conditional dialogue, the skip path, the
// warning before the first crossing, the far bank, the ferry back to the Landing (open
// after The True Line, Director ruling 2026-12-24) and a tutorial that never repeats
// there. Usage: tools/host.ps1 -Run test ws4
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
        Guid? watched=null;JsonNode? view=null;var scenes=new List<JsonNode>();var stepsSeen=new List<string>();var flashes=new List<string>();var quietSeen=false;JsonNode? wNow=null;var says=new List<string>();
        FrameTap=(lk,bytes)=>{
            if(lk.Id!=watched)return;
            var f=JsonNode.Parse(bytes)!;
            wNow=f["w"];
            if(f["cs"] is {} cs)scenes.Add(cs.DeepClone());
            if(f["v"] is {} v){
                view=JsonNode.Parse(v.GetValue<string>());
                var ls=view!["lessons"];
                if(ls?["step"]?["id"]?.GetValue<string>() is {} sid&&(stepsSeen.Count==0||stepsSeen[^1]!=sid))stepsSeen.Add(sid);
                if(ls?["flash"]?.GetValue<string>() is {} fl&&(flashes.Count==0||flashes[^1]!=fl))flashes.Add(fl);
                if(ls?["quiet"]?.GetValue<bool>()==true)quietSeen=true;
                // Polish 6: every dialogue shown, so a choice can be checked for a reply.
                if(view!["say"]?["lines"]?.AsArray() is {} sl){var t=string.Join(" / ",sl.Select(x=>x?["name"]?.GetValue<string>()+": "+x?["text"]?.GetValue<string>()));if(says.Count==0||says[^1]!=t)says.Add(t);}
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
        // Polish 7 (blind playtest 6): talking to one person opens that person, and the two who argue at
        // the tollpost never stand inside each other (people keep Wander.Apart between them).
        Op(L,"talk","maelin");for(int i=0;i<120&&(p.Moving||view?["talk"]==null&&view?["say"]==null);i++)Frame(true);
        string? talkedTo=view?["talk"]?["id"]?.GetValue<string>();
        Op(L,"talk","hollis");for(int i=0;i<120&&(p.Moving||view?["talk"]?["id"]?.GetValue<string>()!="hollis"&&view?["say"]==null);i++)Frame(true);
        string? talkedTo2=view?["talk"]?["id"]?.GetValue<string>();
        Op(L,"cancel","");for(int i=0;i<300;i++)Frame(true);
        float tollGap=Wander.ClosestPair(p,Data.targets[Index("maelin")].x,Data.targets[Index("maelin")].z,5);
        Ok(talkedTo=="maelin"&&talkedTo2=="hollis"&&tollGap>=Wander.Apart-.05f,$"Talk-to Maelin never opens Hollis and Talk-to Hollis never opens Maelin ({talkedTo}, {talkedTo2}); the people at the tollpost stay {tollGap:F2} m apart (at least {Wander.Apart})");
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
        int hpTrail=p.Game.Health;
        Drive(L,"post_found",false);Settle();
        // Polish 6 (blind playtest 5: geese attacked a player who had not been taught to fight):
        // the nesting geese on the trail are passive and leave a passing player alone.
        Ok(new[]{"goose1","goose2"}.All(g=>Data.enemies.FirstOrDefault(e=>e.id==g) is {} ge&&Encounters.RoleOf(ge)==Encounters.Role.Passive)&&p.Game.Health>=hpTrail,$"the geese on the trail are passive and the player passes them unhurt (health {hpTrail} -> {p.Game.Health})");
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
        // Polish 7 (blind playtest 6, r1_74): choosing "Go down to the bank..." also played "Here's the old
        // post..." and then "Show the two proofs" aloud. A choice does exactly what it says: one proof,
        // the shutting still waits for a second, and no option label is ever a spoken line.
        int sp0=says.Count;
        Drive(L,"proof_walk",false);Settle();
        int hollisT=Index("hollis");var offered=p.Topics(hollisT).Select(i=>Data.actions[i].id).ToArray();
        Ok(p.Game.Has("proof_walk")&&!p.Game.Has("proof_notches")&&!p.Game.Has("crossing_closed")&&offered.Contains("proof_notches")&&!offered.Contains("close_crossing"),$"choosing the walk to the bank gives that proof only; the old post is still an open choice and the crossing is not shut yet (offered: {string.Join(",",offered)})");
        Drive(L,"proof_notches close_crossing",false);Settle();
        var proofSays=says.Skip(sp0).ToArray();
        var labels=Data.actions.Where(a=>a.kind=="dialogue").Select(a=>a.label).ToHashSet();
        var spokenLabels=says.SelectMany(t=>t.Split(" / ")).Select(x=>x[(x.IndexOf(": ")+2)..]).Where(labels.Contains).Distinct().ToArray();
        Ok(spokenLabels.Length==0&&proofSays.Any(t=>t.StartsWith("Hollis Avery: The earth's fresh"))&&proofSays.Any(t=>t.Contains("Whisperflow crossing is shut")),$"the host never sends an option's label as a spoken line, so the player's choice is shown once, as the player's own ({string.Join(" | ",spokenLabels)}); each proof gets its own reply ({string.Join(" | ",proofSays)})");
        Ok(Step()=="carry","after the proof, moving the camp follows");
        // Polish 7 (blind playtest 6: "I stepped into the ring and nothing happened"): carrying a load, a walk
        // that ends inside the set-down ring sets it down; no second click on the ring is needed.
        Drive(L,"lift1",false);
        var ring=p.Game.CurrentTargetPosition(Index("camp"));
        L.Receive(world,new(++seq+L.Ack,"move","",ring.X+1.1f,ring.Z+.6f));for(int i=0;i<900&&(i<3||p.Moving||p.Game.Carry.Length>0&&!p.Game.Has("sack1_done"));i++)Frame(true);Settle();
        Ok(p.Game.Has("sack1_done")&&p.Game.Carry.Length==0,$"walking into the set-down ring with a sack sets it down (carry '{p.Game.Carry}', at {p.X:F1},{p.Z:F1}, ring {ring.X:F1},{ring.Z:F1})");
        Drive(L,"lift2 deliver2 lift3",false);Settle();
        Ok(Step()=="boar",$"the boar in the grain takes over the hint (step {Step()}, boar {p.CanFight(Array.FindIndex(Data.enemies,e=>e.id=="boar"))}, dead {p.Game.Has("boar_dead")})");
        Drive(L,"deliver3 trunk_lift trunk_set !boar",false);Settle();
        Ok(Step()=="uphill",$"the camp settled next (step {Step()}, flags {string.Join(",",new[]{"sack1_done","sack2_done","sack3_done","trunk_done","boar_dead","people_uphill"}.Where(p.Game.Has))})");
        Drive(L,"uphill_done",false);Settle();
        Ok(Step()=="bank","at the camp the deposit chest comes first, before the optional food chain, so carrying on past food never skips it");
        // The deposit chest, taught before the crossing as Tutorial Island's bank tutor does:
        // open it, put something in, take it back out (Director ruling 2026-12-24).
        var chest=Data.banks!.First(b=>b.id=="landing_deposit_chest");
        // Polish 7 (blind playtest 6: clicking the chest opened Hollis standing on it): nobody stands on the chest.
        {var cp=Resident.BankPoint(chest);for(int i=0;i<300;i++)Frame(true);
         var onChest=Data.targets.Select((t,i)=>(t,i)).Where(x=>x.t.kind=="npc"&&Placed(x.t.id)&&p.Game.TargetVisible(x.i)).Select(x=>(x.t.id,d:MathF.Sqrt((x.t.x-cp.x)*(x.t.x-cp.x)+(x.t.z-cp.z)*(x.t.z-cp.z)))).Where(x=>x.d<1.2f).ToArray();
         float campGap=Wander.ClosestPair(p,cp.x,cp.z,6);
         Ok(onChest.Length==0&&campGap>=Wander.Apart-.25f,$"nobody stands on the deposit chest ({string.Join(",",onChest.Select(x=>x.id+" "+x.d.ToString("F2")))}), and the people at the camp stay {campGap:F2} m apart");}
        Ok(view?["lessons"]?["arrow"]?["target"]?.GetValue<string>()=="bank:"+chest.id,"the deposit chest lesson points its arrow at the chest by the fire");
        Ok(view?["near"]?.AsArray().FirstOrDefault(e=>e?["id"]?.GetValue<string>()=="bank:"+chest.id)?["opts"]?[0]?["o"]?.GetValue<string>()=="Open","while learning, the chest's first option is Open");
        Op(L,"bank",chest.id);for(int i=0;i<120&&(p.Moving||p.OpenBank==null);i++)Frame(true);Settle();
        Ok(p.OpenBank==chest.id&&view?["bank"]?["withdraw"]?.GetValue<bool>()==true,"the chest opens, and while learning it gives things back");
        var bagItem=Data.items.First(m=>p.Game.Quantity(m.id)>0).id;int bagHad=p.Game.Quantity(bagItem);
        Op(L,"deposit",bagItem,1);Settle();
        Ok(p.Bank.GetValueOrDefault(bagItem)==1&&p.Game.Quantity(bagItem)==bagHad-1&&Step()=="bank",$"depositing moves one {bagItem} into the chest; the lesson waits for it to come back out");
        Op(L,"withdraw",bagItem,1);Settle();Op(L,"closebank","");Settle();
        Ok(!p.Bank.ContainsKey(bagItem)&&p.Game.Quantity(bagItem)==bagHad&&Step()=="harvest",$"taking it back out finishes the chest lesson; the optional hunting chain comes next (step {Step()})");
        Ok(Step()=="harvest"&&view?["lessons"]?["step"]?["optional"]?.GetValue<bool>()==true&&view?["lessons"]?["step"]?["next"]?.GetValue<string>()=="A choice","the optional hunting chain is offered, naming the next required step");
        Drive(L,"boar_harvest",false);Settle();
        Ok(Step()=="firewood","harvested, then firewood");
        Drive(L,"timber_cut",false);Settle();
        Ok(Step()=="cook","then cooking at the fire");
        Drive(L,"cook_meat",false);Settle();
        Ok(Step()=="eat","then eating");
        p.Game.HostProofHeal();Op(L,"eat","dried_game_strips");Settle();
        Ok(Step()=="choose"&&(view?["journal"]?["text"]?.GetValue<string>()??"").Contains("not hurt"),$"trying to eat at full health is explained in plain words, and the lesson moves on (step {Step()}, hp {p.Game.Health}/{p.Game.MaxHealth}, text '{view?["journal"]?["text"]}')");
        // Polish 6 (blind playtest 5: two choices got no reply): each choice is answered.
        int s0=says.Count;Drive(L,"TL_EVIDENCE_PLAYER",false);Settle(2);
        var r1=says.Skip(s0).ToArray();
        int s1=says.Count;Drive(L,"TL_STONE_KEPT",false);Settle(4);
        var r2=says.Skip(s1).ToArray();
        bool Answered(string[] r)=>r.Any(t=>t.Split(" / ").Any(x=>!x.StartsWith(": ")&&!x.StartsWith("Traveller")&&!x.StartsWith("Ashe")&&x.Length>4));
        Ok(Answered(r1)&&Answered(r2),$"each choice at the fire gets a spoken reply ('{string.Join(" | ",r1)}' then '{string.Join(" | ",r2)}')");
        Ok(scenes.Any(s=>s["id"]?.GetValue<string>()=="landing_nightfall"&&s["atmosphere"]?.GetValue<string>()=="nightcamp"),"nightfall is a cutscene with its own atmosphere (no clock trigger; the open world keeps its light)");
        Ok(Step()=="night","the night lesson follows the choice");
        Drive(L,"feed_camp quest_finish",false);for(int i=0;i<200&&!scenes.Any(s=>s["id"]?.GetValue<string>()=="landing_first_light");i++)Frame(true);Settle();
        Ok(p.Game.CoarseState(tl).ToString()=="Completed"&&scenes.Any(s=>s["id"]?.GetValue<string>()=="landing_first_light"),$"saying good night completes The True Line and first light plays as a cutscene ({p.Game.CoarseState(tl)}, scenes {string.Join(",",scenes.Select(s=>s["id"]))})");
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
        Ok(stepsSeen.SequenceEqual(new[]{"camera","walk","run","talk","journal","examine","inspect","trail","inventory","stance","fight","clear","skills","equip","gather","seat","prove","carry","boar","uphill","bank","harvest","firewood","cook","eat","choose","night","cross"}),
            "every instruction step was reached, in order: "+string.Join(" > ",stepsSeen));
        Ok(flashes.SequenceEqual(new[]{"quests","inventory","combat","skills","equipment"}),"tabs were revealed one at a time, in teaching order: "+string.Join(", ",flashes));
        // ---- 2. After the crossing: the far bank, the ferry back, no second tutorial ----
        var camp=Data.targets[Index("camp")];
        L.Receive(world,new(++seq+L.Ack,"move","",camp.x,camp.z));Settle(6);
        Ok(!p.InCrossingLocation(ferry),$"walking back over the river is refused: the ferry is the only way ('{p.Notice}')");
        Ok(p.AccessOpen(ferry,out var why0)&&why0=="landing_after_true_line"&&p.Offer(ferry)==false,$"after The True Line the Landing is open: Maelin takes people back from the far slip (access {why0})");
        Ok(view?["near"]?.AsArray().FirstOrDefault(e=>e?["id"]?.GetValue<string>()=="ferry:"+ferry.id)?["opts"]?.AsArray().Any(o=>o?["o"]?.GetValue<string>()=="Cross")==true,"the far slip offers Cross");
        {int pd=Resident.ProtectedDeaths;p.Game.HostHit(p.Game.Health+5);for(int i=0;i<5&&p.Game.Health<=0;i++)Frame(true);Settle();
         Ok(!p.InCrossingLocation(ferry)&&Resident.ProtectedDeaths==pd,$"a death on the far side wakes there, unprotected; the Landing's respawn is no shortcut back (at {p.X:F1},{p.Z:F1})");}
        p.Game.HostProofHeal();foreach(var pk in p.Packs.ToList())p.TakePack(pk.id);
        // Reconnect: crossed, lessons over, position kept.
        Close(L);Saves.Flush();view=null;L=Connect(id);p=L.P;Settle(4);
        Ok(p.Crossed.Contains(ferry.id)&&!p.InCrossingLocation(ferry)&&!p.TutorialActive&&Tabs().Length==6,"after reconnecting, the crossing and the open tabs persist");
        // The ferry back: no warning, the return scene, set down at the Landing steps.
        if(ferry.Far is var fb&&p.Dist(fb.x,fb.z)>3)Walk(L,fb.x,fb.z);
        seen0=scenes.Count;
        Op(L,"cross",ferry.id);for(int i=0;i<600&&(p.OnFerry||!p.InCrossingLocation(ferry));i++)Frame(true);Settle();
        Ok(p.InCrossingLocation(ferry)&&p.CrossAsk==null&&scenes.Skip(seen0).Select(x=>x["id"]?.GetValue<string>()).SequenceEqual(new[]{"crossing_back"}),$"Maelin takes a post-tutorial player back with the return scene only ({p.X:F1},{p.Z:F1}; scenes {string.Join(",",scenes.Skip(seen0).Select(x=>x["id"]))})");
        // The tutorial does not repeat: no lessons, no tutorial scenes, no protected death, no tutorial spawns.
        int scenesAtLanding=scenes.Count;
        Walk(L,camp.x,camp.z);for(int i=0;i<30;i++)Frame(true);
        Ok(!p.TutorialActive&&Step()==null&&view?["lessons"]?["teaching"]?.GetValue<bool>()==false&&Tabs().Length==6&&view?["lessons"]?["arrow"]==null,"back at the Landing the lessons do not repeat: no panel, no arrow, every tab open");
        Ok(scenes.Count==scenesAtLanding,$"no tutorial cutscene plays again at the Landing ({string.Join(",",scenes.Skip(scenesAtLanding).Select(x=>x["id"]))})");
        string[] tutorialFoes={"silt1","silt2","silt3","leech","boar"};
        Ok(tutorialFoes.All(e=>Array.FindIndex(Data.enemies,x=>x.id==e) is var ei&&ei>=0&&!p.CanFight(ei)),"the tutorial's creatures do not come back");
        {var again=Data.actions.Where(a=>a.quest==Data.tutorial!.quest&&p.Offered(Array.IndexOf(Data.actions,a))).Select(a=>$"{a.id}({a.kind},{a.minStage}..{a.maxStage},once '{a.once}')").ToArray();
         var staged=Data.actions.Where(a=>a.quest==Data.tutorial!.quest&&a.maxStage>=0&&p.Offered(Array.IndexOf(Data.actions,a))).Select(a=>a.id).ToArray();
         Ok(staged.Length==0&&Data.actions.Where(a=>a.quest==Data.tutorial!.quest&&p.Offered(Array.IndexOf(Data.actions,a))).All(a=>a.kind is "inspect" or "dialogue" or "enter"),$"no stage of The True Line is offered again; only its open-ended epilogue lines and side looks remain ({string.Join(", ",again)}){(staged.Length>0?" STAGED "+string.Join(",",staged):"")}");}
        Ok(p.BankAvailable(chest)&&!p.CanWithdraw(chest)&&view?["near"]?.AsArray().FirstOrDefault(e=>e?["id"]?.GetValue<string>()=="bank:"+chest.id)?["opts"]?[0]?["o"]?.GetValue<string>()=="Deposit","the Landing chest is still there after the tutorial, deposit only");
        {int pd=Resident.ProtectedDeaths,dd=Resident.Deaths;p.Game.HostHit(p.Game.Health+5);for(int i=0;i<5&&Resident.Deaths==dd;i++)Frame(true);Settle();
         Ok(Resident.Deaths==dd+1&&Resident.ProtectedDeaths==pd&&view?["lessons"]?["fell"]==null&&p.InCrossingLocation(ferry),$"a death at the Landing after the tutorial is not protected and wakes at the Landing ({p.X:F1},{p.Z:F1})");}
        p.Game.HostProofHeal();foreach(var pk in p.Packs.ToList())p.TakePack(pk.id);
        Close(L);Saves.Flush();view=null;L=Connect(id);p=L.P;Settle(4);
        Ok(p.InCrossingLocation(ferry)&&!p.TutorialActive&&Step()==null,"a post-tutorial player who logs out at the Landing comes back at the Landing, lessons still over");
        // And out again: no second warning, the outbound scene, the far bank.
        seen0=scenes.Count;
        Op(L,"cross",ferry.id);for(int i=0;i<900&&(p.OnFerry||p.InCrossingLocation(ferry))&&p.CrossAsk==null;i++)Frame(true);Settle();
        Ok(!p.InCrossingLocation(ferry)&&p.CrossAsk==null&&scenes.Skip(seen0).Select(x=>x["id"]?.GetValue<string>()).SequenceEqual(new[]{ferry.outbound.cutscene}),$"crossing out again needs no second warning and plays only the ferry scene ({string.Join(",",scenes.Skip(seen0).Select(x=>x["id"]))})");
        // ---- 3. A content entry reports its own reason once its content exists (ME01) ----
        Lessons.ProofBuilt.Add("ME01_watch");
        bool open=p.AccessOpen(ferry,out var why);
        Ok(open&&why=="me01_safe_bank_game","once ME01's content exists its own access entry holds (it lives at the Landing's shallows)");
        Lessons.ProofBuilt.Clear();
        Close(L);watched=null;
        // ---- 4. The skip path ---------------------------------------------------
        var sid=Guid.NewGuid();watched=sid;view=null;var S=Connect(sid);var sp=S.P;Settle();
        S.Receive(world,new(++seq+S.Ack,"profile","Ashe",0,0,Presentation.DefaultLook));Settle(3);
        Op(S,"lessons","",0);Settle();
        Ok(Tabs().Length==6&&view?["lessons"]?["teaching"]?.GetValue<bool>()==false&&Step()==null&&sp.Game.Stage(tl)==0,"skipping turns the lessons off and opens every tab; The True Line itself is untouched");
        // pt3 blocker: the browser path. The arrival scene is skipped, the lessons are skipped at
        // once, and the player never walks onto the arrival point: Talk-to Maelin from the spawn
        // must still start The True Line and offer her reply on the first talk.
        Op(S,"scene","");Settle();
        Ok(!Spawned(sp)&&sp.Game.Stage(tl)==0,$"after skipping, the player still stands up the road, away from the arrival point ({sp.X:F1},{sp.Z:F1})");
        // Polish 6: Maelin roams 2.5 m about a stand 4.3 m from the arrival point, so standing beside her
        // can be under 6 m from it; when this runs depends on how long the (retuned) earlier fights took.
        // The check is that the talk did not put the player on the arrival point (within 2.5 m).
        Op(S,"talk","maelin");for(int i=0;i<400&&(sp.Moving||view?["talk"]==null);i++)Frame(true);
        Ok(sp.Game.Stage(tl)==1&&sp.Dist(Data.targets[Index("arrival")].x,Data.targets[Index("arrival")].z)>=2.5f&&view?["talk"]?["topics"]?.AsArray().Any(t=>t?["key"]?.GetValue<string>()=="hear_river")==true,$"a player who skipped and walks straight to Maelin starts The True Line by talking to her, and her reply is offered on the first talk (at {sp.X:F1},{sp.Z:F1}, arrived {sp.Game.Has("arrived")}, maelin {sp.Game.CurrentTargetPosition(Index("maelin")).X:F1},{sp.Game.CurrentTargetPosition(Index("maelin")).Z:F1}; stage {sp.Game.Stage(tl)}; notice '{sp.Notice}')");
        Op(S,"talk","hollis");for(int i=0;i<400&&(sp.Moving||view?["talk"]?["id"]?.GetValue<string>()!="hollis");i++)Frame(true);
        Ok(view?["talk"]?["topics"]?.AsArray().Any(t=>t?["key"]?.GetValue<string>()=="hear_order")==true,"Hollis offers his side on the first talk too");
        {int cut=TrueLine.IndexOf("uphill_done")+11,iSettle=TrueLine.IndexOf("settle"),iAfter=TrueLine.IndexOf("maelin_after");
         // Polish 6 (blind playtest 5, skip path): having heard both sides, the task says to ask
         // Hollis how to settle it (the second talk was invisible: "Heard 2/3" stuck).
         Drive(S,"hear_order hear_river",false);Settle();
         var talkBoth=Lessons.Sets[0].steps.First(x=>x.id=="talk").variants!.First(v=>v.when.flags?.Length==2).task;
         Ok(view?["lessons"]?["track"]?["text"]?.GetValue<string>()==talkBoth,$"with the lessons off, both sides heard, the task says to ask Hollis how to settle it ('{view?["lessons"]?["track"]?["text"]}')");
         Drive(S,TrueLine[iSettle..iAfter],false);
         for(int i=0;i<600&&!sp.Game.Has("discovery_finished");i++)Frame(true);Settle();
         var seatAfter=Lessons.Sets[0].steps.First(x=>x.id=="seat").variants!.First(v=>v.when.flags?.Contains("discovery_finished")==true).task;
         Ok(sp.Game.Has("discovery_finished")&&view?["lessons"]?["track"]?["text"]?.GetValue<string>()==seatAfter&&view?["lessons"]?["goal"]?["target"]?.GetValue<string>()=="maelin_footing",$"after the river reads its mark, the task and map flag send the player to Maelin ('{view?["lessons"]?["track"]?["text"]}', flag {view?["lessons"]?["goal"]?["target"]})");
         Drive(S,TrueLine[iAfter..cut],false);Settle();
         // Polish 7 (blind playtest 6): with the lessons off the chest lesson is not set; the task line and
         // flag go straight to the quest's next step (deciding who keeps the proof), titled by the step.
         var chooseTask=Lessons.Sets[0].steps.First(x=>x.id=="choose").task;
         Ok(Step()==null&&view?["lessons"]?["track"]?["text"]?.GetValue<string>()==chooseTask&&view?["lessons"]?["goal"]?["target"]?.GetValue<string>()=="maelin_camp"&&view?["lessons"]?["track"]?["title"]?.GetValue<string>()==Data.quests[tl].stages[sp.Game.Stage(tl)].objective,$"with the lessons off, the chest lesson is passed over: the task line and flag name the choice ('{view?["lessons"]?["track"]?["title"]}: {view?["lessons"]?["track"]?["text"]}', flag {view?["lessons"]?["goal"]?["target"]})");
         // Polish 5 (blind playtest 4, r2_45/46): the optional food chain on the skip path. The fire
         // never offers Cook without the meat; asking anyway names what is missing; the harvest
         // asked for from across the camp walks over and puts the meat in the pack; the channel
         // spinner never outlives the channel.
         string?[] FireOpts()=>view?["near"]?.AsArray().FirstOrDefault(e=>e?["id"]?.GetValue<string>()=="fire")?["opts"]?.AsArray().Select(o=>o?["o"]?.GetValue<string>()).ToArray()??Array.Empty<string?>();
         Drive(S,"timber_cut",false);Settle();
         Ok(sp.Game.Quantity("common_timber")>0&&sp.Game.Quantity("game_meat")==0&&!FireOpts().Contains("Cook game meat"),$"holding only timber, the camp fire does not offer Cook game meat ({string.Join(",",FireOpts())})");
         {int d=S.Denied;S.Receive(world,new(++seq+S.Ack,"act","cook_meat",0,0));Settle();S.Denied=d;}
         Ok(sp.Notice=="You need some game meat for that."&&sp.Game.Quantity("dried_game_strips")==0,$"asking to cook without the meat says what is missing ('{sp.Notice}')");
         var bh=Data.actions.First(a=>a.id=="boar_harvest");var corpse=sp.Game.CurrentTargetPosition(Index(bh.target));
         Ok(sp.Dist(corpse.X,corpse.Z)>4,$"the harvest is asked for from across the camp ({sp.Dist(corpse.X,corpse.Z):F1} m from the boar)");
         S.Receive(world,new(++seq+S.Ack,"act","boar_harvest",0,0));
         bool spun=false,stale=false;
         for(int i=0;i<400&&(sp.Moving||sp.Channelling||i<3);i++){Frame(true);if(wNow!=null)spun=true;}
         Settle();stale=wNow!=null;
         Ok(sp.Game.Quantity("game_meat")==1&&spun&&!stale&&!sp.Channelling,$"the harvest walks to the boar, channels and puts game meat in the pack, and the spinner ends with it (meat {sp.Game.Quantity("game_meat")}, '{sp.Game.Feedback}')");
         Ok(FireOpts().Contains("Cook game meat"),"holding the meat, the fire offers Cook game meat");
         Drive(S,"cook_meat",false);Settle();
         Ok(sp.Game.Quantity("dried_game_strips")==1,"the meat dries into strips at the fire");
         // An interrupted channel leaves no spinner behind (pt4 r2_53..57).
         S.Receive(world,new(++seq+S.Ack,"act","timber_cut",0,0));for(int i=0;i<200&&!sp.Channelling;i++)Frame(true);
         bool chan=sp.Channelling;var tgo=sp.Game.CurrentTargetPosition(Index("camp"));
         S.Receive(world,new(++seq+S.Ack,"move","",tgo.X,tgo.Z));for(int i=0;i<300&&(i<3||sp.Moving);i++)Frame(true);Settle();
         Ok(chan&&!sp.Channelling&&wNow==null&&sp.Idle,$"walking away interrupts a channel; no spinner or busy state stays behind (chan {chan}, w {wNow}, idle {sp.Idle}, fighting {sp.Fighting}, talking {sp.Talking}, session remaining {sp.Game.ChannelRemaining}, '{sp.Game.Feedback}')");
         Drive(S,"timber_cut",false);Settle();
         Drive(S,TrueLine[cut..],false);Settle();}
        Ok(sp.Game.CoarseState(tl).ToString()=="Completed"&&Step()==null&&sp.Bank.Count==0,"a player who skipped still plays The True Line to the end, without ever using the chest (skipping never blocks)");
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
        Ok(op.Crossed.Contains(ferry.id)&&!op.InCrossingLocation(ferry)&&op.AccessOpen(ferry,out _)&&op.Offer(ferry)==false&&!op.TutorialActive,"an older save already past the river counts as crossed, stays on the far bank, and may take the ferry back");
        // It rides back without replaying anything of the tutorial.
        watched=oid;scenes.Clear();Settle();
        if(ferry.Far is var ofb&&op.Dist(ofb.x,ofb.z)>3)Walk(O,ofb.x,ofb.z);
        op.Profile??=new Presentation.Profile("Old",Presentation.DefaultLook);
        Op(O,"cross",ferry.id);for(int i=0;i<600&&(op.OnFerry||!op.InCrossingLocation(ferry));i++)Frame(true);for(int i=0;i<30;i++)Frame(true);
        Ok(op.InCrossingLocation(ferry)&&scenes.Select(x=>x["id"]?.GetValue<string>()).All(x=>x=="crossing_back")&&op.CurrentStep==null,$"the older save rides back to the Landing with no tutorial scene or lesson ({string.Join(",",scenes.Select(x=>x["id"]))})");
        watched=null;
        Close(O);Saves.Flush();FrameTap=null;
        foreach(var r in results)Console.WriteLine(r);
        Console.WriteLine($"WS4 {results.Count(r=>r.StartsWith("PASS"))}/{results.Count} passed; crossings {Resident.Crossings}, returns {Resident.Returns}, cutscenes {Resident.ScenesPlayed}, protected deaths {Resident.ProtectedDeaths}");
        if(results.Any(r=>r.StartsWith("FAIL")))throw new Exception("WS4 onboarding proof failed");
    }
    static bool Spawned(Resident p){var a=Data.targets[Index("arrival")];return p.Dist(a.x,a.z)<6;}
}
