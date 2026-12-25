using System.Text.Json;
using System.Text.RegularExpressions;
using Caelmor.Runtime.Gameplay;
using static Content;

// Presentation-only data for the client (WS1, .work/ws1/contract.md): character
// looks, examine text, quest catalogue, interaction options and dialogue
// speakers. Nothing here changes a gameplay rule. Examine text and quest
// descriptions come from the content (items[].examine, targets[].examine,
// quests[].presentation; E1, 23 Dec 2026); Host/presentation.json keeps only
// host presentation data (looks, bag size, examine fallbacks by kind).
static class Presentation
{
    public record Profile(string name,int[] look);
    static readonly JsonElement P;
    public static readonly int[] LookSizes;
    public static readonly int[] DefaultLook;
    static readonly string[] Beards,Bodies;
    // Looks saved before facial hair (12/24) have 7 entries [body, skin, hair, hairColour,
    // top, legs, feet]; the beard slot is filled with what the old figure wore: the short
    // beard on the male body (b), none on the female body (a).
    public const int OldLookLength=7;
    public static readonly int BagSize;
    public static readonly byte[] Catalogue;
    // Per target: the action indices that start from it, in content order.
    static readonly List<int>[] targetActions;
    static readonly Dictionary<string,int> speakers=new(StringComparer.OrdinalIgnoreCase);
    static readonly Dictionary<string,int> textOwner=new();
    static readonly Dictionary<string,string> examine=new();

    static Presentation(){
        using var s=typeof(Presentation).Assembly.GetManifestResourceStream("presentation.json")!;
        P=JsonDocument.Parse(s).RootElement.Clone();
        var look=P.GetProperty("look");
        LookSizes=new[]{"body","skin","hair","hairColour","cloth","cloth","cloth","beard"}.Select(k=>look.GetProperty(k).GetArrayLength()).ToArray();
        DefaultLook=look.GetProperty("default").EnumerateArray().Select(v=>v.GetInt32()).ToArray();
        Beards=look.GetProperty("beard").EnumerateArray().Select(v=>v.GetString()!).ToArray();
        Bodies=look.GetProperty("body").EnumerateArray().Select(v=>v.GetString()!).ToArray();
        BagSize=P.GetProperty("bagSize").GetInt32();
        var D=Data;
        targetActions=D.targets.Select(_=>new List<int>()).ToArray();
        for(int i=0;i<D.actions.Length;i++){
            targetActions[Index(D.actions[i].target)].Add(i);
            if(!string.IsNullOrEmpty(D.actions[i].text))textOwner.TryAdd(D.actions[i].text,i);
        }
        for(int i=0;i<D.targets.Length;i++)if(D.targets[i].kind=="npc")speakers.TryAdd(D.targets[i].name.Split(' ')[0],i);
        var kinds=P.GetProperty("kinds");
        foreach(var t in D.targets)examine[t.id]=!string.IsNullOrEmpty(t.examine)?t.examine:kinds.TryGetProperty(t.kind,out var k)?k.GetString()!:t.name+".";
        foreach(var m in D.items)examine["item:"+m.id]=!string.IsNullOrEmpty(m.examine)?m.examine:m.name+".";
        foreach(var b in D.banks??Array.Empty<BankDefinition>())examine["bank:"+b.id]=b.kind=="deposit_chest"?b.name+". You can leave things here; collect them at a bank.":b.name+". Your belongings are kept safe here, the same at every bank.";
        Catalogue=JsonSerializer.SerializeToUtf8Bytes(new{cat=Build()},Content.Json);
    }
    // Display level for hover text and the right-click menu (RuneScape's
    // "level-N"): the enemy's content stats.level (CPF §1.5).
    public static int EnemyLevel(EnemyDefinition e)=>Encounters.Level(e);
    public static string Examine(string key)=>examine.TryGetValue(key,out var t)?t:examine.TryGetValue("item:"+key,out t)?t:"";
    public static IReadOnlyList<int> Actions(int target)=>targetActions[target];
    public static bool Topic(ActionDefinition a)=>a.kind is "dialogue" or "inspect";
    static object Build(){
        var D=Data;var look=P.GetProperty("look");
        string[] S(string k)=>look.GetProperty(k).EnumerateArray().Select(v=>v.GetString()!).ToArray();
        var quests=D.quests.Select((q,qi)=>{
            var doc=q.presentation;
            // Prior quests: the quest whose actions set each prerequisite flag.
            var prior=q.all.Select(f=>D.actions.FirstOrDefault(a=>a.flags.Contains(f)&&!string.IsNullOrEmpty(a.quest))?.quest).Where(x=>x!=null&&x!=q.id).Distinct()
                .Select(id=>new{id,name=D.quests[Quest(id!)].name}).ToArray();
            // Items needed: tools the quest's actions require that the quest itself never gives.
            var mine=D.actions.Where(a=>a.quest==q.id).ToArray();
            var given=new HashSet<string>(mine.SelectMany(a=>a.outputs.Select(o=>o.id).Concat(a.conditionalOutputs.Select(o=>o.id))));
            var needed=mine.Select(a=>a.tool).Where(t=>!string.IsNullOrEmpty(t)&&!given.Contains(t)).Distinct().Select(t=>D.items.First(m=>m.id==t).name).ToArray();
            var rewards=doc?.rewards??Array.Empty<string>();
            var xp=(q.xpRewards??Array.Empty<QuestXpReward>()).Select(r=>new{r.skill,r.amount,r.afterStage}).ToArray();
            return new{q.id,q.name,desc=doc?.description??"",start=doc?.startHint??"",reqs=new{quests=prior,skills=Array.Empty<object>(),items=Array.Empty<string>()},items=needed,rewards,src=doc?.source??"",of=q.stages.Length,steps=q.stages.Select(x=>x.objective).ToArray(),qp=q.questPoints,xp};
        }).ToArray();
        var targets=new Dictionary<string,object>();
        foreach(var t in D.targets){
            int ei=Array.FindIndex(D.enemies,e=>e.target==t.id);
            targets[t.id]=ei<0?new{t.name,t.kind,ex=examine[t.id]}:new{t.name,t.kind,ex=examine[t.id],lvl=(int?)EnemyLevel(D.enemies[ei])};
        }
        object? Eq(EquipmentDefinition? e)=>e==null?null:new{e.slot,e.style,ticks=e.attackTicks,e.reach,acc=e.accuracy,pow=e.power,def=e.defence,ammo=e.ammunition,family=e.ammunitionFamily,req=e.requirements??Array.Empty<SkillRequirement>()};
        var items=D.items.ToDictionary(m=>m.id,m=>(object)new{m.name,ex=examine["item:"+m.id],m.quest,m.heal,opts=ItemOptions(m),stack=m.stackable,m.value,eq=Eq(m.equipment)});
        var c=D.combat;
        return new{
            look=new{body=S("body"),skin=S("skin"),hair=S("hair"),hairColour=S("hairColour"),cloth=S("cloth"),beard=S("beard"),sizes=LookSizes,@default=DefaultLook},
            skills=D.skills.Select(k=>new{k.id,k.name,role=k.combatRole,k.style}),bagSize=BagSize,
            gear=new{provisional=false,slots=GearSlots},
            combat=c==null?null:new{stances=c.stances,cap=c.combatLevel?.cap??99,c.healthBase,c.healthPerVitalityLevel},
            banks=(D.banks??Array.Empty<BankDefinition>()).Select(b=>new{b.id,b.name,b.kind,b.location}),
            items,targets,quests};
    }
    public static readonly string[] GearSlots={"main_hand","off_hand","head","body","legs","hands","feet","ammunition"};
    // Operations a system backs: eating (GameplaySession.Consume), wielding and wearing (Host/Progress.cs).
    static string[] ItemOptions(ItemDefinition m){
        var o=new List<string>();if(m.heal>0)o.Add("Eat");
        if(m.equipment!=null)o.Add(m.equipment.slot is "main_hand" or "off_hand"?"Wield":"Wear");
        o.Add("Examine");return o.ToArray();
    }
    static readonly Regex name=new(@"^[A-Za-z][A-Za-z0-9 '\-]{0,11}$");
    public static Profile? Check(string? display,int[]? look){
        if(display==null||look==null||look.Length!=LookSizes.Length&&look.Length!=OldLookLength)return null;
        var n=Regex.Replace(display.Trim()," {2,}"," ");
        if(!name.IsMatch(n))return null;
        for(int i=0;i<look.Length;i++)if(look[i]<0||look[i]>=LookSizes[i])return null;
        return new Profile(n,Filled(look));
    }
    public static bool Valid(Profile? p)=>p!=null&&Check(p.name,p.look) is not null;
    // A copy of the look with every slot the catalogue sizes, missing slots filled.
    static int[] Filled(int[] look){
        var o=new int[LookSizes.Length];Array.Copy(look,o,Math.Min(look.Length,o.Length));
        if(look.Length<=OldLookLength)o[OldLookLength]=Math.Max(0,Array.IndexOf(Beards,Bodies[look[0]]=="b"?"short":"none"));
        return o;
    }
    static readonly Regex prefix=new(@"^([A-Z][A-Za-z'\-]{0,15}(?: [A-Z][A-Za-z'\-]{0,15})?): (.+)$");
    // Dialogue text is "Name: line" with continuation lines for the same
    // speaker. Returns null when the text is not dialogue.
    public record Line(string who,string name,string head,string text);
    public static Line[]? Lines(string text,int action){
        var D=Data;
        int owner=action>=0?Index(D.actions[action].target):-1;
        bool npc=owner>=0&&D.targets[owner].kind=="npc";
        var lines=new List<Line>();string who="",nm="",head="";bool spoken=false;
        foreach(var raw in text.Split('\n')){
            var line=raw.Trim();if(line.Length==0)continue;
            var m=prefix.Match(line);
            if(m.Success){
                var speaker=m.Groups[1].Value;var first=speaker.Split(' ')[0];
                int t=owner>=0&&D.targets[owner].name.Split(' ')[0].Equals(first,StringComparison.OrdinalIgnoreCase)?owner:speakers.TryGetValue(first,out var k)?k:-1;
                who=t<0?"":D.targets[t].id;nm=t<0?speaker:D.targets[t].name;head=first.ToLowerInvariant();line=m.Groups[2].Value;spoken=true;
            }
            // pt3: an unprefixed opening line is the person's own only in a conversation (a
            // dialogue action); on anything else it is narration ("Wynn hands over the dispatch
            // order." on Hollis's inspect was credited to Hollis), shown with no speaker.
            else if(lines.Count==0&&npc&&D.actions[action].kind=="dialogue"){who=D.targets[owner].id;nm=D.targets[owner].name;head=nm.Split(' ')[0].ToLowerInvariant();spoken=true;}
            else if(lines.Count==0&&npc){who="";nm="";head="";spoken=true;}
            lines.Add(new Line(who,nm,head,line));
        }
        return spoken&&lines.Count>0?lines.ToArray():null;
    }
    public static int Owner(string text)=>textOwner.TryGetValue(text,out var i)?i:-1;
    // WS4: the shared session's system wording, said the way a player is spoken to.
    // Presentation only: the session's own Feedback (read by the proofs) is unchanged.
    static readonly (string from,string to)[] friendly={
        ("Explore the landing. Select a person or object, then approach to interact.","Welcome to Whisperflow Landing."),
        ("Checkpoint restored. Interrupted channels, combat and carries were cleared.","Welcome back."),
        ("Activity cancelled. Carried loads can be collected again.","You stop. Anything you were carrying can be picked up again."),
        ("Action interrupted. No resources consumed.","You were interrupted."),   // polish 6: also said after a watch with nothing to use up
        ("Cannot do that here yet. Check the objective, reach, tool and materials.","You can't do that yet. Your quest journal says what comes next."),
        ("Action rejected: missing required inputs.","You don't have what that needs."),
        ("No healing food needed or available.","You are not hurt. Keep the food for when you are."),
        ("That target cannot be attacked.","You can't attack that.")};
    public static string Friendly(string text){
        foreach(var (a,b) in friendly)if(text==a)return b;
        if(text.StartsWith("Gather rejected: "))return "You can't gather that right now. Some things need a tool in your pack or in your hand.";
        if(text.StartsWith("Action rejected: "))return "You can't do that right now.";
        return text.Replace(" Quest progress and inventory retained."," Nothing was lost.");
    }
}

namespace Caelmor.Runtime.Gameplay
{
    // Prototype-only read seam (WS1): skill XP for the skills panel.
    public sealed partial class GameplaySession
    {
        public int Xp(int skill)=>current.data.xp[skill].count;
        public int NextThreshold(int skill){int l=Level(skill);return l>=content.skills[skill].thresholds.Length?-1:content.skills[skill].thresholds[l];}
    }
}
