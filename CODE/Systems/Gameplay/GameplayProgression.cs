#nullable disable
using System;
using System.Collections.Generic;
using System.Linq;

namespace Caelmor.Runtime.Gameplay
{
    /// <summary>Progression foundation on the authoritative session (CPF §§1-3, 6; Director
    /// rulings D1, D2, D4-D6, D14): Vitality-scaled health, combat XP awarded inside the tick
    /// draft, quest XP and quest points paid exactly once on committed stage transitions
    /// (tutorial step awards via afterStage), and per-tick level-up and XP events for the host.
    /// With no content.combat block every rule falls back to the legacy fixed health.</summary>
    public sealed partial class GameplaySession
    {
        int vitality=-2;
        int VitalitySkill(){if(vitality==-2)vitality=Array.FindIndex(content.skills,k=>k.combatRole=="vitality");return vitality;}
        int LevelOf(int skill,ItemAmount[] xp)=>skill<0||xp==null?1:content.skills[skill].thresholds.Count(t=>t<=xp[skill].count);
        /// <summary>Max health from a save's XP (null: a fresh character).</summary>
        public int MaxHealthOf(ItemAmount[] xp)
        {
            if(content.combat==null||VitalitySkill()<0)return content.tuning.health;
            return CombatStatResolver.MaxHealth(content.combat,xp==null?1:LevelOf(VitalitySkill(),xp));
        }
        public int MaxHealth=>MaxHealthOf(current.data.xp);
        /// <summary>Host equipment seam: a worn item counts as held for an action's tool (a wielded hatchet still cuts).</summary>
        public Func<string,bool> Worn { get; set; }
        /// <summary>Skill id that receives "combat" quest XP (the player's choice; default the weapon's style skill).</summary>
        public string CombatQuestSkill { get; set; } = "melee";
        /// <summary>Events of the last committed tick.</summary>
        public readonly List<(int skill,int level)> LevelUps=new List<(int,int)>();
        public readonly List<(int skill,int amount)> XpGains=new List<(int,int)>();
        public readonly List<int> QuestsCompleted=new List<int>();
        public readonly List<(int quest,int skill,int amount)> QuestXpPaid=new List<(int,int,int)>();
        void BeginProgressTick(){LevelUps.Clear();XpGains.Clear();QuestsCompleted.Clear();QuestXpPaid.Clear();}
        public int QuestPoints{get{int n=0;for(int i=0;i<content.quests.Length;i++)if(current.data.quests[i].stage>=content.quests[i].stages.Length)n+=content.quests[i].questPoints;return n;}}

        static void AddXp(GameplaySave s,int skill,int amount){if(skill<0||amount<=0)return;var x=s.xp[skill];x.count=(int)Math.Min(5000000L,(long)x.count+amount);}
        /// <summary>Combat or other host-resolved XP inside the tick draft (exact integer amounts; the host carries fractions).</summary>
        public void HostAddXp(int skill,int amount)
        {
            GameplayContent.Need(draft!=null,"host_xp_outside_tick");
            if(skill>=0&&skill<content.skills.Length)AddXp(draft.data,skill,amount);
        }
        int QuestSkill()
        {
            int k=Array.FindIndex(content.skills,s=>s.id==CombatQuestSkill&&(s.combatRole=="style"||s.combatRole=="defence"));
            return k>=0?k:Array.FindIndex(content.skills,s=>s.combatRole=="style"&&s.style=="melee");
        }
        // Runs inside CommitTick, before the draft becomes current: pays quest XP for every stage
        // boundary crossed this tick (once, because stages only move forward), then records the
        // XP gains and level-ups the tick produced.
        void CommitProgress(State before,State after)
        {
            for(int q=0;q<content.quests.Length;q++)
            {
                var def=content.quests[q];int from=before.data.quests[q].stage,to=after.data.quests[q].stage;
                if(to<=from)continue;
                if(to>=def.stages.Length&&from<def.stages.Length)QuestsCompleted.Add(q);
                if(def.xpRewards==null)continue;
                foreach(var r in def.xpRewards)
                {
                    int at=string.IsNullOrEmpty(r.afterStage)?def.stages.Length-1:Array.FindIndex(def.stages,s=>s.id==r.afterStage);
                    // A stage "completes" when the quest moves past it.
                    if(at<0||!(from<=at&&to>at)||r.amount<=0)continue;
                    if(r.skill=="combat")
                    {
                        int k=QuestSkill();AddXp(after.data,k,r.amount);QuestXpPaid.Add((q,k,r.amount));
                        if(content.combat!=null&&VitalitySkill()>=0){int v=(int)Math.Round(r.amount*content.combat.questVitalityShare);AddXp(after.data,VitalitySkill(),v);QuestXpPaid.Add((q,VitalitySkill(),v));}
                    }
                    else{int k=Array.FindIndex(content.skills,s=>s.id==r.skill);AddXp(after.data,k,r.amount);if(k>=0)QuestXpPaid.Add((q,k,r.amount));}
                }
            }
            for(int k=0;k<content.skills.Length;k++)
            {
                int gain=after.data.xp[k].count-before.data.xp[k].count;if(gain<=0)continue;
                XpGains.Add((k,gain));
                int l0=LevelOf(k,before.data.xp),l1=LevelOf(k,after.data.xp);
                if(l1>l0)LevelUps.Add((k,l1));
                // A Vitality level raises current health with the maximum, as the bar grows.
                if(k==VitalitySkill()&&l1>l0&&after.data.health>0)after.data.health=Math.Min(MaxHealthOf(after.data.xp),after.data.health+(MaxHealthOf(after.data.xp)-MaxHealthOf(before.data.xp)));
            }
        }

        // ---- Between-tick seams for the host (never inside a prepared draft) ----
        /// <summary>Regeneration and other host healing, capped at max health.</summary>
        public void HostHeal(int amount)
        {
            GameplayContent.Need(draft==null&&amount>=0,"host_heal_mid_tick");
            if(current.data.health>0)current.data.health=Math.Min(MaxHealth,current.data.health+amount);
        }
        /// <summary>Atomic bag transfer used by equipment, banking and death packs. Either every
        /// delta applies or none does; never negative; never inside a prepared draft.</summary>
        public bool HostTransfer(IReadOnlyList<(string item,int delta)> deltas)
        {
            GameplayContent.Need(draft==null,"host_transfer_mid_tick");
            var known=new HashSet<string>(content.items.Select(i=>i.id));
            foreach(var (item,_) in deltas)if(!known.Contains(item))return false;
            return current.inventory.TryApplyDeltasAtomic(1,deltas.Where(d=>d.delta!=0).ToList(),out _);
        }
        public void HostNotice(string text){GameplayContent.Need(draft==null,"host_notice_mid_tick");Feedback=text;}
    }
}
