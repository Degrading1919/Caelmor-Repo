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
    let scratch = ArrayBufferWriter<byte>(8192)
    let writer = new Utf8JsonWriter(scratch)
    let mutable token = "a"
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
            beginWrite()
            JsonSerializer.Serialize(writer,value,options)
            writer.Flush()
            match fields.TryGetValue(key) with
            | true, prior when scratch.WrittenSpan.SequenceEqual(ReadOnlySpan<byte>(prior)) -> ()
            | _ ->
                fields[key] <- scratch.WrittenSpan.ToArray()
                changed.Add(key) |> ignore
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
                        writer.WriteRawValue(ReadOnlySpan<byte>(bytes),true)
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
                    restored[name] <- if isNull value then null else value.DeepClone()
            if not (System.Text.Json.Nodes.JsonNode.DeepEquals(restored,System.Text.Json.Nodes.JsonNode.Parse(expected))) then
                failwith "Authority field reconstruction mismatch"
            msg.Remove("vi") |> ignore
            msg.Remove("vd") |> ignore
            if frame.ContainsKey("v") then msg["v"] <- System.Text.Json.Nodes.JsonValue.Create(token)
            if not (System.Text.Json.Nodes.JsonNode.DeepEquals(msg,JsonSerializer.SerializeToNode(frame,options))) then
                failwith "Authority event mismatch"
        bytes

type Codec =
    static do
        match Environment.GetEnvironmentVariable("TRIAL_RUN") with
        | "test" | "bench" -> ()
        | _ -> failwith "Field codec requires a disposable test authority"
    static let links = ConditionalWeakTable<obj,State>()
    static member Prepare(view: Dictionary<string,obj>, options: JsonSerializerOptions, link: obj) =
        links.GetOrCreateValue(link).Prepare(view,options)
    static member Emit(frame: Dictionary<string,obj>, options: JsonSerializerOptions, link: obj) =
        links.GetOrCreateValue(link).Emit(frame,options)
