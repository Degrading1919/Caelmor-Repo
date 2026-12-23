using System.Text.Json;

// The shared world description written by layout/build.py. Locations, roads and
// rivers are data: the host never names a location in code.
sealed class Gate { public string Flag="",Notice=""; public float[] Box=new float[4]; }
sealed class Route
{
    public string Id="",Kind="";
    public (float x,float z)[] Line=Array.Empty<(float,float)>();
    public float Half;
    public Gate? Gate;
    // 8 m segment hash: a corridor sample touches only nearby segments.
    readonly Dictionary<long,List<int>> hash=new();
    const float CellSize=8;
    static long Key(int a,int b)=>((long)a<<32)^(uint)b;
    public void Index(){
        for(int i=1;i<Line.Length;i++){
            var (a,b)=Line[i-1];var (c,d)=Line[i];
            for(int x=(int)MathF.Floor((MathF.Min(a,c)-Half)/CellSize);x<=(int)MathF.Floor((MathF.Max(a,c)+Half)/CellSize);x++)
            for(int z=(int)MathF.Floor((MathF.Min(b,d)-Half)/CellSize);z<=(int)MathF.Floor((MathF.Max(b,d)+Half)/CellSize);z++){
                if(!hash.TryGetValue(Key(x,z),out var l))hash[Key(x,z)]=l=new();
                l.Add(i);
            }
        }
    }
    public bool Contains(float x,float z){
        if(!hash.TryGetValue(Key((int)MathF.Floor(x/CellSize),(int)MathF.Floor(z/CellSize)),out var list))return false;
        float h2=Half*Half;
        foreach(int i in list){
            var (a,b)=Line[i-1];var (c,d)=Line[i];float u=c-a,v=d-b,L=u*u+v*v;
            float t=((x-a)*u+(z-b)*v)/MathF.Max(1e-4f,L);
            if(i==1&&t<0||i==Line.Length-1&&t>1)continue;
            t=Math.Clamp(t,0,1);float dx=x-a-u*t,dz=z-b-v*t;
            if(dx*dx+dz*dz<=h2)return true;
        }
        return false;
    }
}
sealed class Location
{
    public string Id="",Name="";
    public float Ox,Oz,C=1,S;
    public float[] Area=new float[4];
    public string[] Quests=Array.Empty<string>(),Present=Array.Empty<string>();
    public string[] Shared=Array.Empty<string>();
    public Dictionary<string,(float x,float z)> Points=new(),Respawn=new(),Gates=new();
    public List<(float x,float z)[]> Waypoints=new();
    public (float x,float z) Anchor,Spawn;
    public bool HasSpawn;
    // Mask navigation (baked bitmap) or area navigation (walk rects minus blocks).
    public byte[]? Mask; public int Cols,Rows; public float X0,Z0,Cell; public float[]? Claim;
    public float[]? Envelope; public List<float[]> Walk=new(),Blocks=new(),Decks=new(); public bool Water;
    public List<(string id,string target,float x,float z,float radius,string[] all)> Recovery=new();
    public (float u,float v) UV(float x,float z){float dx=x-Ox,dz=z-Oz;return (dx*C+dz*S,-dx*S+dz*C);}
    public (float x,float z) World(float u,float v)=>(Ox+u*C-v*S,Oz+u*S+v*C);
    public bool Contains(float x,float z){var (u,v)=UV(x,z);return u>=Area[0]&&v>=Area[1]&&u<=Area[2]&&v<=Area[3];}
    static bool In(List<float[]> rects,float u,float v){foreach(var r in rects)if(MathF.Abs(u-r[0])<=r[2]&&MathF.Abs(v-r[1])<=r[3])return true;return false;}
    // Null when this location does not decide the cell.
    public bool? Sample(float x,float z){
        if(Mask!=null){
            int c=(int)MathF.Round((x-X0)/Cell),r=(int)MathF.Round((z-Z0)/Cell);
            if(c>=0&&c<Cols&&r>=0&&r<Rows){int bit=r*Cols+c;if((Mask[bit>>3]&(1<<(bit&7)))!=0)return true;}
            if(Claim!=null&&x>=Claim[0]&&z>=Claim[1]&&x<=Claim[2]&&z<=Claim[3])return false;
            return null;
        }
        if(Envelope==null)return null;
        var (u,v)=UV(x,z);
        if(u<Envelope[0]||v<Envelope[1]||u>Envelope[2]||v>Envelope[3])return null;
        if(!In(Walk,u,v)||In(Blocks,u,v))return false;
        if(Water&&global::World.InWater(x,z,.35f)&&!In(Decks,u,v))return false;
        return true;
    }
}
sealed class River
{
    public string Id="";
    public (float x,float z)[] Line=Array.Empty<(float,float)>();
    public float[] S=Array.Empty<float>();
    public (float s,float v)[] Half=Array.Empty<(float,float)>();
    readonly Dictionary<long,List<int>> hash=new();
    const float CellSize=16;
    static long Key(int a,int b)=>((long)a<<32)^(uint)b;
    public void Index(){
        S=new float[Line.Length];
        for(int i=1;i<Line.Length;i++)S[i]=S[i-1]+MathF.Sqrt(Sq(Line[i].x-Line[i-1].x)+Sq(Line[i].z-Line[i-1].z));
        for(int i=1;i<Line.Length;i++){
            var (a,b)=Line[i-1];var (c,d)=Line[i];
            for(int x=(int)MathF.Floor(MathF.Min(a,c)/CellSize)-1;x<=(int)MathF.Floor(MathF.Max(a,c)/CellSize)+1;x++)
            for(int z=(int)MathF.Floor(MathF.Min(b,d)/CellSize)-1;z<=(int)MathF.Floor(MathF.Max(b,d)/CellSize)+1;z++){
                if(!hash.TryGetValue(Key(x,z),out var l))hash[Key(x,z)]=l=new();
                l.Add(i);
            }
        }
    }
    static float Sq(float v)=>v*v;
    public float HalfAt(float s){
        if(s<=Half[0].s||Half.Length==1)return Half[0].v;
        for(int i=1;i<Half.Length;i++)if(s<=Half[i].s){float t=(s-Half[i-1].s)/(Half[i].s-Half[i-1].s);t=t*t*(3-2*t);return Half[i-1].v+(Half[i].v-Half[i-1].v)*t;}
        return Half[^1].v;
    }
    // Signed clearance: negative inside the water.
    public float Clearance(float x,float z){
        if(!hash.TryGetValue(Key((int)MathF.Floor(x/CellSize),(int)MathF.Floor(z/CellSize)),out var list))return float.MaxValue;
        float best=float.MaxValue,station=0;
        foreach(int i in list){
            var (a,b)=Line[i-1];var (c,d)=Line[i];float u=c-a,v=d-b,L=u*u+v*v;
            float t=Math.Clamp(((x-a)*u+(z-b)*v)/MathF.Max(1e-4f,L),0,1);
            float dd=Sq(x-a-u*t)+Sq(z-b-v*t);
            if(dd<best){best=dd;station=S[i-1]+t*MathF.Sqrt(L);}
        }
        return MathF.Sqrt(best)-HalfAt(station);
    }
}
static class World
{
    public static readonly List<Location> Locations=new();
    public static readonly List<Route> Routes=new();
    public static readonly List<River> Rivers=new();
    public static readonly string Root=FindRoot();
    static string FindRoot(){var d=new DirectoryInfo(Environment.GetEnvironmentVariable("LOWMARK_ROOT")??AppContext.BaseDirectory);while(d!=null&&!File.Exists(Path.Combine(d.FullName,"layout","build.py")))d=d.Parent;return d?.FullName??throw new DirectoryNotFoundException("Lowmark root");}
    public static string Work=>Path.Combine(Root,".work");
    static (float,float) P(JsonElement e)=>(e[0].GetSingle(),e[1].GetSingle());
    static float[] F(JsonElement e)=>e.EnumerateArray().Select(v=>v.GetSingle()).ToArray();
    static string[] Strings(JsonElement o,string name)=>o.TryGetProperty(name,out var e)?e.EnumerateArray().Select(v=>v.GetString()!).ToArray():Array.Empty<string>();
    static Dictionary<string,(float,float)> Map(JsonElement o,string name){
        var d=new Dictionary<string,(float,float)>();
        if(o.TryGetProperty(name,out var e))foreach(var p in e.EnumerateObject())d[p.Name]=P(p.Value);
        return d;
    }
    public static bool InWater(float x,float z,float margin){foreach(var r in Rivers)if(r.Clearance(x,z)< -margin)return true;return false;}
    static World(){
        using var doc=JsonDocument.Parse(File.ReadAllText(Path.Combine(Work,"world.json")));
        var w=doc.RootElement;
        foreach(var r in w.GetProperty("rivers").EnumerateArray()){
            var river=new River{Id=r.GetProperty("id").GetString()!,Line=r.GetProperty("line").EnumerateArray().Select(P).ToArray(),
                Half=r.GetProperty("half").EnumerateArray().Select(k=>(k[0].GetSingle(),k[1].GetSingle())).ToArray()};
            river.Index();Rivers.Add(river);
        }
        foreach(var r in w.GetProperty("routes").EnumerateArray()){
            var route=new Route{Id=r.GetProperty("id").GetString()!,Kind=r.GetProperty("kind").GetString()!,Line=r.GetProperty("line").EnumerateArray().Select(P).ToArray(),Half=r.GetProperty("half").GetSingle()};
            if(r.TryGetProperty("gate",out var g))route.Gate=new Gate{Flag=g.GetProperty("flag").GetString()!,Notice=g.GetProperty("notice").GetString()!,Box=F(g.GetProperty("box"))};
            route.Index();Routes.Add(route);
        }
        LoadOpen(w);
        foreach(var l in w.GetProperty("locations").EnumerateArray()){
            var f=l.GetProperty("frame");float a=f.GetProperty("angle").GetSingle();
            var loc=new Location{Id=l.GetProperty("id").GetString()!,Name=l.GetProperty("name").GetString()!,Ox=f.GetProperty("origin")[0].GetSingle(),Oz=f.GetProperty("origin")[1].GetSingle(),
                C=MathF.Cos(a),S=MathF.Sin(a),Area=F(l.GetProperty("area")),Quests=Strings(l,"quests"),Present=Strings(l,"present"),Shared=Strings(l,"shared"),
                Points=Map(l,"points"),Respawn=Map(l,"respawn"),Gates=Map(l,"gates"),Anchor=P(l.GetProperty("anchor"))};
            if(l.TryGetProperty("spawn",out var sp)){loc.Spawn=P(sp);loc.HasSpawn=true;}
            foreach(var line in l.GetProperty("waypoints").EnumerateArray())loc.Waypoints.Add(line.EnumerateArray().Select(P).ToArray());
            var nav=l.GetProperty("nav");
            if(nav.GetProperty("kind").GetString()=="mask"){
                loc.Mask=File.ReadAllBytes(Path.Combine(Root,nav.GetProperty("file").GetString()!));
                loc.Cols=nav.GetProperty("cols").GetInt32();loc.Rows=nav.GetProperty("rows").GetInt32();
                loc.X0=nav.GetProperty("x0").GetSingle();loc.Z0=nav.GetProperty("z0").GetSingle();loc.Cell=nav.GetProperty("cell").GetSingle();
                if(nav.TryGetProperty("claim",out var c))loc.Claim=F(c);
            }else{
                loc.Envelope=F(nav.GetProperty("envelope"));
                foreach(var r in nav.GetProperty("walk").EnumerateArray())loc.Walk.Add(F(r));
                foreach(var r in nav.GetProperty("blocks").EnumerateArray())loc.Blocks.Add(F(r));
                if(nav.TryGetProperty("decks",out var d))foreach(var r in d.EnumerateArray())loc.Decks.Add(F(r));
                loc.Water=nav.TryGetProperty("water",out var wt)&&wt.GetBoolean();
            }
            if(l.TryGetProperty("recovery",out var rec))foreach(var r in rec.EnumerateArray()){
                var at=loc.World(r.GetProperty("at")[0].GetSingle(),r.GetProperty("at")[1].GetSingle());
                loc.Recovery.Add((r.GetProperty("id").GetString()!,r.GetProperty("target").GetString()!,at.x,at.z,r.GetProperty("radius").GetSingle(),Strings(r,"all")));
            }
            Locations.Add(loc);
        }
    }
    // ---- WS2 open land ---------------------------------------------------
    // Corridors beside the roads where the ground itself is walkable, except
    // water (with a dry margin), keep-out polygons (the Landing's river reach and
    // near bank, so the ferry stays the only crossing) and steep slopes.
    public static readonly List<Route> OpenCorridors=new();
    public static readonly List<(float x,float z)[]> KeepOut=new();
    public static float OpenWaterMargin=1.2f,OpenMaxSlope=.7f;
    static float[]? heights;static int hRows,hCols,hRow0,hCol0;static float hStep=8,K=MathF.Sqrt(.5f);
    public static int OpenSamples,OpenWater,OpenSteep,OpenKept;
    static float H(int c,int r){c=Math.Clamp(c,0,hCols-1);r=Math.Clamp(r,0,hRows-1);return heights![c+r*hCols];}
    // Regional height gradient magnitude (metres per metre) from world.bin, bilinear.
    public static float Slope(float x,float z){
        if(heights==null)return 0;
        float e=2342+(x+z)*K,n=282+(x-z)*K;
        float c=e/hStep-hCol0,r=n/hStep-hRow0;
        if(c<0||r<0||c>hCols-1||r>hRows-1)return 0;
        int i=(int)c,j=(int)r;float s=c-i,t=r-j;
        float h00=H(i,j),h10=H(i+1,j),h01=H(i,j+1),h11=H(i+1,j+1);
        float de=((h10-h00)*(1-t)+(h11-h01)*t)/hStep,dn=((h01-h00)*(1-s)+(h11-h10)*s)/hStep;
        return MathF.Sqrt(de*de+dn*dn);
    }
    static bool InPoly((float x,float z)[] poly,float x,float z){
        bool inside=false;
        for(int i=0,j=poly.Length-1;i<poly.Length;j=i++){
            var (xi,zi)=poly[i];var (xj,zj)=poly[j];
            if((zi>z)!=(zj>z)&&x<(xj-xi)*(z-zi)/(zj-zi)+xi)inside=!inside;
        }
        return inside;
    }
    // WS2: solid verge tree trunks (radius already includes clearance), 2 m hash.
    const float TrunkCell=2;public static int Trunks;
    static readonly Dictionary<long,List<(float x,float z,float r)>> trunkHash=new();
    public static bool Trunk(float x,float z){
        if(!trunkHash.TryGetValue(((long)(int)MathF.Floor(x/TrunkCell)<<32)^(uint)(int)MathF.Floor(z/TrunkCell),out var l))return false;
        foreach(var (a,b,r) in l)if((x-a)*(x-a)+(z-b)*(z-b)<=r*r)return true;
        return false;
    }
    public static bool Open(float x,float z){
        bool any=false;foreach(var c in OpenCorridors)if(c.Contains(x,z)){any=true;break;}
        if(!any)return false;
        OpenSamples++;
        foreach(var k in KeepOut)if(InPoly(k,x,z)){OpenKept++;return false;}
        foreach(var r in Rivers)if(r.Clearance(x,z)<OpenWaterMargin){OpenWater++;return false;}
        if(Slope(x,z)>OpenMaxSlope){OpenSteep++;return false;}
        return true;
    }
    static void LoadOpen(JsonElement w){
        if(!w.TryGetProperty("open",out var o))return;
        foreach(var c in o.GetProperty("corridors").EnumerateArray()){
            var r=new Route{Id=c.GetProperty("id").GetString()!,Kind="open",Line=c.GetProperty("line").EnumerateArray().Select(P).ToArray(),Half=c.GetProperty("half").GetSingle()};
            r.Index();OpenCorridors.Add(r);
        }
        foreach(var k in o.GetProperty("keepout").EnumerateArray())KeepOut.Add(k.EnumerateArray().Select(P).ToArray());
        if(o.TryGetProperty("trunks",out var tr))foreach(var t in tr.EnumerateArray()){
            float x=t[0].GetSingle(),z=t[1].GetSingle(),r=t[2].GetSingle();
            for(int i=(int)MathF.Floor((x-r)/TrunkCell);i<=(int)MathF.Floor((x+r)/TrunkCell);i++)
            for(int j=(int)MathF.Floor((z-r)/TrunkCell);j<=(int)MathF.Floor((z+r)/TrunkCell);j++){
                long k=((long)i<<32)^(uint)j;if(!trunkHash.TryGetValue(k,out var l))trunkHash[k]=l=new();l.Add((x,z,r));
            }
            Trunks++;
        }
        if(o.TryGetProperty("waterMargin",out var wm))OpenWaterMargin=wm.GetSingle();
        if(o.TryGetProperty("maxSlope",out var ms))OpenMaxSlope=ms.GetSingle();
        var g=w.GetProperty("grid");hRows=g.GetProperty("rows").GetInt32();hCols=g.GetProperty("cols").GetInt32();hRow0=g.GetProperty("row0").GetInt32();hCol0=g.GetProperty("col0").GetInt32();hStep=g.GetProperty("step").GetSingle();
        var bin=Path.Combine(Work,"world.bin");
        if(File.Exists(bin)){var b=File.ReadAllBytes(bin);if(b.Length==hRows*hCols*4){heights=new float[hRows*hCols];Buffer.BlockCopy(b,0,heights,0,b.Length);}}
    }
    public static Location? At(float x,float z){foreach(var l in Locations)if(l.Contains(x,z))return l;return null;}
}
