using Caelmor.Runtime.Integration;
using Caelmor.Runtime.Onboarding;
using Caelmor.Runtime.Persistence;
using Caelmor.Runtime.Players;
using Caelmor.Runtime.PlayerLifecycle;
using Caelmor.Runtime.Sessions;
using Caelmor.Runtime.Tick;
using Caelmor.Runtime.WorldSimulation;
using Caelmor.Runtime.WorldState;
using Caelmor.Runtime.ZoneResidency;
using PlayerHandle = Caelmor.Runtime.Players.PlayerHandle;

// Standalone counterpart to PlayableHost. Join, leave and all command ingestion
// are serialized on the single world owner, including the restore callback.
sealed class Authority : Caelmor.Systems.IServerAuthority,
    ISaveIdAllocator, IPlayerSaveBindingQuery, IRestoreMutationGate, IPersistenceRehydration,
    ISnapshotEligibilityRegistry, ISessionMutationGate, ISessionEvents, IPlayerZoneResidencyQuery,
    IPlayerSimulationEligibility, ILifecycleMutationGate, IPlayerLifecycleEvents, IPersistenceRestoreQuery,
    ITickPhaseHook, ISimulationParticipant, ISimulationEligibilityGate, IAuthoritativeStateMutatingCommandHandler
{
    public static readonly ZoneId Zone = new(1);
    readonly DeterministicEntityRegistry entities = new();
    readonly AuthoritativeCommandIngestor commands = new();
    readonly PlayerRuntimeInstanceManager players;
    readonly PlayerSessionSystem sessions;
    readonly PlayerZoneResidencySystem residency;
    readonly PlayerLifecycleSystem lifecycle;
    readonly PlayerSaveBindingSystem bindings;
    readonly WorldSimulationCore simulation;
    readonly Dictionary<SaveId,PlayerSaveRestoreSystem> restores = new();
    readonly Dictionary<SessionId,Resident> connected = new();
    readonly HashSet<PlayerHandle> enabled = new();
    readonly HashSet<SessionId> snapshots = new();
    public readonly Dictionary<EntityHandle,Resident> World = new();
    public string Name => "Lowmark connected host";
    public long Tick => simulation.CurrentTickIndex;
    public bool IsServerAuthoritative => true;
    bool ticking;
    long sequence;
    int next;
    Resident joining;
    Resident.Checkpoint? preload;

    public Authority()
    {
        bindings=new(this,this);
        players=new(this);
        residency=new(this);
        lifecycle=new(this,this,this,this,this);
        sessions=new(this,this,this,this,this,this);
        simulation=new(entities);
        simulation.RegisterEligibilityGate(this);
        var handlers=new CommandHandlerRegistry();
        for(int i=1;i<=11;i++)handlers.Register(i,this);   // 8: run toggle, 9: approach a target (Talk-to), 10: auto-retaliate (WS2), 11: walk to a point for an arrival action (foundation)
        simulation.RegisterPhaseHook(this,-100);
        simulation.RegisterPhaseHook(new AuthoritativeCommandFreezeHook(commands,sessions),-90);
        simulation.RegisterPhaseHook(new AuthoritativeCommandConsumeTickHook(commands,handlers,sessions),-80);
        simulation.RegisterParticipant(this,0);
    }
    static void Check(bool ok) { if(!ok)throw new InvalidOperationException("residency gate"); }
    public Resident Join(Guid id,string path,Resident.Checkpoint? saved)
    {
        var pid=new PlayerId(id);
        Check(!ticking && !players.Exists(pid));
        var binding=bindings.BindOrGetSaveForPlayer(pid);
        Check(binding.Ok);
        var created=players.CreatePlayer(pid);
        Check(created.Ok);
        var key=new EntityHandle(++next);
        var session=new SessionId(Guid.NewGuid());
        var p=new Resident(id,key,session,created.Handle,()=>IsEligible(key),path);
        joining=p;preload=saved;
        var restore=new PlayerSaveRestoreSystem(this,this,this);
        restores.Add(binding.SaveId,restore);
        try { Check(restore.RequestRestore(binding.SaveId).Ok); }
        catch { restores.Remove(binding.SaveId);players.DestroyPlayer(pid);throw; }
        finally { joining=null;preload=null; }
        Check(sessions.ActivateSession(session,pid).Ok);
        Check(lifecycle.Register(session,pid,p.Handle).Ok);
        Check(residency.AttachPlayerToZone(p.Handle,Zone).Ok);
        Check(lifecycle.Activate(p.Handle).Ok);
        Check(entities.Register(key,Zone));
        World.Add(key,p);
        connected.Add(session,p);
        Check(IsEligible(key));
        p.Activate();
        return p;
    }
    public void Leave(Resident p)
    {
        Check(!ticking);
        commands.DropSession(p.Session);Encounters.Forget(p);
        lifecycle.Deactivate(p.Handle,LifecycleTerminationReason.Explicit);
        residency.DetachPlayerFromZone(p.Handle,Zone);
        sessions.DeactivateSession(p.Session);
        entities.Unregister(p.Key);
        players.DestroyPlayer(new PlayerId(p.Id));
        restores.Remove(new SaveId(p.Id));
        connected.Remove(p.Session);
        World.Remove(p.Key);
    }
    public bool IsEligible(EntityHandle e) => World.TryGetValue(e,out var p) &&
        snapshots.Contains(p.Session) && enabled.Contains(p.Handle) && sessions.IsSessionActive(p.Session) &&
        bindings.TryGetSaveForPlayer(new PlayerId(p.Id),out var save) && IsRestoreCompleted(save) &&
        players.Exists(new PlayerId(p.Id)) && residency.IsResident(p.Handle,Zone) && lifecycle.IsSimulationEligible(p.Handle);
    public bool Submit(Resident p,int type,int a,int b) => IsEligible(p.Key) &&
        commands.TryEnqueue(p.Session,new AuthoritativeCommand(Tick+1,type,a,b,++sequence));
    public void Step()
    {
        ticking=true;
        try { simulation.ExecuteSingleTick(); }
        catch { foreach(var p in World.Values)p.Game.AbortTick();throw; }
        finally { ticking=false; }
    }
    public void Handle(in AuthoritativeCommand cmd,SessionId session,SimulationTickContext tick)
    {
        if(connected.TryGetValue(session,out var p)&&IsEligible(p.Key)&&cmd.AuthoritativeTick<=tick.TickIndex&&cmd.DeterministicSequence>p.Last){
            p.Last=cmd.DeterministicSequence;
            p.Intent(cmd.CommandType,cmd.PayloadA,cmd.PayloadB);
        }
    }
    public void Execute(EntityHandle e,SimulationTickContext tick)=> World[e].Prepare(tick.TickIndex);
    public void OnPreTick(SimulationTickContext tick,IReadOnlyList<EntityHandle> eligible){Encounters.BeginTick();Wander.Tick(eligible.Select(e=>World[e]).ToList(),tick.TickIndex);}
    public void OnPostTick(SimulationTickContext tick,IReadOnlyList<EntityHandle> eligible)
    {
        Encounters.Resolve(eligible.Select(e=>World[e]),tick.TickIndex);
        SharedWork.Resolve(eligible.Select(e=>World[e]));
        foreach(var e in eligible)World[e].Game.CommitTick(tick.TickIndex);
        // Foundation: death packs, regeneration, pack timers, arrivals (between ticks).
        foreach(var e in eligible)World[e].AfterCommit(tick.TickIndex);
    }
    public bool IsRestoreCompleted(SaveId id)=>restores.TryGetValue(id,out var r)&&r.IsRestoreCompleted(id);
    public SaveId AllocateForPlayer(PlayerId id)=>new(id.Value);
    public bool TryGetSaveForPlayer(PlayerId id,out SaveId save)=>bindings.TryGetSaveForPlayer(id,out save);
    public RestoreOperationResult PerformRestore(SaveId save)
    {
        Check(joining.Id==save.Value);
        joining.Read(preload);
        return RestoreOperationResult.Success();
    }
    public bool CanRestoreNow()=>!ticking;
    public bool CanMutateSessionsNow()=>!ticking;
    public bool CanMutateLifecycleNow()=>!ticking;
    public bool IsResident(PlayerHandle handle)=>residency.IsResident(handle);
    public bool TrySetSnapshotEligible(SessionId id,bool value){if(value)snapshots.Add(id);else snapshots.Remove(id);return true;}
    public bool TrySetSimulationEligible(PlayerHandle h,bool value){if(value)enabled.Add(h);else enabled.Remove(h);return true;}
    public void OnSessionActivated(SessionId session,PlayerId id,SaveId save){}
    public void OnSessionParticipationEnded(SessionId session,PlayerId id,SaveId save,DeactivationReason reason){if(connected.TryGetValue(session,out var p))enabled.Remove(p.Handle);}
    public void OnSessionDeactivated(SessionId session,PlayerId id,SaveId save,DeactivationReason reason){}
    public void OnPlayerActivated(SessionId session,PlayerId id,PlayerHandle handle){}
    public void OnPlayerSuspended(SessionId session,PlayerId id,PlayerHandle handle){}
    public void OnPlayerDeactivated(SessionId session,PlayerId id,PlayerHandle handle,LifecycleTerminationReason reason){}
}
