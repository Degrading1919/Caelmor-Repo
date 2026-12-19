using System;
using System.Threading;
using System.Diagnostics;
if(args.Length>0&&args[0]=="disk"){
    var file=new Caelmor.Runtime.Gameplay.AtomicTextCheckpoint(".work/checkpoint.txt");
    string payload=new string('q',65536);
    void Check(string s){ if(s!=payload)throw new Exception("checkpoint content"); }
    var w=new double[100];var r=new double[100];
    for(int i=-5;i<100;i++){
        var timer=Stopwatch.StartNew();file.Write(payload,Check);
        double write=timer.Elapsed.TotalMilliseconds;
        timer.Restart();file.Read(Check);double read=timer.Elapsed.TotalMilliseconds;
        if(i>=0){w[i]=write;r[i]=read;}
    }
    Array.Sort(w);Array.Sort(r);
    Console.WriteLine($"disk write_ms={w[50]}/{w[95]} read_ms={r[50]}/{r[95]}");
    return;
}
var site=new Site(".work/barriers.csv");
if(args.Length>0 && args[0]=="bench"){
    Console.WriteLine(Study.Navigation(site));
    foreach(var n in new[]{10,100,500,1000})Console.WriteLine(Study.Measure(site,n,120));
    return;
}
using var host=new Study(site);
host.Listen(8951);
var t=Stopwatch.StartNew();double worst=0;int missed=0;
int limit=args.Length>0?int.Parse(args[0]):36000;
for(int i=1;i<=limit;i++){
    while(t.ElapsedMilliseconds<i*100L)Thread.Sleep(1);
    host.Core.ExecuteSingleTick();
    double late=t.Elapsed.TotalMilliseconds-i*100;
    worst=Math.Max(late,worst);if(late>100)missed++;
}
Console.WriteLine($"ticks={limit} peak={host.Peak} payload={host.Payload} paths={host.Paths} missed={missed} max_finish_lag_ms={worst:F2}");
