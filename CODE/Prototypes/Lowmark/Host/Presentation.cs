using System.Text.Json;
using System.Text.RegularExpressions;
using Caelmor.Runtime.Gameplay;
using static Content;

// Presentation-only data for the client (WS1, .work/ws1/contract.md): character
// looks, examine text, quest catalogue, interaction options and dialogue
// speakers. Nothing here changes a gameplay rule; text comes from the content,
// the approved quest documents (Host/presentation.json, embedded) or is marked
// for review in .work/ws1/content-sources.md.
static class Presentation
{
    public record Profile(string name,int[] look);
    static readonly JsonElement P;
    public static readonly int[] LookSizes;
    public static readonly int[] DefaultLook;
    public static readonly int BagSize;
    public static readonly byte[] Catalogue;
    // Per target: the action indices that start from it, in content order.
    static readonly List<int>[] targetActions;
    static readonly Dictionary<string,int> speakers=new(StringComparer.OrdinalIgnoreCase);
    static readonly Dictionary<string,int> textOwner=new();
    static readonly Dictionary<string,string> examine=new();
    static readonly int melee;
    static Presentation(){
        using var s=typeof(Presentation).Assembly.GetManifestResourceStream("presentation.json")!;
        P=JsonDocument.Parse(s).RootElement.Clone();
        var look=P.GetProperty("look");
        LookSizes=new[]{"body","skin","hair","hairColour","cloth","cloth","cloth"}.Select(k=>look.GetProperty(k).GetArrayLength()).ToArray();
        DefaultLook=look.GetProperty("default").EnumerateArray().Select(v=>v.GetInt32()).ToArray();
        BagSize=P.GetProperty("bagSize").GetInt32();
        var D=Data;melee=Array.FindIndex(D.skills,k=>k.id=="melee");
        targetActions=D.targets.Select(_=>new List<int>()).ToArray();
        for(int i=0;i<D.actions.Length;i++){
            targetActions[Index(D.actions[i].target)].Add(i);
            if(!string.IsNullOrEmpty(D.actions[i].text))textOwner.TryAdd(D.actions[i].text,i);
        }
        for(int i=0;i<D.targets.Length;i++)if(D.targets[i].kind=="npc")speakers.TryAdd(D.targets[i].name.Split(' ')[0],i);
        var kinds=P.GetProperty("kinds");var named=P.GetProperty("targets");var items=P.GetProperty("items");
        foreach(var t in D.targets)examine[t.id]=named.TryGetProperty(t.id,out var e)?e.GetString()!:kinds.TryGetProperty(t.kind,out var k)?k.GetString()!:t.name+".";
        foreach(var m in D.items)examine["item:"+m.id]=items.TryGetProperty(m.id,out var e)?e.GetString()!:m.name+".";
        Catalogue=JsonSerializer.SerializeToUtf8Bytes(new{cat=Build()});
    }
    // Display level for hover text and the right-click menu (RuneScape's
    // "level-N"). Content has no combat level, so it is derived from the
    // enemy's own health and damage. Presentation only; provisional.
    public static int EnemyLevel(EnemyDefinition e)=>Math.Max(1,(int)MathF.Round(e.health/10f+e.damage));
    public static int CombatLevel(GameplaySession g)=>melee<0?1:g.Level(melee);
    public static string Examine(string key)=>examine.TryGetValue(key,out var t)?t:examine.TryGetValue("item:"+key,out t)?t:"";
    public static IReadOnlyList<int> Actions(int target)=>targetActions[target];
    public static bool Topic(ActionDefinition a)=>a.kind is "dialogue" or "inspect";
    static object Build(){
        var D=Data;var look=P.GetProperty("look");
        string[] S(string k)=>look.GetProperty(k).EnumerateArray().Select(v=>v.GetString()!).ToArray();
        var quests=D.quests.Select((q,qi)=>{
            var doc=P.GetProperty("quests").TryGetProperty(q.id,out var d)?d:default;
            string Str(string k)=>doc.ValueKind==JsonValueKind.Object&&doc.TryGetProperty(k,out var v)?v.GetString()!:"";
            // Prior quests: the quest whose actions set each prerequisite flag.
            var prior=q.all.Select(f=>D.actions.FirstOrDefault(a=>a.flags.Contains(f)&&!string.IsNullOrEmpty(a.quest))?.quest).Where(x=>x!=null&&x!=q.id).Distinct()
                .Select(id=>new{id,name=D.quests[Quest(id!)].name}).ToArray();
            // Items needed: tools the quest's actions require that the quest itself never gives.
            var mine=D.actions.Where(a=>a.quest==q.id).ToArray();
            var given=new HashSet<string>(mine.SelectMany(a=>a.outputs.Select(o=>o.id).Concat(a.conditionalOutputs.Select(o=>o.id))));
            var needed=mine.Select(a=>a.tool).Where(t=>!string.IsNullOrEmpty(t)&&!given.Contains(t)).Distinct().Select(t=>D.items.First(m=>m.id==t).name).ToArray();
            var rewards=doc.ValueKind==JsonValueKind.Object&&doc.TryGetProperty("rewards",out var r)?r.EnumerateArray().Select(v=>v.GetString()!).ToArray():Array.Empty<string>();
            return new{q.id,q.name,desc=Str("desc"),start=Str("start"),reqs=new{quests=prior,skills=Array.Empty<object>(),items=Array.Empty<string>()},items=needed,rewards,src=Str("src"),of=q.stages.Length};
        }).ToArray();
        var targets=new Dictionary<string,object>();
        foreach(var t in D.targets){
            int ei=Array.FindIndex(D.enemies,e=>e.target==t.id);
            targets[t.id]=ei<0?new{t.name,t.kind,ex=examine[t.id]}:new{t.name,t.kind,ex=examine[t.id],lvl=(int?)EnemyLevel(D.enemies[ei])};
        }
        var items=D.items.ToDictionary(m=>m.id,m=>(object)new{m.name,ex=examine["item:"+m.id],m.quest,m.heal,opts=ItemOptions(m)});
        return new{
            look=new{body=S("body"),skin=S("skin"),hair=S("hair"),hairColour=S("hairColour"),cloth=S("cloth"),sizes=LookSizes,@default=DefaultLook},
            skills=D.skills.Select(k=>new{k.id,k.name}),bagSize=BagSize,
            gear=new{provisional=true,slots=P.GetProperty("gearSlots").EnumerateArray().Select(v=>v.GetString())},
            items,targets,quests};
    }
    // Only operations a reused system backs: eating (GameplaySession.Consume).
    static string[] ItemOptions(ItemDefinition m)=>m.heal>0?new[]{"Eat","Examine"}:new[]{"Examine"};
    static readonly Regex name=new(@"^[A-Za-z][A-Za-z0-9 '\-]{0,11}$");
    public static Profile? Check(string? display,int[]? look){
        if(display==null||look==null||look.Length!=LookSizes.Length)return null;
        var n=Regex.Replace(display.Trim()," {2,}"," ");
        if(!name.IsMatch(n))return null;
        for(int i=0;i<look.Length;i++)if(look[i]<0||look[i]>=LookSizes[i])return null;
        return new Profile(n,(int[])look.Clone());
    }
    public static bool Valid(Profile? p)=>p!=null&&Check(p.name,p.look) is not null;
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
            else if(lines.Count==0&&npc){who=D.targets[owner].id;nm=D.targets[owner].name;head=nm.Split(' ')[0].ToLowerInvariant();spoken=true;}
            lines.Add(new Line(who,nm,head,line));
        }
        return spoken&&lines.Count>0?lines.ToArray():null;
    }
    public static int Owner(string text)=>textOwner.TryGetValue(text,out var i)?i:-1;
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
