using static Content;

// WS3 checks on the real loop: roaming people stay inside their boxes on legal
// ground and never cross a blocked cell, actually move, hold while a player
// talks to them, and a player walking to a roaming person reaches them.
static partial class Host
{
    static void Ws3Checks(){
        var results=new List<string>();
        void Ok(bool c,string name){results.Add((c?"PASS ":"FAIL ")+name);if(!c)Console.WriteLine("FAIL "+name);}
        var table=Wander.Table().ToList();
        Console.WriteLine($"WS3 roaming people: {table.Count(t=>t.half>0)} roam, {table.Count(t=>t.half<=0)} stay put");
        foreach(var (id,half,why) in table)if(half<=0)Console.WriteLine($"  static {id}: {why}");
        var L=Connect(Guid.NewGuid());var p=L.P;
        var roam=Enumerable.Range(0,Data.targets.Length).Where(Wander.Roams).ToList();
        // Stand a little off the yard so the people near the crossing roam freely.
        // A spot within 30 m of the yard but clear of every roaming box (a person holds beside a player).
        var yard=Data.targets[Index("maelin")];(float x,float z) stand=(yard.x,yard.z);
        foreach(var (dx,dz) in new[]{(0f,9f),(-6f,8f),(6f,8f),(-10f,4f),(10f,4f),(0f,-14f),(-14f,0f),(14f,0f)}){
            var c=Nav.Nearest(yard.x+dx,yard.z+dz);
            if(roam.All(i=>{var h=Wander.Box(i);return MathF.Max(MathF.Abs(c.x-h.x),MathF.Abs(c.z-h.z))>h.half+4;})){stand=c;break;}
        }
        Walk(L,stand.x,stand.z);
        var near=roam.Where(i=>p.Game.TargetVisible(i)&&p.Dist(Data.targets[i].x,Data.targets[i].z)<30).ToList();
        var last=near.ToDictionary(i=>i,i=>Wander.Pos(i));var travelled=near.ToDictionary(i=>i,_=>0f);
        bool legal=true,inside=true,sight=true;string bad="";
        for(int t=0;t<1500;t++){
            Frame(true);
            foreach(var i in near){
                var q=Wander.Pos(i);var o=last[i];
                if(!Nav.Legal(q.x,q.z)){legal=false;bad=Data.targets[i].id;}
                if(!Wander.Inside(i)){inside=false;bad=Data.targets[i].id;}
                if((q.x!=o.x||q.z!=o.z)&&!Nav.Sight(o.x,o.z,q.x,q.z)&&MathF.Abs(q.x-o.x)+MathF.Abs(q.z-o.z)<1){sight=false;bad=Data.targets[i].id;}
                travelled[i]+=MathF.Sqrt((q.x-o.x)*(q.x-o.x)+(q.z-o.z)*(q.z-o.z));last[i]=q;
            }
        }
        Ok(near.Count>0&&legal,$"{near.Count} roaming people near the Landing stay on walkable ground for 150 s {bad}");
        Ok(inside,$"roaming people stay inside their boxes {bad}");
        Ok(sight,"every roaming step is a clear straight line on the collision grid (no walls, props or trunks)");
        int moved=near.Count(i=>travelled[i]>3);
        foreach(var i in near)if(travelled[i]<=3)Console.WriteLine("  still: "+Wander.Debug(i));
        Ok(moved>=near.Count-1,$"{moved}/{near.Count} roaming people walked over 3 m in 150 s ({string.Join(", ",near.Select(i=>Data.targets[i].id+" "+travelled[i].ToString("F0")+" m"))})");
        // Talk to Maelin from where the player stands: the player reaches her even though she roams, and she holds still.
        int mi=Index("maelin");
        L.Receive(world,new(++seq+L.Ack,"talk","maelin",0,0));
        int w=0;for(;w<400&&(p.Moving||p.Dist(Data.targets[mi].x,Data.targets[mi].z)>2.3f);w++)Frame(true);
        var m0=Wander.Pos(mi);for(int t=0;t<120;t++)Frame(true);var m1=Wander.Pos(mi);
        Ok(p.Dist(m0.x,m0.z)<=2.3f,$"walking to a roaming person reaches her ({p.Dist(m0.x,m0.z):F2} m after {w} ticks)");
        Ok(m0.x==m1.x&&m0.z==m1.z&&Wander.HeldNow(mi),"a person holds still while a player stands with them");
        // Step away: she roams again.
        // Step clear of her hold radius (she may have roamed toward the old fixed point), but not onto the ferry steps (the lane is shut).
        var mp=Wander.Pos(mi);var away=new[]{(-4f,-4f),(4f,4f),(4f,-4f),(-4f,4f)}.Select(o=>Nav.Nearest(stand.x+o.Item1,stand.z+o.Item2)).Where(c=>MathF.Abs(c.x-Lessons.Crossings[0].Near.x)+MathF.Abs(c.z-Lessons.Crossings[0].Near.z)>5f).OrderByDescending(c=>MathF.Abs(c.x-mp.x)+MathF.Abs(c.z-mp.z)).First();Walk(L,away.x,away.z);
        float drift=0;var a0=Wander.Pos(mi);for(int t=0;t<900;t++){Frame(true);var q=Wander.Pos(mi);drift=MathF.Max(drift,MathF.Abs(q.x-a0.x)+MathF.Abs(q.z-a0.z));}
        if(drift<=.5f)Console.WriteLine($"  maelin: {Wander.Debug(mi)}; player {p.X:F2},{p.Z:F2}");
        Ok(drift>.5f,$"she roams again once the player leaves ({drift:F1} m)");
        Close(L);Saves.Flush();
        Console.WriteLine($"WS3 wander: moves {Wander.Moves}, picks {Wander.Picks}, refused {Wander.Refused}, holds {Wander.Holds}, returns to post {Wander.Posts}, home resets {Wander.Homes}");
        foreach(var r in results)Console.WriteLine(r);
        Console.WriteLine($"WS3 {results.Count(r=>r.StartsWith("PASS"))}/{results.Count} passed");
        if(results.Any(r=>r.StartsWith("FAIL")))throw new Exception("WS3 checks failed");
    }
}
