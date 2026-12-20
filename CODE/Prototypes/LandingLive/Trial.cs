using System.Collections.Concurrent;
using System.Diagnostics;
using System.Net.WebSockets;
using System.Text.Json;
using System.Threading.Channels;
using System.Security.Cryptography;
using Caelmor.Runtime.InterestManagement;
using Caelmor.Runtime.Tick;
using static Landing;

record Input(int n,string op,string key,float x,float z);
sealed class Link(Guid id)
{
    public readonly Guid Id=id;
    public Resident P;
    public readonly Channel<Input> Inbox=Channel.CreateBounded<Input>(12);
    public readonly Channel<byte[]> Outbox=Channel.CreateBounded<byte[]>(new BoundedChannelOptions(5){FullMode=BoundedChannelFullMode.Wait});
    public volatile bool Closed;
    public int Ack,Denied;
    public string Prior;
    public void Receive(Authority host,Input c){
        if(c.n<=Ack||c.op==null){Denied++;return;}
        Ack=c.n;
        bool Send(int type,int a=0,int b=0)=>host.Submit(P,type,a,b);
        bool Move(float x,float z)=>float.IsFinite(x)&&float.IsFinite(z)&&Math.Abs(x)<=100&&Math.Abs(z)<=100&&Send(1,(int)Math.Round(x*1000),(int)Math.Round(z*1000));
        int i;
        bool accepted=c.op switch{
            "move"=>Move(c.x,c.z),
            "visit"=>Map.ContainsKey(c.key??"")&&P.Game.TargetVisible(i=Index(c.key))&&Move(Data.targets[i].x,Data.targets[i].z),
            "act" or "use"=>(i=Array.FindIndex(Data.actions,a=>a.id==c.key))>=0&&Data.actions[i].kind!="enter"&&P.Offered(i)&&Send(c.op=="act"?2:7,i),
            "attack"=>(i=Array.FindIndex(Data.enemies,e=>e.id==c.key))>=0&&P.CanFight(i)&&Send(3,i),
            "eat"=>(i=Array.FindIndex(Data.items,m=>m.id==c.key&&m.heal>0))>=0&&Send(5,i),
            "cancel"=>Send(4),
            "save"=>Send(6),
            _=>false
        };
        if(!accepted)Denied++;
    }
    public byte[] Frame(Authority host,ZoneSpatialIndex index){
        var p=P;
        var found=new List<EntityHandle>();
        index.Query(new ZoneInterestQuery(Authority.Zone,Trial.Cell(p),25),found);
        var peers=found.Where(e=>!e.Equals(p.Key)).Select(e=>host.World[e])
            .Where(other=>p.Dist(other.X,other.Z)<=24).Select(other=>new{key=other.Key.Value,x=other.X,z=other.Z});
        var view=JsonSerializer.Serialize(new{journal=p.State(),near=p.Nearby()});
        bool update=view!=Prior||host.Tick%30==0;
        Prior=view;
        var game=p.Game;
        return JsonSerializer.SerializeToUtf8Bytes(new{tick=host.Tick,ack=Ack,denied=Denied,me=p.Key.Value,x=p.X,z=p.Z,moving=p.Moving,
            wait=game.ChannelRemaining,rise=game.Presentation(0).remaining,peers,view=update?view:null});
    }
}
static partial class Trial
{
    static readonly ConcurrentQueue<Link> waiting=new();
    static readonly List<Link> all=new();
    static readonly ZoneSpatialIndex grid=new(12);
    static readonly string root=".work/"+(Environment.GetEnvironmentVariable("TRIAL_RUN")=="test"?"test":"local");
    static long inbound,outbound;
    static readonly List<double> ms=new();
    static int deadlines;
    static Authority world;
    static readonly JsonSerializerOptions wire=new(){UnmappedMemberHandling=System.Text.Json.Serialization.JsonUnmappedMemberHandling.Disallow};
    public static ZonePosition Cell(Resident p)=>new((int)Math.Floor(p.X),(int)Math.Floor(p.Z));
    static void Close(Link l){
        try{ l.P.Save(world.Tick); }catch(Exception ex){Console.Error.WriteLine("Disconnect save failed "+ex.Message);}
        grid.Remove(l.P.Key);world.Leave(l.P);l.Outbox.Writer.TryComplete();all.Remove(l);
    }
    static void Frame(bool bench=false){
        foreach(var l in all.ToArray()){
            if(l.Closed){Close(l);continue;}
            if(l.Inbox.Reader.TryRead(out var c))l.Receive(world,c);
        }
        while(waiting.TryDequeue(out var link)){
            if(link.Closed||all.Any(l=>l.Id==link.Id)){link.Outbox.Writer.TryComplete();continue;}
            try{link.P=world.Join(link.Id,root);all.Add(link);}
            catch(Exception ex){Console.Error.WriteLine("Join failed "+ex);link.Outbox.Writer.TryComplete();}
        }
        world.Step();
        foreach(var l in all){
            grid.Upsert(l.P.Key,Authority.Zone,Cell(l.P));
            if(!bench&&(l.P.SaveRequested||world.Tick%300==0)){
                try{l.P.Save(world.Tick);}
                catch(Exception ex){l.P.SaveRequested=false;l.P.Notice="Save failed";Console.Error.WriteLine(ex.Message);}
            }
        }
        foreach(var l in all){
            var bytes=l.Frame(world,grid);
            if(bench)outbound+=bytes.Length;
            else if(!l.Outbox.Writer.TryWrite(bytes))l.Closed=true;
        }
    }
    static object Metrics(){
        var t=ms.Order().ToArray();
        double at(double p)=>t.Length==0?0:t[(int)((t.Length-1)*p)];
        using var proc=Process.GetCurrentProcess();
        return new{tick=world.Tick,clients=all.Count,samples=t.Length,p50=at(.5),p95=at(.95),p99=at(.99),max=at(1),deadlines,
            workingSet=proc.WorkingSet64,cpu=proc.TotalProcessorTime.TotalSeconds,heap=GC.GetTotalMemory(false),
            gen0=GC.CollectionCount(0),gen2=GC.CollectionCount(2),inbound,outbound};
    }
    static void Run(CancellationToken stop){
        world=new();
        var timer=Stopwatch.StartNew();
        double due=0;
        while(!stop.IsCancellationRequested){
            var start=timer.Elapsed.TotalMilliseconds;
            Frame();
            ms.Add(timer.Elapsed.TotalMilliseconds-start);
            if(ms.Count>36000)ms.RemoveRange(0,6000);
            if(world.Tick%50==0)Console.WriteLine(JsonSerializer.Serialize(Metrics()));
            due+=100;
            var left=due-timer.Elapsed.TotalMilliseconds;
            if(left<=0){deadlines++;if(left< -500)due=timer.Elapsed.TotalMilliseconds;}
            else stop.WaitHandle.WaitOne((int)Math.Ceiling(left));
        }
        foreach(var l in all.ToArray())Close(l);
    }
    static async Task Socket(HttpContext ctx,Guid id){
        using var ws=await ctx.WebSockets.AcceptWebSocketAsync();
        using var cancel=CancellationTokenSource.CreateLinkedTokenSource(ctx.RequestAborted);
        var l=new Link(id);waiting.Enqueue(l);
        async Task Read(){
            byte[] buf=new byte[512];
            while(true){
                var r=await ws.ReceiveAsync(new ArraySegment<byte>(buf),cancel.Token);
                if(r.MessageType!=WebSocketMessageType.Text||!r.EndOfMessage)break;
                Interlocked.Add(ref inbound,r.Count);
                var c=JsonSerializer.Deserialize<Input>(buf.AsSpan(0,r.Count),wire);
                if(c==null||!l.Inbox.Writer.TryWrite(c))break;
            }
        }
        async Task Write(){
            await foreach(var frame in l.Outbox.Reader.ReadAllAsync(cancel.Token)){
                await ws.SendAsync(new ArraySegment<byte>(frame),WebSocketMessageType.Text,true,cancel.Token);
                Interlocked.Add(ref outbound,frame.Length);
            }
        }
        var read=Read();var write=Write();
        await Task.WhenAny(read,write);
        l.Closed=true;cancel.Cancel();
        try{await Task.WhenAll(read,write);}
        catch(Exception e)when(e is WebSocketException or OperationCanceledException or JsonException){}
    }
    public static void Main(string[] args){
        Console.WriteLine(Identity+" "+Layout);
        if(args.Length>0){Proof(args);return;}
        Directory.CreateDirectory(root);
        string secretFile=root+"/secret";
        if(!File.Exists(secretFile))File.WriteAllBytes(secretFile,RandomNumberGenerator.GetBytes(32));
        var secret=File.ReadAllBytes(secretFile);
        string Sign(Guid id)=>Convert.ToHexString(HMACSHA256.HashData(secret,id.ToByteArray()));
        string url="http://127.0.0.1:"+(root.EndsWith("test")?"4197":"4196");
        var builder=WebApplication.CreateBuilder();
        builder.Logging.ClearProviders();
        var app=builder.Build();
        app.Urls.Add(url);app.UseWebSockets();
        var assets=Directory.GetFiles("../Whisperflow","*.js").ToDictionary(f=>"/"+Path.GetFileName(f));
        assets["/cells.js"]="cells.js";assets["/world.js"]=".work/world.js";assets["/client.js"]="client.js";
        assets["/bend.bin"]="../Whisperflow/bend.bin";assets["/"]="../Whisperflow/index.html";
        foreach(var f in Directory.EnumerateFiles("node_modules/three","*.js",SearchOption.AllDirectories))
            assets["/"+f.Replace('\\','/')]=f;
        app.Run(async ctx=>{
            if("http://"+ctx.Request.Host!=url){ctx.Response.StatusCode=403;return;}
            var path=ctx.Request.Path.Value;
            var token=(ctx.Request.Cookies["landing"]??"").Split('.');
            Guid id=default;
            bool known=token.Length==2&&Guid.TryParseExact(token[0],"N",out id)&&Sign(id)==token[1];
            if(path=="/live"){
                if(!known||ctx.Request.Headers.Origin!=url||!ctx.WebSockets.IsWebSocketRequest){ctx.Response.StatusCode=403;return;}
                await Socket(ctx,id);return;
            }
            if(!assets.TryGetValue(path,out var f)){ctx.Response.StatusCode=404;return;}
            if(path=="/"&&!known){
                id=Guid.NewGuid();
                ctx.Response.Cookies.Append("landing",id.ToString("N")+"."+Sign(id),new CookieOptions{HttpOnly=true,SameSite=SameSiteMode.Strict,MaxAge=TimeSpan.FromDays(30)});
            }
            ctx.Response.ContentType=path=="/"?"text/html; charset=utf-8":path=="/bend.bin"?"application/octet-stream":"text/javascript; charset=utf-8";
            await ctx.Response.SendFileAsync(Path.GetFullPath(f));
        });
        Console.WriteLine(url);
        var owner=new Thread(()=>Run(app.Lifetime.ApplicationStopping));
        owner.Start();
        try{app.Run();}finally{app.Lifetime.StopApplication();owner.Join();}
    }
}
