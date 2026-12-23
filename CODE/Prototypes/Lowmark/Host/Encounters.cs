using Caelmor.Runtime.Gameplay;
using static Content;

// Shared authoritative encounters (prototype). One world-owned health, windup and
// target per enemy; every player's GameplaySession still resolves its own hits,
// incoming strikes, quest flags and rewards. Semantics that need a Director
// decision are listed in the trial report:
//   * Credit: every eligible player who damaged the enemy or was its target, and
//     every eligible player standing inside its leash at the defeat, receives the
//     kill flag (no stolen kills, no kill-stealing races).
//   * Loot: each credited player gets their own loot action (instanced, never contested).
//   * Visibility: only players whose flags activate the enemy see, fight or get
//     credit for it. Different quest stages therefore share the world but not the fight.
//   * One target at a time: the enemy winds up on the nearest engaged player.
//   * Leash reset: with no eligible player inside its leash a damaged enemy recovers.
//   * Late arrivals: a quest enemy with no authored respawn returns 6 s after its
//     defeat when a player who still needs that kill is nearby.
static class Encounters
{
    sealed class Shared
    {
        public int Health,Windup,Cooldown,Respawn,Damage;public float AimX,AimZ;
        public Resident? Target;public readonly HashSet<Resident> Contributors=new();
    }
    static Shared[] state=Array.Empty<Shared>();
    static readonly Dictionary<Resident,int[]> before=new();
    public static bool Enabled=true;
    public static int Kills,SharedCredits;
    public const int QuestReturn=60;
    static Shared S(int i){
        if(state.Length==0){state=Data.enemies.Select(e=>new Shared{Health=e.health}).ToArray();}
        return state[i];
    }
    // CDR-6 §3.7 item 2a eligibility: the encounter is on this player's active step.
    // A one-time quest kill (no authored respawn) the player already holds is not:
    // a returned enemy is for players who still need it, never a second reward.
    static bool Active(Resident p,int i){var e=Data.enemies[i];return Placed(e.target)&&e.all.All(p.Game.Has)&&!e.none.Any(p.Game.Has)&&(e.respawn>0||!p.Game.Has(e.killFlag));}
    static (float x,float z) Anchor(int i){var t=Data.targets[Index(Data.enemies[i].target)];return (t.x,t.z);}
    public static int Health(Resident p,int i){
        if(!Enabled||!Active(p,i))return p.Game.Enemy(i).health;
        var s=S(i);return s.Health;
    }
    public static EnemyProgress View(Resident p,int i){
        if(!Enabled||!Active(p,i))return p.Game.Enemy(i);
        var s=S(i);return new EnemyProgress{id=Data.enemies[i].id,health=s.Health,windup=s.Target==p?s.Windup:0};
    }
    public static void Before(Resident p){
        if(!Enabled)return;
        var hp=new int[Data.enemies.Length];
        for(int i=0;i<hp.Length;i++){
            hp[i]=-1;
            if(!Active(p,i))continue;
            var s=S(i);var def=Data.enemies[i];
            if(s.Health>0)p.Game.SharedEnemyIn(i,s.Health,s.Target==p?s.Windup:0,s.Target==p?s.Cooldown:def.cooldown,s.AimX,s.AimZ);
            else{var mine=p.Game.Enemy(i);if(mine.health>0)p.Game.SharedEnemyIn(i,mine.health,0,def.cooldown,0,0);}   // dormant: no strikes
            hp[i]=s.Health>0?s.Health:-1;
        }
        before[p]=hp;
    }
    public static void After(Resident p){
        if(!Enabled||!before.TryGetValue(p,out var hp))return;
        for(int i=0;i<hp.Length;i++){
            if(hp[i]<=0)continue;
            var s=S(i);var d=p.Game.DraftEnemy(i);
            int dealt=hp[i]-d.health;
            if(dealt>0){s.Damage+=dealt;s.Contributors.Add(p);}
            if(s.Target==p){s.Windup=d.windup;s.Cooldown=d.cooldown;s.AimX=d.aimX;s.AimZ=d.aimZ;}
        }
    }
    // After every resident prepared and before any commit.
    public static void Resolve(IEnumerable<Resident> residents){
        if(!Enabled)return;
        var all=residents.ToList();
        for(int i=0;i<state.Length;i++){
            var s=state[i];var def=Data.enemies[i];var (ax,az)=Anchor(i);
            bool Engaged(Resident p)=>Active(p,i)&&p.Dist(ax,az)<=def.leash;
            if(s.Health==0){
                // Quest enemies with no authored respawn return for a player who still needs
                // the kill once nobody is fighting there (DIRECTOR DECISION: re-run vs. shared credit).
                bool needed=def.respawn>0||all.Any(p=>Active(p,i)&&!p.Game.Has(def.killFlag)&&p.Dist(ax,az)<=def.leash+12);
                if(needed&&--s.Respawn<=0){s.Health=def.health;s.Windup=s.Cooldown=0;s.Contributors.Clear();s.Target=null;}
                continue;
            }
            s.Contributors.RemoveWhere(p=>!all.Contains(p));
            if(s.Target!=null&&(!all.Contains(s.Target)||!Engaged(s.Target)))s.Target=null;
            if(s.Target==null){
                s.Target=all.Where(p=>Engaged(p)&&p.Dist(ax,az)<=def.range).OrderBy(p=>p.Dist(ax,az)).FirstOrDefault();
                s.Windup=0;
            }
            if(s.Target!=null)s.Contributors.Add(s.Target);
            if(s.Damage>0){
                s.Health=Math.Max(0,s.Health-s.Damage);s.Damage=0;
                if(s.Health==0){
                    Kills++;
                    foreach(var p in all)if(Active(p,i)&&(s.Contributors.Contains(p)&&p.Dist(ax,az)<=def.leash+2||p.Dist(ax,az)<=def.leash+1)){if(p.Game.SharedKill(i))SharedCredits++;}
                    s.Respawn=def.respawn>0?def.respawn:QuestReturn;s.Target=null;s.Windup=0;s.Contributors.Clear();
                }
            }
            else if(!all.Any(Engaged)&&s.Health<def.health){s.Health=def.health;s.Contributors.Clear();}
        }
        before.Clear();
    }
    public static void Forget(Resident p){
        foreach(var s in state){s.Contributors.Remove(p);if(s.Target==p)s.Target=null;}
        before.Remove(p);
    }
}

namespace Caelmor.Runtime.Gameplay
{
    // Prototype-only seam compiled into the experimental host; production
    // GameplaySession is unchanged. A production version would replace this
    // with an explicit world-enemy authority interface.
    public sealed partial class GameplaySession
    {
        public void SharedEnemyIn(int i,int health,int windup,int cooldown,float aimX,float aimZ){
            GameplayContent.Need(draft==null,"shared_enemy_mid_tick");
            var e=current.data.enemies[i];
            e.health=health;e.windup=windup;e.cooldown=cooldown;e.aimX=aimX;e.aimZ=aimZ;
            // A player's own uncollected harvest is never cleared by a shared copy.
            if(health>0&&!(e.health==0&&e.loot)){e.loot=false;e.respawn=0;}
        }
        public EnemyProgress DraftEnemy(int i)=>CloneEnemy(draft.data.enemies[i]);
        public bool DraftHas(string flag)=>draft!=null&&draft.flags.Contains(flag);
        // Shared flock (Work_and_Skills FK.9): one player scattering it scatters it
        // for every present partner on that step. Presentation and position only;
        // preparation, takes and recovery stay each player's own.
        public bool FlockActive(int i)=>Meets(current.flags,content.flocks[i].all,content.flocks[i].none,Array.Empty<string>(),0)&&!current.data.flocks[i].recoveryPending;
        public int FlockBefore(int i)=>current.data.flocks[i].positionIndex;
        public int FlockDraft(int i)=>draft.data.flocks[i].positionIndex;
        public bool ScatterFlock(int i,int to){
            GameplayContent.Need(draft!=null,"shared_flock_outside_tick");
            var p=draft.data.flocks[i];if(p.recoveryPending||p.positionIndex==to)return false;
            p.positionIndex=to;p.prepared=false;p.warning=0;
            draftFeedback="The flock lifts and resettles at the other end of the open margin.";
            return true;
        }
        public GameplayPoint FlockPoint(int i)=>TargetPoint(current,Array.FindIndex(content.targets,t=>t.id==content.flocks[i].target));
        // Credit shared work a present partner completed this tick (CDR-6 §3.7
        // item 2a). Runs the action's ordinary effects through Apply, so inputs,
        // tools, outputs and XP follow production rules; never twice.
        public bool SharedAction(int i){
            GameplayContent.Need(draft!=null,"shared_action_outside_tick");
            var a=content.actions[i];
            if(string.IsNullOrEmpty(a.once)||draft.flags.Contains(a.once)||!Enabled(draft,i))return false;
            if(draft.channel==i)draft.channel=-1;
            Apply(i);
            if(!draft.flags.Contains(a.once))return false;
            draftFeedback=a.label+" done together.";
            for(int q=0;q<content.quests.Length;q++){
                var qd=content.quests[q];var qp=draft.data.quests[q];
                if(!qd.all.All(draft.flags.Contains))continue;
                while(qp.stage<qd.stages.Length&&StageSatisfied(draft.flags,draft.data.counters,qd.stages[qp.stage]))qp.stage++;
            }
            return true;
        }
        // Credit a shared defeat this player helped with. Returns true when the
        // player had not already registered the kill themselves this tick.
        public bool SharedKill(int i){
            GameplayContent.Need(draft!=null,"shared_kill_outside_tick");
            var e=draft.data.enemies[i];var def=content.enemies[i];
            if(e.health==0&&draft.flags.Contains(def.killFlag))return false;
            e.health=0;e.windup=0;e.loot=!string.IsNullOrEmpty(def.lootAction);e.respawn=def.respawn;draft.flags.Add(def.killFlag);
            if(draft.attack==i)draft.attack=-1;
            var name=content.targets.First(t=>t.id==def.target).name;
            draftFeedback=name+" defeated together.";
            for(int q=0;q<content.quests.Length;q++){
                var qd=content.quests[q];var qp=draft.data.quests[q];
                if(!qd.all.All(draft.flags.Contains))continue;
                while(qp.stage<qd.stages.Length&&StageSatisfied(draft.flags,draft.data.counters,qd.stages[qp.stage]))qp.stage++;
            }
            return true;
        }
    }
}
