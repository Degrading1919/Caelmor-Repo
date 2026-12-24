using Caelmor.Runtime.Gameplay;
using static Content;

// Shared authoritative encounters (prototype). One world-owned health, position,
// target and attack timer per enemy. Semantics that need a Director decision are
// listed in the trial report:
//   * Credit: every eligible player who damaged the enemy or was its target, and
//     every eligible player standing inside its leash at the defeat, receives the
//     kill flag (no stolen kills, no kill-stealing races).
//   * Loot: each credited player gets their own loot action (instanced, never contested).
//   * Visibility: only players whose flags activate the enemy see, fight or get
//     credit for it. Different quest stages therefore share the world but not the fight.
//   * Late arrivals: a quest enemy with no authored respawn returns 6 s after its
//     defeat when a player who still needs that kill is nearby.
// WS2 (Director playtest, 23 Dec 2026; RuneScape-like behaviour, Caelmor values):
//   * Enemies roam inside a box around their spawn, Aggressive ones engage
//     eligible players inside a threat radius of the spawn, Defensive ones only
//     inside their territory, Passive ones only once attacked (Phase 1.3 §2).
//   * The target is locked and pursued along walkable ground. Beyond the maximum
//     range from spawn, or with the target out of reach for 3 s, the enemy walks
//     home and recovers full health (leash). Enemies never flee.
//   * Strikes keep the authored telegraph (windup) and resolve against the locked
//     target if it is still within reach; walking away does not escape a pursuer
//     (chase speed is above walking speed), outrunning to the leash does.
//   * Every attack rolls accuracy against the defender's defence roll, then base
//     weapon damage, then armour mitigation (no armour can be worn yet).
//   * The session's own anchored melee is kept dormant; the host resolves combat
//     and writes results through the prototype seam below.
// Foundation (CPF §10, Director rulings D2, D5; 23 Dec 2026):
//   * Hit, max hit and damage come from the production stat resolver
//     (CODE/Systems/Gameplay/CombatStatResolver.cs) on the existing combat pipeline:
//     level x gear per style, armour as defence bonuses, minimum hit 1, weapon intervals.
//   * Enemies fight from their content stat block (stats) and behaviour (role, roam box,
//     threat radius, maximum range, unreachable-target ticks). Legacy health/damage
//     only bound the session's dormant copy.
//   * Anti safe-spot: a target the enemy cannot reach for behaviour.unreachableTicks
//     (an obstacle, or the player standing past its maximum range) sends it home; it
//     cannot be damaged while it walks home and recovers full health there. Legitimate
//     environmental leashes (maximum range, authored territories) are unchanged.
static class Encounters
{
    public enum Role{Passive,Aggressive,Defensive}
    public enum Mode{Idle,Chase,Return}
    sealed class Shared
    {
        public int Health,Windup,Cooldown,Respawn,Damage,Lost,RoamWait,LostLimit;public long Replan;public bool Unreachable;
        public Resident? Target;public readonly HashSet<Resident> Contributors=new();
        public float X,Z,SX,SZ,Threat,Max,RoamHalf;public Role Role;public Mode Mode;public bool Placed;
        public (float x,float z)? Roam;public Queue<(float x,float z)> Path=new();
    }
    static Shared[] state=Array.Empty<Shared>();
    static readonly Dictionary<Resident,int> incoming=new();
    public static readonly List<object[]> Hits=new();   // [src, dst, amount, kind, x, z] this tick
    public static bool Enabled=true;
    public static int Kills,SharedCredits,Leashes,Strikes,Misses,PlayerSwings,PlayerMisses;
    public const int QuestReturn=60;
    // PROVISIONAL tuning (PROVISIONAL.md, WS2). Ticks are 100 ms.
    public const float ChaseStep=.32f,ReturnStep=.30f,RoamStep=.12f,Grace=.8f;
    public const int Replan=10;
    public static int LostLimit(int i)=>S(i).LostLimit;
    static Shared S(int i){
        if(state.Length==0){
            state=Data.enemies.Select(e=>{
                var t=Data.targets[Index(e.target)];var role=RoleOf(e);var b=e.behaviour;
                var s=new Shared{Health=MaxHealth(e),X=t.x,Z=t.z,SX=t.x,SZ=t.z,Role=role,Placed=Placed(e.target),LostLimit=b!=null&&b.unreachableTicks>0?b.unreachableTicks:30};
                if(b!=null){s.Threat=b.threatRadius;s.Max=b.maxRange;s.RoamHalf=b.roamHalfSize;}
                else switch(role){
                    case Role.Aggressive:s.Threat=e.leash;s.Max=e.leash+8;s.RoamHalf=2.5f;break;
                    case Role.Defensive:s.Threat=e.range+.5f;s.Max=e.leash+1;s.RoamHalf=1.5f;break;
                    default:s.Threat=0;s.Max=e.leash+10;s.RoamHalf=4f;break;
                }
                return s;
            }).ToArray();
        }
        return state[i];
    }
    // Role from content behaviour.role (encounter requirements: shallows vermin Aggressive,
    // Marsh Fen Goose Defensive, Furrow Boar Passive). Content without behaviour falls back
    // to the WS2 family table.
    public static Role RoleOf(EnemyDefinition e)=>e.behaviour?.role switch{
        "passive"=>Role.Passive,"defensive"=>Role.Defensive,"aggressive"=>Role.Aggressive,
        _=>Data.targets[Index(e.target)].name switch{"Marsh Fen Goose"=>Role.Defensive,"Furrow Boar"=>Role.Passive,_=>Role.Aggressive}};
    // ---- Stat model (production resolver; content stat blocks) ----
    public static int MaxHealth(EnemyDefinition e)=>e.stats?.vitality>0?e.stats.vitality:e.health;
    public static int Level(EnemyDefinition e)=>e.stats?.level>0?e.stats.level:Math.Max(1,(int)MathF.Round(e.health/10f+e.damage));
    public static string Style(EnemyDefinition e)=>e.stats?.style??"melee";
    public static CombatAttack EnemyAttack(EnemyDefinition e)=>new(Style(e),e.stats?.attackLevel??Level(e),e.stats?.accuracy?.Of(Style(e))??0,0);
    public static CombatDefence EnemyDefence(EnemyDefinition e,string style)=>new(e.stats?.defenceLevel??Level(e),e.stats?.defence?.Of(style)??0);
    public static int EnemyMaxHit(EnemyDefinition e)=>e.stats?.maxHit>0?e.stats.maxHit:e.damage;
    public static int Interval(EnemyDefinition e)=>e.stats?.attackTicks>0?e.stats.attackTicks:e.windup+e.cooldown;
    // Recovery after a strike: the interval minus the readable windup (the tell).
    static int Recover(EnemyDefinition e)=>Math.Max(1,Interval(e)-e.windup);
    public static CombatRules Rules=>Data.combat;
    public static double HitChance(int a,int d)=>CombatStatResolver.HitChance(a,d);
    static ulong Mix(ulong z)=>CombatStatResolver.Mix(z);
    public static bool Roll(long tick,long attacker,long defender,int a,int d)=>CombatStatResolver.Roll(CombatStatResolver.Seed(tick,attacker,defender),a,d);
    public static float PlayerReach(Resident p,int i)=>p.Reach>2?p.Reach:MathF.Min(1.65f,Data.enemies[i].range);
    public static float PlayerStop(Resident p,int i)=>p.Reach>2?p.Reach-.3f:MathF.Min(1.48f,PlayerReach(p,i)-.1f);
    // CDR-6 §3.7 item 2a eligibility: the encounter is on this player's active step.
    // A one-time quest kill (no authored respawn) the player already holds is not:
    // a returned enemy is for players who still need it, never a second reward.
    static bool Active(Resident p,int i){var e=Data.enemies[i];return Placed(e.target)&&e.all.All(p.Game.Has)&&!e.none.Any(p.Game.Has)&&(e.respawn>0||!p.Game.Has(e.killFlag));}
    // Authored territory (boundaryTarget/boundaryRadius): fights only happen inside it.
    static bool Territory(EnemyDefinition e,float x,float z){
        if(string.IsNullOrEmpty(e.boundaryTarget))return true;
        var t=Data.targets[Index(e.boundaryTarget)];return MathF.Sqrt((x-t.x)*(x-t.x)+(z-t.z)*(z-t.z))<=e.boundaryRadius;
    }
    static float D(float a,float b,float c,float d)=>MathF.Sqrt((a-c)*(a-c)+(b-d)*(b-d));
    public static int Health(Resident p,int i){
        if(!Enabled||!Active(p,i))return p.Game.Enemy(i).health;
        return S(i).Health;
    }
    public static EnemyProgress View(Resident p,int i){
        if(!Enabled||!Active(p,i))return p.Game.Enemy(i);
        var s=S(i);return new EnemyProgress{id=Data.enemies[i].id,health=s.Health,windup=s.Target==p?s.Windup:0};
    }
    // Proof and replication accessors.
    public static (float x,float z) Pos(int i)=>(S(i).X,S(i).Z);
    public static (float x,float z) Spawn(int i)=>(S(i).SX,S(i).SZ);
    public static Mode ModeOf(int i)=>S(i).Mode;
    public static Resident? TargetOf(int i)=>S(i).Target;
    public static float RoamHalf(int i)=>S(i).RoamHalf;
    public static float MaxRange(int i)=>S(i).Max;
    public static float Threat(int i)=>S(i).Threat;
    public static int Shown(int i)=>S(i).Health;
    public static bool Immune(int i)=>S(i).Mode==Mode.Return;
    public static int Unreachables,ImmuneSwings;
    // Proof instrumentation (ProofFoundation.cs): one record per player and enemy engagement.
    public sealed class FightRecord{public string Enemy="";public long Start,End,FirstSwing=-1;public int Taken,Dealt,Swings,Misses,Strikes,HpStart,HpEnd,MaxHp;public bool Won,Reset;}
    public static bool Log;
    static readonly Dictionary<(Resident,int),FightRecord> open=new();
    public static readonly List<(Resident p,FightRecord r)> Fights=new();
    static FightRecord Rec(Resident p,int i,long tick){
        if(!open.TryGetValue((p,i),out var r)){r=new FightRecord{Enemy=Data.enemies[i].id,Start=tick,HpStart=p.Game.Health,MaxHp=p.Game.MaxHealth};open[(p,i)]=r;}
        return r;
    }
    static void Close(Func<(Resident p,int i),bool> which,long tick,bool won,bool reset=false){
        foreach(var k in open.Keys.Where(which).ToList()){var r=open[k];r.End=tick;r.Won=won;r.Reset=reset;r.HpEnd=k.Item1.Game.Health;Fights.Add((k.Item1,r));open.Remove(k);}
    }
    public static void PlayerDied(Resident p,long tick){if(Log)Close(k=>k.p==p,tick,false);}
    public static void BeginTick(){Hits.Clear();}
    // Visible to this player: active for them, alive, within 24 m.
    public static IEnumerable<object[]> Seen(Resident p){
        for(int i=0;i<Data.enemies.Length;i++){
            if(!Active(p,i))continue;var s=S(i);
            if(s.Health<=0||p.Dist(s.X,s.Z)>24)continue;
            yield return new object[]{Data.enemies[i].id,(int)MathF.Round(s.X*100),(int)MathF.Round(s.Z*100),s.Health,MaxHealth(Data.enemies[i]),(int)s.Mode,s.Target?.Key.Value??0};
        }
    }
    public static void Before(Resident p){
        if(incoming.Remove(p,out var dmg)&&dmg>0)p.Game.HostHit(dmg);
        if(!Enabled)return;
        for(int i=0;i<Data.enemies.Length;i++){
            if(!Active(p,i))continue;
            var s=S(i);var def=Data.enemies[i];
            // Dormant copy: the session never winds up or strikes by itself.
            if(s.Health>0)p.Game.SharedEnemyIn(i,s.Health,0,def.cooldown,0,0);
            else{var mine=p.Game.Enemy(i);if(mine.health>0)p.Game.SharedEnemyIn(i,mine.health,0,def.cooldown,0,0);}
        }
    }
    // The player's own swing, after their movement this tick (auto-attack at
    // weapon speed while locked on and within reach).
    public static void Strike(Resident p,long tick,Func<int,bool> visible){
        if(p.AttackWait>0)p.AttackWait--;
        int i=p.Fighting;if(i<0||p.AttackWait>0||!Enabled||!Active(p,i))return;
        var s=S(i);var def=Data.enemies[i];int ti=Index(def.target);
        // An enemy walking home after a leash cannot be damaged (anti safe-spot).
        if(s.Health-s.Damage<=0||!Territory(def,p.X,p.Z)||p.Dist(s.X,s.Z)>PlayerReach(p,i)+.001f||!visible(ti))return;
        if(s.Mode==Mode.Return){ImmuneSwings++;return;}
        var name=Data.targets[ti].name;
        if(!p.HasAmmunition()){p.Game.HostSay("You have no ammunition for that weapon.");p.Fighting=-1;return;}
        var atk=p.Attack();
        // Existing pipeline (intent → gate → resolve) then the stat resolver stage.
        var r=CombatStatResolver.ResolveStrike(Rules,tick,1,i+2,CombatStatResolver.Seed(tick,p.Key.Value,1000+i),atk,EnemyDefence(def,atk.Style));
        if(!r.Legal)return;
        p.AttackWait=p.Speed;PlayerSwings++;p.SpendAmmunition();p.MarkCombat(tick);
        bool hit=r.Hit;
        int dmg=hit?Math.Min(r.Damage,s.Health-s.Damage):0;
        if(!hit)PlayerMisses++;
        s.Damage+=dmg;s.Contributors.Add(p);
        if(dmg>0)p.CombatXp(dmg);
        if(Log){var fr=Rec(p,i,tick);if(fr.FirstSwing<0)fr.FirstSwing=tick;fr.Swings++;if(!hit)fr.Misses++;fr.Dealt+=dmg;}
        p.Game.HostSay(hit?name+" takes "+dmg+" damage.":"You miss the "+name+".");
        Hits.Add(new object[]{p.Key.Value,def.id,dmg,hit?"hit":"miss",s.X,s.Z});
    }
    public static void After(Resident p){}
    // Step towards a point: straight when the line is clear, else a short bounded
    // local route re-planned at most every second within the tick budget.
    static bool Move(Shared s,float tx,float tz,float step,long tick){
        float d=D(s.X,s.Z,tx,tz);if(d<.01f)return false;
        if(Nav.Sight(s.X,s.Z,tx,tz)){
            s.Path.Clear();float k=MathF.Min(1,step/d);float nx=s.X+(tx-s.X)*k,nz=s.Z+(tz-s.Z)*k;
            if(!Nav.Legal(nx,nz))return false;
            s.X=nx;s.Z=nz;return true;
        }
        if((s.Path.Count==0||tick>=s.Replan)&&Resident.Budget.Elapsed.TotalMilliseconds<Resident.BudgetMs){s.Path=Nav.Local(s.X,s.Z,tx,tz);s.Replan=tick+Replan;}
        float left=step;bool moved=false;
        while(left>1e-4f&&s.Path.TryPeek(out var q)){
            float e=D(s.X,s.Z,q.x,q.z);
            if(e<=left){s.X=q.x;s.Z=q.z;s.Path.Dequeue();left-=e;}
            else{s.X+=(q.x-s.X)*left/e;s.Z+=(q.z-s.Z)*left/e;left=0;}
            moved=true;
        }
        return moved;
    }
    static void Home(Shared s){if(s.Mode!=Mode.Return)Leashes++;s.Mode=Mode.Return;s.Target=null;s.Windup=0;s.Lost=0;s.Path.Clear();}
    static void Reset(Shared s,EnemyDefinition def){s.Health=MaxHealth(def);s.Unreachable=false;s.Windup=s.Cooldown=0;s.Contributors.Clear();s.Target=null;s.Mode=Mode.Idle;s.X=s.SX;s.Z=s.SZ;s.Path.Clear();s.Roam=null;s.Lost=0;}
    // After every resident prepared and before any commit.
    public static void Resolve(IEnumerable<Resident> residents,long tick){
        if(!Enabled)return;
        var all=residents.ToList();
        for(int i=0;i<Data.enemies.Length;i++){
            var s=S(i);var def=Data.enemies[i];int ti=Index(def.target);
            if(!s.Placed)continue;
            if(s.Health==0){
                // Quest enemies with no authored respawn return for a player who still needs
                // the kill once nobody is fighting there (DIRECTOR DECISION: re-run vs. shared credit).
                bool needed=def.respawn>0||all.Any(p=>Active(p,i)&&!p.Game.Has(def.killFlag)&&p.Dist(s.SX,s.SZ)<=s.Max+12);
                if(needed&&--s.Respawn<=0)Reset(s,def);
                Publish(i,ti);continue;
            }
            s.Contributors.RemoveWhere(p=>!all.Contains(p));
            if(s.Damage>0){
                s.Health=Math.Max(0,s.Health-s.Damage);s.Damage=0;
                if(s.Health==0){
                    Kills++;if(Log)Close(k=>k.i==i,tick,true);
                    var credited=all.Where(p=>Active(p,i)&&(s.Contributors.Contains(p)&&p.Dist(s.X,s.Z)<=s.Max+12||p.Dist(s.SX,s.SZ)<=s.Max||p.Dist(s.X,s.Z)<=def.leash+1)).ToList();
                    // WS5: "defeated together" only when more than one player shares the kill.
                    foreach(var p in credited){if(p.Game.SharedKill(i,credited.Count>1))SharedCredits++;}
                    s.Respawn=def.respawn>0?def.respawn:QuestReturn;s.Target=null;s.Windup=0;s.Contributors.Clear();s.Mode=Mode.Idle;s.Path.Clear();
                    Publish(i,ti);continue;
                }
            }
            // Target validity: present, eligible, inside the authored territory, not respawning.
            var T=s.Target;
            if(T!=null&&(!all.Contains(T)||!Active(T,i)||!Territory(def,T.X,T.Z)||T.Game.PendingRespawn)){s.Target=T=null;if(s.Mode==Mode.Chase)Home(s);}
            if(s.Mode==Mode.Chase&&T!=null){
                if(D(s.X,s.Z,s.SX,s.SZ)>s.Max)Home(s);
                else if(s.Lost>s.LostLimit){Home(s);s.Unreachable=true;Unreachables++;}
            }
            if(s.Target==null&&s.Mode!=Mode.Return){
                // Attackers first (any role), then the role's own engagement rule.
                Resident? pick=null;float best=float.MaxValue;
                foreach(var p in all){
                    if(!Active(p,i)||!Territory(def,p.X,p.Z)||p.Game.PendingRespawn)continue;
                    bool attacker=s.Contributors.Contains(p)&&p.Fighting==i;
                    // WS5: aggressive creatures never start a fight with a player still learning the Landing (tutorial not complete).
                    bool threat=s.Role!=Role.Passive&&!(s.Role==Role.Aggressive&&p.Learning)&&p.Dist(s.SX,s.SZ)<=s.Threat;
                    if(!attacker&&!threat)continue;
                    float d=p.Dist(s.X,s.Z)-(attacker?100:0);
                    if(d<best){best=d;pick=p;}
                }
                if(pick!=null){s.Target=pick;s.Mode=Mode.Chase;s.Lost=0;s.Windup=0;s.Roam=null;s.Contributors.Add(pick);}
                else if(s.Mode==Mode.Chase||s.Health<MaxHealth(def))Home(s);
            }
            T=s.Target;
            switch(s.Mode){
                case Mode.Chase when T!=null:{
                    float d=D(s.X,s.Z,T.X,T.Z);
                    if(d>def.range*.7f){
                        float ox=s.X,oz=s.Z;bool moved=Move(s,T.X,T.Z,ChaseStep,tick);
                        // Never past the leash: stay at the edge and count the target as out of reach.
                        if(moved&&D(s.X,s.Z,s.SX,s.SZ)>s.Max){s.X=ox;s.Z=oz;moved=false;}
                        d=D(s.X,s.Z,T.X,T.Z);
                        if(d>def.range)s.Lost++;else s.Lost=0;
                    }else s.Lost=0;
                    if(s.Cooldown>0)s.Cooldown--;
                    bool sight=Nav.Sight(s.X,s.Z,T.X,T.Z)||Nav.Sight(T.X,T.Z,s.X,s.Z);
                    if(s.Windup>0){
                        if(--s.Windup==0){
                            bool reach=d<=def.range+Grace&&sight;
                            StatResolution? r=null;
                            if(reach){
                                ulong seed=CombatStatResolver.Seed(tick,1000+i,T.Key.Value);
                                r=CombatStatResolver.ResolveStrike(Rules,tick,i+2,1,seed,EnemyAttack(def),T.DefenceAgainst(Style(def)));
                                // Enemies hit uniform 1..their authored max hit (CPF §1.5).
                                if(r.Hit)r.Damage=1+(int)(Mix(seed^0xA5A5A5A5UL)%(ulong)EnemyMaxHit(def));
                                T.MarkCombat(tick);
                            }
                            bool hit=r!=null&&r.Legal&&r.Hit;
                            int dmg=hit?r!.Damage:0;
                            if(Log&&reach){var fr=Rec(T,i,tick);fr.Strikes++;fr.Taken+=dmg;}
                            Strikes++;if(!hit)Misses++;
                            if(dmg>0)incoming[T]=(incoming.TryGetValue(T,out var have)?have:0)+dmg;
                            var name=Data.targets[ti].name;
                            T.Game.HostSay(hit?name+" hits for "+dmg+".":reach?name+" misses.":name+" strikes at empty ground.");
                            Hits.Add(new object[]{def.id,T.Key.Value,dmg,hit?"hit":"miss",T.X,T.Z});
                            s.Cooldown=Recover(def);
                            T.Attacked(i);
                        }
                    }
                    else if(s.Cooldown==0&&d<=def.range&&sight)s.Windup=def.windup;
                    break;
                }
                case Mode.Return:{
                    Move(s,s.SX,s.SZ,ReturnStep,tick);
                    if(D(s.X,s.Z,s.SX,s.SZ)<.35f||s.Path.Count==0&&!Nav.Sight(s.X,s.Z,s.SX,s.SZ)&&tick>=s.Replan){
                        // Home (or stuck: snap home) and recover.
                        if(Log)Close(k=>k.i==i,tick,false,true);
                        s.X=s.SX;s.Z=s.SZ;s.Health=MaxHealth(def);s.Contributors.Clear();s.Mode=Mode.Idle;s.Windup=s.Cooldown=0;s.Path.Clear();s.RoamWait=20;s.Unreachable=false;
                    }
                    break;
                }
                default:{
                    // Roam only when someone is near enough to see it.
                    if(!all.Any(p=>p.Dist(s.X,s.Z)<40))break;
                    if(s.Roam is {} g){if(!Move(s,g.x,g.z,RoamStep,tick)||D(s.X,s.Z,g.x,g.z)<.05f)s.Roam=null;}
                    else if(--s.RoamWait<=0){
                        ulong h=Mix((ulong)tick^(ulong)(i+1)<<32);
                        float rx=s.SX+((float)(h&0xffff)/65535f*2-1)*s.RoamHalf,rz=s.SZ+((float)((h>>16)&0xffff)/65535f*2-1)*s.RoamHalf;
                        if(Nav.Legal(rx,rz)&&Nav.Sight(s.X,s.Z,rx,rz))s.Roam=(rx,rz);
                        s.RoamWait=40+(int)((h>>32)%60);
                    }
                    break;
                }
            }
            Publish(i,ti);
        }
    }
    // The live position is the target's position for every reader (views, reach, sight).
    static void Publish(int i,int ti){var s=state[i];Data.targets[ti].x=s.X;Data.targets[ti].z=s.Z;}
    public static void Forget(Resident p){
        foreach(var s in state){s.Contributors.Remove(p);if(s.Target==p){s.Target=null;Home(s);}}
        incoming.Remove(p);
        foreach(var k in open.Keys.Where(k=>k.Item1==p).ToList())open.Remove(k);
    }
}

namespace Caelmor.Runtime.Gameplay
{
    // Prototype-only seam compiled into the experimental host; production
    // GameplaySession is unchanged. A production version would replace this
    // with an explicit world-enemy authority interface.
    public sealed partial class GameplaySession
    {
        // WS2: host-resolved combat results.
        public void HostHit(int damage){
            GameplayContent.Need(draft==null&&damage>0,"host_hit_mid_tick");
            current.data.health-=damage;current.channel=-1;   // PrepareTick handles defeat and recovery
        }
        public void HostSay(string text){if(draft!=null)draftFeedback=text;}
        // Proof helper only (headless checks): full health between ticks.
        public void HostProofHeal(){GameplayContent.Need(draft==null,"heal_mid_tick");current.data.health=MaxHealth;}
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
        public bool SharedKill(int i,bool together=true){
            GameplayContent.Need(draft!=null,"shared_kill_outside_tick");
            var e=draft.data.enemies[i];var def=content.enemies[i];
            if(e.health==0&&draft.flags.Contains(def.killFlag))return false;
            e.health=0;e.windup=0;e.loot=!string.IsNullOrEmpty(def.lootAction);e.respawn=def.respawn;draft.flags.Add(def.killFlag);
            if(draft.attack==i)draft.attack=-1;
            var name=content.targets.First(t=>t.id==def.target).name;
            draftFeedback=together?name+" defeated together.":"You defeat the "+name+".";
            for(int q=0;q<content.quests.Length;q++){
                var qd=content.quests[q];var qp=draft.data.quests[q];
                if(!qd.all.All(draft.flags.Contains))continue;
                while(qp.stage<qd.stages.Length&&StageSatisfied(draft.flags,draft.data.counters,qd.stages[qp.stage]))qp.stage++;
            }
            return true;
        }
    }
}
