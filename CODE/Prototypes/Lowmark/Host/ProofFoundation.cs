using System.Text;
using System.Text.Json;
using Caelmor.Runtime.Gameplay;
using static Content;

// Foundation proofs on the real host loop (Director: validate by actual scripted gameplay).
//   * Progression runs: scripted players with realistic training choices play every quest
//     (and the optional fights) and then train on the repeatable wild boar, eating what
//     they cook. Reported per build: levels at each milestone, fights won and lost, time to
//     kill and damage taken per encounter family.
//   * Level-up checks: the tutorial first-fight level-up and the completion level-ups.
//   * Balance checks: every family winnable solo at its expected level, none trivial.
//   * Custody checks: banking, equipment and death never duplicate or lose a unit across
//     repeated deaths, disconnects, stacks, pack expiry and keeper claims.
//   * Anti safe-spot: an enemy that cannot reach its attacker leashes home and cannot be
//     damaged while it returns; the legitimate maximum-range leash is unchanged.
static partial class Host
{
    // The optional fights a thorough player takes: the wreck vermin, the old-post geese,
    // the kitchen leech and the nesting geese.
    const string TrueLineFull="hear_order hear_river settle @skiff ?wreck1 ?wreck2 ?wreck3 notch earth drag ?goose1 ?goose2 post_found @footing !silt1 !silt2 !silt3 !leech clear hatchet stem notch_cut seat maelin_after proof_notches proof_walk close_crossing lift1 deliver1 lift2 deliver2 lift3 deliver3 trunk_lift trunk_set !boar uphill_done TL_EVIDENCE_PLAYER TL_STONE_KEPT quest_finish";
    const string KitchenFull="@fk_shelter FK_start FK_lift1 FK_deposit1 FK_lift2 FK_deposit2 FK_light_fire ?FK_leech FK_prepare FK_resolve FK_recover1 FK_prepare FK_resolve FK_recover2 FK_cook_batch FK_feed1 FK_feed2 FK_feed3 FK_feed4 FK_crew FK_tune FK_finish_crew";
    sealed record Build(string Name,string Stance,string? QuestSkill,bool Wield,bool Mixed,int Grind);
    static readonly Build[] Builds={
        new("Melee, Focused (wields the crew hatchet)","focused",null,true,false,20),
        new("Melee, Guarded-heavy (hatchet)","guarded",null,true,false,20),
        new("Unarmed novice, Focused (never wields)","focused",null,false,false,12),
        new("Mixed: hatchet, then iron axe + jerkin Guarded, then bow Focused","focused",null,true,true,20),
    };
    sealed class RunResult{public string Build="";public int Seed;public Dictionary<string,Dictionary<string,int>> Levels=new();public List<string> LevelUps=new();public int Deaths,Retries;public long Ticks;}
    static Dictionary<string,int> Lv(Resident p)=>Data.skills.Select((k,i)=>(k.id,l:p.Game.Level(i))).ToDictionary(v=>v.id,v=>v.l);
    // Drive a script; '?' marks an optional fight taken only when it is offered.
    static void Play(Link l,string script){
        foreach(var key in script.Split(' ',StringSplitOptions.RemoveEmptyEntries)){
            if(key[0]=='?'){
                int ei=Array.FindIndex(Data.enemies,e=>e.id==key[1..]);
                for(int w=0;w<60&&!l.P.CanFight(ei);w++)Frame(true);
                if(!l.P.CanFight(ei))continue;
                Drive(l,"!"+key[1..],false);continue;
            }
            Drive(l,key,false);
            EatIfLow(l);
        }
    }
    static void EatIfLow(Link l){
        var p=l.P;
        while(p.Game.Health<p.Game.MaxHealth*.5f){
            var food=Data.items.FirstOrDefault(m=>m.heal>0&&p.Game.Quantity(m.id)>0);if(food==null)return;
            int h=p.Game.Health;l.Receive(world,new(++seq+l.Ack,"eat",food.id,0,0));for(int t=0;t<20;t++)Frame(true);
            if(p.Game.Health<=h)return;
        }
    }
    static void Op(Link l,string op,string key,float x=0,float z=0){int d=l.Denied;l.Receive(world,new(++seq+l.Ack,op,key,x,z));Frame(true);if(l.Denied>d){l.Denied=d;throw new Exception($"{op} {key} refused: {l.P.Notice}");}}
    static bool Wait(Func<bool> until,int ticks){for(int t=0;t<ticks&&!until();t++)Frame(true);return until();}
    // Repeatable training: cut timber, fight a respawning boar, harvest it, cook the meat, eat when low.
    // The boar wood off the Brookhollow road: naturally placed wildlife (Director 2026-12-24; PROVISIONAL.md).
    const string TrainBoar="verge_boar1";
    static void Grind(Link l,int kills,Build b,string boar=TrainBoar){
        var p=l.P;int wb=Array.FindIndex(Data.enemies,e=>e.id==boar);
        int act(string id)=>Array.FindIndex(Data.actions,a=>a.id==id);
        // Only work done on this side of the river: the ferry lane is shut to walking.
        bool here(string id)=>act(id) is int i&&i>=0&&Content.Owner.TryGetValue(Data.actions[i].target,out var loc)&&loc==World.At(p.X,p.Z);
        for(int k=0;k<kills;k++){
            if(here("timber_cut")&&p.Offered(act("timber_cut")))Drive(l,"timber_cut",false);
            if(!Wait(()=>p.CanFight(wb),600))continue;
            var sp=Encounters.Spawn(wb);if(p.Dist(sp.x,sp.z)>20)Walk(l,Nav.Nearest(sp.x+3,sp.z+3).x,Nav.Nearest(sp.x+3,sp.z+3).z);
            int deaths=Resident.Deaths;
            // Another player (earlier proofs share the world) may hold the boar: wait and try the next spawn.
            try{Drive(l,"!"+boar,false);}catch(Exception){l.Denied=0;GrindSkips++;for(int t=0;t<100;t++)Frame(true);}
            if(Resident.Deaths>deaths)RecoverPack(l);
            if(p.Offered(act(boar+"_harvest")))Drive(l,boar+"_harvest",false);
            if(here("cook_meat")&&p.Offered(act("cook_meat")))Drive(l,"cook_meat",false);
            EatIfLow(l);
        }
    }
    static void RecoverPack(Link l){
        var p=l.P;
        foreach(var pk in p.Packs.ToList()){
            if(p.Dist(pk.x,pk.z)>20){var at=Nav.Nearest(pk.x,pk.z);Walk(l,at.x,at.z);}
            Op(l,"pack","pack:"+pk.id);Wait(()=>!p.Packs.Contains(pk),400);
        }
    }
    static RunResult Progress(Build b,int seed){
        var r=new RunResult{Build=b.Name,Seed=seed};var t0=world.Tick;int d0=Resident.Deaths,r0=Retries;
        var l=Connect(Guid.NewGuid());var p=l.P;p.BuildName=b.Name.Split(' ')[0].TrimEnd(',',':');
        if(b.Stance!="focused")Op(l,"stance",b.Stance);
        int lv0=p.LevelLog.Count;
        // The True Line, up to the hatchet (wield it once received, as a player would).
        var tl=TrueLineFull.Split(' ');int h=Array.IndexOf(tl,"hatchet");
        Play(l,string.Join(' ',tl.Take(h+1)));
        r.Levels["first fight"]=Lv(p);
        if(b.Wield)Op(l,"equip","crew_hatchet");
        Play(l,string.Join(' ',tl.Skip(h+1)));
        r.Levels["The True Line"]=Lv(p);
        if(b.Mixed){
            // Stand-in for crafted or bought gear (Smithing, Leatherworking, Fletching are not playable yet).
            p.Game.HostTransfer(new[]{("iron_axe",1),("hide_jerkin",1),("hunting_bow",1),("iron_arrows",400)});
            Op(l,"equip","iron_axe");Op(l,"equip","hide_jerkin");Op(l,"stance","guarded");
        }
        Play(l,KitchenFull);
        r.Levels["The Flood Kitchen"]=Lv(p);
        if(b.Mixed){Op(l,"equip","hunting_bow");Op(l,"equip","iron_arrows");Op(l,"stance","focused");}
        Walk(l,Gate("greyharrow","road").x,Gate("greyharrow","road").z);
        Play(l,BankWalk);
        r.Levels["The Bank Walk"]=Lv(p);
        // Train at the boar wood off the Brookhollow road (approved wildlife spot, Director 2026-12-24).
        Walk(l,Gate("brookhollow","west").x,Gate("brookhollow","west").z);
        Grind(l,b.Grind,b);
        r.Levels[$"after {b.Grind} wood boar"]=Lv(p);
        r.LevelUps=p.LevelLog.Skip(lv0).Select(e=>$"{e.tick-t0}:{e.skill} {e.level}").ToList();
        r.Deaths=Resident.Deaths-d0;r.Retries=Retries-r0;r.Ticks=world.Tick-t0;
        // Tutorial checks on this run's own log.
        var ff=p.LevelLog.Skip(lv0).ToList();
        Close(l);
        lastRun=ff;lastStart=t0;
        return r;
    }
    static List<(long tick,string skill,int level)> lastRun=new();static long lastStart;static int GrindSkips;

    static void FoundationChecks(bool progression=true){
        var results=new List<string>();
        void Ok(bool c,string name){results.Add((c?"PASS ":"FAIL ")+name);if(!c)Console.WriteLine("FAIL "+name);}
        Encounters.Log=true;Encounters.Fights.Clear();
        var report=new StringBuilder();
        // ---- 1. Resolver sanity: closed form, minimum hit, max hit, combat level, health ----
        var R=Data.combat!;
        Ok(CombatStatResolver.MaxHealth(R,1)==40&&CombatStatResolver.MaxHealth(R,10)==76&&CombatStatResolver.MaxHealth(R,99)==432,"max health 40 at Vitality 1, 76 at 10, 432 at 99 (content healthBase/perLevel)");
        Ok(CombatStatResolver.CombatLevel(R,1,1,1)==1&&CombatStatResolver.CombatLevel(R,20,20,20)==20&&CombatStatResolver.CombatLevel(R,99,99,99)==99,"combat level reads like a skill level (1, 20, 99)");
        Ok(CombatStatResolver.MaxHit(R,1,10)==5&&CombatStatResolver.MaxHit(R,1,0)>=1,"max hit: level 1 with the crew hatchet is 5; unarmed is at least 1");
        int minHit=int.MaxValue,maxSeen=0,hits=0;
        for(int s=0;s<20000;s++){var o=CombatStatResolver.Resolve(R,CombatStatResolver.Seed(s,7,1003),new CombatAttack("melee",1,5,10),new CombatDefence(2,0));if(o.Hit){hits++;minHit=Math.Min(minHit,o.Damage);maxSeen=Math.Max(maxSeen,o.Damage);}}
        Ok(minHit==1&&maxSeen==5,$"damage on a hit is uniform 1..max (seen {minHit}..{maxSeen}); a miss is never a hit for 0");
        double want=CombatStatResolver.HitChance(CombatStatResolver.AttackRating(R,1,5),CombatStatResolver.DefenceRating(R,2,0));
        Ok(Math.Abs(hits/20000.0-want)<.015,$"level-1 hatchet vs Silt Swimmer: {hits/20000.0:P1} observed, {want:P1} closed form (CPF table 51%)");
        // Soft triangle only: the jerkin's magic defence is an edge, never immunity.
        double jerkinVsMagic=CombatStatResolver.HitChance(CombatStatResolver.AttackRating(R,5,0),CombatStatResolver.DefenceRating(R,5,12));
        Ok(jerkinVsMagic>.25,$"soft triangle: hide jerkin (+12 vs magic) still lets an equal-level caster hit {jerkinVsMagic:P0}");
        // ---- 2. Progression runs ----
        var runs=new List<RunResult>();
        foreach(var b in progression?Builds:Array.Empty<Build>())for(int s=0;s<2;s++){
            int f0=Encounters.Fights.Count;
            var rr=Progress(b,s);runs.Add(rr);
            // First-fight level-up: the chosen combat skill reaches 2 at the footing fight, before the hatchet.
            var ff=rr.Levels["first fight"];var tl=rr.Levels["The True Line"];
            string qs=b.Mixed||b.QuestSkill==null?"melee":b.QuestSkill;
            Ok(ff[qs]>=2,$"{b.Name} #{s}: tutorial first-fight level-up ({qs} {ff[qs]}, Vitality {ff["vitality"]})");
            Ok(tl[qs]>=3&&tl["woodcutting"]>=2&&tl["vitality"]>=2,$"{b.Name} #{s}: completion level-ups ({qs} {tl[qs]}, Woodcutting {tl["woodcutting"]}, Vitality {tl["vitality"]})");
            Ok(lastRun.Any(e=>e.skill==qs&&e.level==2),$"{b.Name} #{s}: level-up event for {qs} 2 reached the frames ({string.Join(", ",lastRun.Take(6).Select(e=>e.skill+" "+e.level))})");
        }
        // Vitality fully trainable by one discipline: its share grows with every damage point and quest.
        foreach(var rr in runs)Ok(rr.Levels.Last().Value["vitality"]>=rr.Levels["The True Line"]["vitality"],$"{rr.Build} #{rr.Seed}: Vitality keeps rising with single-discipline training ({rr.Levels["The True Line"]["vitality"]} -> {rr.Levels.Last().Value["vitality"]})");
        report.AppendLine("PROGRESSION");
        foreach(var rr in runs){
            report.AppendLine($"{rr.Build} #{rr.Seed}: {rr.Ticks/600.0:F1} min of play, deaths {rr.Deaths}, scripted retries {rr.Retries}, boar engagements skipped (held by others) {GrindSkips}");
            foreach(var (m,lv) in rr.Levels)report.AppendLine($"  {m,-22} "+string.Join(" ",lv.Where(v=>v.Value>1||new[]{"melee","defence","vitality"}.Contains(v.Key)).Select(v=>$"{v.Key} {v.Value}")));
            report.AppendLine("  level-ups (min:skill level): "+string.Join(", ",rr.LevelUps.Select(e=>{var q=e.Split(':');return $"{long.Parse(q[0])/600.0:F1}:{q[1]}";})));
        }
        // ---- 3. Encounter table and balance ----
        report.AppendLine("ENCOUNTERS (family | build | won/lost/leashed | time to kill s from first swing | damage taken (% of max HP) | worst damage | HP left %)");
        string Fam(string id)=>id=="wild_boar"?"Wild boar (repeatable)":id.StartsWith("verge_boar")?"Wood boar (repeatable)":Data.targets[Index(Data.enemies.First(e=>e.id==id).target)].name;
        var byFam=Encounters.Fights.GroupBy(f=>Fam(f.r.Enemy)).OrderBy(g=>g.Key);
        double Ttk(Encounters.FightRecord r)=>(r.End-(r.FirstSwing>=0?r.FirstSwing:r.Start))/10.0;
        string line(IEnumerable<(Resident p,Encounters.FightRecord r)> fs){var w=fs.Where(f=>f.r.Won).ToList();var all=fs.ToList();
            if(w.Count==0)return $"0/{all.Count(f=>!f.r.Won&&!f.r.Reset)}/{all.Count(f=>f.r.Reset)}";
            return $"{w.Count}/{all.Count(f=>!f.r.Won&&!f.r.Reset)}/{all.Count(f=>f.r.Reset)} | {w.Average(f=>Ttk(f.r)):F1} | {w.Average(f=>f.r.Taken):F1} ({w.Average(f=>100.0*f.r.Taken/Math.Max(1,f.r.MaxHp)):F0}%) | {w.Max(f=>f.r.Taken)} | {w.Average(f=>100.0*f.r.HpEnd/Math.Max(1,f.r.MaxHp)):F0}";}
        foreach(var g in byFam){
            report.AppendLine($"{g.Key,-24} all builds | {line(g)}");
            foreach(var b in g.GroupBy(f=>f.p.BuildName).OrderBy(x=>x.Key))report.AppendLine($"{"",-24} {b.Key} | {line(b)}");
        }
        foreach(var g in byFam){
            var won=g.Count(f=>f.r.Won);var lost=g.Count(f=>!f.r.Won&&!f.r.Reset);
            Ok(won>0&&won>=4*lost,$"{g.Key}: winnable solo at the expected level ({won} won, {lost} lost)");
            var w=g.Where(f=>f.r.Won).ToList();
            double ttk=w.Count==0?0:w.Average(f=>(f.r.End-f.r.Start)/10.0),swings=w.Count==0?0:w.Average(f=>f.r.Swings),strikes=w.Count==0?0:w.Average(f=>f.r.Strikes);
            // Trivial = killed before it can strike back at all, on average.
            Ok(strikes>=.75||ttk>=3,$"{g.Key}: not trivial (on average {swings:F1} swings, {strikes:F1} enemy strikes, {ttk:F1} s to kill)");
        }
        // ---- 4. Custody: bank, equipment, death, disconnects ----
        Custody(Ok,report);
        // ---- 5. Anti safe-spot ----
        SafeSpot(Ok);
        Encounters.Log=false;
        File.WriteAllText(Path.Combine(World.Work,"sys","foundation_report.txt"),report.ToString());
        Console.Write(report.ToString());
        foreach(var r in results)Console.WriteLine(r);
        Console.WriteLine($"FOUNDATION {results.Count(r=>r.StartsWith("PASS"))}/{results.Count} passed");
        if(results.Any(r=>r.StartsWith("FAIL")))throw new Exception("foundation checks failed");
    }

    static void Custody(Action<bool,string> Ok,StringBuilder report){
        // A character past the tutorial, in Brookhollow, with a bag of mixed items.
        var id=Guid.NewGuid();var l=Connect(id);var p=l.P;
        Drive(l,TrueLine,false);Drive(l,"@fk_shelter",false);
        p.Game.HostTransfer(new[]{("iron_axe",1),("hide_jerkin",1),("hunting_bow",1),("iron_arrows",57),("common_timber",5),("dried_game_strips",3),("tannin_rich_bark",2),("steel_axe",1)});
        Op(l,"equip","crew_hatchet");Op(l,"equip","hide_jerkin");Op(l,"equip","iron_arrows");
        Dictionary<string,int> want=p.Owned();
        bool Same(Dictionary<string,int> a,Dictionary<string,int> b)=>a.Count==b.Count&&a.All(kv=>b.TryGetValue(kv.Key,out var v)&&v==kv.Value);
        string Show(Dictionary<string,int> o)=>string.Join(",",o.OrderBy(kv=>kv.Key).Select(kv=>kv.Key+"x"+kv.Value));
        // Bank: open at Brookhollow, then thousands of random custody moves with checkpoints.
        var bank=Data.banks!.First(b=>b.id=="brookhollow_bank");var bp=Resident.BankPoint(bank);
        Walk(l,bp.x,bp.z);Op(l,"bank",bank.id);Wait(()=>p.OpenBank==bank.id,200);
        Ok(p.OpenBank==bank.id,$"Brookhollow bank opens at its point ({bp.x:F1},{bp.z:F1})");
        var rnd=new Random(11);int moves=0,refused=0;bool kept=true;string first="";
        string[] ids=Data.items.Where(m=>!m.quest).Select(m=>m.id).ToArray();
        for(int n=0;n<3000;n++){
            string op=rnd.Next(6) switch{0=>"deposit",1=>"withdraw",2=>"equip",3=>"unequip",4=>"deposit",_=>"withdraw"};
            string key=op=="unequip"?Presentation.GearSlots[rnd.Next(Presentation.GearSlots.Length)]:rnd.Next(25)==0?(op=="deposit"?(rnd.Next(2)==0?"*bag":"*worn"):ids[rnd.Next(ids.Length)]):ids[rnd.Next(ids.Length)];
            int d=l.Denied;l.Receive(world,new(++seq+l.Ack,op,key,rnd.Next(3)==0?0:rnd.Next(1,7),0));
            if(l.Denied>d){refused++;l.Denied=d;}else moves++;
            if(n%7==0)Frame(true);
            if(!Same(p.Owned(),want)&&kept){kept=false;first=$"after {op} {key}: {Show(p.Owned())} vs {Show(want)}";}
            if(n%500==499){
                // Disconnect and rejoin mid-sequence: every container persists.
                Close(l);Saves.Flush();l=Connect(id);p=l.P;
                if(!Same(p.Owned(),want)&&kept){kept=false;first="after reconnect: "+Show(p.Owned());}
                var at=Resident.BankPoint(bank);if(p.Dist(at.x,at.z)>2)Walk(l,at.x,at.z);
                Op(l,"bank",bank.id);Wait(()=>p.OpenBank==bank.id,200);
            }
        }
        Ok(kept,$"bank and equipment: {moves} moves and {refused} refusals over 6 reconnects; every unit accounted for ({Show(want)}){(kept?"":" FIRST "+first)}");
        // Bank rules: deposit chest refuses withdrawals; everything stacks in the bank.
        Op(l,"deposit","*bag");Op(l,"deposit","*worn");
        Ok(Data.items.All(m=>m.quest||p.Game.Quantity(m.id)==0)&&p.Gear.Count==0&&p.Bank.Values.All(v=>v>0)&&Same(p.Owned(),want),$"deposit all and deposit worn: bag and gear empty, every item one stack in the bank ({p.Bank.Count} stacks)");
        foreach(var kv in p.Bank.ToList())Op(l,"withdraw",kv.Key,0);
        Op(l,"equip","crew_hatchet");Op(l,"equip","hide_jerkin");Op(l,"equip","iron_arrows");
        Ok(Same(p.Owned(),want)&&p.Bank.Count==0,"withdraw all returns every unit");
        // ---- Wire shapes: catalogue, view and frame carry the field-based content types ----
        {
            var cat=JsonDocument.Parse(Presentation.Catalogue).RootElement.GetProperty("cat");
            var st=cat.GetProperty("combat").GetProperty("stances");
            var stanceObjs=st.ValueKind==JsonValueKind.Array?st.EnumerateArray().ToList():st.EnumerateObject().Select(o=>o.Value).ToList();
            Ok(stanceObjs.Count>=2&&stanceObjs.All(s=>s.ValueKind==JsonValueKind.Object&&s.EnumerateObject().Count()>=2),$"catalogue: combat.stances carry their fields ({st.GetRawText().Length} bytes)");
            var items=cat.GetProperty("items");
            var hatchet=items.GetProperty("crew_hatchet").GetProperty("eq");var steel=items.GetProperty("steel_axe").GetProperty("eq");
            bool accOk=hatchet.GetProperty("acc").TryGetProperty("melee",out var a)&&a.GetInt32()==5&&hatchet.GetProperty("pow").GetProperty("melee").GetInt32()==10;
            bool reqOk=steel.GetProperty("req").GetArrayLength()==1&&steel.GetProperty("req")[0].GetProperty("skill").GetString()=="melee"&&steel.GetProperty("req")[0].GetProperty("level").GetInt32()==10;
            Ok(accOk&&reqOk,$"catalogue: equipment bonuses and requirements are filled (hatchet acc {hatchet.GetProperty("acc").GetRawText()} pow {hatchet.GetProperty("pow").GetRawText()}; steel axe req {steel.GetProperty("req").GetRawText()})");
            string? lastView=null;Host.FrameTap=(lk,b)=>{if(lk==l){var f=JsonDocument.Parse(b).RootElement;if(f.TryGetProperty("v",out var v))lastView=v.GetString();}};
            l.Receive(world,new(++seq+l.Ack,"unequip","main_hand",0,0));Frame(true);Op(l,"equip","crew_hatchet");Frame(true);Frame(true);
            var view=lastView==null?default:JsonDocument.Parse(lastView).RootElement;
            bool bonusOk=lastView!=null&&view.GetProperty("bonus").GetProperty("accuracy").GetProperty("melee").GetInt32()==5&&view.GetProperty("bonus").GetProperty("power").GetProperty("melee").GetInt32()==10;
            var sk=lastView==null?default:view.GetProperty("skills").EnumerateArray().First(s=>s.GetProperty("id").GetString()=="melee");
            bool prevOk=lastView!=null&&sk.GetProperty("prev").GetInt32()<=sk.GetProperty("xp").GetInt32()&&sk.GetProperty("prev").GetInt32()==Data.skills.First(s=>s.id=="melee").thresholds[sk.GetProperty("level").GetInt32()-1];
            Ok(bonusOk&&prevOk,$"view: bonus numbers on the wire (melee acc/pow {(lastView==null?"none":view.GetProperty("bonus").GetProperty("accuracy").GetProperty("melee")+"/"+view.GetProperty("bonus").GetProperty("power").GetProperty("melee"))}); skills carry prev (melee {(lastView==null?"":sk.GetRawText())})");
            Host.FrameTap=null;
        }
        // ---- Deaths outside the tutorial ----
        JsonElement? deathFrame=null;
        Host.FrameTap=(lk,b)=>{if(lk==l&&b.AsSpan().IndexOf("\"dd\""u8)>=0)deathFrame=JsonDocument.Parse(b).RootElement.GetProperty("dd").Clone();};
        void Die(){int d0=Resident.Deaths;p.Game.HostHit(p.Game.Health+5);Wait(()=>Resident.Deaths>d0,5);Frame(true);}
        var before=p.Owned();
        var quest=Data.items.Where(m=>m.quest&&p.Game.Quantity(m.id)>0).Select(m=>m.id).ToList();
        Die();
        var top3=new[]{"steel_axe","iron_axe","hide_jerkin"};   // ranking by content value; see report
        int keptUnits=Data.items.Where(m=>!m.quest).Sum(m=>p.Game.Quantity(m.id))+p.Gear.Values.Sum(g=>g.count);
        Ok(p.Packs.Count==1&&quest.All(q=>p.Game.Quantity(q)>0)&&keptUnits==Math.Min(3,before.Where(kv=>!Data.items.First(m=>m.id==kv.Key).quest).Sum(kv=>kv.Value))&&Same(p.Owned(),before),
            $"death: quest items and {keptUnits} most valuable units kept ({string.Join(",",Data.items.Where(m=>p.Game.Quantity(m.id)>0).Select(m=>m.id).Concat(p.Gear.Values.Select(g=>"worn "+g.id)))}), the rest in one owner-only pack; nothing lost");
        var ddOk=deathFrame is {} de&&!de.GetProperty("protected").GetBoolean()&&de.GetProperty("kept").GetArrayLength()>=1&&de.GetProperty("pack").ValueKind==JsonValueKind.Object&&de.GetProperty("pack").GetProperty("id").GetInt32()==p.Packs[0].id&&de.GetProperty("pack").GetProperty("expires").GetInt32()==900&&de.GetProperty("wake").GetString()!.Length>0;
        Ok(ddOk,$"frame: one dd death event with kept, pack and wake ({(deathFrame is {} d0?d0.GetRawText():"none")})");
        Host.FrameTap=null;
        report.AppendLine("DEATH: kept after death 1: "+string.Join(",",Data.items.Where(m=>p.Game.Quantity(m.id)>0).Select(m=>$"{m.id}x{p.Game.Quantity(m.id)}").Concat(p.Gear.Values.Select(g=>$"worn {g.id}x{g.count}")))+" | pack: "+Show(p.Packs[0].items));
        // A second death before reclaiming, carrying more than three things again: the first
        // pack goes to the keeper, never lost.
        p.Game.HostTransfer(new[]{("common_timber",4),("payment",9)});before=p.Owned();
        var firstPack=new Dictionary<string,int>(p.Packs[0].items);
        Die();
        Ok(p.Packs.Count==1&&firstPack.All(kv=>p.Keeper.GetValueOrDefault(kv.Key)>=kv.Value)&&Same(p.Owned(),before),$"repeated death: the earlier pack moves to the recovery keeper; nothing duplicated or lost (packs {p.Packs.Count}, keeper {Show(p.Keeper)}, owned {Show(p.Owned())} vs {Show(before)})");
        // Disconnect with a live pack: its play-time timer pauses offline and everything persists.
        int left=p.Packs[0].left;Close(l);Saves.Flush();
        for(int t=0;t<50;t++)Frame(true);
        l=Connect(id);p=l.P;
        Ok(p.Packs.Count==1&&left-p.Packs[0].left<=2&&Same(p.Owned(),before),$"disconnect: pack and keeper persist; the pack timer paused offline ({left} play ticks left; packs {p.Packs.Count} left {(p.Packs.Count>0?p.Packs[0].left:-1)}; owned {Show(p.Owned())} vs {Show(before)})");
        // Another player never sees or takes it.
        var other=Connect(Guid.NewGuid());
        Ok(other.P.Packs.Count==0&&!other.P.Nearby().Any(o=>o.ToString()!.Contains("pack:")),"packs are owner-only: another player sees no pack");
        Close(other);
        // Reclaim the pack at the death spot (walk there and take it all).
        RecoverPack(l);
        Ok(p.Packs.Count==0&&Same(p.Owned(),before),"reclaim: everything from the pack returns to the bag");
        // Keeper: walk to the respawn point keeper and reclaim.
        var kp=Resident.KeeperPoints().OrderBy(k=>p.Dist(k.x,k.z)).First();
        if(p.Dist(kp.x,kp.z)>20){var at=Nav.Nearest(kp.x,kp.z);Walk(l,at.x,at.z);}
        Op(l,"reclaim",kp.id);Wait(()=>p.Keeper.Count==0,400);
        Ok(p.Keeper.Count==0&&Same(p.Owned(),before),$"recovery keeper ({kp.id}) returns everything held; nothing lost");
        // Expiry: a pack left alone for 15 minutes of play moves to the keeper.
        Die();var pk=p.Packs[0];int ticks=pk.left;
        for(int t=0;t<ticks+2;t++)Frame(true);
        Ok(p.Packs.Count==0&&p.Keeper.Count>0&&Same(p.Owned(),before),$"expiry: after {ticks/600.0:F0} minutes of play the pack moved to the keeper (packs {p.Packs.Count}, keeper stacks {p.Keeper.Count})");
        kp=Resident.KeeperPoints().OrderBy(k=>p.Dist(k.x,k.z)).First();
        if(p.Dist(kp.x,kp.z)>20){var at=Nav.Nearest(kp.x,kp.z);Walk(l,at.x,at.z);}
        Op(l,"reclaim",kp.id);Wait(()=>p.Keeper.Count==0,400);
        // Many deaths in a row with stacks and gear, reconnecting between some.
        bool fine=true;
        for(int k=0;k<12&&fine;k++){
            Die();
            if(k%3==1){Close(l);Saves.Flush();l=Connect(id);p=l.P;}
            if(k%4==3)RecoverPack(l);
            fine=Same(p.Owned(),before);
        }
        Ok(fine,$"12 deaths with stacks, gear and reconnects: every unit still accounted for ({Show(p.Owned())})");
        Close(l);Saves.Flush();
        // ---- Tutorial protection ----
        var T=Connect(Guid.NewGuid());var tp=T.P;
        Drive(T,"hear_order hear_river settle notch earth drag post_found @footing !silt1",false);
        JsonElement? tdd=null;Host.FrameTap=(lk,b)=>{if(lk==T&&b.AsSpan().IndexOf("\"dd\""u8)>=0)tdd=JsonDocument.Parse(b).RootElement.GetProperty("dd").Clone();};
        var tb=tp.Owned();int d1=Resident.Deaths;tp.Game.HostHit(tp.Game.Health+5);Wait(()=>Resident.Deaths>d1,5);Frame(true);
        var fire=Data.targets[Index("fire")];
        Ok(tp.Packs.Count==0&&Same(tp.Owned(),tb)&&tp.Dist(fire.x,fire.z)<5&&tp.Game.Feedback.StartsWith("You recovered at the crew fire"),$"tutorial protection: dying during The True Line keeps everything and recovers at the crew fire ({tp.Dist(fire.x,fire.z):F1} m)");
        Ok(tdd is {} te&&te.GetProperty("protected").GetBoolean()&&te.GetProperty("pack").ValueKind==JsonValueKind.Null,$"frame: protected death event ({(tdd is {} t1?t1.GetRawText():"none")})");
        Host.FrameTap=null;
        // Landing deposit chest (Director ruling 2026-12-24): taught during the tutorial, so it is open
        // and gives things back while the player learns; once The True Line is done it only takes them in.
        var chest=Data.banks!.First(b=>b.id=="landing_deposit_chest");
        Ok(tp.BankAvailable(chest)&&tp.CanWithdraw(chest),$"Landing deposit chest open during The True Line and gives back while learning (availability {chest.availability})");
        Ok(p.Game.Has(Data.tutorial!.completeFlag)&&p.BankAvailable(chest)&&!p.CanWithdraw(chest),"after The True Line the Landing deposit chest only takes things in");
        Close(T);Saves.Flush();
    }

    static void SafeSpot(Action<bool,string> Ok){
        // A bow user lures the wild boar to the edge of its range, then stands past it.
        var l=Connect(Guid.NewGuid());var p=l.P;Drive(l,TrueLine,false);
        p.Game.HostTransfer(new[]{("hunting_bow",1),("iron_arrows",200)});
        Op(l,"equip","hunting_bow");Op(l,"equip","iron_arrows");
        int wb=Array.FindIndex(Data.enemies,e=>e.id=="wild_boar");
        Wait(()=>p.CanFight(wb)&&Encounters.ModeOf(wb)==Encounters.Mode.Idle,900);
        var sp=Encounters.Spawn(wb);float max=Encounters.MaxRange(wb);
        // Find a walkable spot past the maximum range, within bow reach of the range edge.
        (float x,float z)? stand=null,edge=null;
        for(int k=0;k<64&&stand==null;k++){
            float a=k*MathF.PI/32,cx=MathF.Cos(a),cz=MathF.Sin(a);
            var s=(x:sp.x+cx*(max+4.5f),z:sp.z+cz*(max+4.5f));var e=(x:sp.x+cx*(max-.5f),z:sp.z+cz*(max-.5f));
            if(Nav.Legal(s.x,s.z)&&Nav.Legal(e.x,e.z)&&Nav.Sight(s.x,s.z,e.x,e.z)&&Nav.Path(p.X,p.Z,s.x,s.z).Count>0){stand=s;edge=e;}
        }
        Ok(stand!=null,"found a stand past the wild boar's maximum range with bow reach to its edge");
        if(stand is not {} st)return;
        Op(l,"retaliate","",0);
        // Lure: shoot it from inside its range, then retreat past the maximum range.
        var dir=(x:(st.x-sp.x)/(max+4.5f),z:(st.z-sp.z)/(max+4.5f));
        var near=Nav.Nearest(sp.x+dir.x*6,sp.z+dir.z*6);Walk(l,near.x,near.z);
        int unreach0=Encounters.Unreachables,immune0=Encounters.ImmuneSwings;
        Op(l,"attack","wild_boar");
        Wait(()=>Encounters.Shown(wb)<Encounters.MaxHealth(Data.enemies[wb])&&Encounters.ModeOf(wb)==Encounters.Mode.Chase,300);
        l.Receive(world,new(++seq+l.Ack,"run","",1,0));l.Receive(world,new(++seq+l.Ack,"move","",st.x,st.z));Frame(true);
        Wait(()=>!p.Moving,300);
        // From past the leash, keep shooting the boar held at its range edge.
        int hpLow=Encounters.MaxHealth(Data.enemies[wb]);bool returned=false;int during=0,lastHp=Encounters.Shown(wb),edgeShots=0;bool prevReturn=false;
        for(int t=0;t<600;t++){
            if(p.Fighting<0&&Encounters.ModeOf(wb)!=Encounters.Mode.Return&&p.CanFight(wb)&&p.Dist(st.x,st.z)<1.5f){l.Receive(world,new(++seq+l.Ack,"attack","wild_boar",0,0));edgeShots++;}
            if(p.Dist(st.x,st.z)>1.5f&&!p.Moving){l.Receive(world,new(++seq+l.Ack,"move","",st.x,st.z));}
            Frame(true);
            int hp=Encounters.Shown(wb);hpLow=Math.Min(hpLow,hp);
            // A shot fired while it still chased can land on the tick it turns home (damage is
            // applied before the leash decision). Only a drop on a tick that began in Return
            // would be damage landing on the walk home.
            bool wasReturning=returned&&prevReturn;prevReturn=Encounters.ModeOf(wb)==Encounters.Mode.Return;
            if(wasReturning&&hp<lastHp)during++;
            if(Encounters.ModeOf(wb)==Encounters.Mode.Return){returned=true;
                if(p.Fighting<0&&p.CanFight(wb))l.Receive(world,new(++seq+l.Ack,"attack","wild_boar",0,0));}
            lastHp=hp;
            if(returned&&Encounters.ModeOf(wb)==Encounters.Mode.Idle)break;
        }
        Ok(Encounters.Unreachables>unreach0&&returned,$"unreachable target: the boar leashed home after {Encounters.LostLimit(wb)} ticks out of reach (lowest {hpLow}/{Encounters.MaxHealth(Data.enemies[wb])})");
        Ok(during==0,$"no damage lands while it walks home ({Encounters.ImmuneSwings-immune0} shots refused)");
        Ok(Encounters.Shown(wb)==Encounters.MaxHealth(Data.enemies[wb])||!p.CanFight(wb),$"it recovers full health at home ({Encounters.Shown(wb)}/{Encounters.MaxHealth(Data.enemies[wb])}): a safe spot cannot whittle it down");
        Close(l);Saves.Flush();
    }
}
