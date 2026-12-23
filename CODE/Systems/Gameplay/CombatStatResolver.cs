#nullable disable
using System;
using Caelmor.Combat;
using Caelmor.Runtime.Tick;

namespace Caelmor.Runtime.Gameplay
{
    /// <summary>One side of an attack as the stat model sees it (CPF §1.4, Director ruling D2).
    /// Levels are skill levels; bonuses are worn-item (or authored enemy) totals for one style.</summary>
    public readonly struct CombatAttack
    {
        public readonly string Style; public readonly int Level, Accuracy, Power;
        public CombatAttack(string style,int level,int accuracy,int power){Style=style??"melee";Level=Math.Max(1,level);Accuracy=accuracy;Power=power;}
    }
    public readonly struct CombatDefence
    {
        public readonly int Level, Bonus, FlatMitigation;
        /// <param name="bonus">Defence bonus against the incoming style, stance bonus included.</param>
        /// <param name="flatMitigation">Flat reduction reserved for guards, blocks and boss mechanics (0 for ordinary combat).</param>
        public CombatDefence(int level,int bonus,int flatMitigation=0){Level=Math.Max(1,level);Bonus=bonus;FlatMitigation=Math.Max(0,flatMitigation);}
    }
    /// <summary>The resolver stage's output: the existing pipeline's DamageOutcome and MitigationOutcome
    /// records (CombatOutcomeApplicationSystem's empty slots), plus the roll for presentation.</summary>
    public sealed class StatResolution
    {
        public bool Legal, Hit; public int AttackRating, DefenceRating, MaxHit, Damage;
        public DamageOutcome DamageOutcome; public MitigationOutcome MitigationOutcome;
    }

    /// <summary>Deterministic stat resolver stage (CPF §1.4, §1.8). Pure functions of content
    /// rules, levels, bonuses and a seed; no state, no Unity, no I/O. Ratings:
    /// attack = (style level + levelOffset) x (accuracy + bonusOffset); defence likewise with the
    /// defence bonus against the incoming style. Hit when the attack roll (uniform 0..A) beats the
    /// defence roll (uniform 0..D). Max hit = floor((style level + levelOffset) x (power + bonusOffset)
    /// / maxHitDivisor), at least minimumHit; damage on a hit is uniform 1..max (never a hit for 0).
    /// Armour is a defence bonus; flat mitigation applies only where content asks for it.</summary>
    public static class CombatStatResolver
    {
        public static int AttackRating(CombatRules r,int level,int accuracy)=>(Math.Max(1,level)+r.levelOffset)*Math.Max(1,accuracy+r.bonusOffset);
        public static int DefenceRating(CombatRules r,int level,int bonus)=>(Math.Max(1,level)+r.levelOffset)*Math.Max(1,bonus+r.bonusOffset);
        public static int MaxHit(CombatRules r,int level,int power)=>Math.Max(Math.Max(1,r.minimumHit),(Math.Max(1,level)+r.levelOffset)*Math.Max(0,power+r.bonusOffset)/Math.Max(1,r.maxHitDivisor));
        /// <summary>Closed form of the roll: P(uniform 0..a &gt; uniform 0..d).</summary>
        public static double HitChance(int a,int d)=>a>d?1-(d+2.0)/(2.0*(a+1)):a/(2.0*(d+1));
        public static ulong Mix(ulong z){z+=0x9E3779B97F4A7C15UL;z=(z^(z>>30))*0xBF58476D1CE4E5B9UL;z=(z^(z>>27))*0x94D049BB133111EBUL;return z^(z>>31);}
        public static ulong Seed(long tick,long attacker,long defender)=>Mix((ulong)tick*0x100000001B3UL^(ulong)attacker<<24^(ulong)defender);
        /// <summary>The workstream 2 roll, kept: uniform 0..a against 0..d, deterministic per seed.</summary>
        public static bool Roll(ulong seed,int a,int d)=>(int)(seed%(ulong)(a+1))>(int)(Mix(seed)%(ulong)(d+1));

        public static StatResolution Resolve(CombatRules r,ulong seed,in CombatAttack attack,in CombatDefence defence)
        {
            var o=new StatResolution{Legal=true,AttackRating=AttackRating(r,attack.Level,attack.Accuracy),DefenceRating=DefenceRating(r,defence.Level,defence.Bonus),MaxHit=MaxHit(r,attack.Level,attack.Power)};
            o.Hit=Roll(seed,o.AttackRating,o.DefenceRating);
            if(o.Hit)
            {
                int raw=1+(int)(Mix(seed^0xD1B54A32D192ED03UL)%(ulong)o.MaxHit);
                o.Damage=Math.Max(1,raw-defence.FlatMitigation);
            }
            return o;
        }
        /// <summary>Resolver stage on the existing pipeline: the attack must first be legal through
        /// intent → gate → resolve (AttackProposed); the stat stage then fills the DamageOutcome and
        /// MitigationOutcome records the outcome application system expects.</summary>
        public static StatResolution ResolveStrike(CombatRules r,long tick,int actor,int target,ulong seed,in CombatAttack attack,in CombatDefence defence)
        {
            if(!GameplayCombatAdapter.ResolveAttack(tick,actor,target))return new StatResolution{Legal=false};
            var o=Resolve(r,seed,attack,defence);
            string intent="melee-"+tick+"-"+actor+"-"+target;
            ulong id=Mix(seed)|1UL;
            if(o.Hit)
            {
                o.DamageOutcome=new DamageOutcome(id,new EntityHandle(actor),new EntityHandle(target),intent,o.Damage);
                o.MitigationOutcome=new MitigationOutcome(id^2UL,new EntityHandle(actor),new EntityHandle(target),intent,defence.FlatMitigation);
            }
            return o;
        }

        // ---- Progression formulas (CPF §1.4, D4, D5) -------------------------
        public static int MaxHealth(CombatRules r,int vitalityLevel)=>r.healthBase+r.healthPerVitalityLevel*(Math.Max(1,vitalityLevel)-1);
        public static int CombatLevel(CombatRules r,int defence,int vitality,int bestStyle)
        {
            var c=r.combatLevel;int dv=c==null||c.defenceVitalityDivisor<=0?4:c.defenceVitalityDivisor,sd=c==null||c.styleDivisor<=0?2:c.styleDivisor,cap=c==null||c.cap<=0?99:c.cap;
            // floor(a/dv + b/sd) in integers: floor((a*sd + b*dv) / (dv*sd)).
            int level=((defence+vitality)*sd+bestStyle*dv)/(dv*sd);
            return Math.Max(1,Math.Min(cap,level));
        }
        /// <summary>Per damage point: xpPerDamage split by the stance (style share, defence share) plus
        /// vitalityXpPerDamage. Returned as exact amounts; callers carry fractions.</summary>
        public static (double style,double defence,double vitality) CombatXp(CombatRules r,StanceDefinition stance,int damage)
        {
            if(damage<=0)return (0,0,0);
            double ss=stance==null?1:stance.styleShare,ds=stance==null?0:stance.defenceShare;
            return (damage*r.xpPerDamage*ss,damage*r.xpPerDamage*ds,damage*r.vitalityXpPerDamage);
        }
    }
}
