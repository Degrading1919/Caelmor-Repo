using System.Text.Json;
using System.Text.Json.Serialization;
using Caelmor.Runtime.Gameplay;
using static Content;

// WS4 onboarding (FRAMEWORK.md "Instructions, cutscenes and crossings"): the content's
// instruction sets, cutscenes and one-way crossings, read from the production
// content file (GameplayContent.schema.json `instructions`, `cutscenes`, `crossings`).
// The host decides everything: which step is current, which tabs a tutorial has
// revealed, when a cutscene plays, and every crossing. The client only shows it.
static class Lessons
{
    public sealed class Amount{public string id="";public int count=1;}
    public sealed class Cond{
        public string? quest,stageFrom,stageTo,bankAvailable,crossed,carrying;
        [JsonPropertyName("event")] public string? ev;
        public string[]? flags,none,any,worn;public Amount[]? items;public bool? healthFull;public Cond[]? anyOf;
    }
    public sealed class Arrow{public string? target,tab,orb,bank,crossing;public string[]? unless;public Cond? when;}
    public sealed class Count{public string? label;public string[] flags=Array.Empty<string>();}
    public sealed class Reveal{public string[]? tabs,orbs;}
    public sealed class Variant{public Cond when=new();public string? text,task;}
    public sealed class Step{public string id="",title="",text="";public string? task;public Variant[]? variants;public Cond when=new(),done=new();public Cond? until,quiet;public Count? progress;public Arrow[]? arrow;public Reveal? reveal;public bool optional;}
    public sealed class Reminder{public string target="",text="";public Cond when=new();}
    public sealed class Prompt{public string title="",text="",confirm="",cancel="";public string? offer;}
    public sealed class Set{public string id="",quest="",name="";public bool tutorial;public string[]? initialTabs,initialOrbs;public Prompt? skip,death;public Step[] steps=Array.Empty<Step>();public Reminder[]? reminders;}
    public sealed class Shot{public string? at,caption;public float[]? from,to,look;public float seconds;}
    public sealed class Cutscene{public string id="",name="",location="";public Cond? trigger;public string? quest,atmosphere,scene;public bool skippable;public Shot[] shots=Array.Empty<Shot>();}
    public sealed class Access{public string id="",label="",source="";public string? quest,fromStage,untilStage;public bool afterComplete;public string[]? flags,requiresContent;}
    public sealed class Outbound{public Cond when=new();public string cutscene="";public Prompt? warning;}
    public sealed class Back{public string cutscene="";}
    public sealed class Crossing{
        public string id="",name="",location="",route="",gate="";public string? examine,closedText,laneText;
        public Outbound outbound=new();[JsonPropertyName("return")] public Back? back;public Access[] access=Array.Empty<Access>();
        // Resolved from the world: the near-side steps (the location's gate) and the far end of the route.
        [JsonIgnore] public (float x,float z) Near,Far;
    }
    public static readonly Set[] Sets;
    public static readonly Cutscene[] Scenes;
    public static readonly Crossing[] Crossings;
    public static readonly string[] AllTabs={"combat","skills","quests","inventory","equipment","settings"},AllOrbs={"hp","run"};
    public static readonly HashSet<string> ClientEvents=new(StringComparer.Ordinal){"camera","zoom","minimap","journal","tab:combat","tab:skills","tab:quests","tab:inventory","tab:equipment","tab:settings"};
    // Proof only: content ids treated as built, so a reserved access entry can be shown going live.
    public static readonly HashSet<string> ProofBuilt=new(StringComparer.Ordinal);
    static readonly HashSet<string> contentIds;
    static Lessons(){
        using var doc=JsonDocument.Parse(Raw);
        var o=new JsonSerializerOptions{IncludeFields=true};
        T[] Read<T>(string k)=>doc.RootElement.TryGetProperty(k,out var e)?e.Deserialize<T[]>(o)!:Array.Empty<T>();
        Sets=Read<Set>("instructions");Scenes=Read<Cutscene>("cutscenes");Crossings=Read<Crossing>("crossings");
        contentIds=new(Data.actions.Select(a=>a.id).Concat(Data.targets.Select(t=>t.id)).Concat(Data.quests.Select(q=>q.id)).Concat(Data.items.Select(i=>i.id)),StringComparer.Ordinal);
        foreach(var c in Crossings){
            var loc=World.Locations.FirstOrDefault(l=>l.Id==c.location)??throw new InvalidDataException("crossing location "+c.location);
            var r=World.Routes.FirstOrDefault(x=>x.Id==c.route)??throw new InvalidDataException("crossing route "+c.route);
            if(!loc.Gates.TryGetValue(c.gate,out var g))throw new InvalidDataException("crossing gate "+c.gate);
            // The near end is the end of the route at the gate; the far end is the other.
            var a=r.Line[0];var b=r.Line[^1];bool aNear=D2(a,g)<=D2(b,g);
            c.Near=Nav.Nearest(g.x,g.z);var far=aNear?b:a;c.Far=Nav.Nearest(far.x,far.z);
            if(!Nav.Legal(c.Near.x,c.Near.z)||!Nav.Legal(c.Far.x,c.Far.z))throw new InvalidDataException("crossing ends not walkable "+c.id);
        }
        foreach(var s in Scenes)if(s.shots.Length==0)throw new InvalidDataException("cutscene without shots "+s.id);
    }
    static float D2((float x,float z) a,(float x,float z) b)=>(a.x-b.x)*(a.x-b.x)+(a.z-b.z)*(a.z-b.z);
    public static bool Built(string id)=>contentIds.Contains(id)||ProofBuilt.Contains(id);
    public static Crossing? ForRoute(string route)=>Crossings.FirstOrDefault(c=>c.route==route);
    public static Cutscene? Scene(string id)=>Scenes.FirstOrDefault(s=>s.id==id);
    public static int Ticks(Cutscene s)=>(int)MathF.Ceiling(s.shots.Sum(x=>x.seconds)*10);
    public static int StageIndex(int q,string id)=>id=="#complete"?Data.quests[q].stages.Length:Array.FindIndex(Data.quests[q].stages,s=>s.id==id);
}

sealed partial class Resident
{
    // ---- Lesson state (saved in Extras.lessons; additive) -----------------
    public sealed class LessonSave{public string[]? done,seen,crossed;public bool off;}
    public readonly HashSet<string> LessonDone=new(StringComparer.Ordinal),ScenesSeen=new(StringComparer.Ordinal),Crossed=new(StringComparer.Ordinal);
    public readonly HashSet<string> Events=new(StringComparer.Ordinal);   // this session only
    public bool LessonsOff;
    public object? SceneEvent;   // frame `cs`, sent once
    int sceneSeq;long sceneUntil=-1;
    // A crossing in progress: which, which way, when it lands.
    public (Lessons.Crossing c,bool outbound,long until)? Ferry;
    public bool OnFerry=>Ferry.HasValue;
    public string? CrossAsk;   // the crossing whose warning is showing
    long fellUntil=-1;int remindShown=-1;
    public static int Crossings,Returns,ScenesPlayed;
    long nowTick;

    public void Learn(string ev){Events.Add(ev);}
    LessonSave CaptureLessons()=>new(){done=LessonDone.Order(StringComparer.Ordinal).ToArray(),seen=ScenesSeen.Order(StringComparer.Ordinal).ToArray(),crossed=Crossed.Order(StringComparer.Ordinal).ToArray(),off=LessonsOff};
    void RestoreLessons(LessonSave? s){
        if(s==null){
            // A character saved before WS4: anything that already holds is behind them
            // (no arrival scene for a player mid-quest), and a player who finished The True
            // Line and is no longer at the Landing has crossed.
            foreach(var c in Lessons.Scenes)if(c.trigger!=null&&Holds(c.trigger,c.quest))ScenesSeen.Add(c.id);
            foreach(var cr in Lessons.Crossings)if(Holds(cr.outbound.when,null)&&World.At(X,Z)?.Id!=cr.location)Crossed.Add(cr.id);
            return;
        }
        var steps=new HashSet<string>(Lessons.Sets.SelectMany(t=>t.steps.Select(x=>t.id+"."+x.id)));
        foreach(var d in s.done??Array.Empty<string>())if(steps.Contains(d))LessonDone.Add(d);
        foreach(var d in s.seen??Array.Empty<string>())if(Lessons.Scene(d)!=null)ScenesSeen.Add(d);
        foreach(var d in s.crossed??Array.Empty<string>())if(Lessons.Crossings.Any(c=>c.id==d))Crossed.Add(d);
        LessonsOff=s.off;
    }

    // ---- Conditions --------------------------------------------------------
    public bool Holds(Lessons.Cond c,string? quest){
        var g=Game;
        if(c.stageFrom!=null||c.stageTo!=null){
            int q=Quest(c.quest??quest??"");if(q<0||!g.QuestAvailable(q))return false;int st=g.Stage(q);
            if(c.stageFrom!=null&&st<Lessons.StageIndex(q,c.stageFrom))return false;
            if(c.stageTo!=null&&st>Lessons.StageIndex(q,c.stageTo))return false;
        }
        if(c.flags!=null&&!c.flags.All(g.Has))return false;
        if(c.none!=null&&c.none.Any(g.Has))return false;
        if(c.any!=null&&c.any.Length>0&&!c.any.Any(g.Has))return false;
        if(c.ev!=null&&!Events.Contains(c.ev))return false;
        if(c.items!=null&&!c.items.All(i=>g.Quantity(i.id)>=i.count))return false;
        if(c.worn!=null&&!c.worn.All(w=>Gear.ContainsKey(w)||Gear.Values.Any(v=>v.id==w)))return false;
        if(c.bankAvailable!=null&&!(D.banks?.FirstOrDefault(b=>b.id==c.bankAvailable) is {} bk&&BankAvailable(bk)))return false;
        if(c.healthFull==true&&g.Health<g.MaxHealth)return false;
        if(c.crossed!=null&&!Crossed.Contains(c.crossed))return false;
        // WS5: a carried load. "*" any load, "-" empty hands, otherwise that load.
        if(c.carrying!=null&&!(c.carrying=="*"?g.Carry.Length>0:c.carrying=="-"?g.Carry.Length==0:g.Carry==c.carrying))return false;
        if(c.anyOf!=null&&!c.anyOf.Any(x=>Holds(x,quest)))return false;
        return true;
    }
    // A step's window has closed: its `until` holds, or its quest has moved past stageTo.
    bool Closed(Lessons.Set s,Lessons.Step st){
        if(st.until!=null&&Holds(st.until,s.quest))return true;
        var w=st.when;
        if(w.stageTo!=null){int q=Quest(w.quest??s.quest);if(q>=0&&Game.QuestAvailable(q)&&Game.Stage(q)>Lessons.StageIndex(q,w.stageTo))return true;}
        return false;
    }
    // The current step of a set: the first step not done whose window is open. Steps
    // already done, or whose window closed, are recorded and passed.
    (Lessons.Step step,int index)? Current(Lessons.Set s){
        for(int i=0;i<s.steps.Length;i++){
            var st=s.steps[i];var key=s.id+"."+st.id;
            if(LessonDone.Contains(key))continue;
            if(Closed(s,st)){LessonDone.Add(key);continue;}
            if(!Holds(st.when,s.quest))continue;
            if(Holds(st.done,s.quest)){LessonDone.Add(key);SaveRequested=true;continue;}
            return (st,i);
        }
        return null;
    }
    // WS5: still on the tutorial quest (aggressive creatures leave such a player alone, lessons on or off).
    public bool Learning=>Data.tutorial is {} tu&&!Game.Has(tu.completeFlag);
    public bool TutorialActive=>Lessons.Sets.FirstOrDefault(s=>s.tutorial) is {} t&&!LessonsOff&&!Finished(t);
    bool Finished(Lessons.Set s)=>s.steps.All(st=>LessonDone.Contains(s.id+"."+st.id));
    public string? CurrentStep=>Lessons.Sets.Select(s=>Current(s) is {} c?s.id+"."+c.step.id:null).FirstOrDefault(x=>x!=null);

    // ---- Every committed tick: steps, cutscene triggers, the ferry --------
    void LessonTick(long tick){
        nowTick=tick;
        foreach(var s in Lessons.Sets)Current(s);
        if(Game.LevelUps.Count>0)Learn("level");
        // Cutscenes play once, one at a time, in their own location.
        if(tick>=sceneUntil&&!OnFerry&&Profile!=null){
            var here=World.At(X,Z)?.Id;
            foreach(var c in Lessons.Scenes){
                if(c.trigger==null||ScenesSeen.Contains(c.id)||c.location!=here||!Holds(c.trigger,c.quest))continue;
                // The tutorial is not repeatable (Director, 2026-12-24): its scenes never play for a
                // player who has crossed out of the tutorial location, even on a return visit.
                if(PastTutorial&&c.quest==Data.tutorial!.quest)continue;
                Play(c,tick);break;
            }
        }
        if(Ferry is {} f&&tick>=f.until)Land(f.c,f.outbound);
    }
    void Play(Lessons.Cutscene c,long tick,Lessons.Crossing? cr=null,bool outbound=true){
        ScenesSeen.Add(c.id);SaveRequested=true;ScenesPlayed++;
        sceneUntil=tick+Lessons.Ticks(c);
        (float x,float z) Anchor(string? at){
            if(at=="scene"&&cr!=null)return outbound?cr.Near:cr.Far;
            if(at!=null&&at!="player"&&Index(at)>=0){var p=Game.CurrentTargetPosition(Index(at));return (p.X,p.Z);}
            return (X,Z);
        }
        float R(float v)=>MathF.Round(v,2);
        SceneEvent=new{n=++sceneSeq,c.id,c.name,c.atmosphere,c.scene,c.skippable,
            ferry=cr==null?null:new{from=outbound?new[]{R(cr.Near.x),R(cr.Near.z)}:new[]{R(cr.Far.x),R(cr.Far.z)},to=outbound?new[]{R(cr.Far.x),R(cr.Far.z)}:new[]{R(cr.Near.x),R(cr.Near.z)},pilot="maelin"},
            shots=c.shots.Select(s=>{var a=Anchor(s.at);return new{at=new[]{R(a.x),R(a.z)},from=s.from??new[]{0f,3,-6},to=s.to??s.from??new[]{0f,3,-6},look=s.look??new[]{0f,1.2f,0},s.seconds,s.caption};}).ToArray()};
    }
    // The client skipped or finished a cutscene: a crossing lands at once.
    public bool EndScene(){
        if(nowTick>=sceneUntil)return false;
        sceneUntil=nowTick;
        if(Ferry is {} f)Ferry=(f.c,f.outbound,nowTick);
        return true;
    }

    // ---- Crossings ---------------------------------------------------------
    public bool AccessOpen(Lessons.Crossing c,out string? why){
        foreach(var a in c.access){
            if(a.requiresContent!=null&&!a.requiresContent.All(Lessons.Built))continue;
            if(a.quest!=null){
                int q=Quest(a.quest);if(q<0||!Game.QuestAvailable(q))continue;
                int st=Game.Stage(q);bool complete=st>=Data.quests[q].stages.Length;
                if(complete&&!a.afterComplete)continue;
                if(!complete){
                    if(a.fromStage!=null&&st<Lessons.StageIndex(q,a.fromStage))continue;
                    if(a.untilStage!=null&&st>Lessons.StageIndex(q,a.untilStage))continue;
                    if(a.fromStage==null&&a.untilStage==null)continue;   // a quest entry opens inside its window only
                }
            }
            if(a.flags!=null&&!a.flags.All(Game.Has))continue;
            why=a.id;return true;
        }
        why=null;return false;
    }
    public bool InCrossingLocation(Lessons.Crossing c)=>World.At(X,Z)?.Id==c.location;
    // Crossed out of the tutorial's location: the tutorial is behind this player for good.
    public bool PastTutorial=>Data.tutorial is {} tu&&Lessons.Crossings.Any(c=>c.location==tu.location&&Crossed.Contains(c.id));
    // Which way a crossing would go now, or null when it is not offered.
    public bool? Offer(Lessons.Crossing c){
        if(InCrossingLocation(c))return Holds(c.outbound.when,null)?true:null;
        return c.back!=null&&AccessOpen(c,out _)?false:null;
    }
    // Walking the lane is always shut on a crossing route: the crossing is played, not walked.
    public string? LaneNotice(Route r){
        var c=Lessons.ForRoute(r.Id);
        if(c==null)return r.Gate==null||Game.Has(r.Gate.Flag)?null:r.Gate.Notice;
        if(r.Gate!=null&&!Game.Has(r.Gate.Flag))return r.Gate.Notice;
        return c.laneText??"Cross at the steps.";
    }
    // Ask to cross (the warning comes first on a first outbound crossing), or confirm.
    public string? Cross(string id,bool confirm){
        var c=Lessons.Crossings.FirstOrDefault(x=>x.id==id);if(c==null)return "";
        if(OnFerry)return "You are already on the ferry.";
        var way=Offer(c);
        if(way==null)return InCrossingLocation(c)?"The crossing is shut until the true post reads clear":c.closedText??"Nobody is crossing today.";
        var at=way.Value?c.Near:c.Far;
        if(Dist(at.x,at.z)>3.2f)return null;   // the caller walks there first
        if(!confirm&&way.Value&&c.outbound.warning!=null&&!Crossed.Contains(c.id)){CrossAsk=c.id;return "";}
        CrossAsk=null;
        var scene=Lessons.Scene(way.Value?c.outbound.cutscene:c.back!.cutscene)!;
        ClearForScene();
        Ferry=(c,way.Value,nowTick+Lessons.Ticks(scene));
        Play(scene,nowTick,c,way.Value);
        Learn("cross");
        return "";
    }
    void ClearForScene(){path.Clear();plan=null;pending=null;approach=-1;Fighting=-1;Dst=null;Talking=-1;OpenBank=null;ClearArrival();Game.ClearTransient();Hush=Game.Feedback;}
    // The session's own "activity cancelled" line after a scene starts is not news to the player.
    string? Hush;
    void Land(Lessons.Crossing c,bool outbound){
        Ferry=null;var to=outbound?c.Far:c.Near;X=to.x;Z=to.z;
        if(outbound){Crossed.Add(c.id);Crossings++;Notice="Maelin ties off at the far bank. The road runs on towards Brookhollow.";}
        else{Returns++;Notice="Maelin sets you down at the Landing steps.";}
        foreach(var s in Lessons.Sets)Current(s);
        SaveRequested=true;
    }
    // A player who crossed wakes on the far side after a death there: the respawn point in
    // the crossing's location is never a shortcut back over the river. One who died inside
    // the location (open again after the tutorial) wakes there, unprotected.
    void KeepCrossed(){
        foreach(var c in Lessons.Crossings){
            if(!Crossed.Contains(c.id)||!InCrossingLocation(c))continue;
            if(AccessOpen(c,out _)&&World.At(deathAt.x,deathAt.z)?.Id==c.location)continue;
            X=c.Far.x;Z=c.Far.z;
        }
    }
    // Proof only: put a crossed character back on the near side (no player path does this).
    public void HostProofReturn(Lessons.Crossing c){ClearForScene();Ferry=null;Crossed.Remove(c.id);X=c.Near.x;Z=c.Near.z;}
    public void Fell(){if(TutorialActive)fellUntil=nowTick+150;}

    // ---- Conditional dialogue: a person restates the task -------------------
    public string? Reminder(int target){
        var id=D.targets[target].id;
        foreach(var s in Lessons.Sets)foreach(var r in s.reminders??Array.Empty<Lessons.Reminder>())
            if(r.target==id&&Holds(r.when,s.quest))return r.text;
        // WS5: anyone on a quest's page with nothing authored points at what comes next,
        // so a player who skipped the lessons is never left without a lead.
        if(D.targets[target].kind!="npc"||Here==null)return null;
        foreach(var qid in Here.Quests){
            int q=Quest(qid);if(q<0||!Game.QuestAvailable(q))continue;int st=Game.Stage(q);
            if(st<=0||st>=D.quests[q].stages.Length)continue;
            return D.targets[target].name.Split(' ')[0]+": "+D.quests[q].stages[st].objective+" That's where you're needed.";
        }
        return null;
    }
    void Remind(){
        if(Talking<0){remindShown=-1;return;}
        // WS5d: a conversation kept open after an answer ends quietly when nothing is left to say.
        if(TalkKept){if(!Moving&&!pending.HasValue&&!Topics(Talking).Any()){Talking=-1;TalkKept=false;remindShown=-1;}return;}
        if(Moving||remindShown==Talking||Topics(Talking).Any())return;
        var at=Game.CurrentTargetPosition(Talking);if(Dist(at.X,at.Z)>2.3f)return;
        var text=Reminder(Talking);if(text==null){remindShown=Talking;Notice=D.targets[Talking].name+" has nothing to say to you right now.";return;}
        var lines=Presentation.Lines(text,-1);if(lines==null)return;
        remindShown=Talking;var first=lines.FirstOrDefault(l=>l.who!="")??lines[0];
        say=new{n=++sayN,first.who,first.name,first.head,lines};
    }

    // Polish 6: a step's wording follows where the player is inside it (content `variants`:
    // the first whose condition holds replaces the text and/or the task line).
    Lessons.Variant? VariantOf(Lessons.Step st,string quest)=>st.variants?.FirstOrDefault(v=>Holds(v.when,quest));
    string TextOf(Lessons.Step st,string quest)=>VariantOf(st,quest)?.text??st.text;
    string? TaskOf(Lessons.Step st,string quest)=>VariantOf(st,quest) is {} v?v.task??v.text??st.task:st.task;
    // Polish 6: with the lessons off the task card is titled with the quest's current objective
    // (what the journal says), not the lesson's name ("Walking" after arriving).
    // Polish 7 (blind playtest 6: "Decide who keeps the evidence" over "Open the deposit chest"): only
    // when the step finishes the stage itself (its flags are the stage's own) does the objective title it.
    string TrackTitle(Lessons.Step st,string quest){
        int q=Quest(quest);if(q<0||!Game.QuestAvailable(q))return st.title;int i=Game.Stage(q);
        if(i<=0||i>=D.quests[q].stages.Length)return st.title;var sg=D.quests[q].stages[i];
        return st.done.flags is {Length:>0} f&&f.Any(x=>sg.all?.Contains(x)==true)?sg.objective:st.title;
    }

    // ---- View: the hint panel, tabs, arrows, prompts ------------------------
    void LessonView(Dictionary<string,object?> v){
        Remind();
        var tut=Lessons.Sets.FirstOrDefault(s=>s.tutorial);
        bool teaching=tut!=null&&!LessonsOff&&!Finished(tut);
        var tabs=new HashSet<string>(Lessons.AllTabs);var orbs=new HashSet<string>(Lessons.AllOrbs);
        object? step=null,arrow=null;string? flash=null;bool quiet=false;
        if(teaching){
            tabs=new(tut!.initialTabs??Array.Empty<string>());orbs=new(tut.initialOrbs??Array.Empty<string>());
            foreach(var st in tut.steps)if(LessonDone.Contains(tut.id+"."+st.id)){foreach(var t in st.reveal?.tabs??Array.Empty<string>())tabs.Add(t);foreach(var o in st.reveal?.orbs??Array.Empty<string>())orbs.Add(o);}
        }
        foreach(var s in Lessons.Sets){
            if(s.tutorial&&!teaching)continue;
            if(!s.tutorial&&LessonsOff)continue;
            if(Current(s) is not {} cur)continue;
            var st=cur.step;
            // Polish 6 (pt5 "Wielding"): a newly revealed tab flashes unless the step's arrow points at
            // another tab (the pack, where the item to use is), so two hints never compete.
            var aim=ArrowFor(st);var aimTab=aim?.GetType().GetProperty("tab")?.GetValue(aim) as string;
            if(s.tutorial){foreach(var t in st.reveal?.tabs??Array.Empty<string>()){if(tabs.Add(t)&&(aimTab==null||aimTab==t))flash??=t;}foreach(var o in st.reveal?.orbs??Array.Empty<string>())orbs.Add(o);}
            quiet=st.quiet!=null&&Holds(st.quiet,s.quest);
            object? count=st.progress==null?null:new{st.progress.label,done=st.progress.flags.Count(Game.Has),of=st.progress.flags.Length};
            string? next=null;
            if(st.optional)for(int i=cur.index+1;i<s.steps.Length;i++){var n=s.steps[i];if(!n.optional&&!LessonDone.Contains(s.id+"."+n.id)&&Holds(n.when,s.quest)){next=n.title;break;}}
            int shown=s.steps.Count(x=>LessonDone.Contains(s.id+"."+x.id));
            // pt3: the number counts the steps done, so it never jumps ahead or back when an
            // optional step is passed by or two open out of order (was 5 then 7, and 17, 19, 18);
            // optional steps passed by undone drop out of the total, so the last step is "N of N".
            int passed=0;for(int i=0;i<cur.index;i++)if(s.steps[i].optional&&!LessonDone.Contains(s.id+"."+s.steps[i].id))passed++;
            int of=s.steps.Length-passed;
            step=new{set=s.id,s.name,st.id,st.title,text=TextOf(st,s.quest),n=Math.Min(shown+1,of),of,done=shown,count,st.optional,next};
            arrow=ArrowFor(st);
            break;
        }
        // WS5: with the lessons off, a step's counter still shows (Carried 2 / 4), with no panel or arrow.
        object? track=null;
        object? goal=null;
        if(tut!=null&&LessonsOff&&!Finished(tut)){
            // Client-only lessons (camera, journal, tabs) are never learned with the lessons off,
            // so they are passed over: the counter and the flag follow the first open step
            // that is about the world.
            // Polish 7 (blind playtest 6: "the skip dialog says the lessons stop, but the chest lesson is
            // still forced"): a step that only teaches a control (the deposit chest's put-in-and-take-out,
            // eating) and the optional food chain are lessons too, so with the lessons off the task line
            // passes over them to the quest's own next step. The chest still works; it is simply not set.
            static bool ClientOnly(Lessons.Cond? d)=>d?.ev is {} e&&(e is "camera" or "zoom" or "minimap" or "journal" or "withdraw" or "deposit" or "eat"||e.StartsWith("tab:"));
            foreach(var st in tut.steps){
                if(LessonDone.Contains(tut.id+"."+st.id)||st.optional||ClientOnly(st.done)||!Holds(st.when,tut.quest)||Holds(st.done,tut.quest))continue;
                // WS5d: a step's `task` line names the next action (Settling the camp: the ring and its option).
                var task=TaskOf(st,tut.quest);var title=TrackTitle(st,tut.quest);
                if(track==null&&goal==null){if(st.progress is {} pg)track=new{quest=tut.quest,title,pg.label,done=pg.flags.Count(Game.Has),of=pg.flags.Length,text=task};else if(task!=null)track=new{quest=tut.quest,title,label=(string?)null,done=0,of=0,text=task};}
                if(goal==null&&ArrowFor(st,true) is {} g)goal=g;
                if(goal!=null)break;
            }
        }
        // WS5d: after the crossing, a map flag at the nearest quest that starts on arrival
        // (Brookhollow from the far bank), until the player starts a quest beyond the Landing.
        if(goal==null&&tut!=null&&Crossed.Count>0)goal=NextStart(tut.quest);
        var cross=CrossAsk!=null&&Lessons.Crossings.FirstOrDefault(c=>c.id==CrossAsk) is {} ca&&ca.outbound.warning is {} w?new{ca.id,w.title,w.text,w.confirm,w.cancel}:null;
        v["lessons"]=new{
            tabs=Lessons.AllTabs.Where(tabs.Contains).ToArray(),orbs=Lessons.AllOrbs.Where(orbs.Contains).ToArray(),flash,
            teaching,step=quiet?null:step,arrow=quiet?null:arrow,quiet,
            skip=teaching&&tut!.skip is {} sk?new{sk.title,sk.text,sk.confirm,sk.cancel,sk.offer}:null,
            fell=teaching&&nowTick<fellUntil&&tut!.death is {} dp?new{dp.title,dp.text}:null,
            cross,ferry=OnFerry,track,goal,
            // Polish 6 (pt5 r2_27..29): a quiet moment (the river reading its mark) holds the player's
            // input while it plays, lessons on or off, as RuneScape holds the player during a scripted
            // moment; walking off used to break it with "You were interrupted. Nothing was used up."
            hold=tut!=null&&Current(tut) is {} hc&&hc.step.quiet!=null&&Holds(hc.step.quiet,tut.quest)};
        v["carry"]=CarryView();
    }
    // WS5: what a carried load is and where it goes, and the loads waiting to be lifted
    // (offered lift actions), so the client can show the load, mark the drop zone and
    // highlight each load. Read from the content's lift and deliver actions; names no quest.
    object? CarryView(){
        var g=Game;var lifts=new List<object>();object? drop=null;string? load=null;
        for(int i=0;i<D.actions.Length;i++){
            var a=D.actions[i];if(a.kind!="lift"&&a.kind!="deliver")continue;
            if(!Offered(i))continue;int ti=Index(a.target);var p=g.CurrentTargetPosition(ti);
            if(a.kind=="lift"&&g.Carry.Length==0)lifts.Add(new{target=a.target,key=a.id,label=a.label,x=MathF.Round(p.X,2),z=MathF.Round(p.Z,2)});
            if(a.kind=="deliver"&&g.Carry.Length>0&&a.requiresCarry==g.Carry){drop=new{target=a.target,key=a.id,label=a.label,name=D.targets[ti].name,x=MathF.Round(p.X,2),z=MathF.Round(p.Z,2)};load=a.label.StartsWith("Set down ")?a.label[9..]:a.label;}
        }
        if(g.Carry.Length==0&&lifts.Count==0)return null;
        return new{id=g.Carry,load,drop,lifts};
    }
    object? NextStart(string tutorialQuest){
        for(int q=0;q<D.quests.Length;q++)if(D.quests[q].id!=tutorialQuest&&Game.Stage(q)>0)return null;
        object? best=null;float bd=float.MaxValue;
        for(int i=0;i<D.actions.Length;i++){
            var a=D.actions[i];if(a.kind!="enter"||a.minStage!=0||a.quest==tutorialQuest||!Offered(i))continue;
            int q=Array.FindIndex(D.quests,k=>k.id==a.quest);if(q<0||!Game.QuestAvailable(q))continue;
            var p=Game.CurrentTargetPosition(Index(a.target));float d=Dist(p.X,p.Z);
            if(d<bd){bd=d;best=new{target=a.target,x=MathF.Round(p.X,2),z=MathF.Round(p.Z,2)};}
        }
        return best;
    }
    object? ArrowFor(Lessons.Step st,bool world=false){
        foreach(var a in st.arrow??Array.Empty<Lessons.Arrow>()){
            if(world&&(a.tab!=null||a.orb!=null))continue;
            if(a.unless!=null&&a.unless.Any(Game.Has))continue;
            if(a.when!=null&&!Holds(a.when,null))continue;
            if(a.tab!=null)return new{tab=a.tab};
            if(a.orb!=null)return new{orb=a.orb};
            if(a.target!=null){int ti=Index(a.target);if(ti<0||!Placed(a.target)||!Game.TargetVisible(ti))continue;var p=Game.CurrentTargetPosition(ti);if(Wander.Roams(ti)){var h=Wander.Home(ti);p=new GameplayPoint(h.x,h.z);}return new{target=a.target,x=MathF.Round(p.X,2),z=MathF.Round(p.Z,2)};}
            if(a.bank!=null&&D.banks?.FirstOrDefault(b=>b.id==a.bank) is {} bk&&BankAvailable(bk)){var p=BankPoint(bk);return new{target="bank:"+bk.id,x=MathF.Round(p.x,2),z=MathF.Round(p.z,2)};}
            if(a.crossing!=null&&Lessons.Crossings.FirstOrDefault(c=>c.id==a.crossing) is {} cr){var p=InCrossingLocation(cr)?cr.Near:cr.Far;return new{target="ferry:"+cr.id,x=MathF.Round(p.x,2),z=MathF.Round(p.z,2)};}
        }
        return null;
    }
    // The crossing as a thing in the world: Maelin's ferry at the steps (or at the far slip).
    IEnumerable<object> FerryEntities(){
        foreach(var c in Lessons.Crossings){
            bool near=InCrossingLocation(c);var at=near?c.Near:c.Far;
            if(Dist(at.x,at.z)>24)continue;
            var opts=new List<object>();
            if(Offer(c) is not null)opts.Add(new{o="Cross",op="cross",key=c.id});
            opts.Add(new{o="Examine",op="examine",key="ferry:"+c.id});
            yield return new{id="ferry:"+c.id,c.name,kind="ferry",x=MathF.Round(at.x,2),z=MathF.Round(at.z,2),opts=opts.ToArray()};
        }
    }
    public string FerryExamine(string key){
        var c=Lessons.Crossings.FirstOrDefault(x=>"ferry:"+x.id==key);if(c==null)return "";
        if(Offer(c) is null)return InCrossingLocation(c)?c.examine??c.name:c.closedText??c.name;
        return c.examine??c.name;
    }
}
