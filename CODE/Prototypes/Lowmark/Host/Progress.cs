using Caelmor.Runtime.Gameplay;
using static Content;

// Foundation milestone on the resident (CPF §§1-4, 7; Director rulings D2, D5, D7, D8, D12):
// worn equipment and its bonuses, stance, combat XP split, regeneration and food pacing,
// the personal bank, and death with recovery packs and the recovery keeper.
//
// Item custody. Every unit a player owns is in exactly one container: the bag (the
// production GameplaySession inventory), Gear, Bank, a Pack or the Keeper. Every move
// between containers is one world-thread step between ticks: the bag side goes through
// GameplaySession.HostTransfer (atomic, never negative) first, and the host side is only
// changed when that succeeded. A checkpoint captures all five containers in the same
// world-thread moment (Capture), so a disconnect, crash or rejoin can never observe a
// half-moved item: no duplication and no loss. The proofs in ProofFoundation.cs count
// every unit across thousands of random moves, deaths, expiries and reconnects.
sealed partial class Resident
{
    public sealed class Pack{public int id;public float x,z;public int left;public Dictionary<string,int> items=new(StringComparer.Ordinal);}
    public readonly Dictionary<string,ItemAmount> Gear=new(StringComparer.Ordinal);   // slot -> item, count (ammunition stacks)
    public readonly Dictionary<string,int> Bank=new(StringComparer.Ordinal);
    public readonly List<Pack> Packs=new();
    public readonly Dictionary<string,int> Keeper=new(StringComparer.Ordinal);
    int packSeq;
    public string StanceId="focused";
    public string BuildName="";   // proof label only
    // Director 12/24 (art pass B6): no "Quest XP to" choice. A quest's combat XP goes to the
    // discipline(s) the player fought with during it: damage dealt per style skill while the
    // quest is active (quest id -> skill id -> damage), saved additively in extras.
    public readonly Dictionary<string,Dictionary<string,double>> QuestFight=new(StringComparer.Ordinal);
    public string? OpenBank;
    (int kind,string key,float x,float z)? arrive;   // 1 bank, 2 pack, 3 keeper
    readonly double[] xpCarry=new double[Data.skills.Length];
    long lastCombat=-1000;double regenCarry;public int FoodWait;
    (float x,float z) deathAt;
    public static int Deaths,ProtectedDeaths,PacksMade,PacksExpired,PacksTaken,KeeperClaims;
    public const int FoodTicks=18,FoodAttackDelay=12,RegenDelay=80,RegenFullTicks=2400;

    static int Skill(string role,string? style=null)=>Array.FindIndex(Data.skills,k=>k.combatRole==role&&(style==null||k.style==style));
    static ItemDefinition Item(string id)=>Data.items.First(i=>i.id==id);
    static ItemDefinition? Find(string id)=>Data.items.FirstOrDefault(i=>i.id==id);
    public int LevelOf(int skill)=>skill<0?1:Game.Level(skill);
    // ---- Worn bonuses and the stat profile -------------------------------
    EquipmentDefinition? Weapon=>Gear.TryGetValue("main_hand",out var w)?Find(w.id)?.equipment:null;
    public string Style=>Weapon?.style??"melee";
    public int StyleSkill=>Math.Max(Skill("style",Style),Skill("style","melee"));
    public float Reach=>Weapon?.reach>0?Weapon.reach:0;
    public int Speed=>Weapon?.attackTicks>0?Weapon.attackTicks:Data.tuning.attackTicks;
    public StanceDefinition? Stance=>Data.combat?.stances?.FirstOrDefault(s=>s.id==StanceId)??Data.combat?.stances?.FirstOrDefault();
    IEnumerable<EquipmentDefinition> Worn(){
        foreach(var (slot,it) in Gear){
            var eq=Find(it.id)?.equipment;if(eq==null)continue;
            // Ammunition counts only when the weapon fires its family.
            if(slot=="ammunition"&&eq.ammunitionFamily!=Weapon?.ammunition)continue;
            yield return eq;
        }
    }
    public int Bonus(string kind,string style)=>Worn().Sum(e=>(kind=="accuracy"?e.accuracy:kind=="power"?e.power:e.defence)?.Of(style)??0)+(kind=="defence"?Stance?.defenceBonus??0:0);
    public CombatAttack Attack()=>new(Style,LevelOf(StyleSkill),Bonus("accuracy",Style),Bonus("power",Style));
    public CombatDefence DefenceAgainst(string style)=>new(LevelOf(Skill("defence")),Bonus("defence",style));
    public int CombatLevel=>Data.combat==null?LevelOf(Skill("style","melee")):CombatStatResolver.CombatLevel(Data.combat,LevelOf(Skill("defence")),LevelOf(Skill("vitality")),
        Enumerable.Range(0,Data.skills.Length).Where(k=>Data.skills[k].combatRole=="style").Select(LevelOf).DefaultIfEmpty(1).Max());
    public bool HasAmmunition(){
        var need=Weapon?.ammunition;if(string.IsNullOrEmpty(need))return true;
        return Gear.TryGetValue("ammunition",out var a)&&a.count>0&&Find(a.id)?.equipment?.ammunitionFamily==need;
    }
    public static int AmmunitionSpent;
    public void SpendAmmunition(){
        if(string.IsNullOrEmpty(Weapon?.ammunition)||!Gear.TryGetValue("ammunition",out var a))return;
        a.count--;AmmunitionSpent++;if(a.count<=0)Gear.Remove("ammunition");
    }
    public void MarkCombat(long tick)=>lastCombat=tick;
    // D5: per damage point, xpPerDamage split by the stance plus the Vitality share.
    public void CombatXp(int damage){
        if(Data.combat==null){Game.HostAddXp(Skill("style","melee"),damage);return;}
        var (st,df,vt)=CombatStatResolver.CombatXp(Data.combat,Stance,damage);
        void Add(int k,double v){if(k<0||v<=0)return;xpCarry[k]+=v;int whole=(int)Math.Floor(xpCarry[k]+1e-9);if(whole>0){xpCarry[k]-=whole;Game.HostAddXp(k,whole);}}
        Add(StyleSkill,st);Add(Skill("defence"),df);Add(Skill("vitality"),vt);
        NoteQuestFight(damage);
    }
    void NoteQuestFight(int damage){
        if(damage<=0)return;string sk=Data.skills[StyleSkill].id;
        for(int q=0;q<Data.quests.Length;q++){
            if(!Game.QuestAvailable(q)||Game.Stage(q)>=Data.quests[q].stages.Length)continue;
            if(!QuestFight.TryGetValue(Data.quests[q].id,out var d))QuestFight[Data.quests[q].id]=d=new(StringComparer.Ordinal);
            d[sk]=d.GetValueOrDefault(sk)+damage;
        }
    }
    // The split the session pays combat quest XP by; null (no fighting in that quest) pays the wielded weapon's style skill.
    IReadOnlyList<(int skill,double weight)>? QuestSplit(int q){
        if(!QuestFight.TryGetValue(Data.quests[q].id,out var d))return null;
        var o=d.Where(kv=>kv.Value>0).Select(kv=>(skill:Array.FindIndex(Data.skills,s=>s.id==kv.Key&&s.combatRole=="style"),weight:kv.Value)).Where(t=>t.skill>=0).OrderBy(t=>t.skill).ToList();
        return o.Count>0?o:null;
    }
    void SyncQuestSkill(){Game.CombatQuestSkill=Data.skills[StyleSkill].id;}

    // ---- Equipment (Phase 1.3 §4 amended by D7; RS Wield/Wear/Remove) ----
    public string? Equip(string id){
        var it=Find(id);var eq=it?.equipment;
        if(it==null||eq==null)return "You cannot wear that.";
        int have=Game.Quantity(id);if(have<=0)return "You do not have that.";
        foreach(var r in eq.requirements??Array.Empty<SkillRequirement>()){
            int k=Array.FindIndex(Data.skills,s=>s.id==r.skill);
            if(LevelOf(k)<r.level)return $"You need {Data.skills[k].name} level {r.level} to {(eq.slot is "main_hand" or "off_hand"?"wield":"wear")} the {it.name}.";
        }
        int n=it.stackable?have:1;
        var deltas=new List<(string,int)>{(id,-n)};
        if(Gear.TryGetValue(eq.slot,out var old)){
            if(old.id==id&&it.stackable){if(!Game.HostTransfer(deltas))return "That cannot move right now.";old.count+=n;return null;}
            deltas.Add((old.id,old.count));
        }
        if(!Game.HostTransfer(deltas))return "That cannot move right now.";
        Gear[eq.slot]=new ItemAmount(id,n);SyncQuestSkill();return null;
    }
    public string? Unequip(string key){
        var slot=Gear.ContainsKey(key)?key:Gear.FirstOrDefault(g=>g.Value.id==key).Key;
        if(slot==null||!Gear.TryGetValue(slot,out var it))return "Nothing is worn there.";
        if(!Game.HostTransfer(new[]{(it.id,it.count)}))return "That cannot move right now.";
        Gear.Remove(slot);SyncQuestSkill();return null;
    }
    public bool SetStance(string id){if(Data.combat?.stances?.Any(s=>s.id==id)!=true)return false;StanceId=id;SaveRequested=true;return true;}

    // ---- Banks (D8; CPF §4.3) --------------------------------------------
    // Positions: the bank's content target when one is authored; otherwise a provisional
    // host point (PROVISIONAL.md, foundation): Brookhollow beside the river-crew store
    // (fk_stores), the Landing chest beside the crew fire, Greyharrow at the town anchor.
    static Dictionary<string,(float x,float z)>? bankAt;
    static readonly Dictionary<string,(string target,float dx,float dz)> ProvisionalBank=new(){
        ["brookhollow_bank"]=("fk_stores",1.2f,1.2f),["landing_deposit_chest"]=("fire",1.6f,-1.2f)};
    public static (float x,float z) BankPoint(BankDefinition b){
        bankAt??=new();
        if(bankAt.TryGetValue(b.id,out var p))return p;
        (float x,float z) at;
        if(!string.IsNullOrEmpty(b.target)&&Index(b.target)>=0){var t=Data.targets[Index(b.target)];at=(t.x,t.z);}
        else if(ProvisionalBank.TryGetValue(b.id,out var pv)&&Index(pv.target)>=0){var t=Data.targets[Index(pv.target)];at=Nav.Nearest(t.x+pv.dx,t.z+pv.dz);}
        else{var loc=World.Locations.FirstOrDefault(l=>l.Id==b.location);at=loc==null?(9999,9999):Nav.Nearest(loc.Anchor.x,loc.Anchor.z);}
        return bankAt[b.id]=at;
    }
    public bool BankAvailable(BankDefinition b){
        var tut=Data.tutorial;bool done=tut==null||Game.Has(tut.completeFlag);
        int tq=tut==null?-1:Quest(tut.quest);
        bool ok=b.availability switch{"afterTutorial"=>done,"duringAndAfterTutorial"=>done||tq>=0&&Game.QuestAvailable(tq),_=>true};
        return ok&&(b.all??Array.Empty<string>()).All(Game.Has)&&!(b.none??Array.Empty<string>()).Any(Game.Has);
    }
    // Whether things come back out here (content banks[].withdraw, read from the content file
    // because the production BankDefinition has no such field): absent means a bank gives
    // back and a deposit chest does not; duringTutorial gives back only while the tutorial
    // runs, so the Landing lesson can deposit and withdraw (Director ruling 2026-12-24).
    static Dictionary<string,string>? withdrawRule;
    public bool CanWithdraw(BankDefinition b){
        if(withdrawRule==null){
            var m=new Dictionary<string,string>(StringComparer.Ordinal);
            using var doc=System.Text.Json.JsonDocument.Parse(Content.Raw);
            if(doc.RootElement.TryGetProperty("banks",out var bs))foreach(var e in bs.EnumerateArray())
                if(e.TryGetProperty("withdraw",out var w)&&e.TryGetProperty("id",out var id))m[id.GetString()!]=w.GetString()!;
            withdrawRule=m;
        }
        var rule=withdrawRule.TryGetValue(b.id,out var r)?r:b.kind=="deposit_chest"?"never":"always";
        return rule switch{"always"=>true,"duringTutorial"=>Learning,_=>false};
    }
    public BankDefinition? OpenBankDef=>OpenBank==null?null:Data.banks?.FirstOrDefault(b=>b.id==OpenBank);
    int BankCapacity=>Data.bankRules?.capacity>0?Data.bankRules.capacity:400;
    public string? Deposit(string id,int count){
        var b=OpenBankDef;if(b==null)return "The bank is not open.";
        if(id=="*bag"){foreach(var m in Data.items.ToArray()){int q=Game.Quantity(m.id);if(q>0){var e=Deposit(m.id,q);if(e!=null)return e;}}return null;}
        if(id=="*worn"){foreach(var slot in Gear.Keys.ToArray()){var it=Gear[slot];if(!Bank.ContainsKey(it.id)&&Bank.Count>=BankCapacity)return "Your bank is full.";Gear.Remove(slot);Bank[it.id]=Bank.GetValueOrDefault(it.id)+it.count;}SyncQuestSkill();return null;}
        int have=Game.Quantity(id);if(have<=0)return "You do not have that.";
        int n=count<=0||count>have?have:count;
        if(!Bank.ContainsKey(id)&&Bank.Count>=BankCapacity)return "Your bank is full.";
        if(!Game.HostTransfer(new[]{(id,-n)}))return "That cannot move right now.";
        Bank[id]=Bank.GetValueOrDefault(id)+n;
        // Polish 7 (blind playtest 6: a pack click with the chest open deposited silently): RuneScape's
        // bank moves the item visibly; here the chat says where it went too. P7 provisional wording.
        var itn=Data.items.FirstOrDefault(m=>m.id==id)?.name??id;
        Notice=(n>1?"You put "+n+" "+itn+" in the ":"You put the "+itn+" in the ")+(b.kind=="deposit_chest"?"chest.":"bank.");
        return null;
    }
    public string? Withdraw(string id,int count){
        var b=OpenBankDef;if(b==null)return "The bank is not open.";
        if(!CanWithdraw(b))return "You can only deposit items here.";
        if(!Bank.TryGetValue(id,out var have)||have<=0)return "You have none of that banked.";
        int n=count<=0||count>have?have:count;
        if(!Game.HostTransfer(new[]{(id,n)}))return "That cannot move right now.";
        if(have-n<=0)Bank.Remove(id);else Bank[id]=have-n;
        var itw=Data.items.FirstOrDefault(m=>m.id==id)?.name??id;
        Notice=(n>1?"You take "+n+" "+itw+" from the ":"You take the "+itw+" from the ")+(b.kind=="deposit_chest"?"chest.":"bank.");   // polish 7, P7 provisional
        return null;
    }

    // ---- Arrival actions (walk to a point, then act) ----------------------
    public void ArriveAt(int kind,string key,float x,float z){arrive=(kind,key,x,z);}
    void Arrival(){
        if(arrive is not {} a||Moving)return;
        if(Dist(a.x,a.z)>2.3f){arrive=null;Notice="You cannot reach that.";return;}
        arrive=null;
        switch(a.kind){
            case 1:OpenBank=a.key;break;
            case 2:TakePack(int.Parse(a.key));break;
            case 3:ClaimKeeper();break;
            case 4:Cross(a.key,false);break;
        }
    }
    public void ClearArrival(){arrive=null;}
    public void TakePack(int id){
        var pk=Packs.FirstOrDefault(q=>q.id==id);if(pk==null)return;
        if(!Game.HostTransfer(pk.items.Select(kv=>(kv.Key,kv.Value)).ToList())){Notice="That cannot move right now.";return;}
        Packs.Remove(pk);PacksTaken++;Notice="You take back everything in your pack.";SaveRequested=true;
    }
    public void ClaimKeeper(){
        if(Keeper.Count==0)return;
        // Fee: content leaves recoveryFeeFreeBelowValue and recoveryFeePercent unset, so reclaiming is free.
        if(!Game.HostTransfer(Keeper.Select(kv=>(kv.Key,kv.Value)).ToList())){Notice="That cannot move right now.";return;}
        Keeper.Clear();KeeperClaims++;Notice="The recovery keeper returns everything held for you.";SaveRequested=true;
    }
    static void Merge(Dictionary<string,int> into,Dictionary<string,int> from){foreach(var (k,v) in from)into[k]=into.GetValueOrDefault(k)+v;}
    public static IEnumerable<(string id,float x,float z)> KeeperPoints(){
        yield return ("keeper:default",Data.tuning.respawnX,Data.tuning.respawnZ);
        foreach(var r in Data.respawnRegions)yield return ("keeper:"+r.id,r.x,r.z);
    }

    // ---- Death (D12; CPF §7.2) -------------------------------------------
    bool Protected(){
        var tut=Data.tutorial;if(tut==null||Data.death?.protections==null)return false;
        int q=Quest(tut.quest);
        foreach(var pr in Data.death.protections){
            if(pr.when=="tutorialIncompleteInLocation"&&!Game.Has(tut.completeFlag)&&World.At(deathAt.x,deathAt.z)?.Id==tut.location)return true;
            if(pr.when=="tutorialActive"&&q>=0&&Game.QuestAvailable(q)&&Game.Stage(q)<Data.quests[q].stages.Length)return true;
        }
        return false;
    }
    string? ProtectedRecoverAt()=>Data.death?.protections?.FirstOrDefault()?.recoverAt;
    // Units ranked by value (unvalued last), worn first among equals, then id: deterministic.
    public static int Value(string id)=>Find(id)?.value??-1;
    // Frame event dd (contract §2): sent once on the frame after a death, then cleared.
    public object? DeathEvent;
    string Wake(bool prot){
        var loc=World.At(X,Z);
        if(prot&&ProtectedRecoverAt() is {} rt&&Index(rt)>=0)return $"{Data.targets[Index(rt)].name}, {loc?.Name??""}".TrimEnd(',',' ');
        var near=Data.targets.Where(t=>World.At(t.x,t.z)==loc&&MathF.Abs(t.x-X)+MathF.Abs(t.z-Z)<10).OrderBy(t=>MathF.Abs(t.x-X)+MathF.Abs(t.z-Z)).FirstOrDefault();
        return near!=null&&loc!=null?$"{near.name}, {loc.Name}":loc?.Name??"the riverbank";
    }
    object[] KeptList(){
        var kept=Data.items.Where(m=>Game.Quantity(m.id)>0).Select(m=>(object)new{id=m.id,count=Game.Quantity(m.id),worn=false}).ToList();
        foreach(var (slot,it) in Gear)kept.Add(new{id=it.id,count=it.count,worn=true});
        return kept.ToArray();
    }
    void Died(){
        bool prot=Data.death!=null&&Protected();
        Died0();
        KeepCrossed();if(prot)Fell();
        var pk=Packs.LastOrDefault();bool fresh=pk!=null&&pk.left==(Data.death?.packPlayTicks>0?Data.death.packPlayTicks:9000);
        DeathEvent=new{@protected=prot,kept=KeptList(),pack=fresh&&!prot?new{id=pk!.id,x=MathF.Round(pk.x,2),z=MathF.Round(pk.z,2),expires=pk.left/10}:null,wake=Wake(prot)};
    }
    void Died0(){
        Deaths++;
        var rules=Data.death;
        if(rules==null)return;
        if(Protected()){
            ProtectedDeaths++;
            if(ProtectedRecoverAt() is {} rt&&Index(rt)>=0){var t=Data.targets[Index(rt)];var at=Nav.Nearest(t.x+1.5f,t.z+1.5f);X=at.x;Z=at.z;}
            Game.HostNotice("You recovered at the crew fire. While you learn the Landing, you keep everything you carry.");
            return;
        }
        // Candidate units: bag and worn items that are not quest items.
        var units=new List<(string id,bool worn,string? slot)>();
        foreach(var m in Data.items){if(rules.questItemsAlwaysKept&&m.quest)continue;int q=Game.Quantity(m.id);for(int i=0;i<q;i++)units.Add((m.id,false,null));}
        foreach(var (slot,it) in Gear){if(rules.questItemsAlwaysKept&&Find(it.id)?.quest==true)continue;for(int i=0;i<it.count;i++)units.Add((it.id,true,slot));}
        var ranked=units.OrderByDescending(u=>Value(u.id)).ThenByDescending(u=>u.worn).ThenBy(u=>u.id,StringComparer.Ordinal).ToList();
        var lost=ranked.Skip(Math.Max(0,rules.keepMostValuable)).ToList();
        if(lost.Count==0){Game.HostNotice(Game.Feedback.Split('.')[0]+". You kept everything you carried.");return;}
        var bagLoss=lost.Where(u=>!u.worn).GroupBy(u=>u.id).ToDictionary(g=>g.Key,g=>g.Count(),StringComparer.Ordinal);
        var wornLoss=lost.Where(u=>u.worn).GroupBy(u=>u.slot!).ToDictionary(g=>g.Key,g=>g.Count());
        if(bagLoss.Count>0&&!Game.HostTransfer(bagLoss.Select(kv=>(kv.Key,-kv.Value)).ToList()))return;   // nothing moved
        var pack=new Pack{id=++packSeq,x=deathAt.x,z=deathAt.z,left=rules.packPlayTicks>0?rules.packPlayTicks:9000};
        Merge(pack.items,bagLoss);
        foreach(var (slot,n) in wornLoss){var it=Gear[slot];pack.items[it.id]=pack.items.GetValueOrDefault(it.id)+n;it.count-=n;if(it.count<=0)Gear.Remove(slot);}
        // An earlier pack is never lost: it goes to the recovery keeper now.
        foreach(var old in Packs){Merge(Keeper,old.items);PacksExpired++;}
        Packs.Clear();Packs.Add(pack);PacksMade++;SyncQuestSkill();SaveRequested=true;
        Game.HostNotice(Game.Feedback.Split('.')[0]+$". You kept your quest items and your {Math.Max(0,rules.keepMostValuable)} most valuable items. The rest lie in your pack where you fell; it is yours alone for 15 minutes of play.");
    }

    // ---- After every committed tick (world thread, between ticks) ---------
    public readonly List<(long tick,string skill,int level)> LevelLog=new();
    public void AfterCommit(long tick){
        if(Encounters.Log)foreach(var (k,l) in Game.LevelUps)LevelLog.Add((tick,Data.skills[k].id,l));
        if(Game.PendingRespawn){Encounters.PlayerDied(this,tick);Died();lastCombat=-1000;}
        if(FoodWait>0)FoodWait--;
        // Regeneration (CPF §3.2): none in combat; after 8 s without damage dealt or taken,
        // empty to full in about 4 minutes at any maximum.
        int max=Game.MaxHealth;
        if(Game.Health<max&&tick-lastCombat>=RegenDelay&&!Game.PendingRespawn){
            regenCarry+=max/(double)RegenFullTicks;int whole=(int)regenCarry;
            if(whole>0){regenCarry-=whole;Game.HostHeal(whole);}
        }else if(Game.Health>=max)regenCarry=0;
        // Recovery packs count down only in play time; unclaimed packs go to the keeper.
        for(int i=Packs.Count-1;i>=0;i--)if(--Packs[i].left<=0){Merge(Keeper,Packs[i].items);Packs.RemoveAt(i);PacksExpired++;SaveRequested=true;Notice="Your pack has gone to the recovery keeper at your respawn point.";}
        Arrival();
        LessonTick(tick);
        if(OpenBank is {} ob&&Data.banks?.FirstOrDefault(b=>b.id==ob) is {} bd){var at=BankPoint(bd);if(Dist(at.x,at.z)>3f||Moving)OpenBank=null;}
    }

    // ---- Checkpoint extras (save v2, additive) ----------------------------
    public sealed class Extras{
        public Dictionary<string,ItemAmount>? gear;public Dictionary<string,int>? bank;public List<Pack>? packs;public Dictionary<string,int>? keeper;
        public string? stance;public string? questSkill;public int packSeq;   // questSkill: read from older saves, no longer used (B6)
        public Dictionary<string,Dictionary<string,double>>? questFight;
        public LessonSave? lessons;   // WS4 (Host/Lessons.cs)
    }
    public Extras CaptureExtras()=>new(){
        gear=Gear.ToDictionary(kv=>kv.Key,kv=>new ItemAmount(kv.Value.id,kv.Value.count)),
        bank=new(Bank),packs=Packs.Select(p=>new Pack{id=p.id,x=p.x,z=p.z,left=p.left,items=new(p.items)}).ToList(),keeper=new(Keeper),
        stance=StanceId,packSeq=packSeq,lessons=CaptureLessons(),
        questFight=QuestFight.Count>0?QuestFight.ToDictionary(kv=>kv.Key,kv=>new Dictionary<string,double>(kv.Value)):null};
    // Refuses (never drops) an owned item the content no longer has, like the bag rule in SaveV2.
    public static void CheckExtras(Extras? e){
        if(e==null)return;
        void Own(string id,int n){if(n<=0)throw new SaveIncompatible("non-positive count for "+id);if(Find(id)==null)throw new SaveIncompatible("held item "+id+" no longer exists");}
        foreach(var (slot,it) in e.gear??new()){Own(it.id,it.count);var eq=Find(it.id)!.equipment;if(eq==null||eq.slot!=slot||!Find(it.id)!.stackable&&it.count!=1)throw new SaveIncompatible("worn "+it.id+" does not fit "+slot);}
        foreach(var (k,v) in e.bank??new())Own(k,v);
        foreach(var (k,v) in e.keeper??new())Own(k,v);
        foreach(var p in e.packs??new()){if(p.items==null||!float.IsFinite(p.x)||!float.IsFinite(p.z))throw new SaveIncompatible("pack");foreach(var (k,v) in p.items)Own(k,v);}
    }
    public void RestoreExtras(Extras? e){
        if(e==null){SyncQuestSkill();return;}
        foreach(var (k,v) in e.gear??new())Gear[k]=new ItemAmount(v.id,v.count);
        foreach(var (k,v) in e.bank??new())Bank[k]=v;
        foreach(var p in e.packs??new())Packs.Add(new Pack{id=p.id,x=p.x,z=p.z,left=Math.Max(1,p.left),items=new(p.items,StringComparer.Ordinal)});
        foreach(var (k,v) in e.keeper??new())Keeper[k]=v;
        if(e.stance!=null&&Data.combat?.stances?.Any(s=>s.id==e.stance)==true)StanceId=e.stance;
        foreach(var (q,d) in e.questFight??new())if(Data.quests.Any(x=>x.id==q))QuestFight[q]=d.Where(kv=>double.IsFinite(kv.Value)&&kv.Value>0).ToDictionary(kv=>kv.Key,kv=>kv.Value,StringComparer.Ordinal);
        packSeq=Math.Max(e.packSeq,Packs.Select(p=>p.id).DefaultIfEmpty(0).Max());
        SyncQuestSkill();
    }
    /// <summary>Every unit this player owns, by item: bag + worn + bank + packs + keeper.</summary>
    public Dictionary<string,int> Owned(){
        var o=new Dictionary<string,int>(StringComparer.Ordinal);
        foreach(var m in Data.items){int q=Game.Quantity(m.id);if(q>0)o[m.id]=q;}
        foreach(var it in Gear.Values)o[it.id]=o.GetValueOrDefault(it.id)+it.count;
        Merge(o,Bank);foreach(var p in Packs)Merge(o,p.items);Merge(o,Keeper);
        return o;
    }
}
