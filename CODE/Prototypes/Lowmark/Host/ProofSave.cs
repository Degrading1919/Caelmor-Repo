using System.Text.Json;
using System.Text.Json.Nodes;
using static Content;

// Save v2 proofs (D13), driven across separate host processes by
// tools/saveproof.py, because each process loads one content file:
//   savev2 write <id>          play part of The True Line, set profile, slots, run and
//                              retaliate, save, and record the expected state
//   savev2 tov1 <id>           rewrite that save in the v1 format (hash identity,
//                              no stage ids, the four pre-foundation skills only)
//   savev2 read <id>           restore and compare with the record (PASS/FAIL)
//   savev2 refuse <id>         the restore must be refused and the file left untouched
//   savev2 legacy <dir>        restore every save in <dir> read-only; tally results
static partial class Host
{
    const string SaveScript="hear_order hear_river settle notch earth drag post_found @footing !silt1 !silt2 !silt3 !leech clear hatchet stem";
    static string Expect(Guid id)=>Path.Combine(root,id.ToString("N")+".expect.json");
    static string SaveFile(Guid id)=>Path.Combine(root,id.ToString("N")+".save");
    static JsonObject Record(Resident p){
        var g=p.Game;
        return new JsonObject{
            ["stages"]=JsonSerializer.SerializeToNode(SaveV2.StageIds(Data,g)),
            ["items"]=JsonSerializer.SerializeToNode(Data.items.Where(i=>g.Quantity(i.id)>0).ToDictionary(i=>i.id,i=>g.Quantity(i.id))),
            ["xp"]=JsonSerializer.SerializeToNode(Data.skills.Select((k,i)=>(k.id,x:g.Xp(i))).Where(v=>v.x>0).ToDictionary(v=>v.id,v=>v.x)),
            ["flags"]=JsonSerializer.SerializeToNode(g.Capture().flags),
            ["name"]=p.Profile?.name??"",
            ["slots"]=JsonSerializer.SerializeToNode(p.Extra2Slots()),
            ["run"]=p.Run,["retaliate"]=p.Retaliate,["energy"]=MathF.Round(p.Energy,2),
            ["health"]=g.Health};
    }
    static void SaveProof(string[] a){
        string mode=a[1];
        void Report(bool ok,string what){Console.WriteLine((ok?"PASS ":"FAIL ")+what);if(!ok)Environment.Exit(1);}
        if(mode=="legacy"){
            string dir=a[2];int ok=0,refused=0;var reasons=new Dictionary<string,int>();
            foreach(var f in Directory.GetFiles(dir,"*.save")){
                var id=Guid.ParseExact(Path.GetFileNameWithoutExtension(f),"N");
                int before=SaveV2.Refused;
                var l=new Link(id){Saved=Saves.Load(id,dir).Result};waiting.Enqueue(l);
                int t=0;while(l.P==null&&SaveV2.Refused==before&&t++<20)Frame(true);
                if(l.P!=null){ok++;Close(l,false);}
                else{refused++;var r=lastRefusal.Split(':').Last().Trim();reasons[r]=reasons.GetValueOrDefault(r)+1;}
            }
            Console.WriteLine($"legacy {dir}: restored {ok}, refused {refused} {JsonSerializer.Serialize(reasons)}");
            return;
        }
        var gid=Guid.ParseExact(a[2],"N");
        switch(mode){
            case "write":{
                if(File.Exists(SaveFile(gid)))throw new InvalidOperationException("subject exists");
                var l=Connect(gid);var p=l.P;
                l.Receive(world,new(++seq+l.Ack,"profile","Tester",0,0,(int[])Presentation.DefaultLook.Clone()));Frame(true);
                Drive(l,SaveScript,false);
                l.Receive(world,new(++seq+l.Ack,"slot","",0,1));Frame(true);
                l.Receive(world,new(++seq+l.Ack,"run","",0,0));Frame(true);
                l.Receive(world,new(++seq+l.Ack,"retaliate","",0,0));Frame(true);
                var rec=Record(p);
                Close(l);Saves.Flush();
                File.WriteAllText(Expect(gid),rec.ToJsonString());
                var saved=JsonNode.Parse(File.ReadAllText(SaveFile(gid)))!;
                Report((int?)saved["v"]==2&&(string?)saved["content"]==SaveV2.ContentKey(Data)&&saved["stageIds"]!=null,$"written as v2: {rec.ToJsonString()}");
                return;}
            case "tov1":{
                var n=JsonNode.Parse(File.ReadAllText(SaveFile(gid)))!.AsObject();
                n.Remove("v");n.Remove("content");n.Remove("stageIds");
                var st=n["state"]!.AsObject();
                st["contentId"]="lowmark_playable:4E421480AE9BF208C3E89BA5BA20F0FF2552A9DAFF1952635255FA7251394ED8";
                var xp=new JsonArray(st["xp"]!.AsArray().Where(x=>(string?)x!["id"] is "woodcutting" or "hunting" or "cooking" or "melee").Select(x=>x!.DeepClone()).ToArray());
                st["xp"]=xp;
                File.WriteAllText(SaveFile(gid),n.ToJsonString());
                // A v1 save only ever held those four skills: expect the same (Vitality and Defence start at 0).
                var exp=JsonNode.Parse(File.ReadAllText(Expect(gid)))!.AsObject();var ex=exp["xp"]!.AsObject();
                foreach(var k in ex.Select(kv=>kv.Key).ToList())if(k is not ("woodcutting" or "hunting" or "cooking" or "melee"))ex.Remove(k);
                File.WriteAllText(Expect(gid),exp.ToJsonString());
                Report(true,"rewritten as a v1 save (hash identity, 4 skills, no stage ids)");
                return;}
            case "read":{
                var exp=JsonNode.Parse(File.ReadAllText(Expect(gid)))!.AsObject();
                int rel=Resident.Relocated;
                var l=Connect(gid);var p=l.P;
                Report(p!=null,$"restored under content {SaveV2.ContentKey(Data)} ({Data.items.Length} items, {Data.actions.Length} actions){(p==null?": "+lastRefusal:"")}");
                var got=Record(p!);
                foreach(var k in new[]{"stages","items","flags","name","slots","run","retaliate","health"})
                    Report(JsonNode.DeepEquals(exp[k],got[k]),$"{k} kept: {got[k]?.ToJsonString()}");
                // XP: every recorded skill is still there with the same XP.
                var gx=got["xp"]!.AsObject();
                Report(exp["xp"]!.AsObject().All(kv=>gx[kv.Key]!=null&&(int)gx[kv.Key]! == (int)kv.Value!),$"xp kept: {gx.ToJsonString()}");
                Report(MathF.Abs((float)exp["energy"]!-(float)got["energy"]!)<.5f,$"energy kept: {got["energy"]}");
                Report(Resident.Relocated==rel,"no relocation (layout unaffected by text edits)");
                // Keeps playing: the next True Line step still works after the restore.
                Drive(l,"notch_cut",false);
                Report(p!.Game.Stage(0)>=6,$"play continues after restore (True Line stage {p.Game.Stage(0)})");
                Close(l,false);Saves.Flush();
                return;}
            case "refuse":{
                var before=File.ReadAllBytes(SaveFile(gid));
                var l=Connect(gid);
                Report(l.P==null&&SaveV2.Refused==1,$"refused cleanly: {lastRefusal}");
                Saves.Flush();
                Report(File.ReadAllBytes(SaveFile(gid)).AsSpan().SequenceEqual(before),"save file left untouched");
                return;}
        }
        throw new ArgumentException("savev2 "+mode);
    }
}
static class ResidentProofExtensions
{
    public static string?[] Extra2Slots(this Resident p){var v=new Dictionary<string,object?>();p.Extra(v);return ((IEnumerable<object?>)v["bag"]!).Select(o=>o==null?null:(string?)o.GetType().GetProperty("id")!.GetValue(o)).ToArray();}
}
