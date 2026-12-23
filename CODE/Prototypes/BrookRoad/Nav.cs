// Collision and paths belong to the world thread. All addresses are on a common
// 20 cm grid in the Landing's axes. Sector boundaries do not quantize positions.
static class Nav
{
    // Packed grid addresses only. No allocation proportional to world extent.
    const int Stride=32768,Origin=Stride/2,Side=64;
    static readonly byte[] landing=File.ReadAllBytes("../LandingLive/walkable.bin");
    static readonly Dictionary<int,ulong[]> tiles=new();
    static readonly HashSet<int> wanted=new();
    static readonly List<int> stale=new();
    public static int Resident=>tiles.Count;
    public static int Loads {get;private set;}
    public static int Drops {get;private set;}
    static int Cell(float x,float z){
        if(!float.IsFinite(x)||!float.IsFinite(z)||MathF.Abs(x)>3000||MathF.Abs(z)>3000)return -1;
        return ((int)MathF.Round(z*5)+Origin)*Stride+(int)MathF.Round(x*5)+Origin;
    }
    static (float x,float z) Point(int i)=>((i%Stride-Origin)*.2f,(i/Stride-Origin)*.2f);
    static int Tile(int i)=>i&~((Side-1)*(Stride+1));

    // Claim the entire town envelope before considering the cart route. No road
    // stroke may override a building footprint, blocked shore or rack.
    static bool Inside(float u,float v)=>u>=-90&&u<=90&&v>=-65&&v<=85;
    // Walkable half-width of the cart road outside the two settlements.
    const float Corridor=4.2f;
    // Interior of Maelin's ferry lane. Residents decide who may use it.
    public static bool Ferry(float x,float z)=>MathF.Abs(x-Plan.Route[0].x)<.6f&&z>Plan.Route[0].z+.5f&&z<Plan.Route[1].z-.4f;
    static float Segment(float x,float z,int i,out float station){
        var (a,b)=Plan.Route[i-1];
        var (c,d)=Plan.Route[i];
        float u=c-a,v=d-b,t=Math.Clamp(((x-a)*u+(z-b)*v)/MathF.Max(.0001f,u*u+v*v),0,1);
        station=i-1+t;
        float dx=x-a-u*t,dz=z-b-v*t;
        return dx*dx+dz*dz;
    }
    static bool Sample(int col,int row){
        if(col>=-260&&col<=260&&row>=-295&&row<=40){
            int bit=(row+295)*521+col+260;
            if((landing[bit>>3]&(1<<(bit&7)))!=0)return true;
        }
        if(row<30)return false;
        float x=.2f*col,z=.2f*row;
        var (u,v)=Plan.UV(x,z);
        if(Inside(u,v))return Plan.InTown(u,v);
        if(z<Plan.Route[1].z)return MathF.Abs(x-4)<=.36f;
        for(int i=2;i<Plan.Route.Length;i++)if(Segment(x,z,i,out _)<=Corridor*Corridor)return true;
        return false;
    }
    // Each 12.8 m tile has 512 bytes of occupancy and 512 bytes marking
    // resolved samples. Resolve lazily so a long click doesn't rasterize every
    // cell in every tile between the two places. Distant route queries may
    // borrow additional tiles until the next committed residency sweep.
    static ulong[] Load(int id){
        if(tiles.TryGetValue(id,out var rows))return rows;
        rows=new ulong[Side*2];
        tiles.Add(id,rows);
        Loads++;
        return rows;
    }
    public static void Stream(IEnumerable<(float x,float z)> positions){
        wanted.Clear();
        foreach(var (x,z) in positions){
            int current=Cell(x,z),centre=Tile(current);
            for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
                int tile=centre+Side*(i+j*Stride);
                if(wanted.Add(tile))Load(tile);
            }
            // Preload a full tick of motion plus a footprint margin.
            for(int j=-5;j<=5;j++)for(int i=-5;i<=5;i++)Free(current+j*Stride+i);
        }
        stale.Clear();
        foreach(int key in tiles.Keys)if(!wanted.Contains(key))stale.Add(key);
        foreach(int key in stale)tiles.Remove(key);
        Drops+=stale.Count;
    }
    static bool Free(int i){
        if(i<0)return false;
        var rows=Load(Tile(i));
        int row=i/Stride%Side;
        ulong bit=1UL<<(i%Side);
        if((rows[row+Side]&bit)==0){
            if(Sample(i%Stride-Origin,i/Stride-Origin))rows[row]|=bit;
            rows[row+Side]|=bit;
        }
        return (rows[row]&bit)!=0;
    }
    public static bool Legal(float x,float z)=>Free(Cell(x,z));
    public static (float x,float z) Nearest(float x,float z){
        int centre=Cell(x,z),best=-1;
        float distance=float.MaxValue;
        if(centre<0)throw new InvalidDataException("Target outside grid");
        // Placement only. A player's click is never snapped through a wall.
        for(int r=0;r<=80;r++){
            for(int j=-r;j<=r;j++)for(int i=-r;i<=r;i+=Math.Abs(j)==r?1:2*r){
                int k=centre+j*Stride+i;
                if(!Free(k))continue;
                var (a,b)=Point(k);
                var d=(a-x)*(a-x)+(b-z)*(b-z);
                if(d<distance||d==distance&&k<best){distance=d;best=k;}
            }
            if(distance<(r+.5f)*(r+.5f)*.04f)return Point(best);
        }
        throw new InvalidDataException($"No walkable sample near {x}, {z}");
    }
    static bool Corner(int a,int b)=>a/Stride==b/Stride||a%Stride==b%Stride||
        Free(a/Stride*Stride+b%Stride)&&Free(b/Stride*Stride+a%Stride);
    public static bool Sight(float x,float z,float a,float b){
        int last=Cell(x,z);
        if(!Free(last)||!Legal(a,b))return false;
        int n=1+(int)(MathF.Max(MathF.Abs(a-x),MathF.Abs(b-z))*25);
        for(int i=1;i<=n;i++){
            int next=Cell(x+(a-x)*i/n,z+(b-z)*i/n);
            if(!Free(next)||!Corner(last,next))return false;
            last=next;
        }
        return true;
    }

    // First route along the mapped bends in either direction, then solve the
    // local legs through the same collision mask used for movement and sight.
    static float Station(float x,float z){
        var (u,v)=Plan.UV(x,z);
        if(Inside(u,v))return Plan.Route.Length;
        if(z<=6)return -1;
        float best=float.MaxValue,index=0;
        for(int i=1;i<Plan.Route.Length;i++){
            float d=Segment(x,z,i,out float at);
            if(d<best){best=d;index=at;}
        }
        return index;
    }
    public static Queue<(float x,float z)> Path(float x,float z,float a,float b){
        var result=new Queue<(float x,float z)>();
        if(!Legal(x,z)||!Legal(a,b))return result;
        var from=Station(x,z);
        var to=Station(a,b);
        int step=to>from?1:-1;
        for(int i=step>0?0:Plan.Route.Length-1;i>=0&&i<Plan.Route.Length;i+=step){
            if((i-from)*step<=0||(to-i)*step<=0)continue;
            var (px,pz)=Plan.Route[i];
            var (u,v)=Plan.UV(px,pz);
            // Keep the town gateway as a guide for distant trips. Avoid
            // walking past local destinations already beside that street.
            if(Inside(u,v)){
                var town=Plan.UV(step>0?a:x,step>0?b:z);
                if(town.u<=u+1&&Math.Abs(town.v-v)<15||!Legal(px,pz))continue;
            }
            if(!Leg(x,z,px,pz,result)){result.Clear();return result;}
            (x,z)=(px,pz);
        }
        if(!Leg(x,z,a,b,result))result.Clear();
        return result;
    }
    static readonly int[] edges={1,-1,Stride,-Stride,Stride+1,Stride-1,-Stride+1,-Stride-1};
    static readonly Dictionary<int,(int g,int parent)> explored=new();
    static readonly PriorityQueue<int,int> open=new();
    static readonly Stack<int> line=new();
    static int Estimate(int a,int b){
        int x=Math.Abs(a%Stride-b%Stride),z=Math.Abs(a/Stride-b/Stride);
        return 10*Math.Max(x,z)+4*Math.Min(x,z);
    }
    static bool Leg(float x,float z,float a,float b,Queue<(float x,float z)> result){
        if(Sight(x,z,a,b)){result.Enqueue((a,b));return true;}
        int start=Cell(x,z),goal=Cell(a,b);
        if(!Free(goal))return false;
        // Modest heuristic weight avoids exploring entire terraces for a local
        // detour. The resulting path is legal but need not be shortest.
        int Score(int i,int g)=>g+Estimate(i,goal)*5/4;
        explored.Clear();open.Clear();
        explored[start]=(0,start);open.Enqueue(start,Score(start,0));
        while(open.TryDequeue(out int i,out int priority)){
            int g=explored[i].g;
            if(priority!=Score(i,g))continue;
            if(i==goal){
                line.Clear();
                for(int k=i;k!=start;k=explored[k].parent)line.Push(k);
                result.Enqueue(Point(start));
                var (u,v)=Point(start);
                while(line.Count>0){
                    var next=Point(line.Pop());
                    while(line.TryPeek(out int k)){
                        var p=Point(k);
                        if(!Sight(u,v,p.x,p.z))break;
                        next=p;line.Pop();
                    }
                    result.Enqueue(next);(u,v)=next;
                }
                if(u!=a||v!=b)result.Enqueue((a,b));
                return true;
            }
            foreach(int d in edges){
                int k=i+d,ng=g+Estimate(i,k);
                if(explored.TryGetValue(k,out var old)&&ng>=old.g)continue;
                if(!Free(k)||!Corner(i,k))continue;
                explored[k]=(ng,i);
                open.Enqueue(k,Score(k,ng));
            }
        }
        return false;
    }
}
