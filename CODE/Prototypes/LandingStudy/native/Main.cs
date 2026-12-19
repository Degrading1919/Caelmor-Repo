using Godot;
using System.Text.Json;
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using Cell = (int X,int Z);
public partial class Main : Node3D {
    AStarGrid2D grid=new();
    Study? study;
    int limit,missed;
    double worst;
    Stopwatch clock=new();
    string Dir=>ProjectSettings.GlobalizePath("res://../.work/");
    public override void _Ready(){
        var args=OS.GetCmdlineUserArgs();
        var map=new Site(Dir+"barriers.csv");
        int span=Site.Max-Site.Min+1;
        grid.Region=new Rect2I(Site.Min,Site.Min,span,span);
        grid.DiagonalMode=AStarGrid2D.DiagonalModeEnum.Never;
        grid.DefaultEstimateHeuristic=AStarGrid2D.Heuristic.Manhattan;
        grid.Update();
        foreach(var p in map.Solid)grid.SetPointSolid(new Vector2I(p.X,p.Z));
        map.Route=(a,b)=>{
            if(!map.Valid(a)||!map.Valid(b))return new Queue<Cell>();
            var path=grid.GetIdPath(new Vector2I(a.X,a.Z),new Vector2I(b.X,b.Z));
            return new Queue<Cell>(path.Skip(1).Select(p=>(p.X,p.Y)));
        };
        if(args.Contains("--bench")){
            GD.Print(Study.Navigation(map));
            foreach(int n in new[]{10,100,500,1000})GD.Print(Study.Measure(map,n,120));
            GetTree().Quit();return;
        }
        if(args.Contains("--serve")){
            study=new Study(map);study.Listen(8952);clock.Start();
            limit=int.Parse(args.Last());Engine.MaxFps=120;return;
        }
        RenderStudy();
    }
    public override void _Process(double dt){
        if(client!=null)PollClient();
        if(study==null)return;
        if(clock.ElapsedMilliseconds<(study.Core.CurrentTickIndex+1)*100)return;
        study.Core.ExecuteSingleTick();
        var late=clock.Elapsed.TotalMilliseconds-study.Core.CurrentTickIndex*100;
        worst=Math.Max(worst,late);if(late>100)missed++;
        if(study.Core.CurrentTickIndex>=limit){
            GD.Print($"ticks={limit} peak={study.Peak} payload={study.Payload} paths={study.Paths} missed={missed} max_finish_lag_ms={worst:F2}");
            study.Dispose();study=null;GetTree().Quit();
        }
    }
    Camera3D? camera;
    WebSocketPeer? client;
    Dictionary<int,MeshInstance3D> actors=new();
    Label? label;
    float[] heights=new float[97*49];
    float Floor(float x,float z){
        var u=(386+x)/8;var v=(317-z)/8;int i=(int)u+97*(int)v;
        return Mathf.Lerp(Mathf.Lerp(heights[i],heights[i+1],u%1),Mathf.Lerp(heights[i+97],heights[i+98],u%1),v%1)-61;
    }
    MeshInstance3D Actor(string color){
        var actor=new MeshInstance3D{Mesh=new CapsuleMesh{Radius=.32f,Height=1.7f},
             MaterialOverride=new StandardMaterial3D{AlbedoColor=new Color(color)}};
        AddChild(actor);return actor;
    }
    void StartClient(Camera3D c){
        Engine.MaxFps=90;camera=c;
        Buffer.BlockCopy(System.IO.File.ReadAllBytes(Dir+"terrain.bin"),0,heights,0,heights.Length*4);
        foreach(string key in new[]{"terrain",OS.GetCmdlineUserArgs().Contains("--direct")?"foliage":"blade"}){
            var doc=new GltfDocument();var state=new GltfState();
            if(doc.AppendFromFile(Dir+key+".glb",state)!=Error.Ok)throw new InvalidOperationException(key);
            var model=doc.GenerateScene(state);
            if(key=="blade"){
                var blade=(MeshInstance3D)model.FindChildren("*","MeshInstance3D",true,false)[0];
                byte[] data=System.IO.File.ReadAllBytes(Dir+"instances.bin");
                int n=data.Length/64;
                var multi=new MultiMesh{TransformFormat=MultiMesh.TransformFormatEnum.Transform3D,Mesh=blade.Mesh,InstanceCount=n};
                Vector3 Col(int k)=>new(BitConverter.ToSingle(data,k),BitConverter.ToSingle(data,k+4),BitConverter.ToSingle(data,k+8));
                for(int i=0;i<n;i++){
                    int k=i*64;
                    multi.SetInstanceTransform(i,new Transform3D(Col(k),Col(k+16),Col(k+32),Col(k+48)));
                }
                AddChild(new MultiMeshInstance3D{Multimesh=multi});
                GD.Print("MultiMesh ",n);
                model.Free();continue;
            }
            AddChild(model);
            GD.Print(key," instances ",model.FindChildren("*","GeometryInstance3D",true,false).Count);
        }
        label=new Label{Text="Connecting",Position=new Vector2(24,24)};AddChild(label);
        Actor("ab5537").Position=new Vector3(3.8f,Floor(3.8f,4)+.85f,4);
        client=new WebSocketPeer{HandshakeHeaders=new[]{"Origin: http://127.0.0.1:8950"}};
        client.ConnectToUrl("ws://127.0.0.1:8952/landing/");
    }
    public override void _UnhandledInput(InputEvent ev){
        if(camera==null||client?.GetReadyState()!=WebSocketPeer.State.Open)return;
        if(ev is InputEventKey k && k.Pressed && k.Keycode==Key.E)client.SendText("inspect");
        if(ev is InputEventMouseButton b&&b.Pressed&&b.ButtonIndex==MouseButton.Left){
            var ray=camera.ProjectRayNormal(b.Position);
            if(ray.Y>=-.01f)return;
            var p=camera.Position-ray*(camera.Position.Y/ray.Y);
            client.SendText(FormattableString.Invariant($"{p.X} {p.Z}"));
        }
    }
    int frames;
    void PollClient(){
        client!.Poll();
        if(client.GetReadyState()==WebSocketPeer.State.Closed){label!.Text="Host disconnected";return;}
        while(client.GetAvailablePacketCount()>0){
            using var json=JsonDocument.Parse(client.GetPacket());
            var msg=json.RootElement;int id=msg.GetProperty("id").GetInt32();
            string note=msg.GetProperty("note").GetString()!;
            label!.Text="Whisperflow   /   "+note;
            var live=new HashSet<int>();
            foreach(var row in msg.GetProperty("players").EnumerateArray()){
                int key=row[0].GetInt32();live.Add(key);
                if(!actors.TryGetValue(key,out var actor))actors[key]=actor=Actor("3f6260");
                float x=row[1].GetSingle(),z=row[2].GetSingle();
                float h=Floor(x,z);
                if(Math.Abs(x)<3.1f&&Math.Abs(z)<2.12f)h=Floor(0,0)+.17f;
                if(Math.Abs(x+1.5f)<1&&z>2&&z<=4)h=Mathf.Lerp(Floor(0,0)+.17f,Floor(x,4),(z-2)/2);
                actor.Position=new Vector3(x,h+.85f,z);
                if(id==key){
                    var target=new Vector3(x,h+1.25f,z);
                    camera!.Position=target+7.5f*new Vector3(.267f,.53f,.805f);camera.LookAt(target);
                    if(OS.GetCmdlineUserArgs().Contains("--trial")){
                        if(frames==0)client.SendText("-1.5 0");
                        if(frames==25)client.SendText("2.5 4");
                        if(frames==55)client.SendText("inspect");
                        if(frames%10==0)GD.Print("frame ",frames," ",actor.Position," ",note);
                        if(++frames==62){
                            GetViewport().GetTexture().GetImage().SavePng(Dir+"native.png");GetTree().Quit();
                        }
                    }
                }
            }
            foreach(int i in actors.Keys.Where(i=>!live.Contains(i)).ToArray()){actors[i].QueueFree();actors.Remove(i);}
        }
    }
    async void RenderStudy(){
        var doc=new GltfDocument();
        var state=new GltfState();
        var err=doc.AppendFromFile(Dir+"site.glb",state);
        if(err!=Error.Ok){GD.PrintErr(err);GetTree().Quit(1);return;}
        var site=doc.GenerateScene(state);AddChild(site);
        GD.Print("import nodes ",site.FindChildren("*","MeshInstance3D",true,false).Count);
        AddChild(new WorldEnvironment{Environment=new Godot.Environment{
            BackgroundMode=Godot.Environment.BGMode.Color,BackgroundColor=new Color("b9c6b9"),
            AmbientLightSource=Godot.Environment.AmbientSource.Color,AmbientLightColor=new Color("dedfd2"),AmbientLightEnergy=.32f}});
        var light=new DirectionalLight3D{ShadowEnabled=true,LightColor=new Color("ffebcd"),LightEnergy=.55f};
        AddChild(light);light.LookAt(new Vector3(12,-18,-9));
        var c=new Camera3D{Fov=58,Near=.1f,Far=420};AddChild(c);
        var focus=new Vector3(0,1.25f,0);
        c.Position=focus+12*new Vector3(Mathf.Cos(.558505f)*Mathf.Sin(.38f),Mathf.Sin(.558505f),Mathf.Cos(.558505f)*Mathf.Cos(.38f));
        c.LookAt(focus);
        if(OS.GetCmdlineUserArgs().Contains("--play")){
            StartClient(c);
            return;
        }
        double[] d=new double[90];long prev=0;
        for(int i=-25;i<90;i++){
            await ToSignal(RenderingServer.Singleton,RenderingServer.SignalName.FramePostDraw);
            long now=Stopwatch.GetTimestamp();if(i>=0)d[i]=Stopwatch.GetElapsedTime(prev,now).TotalMilliseconds;prev=now;
        }
        Array.Sort(d);
        GD.Print($"native median={d[45]} p95={d[85]} max={d[^1]} rss={Process.GetCurrentProcess().WorkingSet64} draws={Performance.GetMonitor(Performance.Monitor.RenderTotalDrawCallsInFrame)}");
        GetViewport().GetTexture().GetImage().SavePng(Dir+"godot.png");
        GetTree().Quit();
    }
}
