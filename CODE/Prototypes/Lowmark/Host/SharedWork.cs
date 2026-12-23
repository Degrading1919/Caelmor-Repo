using static Content;
// Shared task credit (CDR-6 §3.7 item 2a). After every resident prepared and
// before any commit: when one player completes a shared action, every other
// present player whose own active step offers it is credited in the same tick.
// Eligibility is the only test; nobody repeats identical work, and a player not
// on that step does it later through their own play.
static class SharedWork
{
    public static int Credits,Scatters;
    public const float Present=6f;
    public static void Resolve(IEnumerable<Resident> residents){
        var all=residents.ToList();if(all.Count<2)return;
        foreach(var loc in World.Locations)foreach(var id in loc.Shared){
            int i=Array.FindIndex(Data.actions,a=>a.id==id);if(i<0)continue;
            var a=Data.actions[i];var t=Data.targets[Index(a.target)];
            if(!all.Any(p=>p.Game.DraftHas(a.once)&&!p.Game.Has(a.once)))continue;
            foreach(var p in all)if(!p.Game.DraftHas(a.once)&&p.Offered(i)&&p.Dist(t.x,t.z)<=Present&&p.Game.SharedAction(i))Credits++;
        }
        for(int f=0;f<Data.flocks.Length;f++){
            var def=Data.flocks[f];
            var scattered=all.FirstOrDefault(p=>p.Game.FlockActive(f)&&p.Game.FlockDraft(f)!=p.Game.FlockBefore(f));
            if(scattered==null)continue;
            int to=scattered.Game.FlockDraft(f);
            foreach(var p in all){
                if(p==scattered||!p.Game.FlockActive(f))continue;
                var pt=p.Game.FlockPoint(f);
                if(p.Dist(pt.X,pt.Z)<=def.alertRadius*2&&p.Game.ScatterFlock(f,to))Scatters++;
            }
        }
    }
}
