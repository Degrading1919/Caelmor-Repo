using System.Diagnostics;
using System.Text.Json;
using static Landing;

static partial class Trial
{
    static void Proof(string[] args){
        world=new();
        if(args[0]=="bench"){
            int count=int.Parse(args[1]);
            for(int i=0;i<count;i++)waiting.Enqueue(new Link(Guid.NewGuid()));
            for(int t=-30;t<200;t++){
                if(t==0)outbound=0;
                var start=Stopwatch.GetTimestamp();
                if(t%50==0)foreach(var l in all)l.Receive(world,new(t+1,"visit",t%100==0?"footing":"arrival",0,0));
                Frame(true);
                if(t>=0){
                    double elapsed=Stopwatch.GetElapsedTime(start).TotalMilliseconds;
                    ms.Add(elapsed);if(elapsed>=100)deadlines++;
                }
            }
            Console.WriteLine(JsonSerializer.Serialize(Metrics()));return;
        }
        var id=Guid.NewGuid();
        var lnk=new Link(id);
        waiting.Enqueue(lnk);Frame(true);
        var p=lnk.P;
        foreach(var t in Data.targets.Where(t=>Map.ContainsKey(t.id))){
            if(Nav.Path(p.X,p.Z,t.x,t.z).Count==0)throw new Exception(t.id);
            Console.WriteLine($"{t.id} {t.x:F1} {t.z:F1}");
        }
        var quest="hear_order hear_river settle notch earth drag post_found @footing !silt1 !silt2 !silt3 !leech clear hatchet stem notch_cut seat maelin_after proof_notches proof_walk close_crossing lift1 deliver1 lift2 deliver2 lift3 deliver3 trunk_lift trunk_set !boar uphill_done TL_EVIDENCE_PLAYER TL_STONE_KEPT quest_finish";
        int n=0;
        foreach(var key in quest.Split(' ')){
            bool attack=key.StartsWith('!');
            lnk.Receive(world,new(++n,attack?"attack":key.StartsWith('@')?"visit":"act",key.TrimStart('!','@'),0,0));
            int end=(int)world.Tick+1000;
            do {Frame(true);}
            while(world.Tick<end&&(p.Moving||p.Game.ChannelRemaining>0||attack&&p.CanFight(Array.FindIndex(Data.enemies,e=>e.id==key[1..]))));
            Console.WriteLine($"{world.Tick} {key} {p.Game.Stage(0)} {p.Game.Health} {p.Game.Carry} {p.Game.Feedback.Split('\n')[0]}");
            if(lnk.Denied>0||world.Tick>=end)throw new Exception(JsonSerializer.Serialize(p.State()));
        }
        if(p.Game.Quantity("payment")!=8||p.Game.Stage(0)!=11)throw new Exception("payment or stage");
        Close(lnk);waiting.Enqueue(new Link(id));Frame(true);
        Console.WriteLine(JsonSerializer.Serialize(all[0].P.State()));
        if(all[0].P.Game.Quantity("payment")!=8)throw new Exception("restore failed");
    }
}
