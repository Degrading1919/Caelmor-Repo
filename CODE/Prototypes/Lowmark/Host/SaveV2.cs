using Caelmor.Runtime.Gameplay;
using System.Text.Json;
using System.Text.Json.Nodes;

// Save format version 2 (Director ruling D13, 23 Dec 2026).
//
// v1 bound a checkpoint to a SHA-256 of the raw LowmarkGameplay.json, so any edit
// (one dialogue line) invalidated every save. v2 binds it to the content id and
// schema version (Content.Identity, "lowmark_playable@1") and re-keys saved
// progress by stable ids on load:
//   - skills, quests, enemies, actions, hazards, flocks, presentations, counters
//     are matched by id; new entries start fresh, entries for removed transient
//     state (cooldowns, enemy health) are dropped, values are clamped to the
//     current limits;
//   - quest progress is stored as the current stage *id* and mapped back to an
//     index, so inserting or reordering later stages is safe;
//   - unknown flags are dropped (nothing can read them).
// Truly incompatible content is refused with a reason and the file is left
// untouched: a different content id or schema version, a held item or a skill
// with XP that no longer exists, a quest in progress that was removed, or a
// current stage id that is gone. GameplaySession.ValidateSave then re-checks the
// result (quest history against flags, exclusive choices) exactly as before.
//
// Before any migration the host copies every pre-v2 save in its save directory
// to .work/save-backups/<UTC stamp>/<run>/ (Backup, called from Host.Main).
sealed class SaveIncompatible(string reason):Exception("save refused: "+reason){}
static class SaveV2
{
    public const int Format=2;
    public const string Complete="#complete";
    public static string ContentKey(GameplayContent c)=>c.id+"@"+c.version;
    public static int Migrated,Refused;

    // Stage ids for the checkpoint: quest id -> id of the current stage, or "#complete".
    public static Dictionary<string,string> StageIds(GameplayContent d,GameplaySession g){
        var m=new Dictionary<string,string>(StringComparer.Ordinal);
        for(int i=0;i<d.quests.Length;i++){int s=g.Stage(i);m[d.quests[i].id]=s>=d.quests[i].stages.Length?Complete:d.quests[i].stages[s].id;}
        return m;
    }

    public static Resident.Checkpoint Migrate(Resident.Checkpoint s,GameplayContent d,string identity){
        if(s.state==null)throw new SaveIncompatible("no gameplay state");
        bool v2=s.v==Format;
        if(s.v is int fv&&fv>Format)throw new SaveIncompatible($"save format {fv} is newer than this host ({Format})");
        if(v2){
            if(s.content!=ContentKey(d))throw new SaveIncompatible($"content {s.content} does not match {ContentKey(d)}");
        }else{
            // v1: "<content id>:<hash of the file it was written against>". The hash
            // cannot be checked against older content, so the ids decide.
            var cid=s.state.contentId??"";
            if(!cid.StartsWith(d.id+":",StringComparison.Ordinal))throw new SaveIncompatible($"v1 content {cid.Split(':')[0]} is not {d.id}");
        }
        var state=Normalize(s.state,v2?s.stageIds:null,d,identity);
        if(!v2)Migrated++;
        return s with{state=state,v=Format,content=ContentKey(d),stageIds=null};
    }

    static GameplaySave Normalize(GameplaySave s,Dictionary<string,string>? stageIds,GameplayContent d,string identity){
        if(s.flags==null||s.items==null||s.xp==null||s.quests==null)throw new SaveIncompatible("missing progress arrays");
        T? By<T>(T[]? arr,Func<T,string> key,string id)where T:class=>arr?.FirstOrDefault(x=>x!=null&&key(x)==id);
        // Items are the player's property: never dropped.
        var items=new HashSet<string>(d.items.Select(i=>i.id));
        foreach(var it in s.items)if(it!=null&&it.count>0&&!items.Contains(it.id))throw new SaveIncompatible("held item "+it.id+" no longer exists");
        // Flags no content reads are dropped.
        var known=new HashSet<string>(d.actions.SelectMany(a=>a.flags).Concat(d.actions.Select(a=>a.once).Where(x=>!string.IsNullOrEmpty(x))).Concat(d.enemies.Select(e=>e.killFlag)).Concat(d.hazards.Select(h=>h.once)));
        var flags=s.flags.Where(known.Contains).Distinct().OrderBy(f=>f,StringComparer.Ordinal).ToArray();
        var fl=new HashSet<string>(flags);
        // Skills: XP is progress; a removed skill with XP refuses.
        foreach(var x in s.xp)if(x!=null&&x.count>0&&!d.skills.Any(k=>k.id==x.id))throw new SaveIncompatible("skill "+x.id+" with XP no longer exists");
        var xp=d.skills.Select(k=>new ItemAmount(k.id,Math.Clamp(By(s.xp,v=>v.id,k.id)?.count??0,0,5000000))).ToArray();
        // Quests: by id; stage by stage id in v2, by index (bounded) in v1.
        foreach(var q in s.quests)if(q!=null&&q.stage>0&&!d.quests.Any(c=>c.id==q.id))throw new SaveIncompatible("quest "+q.id+" in progress no longer exists");
        var quests=d.quests.Select(c=>{
            int stage=By(s.quests,q=>q.id,c.id)?.stage??0;
            if(stageIds!=null&&stageIds.TryGetValue(c.id,out var sid)){
                if(sid==Complete)stage=c.stages.Length;
                else{stage=Array.FindIndex(c.stages,st=>st.id==sid);if(stage<0)throw new SaveIncompatible($"stage {sid} of {c.id} no longer exists");}
            }
            if(stage<0||stage>c.stages.Length)throw new SaveIncompatible($"stage {stage} of {c.id} is out of range");
            return new QuestProgress{id=c.id,stage=stage};
        }).ToArray();
        // Transient world state: matched by id, clamped; new entries start fresh.
        var enemies=d.enemies.Select(c=>{
            var e=By(s.enemies,v=>v.id,c.id);
            if(e==null)return new EnemyProgress{id=c.id,health=c.health};
            int hp=Math.Clamp(e.health,0,c.health);
            if(hp==0&&!fl.Contains(c.killFlag))hp=c.health;
            return new EnemyProgress{id=c.id,health=hp,windup=Math.Clamp(e.windup,0,c.windup),cooldown=Math.Clamp(e.cooldown,0,c.cooldown),respawn=Math.Clamp(e.respawn,0,c.respawn),loot=e.loot&&hp==0,
                aimX=float.IsFinite(e.aimX)?e.aimX:0,aimZ=float.IsFinite(e.aimZ)?e.aimZ:0};
        }).ToArray();
        var actions=d.actions.Select(c=>new ActionProgress{id=c.id,cooldown=Math.Clamp(By(s.actions,v=>v.id,c.id)?.cooldown??0,0,c.cooldown)}).ToArray();
        var hazards=d.hazards.Select(c=>new HazardProgress{id=c.id,remaining=fl.Contains(c.once)?0:Math.Clamp(By(s.hazards,v=>v.id,c.id)?.remaining??0,0,c.windup)}).ToArray();
        var flocks=d.flocks.Select(c=>{
            var f=By(s.flocks,v=>v.id,c.id);
            if(f==null)return new FlockProgress{id=c.id};
            int w=Math.Clamp(f.warning,0,c.warningTicks);
            return new FlockProgress{id=c.id,positionIndex=f.positionIndex==1?1:0,warning=w,prepared=f.prepared&&w==0,recoveryPending=f.recoveryPending&&w==0};
        }).ToArray();
        var presentations=d.presentationEvents.Select(c=>{
            var p=By(s.presentations,v=>v.id,c.id);bool seen=fl.Contains(c.triggerFlag);
            return new PresentationProgress{id=c.id,seen=seen,remaining=seen?Math.Clamp(p?.remaining??0,0,c.ticks):0};
        }).ToArray();
        var counterIds=d.actions.SelectMany(a=>a.counterEffects).Select(c=>c.id).Concat(d.quests.SelectMany(q=>q.stages).SelectMany(st=>st.counterRequirements).Select(c=>c.id)).Distinct(StringComparer.Ordinal).OrderBy(c=>c,StringComparer.Ordinal);
        var counters=counterIds.Select(id=>new ItemAmount(id,Math.Max(0,By(s.counters,v=>v.id,id)?.count??0))).ToArray();
        return new GameplaySave{version=1,contentId=identity,tick=Math.Max(0,s.tick),health=Math.Clamp(s.health,1,MaxHealth(d,xp)),
            flags=flags,items=s.items.Where(i=>i!=null&&i.count>0).Select(i=>new ItemAmount(i.id,i.count)).ToArray(),xp=xp,quests=quests,
            enemies=enemies,actions=actions,hazards=hazards,flocks=flocks,presentations=presentations,counters=counters};
    }

    // Max health under the foundation model (Vitality-scaled) or the legacy fixed value.
    static int MaxHealth(GameplayContent d,ItemAmount[] xp){
        int v=Array.FindIndex(d.skills,k=>k.combatRole=="vitality");
        if(d.combat==null||v<0)return d.tuning.health;
        return CombatStatResolver.MaxHealth(d.combat,d.skills[v].thresholds.Count(t=>t<=xp[v].count));
    }
    // ---- Backup before migration -------------------------------------------
    // Copies every pre-v2 *.save (and its .previous) in dir to
    // <work>/save-backups/<UTC stamp>/<dir name>/. A marker in dir records what was
    // copied, so an unchanged set is not copied again on the next start.
    public static string? Backup(string dir,string work){
        if(!Directory.Exists(dir))return null;
        var old=new List<string>();
        foreach(var f in Directory.GetFiles(dir,"*.save")){
            int fmt=0;
            try{fmt=JsonNode.Parse(File.ReadAllText(f))?["v"]?.GetValue<int>()??1;}catch(Exception){fmt=0;}   // unreadable: back it up too
            if(fmt<Format)old.Add(f);
        }
        if(old.Count==0)return null;
        var marker=Path.Combine(dir,".save-v1-backup.json");
        var listing=old.OrderBy(f=>f,StringComparer.Ordinal).Select(f=>Path.GetFileName(f)+"|"+new FileInfo(f).Length+"|"+File.GetLastWriteTimeUtc(f).Ticks).ToArray();
        if(File.Exists(marker)){
            try{var m=JsonSerializer.Deserialize<string[]>(JsonNode.Parse(File.ReadAllText(marker))!["files"]!.ToJsonString());if(m!=null&&listing.All(m.Contains))return null;}catch(Exception){}
        }
        var dest=Path.Combine(work,"save-backups",DateTime.UtcNow.ToString("yyyyMMdd-HHmmss"),Path.GetFileName(Path.GetFullPath(dir).TrimEnd(Path.DirectorySeparatorChar)));
        Directory.CreateDirectory(dest);
        foreach(var f in old){
            File.Copy(f,Path.Combine(dest,Path.GetFileName(f)),true);
            if(File.Exists(f+".previous"))File.Copy(f+".previous",Path.Combine(dest,Path.GetFileName(f)+".previous"),true);
        }
        // Verify the copy before anything may migrate.
        foreach(var f in old)if(!File.ReadAllBytes(f).AsSpan().SequenceEqual(File.ReadAllBytes(Path.Combine(dest,Path.GetFileName(f)))))throw new IOException("save backup verification failed for "+f);
        File.WriteAllText(marker,JsonSerializer.Serialize(new{backup=dest,files=listing}));
        Console.WriteLine($"Backed up {old.Count} pre-v2 saves from {dir} to {dest}");
        return dest;
    }
}
