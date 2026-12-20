// 20 cm cells, expanded blockers, one connected component. Owner thread only.
static class Nav
{
    const int W=521,H=336;
    static readonly byte[] mask=File.ReadAllBytes("walkable.bin");
    static readonly int[] cost=new int[W*H],parent=new int[W*H];
    static readonly int[] edges={1,-1,W,-W,W+1,W-1,-W+1,-W-1};
    static int Cell(float x,float z){
        if(!float.IsFinite(x)||!float.IsFinite(z)||x< -52||x>52||z< -59||z>8)return -1;
        return (int)MathF.Round((x+52)*5)+W*(int)MathF.Round((z+59)*5);
    }
    static (float x,float z) Point(int i)=>((i%W-260)*.2f,(i/W-295)*.2f);
    static bool Free(int i)=>i>=0&&i<W*H&&(mask[i>>3]&(1<<(i&7)))!=0;
    public static bool Legal(float x,float z)=>Free(Cell(x,z));
    public static (float x,float z) Nearest(float x,float z)
    {
        var best=-1;float distance=float.MaxValue;
        for(int i=0;i<W*H;i++)if(Free(i)){
            var (a,b)=Point(i);var d=(a-x)*(a-x)+(b-z)*(b-z);
            if(d<distance){distance=d;best=i;}
        }
        if(best<0)throw new InvalidDataException();
        return Point(best);
    }
    public static bool Sight(float x,float z,float a,float b)
    {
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
    static bool Corner(int a,int b)=>a/W==b/W||a%W==b%W||Free(a/W*W+b%W)&&Free(b/W*W+a%W);
    static int Estimate(int a,int b){
        int x=Math.Abs(a%W-b%W),z=Math.Abs(a/W-b/W);
        return 10*Math.Max(x,z)+4*Math.Min(x,z);
    }
    public static Queue<(float x,float z)> Path(float x,float z,float a,float b)
    {
        var result=new Queue<(float,float)>();
        int start=Cell(x,z),goal=Cell(a,b);
        if(!Free(start)||!Free(goal))return result;
        if(Sight(x,z,a,b)){result.Enqueue((a,b));return result;}
        Array.Fill(cost,int.MaxValue);
        cost[start]=0;
        var open=new PriorityQueue<int,int>();
        open.Enqueue(start,Estimate(start,goal));
        while(open.TryDequeue(out int i,out int priority)){
            if(priority!=cost[i]+Estimate(i,goal))continue;
            if(i==goal){
                var line=new Stack<int>();
                for(int k=i;k!=start;k=parent[k])line.Push(k);
                result.Enqueue(Point(start));
                var (u,v)=Point(start);
                while(line.Count>0){
                    var to=Point(line.Pop());
                    while(line.TryPeek(out int k)){
                        var p=Point(k);
                        if(!Sight(u,v,p.x,p.z))break;
                        to=p;line.Pop();
                    }
                    result.Enqueue(to);(u,v)=to;
                }
                return result;
            }
            foreach(int d in edges){
                int k=i+d;
                if(!Free(k)||Math.Abs(i%W-k%W)>1||!Corner(i,k))continue;
                int g=cost[i]+Estimate(i,k);
                if(g>=cost[k])continue;
                cost[k]=g;parent[k]=i;open.Enqueue(k,g+Estimate(k,goal));
            }
        }
        return result;
    }
}
