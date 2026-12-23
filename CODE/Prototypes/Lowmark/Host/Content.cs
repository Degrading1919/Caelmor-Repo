using Caelmor.Runtime.Gameplay;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;

// Production gameplay content, placed by the world description. Targets keep
// their authored ids and rules; only their x,z come from location layouts.
static class Content
{
    public static readonly JsonSerializerOptions Json=new(){IncludeFields=true};
    public static readonly GameplayContent Data;
    public static readonly string Identity,Layout;
    public static readonly Dictionary<string,Location> Owner=new();
    public static readonly (float x,float z) Spawn;
    public static int Index(string id)=>Array.FindIndex(Data.targets,t=>t.id==id);
    public static int Quest(string id)=>Array.FindIndex(Data.quests,q=>q.id==id);
    public static bool Placed(string id)=>Owner.ContainsKey(id);
    static Content(){
        var raw=File.ReadAllText(Path.Combine(World.Root,"../../../04_CONTENT_PRODUCTION/Quests/LowmarkGameplay.json"));
        Identity="lowmark_playable:"+Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(raw)));
        Data=JsonSerializer.Deserialize<GameplayContent>(raw,Json)!;
        Data.Validate();
        foreach(var loc in World.Locations){
            foreach(var (id,p) in loc.Points){
                int i=Index(id);if(i<0)throw new InvalidDataException("Unknown target "+id+" in "+loc.Id);
                (Data.targets[i].x,Data.targets[i].z)=Nav.Nearest(p.x,p.z);Owner[id]=loc;
            }
            foreach(var q in loc.Quests)if(Quest(q)<0)throw new InvalidDataException("Unknown quest "+q);
        }
        foreach(var t in Data.targets)if(!Owner.ContainsKey(t.id))t.x+=5000; // unplaced: outside the world grid
        var regions=Data.respawnRegions.ToList();
        foreach(var loc in World.Locations){
            foreach(var (key,p) in loc.Respawn){
                if(key=="_default"){(Data.tuning.respawnX,Data.tuning.respawnZ)=Nav.Nearest(p.x,p.z);continue;}
                foreach(var r in regions.Where(r=>r.target==key))(r.x,r.z)=Nav.Nearest(p.x,p.z);
            }
            // Prototype proposals for recovery points not yet in production data.
            foreach(var (id,target,x,z,radius,all) in loc.Recovery){
                var at=Nav.Nearest(x,z);
                regions.Add(new RespawnRegion{id=id,target=target,x=at.x,z=at.z,radius=radius,all=all,none=Array.Empty<string>()});
            }
            if(loc.HasSpawn)Spawn=Nav.Nearest(loc.Spawn.x,loc.Spawn.z);
        }
        Data.respawnRegions=regions.ToArray();
        Data.Validate();
        Layout=Convert.ToHexString(SHA256.HashData(JsonSerializer.SerializeToUtf8Bytes(Data,Json)));
    }
}
