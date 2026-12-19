using System;
using System.IO;
using System.Net;
using System.Net.WebSockets;
using System.Collections.Generic;
using System.Collections.Concurrent;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using System.Globalization;
using System.Diagnostics;
using System.Text;
using System.Text.Json;
using Caelmor.Runtime.WorldSimulation;
using Caelmor.Runtime.Tick;
using Caelmor.Runtime.InterestManagement;
using Caelmor.Runtime.Onboarding;
using Cell = (int X,int Z);

// Local-only experiment. A bounded half-metre grid covers the tollpost work area.
public sealed class Site {
    public const int Min=-20, Max=24;
    public readonly HashSet<Cell> Solid = new();
    public Func<Cell,Cell,Queue<Cell>> Route;
    public static Cell Grid(double x,double z) => ((int)Math.Round(x*2),(int)Math.Round(z*2));
    public bool Valid(Cell c) => c.X>=Min && c.X<=Max && c.Z>=Min && c.Z<=Max && !Solid.Contains(c);
    public Site(string csv){
        foreach(string line in File.ReadLines(csv)){
            var b=line.Split(',').Select(s=>double.Parse(s,CultureInfo.InvariantCulture)).ToArray();
            for(int x=Min;x<=Max;x++) for(int z=Min;z<=Max;z++)
                if(x*.5>=b[0]-.34 && x*.5<=b[2]+.34 && z*.5>=b[1]-.34 && z*.5<=b[3]+.34)
                    Solid.Add((x,z));
        }
        // Deck sides are drops. Reserve the ramp as the walking connection.
        for(int z=-4;z<=4;z++){Solid.Add((-6,z));Solid.Add((6,z));}
        Route=Search;
    }
    static readonly Cell[] Dirs={(0,1),(1,0),(0,-1),(-1,0)};
    Queue<Cell> Search(Cell a,Cell b){
        Queue<Cell> path=new();
        if(!Valid(a)||!Valid(b))return path;
        var frontier=new PriorityQueue<Cell,int>();
        var back=new Dictionary<Cell,Cell>();
        var cost=new Dictionary<Cell,int>{{a,0}};
        frontier.Enqueue(a,0);
        while(frontier.TryDequeue(out var c,out _)){
            if(c==b){
                var stack=new Stack<Cell>();
                while(c!=a){stack.Push(c);c=back[c];}
                return new Queue<Cell>(stack);
            }
            foreach(var d in Dirs){
                Cell n=(c.X+d.X,c.Z+d.Z);
                int alt=cost[c]+1;
                if(!Valid(n)||(cost.TryGetValue(n,out int old)&&old<=alt))continue;
                back[n]=c;cost[n]=alt;
                frontier.Enqueue(n,alt+Math.Abs(n.X-b.X)+Math.Abs(n.Z-b.Z));
            }
        }
        return path;
    }
}
public sealed class Study : ISimulationEntityIndex, ITickPhaseHook, IDisposable {
    public readonly WorldSimulationCore Core;
    readonly Site map;
    readonly HttpListener listener=new();
    readonly ConcurrentQueue<(int,WebSocket?,string)> inbox=new();
    sealed class Person {
        public Cell Position=(-3,16);
        public Queue<Cell> Path=new();
        public WebSocket? Peer;
        public Task Write=Task.CompletedTask;
        public string Note="Find the clerk";
    }
    readonly SortedDictionary<int,Person> users=new();
    readonly ZoneSpatialIndex space=new(8);
    readonly ZoneId zone=new(1);
    readonly List<EntityHandle> nearby=new();
    public int Payload,Peak,Paths,Queries;
    int serial;
    public Study(Site site,int bots=0){
        map=site;Core=new WorldSimulationCore(this);Core.RegisterPhaseHook(this,1);
        for(int i=1;i<=bots;i++)users[i]=new Person{Position=(i%30-15,10+i%12)};
    }
    public void Listen(int port){
        listener.Prefixes.Add($"http://127.0.0.1:{port}/landing/");
        listener.Start();
        _=Task.Run(async ()=>{
            while(listener.IsListening){
                var ctx=await listener.GetContextAsync();
                if(!ctx.Request.IsWebSocketRequest||ctx.Request.Headers["Origin"]!="http://127.0.0.1:8950"||serial>=32){
                    ctx.Response.StatusCode=403;ctx.Response.Close();continue;
                }
                _=Receive(ctx,++serial);
            }
        });
    }
    async Task Receive(HttpListenerContext ctx,int id){
        try{
            using var ws=(await ctx.AcceptWebSocketAsync(null)).WebSocket;
            inbox.Enqueue((id,ws,"join"));var buf=new byte[128];
            while(ws.State==WebSocketState.Open){
                var r=await ws.ReceiveAsync(new ArraySegment<byte>(buf),CancellationToken.None);
                if(!r.EndOfMessage||r.MessageType!=WebSocketMessageType.Text||inbox.Count>256)break;
                inbox.Enqueue((id,null,Encoding.UTF8.GetString(buf,0,r.Count)));
            }
        }catch(WebSocketException){}finally{inbox.Enqueue((id,null,"leave"));}
    }
    public EntityHandle[] SnapshotEntitiesDeterministic()=>users.Keys.Select(k=>new EntityHandle(k)).ToArray();
    public void OnPreTick(SimulationTickContext ctx,IReadOnlyList<EntityHandle> eligible){
        while(inbox.TryDequeue(out var item)){
            var (i,s,msg)=item;
            if(s!=null){users[i]=new Person{Peer=s};continue;}
            if(!users.TryGetValue(i,out var u))continue;
            if(msg=="leave"){users.Remove(i);space.Remove(new EntityHandle(i));continue;}
            if(msg=="inspect"){
                u.Note=Math.Pow(u.Position.X-7.6,2)+Math.Pow(u.Position.Z-8,2)<=16?"Clerk: two dry sacks recorded":"Move closer to the clerk";
                continue;
            }
            string[] v=msg.Split(' ');
            if(v.Length!=2||!double.TryParse(v[0],NumberStyles.Float,CultureInfo.InvariantCulture,out var x)||
               !double.TryParse(v[1],NumberStyles.Float,CultureInfo.InvariantCulture,out var z)||
               !double.IsFinite(x)||!double.IsFinite(z)||Math.Abs(x)>12||Math.Abs(z)>12){u.Note="Outside trial";continue;}
            var goal=Site.Grid(x,z);
            u.Path=map.Route(u.Position,goal);Paths++;
            u.Note=u.Path.Count>0?"Walking":u.Position==goal?"Arrived":"Blocked";
        }
        foreach(var pair in users){
            var u=pair.Value;
            if(u.Peer==null&&(Core.CurrentTickIndex+pair.Key)%20==0){
                u.Path=map.Route(u.Position,u.Position.Z>8?(-3,0):(9,16));Paths++;
            }
            if(u.Path.TryDequeue(out Cell n)){
                if(!map.Valid(n)||Math.Abs(u.Position.X-n.X)+Math.Abs(u.Position.Z-n.Z)!=1)throw new Exception("route regression");
                u.Position=n;if(u.Path.Count==0)u.Note="Arrived";
            }
            space.Upsert(new EntityHandle(pair.Key),zone,new ZonePosition(u.Position.X,u.Position.Z));
        }
    }
    public void OnPostTick(SimulationTickContext ctx,IReadOnlyList<EntityHandle> eligible){
        Peak=Math.Max(Peak,users.Count);
        foreach(var pair in users){
            Person u=pair.Value;
            nearby.Clear();space.Query(new ZoneInterestQuery(zone,new ZonePosition(u.Position.X,u.Position.Z),14),nearby);Queries++;
            if(u.Peer?.State!=WebSocketState.Open||!u.Write.IsCompleted)continue;
            var players=users.Select(p=>new double[]{p.Key,p.Value.Position.X*.5,p.Value.Position.Z*.5});
            var bytes=JsonSerializer.SerializeToUtf8Bytes(new {tick=Core.CurrentTickIndex,id=pair.Key,players,note=u.Note});
            Payload+=bytes.Length;
            u.Write=u.Peer.SendAsync(new ArraySegment<byte>(bytes),WebSocketMessageType.Text,true,CancellationToken.None);
        }
    }
    public static string Navigation(Site map){
        double[] samples=new double[1000];int nodes=0;
        for(int i=-100;i<samples.Length;i++){
            long t=Stopwatch.GetTimestamp();
            var path=map.Route((9,16),(-3,0));
            var ms=Stopwatch.GetElapsedTime(t).TotalMilliseconds;
            if(i>=0){samples[i]=ms;nodes+=path.Count;}
            if(!path.Contains((-3,0))||path.Any(c=>!map.Valid(c)))throw new Exception("invalid control");
        }
        Array.Sort(samples);
        return $"route_steps={nodes/1000.0} median_us={samples[500]*1000:F2} p95_us={samples[950]*1000:F2}";
    }
    public static string Measure(Site map,int bots,int count){
        using var study=new Study(map,bots);
        for(int i=0;i<20;i++)study.Core.ExecuteSingleTick();
        var proc=Process.GetCurrentProcess();var cpu=proc.TotalProcessorTime;
        var before=GC.GetTotalAllocatedBytes();int gc=GC.CollectionCount(0);
        var data=new double[count];
        for(int i=0;i<count;i++){
            long then=Stopwatch.GetTimestamp();study.Core.ExecuteSingleTick();
            data[i]=Stopwatch.GetElapsedTime(then).TotalMilliseconds;
        }
        Array.Sort(data);proc.Refresh();
        return $"bots={bots} n={count} median={data[count/2]:F4} p95={data[count*95/100]:F4} max={data[^1]:F4} over={data.Count(x=>x>100)} cpu_ms={(proc.TotalProcessorTime-cpu).TotalMilliseconds:F2} rss={proc.WorkingSet64} bytes={GC.GetTotalAllocatedBytes()-before} gen0={GC.CollectionCount(0)-gc} paths_with_warm={study.Paths} queries_with_warm={study.Queries}";
    }
    public void Dispose(){listener.Close();Core.Dispose();}
}
