// Collision and paths belong to the world thread. Every address is on one 20 cm
// grid in world metres. Occupancy is resolved lazily in 12.8 m tiles that stream
// around connected players; the world description decides each sample.
static class Nav
{
    const int Stride=32768,Origin=Stride/2,Side=64;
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

    static bool Sample(float x,float z){
        foreach(var l in World.Locations){var s=l.Sample(x,z);if(s.HasValue&&(s.Value||l.Mask!=null))return s.Value;}
        foreach(var l in World.Locations)if(l.Mask==null){var s=l.Sample(x,z);if(s.HasValue)return s.Value;}
        // WS2: solid tree trunks outside locations (layout keeps them clear of roads and quest points).
        if(World.Trunk(x,z))return false;
        foreach(var r in World.Routes)if(r.Contains(x,z))return true;
        // WS2: open land beside the roads (fields and woods), minus water, steep
        // ground and keep-out areas. Locations and routes above still decide first.
        return World.Open(x,z);
    }
    static ulong[] Load(int id){
        if(tiles.TryGetValue(id,out var rows))return rows;
        rows=new ulong[Side*2];tiles.Add(id,rows);Loads++;
        return rows;
    }
    public static void Stream(IEnumerable<(float x,float z)> positions){
        wanted.Clear();
        foreach(var (x,z) in positions){
            int current=Cell(x,z);if(current<0)continue;int centre=Tile(current);
            for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){int tile=centre+Side*(i+j*Stride);if(wanted.Add(tile))Load(tile);}
        }
        stale.Clear();
        foreach(int key in tiles.Keys)if(!wanted.Contains(key)&&!pinned.Contains(key))stale.Add(key);
        foreach(int key in stale)tiles.Remove(key);
        Drops+=stale.Count;
    }
    static readonly HashSet<int> pinned=new();
    static bool Free(int i){
        if(i<0)return false;
        var rows=Load(Tile(i));
        int row=i/Stride%Side;ulong bit=1UL<<(i%Side);
        if((rows[row+Side]&bit)==0){
            var (x,z)=Point(i);
            if(Sample(x,z))rows[row]|=bit;
            rows[row+Side]|=bit;
        }
        return (rows[row]&bit)!=0;
    }
    public static bool Legal(float x,float z)=>Free(Cell(x,z));
    public static (float x,float z) Nearest(float x,float z){
        int centre=Cell(x,z),best=-1;float distance=float.MaxValue;
        if(centre<0)throw new InvalidDataException("Target outside grid");
        for(int r=0;r<=80;r++){
            for(int j=-r;j<=r;j++)for(int i=-r;i<=r;i+=Math.Abs(j)==r?1:2*r){
                int k=centre+j*Stride+i;if(!Free(k))continue;
                var (a,b)=Point(k);var d=(a-x)*(a-x)+(b-z)*(b-z);
                if(d<distance||d==distance&&k<best){distance=d;best=k;}
            }
            if(distance<(r+.5f)*(r+.5f)*.04f)return Point(best);
        }
        throw new InvalidDataException($"No walkable sample near {x}, {z}");
    }
    // WS2: the walkable point nearest a click, within about 16 m; null if none.
    public static (float x,float z)? Snap(float x,float z){
        if(Legal(x,z))return (x,z);
        try{return Nearest(x,z);}catch(InvalidDataException){return null;}
    }
    // WS2: a short local route for enemies (no road graph), node and time bounded.
    public static Queue<(float x,float z)> Local(float x,float z,float a,float b,int budget=2500,double ms=4){
        var q=new Queue<(float x,float z)>();
        if(!Legal(x,z)||!Legal(a,b))return q;
        deadline=System.Diagnostics.Stopwatch.GetTimestamp()+(long)(ms*System.Diagnostics.Stopwatch.Frequency/1000);
        try{if(!Leg(x,z,a,b,q,budget))q.Clear();}finally{deadline=long.MaxValue;}
        return q;
    }
    static bool Corner(int a,int b)=>a/Stride==b/Stride||a%Stride==b%Stride||Free(a/Stride*Stride+b%Stride)&&Free(b/Stride*Stride+a%Stride);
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

    // ---- Route graph ------------------------------------------------------
    // Roads and location waypoint lines become one graph. Long trips leave the
    // start on a short local leg, follow the graph, and finish on a local leg.
    static readonly List<(float x,float z)> nodes=new();
    static readonly List<List<(int to,float cost)>> links=new();
    static bool graphReady;
    static void Graph(){
        graphReady=true;
        void Line(IEnumerable<(float x,float z)> raw,float step){
            var pts=Resample(raw.ToArray(),step);int prev=-1;
            foreach(var p in pts){
                (float x,float z) q;
                try{q=Legal(p.x,p.z)?p:Nearest(p.x,p.z);}catch{prev=-1;continue;}
                if(MathF.Abs(q.x-p.x)+MathF.Abs(q.z-p.z)>3){prev=-1;continue;}
                int id=nodes.Count;nodes.Add(q);links.Add(new());
                if(prev>=0)Bridge(prev,id);
                prev=id;
            }
        }
        foreach(var r in World.Routes)Line(r.Line,4);
        foreach(var l in World.Locations)foreach(var w in l.Waypoints)Line(w,4);
        // Junctions: nodes of different lines that see each other within 4 m.
        for(int i=0;i<nodes.Count;i++)for(int j=i+1;j<nodes.Count;j++){
            float d=Dist(nodes[i],nodes[j]);
            if(d<4&&!links[i].Any(l=>l.to==j)&&Sight(nodes[i].x,nodes[i].z,nodes[j].x,nodes[j].z))Join(i,j);
        }
        pinned.Clear();
    }
    // Consecutive nodes without sight are joined by a stored local A* leg.
    static readonly Dictionary<(int,int),List<(float x,float z)>> legs=new();
    static void Bridge(int a,int b){
        if(Sight(nodes[a].x,nodes[a].z,nodes[b].x,nodes[b].z)){Join(a,b);return;}
        var q=new Queue<(float x,float z)>();
        if(!Leg(nodes[a].x,nodes[a].z,nodes[b].x,nodes[b].z,q,20000))return;
        var pts=q.ToList();float L=0;var c=nodes[a];foreach(var p in pts){L+=Dist(c,p);c=p;}
        legs[(a,b)]=pts;var back=pts.Take(pts.Count-1).Reverse().Append(nodes[a]).ToList();legs[(b,a)]=back;
        links[a].Add((b,L));links[b].Add((a,L));
    }
    static void Join(int a,int b){float d=Dist(nodes[a],nodes[b]);links[a].Add((b,d));links[b].Add((a,d));}
    static float Dist((float x,float z) a,(float x,float z) b)=>MathF.Sqrt((a.x-b.x)*(a.x-b.x)+(a.z-b.z)*(a.z-b.z));
    static (float x,float z)[] Resample((float x,float z)[] line,float step){
        var o=new List<(float,float)>{line[0]};float carry=0;
        for(int i=1;i<line.Length;i++){
            var a=line[i-1];var b=line[i];float L=Dist(a,b),s=step-carry;
            while(s<=L){o.Add((a.x+(b.x-a.x)*s/L,a.z+(b.z-a.z)*s/L));s+=step;}
            carry=L-(s-step);
        }
        if(Dist(o[^1],line[^1])>.5f)o.Add(line[^1]);
        return o.ToArray();
    }
    public static string Diagnose(){
        if(!graphReady)Graph();
        var comp=new int[nodes.Count];Array.Fill(comp,-1);int c=0;var sizes=new List<string>();
        for(int i=0;i<nodes.Count;i++){if(comp[i]>=0)continue;var st=new Stack<int>();st.Push(i);comp[i]=c;int n=0;
            while(st.Count>0){int k=st.Pop();n++;foreach(var (to,_) in links[k])if(comp[to]<0){comp[to]=c;st.Push(to);}}
            sizes.Add($"#{c}:{n} first {nodes[i].x:F0},{nodes[i].z:F0}");c++;}
        return string.Join(" | ",sizes);
    }
    public static int GraphNodes{get{if(!graphReady)Graph();return nodes.Count;}}
    // Start side: a leg from (x,z) to a graph node. Goal side (exit): a leg from a
    // graph node to (x,z). Sight is not symmetric on the grid, so each side is
    // planned in the direction it will be walked.
    static int Entry(float x,float z,Queue<(float x,float z)> leg,bool exit){
        var order=Enumerable.Range(0,nodes.Count).Select(i=>(i,d:Dist(nodes[i],(x,z)))).Where(t=>t.d<90).OrderBy(t=>t.d).Take(10).ToArray();
        foreach(var (i,_) in order){
            var n=nodes[i];
            if(exit?Sight(n.x,n.z,x,z):Sight(x,z,n.x,n.z)){leg.Enqueue(exit?(x,z):n);return i;}
        }
        foreach(var (i,_) in order.Take(3)){
            var n=nodes[i];var q=new Queue<(float x,float z)>();
            if(exit?Leg(n.x,n.z,x,z,q,10000):Leg(x,z,n.x,n.z,q,10000)){foreach(var p in q)leg.Enqueue(p);return i;}
        }
        return -1;
    }    public static string LastBranch="",WorstPath="";
    public static int Paths;public static double PathMs,WorstPathMs;
    // WS2: every search started by Path stops at a wall-clock budget, so a failed
    // search (unreachable goal) can never stall the tick. Graph building is exempt.
    public const double SearchMs=15;
    static long deadline=long.MaxValue;
    public static int TimedOut;public static bool LastTimedOut;
    static bool Late()=>System.Diagnostics.Stopwatch.GetTimestamp()>deadline;
    public static Queue<(float x,float z)> Path(float x,float z,float a,float b,double budgetMs=SearchMs){
        long t0=System.Diagnostics.Stopwatch.GetTimestamp();
        if(!graphReady)Graph();
        LastTimedOut=false;
        deadline=t0+(long)(budgetMs*System.Diagnostics.Stopwatch.Frequency/1000);
        Queue<(float x,float z)> r;
        try{r=PathRaw(x,z,a,b);}finally{deadline=long.MaxValue;}
        double ms=System.Diagnostics.Stopwatch.GetElapsedTime(t0).TotalMilliseconds;Paths++;PathMs+=ms;if(ms>WorstPathMs){WorstPathMs=ms;WorstPath=$"{LastBranch} {x:F0},{z:F0}->{a:F0},{b:F0} n={r.Count}";}
        float u=x,v=z;int k=0;
        foreach(var p in r){if(!Sight(u,v,p.x,p.z))Console.Error.WriteLine($"BAD segment {k} via {LastBranch}: {u:F2},{v:F2} -> {p.x:F2},{p.z:F2} (of {r.Count}) from {x:F1},{z:F1} to {a:F1},{b:F1}");(u,v)=p;k++;}
        return r;
    }
    static Queue<(float x,float z)> PathRaw(float x,float z,float a,float b){
        var result=new Queue<(float x,float z)>();
        if(!Legal(x,z)||!Legal(a,b))return result;
        if(Sight(x,z,a,b)){result.Enqueue((a,b));return result;}
        float direct=Dist((x,z),(a,b));
        LastBranch="leg";
        if(direct<70&&Leg(x,z,a,b,result,direct<30?12000:30000))return result;
        LastBranch="graph";
        result.Clear();
        if(!graphReady)Graph();
        int from=Entry(x,z,result,false);
        if(from<0){result.Clear();return result;}
        var tail=new Queue<(float x,float z)>();
        int to=Entry(a,b,tail,true);
        if(to<0){result.Clear();return result;}
        // Dijkstra over the route graph.
        var dist=new Dictionary<int,float>{[from]=0};var parent=new Dictionary<int,int>();var open=new PriorityQueue<int,float>();open.Enqueue(from,0);
        while(open.TryDequeue(out int i,out float d)){
            if(d>dist[i])continue;if(i==to)break;
            foreach(var (k,c) in links[i]){float nd=d+c;if(!dist.TryGetValue(k,out var old)||nd<old){dist[k]=nd;parent[k]=i;open.Enqueue(k,nd);}}
        }
        if(!dist.ContainsKey(to)){result.Clear();return result;}
        var chain=new Stack<int>();for(int k=to;k!=from;k=parent[k])chain.Push(k);
        var list=chain.ToList();
        // Greedy sight skipping keeps the walk on the road without zig-zags.
        var cur=nodes[from];int idx=0,at=from;
        while(idx<list.Count){
            int far=idx;
            for(int j=Math.Min(list.Count-1,idx+10);j>idx;j--)if(Sight(cur.x,cur.z,nodes[list[j]].x,nodes[list[j]].z)){far=j;break;}
            if(far==idx&&legs.TryGetValue((at,list[idx]),out var leg)&&!Sight(cur.x,cur.z,nodes[list[idx]].x,nodes[list[idx]].z)){foreach(var p in leg)result.Enqueue(p);}
            else result.Enqueue(nodes[list[far]]);
            at=list[far];cur=nodes[at];idx=far+1;
        }
        foreach(var p in tail)result.Enqueue(p);
        return result;
    }
    static readonly int[] edges={1,-1,Stride,-Stride,Stride+1,Stride-1,-Stride+1,-Stride-1};
    static readonly Dictionary<int,(int g,int parent)> explored=new();
    static readonly PriorityQueue<int,int> open=new();
    static readonly Stack<int> line=new();
    static int Estimate(int a,int b){int x=Math.Abs(a%Stride-b%Stride),z=Math.Abs(a/Stride-b/Stride);return 10*Math.Max(x,z)+4*Math.Min(x,z);}
    static bool Leg(float x,float z,float a,float b,Queue<(float x,float z)> result,int budget){
        if(Sight(x,z,a,b)){result.Enqueue((a,b));return true;}
        int start=Cell(x,z),goal=Cell(a,b);
        if(!Free(goal)||!Free(start))return false;
        int Score(int i,int g)=>g+Estimate(i,goal)*5/4;
        explored.Clear();open.Clear();
        explored[start]=(0,start);open.Enqueue(start,Score(start,0));
        while(open.TryDequeue(out int i,out int priority)){
            int g=explored[i].g;
            if(priority!=Score(i,g))continue;
            if(explored.Count>budget)return false;
            if((explored.Count&127)==0&&Late()){TimedOut++;LastTimedOut=true;return false;}
            if(i==goal){
                line.Clear();
                for(int k=i;k!=start;k=explored[k].parent)line.Push(k);
                line.Push(start);
                var cells=new List<(float x,float z)>();while(line.Count>0)cells.Add(Point(line.Pop()));
                cells[^1]=(a,b);
                float u=x,v=z;int at=-1;
                while(at<cells.Count-1){
                    int j=at+1;
                    while(j+1<cells.Count&&Sight(u,v,cells[j+1].x,cells[j+1].z))j++;
                    if(j==at+1&&!Sight(u,v,cells[j].x,cells[j].z))return false;
                    result.Enqueue(cells[j]);(u,v)=cells[j];at=j;
                }
                return true;
            }
            foreach(int d in edges){
                int k=i+d,ng=g+Estimate(i,k);
                if(explored.TryGetValue(k,out var old)&&ng>=old.g)continue;
                if(!Free(k)||!Corner(i,k))continue;
                explored[k]=(ng,i);open.Enqueue(k,Score(k,ng));
            }
        }
        return false;
    }
}
