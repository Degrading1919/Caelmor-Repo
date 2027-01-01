namespace LowmarkExperiment

open System
open System.Buffers
open System.Collections.Generic
open System.Runtime.CompilerServices
open System.Text.Json

// The simulation thread owns both scratch buffers. Senders only receive
// a detached frame. The weak key is the actual session, never the save ID.
type private State() =
    let verify = Environment.GetEnvironmentVariable("VERIFY_FIELDS") = "1"
    let mutable expected = ""
    let mutable restored = System.Text.Json.Nodes.JsonObject()
    let fields = Dictionary<string,byte[]>()
    let changed = HashSet<string>()
    let keyed = Environment.GetEnvironmentVariable("KEYED_NEAR") = "1"
    let mutable previousNear = Dictionary<string,string>()
    let writeNear (writer:Utf8JsonWriter) full (bytes:byte[]) =
        use doc = JsonDocument.Parse(ReadOnlyMemory<byte>(bytes))
        let next = Dictionary<string,string>()
        writer.WriteStartArray()
        for item in doc.RootElement.EnumerateArray() do
            let id = item.GetProperty("id").GetString()
            let raw = item.GetRawText()
            next.Add(id,raw)
            match previousNear.TryGetValue(id) with
            | true, old when not full && old = raw -> writer.WriteStringValue(id)
            | _ -> writer.WriteRawValue(raw,true)
        writer.WriteEndArray()
        previousNear <- next
    let scratch = ArrayBufferWriter<byte>(8192)
    let writer = new Utf8JsonWriter(scratch)
    let mutable token = "a"
    let mutable previousSkills : obj = null
    let mutable reset = true
    let mutable sinceFull = 0
    let beginWrite () =
        scratch.Clear()
        writer.Reset(scratch)

    member _.Prepare(view: Dictionary<string,obj>, options: JsonSerializerOptions) =
        if verify then expected <- JsonSerializer.Serialize(view,options)
        changed.Clear()
        reset <- fields.Count <> view.Count || fields.Keys |> Seq.exists (view.ContainsKey >> not)
        if reset then fields.Clear()
        for KeyValue(key,value) in view do
            if reset || key <> "skills" || not (obj.ReferenceEquals(previousSkills,value)) then
                beginWrite()
                JsonSerializer.Serialize(writer,value,options)
                writer.Flush()
                match fields.TryGetValue(key) with
                | true, prior when scratch.WrittenSpan.SequenceEqual(ReadOnlySpan<byte>(prior)) -> ()
                | _ ->
                    fields[key] <- scratch.WrittenSpan.ToArray()
                    changed.Add(key) |> ignore
        previousSkills <- view["skills"]
        if reset || changed.Count > 0 then token <- if token = "a" then "b" else "a"
        token

    member _.Emit(frame: Dictionary<string,obj>, options: JsonSerializerOptions) =
        beginWrite()
        writer.WriteStartObject()
        for KeyValue(key,value) in frame do
            if key = "v" then
                let full = reset || sinceFull >= 49 || changed.Count = 0
                sinceFull <- if full then 0 else sinceFull + 1
                writer.WriteStartObject(if full then "vi" else "vd")
                for KeyValue(name,bytes) in fields do
                    if full || changed.Contains(name) then
                        writer.WritePropertyName(name)
                        if keyed && name = "near" then writeNear writer full bytes
                        else writer.WriteRawValue(ReadOnlySpan<byte>(bytes),true)
                writer.WriteEndObject()
            else
                writer.WritePropertyName(key)
                JsonSerializer.Serialize(writer,value,options)
        writer.WriteEndObject()
        writer.Flush()
        let bytes = scratch.WrittenSpan.ToArray()
        if verify then
            let msg = System.Text.Json.Nodes.JsonNode.Parse(System.Text.Encoding.UTF8.GetString(bytes)).AsObject()
            if msg.ContainsKey("vi") then restored <- msg["vi"].AsObject()
            if msg.ContainsKey("vd") then
                for KeyValue(name,value) in msg["vd"].AsObject() do
                    if keyed && name = "near" then
                        let prior = restored[name].AsArray() |> Seq.map (fun row -> row["id"].GetValue<string>(), row) |> dict
                        let result = System.Text.Json.Nodes.JsonArray()
                        for row in value.AsArray() do
                            let source = if row.GetValueKind() = JsonValueKind.String then prior[row.GetValue<string>()] else row
                            result.Add(source.DeepClone())
                        restored[name] <- result
                    else restored[name] <- if isNull value then null else value.DeepClone()
            if not (System.Text.Json.Nodes.JsonNode.DeepEquals(restored,System.Text.Json.Nodes.JsonNode.Parse(expected))) then
                failwith "Authority field reconstruction mismatch"
            msg.Remove("vi") |> ignore
            msg.Remove("vd") |> ignore
            if frame.ContainsKey("v") then msg["v"] <- System.Text.Json.Nodes.JsonValue.Create(token)
            if not (System.Text.Json.Nodes.JsonNode.DeepEquals(msg,JsonSerializer.SerializeToNode(frame,options))) then
                failwith "Authority event mismatch"
        bytes

// Match the exact inputs to Resident.Extra's skills projection. Content
// thresholds are immutable for one host lifetime. Never skip Speech or SyncSlots.
type private Skills(game:obj, count:int) =
    let xp = game.GetType().GetMethod("Xp").CreateDelegate<Func<int,int>>(game)
    let values = Array.zeroCreate<int> count
    let mutable prior : obj = null
    let mutable clean = false
    member _.Check(view:Dictionary<string,obj>, verify:bool) =
        clean <- not (isNull prior)
        for i=0 to count-1 do
            let value = xp.Invoke(i)
            if value <> values[i] then clean <- false
            values[i] <- value
        if clean && not verify then view["skills"] <- prior
        clean && not verify
    member _.Store(view:Dictionary<string,obj>) =
        if clean && JsonSerializer.Serialize(prior) <> JsonSerializer.Serialize(view["skills"]) then
            failwith "Stale skill projection"
        prior <- view["skills"]

type Codec =
    static do
        match Environment.GetEnvironmentVariable("TRIAL_RUN") with
        | "test" | "bench" -> ()
        | _ -> failwith "Field codec requires a disposable test authority"
    static let links = ConditionalWeakTable<obj,State>()
    static let enabled = Environment.GetEnvironmentVariable("EARLY_SKILLS") = "1"
    static let audit = Environment.GetEnvironmentVariable("VERIFY_FIELDS") = "1"
    static let skills = ConditionalWeakTable<obj,Skills>()
    static let known = ConditionalWeakTable<obj,string>()
    static let native = Environment.GetEnvironmentVariable("NATIVE_CARRIER") = "1"
    static let mutable hits = 0L
    static let mutable calls = 0L
    static member Accept(manager:Microsoft.AspNetCore.Http.WebSocketManager) =
        if native then
            let options = Microsoft.AspNetCore.Http.WebSocketAcceptContext()
            options.DangerousEnableCompression <- true
            options.DisableServerContextTakeover <- false
            manager.AcceptWebSocketAsync(options)
        else manager.AcceptWebSocketAsync()
    static member Register(link:obj,ctx:Microsoft.AspNetCore.Http.HttpContext) =
        if native then known.Add(link,ctx.Request.Query["known"].ToString())
    static member Catalogue(bytes:byte[],link:obj) =
        match known.TryGetValue(link) with
        | true, value when value = Convert.ToHexString(Security.Cryptography.SHA256.HashData(bytes)).ToLowerInvariant() ->
            JsonSerializer.SerializeToUtf8Bytes([|"c";value|])
        | _ -> bytes
    static member Skip(game:obj,view:Dictionary<string,obj>,count:int) =
        calls <- calls+1L
        if calls % 1000L = 0L then
            printfn "projection %d %d %d" calls hits (GC.GetTotalAllocatedBytes(false))
        if not enabled then false
        else
            let state = skills.GetValue(game,fun key -> Skills(key,count))
            let skip = state.Check(view,audit)
            if skip then hits <- hits+1L
            skip
    static member Remember(game:obj,view:Dictionary<string,obj>) =
        if enabled then (skills.TryGetValue(game) |> snd).Store(view)
    static member Prepare(view: Dictionary<string,obj>, options: JsonSerializerOptions, link: obj) =
        links.GetOrCreateValue(link).Prepare(view,options)
    static member Emit(frame: Dictionary<string,obj>, options: JsonSerializerOptions, link: obj) =
        links.GetOrCreateValue(link).Emit(frame,options)
