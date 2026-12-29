using static Content;

// WS3: hidden roaming boxes for quest people and named residents. Each NPC
// target wanders inside a box round its authored post on host ticks: it picks
// a walkable point it can see in a straight line (Nav.Sight on the 20 cm
// collision grid, with clearance, so never through walls, props or trunks),
// walks there at 1.1 m/s and stands for a while. Its live position is the
// target's position for every reader (reach, sight, views), as with enemies.
//
// It stops where it stands while a player is within 3 m, is walking to it,
// has its dialogue open, or is working an action at it; it walks back to its
// post and stays there while a nearby player has a step that needs it in place
// (an inspect or channelled action at it). With nobody within 40 m it is back
// at its post and does not tick. People with a reason to stay put have box 0
// (see Boxes; listed in PROVISIONAL.md). Presentation of life only: no
// gameplay rule, quest condition or saved state changes.
static class Wander
{
    sealed class Walker
    {
        public int Target;public string Id="";public float HomeX,HomeZ,Half,X,Z;public bool Static;public string Why="";
        public readonly Queue<(float x,float z)> Path=new();public int Wait;public uint Rng;public bool Held,Posting;public long Checked=-99;
        public int[] Needs=Array.Empty<int>();
        public float Next(){Rng=Rng*1664525u+1013904223u;return (Rng>>8)/16777216f;}
    }
    public static bool Enabled=Environment.GetEnvironmentVariable("LOWMARK_WANDER")!="0";   // LOWMARK_WANDER=0: everyone at their post (diagnosis)
    public const float Speed=.11f,HoldRadius=3f,Active=40f,PostRadius=30f,DefaultHalf=2.5f;
    // Polish 7: people keep this far apart (pre-EoC RuneScape NPCs never share a tile), and this
    // far from a bank chest or box, so a click on the chest is never taken by someone standing on it.
    public const float Apart=1.4f,KeepOff=1.5f;
    public static int Moves,Holds,Posts,Picks,Refused,Homes;
    // Half-size of each roaming box in metres; 0 = stays put, with the reason.
    public static readonly Dictionary<string,(float half,string why)> Boxes=new(){
        ["dace"]=(0,"Seated at the crew fire: his scene is the bandaged deckhand by the fire, and his option is \"Sit by the fire\"."),
        ["dace_camp"]=(0,"Seated by the fire at the high landing camp, as at the crossing."),
        ["maelin_camp"]=(1.6f,""),["hollis_camp"]=(1.6f,""),["nan_camp"]=(0,"Polish 6: stays by her trunk, clear of the fire ring."),["tovin_camp"]=(.8f,""),   // polish 6: Nan and Tovin stay out of the fire ring
        ["wynn_camp"]=(1.6f,""),["ansel"]=(1.8f,""),   // polish 7: these two were commented out by the line above (they roamed 2.5 m)
        // Polish 7 (blind playtest 6: Maelin and Hollis stood inside each other at the tollpost): the two
        // who argue there keep close to their own posts, either side of the counter.
        ["maelin"]=(1f,""),["hollis"]=(1f,""),
        ["maelin_footing"]=(2f,""),["fk_nan"]=(2f,""),["bw_tamsin"]=(3f,""),
        ["bw_upper"]=(1.2f,""),["bw_lower"]=(1.2f,""),
        ["fk_household1"]=(.9f,""),["fk_household2"]=(.9f,""),["fk_household3"]=(.9f,""),["fk_household4"]=(.9f,""),["fk_crew"]=(1f,""),["fk_family"]=(.9f,"")
    };
    static readonly Walker[] all;
    static readonly Dictionary<int,Walker> byTarget=new();
    static Wander(){
        var list=new List<Walker>();
        for(int i=0;i<Data.targets.Length;i++){
            var t=Data.targets[i];if(t.kind!="npc"||!Placed(t.id))continue;
            var (half,why)=Boxes.TryGetValue(t.id,out var b)?b:(DefaultHalf,"");
            var w=new Walker{Target=i,Id=t.id,HomeX=t.x,HomeZ=t.z,X=t.x,Z=t.z,Half=half,Static=half<=0,Why=why,Rng=(uint)(i*2654435761u+12345u),Wait=15+i*7%50};
            w.Needs=Presentation.Actions(i).Where(a=>Data.actions[a].kind!="dialogue").ToArray();
            list.Add(w);byTarget[i]=w;
        }
        all=list.ToArray();
    }
    public static int Count=>all.Length;
    public static IEnumerable<(string id,float half,string why)> Table()=>all.Select(w=>(w.Id,w.Half,w.Why));
    public static bool Roams(int target)=>byTarget.TryGetValue(target,out var w)&&!w.Static;
    public static (float x,float z) Home(int target)=>byTarget.TryGetValue(target,out var w)?(w.HomeX,w.HomeZ):(Data.targets[target].x,Data.targets[target].z);
    public static (float x,float z,float half) Box(int target){var w=byTarget[target];return (w.HomeX,w.HomeZ,w.Half);}
    public static bool HeldNow(int target)=>byTarget.TryGetValue(target,out var w)&&w.Held;
    static bool Clear(float x,float z){
        if(!Nav.Legal(x,z))return false;
        const float c=.35f;
        return Nav.Legal(x+c,z)&&Nav.Legal(x-c,z)&&Nav.Legal(x,z+c)&&Nav.Legal(x,z-c);
    }
    static bool NeedsPost(Resident p,Walker w){foreach(var a in w.Needs)if(p.Offered(a))return true;return false;}
    public static void Tick(List<Resident> players,long tick){
        if(!Enabled)return;
        foreach(var w in all){
            if(w.Static)continue;
            bool near=false,hold=false;
            foreach(var p in players){
                float d=p.Dist(w.X,w.Z);
                if(d<Active)near=true;
                if(d<=HoldRadius||p.Talking==w.Target||p.Approach==w.Target||p.Working==w.Target)hold=true;
            }
            if(!near){
                // Nobody can see it: it is back at its post.
                if(w.X!=w.HomeX||w.Z!=w.HomeZ){w.X=w.HomeX;w.Z=w.HomeZ;w.Path.Clear();Homes++;Publish(w);}
                w.Held=false;continue;
            }
            if(tick-w.Checked>=10){
                w.Checked=tick;w.Posting=false;
                if(w.Needs.Length>0)foreach(var p in players)if(p.Dist(w.X,w.Z)<PostRadius&&NeedsPost(p,w)){w.Posting=true;break;}
            }
            if(hold){if(!w.Held)Holds++;w.Held=true;w.Path.Clear();continue;}
            w.Held=false;
            float home=MathF.Sqrt((w.X-w.HomeX)*(w.X-w.HomeX)+(w.Z-w.HomeZ)*(w.Z-w.HomeZ));
            if(w.Posting){
                if(home<.05f){w.Path.Clear();continue;}
                if(w.Path.Count==0||!w.Path.Last().Equals((w.HomeX,w.HomeZ))){
                    w.Path.Clear();
                    if(Nav.Sight(w.X,w.Z,w.HomeX,w.HomeZ))w.Path.Enqueue((w.HomeX,w.HomeZ));
                    else foreach(var q in Nav.Local(w.X,w.Z,w.HomeX,w.HomeZ,1500,2))w.Path.Enqueue(q);
                    if(w.Path.Count==0){w.X=w.HomeX;w.Z=w.HomeZ;Publish(w);continue;}
                    Posts++;
                }
            }
            else if(w.Path.Count==0){
                if(w.Wait>0){w.Wait--;continue;}
                Pick(w,players);
                if(w.Path.Count==0)continue;
            }
            Step(w);Publish(w);
        }
    }
    static void Pick(Walker w,List<Resident> players){
        int routed=0;
        for(int i=0;i<8;i++){
            float gx=w.HomeX+(w.Next()*2-1)*w.Half,gz=w.HomeZ+(w.Next()*2-1)*w.Half;
            float d=MathF.Sqrt((gx-w.X)*(gx-w.X)+(gz-w.Z)*(gz-w.Z));
            if(d<.7f||!Clear(gx,gz))continue;
            bool crowded=false;
            foreach(var p in players)if(p.Dist(gx,gz)<1.2f){crowded=true;break;}
            if(!Spaced(w,gx,gz,players))crowded=true;
            if(crowded)continue;
            if(!Nav.Sight(w.X,w.Z,gx,gz)){
                // A post in a narrow place (between carts, at a door): a short local route
                // round the obstacle, at most two tries per pick and bounded in length.
                if(routed++>=2)continue;
                var route=Nav.Local(w.X,w.Z,gx,gz,900,1.5);
                float len=0,x=w.X,z=w.Z;foreach(var q in route){len+=MathF.Sqrt((q.x-x)*(q.x-x)+(q.z-z)*(q.z-z));(x,z)=q;}
                // The route must stay inside the box too (a detour round an obstacle can leave it).
                if(route.Count==0||len>w.Half*3+2||route.Any(q=>MathF.Abs(q.x-w.HomeX)>w.Half||MathF.Abs(q.z-w.HomeZ)>w.Half))continue;
                foreach(var q in route)w.Path.Enqueue(q);
            }
            else w.Path.Enqueue((gx,gz));
            Picks++;
            w.Wait=40+(int)(w.Next()*90);
            return;
        }
        Refused++;w.Wait=20+(int)(w.Next()*20);
    }
    // Polish 7: a goal is spaced when it is Apart from every other person (standing, seated or walking,
    // and where a walker is heading) and KeepOff from every bank point.
    static bool Spaced(Walker w,float gx,float gz,List<Resident> players){
        static float D(float ax,float az,float bx,float bz)=>MathF.Sqrt((ax-bx)*(ax-bx)+(az-bz)*(az-bz));
        foreach(var o in all){
            if(o==w||!players.Any(p=>p.Game.TargetVisible(o.Target)))continue;   // the other stand of someone shown elsewhere
            if(D(o.X,o.Z,gx,gz)<Apart)return false;
            if(o.Path.Count>0){var e=o.Path.Last();if(D(e.x,e.z,gx,gz)<Apart)return false;}
        }
        foreach(var (bx,bz) in BankSpots())if(D(bx,bz,gx,gz)<KeepOff)return false;
        return true;
    }
    static (float x,float z)[]? banks;
    static (float x,float z)[] BankSpots()=>banks??=(Data.banks?.Select(b=>Resident.BankPoint(b)).ToArray()??Array.Empty<(float,float)>());
    // Proof helper: the smallest gap between two people posted or roaming within `within` of (x,z).
    public static float ClosestPair(Resident p,float x,float z,float within){
        float best=float.MaxValue;var near=all.Where(w=>MathF.Abs(w.X-x)<within&&MathF.Abs(w.Z-z)<within&&p.Game.TargetVisible(w.Target)).ToArray();
        for(int i=0;i<near.Length;i++)for(int k=i+1;k<near.Length;k++){
            float d=MathF.Sqrt((near[i].X-near[k].X)*(near[i].X-near[k].X)+(near[i].Z-near[k].Z)*(near[i].Z-near[k].Z));if(d<best)best=d;}
        return best;
    }
    static void Step(Walker w){
        float remaining=Speed;
        while(remaining>1e-5f&&w.Path.TryPeek(out var q)){
            float d=MathF.Sqrt((q.x-w.X)*(q.x-w.X)+(q.z-w.Z)*(q.z-w.Z));
            if(d<=remaining){w.X=q.x;w.Z=q.z;w.Path.Dequeue();remaining-=d;}
            else{w.X+=(q.x-w.X)*remaining/d;w.Z+=(q.z-w.Z)*remaining/d;remaining=0;}
        }
        Moves++;
    }
    // The live position is the target's position for every reader.
    static void Publish(Walker w){Data.targets[w.Target].x=w.X;Data.targets[w.Target].z=w.Z;}
    // Roaming people near a player and shown to them: [id, x cm, z cm].
    public static IEnumerable<object[]> Seen(Resident p){
        foreach(var w in all){
            if(w.Static||p.Dist(w.X,w.Z)>24||!p.Game.TargetVisible(w.Target))continue;
            yield return new object[]{w.Id,(int)MathF.Round(w.X*100),(int)MathF.Round(w.Z*100)};
        }
    }
    // Proof helpers.
    public static string Debug(int target){var w=byTarget[target];return $"{w.Id} at {w.X:F2},{w.Z:F2} home {w.HomeX:F2},{w.HomeZ:F2} half {w.Half} wait {w.Wait} path {w.Path.Count} held {w.Held} posting {w.Posting} needs [{string.Join(",",w.Needs.Select(a=>Data.actions[a].id+":"+Data.actions[a].kind))}] clear-home {Clear(w.HomeX,w.HomeZ)}";}
    public static (float x,float z) Pos(int target){var w=byTarget[target];return (w.X,w.Z);}
    public static bool Inside(int target,float slack=.05f){var w=byTarget[target];return MathF.Abs(w.X-w.HomeX)<=w.Half+slack&&MathF.Abs(w.Z-w.HomeZ)<=w.Half+slack;}
}
